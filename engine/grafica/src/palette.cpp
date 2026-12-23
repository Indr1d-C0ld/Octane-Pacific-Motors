#include "grafica/palette.hpp"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <iterator>
#include <stdexcept>

namespace octane {

namespace {

struct Lab { double l, a, b; };

double lineare(double c) { return c <= 0.04045 ? c / 12.92 : std::pow((c + 0.055) / 1.055, 2.4); }
double gamma(double c) { return c <= 0.0031308 ? 12.92 * c : 1.055 * std::pow(c, 1.0 / 2.4) - 0.055; }

Lab oklab(Rgb c) {
    const double r = lineare(c[0] / 255.0), g = lineare(c[1] / 255.0), b = lineare(c[2] / 255.0);
    const double l = std::cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    const double m = std::cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    const double s = std::cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return {0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s};
}

Rgb da_oklab(Lab c) {
    const double l = std::pow(c.l + 0.3963377774 * c.a + 0.2158037573 * c.b, 3), m = std::pow(c.l - 0.1055613458 * c.a - 0.0638541728 * c.b, 3),
                 s = std::pow(c.l - 0.0894841775 * c.a - 1.2914855480 * c.b, 3);
    const double v[3] = {4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                         -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s};
    Rgb u{};
    for (std::size_t i = 0; i < 3; ++i) u[i] = static_cast<std::uint8_t>(std::lround(255.0 * gamma(std::clamp(v[i], 0.0, 1.0))));
    return u;
}

Lab mescola(Lab a, Lab b, double t) { return {a.l + (b.l - a.l) * t, a.a + (b.a - a.a) * t, a.b + (b.b - a.b) * t}; }

}  // namespace

Palette Palette::carica(const std::string& percorso) {
    std::ifstream f(percorso, std::ios::binary);
    if (!f) throw std::runtime_error("impossibile aprire " + percorso);
    const std::vector<char> b{std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>()};
    if (b.size() != 768) throw std::runtime_error(percorso + ": una tavolozza deve avere 768 byte");
    Palette p;
    std::transform(b.begin(), b.end(), p.dati_.begin(), [](char c) { return static_cast<std::uint8_t>(c); });
    return p;
}

void Palette::vernicia(Rampa banco, Rgb colore) {
    // Come le campiture degli originali: inchiostro al tono 0, un'ombra ancora satura al 4, il colore pieno all'8, poi la luce
    const Lab base = oklab(colore), ink{0.10, base.a * 0.25, base.b * 0.25}, ombra{base.l * 0.62, base.a * 0.86, base.b * 0.86};
    const Lab chiaro{base.l + 0.52 * (0.97 - base.l), base.a * 0.72, base.b * 0.72}, lampo{0.985, base.a * 0.12, base.b * 0.12};
    for (int i = 0; i < 16; ++i)
        imposta(banco * 16 + i, da_oklab(i <= 4 ? mescola(ink, ombra, i / 4.0) : i <= 8 ? mescola(ombra, base, (i - 4) / 4.0) : i <= 12 ? mescola(base, chiaro, (i - 8) / 4.0) : mescola(chiaro, lampo, (i - 12) / 3.0)));
}

void Foschia::calcola(const Palette& p, Rgb orizzonte) {
    std::array<Lab, 256> voci;
    for (int i = 0; i < 256; ++i) voci[static_cast<std::size_t>(i)] = oklab(p.rgb(i));
    const Lab velo = oklab(orizzonte);
    for (int lv = 0; lv < LIVELLI; ++lv) {
        for (int i = 0; i < 256; ++i) {
            const auto k = static_cast<std::size_t>(lv) * 256 + static_cast<std::size_t>(i);
            if (lv == 0) { dati_[k] = static_cast<std::uint8_t>(i); continue; }
            const Lab c = mescola(voci[static_cast<std::size_t>(i)], velo, static_cast<double>(lv) / (LIVELLI - 1));
            double migliore = 1e9;
            for (int j = 16; j < 256; ++j) {   // mai i colori dell'interfaccia né le vernici, che cambiano con le auto
                if ((j / 16 >= VERNICE_A && j / 16 <= VERNICE_C && j / 16 != i / 16) || j / 16 == LUCI) continue;
                const Lab& v = voci[static_cast<std::size_t>(j)];
                const double d = 1.3 * (v.l - c.l) * (v.l - c.l) + (v.a - c.a) * (v.a - c.a) + (v.b - c.b) * (v.b - c.b);
                if (d < migliore) migliore = d, dati_[k] = static_cast<std::uint8_t>(j);
            }
        }
    }
}

}  // namespace octane
