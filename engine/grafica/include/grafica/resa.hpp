#pragma once
// Il disegno in tre dimensioni dentro la tavolozza. Ogni pixel riceve una rampa, un tono (0..15, con la virgola) e una profondità: i colori
// arrivano solo alla fine, quando il tratto li riduce a campiture piatte unite da una scacchiera e l'inchiostro contorna gli oggetti.
// È la mano di Street Rod I e II (docs/02_STILE.md), non una sfumatura.
// Il quadro si disegna a fasce orizzontali, una per filo: il risultato non dipende da quanti fili lavorano.

#include <cstdint>
#include <functional>
#include <vector>

#include "grafica/mate3.hpp"
#include "grafica/palette.hpp"
#include "grafica/tela.hpp"

namespace octane {

struct Camera {
    V3 pos;
    Giro r;                 // assi: destra, su, avanti
    float focale = 900.0f;  // pixel
    float cx = 480.0f, cy = 270.0f;                      // dove cade lo sguardo: può non essere il centro
    float w = LARGHEZZA_TELA, h = ALTEZZA_TELA;          // il quadro, per scartare ciò che resta fuori

    static Camera guarda(V3 da, V3 verso, float focale);
    V3 vista(V3 p) const { return r.inverso(p - pos); }                                          // x destra, y su, z avanti
    V3 raggio(float x, float y) const { return r * V3{(x - cx) / focale, (cy - y) / focale, 1.0f}; }   // non unitario
};

struct Vertice { V3 p, n; float u = 0, v = 0; };
struct Faccia { std::uint32_t a, b, c; std::uint8_t materiale; };
struct Maglia {
    std::vector<Vertice> vertici;
    std::vector<Faccia> facce;
    void aggiungi(const Maglia& m, const Posa& p);
};

// Una maglia già portata davanti alla camera
struct MagliaVista {
    struct Punto { V3 v; float sx, sy, iz; };
    const Maglia* m = nullptr;
    float cx = 0, cy = 0;
    std::vector<Punto> punti;
    void prepara(const Maglia& maglia, const Posa& posa, const Camera& c);
};

struct Frammento {
    V3 p, n;                // nel riferimento della maglia; la normale non è unitaria
    float u, v;
    float z;                // m davanti alla camera
    float px;               // m coperti da un pixel a quella distanza
    int x, y;
    bool retro;             // si vede la faccia interna
    std::uint8_t materiale;
};

struct Esito {
    std::uint8_t rampa = 0;
    float tono = 0.0f;
    enum Tipo : std::uint8_t { pieno, vuoto, vetro } tipo = pieno;
};

struct Fascia { int y0, y1; };

class Quadro {
public:
    Quadro(int w = LARGHEZZA_TELA, int h = ALTEZZA_TELA);
    int larghezza() const { return w_; }
    int altezza() const { return h_; }
    void pulisci(Fascia f);
    // I pixel accesi nella maschera (uno per pixel del quadro) sono già coperti da un disegno in primo piano: non si calcolano. nullptr la toglie
    void copri(const std::uint8_t* maschera) { maschera_ = maschera; }

    void scrivi(int x, int y, float iz, std::uint8_t rampa, float tono, std::uint8_t oggetto) {
        const auto k = static_cast<std::size_t>(y) * w_ + x;
        if (iz <= iz_[k]) return;
        iz_[k] = iz, rampa_[k] = rampa, tono_[k] = tono, oggetto_[k] = oggetto;
    }
    float iz(int x, int y) const { return iz_[static_cast<std::size_t>(y) * w_ + x]; }

    // S: Esito(const Frammento&). `doppia`: disegna anche le facce viste da dietro.
    template <class S>
    void disegna(const MagliaVista& mv, Fascia f, float focale, std::uint8_t oggetto, bool doppia, S&& ombra);

    // Dai toni alla tela. `velo` dice quanta foschia c'è a una certa distanza, 0..1.
    template <class Velo>
    void risolvi(Tela& t, Fascia f, const Foschia& foschia, Velo&& velo) const;

private:
    template <class S>
    void triangolo(const Vertice* const v[3], const MagliaVista::Punto p[3], Fascia f, float focale, std::uint8_t oggetto, std::uint8_t materiale, bool retro, S& ombra);

    int w_, h_;
    std::vector<float> iz_, tono_, iz_vetro_, tono_vetro_;
    std::vector<std::uint8_t> rampa_, oggetto_;
    const std::uint8_t* maschera_ = nullptr;
    static constexpr float COPERTO = 1e8f;
};

// Esegue f sulle fasce del quadro con tutti i fili disponibili
void a_fasce(int altezza, const std::function<void(Fascia)>& f);
void in_parallelo(int n, const std::function<void(int)>& f);   // f(0) … f(n-1), in un ordine qualunque; mai una dentro l'altra

inline constexpr float BAYER[4][4] = {{-0.46875f, 0.03125f, -0.34375f, 0.15625f}, {0.28125f, -0.21875f, 0.40625f, -0.09375f},
                                      {-0.28125f, 0.21875f, -0.40625f, 0.09375f}, {0.46875f, -0.03125f, 0.34375f, -0.15625f}};
inline float retino(int x, int y) { return BAYER[y & 3][x & 3]; }

// Il tratto: campiture larghe due toni. Fra l'una e l'altra un pixel su quattro, poi la scacchiera, poi tre su quattro: come a mano
inline int tratto(float tono, int x, int y) {
    const float q = tono * 0.5f;
    const int b = basso(q);
    const float r = q - static_cast<float>(b);
    const int su = r < 0.32f ? 0 : r < 0.42f ? ((x | y) & 1) == 0 : r < 0.58f ? (x + y) & 1 : r < 0.68f ? ((x | y) & 1) != 0 : 1;
    return std::clamp(2 * (b + su), 0, 15);
}

// ---------------------------------------------------------------------------------------------------------------------------------------

template <class S>
void Quadro::disegna(const MagliaVista& mv, Fascia f, float focale, std::uint8_t oggetto, bool doppia, S&& ombra) {
    constexpr float VICINO = 0.12f;
    for (const Faccia& fa : mv.m->facce) {
        const MagliaVista::Punto* q[3] = {&mv.punti[fa.a], &mv.punti[fa.b], &mv.punti[fa.c]};
        const bool d0 = q[0]->v.z > VICINO, d1 = q[1]->v.z > VICINO, d2 = q[2]->v.z > VICINO;
        if (!d0 && !d1 && !d2) continue;
        const bool davanti = d0 && d1 && d2;
        if (davanti && (std::max({q[0]->sy, q[1]->sy, q[2]->sy}) < static_cast<float>(f.y0) || std::min({q[0]->sy, q[1]->sy, q[2]->sy}) > static_cast<float>(f.y1))) continue;
        const V3 norm = vettore(q[1]->v - q[0]->v, q[2]->v - q[0]->v);
        const bool retro = punto(norm, q[0]->v) < 0;   // il riferimento della camera è sinistrorso: il verso si legge al contrario
        if (retro && !doppia) continue;
        const Vertice* v[3] = {&mv.m->vertici[fa.a], &mv.m->vertici[fa.b], &mv.m->vertici[fa.c]};
        if (davanti) {
            const MagliaVista::Punto p[3] = {*q[0], *q[1], *q[2]};
            triangolo(v, p, f, focale, oggetto, fa.materiale, retro, ombra);
            continue;
        }
        Vertice nv[4];   // taglio sul piano vicino
        MagliaVista::Punto np[4];
        int n = 0;
        for (int i = 0; i < 3; ++i) {
            const int j = (i + 1) % 3;
            const bool a = q[i]->v.z > VICINO, b = q[j]->v.z > VICINO;
            if (a) nv[n] = *v[i], np[n++] = *q[i];
            if (a != b) {
                const float t = (VICINO - q[i]->v.z) / (q[j]->v.z - q[i]->v.z);
                nv[n] = {mescola(v[i]->p, v[j]->p, t), mescola(v[i]->n, v[j]->n, t), mescola(v[i]->u, v[j]->u, t), mescola(v[i]->v, v[j]->v, t)};
                const V3 c = mescola(q[i]->v, q[j]->v, t);
                np[n++] = {c, mv.cx + focale * c.x / c.z, mv.cy - focale * c.y / c.z, 1.0f / c.z};
            }
        }
        for (int i = 1; i + 1 < n; ++i) {
            const Vertice* tv[3] = {&nv[0], &nv[i], &nv[i + 1]};
            const MagliaVista::Punto tp[3] = {np[0], np[i], np[i + 1]};
            triangolo(tv, tp, f, focale, oggetto, fa.materiale, retro, ombra);
        }
    }
}

template <class S>
void Quadro::triangolo(const Vertice* const v[3], const MagliaVista::Punto p[3], Fascia f, float focale, std::uint8_t oggetto, std::uint8_t materiale, bool retro,
                       S& ombra) {
    const float x0 = p[0].sx, y0 = p[0].sy, x1 = p[1].sx - x0, y1 = p[1].sy - y0, x2 = p[2].sx - x0, y2 = p[2].sy - y0;
    const float det = x1 * y2 - x2 * y1;
    if (std::abs(det) < 1e-7f) return;
    const float inv = 1.0f / det;
    const float alto = std::min({p[0].sy, p[1].sy, p[2].sy}), fondo = std::max({p[0].sy, p[1].sy, p[2].sy});
    const int ya = std::max(f.y0, static_cast<int>(std::ceil(alto - 0.5f))), yb = std::min(f.y1, static_cast<int>(std::ceil(fondo - 0.5f)));
    const float iz0 = p[0].iz, dz1 = p[1].iz - iz0, dz2 = p[2].iz - iz0;
    for (int y = ya; y < yb; ++y) {
        const float cy = static_cast<float>(y) + 0.5f;
        float sx = 1e9f, dx = -1e9f;
        for (int i = 0; i < 3; ++i) {
            const auto &a = p[i], &b = p[(i + 1) % 3];
            if ((a.sy <= cy) == (b.sy <= cy)) continue;
            const float x = a.sx + (b.sx - a.sx) * (cy - a.sy) / (b.sy - a.sy);
            sx = std::min(sx, x), dx = std::max(dx, x);
        }
        if (dx <= sx) continue;
        const int xa = std::max(0, static_cast<int>(std::ceil(std::max(sx, -4.0f) - 0.5f)));
        const int xb = std::min(w_, static_cast<int>(std::ceil(std::min(dx, static_cast<float>(w_) + 4.0f) - 0.5f)));
        for (int x = xa; x < xb; ++x) {
            const float rx = static_cast<float>(x) + 0.5f - x0, ry = cy - y0;
            const float b1 = (rx * y2 - x2 * ry) * inv, b2 = (x1 * ry - rx * y1) * inv;
            const float iz = iz0 + dz1 * b1 + dz2 * b2;
            const auto k = static_cast<std::size_t>(y) * w_ + x;
            if (iz <= iz_[k]) continue;
            const float z = 1.0f / iz, k1 = b1 * p[1].iz * z, k2 = b2 * p[2].iz * z, k0 = 1.0f - k1 - k2;
            Frammento fr{v[0]->p * k0 + v[1]->p * k1 + v[2]->p * k2, v[0]->n * k0 + v[1]->n * k1 + v[2]->n * k2, v[0]->u * k0 + v[1]->u * k1 + v[2]->u * k2,
                         v[0]->v * k0 + v[1]->v * k1 + v[2]->v * k2, z, z / focale, x, y, retro, materiale};
            const Esito e = ombra(fr);
            if (e.tipo == Esito::pieno) {
                iz_[k] = iz, rampa_[k] = e.rampa, tono_[k] = e.tono, oggetto_[k] = oggetto;
            } else if (e.tipo == Esito::vetro && iz > iz_vetro_[k]) {
                iz_vetro_[k] = iz, tono_vetro_[k] = e.tono;
            }
        }
    }
}

template <class Velo>
void Quadro::risolvi(Tela& t, Fascia f, const Foschia& foschia, Velo&& velo) const {
    for (int y = f.y0; y < f.y1; ++y) {
        std::uint8_t* riga = t.riga(y);
        for (int x = 0; x < w_; ++x) {
            const auto k = static_cast<std::size_t>(y) * w_ + x;
            const float iz = iz_[k];
            if (iz >= COPERTO) continue;
            std::uint8_t ra = rampa_[k];
            float to = tono_[k];
            if (oggetto_[k] != 0 && iz > 0.006f) {   // l'inchiostro attorno a ogni oggetto, finché è abbastanza vicino da reggerlo
                const auto dietro = [&](int xx, int yy) {
                    if (xx < 0 || yy < 0 || xx >= w_ || yy >= h_) return false;
                    const auto j = static_cast<std::size_t>(yy) * w_ + xx;
                    return oggetto_[j] != oggetto_[k] && iz_[j] < iz;
                };
                if (dietro(x - 1, y) || dietro(x + 1, y) || dietro(x, y - 1) || dietro(x, y + 1)) to = 0.0f;
            }
            if (iz_vetro_[k] > iz) ra = VETRO, to = tono_vetro_[k];
            const auto indice = static_cast<std::uint8_t>(ra * 16 + (ra == LUCI || ra == SISTEMA ? std::clamp(basso(to + 0.5f), 0, 15) : tratto(to, x, y)));
            const int lv = iz <= 0.0f ? 0 : std::clamp(basso(velo(1.0f / iz) * (Foschia::LIVELLI - 1) + 0.5f), 0, Foschia::LIVELLI - 1);
            riga[x] = lv == 0 ? indice : foschia(lv, indice);
        }
    }
}

}  // namespace octane
