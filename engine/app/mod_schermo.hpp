#pragma once
// La schermata MOD: quelle che ci sono, i dati del gioco da guardare e copiare, la guida. Come le altre non sa niente di SDL:
// dice che cosa si è chiesto (aprire la cartella), e chi la apre lo fa. Le mod si provano e si applicano quando si torna al garage.

#include <functional>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "comandi.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/immagine.hpp"
#include "grafica/palette.hpp"
#include "grafica/tela.hpp"
#include "legenda.hpp"
#include "mod.hpp"

namespace octane {

class SchermataMod {
public:
    enum class Pagina { mie, dati, guida, N };
    SchermataMod(GestoreMod& g, const Legenda& l);

    void premi(const Lettore& l);
    void avanza(double dt) { tempo_ += dt; }
    void clicca(int x, int y);
    void rotella(int di);
    void disegna(Tela& t);
    bool finita() const { return finita_; }
    std::optional<std::string> cartella() { return std::exchange(cartella_, std::nullopt); }   // da aprire con il programma dei file
    const Palette& palette() const { return palette_; }

    void vai(Pagina p);
    Pagina pagina() const { return pagina_; }
    void sposta(int di);
    void lato(int di);                                   // sinistra e destra
    void conferma();
    void indietro();
    void importa(const std::string& file);               // un pacchetto lasciato sulla finestra
    void avvisa(const std::string& s, bool male) { avviso_ = s, male_ = male, fino_ = tempo_ + 5, guardato_ = -1; }

    // Per le prove e per le foto
    bool scegli(const std::string& id);                  // si mette su quella mod
    bool apri(const std::string& rel, int riga = 0);     // un file dei dati, a quella riga
    int riga() const { return riga_; }
    int righe() const { return static_cast<int>(voci_.size()); }
    const std::string& lavoro() const { return lavoro_; }   // la mod in cui finiscono le copie e i ritocchi

private:
    struct Voce { std::string scritta, id; std::function<void()> fa; };   // id vuoto: non è una mod
    struct Riga { std::string testo; int genere = 0; std::vector<std::string> voce; std::string valore; bool cambiata = false; };   // genere: 0 testo, 1 titolo, 2 numero, 3 sì o no, 4 commento
    void rifai();
    std::string nome(const std::string& id) const;       // quello scritto nel cartellino, o l'id se la mod non c'è
    void rifai_dati();
    void leggi_file();
    void ritocca(int di);
    const std::string& dove_lavorare();                  // ne crea una se non ce n'è
    std::vector<Voce> azioni(const Mod& m);
    void tenta(const std::function<void()>& f);
    void disegna_mie(Tela& t);
    void disegna_dati(Tela& t);
    void disegna_guida(Tela& t);
    void zona(Rettangolo r, std::function<void()> f) { zone_.emplace_back(r, std::move(f)); }

    GestoreMod& g_;
    const Legenda& legenda_;
    Palette palette_;
    Carattere piccolo_, doppio_;
    Pagina pagina_ = Pagina::mie;
    std::vector<Voce> voci_;
    int riga_ = 0, azione_ = 0;
    bool di_la_ = false, sicuro_ = false, finita_ = false, male_ = false;
    std::string lavoro_, avviso_;
    std::vector<std::string> file_;                      // i dati: cartelle chiuse e file di quella aperta
    std::vector<std::string> mostrati_;
    std::string aperta_, letto_;
    int quale_ = 0, cursore_ = 0;
    std::vector<Riga> testo_;
    std::optional<Immagine> disegno_;
    std::vector<std::pair<std::uint8_t, std::string>> guida_;   // 0 testo, 1 titolo, 2 titolo piccolo, 3 codice
    int guida_da_ = 0;
    double tempo_ = 0, fino_ = 0;
    mutable double guardato_ = -1;                       // quando si è controllato se c'è qualcosa da applicare
    mutable bool attesa_ = false;
    std::optional<std::string> cartella_;
    std::vector<std::pair<Rettangolo, std::function<void()>>> zone_;
};

}  // namespace octane
