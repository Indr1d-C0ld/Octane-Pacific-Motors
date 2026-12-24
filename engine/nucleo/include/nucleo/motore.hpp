#pragma once
// Motore a scoppio: la curva di piena coppia nasce dai due valori pubblicati (coppia massima e potenza massima, con i
// loro giri), che insieme al fatto che lì la derivata è nulla la fissano nel tratto che conta.

#include "nucleo/curva.hpp"
#include "nucleo/scheda.hpp"

namespace octane {

class Motore {
public:
    explicit Motore(const DatiMotore& d);

    double coppia_piena(double omega) const;             // Nm al volano con il gas tutto aperto e, se c'è, il soffio a regime
    double attrito(double omega) const;                  // Nm di freno motore
    double coppia(double omega, double farfalla, double soffio = 1.0) const;  // farfalla 0..1; soffio: da resa_soffio
    double riempimento(double omega, double farfalla) const;   // 0..1, quanta aria passa rispetto al gas tutto aperto
    double sovrapressione(double omega) const;           // bar a regime con il gas tutto aperto
    double resa_soffio(double omega, double bar) const;  // quanto rende il motore se la pressione è questa e non quella a regime
    double omega_potenza() const { return omega_potenza_; }   // dove la potenza è massima
    double potenza_massima() const { return potenza_; }       // W al volano, con gli accessori
    double farfalla_per(double omega, double coppia_volano, double soffio = 1.0) const;   // quanto gas serve per quella coppia, 0..1
    double consumo(double omega, double coppia_volano) const; // litri al secondo
    const DatiMotore& dati() const { return d_; }

private:
    DatiMotore d_;
    Curva piena_;
    double omega_potenza_ = 0.0, potenza_ = 0.0;
};

}  // namespace octane
