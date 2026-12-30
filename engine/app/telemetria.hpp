#pragma once
// La telemetria: quello che le ruote, il motore e chi guida hanno fatto, dieci o cinquanta volte al secondo. Le ultime uscite restano su disco, da rileggere al tavolo.
// L'osservatore guarda la stessa fisica e ne tira fuori i conti del diario: chilometri, derapate, temperature, primati.

#include <string>
#include <vector>

#include "guida.hpp"

namespace octane {

class Partita;

struct Campione {
    float t = 0, metri = 0, kmh = 0, giri = 0, gas = 0, freno = 0, sterzo = 0, ax = 0, ay = 0, slitta = 0, acqua = 0, olio = 0, freni = 0;   // s, m, km/h, giri/min, 0-1, 0-1, gradi, g, g, m/s sotto le ruote motrici, °C, bar, °C
    int marcia = 0;
};

struct Traccia {
    std::string titolo, modello;                // «LITORANEA», «400 M CONTRO VEGA»; l'auto
    int giorno = 0;
    bool gara = false;
    double tempo = 0;                           // sui 400 metri, se è una gara; se no quanto è durata
    std::vector<Campione> punti;
    static Traccia leggi(const std::string& percorso);   // lancia std::runtime_error
    void scrivi(const std::string& percorso) const;      // un foglio di calcolo: una riga per campione
};

class Archivio {
public:
    static constexpr std::size_t QUANTE = 16;
    void apri(const std::string& cartella);     // vuota: resta tutto in memoria
    void metti(Traccia t);                      // in cima; le più vecchie si buttano, ma la gara migliore di ogni modello resta
    const std::vector<Traccia>& tracce() const { return tracce_; }   // dalla più nuova
    const std::string& guaio() const { return guaio_; }              // perché l'ultima non è finita su disco; vuoto se c'è andata. In memoria resta comunque

private:
    std::string cartella_, guaio_;
    std::vector<Traccia> tracce_;
    std::vector<std::string> file_;
    int prossima_ = 1;
};

class Osservatore {
public:
    Osservatore(Partita& p, const Guida& g, std::string titolo, bool gara);
    void guarda(bool traccia = true);           // una volta a quadro, dopo Guida::avanza. Senza traccia conta soltanto: dopo il traguardo non si registra più
    void chiudi(double tempo_gara = 0);         // l'uscita è finita: la traccia va in archivio, i conti nel diario

private:
    void versa();                               // i conti messi da parte passano al diario
    Partita& partita_;
    const Guida& g_;
    Traccia traccia_;
    std::map<std::string, double> conti_;       // si raccolgono e si versano due volte al secondo
    double prima_ = 0, campione_ = -1, versato_ = 0, derapata_ = 0, dritto_ = 0, veloce_ = 0, fuori_ = 0, urto_prima_ = 0;
    int marcia_ = 1, rientri_ = 0;
    bool acceso_ = true, davanti_ = false, strisciata_ = false, girata_ = false, caldo_ = false, secco_ = false;
    double imbardata_ = 0;
};

}  // namespace octane
