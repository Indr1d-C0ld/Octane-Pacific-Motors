#pragma once
// Freni con il calore: il materiale perde attrito quando scalda, e i tamburi servoassistiti ne amplificano la perdita.

#include "nucleo/scheda.hpp"

namespace octane {

double resa_freno(TipoFreno tipo, double temperatura);   // 1 a freddo
// Nuova temperatura del freno di una ruota: potenza in W, massa in kg, velocità dell'auto in m/s
double scalda_freno(TipoFreno tipo, double temperatura, double potenza, double massa, double velocita, double ambiente, double h);

}  // namespace octane
