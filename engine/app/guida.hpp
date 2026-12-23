#pragma once
// La guida su strada: le auto del nucleo fisico, un percorso, la costa attorno. La fisica avanza a passo fisso; il disegno legge lo stato e basta.

#include <array>
#include <memory>
#include <span>
#include <string>

#include "grafica/abitacolo.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/costa.hpp"
#include "grafica/foglio.hpp"
#include "grafica/modello_auto.hpp"
#include "nucleo/aiuti.hpp"
#include "nucleo/scontro.hpp"
#include "nucleo/veicolo.hpp"

namespace octane {

enum class Inquadratura { inseguimento, abitacolo, fianco, N };

// Un'auto sulla strada: la sua fisica, il suo pilota, la sua carrozzeria. Giocatore e rivale sono la stessa cosa
class Mezzo {
public:
    Mezzo(const std::string& id, const Percorso& p, const Costa& bordi, float corsia);

    void colloca(float s, double velocita, bool officina = false);   // benzina e temperature restano; officina: motore a posto e almeno dieci litri
    void passo(ComandiGiocatore& c);                           // un PASSO di fisica
    ComandiGiocatore pilota_automatico(double velocita) const; // tiene la sua corsia; velocita in m/s, rallenta da solo in curva
    PostoAuto posto_comune() const;                            // baricentro e prua sul mondo, in doppia precisione: per l'urto fra auto
    Posa a_terra() const;                                      // sotto l'auto, sul piano della strada
    float imbardata() const { return dir0 + static_cast<float>(veicolo->stato().imbardata); }

    ModelloAuto modello;
    std::unique_ptr<Veicolo> veicolo;
    Pilota pilota{Aiuti::turismo()};
    Comandi ultimi;
    Percorso::Posto posto{0, 0};
    float dir0 = 0, corsia;
    bool spostata = false;                                     // appena collocata a mano: i contatti in corso non valgono più
    std::shared_ptr<const FoglioAuto> sprite;
    Tinte tinte{}, tinte_freno{};                              // dai colori del foglio a quelli di quest'auto, a fanali spenti e accesi

private:
    Fondo fondo() const;
    std::span<const Barriera> barriere();                      // guardrail e scarpata attorno all'auto, nelle coordinate del suo stato
    const Percorso& p_;
    const Costa& bordi_;
    std::array<Barriera, 3> vicine_;
    V3 origine_;                                               // dove stava l'auto quando il suo tempo è cominciato
    std::array<double, 4> giro_{};
};

class Guida {
public:
    // rivale: id di un'altra auto, vuoto per guidare da soli
    Guida(const std::string& auto_id, const std::string& colore, const std::string& luogo, float partenza = 12.0f, double lancio = 0.0, const std::string& rivale = "",
          float davanti = 15.0f);                             // m: dove parte il rivale, negativo se dietro

    void avanza(double dt, const ComandiGiocatore& g);        // dt qualunque: dentro si fanno passi interi
    ComandiGiocatore pilota_automatico(double velocita) const { return io_.pilota_automatico(velocita); }
    void disegna(Tela& t, bool strumenti = true);

    void cambia_inquadratura() { vista_ = static_cast<Inquadratura>((static_cast<int>(vista_) + 1) % static_cast<int>(Inquadratura::N)); }
    void inquadra(Inquadratura v) { vista_ = v; }
    void cambia_aiuti();
    void soccorso();                                          // l'auto torna in corsia, ferma e riparata
    const char* nome_aiuti() const;
    const Palette& palette() const { return palette_; }
    const Veicolo& veicolo() const { return *io_.veicolo; }
    float posizione() const { return io_.posto.s; }
    float scarto() const { return io_.posto.d; }
    float distacco() const { return rivale_ ? rivale_->posto.s - io_.posto.s : 0.0f; }   // m, + se il rivale è davanti
    int rientri() const { return rientri_; }
    Abitacolo::Lettura lettura() const;                       // quello che segnano gli strumenti dell'abitacolo
    std::string messaggio() const;
    const Mezzo* rivale() const { return rivale_.get(); }
    const ContattoAuto& contatto() const { return contatto_; }

private:
    Sguardo sguardo() const;
    Sguardo retrovisore() const;
    void rifletti();
    // Incolla un'auto dove la vede `g`: sceglie la vista più vicina per angolo e distanza, poi muove la cassa sulle sospensioni di pixel interi
    void incolla(Tela& t, const Mezzo& m, const Sguardo& g, bool alta, int fondo) const;
    Costa::Comparsa comparsa(const Mezzo& m, const Sguardo& g, bool alta) const;

    Percorso percorso_;
    Costa costa_;
    Mezzo io_;
    std::unique_ptr<Mezzo> rivale_;
    ContattoAuto contatto_;                                    // fra io_ e rivale_
    Carattere piccolo_, medio_, doppio_, grande_;
    Abitacolo abitacolo_;
    Palette palette_;
    Tinte ombra_{};
    Tela specchio_;

    double resto_ = 0, tempo_ = 0;
    float camera_d_ = 0, camera_dir_ = 0;                      // chi insegue: scarto laterale e direzione, con un poco di ritardo
    Immagine cofano_;                                          // quello che si vede oltre il parabrezza, dal posto di guida
    float dado_ = 0, vdado_ = 0;                               // i dadi appesi: un pendolo mosso dall'accelerazione
    int livello_aiuti_ = 0, rientri_ = 0;
    Inquadratura vista_ = Inquadratura::inseguimento;
};

// Le due fasce delle viste esterne, come in gioco/: sopra il percorso e il rivale, sotto velocità, giri, livelli e messaggi
inline constexpr int FASCIA_ALTA = 36, FASCIA_BASSA = 436;
struct Quadro_corsa { const char* luogo; float percorso; std::string rivale, messaggio, aiuti; float distacco; bool c_e_rivale; double tempo; };
void disegna_strumenti(Tela& t, const Veicolo& v, const Comandi& c, const Abitacolo::Lettura& l, const Quadro_corsa& q, const Carattere& piccolo, const Carattere& doppio, const Carattere& grande);

}  // namespace octane
