#include "nucleo/gomma.hpp"

#include <algorithm>
#include <cmath>

namespace octane {

double forma_gomma(double s, double coda) {
    // sin(C atan(B s)): C dalla quota residua a scorrimento infinito, B perché il picco cada in s = 1
    const double c = 2.0 - 2.0 / PI * std::asin(std::clamp(coda, 0.3, 0.99));
    const double b = std::tan(PI / (2.0 * c));
    return std::sin(c * std::atan(b * s));
}

double aderenza(const DatiGomme& d, double carico, double fondo, double temperatura) {
    const double x = carico / d.carico_nominale - 1.0;
    const double carico_f = std::clamp(1.0 - d.sensibilita_carico * x, 0.55, 1.12);
    // Fredda tiene un po' meno; oltre i 95 °C la mescola si scioglie
    const double calda = 1.0 - 0.0006 * std::max(0.0, 45.0 - temperatura) - 0.0022 * std::max(0.0, temperatura - 95.0);
    return d.aderenza * carico_f * std::max(0.6, calda) * fondo;
}

ForzaGomma avanza_gomma(StatoGomma& st, const DatiGomme& d, double omega, double vx, double vy, double carico, double fondo, double h) {
    const double avanti = std::abs(vx), striscio_x = omega * d.raggio - vx;
    const double lx = 0.25, ly = 0.45;   // m, lunghezze di rilassamento
    st.scorrimento = (st.scorrimento + h * striscio_x / lx) / (1.0 + h * avanti / lx);
    st.deriva = (st.deriva - h * vy / ly) / (1.0 + h * avanti / ly);
    // Più carico, più deriva per arrivare al picco: la rigidezza in curva cresce meno del carico
    const double picco_y = d.deriva_picco * std::pow(std::clamp(carico / d.carico_nominale, 0.15, 2.5), 0.4);
    // Oltre lo slittamento pieno la gomma non accumula altra deformazione
    const double tetto = 6.0;
    double nx = st.scorrimento / d.scorrimento_picco, ny = st.deriva / picco_y;
    const double grezzo = std::hypot(nx, ny);
    if (grezzo > tetto) {
        st.scorrimento *= tetto / grezzo;
        st.deriva *= tetto / grezzo;
    }
    // Smorzamento della carcassa, che conta solo quasi da fermi
    const double lento = 0.03 / (1.0 + avanti);
    nx = (st.scorrimento + lento * striscio_x) / d.scorrimento_picco;
    ny = (st.deriva - lento * vy) / picco_y;
    ForzaGomma f;
    if (carico <= 0.0) return f;
    f.impegno = std::hypot(nx, ny);
    if (f.impegno > 1e-9) {
        const double forza = aderenza(d, carico, fondo, st.temperatura) * carico * forma_gomma(f.impegno, d.coda);
        f.fx = forza * nx / f.impegno;
        f.fy = forza * d.laterale * ny / f.impegno;
    }
    // Calore: parte del lavoro di strisciamento resta nel battistrada, l'aria e l'asfalto lo portano via
    const double lavoro = std::abs(f.fx * striscio_x) + std::abs(f.fy * vy);
    const double capacita = 4.0e3 * (1.0 + d.massa_ruota / 20.0);
    st.temperatura += h * (0.35 * lavoro / capacita - (0.010 + 0.0016 * avanti) * (st.temperatura - 25.0) + 0.030 * avanti * carico / d.carico_nominale);
    return f;
}

}  // namespace octane
