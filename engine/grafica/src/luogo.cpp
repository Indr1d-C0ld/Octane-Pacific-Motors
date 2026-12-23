#include "grafica/luogo.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace octane {

void striscia(std::uint8_t* r, const Rettangolo& c, float a, float b, std::uint8_t col) {
    if (a > b) std::swap(a, b);
    const int x0 = std::max(c.x, static_cast<int>(std::lround(std::max(a, -1e6f)))), x1 = std::min(c.x + c.w, static_cast<int>(std::lround(std::min(b, 1e6f))));
    if (x1 > x0) std::fill(r + x0, r + x1, col);
}

void stendi_fondale(Tela& t, const Immagine& f, const Sguardo& g, float sole) {
    const int oriz = static_cast<int>(std::lround(g.orizzonte)), W = f.w;
    const float az = std::remainder(g.dir - sole, 2 * std::numbers::pi_v<float>);
    const int da = W / 2 - static_cast<int>(std::lround(az * g.focale)), y1 = std::min(oriz, g.campo.y + g.campo.h);
    for (int y = g.campo.y; y < y1; ++y) {
        const std::uint8_t* q = f.riga(std::max(0, f.h - (oriz - y)));
        std::uint8_t* r = t.riga(y);
        for (int x = g.campo.x; x < g.campo.x + g.campo.w; ++x) r[x] = q[((da + x - static_cast<int>(g.cx)) % W + W) % W];
    }
}

}  // namespace octane
