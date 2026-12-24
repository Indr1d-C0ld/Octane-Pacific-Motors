#pragma once
// Geometria in pianta degli urti fra auto e fra un'auto e un oggetto: sagome convesse e facce colpite

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>

#include "lamiera.hpp"
#include "nucleo/scontro.hpp"

namespace octane {

struct P2 {
    double x = 0.0, y = 0.0;
};
inline double per(P2 a, P2 b) { return a.x * b.x + a.y * b.y; }
inline double croce(P2 a, P2 b) { return a.x * b.y - a.y * b.x; }
inline P2 meno(P2 a, P2 b) { return {a.x - b.x, a.y - b.y}; }

struct Poligono {
    std::array<P2, 2 * SPIGOLI + 2> p{};
    int n = 0;
    void metti(P2 q) {
        if (n < static_cast<int>(p.size())) p[n++] = q;
    }
};

// Contorno convesso, antiorario, della sagoma ammaccata
inline Poligono contorno(const Sagoma& s, const std::array<double, SPIGOLI>& ammaccatura, const PostoAuto& posto, P2 origine) {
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
inline Faccia faccia(const Poligono& a, const Poligono& b) {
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

inline Poligono comune(Poligono a, const Poligono& b) {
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
inline Parte parte(const Sagoma& s, P2 n, P2 p) {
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

inline P2 gira(P2 v, double angolo) {
    const double c = std::cos(angolo), s = std::sin(angolo);
    return {c * v.x - s * v.y, s * v.x + c * v.y};
}

}  // namespace octane
