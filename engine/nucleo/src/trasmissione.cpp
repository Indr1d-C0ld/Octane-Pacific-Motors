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
        const double pendenza = sr < 0.7 ? -0.10 : -2.0 * 0.93 * (sr - 0.7) / (0.3 * 0.3);   // di assorbe
        const double cala = sr < giunto ? (1.0 - moltiplicazione_) / giunto : 0.0;            // di rapporto
        c.pompa_per_pompa = capacita_ * omega_pompa * (2.0 * assorbe - sr * pendenza);
        c.pompa_per_turbina = capacita_ * omega_pompa * pendenza;
        c.turbina_per_pompa = rapporto * c.pompa_per_pompa - c.coppia_pompa * cala * sr / omega_pompa;
        c.turbina_per_turbina = rapporto * c.pompa_per_turbina + c.coppia_pompa * cala / omega_pompa;
    } else {
        // In rilascio la turbina trascina la pompa
        const double quota = std::min(1.0, (sr - 1.0) * 5.0), pendenza = quota < 1.0 ? 5.0 : 0.0;
        const double p = 0.6 * capacita_ * omega_turbina * omega_turbina * quota;
        c.coppia_pompa = -p;
        c.coppia_turbina = -p;
        c.pompa_per_pompa = c.turbina_per_pompa = 0.6 * capacita_ * omega_turbina * pendenza * sr * sr;
        c.pompa_per_turbina = c.turbina_per_turbina = -0.6 * capacita_ * omega_turbina * (2.0 * quota + pendenza * sr);
    }
    return c;
}

ConvertitoreIstante Convertitore::passo(double omega_pompa, double omega_turbina, double acc_pompa, double acc_turbina,
                                        double cedevolezza_pompa, double cedevolezza_turbina, double h) const {
    ConvertitoreIstante c = istante(omega_pompa, omega_turbina);
    // Eulero implicito, linearizzato all'inizio del passo, nelle due variazioni di regime:
    //   dp = h (acc_pompa   - cedevolezza_pompa   · coppia sulla pompa a fine passo)
    //   dt = h (acc_turbina + cedevolezza_turbina · coppia sulla turbina a fine passo)
    // Il determinante non scende mai sotto uno
    const double p = h * cedevolezza_pompa, t = h * cedevolezza_turbina;
    const double a11 = 1.0 + p * c.pompa_per_pompa, a12 = p * c.pompa_per_turbina;
    const double a21 = -t * c.turbina_per_pompa, a22 = 1.0 - t * c.turbina_per_turbina;
    const double b1 = h * acc_pompa - p * c.coppia_pompa, b2 = h * acc_turbina + t * c.coppia_turbina;
    const double det = a11 * a22 - a12 * a21;
    const double dp = (b1 * a22 - a12 * b2) / det, dt = (a11 * b2 - a21 * b1) / det;
    c.coppia_pompa += c.pompa_per_pompa * dp + c.pompa_per_turbina * dt;
    c.coppia_turbina += c.turbina_per_pompa * dp + c.turbina_per_turbina * dt;
    return c;
}

double coppia_vincolo(double omega_a, double omega_b, double acc_a, double acc_b, double cedevolezza, double h, double massima) {
    // omega_a + h (acc_a - T·ca) = omega_b + h (acc_b + T·cb), con cedevolezza = ca + cb
    const double t = ((omega_a - omega_b) / h + acc_a - acc_b) / cedevolezza;
    return std::clamp(t, -massima, massima);
}

}  // namespace octane
