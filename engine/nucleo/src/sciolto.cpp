#include "nucleo/sciolto.hpp"

#include <algorithm>
#include <cmath>

#include "piano.hpp"

namespace octane {

namespace {

constexpr double STRISCIA = 0.35;       // attrito fra oggetto e carrozzeria
constexpr double ROVESCIA = 3.0;        // m/s presi di colpo: sotto scivola in piedi, sopra va giù
constexpr double RICORDO = 0.10;        // s, che cosa vuol dire «di colpo»
constexpr double FONDO = 0.80;          // m di lamiera: poi si arriva al motore, sei volte più duro
constexpr double ARIA = 0.5 * 1.225 * 1.0;   // N per m² di sagoma a 1 m/s: un barile vuoto a 100 km/h l'aria lo frena più dell'asfalto
constexpr double BOMBATURA = 0.15;      // rad: muso e coda sono curvi, chi non è colpito nel mezzo parte di lato
constexpr double APPOGGIO = 0.30;       // m/s: sotto non è un colpo, è l'auto che lo spinge
constexpr double SFIORA = 0.01;         // m: a questa distanza una barriera regge già le spalle
constexpr double QUIETE = 0.02;         // m/s sotto i quali l'attrito tiene fermo

// Raggio d'inerzia al quadrato attorno alla verticale: in piedi gira come una trottola, coricato come un bastone
double giratore(const Sciolto& o) {
    const DatiSciolto& d = o.dati;
    const double s = std::sin(o.caduta), r2 = d.raggio * d.raggio;
    return 0.7 * r2 * (1.0 - s * s) + (r2 / 2.0 + d.altezza * d.altezza / 12.0) * s * s;
}

// Distanza con segno da una sagoma convessa antioraria, negativa dentro
struct Vicino {
    double distanza = 0.0;
    P2 n, punto;
};
Vicino vicino(const Poligono& g, P2 p) {
    Vicino dentro{-std::numeric_limits<double>::infinity(), {}, p}, fuori{std::numeric_limits<double>::infinity(), {}, p};
    for (int i = 0; i < g.n; ++i) {
        const P2 a = g.p[i], e = meno(g.p[(i + 1) % g.n], a), q = meno(p, a);
        const double l = std::hypot(e.x, e.y);
        if (l < 1e-9) continue;
        const P2 n{e.y / l, -e.x / l};
        if (per(n, q) > dentro.distanza) dentro = {per(n, q), n, p};
        const double t = std::clamp(per(q, e) / (l * l), 0.0, 1.0);
        const P2 c{a.x + t * e.x, a.y + t * e.y}, v = meno(p, c);
        const double d = std::hypot(v.x, v.y);
        if (d < fuori.distanza) fuori = {d, d > 1e-9 ? P2{v.x / d, v.y / d} : n, c};
    }
    return dentro.distanza <= 0.0 ? dentro : fuori;
}

// Le due lamiere in serie: prima cede anche l'oggetto, poi solo l'auto, infine si arriva al motore
struct Spinta {
    double forza = 0.0, lamiera = 0.0;
};
Spinta schiaccia(double dentro, double auto_, const DatiSciolto& d) {
    if (dentro <= 0.0) return {};
    const double insieme = d.fisso ? auto_ : auto_ * d.rigidezza / (auto_ + d.rigidezza);
    const double piena = d.fisso ? 0.0 : d.rigidezza * d.cede, fin_qui = piena / insieme;
    double forza = dentro <= fin_qui || d.fisso ? insieme * dentro : piena + auto_ * (dentro - fin_qui);
    double lamiera = forza / auto_;
    if (lamiera > FONDO) {
        const double oltre = lamiera - FONDO;
        forza = auto_ * (FONDO + 6.0 * oltre);
    }
    return {forza, lamiera};
}

}  // namespace

DatiSciolto barile_vuoto() { return {}; }
DatiSciolto barile_acqua() {
    DatiSciolto d;
    d.massa = 175.0, d.rotolamento = 0.04, d.rotolo = 0.15, d.rigidezza = 6.0e5, d.cede = 0.08;
    return d;
}
DatiSciolto barile_sabbia() {
    DatiSciolto d;
    d.massa = 220.0, d.rotolamento = 0.12, d.rotolo = 0.45, d.rigidezza = 9.0e5, d.cede = 0.06;
    return d;
}
DatiSciolto paracarro() {
    DatiSciolto d;
    d.massa = 400.0, d.raggio = 0.18, d.altezza = 0.70, d.fisso = true;
    return d;
}

void avanza(Sciolto& o, const Terreno& t) {
    const DatiSciolto& d = o.dati;
    o.contro_x = o.contro_y = 0.0;
    if (d.fisso) return;
    const double obliqua = 1.0 / std::sqrt(1.0 + t.salita_x * t.salita_x + t.salita_y * t.salita_y), peso = GRAVITA * obliqua;
    const P2 giu{-peso * t.salita_x, -peso * t.salita_y};
    const double tiene = d.attrito * t.aderenza * peso;   // m/s²
    if (o.caduta > 0.0 && o.cade > 0.0) {
        const double prima = giratore(o);
        o.caduta += o.cade * PASSO;
        if (o.caduta >= PI / 2.0) o.caduta = PI / 2.0, o.cade = 0.0;
        o.giro *= prima / giratore(o);   // coricandosi si allarga, e gira più piano
    }
    const double aria = 1.0 / (1.0 + ARIA * 2.0 * d.raggio * d.altezza / d.massa * std::hypot(o.vx, o.vy) * PASSO);
    o.vx = o.vx * aria + giu.x * PASSO;
    o.vy = o.vy * aria + giu.y * PASSO;
    double gira_ancora = tiene * PASSO;   // quanto l'attrito a terra toglie alla rotazione, per il braccio
    if (o.caduta < PI / 4.0) {
        const double v = std::hypot(o.vx, o.vy), resta = v > tiene * PASSO ? 1.0 - tiene * PASSO / v : 0.0;
        o.vx *= resta;
        o.vy *= resta;
        gira_ancora *= 2.0 / 3.0 * d.raggio / giratore(o);
    } else {
        // Per il lungo striscia; di traverso rotola, e finché la superficie non va alla velocità del suolo striscia anche lì
        const P2 a{std::cos(o.asse), std::sin(o.asse)}, b{-a.y, a.x};
        double va = o.vx * a.x + o.vy * a.y, vb = o.vx * b.x + o.vy * b.y;
        o.rotola -= std::copysign(std::min(std::abs(o.rotola), d.rotolamento * peso / d.rotolo * PASSO), o.rotola);
        const double ja = va, jb = (vb - o.rotola) / (1.0 + 1.0 / d.rotolo), j = std::hypot(ja, jb);
        const double q = j > tiene * PASSO ? tiene * PASSO / j : 1.0;
        va -= q * ja;
        vb -= q * jb;
        o.rotola += q * jb / d.rotolo;
        const bool regge = std::abs(per(giu, b)) < d.rotolamento * peso && std::hypot(giu.x, giu.y) < tiene;
        if (regge && std::abs(va) < QUIETE && std::abs(vb) < QUIETE && std::abs(o.rotola) < QUIETE) va = vb = o.rotola = 0.0;
        o.vx = va * a.x + vb * b.x;
        o.vy = va * a.y + vb * b.y;
        o.angolo += o.rotola / d.raggio * PASSO;
        gira_ancora *= 0.25 * d.altezza / giratore(o);
    }
    o.giro -= std::copysign(std::min(std::abs(o.giro), gira_ancora), o.giro);
    o.asse = std::remainder(o.asse + o.giro * PASSO, 2.0 * PI);
    o.x += o.vx * PASSO;
    o.y += o.vy * PASSO;
}

void rimbalza(Sciolto& o, const Barriera& b) {
    const DatiSciolto& d = o.dati;
    if (d.fisso) return;
    const bool terra = b.tipo == TipoBarriera::scarpata;
    const double rende = terra ? 0.10 : 0.35, attrito = terra ? 0.65 : 0.35;
    const double im = 1.0 / d.massa, ij = im / giratore(o), mezzo = std::max(0.0, d.altezza / 2.0 - d.raggio) * std::sin(o.caduta);
    const P2 n{b.nx, b.ny}, t{-n.y, n.x};
    for (const double s : {-mezzo, mezzo}) {
        const P2 c{o.x + s * std::cos(o.asse) - b.x, o.y + s * std::sin(o.asse) - b.y};
        const double dentro = d.raggio - per(c, n), lungo = c.x * n.y - c.y * n.x;
        if (dentro <= -SFIORA - std::max(0.0, -(o.vx * n.x + o.vy * n.y)) * PASSO || dentro > d.raggio + INGRESSO || lungo < b.da || lungo > b.a) continue;
        o.x += std::max(0.0, dentro) * n.x;
        o.y += std::max(0.0, dentro) * n.y;
        o.contro_x = n.x;
        o.contro_y = n.y;
        const P2 r{s * std::cos(o.asse) - d.raggio * n.x, s * std::sin(o.asse) - d.raggio * n.y};
        const P2 w{o.vx - o.giro * r.y, o.vy + o.giro * r.x};
        const double verso = -per(w, n), striscia = per(w, t), rn = croce(r, n), rt = croce(r, t);
        if (verso <= 0.0) continue;
        const double jn = (1.0 + (verso > APPOGGIO ? rende : 0.0)) * verso / (im + rn * rn * ij);
        const double jt = -std::copysign(std::min(attrito * jn, std::abs(striscia) / (im + rt * rt * ij)), striscia);
        o.vx += (jn * n.x + jt * t.x) * im;
        o.vy += (jn * n.y + jt * t.y) * im;
        o.giro += (jn * rn + jt * rt) * ij;
        if (mezzo == 0.0) break;
    }
}

void travolgi(Veicolo& v, const PostoAuto& p, Sciolto& o, ContattoSciolto& c) {
    c.forza = c.striscio = 0.0;
    c.sx -= c.sx * PASSO / RICORDO;
    c.sy -= c.sy * PASSO / RICORDO;
    const DatiSciolto& d = o.dati;
    const DatiTelaio& t = v.s_.telaio;
    const Sagoma& sag = v.sagoma_;
    if (std::hypot(o.x - p.x, o.y - p.y) > std::hypot(std::max(sag.x[MUSO_S], -sag.x[CODA_S]), sag.y[FIANCO_AS]) + d.raggio + d.altezza / 2.0) {
        c = {};
        return;
    }
    // Tutto negli assi dell'auto. La sagoma è quella che c'era quando si sono toccati
    StatoVeicolo& st = v.st_;
    StatoUrto& u = st.urto;
    std::array<double, SPIGOLI> prima = u.ammaccatura;
    if (c.attivo)
        for (int i = 0; i < SPIGOLI; ++i) prima[i] = c.punti[i].prima;
    const Poligono g = contorno(v.sagoma_, prima, {}, {});
    const P2 centro = gira({o.x - p.x, o.y - p.y}, -p.direzione), asse = gira({std::cos(o.asse), std::sin(o.asse)}, -p.direzione);
    P2 va = gira({o.vx, o.vy}, -p.direzione);

    // Il punto del suo asse più vicino all'auto: la distanza da una sagoma convessa ha un minimo solo
    const double mezzo = std::max(0.0, d.altezza / 2.0 - d.raggio) * std::sin(o.caduta);
    const auto lungo_asse = [&](double s) { return P2{centro.x + s * asse.x, centro.y + s * asse.y}; };
    double dove = 0.0;
    if (mezzo > 0.0) {
        double da = -mezzo, a = mezzo;
        const auto quanto = [&](double s) { return vicino(g, lungo_asse(s)).distanza + 0.05 * s * s; };   // di piatto tocca nel mezzo
        for (int i = 0; i < 24; ++i) {
            const double s1 = da + (a - da) / 3.0, s2 = a - (a - da) / 3.0;
            (quanto(s1) <= quanto(s2) ? a : da) = quanto(s1) <= quanto(s2) ? s2 : s1;
        }
        dove = 0.5 * (da + a);
    }
    const P2 cuore = lungo_asse(dove);
    Vicino z = vicino(g, cuore);
    if (z.distanza >= d.raggio) {   // staccati
        const double sx = c.sx, sy = c.sy;
        c = {};
        c.sx = sx, c.sy = sy;
        return;
    }

    const auto relativa = [&](P2 q) {   // dell'oggetto rispetto all'auto, nel punto q
        const P2 r = meno(q, centro);
        return P2{va.x - o.giro * r.y - st.u + st.r * q.y, va.y + o.giro * r.x - st.v - st.r * q.x};
    };
    if (!c.attivo) {
        const P2 w = relativa(cuore);
        if (d.raggio - z.distanza > INGRESSO + std::hypot(w.x, w.y) * PASSO) return;   // ce l'hanno messo: si lascia uscire
        // Nel passo può aver fatto più strada del suo raggio: si torna a dove si sono toccati, per sapere quale faccia
        const auto prima_di = [&](double quota_) { return vicino(g, {cuore.x - w.x * PASSO * quota_, cuore.y - w.y * PASSO * quota_}); };
        for (int i = 15; i >= 0; --i) {
            const Vicino ieri = prima_di(i / 16.0);
            if (ieri.distanza >= d.raggio) continue;
            if (ieri.distanza <= 0.0) return;
            z = {d.raggio - std::max(0.0, d.raggio - (per(ieri.n, cuore) - per(ieri.n, ieri.punto))), ieri.n, ieri.punto};
            break;
        }
        c.nx = z.n.x;
        c.ny = z.n.y;
        c.piano = per(z.n, z.punto);
        c.attivo = true;
        c.fase = 0;
        c.base = c.picco = 0.0;
        c.arrivo = std::max(0.0, -per(w, z.n));
        for (int i = 0; i < SPIGOLI; ++i) c.punti[i] = PuntoUrto{}, c.punti[i].prima = prima[i];
    }
    // Finché il cuore è fuori la faccia lo segue; quando è dentro resta l'ultima, altrimenti salterebbe da un lato all'altro
    if (z.distanza > 0.0) {
        c.nx = z.n.x;
        c.ny = z.n.y;
        c.piano = per(z.n, z.punto);
    }
    const P2 punto = z.distanza > 0.0 ? z.punto : cuore;
    P2 n{c.nx, c.ny};
    const double dentro = d.raggio - (per(n, cuore) - c.piano);
    if (std::abs(n.x) > 0.99) n = gira(n, std::copysign(BOMBATURA, n.x) * std::clamp(2.0 * punto.y / t.larghezza, -1.0, 1.0));
    const P2 t_{-n.y, n.x};
    // Con le spalle a un guardrail l'oggetto non scappa: da quella parte è come se fosse piantato in terra
    const P2 dietro = gira({o.contro_x, o.contro_y}, -p.direzione);
    const bool stretto = per(n, dietro) < 0.0;
    if (stretto) {   // e non rimbalza: fra i due non c'è posto
        const double via = std::max(0.0, per(va, dietro));
        va = {va.x - via * dietro.x, va.y - via * dietro.y};
        o.vx -= via * o.contro_x;
        o.vy -= via * o.contro_y;
    }
    const P2 rel = relativa(punto), ra = punto, rb = meno(punto, centro);
    const double verso = -per(rel, n), lungo = per(rel, t_);
    const double im = d.fisso ? 0.0 : 1.0 / d.massa, ij = d.fisso ? 0.0 : im / giratore(o);
    const auto libero = [&](P2 e) { const double q = stretto ? per(e, dietro) : 0.0; return P2{e.x - q * dietro.x, e.y - q * dietro.y}; };
    const auto cedevole = [&](P2 e, P2 f) { return per(e, f) / v.massa_ + per(libero(e), libero(f)) * im + croce(ra, e) * croce(ra, f) / v.jz_ + croce(rb, e) * croce(rb, f) * ij; };
    const double cnn = cedevole(n, n);

    const Parte parti = parte(v.sagoma_, n, ra);
    const double auto_ = 2.0 * v.sagoma_.rigidezza * quota(parti.primo) * std::clamp(2.0 * d.raggio / t.larghezza, 0.35, 1.0);
    if (c.fase == 2) {
        c.base = std::min(c.base, dentro);
        if (verso > APPOGGIO) c.fase = 0, c.arrivo = verso, c.picco = 0.0;   // un colpo nuovo
    }
    double jn = 0.0;
    if (c.fase != 2) {   // anche mentre restituisce: se nel frattempo ha trovato un muro dietro, si va più a fondo
        const Spinta s = schiaccia(dentro - c.base, auto_, d);
        c.picco = std::max(c.picco, s.forza);
        jn = s.forza * PASSO;
        if (jn * cnn >= verso) c.fase = 1;
        const double resta = s.lamiera;
        segna(u, c.punti[parti.primo], parti.primo, resta * std::min(1.0, 2.0 * parti.quanto), s.forza * parti.quanto);
        segna(u, c.punti[parti.secondo], parti.secondo, resta * std::min(1.0, 2.0 * (1.0 - parti.quanto)), s.forza * (1.0 - parti.quanto));
        if (!d.fisso) o.schiacciato = std::max(o.schiacciato, std::min(d.cede, s.forza / d.rigidezza));
    }
    if (c.fase == 1) {   // torna indietro con una quota della velocità d'arrivo, senza spingere più di quanto ha spinto schiacciandosi
        const double via = restituzione(std::max(c.punti[parti.primo].lamiera, c.punti[parti.secondo].lamiera)) * c.arrivo;
        const double manca = std::max(0.0, verso + via) / cnn;
        jn = std::min(c.picco * PASSO, manca);
        if (jn == manca) {   // quel che è accartocciato resta così, il resto torna fuori
            const double lamiera = schiaccia(dentro - c.base, auto_, d).lamiera;
            c.fase = 2;
            c.base += (dentro - c.base) * accartocciata(lamiera) / std::max(lamiera, ELASTICO);
        }
    } else if (c.fase == 2) {   // appoggiato: l'auto lo spinge avanti e lo tiene fuori, senza scagliarlo
        const double x = dentro - c.base;
        jn = std::min(schiaccia(x, auto_, d).forza * PASSO, std::max(0.0, verso + std::min(APPOGGIO, 5.0 * x)) / cnn);
    }
    double jt = -std::copysign(std::min(STRISCIA * jn, std::abs(lungo) / cedevole(t_, t_)), lungo);
    const auto energia = [&] { return -jn * verso + jt * lungo + 0.5 * (jn * jn * cnn + jt * jt * cedevole(t_, t_)) + jn * jt * cedevole(n, t_); };
    const double senza = -jn * verso + 0.5 * jn * jn * cnn;
    if (energia() > std::max(0.0, senza)) jt = 0.0;   // l'attrito frena, non spinge
    const double lavoro = energia();

    const double forza = jn / PASSO;
    const P2 f{(jn * n.x + jt * t_.x) / PASSO, (jn * n.y + jt * t_.y) / PASSO};   // sull'oggetto; sull'auto l'opposto
    const double su = t.baricentro - std::min(0.50, o.in_piedi() ? 0.8 * d.altezza : 1.2 * d.raggio);
    v.colpisci({-f.x, -f.y, -croce(ra, f), -f.y * su, f.x * su}, PASSO);
    conta(u, forza, verso);
    u.energia += std::max(0.0, -lavoro);
    u.picco_g = std::max(u.picco_g, std::hypot(f.x, f.y) / v.massa_ / GRAVITA);
    if (forza > u.forza) {
        u.striscio = std::abs(lungo);
        u.spigolo = parti.quanto >= 0.5 ? parti.primo : parti.secondo;
    }
    u.forza += forza;
    c.forza = forza;
    c.striscio = std::abs(lungo);
    const P2 qui = gira(punto, p.direzione);
    c.x = p.x + qui.x;
    c.y = p.y + qui.y;
    if (d.fisso) return;

    const P2 fm = gira(libero(f), p.direzione);
    o.vx += fm.x * PASSO * im;
    o.vy += fm.y * PASSO * im;
    o.giro += croce(rb, f) * PASSO * ij;
    c.sx += fm.x * PASSO * im;
    c.sy += fm.y * PASSO * im;
    if (o.in_piedi() && std::hypot(c.sx, c.sy) > ROVESCIA) {
        o.asse = std::atan2(c.sy, c.sx);   // cade in avanti
        o.cade = std::clamp(0.56 * std::hypot(c.sx, c.sy), 3.0, 12.0);
        o.caduta = 1e-6;
    }
}

}  // namespace octane
