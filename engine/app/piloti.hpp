#pragma once
// I rivali della pista (data/piloti.toml): che auto hanno, che pezzi ci hanno montato, come la guidano, che cosa dicono

#include <string>
#include <vector>

#include "gara.hpp"
#include "partita.hpp"

namespace octane {

struct Rivale {
    std::string id, nome, detto, sfida, vince, perde;
    Esemplare auto_;
    Mano mano;
    int borsa = 0, servono = 0;                 // dollari alla prima vittoria; quanti altri vanno battuti prima
};
std::vector<Rivale> carica_piloti(const std::string& percorso);   // lancia std::runtime_error con il nome del pilota e la voce sbagliata

// Fin dove il rivale accetta di puntare, visti i tempi delle due auto sui 400 metri (s): nessuno regala soldi a chi va più forte
int posta_massima(double mio, double suo);

}  // namespace octane
