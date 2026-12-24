#pragma once
// L'usato: che cosa si guasta a ogni modello e che cosa invece è normale (data/usato), chi vende (data/venditori.toml), gli annunci del giornale e la trattativa.
// Il giornale non si salva: nasce dal seme della partita e dal numero dell'edizione, e torna uguale ogni volta. Si salva solo quello che ha fatto chi gioca.

#include <array>
#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "partita.hpp"

namespace octane {

enum class Zona { fuori, cofano, sotto, dentro, prova, N };
constexpr int ZONE = static_cast<int>(Zona::N);

struct Difetto {
    std::string id, nome, segno, testo;
    std::string attrezzo;                       // vuoto: si vede a occhio nudo
    Zona zona = Zona::fuori;
    int costo = 0;
    std::vector<Modifica> cambia;
};
struct Stranezza { Zona zona = Zona::fuori; std::string segno, testo; };   // sembra un guasto e non lo è
struct Proposta {                               // un annuncio possibile per quel modello
    std::string chi, testo, storia, colore;
    std::array<double, 2> stato{0, 1};
    std::map<std::string, std::string> pezzi, stile;
    int prezzo = 0;                             // se non è zero, si chiede quello
};
struct Usato {                                  // data/usato/<id>.toml, più quello che vale per tutte (comuni.toml)
    std::array<int, 2> fascia{300, 900};
    int rarita = 0;                             // zero: sul giornale non ci va mai
    std::array<double, 2> km{40000, 160000};
    std::vector<Difetto> difetti;
    std::vector<Stranezza> normali;
    std::vector<Proposta> proposte;
    const Difetto* trova(const std::string& id) const;   // anche fra quelli comuni; nullo se non c'è
    static const Usato& di(const std::string& modello);  // si legge una volta sola; lancia std::runtime_error con la voce sbagliata
    static const std::vector<std::string>& modelli();    // quelli che si vendono, in ordine alfabetico
};

struct Venditore {
    std::string id, nome, luogo;
    double ricarico = 1, margine = 0.1, occhio = 0.5, onesta = 1, fretta = 0, permuta = 0;
    int pazienza = 4;
    std::vector<std::string> saluti;            // uno per annuncio: chi vende tre auto non ripete sempre la stessa frase
    std::string basso, contro, affare, basta, ammette, spiega, niente_permuta;
    static const std::vector<Venditore>& tutti();
    static const Venditore& di(const std::string& id);   // lancia std::runtime_error se non c'è
};

struct Indizio { Zona zona = Zona::fuori; std::string testo, spiega, difetto; };   // difetto vuoto: è una stranezza. Chi gioca legge solo il testo
struct Annuncio {
    std::string chiave;                         // «edizione.posto.modello»: la stessa finché dura
    const Venditore* chi = nullptr;
    std::string testo, storia;
    Esemplare auto_;                            // con i suoi difetti, che nessuno ha ancora trovato
    int prezzo = 0, minimo = 0;                 // quanto chiede il giorno che esce, e fin dove scende
    int esce = 0, scade = 0;                    // il primo e l'ultimo giorno
    std::vector<Indizio> segni;                 // quello che si può notare, zona per zona, mescolato
};

// Il giornale esce il lunedì e il giovedì; il giorno 1 è un lunedì
int edizione(int giorno);
int primo_giorno(int edizione);
const char* nome_giorno(int giorno);
std::vector<Annuncio> annunci(std::uint64_t seme, int giorno);   // quelli buoni oggi, i più freschi davanti
const std::string& saluto(const Annuncio& a);
int chiesto_oggi(const Annuncio& a, int giorno);         // chi ha fretta cala ogni giorno

// Quanto vale un'auto, in dollari: la fascia del modello, i chilometri, l'usura, i pezzi montati, meno quello che c'è da riparare.
// `tutto`: contano anche i difetti che chi gioca non ha ancora scoperto
int valore(const Esemplare& e, bool tutto = false);

// La trattativa: ogni mossa cambia lo stato e dice che cosa risponde chi vende
struct Mossa { enum class Esito { risponde, affare, basta } esito = Esito::risponde; std::string dice, nota; bool colpo = false; };   // colpo: il segno era un difetto vero
Trattativa apri(const Annuncio& a, int giorno, int fama);
bool nega(const Annuncio& a, int segno);      // chi vende dirà che è normale, e non è vero: il difetto resta da scoprire
Mossa contesta(const Annuncio& a, Trattativa& t, int segno);   // mette un segno sul tavolo
Mossa offri(const Annuncio& a, Trattativa& t, int dollari);    // il totale, permuta compresa
int permuta(const Annuncio& a, const Esemplare& mia);          // quanto riconosce per un'auto in cambio; zero se non la vuole

// Gli attrezzi del ferramenta
struct Attrezzo { const char *id, *nome, *testo; int prezzo; };
constexpr std::array<Attrezzo, 3> ATTREZZI{{{"torcia", "TORCIA ELETTRICA", "Sotto un'auto è sempre notte. Con questa si vede dove la vernice nera è troppo fresca.", 4},
                                            {"calamita", "CALAMITA", "Sulla lamiera tiene, sullo stucco no. La lezione più economica del mestiere.", 2},
                                            {"compressimetro", "COMPRESSIMETRO", "Si avvita al posto delle candele. Otto numeri, e il motore smette di raccontare storie.", 12}}};

}  // namespace octane
