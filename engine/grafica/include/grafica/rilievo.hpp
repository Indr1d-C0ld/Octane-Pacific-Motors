#pragma once
// Il terreno attorno a una strada di montagna: una quota ogni metro, con la strada scavata nel pendio, la roccia a monte e il vuoto a valle. Si dipinge
// colonna per colonna, da vicino a lontano, come facevano gli elicotteri del 1992: ogni punto dello schermo sa su quale metro di terra cade.

#include <cstdint>
#include <functional>
#include <vector>

#include "grafica/percorso.hpp"

namespace octane {

class Rilievo {
public:
    enum Suolo : std::uint8_t { bosco, prato, ghiaione, roccia };
    struct Cella { float z = 0, s = 0, d = LONTANO; std::uint8_t suolo = bosco, luce = 1; std::uint16_t strada = 0; };   // s e d valgono solo vicino alla strada
    static constexpr float LONTANO = 99.0f, VICINO = 15.0f;

    // Che cosa c'è di fianco alla strada, metro per metro e lato per lato
    struct Fianco {
        float monte = 0;                                     // da -1, il vuoto, a 1, il pendio che sale
        float parete = 0, salto = 0;                         // m: quanto è alta la roccia, quanto si scende subito oltre il ciglio
        float largo = 0;                                     // m dall'asse: dove finisce il piano
    };
    struct Piazzola { float s, mezza, largo; };              // dove la strada si allarga: per la gente, le auto ferme, il panorama

    Rilievo(const Percorso& p, std::uint32_t seme, float monte, const std::vector<Piazzola>& piazzole);

    // Una terra modellata a mano: `forma` riceve ogni metro quadro entro `margine` dalla strada, con il suo posto lungo e di traverso, e gli dà quota, suolo e luce
    using Forma = std::function<void(Cella& c, float x, float y, float s, float d)>;
    Rilievo(const Percorso& p, float margine, const Forma& forma);

    // Fuori dalla griglia non c'è niente: là si vede il fondale
    bool dentro(float x, float y) const { return x >= x0_ && y >= y0_ && x < x1_ && y < y1_; }
    Cella in(float x, float y) const {
        const float fx = x - x0_, fy = y - y0_;
        const auto ix = static_cast<std::size_t>(fx), iy = static_cast<std::size_t>(fy);
        const float tx = fx - static_cast<float>(ix), ty = fy - static_cast<float>(iy);
        const Cella *a = &celle_[iy * larga_ + ix], *b = a + larga_;
        const auto misto = [&](float q, float w, float e, float r) { const float g = q + (w - q) * tx, h = e + (r - e) * tx; return g + (h - g) * ty; };
        Cella c = (ty < 0.5f ? a : b)[tx < 0.5f ? 0 : 1];
        c.z = misto(a[0].z, a[1].z, b[0].z, b[1].z);
        if (a[0].d < LONTANO && a[1].d < LONTANO && b[0].d < LONTANO && b[1].d < LONTANO) c.d = misto(a[0].d, a[1].d, b[0].d, b[1].d), c.s = misto(a[0].s, a[1].s, b[0].s, b[1].s);
        else c.d = LONTANO;
        return c;
    }
    // Solo la quota, la stessa che dà in(): a chi dipinge, quasi sempre basta per sapere che lì non si vede niente
    float altezza(float x, float y) const {
        const float fx = x - x0_, fy = y - y0_;
        const auto ix = static_cast<std::size_t>(fx), iy = static_cast<std::size_t>(fy);
        const float tx = fx - static_cast<float>(ix), ty = fy - static_cast<float>(iy);
        const float *a = &quote_[iy * larga_ + ix], *b = a + larga_;
        const float g = a[0] + (a[1] - a[0]) * tx, h = b[0] + (b[1] - b[0]) * tx;
        return g + (h - g) * ty;
    }
    float quota(float x, float y) const { return dentro(x, y) ? altezza(x, y) : -1e4f; }
    float distanza(float x, float y) const;                  // dalla strada più vicina, m
    const Fianco& fianco(float s, bool sinistra) const;
    float x0() const { return x0_; }
    float y0() const { return y0_; }
    float x1() const { return x1_; }
    float y1() const { return y1_; }

private:
    std::vector<Cella> celle_;
    std::vector<float> quote_;                               // le stesse z delle celle, strette una all'altra
    std::vector<float> lontana_;                             // distanza dalla strada, ogni 4 m
    std::size_t larga_ = 0, alta_ = 0, rada_ = 0;
    float x0_ = 0, y0_ = 0, x1_ = 0, y1_ = 0;
    std::vector<Fianco> fianchi_[2];                         // destra, sinistra
};

}  // namespace octane
