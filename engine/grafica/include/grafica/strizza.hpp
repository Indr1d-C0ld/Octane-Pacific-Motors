#pragma once
// Fogli stretti (.fgs): gli stessi pixel di un PNG e del suo elenco .fgl in meno di un terzo dello spazio, senza perderne uno.
// Un pixel si prevede dai vicini, dallo stesso punto nella vista specchiata e dallo stesso punto nel cerchio di partenza; si salva solo la sorpresa.
// Solo conti fra interi: lo stesso file dà gli stessi pixel su ogni macchina.

#include <cstdint>
#include <functional>
#include <memory>
#include <string>
#include <vector>

#include "grafica/foglio.hpp"

namespace octane {

struct Disegno { float angolo = 0; std::string strato; Vignetta v; };
struct FoglioDisteso { Immagine im; std::vector<Disegno> disegni; };

// Quello che sta fuori dai ritagli non si vede mai e non si salva. I ritagli si reimpaginano come in tools/stile/fogli.py
std::vector<std::uint8_t> strizza(const FoglioDisteso& f);

// Prima l'elenco e le misure, subito; poi i pixel, a blocchi che si possono distendere insieme, uno per thread. Lancia std::runtime_error se il file è rovinato
class FoglioStretto {
public:
    explicit FoglioStretto(std::vector<std::uint8_t> dati);
    ~FoglioStretto();
    FoglioStretto(FoglioStretto&&) noexcept;
    int blocchi() const;
    void distendi(int blocco);
    FoglioDisteso& foglio();

private:
    struct Dentro;
    std::unique_ptr<Dentro> d_;
};

FoglioDisteso leggi_stretto(const std::string& percorso);                        // tutto insieme, con più thread
// f(0) … f(quanti − 1) su più thread. A differenza di in_parallelo (resa.hpp) passa avanti gli errori di chi legge e si può chiamare da qualunque thread
void leggi_insieme(int quanti, const std::function<void(int)>& f);
std::vector<std::uint8_t> leggi_file(const std::string& percorso);
FoglioDisteso leggi_disteso(const std::string& base);                            // base.png e base.fgl

}  // namespace octane
