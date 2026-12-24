#include "nucleo/scontro.hpp"

#include <algorithm>
#include <cmath>
#include <limits>

#include "piano.hpp"

namespace octane {

namespace {

constexpr double ATTRITO = 0.45;       // lamiera su lamiera
constexpr double ALTEZZA = 0.50;       // m, i paraurti
constexpr double RIPRESA = 0.05;       // s senza spinta dopo i quali si guarda di nuovo quale faccia tocca
constexpr double RESA_MASSIMA = 0.2025;   // 0,45 al quadrato: l'energia che una lamiera può restituire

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
