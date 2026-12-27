#pragma once
// Il diario della partita: tutto quello che si conta, le cose successe giorno per giorno, gli obiettivi raggiunti.
// Chi fa qualcosa chiama conta() o primato(); chi guarda chiede quanto(). Gli obiettivi stanno in data/obiettivi.toml e si controllano da soli.

#include <iosfwd>
#include <map>
#include <string>
#include <utility>
#include <vector>

namespace octane {

struct Obiettivo {
    std::string id, nome, testo, categoria, conta;
    int grado = 0;                              // 0 bronzo, 1 argento, 2 oro, 3 platino, 4 impresa
    double soglia = 1;
    bool sotto = false;                         // un tempo: si raggiunge scendendo sotto la soglia
    bool segreto = false;                       // finché non arriva si vede solo l'indizio
    std::string serie;                          // la serie a cui appartiene, vuota per le imprese
};
struct Obiettivi {
    std::vector<Obiettivo> tutti;               // in ordine di categoria e serie
    std::vector<std::pair<std::string, std::string>> categorie;   // id e nome
    static Obiettivi carica(const std::string& percorso);   // lancia std::runtime_error con la voce sbagliata
    static const Obiettivi& del_gioco();        // data/obiettivi.toml, letto una volta sola
    const Obiettivo* trova(const std::string& id) const;
};

class Diario {
public:
    struct Nota { int giorno = 0; std::string tipo, testo; };
    static constexpr std::size_t NOTE = 600;    // le più vecchie si buttano

    void conta(const std::string& modello, const std::string& chiave, double quanto = 1);   // _max e _min tengono il primato, le altre chiavi la somma. modello vuoto: solo il totale
    bool primato(const std::string& modello, const std::string& chiave, double valore);     // vero se nel totale è il nuovo primato
    void annota(int giorno, const std::string& tipo, const std::string& testo);

    // Una corsa che non si confronta con le altre: «lento» al rallentatore, «mod» con un'auto o una strada cambiate da una mod. Le somme valgono, i primati vanno in un cassetto loro
    std::string a_parte;
    static bool da_confrontare(const std::string& chiave);   // vero per tempi, velocità e misure di guida; falso per cassa, rimessa e serie
    double di(const std::string& modello, const std::string& chiave) const;   // zero se non è mai successo; modello vuoto: il totale
    // Un conto per nome; «vinte:*» quante chiavi cominciano così; «modelli:km:50» quanti modelli hanno quel conto almeno a 50; «ford_v8_tudor_1932|km» di un modello
    double quanto(const std::string& espressione) const;
    double avanzamento(const Obiettivo& o) const;   // da 0 a 1
    bool raggiunto(const std::string& id) const { return sbloccati.count(id) > 0; }
    std::vector<const Obiettivo*> controlla(int giorno, const Obiettivi& o);   // quelli raggiunti adesso, che da qui in poi lo sono per sempre

    void scrivi(std::ostream& o) const;         // le tabelle [diario] in fondo al salvataggio; le rilegge la Partita

    std::map<std::string, double> conti;        // «km» il totale, «<modello>|km» di quel modello
    std::vector<Nota> note;
    std::map<std::string, int> sbloccati;       // obiettivo e giorno
};

}  // namespace octane
