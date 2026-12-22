#pragma once
// Motore a scoppio: la curva di piena coppia nasce dai due valori pubblicati (coppia massima e potenza massima, con i
// loro giri), che insieme al fatto che lì la derivata è nulla la fissano nel tratto che conta.

#include "nucleo/curva.hpp"
#include "nucleo/scheda.hpp"

namespace octane {

class Motore {
public:
    explicit Motore(const DatiMotore& d);

    double coppia_piena(double omega) const;             // Nm al volano con il gas tutto aperto
    double attrito(double omega) const;                  // Nm di freno motore
    double coppia(double omega, double farfalla) const;  // farfalla 0..1
    double omega_potenza() const { return omega_potenza_; }   // dove la potenza è massima
    double potenza_massima() const { return potenza_; }       // W al volano, con gli accessori
    double farfalla_per(double omega, double coppia_volano) const;   // quanto gas serve per quella coppia, 0..1
    double consumo(double omega, double coppia_volano) const; // litri al secondo
    const DatiMotore& dati() const { return d_; }

private:
    DatiMotore d_;
    Curva piena_;
    double omega_potenza_ = 0.0, potenza_ = 0.0;
};

}  // namespace octane
