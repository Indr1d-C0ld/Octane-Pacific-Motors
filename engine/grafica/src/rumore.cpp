#include "grafica/rumore.hpp"

#include <algorithm>

namespace octane {

Rumore::Rumore(std::uint32_t seme, float persistenza, int primo) {
    std::vector<float> b(LATO * LATO, 0.0f);
    float ampiezza = 1.0f;
    for (int celle = primo; celle <= LATO; celle *= 2, ampiezza *= persistenza) {
        const float k = static_cast<float>(celle) / LATO;
        const auto n = [&](int x, int y) { return sorte(seme + static_cast<std::uint32_t>(celle) * 7919u, static_cast<std::uint32_t>((y % celle) * celle + x % celle)) * 2.0f - 1.0f; };
        for (int y = 0; y < LATO; ++y)
            for (int x = 0; x < LATO; ++x) {
                const float fx = static_cast<float>(x) * k, fy = static_cast<float>(y) * k;
                const int ix = static_cast<int>(fx), iy = static_cast<int>(fy);
                float tx = fx - static_cast<float>(ix), ty = fy - static_cast<float>(iy);
                tx = tx * tx * (3 - 2 * tx), ty = ty * ty * (3 - 2 * ty);
                const float a = n(ix, iy) + (n(ix + 1, iy) - n(ix, iy)) * tx, c = n(ix, iy + 1) + (n(ix + 1, iy + 1) - n(ix, iy + 1)) * tx;
                b[static_cast<std::size_t>(y * LATO + x)] += ampiezza * (a + (c - a) * ty);
            }
    }
    float media = 0, scarto = 0;
    for (const float v : b) media += v;
    media /= static_cast<float>(b.size());
    for (const float v : b) scarto += (v - media) * (v - media);
    scarto = std::sqrt(scarto / static_cast<float>(b.size()));
    for (float& v : b) v = std::clamp((v - media) / (2.2f * scarto), -1.0f, 1.0f);
    livelli_[0] = std::move(b);
    for (std::size_t l = 1; l < LIVELLI; ++l) {
        const int s = LATO >> l;
        livelli_[l].resize(static_cast<std::size_t>(s * s));
        const auto& p = livelli_[l - 1];
        for (int y = 0; y < s; ++y)
            for (int x = 0; x < s; ++x) {
                const std::size_t q = static_cast<std::size_t>(2 * y * 2 * s + 2 * x), r = q + static_cast<std::size_t>(2 * s);
                livelli_[l][static_cast<std::size_t>(y * s + x)] = 0.25f * (p[q] + p[q + 1] + p[r] + p[r + 1]);
            }
    }
}

}  // namespace octane
