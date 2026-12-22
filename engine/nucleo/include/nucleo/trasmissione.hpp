#pragma once
// Frizione, convertitore di coppia e differenziale. La frizione chiusa è un vincolo esatto, limitato dalla coppia che
// il disco può passare: non serve un passo di calcolo più fine e non slitta quando non deve.

#include "nucleo/scheda.hpp"

namespace octane {

struct ConvertitoreIstante {
    double coppia_pompa = 0.0, coppia_turbina = 0.0;
};

class Convertitore {
public:
    Convertitore(double omega_stallo, double coppia_stallo, double moltiplicazione);
    ConvertitoreIstante istante(double omega_pompa, double omega_turbina) const;

private:
    double capacita_, moltiplicazione_;
};

// Coppia che porta alla stessa velocità due masse rotanti in un passo h, limitata a ±massima
double coppia_vincolo(double omega_a, double omega_b, double acc_a, double acc_b, double cedevolezza, double h, double massima);

}  // namespace octane
