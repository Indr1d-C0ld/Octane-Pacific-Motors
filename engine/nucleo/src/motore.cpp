#include "nucleo/motore.hpp"

#include <algorithm>
#include <cmath>

namespace octane {

Motore::Motore(const DatiMotore& d) : d_(d) {
    const double wc = d.omega_coppia, wp = d.omega_potenza;
    const double tc = d.coppia * d.resa, tp = d.potenza * d.resa / wp;
    // In wc la coppia è massima: pendenza zero. In wp lo è la potenza: T + w·T' = 0, quindi T' = -T/w.
    // Sotto wc il riempimento cala piano; sopra wp crolla fino allo sfarfallamento delle valvole.
    const double basso = std::min(d.omega_minimo * 0.6, wc * 0.4);
    const double fine = std::max(d.omega_massimo, wp * 1.08);
    const double tb = tc * (0.62 + 0.10 * std::clamp(1.0 - wc / 450.0, 0.0, 1.0));   // un motore da bassi giri è più pieno in basso
    piena_ = Curva({{0.0, tb * 0.35, 0.0},
                    {basso, tb, 1.6 * (tc - tb) / (wc - basso)},
                    {wc, tc, 0.0},
                    {wp, tp, -tp / wp},
                    {fine, tp * 0.62, -3.0 * tp / wp},
                    {fine * 1.10, 0.0, 0.0}});
    for (double w = wc * 0.5; w <= fine; w += 0.5) {
        const double p = w * piena_(w);
        if (p > potenza_) {
            potenza_ = p;
            omega_potenza_ = w;
        }
    }
}

double Motore::coppia_piena(double omega) const { return piena_(std::max(0.0, omega)); }

double Motore::attrito(double omega) const {
    // Pressione media di attrito e pompaggio di un quattro tempi a farfalla chiusa: circa 0,9 bar al minimo, 2,2 a 5.000 giri
    if (omega <= 0.0) return 0.0;
    const double giri1000 = omega * 60.0 / (2.0 * PI) / 1000.0;
    const double pressione = (0.85 + 0.14 * giri1000 + 0.026 * giri1000 * giri1000) * 1e5;
    return pressione * d_.cilindrata / (4.0 * PI) * std::min(1.0, omega / 20.0);
}

double Motore::coppia(double omega, double farfalla) const {
    const double a = std::clamp(farfalla, 0.0, 1.0);
    // Una farfalla poco aperta basta a riempire i cilindri in basso e li strozza in alto
    const double area = 1.6 * std::pow(a, 1.35), q = std::max(0.0, omega) / d_.omega_potenza;
    const double q4 = q * q * q * q, a4 = area * area * area * area;
    const double pieno = std::pow(1.0 + q4 / (1.6 * 1.6 * 1.6 * 1.6), 0.25);
    const double riempimento = area > 0.0 ? std::min(1.0, area * pieno / std::pow(a4 + q4, 0.25)) : 0.0;
    const double att = attrito(omega);
    return riempimento * (coppia_piena(omega) + att) - att;
}

double Motore::farfalla_per(double omega, double coppia_volano) const {
    double basso = 0.0, alto = 1.0;
    if (coppia(omega, alto) <= coppia_volano) return 1.0;
    for (int i = 0; i < 20; ++i) {
        const double m = 0.5 * (basso + alto);
        (coppia(omega, m) < coppia_volano ? basso : alto) = m;
    }
    return 0.5 * (basso + alto);
}

double Motore::consumo(double omega, double coppia_volano) const {
    // Retta di Willans: l'attrito si paga anche al minimo. Rendimento indicato 0,30-0,33 secondo la compressione
    const double indicata = std::max(0.0, coppia_volano + attrito(omega)) * std::max(0.0, omega);
    const double rendimento = 0.25 + 0.008 * std::clamp(d_.compressione - 5.5, 0.0, 6.0);
    return indicata / (rendimento * 32.0e6);   // 32 MJ per litro
}

}  // namespace octane
