#include "grafica/palette.hpp"
#include "grafica/dati.hpp"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iterator>
#include <map>
#include <stdexcept>
#include <vector>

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
    std::ifstream f(dato(percorso), std::ios::binary);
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

// I colori fissi sono pochi: se ogni tono cercasse per conto suo il più vicino, una fascia crema diventerebbe pesca, pistacchio e grigio.
// Qui si sceglie la scala intera: vicina alla tinta voluta, che sale sempre in luce, e che cambia rampa e colore il meno possibile
double Palette::ritingi(Tinte& t, Rampa da, Rgb colore) const {
    constexpr int DA = ASFALTO * 16, QUANTI = VERNICE_A * 16 - DA;
    std::uint64_t chiave = 1469598103934665603ull;
    const auto impasta = [&](Rgb c) { for (const std::uint8_t b : c) chiave = (chiave ^ b) * 1099511628211ull; };
    impasta(colore);
    for (int j = 0; j < QUANTI; ++j) impasta(rgb(DA + j));
    struct Fatta { std::array<std::uint8_t, 16> scala; double lontana; };
    static thread_local std::map<std::uint64_t, Fatta> gia;
    const auto nota = gia.find(chiave);
    if (nota != gia.end()) { std::copy(nota->second.scala.begin(), nota->second.scala.end(), t.begin() + da * 16); return nota->second.lontana; }

    Palette p = *this;
    p.vernicia(da, colore);
    std::vector<Lab> c(static_cast<std::size_t>(QUANTI));
    for (int j = 0; j < QUANTI; ++j) c[static_cast<std::size_t>(j)] = oklab(rgb(DA + j));
    std::array<Lab, 16> v;
    for (int i = 0; i < 16; ++i) v[static_cast<std::size_t>(i)] = oklab(p.rgb(da * 16 + i));
    const auto quadro = [](double x) { return x * x; };
    const auto lontano = [&](Lab x, Lab q) {      // il verde che non c'entra si nota più di ogni altro scarto
        return 1.3 * quadro(q.l - x.l) + 1.6 * ((x.a > -0.015 && q.a < -0.006 ? 8.0 : 1.0) * quadro(q.a - x.a) + quadro(q.b - x.b));
    };
    std::vector<double> costo(c.size()), dopo(c.size());
    std::array<std::vector<int>, 16> prima;
    for (std::size_t j = 0; j < c.size(); ++j) costo[j] = lontano(v[0], c[j]);
    for (std::size_t i = 1; i < 16; ++i) {
        prima[i].assign(c.size(), 0);
        for (std::size_t j = 0; j < c.size(); ++j) {
            double migliore = 1e9;
            for (std::size_t k = 0; k < c.size(); ++k) {
                const double q = costo[k] + (j / 16 != k / 16 ? 0.002 : 0.0) + (c[j].l < c[k].l - 0.004 ? 0.02 : 0.0) + 1.5 * (quadro(c[j].a - c[k].a - v[i].a + v[i - 1].a) + quadro(c[j].b - c[k].b - v[i].b + v[i - 1].b));
                if (q < migliore) migliore = q, prima[i][j] = static_cast<int>(k);
            }
            dopo[j] = migliore + lontano(v[i], c[j]);
        }
        costo.swap(dopo);
    }
    std::array<std::uint8_t, 16> scala{};
    int j = static_cast<int>(std::min_element(costo.begin(), costo.end()) - costo.begin());
    for (std::size_t i = 16; i-- > 0;) {
        scala[i] = static_cast<std::uint8_t>(DA + j);
        if (i) j = prima[i][static_cast<std::size_t>(j)];
    }
    double lontana = 0;
    for (std::size_t i = 4; i <= 10; ++i) {   // i toni che coprono la lamiera
        const Lab x = v[i], y = c[static_cast<std::size_t>(scala[i] - DA)];
        lontana += std::sqrt(quadro(x.l - y.l) + quadro(x.a - y.a) + quadro(x.b - y.b)) / 7;
    }
    if (gia.size() > 512) gia.clear();
    gia.emplace(chiave, Fatta{scala, lontana});
    std::copy(scala.begin(), scala.end(), t.begin() + da * 16);
    return lontana;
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
