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
    const double fine = std::clamp(d.omega_massimo, wp * 1.08, wp * 1.45);   // più in là le valvole non chiudono più, qualunque sia il limitatore
    const double tb = tc * (0.62 + 0.10 * std::clamp(1.0 - wc / 450.0, 0.0, 1.0));   // un motore da bassi giri è più pieno in basso
    // Se il fuorigiri è lontano dal regime di potenza la discesa va distesa, o nel mezzo la potenza supererebbe quella dichiarata
    const double lontano = std::clamp((fine / wp - 1.25) / 0.20, 0.0, 1.0);
    piena_ = Curva({{0.0, tb * 0.35, 0.0},
                    {basso, tb, 1.6 * (tc - tb) / (wc - basso)},
                    {wc, tc, 0.0},
                    {wp, tp, -tp / wp},
                    {fine, tp * (0.62 - 0.10 * lontano), -(3.0 - 1.45 * lontano) * tp / wp},
                    {fine * 1.10, 0.0, 0.0}});
    for (double w = wc * 0.5; w <= fine; w += 0.5) {
        const double p = w * coppia_piena(w);
        if (p > potenza_) {
            potenza_ = p;
            omega_potenza_ = w;
        }
    }
}

// La curva passa per i valori pubblicati, che sono con il soffio a regime. Sotto il regime di coppia la pressione manca, e la coppia con lei
double Motore::coppia_piena(double omega) const {
    const double t = piena_(std::max(0.0, omega));
    if (d_.soffio == Soffio::nessuno || omega >= d_.omega_coppia) return t;
    return t * (1.0 + sovrapressione(omega)) / (1.0 + sovrapressione(d_.omega_coppia));
}

double Motore::sovrapressione(double omega) const {
    if (d_.soffio == Soffio::nessuno) return 0.0;
    if (d_.soffio == Soffio::centrifugo) {   // la cinghia lo lega ai giri, e la pressione va con il loro quadrato finché un regolatore non la ferma
        const double q = std::clamp(omega / (d_.omega_soffio_pieno > 0.0 ? d_.omega_soffio_pieno : d_.omega_potenza), 0.0, 1.0);
        return d_.sovrapressione * q * q;
    }
    const double q = std::clamp((omega - d_.omega_soffio) / (d_.omega_coppia - d_.omega_soffio), 0.0, 1.0);
    return d_.sovrapressione * q * q * (3.0 - 2.0 * q);
}

double Motore::resa_soffio(double omega, double bar) const {
    return d_.soffio == Soffio::nessuno ? 1.0 : (1.0 + bar) / (1.0 + sovrapressione(omega));
}

double Motore::attrito(double omega) const {
    // Pressione media di attrito e pompaggio di un quattro tempi a farfalla chiusa: circa 0,9 bar al minimo, 2,2 a 5.000 giri
    if (omega <= 0.0) return 0.0;
    const double giri1000 = omega * 60.0 / (2.0 * PI) / 1000.0;
    const double pressione = (0.85 + 0.14 * giri1000 + 0.026 * giri1000 * giri1000) * 1e5;
    return pressione * d_.cilindrata / (4.0 * PI) * std::min(1.0, omega / 20.0);
}

double Motore::riempimento(double omega, double farfalla) const {
    const double a = std::clamp(farfalla, 0.0, 1.0);
    // Una farfalla poco aperta basta a riempire i cilindri in basso e li strozza in alto
    const double area = 1.6 * std::pow(a, 1.35), q = std::max(0.0, omega) / d_.omega_potenza;
    const double q4 = q * q * q * q, a4 = area * area * area * area;
    const double pieno = std::pow(1.0 + q4 / (1.6 * 1.6 * 1.6 * 1.6), 0.25);
    return area > 0.0 ? std::min(1.0, area * pieno / std::pow(a4 + q4, 0.25)) : 0.0;
}

double Motore::coppia(double omega, double farfalla, double soffio) const {
    const double att = attrito(omega);
    return riempimento(omega, farfalla) * (coppia_piena(omega) * soffio + att) - att;
}

double Motore::farfalla_per(double omega, double coppia_volano, double soffio) const {
    double basso = 0.0, alto = 1.0;
    if (coppia(omega, alto, soffio) <= coppia_volano) return 1.0;
    for (int i = 0; i < 20; ++i) {
        const double m = 0.5 * (basso + alto);
        (coppia(omega, m, soffio) < coppia_volano ? basso : alto) = m;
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
