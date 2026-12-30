#pragma once
// La guida su strada: le auto del nucleo fisico, un percorso, la costa attorno. La fisica avanza a passo fisso; il disegno legge lo stato e basta.

#include <array>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <vector>

#include "grafica/abitacolo.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/foglio.hpp"
#include "grafica/luogo.hpp"
#include "grafica/modello_auto.hpp"
#include "nucleo/aiuti.hpp"
#include "nucleo/sciolto.hpp"
#include "nucleo/scontro.hpp"
#include "nucleo/veicolo.hpp"
#include "legenda.hpp"
#include "pezzi.hpp"
#include "suono.hpp"

namespace octane {

enum class Inquadratura { inseguimento, abitacolo, fianco, N };

// Un'auto pronta a uscire: la scheda con i pezzi che ha addosso, il colore, i segni dell'ultima volta
struct Allestimento {
    std::string id;                                            // sprite, modello e abitacolo
    Scheda scheda;
    std::string colore;                                        // vuoto: quello di listino
    std::array<double, 2> ribasso{0, 0};                       // m, davanti e dietro: di quanto la cassa sta più bassa del disegno
    double benzina = -1;                                       // litri; negativo: il pieno
    double miscela = -1;                                       // litri di quella del turbo, per chi la vuole; negativo: il pieno
    std::array<double, SPIGOLI> ammaccatura{};
    std::array<double, 2> storta{};
    Voce voce;
    std::vector<Veste> veste;                                  // tetto, cerchi, livrea e il resto, se non sono di fabbrica
    std::map<std::string, std::string> arredo;                 // volante, pomello, dadi e il resto del posto di guida
    int cerchi = 0;                                            // il disegno delle ruote, fra quelli dei fogli
    bool danni_restano = false;                                // il soccorso raddrizza le ruote ma la lamiera si paga in officina
    static Allestimento di_serie(const std::string& id, const std::string& colore = "");
};

// Le tinte di un'auto con quella luce addosso, da 0 (la luna) a 3 (un fascio in pieno): le luci di posizione restano accese
Tinte tinte_di_notte(const Tinte& giorno, const Tinte& luce, int quanta, bool frena);
Scheda in_quota(Scheda s, double densa);                       // la stessa auto con meno aria nei cilindri: `densa` 1 al mare

// Un'auto sulla strada: la sua fisica, il suo pilota, la sua carrozzeria. Giocatore e rivale sono la stessa cosa
class Mezzo {
public:
    Mezzo(const Allestimento& a, const Percorso& p, const Luogo& bordi, float corsia);
    Mezzo(const std::string& auto_id, const Percorso& p, const Luogo& bordi, float c) : Mezzo(Allestimento::di_serie(auto_id), p, bordi, c) {}

    void colloca(float s, double velocita, bool officina = false);   // benzina, temperature e danni restano; officina: tutto riparato e almeno dieci litri
    void passo(ComandiGiocatore& c);                           // un PASSO di fisica
    ComandiGiocatore pilota_automatico(double velocita) const; // tiene la sua corsia; velocita in m/s, rallenta da solo in curva
    PostoAuto posto_comune() const;                            // baricentro e prua sul mondo, in doppia precisione: per l'urto fra auto
    Posa a_terra() const;                                      // sotto l'auto, sul piano della strada
    const Percorso& strada() const { return p_; }
    float imbardata() const { return dir0 + static_cast<float>(veicolo->stato().imbardata); }

    struct Assetto { float z, becc; };
    Assetto assetto() const;                                   // della cassa sulle ruote: molle del nucleo più ribasso, m e rad (+ se il muso affonda)

    std::string id;
    Voce voce;
    int cerchi = 0;                                            // il disegno delle ruote nei fogli
    bool quattro_ruote = false, ridotte = false;               // le leve del riduttore, dove chi guida le ha lasciate
    bool capote = false;                                       // alzata; vale solo per le scoperte
    ModelloAuto modello;
    std::array<double, 2> ribasso{0, 0};
    std::unique_ptr<Veicolo> veicolo;
    float stacco() const;                                      // m: quanto le ruote stanno più su della strada; zero se anche una sola tocca
    Pilota pilota{Aiuti::turismo()};
    Comandi ultimi;
    Fatica fatica;                                             // quello che gomme, freni, frizione e motore hanno lavorato da quando è uscita
    Percorso::Posto posto{0, 0};
    float dir0 = 0, corsia;
    bool di_sotto = false;                                     // è uscita da un varco, e aspetta il carro attrezzi
    float cade = 0;                                            // m: quanto sta più in basso della strada; negativa se il pendio sale
    bool spostata = false;                                     // appena collocata a mano: i contatti in corso non valgono più
    bool in_linea = false;                                     // ferma alla partenza: freni tirati, frizione giù, la prima dentro. Il gas fa salire i giri
    double regime_linea = 0;                                   // rad/s: a che regime la tiene chi guida con il gas a fondo; zero: il gas va diretto al motore
    std::shared_ptr<const FoglioAuto> sprite;
    Tinte tinte{}, tinte_freno{};                              // dai colori del foglio a quelli di quest'auto, a fanali spenti e accesi
    std::array<std::array<Tinte, 4>, 2> di_notte{};            // le stesse due, per quanta luce c'è: solo dove è notte

private:
    Fondo fondo() const;
    std::span<const Barriera> barriere();                      // guardrail e scarpata attorno all'auto, nelle coordinate del suo stato
    void stanca();                                             // un PASSO di fatica
    Comandi alla_linea(const ComandiGiocatore& c) const;
    const Percorso& p_;
    const Luogo& bordi_;
    std::array<Barriera, 5> vicine_;
    V3 origine_;                                               // dove stava l'auto quando il suo tempo è cominciato
    std::array<double, 4> giro_{};
};

// Chi dirige una gara: a ogni passo di fisica decide che cosa fanno i due piloti, poi guarda dove sono arrivati
class Direttore {
public:
    virtual ~Direttore() = default;
    virtual void prima(ComandiGiocatore& miei, ComandiGiocatore& suoi) = 0;
    virtual void dopo() = 0;
};

std::string marca_di(const std::string& modello, double ritmo, const std::string& luogo);   // la stessa cosa, prima di partire

class Passo;
class Collina;
class Acquedotto;
class PassoAlto;
class Versante;

// Un barile in mezzo alla strada: i vuoti volano, quelli pieni d'acqua no
struct Barile {
    Sciolto corpo;
    std::array<ContattoSciolto, 2> contatti{};                 // con chi gioca e con il rivale
    Percorso::Posto posto{0, 0}, prima{0, 0};                  // adesso, e dove l'avevano messo
    bool pieno = false, sotto = false;                         // sotto: rotolato oltre il ciglio, non si vede più
    int colpito = -1;                                          // chi l'ha preso per primo: 0 chi gioca, 1 il rivale
    double volo = 0;                                           // m da dove stava
};

// Dove un muretto o un guardrail finisce su un varco: pietra o palo piantati in terra. Presi di punta fermano l'auto
struct Testa {
    Sciolto corpo;
    std::array<ContattoSciolto, 2> contatti{};                 // con chi gioca e con il rivale
    Percorso::Posto posto{0, 0};
};

class Guida {
public:
    // rivale: id di un'altra auto, vuoto per guidare da soli
    Guida(const std::string& auto_id, const std::string& colore, const std::string& luogo, float partenza = 12.0f, double lancio = 0.0, const std::string& rivale = "",
          float davanti = 15.0f)                              // m: dove parte il rivale, negativo se dietro
        : Guida(Allestimento::di_serie(auto_id, colore), luogo, partenza, lancio, rivale, davanti) {}
    Guida(const Allestimento& mia, const std::string& luogo, float partenza = 12.0f, double lancio = 0.0, const std::string& rivale = "", float davanti = 15.0f)
        : Guida(mia, luogo, rivale.empty() ? std::optional<Allestimento>{} : std::optional<Allestimento>{Allestimento::di_serie(rivale)}, partenza, lancio, davanti) {}
    Guida(const Allestimento& mia, const std::string& luogo, const std::optional<Allestimento>& rivale, float partenza, double lancio, float davanti);

    void avanza(double dt, const ComandiGiocatore& g);        // dt qualunque: dentro si fanno passi interi
    ComandiGiocatore pilota_automatico(double velocita) const { return io_.pilota_automatico(velocita); }
    void disegna(Tela& t, bool strumenti = true);

    void legenda(const Legenda& l) { legenda_ = &l; }          // i tasti di chi gioca, per le righe di aiuto
    const Legenda& legenda() const { return *legenda_; }
    void cambia_inquadratura() { vista_ = static_cast<Inquadratura>((static_cast<int>(vista_) + 1) % static_cast<int>(Inquadratura::N)); }
    void inquadra(Inquadratura v) { vista_ = v; }
    void ritmo(double k) { ritmo_ = k, lenta_ = lenta_ || k < 0.999; }   // a che velocità va il gioco. La fisica non lo sa: serve a non mescolare i tempi
    double ritmo() const { return ritmo_; }
    std::string marca() const;                                 // «lento», «mod» o niente: con quali altri tempi si confronta questa corsa
    void cambia_aiuti();
    void leva_quattro_ruote();                                // chi non ha il riduttore se lo sente dire
    void leva_ridotte();
    void soccorso();                                          // l'auto torna in corsia, ferma e riparata
    const char* nome_aiuti() const;
    const Palette& palette() const { return palette_; }
    const Veicolo& veicolo() const { return *io_.veicolo; }
    float posizione() const { return io_.posto.s; }
    float scarto() const { return io_.posto.d; }
    float distacco() const { return rivale_ ? rivale_->posto.s - io_.posto.s : 0.0f; }   // m, + se il rivale è davanti
    int rientri() const { return rientri_; }
    double chilometri() const { return io_.fatica.km; }       // fatti da quando si è partiti
    const Fatica& fatica() const { return io_.fatica; }
    Abitacolo::Lettura lettura() const;                       // quello che segnano gli strumenti dell'abitacolo
    std::string messaggio() const;
    void annuncia(const std::string& s) { annuncio_ = s; }    // una riga del direttore, che viene prima delle altre
    const Mezzo* rivale() const { return rivale_.get(); }
    Mezzo& mia() { return io_; }
    Mezzo* sua() { return rivale_.get(); }
    Luogo& luogo() { return *luogo_; }
    void dirige(Direttore* d) { direttore_ = d; }             // con un direttore il rivale non segue più chi gioca, e nessuno viene rimesso in strada da solo
    int aiuti() const { return livello_aiuti_; }              // 0 turismo, 1 sportivo, 2 esperto
    void aiuti(int livello);
    Inquadratura inquadratura() const { return vista_; }
    double tempo() const { return tempo_; }
    // Il quadro senza le fasce degli strumenti: chi ha le sue le scrive sopra
    void disegna_scena(Tela& t);
    QuadroSonoro suono() const;                               // quello che si sente da dove si guarda
    const std::vector<Barile>& barili() const { return barili_; }
    const std::vector<Testa>& teste() const { return teste_; }
    bool tocca(std::size_t chi) const;                         // sta toccando un barile o la testa di un muretto: 0 chi gioca, 1 il rivale
    const Passo* passo() const { return passo_; }             // nullo se la strada è un'altra
    const Collina* collina() const { return collina_; }
    const Acquedotto* acquedotto() const { return acquedotto_; }
    const PassoAlto* passo_alto() const { return passo_alto_; }   // che è anche un Passo: passo() lo restituisce lo stesso
    const Versante* versante() const { return versante_; }    // il Passo, la Collina, l'Acquedotto o il Passo Alto: dove si corre da un via a un arrivo
    void tira_su(bool mia, float da);                          // finita di sotto: torna in corsia a quel punto della strada, ferma e con la lamiera segnata
    const Carattere& piccolo() const { return piccolo_; }
    const Carattere& doppio() const { return doppio_; }
    const Carattere& grande() const { return grande_; }
    const ContattoAuto& contatto() const { return contatto_; }

private:
    Sguardo sguardo() const;
    Sguardo retrovisore() const;
    void rifletti();
    // Incolla un'auto dove la vede `g`: sceglie la vista più vicina per angolo e distanza, poi muove la cassa sulle sospensioni di pixel interi
    void incolla(Tela& t, const Mezzo& m, const Sguardo& g, bool alta, int fondo) const;
    Luogo::Comparsa comparsa(const Mezzo& m, const Sguardo& g, bool alta) const;
    void metti_barili(std::vector<Luogo::Comparsa>& scena, const Sguardo& g, bool di_fianco) const;
    void pianta_teste();
    void muovi_barili();                                       // un PASSO: rotolano, rimbalzano, si prendono in pieno
    void batti_teste();                                        // un PASSO: chi prende di punta la fine di un muretto
    bool batte(std::size_t chi, Sciolto& corpo, ContattoSciolto& c);   // vero quando il contatto comincia adesso
    bool da_destra() const { return rivale_ || luogo_->ripresa().sempre_da_destra; }
    float centro_fianco() const;                               // m lungo la strada: dove punta chi guarda di fianco
    void fuma(const Mezzo& m, float h);
    void accendi_fari() const;                                 // di notte: dice al luogo dove puntano le auto
    const Tinte& tinte_di(const Mezzo& m) const;
    void abbaglia(Tela& t, const Mezzo& m, const Sguardo& g, float ang, int fondo) const;   // i fanali accesi di chi viene incontro
    void incolla_fumo(Tela& t, const Sguardo& g, std::size_t quale) const;

    const Legenda* legenda_ = &Legenda::di_serie();
    Percorso percorso_;
    std::unique_ptr<Luogo> luogo_;
    Direttore* direttore_ = nullptr;
    Mezzo io_;
    std::unique_ptr<Mezzo> rivale_;
    const Passo* passo_ = nullptr;
    const Collina* collina_ = nullptr;
    const Acquedotto* acquedotto_ = nullptr;
    const PassoAlto* passo_alto_ = nullptr;
    const Versante* versante_ = nullptr;
    std::vector<Barile> barili_;
    std::vector<Testa> teste_;
    int botti_ = 0;                                            // barili e teste di muretto presi da chi gioca, e quanto forte l'ultimo: per chi suona
    double botto_ = 0, botto_da_ = 9;
    ContattoAuto contatto_;                                    // fra io_ e rivale_
    Carattere piccolo_, medio_, doppio_, grande_;
    Abitacolo abitacolo_;
    Palette palette_;
    Tinte ombra_{};
    Tela specchio_;
    Tinte buio_{};                                             // l'abitacolo di notte: si legge solo quello che è acceso
    struct Sbuffo { V3 p; float eta = 0, vita = 0, raggio = 0; std::uint32_t seme = 0; };
    std::vector<Sbuffo> fumo_;                                 // delle gomme che slittano
    float da_fumare_ = 0;
    std::uint32_t sbuffi_ = 0;

    double resto_ = 0, tempo_ = 0;
    bool danni_restano_ = false;
    std::string annuncio_, avvisa_leva_;
    double leva_da_ = 99;                                      // s dall'ultima mossa alle leve del riduttore
    std::optional<Sguardo> dal_ciglio_;                       // chi insegue si ferma lì, quando l'auto va di sotto
    int coda_ = 0;                                             // pixel di coda che uscirebbero dal fondo della scena: di tanto si abbassa lo sguardo di chi insegue
    float camera_d_ = 0, camera_dir_ = 0;                      // chi insegue: scarto laterale e direzione, con un poco di ritardo
    Immagine cofano_;                                          // quello che si vede oltre il parabrezza, dal posto di guida
    float dado_ = 0, vdado_ = 0;                               // i dadi appesi: un pendolo mosso dall'accelerazione
    double ritmo_ = 1;
    std::string nome_luogo_;
    bool lenta_ = false;                                       // anche solo per un momento
    int livello_aiuti_ = 0, rientri_ = 0;
    Inquadratura vista_ = Inquadratura::inseguimento;
};

// I fogli di un'auto, letti una volta sola finché qualcuno li tiene. Chi la guarda da fermo prende le pagine che gli servono, e le ultime auto guardate restano
// pronte: si può richiamare a ogni quadro. Chi la guida li vuole interi, e le ultime due restano pronte per la prossima corsa
inline constexpr std::size_t AUTO_PRONTE = 10;                 // in un quadro se ne vedono al massimo tre
std::shared_ptr<const FoglioAuto> fogli_di(const std::string& id);
std::size_t fogli_in_memoria();                                // quante auto ci sono adesso fra quelle guardate, chiunque le tenga
std::shared_ptr<const FoglioAuto> fogli_interi(const std::string& id);
// Dal colore di listino alle tinte degli sprite: riempie il banco di vernice e ridipinge le seconde tinte. Lancia std::runtime_error se il colore non c'è
// `cerchi` è il disegno montato. `vere`: la rampa che può prendere il colore più lontano da quelli fissi (-1 nessuna), e se una carrozzeria neutra può cedere la sua
struct Vere { int libera = -1; bool cede = true; };
Tinte tinte_auto(Palette& p, const ModelloAuto& m, const std::string& colore, Rampa banco, const std::vector<Veste>& veste, int cerchi, Vere vere = {});

// Le due fasce delle viste esterne, come in gioco/: sopra il percorso e il rivale, sotto velocità, giri, livelli e messaggi
inline constexpr int FASCIA_ALTA = 36, FASCIA_BASSA = 436;
struct Quadro_corsa { const char* luogo; float percorso; std::string rivale, messaggio, aiuti; float distacco; bool c_e_rivale; double tempo; const Legenda* legenda; };
void disegna_strumenti(Tela& t, const Veicolo& v, const Comandi& c, const Abitacolo::Lettura& l, const Quadro_corsa& q, const Carattere& piccolo, const Carattere& doppio, const Carattere& grande);

}  // namespace octane
