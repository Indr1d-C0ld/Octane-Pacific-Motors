#pragma once
// Numeri e testi come si scrivono sui cartelli del garage e della pista

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <string>
#include <vector>

#include "grafica/caratteri.hpp"

namespace octane {

inline int I(double v) { return static_cast<int>(std::lround(v)); }

inline std::string grande_scritto(std::string s) {   // le chiavi dei colori e i nomi delle schede
    for (char& c : s) c = c == '_' ? ' ' : static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
    return s;
}

inline std::string numero(double v, int decimali = 0) {   // con la virgola, all'italiana
    char b[40];
    std::snprintf(b, sizeof b, "%.*f", decimali, v);
    std::string s = b;
    if (const auto p = s.find('.'); p != std::string::npos) s[p] = ',';
    return s;
}

inline std::vector<std::string> a_capo(const Carattere& c, const std::string& testo, int larga) {
    std::vector<std::string> righe(1);
    std::size_t i = 0;
    while (i < testo.size()) {
        const std::size_t f = std::min(testo.find(' ', i), testo.size());
        const std::string parola = testo.substr(i, f - i), prova = righe.back().empty() ? parola : righe.back() + ' ' + parola;
        if (c.misura(prova) > larga && !righe.back().empty()) righe.push_back(parola);
        else righe.back() = prova;
        i = f + 1;
    }
    return righe;
}

inline std::uint32_t caso(std::uint32_t a) { return a ^= a >> 15, a *= 0x85ebca6bu, a ^= a >> 13, a *= 0xc2b2ae35u, a ^ (a >> 16); }

}  // namespace octane
