#pragma once
// Gli aiuti alla guida. Traducono i comandi del giocatore in quelli che darebbe un pilota attento: agiscono solo su
// pedali, volante e leva, mai sulla fisica. Spegnendoli l'auto è la stessa, cambia chi la guida.

#include "nucleo/veicolo.hpp"

namespace octane {

struct ComandiGiocatore {
    double gas = 0.0, freno = 0.0;     // 0..1
    double sterzo = 0.0;               // -1..1, positivo a sinistra
    double frizione = 0.0;
    double freno_a_mano = 0.0;
    int cambio = 0;                    // +1 e -1 sul fronte del tasto
    bool integrale = false, ridotte = false;   // leve del riduttore, per chi ce l'ha
};

struct Aiuti {
    double sterzo = 1.0;               // 0 volante diretto, 1 resta entro l'angolo utile e raddrizza da solo
    double trazione = 1.0;             // 0 spento, 1 dà solo la coppia che le ruote motrici scaricano
    double frenata = 1.0;              // 0 spento, 1 tiene le ruote appena sotto il bloccaggio
    bool frizione_automatica = true;
    bool cambio_automatico = true;

    static Aiuti turismo() { return {}; }
    static Aiuti sportivo() { return {0.6, 0.5, 0.5, true, false}; }
    static Aiuti esperto() { return {0.0, 0.0, 0.0, false, false}; }
};

class Pilota {
public:
    explicit Pilota(Aiuti a = {}) : a_(a) {}
    Comandi traduci(const ComandiGiocatore& g, const Veicolo& auto_, double dt, const Fondo& strada = {});   // la strada si vede
    Aiuti& aiuti() { return a_; }
    void regime_partenza(double omega) { omega_partenza_ = omega; }   // rad/s; zero: lo sceglie dal gas

private:
    double sterza(const ComandiGiocatore& g, const Veicolo& auto_, const Fondo& strada) const;
    double frizione(double gas, const Veicolo& auto_) const;
    double gas_utile(const Veicolo& auto_, double dt, const Fondo& strada);
    double freno_utile(const Veicolo& auto_, double dt, const Fondo& strada);
    int marcia(const ComandiGiocatore& g, const Veicolo& auto_, double dt);

    Aiuti a_;
    std::vector<double> cambiate_;     // regimi di cambiata, calcolati alla prima chiamata
    double omega_partenza_ = 0.0;
    double fiducia_gas_ = 1.0, fiducia_freno_ = 1.0;   // correzione della stima, da come rispondono le gomme
    int marcia_ = 1;
    double attesa_ = 0.0;
    double rilascio_ = 0.0;            // s da quando non si tocca nessun pedale
};

// Regime a cui conviene passare dalla marcia data alla successiva: dove la spinta della nuova supera quella attuale
double omega_cambiata(const Veicolo& v, int marcia);

}  // namespace octane
