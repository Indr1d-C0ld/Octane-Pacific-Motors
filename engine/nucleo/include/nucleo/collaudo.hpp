#pragma once
// Le prove su strada delle riviste, rifatte con la simulazione: stesso carico a bordo, stesse misure.

#include "nucleo/veicolo.hpp"

namespace octane {

inline constexpr double MIGLIA_H = 0.44704;       // m/s
inline constexpr double QUARTO_MIGLIO = 402.336;  // m
inline constexpr double AVVIO_FOTOCELLULA = 0.3048;   // m percorsi prima che il cronometro della pista scatti

// Lo 0-60 parte da fermi; il quarto di miglio parte quando la ruota libera la fotocellula, come sulle piste
struct Accelerazione {
    double t_0_60 = 0.0, t_0_100 = 0.0, t_quarto = 0.0, v_quarto = 0.0;
    std::vector<double> tempi;                    // s, alle velocità di ProveEpoca::tempi
};

struct Collaudo {
    Accelerazione scatto;
    double v_massima = 0.0;                       // m/s
    double frenata_60 = 0.0;                      // m
    double tenuta = 0.0;                          // g in curva costante
    double sottosterzo = 0.0;                     // gradi alla ruota per g
};

Accelerazione prova_scatto(const Scheda& s);
double prova_velocita(const Scheda& s);
double prova_frenata(const Scheda& s, double da = 60.0 * MIGLIA_H, int ripetizioni = 1);   // l'ultima delle ripetizioni
void prova_curva(const Scheda& s, double raggio, double& tenuta, double& sottosterzo);
Collaudo collauda(const Scheda& s);

}  // namespace octane
