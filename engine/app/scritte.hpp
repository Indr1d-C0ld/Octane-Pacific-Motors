#pragma once
// Numeri e testi come si scrivono sui cartelli del garage e della pista

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "grafica/caratteri.hpp"
#include "grafica/dati.hpp"

namespace octane {

inline int I(double v) { return static_cast<int>(std::lround(v)); }

inline std::string grande_scritto(std::string s) {   // le chiavi dei colori e i nomi delle schede
    bool accento = false;                               // à, è, ì, ò, ù occupano due byte: 0xC3 e la lettera, che da maiuscola vale 0x20 in meno
    for (char& c : s) {
        const auto b = static_cast<unsigned char>(c);
        c = accento && b >= 0xA0 && b != 0xB7 && b != 0xBF ? static_cast<char>(b - 0x20) : c == '_' ? ' ' : static_cast<char>(std::toupper(b));
        accento = b == 0xC3;
    }
    return s;
}

inline std::string numero(double v, int decimali = 0) {   // con la virgola, all'italiana
    char b[40];
    std::snprintf(b, sizeof b, "%.*f", decimali, v);
    std::string s = b;
    if (const auto p = s.find('.'); p != std::string::npos) s[p] = ',';
    return s;
}
inline std::string minuti(double s, int decimali = 1) {   // 1:12,4
    const double p = std::pow(10.0, decimali), q = std::floor(s * p + 0.5) / p;
    const int m = static_cast<int>(q / 60);
    const std::string r = numero(q - 60 * m, decimali);
    return std::to_string(m) + ":" + (q - 60 * m < 9.99999 ? "0" : "") + r;
}

inline std::vector<std::string> a_capo(const Carattere& c, const std::string& scritto, int larga) {
    const std::string testo = tradotta(scritto);     // si traduce la frase intera, prima di spezzarla
    std::vector<std::string> righe(1);
    std::size_t i = 0;
    while (i < testo.size()) {
        const std::size_t f = std::min(testo.find(' ', i), testo.size());
        const std::string parola = testo.substr(i, f - i), prova = righe.back().empty() ? parola : righe.back() + ' ' + parola;
        if (c.misura_com_e(prova) > larga && !righe.back().empty()) righe.push_back(parola);
        else righe.back() = prova;
        i = f + 1;
    }
    if (righe.size() > 1) for (const std::string& r : righe) gia_tradotta(r);
    return righe;
}

inline std::uint32_t caso(std::uint32_t a) { return a ^= a >> 15, a *= 0x85ebca6bu, a ^= a >> 13, a *= 0xc2b2ae35u, a ^ (a >> 16); }

}  // namespace octane
