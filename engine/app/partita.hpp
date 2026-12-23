#pragma once
// La partita: giorni, soldi, le auto in rimessa con i pezzi montati e quelli messi da parte, i libretti passati di mano. Si salva in un file di testo leggibile.

#include <algorithm>
#include <array>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "grafica/modello_auto.hpp"
#include "diario.hpp"
#include "guida.hpp"
#include "pezzi.hpp"
#include "telemetria.hpp"

namespace octane {

struct Tipo {                                   // quello che vale per ogni esemplare di quel modello
    std::string id;
    Scheda scheda;                              // com'è uscita dalla fabbrica
    Catalogo catalogo;
    ModelloAuto modello;
};

struct Esemplare {
    std::shared_ptr<const Tipo> tipo;
    std::string colore;
    Montaggio montati;
    std::vector<std::vector<bool>> scorte;      // per pezzo e scelta: vero se è già stato pagato
    std::vector<int> stile;                     // per ogni stile del catalogo, la scelta
    std::vector<std::vector<bool>> pagati;      // e quelle già pagate
    double benzina = 0, km = 0;
    std::array<double, SPIGOLI> ammaccatura{};
    std::array<double, 2> storta{};
    double record = 0, record_kmh = 0;          // il miglior tempo sul quarto di miglio, s, e la velocità d'uscita di quella volta; zero se non ha mai corso

    static Esemplare nuovo(const std::string& id);   // di serie, con mezzo serbatoio
    Scheda scheda(const Montaggio& m) const { return monta(tipo->scheda, tipo->catalogo, m); }
    std::string chiave(const Montaggio& m) const;   // la stessa per la stessa auto con gli stessi pezzi, le stesse tarature e, a passi di un decimo, la stessa usura
    double serbatoio() const { return scheda(montati).liquidi.serbatoio; }
    std::vector<Veste> veste(const std::vector<int>& scelte) const;
    std::map<std::string, std::string> arredo(const std::vector<int>& scelte) const;   // il posto di guida, dove non è di fabbrica
    int ruote() const { return cerchi(tipo->catalogo, montati, stile); }   // il disegno dei cerchi che ha adesso
    Allestimento allestimento() const;          // l'auto com'è adesso, pronta per la strada
    int modifiche() const;                      // quanti pezzi non sono di serie
    bool danneggiata() const;
    double usura_massima() const;               // del ricambio messo peggio
    void segna(const Veicolo& v, const Fatica& f);   // torna dalla strada: benzina e danni sono quelli di v, e quello che ha lavorato si è consumato
};

// Chi ha il libretto di che cosa, fra chi gioca e un rivale
struct Libretti {
    bool ceduto = false;                        // la sua auto l'ha persa: da allora corre con la riserva, che non mette in palio
    std::vector<Esemplare> presi;               // le auto che ha vinto a chi gioca, l'ultima in fondo: corre con quella finché non se la fa riprendere
};

// Com'è andata in pista, in soldi
struct Incasso {
    int borsa = 0, posta = 0;                   // dollari: dall'organizzazione e dal rivale (negativa se si è persa)
    bool prima_volta = false, record = false;
    int totale() const { return borsa + posta; }
};

enum class Conto { fatto, gia_cosi, pochi_soldi, non_va };   // non_va: manca un altro pezzo

class Partita {
public:
    static constexpr int CASSA_INIZIALE = 950, PAGA = 50, VERNICIATURA = 35;   // le cifre di gioco/
    static constexpr int PRESENZA = 10;         // a chi arriva secondo
    static constexpr double AL_GALLONE = 0.299, GALLONE = 3.785411784;         // il prezzo sull'insegna

    static Partita nuova();
    static Partita carica(const std::string& percorso);   // lancia std::runtime_error se il file c'è ma non si legge; se non c'è, partita nuova
    void salva() const;                         // dove è stata caricata; una partita senza file non si salva
    static std::string percorso_normale();      // ~/.local/share/octane/partita.toml

    Esemplare& attiva() { return rimessa[scelta]; }
    const Esemplare& attiva() const { return rimessa[scelta]; }

    int prezzo(int pezzo, int variante) const;  // zero se è già nelle scorte
    int prezzo_riparazione() const;
    int prezzo_benzina(double litri) const;
    Conto monta(int pezzo, int variante);       // quello che con il nuovo non va più torna di serie: i nomi restano in `tolti`
    bool tara(int taratura, int scatto);        // gratis; falso se quella taratura, con questi pezzi, non c'è
    Conto a_punto();                            // la fa chi se ne intende: tutte le tarature del motore sul loro ottimo
    int prezzo_ricambio(int r) const { return attiva().tipo->catalogo.ricambi.at(static_cast<std::size_t>(r)).prezzo; }
    Conto sostituisci(int ricambio);
    int prezzo_stile(int stile, int scelta) const;
    Conto vesti(int stile, int scelta);
    Conto vernicia(const std::string& colore);
    Conto ripara();
    Conto rifornisci(double litri);             // non oltre il pieno: paga solo quello che entra
    void lavora();
    void torna(const Guida& g);                 // dalla strada: benzina, chilometri e danni restano
    // Dopo una gara contro `rivale`: il giorno passa, la posta cambia tasca. tempo in s, zero se non è arrivata
    Incasso corsa(const std::string& rivale, int borsa, int posta, bool vinta, double tempo, double kmh);
    // Il libretto passa di mano. Se `vinta`, `sua` entra in rimessa; se no l'auto attiva va al rivale con tutte le sue scorte, e si torna a casa con un'altra.
    // Perdere l'ultima auto non si può: lancia std::logic_error
    void passa_libretto(const std::string& rivale, Esemplare sua, bool vinta);
    void al_volante(const std::string& id);     // per foto e prove: quell'auto diventa l'attiva, e se in rimessa non c'è ci arriva di serie
    bool cronometro(double tempo, double kmh);  // vero se è il nuovo record dell'auto
    bool battuto(const std::string& rivale) const { return std::find(battuti.begin(), battuti.end(), rivale) != battuti.end(); }

    // Un fatto che si conta: nel totale e per il modello al volante. Le chiavi che finiscono in _max e _min tengono il primato, le altre la somma
    void conta(const std::string& chiave, double quanto = 1) { diario.conta(attiva().tipo->id, chiave, quanto); }
    void annota(const std::string& tipo, const std::string& testo) { diario.annota(giorno, tipo, testo); }

    Diario diario;
    Archivio tracce;                            // le ultime uscite, di fianco al salvataggio
    std::vector<std::string> tolti;
    int giorno = 1, cassa = CASSA_INIZIALE;
    std::size_t scelta = 0;
    std::vector<std::string> battuti;           // i rivali della pista già battuti almeno una volta
    int vinte = 0, perse = 0, serie = 0;        // serie: vittorie di fila
    std::vector<Esemplare> rimessa;             // non è mai vuota
    std::map<std::string, Libretti> libretti;   // per rivale; chi manca non ha mai corso per il libretto

private:
    bool paga(int quanto);
    std::string percorso_;
};

}  // namespace octane
