#pragma once
// Benzina, acqua e olio: quello che leggono gli strumenti. Non cambiano le prestazioni; solo a serbatoio vuoto il motore si spegne.

#include "nucleo/motore.hpp"
#include "nucleo/scheda.hpp"

namespace octane {

inline constexpr double SOFFIO_A_SECCO = 0.07;   // bar: quel che resta al turbo quando la miscela è finita

struct StatoLiquidi {
    double benzina = 0.0;          // litri nel serbatoio
    double acqua = 0.0;            // °C nella testata, dove sta il bulbo; ad aria è la temperatura delle teste
    double olio = 0.0;             // °C nella coppa
    double pressione_olio = 0.0;   // bar sopra l'atmosfera
    bool bolle = false;            // l'acqua ha raggiunto l'ebollizione; ad aria mai
    double miscela = 0.0;          // litri di acqua e metanolo: finita, il turbo non spinge più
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
        double soffio = 0.0;       // bar nel motore
    };
    void avanza(StatoLiquidi& s, const Ingressi& i, const Motore& m, double h) const;

private:
    double pressione(double omega, double olio) const;

    DatiLiquidi d_;
    double omega_minimo_;
    double calore_, radiatore_;    // J/K di acqua e ghisa, W/K del radiatore a 60 miglia/h
    double omega_potenza_, blocco_olio_;
};

}  // namespace octane
