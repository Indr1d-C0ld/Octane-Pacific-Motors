#pragma once
// I pezzi dell'officina. Ogni auto ha il suo catalogo (data/officina/<id>.toml); un pezzo montato cambia i numeri della Scheda, e il nucleo
// simula l'auto che ne esce: nessun bonus fuori dalla fisica.

#include <array>
#include <string>
#include <vector>

#include "nucleo/scheda.hpp"
#include "suono.hpp"

namespace octane {

struct Modifica { std::string campo; char segno = '='; double valore = 0; std::string testo; };   // «sezione.campo», poi = * + -

struct Scelta {
    std::string nome, testo;
    int prezzo = 0;
    int figura = 0;                             // quale disegno sul motore in sezione
    std::array<double, 2> ribasso{0, 0};        // m, davanti e dietro: positivo se la cassa scende
    std::vector<Modifica> cambia;
};
struct Pezzo {
    std::string id, nome;
    std::vector<Scelta> scelte;                 // la prima è quella di serie
    int trova(const std::string& scelta) const { for (std::size_t i = 0; i < scelte.size(); ++i) if (scelte[i].nome == scelta) return static_cast<int>(i); return -1; }
};

using Montaggio = std::vector<int>;             // per ogni pezzo del catalogo, la scelta montata

struct Catalogo {
    std::string motore;                         // il disegno della sezione: data/sprite/officina/motore_<nome>
    std::string scoppi;                         // la bancata di ogni scoppio nell'ordine d'accensione, D o S
    std::vector<Pezzo> pezzi;
    static Catalogo carica(const std::string& percorso);   // lancia std::runtime_error con file e pezzo
    int trova(const std::string& id) const;     // -1 se quest'auto non ce l'ha
    Montaggio di_serie() const { return Montaggio(pezzi.size(), 0); }
};

// La scheda dell'auto con quei pezzi. Prima i valori assoluti, poi fattori e aggiunte: l'ordine dei pezzi non conta
Scheda monta(const Scheda& di_serie, const Catalogo& c, const Montaggio& m);
std::array<double, 2> ribasso(const Catalogo& c, const Montaggio& m);
Voce voce(const Catalogo& c, const Montaggio& m, const Scheda& s);   // come suona

}  // namespace octane
