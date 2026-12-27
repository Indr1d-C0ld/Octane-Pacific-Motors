#include "comandi.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <stdexcept>

#include "cartelle.hpp"
#include "scritte.hpp"
#include "suono.hpp"
#include "toml.hpp"
#include "grafica/dati.hpp"

namespace octane {
namespace {
const std::string DATI = OCTANE_DATI;
constexpr Controllo VUOTO = Controllo::nessuno;
using C = Controllo;

// I tasti di serie sono quelli che OCTANE ha sempre avuto
constexpr std::array<DatiAzione, AZIONI> TAVOLA{{
    {"gas", "GAS", "L'acceleratore. Su un grilletto si dosa.", STRADA | PISTA, true, false, true, {C::rt, VUOTO}, {82, 26}},
    {"freno", "FRENO", "Il pedale del freno.", STRADA | PISTA, true, false, true, {C::lt, VUOTO}, {81, 22}},
    {"sterzo_sinistra", "STERZO A SINISTRA", "Il volante verso sinistra.", STRADA | PISTA, true, false, true, {C::lx_meno, VUOTO}, {80, 4}},
    {"sterzo_destra", "STERZO A DESTRA", "Il volante verso destra.", STRADA | PISTA, true, false, true, {C::lx_piu, VUOTO}, {79, 7}},
    {"marcia_su", "MARCIA SU", "Una marcia in più.", STRADA | PISTA, false, false, true, {C::rb, VUOTO}, {8, 0}},
    {"marcia_giu", "MARCIA GIÙ", "Una marcia in meno, fino alla retromarcia.", STRADA | PISTA, false, false, true, {C::lb, VUOTO}, {20, 0}},
    {"frizione", "FRIZIONE", "Serve con gli aiuti spenti: nel Turismo e nello Sportivo il piede sinistro ci pensa da solo.", STRADA | PISTA, true, false, false, {C::x, VUOTO}, {225, 0}},
    {"freno_a_mano", "FRENO A MANO", "Blocca le ruote dietro.", STRADA, true, false, false, {C::a, VUOTO}, {44, 0}},
    {"partenza", "PARTENZA", "In pista, sulla linea: molla la frizione. Dopo l'arrivo salta la frenata.", PISTA, false, false, false, {C::a, VUOTO}, {44, 40}},
    {"vista", "CAMBIA VISTA", "Da dietro, dal posto di guida, di fianco.", STRADA | PISTA, false, false, false, {C::y, VUOTO}, {25, 0}},
    {"soccorso", "SOCCORSO", "Rimette l'auto in corsia, ferma.", STRADA, false, false, false, {C::giu, VUOTO}, {21, 0}},
    {"aiuti", "AIUTI ALLA GUIDA", "Turismo, Sportivo, Esperto.", STRADA | PISTA, false, false, false, {C::su, VUOTO}, {58, 0}},
    {"strumenti", "STRUMENTI", "Mostra o nasconde le fasce.", STRADA, false, false, false, {C::destra, VUOTO}, {59, 0}},
    {"da_sola", "GUIDA DA SOLA", "L'auto segue la corsia, tu guardi il mare.", STRADA, false, false, false, {C::sinistra, VUOTO}, {10, 0}},
    {"quattro_ruote", "QUATTRO RUOTE", "Per chi ha la trazione inseribile: tirano anche le ruote davanti. Sull'asfalto asciutto lo sterzo s'impunta.", STRADA, false, false, false, {C::ls, VUOTO}, {23, 0}},
    {"ridotte", "RIDOTTE", "Per chi ha il riduttore: marce cortissime per le salite. Entrano ed escono quasi da fermi.", STRADA, false, false, false, {C::rs, VUOTO}, {28, 0}},
    {"pausa", "PAUSA", "Ferma tutto e apre il menu.", STRADA | PISTA, false, false, true, {C::start, VUOTO}, {41, 19}},
    {"su", "SU", "Nei menu.", MENU, false, true, true, {C::su, C::ly_meno}, {82, 0}},
    {"giu", "GIÙ", "Nei menu.", MENU, false, true, true, {C::giu, C::ly_piu}, {81, 0}},
    {"sinistra", "SINISTRA", "Nei menu.", MENU, false, true, true, {C::sinistra, C::lx_meno}, {80, 0}},
    {"destra", "DESTRA", "Nei menu.", MENU, false, true, true, {C::destra, C::lx_piu}, {79, 0}},
    {"conferma", "CONFERMA", "Entra, compra, monta, firma.", MENU, false, false, true, {C::a, VUOTO}, {40, 44}},
    {"indietro", "INDIETRO", "Torna alla schermata di prima.", MENU, false, false, true, {C::b, VUOTO}, {41, 0}},
    {"gira_sinistra", "GIRA, PRIMA", "Gira l'auto nel piazzale, cambia reparto o pagina altrove.", MENU, false, true, true, {C::lb, C::rx_meno}, {20, 0}},
    {"gira_destra", "GIRA, DOPO", "Gira l'auto nel piazzale, cambia reparto o pagina altrove.", MENU, false, true, true, {C::rb, C::rx_piu}, {8, 0}},
    {"suono", "SUONO", "Acceso o spento.", OVUNQUE, false, false, false, {VUOTO, VUOTO}, {16, 0}},
    {"schermo_intero", "SCHERMO INTERO", "Avanti e indietro.", OVUNQUE, false, false, false, {VUOTO, VUOTO}, {68, 0}},
    {"comandi", "COMANDI", "Questa schermata, da ogni posto.", OVUNQUE, false, false, false, {C::back, VUOTO}, {67, 0}},
    {"impostazioni", "IMPOSTAZIONI", "Video, suono, gioco, interfaccia: da ogni posto.", OVUNQUE, false, false, false, {VUOTO, VUOTO}, {66, 0}},
    {"ripristina", "DI SERIE", "Nelle impostazioni: la voce dove si è torna com'era.", MENU, false, false, false, {C::x, VUOTO}, {76, 42}},
}};

constexpr std::array<const char*, CONTROLLI> NOMI{"a", "b", "x", "y", "lb", "rb", "back", "start", "home", "ls", "rs", "su", "giu", "sinistra", "destra", "toccato", "extra", "p1", "p2", "p3", "p4",
                                                  "lt", "rt", "lx_meno", "lx_piu", "ly_meno", "ly_piu", "rx_meno", "rx_piu", "ry_meno", "ry_piu"};

// Le scritte di una tastiera italiana; lettere, cifre e tasti funzione si calcolano
constexpr std::pair<int, const char*> SCRITTE[] = {{40, "INVIO"}, {41, "ESC"}, {42, "CANCELLA"}, {43, "TAB"}, {44, "SPAZIO"}, {45, "'"}, {46, "Ì"}, {47, "È"}, {48, "+"}, {49, "Ù"}, {51, "Ò"}, {52, "À"}, {53, "\\"}, {54, ","}, {55, "."}, {56, "-"},
    {57, "BLOC MAIUSC"}, {73, "INS"}, {74, "INIZIO"}, {75, "PAG SU"}, {76, "CANC"}, {77, "FINE"}, {78, "PAG GIÙ"}, {79, "DESTRA"}, {80, "SINISTRA"}, {81, "GIÙ"}, {82, "SU"}, {84, "TN /"}, {85, "TN *"}, {86, "TN -"}, {87, "TN +"}, {88, "TN INVIO"},
    {98, "TN 0"}, {99, "TN ."}, {100, "<"}, {224, "CTRL"}, {225, "MAIUSC"}, {226, "ALT"}, {228, "CTRL DX"}, {229, "MAIUSC DX"}, {230, "ALT GR"}};

[[noreturn]] void sbaglio(const std::string& file, const std::string& cosa) { throw std::runtime_error(file + ": " + cosa); }

std::string sicura(const std::string& s) {   // fra virgolette in un file TOML
    std::string v;
    for (const char c : s) if (c == '"' || c == '\\') v += '\\', v += c; else if (static_cast<unsigned char>(c) >= 32) v += c;
    return v;
}

void leggi_regole(const toml::table& t, Regole& r, const std::string& file) {
    for (const auto& [k, v] : t) {
        const auto& tutte = regole();
        const auto q = std::find_if(tutte.begin(), tutte.end(), [&](const Regola& x) { return k.str() == x.id; });
        if (q == tutte.end()) sbaglio(file, "regola sconosciuta «" + std::string(k.str()) + "»");
        const auto x = v.value<double>();
        if (!x || !std::isfinite(*x)) sbaglio(file, std::string(q->id) + ": serve un numero");
        r.*(q->campo) = std::clamp(*x, q->da, q->a);
    }
}

void leggi_azioni(const toml::table& t, Disposizione& d, const std::string& file) {
    for (const auto& [k, v] : t) {
        const auto a = azione(std::string(k.str()));
        const auto* e = v.as_array();
        if (!a) sbaglio(file, "azione sconosciuta «" + std::string(k.str()) + "»");
        if (!e || e->size() > 2) sbaglio(file, std::string(k.str()) + ": serve un elenco di uno o due controlli");
        d[idx(*a)] = {VUOTO, VUOTO};
        for (std::size_t i = 0; i < e->size(); ++i) {
            const std::string s = (*e)[i].value_or(std::string{});
            if ((d[idx(*a)][i] = controllo(s)) == VUOTO) sbaglio(file, std::string(k.str()) + ": controllo sconosciuto «" + s + "»");
        }
    }
}

void scrivi_regole(std::ostream& o, const Regole& r) { for (const Regola& x : regole()) o << x.id << " = " << r.*(x.campo) << '\n'; }

template <class T, class F> void scrivi_coppia(std::ostream& o, const char* id, const std::array<T, 2>& v, T vuoto, F nome) {
    o << id << " = [";
    for (std::size_t i = 0, k = 0; i < 2; ++i) if (v[i] != vuoto) o << (k++ ? ", " : "") << '"' << sicura(nome(v[i])) << '"';
    o << "]\n";
}

void al_sicuro(const std::string& file, const std::string& testo) {   // prima di fianco e poi al suo posto: se manca la corrente resta quello di prima
    std::filesystem::create_directories(std::filesystem::path(file).parent_path());
    const std::string nuovo = file + ".nuovo";
    {
        std::ofstream f(nuovo, std::ios::binary);
        f << testo;
        if (!f.flush()) throw std::runtime_error("non riesco a scrivere " + nuovo);
    }
    std::filesystem::rename(nuovo, file);
}

template <class D, class T, class F> EsitoComando dai(D& d, Azione a, std::size_t posto, T c, T vuoto, F nome) {
    auto& mie = d[idx(a)];
    if (mie[posto] == c) return {true, ""};
    if (mie[1 - posto] == c) return std::swap(mie[0], mie[1]), EsitoComando{true, ""};
    D prova = d;
    const T vecchio = mie[posto];
    prova[idx(a)][posto] = c;
    const auto occupato = [&](Azione b, T x) {   // x fa già qualcos'altro dove serve b?
        for (std::size_t j = 0; j < AZIONI; ++j)
            if (j != idx(b) && (TAVOLA[j].contesti & dati(b).contesti) && std::find(prova[j].begin(), prova[j].end(), x) != prova[j].end()) return true;
        return false;
    };
    std::string detto;
    for (std::size_t j = 0; j < AZIONI; ++j) {
        if (j == idx(a) || !(TAVOLA[j].contesti & dati(a).contesti)) continue;
        for (std::size_t s = 0; s < 2; ++s) {
            if (prova[j][s] != c) continue;
            prova[j][s] = vuoto;
            if (vecchio != vuoto && !occupato(static_cast<Azione>(j), vecchio)) prova[j][s] = vecchio;
            if (prova[j][0] == vuoto && prova[j][1] == vuoto && TAVOLA[j].serve) return {false, std::string(nome(c)) + " SERVE A «" + TAVOLA[j].nome + "», CHE RESTEREBBE SENZA"};
            detto = std::string(prova[j][s] == vuoto ? "TOLTO A «" : "SCAMBIATO CON «") + TAVOLA[j].nome + "»";
        }
    }
    d = prova;
    return {true, detto};
}

template <class D, class T> EsitoComando togli(D& d, Azione a, std::size_t posto, T vuoto) {
    auto& mie = d[idx(a)];
    if (mie[posto] == vuoto) return {true, ""};
    if (mie[1 - posto] == vuoto && dati(a).serve) return {false, std::string("«") + dati(a).nome + "» NON PUÒ RESTARE SENZA"};
    mie[posto] = vuoto;
    if (posto == 0) std::swap(mie[0], mie[1]);   // il primo posto non resta vuoto se il secondo c'è
    return {true, "TOLTO"};
}

double sul_tratto(double v, double zona, double fondo) { return std::clamp((v - zona) / std::max(0.05, fondo - zona), 0.0, 1.0); }

}  // namespace

const DatiAzione& dati(Azione a) { return TAVOLA.at(idx(a)); }

std::optional<Azione> azione(const std::string& id) {
    for (std::size_t i = 0; i < AZIONI; ++i) if (id == TAVOLA[i].id) return static_cast<Azione>(i);
    return std::nullopt;
}

const char* id_controllo(Controllo c) { return c == VUOTO ? "" : NOMI.at(idx(c)); }

Controllo controllo(const std::string& id) {
    for (std::size_t i = 0; i < CONTROLLI; ++i) if (id == NOMI[i]) return static_cast<Controllo>(i);
    return VUOTO;
}

std::string nome_tasto(int k) {
    if (k >= 4 && k <= 29) return std::string(1, static_cast<char>('A' + k - 4));
    if (k >= 30 && k <= 39) return std::to_string((k - 29) % 10);
    if (k >= 58 && k <= 69) return "F" + std::to_string(k - 57);
    if (k >= 89 && k <= 97) return "TN " + std::to_string(k - 88);
    for (const auto& [i, s] : SCRITTE) if (i == k) return s;
    return k > 0 ? "TASTO " + std::to_string(k) : "";
}

std::string id_tasto(int k) { return nome_tasto(k); }

int tasto(const std::string& id) {
    if (id.empty()) return 0;
    for (int k = 1; k < static_cast<int>(TASTI); ++k) if (nome_tasto(k) == id) return k;
    return 0;
}

const std::vector<Regola>& regole() {
    static const std::vector<Regola> R{
        {"curva_sterzo", "CURVA DELLO STERZO", "Uno è dritta: metà levetta, metà volante. Più alta è, più il centro è dolce e i bordi decisi.", "STERZO", 1, 3, 0.1, &Regole::curva_sterzo, 1, false},
        {"sterzo_massimo", "STERZO A FONDO LEVETTA", "Quanto volante c'è in tutta la corsa della levetta.", "STERZO", 0.4, 1, 0.05, &Regole::sterzo_massimo, 0, true},
        {"dolcezza", "DOLCEZZA", "Le mani hanno un peso: il volante arriva dove dice la levetta con un poco di ritardo.", "STERZO", 0, 1, 0.05, &Regole::dolcezza, 0, true},
        {"zona_sinistra", "ZONA MORTA, LEVETTA SINISTRA", "Quanto si può muovere senza che succeda niente. Appena più del tremolio a riposo.", "LEVETTE", 0, 0.5, 0.01, &Regole::zona_sinistra, 0, true},
        {"zona_destra", "ZONA MORTA, LEVETTA DESTRA", "Quanto si può muovere senza che succeda niente. Appena più del tremolio a riposo.", "LEVETTE", 0, 0.5, 0.01, &Regole::zona_destra, 0, true},
        {"fondo_levette", "FONDO CORSA DELLE LEVETTE", "A che punto valgono già tutto: utile se non arrivano più al bordo.", "LEVETTE", 0.6, 1, 0.01, &Regole::fondo_levette, 0, true},
        {"zona_grilletti", "ZONA MORTA DEI GRILLETTI", "Il gioco prima che il pedale cominci a scendere.", "PEDALI", 0, 0.5, 0.01, &Regole::zona_grilletti, 0, true},
        {"fondo_grilletti", "FONDO CORSA DEI GRILLETTI", "A che punto il pedale è già a tavoletta.", "PEDALI", 0.5, 1, 0.01, &Regole::fondo_grilletti, 0, true},
        {"curva_gas", "CURVA DEL GAS", "Più alta è, più il primo tratto è leggero: utile con tanta coppia e gomme strette.", "PEDALI", 0.5, 3, 0.1, &Regole::curva_gas, 1, false},
        {"curva_freno", "CURVA DEL FRENO", "Più alta è, più è facile non bloccare le ruote.", "PEDALI", 0.5, 3, 0.1, &Regole::curva_freno, 1, false},
        {"pedali_s", "PEDALI PROGRESSIVI", "Per i grilletti a scatto: in quanto tempo il pedale arriva in fondo. Zero: subito.", "PEDALI", 0, 0.8, 0.05, &Regole::pedali_s, 2, false},
        {"frizione_s", "RILASCIO DELLA FRIZIONE", "Un tasto non ha mezza corsa: in quanto tempo il piede si rialza.", "PEDALI", 0, 1.2, 0.05, &Regole::frizione_s, 2, false},
        {"vibra", "VIBRAZIONE", "Il volume di tutto quello che segue. Zero la spegne.", "VIBRAZIONE", 0, 1, 0.05, &Regole::vibra, 0, true},
        {"vibra_motore", "MOTORE E CAMBIO", "Il minimo che borbotta, il limitatore, la marcia che entra.", "VIBRAZIONE", 0, 1, 0.05, &Regole::vibra_motore, 0, true},
        {"vibra_gomme", "GOMME", "Quando slittano, si sente prima di vederlo.", "VIBRAZIONE", 0, 1, 0.05, &Regole::vibra_gomme, 0, true},
        {"vibra_urti", "URTI", "Guardrail, scarpate, altre auto.", "VIBRAZIONE", 0, 1, 0.05, &Regole::vibra_urti, 0, true},
    };
    return R;
}

const std::vector<RegolaTasti>& regole_tasti() {
    static const std::vector<RegolaTasti> R{
        {"andata", "TASTIERA: VOLANTE, ANDATA", "Quanto in fretta gira tenendo la freccia. In volanti interi al secondo.", 1, 8, 0.2, &ManoTastiera::andata, 1},
        {"ritorno", "TASTIERA: VOLANTE, RITORNO", "Quanto in fretta torna dritto quando la si lascia.", 1, 12, 0.5, &ManoTastiera::ritorno, 1},
        {"pedali", "TASTIERA: PEDALI PROGRESSIVI", "In quanto tempo il pedale arriva in fondo. Zero: subito.", 0, 0.8, 0.05, &ManoTastiera::pedali, 2},
    };
    return R;
}

Disposizione disposizione_di_serie() {
    Disposizione d;
    for (std::size_t i = 0; i < AZIONI; ++i) d[i] = TAVOLA[i].pad;
    return d;
}

DisposizioneTasti tasti_di_serie() {
    DisposizioneTasti d;
    for (std::size_t i = 0; i < AZIONI; ++i) d[i] = TAVOLA[i].tasti;
    return d;
}

double TaraturaPad::corretto(Asse a, double g) const {
    const auto i = static_cast<std::size_t>(a);
    if (a == LT || a == RT) return std::clamp((g - basso[i]) / std::max(0.1, alto[i] - basso[i]), 0.0, 1.0);
    return std::clamp(g >= centro[i] ? (g - centro[i]) / std::max(0.1, alto[i] - centro[i]) : (g - centro[i]) / std::max(0.1, centro[i] - basso[i]), -1.0, 1.0);
}

// ---------------------------------------------------------------- i file

Preset Preset::carica(const std::string& file) {
    toml::table t;
    try { t = toml::parse_file(dato(file)); }
    catch (const toml::parse_error& e) { sbaglio(file + ":" + std::to_string(e.source().begin.line), std::string(e.description())); }
    Preset p;
    p.id = std::filesystem::path(file).stem().string();
    if (t["versione"].value_or(0) != 1) sbaglio(file, "versione sconosciuta");
    for (const auto& [k, v] : t) {
        static const std::vector<std::string> CAMPI{"versione", "nome", "breve", "foggia", "nota", "riconosce", "mappa", "etichette", "regole", "azioni"};
        if (std::find(CAMPI.begin(), CAMPI.end(), k.str()) == CAMPI.end()) sbaglio(file, "campo sconosciuto «" + std::string(k.str()) + "»");
    }
    p.nome = t["nome"].value_or(std::string{}), p.breve = t["breve"].value_or(std::string{}), p.foggia = t["foggia"].value_or(std::string("generico")), p.nota = t["nota"].value_or(std::string{}), p.mappa = t["mappa"].value_or(std::string{});
    if (p.nome.empty() || p.breve.empty()) sbaglio(file, "mancano nome e breve");
    if (const auto* a = t["riconosce"].as_array()) for (const auto& v : *a) p.riconosce.push_back(v.value_or(std::string{}));
    if (const auto* e = t["etichette"].as_table())
        for (const auto& [k, v] : *e) {
            const Controllo c = controllo(std::string(k.str()));
            if (c == VUOTO) sbaglio(file, "controllo sconosciuto «" + std::string(k.str()) + "»");
            p.etichette[idx(c)] = v.value_or(std::string{});
        }
    if (const auto* r = t["regole"].as_table()) leggi_regole(*r, p.regole, file);
    if (const auto* a = t["azioni"].as_table()) leggi_azioni(*a, p.pad, file);
    return p;
}

void Preset::scrivi(const std::string& file) const {
    std::ostringstream o;
    o << "# Un preset di comandi di OCTANE, esportato dalla schermata COMANDI. Il formato è spiegato in data/comandi/LEGGIMI.md\nversione = 1\nnome = \"" << sicura(nome) << "\"\nbreve = \"" << sicura(breve) << "\"\nfoggia = \"" << sicura(foggia)
      << "\"\nnota = \"" << sicura(nota) << "\"\nriconosce = [";
    for (std::size_t i = 0; i < riconosce.size(); ++i) o << (i ? ", " : "") << '"' << sicura(riconosce[i]) << '"';
    o << "]\n";
    if (!mappa.empty()) o << "mappa = \"" << sicura(mappa) << "\"\n";
    o << "\n[etichette]\n";
    for (std::size_t i = 0; i < CONTROLLI; ++i) if (!etichette[i].empty()) o << NOMI[i] << " = \"" << sicura(etichette[i]) << "\"\n";
    o << "\n[regole]\n", scrivi_regole(o, regole), o << "\n[azioni]\n";
    const Disposizione serie = disposizione_di_serie();
    for (std::size_t i = 0; i < AZIONI; ++i) if (pad[i] != serie[i]) scrivi_coppia(o, TAVOLA[i].id, pad[i], VUOTO, id_controllo);
    al_sicuro(file, o.str());
}

std::string LibroComandi::percorso_normale() {
    return (cartella_personale() / "comandi.toml").string();
}

void LibroComandi::rileggi() {
    libreria_.clear(), avviso_.clear();
    const auto cartella = [](const std::string& dove) {
        std::vector<std::string> v;
        std::error_code e;
        for (const auto& f : std::filesystem::directory_iterator(dove, e)) if (f.path().extension() == ".toml") v.push_back(f.path().string());
        std::sort(v.begin(), v.end());
        return v;
    };
    for (const auto& f : elenco_dati(DATI + "/comandi", ".toml")) libreria_.push_back(Preset::carica(f));
    const auto ultimo = [](const Preset& p) { return p.id == "volante" ? 2 : p.id == "generico" ? 1 : 0; };
    std::stable_sort(libreria_.begin(), libreria_.end(), [&](const Preset& a, const Preset& b) { return std::pair(ultimo(a), a.nome) < std::pair(ultimo(b), b.nome); });
    if (cartella_.empty()) return;
    std::vector<Preset> miei;
    for (const auto& f : cartella(cartella_))   // un file di un altro può essere rovinato: si dice quale e si va avanti
        try {
            Preset p = Preset::carica(f);
            p.mio = true, p.id = "mio/" + p.id, miei.push_back(p);
        } catch (const std::exception&) { avviso_ = "NON SI LEGGE " + grande_scritto(std::filesystem::path(f).filename().string()); }
    libreria_.insert(libreria_.begin(), miei.begin(), miei.end());
}

const Preset& LibroComandi::preset(const std::string& id) const {
    const Preset* g = nullptr;
    for (const Preset& p : libreria_) if (p.id == id) return p; else if (p.id == "generico") g = &p;
    if (!g) throw std::runtime_error("manca il preset generico");
    return *g;
}

const Preset& LibroComandi::riconosci(const Apparecchio& a) const {
    const std::string s = a.sigla();
    for (const Preset& p : libreria_) if (std::find(p.riconosce.begin(), p.riconosce.end(), s) != p.riconosce.end()) return p;
    const std::string nome = grande_scritto(a.nome);   // le copie hanno numeri loro ma di solito dicono a chi somigliano
    for (const auto& [parola, id] : {std::pair{"MUTA", "trust_gxt_542_muta"}, {"360", "xbox_360"}, {"XINPUT", "xbox_360"}, {"XBOX", "xbox_one"}, {"X-BOX", "xbox_360"}, {"PS5", "playstation_5"}, {"DUALSENSE", "playstation_5"}, {"PS4", "playstation_4"},
                                     {"PS3", "playstation_3"}, {"SWITCH", "switch_pro"}, {"8BITDO", "ottobitdo"}, {"SHANWAN", "shanwan_generico"}, {"WHEEL", "volante"}, {"RACING", "volante"}, {"FERRARI", "volante"}})
        if (nome.find(parola) != std::string::npos) return preset(id);
    return preset("generico");
}

Profilo& LibroComandi::profilo(const Apparecchio& a) {
    const auto [q, nuovo] = visti.try_emplace(a.sigla());
    if (nuovo) {
        const Preset& p = riconosci(a);
        q->second.preset = p.id, q->second.pad = p.pad, q->second.regole = p.regole;
    }
    if (!a.nome.empty()) q->second.nome = a.nome;
    return q->second;
}

void LibroComandi::usa(const Apparecchio& a, const std::string& id) {
    Profilo& q = profilo(a);
    const Preset& p = preset(id);
    q.preset = p.id, q.pad = p.pad, q.regole = p.regole;
}

std::string LibroComandi::esporta(const Apparecchio& a) {
    if (cartella_.empty()) throw std::runtime_error("non c'è una cartella dove esportare");
    const Profilo& q = profilo(a);
    Preset p = preset(q.preset);
    p.pad = q.pad, p.regole = q.regole, p.riconosce = {a.sigla()};
    if (!q.mappa.empty()) p.mappa = q.mappa;
    std::string base;
    for (const char c : p.breve) if (std::isalnum(static_cast<unsigned char>(c))) base += static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    for (int i = 1;; ++i) {
        const std::string nome = base + "_" + std::to_string(i), file = cartella_ + "/" + nome + ".toml";
        if (std::filesystem::exists(file)) continue;
        if (const auto m = p.nome.rfind(" · MIO "); m != std::string::npos) p.nome.erase(m);
        p.nome += " · MIO " + std::to_string(i), p.nota = "ESPORTATO DA QUESTO COMPUTER";
        p.scrivi(file), rileggi();
        profilo(a).preset = "mio/" + nome;
        return file;
    }
}

LibroComandi LibroComandi::carica(const std::string& file, const std::string& mia) {
    LibroComandi c;
    c.file_ = file, c.cartella_ = !mia.empty() ? mia : file.empty() ? "" : std::filesystem::path(file).parent_path().string() + "/comandi";
    c.rileggi();
    if (file.empty() || !std::filesystem::exists(file)) return c;
    try {
        const toml::table t = toml::parse_file(dato(file));
        if (const auto* k = t["tasti"].as_table())
            for (const auto& [nome, v] : *k) {
                const auto a = azione(std::string(nome.str()));
                const auto* e = v.as_array();
                if (!a || !e) continue;
                auto& mie = c.tasti[idx(*a)];
                mie = {0, 0};
                for (std::size_t i = 0; i < std::min<std::size_t>(2, e->size()); ++i) mie[i] = tasto((*e)[i].value_or(std::string{}));
                if (!mie[0]) std::swap(mie[0], mie[1]);
                if (!mie[0] && dati(*a).serve) mie = dati(*a).tasti;   // un file scritto a mano non può togliere INVIO a tutti
            }
        for (const RegolaTasti& r : regole_tasti()) c.mano.*(r.campo) = std::clamp(t["tastiera"][r.id].value_or(c.mano.*(r.campo)), r.da, r.a);
        if (const auto* v = t["pad"].as_array())
            for (const auto& e : *v) {
                const auto* p = e.as_table();
                const std::string sigla = p ? (*p)["sigla"].value_or(std::string{}) : "";
                if (sigla.size() != 9) continue;
                Profilo q;
                q.preset = (*p)["preset"].value_or(std::string("generico")), q.nome = (*p)["nome"].value_or(std::string{}), q.mappa = (*p)["mappa"].value_or(std::string{});
                const Preset& base = c.preset(q.preset);
                q.pad = base.pad, q.regole = base.regole;
                if (const auto* r = (*p)["regole"].as_table()) leggi_regole(*r, q.regole, file);
                if (const auto* a = (*p)["azioni"].as_table()) leggi_azioni(*a, q.pad, file);
                if (const auto* u = (*p)["taratura"].as_table()) {
                    TaraturaPad letta;
                    letta.fatta = true;
                    for (const auto& [campo, dove] : {std::pair{"centro", &letta.centro}, {"basso", &letta.basso}, {"alto", &letta.alto}})
                        for (std::size_t i = 0; i < ASSI; ++i) (*dove)[i] = std::clamp((*u)[campo][i].value_or((*dove)[i]), -1.0, 1.0);
                    q.taratura = letta;
                }
                c.visti[sigla] = q;
            }
    } catch (const std::exception&) {            // si riparte di serie, ma quello di prima resta lì accanto
        std::error_code e;
        std::filesystem::rename(file, file + ".rovinato", e);
        c.tasti = tasti_di_serie(), c.mano = {}, c.visti.clear();
        c.avviso_ = "COMANDI ILLEGGIBILI: RIPARTO DA QUELLI DI SERIE";
    }
    return c;
}

void LibroComandi::salva() const {
    if (file_.empty()) return;
    std::ostringstream o;
    o << "# OCTANE, i comandi. Si scrive da solo dalla schermata COMANDI\nversione = 1\n\n[tasti]\n";
    for (std::size_t i = 0; i < AZIONI; ++i) scrivi_coppia(o, TAVOLA[i].id, tasti[i], 0, id_tasto);
    o << "\n[tastiera]\n";
    for (const RegolaTasti& r : regole_tasti()) o << r.id << " = " << mano.*(r.campo) << '\n';
    for (const auto& [sigla, q] : visti) {
        o << "\n[[pad]]\nsigla = \"" << sigla << "\"\nnome = \"" << sicura(q.nome) << "\"\npreset = \"" << sicura(q.preset) << "\"\n";
        if (!q.mappa.empty()) o << "mappa = \"" << sicura(q.mappa) << "\"\n";
        o << "[pad.regole]\n", scrivi_regole(o, q.regole), o << "[pad.azioni]\n";
        for (std::size_t i = 0; i < AZIONI; ++i) scrivi_coppia(o, TAVOLA[i].id, q.pad[i], VUOTO, id_controllo);
        if (!q.taratura.fatta) continue;
        o << "[pad.taratura]\n";
        for (const auto& [campo, v] : {std::pair{"centro", &q.taratura.centro}, {"basso", &q.taratura.basso}, {"alto", &q.taratura.alto}}) {
            o << campo << " = [";
            for (std::size_t i = 0; i < ASSI; ++i) o << (i ? ", " : "") << std::round((*v)[i] * 1e4) / 1e4;
            o << "]\n";
        }
    }
    al_sicuro(file_, o.str());
}

// ---------------------------------------------------------------- cambiare un comando

EsitoComando assegna(Disposizione& d, Azione a, std::size_t posto, Controllo c) { return dai(d, a, posto, c, VUOTO, [](Controllo x) { return grande_scritto(id_controllo(x)); }); }
EsitoComando assegna(DisposizioneTasti& d, Azione a, std::size_t posto, int k) { return dai(d, a, posto, k, 0, nome_tasto); }
EsitoComando libera(Disposizione& d, Azione a, std::size_t posto) { return togli(d, a, posto, VUOTO); }
EsitoComando libera(DisposizioneTasti& d, Azione a, std::size_t posto) { return togli(d, a, posto, 0); }
int quante_mancano(const Disposizione& d) {
    int q = 0;
    for (std::size_t i = 0; i < AZIONI; ++i) q += TAVOLA[i].serve && d[i][0] == VUOTO && d[i][1] == VUOTO;
    return q;
}

// ---------------------------------------------------------------- leggere le mani

double curvo(double v, double esponente) { return std::copysign(std::pow(std::abs(v), esponente), v); }

double premuto(const Ingressi& i, Controllo c, const TaraturaPad& t, const Regole& r) {
    if (c == VUOTO) return 0;
    if (idx(c) < PULSANTI) return i.pulsanti[idx(c)] ? 1 : 0;
    if (c == Controllo::lt || c == Controllo::rt) { const Asse a = c == Controllo::lt ? LT : RT; return sul_tratto(t.corretto(a, i.assi[a]), r.zona_grilletti, r.fondo_grilletti); }
    const auto k = idx(c) - idx(Controllo::lx_meno);
    const Asse a = static_cast<Asse>(k / 2);
    const double v = t.corretto(a, i.assi[a]);
    return sul_tratto(k % 2 ? v : -v, a == LX || a == LY ? r.zona_sinistra : r.zona_destra, r.fondo_levette);
}

void Lettore::contesto(Contesto c) {
    if (c == contesto_) return;
    // Un comando che si sta tenendo premuto non deve diventarne un altro: la freccia del menu non è il gas finché non la si lascia
    const auto attivo = [&](Controllo x) { return idx(x) < PULSANTI ? ora_.pulsanti[idx(x)] : giu_[idx(x)]; };
    for (std::size_t i = 0; i < AZIONI; ++i) {
        if (!(TAVOLA[i].contesti & static_cast<unsigned>(contesto_)) || (TAVOLA[i].contesti & static_cast<unsigned>(c))) continue;
        for (const int k : comandi_->tasti[i]) if (k && ora_.tasti[static_cast<std::size_t>(k)]) fermi_tasti_[static_cast<std::size_t>(k)] = true;
        if (profilo_) for (const Controllo x : profilo_->pad[i]) if (x != VUOTO && attivo(x)) fermi_pad_[idx(x)] = true;
    }
    contesto_ = c, scatta_.fill(false), tenuta_.fill(0), vale_.fill(0);
}

void Lettore::leggi(const Ingressi& i, double dt) {
    ora_ = i;
    static const Profilo NESSUNO;
    const Profilo& p = profilo_ ? *profilo_ : NESSUNO;
    const bool c_e_pad = profilo_ && i.pad;
    for (std::size_t k = 0; k < TASTI; ++k) if (!i.tasti[k] || i.tasti_scesi[k]) fermi_tasti_[k] = false;
    std::array<bool, CONTROLLI> sceso{};
    for (std::size_t k = 0; k < CONTROLLI; ++k) {
        if (k < PULSANTI) sceso[k] = c_e_pad && i.pulsanti_scesi[k], giu_[k] = c_e_pad && i.pulsanti[k];
        else {                                   // una leva fa da tasto oltre il 60 %, e smette sotto il 35
            const double v = c_e_pad ? premuto(i, static_cast<Controllo>(k), p.taratura, p.regole) : 0;
            const bool era = giu_[k];
            giu_[k] = v > (era ? 0.35 : 0.60), sceso[k] = giu_[k] && !era;
        }
        if (!giu_[k] || sceso[k]) fermi_pad_[k] = false;
        if (sceso[k]) dal_pad_ = true;
    }
    if (std::find(i.tasti_scesi.begin(), i.tasti_scesi.end(), true) != i.tasti_scesi.end()) dal_pad_ = false;

    for (std::size_t a = 0; a < AZIONI; ++a) {
        scatta_[a] = false, vale_[a] = 0;
        if (!(TAVOLA[a].contesti & static_cast<unsigned>(contesto_))) { tenuta_[a] = 0; continue; }
        bool giu = false;
        for (const int k : comandi_->tasti[a]) {
            if (!k) continue;
            const auto j = static_cast<std::size_t>(k);
            if (i.tasti_scesi[j]) scatta_[a] = true;
            if (i.tasti[j] && !fermi_tasti_[j]) giu = true, vale_[a] = 1;
        }
        if (c_e_pad)
            for (const Controllo x : p.pad[a]) {
                if (x == VUOTO) continue;
                if (sceso[idx(x)]) scatta_[a] = true;
                if (fermi_pad_[idx(x)]) continue;
                giu = giu || giu_[idx(x)], vale_[a] = std::max(vale_[a], premuto(i, x, p.taratura, p.regole));
            }
        const double prima = tenuta_[a];
        tenuta_[a] = giu ? prima + dt : 0;
        if (TAVOLA[a].ripete && giu && !scatta_[a] && tenuta_[a] >= 0.37) scatta_[a] = std::floor((tenuta_[a] - 0.37) / 0.115) > std::floor((prima - 0.37) / 0.115);
    }

    mani_ = {};
    if (contesto_ == MENU) { sterzo_ = sterzo_pad_ = gas_ = freno_ = frizione_ = 0; return; }
    // Per ogni azione da dosare: quanto dicono i tasti, che sono tutto o niente, e quanto dicono le leve
    struct Dose { double tasti = 0, scatti = 0, leve = 0; };
    const auto dose = [&](Azione a) {
        Dose d;
        for (const int k : comandi_->tasti[idx(a)]) if (k) d.tasti = std::max(d.tasti, tasto_(k));
        if (c_e_pad)
            for (const Controllo x : p.pad[idx(a)]) {
                if (x == VUOTO || fermi_pad_[idx(x)]) continue;
                double& dove = idx(x) < PULSANTI ? d.scatti : d.leve;
                dove = std::max(dove, premuto(i, x, p.taratura, p.regole));
            }
        return d;
    };
    const auto verso = [](double& v, double meta, double passo) { v += std::clamp(meta - v, -passo, passo); };
    const Dose s = dose(Azione::sterzo_sinistra), d = dose(Azione::sterzo_destra), g = dose(Azione::gas), f = dose(Azione::freno), z = dose(Azione::frizione);
    const ManoTastiera& m = comandi_->mano;
    const double voluto = std::clamp(s.tasti + s.scatti - d.tasti - d.scatti, -1.0, 1.0);
    verso(sterzo_, voluto, (voluto == 0.0 || voluto * sterzo_ < 0 ? m.ritorno : m.andata) * dt);   // il tasto è tutto o niente, le mani no
    const double leva = curvo(s.leve - d.leve, p.regole.curva_sterzo) * p.regole.sterzo_massimo;
    verso(sterzo_pad_, leva, p.regole.dolcezza > 0 ? dt / (0.02 + 0.40 * p.regole.dolcezza) : 9);
    mani_.sterzo = std::abs(sterzo_pad_) > 1e-6 ? sterzo_pad_ : sterzo_;
    const auto pedale = [&](double& ora, const Dose& q, double curva) {   // scende piano se glielo si chiede, risale subito
        const double tasto = q.tasti, piede = std::max(q.scatti, curvo(q.leve, curva)), meta = std::max(tasto, piede), tempo = piede >= tasto ? p.regole.pedali_s : m.pedali;
        ora = meta <= ora || tempo <= 0 ? meta : std::min(meta, ora + dt / tempo);
        return ora;
    };
    mani_.gas = pedale(gas_, g, p.regole.curva_gas), mani_.freno = pedale(freno_, f, p.regole.curva_freno);
    const double giu = std::max(z.tasti, z.scatti);
    frizione_ = giu > 0 ? 1 : std::max(0.0, p.regole.frizione_s > 0 ? frizione_ - dt / p.regole.frizione_s : 0.0);
    mani_.frizione = std::max(frizione_, z.leve);
    mani_.freno_a_mano = vale(Azione::freno_a_mano);
    mani_.cambio = (scatta(Azione::marcia_su) ? 1 : 0) - (scatta(Azione::marcia_giu) ? 1 : 0);
}

// ---------------------------------------------------------------- taratura

void Taratore::guarda(const Ingressi& i, double dt) {
    if (passo_ == Passo::riposo) {
        ++letture_, tempo_ += dt;
        for (std::size_t k = 0; k < ASSI; ++k) somma_[k] += i.assi[k];
        for (std::size_t k = 0; k < ASSI; ++k) {
            const double media = somma_[k] / letture_, via = std::abs(i.assi[k] - media);
            if (via > 0.12) { tempo_ = 0, letture_ = 0, rumore_ = 0, somma_.fill(0); return; }   // qualcuno la sta toccando: si ricomincia
            rumore_ = std::max(rumore_, via);
        }
        if (tempo_ < 1.5) return;
        for (std::size_t k = 0; k < ASSI; ++k) basso_[k] = alto_[k] = centro_[k] = somma_[k] / letture_;
        passo_ = Passo::giro;
        return;
    }
    if (passo_ == Passo::giro)
        for (std::size_t k = 0; k < ASSI; ++k) basso_[k] = std::min(basso_[k], i.assi[k]), alto_[k] = std::max(alto_[k], i.assi[k]);
}

double Taratore::quanto() const {
    if (passo_ == Passo::riposo) return std::min(1.0, tempo_ / 1.5);
    double q = 0;                                // quattro levette per due versi, due grilletti
    for (std::size_t k = 0; k < 4; ++k) q += std::min(1.0, (centro_[k] - basso_[k]) / 0.7) + std::min(1.0, (alto_[k] - centro_[k]) / 0.7);
    for (std::size_t k = LT; k <= RT; ++k) q += std::min(1.0, (alto_[k] - centro_[k]) / 0.7);
    return passo_ == Passo::fatta ? 1 : q / 10;
}

bool Taratore::completa() const { return passo_ == Passo::fatta || (passo_ == Passo::giro && quanto() > 0.999); }

TaraturaPad Taratore::risultato() const {
    TaraturaPad t;
    t.fatta = true;
    for (std::size_t k = 0; k < ASSI; ++k) {
        const bool leva = k < LT;
        if (leva) t.centro[k] = centro_[k];
        if (leva && centro_[k] - basso_[k] > 0.4) t.basso[k] = centro_[k] - (centro_[k] - basso_[k]) * 0.98;   // un filo prima del bordo, che ci si arrivi sempre
        if (alto_[k] - centro_[k] > 0.4) t.alto[k] = centro_[k] + (alto_[k] - centro_[k]) * 0.98;
        if (!leva) t.basso[k] = std::min(0.3, centro_[k]);
    }
    return t;
}

// ---------------------------------------------------------------- insegnare un pad

const std::vector<Insegnante::Domanda>& Insegnante::domande() {
    static const std::vector<Domanda> D{
        {"leftx", "SPINGI A DESTRA LA LEVETTA SINISTRA, O GIRA IL VOLANTE A DESTRA", false}, {"righttrigger", "PREMI A FONDO IL GAS: GRILLETTO DESTRO, O PEDALE", false}, {"lefttrigger", "PREMI A FONDO IL FRENO: GRILLETTO SINISTRO, O PEDALE", false},
        {"a", "PREMI IL TASTO PER CONFERMARE: QUELLO IN BASSO DEI QUATTRO", false}, {"b", "PREMI IL TASTO PER TORNARE INDIETRO: QUELLO A DESTRA", false}, {"x", "PREMI IL TASTO A SINISTRA DEI QUATTRO", true}, {"y", "PREMI IL TASTO IN ALTO DEI QUATTRO", true},
        {"rightshoulder", "PREMI IL DORSALE DESTRO, O LA LEVA DESTRA DEL VOLANTE", true}, {"leftshoulder", "PREMI IL DORSALE SINISTRO, O LA LEVA SINISTRA DEL VOLANTE", true}, {"start", "PREMI START", false}, {"back", "PREMI SELECT, O BACK", true},
        {"dpup", "PREMI LA CROCE IN SU", true}, {"dpright", "PREMI LA CROCE A DESTRA", true}, {"dpdown", "PREMI LA CROCE IN GIÙ", true}, {"dpleft", "PREMI LA CROCE A SINISTRA", true}, {"lefty", "TIRA GIÙ LA LEVETTA SINISTRA", true},
        {"rightx", "SPINGI A DESTRA LA LEVETTA DESTRA", true}, {"righty", "TIRA GIÙ LA LEVETTA DESTRA", true}, {"leftstick", "SCHIACCIA LA LEVETTA SINISTRA", true}, {"rightstick", "SCHIACCIA LA LEVETTA DESTRA", true}, {"guide", "PREMI HOME", true}};
    return D;
}

std::string Insegnante::asse() const {
    const std::string campo = domande()[qui_].campo, nome = "a" + std::to_string(asse_mosso_);
    const double da = riposo_.assi[static_cast<std::size_t>(asse_mosso_)];
    
    if (campo == "leftx" || campo == "lefty" || campo == "rightx" || campo == "righty") return fin_dove_ > da ? nome : nome + "~";
    if (da < -0.7) return nome;                  // un pedale che parte da un estremo usa tutta la corsa; uno che parte dal centro, metà
    if (da > 0.7) return nome + "~";
    return (fin_dove_ > da ? "+" : "-") + nome;
}

std::string Insegnante::mosso(const Grezzo& g) {
    const auto preso = [&](const std::string& s) { return std::find(trovati_.begin(), trovati_.end(), s) != trovati_.end(); };
    asse_mosso_ = -1;
    for (std::size_t k = 0; k < std::min(g.assi.size(), riposo_.assi.size()); ++k) {   // prima le leve: certi grilletti muovono una leva e un tasto insieme
        if (std::abs(g.assi[k] - riposo_.assi[k]) < 0.65) continue;
        asse_mosso_ = static_cast<int>(k), fin_dove_ = g.assi[k];
        if (const std::string s = asse(); !preso(s)) return s;
        asse_mosso_ = -1;
    }
    for (std::size_t k = 0; k < std::min(g.croci.size(), riposo_.croci.size()); ++k)
        for (const int bit : {1, 2, 4, 8})
            if (const std::string s = "h" + std::to_string(k) + "." + std::to_string(bit); g.croci[k] == bit && riposo_.croci[k] != bit && !preso(s)) return s;
    for (std::size_t k = 0; k < std::min(g.pulsanti.size(), riposo_.pulsanti.size()); ++k)
        if (const std::string s = "b" + std::to_string(k); g.pulsanti[k] && !riposo_.pulsanti[k] && !preso(s)) return s;
    return "";
}

bool Insegnante::a_riposo(const Grezzo& g) const {
    for (std::size_t k = 0; k < std::min(g.assi.size(), riposo_.assi.size()); ++k) if (std::abs(g.assi[k] - riposo_.assi[k]) > 0.25) return false;
    return g.pulsanti == riposo_.pulsanti && g.croci == riposo_.croci;
}

void Insegnante::guarda(const Grezzo& g, double dt) {
    double via = 0;
    for (std::size_t k = 0; k < std::min(g.assi.size(), prima_.assi.size()); ++k) via = std::max(via, std::abs(g.assi[k] - prima_.assi[k]));
    quieto_ = via < 0.02 && !prima_.assi.empty() ? quieto_ + dt : 0, prima_ = g;
    if (finito()) return;
    if (attende_) {
        // Un pedale mai toccato può dirsi a metà finché non lo si muove: se da un po' sta fermo altrove e niente è premuto, è quello il suo riposo
        if (quieto_ > 1.2 && g.pulsanti == riposo_.pulsanti && g.croci == riposo_.croci && !a_riposo(g)) {
            riposo_.assi = g.assi;
            if (asse_mosso_ >= 0 && qui_ > 0) --qui_, trovati_[qui_] = asse(), ++qui_;
        }
        if (a_riposo(g)) attende_ = false, fermo_.clear(), da_ = 0;
        return;
    }
    const std::string campo = domande()[qui_].campo;
    const bool pedale = campo == "righttrigger" || campo == "lefttrigger";
    const std::string ora = mosso(g);
    da_ = ora == fermo_ ? da_ + dt : 0, fermo_ = ora;
    if (ora.empty() || da_ < (pedale && asse_mosso_ < 0 ? 0.5 : 0.10)) return;   // un tasto da solo può essere un grilletto che non è ancora arrivato in fondo
    trovati_[qui_++] = ora, attende_ = true;
}

void Insegnante::salta() { if (!finito() && !attende_ && domande()[qui_].salta) trovati_[qui_++].clear(); }
void Insegnante::indietro() { if (qui_ > 0) trovati_[--qui_].clear(), attende_ = true, fermo_.clear(); }

std::string Insegnante::mappa() const {
    std::string s;
    for (std::size_t i = 0; i < trovati_.size(); ++i) if (!trovati_[i].empty()) s += (s.empty() ? "" : ",") + std::string(domande()[i].campo) + ":" + trovati_[i];
    return s;
}

// ---------------------------------------------------------------- quello che si sente nelle mani

Scossa Vibrazione::avanza(double dt, const QuadroSonoro& q, int marcia, const Regole& r) {
    const SuonoAuto& a = q.auto_[0];
    tempo_ += dt;
    if (primo_) urti_ = q.urti, marcia_ = marcia, primo_ = false;
    if (q.urti > urti_) colpo_ = std::clamp(q.colpo / 10, 0.25, 1.0);
    if (marcia != marcia_ && marcia != 0) scatto_ = 1;
    urti_ = q.urti, marcia_ = marcia;
    colpo_ = std::max(0.0, colpo_ - dt / 0.45), scatto_ = std::max(0.0, scatto_ - dt / 0.07);
    Scossa s;
    if (a.acceso && a.volume > 0) {
        const double su = a.omega / std::max(1.0, a.massimo), minimo = std::clamp(1.6 - a.omega / std::max(1.0, a.minimo) * 0.8, 0.0, 1.0);
        const double zoppica = 0.5 + 0.5 * std::sin(tempo_ * (9 + 2 * a.voce.camme));   // al minimo le camme spinte si sentono nelle mani
        s.basso += r.vibra_motore * (0.10 + 0.06 * a.voce.camme) * minimo * zoppica;
        s.alto += r.vibra_motore * 0.55 * std::clamp((su - 0.88) / 0.12, 0.0, 1.0) * (0.4 + 0.6 * a.carico);
    }
    s.basso += r.vibra_motore * 0.45 * scatto_;
    s.basso += r.vibra_gomme * 0.30 * a.gomme, s.alto += r.vibra_gomme * 0.65 * a.gomme;
    s.basso += r.vibra_urti * colpo_, s.alto += r.vibra_urti * 0.6 * colpo_;
    return {std::clamp(s.basso * r.vibra, 0.0, 1.0), std::clamp(s.alto * r.vibra, 0.0, 1.0)};
}

}  // namespace octane
