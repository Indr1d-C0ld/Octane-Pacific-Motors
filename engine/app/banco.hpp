#pragma once
// I numeri di un'auto con certi pezzi, misurati dal nucleo con le stesse prove delle riviste d'epoca. Girano in sottofondo e si tengono da parte.
// Se il banco se ne va prima della fine nessuno le aspetta: hanno la loro copia della scheda, e nel nucleo non c'è niente di condiviso.

#include <map>
#include <string>
#include <vector>

#include "lavoro.hpp"
#include "nucleo/collaudo.hpp"

namespace octane {

struct Numeri {
    double cv = 0, giri_cv = 0, nm = 0, giri_nm = 0, kg = 0;                            // subito: dalla curva del motore, al volano
    bool pronti = false;                                                                // il resto arriva quando le prove sono finite
    double t100 = 0, t400 = 0, v400 = 0, massima = 0, frenata = 0, calda = 0, tenuta = 0;   // s, s, km/h, km/h, m da 60 miglia/h, m alla quinta di fila, g
};

// Da che velocità si fanno le cinque frenate a freni caldi, km/h: centosessanta, o centodieci per chi a centosessanta non ci arriva
inline double da_caldi(const Scheda& s) { return s.anno < 1945 ? 110 : 160; }

class Banco {
public:
    // Le prove partono se ce ne sono meno di due in corso; altrimenti basta richiedere al quadro dopo
    const Numeri& chiedi(const std::string& chiave, const Scheda& s);
    bool pronti(const std::string& chiave);
    const Numeri& attendi(const std::string& chiave, const Scheda& s);                  // aspetta la fine: per foto e prove

private:
    struct Prova { Numeri n; std::vector<Lavoro<Numeri>> f; bool partita = false; };
    void raccogli(Prova& p, bool aspetta);
    std::map<std::string, Prova> prove_;
};

}  // namespace octane
