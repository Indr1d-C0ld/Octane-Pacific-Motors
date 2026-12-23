#include "nucleo/liquidi.hpp"

#include <algorithm>
#include <cmath>

namespace octane {

namespace {
// Tutti di grado C
constexpr double JOULE_LITRO = 32.0e6;       // benzina, come in Motore::consumo
constexpr double GHISA = 21.6e3;             // J/K per litro di cilindrata: 45 kg di motore bagnato dall'acqua
constexpr double SALTO = 75.0;               // K fra acqua e aria con cui il radiatore smaltisce la piena potenza a 60 miglia/h
constexpr double STRADA = 26.8;              // m/s
constexpr double OLIO = 12.0e3;              // J/K di olio e coppa
constexpr double BLOCCO_OLIO = 250.0;        // W/K fra blocco e olio
constexpr double ATTRITO_OLIO = 0.20;        // quota dell'attrito che scalda l'olio; pistoni e pompaggio vanno altrove
constexpr double OLIO_CALDO = 95.0;          // °C a cui è dichiarata la pressione al minimo
}  // namespace

Liquidi::Liquidi(const DatiLiquidi& d, const Motore& m) : d_(d) {
    omega_minimo_ = m.dati().omega_minimo;
    calore_ = d.acqua * 3900.0 + m.dati().cilindrata * 1000.0 * GHISA;
    const double w = m.omega_potenza();
    radiatore_ = d.radiatore * d.calore_acqua * m.consumo(w, m.coppia_piena(w)) * JOULE_LITRO / SALTO;
}

StatoLiquidi Liquidi::a_regime() const {
    StatoLiquidi s;
    s.benzina = d_.serbatoio;
    s.acqua = d_.termostato > 0.0 ? d_.termostato + 3.0 : 75.0;
    s.olio = 88.0;
    s.pressione_olio = pressione(omega_minimo_, s.olio);
    return s;
}

StatoLiquidi Liquidi::a_freddo(double ambiente) const {
    StatoLiquidi s;
    s.benzina = d_.serbatoio;
    s.acqua = s.olio = ambiente;
    return s;
}

double Liquidi::pressione(double omega, double olio) const {
    // La pompa a ingranaggi manda olio in proporzione ai giri; quanto resiste dipende da quanto è denso. La valvola taglia in alto
    const double denso = std::exp(-0.022 * (std::clamp(olio, -20.0, 160.0) - OLIO_CALDO));
    const double x = d_.olio_minimo * omega / omega_minimo_ * denso / d_.olio_valvola;
    return d_.olio_valvola * x / std::pow(1.0 + x * x * x * x, 0.25);
}

void Liquidi::avanza(StatoLiquidi& s, const Ingressi& i, const Motore& m, double h) const {
    s.benzina = std::max(0.0, s.benzina - i.litri);

    // Acqua: calore dal motore, radiatore dietro al termostato
    const double entra = d_.calore_acqua * i.litri * JOULE_LITRO / h;
    const double aperto = d_.termostato > 0.0 ? std::clamp((s.acqua - d_.termostato + 2.0) / 12.0, 0.03, 1.0) : 1.0;
    const double pompa = 0.08 + 0.92 * std::min(1.0, i.omega / 120.0);
    const double aria = 0.22 * std::pow(std::min(1.5, i.omega / 260.0), 0.8) + 0.82 * std::pow(std::abs(i.velocita) / STRADA, 0.65) + 0.01;
    const double esce = radiatore_ * aperto * pompa * aria * (s.acqua - i.ambiente);
    const double verso_olio = BLOCCO_OLIO * (s.acqua - s.olio);
    s.acqua += h * (entra - esce - verso_olio) / calore_;
    s.bolle = s.acqua >= d_.ebollizione;
    s.acqua = std::min(s.acqua, d_.ebollizione);   // oltre, il calore se ne va in vapore

    // Olio: attrito, blocco, aria sotto la coppa
    s.olio += h * (ATTRITO_OLIO * m.attrito(i.omega) * i.omega + verso_olio - (15.0 + 1.2 * std::abs(i.velocita)) * (s.olio - i.ambiente)) / OLIO;
    s.pressione_olio += (pressione(i.omega, s.olio) - s.pressione_olio) * std::min(1.0, h / 0.25);   // l'ago e il tubicino
}

}  // namespace octane
