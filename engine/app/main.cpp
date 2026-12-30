// OCTANE, simulatore: il garage, la Litoranea, il Passo, la Collina, l'Acquedotto, il Passo Alto e la pista.
//   octane [--partita file]         dal garage, con la partita salvata
//   octane --strada [--auto id] [--colore nome] [--rivale id|nessuno] [--luogo litoranea|collina|passo_208_su|passo_208_giu|acquedotto_208|passoalto_208_est|passoalto_208_ovest] [--da m] [--vista nome]    subito in strada con un'auto di serie, senza partita
//   octane --foto cartella [...]    senza finestra: guida da solo e scrive un'immagine a ogni istante chiesto con --a 5,12,20 (s)
//                                   [--vista inseguimento|abitacolo|fianco|tutte] [--velocita km/h] [--lancio km/h] [--pulita]
//                                   [--pista] una gara sul quarto di miglio invece della Litoranea
//                                   [--passo codice] [--discesa] [--curve 0.86] [--sfida pilota] una corsa sul Passo, con uno scalatore al volante che usa quella parte della tenuta
//                                   [--collina] [--curve 0.86] [--sfida pilota] una corsa sulla Collina
//                                   [--acquedotto codice] [--curve 0.86] [--sfida pilota] una corsa all'Acquedotto
//                                   [--alto codice] [--discesa] [--curve 0.86] [--sfida pilota] una corsa sul Passo Alto, di notte: verso est, o con --discesa verso ovest
//                                   [--monta nome:variante,...] [--stile nome:variante,...] che cosa ha addosso l'auto, dai cataloghi di data/officina
//                                   [--vista piazzale|officina|banco] [--pezzo nome:variante] la voce che si sta guardando [--gira gradi] [--giri n]
//                                   [--vista diario] [--pagina 0-4] [--riga n] [--partita file] il taccuino, di quella partita
//                                   [--notifica obiettivo] con il cartellino di un obiettivo
//                                   [--vista pista] [--sfida pilota|cronometro] [--scontrino] [--libretto] la schermata della sfida, prima o dopo averla corsa; con il libretto, il documento da firmare
//                                   [--vista passo] [--sfida pilota|cronometro] [--discesa] [--scontrino] la stanza del Passo, prima o dopo la corsa; con [--vista collina], [--vista acquedotto] e [--vista alto] le altre tre
//                                   [--vista comandi] [--pagina 0-2] [--riga n] [--dita a,rt=0.6,lx_meno=0.4] [--ignoto] [--clic x,y] la schermata dei comandi
//                                   [--pad preset] con un pad di quel tipo in mano: le righe di aiuto dicono i suoi tasti [--pausa] con il menu di pausa
//   octane --vista impostazioni [--pagina 0-4] [--riga n]    la schermata delle impostazioni; [--regola voce=valore] ne cambia una, per le foto
//   octane --mod id,id | --senza-mod    con quelle mod, o con nessuna, senza cambiare quelle scelte nel gioco; [--vista mod] [--pagina 0-2] [--sfida id|file] la loro schermata
//   octane --frasi file [...]    aggiunge al file tutte le parole che passano a schermo: per chi traduce
//   octane --copione "a 5 giu*3 rt:40 a" [--partita file]    un pad finto gioca da solo: controlli da premere, «:n» tenuti per n quadri, «*n» più volte, un numero aspetta. Dice dove passa. Per le prove
//   octane --wav file.wav [--pista] [--auto id] [--monta ...] [--rivale id|nessuno] [--vista nome]    il suono di una tirata al banco o di una gara

#include <SDL3/SDL.h>

#include <algorithm>
#include <chrono>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <sstream>

#include "comandi_schermo.hpp"
#include "gara.hpp"
#include "gara_passo.hpp"
#include "impostazioni.hpp"
#include "impostazioni_schermo.hpp"
#include "scritte.hpp"
#include "garage.hpp"
#include "guida.hpp"
#include "mod.hpp"
#include "mod_schermo.hpp"
#include "notifiche.hpp"
#include "telemetria.hpp"
#include "piattaforma/altoparlante.hpp"
#include "piattaforma/finestra.hpp"
#include "piattaforma/periferiche.hpp"

using namespace octane;

namespace {

// La sintesi e la scheda audio che la suona
struct Suono {
    Sintesi sintesi;
    Altoparlante uscita{Sintesi::CAMPIONI, [this](float* s, int n) { sintesi.suona(s, n); }};
};

GestoreMod& gestore(bool leggi = true) { static GestoreMod g(GestoreMod::normali(), leggi); return g; }   // conta solo la prima chiamata

// Come vuole vedere chi gioca
Aspetto aspetto() {
    const Impostazioni& i = impostazioni();
    Aspetto a;
    a.intero = i.si(V::schermo_intero), a.vsync = i.si(V::vsync), a.schermo = i.di(V::schermo), a.misura = i.di(V::finestra), a.riempimento = i.di(V::riempimento), a.pixel = i.di(V::pixel), a.righe = i.di(V::righe);
    a.luminosita = i.cento(V::luminosita), a.contrasto = i.cento(V::contrasto), a.saturazione = i.cento(V::saturazione), a.gamma = i.cento(V::gamma), a.occhi = i.di(V::occhi);
    return a;
}
void salva_impostazioni() { try { impostazioni().salva(); } catch (const std::exception& e) { SDL_Log("%s", e.what()); } }

// Le impostazioni che stanno fuori dalle scene: finestra e volumi. Le altre le legge chi le usa
void applica(Finestra& f, Suono& suono, bool davanti = true) {
    static constexpr int LIMITI[] = {0, 30, 60, 75, 120, 144};
    const Impostazioni& i = impostazioni();
    if (const Aspetto a = aspetto(); !(a == f.aspetto())) f.aspetto(a);
    f.limite(LIMITI[i.di(V::limite)]);
    const auto q = [&](V v) { return static_cast<float>(i.volume(v)); };
    suono.sintesi.volumi({q(V::generale), q(V::motore), q(V::soffio), q(V::gomme), q(V::vento), q(V::urti), q(V::rivale), q(V::folla), q(V::mare), q(V::campanello), i.si(V::stereo)});
    suono.uscita.muto(!i.si(V::suono) || (!davanti && !i.si(V::sfondo)));
}

// Un Trust GXT 542 Muta che non esiste, attaccato a SDL come se fosse vero: preme da solo quello che dice il copione
class Copione {
public:
    explicit Copione(const std::string& s) {
        std::stringstream ss(s);
        for (std::string v; ss >> v;) {
            if (std::isdigit(static_cast<unsigned char>(v[0]))) { passi_.push_back({Controllo::nessuno, 0, std::stoi(v)}); continue; }
            const auto due = v.find(':'), per = v.find('*');
            const Controllo c = controllo(v.substr(0, std::min(due, per)));
            if (c == Controllo::nessuno) throw std::runtime_error("copione: controllo sconosciuto " + v);
            for (int i = per == std::string::npos ? 1 : std::stoi(v.substr(per + 1)); i > 0; --i) passi_.push_back({c, due == std::string::npos ? 4 : std::stoi(v.substr(due + 1)), 4});
        }
        SDL_VirtualJoystickDesc d;
        SDL_INIT_INTERFACE(&d);
        d.type = SDL_JOYSTICK_TYPE_UNKNOWN, d.vendor_id = 0x2563, d.product_id = 0x0526, d.name = "MUTA FINTO", d.naxes = 6, d.nbuttons = 15, d.nhats = 1;
        dita_ = SDL_OpenJoystick(id_ = SDL_AttachVirtualJoystick(&d));
        if (!dita_) throw std::runtime_error(std::string("copione: ") + SDL_GetError());
        premi(Controllo::nessuno, false);
    }
    ~Copione() { if (dita_) SDL_CloseJoystick(dita_), SDL_DetachVirtualJoystick(id_); }
    Copione(const Copione&) = delete;
    Copione& operator=(const Copione&) = delete;

    void quadro() {                                      // prima di raccogliere gli eventi
        if (qui_ == passi_.size()) { SDL_Event e{}; e.type = SDL_EVENT_QUIT, SDL_PushEvent(&e); return; }
        const Passo& p = passi_[qui_];
        if (conto_ == 0 && p.giu) premi(p.c, true);
        if (conto_ == p.giu && p.giu) premi(p.c, false);
        if (++conto_ >= p.giu + p.dopo) ++qui_, conto_ = 0;
    }

private:
    struct Passo { Controllo c; int giu, dopo; };
    void premi(Controllo c, bool si) {                   // i numeri sono quelli della mappa in data/comandi/trust_gxt_542_muta.toml
        static const std::map<Controllo, int> TASTI{{Controllo::a, 0}, {Controllo::b, 1}, {Controllo::x, 3}, {Controllo::y, 4}, {Controllo::lb, 6}, {Controllo::rb, 7}, {Controllo::back, 10}, {Controllo::start, 11}};
        static const std::map<Controllo, Uint8> CROCE{{Controllo::su, SDL_HAT_UP}, {Controllo::giu, SDL_HAT_DOWN}, {Controllo::sinistra, SDL_HAT_LEFT}, {Controllo::destra, SDL_HAT_RIGHT}};
        if (const auto q = TASTI.find(c); q != TASTI.end()) SDL_SetJoystickVirtualButton(dita_, q->second, si);
        if (const auto q = CROCE.find(c); q != CROCE.end()) SDL_SetJoystickVirtualHat(dita_, 0, si ? q->second : Uint8{SDL_HAT_CENTERED});
        SDL_SetJoystickVirtualAxis(dita_, 0, static_cast<Sint16>(!si ? 0 : c == Controllo::lx_meno ? -32768 : c == Controllo::lx_piu ? 32767 : 0));
        SDL_SetJoystickVirtualAxis(dita_, 4, static_cast<Sint16>(si && c == Controllo::rt ? 32767 : -32768)), SDL_SetJoystickVirtualAxis(dita_, 5, static_cast<Sint16>(si && c == Controllo::lt ? 32767 : -32768));
    }
    std::vector<Passo> passi_;
    std::size_t qui_ = 0;
    int conto_ = 0;
    SDL_JoystickID id_ = 0;
    SDL_Joystick* dita_ = nullptr;
};
std::string copione;                                     // quello chiesto con --copione

// Quello che chi gioca ha in mano: periferiche, comandi salvati, azioni del quadro, tasti da scrivere a schermo, vibrazione
class Postazione {
public:
    Periferiche periferiche;
    LibroComandi libro = LibroComandi::carica(LibroComandi::percorso_normale());
    Lettore lettore{libro};
    Legenda legenda{libro};
    double dt = 0;                                       // s: quanto è durato il quadro
    bool mod_toccate = false;                            // si è stati nella schermata delle mod
    std::vector<std::string> lasciati;                   // i file trascinati sulla finestra
    int rotella = 0;                                     // scatti di questo quadro, in su positivi

    Postazione() {                                       // i tasti dei preset, e sopra quelli insegnati da chi gioca
        for (const Preset& p : libro.libreria()) for (const std::string& s : p.riconosce) periferiche.mappa(s, p.mappa);
        for (const auto& [s, p] : libro.visti) periferiche.mappa(s, p.mappa);
        if (!copione.empty()) finto_.emplace(copione);
    }

    void zitto(Finestra& f, Suono& suono) { impostazioni().metti(V::suono, !impostazioni().si(V::suono)), applica(f, suono, davanti_), salva_impostazioni(); }
    // C'è un motivo per fermarsi che non è un tasto: il pad si è staccato, o si è passati a un'altra finestra
    bool distratta() const { return (periferiche.perso() && impostazioni().si(V::pausa_pad)) || (andata_ && impostazioni().si(V::pausa_finestra)); }

    // Con un copione dice dove si è: così una prova sa che cosa è successo
    void siamo(const std::string& dove) { if (finto_ && dove != dove_) std::cout << "> " << (dove_ = dove) << std::endl; }

    // Raccoglie un quadro di eventi e ne fa azioni; falso se si è chiusa la finestra. Con `liberi` suono e schermo intero rispondono da soli
    bool quadro(Finestra& f, Suono& suono, const std::function<void(int, int)>& clic = {}, bool liberi = true) {
        const Apparecchio* a = periferiche.attivo();
        const std::string prima = a ? a->nome : "";
        periferiche.quadro_nuovo(), andata_ = false, rotella = 0;
        if (finto_) finto_->quadro();
        for (SDL_Event e; SDL_PollEvent(&e);) {
            if (e.type == SDL_EVENT_QUIT) return false;
            periferiche.segui(e);
            if (e.type == SDL_EVENT_DROP_FILE && e.drop.data) lasciati.emplace_back(e.drop.data);
            if (e.type == SDL_EVENT_MOUSE_WHEEL) rotella += e.wheel.y > 0 ? 1 : e.wheel.y < 0 ? -1 : 0;
            if (e.type == SDL_EVENT_WINDOW_FOCUS_LOST) davanti_ = false, andata_ = true, applica(f, suono, false);
            if (e.type == SDL_EVENT_WINDOW_FOCUS_GAINED) davanti_ = true, applica(f, suono);
            if (e.type == SDL_EVENT_MOUSE_MOTION || e.type == SDL_EVENT_MOUSE_BUTTON_DOWN) mosso_ = Finestra::secondi();
            if (clic && e.type == SDL_EVENT_MOUSE_BUTTON_DOWN && e.button.button == SDL_BUTTON_LEFT) f.sulla_tela(e), clic(static_cast<int>(e.button.x), static_cast<int>(e.button.y));
        }
        const double ora = Finestra::secondi();
        quadro_s_ += (ora - prima_ - quadro_s_) * 0.05;
        dt = std::min(0.05, ora - prima_), prima_ = ora;
        const int freccia = impostazioni().di(V::puntatore);
        f.puntatore(freccia == 2 || (freccia == 1 && ora - mosso_ < 3));
        const Ingressi& i = periferiche.leggi();
        a = periferiche.attivo();
        const Profilo* p = a && a->noto ? &libro.profilo(*a) : nullptr;
        lettore.profilo(p), lettore.leggi(i, dt), legenda.mostra(p, lettore.dal_pad());
        if (liberi && lettore.scatta(Azione::schermo_intero)) impostazioni().metti(V::schermo_intero, !impostazioni().si(V::schermo_intero)), applica(f, suono), salva_impostazioni();
        if (liberi && lettore.scatta(Azione::suono)) zitto(f, suono);
        if (periferiche.arrivato() && a) annuncia(p ? libro.preset(p->preset).nome + ": PRONTO" : "UN PAD CHE NON CONOSCO: INSEGNAMELO IN COMANDI", p ? 2.6 : 5);
        else if (periferiche.perso() && !a && !prima.empty()) annuncia("PAD SCOLLEGATO", 2.6);
        eta_ += dt;
        return true;
    }

    void senti(const QuadroSonoro& q, int marcia) {      // la vibrazione è per chi ha il pad in mano, non per quello posato sul tavolo
        const Apparecchio* a = periferiche.attivo();
        if (!a || !a->noto || !lettore.dal_pad() || !impostazioni().si(V::vibrazione)) return fermo();
        const Scossa s = vibrazione_.avanza(dt, q, marcia, libro.profilo(*a).regole);
        periferiche.vibra(s.basso, s.alto);
    }
    void fermo() { vibrazione_.ferma(), periferiche.vibra(0, 0); }
    void annuncia(const std::string& s, double quanto) { detto_ = s, eta_ = 0, quanto_ = quanto; }
    void disegna(Tela& t) const {
        if (impostazioni().si(V::contaquadri)) {
            static const Carattere C = Carattere::carica(std::string(OCTANE_DATI) + "/caratteri/fosforo_5x7.fnt");
            const std::string s = numero(1 / std::max(1e-4, quadro_s_)) + " AL SECONDO   " + numero(quadro_s_ * 1000, 1) + " MS";
            t.togli_ritaglio(), t.rettangolo_pieno(4, 40, C.misura(s) + 10, 13, tinta::NERO), C.disegna(t, 9, 43, s, tinta::VERDE);
        }
        if (eta_ < quanto_) legenda.annuncio(t, detto_, std::min(eta_, quanto_ - eta_));
    }

private:
    std::optional<Copione> finto_;
    std::string dove_;
    Vibrazione vibrazione_;
    double prima_ = Finestra::secondi(), eta_ = 0, quanto_ = 0, mosso_ = -10, quadro_s_ = 1.0 / 60;
    bool davanti_ = true, andata_ = false;
    std::string detto_;
};

enum class Fine { esce, chiude };   // si torna indietro, o si chiude la finestra

// La schermata COMANDI, da qualunque posto si apra
Fine comandi(Finestra& f, Postazione& m, Suono& suono, SchermataComandi::Pagina pagina = SchermataComandi::Pagina::pad) {
    const Contesto prima = m.lettore.contesto();
    m.lettore.contesto(MENU), m.fermo(), suono.sintesi.ricevi(QuadroSonoro{});
    SchermataComandi s(m.libro, m.lettore, m.legenda);
    s.vai(pagina);
    Tela t;
    while (!s.finita()) {
        if (!m.quadro(f, suono, [&](int x, int y) { s.clicca(x, y); }, false)) return Fine::chiude;
        const auto& tutti = m.periferiche.collegati();
        s.quanti_pad(tutti.size());
        s.avanza(m.dt, m.periferiche.leggi(), m.periferiche.attivo(), m.periferiche.grezzo());
        if (const auto n = s.mappa_nuova()) m.periferiche.mappa(n->sigla, n->tasti);
        if (s.altro_pad() && tutti.size() > 1) {
            const auto q = std::find_if(tutti.begin(), tutti.end(), [&](const Apparecchio& a) { return &a == m.periferiche.attivo(); });
            m.periferiche.usa(q == tutti.end() || q + 1 == tutti.end() ? tutti.front().id : (q + 1)->id);
        }
        const Scossa x = s.scossa();
        m.periferiche.vibra(x.basso, x.alto);
        s.disegna(t), m.disegna(t);
        f.presenta(t, s.palette());
        m.siamo("COMANDI " + std::to_string(static_cast<int>(s.pagina())));
    }
    m.fermo(), m.lettore.contesto(prima);
    return Fine::esce;
}

// Le mod: accenderle, ordinarle, farne. Quello che si cambia entra nel gioco tornando al garage, mai a metà di una corsa
Fine schermo_mod(Finestra& f, Postazione& m, Suono& suono, const std::string& su = {}) {
    const Contesto prima = m.lettore.contesto();
    m.lettore.contesto(MENU), m.fermo(), suono.sintesi.ricevi(QuadroSonoro{}), m.mod_toccate = true;
    SchermataMod s(gestore(), m.legenda);
    if (!su.empty()) s.scegli(su);
    Tela t;
    while (!s.finita()) {
        for (const std::string& x : std::exchange(m.lasciati, {})) s.importa(x);
        if (!m.quadro(f, suono, [&](int x, int y) { s.clicca(x, y); })) return Fine::chiude;
        if (m.rotella) s.rotella(m.rotella);
        s.premi(m.lettore), s.avanza(m.dt);
        if (const auto c = s.cartella()) {
            const std::string dove = std::filesystem::absolute(*c).generic_string();
            if (!SDL_OpenURL(("file://" + std::string(dove[0] == '/' ? "" : "/") + dove).c_str())) s.avvisa("STA IN " + dove, false);
        }
        s.disegna(t), m.disegna(t);
        f.presenta(t, s.palette());
        m.siamo("MOD " + std::to_string(static_cast<int>(s.pagina())));
    }
    m.lettore.contesto(prima);
    return Fine::esce;
}

// Le impostazioni, da qualunque posto si aprano. Il tempo del gioco intanto è fermo
Fine opzioni(Finestra& f, Postazione& m, Suono& suono) {
    const Contesto prima = m.lettore.contesto();
    m.lettore.contesto(MENU), m.fermo();
    SchermataImpostazioni s(impostazioni(), m.legenda, Finestra::schermi());
    Tela t;
    for (Impostazioni viste = impostazioni(); !s.finita();) {
        if (!m.quadro(f, suono, [&](int x, int y) { s.clicca(x, y); })) return Fine::chiude;
        s.premi(m.lettore), s.avanza(m.dt);
        if (!(viste == impostazioni())) viste = impostazioni(), applica(f, suono);
        if (const auto v = s.apre()) {
            using P = SchermataComandi::Pagina;
            if (*v == V::mod) { if (schermo_mod(f, m, suono) == Fine::chiude) return Fine::chiude; continue; }
            if (comandi(f, m, suono, *v == V::pad ? P::pad : *v == V::chi_fa_cosa ? P::azioni : P::regolazioni) == Fine::chiude) return Fine::chiude;
            continue;
        }
        suono.sintesi.ricevi(s.suono());
        s.disegna(t), m.disegna(t);
        f.presenta(t, s.palette());
        m.siamo("IMPOSTAZIONI " + std::to_string(static_cast<int>(s.pagina())));
    }
    m.lettore.contesto(prima);
    return Fine::esce;
}

const char* nome_vista(Inquadratura i) { return i == Inquadratura::abitacolo ? "POSTO DI GUIDA" : i == Inquadratura::fianco ? "DI FIANCO" : "DA DIETRO"; }

// `partita` e `cartelli` mancano quando si prova un'auto senza partita
Fine guida(Finestra& f, Postazione& m, Suono& suono, Guida& g, Partita* partita = nullptr, Notifiche* cartelli = nullptr, Osservatore* occhio = nullptr) {
    Tela t;
    bool automatico = false, strumenti = impostazioni().si(V::strumenti);
    std::optional<Pausa> pausa;
    struct Conto {   // alla chiusura dice com'è andata
        long quadri = 0;
        double somma = 0, migliore = 1e9, peggiore = 0;
        ~Conto() { if (quadri) std::cout << quadri << " quadri, disegno in media " << somma / static_cast<double>(quadri) << " ms, migliore " << migliore << ", peggiore " << peggiore << " ms\n"; }
    } conto;
    const Lettore& l = m.lettore;
    g.legenda(m.legenda), m.lettore.contesto(STRADA);
    g.inquadra(static_cast<Inquadratura>(impostazioni().di(V::vista))), g.aiuti(impostazioni().di(V::aiuti));
    const auto ferma = [&](bool si) { if (si) pausa.emplace(false), m.fermo(); else pausa.reset(); m.lettore.contesto(si ? MENU : STRADA); };
    while (true) {
        std::optional<Pausa::Voce> voce;
        if (!m.quadro(f, suono, [&](int x, int y) { if (pausa) voce = pausa->clicca(x, y); })) return Fine::chiude;
        const double ora = Finestra::secondi();
        ComandiGiocatore c = l.mani();
        if (pausa) { if (!voce) voce = pausa->premi(l); }
        else {
            if (l.scatta(Azione::vista)) g.cambia_inquadratura();
            if (l.scatta(Azione::aiuti)) g.cambia_aiuti();
            if (l.scatta(Azione::strumenti)) strumenti = !strumenti;
            if (l.scatta(Azione::quattro_ruote)) g.leva_quattro_ruote();
            if (l.scatta(Azione::ridotte)) g.leva_ridotte();
            if (l.scatta(Azione::da_sola)) automatico = !automatico;
            if (l.scatta(Azione::soccorso)) g.soccorso();
            if (automatico) { const int leva = c.cambio; c = g.pilota_automatico(27.0), c.cambio = leva; }
            if (l.scatta(Azione::comandi)) voce = Pausa::Voce::comandi;
            else if (l.scatta(Azione::impostazioni)) voce = Pausa::Voce::impostazioni;
            else if (l.scatta(Azione::pausa) || (m.distratta() && !automatico)) ferma(true);
        }
        if (voce) switch (*voce) {
            case Pausa::Voce::riprendi: ferma(false); break;
            case Pausa::Voce::vista: g.cambia_inquadratura(); break;
            case Pausa::Voce::aiuti: g.cambia_aiuti(); break;
            case Pausa::Voce::strumenti: strumenti = !strumenti; break;
            case Pausa::Voce::soccorso: g.soccorso(), ferma(false); break;
            case Pausa::Voce::suono: m.zitto(f, suono); break;
            case Pausa::Voce::comandi: if (comandi(f, m, suono) == Fine::chiude) return Fine::chiude; continue;
            case Pausa::Voce::impostazioni: if (opzioni(f, m, suono) == Fine::chiude) return Fine::chiude; continue;
            case Pausa::Voce::esci: return m.fermo(), Fine::esce;
        }
        g.ritmo(impostazioni().ritmo());
        if (!pausa) g.avanza(m.dt * g.ritmo(), c);
        if (!pausa && occhio) occhio->guarda();
        if (cartelli) cartelli->avanza(m.dt, *partita);
        QuadroSonoro q = pausa ? QuadroSonoro{} : g.suono();
        if (!pausa) m.senti(q, g.veicolo().stato().marcia);
        q.rintocchi = cartelli ? cartelli->rintocchi() : 0;
        suono.sintesi.ricevi(q);
        g.disegna(t, strumenti);
        if (pausa) pausa->disegna(t, m.legenda, nome_vista(g.inquadratura()), g.nome_aiuti(), !impostazioni().si(V::suono));
        if (cartelli) cartelli->disegna(t);
        m.disegna(t);
        const double ms = 1000 * (Finestra::secondi() - ora);
        ++conto.quadri, conto.somma += ms, conto.migliore = std::min(conto.migliore, ms), conto.peggiore = std::max(conto.peggiore, ms);
        f.presenta(t, g.palette());
        m.siamo(pausa ? "PAUSA" : g.veicolo().velocita() > 3 ? "STRADA, SI VA" : "STRADA");
    }
}

// Una gara, dalla linea alla frenata. Chi si ritira prima che l'albero parta non ha corso
Fine corri(Finestra& f, Postazione& m, Suono& suono, Gara& gara, const std::string& nome, Partita& partita, Notifiche& cartelli) {
    Tela t;
    std::optional<Osservatore> occhio;          // si accende con il verde
    std::optional<Pausa> pausa;
    const Lettore& l = m.lettore;
    const auto spegni = [&](Fine come) { m.fermo(); if (occhio) occhio->chiudi(gara.mio().valida() ? gara.mio().tempo() : 0); return come; };
    const auto ferma = [&](bool si) { if (si) pausa.emplace(true), m.fermo(); else pausa.reset(); m.lettore.contesto(si ? MENU : PISTA); };
    gara.guida().legenda(m.legenda), m.lettore.contesto(PISTA), gara.guida().aiuti(impostazioni().di(V::aiuti));
    while (!gara.finita()) {
        std::optional<Pausa::Voce> voce;
        if (!m.quadro(f, suono, [&](int x, int y) { if (pausa) voce = pausa->clicca(x, y); })) return spegni(Fine::chiude);
        ComandiGiocatore c = l.mani();
        bool molla = false;
        if (pausa) { if (!voce) voce = pausa->premi(l); }
        else {
            if (l.scatta(Azione::partenza)) molla = true, gara.salta();
            if (l.scatta(Azione::vista)) gara.guida().cambia_inquadratura();
            if (l.scatta(Azione::aiuti) && gara.fase() == Gara::Fase::in_linea) gara.guida().cambia_aiuti();
            if (l.scatta(Azione::comandi)) voce = Pausa::Voce::comandi;
            else if (l.scatta(Azione::impostazioni)) voce = Pausa::Voce::impostazioni;
            else if (l.scatta(Azione::pausa) || m.distratta()) ferma(true);
        }
        if (voce) switch (*voce) {
            case Pausa::Voce::riprendi: ferma(false); break;
            case Pausa::Voce::vista: gara.guida().cambia_inquadratura(); break;
            case Pausa::Voce::suono: m.zitto(f, suono); break;
            case Pausa::Voce::comandi: if (comandi(f, m, suono) == Fine::chiude) return spegni(Fine::chiude); continue;
            case Pausa::Voce::impostazioni: if (opzioni(f, m, suono) == Fine::chiude) return spegni(Fine::chiude); continue;
            case Pausa::Voce::esci: return spegni(Fine::esce);
            default: break;
        }
        if (!pausa) {
            c.freno_a_mano = 0;
            gara.guida().ritmo(impostazioni().ritmo()), gara.avanza(m.dt * gara.guida().ritmo(), c, molla);
            if (gara.fase() == Gara::Fase::corsa || gara.fase() == Gara::Fase::frenata) {
                if (!occhio) occhio.emplace(partita, gara.guida(), nome.empty() ? "400 M A CRONOMETRO" : "400 M CONTRO " + nome, true);
                occhio->guarda(gara.mio().tempo() <= 0);   // la traccia finisce al traguardo
            }
        }
        cartelli.avanza(m.dt, partita);
        QuadroSonoro q = pausa ? QuadroSonoro{} : gara.suono();
        if (!pausa) m.senti(q, gara.guida().veicolo().stato().marcia);
        q.rintocchi = cartelli.rintocchi();
        suono.sintesi.ricevi(q);
        gara.disegna(t, nome);
        if (pausa) pausa->disegna(t, m.legenda, nome_vista(gara.guida().inquadratura()), gara.guida().nome_aiuti(), !impostazioni().si(V::suono));
        cartelli.disegna(t), m.disegna(t);
        f.presenta(t, gara.guida().palette());
        m.siamo(pausa ? "PAUSA IN PISTA" : "IN PISTA");
    }
    return spegni(Fine::esce);
}

// La corsa sul Passo. I comandi sono quelli della strada; sulla linea il freno a mano fa da frizione: lo si lascia e si parte
Fine corri(Finestra& f, Postazione& m, Suono& suono, GaraPasso& gara, const std::string& nome, Partita& partita, Notifiche& cartelli) {
    Tela t;
    bool strumenti = impostazioni().si(V::strumenti);
    std::optional<Osservatore> occhio;          // si accende con il via
    std::optional<Pausa> pausa;
    const Lettore& l = m.lettore;
    Guida& g = gara.guida();
    const auto spegni = [&](Fine come) { m.fermo(); if (occhio) occhio->chiudi(gara.mio().tempo()); return come; };
    const auto ferma = [&](bool si) { if (si) pausa.emplace(false), m.fermo(); else pausa.reset(); m.lettore.contesto(si ? MENU : STRADA); };
    g.legenda(m.legenda), m.lettore.contesto(STRADA);
    g.inquadra(static_cast<Inquadratura>(impostazioni().di(V::vista))), g.aiuti(impostazioni().di(V::aiuti));
    while (!gara.finita()) {
        std::optional<Pausa::Voce> voce;
        if (!m.quadro(f, suono, [&](int x, int y) { if (pausa) voce = pausa->clicca(x, y); })) return spegni(Fine::chiude);
        ComandiGiocatore c = l.mani();
        bool molla = false;
        if (pausa) { if (!voce) voce = pausa->premi(l); }
        else {
            if (l.scatta(Azione::freno_a_mano)) molla = true, gara.salta();
            if (l.scatta(Azione::vista)) g.cambia_inquadratura();
            if (l.scatta(Azione::aiuti)) g.cambia_aiuti();
            if (l.scatta(Azione::strumenti)) strumenti = !strumenti;
            if (l.scatta(Azione::quattro_ruote)) g.leva_quattro_ruote();
            if (l.scatta(Azione::ridotte)) g.leva_ridotte();
            if (l.scatta(Azione::soccorso)) gara.soccorso();
            if (l.scatta(Azione::comandi)) voce = Pausa::Voce::comandi;
            else if (l.scatta(Azione::impostazioni)) voce = Pausa::Voce::impostazioni;
            else if (l.scatta(Azione::pausa) || m.distratta()) ferma(true);
        }
        if (voce) switch (*voce) {
            case Pausa::Voce::riprendi: ferma(false); break;
            case Pausa::Voce::vista: g.cambia_inquadratura(); break;
            case Pausa::Voce::aiuti: g.cambia_aiuti(); break;
            case Pausa::Voce::strumenti: strumenti = !strumenti; break;
            case Pausa::Voce::soccorso: gara.soccorso(), ferma(false); break;
            case Pausa::Voce::suono: m.zitto(f, suono); break;
            case Pausa::Voce::comandi: if (comandi(f, m, suono) == Fine::chiude) return spegni(Fine::chiude); continue;
            case Pausa::Voce::impostazioni: if (opzioni(f, m, suono) == Fine::chiude) return spegni(Fine::chiude); continue;
            case Pausa::Voce::esci: return spegni(Fine::esce);
        }
        if (!pausa) {
            if (g.mia().in_linea) c.freno_a_mano = 0;
            g.ritmo(impostazioni().ritmo()), gara.avanza(m.dt * g.ritmo(), c, molla);
            if (gara.fase() == GaraPasso::Fase::corsa || gara.fase() == GaraPasso::Fase::frenata) {
                const auto& giorno = gara.giornata();
                if (!occhio) occhio.emplace(partita, g, grande_scritto(giorno.strada.nome) + (gara.acquedotto() ? " " + std::string(3 - std::to_string(giorno.codice).size(), '0') + std::to_string(giorno.codice) : gara.verso()) + (nome.empty() ? "" : " CONTRO " + nome), false);
                occhio->guarda(gara.mio().arrivo <= 0);   // la traccia finisce al traguardo
            }
        }
        cartelli.avanza(m.dt, partita);
        QuadroSonoro q = pausa ? QuadroSonoro{} : gara.suono();
        if (!pausa) m.senti(q, g.veicolo().stato().marcia);
        q.rintocchi = cartelli.rintocchi();
        suono.sintesi.ricevi(q);
        gara.disegna(t, nome, strumenti);
        if (pausa) pausa->disegna(t, m.legenda, nome_vista(g.inquadratura()), g.nome_aiuti(), !impostazioni().si(V::suono));
        cartelli.disegna(t), m.disegna(t);
        f.presenta(t, g.palette());
        const std::string dove = gara.acquedotto() ? "ALL'ACQUEDOTTO" : gara.collina() ? "SULLA COLLINA" : gara.alto() ? "SUL PASSO ALTO" : "SUL PASSO";
        m.siamo(pausa ? "PAUSA " + dove : gara.fase() == GaraPasso::Fase::in_linea || gara.fase() == GaraPasso::Fase::braccia ? dove + ", IN LINEA" : dove);
    }
    return spegni(Fine::esce);
}

// Se il disco non vuole la partita va avanti lo stesso: chi gioca lo sa, e ogni tanto si riprova da soli
class Custode {
public:
    Custode(const Partita& p, Postazione& m) : p_(p), m_(m) {}
    void guarda() {
        const double ora = Finestra::secondi();
        if (!p_.guaio().empty() && detto_ && ora > riprova_) p_.salva();
        if (p_.guaio().empty()) { if (detto_) m_.annuncia("ADESSO LA PARTITA È SALVATA", 4), detto_ = false; }
        else if (!detto_ || ora > riprova_) SDL_Log("%s", p_.guaio().c_str()), m_.annuncia("LA PARTITA NON SI SALVA: " + motivo() + ". RIPROVO DA SOLO", 8), detto_ = true, riprova_ = ora + 30;
        if (!tracce_ && !p_.tracce.guaio().empty()) SDL_Log("telemetria: %s", p_.tracce.guaio().c_str()), tracce_ = true;
    }
    // Si sta uscendo: se non si salva si chiede, che fuori dal gioco c'è ancora modo di fare posto
    void saluta() const {
        for (p_.salva(); !p_.guaio().empty();) {
            SDL_Log("%s", p_.guaio().c_str());
            const std::string testo = "La partita non è stata salvata: " + p_.guaio() + ".\n\nIl salvataggio di prima è intatto. Si può fare posto sul disco, o controllare i permessi della cartella, e riprovare.";
            const SDL_MessageBoxButtonData bottoni[] = {{SDL_MESSAGEBOX_BUTTON_RETURNKEY_DEFAULT, 1, "Riprova"}, {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT, 0, "Esci senza salvare"}};
            const SDL_MessageBoxData d{SDL_MESSAGEBOX_WARNING, nullptr, "OCTANE", testo.c_str(), 2, bottoni, nullptr};
            if (int quale = 0; !SDL_ShowMessageBox(&d, &quale) || quale != 1) return;
            p_.salva();
        }
    }

private:
    std::string motivo() const { const std::string& g = p_.guaio(); const auto k = g.rfind(": "); return grande_scritto(k == std::string::npos ? g : g.substr(k + 2)); }
    const Partita& p_;
    Postazione& m_;
    double riprova_ = 0;
    bool detto_ = false, tracce_ = false;
};

// La partita, dal garage. Finisce quando si chiude, o quando le mod scelte non sono più quelle che ci sono dentro: allora si ricomincia da qui con le nuove
Fine partita(Finestra& f, Postazione& m, Suono& suono, const std::string& salvataggio) {
    using Tasto = Garage::Tasto;
    static constexpr std::pair<Azione, Tasto> TASTI_GARAGE[] = {{Azione::su, Tasto::su}, {Azione::giu, Tasto::giu}, {Azione::sinistra, Tasto::sinistra}, {Azione::destra, Tasto::destra},
                                                                {Azione::conferma, Tasto::conferma}, {Azione::indietro, Tasto::indietro}, {Azione::gira_sinistra, Tasto::gira_a_sinistra}, {Azione::gira_destra, Tasto::gira_a_destra}};
    Partita partita = Partita::riprendi(salvataggio);
    if (!partita.avviso().empty()) SDL_Log("%s", partita.avviso().c_str()), m.annuncia(partita.avviso(), 14);
    Custode custode(partita, m);
    const auto chiudi = [&] { return custode.saluta(), Fine::chiude; };
    Garage g(partita);
    Notifiche cartelli;
    Tela t;
    const Lettore& l = m.lettore;
    g.legenda(m.legenda);
    while (true) {
        if (m.mod_toccate && gestore().da_applicare())
            if (partita.salva(); partita.guaio().empty()) return Fine::esce;   // si ricomincia dal file: se non si è scritto, le mod aspettano
        m.mod_toccate = false, custode.guarda();
        m.lettore.contesto(MENU), cartelli.per_strada(false);
        if (!m.quadro(f, suono, [&](int x, int y) { g.clicca(x, y); })) return chiudi();
        if (!m.lasciati.empty()) {                       // un pacchetto lasciato sulla finestra
            if (schermo_mod(f, m, suono) == Fine::chiude) return chiudi();
            continue;
        }
        const bool piazzale = g.stanza() == Garage::Stanza::piazzale;
        for (const auto& [a, k] : TASTI_GARAGE)
            if (l.scatta(a) && !(piazzale && (a == Azione::gira_sinistra || a == Azione::gira_destra))) g.premi(k);
        if (piazzale) g.ruota(150 * m.dt * (l.vale(Azione::gira_sinistra) - l.vale(Azione::gira_destra)));   // l'auto gira finché si tiene premuto
        g.avanza(m.dt), cartelli.avanza(m.dt, partita);
        QuadroSonoro q = g.suono();
        q.rintocchi = cartelli.rintocchi();
        suono.sintesi.ricevi(q);
        const auto u = g.uscita();
        if (u == Garage::Uscita::chiudi) return chiudi();
        g.disegna(t), cartelli.disegna(t), m.disegna(t);
        f.presenta(t, g.palette());
        m.siamo(g.stanza() == Garage::Stanza::piazzale ? "PIAZZALE" : "GARAGE " + std::to_string(static_cast<int>(g.stanza())));
        if (u == Garage::Uscita::comandi || (u == Garage::Uscita::resta && l.scatta(Azione::comandi))) {
            if (comandi(f, m, suono) == Fine::chiude) return chiudi();
            continue;
        }
        if (u == Garage::Uscita::opzioni || (u == Garage::Uscita::resta && l.scatta(Azione::impostazioni))) {
            if (opzioni(f, m, suono) == Fine::chiude) return chiudi();
            continue;
        }
        if (u == Garage::Uscita::resta) continue;
        cartelli.per_strada(true);
        if (u == Garage::Uscita::gara) {
            const Rivale* r = g.sfidante();
            Gara gara(partita.attiva().allestimento(), r ? std::optional<Allestimento>{auto_di(*r, partita).allestimento()} : std::nullopt, r ? r->mano : Mano{}, static_cast<std::uint32_t>(partita.giorno * 97 + partita.vinte * 13 + partita.perse * 7));
            const Fine fine = corri(f, m, suono, gara, r ? r->nome : "", partita, cartelli);
            g.risultato(gara), partita.salva();
            if (fine == Fine::chiude) return chiudi();
            continue;
        }
        if (u == Garage::Uscita::lassu) {
            const auto gara = g.corsa_lassu();
            const Fine fine = corri(f, m, suono, *gara, g.sfidante() ? g.sfidante()->nome : "", partita, cartelli);
            g.risultato(*gara), partita.salva();
            if (fine == Fine::chiude) return chiudi();
            continue;
        }
        Guida strada(partita.attiva().allestimento(), "litoranea", u == Garage::Uscita::con_rivale ? std::optional<Allestimento>{g.compagno()} : std::nullopt, 12.0f, 0.0, 15.0f);
        Osservatore occhio(partita, strada, u == Garage::Uscita::con_rivale ? "LITORANEA IN DUE" : "LITORANEA", false);
        const Fine fine = guida(f, m, suono, strada, &partita, &cartelli, &occhio);
        occhio.chiudi();
        partita.torna(strada), partita.salva(), g.rientra();
        if (fine == Fine::chiude) return chiudi();
    }
}

// Le mod accese si provano una per una: con tante ci vuole qualche secondo, e si dice a che punto si è
void prepara_mod(Finestra* f, Postazione* m) {
    GestoreMod& g = gestore();
    if (!f) return g.applica();
    Tela t;
    const Palette p = Palette::carica(std::string(OCTANE_DATI) + "/palette/tramonto.pal");
    const Carattere piccolo = Carattere::carica(std::string(OCTANE_DATI) + "/caratteri/fosforo_5x7.fnt"), doppio = piccolo.doppio();
    int fatte = 0;
    g.applica([&](const std::string& nome) {
        t.togli_ritaglio(), t.rettangolo_pieno(0, 0, LARGHEZZA_TELA, ALTEZZA_TELA, tinta::NERO);
        doppio.disegna(t, LARGHEZZA_TELA / 2, 240, "PROVO LE MOD", tinta::ARANCIO, Allinea::centro);
        piccolo.disegna(t, LARGHEZZA_TELA / 2, 272, std::to_string(++fatte) + ". " + grande_scritto(nome), tinta::SABBIA, Allinea::centro);
        SDL_PumpEvents(), f->presenta(t, p);
    });
    m->libro.rileggi(), m->legenda.rileggi();
}

int garage(const std::string& salvataggio) {
    impostazioni() = Impostazioni::carica(Impostazioni::percorso_normale());
    Finestra f("OCTANE", aspetto());
    Postazione m;
    Suono suono;
    applica(f, suono);
    bool dopo = false;                                   // si torna dalla schermata delle mod, non è l'avvio
    while (true) {
        const bool prima = std::any_of(gestore().tutte().begin(), gestore().tutte().end(), [](const Mod& x) { return x.in_uso; });
        if (gestore().da_applicare()) {
            std::error_code e;                           // la partita com'era prima di accendere le mod: se qualcosa va storto si torna lì
            if (dopo && !prima) std::filesystem::copy_file(salvataggio, std::filesystem::path(salvataggio).parent_path() / "partita.prima_delle_mod.toml", std::filesystem::copy_options::overwrite_existing, e);
            prepara_mod(&f, &m);
        }
        const auto& tutte = gestore().tutte();
        const auto ferma = std::find_if(tutte.begin(), tutte.end(), [](const Mod& x) { return x.accesa && !x.errore.empty(); });
        if (!gestore().avviso().empty() && !dopo) m.annuncia(gestore().avviso(), 8);
        else if (ferma != tutte.end()) m.annuncia("LA MOD " + grande_scritto(ferma->nome) + " È FERMA: IL PERCHÉ È IN IMPOSTAZIONI, GIOCO, MOD", 8);
        else if (!impostazioni().avviso().empty() && !dopo) m.annuncia(impostazioni().avviso(), 5);
        if (dopo && ferma != tutte.end() && schermo_mod(f, m, suono, ferma->id) == Fine::chiude) return gestore().chiudi(), 0;
        if (partita(f, m, suono, salvataggio) == Fine::chiude) return gestore().chiudi(), 0;
        dopo = true;
    }
}

// Un pad che non c'è, per le foto: riconosciuto come se fosse collegato, con addosso le dita che si chiedono («a,rt=0.6,lx_meno=0.4»)
struct PadFinto {
    LibroComandi libro = LibroComandi::carica("");
    Lettore lettore{libro};
    Legenda legenda{libro};
    std::optional<Apparecchio> a;
    Ingressi i;
    PadFinto(const std::string& preset, const std::string& dita, bool noto) {
        if (!preset.empty()) {
            const Preset& p = libro.preset(preset);
            if (p.id != preset) throw std::runtime_error("preset sconosciuto " + preset);
            const std::string s = p.riconosce.empty() ? "0000:0000" : p.riconosce.front();
            a.emplace(), a->id = 1, a->nome = p.nome, a->noto = noto, a->vibra = true, a->senza_fili = true, a->batteria = 80;
            a->vid = static_cast<std::uint16_t>(std::stoi(s.substr(0, 4), nullptr, 16)), a->pid = static_cast<std::uint16_t>(std::stoi(s.substr(5, 4), nullptr, 16));
            i.pad = true;
            if (noto) libro.usa(*a, preset);
        }
        std::stringstream ss(dita);
        for (std::string v; std::getline(ss, v, ',');) {
            const auto q = v.find('=');
            const Controllo c = controllo(v.substr(0, q));
            if (c == Controllo::nessuno) throw std::runtime_error("controllo sconosciuto " + v);
            const double k = q == std::string::npos ? 1.0 : std::stod(v.substr(q + 1));
            if (idx(c) < PULSANTI) i.premi(c);
            else if (c == Controllo::lt || c == Controllo::rt) i.assi[c == Controllo::lt ? LT : RT] = k;
            else { const auto n = idx(c) - idx(Controllo::lx_meno); i.assi[n / 2] = n % 2 ? k : -k; }
        }
        const Profilo* p = a && noto ? &libro.profilo(*a) : nullptr;
        lettore.profilo(p), legenda.mostra(p, p != nullptr);
    }
};

// «nome:variante», con le varianti contate da zero come nel catalogo
std::pair<std::string, int> pezzo_scritto(const std::string& s) {
    const auto p = s.rfind(':');
    if (p == std::string::npos) throw std::runtime_error("«" + s + "»: serve nome:variante");
    return {s.substr(0, p), std::stoi(s.substr(p + 1))};
}

}  // namespace

int main(int argc, char** argv) try {
    std::string auto_id = "ford_mustang_fastback_1965", colore, foto, vista = "inseguimento", istanti = "8", chi, wav, rivale = "dodge_charger_daytona_1969", salvataggio = Partita::percorso_normale(), pezzo, montati, stili, notifica, preset, dita, clic;
    float da = 12.0f;
    double velocita = 100, lancio = 0;
    bool pulita = false, subito = false, in_pista = false, scontrino = false, libretto = false, sua_partita = false, ignoto = false, in_pausa = false;
    int giorno = 0, cassa = -1;
    bool senza_mod = false;
    std::string mod_scelte, frasi, tasti, luogo = "litoranea";
    int pagina = 0, riga = 0, codice = -1;
    bool discesa = false, in_collina = false;
    double curve = 0.86;
    float gradi = 90;
    double giri = 0;
    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        const auto prossimo = [&] { return i + 1 < argc ? std::string(argv[++i]) : throw std::runtime_error(a + ": manca il valore"); };
        if (a == "--auto") auto_id = prossimo();
        else if (a == "--colore") colore = prossimo();
        else if (a == "--rivale") rivale = prossimo();
        else if (a == "--luogo") luogo = prossimo();
        else if (a == "--passo") codice = std::clamp(std::stoi(prossimo()), 0, 999);
        else if (a == "--acquedotto") codice = GaraPasso::ACQUEDOTTO + std::clamp(std::stoi(prossimo()), 0, 999);
        else if (a == "--alto") codice = GaraPasso::ALTO + std::clamp(std::stoi(prossimo()), 0, 999);
        else if (a == "--collina") codice = GaraPasso::COLLINA, in_collina = true;
        else if (a == "--discesa") discesa = true;
        else if (a == "--curve") curve = std::stod(prossimo());
        else if (a == "--da") da = std::stof(prossimo());
        else if (a == "--foto") foto = prossimo();
        else if (a == "--a") istanti = prossimo();
        else if (a == "--vista") vista = prossimo();
        else if (a == "--velocita") velocita = std::stod(prossimo());
        else if (a == "--lancio") lancio = std::stod(prossimo());
        else if (a == "--pulita") pulita = true;
        else if (a == "--strada") subito = true;
        else if (a == "--pista") in_pista = true;
        else if (a == "--sfida") chi = prossimo();
        else if (a == "--wav") wav = prossimo();
        else if (a == "--scontrino") scontrino = true;
        else if (a == "--libretto") libretto = true;
        else if (a == "--regola") {                 // voce=valore, come in impostazioni.toml: vale per questa volta
            const std::string s = prossimo();
            if (!impostazioni().metti(s.substr(0, s.find('=')), s.substr(std::min(s.size(), s.find('=') + 1)))) throw std::runtime_error("impostazione sconosciuta " + s);
        } else if (a == "--partita") salvataggio = prossimo(), sua_partita = true;
        else if (a == "--pezzo") pezzo = prossimo();
        else if (a == "--monta") montati = prossimo();
        else if (a == "--stile") stili = prossimo();
        else if (a == "--pagina") pagina = std::clamp(std::stoi(prossimo()), 0, 4);
        else if (a == "--riga") riga = std::stoi(prossimo());
        else if (a == "--notifica") notifica = prossimo();
        else if (a == "--pad") preset = prossimo();
        else if (a == "--dita") dita = prossimo();
        else if (a == "--ignoto") ignoto = true;
        else if (a == "--giorno") giorno = std::max(1, std::stoi(prossimo()));
        else if (a == "--cassa") cassa = std::max(0, std::stoi(prossimo()));
        else if (a == "--tasti") tasti = prossimo();
        else if (a == "--mod") mod_scelte = prossimo();
        else if (a == "--senza-mod") senza_mod = true;
        else if (a == "--frasi") frasi = prossimo();
        else if (a == "--copione") copione = prossimo();
        else if (a == "--clic") clic = prossimo();
        else if (a == "--pausa") in_pausa = true;
        else if (a == "--gira") gradi = std::stof(prossimo());
        else if (a == "--giri") giri = std::stod(prossimo());
        else throw std::runtime_error("opzione sconosciuta " + a);
    }
    if (std::filesystem::path(OCTANE_DATI).is_relative()) {   // il gioco in una cartella da portare in giro: i dati stanno accanto al programma, i percorsi scritti a mano restano quelli di chi lo lancia
        for (std::string* f : {&foto, &wav, &salvataggio}) if (!f->empty()) *f = std::filesystem::absolute(*f).string();
        if (const char* qui = SDL_GetBasePath()) std::filesystem::current_path(qui);
    }
    if (!std::filesystem::exists(std::string(OCTANE_DATI) + "/obiettivi.toml")) throw std::runtime_error("manca la cartella dei dati: " + std::filesystem::absolute(OCTANE_DATI).string());
    const std::vector<std::string> stanze{"piazzale", "officina", "banco", "pista", "diario", "usato", "passo", "collina", "acquedotto", "alto"}, nomi{"inseguimento", "abitacolo", "fianco"};
    const auto stanza = std::find(stanze.begin(), stanze.end(), vista);
    if (vista != "tutte" && vista != "comandi" && vista != "impostazioni" && vista != "mod" && std::find(nomi.begin(), nomi.end(), vista) == nomi.end() && stanza == stanze.end()) throw std::runtime_error("vista sconosciuta " + vista);
    static std::set<std::string> raccolte;               // fino alla fine del programma: ci scrive chi disegna
    struct Raccolta {
        std::string file;
        explicit Raccolta(const std::string& f) : file(f) {
            if (file.empty()) return;
            std::ifstream i(file);
            for (std::string r; std::getline(i, r);) raccolte.insert(r);
            raccogli_frasi(&raccolte);
        }
        ~Raccolta() {
            if (file.empty()) return;
            raccogli_frasi(nullptr);
            std::ofstream o(file, std::ios::binary);
            for (const auto& r : raccolte) o << r << '\n';
        }
    } const raccolta(frasi);
    if (senza_mod && mod_scelte.empty()) gestore(false);
    if (!mod_scelte.empty()) {
        std::vector<std::string> v;
        std::stringstream ss(mod_scelte);
        for (std::string x; std::getline(ss, x, ',');) v.push_back(x);
        gestore().solo(v);
    }
    if (foto.empty() && !subito && wav.empty()) return garage(salvataggio);
    if (!mod_scelte.empty() || (subito && !senza_mod)) {
        prepara_mod(nullptr, nullptr), gestore().chiudi();
        for (const Mod& x : gestore().tutte()) if (x.accesa && !x.errore.empty()) std::cerr << "mod ferma: " << x.id << ": " << x.errore << '\n';
    }
    if (vista == "mod") {
        std::optional<SchermataMod> s(std::in_place, gestore(), Legenda::di_serie());
        s->vai(static_cast<SchermataMod::Pagina>(std::clamp(pagina, 0, 2)));
        if (!chi.empty()) s->scegli(chi) || s->apri(chi, riga);
        else for (int k = 0; k < riga; ++k) s->sposta(1);
        std::filesystem::create_directories(foto);
        Tela t;
        s->disegna(t), t.salva_bmp(foto + "/mod.bmp", s->palette());
        return 0;
    }
    if (ignoto && preset.empty()) preset = "generico";
    const PadFinto finto(preset, dita, !ignoto);
    if (vista == "impostazioni") {
        SchermataImpostazioni s(impostazioni(), finto.legenda, 2);
        s.vai(static_cast<PaginaImpostazioni>(pagina), riga), s.avanza(0.2);
        std::filesystem::create_directories(foto);
        Tela t;
        s.disegna(t), t.salva_bmp(foto + "/impostazioni.bmp", s.palette());
        return 0;
    }
    if (vista == "comandi") {
        if (foto.empty()) throw std::runtime_error("--vista comandi serve alle foto: in gioco si apre con F10");
        PadFinto m(preset, dita, !ignoto);
        SchermataComandi x(m.libro, m.lettore, m.legenda);
        Grezzo z;
        z.assi.assign(6, 0), z.pulsanti.assign(16, false), z.croci.assign(1, 0);
        if (!preset.empty() && !m.a) x.scegli(preset);
        x.avanza(1.0 / 60, {}, m.a ? &*m.a : nullptr, z);
        x.vai(static_cast<SchermataComandi::Pagina>(std::min(pagina, 2)), riga);
        x.avanza(1.0 / 60, m.i, m.a ? &*m.a : nullptr, z);
        std::filesystem::create_directories(foto);
        Tela t;
        x.disegna(t);
        if (const auto v = clic.find(','); v != std::string::npos) {   // un clic, e tre secondi di mani che provano tutto
            x.clicca(std::stoi(clic.substr(0, v)), std::stoi(clic.substr(v + 1)));
            for (int k = 0; k < 180; ++k) {
                const double f = k / 60.0;
                if (x.tara() && f > 1.7) m.i.assi[LX] = std::cos(f * 6), m.i.assi[LY] = std::sin(f * 6), m.i.assi[RT] = 0.5 - 0.5 * std::cos(f * 5);
                z.pulsanti[0] = k > 30 && k < 40, z.pulsanti[1] = k > 70 && k < 80, z.croci[0] = 0;
                x.avanza(1.0 / 60, m.i, m.a ? &*m.a : nullptr, z);
            }
            x.disegna(t);
        }
        t.salva_bmp(foto + "/comandi.bmp", x.palette());
        std::cout << foto << "/comandi.bmp\n";
        return 0;
    }
    // L'auto delle foto e delle prove: in una partita nuova che non si salva, con addosso quello che si è chiesto
    const auto vestita = [&](Partita& p) {
        p.al_volante(auto_id);
        Esemplare& e = p.attiva();
        const Catalogo& c = e.tipo->catalogo;
        if (!colore.empty()) e.colore = colore;
        std::stringstream ss(montati), st(stili);
        for (std::string v; std::getline(ss, v, ',');) {
            const auto [nome, k] = pezzo_scritto(v);
            const int i = c.trova(nome);
            if (i < 0) throw std::runtime_error("pezzo sconosciuto " + nome);
            const auto j = static_cast<std::size_t>(i);
            if (const std::string m = c.manca(c.pezzi[j].scelte.at(static_cast<std::size_t>(k)).vuole, e.montati); !m.empty()) throw std::runtime_error(v + ": prima serve " + m);
            c.monta(e.montati, j, k), e.scorte[j][static_cast<std::size_t>(k)] = true;
        }
        for (std::string v; std::getline(st, v, ',');) {
            const auto [nome, k] = pezzo_scritto(v);
            const int i = c.trova_stile(nome);
            if (i < 0) throw std::runtime_error("stile sconosciuto " + nome);
            e.pagati[static_cast<std::size_t>(i)].at(static_cast<std::size_t>(k)) = true, e.stile[static_cast<std::size_t>(i)] = k;
        }
    };
    if (stanza != stanze.end()) {
        if (foto.empty()) throw std::runtime_error("--strada non va in " + vista);
        Partita p = sua_partita ? Partita::carica(salvataggio) : Partita::nuova();
        if (!sua_partita) vestita(p);
        if (giorno > 0) p.giorno = giorno;
        if (cassa >= 0) p.cassa = cassa;
        if (libretto) p.battuti.push_back(chi);     // chi non ha mai perso non si gioca l'auto
        Garage g(p);
        g.legenda(finto.legenda), g.vai(static_cast<Garage::Stanza>(stanza - stanze.begin())), g.gira(gradi);
        if (vista == "diario") g.sfoglia(pagina, riga);
        if (!pezzo.empty()) { const auto [nome, k] = pezzo_scritto(pezzo); g.scegli(nome, k); }
        for (const char c : tasti) {                // una lettera per tasto: s su, g giù, l sinistra, r destra, c conferma, i indietro, q ed e girano
            const auto q = std::string_view("sglrciqe").find(c);
            if (q == std::string_view::npos) throw std::runtime_error("--tasti: lettera sconosciuta");
            static constexpr Garage::Tasto T[] = {Garage::Tasto::su, Garage::Tasto::giu, Garage::Tasto::sinistra, Garage::Tasto::destra, Garage::Tasto::conferma, Garage::Tasto::indietro, Garage::Tasto::gira_a_sinistra, Garage::Tasto::gira_a_destra};
            g.premi(T[q]), g.avanza(1.0 / 60);
        }
        g.avanza(1.0 / 60);
        if (giri > 0) g.tira(giri);
        if (!chi.empty()) g.sfida(chi);
        g.assesta();
        if (libretto) g.punta(Garage::LIBRETTO);
        if (libretto && !scontrino) g.premi(Garage::Tasto::conferma);
        if (vista == "passo" || vista == "alto") g.verso(!discesa), g.assesta();
        if (scontrino && (vista == "passo" || vista == "collina" || vista == "acquedotto" || vista == "alto")) {        // la guida uno scalatore, da capo a fondo
            const auto gara = g.corsa_lassu();
            while (!gara->finita()) { ComandiGiocatore c = gara->da_sola(curve); if (gara->guida().mia().in_linea) c.gas = 1, c.freno = 0; gara->avanza(1.0 / 60, c, false); }
            g.risultato(*gara);
        } else if (scontrino) {                     // corre davvero, con il gas a fondo e gli aiuti del Turismo
            const Rivale* r = g.sfidante();
            Gara gara(p.attiva().allestimento(), r ? std::optional<Allestimento>{auto_di(*r, p).allestimento()} : std::nullopt, r ? r->mano : Mano{}, 7);
            ComandiGiocatore c;
            for (c.gas = 1; !gara.finita();) gara.avanza(1.0 / 60, c, false);
            g.risultato(gara);
            for (const Biglietto* b : {&gara.mio(), &gara.suo()}) std::cout << "reazione " << b->reazione << "  60 piedi " << b->parziali[0] << "  quarto " << b->tempo() << " s a " << b->v_quarto << " km/h\n";
        }
        for (int i = 0; i < 300; ++i) g.avanza(1.0 / 60);   // il tempo di finire la frase
        std::filesystem::create_directories(foto);
        Tela t;
        const auto t0 = std::chrono::steady_clock::now();
        g.disegna(t);
        if (!notifica.empty()) {
            const Obiettivo* o = Obiettivi::del_gioco().trova(notifica);
            if (!o) throw std::runtime_error("obiettivo sconosciuto " + notifica);
            Notifiche n;
            Partita vuota = Partita::nuova();
            n.mostra(*o), n.avanza(0.4, vuota), n.avanza(0.4, vuota), n.disegna(t);
        }
        const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
        t.salva_bmp(foto + "/" + vista + ".bmp", g.palette());
        std::cout << foto << "/" << vista << ".bmp  disegno " << ms << " ms\n";
        return 0;
    }
    if (!wav.empty()) {                             // una gara o una tirata al banco, senza finestra, in un file da ascoltare
        Sintesi sint;
        std::vector<float> nastro;
        const auto registra = [&](const QuadroSonoro& q) { sint.ricevi(q), nastro.resize(nastro.size() + 1600), sint.suona(nastro.data() + nastro.size() - 1600, 800); };
        Partita p = Partita::nuova();
        vestita(p);
        if (in_pista) {
            Gara gara(p.attiva().allestimento(), rivale == "nessuno" ? std::optional<Allestimento>{} : std::optional<Allestimento>{Allestimento::di_serie(rivale)}, {}, 7);
            gara.guida().inquadra(vista == "abitacolo" ? Inquadratura::abitacolo : vista == "fianco" ? Inquadratura::fianco : Inquadratura::inseguimento);
            for (double s = 0; !gara.finita() && s < 60; s += 1.0 / 60) { ComandiGiocatore c; c.gas = s > 1 ? 1 : 0; gara.avanza(1.0 / 60, c, false), registra(gara.suono()); }
        } else {
            Garage g(p);
            g.vai(Garage::Stanza::banco);
            for (int i = 0; i < 9 * 60; ++i) { if (i == 90) g.premi(Garage::Tasto::conferma); g.avanza(1.0 / 60), registra(g.suono()); }
        }
        scrivi_wav(wav, nastro);
        std::cout << wav << "  " << static_cast<double>(nastro.size()) / 2 / Sintesi::CAMPIONI << " s\n";
        return 0;
    }
    if (in_pista && !foto.empty()) {   // una gara guidata da sola: gas a fondo e la frizione la lascia il Turismo
        std::filesystem::create_directories(foto);
        const auto sua = rivale == "nessuno" ? std::optional<Allestimento>{} : std::optional<Allestimento>{Allestimento::di_serie(rivale)};
        Partita p = Partita::nuova();
        vestita(p);
        Gara gara(p.attiva().allestimento(), sua, {}, 7);
        gara.guida().legenda(finto.legenda);
        Tela t;
        double tempo = 0;
        std::stringstream ss(istanti);
        for (std::string v; std::getline(ss, v, ',');) {
            ComandiGiocatore c;
            for (; tempo < std::stod(v) - 1e-9 && !gara.finita(); tempo += 1.0 / 60) c.gas = tempo > 1 ? 1 : 0, gara.avanza(1.0 / 60, c, false);
            for (std::size_t i = 0; i < nomi.size(); ++i) {
                if (vista != "tutte" && vista != nomi[i]) continue;
                gara.guida().inquadra(static_cast<Inquadratura>(i));
                const auto t0 = std::chrono::steady_clock::now();
                gara.disegna(t, "REX");
                const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
                t.salva_bmp(foto + "/" + nomi[i] + "_" + v + "s.bmp", gara.guida().palette());
                std::cout << nomi[i] << " " << v << " s  disegno " << ms << " ms  verde " << gara.verde() << "\n";
            }
        }
        for (const Biglietto* b : {&gara.mio(), &gara.suo()}) {
            std::cout << "reazione " << b->reazione << "  parziali";
            for (const double x : b->parziali) std::cout << ' ' << x;
            std::cout << "  " << b->v_quarto << " km/h\n";
        }
        return 0;
    }
    if ((codice >= 0 || in_collina) && !foto.empty()) {   // una corsa sul Passo: chi gioca la guida uno scalatore
        std::filesystem::create_directories(foto);
        Partita p = Partita::nuova();
        vestita(p);
        std::optional<Allestimento> sua;
        std::string nome;
        if (rivale != "nessuno") sua = Allestimento::di_serie(rivale), nome = "REX";
        for (const Rivale& r : carica_piloti(std::string(OCTANE_DATI) + "/piloti.toml")) if (r.id == chi) sua = r.auto_.allestimento(), nome = r.nome;
        GaraPasso gara(p.attiva().allestimento(), sua, curve, {}, codice, !discesa, 7);
        gara.guida().legenda(finto.legenda);
        Tela t;
        double tempo = 0;
        const auto quadro = [&] { ComandiGiocatore c = gara.da_sola(curve); if (gara.guida().mia().in_linea) c.gas = tempo > 1 ? 1 : 0, c.freno = 0; gara.avanza(1.0 / 60, c, false), tempo += 1.0 / 60; };
        std::stringstream ss(istanti);
        for (std::string v; std::getline(ss, v, ',');) {
            while (tempo < std::stod(v) - 1e-9 && !gara.finita()) quadro();
            for (std::size_t i = 0; i < nomi.size(); ++i) {
                if (vista != "tutte" && vista != nomi[i]) continue;
                gara.guida().inquadra(static_cast<Inquadratura>(i));
                const auto t0 = std::chrono::steady_clock::now();
                gara.disegna(t, nome);
                const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
                t.salva_bmp(foto + "/" + nomi[i] + "_" + v + "s.bmp", gara.guida().palette());
                std::cout << nomi[i] << " " << v << " s  a " << gara.guida().posizione() << " m  disegno " << ms << " ms\n";
            }
        }
        while (!gara.finita() && tempo < 300) quadro();
        for (const FoglioPasso* f : {&gara.mio(), &gara.suo()})
            std::cout << "tempo " << f->tempo() << "  reazione " << f->reazione << "  punta " << f->kmh_max << "  tornante " << f->tornante_max << "  tornanti " << f->tornanti << "  voli " << f->voli << "  soccorsi " << f->soccorsi << "  barili presi " << f->barili_presi << " schivati " << f->barili_schivati << "  dosso " << f->dosso_kmh << " km/h  volo " << f->volo_m << " m " << f->volo_s << " s alto " << f->volo_alto << " botta " << f->botta << "  varchi " << f->varco_kmh[0] << " " << f->varco_kmh[1] << " multe " << f->multa[0] << " " << f->multa[1] << "  bagnato " << f->bagnato_kmh << "  indietro " << f->indietro << (f->pulita ? "  pulita" : "") << "\n";
        return 0;
    }
    Partita prova = Partita::nuova();
    vestita(prova);
    Guida g(prova.attiva().allestimento(), luogo, rivale == "nessuno" ? std::nullopt : std::optional<Allestimento>{Allestimento::di_serie(rivale)}, da, lancio / 3.6, 15.0f);
    if (foto.empty()) {
        if (vista != "tutte") g.inquadra(vista == "abitacolo" ? Inquadratura::abitacolo : vista == "fianco" ? Inquadratura::fianco : Inquadratura::inseguimento);
        impostazioni() = Impostazioni::carica(Impostazioni::percorso_normale());
        Finestra f("OCTANE", aspetto());
        Postazione m;
        Suono suono;
        applica(f, suono);
        const Inquadratura chiesta = g.inquadratura();
        if (vista != "inseguimento" && vista != "tutte") impostazioni().metti(V::vista, static_cast<int>(chiesta));
        guida(f, m, suono, g);
        return 0;
    }
    g.legenda(finto.legenda);

    std::filesystem::create_directories(foto);
    Tela t;
    double tempo = 0;
    std::stringstream ss(istanti);
    for (std::string v; std::getline(ss, v, ',');) {
        const double fine = std::stod(v);
        for (; tempo < fine - 1e-9; tempo += 1.0 / 60) g.avanza(1.0 / 60, g.pilota_automatico(velocita / 3.6));
        for (std::size_t i = 0; i < nomi.size(); ++i) {
            if (vista != "tutte" && vista != nomi[i]) continue;
            g.inquadra(static_cast<Inquadratura>(i));
            const auto t0 = std::chrono::steady_clock::now();
            const std::clock_t c0 = std::clock();
            g.disegna(t, !pulita);
            if (in_pausa) Pausa(false).disegna(t, finto.legenda, nome_vista(g.inquadratura()), g.nome_aiuti(), false);
            const double cpu = 1000.0 * static_cast<double>(std::clock() - c0) / CLOCKS_PER_SEC;   // somma dei fili: non dipende da chi altro usa la macchina
            const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
            const std::string nome = foto + "/" + nomi[i] + "_" + v + "s.bmp";
            t.salva_bmp(nome, g.palette());
            const auto& st = g.veicolo().stato();
            std::cout << nome << "  s " << g.posizione() << " m  d " << g.scarto() << " m  " << st.u * 3.6 << " km/h  marcia " << st.marcia << "  " << g.veicolo().giri() << " giri  rientri " << g.rientri() << "  disegno " << ms << " ms, " << cpu << " di processore\n";
        }
    }
    return 0;
} catch (const std::exception& e) {
    std::cerr << "errore: " << e.what() << '\n';
    if (argc == 1) SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "OCTANE", e.what(), nullptr);   // chi apre il gioco con un clic non ha un terminale da leggere
    return 1;
}
