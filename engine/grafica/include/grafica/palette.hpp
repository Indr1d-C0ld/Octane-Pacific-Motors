#pragma once
// Tavolozza a 256 voci: 16 rampe da 16 toni, dal buio al riflesso. I file vengono da tools/stile/palette.py.

#include <array>
#include <cstdint>
#include <string>
#include <vector>

namespace octane {

using Tinte = std::array<std::uint8_t, 256>;   // da un indice all'altro: vernici diverse, fanali accesi, ombra

enum Rampa : std::uint8_t {
    SISTEMA, ASFALTO, NEUTRO, TERRA, PAGLIA, VERDE, CIPRESSO, MARE, CIELO, NUVOLE, CROMO, VETRO, VERNICE_A, VERNICE_B, VERNICE_C, LUCI
};

// Colori dell'interfaccia, dentro SISTEMA
namespace tinta {
inline constexpr std::uint8_t NERO = 0, BIANCO = 1, AVORIO = 2, SABBIA = 3, GRIGIO = 4, FUMO = 5, INCHIOSTRO = 6, ROSSO = 7, ARANCIO = 8, GIALLO = 9,
                              VERDE = 10, BOTTIGLIA = 11, TURCHESE = 12, BLU = 13, NOTTE = 14, VINO = 15;
}

using Rgb = std::array<std::uint8_t, 3>;

class Palette {
public:
    static Palette carica(const std::string& percorso);   // lancia std::runtime_error se il file non va bene
    void imposta(int i, Rgb c) { dati_[3 * i] = c[0], dati_[3 * i + 1] = c[1], dati_[3 * i + 2] = c[2]; }
    void vernicia(Rampa banco, Rgb colore);               // riempie una rampa con i toni di una vernice lucida
    // Dagli indici della rampa `da` ai colori fissi più vicini a quelli della vernice data: le seconde tinte non hanno un banco loro
    // Torna quanto il risultato resta lontano dal colore voluto, in OKLab: sotto 0,04 non ci si fa caso, un rosso pieno sta a 0,08
    double ritingi(Tinte& t, Rampa da, Rgb colore) const;
    Tinte ombra(double quanto) const;                     // ogni colore visto all'ombra: `quanto` 0 lo lascia com'è, 1 lo porta al buio
    Rgb rgb(int i) const { return {dati_[3 * i], dati_[3 * i + 1], dati_[3 * i + 2]}; }
    std::uint32_t argb(int i) const {
        return 0xff000000u | (std::uint32_t{dati_[3 * i]} << 16) | (std::uint32_t{dati_[3 * i + 1]} << 8) | dati_[3 * i + 2];
    }

private:
    std::array<std::uint8_t, 768> dati_{};
};

}  // namespace octane
