#pragma once
// La partita: giorni, soldi, le auto in rimessa con i pezzi montati e quelli messi da parte, i libretti passati di mano. Si salva in un file di testo leggibile.

#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "grafica/modello_auto.hpp"
#include "diario.hpp"
#include "economia.hpp"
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

struct Guasto { std::string id; bool noto = false; double si_scopre = 0; };   // un difetto di data/usato; finché non è noto si scopre da solo a quel chilometraggio
struct Passaggio { int giorno = 0; std::string testo; };                      // una riga del passaporto dell'auto
struct Vendita {                                // l'annuncio di chi gioca
    int chiede = 0;                             // dollari; zero se non è in vendita
    bool dichiara = true;                       // dice i difetti che conosce
    std::string chi;                            // chi ha fatto un'offerta, e quanto; vuoto se nessuno
    int offerta = 0, fino = 0;                  // fino a che giorno vale
};

struct Esemplare {
    std::shared_ptr<const Tipo> tipo;
    std::string colore;
    Montaggio montati;
    std::vector<std::vector<bool>> scorte;      // per pezzo e scelta: vero se è già stato pagato
    std::vector<int> stile;                     // per ogni stile del catalogo, la scelta
    std::vector<std::vector<bool>> pagati;      // e quelle già pagate
    double benzina = 0, km = 0;
    double miscela = 0;                         // litri di acqua e metanolo, per i turbo che la vogliono
    std::array<double, SPIGOLI> ammaccatura{};
    std::array<double, 2> storta{};
    std::vector<Guasto> guasti;                 // quelli che ha, scoperti o no: pesano sulla scheda comunque
    std::vector<Passaggio> storia;              // da dove viene
    std::vector<std::array<std::string, 3>> sospesi;   // roba pagata che adesso nessun catalogo conosce, perché la sua mod è spenta: scorte o stile, quale pezzo, quale scelta
    Vendita vendita;
    double scalati = 0;                         // i chilometri che il contachilometri non dice
    int pagata = 0;                             // dollari
    double record = 0, record_kmh = 0;          // il miglior tempo sul quarto di miglio, s, e la velocità d'uscita di quella volta; zero se non ha mai corso

    struct Primato { double s = 0, kmh = 0; };
    std::map<std::string, Primato> a_parte;     // il quarto di miglio delle corse «lento» e «mod»
    Primato primato(const std::string& marca) const { if (marca.empty()) return {record, record_kmh}; const auto q = a_parte.find(marca); return q == a_parte.end() ? Primato{} : q->second; }

    static Esemplare nuovo(const std::string& id);   // di serie, con mezzo serbatoio
    Scheda scheda(const Montaggio& m) const;    // con quei pezzi, e con i guasti che ha
    Esemplare senza(const std::string& difetto = {}) const;   // la stessa auto senza quel difetto; senza nome: sana del tutto, per confrontarla con com'era in fabbrica
    int guasti_noti() const { return static_cast<int>(std::count_if(guasti.begin(), guasti.end(), [](const Guasto& g) { return g.noto; })); }
    std::string chiave(const Montaggio& m) const;   // la stessa per la stessa auto con gli stessi pezzi, le stesse tarature e, a passi di un decimo, la stessa usura
    double serbatoio() const { return scheda(montati).liquidi.serbatoio; }
    std::vector<Veste> veste(const std::vector<int>& scelte) const;
    std::map<std::string, std::string> arredo(const std::vector<int>& scelte) const;   // il posto di guida, dove non è di fabbrica
    bool capote() const { return capote_su(tipo->catalogo, stile); }
    int ruote() const { return cerchi(tipo->catalogo, montati, stile); }   // il disegno dei cerchi che ha adesso
    Allestimento allestimento() const;          // l'auto com'è adesso, pronta per la strada
    int modifiche() const;                      // quanti pezzi non sono di serie
    bool danneggiata() const;
    double usura_massima() const;               // del ricambio messo peggio
    void segna(const Veicolo& v, const Fatica& f);   // torna dalla strada: benzina e danni sono quelli di v, e quello che ha lavorato si è consumato
    std::vector<std::string> scopri();          // i guasti che a questo punto si sono fatti sentire: diventano noti, e ne dà i nomi
};

// Una trattativa aperta con chi vende: quello che si è guardato, quello che si è detto
struct Trattativa {
    int chiede = 0, minimo = 0, pazienza = 0;   // adesso
    int viste = 0;                              // le zone guardate, un bit per una
    std::vector<int> segnati, sul_tavolo;       // i segni annotati sul taccuino, e quelli già detti
    enum class Stato { aperta, comprata, rotta } stato = Stato::aperta;
    int amico = -1;                             // il segno che ha trovato chi ti ha accompagnato
};
struct Annuncio;
struct Ritorno { int giorno = 0, quanto = 0; std::string testo; };   // un compratore che si è accorto di qualcosa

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

struct Difetto;
enum class Conto { fatto, gia_cosi, pochi_soldi, non_va };   // non_va: manca un altro pezzo

class Partita {
public:
    // le cifre fisse stanno in data/regole.toml: economia()
    static constexpr double GALLONE = 3.785411784;

    static Partita nuova();
    static Partita carica(const std::string& percorso);   // lancia std::runtime_error se il file c'è ma non si legge; se non c'è, partita nuova
    // Come carica, ma tiene le copie degli ultimi avvii accanto al salvataggio: se quello non si legge lo mette da parte e riprende dalla copia più nuova che va
    static Partita riprendi(const std::string& percorso);
    void salva() const;                         // dove è stata caricata; una partita senza file non si salva. Non lancia: se non ci riesce lo dice guaio(), e si riprova più tardi
    const std::string& guaio() const { return guaio_; }     // perché l'ultimo salvataggio non è riuscito; vuoto se è andato
    const std::string& avviso() const { return avviso_; }   // che cosa è successo riprendendola, da dire all'avvio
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
    int prezzo_miscela() const;
    Conto rabbocca();                           // la miscela del turbo, fino al pieno
    Conto rifornisci(double litri);             // non oltre il pieno: paga solo quello che entra
    void lavora();
    void passa_giorno();                        // ++giorno, e nel frattempo qualcuno legge gli annunci: le novità restano in `novita`
    // L'usato. Le auto comprate entrano in rimessa e diventano l'attiva
    Trattativa& tratta(const Annuncio& a);      // quella aperta con quell'annuncio; se non c'è si apre adesso
    Conto compra(const Annuncio& a, int dollari, int in_cambio = -1);   // in_cambio: l'auto della rimessa che si lascia lì, già contata nel prezzo
    Conto chiama_amico(const Annuncio& a);      // trova un difetto vero, se ce n'è uno che non si è ancora annotato
    Conto prendi_attrezzo(const std::string& id);
    bool ha(const std::string& attrezzo) const { return std::find(attrezzi.begin(), attrezzi.end(), attrezzo) != attrezzi.end(); }
    Conto revisione();                          // dell'auto attiva: vengono fuori tutti i difetti
    Conto aggiusta(const std::string& guasto);  // uno di quelli noti, sull'auto attiva
    Conto metti_in_vendita(std::size_t quale, int dollari, bool dichiara);   // zero dollari: si toglie l'annuncio, gratis
    bool vendi(std::size_t quale, bool al_lotto);   // a chi ha fatto l'offerta, o subito al lotto. Falso se non si può: l'ultima auto non si vende
    void torna(const Guida& g);                 // dalla strada: benzina, chilometri e danni restano
    // Dopo una gara contro `rivale`: il giorno passa, la posta cambia tasca. tempo in s, zero se non è arrivata
    Incasso corsa(const std::string& rivale, int borsa, int posta, bool vinta, double tempo, double kmh);
    // Lo stesso sul Passo, sulla Collina e all'Acquedotto, dove si tengono conti a parte. arrivata: è arrivata in fondo
    // luogo: «passo», «collina» o «acquedotto», ognuno con i suoi conti
    Incasso corsa_su(const std::string& luogo, const std::string& rivale, int colletta, int posta, bool vinta, bool arrivata);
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
    int giorno = 1, cassa = economia().cassa;
    std::size_t scelta = 0;
    std::vector<std::string> battuti;           // i rivali della pista già battuti almeno una volta
    int vinte = 0, perse = 0, serie = 0;        // serie: vittorie di fila
    std::vector<Esemplare> rimessa;             // non è mai vuota
    struct Deposito { std::string di, pilota, id, testo; };   // un'auto di una mod spenta: aspetta com'era, e torna quando torna la mod
    std::vector<Deposito> deposito;
    std::map<std::string, Libretti> libretti;   // per rivale; chi manca non ha mai corso per il libretto
    std::uint64_t seme = 1969;                  // da qui nasce il giornale: ogni partita ha il suo
    std::map<std::string, Trattativa> trattative;   // per annuncio, finché dura
    std::vector<std::string> attrezzi;
    std::vector<Ritorno> ritorni;
    std::vector<std::string> novita;            // quello che è successo nei giorni passati, da dire a chi gioca
    int fama = 0;                               // da -3 a 3: come se ne parla fra chi compra e chi vende

private:
    bool paga(int quanto);
    void accogli(const std::string& di, const std::string& pilota, const std::string& id, const std::string& testo);   // in rimessa, fra i libretti presi, o in deposito
    static std::string copia(const std::string& percorso, int k);
    std::string percorso_, avviso_;
    mutable std::string guaio_;
};

}  // namespace octane
