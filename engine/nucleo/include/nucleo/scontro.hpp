#pragma once
// Urto fra due auto. Le due sagome si compenetrano, la lamiera di entrambe si schiaccia e la spinta è uguale e contraria:
// la quantità di moto si conserva, l'energia si spende in lamiera e attrito.

#include <array>

#include "nucleo/veicolo.hpp"

namespace octane {

// Baricentro e prua in un riferimento comune alle due auto. Vanno calcolati in doppia precisione
struct PostoAuto {
    double x = 0.0, y = 0.0, direzione = 0.0;
};

// Uno per ogni coppia di auto, da conservare fra un passo e l'altro. Se un'auto viene spostata a mano: contatto = {}
struct ContattoAuto {
    bool attivo = false;
    bool faccia_a = true;                   // a chi appartiene la faccia colpita
    double nx = 0.0, ny = 0.0;              // normale da a verso b, negli assi di chi porta la faccia
    double massima = 0.0;                   // m, compenetrazione più profonda, media sulla larghezza
    double ritorno = 0.0;                   // quanta velocità restituisce, da 0 a 1
    double scarica = 0.0;                   // s da quando la lamiera non spinge più
    double assorbita = 0.0, resa = 0.0;     // J
    std::array<PuntoUrto, SPIGOLI> punti_a{}, punti_b{};
    // Da leggere per scintille e rumore
    double forza = 0.0;                     // N
    double striscio = 0.0;                  // m/s di una lamiera sull'altra
    double x = 0.0, y = 0.0;                // dove si toccano, nel riferimento comune
};

// Da chiamare una volta per coppia, dopo che tutte e due hanno fatto lo stesso passo
void scontra(Veicolo& a, const PostoAuto& pa, Veicolo& b, const PostoAuto& pb, ContattoAuto& c);

}  // namespace octane
