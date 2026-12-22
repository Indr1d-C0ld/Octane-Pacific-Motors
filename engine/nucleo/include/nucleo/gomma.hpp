#pragma once
// Pneumatico: una curva sola per gli scorrimenti combinati, aderenza che cala col carico e risposta che arriva dopo un
// tratto di strada (lunghezza di rilassamento). Vale anche da fermi, dove la gomma si comporta come una molla.
// Il carico si misura su quello nominale della gomma: è da qui che nascono sottosterzo e sovrasterzo, perché l'asse più
// pesante chiede un angolo di deriva più grande.

#include "nucleo/scheda.hpp"

namespace octane {

struct ForzaGomma {
    double fx = 0.0, fy = 0.0;      // N, negli assi della ruota
    double impegno = 0.0;           // scorrimento combinato: 1 al picco, oltre slitta
};

struct StatoGomma {
    double scorrimento = 0.0, deriva = 0.0;     // longitudinale e tangente dell'angolo di deriva, con il ritardo
    double temperatura = 25.0;                  // °C del battistrada
};

// Quota dell'aderenza di picco per uno scorrimento normalizzato; vale 1 in 1 e tende a «coda»
double forma_gomma(double s, double coda);

double aderenza(const DatiGomme& d, double carico, double fondo, double temperatura);

// Avanza lo stato e restituisce la forza. vx, vy: velocità del centro ruota negli assi della ruota
ForzaGomma avanza_gomma(StatoGomma& st, const DatiGomme& d, double omega, double vx, double vy, double carico, double fondo, double h);

}  // namespace octane
