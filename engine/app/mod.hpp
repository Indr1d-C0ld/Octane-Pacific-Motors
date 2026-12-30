#pragma once
// Le mod: cartelle di soli dati che cambiano il gioco senza toccarne i file. Si accendono, si ordinano, si copiano e si portano in giro da qui.
// Una mod è una cartella con dentro:
//   cartellino.toml   nome, autore, versione, descrizione, richiede, esclude, eredita
//   dati/…            file interi, con lo stesso percorso che hanno nella cartella data del gioco: prendono il posto di quelli, o si aggiungono
//   ritocchi/…        file TOML con le sole voci che cambiano: si fondono con quello che c'è già
//   testi.toml        le parole a schermo
// Ogni mod accesa si prova prima di usarla: se qualcosa non va resta ferma lei, dice dove e perché, e le altre vanno avanti.

#include <filesystem>
#include <functional>
#include <map>
#include <optional>
#include <string>
#include <vector>

namespace octane {

struct Mod {
    std::string id, nome, autore, versione, descrizione;
    std::filesystem::path dove;
    bool compresa = false;                               // arriva con il gioco: si accende e si copia, non si modifica
    bool accesa = false, in_uso = false;                 // in_uso: accesa, provata e dentro il gioco adesso
    std::vector<std::string> richiede, esclude;
    std::map<std::string, std::string> eredita;          // auto nuova -> auto da cui prende tutti i file che non porta
    std::vector<std::string> dati, ritocchi;             // percorsi come nella cartella data
    std::map<std::string, std::string> frasi;
    std::string errore;                                  // perché è ferma: file, riga e motivo
    std::vector<std::string> note;                       // che cosa copre di altre mod, che cosa aggiunge
    std::uintmax_t byte = 0;
};

class GestoreMod {
public:
    struct Cartelle { std::filesystem::path base, comprese, mie; };   // i dati del gioco, le mod che arrivano con lui, quelle di chi gioca
    static Cartelle normali();
    explicit GestoreMod(Cartelle c = normali(), bool leggi_subito = true);   // senza leggere: finché qualcuno non chiama rileggi() è come se le cartelle fossero vuote
    void chiudi();                                       // il gioco è finito bene: toglie il segnale. Se non ci arriva, la prossima volta le mod partono spente
    GestoreMod(const GestoreMod&) = delete;
    GestoreMod& operator=(const GestoreMod&) = delete;

    const std::vector<Mod>& tutte() const { return mod_; }   // nell'ordine in cui si mettono una sull'altra: l'ultima vince
    const Mod* trova(const std::string& id) const;
    void rileggi();                                      // qualcuno può aver messo, tolto o cambiato una cartella
    void accendi(const std::string& id, bool si);
    void sposta(const std::string& id, int di);          // più in là nell'ordine, o prima
    void spegni_tutte();
    void solo(const std::vector<std::string>& ids);      // queste e basta, in quest'ordine, senza scriverlo: per una prova
    bool da_applicare() const;                           // quello che si è scelto non è quello che è nel gioco
    void applica(const std::function<void(const std::string&)>& dice = {});   // prova le mod accese e mette in uso quelle sane. Non lancia: gli errori stanno in ogni mod
    const std::string& avviso() const { return avviso_; }   // da dire all'avvio

    // Farne di nuove. Lanciano std::runtime_error con un motivo da leggere
    std::string crea(const std::string& nome);           // una mod vuota ma completa; dà il suo id
    std::string copia(const std::string& id);            // una mod compresa, o un'altra, da cambiare come si vuole
    std::string copia_dato(const std::string& id, const std::string& rel);   // un file del gioco, intero, dentro la mod; dà il percorso
    void ritocca(const std::string& id, const std::string& rel, const std::vector<std::string>& voce, const std::string& valore);   // una voce sola: {"motore", "potenza_hp"}, o {"pilota", "rex", "borsa"}
    void butta(const std::string& id);                   // nel cestino, mai per sempre
    std::string esporta(const std::string& id);          // un pacchetto .octanemod, cioè uno zip; dà il percorso
    std::string importa(const std::filesystem::path& pacchetto);   // dà l'id
    std::vector<std::filesystem::path> pacchetti() const;   // quelli lasciati nella cartella delle mod, ancora da importare

    // I dati del gioco da guardare
    std::vector<std::string> elenco() const;             // tutti i percorsi, anche quelli portati dalle mod in uso
    std::string testo(const std::string& rel) const;     // com'è adesso, con le mod
    const Cartelle& cartelle() const { return c_; }

private:
    void leggi_ordine();
    void salva_ordine() const;
    void segnale(const std::string& id) const;           // la mod che si sta provando; vuoto: sono dentro tutte
    Mod leggi(const std::filesystem::path& dove, bool compresa) const;
    Mod& mia(const std::string& id);                     // lancia se non c'è o se è compresa
    std::string id_libero(const std::string& nome) const;
    std::vector<std::pair<std::string, std::string>> scelte() const;

    Cartelle c_;
    std::vector<Mod> mod_;
    std::vector<std::string> usate_;                     // le mod accese quando si è applicato, con la loro firma
    bool applicata_ = false, senza_ = false;             // senza_: si è chiesto di partire senza mod
    std::string avviso_;
};

}  // namespace octane
