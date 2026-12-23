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
    // Le vernici di gioco/: l'ombra scivola nel prugna, la luce nell'arancio e nella crema del tramonto. Il colore pieno sta al tono 6
    // Nero, bianco e grigio non prendono il prugna né la brace: restano freddi, come l'asfalto
    const Lab base = oklab(colore);
    const double viva = std::clamp(std::hypot(base.a, base.b) / 0.07, 0.0, 1.0), alto = std::max(base.l * 1.10, 0.27);
    const Lab prugna = mescola(oklab({12, 12, 24}), oklab({30, 12, 36}), viva), crema = oklab({255, 246, 226}), brace = mescola(oklab({168, 178, 204}), oklab({255, 160, 90}), viva);
    const Lab pieno{std::min(alto, 0.90), base.a * 1.16, base.b * 1.16}, ombra = mescola({pieno.l * 0.60, pieno.a * 0.80, pieno.b * 0.80}, prugna, 0.28);
    const Lab chiaro = mescola({pieno.l + 0.36 * (0.97 - pieno.l), pieno.a * 0.90, pieno.b * 0.90}, brace, 0.24), caldo = mescola(chiaro, crema, 0.62);
    for (int i = 0; i < 16; ++i)
        imposta(banco * 16 + i, da_oklab(i <= 2 ? mescola(prugna, ombra, i / 2.0) : i <= 6 ? mescola(ombra, pieno, (i - 2) / 4.0) : i <= 11 ? mescola(pieno, chiaro, (i - 6) / 5.0)
                                                                                                    : i <= 13 ? mescola(chiaro, caldo, (i - 11) / 2.0) : mescola(caldo, crema, (i - 13) / 2.0)));
}

namespace {
// Il colore fisso più vicino: mai l'interfaccia, le vernici (cambiano con le auto) o i fanali
std::uint8_t vicino(const Palette& p, Lab c) {
    double migliore = 1e9;
    int u = 16;
    for (int j = 16; j < 256; ++j) {
        if (j / 16 >= VERNICE_A) continue;
        const Lab v = oklab(p.rgb(j));
        const double d = 1.3 * (v.l - c.l) * (v.l - c.l) + (v.a - c.a) * (v.a - c.a) + (v.b - c.b) * (v.b - c.b);
        if (d < migliore) migliore = d, u = j;
    }
    return static_cast<std::uint8_t>(u);
}
}  // namespace

void Palette::ritingi(Tinte& t, Rampa da, Rgb colore) const {
    Palette p = *this;
    p.vernicia(da, colore);
    for (int i = 0; i < 16; ++i) t[static_cast<std::size_t>(da * 16 + i)] = vicino(*this, oklab(p.rgb(da * 16 + i)));
}

Tinte Palette::ombra(double quanto) const {
    Tinte t{};
    const Lab sera = oklab({12, 12, 30});
    for (int i = 0; i < 256; ++i) {
        const int r = i / 16;
        t[static_cast<std::size_t>(i)] = r == SISTEMA || r == LUCI ? vicino(*this, mescola(oklab(rgb(i)), sera, quanto))
                                                                 : static_cast<std::uint8_t>(r * 16 + static_cast<int>((i % 16) * (1.0 - quanto)));   // la stessa materia, più in basso nella sua rampa
    }
    return t;
}

}  // namespace octane
