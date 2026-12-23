#include "nucleo/scontro.hpp"

#include <algorithm>
#include <cmath>
#include <limits>

#include "lamiera.hpp"

namespace octane {

namespace {

constexpr double ATTRITO = 0.45;       // lamiera su lamiera
constexpr double ALTEZZA = 0.50;       // m, i paraurti
constexpr double RIPRESA = 0.05;       // s senza spinta dopo i quali si guarda di nuovo quale faccia tocca
constexpr double RESA_MASSIMA = 0.2025;   // 0,45 al quadrato: l'energia che una lamiera può restituire

struct P2 {
    double x = 0.0, y = 0.0;
};
double per(P2 a, P2 b) { return a.x * b.x + a.y * b.y; }
double croce(P2 a, P2 b) { return a.x * b.y - a.y * b.x; }
P2 meno(P2 a, P2 b) { return {a.x - b.x, a.y - b.y}; }

struct Poligono {
    std::array<P2, 2 * SPIGOLI + 2> p{};
    int n = 0;
    void metti(P2 q) {
        if (n < static_cast<int>(p.size())) p[n++] = q;
    }
};

// Contorno convesso, antiorario, della sagoma ammaccata
Poligono contorno(const Sagoma& s, const std::array<double, SPIGOLI>& ammaccatura, const PostoAuto& posto, P2 origine) {
    std::array<P2, SPIGOLI> q;
    const double c = std::cos(posto.direzione), sn = std::sin(posto.direzione);
    for (int i = 0; i < SPIGOLI; ++i) {
        const bool punta = i <= MUSO_D || i >= CODA_S;
        const double x = s.x[i] - (punta ? std::copysign(ammaccatura[i], s.x[i]) : 0.0), y = s.y[i] - (punta ? 0.0 : std::copysign(ammaccatura[i], s.y[i]));
        q[i] = {posto.x - origine.x + c * x - sn * y, posto.y - origine.y + sn * x + c * y};
    }
    std::sort(q.begin(), q.end(), [](P2 a, P2 b) { return a.x < b.x || (a.x == b.x && a.y < b.y); });
    Poligono r;
    const auto aggiungi = [&](P2 v, int base) {
        while (r.n >= base + 2 && croce(meno(r.p[r.n - 1], r.p[r.n - 2]), meno(v, r.p[r.n - 1])) <= 0.0) --r.n;
        r.metti(v);
    };
    for (int i = 0; i < SPIGOLI; ++i) aggiungi(q[i], 0);
    const int base = r.n - 1;
    for (int i = SPIGOLI - 2; i >= 0; --i) aggiungi(q[i], base);
    --r.n;   // l'ultimo è il primo
    return r;
}

// La faccia di a meno affondata in b. Affondamento negativo: le sagome sono separate
struct Faccia {
    double affondamento = std::numeric_limits<double>::infinity();
    P2 n;
};
Faccia faccia(const Poligono& a, const Poligono& b) {
    Faccia f;
    for (int i = 0; i < a.n; ++i) {
        const P2 e = meno(a.p[(i + 1) % a.n], a.p[i]);
        const double l = std::hypot(e.x, e.y);
        if (l < 1e-9) continue;
        const P2 n{e.y / l, -e.x / l};
        double entra = -std::numeric_limits<double>::infinity();
        for (int k = 0; k < b.n; ++k) entra = std::max(entra, -per(n, meno(b.p[k], a.p[i])));
        if (entra < f.affondamento) f = {entra, n};
    }
    return f;
}

Poligono comune(Poligono a, const Poligono& b) {
    for (int i = 0; i < b.n && a.n > 0; ++i) {
        const P2 o = b.p[i], e = meno(b.p[(i + 1) % b.n], o);
        Poligono r;
        for (int k = 0; k < a.n; ++k) {
            const P2 p = a.p[k], q = a.p[(k + 1) % a.n];
            const double dp = croce(e, meno(p, o)), dq = croce(e, meno(q, o));
            if (dp >= 0.0) r.metti(p);
            if ((dp > 0.0 && dq < 0.0) || (dp < 0.0 && dq > 0.0)) {
                const double t = dp / (dp - dq);
                r.metti({p.x + t * (q.x - p.x), p.y + t * (q.y - p.y)});
            }
        }
        a = r;
    }
    return a;
}

// Come la spinta si divide fra i due spigoli della parte colpita
struct Parte {
    int primo = MUSO_S, secondo = MUSO_D;
    double quanto = 0.5;   // del primo
};
Parte parte(const Sagoma& s, P2 n, P2 p) {
    Parte r;
    if (std::abs(n.x) > std::abs(n.y) - 1e-6) {   // gli angoli smussati sono a 45 gradi: contano come muso o coda
        r.primo = n.x > 0.0 ? MUSO_S : CODA_S;
        r.secondo = r.primo + 1;
        r.quanto = (p.y - s.y[r.secondo]) / (s.y[r.primo] - s.y[r.secondo]);
    } else {
        r.primo = n.y > 0.0 ? FIANCO_AS : FIANCO_AD;
        r.secondo = r.primo + 2;
        r.quanto = (p.x - s.x[r.secondo]) / (s.x[r.primo] - s.x[r.secondo]);
    }
    r.quanto = std::clamp(r.quanto, 0.0, 1.0);
    return r;
}

P2 gira(P2 v, double angolo) {
    const double c = std::cos(angolo), s = std::sin(angolo);
    return {c * v.x - s * v.y, s * v.x + c * v.y};
}

}  // namespace

void scontra(Veicolo& a, const PostoAuto& pa, Veicolo& b, const PostoAuto& pb, ContattoAuto& c) {
    c.forza = c.striscio = 0.0;
    const Sagoma &sa = a.sagoma_, &sb = b.sagoma_;
    const DatiTelaio &ta = a.s_.telaio, &tb = b.s_.telaio;
    if (std::hypot(pb.x - pa.x, pb.y - pa.y) > ta.lunghezza + tb.lunghezza) {
        c = {};
        return;
    }
    // Tutto riferito al baricentro di a, così i numeri restano piccoli. La sagoma è quella che c'era quando si sono toccate
    const P2 origine{pa.x, pa.y}, cb{pb.x - pa.x, pb.y - pa.y};
    std::array<double, SPIGOLI> prima_a = a.st_.urto.ammaccatura, prima_b = b.st_.urto.ammaccatura;
    if (c.attivo && c.scarica <= RIPRESA)
        for (int i = 0; i < SPIGOLI; ++i) {
            prima_a[i] = c.punti_a[i].prima;
            prima_b[i] = c.punti_b[i].prima;
        }
    const Poligono ga = contorno(sa, prima_a, pa, origine), gb = contorno(sb, prima_b, pb, origine), insieme = comune(ga, gb);
    double area = 0.0;
    P2 punto;
    for (int i = 0; i < insieme.n; ++i) {
        const P2 p = insieme.p[i], q = insieme.p[(i + 1) % insieme.n];
        const double w = croce(p, q);
        area += w;
        punto.x += (p.x + q.x) * w;
        punto.y += (p.y + q.y) * w;
    }
    if (insieme.n < 3 || area < 1e-9) {
        c = {};
        return;
    }
    punto = {punto.x / (3.0 * area), punto.y / (3.0 * area)};

    // Velocità del punto sulle due auto
    const P2 ra = punto, rb = meno(punto, cb);
    const P2 va = gira({a.st_.u, a.st_.v}, pa.direzione), vb = gira({b.st_.u, b.st_.v}, pb.direzione);
    const P2 rel{vb.x - b.st_.r * rb.y - va.x + a.st_.r * ra.y, vb.y + b.st_.r * rb.x - va.y - a.st_.r * ra.x};

    // La faccia colpita si sceglie al primo tocco e non cambia mentre la lamiera spinge
    P2 n;
    const bool nuovo = !c.attivo, riprende = c.attivo && c.scarica > RIPRESA;
    if (nuovo || riprende) {
        const Faccia fa = faccia(ga, gb), fb = faccia(gb, ga);
        const bool di_a = fa.affondamento <= fb.affondamento;
        n = di_a ? fa.n : P2{-fb.n.x, -fb.n.y};
        const double entra = std::min(fa.affondamento, fb.affondamento);
        if (nuovo && (entra <= 0.0 || entra > INGRESSO + std::hypot(rel.x, rel.y) * PASSO)) return;   // già sovrapposte: si lasciano separare
        c = {};
        c.attivo = true;
        c.faccia_a = di_a;
        const P2 l = gira(n, -(di_a ? pa.direzione : pb.direzione));
        c.nx = l.x;
        c.ny = l.y;
        for (int i = 0; i < SPIGOLI; ++i) {
            c.punti_a[i].prima = prima_a[i];
            c.punti_b[i].prima = prima_b[i];
        }
    } else {
        n = gira({c.nx, c.ny}, c.faccia_a ? pa.direzione : pb.direzione);
    }
    // Profondità media della sola zona dove si toccano: gli spigoli lontani non c'entrano
    const P2 t{-n.y, n.x};
    double basso = std::numeric_limits<double>::infinity(), alto = -basso;
    for (int i = 0; i < insieme.n; ++i) {
        basso = std::min(basso, per(t, insieme.p[i]));
        alto = std::max(alto, per(t, insieme.p[i]));
    }
    const double largo = alto - basso, dentro = 0.5 * area / largo;

    // Le due lamiere in serie, tanto più rigide quanto più è larga la parte che si tocca
    const P2 na = gira(n, -pa.direzione), nb = gira({-n.x, -n.y}, -pb.direzione), la = gira(ra, -pa.direzione), lb = gira(rb, -pb.direzione);
    const Parte za = parte(sa, na, la), zb = parte(sb, nb, lb);
    const double ka = 2.0 * sa.rigidezza * quota(za.primo) * std::clamp(largo / ta.larghezza, 0.25, 1.0);
    const double kb = 2.0 * sb.rigidezza * quota(zb.primo) * std::clamp(largo / tb.larghezza, 0.25, 1.0);
    const double k = ka * kb / (ka + kb), qa = k / ka, qb = k / kb;
    if (riprende) {   // quel che resta è lamiera già piegata: è scarica adesso, ma ricomincia a spingere appena si va più a fondo
        c.ritorno = restituzione(0.0);
        c.massima = dentro / (1.0 - c.ritorno * c.ritorno);
        for (int i = 0; i < SPIGOLI; ++i) {
            c.punti_a[i].lamiera = c.massima * qa;
            c.punti_b[i].lamiera = c.massima * qb;
        }
    }
    double forza = 0.0;
    if (dentro >= c.massima) {
        c.massima = dentro;
        c.ritorno = restituzione(dentro * std::max(qa, qb));
        forza = k * dentro;
    } else {
        const double e2 = c.ritorno * c.ritorno;
        forza = std::max(0.0, k / e2 * (dentro - c.massima * (1.0 - e2)));
    }

    // Impulso del passo, con l'attrito che al più ferma lo striscio
    const auto cedevole = [&](P2 d, P2 g) {   // quanto cambia la velocità relativa lungo d per un impulso unitario lungo g
        return per(d, g) * (1.0 / a.massa_ + 1.0 / b.massa_) + croce(ra, d) * croce(ra, g) / a.jz_ + croce(rb, d) * croce(rb, g) / b.jz_;
    };
    const double verso = -per(rel, n), lungo = per(rel, t);
    double jn = forza * PASSO;
    double jt = -std::copysign(std::min(ATTRITO * jn * std::abs(lungo) / (std::abs(lungo) + 0.5), std::abs(lungo) / cedevole(t, t)), lungo);
    const auto energia = [&] {   // quella che la spinta aggiunge alle due auto: negativa finché schiaccia
        return -jn * verso + jt * lungo + 0.5 * (jn * jn * cedevole(n, n) + jt * jt * cedevole(t, t)) + jn * jt * cedevole(n, t);
    };
    double lavoro = energia();
    if (lavoro > 0.0 && c.resa + lavoro > RESA_MASSIMA * c.assorbita) {   // la lamiera non rende più di quel che ha preso: al più ferma
        jn = std::min(jn, std::max(0.0, verso) / cedevole(n, n));
        jt = 0.0;
        forza = jn / PASSO;
        lavoro = energia();
    }
    (lavoro > 0.0 ? c.resa : c.assorbita) += std::abs(lavoro);
    c.scarica = forza > 0.0 ? 0.0 : c.scarica + PASSO;
    c.forza = forza;
    c.striscio = std::abs(lungo);
    c.x = punto.x + origine.x;
    c.y = punto.y + origine.y;

    const P2 spinta{(jn * n.x + jt * t.x) / PASSO, (jn * n.y + jt * t.y) / PASSO};   // su b; su a l'opposto
    const auto applica = [&](Veicolo& v, P2 f, P2 l, const Parte& z, double q, std::array<PuntoUrto, SPIGOLI>& punti) {
        StatoUrto& u = v.st_.urto;
        const double su = v.s_.telaio.baricentro - ALTEZZA;
        v.colpisci({f.x, f.y, l.x * f.y - l.y * f.x, f.y * su, -f.x * su}, PASSO);
        conta(u, forza, verso);
        const double lamiera = c.massima * q;
        segna(u, punti[z.primo], z.primo, lamiera * std::min(1.0, 2.0 * z.quanto), forza * z.quanto);
        segna(u, punti[z.secondo], z.secondo, lamiera * std::min(1.0, 2.0 * (1.0 - z.quanto)), forza * (1.0 - z.quanto));
        u.energia += std::max(0.0, -lavoro) * q;
        u.picco_g = std::max(u.picco_g, std::hypot(f.x, f.y) / v.massa_ / GRAVITA);
        if (forza > u.forza) {
            u.striscio = std::abs(lungo);
            u.spigolo = z.quanto >= 0.5 ? z.primo : z.secondo;
        }
        u.forza += forza;
    };
    applica(a, gira({-spinta.x, -spinta.y}, -pa.direzione), la, za, qa, c.punti_a);
    applica(b, gira(spinta, -pb.direzione), lb, zb, qb, c.punti_b);
}

}  // namespace octane
