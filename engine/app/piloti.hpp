#pragma once
// I rivali della pista (data/piloti.toml): che auto hanno, che pezzi ci hanno montato, come la guidano, che cosa dicono

#include <string>
#include <vector>

#include "gara.hpp"
#include "partita.hpp"

namespace octane {

struct Rivale {
    std::string id, nome, detto, sfida, vince, perde;
    std::string ha_la_tua, rivuole;             // quello che dice quando corre con un'auto vinta a chi gioca, e quando la sua l'ha persa
    std::string prende, cede;                   // e alla fine di una gara per il libretto
    Esemplare auto_, riserva;                   // la riserva la tira fuori quando ha perso il libretto della sua
    Mano mano;
    int borsa = 0, servono = 0;                 // dollari alla prima vittoria; quanti altri vanno battuti prima
    struct Lassu { double curve = 0.86; std::string sfida, vince, perde; } monte, colle, canale, valico;   // sul Passo, sulla Collina, all'Acquedotto e sul Passo Alto: quanta tenuta ha il coraggio di usare (sulla Collina, anche quanto vola sul dosso), e quello che dice lassù
    const Lassu& su(const std::string& luogo) const { return luogo == "collina" ? colle : luogo == "acquedotto" ? canale : luogo == "alto" ? valico : monte; }
    int colletta(const std::string& luogo) const { return borsa / 10 * (luogo == "alto" ? 7 : luogo == "collina" ? 6 : 5); }   // lassù non c'è un organizzatore: passa il cappello. Sulla Collina c'è più gente, e chi sale di notte sul Passo Alto non lo fa per due spiccioli
};
// Con che auto si presenta oggi: quella che ha vinto a chi gioca, se no la sua, se no la riserva
const Esemplare& auto_di(const Rivale& r, const Partita& p);
std::vector<Rivale> carica_piloti(const std::string& percorso);   // lancia std::runtime_error con il nome del pilota e la voce sbagliata

// Fin dove il rivale accetta di puntare, visti i tempi delle due auto sui 400 metri (s): nessuno regala soldi a chi va più forte
int posta_massima(double mio, double suo);

}  // namespace octane
