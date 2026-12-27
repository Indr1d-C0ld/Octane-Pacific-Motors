#pragma once
// Dove sta davvero un file del gioco. Di serie nella cartella dei dati; con le mod accese, dove dice l'ultima che lo porta.
// Chi apre un file passa da dato(): il resto del gioco scrive sempre il percorso di serie e non sa che le mod esistono.

#include <functional>
#include <map>
#include <memory>
#include <mutex>
#include <set>
#include <string>
#include <vector>

namespace octane {

void strati_dati(const std::string& base, std::map<std::string, std::string> sopra);   // «auto/x.toml» -> il file da leggere al suo posto. Vuoto: il gioco com'è
std::string dato(const std::string& percorso);                       // quello di serie se nessuno lo copre
bool c_e_dato(const std::string& percorso);
std::vector<std::string> elenco_dati(const std::string& cartella, const std::string& estensione);   // percorsi di serie, in ordine, anche dei file che ci sono solo in una mod
bool coperto(const std::string& inizio);                              // una mod accesa porta un file che comincia così: «auto/ford_v8»
unsigned giro_dati();                                                // cresce ogni volta che gli strati cambiano: chi tiene in memoria un file lo rilegge

// Le parole a schermo cambiate da una mod: «GIORNO #» -> «DAY #», dove # sta per un numero qualunque. Passano di qui tutte quelle che si disegnano
void frasi_dati(std::map<std::string, std::string> frasi);
bool ci_sono_frasi();
std::string tradotta(const std::string& s);                          // uguale se nessuno la cambia
void gia_tradotta(const std::string& riga);                           // un pezzo di una frase andata a capo: non si traduce un'altra volta
void raccogli_frasi(std::set<std::string>* dove);                    // per chi traduce: da qui in poi ci finisce tutto quello che si disegna. nullptr: basta
std::string con_cancelletti(const std::string& s);                   // «GIORNO 12» -> «GIORNO #»

// Una cosa letta una volta sola, finché gli strati non cambiano. Quelle vecchie restano vive: qualcuno può averne ancora un riferimento
template <class T, class F> const T& letto(F leggi) {
    static std::mutex m;
    static std::vector<std::unique_ptr<const T>> tutte;
    static unsigned giro = 0;
    const std::lock_guard<std::mutex> chiave(m);
    if (const unsigned ora = giro_dati(); tutte.empty() || giro != ora) tutte.push_back(std::make_unique<const T>(leggi())), giro = ora;   // se non si legge, la prossima volta ci si riprova
    return *tutte.back();
}

}  // namespace octane
