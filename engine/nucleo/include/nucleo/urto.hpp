#pragma once
// Urti contro guardrail, scarpate e muri. Una barriera è una linea; l'auto la tocca con gli spigoli della sagoma. L'energia
// si spende schiacciando lamiera e barriera, che lavorano come due molle in serie e si scaricano restituendo poco.

#include <array>
#include <limits>
#include <span>

#include "nucleo/scheda.hpp"

namespace octane {

enum class TipoBarriera { guardrail, scarpata, muro };

// Coordinate del mondo, le stesse di StatoVeicolo::x e y. Su una strada curva si passa la tangente nel punto più vicino
// all'auto, aggiornata a ogni passo: l'id deve restare lo stesso per tutto il tratto continuo.
struct Barriera {
    int id = 0;
    TipoBarriera tipo = TipoBarriera::guardrail;
    double x = 0.0, y = 0.0;       // un punto della linea
    double nx = 0.0, ny = 1.0;     // normale unitaria, verso la strada
    double da = -std::numeric_limits<double>::infinity();   // m lungo la tangente (ny, -nx): dove comincia e dove finisce
    double a = std::numeric_limits<double>::infinity();
};

// Gli otto spigoli della sagoma
enum Spigolo { MUSO_S, MUSO_D, FIANCO_AS, FIANCO_AD, FIANCO_PS, FIANCO_PD, CODA_S, CODA_D, SPIGOLI };

struct Sagoma {
    std::array<double, SPIGOLI> x{}, y{};   // m dal baricentro
    double rigidezza = 0.0;                 // N/m di uno spigolo del muso
    explicit Sagoma(const DatiTelaio& t, double dal_baricentro_all_asse_ant);
    Sagoma() = default;
};

struct PuntoUrto {
    bool attivo = false;
    int id = -1;
    double massima = 0.0;      // m, affondamento più profondo di questo contatto
    double lamiera = 0.0;      // m, la parte presa dall'auto
    double prima = 0.0;        // m, l'ammaccatura che c'era già: la sagoma non cambia a contatto in corso
    double picco = 0.0;        // N
};

struct StatoUrto {
    std::array<PuntoUrto, SPIGOLI> punti;
    // Adesso: per scintille, rumore e scossoni della camera
    double forza = 0.0;        // N, normale alla barriera
    double striscio = 0.0;     // m/s lungo la barriera
    int spigolo = -1;          // il più premuto
    // L'ultimo urto, contato da quando l'auto tocca a quando resta scarica per tre decimi
    int urti = 0;
    double velocita = 0.0;     // m/s, verso la barriera all'inizio
    double energia = 0.0;      // J dissipati
    double piega = 0.0;        // m, quanto ha ceduto la barriera
    double picco_g = 0.0;
    int sfondata = -1;         // id della barriera che ha ceduto: resta aperta fino a Veicolo::ripara()
    double libera = 1.0;       // s dall'ultima volta che una barriera ha spinto
    // Quel che resta sull'auto finché non la si ripara
    std::array<double, SPIGOLI> ammaccatura{};   // m
    std::array<double, 2> storta{};              // rad, ruote anteriori sinistra e destra
};

struct ForzaUrto {
    double fx = 0.0, fy = 0.0, mz = 0.0;         // assi dell'auto
    double mx = 0.0, my = 0.0;                   // Nm sulla cassa, perché la barriera non spinge al baricentro
};

ForzaUrto avanza_urto(StatoUrto& st, const Sagoma& s, std::span<const Barriera> barriere, double x, double y, double imbardata,
                      double u, double v, double r, double baricentro, double massa, double h);

}  // namespace octane
