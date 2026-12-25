#include "grafica/terreno.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace octane {

void striscia(std::uint8_t* r, const Rettangolo& c, float a, float b, std::uint8_t col) {
    if (a > b) std::swap(a, b);
    const int x0 = std::max(c.x, static_cast<int>(std::lround(std::max(a, -1e6f)))), x1 = std::min(c.x + c.w, static_cast<int>(std::lround(std::min(b, 1e6f))));
    if (x1 > x0) std::fill(r + x0, r + x1, col);
}

Tinte velate(const Palette& pal, const std::array<float, 3>& lume, const std::array<float, 3>& aria, float velo, float grigio) {
    Tinte t = tinte_uguali();
    for (int i = 16; i < 256; ++i) {
        if (i / 16 >= VERNICE_A && i / 16 <= VERNICE_C) continue;
        const Rgb c = pal.rgb(i);
        std::array<float, 3> v{};
        const float medio = 0.30f * static_cast<float>(c[0]) + 0.59f * static_cast<float>(c[1]) + 0.11f * static_cast<float>(c[2]);
        for (std::size_t q = 0; q < 3; ++q) v[q] = mescola(std::min(255.0f, mescola(static_cast<float>(c[q]), medio, grigio) * lume[q]), aria[q], velo);
        float vicino = 1e18f;
        for (int j = 16; j < 256; ++j) {
            if (j / 16 >= VERNICE_A && j / 16 <= VERNICE_C) continue;
            const Rgb w = pal.rgb(j);
            const float dr = v[0] - static_cast<float>(w[0]), dg = v[1] - static_cast<float>(w[1]), db = v[2] - static_cast<float>(w[2]), e = 0.35f * dr * dr + 0.5f * dg * dg + 0.25f * db * db;
            if (e < vicino) vicino = e, t[static_cast<std::size_t>(i)] = static_cast<std::uint8_t>(j);
        }
    }
    return t;
}

void stendi_fondale(Tela& t, const Immagine& f, const Sguardo& g, float sole, bool sotto) {
    const int oriz = static_cast<int>(std::lround(g.orizzonte)), W = f.w;
    const float az = std::remainder(g.dir - sole, 2 * std::numbers::pi_v<float>);
    const int da = ((W / 2 - static_cast<int>(std::lround(az * g.focale)) + g.campo.x - static_cast<int>(g.cx)) % W + W) % W;
    const int y0 = sotto ? std::max(oriz, g.campo.y) : g.campo.y, y1 = sotto ? g.campo.y + g.campo.h : std::min(oriz, g.campo.y + g.campo.h);
    for (int y = y0; y < y1; ++y) {
        const std::uint8_t* q = f.riga(sotto ? std::min(f.h - 1, y - oriz) : std::max(0, f.h - (oriz - y)));
        for (int x = 0, c = da; x < g.campo.w; c = 0) {      // il giro ricomincia da capo
            const int n = std::min(W - c, g.campo.w - x);
            std::copy_n(q + c, n, t.riga(y) + g.campo.x + x), x += n;
        }
    }
}

}  // namespace octane
