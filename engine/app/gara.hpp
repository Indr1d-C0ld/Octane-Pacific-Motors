#pragma once
// La gara sul quarto di miglio, con le regole vere: albero a cinque gialle, cronometro che scatta quando la ruota libera la fotocellula, vince chi arriva
// prima e non chi fa il tempo migliore. I due piloti hanno la stessa fisica e gli stessi comandi; qui si decide solo quando possono muoversi.

#include <array>
#include <optional>
#include <string>

#include "grafica/pista.hpp"
#include "guida.hpp"

namespace octane {

// Come guida chi sta nell'altra corsia
struct Mano {
    double stacco = 0.10, incerto = 0.05;       // s dal verde a quando molla la frizione, e quanto varia da una volta all'altra
    double giri = 1.0;                          // regime di partenza rispetto a quello giusto
    double piede = 1.0;                         // 1: dà solo la coppia che le gomme reggono; meno: pattina
};

// Il biglietto del cronometrista per una corsia. Tempi in secondi da quando l'auto ha lasciato la linea, velocità in km/h; zero se non ci è arrivata
struct Biglietto {
    double reazione = 0;                        // dal verde a quando la ruota libera la fotocellula: negativa se è partita prima
    bool partita = false, rossa = false, invasa = false;   // invasa: ha passato la mezzeria
    std::array<double, 5> parziali{};           // 60, 330, 660, 1000 e 1320 piedi
    double v_ottavo = 0, v_quarto = 0;
    double al_traguardo = 0;                    // sull'orologio della gara: chi ha questo numero più basso ha vinto
    double tempo() const { return parziali[4]; }
    bool valida() const { return !rossa && !invasa && parziali[4] > 0; }
};
inline constexpr std::array<double, 5> FOTOCELLULE{18.288, 100.584, 201.168, 304.8, 402.336};   // m dalla linea

// Il regime a cui conviene mollare la frizione, rad/s: si prova l'auto come facevano le riviste. Zero per gli automatici
double regime_ideale(const Scheda& s);

class Gara : public Direttore {
public:
    enum class Fase { in_linea, albero, corsa, frenata, finita };

    // Senza rivale è una prova contro il cronometro. `seme` decide gli imprevisti: stessa gara, stesso seme, stesso risultato
    Gara(const Allestimento& mia, const std::optional<Allestimento>& sua, const Mano& mano, std::uint32_t seme);

    void avanza(double dt, const ComandiGiocatore& g, bool molla);   // molla: si è appena lasciata la frizione
    void disegna(Tela& t, const std::string& nome_rivale);

    Guida& guida() { return guida_; }
    const Guida& guida() const { return guida_; }
    Fase fase() const { return fase_; }
    bool finita() const { return fase_ == Fase::finita; }
    // Per chi gioca non cambia più niente: ha tagliato il traguardo, ha invaso, o si sta già frenando. Chi se ne va adesso tiene il risultato; prima, si ritira
    bool decisa() const { return fase_ >= Fase::frenata || biglietti_[0].tempo() > 0 || biglietti_[0].invasa; }
    const Biglietto& mio() const { return biglietti_[0]; }
    const Biglietto& suo() const { return biglietti_[1]; }
    bool vinta() const;                         // contro il cronometro: arrivato e senza rossa
    double orologio() const { return t_; }
    QuadroSonoro suono() const { QuadroSonoro q = guida_.suono(); q.folla = folla_; return q; }
    double verde() const { return verde_; }     // quando si accende
    void salta() { if (fase_ == Fase::frenata) fase_ = Fase::finita; }
    std::string messaggio() const;

private:
    void prima(ComandiGiocatore& miei, ComandiGiocatore& suoi) override;
    void dopo() override;
    void semaforo();
    void lascia(Mezzo& m, double regime);
    void cronometra(std::size_t corsia, const Mezzo& m, double prima);

    Guida guida_;
    Mano mano_;
    Fase fase_ = Fase::in_linea;
    double t_ = 0, inizio_albero_ = 0, verde_ = 0, stacco_suo_ = 0, regime_mio_ = 0, regime_suo_ = 0, fine_ = 0;
    std::array<Biglietto, 2> biglietti_{};
    std::array<double, 2> x_{};                 // m dalla linea al passo di prima
    double folla_ = 0;
    bool molla_ = false, c_e_rivale_;
};

}  // namespace octane
