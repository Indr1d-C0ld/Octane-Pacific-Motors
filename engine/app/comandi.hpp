#pragma once
// I comandi: che cosa fa ogni tasto e ogni leva, e come si sente. Qui non c'è SDL: si parte dagli Ingressi e si arriva alle azioni.
//   Preset      un file di data/comandi, o esportato da chi gioca: a chi appartiene, come si chiamano i suoi tasti, disposizione e regolazioni
//   Profilo     la copia di un preset che chi gioca ha per quel suo pad, con la taratura delle sue leve
//   LibroComandi  tutto quello che si salva: tastiera, un profilo per ogni pad visto, la libreria
//   Lettore     un quadro alla volta: quali azioni scattano e quanto valgono

#include <array>
#include <map>
#include <optional>
#include <string>
#include <vector>

#include "nucleo/aiuti.hpp"
#include "piattaforma/ingressi.hpp"

namespace octane {

enum class Azione { gas, freno, sterzo_sinistra, sterzo_destra, marcia_su, marcia_giu, frizione, freno_a_mano, partenza, vista, soccorso, aiuti, strumenti, da_sola, quattro_ruote, ridotte, pausa,
                    su, giu, sinistra, destra, conferma, indietro, gira_sinistra, gira_destra, suono, schermo_intero, comandi, impostazioni, ripristina, N };
inline constexpr std::size_t AZIONI = static_cast<std::size_t>(Azione::N);

enum Contesto : unsigned { STRADA = 1, PISTA = 2, MENU = 4, OVUNQUE = 7 };   // dove un'azione ha senso: lo stesso tasto può farne due se non si incontrano mai

struct DatiAzione {
    const char *id, *nome, *spiega;
    unsigned contesti;
    bool leva;                                                   // conta quanto si preme, non solo se
    bool ripete;                                                 // tenuta premuta torna a scattare
    bool serve;                                                  // senza non si gioca: un comando deve restarle
    std::array<Controllo, 2> pad;
    std::array<int, 2> tasti;
};
const DatiAzione& dati(Azione a);
std::optional<Azione> azione(const std::string& id);
inline std::size_t idx(Azione a) { return static_cast<std::size_t>(a); }
inline std::size_t idx(Controllo c) { return static_cast<std::size_t>(c); }

const char* id_controllo(Controllo c);                           // come si scrive nei file
Controllo controllo(const std::string& id);                      // `nessuno` se non c'è
std::string nome_tasto(int tasto);                               // come si legge su una tastiera italiana
std::string id_tasto(int tasto);
int tasto(const std::string& id);                                // 0 se non c'è

// Come si sentono le leve. Ogni voce ha la sua riga in REGOLE
struct Regole {
    double zona_sinistra = 0.10, zona_destra = 0.10, fondo_levette = 0.96;
    double curva_sterzo = 2.0, sterzo_massimo = 1.0, dolcezza = 0.0;
    double zona_grilletti = 0.04, fondo_grilletti = 0.96, curva_gas = 1.2, curva_freno = 1.2;
    double pedali_s = 0.0;                                       // grilletti a scatto, tutto o niente: in quanto tempo il pedale arriva in fondo
    double frizione_s = 0.35;                                    // un tasto non ha mezza corsa: in quanto tempo il piede si rialza
    double vibra = 0.7, vibra_motore = 0.5, vibra_gomme = 0.8, vibra_urti = 1.0;
};
struct Regola { const char *id, *nome, *spiega, *gruppo; double da, a, passo; double Regole::*campo; int decimali; bool cento; };
const std::vector<Regola>& regole();

struct ManoTastiera { double andata = 2.6, ritorno = 5.5, pedali = 0.0; };   // quanto in fretta si gira un volante che ha solo un tasto; s per arrivare in fondo al pedale
struct RegolaTasti { const char *id, *nome, *spiega; double da, a, passo; double ManoTastiera::*campo; int decimali; };
const std::vector<RegolaTasti>& regole_tasti();

// Dove stanno davvero il centro e gli estremi delle leve di quel pad
struct TaraturaPad {
    std::array<double, ASSI> centro{0, 0, 0, 0, 0, 0}, basso{-1, -1, -1, -1, 0, 0}, alto{1, 1, 1, 1, 1, 1};
    bool fatta = false;
    double corretto(Asse a, double grezzo) const;
};

using Disposizione = std::array<std::array<Controllo, 2>, AZIONI>;
using DisposizioneTasti = std::array<std::array<int, 2>, AZIONI>;
Disposizione disposizione_di_serie();
DisposizioneTasti tasti_di_serie();

struct Preset {
    std::string id, nome, breve, foggia = "generico", nota, mappa;      // foggia: quale disegno; mappa: i tasti nella lingua di SDL, se SDL non li sa
    std::vector<std::string> riconosce;                                 // «vid:pid»
    std::array<std::string, CONTROLLI> etichette{};                     // che cosa c'è scritto sopra
    Disposizione pad = disposizione_di_serie();
    Regole regole;
    bool mio = false;                                                   // esportato da chi gioca
    static Preset carica(const std::string& file);                      // lancia std::runtime_error e dice dove
    void scrivi(const std::string& file) const;
};

struct Profilo {
    std::string preset, nome;                                           // da chi viene, e come si chiama il pad
    std::string mappa;                                                  // insegnata da chi gioca
    Disposizione pad = disposizione_di_serie();
    Regole regole;
    TaraturaPad taratura;
};

class LibroComandi {
public:
    static LibroComandi carica(const std::string& file, const std::string& cartella_mia = "");   // file vuoto: di serie, non si salva. Un file rovinato si mette da parte
    void salva() const;

    const std::vector<Preset>& libreria() const { return libreria_; }
    const Preset& preset(const std::string& id) const;                  // il generico se non c'è
    const Preset& riconosci(const Apparecchio& a) const;
    Profilo& profilo(const Apparecchio& a);                             // quello di quel pad; la prima volta lo copia dal preset
    void usa(const Apparecchio& a, const std::string& preset);          // disposizione e regolazioni da un altro preset; la taratura resta
    std::string esporta(const Apparecchio& a);                          // nella cartella di chi gioca, con un nome libero; restituisce il file
    void rileggi();                                                     // la libreria: qualcuno può aver messo un file nella cartella
    const std::string& cartella() const { return cartella_; }
    const std::string& avviso() const { return avviso_; }               // che cosa non si è potuto leggere

    DisposizioneTasti tasti = tasti_di_serie();
    ManoTastiera mano;
    std::map<std::string, Profilo> visti;                               // per «vid:pid»

    static std::string percorso_normale();

private:
    std::string file_, cartella_, avviso_;
    std::vector<Preset> libreria_;
};

// Dare un comando a un'azione. Se il comando era di un'altra che si incontra con questa, le due se lo scambiano; se così l'altra resterebbe senza e le serve, non si fa
struct EsitoComando { bool fatto = false; std::string detto; };
EsitoComando assegna(Disposizione& d, Azione a, std::size_t posto, Controllo c);
EsitoComando assegna(DisposizioneTasti& d, Azione a, std::size_t posto, int tasto);
EsitoComando libera(Disposizione& d, Azione a, std::size_t posto);
EsitoComando libera(DisposizioneTasti& d, Azione a, std::size_t posto);
int quante_mancano(const Disposizione& d);                              // le azioni che servono e non hanno niente

// Quanto è premuto un controllo, da 0 a 1, dopo taratura, zona morta e fondo corsa
double premuto(const Ingressi& i, Controllo c, const TaraturaPad& t, const Regole& r);
double curvo(double v, double esponente);

class Lettore {
public:
    explicit Lettore(const LibroComandi& c) : comandi_(&c) {}
    void profilo(const Profilo* p) { profilo_ = p; }                    // nullo: solo tastiera
    void contesto(Contesto c);                                          // cambia scena: quello che si sta già premendo non vale finché non si lascia
    Contesto contesto() const { return contesto_; }
    void leggi(const Ingressi& i, double dt);                           // una volta per quadro
    bool scatta(Azione a) const { return scatta_[idx(a)]; }
    double vale(Azione a) const { return vale_[idx(a)]; }
    ComandiGiocatore mani() const { return mani_; }
    bool dal_pad() const { return dal_pad_; }                           // l'ultima cosa toccata è il pad: a schermo si scrivono i suoi tasti
    void dal_pad(bool si) { dal_pad_ = si; }

private:
    double tasto_(int k) const { return ora_.tasti[static_cast<std::size_t>(k)] && !fermi_tasti_[static_cast<std::size_t>(k)] ? 1.0 : 0.0; }
    const LibroComandi* comandi_;
    const Profilo* profilo_ = nullptr;
    Contesto contesto_ = MENU;
    bool cambiato_ = true;
    Ingressi ora_;
    std::array<bool, TASTI> fermi_tasti_{};                             // premuti da prima del cambio di scena
    std::array<bool, CONTROLLI> fermi_pad_{}, giu_{};                   // giu_: le leve che fanno da tasto, con un po' di isteresi
    std::array<bool, AZIONI> scatta_{};
    std::array<double, AZIONI> vale_{}, tenuta_{};
    ComandiGiocatore mani_;
    double sterzo_ = 0, sterzo_pad_ = 0, gas_ = 0, freno_ = 0, frizione_ = 0;
    bool dal_pad_ = false;
};

// La taratura guidata: prima si lasciano le leve, poi si girano fino in fondo
class Taratore {
public:
    enum class Passo { riposo, giro, fatta };
    void guarda(const Ingressi& i, double dt);
    Passo passo() const { return passo_; }
    double quanto() const;                                              // 0–1: a che punto è questo passo
    bool completa() const;                                              // ha visto gli estremi di tutto
    void chiudi() { if (passo_ == Passo::giro) passo_ = Passo::fatta; }   // le leve che non si sono mosse restano come sono di serie
    TaraturaPad risultato() const;
    double rumore() const { return rumore_; }                           // quanto tremano le levette da ferme: la zona morta deve coprirlo
    const std::array<double, ASSI>& visto_basso() const { return basso_; }
    const std::array<double, ASSI>& visto_alto() const { return alto_; }

private:
    Passo passo_ = Passo::riposo;
    double tempo_ = 0, rumore_ = 0;
    std::array<double, ASSI> somma_{}, centro_{}, basso_{}, alto_{};
    int letture_ = 0;
};

// Insegnare un apparecchio che nessuno conosce, volanti compresi: si chiede un controllo alla volta e ne esce la mappa di SDL
class Insegnante {
public:
    struct Domanda { const char *campo, *chiede; bool salta; };         // salta: non tutti ce l'hanno
    static const std::vector<Domanda>& domande();
    explicit Insegnante(const Grezzo& riposo) : riposo_(riposo) {}
    void guarda(const Grezzo& g, double dt);
    void salta();                                                       // questo non c'è
    void indietro();
    bool finito() const { return qui_ >= domande().size(); }
    std::size_t qui() const { return qui_; }
    bool attende_rilascio() const { return attende_; }
    const std::string& trovato(std::size_t i) const { return trovati_[i]; }
    std::string mappa() const;                                          // senza GUID e nome, che li mette chi conosce l'apparecchio

private:
    std::string mosso(const Grezzo& g);                                 // il controllo che si sta muovendo, o vuoto
    std::string asse() const;                                           // come si scrive, secondo da dove parte e dove arriva
    bool a_riposo(const Grezzo& g) const;
    Grezzo riposo_, prima_;
    std::size_t qui_ = 0;
    bool attende_ = false;
    std::string fermo_;
    double da_ = 0, quieto_ = 0;
    int asse_mosso_ = -1;                                               // l'ultimo asse riconosciuto, e dov'era premuto
    double fin_dove_ = 0;
    std::vector<std::string> trovati_ = std::vector<std::string>(domande().size());
};

// Quello che il pad fa sentire alle mani: motore al limite, gomme che slittano, colpi. basso è il motorino pesante, alto quello leggero; 0–1
struct Scossa { double basso = 0, alto = 0; };
struct QuadroSonoro;
class Vibrazione {
public:
    Scossa avanza(double dt, const QuadroSonoro& q, int marcia, const Regole& r);
    void ferma() { colpo_ = scatto_ = 0, primo_ = true; }

private:
    double colpo_ = 0, scatto_ = 0, tempo_ = 0;
    int urti_ = 0, marcia_ = 0;
    bool primo_ = true;
};

}  // namespace octane
