#pragma once
// Rumore frattale in una piastra che si ripete, con le sue riduzioni: da lontano si legge una copia più piccola, quindi non sfarfalla.

#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <vector>

#include "grafica/mate3.hpp"

namespace octane {

class Rumore {
public:
    static constexpr int LATO = 256, LIVELLI = 9;
    explicit Rumore(std::uint32_t seme, float persistenza = 0.55f, int primo = 4);

    // u, v in celle della piastra; `passo`: celle coperte da un pixel. Valore -1..1, media zero: sfuma verso zero quando il dettaglio è più fine del pixel.
    float operator()(float u, float v, float passo) const {
        int l = 0;
        while (passo > 1.4f && l < LIVELLI - 1) passo *= 0.5f, u *= 0.5f, v *= 0.5f, ++l;
        const int m = (LATO >> l) - 1;
        return livelli_[static_cast<std::size_t>(l)][(static_cast<std::size_t>(basso(v) & m) << (8 - l)) + static_cast<std::size_t>(basso(u) & m)];
    }
    // Lo stesso, ma sfumato fra le celle: per le forme grandi
    float morbido(float u, float v) const {
        const int x = basso(u), y = basso(v);
        const float tu = u - static_cast<float>(x), tv = v - static_cast<float>(y);
        const auto c = [&](int a, int b) { return livelli_[0][(static_cast<std::size_t>(b & 255) << 8) + static_cast<std::size_t>(a & 255)]; };
        const float a = c(x, y) + (c(x + 1, y) - c(x, y)) * tu, b = c(x, y + 1) + (c(x + 1, y + 1) - c(x, y + 1)) * tu;
        return a + (b - a) * tv;
    }

    // Forme: morbide da vicino, ridotte da lontano
    float forma(float u, float v, float passo) const { return passo < 0.8f ? morbido(u, v) : (*this)(u, v, passo); }
    // Grana: u e v in metri, la cella è la potenza di due più vicina al pixel (mai sotto `minima`, in metri). È il segno del pennello.
    float grana(float u, float v, float pixel, float minima = 0.012f) const {
        // potenza di due: si azzera la mantissa. 1,68 = 2 · 2^(-1/4): sotto quella soglia si passa alla cella più piccola
        const float inversa = 1.0f / std::bit_cast<float>(std::bit_cast<std::uint32_t>(std::max(pixel, minima) * 1.6818f) & 0x7F800000u);
        return livelli_[0][(static_cast<std::size_t>(basso(v * inversa) & 255) << 8) + static_cast<std::size_t>(basso(u * inversa) & 255)];
    }

private:
    std::array<std::vector<float>, LIVELLI> livelli_;
};

// Un numero 0..1 che dipende solo dagli argomenti
inline float sorte(std::uint32_t a, std::uint32_t b = 0) {
    std::uint32_t h = a * 0x9E3779B1u ^ (b + 0x7F4A7C15u) * 0x85EBCA77u;
    h ^= h >> 15, h *= 0xC2B2AE3Du, h ^= h >> 13, h *= 0x27D4EB2Fu, h ^= h >> 16;
    return static_cast<float>(h >> 8) * (1.0f / 16777216.0f);
}

}  // namespace octane
