#pragma once
// L'auto in movimento. Corpo rigido con sei gradi di libertà, quattro ruote che girano per conto loro, motore e
// trasmissione. Assi: x avanti, y a sinistra, z in alto. Passo fisso, nessun numero casuale: stessi comandi, stesso moto.

#include <array>
#include <optional>

#include "nucleo/freni.hpp"
#include "nucleo/gomma.hpp"
#include "nucleo/liquidi.hpp"
#include "nucleo/motore.hpp"
#include "nucleo/scheda.hpp"
#include "nucleo/trasmissione.hpp"
#include "nucleo/urto.hpp"

namespace octane {

inline constexpr double PASSO = 1.0 / 240.0;   // s
inline constexpr int SOTTOPASSI = 4;

// Quel che arriva alla meccanica, dopo gli eventuali aiuti
struct Comandi {
    double gas = 0.0, freno = 0.0;     // 0..1
    double sterzo = 0.0;               // rad alla ruota, positivo a sinistra
    double frizione = 0.0;             // pedale: 1 tutto premuto
    double freno_a_mano = 0.0;
    int marcia = 1;                    // -1 retro, 0 folle, 1.. avanti
    bool avviamento = false;
    bool integrale = false;            // chi ha la trazione inseribile: leva sulle quattro ruote motrici
    bool ridotte = false;              // e sul rapporto corto, che entra solo quasi da fermi
};

// Il suolo sotto le quattro ruote
struct Fondo {
    std::array<double, 4> aderenza{1.0, 1.0, 1.0, 1.0};   // 1 asfalto asciutto
    std::array<double, 4> quota{0.0, 0.0, 0.0, 0.0};      // m, irregolarità
    double pendenza = 0.0;             // rad, positiva in salita
    double inclinazione = 0.0;         // rad, positiva con il lato sinistro più alto
    double ambiente = 20.0;            // °C
    double densita_aria = 1.225;
};

struct StatoRuota {
    double omega = 0.0;                // rad/s
    StatoGomma gomma;
    double carico = 0.0;               // N
    double fx = 0.0, fy = 0.0;         // N, assi della ruota
    double impegno = 0.0;              // 1 al limite di aderenza
    double compressione = 0.0;         // m rispetto all'assetto statico, positiva se la molla è più schiacciata
    double freno = 20.0;               // °C
};

struct StatoVeicolo {
    double tempo = 0.0;
    double x = 0.0, y = 0.0, imbardata = 0.0;           // nel mondo
    double u = 0.0, v = 0.0, r = 0.0;                   // m/s e rad/s, assi dell'auto
    // Cassa rispetto all'assetto statico. Beccheggio positivo: muso giù; rollio positivo: lato sinistro in su
    double z = 0.0, beccheggio = 0.0, rollio = 0.0;
    double vz = 0.0, vbeccheggio = 0.0, vrollio = 0.0;
    double ax = 0.0, ay = 0.0;                          // m/s²
    double percorso = 0.0;                              // m
    std::array<StatoRuota, 4> ruote;
    double omega_motore = 0.0;
    double farfalla = 0.0;
    double sterzo = 0.0;                                // rad alla ruota
    bool acceso = true;
    int marcia = 1;
    double cambiata = 0.0;                              // s che mancano alla fine dell'innesto
    double rapporto_da = 0.0;                           // automatico: rapporto di partenza della cambiata
    double coppia_albero = 0.0;                         // Nm all'uscita del cambio
    double sovrapressione = 0.0;                        // bar, turbo o compressore
    bool integrale = false, ridotte = false;            // che cosa è innestato adesso
    double carburante = 0.0;                            // litri consumati
    StatoLiquidi liquidi;
    StatoUrto urto;
};

struct PostoAuto;
struct ContattoAuto;
struct Sciolto;
struct ContattoSciolto;

class Veicolo {
public:
    explicit Veicolo(Scheda scheda, double carico = 75.0);   // carico: persone e bagagli in kg

    void passo(const Comandi& c, const Fondo& f = {}, std::span<const Barriera> barriere = {});   // avanza di PASSO
    void lancia(double velocita, int marcia);                // in moto rettilineo, tutto già in rotazione

    void ripara() { st_.urto = {}; }                         // toglie ammaccature e ruote storte
    // I danni di un'altra copia della stessa auto o di un salvataggio, riportati nei limiti degli urti veri. Nessun contatto in corso
    void danni(const std::array<double, SPIGOLI>& ammaccatura, const std::array<double, 2>& storta);
    double rifornisci(double litri);                         // restituisce quanti ce ne stanno
    double rabbocca(double litri);                           // la miscela del turbo, se la vuole; restituisce quanti ce ne stanno
    void raffredda(double ambiente);                         // motore spento da una notte; la benzina non cambia
    void liquidi(const StatoLiquidi& s) { st_.liquidi = s; }   // da un'altra copia della stessa auto o da un salvataggio
    void freni(const std::array<double, 4>& gradi);          // °C, AS AD PS PD: per ripartire con i freni ancora caldi, invece che a 20 °C

    const Scheda& scheda() const { return s_; }
    const Sagoma& sagoma() const { return sagoma_; }
    const Motore& motore() const { return motore_; }
    const StatoVeicolo& stato() const { return st_; }
    double giri() const;                                     // giri al minuto
    double velocita() const;                                 // m/s
    double massa() const { return massa_; }
    double carico_statico(int ruota) const { return statico_[ruota]; }
    double rapporto(int marcia) const;                       // totale, ponte e ridotte compresi
    bool motrice(int ruota) const;                           // se il motore spinge quella ruota, adesso
    double omega_motrici() const;                            // rad/s, media delle ruote motrici: per il cambio, dopo il ponte
    double resa_soffio() const { return motore_.resa_soffio(st_.omega_motore, st_.sovrapressione); }   // 1 con il turbo in pressione o senza
    double braccio_ant() const { return a_; }                // m dal baricentro all'asse
    double braccio_post() const { return b_; }

private:
    friend void scontra(Veicolo& a, const PostoAuto& pa, Veicolo& b, const PostoAuto& pb, ContattoAuto& c);
    friend void travolgi(Veicolo& v, const PostoAuto& p, Sciolto& o, ContattoSciolto& c);
    void colpisci(const ForzaUrto& f, double h);             // una spinta esterna che dura h
    void sottopasso(const Comandi& c, const Fondo& f, std::span<const Barriera> barriere, double h);
    double coppia_motrice(const Comandi& c, const std::array<double, 4>& resistente, double h);
    void soffia(double farfalla, double h);                  // la pressione del turbo o del compressore

    Scheda s_;
    Motore motore_;
    Liquidi liquidi_;
    std::optional<Convertitore> convertitore_;
    Sagoma sagoma_;
    StatoVeicolo st_;
    double massa_ = 0.0, massa_cassa_ = 0.0;
    double a_ = 0.0, b_ = 0.0;
    double jz_ = 0.0, jy_ = 0.0, jx_ = 0.0;
    double arco_ant_ = 0.0, arco_post_ = 0.0;                // molla e gomma in serie, N/m
    double inerzia_ruota_ = 0.0;
    double albero_post_ = 0.0;                               // Nm sull'albero che va al ponte dietro: è quello che torce la cassa
    std::array<double, 4> statico_{};
    std::array<double, 4> compressione_prec_{};
};

}  // namespace octane
