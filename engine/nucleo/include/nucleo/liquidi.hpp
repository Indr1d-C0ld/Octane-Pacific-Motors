#pragma once
// Benzina, acqua e olio: quello che leggono gli strumenti. Non cambiano le prestazioni; solo a serbatoio vuoto il motore si spegne.

#include "nucleo/motore.hpp"
#include "nucleo/scheda.hpp"

namespace octane {

struct StatoLiquidi {
    double benzina = 0.0;          // litri nel serbatoio
    double acqua = 0.0;            // °C nella testata, dove sta il bulbo
    double olio = 0.0;             // °C nella coppa
    double pressione_olio = 0.0;   // bar sopra l'atmosfera
    bool bolle = false;            // l'acqua ha raggiunto l'ebollizione
};

class Liquidi {
public:
    Liquidi(const DatiLiquidi& d, const Motore& m);

    StatoLiquidi a_regime() const;                    // pieno e caldo, come dopo qualche chilometro
    StatoLiquidi a_freddo(double ambiente) const;     // pieno, fermo da una notte

    struct Ingressi {
        double omega = 0.0;        // rad/s
        double litri = 0.0;        // bruciati in questo passo
        double velocita = 0.0;     // m/s, l'aria sul radiatore
        double ambiente = 20.0;    // °C
    };
    void avanza(StatoLiquidi& s, const Ingressi& i, const Motore& m, double h) const;

private:
    double pressione(double omega, double olio) const;

    DatiLiquidi d_;
    double omega_minimo_;
    double calore_, radiatore_;    // J/K di acqua e ghisa, W/K del radiatore a 60 miglia/h
};

}  // namespace octane
