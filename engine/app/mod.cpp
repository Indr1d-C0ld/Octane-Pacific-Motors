#include "mod.hpp"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <fstream>
#include <memory>
#include <set>
#include <sstream>
#include <stdexcept>

#include "cartelle.hpp"
#include "comandi.hpp"
#include "economia.hpp"
#include "file_sicuro.hpp"
#include "grafica/abitacolo.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/dati.hpp"
#include "grafica/foglio.hpp"
#include "grafica/immagine.hpp"
#include "guida.hpp"
#include "nucleo/aiuti.hpp"
#include "nucleo/veicolo.hpp"
#include "pacco.hpp"
#include "partita.hpp"
#include "piloti.hpp"
#include "scritte.hpp"
#include "toml.hpp"
#include "usato.hpp"

namespace octane {

namespace fs = std::filesystem;

namespace {

const std::string DATI = OCTANE_DATI;
[[noreturn]] void no(const std::string& s) { throw std::runtime_error(s); }

// Quanto può pesare un file di testo di una mod. Il più grande del gioco, piloti.toml, pesa 140 KB
constexpr std::uintmax_t CARTELLINO = 64u << 10, TESTO = 2u << 20;

std::string leggi_tutto(const fs::path& p) {
    std::ifstream f(p, std::ios::binary);
    if (!f) no("non si apre " + p.filename().string());
    return {std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>()};
}
void scrivi_tutto(const fs::path& p, const std::string& s) {
    fs::create_directories(p.parent_path());
    std::ofstream f(p, std::ios::binary);
    f << s;
    if (!f.flush()) no("non riesco a scrivere " + p.string());
}

// Un file TOML, con l'errore detto come lo direbbe una persona: quale file, che riga
toml::table tavola(const fs::path& file, const std::string& nome, std::uintmax_t massimo = TESTO) {
    try { return toml::parse(leggi_ragionevole(file, massimo)); }
    catch (const toml::parse_error& e) { no(nome + ", riga " + std::to_string(e.source().begin.line) + ": " + std::string(e.description())); }
}

// Le cartelle che il gestore tiene per sé accanto alle mod, e i nomi che Windows non dà a nessuno: una mod che si chiama così non si troverebbe più
bool nostra(const std::string& s) { return s == "unione" || s == "cestino" || s == "pacchetti"; }
bool id_buono(const std::string& s) { return !nostra(s) && s != "in_corso" && percorso_sicuro(s) && s.size() >= 2 && s.size() <= 48 && s.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_-") == std::string::npos && s[0] != '-'; }

// Dove il gioco va a leggere: un file messo altrove non servirebbe a niente, e chi l'ha fatto lo deve sapere
bool lo_legge(const std::string& r) {
    static constexpr const char* CARTELLE[] = {"abitacoli/", "auto/", "comandi/", "luoghi/", "modelli/", "officina/", "usato/"};
    const auto finisce = [&](const std::string& f) { return r.size() > f.size() && r.compare(r.size() - f.size(), f.size(), f) == 0; };
    if (r == "obiettivi.toml" || r == "piloti.toml" || r == "venditori.toml" || r == "regole.toml" || r == "palette/tramonto.pal") return true;
    for (const char* c : CARTELLE) if (r.rfind(c, 0) == 0) return finisce(".toml") && std::count(r.begin(), r.end(), '/') == 1;
    if (r.rfind("caratteri/", 0) == 0) return finisce(".fnt");
    return r.rfind("sprite/", 0) == 0 && (finisce(".png") || finisce(".fgl") || finisce(".fgs"));
}

std::vector<std::string> file_in(const fs::path& d) {      // relativi, con le barre normali, in ordine; i collegamenti no
    std::vector<std::string> v;
    std::error_code e;
    if (!fs::is_directory(d, e)) return v;
    for (fs::recursive_directory_iterator q(d, e), f; !e && q != f; q.increment(e)) {
        if (q->is_symlink() || !q->is_regular_file()) continue;
        const std::string n = fs::relative(q->path(), d).generic_string();
        if (n.front() != '.' && n.find("/.") == std::string::npos && n.back() != '~') v.push_back(n);
        if (v.size() > 5000) no("troppi file: più di cinquemila");
    }
    std::sort(v.begin(), v.end());
    return v;
}

// ---------------------------------------------------------------- fondere un ritocco

std::string chi_e(const toml::table& t) {              // le voci di un elenco si riconoscono dall'id, o dal nome
    for (const char* k : {"id", "nome"}) if (const auto s = t[k].value<std::string>()) return *s;
    return {};
}
bool ha(const toml::table& t, const char* k) { return t[k].value_or(false); }

struct Fusione {
    std::set<std::string> toccate, nuove;               // voci cambiate, voci che prima non c'erano

    // «* 0.9», «+ 12», «- 3»: si parte dal valore che c'è, così due mod che toccano lo stesso numero si sommano invece di coprirsi
    static bool conto(const toml::node& prima, const toml::node& ora, toml::table& dove, const std::string& k, const std::string& qui) {
        const auto s = ora.value<std::string>();
        if (!s || !prima.is_number() || s->size() < 2 || std::string("*+-").find((*s)[0]) == std::string::npos) return false;
        std::istringstream ss(s->substr(1));
        ss.imbue(std::locale::classic());
        double n = 0;
        std::string resto;
        if (!(ss >> n) || (ss >> resto) || !std::isfinite(n)) no(qui + ": «" + *s + "» non è un conto. Si scrive \"* 0.9\", \"+ 12\" o \"- 3\"");
        const double v = *prima.value<double>(), r = (*s)[0] == '*' ? v * n : (*s)[0] == '+' ? v + n : v - n;
        if (prima.is_integer()) dove.insert_or_assign(k, static_cast<std::int64_t>(std::llround(r)));
        else dove.insert_or_assign(k, r);
        return true;
    }

    void tavole(toml::table& a, const toml::table& b, const std::string& dove) {
        for (const auto& [chiave, v] : b) {
            const std::string k(chiave.str()), qui = dove.empty() ? k : dove + "." + k;
            if (k[0] == '_') { if (k != "_togli" && k != "_svuota" && k != "_dopo") no(qui + ": ordine sconosciuto. Ci sono _togli, _svuota e _dopo"); continue; }
            toml::node* c = a.get(k);
            if (const auto* t = v.as_table()) {
                if (ha(*t, "_togli")) { if (!c) no(qui + ": non c'è, non si può togliere"); a.erase(k), toccate.insert(qui); continue; }
                if (c && c->is_table()) { if (ha(*t, "_svuota")) c->as_table()->clear(); tavole(*c->as_table(), *t, qui); continue; }
            }
            if (const auto* e = v.as_array(); e && !e->empty() && e->is_array_of_tables() && c && c->is_array_of_tables()) { elenchi(*c->as_array(), *e, qui); continue; }
            (c ? toccate : nuove).insert(qui);
            if (!c || !conto(*c, v, a, k, qui)) a.insert_or_assign(k, v);
        }
    }

    void elenchi(toml::array& a, const toml::array& b, const std::string& dove) {
        for (const auto& n : b) {
            const toml::table& t = *n.as_table();
            if (ha(t, "_svuota")) { a.clear(), toccate.insert(dove); if (t.size() == 1) continue; }
            const std::string chi = chi_e(t), qui = dove + "[" + chi + "]";
            std::size_t i = 0;
            while (i < a.size() && (chi.empty() || chi_e(*a[i].as_table()) != chi)) ++i;
            if (ha(t, "_togli")) {
                if (i == a.size()) no(dove + ": non c'è «" + chi + "» da togliere");
                a.erase(a.cbegin() + static_cast<std::ptrdiff_t>(i)), toccate.insert(qui);
            } else if (i < a.size()) tavole(*a[i].as_table(), t, qui);
            else {
                toml::table nuova;                      // passa di qui anche una voce nuova: così gli ordini con la sottolineatura non finiscono nel file
                Fusione().tavole(nuova, t, qui);
                std::size_t posto = a.size();           // in fondo, o subito dopo quella che dice
                if (const auto dopo = t["_dopo"].value<std::string>()) {
                    for (posto = 0; posto < a.size() && chi_e(*a[posto].as_table()) != *dopo;) ++posto;
                    if (posto++ == a.size()) no(qui + ": _dopo: non c'è «" + *dopo + "»");
                }
                a.insert(a.cbegin() + static_cast<std::ptrdiff_t>(posto), nuova), nuove.insert(qui);
            }
        }
    }
};

// ---------------------------------------------------------------- la forma dei file

// Che cosa ci si aspetta in ogni voce, imparato dai file del gioco dello stesso tipo: chi legge si fida, e una tabella al posto di un numero lo farebbe cadere
struct Forma {
    std::set<char> tipi;                                // n numero, s testo, b sì o no, t tabella, e elenco
    std::map<std::string, Forma> voci;                  // di una tabella
    std::shared_ptr<Forma> dentro;                      // di un elenco
    double massimo = 0;                                 // di un numero: il più grande che si sia visto, senza segno

    static char tipo(const toml::node& n) { return n.is_number() ? 'n' : n.is_string() ? 's' : n.is_boolean() ? 'b' : n.is_table() ? 't' : n.is_array() ? 'e' : 'x'; }
    void impara(const toml::node& n) {
        tipi.insert(tipo(n));
        if (n.is_number()) massimo = std::max(massimo, std::abs(n.value_or(0.0)));
        if (const auto* t = n.as_table()) for (const auto& [k, v] : *t) voci[std::string(k.str())].impara(v);
        if (const auto* a = n.as_array()) {
            if (!dentro) dentro = std::make_shared<Forma>();
            for (const auto& v : *a) dentro->impara(v);
        }
    }
    // `misure`: i numeri sono metri o pixel, e uno smisurato terrebbe fermo chi disegna: si arriva a venti volte il più grande che c'è nel gioco, e comunque fin lì.
    // Zero dove non ci sono misure (soldi, premi, chilometri): si lascia fare
    void controlla(const toml::node& n, const std::string& dove, std::vector<std::string>* sconosciute, double misure) const {
        if (!tipi.empty() && !tipi.contains(tipo(n))) {
            static const std::map<char, const char*> NOMI{{'n', "un numero"}, {'s', "un testo fra virgolette"}, {'b', "true o false"}, {'t', "una tabella"}, {'e', "un elenco"}};
            const auto q = NOMI.find(*tipi.begin());
            no(dove + ": qui ci vuole " + (q == NOMI.end() ? "altro" : q->second));
        }
        if (n.is_number()) {
            const double v = n.value_or(0.0), tetto = std::max(misure, 20 * massimo);
            if (!std::isfinite(v)) no(dove + ": non è un numero");
            if (misure > 0 && std::abs(v) > tetto) no(dove + ": è troppo grande, qui si arriva al massimo a " + std::to_string(static_cast<long long>(tetto)));
        }
        if (const auto* t = n.as_table())
            for (const auto& [k, v] : *t) {
                const std::string nome(k.str()), qui = dove.empty() ? nome : dove + "." + nome;
                const auto q = voci.find(nome);
                if (q != voci.end()) q->second.controlla(v, qui, sconosciute, misure);
                else if (sconosciute && !voci.empty()) sconosciute->push_back(qui);
            }
        if (const auto* a = n.as_array(); a && dentro) {
            std::size_t i = 0;
            for (const auto& v : *a) { const std::string chi = v.is_table() ? chi_e(*v.as_table()) : ""; dentro->controlla(v, dove + "[" + (chi.empty() ? std::to_string(++i) : chi) + "]", sconosciute, misure); }
        }
    }
};

const Forma& forma(const fs::path& base, const std::string& rel) {
    static std::map<std::string, Forma> note;
    const auto barra = rel.find('/');
    const std::string famiglia = barra == std::string::npos ? rel : rel == "usato/comuni.toml" || rel.rfind("luoghi/", 0) == 0 ? rel : rel.substr(0, barra);
    const std::string chiave = base.string() + "|" + famiglia;
    if (const auto q = note.find(chiave); q != note.end()) return q->second;
    Forma f;
    std::error_code e;
    if (famiglia == rel) { if (fs::exists(base / rel, e)) f.impara(tavola(base / rel, rel)); }
    else for (const auto& x : fs::directory_iterator(base / famiglia, e)) if (x.path().extension() == ".toml" && x.path().filename() != "comuni.toml") f.impara(tavola(x.path(), x.path().filename().string()));
    return note[chiave] = std::move(f);
}

// ---------------------------------------------------------------- le prove

std::set<std::string> nomi_del_foglio(const std::string& file) {
    std::ifstream f(file);
    std::set<std::string> v;
    for (std::string r; std::getline(f, r);) if (std::string n; !r.empty() && r[0] != '#' && std::istringstream(r) >> n) v.insert(n);
    return v;
}

void prova_immagine(const fs::path& base, const std::string& rel) {
    const Immagine i = Immagine::png(DATI + "/" + rel);
    const bool foglio = c_e_dato(DATI + "/" + rel.substr(0, rel.size() - 4) + ".fgl");
    if (foglio) return;                                  // le misure di un foglio le dice il suo .fgl
    std::optional<Immagine> prima;
    if (fs::exists(base / rel)) prima = Immagine::png((base / rel).string());
    else if (rel.rfind("sprite/usato/", 0) == 0) prima = Immagine::png((base / "sprite/officina/piazzale.png").string());
    if (prima && (prima->w != i.w || prima->h != i.h)) no(rel + ": deve essere larga " + std::to_string(prima->w) + " e alta " + std::to_string(prima->h) + " pixel, è " + std::to_string(i.w) + " x " + std::to_string(i.h));
}

void prova_foglio(const fs::path& base, const std::string& rel) {
    const std::string nome = rel.substr(0, rel.size() - 4);
    (void)FoglioCose::carica(DATI + "/" + nome);
    if (!fs::exists(base / rel)) return;
    const auto ora = nomi_del_foglio(dato(DATI + "/" + rel));
    for (const std::string& n : nomi_del_foglio((base / rel).string())) if (!ora.contains(n)) no(rel + ": manca «" + n + "», che il gioco usa. Per aggiungere disegni senza rifare il foglio: " + nome.substr(nome.rfind('/') + 1) + "+nome.png e .fgl");
}

void prova_guida(const Scheda& s, const std::string& chi) {   // quattro secondi a tutto gas e due di frenata: una scheda impossibile si vede subito
    Veicolo v(s);
    Pilota p(Aiuti::turismo());
    ComandiGiocatore g;
    for (int i = 0; i < static_cast<int>(6 / PASSO); ++i) {
        const bool frena = i > static_cast<int>(4 / PASSO);
        g.gas = frena ? 0 : 1, g.freno = frena ? 1 : 0;
        v.passo(p.traduci(g, v, PASSO));
        const auto& st = v.stato();
        if (!std::isfinite(st.u) || !std::isfinite(st.v) || !std::isfinite(st.omega_motore) || std::abs(st.u) > 250) no(chi + ": con questi numeri l'auto non sta in strada, la fisica non torna");
    }
}

void prova_auto(const std::string& id) {
    for (const char* c : {"auto/", "officina/", "modelli/", "abitacoli/"})
        if (!c_e_dato(DATI + "/" + c + id + ".toml")) no("all'auto «" + id + "» manca " + c + id + ".toml. Per partire da un'altra auto: [eredita] nel cartellino");
    const Esemplare e = Esemplare::nuovo(id);
    prova_guida(e.scheda(e.montati), "auto/" + id + ".toml");
    const Catalogo& c = e.tipo->catalogo;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i)
        for (std::size_t k = 1; k < c.pezzi[i].scelte.size(); ++k) {
            Montaggio m = e.montati;
            m[i] = static_cast<int>(k);
            std::string fuori;
            (void)monta(e.tipo->scheda, c, m, {}, &fuori);
            if (!fuori.empty()) no("officina/" + id + ".toml: con «" + c.pezzi[i].scelte[k].nome + "» i numeri non tornano: " + fuori);
        }
    for (std::size_t i = 0; i < c.tarature.size(); ++i)      // e ogni taratura da un capo all'altro
        for (const int x : {0, c.tarature[i].scatti() - 1}) {
            Montaggio m = e.montati;
            m.tarature[i] = x;
            std::string fuori;
            (void)monta(e.tipo->scheda, c, m, {}, &fuori);
            if (!fuori.empty()) no("officina/" + id + ".toml: la taratura «" + c.tarature[i].id + "» arriva dove i numeri non tornano: " + fuori);
        }
    const Carattere piccolo = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), medio = Carattere::carica(DATI + "/caratteri/stampino16.fnt");
    (void)Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", piccolo, medio, {});
    if (!c_e_dato(DATI + "/sprite/officina/motore_" + c.motore + ".fgl")) no("officina/" + id + ".toml: nessun disegno per il motore «" + c.motore + "»");
    (void)Usato::di(id);
}

void prova_luogo(const std::string& nome) {
    std::vector<std::string> casi{nome};
    if (nome == "passo") casi = {"passo_000_su", "passo_208_giu", "passo_511_su", "passo_999_giu"};
    if (nome == "acquedotto") casi = {"acquedotto_000", "acquedotto_208", "acquedotto_511", "acquedotto_999"};
    if (nome == "passoalto") casi = {"passoalto_000_est", "passoalto_208_ovest", "passoalto_511_est", "passoalto_999_ovest"};
    for (const std::string& c : casi) {
        Guida g(Allestimento::di_serie(economia().rimessa.front()), c);
        Tela t;
        for (int i = 0; i < 90; ++i) g.avanza(1.0 / 30, g.pilota_automatico(15));
        g.disegna(t);
        if (!std::isfinite(g.posizione())) no("luoghi/" + nome + ".toml: su questa strada non si riesce a guidare");
    }
}

std::string pulito(std::string s, const fs::path& base, const std::map<std::string, std::string>& sopra) {   // i percorsi lunghi diventano quelli che chi scrive la mod conosce
    const auto cambia = [&](const std::string& a, const std::string& b) { if (!a.empty()) for (std::size_t p; (p = s.find(a)) != std::string::npos;) s.replace(p, a.size(), b); };
    for (const auto& [rel, vero] : sopra) cambia(vero, rel);
    cambia(DATI + "/", ""), cambia(base.string() + "/", "");
    return s.empty() ? "errore sconosciuto" : s;
}

// Prova i file toccati, con gli strati già messi
void prova(const fs::path& base, const std::set<std::string>& toccati, std::vector<std::string>& note) {
    std::set<std::string> auto_, luoghi, disegni_auto;
    bool testi = false;
    for (const std::string& r : toccati) {
        const std::string nome = fs::path(r).stem().string(), tipo = fs::path(r).extension().string(), primo = r.substr(0, r.find('/'));
        try {
            if (tipo == ".toml") {
                testi = true;
                std::vector<std::string> mai;
                const bool fissa = primo == "auto" || primo == "luoghi" || r == "regole.toml";
                forma(base, r).controlla(tavola(dato(DATI + "/" + r), r), "", fissa ? &mai : nullptr, primo == "luoghi" || primo == "abitacoli" ? 1000 : primo == "modelli" ? 50 : 0);
                for (const auto& m : mai) if (m.rfind("fonti.", 0) != 0) note.push_back(r + ": il gioco non conosce la voce " + m);
            }
            if (primo == "auto" || primo == "officina" || primo == "modelli" || primo == "abitacoli" || (primo == "usato" && nome != "comuni")) auto_.insert(nome);
            else if (primo == "luoghi") luoghi.insert(nome);
            else if (primo == "comandi") (void)Preset::carica(DATI + "/" + r);
            else if (primo == "caratteri") { const Carattere c = Carattere::carica(DATI + "/" + r); if (!c.ha(U'A') || !c.ha(U'0') || !c.ha(U'?')) no(r + ": mancano le lettere di base"); }
            else if (primo == "palette") (void)Palette::carica(DATI + "/" + r);
            else if (r.rfind("sprite/auto/", 0) == 0) { const std::string id = r.substr(12, r.find('/', 12) - 12); disegni_auto.insert(id); if (tipo == ".png") prova_immagine(base, r); }
            else if (tipo == ".png") prova_immagine(base, r);
            else if (tipo == ".fgl") {
                prova_foglio(base, r);
                const std::string luogo = nome.substr(0, nome.find('+'));   // «passo» o «passo+gente»: con quei disegni ci si deve poter correre
                if (primo == "sprite" && fs::exists(base / "luoghi" / (luogo + ".toml"))) luoghi.insert(luogo);
            }
        } catch (const std::exception& e) { const std::string s = e.what(); no(s.find(nome) == std::string::npos ? r + ": " + s : s); }
    }
    for (const auto& a : auto_) prova_auto(a);
    for (const auto& a : disegni_auto) (void)FoglioAuto::carica(DATI + "/sprite/auto/" + a), (void)Immagine::png(DATI + "/sprite/auto/" + a + "/cofano.png");
    for (const auto& l : luoghi) prova_luogo(l);
    if (testi) {                                         // quello che rimanda ad altro: un pilota a un pezzo, un annuncio a un difetto
        for (const std::string& id : economia().rimessa) (void)Esemplare::nuovo(id);
        std::set<std::string> visti;
        for (const Rivale& r : carica_piloti(DATI + "/piloti.toml")) if (!visti.insert(r.id).second) no("piloti.toml: due piloti con lo stesso id «" + r.id + "»");
        (void)Obiettivi::carica(DATI + "/obiettivi.toml");
        if (Venditore::tutti().empty()) no("venditori.toml: ne serve almeno uno");
        for (const std::string& f : elenco_dati(DATI + "/usato", ".toml")) if (const std::string id = fs::path(f).stem().string(); id != "comuni") (void)Usato::di(id);
    }
}

std::string adesso() { return std::to_string(std::chrono::duration_cast<std::chrono::seconds>(std::chrono::system_clock::now().time_since_epoch()).count()); }

void copia_cartella(const fs::path& da, const fs::path& a) {   // solo file veri: i collegamenti restano fuori
    for (const std::string& f : file_in(da)) fs::create_directories((a / f).parent_path()), fs::copy_file(da / f, a / f, fs::copy_options::overwrite_existing);
}

}  // namespace

// ---------------------------------------------------------------- le cartelle

GestoreMod::Cartelle GestoreMod::normali() {
    const fs::path base = DATI;
    return {base, base.parent_path() / "mod", cartella_personale() / "mod"};
}

GestoreMod::GestoreMod(Cartelle c, bool leggi_subito) : c_(std::move(c)), senza_(!leggi_subito) {
    if (senza_) return;                                  // --senza-mod: le cartelle non si aprono nemmeno, e il segnale resta per la prossima volta
    rileggi();
    std::error_code e;
    if (fs::exists(c_.mie / "in_corso", e)) {            // l'ultima volta il gioco non è arrivato in fondo
        std::string prova;                               // l'id di quella che si stava provando; vuoto se erano già tutte dentro
        std::getline(std::ifstream(c_.mie / "in_corso"), prova);
        const auto colpevole = std::find_if(mod_.begin(), mod_.end(), [&](const Mod& m) { return m.accesa && m.id == prova; });
        const auto ricorda = [&] { try { salva_ordine(); } catch (const std::exception&) {} };   // se il disco non vuole, per questa volta sono spente lo stesso
        if (colpevole != mod_.end()) {                   // si sa chi è stata: le altre restano
            colpevole->accesa = false, ricorda();
            avviso_ = "LA MOD «" + colpevole->id + "» HA FERMATO IL GIOCO MENTRE LA PROVAVO: L'HO SPENTA";
        } else if (std::any_of(mod_.begin(), mod_.end(), [](const Mod& m) { return m.accesa; })) {
            for (Mod& m : mod_) m.accesa = false;
            ricorda();
            avviso_ = "L'ULTIMA VOLTA IL GIOCO SI È CHIUSO MALE CON LE MOD ACCESE: LE HO SPENTE";
        }
        fs::remove(c_.mie / "in_corso", e);
    }
}

// Il segnale che il gioco va con le mod. Se il disco non vuole si gioca lo stesso
void GestoreMod::segnale(const std::string& id) const {
    try { scrivi_tutto(c_.mie / "in_corso", id + "\nC'è mentre il gioco va con le mod accese. Se resta, l'ultima volta qualcosa è andato storto: la prima riga dice quale mod si stava provando\n"); }
    catch (const std::exception&) {}
}

void GestoreMod::chiudi() { std::error_code e; if (applicata_ && !senza_) fs::remove(c_.mie / "in_corso", e); }

const Mod* GestoreMod::trova(const std::string& id) const {
    const auto q = std::find_if(mod_.begin(), mod_.end(), [&](const Mod& m) { return m.id == id; });
    return q == mod_.end() ? nullptr : &*q;
}

Mod GestoreMod::leggi(const fs::path& dove, bool compresa) const {
    Mod m;
    m.id = m.nome = dove.filename().string(), m.dove = dove, m.compresa = compresa;
    try {
        if (!id_buono(m.id)) no("il nome della cartella deve avere solo lettere minuscole, cifre, _ e -, e non essere uno di quelli riservati (in_corso, con, nul, com1 …)");
        const toml::table t = tavola(dove / "cartellino.toml", "cartellino.toml", CARTELLINO);
        m.nome = t["nome"].value_or(m.id), m.autore = t["autore"].value_or(std::string{}), m.versione = t["versione"].value_or(std::string{"1"}), m.descrizione = t["descrizione"].value_or(std::string{});
        for (const auto& [k, dentro] : {std::pair{"richiede", &m.richiede}, {"esclude", &m.esclude}})
            if (const auto* a = t[k].as_array()) for (const auto& x : *a) dentro->push_back(x.value_or(std::string{}));
        if (const auto* a = t["eredita"].as_table())
            for (const auto& [k, v] : *a) {
                if (!id_buono(std::string(k.str())) || !v.is_string()) no("cartellino.toml: [eredita] si scrive auto_nuova = \"auto_che_c_e\"");
                m.eredita[std::string(k.str())] = v.value_or(std::string{});
            }
        for (const std::string& f : file_in(dove)) {
            m.byte += fs::file_size(dove / f);
            const bool dati = f.rfind("dati/", 0) == 0, ritocco = f.rfind("ritocchi/", 0) == 0;
            if (!dati && !ritocco) continue;
            const std::string rel = f.substr(dati ? 5 : 9);
            if (!percorso_sicuro(rel)) no("nome di file non ammesso: " + rel);
            if (!lo_legge(rel)) { if (fs::path(rel).extension() != ".md") m.note.push_back(rel + ": il gioco non legge file qui"); continue; }
            if (ritocco && fs::path(rel).extension() != ".toml") { m.note.push_back(rel + ": si ritoccano solo i file .toml, gli altri vanno interi in dati"); continue; }
            (dati ? m.dati : m.ritocchi).push_back(rel);
        }
        if (fs::exists(dove / "testi.toml")) {
            const toml::table f = tavola(dove / "testi.toml", "testi.toml");
            if (const auto* a = f["frasi"].as_table())
                for (const auto& [k, v] : *a) {
                    const std::string da(k.str());
                    const auto s = v.value<std::string>();
                    if (!s) no("testi.toml: «" + da + "» vuole un testo fra virgolette");
                    if (std::count(s->begin(), s->end(), '#') > std::count(da.begin(), da.end(), '#')) no("testi.toml: «" + *s + "» ha più # di «" + da + "»");
                    m.frasi[da] = *s;
                }
        }
    } catch (const std::exception& e) { m.errore = e.what(); }
    return m;
}

void GestoreMod::rileggi() {
    std::vector<Mod> prima = std::move(mod_);
    mod_.clear();
    std::error_code e;
    for (const bool compresa : {true, false})            // una mia con lo stesso id copre quella compresa
        for (const auto& d : fs::directory_iterator(compresa ? c_.comprese : c_.mie, e)) {
            const std::string n = d.path().filename().string();
            if (std::error_code male; !d.is_directory(male) || d.is_symlink(male) || n[0] == '.' || nostra(n)) continue;
            Mod m = leggi(d.path(), compresa);
            std::erase_if(mod_, [&](const Mod& x) { return x.id == m.id; });
            if (const auto q = std::find_if(prima.begin(), prima.end(), [&](const Mod& x) { return x.id == m.id; }); q != prima.end()) {
                m.in_uso = q->in_uso;
                if (m.errore.empty()) m.errore = q->errore;
                if (q->in_uso) m.note = q->note;
            }
            mod_.push_back(std::move(m));
        }
    std::sort(mod_.begin(), mod_.end(), [](const Mod& a, const Mod& b) { return a.id < b.id; });
    if (prima.empty()) return leggi_ordine();
    const auto posto = [&](const Mod& m) { return std::find_if(prima.begin(), prima.end(), [&](const Mod& x) { return x.id == m.id; }) - prima.begin(); };
    std::stable_sort(mod_.begin(), mod_.end(), [&](const Mod& a, const Mod& b) { return posto(a) < posto(b); });
    for (Mod& m : mod_) if (const auto k = static_cast<std::size_t>(posto(m)); k < prima.size()) m.accesa = prima[k].accesa;
}

void GestoreMod::leggi_ordine() {
    std::error_code e;
    if (!fs::exists(c_.mie / "ordine.toml", e)) return;
    try {
        const toml::table t = tavola(c_.mie / "ordine.toml", "ordine.toml");
        std::vector<std::string> ordine;
        if (const auto* a = t["mod"].as_array())
            for (const auto& x : *a)
                if (const auto* q = x.as_table()) {
                    const std::string id = (*q)["id"].value_or(std::string{});
                    ordine.push_back(id);
                    for (Mod& m : mod_) if (m.id == id) m.accesa = !senza_ && (*q)["accesa"].value_or(false);
                }
        const auto posto = [&](const Mod& m) { return std::find(ordine.begin(), ordine.end(), m.id) - ordine.begin(); };
        std::stable_sort(mod_.begin(), mod_.end(), [&](const Mod& a, const Mod& b) { return posto(a) < posto(b); });
    } catch (const std::exception&) { avviso_ = "L'ELENCO DELLE MOD ERA ILLEGGIBILE: SONO TUTTE SPENTE"; }
}

void GestoreMod::salva_ordine() const {
    std::string s = "# Le mod di OCTANE, nell'ordine in cui si mettono una sull'altra: l'ultima vince. Si scrive da solo\n";
    for (const Mod& m : mod_) s += "\n[[mod]]\nid = " + fra_virgolette(m.id) + "\naccesa = " + (m.accesa ? "true" : "false") + "\n";
    scrivi_al_sicuro(c_.mie / "ordine.toml", s);
}

// ---------------------------------------------------------------- accendere e ordinare

void GestoreMod::accendi(const std::string& id, bool si) {
    for (Mod& m : mod_) if (m.id == id) m.accesa = si, m.errore = si ? leggi(m.dove, m.compresa).errore : m.errore;
    if (si)                                              // quelle di cui ha bisogno si accendono con lei
        if (const Mod* m = trova(id)) for (const std::string& r : std::vector<std::string>(m->richiede)) if (const Mod* q = trova(r); q && !q->accesa) accendi(r, true);
    salva_ordine();
}

void GestoreMod::sposta(const std::string& id, int di) {
    const auto q = std::find_if(mod_.begin(), mod_.end(), [&](const Mod& m) { return m.id == id; });
    if (q == mod_.end()) return;
    const auto a = std::clamp<std::ptrdiff_t>((q - mod_.begin()) + di, 0, static_cast<std::ptrdiff_t>(mod_.size()) - 1);
    if (mod_.begin() + a != q) std::iter_swap(q, mod_.begin() + a), salva_ordine();
}

void GestoreMod::spegni_tutte() {
    for (Mod& m : mod_) m.accesa = false;
    salva_ordine();
}

void GestoreMod::solo(const std::vector<std::string>& ids) {
    for (const auto& id : ids) if (!trova(id)) no("non c'è nessuna mod «" + id + "»");
    for (Mod& m : mod_) m.accesa = std::count(ids.begin(), ids.end(), m.id) > 0;
    std::stable_sort(mod_.begin(), mod_.end(), [&](const Mod& a, const Mod& b) { return std::find(ids.begin(), ids.end(), a.id) < std::find(ids.begin(), ids.end(), b.id); });
}

std::vector<std::pair<std::string, std::string>> GestoreMod::scelte() const {
    std::vector<std::pair<std::string, std::string>> v;
    for (const Mod& m : mod_) {
        if (!m.accesa) continue;
        std::string f;
        std::vector<std::string> file;
        try { file = file_in(m.dove); } catch (const std::exception&) {}   // troppi file: lo dice già leggi(), e la mod resta ferma
        for (const std::string& n : file) {
            std::error_code e;
            f += n + " " + std::to_string(fs::file_size(m.dove / n, e)) + " " + std::to_string(static_cast<long long>(fs::last_write_time(m.dove / n, e).time_since_epoch().count())) + "\n";
        }
        v.emplace_back(m.id, f);
    }
    return v;
}

bool GestoreMod::da_applicare() const {
    std::vector<std::string> ora;
    for (const auto& [id, f] : scelte()) ora.push_back(id + "\n" + f);
    return ora != usate_;
}

void GestoreMod::applica(const std::function<void(const std::string&)>& dice) {
    rileggi();
    usate_.clear();
    for (const auto& [id, f] : scelte()) usate_.push_back(id + "\n" + f);
    applicata_ = true;
    const std::string base = c_.base.string();
    std::map<std::string, std::string> sopra, frasi, portato, voci;   // percorso -> file vero; frase -> frase; percorso -> chi l'ha portato; percorso e voce -> chi l'ha cambiata
    std::error_code e;
    fs::remove_all(c_.mie / "unione", e);
    strati_dati(base, {}), frasi_dati({});
    int numero = 0;
    for (Mod& m : mod_) {
        m.in_uso = false;
        if (!m.accesa) continue;
        segnale(m.id);
        if (dice) dice(m.nome);
        Mod fresca = leggi(m.dove, m.compresa);          // com'è adesso sul disco
        fresca.accesa = true, m = std::move(fresca);
        if (!m.errore.empty()) continue;
        auto s = sopra;
        auto p = portato, vv = voci;
        try {
            for (const std::string& r : m.richiede) if (const Mod* q = trova(r); !q || !q->in_uso) no(!q ? "ha bisogno della mod «" + r + "», che non c'è" : !q->accesa ? "ha bisogno della mod «" + q->nome + "», che è spenta" : "ha bisogno della mod «" + q->nome + "», che deve stare prima nell'ordine e funzionare");
            for (const Mod& q : mod_) if (q.in_uso && (std::count(m.esclude.begin(), m.esclude.end(), q.id) || std::count(q.esclude.begin(), q.esclude.end(), m.id))) no("non può stare insieme a «" + q.nome + "»");
            std::set<std::string> toccati;
            const auto vero = [&](const std::string& rel) { const auto q = s.find(rel); return q == s.end() ? base + "/" + rel : q->second; };
            for (const auto& [nuova, vecchia] : m.eredita) {
                if (!fs::exists(vero("auto/" + vecchia + ".toml"))) no("[eredita]: non c'è nessuna auto «" + vecchia + "»");
                if (fs::exists(vero("auto/" + nuova + ".toml"))) no("[eredita]: l'auto «" + nuova + "» c'è già");
                const auto prendi = [&](const std::string& da, const std::string& a) { if (fs::exists(vero(da))) s[a] = vero(da), p[a] = m.nome, toccati.insert(a); };
                for (const char* c : {"auto/", "officina/", "modelli/", "abitacoli/", "usato/"}) prendi(c + vecchia + ".toml", c + nuova + ".toml");
                const std::string qui = "sprite/auto/" + vecchia + "/", li = "sprite/auto/" + nuova + "/";
                std::set<std::string> disegni;
                for (const std::string& f : file_in(c_.base / qui)) disegni.insert(f);
                for (const auto& [k, x] : s) if (k.rfind(qui, 0) == 0) disegni.insert(k.substr(qui.size()));
                for (const std::string& f : disegni) prendi(qui + f, li + f);
            }
            for (const std::string& r : m.dati) {
                if (const auto q = p.find(r); q != p.end() && q->second != m.nome) m.note.push_back(r + ": copre quello di «" + q->second + "»");
                s[r] = (m.dove / "dati" / r).string(), p[r] = m.nome, toccati.insert(r);
            }
            for (const std::string& r : m.ritocchi) {
                if (!fs::exists(vero(r))) no("ritocchi/" + r + ": non c'è nessun file con questo nome da ritoccare");
                toml::table t = tavola(vero(r), r);
                Fusione f;
                try { f.tavole(t, tavola(m.dove / "ritocchi" / r, "ritocchi/" + r), ""); }
                catch (const std::exception& x) { const std::string w = x.what(); no(w.find(r) == std::string::npos ? "ritocchi/" + r + ": " + w : w); }
                for (const std::string& k : f.toccate) {
                    if (const auto q = vv.find(r + "|" + k); q != vv.end()) m.note.push_back(r + ": " + k + " lo cambia anche «" + q->second + "». Vince questa, che viene dopo");
                    vv[r + "|" + k] = m.nome;
                }
                for (const std::string& k : f.nuove) m.note.push_back(r + ": aggiunge " + k);
                std::ostringstream o;
                o << t << '\n';
                const fs::path qui = c_.mie / "unione" / std::to_string(++numero) / r;
                scrivi_tutto(qui, o.str());
                s[r] = qui.string(), p[r] = m.nome, toccati.insert(r);
            }
            strati_dati(base, s);
            prova(c_.base, toccati, m.note);
            for (const auto& [da, a] : m.frasi) frasi[da] = a;
            sopra = std::move(s), portato = std::move(p), voci = std::move(vv), m.in_uso = true;
        } catch (const std::exception& x) {
            m.errore = pulito(x.what(), c_.base, s);
            strati_dati(base, sopra);
        }
    }
    frasi_dati(std::move(frasi));
    if (std::any_of(mod_.begin(), mod_.end(), [](const Mod& m) { return m.in_uso; })) return segnale("");
    strati_dati("", {});
    if (!senza_) fs::remove(c_.mie / "in_corso", e);
}

// ---------------------------------------------------------------- farne di nuove

std::string GestoreMod::id_libero(const std::string& nome) const {
    std::string id;
    for (const char c : nome) {
        const char m = c >= 'A' && c <= 'Z' ? static_cast<char>(c + 32) : c;
        if ((m >= 'a' && m <= 'z') || (m >= '0' && m <= '9') || m == '_') id += m;
        else if (!id.empty() && id.back() != '-') id += '-';
    }
    while (!id.empty() && id.back() == '-') id.pop_back();
    if (id.size() < 2) id = "mod-" + id;
    id = id.substr(0, 40);
    std::string q = id;
    for (int n = 2; !id_buono(q) || trova(q) || fs::exists(c_.mie / q); ++n) q = id + "-" + std::to_string(n);
    return q;
}

Mod& GestoreMod::mia(const std::string& id) {
    const auto q = std::find_if(mod_.begin(), mod_.end(), [&](const Mod& m) { return m.id == id; });
    if (q == mod_.end()) no("non c'è nessuna mod «" + id + "»");
    if (q->compresa) no("«" + q->nome + "» arriva con il gioco: per cambiarla se ne fa una copia");
    return *q;
}

std::string GestoreMod::crea(const std::string& nome) {
    const std::string id = id_libero(nome);
    scrivi_tutto(c_.mie / id / "cartellino.toml", "# Il cartellino di una mod di OCTANE. La guida è nel gioco: IMPOSTAZIONI, GIOCO, MOD, GUIDA\nnome = " + fra_virgolette(nome) +
                 "\nautore = \"\"\nversione = \"1.0\"\ndescrizione = \"\"\n\n# Le mod che devono essere accese prima di questa, e quelle con cui non può stare: i nomi delle loro cartelle\nrichiede = []\nesclude = []\n\n"
                 "# Per aggiungere un'auto partendo da una che c'è già: prende tutti i suoi file, poi si cambia quello che si vuole in ritocchi/auto/mia_auto.toml\n# [eredita]\n# mia_auto = \"ford_mustang_fastback_1965\"\n");
    for (const char* d : {"dati", "ritocchi"}) fs::create_directories(c_.mie / id / d);
    rileggi(), salva_ordine();
    return id;
}

std::string GestoreMod::copia(const std::string& id) {
    const Mod* m = trova(id);
    if (!m) no("non c'è nessuna mod «" + id + "»");
    const fs::path da = m->dove;
    const std::string nuovo = id_libero(id + "-mia"), nome = m->nome;
    copia_cartella(da, c_.mie / nuovo);
    std::string s = leggi_tutto(da / "cartellino.toml");
    if (const auto p = s.find("nome = "); p != std::string::npos) s.replace(p, s.find('\n', p) - p, "nome = " + fra_virgolette(nome + " (COPIA)"));
    scrivi_tutto(c_.mie / nuovo / "cartellino.toml", s);
    rileggi(), salva_ordine();
    return nuovo;
}

std::string GestoreMod::copia_dato(const std::string& id, const std::string& rel) {
    Mod& m = mia(id);
    if (!percorso_sicuro(rel) || !lo_legge(rel)) no(rel + ": questo file non si copia in una mod");
    const fs::path a = m.dove / "dati" / rel;
    if (fs::exists(a)) no("ce l'ha già: " + rel);
    scrivi_tutto(a, leggi_tutto(dato(c_.base.string() + "/" + rel)));
    rileggi();
    return a.string();
}

void GestoreMod::ritocca(const std::string& id, const std::string& rel, const std::vector<std::string>& voce, const std::string& valore) {
    Mod& m = mia(id);
    if (voce.empty() || !percorso_sicuro(rel) || fs::path(rel).extension() != ".toml") no(rel + ": non si ritocca");
    const fs::path f = m.dove / "ritocchi" / rel;
    toml::table t;
    if (fs::exists(f)) t = tavola(f, "ritocchi/" + rel);
    const toml::table vera = tavola(dato(c_.base.string() + "/" + rel), rel), nuovo = [&] {
        try { return toml::parse("v = " + valore); } catch (const toml::parse_error&) { no("«" + valore + "» non è un valore"); }
    }();
    toml::table* qui = &t;
    const toml::node* la = &vera;                        // si cammina insieme nel file vero, per sapere dove c'è un elenco
    for (std::size_t i = 0; i + 1 < voce.size(); ++i) {
        const toml::node* prossimo = la && la->is_table() ? la->as_table()->get(voce[i]) : nullptr;
        if (!prossimo) no(rel + ": non c'è " + voce[i]);
        if (prossimo->is_array_of_tables()) {
            const std::string chi = voce[++i];
            la = nullptr;
            const char* segno = "id";
            for (const auto& x : *prossimo->as_array()) if (chi_e(*x.as_table()) == chi) la = &x, segno = x.as_table()->contains("id") ? "id" : "nome";
            if (!la || i + 1 >= voce.size()) no(rel + ": non c'è «" + chi + "»");
            if (!qui->contains(voce[i - 1])) qui->insert_or_assign(voce[i - 1], toml::array{});
            toml::array* a = (*qui)[voce[i - 1]].as_array();
            if (!a) no("ritocchi/" + rel + ": " + voce[i - 1] + " non è un elenco");
            toml::table* mio = nullptr;
            for (auto& x : *a) if (x.is_table() && chi_e(*x.as_table()) == chi) mio = x.as_table();
            if (!mio) a->push_back(toml::table{{segno, chi}}), mio = a->back().as_table();
            qui = mio;
        } else {
            if (!prossimo->is_table()) no(rel + ": " + voce[i] + " non è una tabella");
            la = prossimo;
            if (!qui->contains(voce[i])) qui->insert_or_assign(voce[i], toml::table{});
            qui = (*qui)[voce[i]].as_table();
            if (!qui) no("ritocchi/" + rel + ": " + voce[i] + " non è una tabella");
        }
    }
    qui->insert_or_assign(voce.back(), *nuovo.get("v"));
    std::ostringstream o;
    o << "# Le voci cambiate di " << rel << ": tutto il resto resta quello del gioco\n" << t << '\n';
    scrivi_tutto(f, o.str());
    rileggi();
}

void GestoreMod::butta(const std::string& id) {
    const fs::path da = mia(id).dove, a = c_.mie / "cestino" / (id + "_" + adesso());
    fs::create_directories(a.parent_path());
    fs::rename(da, a);
    std::erase_if(mod_, [&](const Mod& m) { return m.id == id; });
    rileggi(), salva_ordine();
}

std::string GestoreMod::esporta(const std::string& id) {
    const Mod* m = trova(id);
    if (!m) no("non c'è nessuna mod «" + id + "»");
    Pacco p;
    for (const std::string& f : file_in(m->dove)) p.voci.push_back({id + "/" + f, leggi_tutto(m->dove / f)});
    std::string v = m->versione;
    std::erase_if(v, [](char c) { return !std::isalnum(static_cast<unsigned char>(c)) && c != '.' && c != '-'; });
    const fs::path a = c_.mie / "pacchetti" / (id + "-" + (v.empty() ? "1" : v) + ".octanemod");
    scrivi_tutto(a, p.zip());
    return a.string();
}

std::string GestoreMod::importa(const fs::path& pacchetto) {
    std::error_code e;
    if (fs::is_directory(pacchetto, e)) no("è una cartella: si copia in " + c_.mie.string());
    if (const auto n = fs::file_size(pacchetto, e); e || n > (256u << 20)) no(e ? "il pacchetto non si apre" : "il pacchetto è troppo grande");
    const Pacco p = Pacco::apri(leggi_tutto(pacchetto), {5000, 64u << 20, 256u << 20});
    std::string radice;                                  // la cartella che contiene il cartellino: dentro il pacchetto, o il pacchetto stesso
    bool c_e = false;
    for (const auto& v : p.voci) {
        if (v.nome == "cartellino.toml") radice = "", c_e = true;
        else if (!c_e && v.nome.size() > 16 && std::count(v.nome.begin(), v.nome.end(), '/') == 1 && v.nome.compare(v.nome.size() - 16, 16, "/cartellino.toml") == 0) radice = v.nome.substr(0, v.nome.size() - 15), c_e = true;
    }
    if (!c_e) no("non è una mod: manca cartellino.toml");
    const std::string voluto = radice.empty() ? pacchetto.stem().string() : radice.substr(0, radice.size() - 1);
    const Mod* gia = id_buono(voluto) ? trova(voluto) : nullptr;
    const std::string id = gia && !gia->compresa ? voluto : id_libero(voluto);
    const fs::path nuova = c_.mie / ".in_arrivo";
    fs::remove_all(nuova, e);
    static const std::set<std::string> AMMESSI{".toml", ".md", ".txt", ".png", ".fgl", ".fgs", ".fnt", ".pal"};
    try {
        for (const auto& v : p.voci) {
            if (v.nome.compare(0, radice.size(), radice) != 0) continue;
            const std::string n = v.nome.substr(radice.size());
            if (n[0] == '.' || n.find("/.") != std::string::npos || n.rfind("__MACOSX", 0) == 0) continue;
            if (!AMMESSI.contains(fs::path(n).extension().string())) no(n + ": una mod è fatta di soli dati, questo tipo di file non ci sta");
            scrivi_tutto(nuova / n, v.dati);
        }
        if (!fs::exists(nuova / "cartellino.toml")) no("non è una mod: manca cartellino.toml");
    } catch (...) { fs::remove_all(nuova, e); throw; }
    if (gia && !gia->compresa) {                         // la versione nuova prende il posto; quella di prima va nel cestino
        const fs::path via = c_.mie / "cestino" / (id + "_" + adesso());
        fs::create_directories(via.parent_path()), fs::rename(gia->dove, via);
    }
    fs::rename(nuova, c_.mie / id);
    rileggi();
    for (Mod& m : mod_) if (m.id == id) m.accesa = false;   // anche se sostituisce una mod accesa: quello che arriva da fuori lo accende chi gioca
    salva_ordine();
    return id;
}

std::vector<fs::path> GestoreMod::pacchetti() const {
    std::vector<fs::path> v;
    std::error_code e;
    for (const auto& f : fs::directory_iterator(c_.mie, e))
        if (f.is_regular_file() && (f.path().extension() == ".octanemod" || f.path().extension() == ".zip")) v.push_back(f.path());
    std::sort(v.begin(), v.end());
    return v;
}

// ---------------------------------------------------------------- i dati del gioco

std::vector<std::string> GestoreMod::elenco() const {
    std::set<std::string> v;
    for (const std::string& f : file_in(c_.base)) if (lo_legge(f) || fs::path(f).extension() == ".md") v.insert(f);
    for (const Mod& m : mod_) if (m.in_uso) {
        for (const auto* q : {&m.dati, &m.ritocchi}) v.insert(q->begin(), q->end());
        for (const auto& [n, da] : m.eredita) for (const char* c : {"auto/", "officina/", "modelli/", "abitacoli/", "usato/"}) if (c_e_dato(c_.base.string() + "/" + c + n + ".toml")) v.insert(c + n + ".toml");
    }
    std::erase_if(v, [](const std::string& f) { return f.rfind("parco/", 0) == 0; });
    return {v.begin(), v.end()};
}

std::string GestoreMod::testo(const std::string& rel) const {
    if (!percorso_sicuro(rel)) no("percorso non ammesso");
    return leggi_tutto(dato(c_.base.string() + "/" + rel));
}

}  // namespace octane
