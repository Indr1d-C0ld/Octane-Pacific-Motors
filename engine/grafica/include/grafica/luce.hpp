#pragma once
// La luce della scena, uguale per auto e paesaggio, e quello che si specchia su vernice, vetri e cromature.

#include "grafica/mate3.hpp"

namespace octane {

struct Luce {
    V3 sole = unita({0.35f, -0.80f, 0.42f});   // verso il sole
    float forza = 1.0f;                        // luce diretta
    float cielo = 1.0f;                        // luce diffusa

    // Luminosità 0..1 di ciò che si vede nella direzione r. Il salto netto all'orizzonte è quello che fa sembrare lucido il metallo.
    float riflesso(V3 r) const {
        const float s = std::max(0.0f, punto(r, sole));
        const float alto = 0.95f - 0.62f * std::sqrt(std::clamp(r.z, 0.0f, 1.0f));
        const float terra = 0.10f + 0.34f * std::clamp(-r.z * 1.5f, 0.0f, 1.0f);
        return std::min(1.0f, mescola(terra, alto * cielo + 0.30f * s * s * s * s, gradino(-0.025f, 0.02f, r.z)));
    }
};

}  // namespace octane
