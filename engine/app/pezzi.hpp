#pragma once
// L'officina. Ogni auto ha il suo catalogo (data/officina/<id>.toml): pezzi che si montano, tarature che si girano a mano, ricambi che si consumano.
// Tutti e tre cambiano i numeri della Scheda, e il nucleo simula l'auto che ne esce: nessun bonus fuori dalla fisica.

#include <array>
#include <map>
#include <string>
#include <utility>
#include <vector>

#include "nucleo/scheda.hpp"
#include "suono.hpp"

namespace octane {

enum class Reparto { motore, trasmissione, telaio, carrozzeria, N };

struct Modifica { std::string campo; char segno = '='; double valore = 0; std::string testo; };   // «sezione.campo», poi = * + -
struct Condizione { std::string pezzo; std::vector<std::string> scelte; };   // quel pezzo dev'essere uno di questi

struct Scelta {
    std::string nome, testo;
    int prezzo = 0;
    int figura = 0;                             // quale disegno sul motore in sezione; per le camme, quanto zoppica il minimo
    std::string motore;                         // se la scelta è un altro motore: il suo disegno in sezione
    int presa = -1;                             // e la presa d'aria che ha di serie
    std::string scoppi;                         // e il suo ordine d'accensione, se non è quello del motore di fabbrica: cambia la voce
    int ruote = -1;                             // il disegno del cerchio che monta (data/modelli: 0 di fabbrica, poi le altre ruote)
    bool soffia = false;                        // un compressore: si sente
    std::array<double, 2> ribasso{0, 0};        // m, davanti e dietro: positivo se la cassa scende
    std::vector<Modifica> cambia;
    std::vector<Condizione> vuole;              // senza questi non si monta
    std::map<std::string, double> sposta;       // di quanto sposta il punto giusto di una taratura, nelle sue unità
    std::map<std::string, double> logora;       // quanto più in fretta consuma un ricambio
    std::vector<std::string> era;               // come si chiamava nei salvataggi di prima
};
struct Pezzo {
    std::string id, nome, icona;
    Reparto reparto = Reparto::motore;
    int alzata = 0;                             // pixel di ponte che servono per lavorarci
    std::vector<Scelta> scelte;                 // la prima è quella di serie
    int trova(const std::string& scelta) const; // -1 se non c'è; vale anche il nome di prima
};

// Quello che si registra con le mani: gratis, quante volte si vuole. Un ottimo c'è, e si sposta con i pezzi montati
struct Taratura {
    struct Curva { std::string campo; double ottimo = 0, perdita = 0; };   // campo × (1 - perdita (x - ottimo)²), e di serie vale 1
    std::string id, nome, icona, testo, unita;
    double da = 0, a = 0, passo = 1, serie = 0;
    int decimali = 0, alzata = 0;
    bool al_banco = false;                      // si gira anche dal banco prova, guardando la curva
    std::vector<Curva> curve;
    std::vector<Modifica> cambia;               // per ogni unità di scarto dal valore di serie
    std::array<double, 2> ribasso{0, 0};        // m per unità di scarto
    std::vector<std::string> posizioni;         // se ha solo due o tre posizioni, come si chiamano
    std::vector<Condizione> vuole;
    int scatti() const { return static_cast<int>((a - da) / passo + 1.5); }
    int di_serie() const { return static_cast<int>((serie - da) / passo + 0.5); }
    double valore(int scatto) const { return da + passo * scatto; }
    std::string scritto(int scatto) const;      // «8°», «1,7 BAR», «FORO DAVANTI»
};

// Quello che si consuma. Il nucleo dice quanto lavoro ha fatto; a uno è finito, e va peggio come dicono le sue modifiche
struct Ricambio {
    std::string id, nome, icona, testo, misura; // misura: km, gomme, freni, frizione o giri
    std::string pezzo;                          // montarne uno nuovo di questo gruppo lo riporta a zero
    int prezzo = 0, alzata = 0;
    double durata = 1;                          // chilometri, megajoule, o minuti di motore a tutta
    std::vector<Modifica> cambia;               // da finito
};

// L'aspetto: non cambia un numero della fisica. Ogni auto dice quali zone si possono ritingere e con che cosa, e come si può arredare il posto di guida
struct Veste { std::string zona; std::array<int, 3> tinta{-1, -1, -1}; };   // negativa: come la carrozzeria
struct Stile {
    struct Scelta {
        std::string nome, testo;
        int prezzo = 0, ruote = -1;             // ruote: un altro disegno di cerchio
        std::vector<Veste> veste;
        std::map<std::string, std::string> arredo;   // le voci dell'abitacolo che cambia: volante, pomello, dadi, statuina, plancia (grafica/abitacolo.hpp)
    };
    std::string id, nome, icona;
    float gradi = 90;                           // da che parte si guarda l'auto mentre si sceglie: 90 di fianco, 35 di tre quarti dietro, 145 davanti
    std::vector<Scelta> scelte;                 // la prima è quella di fabbrica
    int trova(const std::string& scelta) const;
};

struct Montaggio {
    std::vector<int> pezzi;                     // per ogni pezzo del catalogo, la scelta montata
    std::vector<int> tarature;                  // per ogni taratura, lo scatto
    std::vector<double> usura;                  // per ogni ricambio, da 0 nuovo a 1 finito
    int& operator[](std::size_t i) { return pezzi[i]; }
    int operator[](std::size_t i) const { return pezzi[i]; }
    int& at(std::size_t i) { return pezzi.at(i); }
    int at(std::size_t i) const { return pezzi.at(i); }
    std::size_t size() const { return pezzi.size(); }
    bool operator==(const Montaggio&) const = default;
};

// Quanto ha lavorato un'auto fuori dal garage
struct Fatica {
    double km = 0, gomme = 0, freni = 0, frizione = 0, giri = 0;   // km, MJ, MJ, MJ, minuti a regime di potenza
    double di(const std::string& misura) const;
};

struct Catalogo {
    std::string motore;                         // il disegno della sezione: data/sprite/officina/motore_<nome>
    std::string scoppi;                         // la bancata di ogni scoppio nell'ordine d'accensione, D o S
    std::vector<Pezzo> pezzi;                   // in ordine di reparto
    std::vector<Taratura> tarature;
    std::vector<Ricambio> ricambi;
    std::vector<Stile> stili;
    struct { std::string chi, testo; int prezzo = 0; } messa_a_punto;   // chi la fa meglio di te, e quanto vuole
    static Catalogo carica(const std::string& percorso);   // lancia std::runtime_error con file e pezzo
    int trova(const std::string& id) const;     // -1 se quest'auto non ce l'ha
    int trova_taratura(const std::string& id) const;
    int trova_ricambio(const std::string& id) const;
    int trova_stile(const std::string& id) const;
    Montaggio di_serie() const;
    bool va_bene(const std::vector<Condizione>& vuole, const Montaggio& m) const;
    std::string manca(const std::vector<Condizione>& vuole, const Montaggio& m) const;   // «TESTE: IN ALLUMINIO», vuoto se va bene
    // Monta una scelta e rimette di serie quello che con lei non va più. Restituisce i nomi dei pezzi tolti
    std::vector<std::string> monta(Montaggio& m, std::size_t pezzo, int scelta) const;
    double ottimo(const Taratura& t, const Montaggio& m) const;   // il punto giusto del motore con quei pezzi
    double persa(const Montaggio& m) const;     // quanta potenza manca perché il motore è fuori punto, 0-1
    void a_punto(Montaggio& m) const;           // tutte le tarature del motore sul loro ottimo
};

// La scheda dell'auto montata così. Prima i valori assoluti, poi fattori e aggiunte, poi tarature e usura: l'ordine dei pezzi non conta
Scheda monta(const Scheda& di_serie, const Catalogo& c, const Montaggio& m, const std::vector<const std::vector<Modifica>*>& guasti = {},   // i guasti pesano per ultimi
             std::string* fuori = nullptr);     // un numero impossibile si riporta comunque nei limiti; qui dentro c'è scritto quale
Modifica leggi_guasto(const std::string& riga);   // «motore.potenza_hp * 0.93»: solo * + -; lancia std::runtime_error se il campo non c'è
std::array<double, 2> ribasso(const Catalogo& c, const Montaggio& m);
Voce voce(const Catalogo& c, const Montaggio& m, const Scheda& s);   // come suona
struct Figure { std::string motore; int presa = 0, scarico = 0; };
Figure figure(const Catalogo& c, const Montaggio& m);                // come si disegna al banco
bool capote_su(const Catalogo& c, const std::vector<int>& stile);      // una scoperta gira a capote giù, se lo stile non dice altro; per le altre: ha il tetto tagliato
int cerchi(const Catalogo& c, const Montaggio& m, const std::vector<int>& stile);   // il disegno delle ruote: decide lo stile, poi il pezzo montato
double logorio(const Catalogo& c, const Montaggio& m, const Ricambio& r);   // quanto più in fretta si consuma con i pezzi montati

}  // namespace octane
