#pragma once
// Chi sa guidare in montagna: la traiettoria fra i tornanti, quanto si può andare forte in ogni punto, e un pilota che la segue scansando barili e avversari.
// Usa gli stessi comandi e la stessa fisica di chi gioca; `curve` dice quanta della tenuta della sua auto ha il coraggio di usare.

#include <array>
#include <cstdint>
#include <stop_token>
#include <vector>

#include "guida.hpp"
#include "grafica/tracciato.hpp"

namespace octane {

// Una linea lungo la strada, metro per metro: scarto dall'asse (m), curvatura (1/m), velocità (m/s)
struct Traiettoria {
    std::vector<float> d, curva, v;
    float scarto(float s) const { return leggi(d, s); }
    float velocita(float s) const { return leggi(v, s); }
    float piega(float s) const { return leggi(curva, s); }

private:
    static float leggi(const std::vector<float>& q, float s);
};
// La linea che gira meno, fra `destra` e `sinistra` (scarti dall'asse): larga in entrata, stretta alla corda, larga in uscita. Dai barili passa a `giro` m
Traiettoria linea_piu_dolce(const Montagna::Giornata& g, float destra, float sinistra, float giro);

class Scalatore {
public:
    // corsia: da che parte parte, m dall'asse. `seme` decide quanto è in giornata, curva per curva
    Scalatore(const Mezzo& m, const Montagna::Giornata& g, double curve, float corsia, std::uint32_t seme = 0);

    ComandiGiocatore guida(const Mezzo& io, const Mezzo* altro, double dt = PASSO);
    const Traiettoria& linea(int quale) const { return linee_[static_cast<std::size_t>(quale)]; }   // 0 tutta la strada, 1 metà sinistra, 2 metà destra

private:
    std::array<Traiettoria, 3> linee_;
    std::array<float, 3> peso_{0, 0, 0};
    double g_lat_;
    int limite_;                                              // per cento di battistrada che può lasciare per strada, zero se nessuno lo misura; da dove a dove
    float da_, a_;
};

// corsia: da dove parte, m dall'asse; dosso: dove si misura la velocità sul colmo, m lungo la strada (zero: non ce n'è)
// Quanto ci mette un'auto a fare la strada del giorno da sola, dal via all'arrivo: s, e i tre intertempi. Senza disegnare niente: si può chiamare da un altro thread
struct TempoMonte { double tempo = 0; std::array<double, 3> intertempi{}; double kmh_max = 0, tornante_min = 0, tornante_max = 0, dosso_kmh = 0, freni = 0; int usciti = 0; std::array<double, 2> varco_kmh{}; double gomme = 0, usura = 0; };   // sull'Acquedotto il tempo comprende le multe dei varchi
TempoMonte cronometra(const Allestimento& a, const Montagna::Giornata& g, double curve, std::uint32_t seme = 0, double reazione = 0.25, float corsia = -1.62f, float dosso = 0, std::stop_token ferma = {});   // se la si ferma a metà il tempo resta zero
// Dove si prendono gli intertempi: a un quarto, a metà e a tre quarti di strada
float intertempo(const Montagna::Giornata& g, int quale);

}  // namespace octane
