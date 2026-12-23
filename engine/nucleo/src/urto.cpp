#include "nucleo/urto.hpp"

#include <algorithm>
#include <cmath>

#include "lamiera.hpp"

namespace octane {

namespace {

// Tutti di grado C
struct Materiale {
    double rigidezza;    // N/m per spigolo
    double attrito;
    double altezza;      // m, dove spinge
    double cedimento;    // m di piega oltre cui si apre
};

// guardrail: rigidezza tarata sulla prova con 4.500 libbre, 60 miglia/h e 25 gradi, dove la fascia a W su pali forti piega di
//            circa 3 piedi (nota FHWA del 18/5/1989, pali d'acciaio, letta in un riassunto). Il cedimento è una stima.
// scarpata:  terra che si solca, quindi molto attrito; non si apre mai
// muro:      non cede, si schiaccia solo l'auto
constexpr Materiale materiale(TipoBarriera t) {
    switch (t) {
        case TipoBarriera::guardrail: return {120e3, 0.32, 0.55, 1.35};
        case TipoBarriera::scarpata: return {240e3, 0.65, 0.40, 1e9};
        default: return {1e9, 0.40, 0.50, 1e9};
    }
}

constexpr double SOLCO = 2.0;          // m di strisciata dopo i quali la barriera davanti è di nuovo intatta

}  // namespace

Sagoma::Sagoma(const DatiTelaio& t, double all_asse_ant) {
    const double avanti = all_asse_ant + t.sbalzo_ant, dietro = avanti - t.lunghezza, meta = t.larghezza / 2.0, smusso = 0.25;
    x = {avanti, avanti, avanti - smusso, avanti - smusso, dietro + smusso, dietro + smusso, dietro, dietro};
    y = {meta - smusso, -(meta - smusso), meta, -meta, meta, -meta, meta - smusso, -(meta - smusso)};
    // Contro un muro a 30 miglia/h il muso di un'auto a telaio dell'epoca si accorcia di circa 55 cm, qualunque sia la massa (C)
    rigidezza = 0.5 * t.massa * std::pow(13.4 / 0.55, 2.0);
}

ForzaUrto avanza_urto(StatoUrto& st, const Sagoma& s, std::span<const Barriera> barriere, double x, double y, double imbardata,
                      double u, double v, double r, double baricentro, double massa, double h) {
    ForzaUrto f;
    st.forza = st.striscio = 0.0;
    st.spigolo = -1;
    st.libera += h;
    if (barriere.empty()) {
        st.punti = {};
        return f;
    }
    const double c = std::cos(imbardata), sn = std::sin(imbardata);
    double premuto = 0.0;
    int cede = -1;
    for (int i = 0; i < SPIGOLI; ++i) {
        PuntoUrto& p = st.punti[i];
        const bool punta = i <= MUSO_D || i >= CODA_S;
        const double rientro = p.attivo ? p.prima : st.ammaccatura[i];
        const double px = s.x[i] - (punta ? std::copysign(rientro, s.x[i]) : 0.0);
        const double py = s.y[i] - (punta ? 0.0 : std::copysign(rientro, s.y[i]));
        const double mx = x + c * px - sn * py, my = y + sn * px + c * py;
        const Barriera* b = nullptr;
        double dentro = 0.0;
        for (const Barriera& q : barriere) {
            if (p.attivo ? q.id != p.id : q.id == st.sfondata) continue;
            const double dx = mx - q.x, dy = my - q.y, lungo = dx * q.ny - dy * q.nx, d = -(dx * q.nx + dy * q.ny);
            if (d <= 0.0 || lungo < q.da || lungo > q.a || (!p.attivo && d > INGRESSO)) continue;
            b = &q;
            dentro = d;
            break;
        }
        if (!b) {
            p = PuntoUrto{};
            continue;
        }
        // Velocità dello spigolo, negli assi dell'auto e poi della barriera
        const double nx = b->nx * c + b->ny * sn, ny = -b->nx * sn + b->ny * c;   // normale vista dall'auto
        const double vx = u - r * py, vy = v + r * px;
        const double verso = -(vx * nx + vy * ny), lungo = vx * ny - vy * nx;
        const Materiale m = materiale(b->tipo);
        const double auto_ = s.rigidezza * quota(i), insieme = auto_ * m.rigidezza / (auto_ + m.rigidezza);
        const double parte = insieme / auto_;   // quanto dell'affondamento lo prende la lamiera
        if (!p.attivo) {
            p = PuntoUrto{};
            p.attivo = true;
            p.id = b->id;
            p.prima = st.ammaccatura[i];
        }
        double forza = 0.0;
        if (dentro >= p.massima) {
            p.massima = dentro;
            forza = insieme * dentro;
        } else {
            const double e = restituzione(p.massima * parte), resta = p.massima * (1.0 - e * e);
            forza = std::max(0.0, insieme / (e * e) * (dentro - resta));
            // Strisciando, lo spigolo trova barriera ancora diritta: l'impronta vecchia resta indietro
            p.massima += (dentro - p.massima) * (1.0 - parte) * std::min(1.0, std::abs(lungo) * h / SOLCO);
        }
        conta(st, forza, verso);
        segna(st, p, i, p.massima * parte, forza);
        st.piega = std::max(st.piega, p.massima * (1.0 - parte));
        if (p.massima * (1.0 - parte) > m.cedimento) cede = b->id;
        const double striscia = -m.attrito * forza * lungo / (std::abs(lungo) + 0.5);
        const double bx = forza * nx + striscia * ny, by = forza * ny - striscia * nx;
        f.fx += bx;
        f.fy += by;
        f.mz += px * by - py * bx;
        f.mx += by * (baricentro - m.altezza);
        f.my -= bx * (baricentro - m.altezza);
        st.energia += h * std::max(0.0, -(bx * vx + by * vy));
        st.forza += forza;
        if (forza > premuto) {
            premuto = forza;
            st.spigolo = i;
            st.striscio = std::abs(lungo);
        }
    }
    if (cede >= 0) {   // deciso dopo aver visto tutti gli spigoli, così destra e sinistra restano uguali
        st.sfondata = cede;
        for (PuntoUrto& p : st.punti)
            if (p.id == cede) p = PuntoUrto{};
    }
    st.picco_g = std::max(st.picco_g, std::hypot(f.fx, f.fy) / massa / GRAVITA);
    return f;
}

}  // namespace octane
