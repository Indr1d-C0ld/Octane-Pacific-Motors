#pragma once
// Il cartellino che scende quando si raggiunge un obiettivo: dovunque si sia, in garage, per strada o in pista

#include <deque>

#include "grafica/caratteri.hpp"
#include "grafica/foglio.hpp"
#include "partita.hpp"

namespace octane {

class Notifiche {
public:
    Notifiche();
    void avanza(double dt, Partita& p);         // controlla due volte al secondo, scrive nel registro e mette in fila i cartellini
    void disegna(Tela& t) const;
    void mostra(const Obiettivo& o) { coda_.push_back(&o); }   // per foto e prove
    int rintocchi() const { return rintocchi_; }   // uno per cartellino, quando compare: lo suona la sintesi
    void per_strada(bool si) { strada_ = si; }   // i cartellini possono aspettare il garage: si sceglie nelle impostazioni
    bool ferme() const { return coda_.empty(); }

private:
    static constexpr double DURA = 4.6;         // s, ognuno
    Carattere piccolo_, doppio_;
    FoglioCose icone_;
    std::deque<const Obiettivo*> coda_;         // il primo è quello che si vede
    double da_ = 0, controllo_ = 0;
    int rintocchi_ = 0;
    bool strada_ = false;
    bool aspetta() const;
};

}  // namespace octane
