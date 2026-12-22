#include "nucleo/freni.hpp"

#include <algorithm>
#include <cmath>

namespace octane {

double resa_freno(TipoFreno tipo, double temperatura) {
    // Attrito delle guarnizioni in amianto dell'epoca: tiene fino a circa 200 °C, poi cala
    const bool disco = tipo == TipoFreno::disco;
    const double inizio = disco ? 330.0 : 190.0;
    const double attrito = std::clamp(1.0 - (temperatura - inizio) * (disco ? 0.0011 : 0.0016), 0.35, 1.0);
    // Il servo dei tamburi moltiplica l'attrito, e quindi anche la sua perdita
    const double esponente = disco ? 1.0 : tipo == TipoFreno::tamburo_servo ? 2.2 : 1.5;
    return std::pow(attrito, esponente);
}

double scalda_freno(TipoFreno tipo, double temperatura, double potenza, double massa, double velocita, double ambiente, double h) {
    const double capacita = 490.0 * massa;   // J/K, ghisa
    const double scambio = tipo == TipoFreno::disco ? 14.0 + 3.0 * velocita : 7.0 + 0.95 * velocita;   // W/K
    return temperatura + h * (0.92 * potenza - scambio * (temperatura - ambiente)) / capacita;
}

}  // namespace octane
