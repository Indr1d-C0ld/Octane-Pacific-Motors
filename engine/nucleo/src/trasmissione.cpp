#include "nucleo/trasmissione.hpp"

#include <algorithm>
#include <cmath>

namespace octane {

Convertitore::Convertitore(double omega_stallo, double coppia_stallo, double moltiplicazione)
    : capacita_(coppia_stallo / (omega_stallo * omega_stallo)), moltiplicazione_(moltiplicazione) {}

ConvertitoreIstante Convertitore::istante(double omega_pompa, double omega_turbina) const {
    ConvertitoreIstante c;
    if (omega_pompa < 1.0) return c;
    const double sr = std::clamp(omega_turbina / omega_pompa, 0.0, 2.0);
    const double giunto = 0.88;   // da qui in su lavora come un giunto idraulico
    if (sr <= 1.0) {
        const double assorbe = sr < 0.7 ? 1.0 - 0.10 * sr : std::max(0.0, 0.93 * (1.0 - std::pow((sr - 0.7) / 0.3, 2.0)));
        c.coppia_pompa = capacita_ * omega_pompa * omega_pompa * assorbe;
        const double rapporto = sr < giunto ? moltiplicazione_ + (1.0 - moltiplicazione_) * sr / giunto : 1.0;
        c.coppia_turbina = c.coppia_pompa * rapporto;
    } else {
        // In rilascio la turbina trascina la pompa
        const double p = 0.6 * capacita_ * omega_turbina * omega_turbina * std::min(1.0, (sr - 1.0) * 5.0);
        c.coppia_pompa = -p;
        c.coppia_turbina = -p;
    }
    return c;
}

double coppia_vincolo(double omega_a, double omega_b, double acc_a, double acc_b, double cedevolezza, double h, double massima) {
    // omega_a + h (acc_a - T·ca) = omega_b + h (acc_b + T·cb), con cedevolezza = ca + cb
    const double t = ((omega_a - omega_b) / h + acc_a - acc_b) / cedevolezza;
    return std::clamp(t, -massima, massima);
}

}  // namespace octane
