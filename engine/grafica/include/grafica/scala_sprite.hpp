#pragma once
// Come sono tagliati i fogli delle auto: a quali distanze, da quali altezze e da quali angoli. Lo leggono sia l'officina, che li disegna, sia il gioco, che
// sceglie la vista più vicina. Cambiare un numero qui vuol dire rifare i fogli (tools/stile/fogli.py).

#include <array>
#include <cmath>

namespace octane::scala_sprite {

inline constexpr float FOCALE = 800.0f;           // px: a questa focale sono disegnate le prospettive
inline constexpr float QUOTA_ALTA = 2.35f, QUOTA_BASSA = 1.15f;   // m: chi insegue e chi guida
inline constexpr int GRADINI = 11;                // distanze: ognuna √2 volte la precedente
inline constexpr int PRIMO_ALTO = 1, GRADINI_ALTI = 7;   // da vicinissimo chi insegue non guarda mai; oltre, le due altezze si confondono
inline constexpr int ANGOLI = 84;                 // un giro completo

// Pixel per metro nel piano del centro dell'auto: 133, 94, 67 … 4
inline float misura(int gradino) { return 133.0f * std::pow(2.0f, -0.5f * static_cast<float>(gradino)); }

// Gradi, 0 = vista da dietro, + = il muso gira a sinistra. Più fitti vicino alla coda, dove l'occhio si accorge di tutto
inline std::array<float, ANGOLI> angoli() {
    std::array<float, ANGOLI> a{};
    std::size_t n = 0;
    const auto metti = [&](float g) {
        a[n++] = g;
        if (g > 0 && g < 180) a[n++] = -g;
    };
    for (float g = 0; g < 30; g += 2.5f) metti(g);
    for (float g = 30; g <= 180; g += 5) metti(g);
    return a;   // 1 + 11·2 + 30·2 + 1
}

}  // namespace octane::scala_sprite
