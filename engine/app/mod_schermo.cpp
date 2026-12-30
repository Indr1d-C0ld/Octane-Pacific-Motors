#include "mod_schermo.hpp"

#include <algorithm>
#include <cmath>
#include <map>
#include <sstream>

#include "grafica/dati.hpp"
#include "scritte.hpp"
#include "file_sicuro.hpp"
#include "toml.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, FASCIA = 36, CIMA = 44, FONDO = 510, SINISTRA = 12, META = 372, RIGA = 21, FITTA = 12;
constexpr int NEL_TESTO = (FONDO - CIMA - 62) / FITTA;

std::string senza_spazi(const std::string& s) {
    const auto a = s.find_first_not_of(" \t\r"), b = s.find_last_not_of(" \t\r");
    return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}
std::string corto(const Carattere& c, std::string s, int largo) {   // i nomi e le righe troppo lunghe finiscono con i puntini
    if (c.misura(s) <= largo) return s;
    while (!s.empty() && c.misura(s + "...") > largo) {
        while (s.size() > 1 && (static_cast<unsigned char>(s.back()) & 0xC0) == 0x80) s.pop_back();
        s.pop_back();
    }
    return s + "...";
}
std::string peso(std::uintmax_t b) { return b < 1024 ? std::to_string(b) + " BYTE" : b < (1u << 20) ? numero(static_cast<double>(b) / 1024) + " KB" : numero(static_cast<double>(b) / (1 << 20), 1) + " MB"; }
}  // namespace

SchermataMod::SchermataMod(GestoreMod& g, const Legenda& l) : g_(g), legenda_(l), palette_(Palette::carica(DATI + "/palette/tramonto.pal")), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()) {
    g_.rileggi();
    for (const Mod& m : g_.tutte()) if (!m.compresa) { lavoro_ = m.id; break; }
    rifai();
}

void SchermataMod::tenta(const std::function<void()>& f) {
    try { f(); }
    catch (const std::exception& e) { avvisa(grande_scritto(e.what()), true); }
}

const std::string& SchermataMod::dove_lavorare() {
    if (const Mod* m = g_.trova(lavoro_); !m || m->compresa) lavoro_ = g_.crea("La mia mod"), g_.accendi(lavoro_, true), rifai();
    return lavoro_;
}

std::string SchermataMod::nome(const std::string& id) const { const Mod* m = g_.trova(id); return m ? m->nome : id; }

void SchermataMod::rifai() {
    guardato_ = -1;
    voci_.clear();
    for (const Mod& m : g_.tutte()) voci_.push_back({m.nome, m.id, {}});
    for (const auto& p : g_.pacchetti())
        voci_.push_back({"IMPORTA " + p.filename().string(), "", [this, p] {
            const std::string id = g_.importa(p);
            std::error_code e;
            std::filesystem::create_directories(g_.cartelle().mie / "pacchetti", e), std::filesystem::rename(p, g_.cartelle().mie / "pacchetti" / p.filename(), e);
            rifai(), scegli(id), avvisa("IMPORTATA: " + nome(id) + ". È SPENTA, SI ACCENDE CON CONFERMA", false);
        }});
    voci_.push_back({"CREA UNA MOD NUOVA", "", [this] { lavoro_ = g_.crea("La mia mod"), rifai(), scegli(lavoro_), avvisa("CREATA. NOME, AUTORE E DESCRIZIONE SI SCRIVONO IN CARTELLINO.TOML", false); }});
    voci_.push_back({"SPEGNI TUTTE LE MOD", "", [this] { g_.spegni_tutte(), avvisa("TUTTE SPENTE: IL GIOCO TORNA COM'ERA QUANDO SI TORNA AL GARAGE", false); }});
    voci_.push_back({"APRI LA CARTELLA DELLE MOD", "", [this] { std::filesystem::create_directories(g_.cartelle().mie), cartella_ = g_.cartelle().mie.string(); }});
    riga_ = std::clamp(riga_, 0, righe() - 1);
}

bool SchermataMod::scegli(const std::string& id) {
    for (int k = 0; k < righe(); ++k) if (voci_[static_cast<std::size_t>(k)].id == id && !id.empty()) return riga_ = k, di_la_ = false, true;
    return false;
}

void SchermataMod::importa(const std::string& file) {
    vai(Pagina::mie);
    tenta([&] { const std::string id = g_.importa(file); rifai(), scegli(id), avvisa("IMPORTATA: " + nome(id) + ". È SPENTA, SI ACCENDE CON CONFERMA", false); });
}

std::vector<SchermataMod::Voce> SchermataMod::azioni(const Mod& m) {
    std::vector<Voce> v;
    const std::string id = m.id;
    v.push_back({m.accesa ? "SPEGNI" : "ACCENDI", "", [this, id, si = !m.accesa] { g_.accendi(id, si), rifai(), avvisa(si ? "ACCESA: ENTRA NEL GIOCO TORNANDO AL GARAGE" : "SPENTA: ESCE DAL GIOCO TORNANDO AL GARAGE", false); }});
    v.push_back({"PRIMA NELL'ORDINE", "", [this, id] { g_.sposta(id, -1), rifai(), scegli(id), di_la_ = true; }});
    v.push_back({"DOPO NELL'ORDINE", "", [this, id] { g_.sposta(id, 1), rifai(), scegli(id), di_la_ = true; }});
    if (!m.compresa) v.push_back({lavoro_ == id ? "COPIE E RITOCCHI VANNO QUI" : "METTI QUI COPIE E RITOCCHI", "", [this, id] { lavoro_ = id, avvisa("QUELLO CHE COPI O CAMBI IN DATI DEL GIOCO FINISCE QUI", false); }});
    v.push_back({"FANNE UNA COPIA DA CAMBIARE", "", [this, id] { lavoro_ = g_.copia(id), rifai(), scegli(lavoro_), avvisa("COPIATA FRA LE TUE", false); }});
    v.push_back({"ESPORTA IN UN PACCHETTO", "", [this, id] { avvisa("PRONTO IN MOD/PACCHETTI: " + std::filesystem::path(g_.esporta(id)).filename().string(), false); }});
    v.push_back({"APRI LA SUA CARTELLA", "", [this, d = m.dove.string()] { cartella_ = d; }});
    if (!m.compresa) v.push_back({sicuro_ ? "SICURO? ANCORA UNA VOLTA" : "BUTTA NEL CESTINO", "", [this, id] {
        if (!sicuro_) { sicuro_ = true; return; }
        g_.butta(id), sicuro_ = di_la_ = false, rifai(), avvisa("È NELLA CARTELLA MOD/CESTINO, SE CI RIPENSI", false);
    }});
    return v;
}

// ---------------------------------------------------------------- i dati del gioco

void SchermataMod::vai(Pagina p) {
    pagina_ = p, di_la_ = sicuro_ = false;
    if (p == Pagina::mie) rifai();
    if (p == Pagina::dati && file_.empty()) file_ = g_.elenco(), rifai_dati();
    if (p == Pagina::guida && guida_.empty()) tenta([&] {
        std::istringstream s(g_.testo("guida_mod.md"));
        const int largo = W - 2 * 40;
        bool codice = false;
        for (std::string r; std::getline(s, r);) {
            if (r.rfind("```", 0) == 0) { codice = !codice; continue; }
            if (codice) { guida_.emplace_back(3, r); continue; }
            if (r.rfind("# ", 0) == 0) guida_.emplace_back(1, r.substr(2));
            else if (r.rfind("## ", 0) == 0) guida_.emplace_back(0, ""), guida_.emplace_back(1, r.substr(3));
            else if (r.rfind("### ", 0) == 0) guida_.emplace_back(2, r.substr(4));
            else {
                for (const char* via : {"**", "`"}) for (std::size_t q; (q = r.find(via)) != std::string::npos;) r.erase(q, std::string(via).size());
                const std::string rientro = r.rfind("- ", 0) == 0 ? "  " : "";
                bool prima = true;
                for (const auto& x : a_capo(piccolo_, r, largo)) guida_.emplace_back(0, (prima ? "" : rientro) + x), prima = false;
            }
        }
    });
}

void SchermataMod::rifai_dati() {                        // le cartelle, e dentro quella aperta i suoi file
    mostrati_.clear();
    std::string ultima;
    for (const std::string& f : file_) {
        const auto b = f.rfind('/');
        const std::string c = b == std::string::npos ? "" : f.substr(0, b);
        if (c.empty()) { mostrati_.push_back(f); continue; }
        if (c != ultima) mostrati_.push_back(c + "/"), ultima = c;
        if (c == aperta_) mostrati_.push_back(f);
    }
    std::stable_partition(mostrati_.begin(), mostrati_.end(), [](const std::string& s) { return s.find('/') == std::string::npos; });
    quale_ = std::clamp(quale_, 0, std::max(0, static_cast<int>(mostrati_.size()) - 1));
    leggi_file();
}

bool SchermataMod::apri(const std::string& rel, int riga) {
    vai(Pagina::dati);
    const auto b = rel.rfind('/');
    if (b != std::string::npos) aperta_ = rel.substr(0, b);
    rifai_dati();
    const auto q = std::find(mostrati_.begin(), mostrati_.end(), rel);
    if (q == mostrati_.end()) return false;
    quale_ = static_cast<int>(q - mostrati_.begin()), leggi_file(), di_la_ = true;
    cursore_ = std::clamp(riga, 0, std::max(0, static_cast<int>(testo_.size()) - 1));
    return true;
}

void SchermataMod::leggi_file() {
    if (mostrati_.empty()) return;
    const std::string f = mostrati_[static_cast<std::size_t>(quale_)];
    if (f != letto_) cursore_ = 0;
    letto_ = f, testo_.clear(), disegno_.reset();
    if (f.back() == '/') return;
    const std::string tipo = std::filesystem::path(f).extension().string();
    try {
        if (tipo == ".png") { disegno_ = Immagine::png(dato(DATI + "/" + f)); return; }
        if (tipo == ".fnt" || tipo == ".fgs" || tipo == ".pal") { testo_.push_back({"È un file binario di " + peso(g_.testo(f).size()) + ": si copia, ma qui non si legge.", 4, {}, "", false}); return; }
        std::istringstream s(g_.testo(f));
        // Il cammino di ogni voce: [a.b] e [[elenco]] con il suo id o il suo nome, che può stare anche qualche riga sotto
        std::vector<std::string> cammino;
        std::size_t segnaposto = 0, da = 0;
        bool elenco = false, noto = true;
        std::string segno;
        const auto chiudi = [&] {                        // finita una voce d'elenco: adesso si sa come si chiama
            for (std::size_t k = da; elenco && k < testo_.size(); ++k) if (!testo_[k].voce.empty()) { if (segno.empty()) testo_[k].voce.clear(), testo_[k].genere = 0; else testo_[k].voce[segnaposto] = segno; }
            da = testo_.size(), segno.clear();
        };
        std::map<std::string, int> quanti;
        for (std::string r; std::getline(s, r);) {
            Riga q{r, 0, {}, "", false};
            const std::string p = senza_spazi(r);
            if (tipo != ".toml") { testo_.push_back(q); continue; }
            if (p.empty() || p[0] == '#') q.genere = 4;
            else if (p[0] == '[') {
                chiudi(), q.genere = 1, elenco = p.rfind("[[", 0) == 0, cammino.clear();
                const auto fine = p.find(']');
                const std::string nome = fine == std::string::npos ? "" : p.substr(elenco ? 2 : 1, fine - (elenco ? 2 : 1));
                noto = !nome.empty() && nome.find('"') == std::string::npos && (!elenco || nome.find('.') == std::string::npos);   // gli elenchi dentro agli elenchi si copiano e si cambiano a mano
                if (!elenco) for (const auto& [chi, n] : quanti) if (nome.rfind(chi + ".", 0) == 0) noto = false;
                std::istringstream pezzi(nome);
                for (std::string x; std::getline(pezzi, x, '.');) cammino.push_back(senza_spazi(x));
                if (elenco) ++quanti[nome], segnaposto = cammino.size(), cammino.emplace_back();
            } else if (const auto u = p.find('='); u != std::string::npos && noto) {
                const std::string chiave = senza_spazi(p.substr(0, u));
                try {
                    const toml::table t = toml::parse(p);
                    const toml::node* n = t.get(chiave);
                    if (elenco && n && (chiave == "id" || (chiave == "nome" && segno.empty())) && n->is_string()) segno = n->value_or(std::string{});
                    if (n && (n->is_number() || n->is_boolean())) {
                        q.genere = n->is_number() ? 2 : 3, q.voce = cammino, q.voce.push_back(chiave);
                        const std::string v = p.substr(u + 1);
                        q.valore = senza_spazi(v.substr(0, v.find('#')));
                    }
                } catch (const toml::parse_error&) {}        // un valore su più righe: si guarda e basta
            }
            testo_.push_back(q);
        }
        chiudi();
        // Quello che la mod di lavoro ha già cambiato si vede subito, anche prima di tornare al garage
        if (const Mod* m = g_.trova(lavoro_); m && tipo == ".toml" && std::filesystem::exists(m->dove / "ritocchi" / f)) {
            const toml::table t = toml::parse(leggi_ragionevole(m->dove / "ritocchi" / f));
            for (Riga& q : testo_) {
                if (q.voce.empty()) continue;
                const toml::node* n = &t;
                for (std::size_t k = 0; n && k < q.voce.size(); ++k) {
                    if (const auto* a = n->as_array()) {
                        n = nullptr;
                        for (const auto& x : *a) if (const auto* y = x.as_table(); y && ((*y)["id"].value_or(std::string{}) == q.voce[k] || (!y->contains("id") && (*y)["nome"].value_or(std::string{}) == q.voce[k]))) n = &x;
                    } else n = n->is_table() ? n->as_table()->get(q.voce[k]) : nullptr;
                }
                if (!n || !(n->is_number() || n->is_boolean())) continue;
                std::ostringstream o;
                if (n->is_boolean()) o << (n->value_or(false) ? "true" : "false");
                else o << toml::node_view<const toml::node>(*n);
                q.testo.replace(q.testo.find(q.valore, q.testo.find('=')), q.valore.size(), o.str()), q.valore = o.str(), q.cambiata = true;
            }
        }
    } catch (const std::exception& e) { testo_.push_back({e.what(), 4, {}, "", false}); }
    cursore_ = std::clamp(cursore_, 0, std::max(0, static_cast<int>(testo_.size()) - 1));
}

void SchermataMod::ritocca(int di) {                     // un numero dal gioco: a passi della sua ultima cifra, o del due per cento se è grande
    if (cursore_ >= static_cast<int>(testo_.size())) return;
    const Riga q = testo_[static_cast<std::size_t>(cursore_)];
    if (q.genere != 2 && q.genere != 3) return;
    std::string nuovo;
    if (q.genere == 3) nuovo = q.valore == "true" ? "false" : "true";
    else {
        const auto punto = q.valore.find('.');
        if (q.valore.find_first_not_of("+-0123456789._") != std::string::npos) return avvisa("QUESTO NUMERO SI CAMBIA A MANO, NEL FILE COPIATO", true);
        const int decimali = punto == std::string::npos ? 0 : static_cast<int>(q.valore.size() - punto - 1);
        const double v = std::stod(q.valore), ultima = std::pow(10.0, -decimali), passo = std::max(ultima, std::round(std::abs(v) * 0.02 / ultima) * ultima);
        std::ostringstream o;
        o.imbue(std::locale::classic()), o << std::fixed, o.precision(decimali), o << v + di * passo;
        nuovo = o.str();
    }
    tenta([&] {
        const std::string& id = dove_lavorare();
        g_.ritocca(id, letto_, q.voce, nuovo), leggi_file();
        avvisa("SCRITTO IN " + nome(id) + ". ENTRA NEL GIOCO TORNANDO AL GARAGE", false);
    });
}

// ---------------------------------------------------------------- i tasti

void SchermataMod::sposta(int di) {
    sicuro_ = false;
    const auto giro = [&](int& k, int n) { if (n > 0) k = ((k + di) % n + n) % n; };
    if (pagina_ == Pagina::mie) {
        if (!di_la_) return giro(riga_, righe());
        if (const Mod* m = g_.trova(voci_[static_cast<std::size_t>(riga_)].id)) giro(azione_, static_cast<int>(azioni(*m).size()));
    } else if (pagina_ == Pagina::dati) {
        if (di_la_) cursore_ = std::clamp(cursore_ + di, 0, std::max(0, static_cast<int>(testo_.size()) - 1));
        else giro(quale_, static_cast<int>(mostrati_.size())), leggi_file();
    } else guida_da_ = std::clamp(guida_da_ + di, 0, std::max(0, static_cast<int>(guida_.size()) - 34));
}

void SchermataMod::lato(int di) {
    sicuro_ = false;
    if (pagina_ == Pagina::mie) di_la_ = di > 0 && !voci_[static_cast<std::size_t>(riga_)].id.empty(), azione_ = 0;
    else if (pagina_ == Pagina::guida) sposta(20 * di);
    else if (di_la_) ritocca(di);
    else if (di > 0) conferma();
}

void SchermataMod::conferma() {
    if (pagina_ == Pagina::mie) {
        const Voce v = voci_[static_cast<std::size_t>(riga_)];
        if (v.id.empty()) return tenta(v.fa);
        if (const Mod* m = g_.trova(v.id)) { const auto a = azioni(*m); return tenta(a[static_cast<std::size_t>(di_la_ ? std::min(azione_, static_cast<int>(a.size()) - 1) : 0)].fa); }
    } else if (pagina_ == Pagina::dati && !mostrati_.empty()) {
        const std::string f = mostrati_[static_cast<std::size_t>(quale_)];
        if (f.back() == '/') { const std::string c = f.substr(0, f.size() - 1); aperta_ = aperta_ == c ? "" : c, rifai_dati(); quale_ = static_cast<int>(std::find(mostrati_.begin(), mostrati_.end(), f) - mostrati_.begin()), leggi_file(); return; }
        if (!di_la_) { di_la_ = true; return; }
        tenta([&] {
            const std::string id = dove_lavorare();
            g_.copia_dato(id, f);
            avvisa("COPIATO INTERO IN " + nome(id) + ": DATI/" + f, false);
        });
    }
}

void SchermataMod::indietro() {
    if (di_la_) di_la_ = sicuro_ = false;
    else finita_ = true;
}

void SchermataMod::premi(const Lettore& l) {
    constexpr int n = static_cast<int>(Pagina::N);
    if (l.scatta(Azione::indietro)) return indietro();
    if (const int di = static_cast<int>(l.scatta(Azione::gira_destra)) - static_cast<int>(l.scatta(Azione::gira_sinistra))) return vai(static_cast<Pagina>((static_cast<int>(pagina_) + di + n) % n));
    if (const int di = static_cast<int>(l.scatta(Azione::giu)) - static_cast<int>(l.scatta(Azione::su))) sposta(di);
    if (const int di = static_cast<int>(l.scatta(Azione::destra)) - static_cast<int>(l.scatta(Azione::sinistra))) lato(di);
    if (l.scatta(Azione::conferma)) conferma();
}

void SchermataMod::clicca(int x, int y) {
    for (std::size_t k = zone_.size(); k-- > 0;)
        if (const auto& r = zone_[k].first; x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) { const auto f = zone_[k].second; return f(); }
}
void SchermataMod::rotella(int di) { if (pagina_ == Pagina::dati && di_la_) sposta(-3 * di); else sposta(pagina_ == Pagina::guida ? -3 * di : di > 0 ? -1 : 1); }

// ---------------------------------------------------------------- il disegno

void SchermataMod::disegna(Tela& t) {
    static constexpr const char* NOMI[] = {"LE MIE MOD", "DATI DEL GIOCO", "GUIDA"};
    zone_.clear(), t.togli_ritaglio();
    for (int y = 0; y < ALTEZZA_TELA; ++y) for (int x = 0; x < W; ++x) t.pixel(x, y, (x + y) % 4 == 0 && y % 2 == 0 ? tinta::INCHIOSTRO : tinta::NERO);
    t.rettangolo_pieno(0, 0, W, FASCIA, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, FASCIA - 1, tinta::ARANCIO);
    int x = doppio_.disegna(t, 18, 11, "MOD", tinta::ARANCIO) + 20;
    for (int p = 0; p < static_cast<int>(Pagina::N); ++p) {
        const bool qui = p == static_cast<int>(pagina_);
        const int w = doppio_.misura(NOMI[p]) + 22;
        t.rettangolo_pieno(x, 6, w, 24, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(x, 6, w, 24, qui ? tinta::TURCHESE : tinta::FUMO);
        doppio_.disegna(t, x + w / 2, 11, NOMI[p], qui ? tinta::AVORIO : tinta::GRIGIO, Allinea::centro);
        zona({x, 6, w, 24}, [this, p] { vai(static_cast<Pagina>(p)); });
        x += w + 6;
    }
    if (guardato_ < 0 || tempo_ > guardato_ + 1) attesa_ = g_.da_applicare(), guardato_ = tempo_;   // guarda i file uno per uno: una volta al secondo basta
    if (attesa_) piccolo_.disegna(t, W - 14, 15, "SI APPLICA AL GARAGE", tinta::VERDE, Allinea::destra);
    pagina_ == Pagina::mie ? disegna_mie(t) : pagina_ == Pagina::dati ? disegna_dati(t) : disegna_guida(t);
    t.rettangolo_pieno(0, 517, W, 23, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, 517, tinta::FUMO);
    if (tempo_ < fino_) doppio_.misura(avviso_) < W - 20 ? doppio_.disegna(t, W / 2, 522, avviso_, male_ ? tinta::ARANCIO : tinta::VERDE, Allinea::centro)
                                                          : piccolo_.disegna(t, W / 2, 526, corto(piccolo_, avviso_, W - 20), male_ ? tinta::ARANCIO : tinta::VERDE, Allinea::centro);
    else legenda_.riga(t, W / 2, 526, pagina_ == Pagina::mie ? (di_la_ ? "{su}{giu} SCEGLI   {conferma} FALLO   {indietro} TORNA ALL'ELENCO" : "{su}{giu} MOD   {conferma} ACCENDE E SPEGNE   {destra} ALTRO   {gira_sinistra}{gira_destra} PAGINA   {indietro} CHIUDI")
                                    : pagina_ == Pagina::dati ? (di_la_ ? "{su}{giu} RIGA   {sinistra}{destra} CAMBIA IL NUMERO   {conferma} COPIA IL FILE INTERO   {indietro} TORNA AI FILE" : "{su}{giu} FILE   {conferma} APRE   {gira_sinistra}{gira_destra} PAGINA   {indietro} CHIUDI")
                                                              : "{su}{giu} RIGA   {sinistra}{destra} PAGINA INTERA   {gira_sinistra}{gira_destra} ALTRA SCHEDA   {indietro} CHIUDI", tinta::GRIGIO);
}

void SchermataMod::disegna_mie(Tela& t) {
    const int VISTE = (FONDO - CIMA) / RIGA, da = std::clamp(riga_ - VISTE / 2, 0, std::max(0, righe() - VISTE));
    int y = CIMA;
    for (int k = da; k < std::min(righe(), da + VISTE); ++k) {
        const Voce& v = voci_[static_cast<std::size_t>(k)];
        const bool qui = k == riga_;
        const Mod* m = v.id.empty() ? nullptr : g_.trova(v.id);
        if (qui) t.rettangolo_pieno(SINISTRA, y, META - 24, RIGA - 1, tinta::BOTTIGLIA), t.cornice(SINISTRA, y, META - 24, RIGA - 1, di_la_ ? tinta::FUMO : tinta::TURCHESE);
        if (m) {
            const std::uint8_t c = !m->accesa ? tinta::FUMO : !m->errore.empty() ? tinta::ARANCIO : m->in_uso ? tinta::VERDE : tinta::GIALLO;
            t.cornice(SINISTRA + 8, y + 5, 11, 11, c);
            if (m->accesa) t.rettangolo_pieno(SINISTRA + 10, y + 7, 7, 7, c);
            const std::string stato = !m->accesa ? "" : !m->errore.empty() ? "FERMA" : m->in_uso ? "IN USO" : "PRONTA";
            piccolo_.disegna(t, SINISTRA + META - 34, y + 7, stato, c, Allinea::destra);
            doppio_.disegna(t, SINISTRA + 28, y + 3, corto(doppio_, grande_scritto(m->nome), META - 24 - 28 - 60), qui ? tinta::AVORIO : m->accesa ? tinta::SABBIA : tinta::GRIGIO);
        } else piccolo_.disegna(t, SINISTRA + 12, y + 7, corto(piccolo_, v.scritta, META - 50), qui ? tinta::AVORIO : tinta::TURCHESE);
        zona({SINISTRA, y, META - 24, RIGA}, [this, k] { const bool gia = riga_ == k; riga_ = k, di_la_ = sicuro_ = false; if (gia || voci_[static_cast<std::size_t>(k)].id.empty()) conferma(); });
        y += RIGA;
    }
    const Rettangolo q{META + 4, CIMA, W - META - 16, FONDO - CIMA};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO);
    const Mod* m = g_.trova(voci_[static_cast<std::size_t>(riga_)].id);
    y = q.y + 14;
    const int azioni_da = q.y + q.h - 8 * 19 - 10, larga = q.w - 32;
    bool pieno = false;
    const auto scrivi = [&](const std::string& s, std::uint8_t c) {
        for (const auto& r : a_capo(piccolo_, s, larga)) {
            if (y > (m ? azioni_da - 34 : q.y + q.h - 20)) { if (!pieno) piccolo_.disegna(t, q.x + 16, y, "...", tinta::GRIGIO); pieno = true; return; }
            piccolo_.disegna(t, q.x + 16, y, r, c), y += 12;
        }
    };
    if (!m) {
        doppio_.disegna(t, q.x + 16, y, "CHE COSA SONO", tinta::AVORIO), y += 26;
        scrivi("Una mod è una cartella di file di testo e di disegni che cambia il gioco senza toccarne i file: auto, pezzi, usato, piloti, obiettivi, strade, prezzi, colori, caratteri, parole. Si accende, si spegne, e il gioco torna com'era.", tinta::SABBIA), y += 8;
        scrivi("Si mettono una sull'altra nell'ordine dell'elenco: dove due cambiano la stessa cosa vince quella più in basso, e qui a destra c'è scritto.", tinta::SABBIA), y += 8;
        scrivi("Per averne una di altri: metti il pacchetto .octanemod nella cartella delle mod, o lascialo cadere sulla finestra del gioco. Dentro ci sono solo dati, mai programmi.", tinta::SABBIA), y += 8;
        scrivi("Con le mod accese i tempi fatti con auto e strade cambiate si segnano a parte. Un'auto di una mod spenta resta in deposito, e torna quando torna la mod.", tinta::SABBIA), y += 8;
        scrivi("Le tue stanno in " + g_.cartelle().mie.string(), tinta::GRIGIO);
        return;
    }
    doppio_.disegna(t, q.x + 16, y, corto(doppio_, grande_scritto(m->nome), larga), tinta::AVORIO), y += 22;
    piccolo_.disegna(t, q.x + 16, y, corto(piccolo_, (m->autore.empty() ? "SENZA AUTORE" : "DI " + grande_scritto(m->autore)) + "   VERSIONE " + m->versione + "   " + peso(m->byte) + (m->compresa ? "   ARRIVA CON IL GIOCO" : ""), larga), tinta::TURCHESE), y += 18;
    if (!m->errore.empty()) scrivi("FERMA: " + m->errore, tinta::ARANCIO), y += 6;
    if (!m->descrizione.empty()) scrivi(m->descrizione, tinta::SABBIA), y += 6;
    std::string cosa;
    const auto conta = [&](std::size_t n, const char* uno, const char* tanti) { if (n) cosa += (cosa.empty() ? "" : ", ") + std::to_string(n) + " " + (n == 1 ? uno : tanti); };
    conta(m->eredita.size(), "auto derivata", "auto derivate"), conta(m->dati.size(), "file intero", "file interi"), conta(m->ritocchi.size(), "ritocco", "ritocchi"), conta(m->frasi.size(), "frase", "frasi");
    scrivi(cosa.empty() ? "Dentro non c'è ancora niente." : "Dentro: " + cosa + ".", tinta::GRIGIO);
    for (const auto& [k, v] : {std::pair{"Ha bisogno di: ", &m->richiede}, {"Non può stare con: ", &m->esclude}})
        if (!v->empty()) { std::string s = k; for (std::size_t i = 0; i < v->size(); ++i) s += (i ? ", " : "") + (*v)[i]; scrivi(s, tinta::GRIGIO); }
    for (const std::string& n : m->note) scrivi("- " + n, n.find("Vince") != std::string::npos || n.find("copre") != std::string::npos ? tinta::GIALLO : tinta::GRIGIO);
    const auto a = azioni(*m);
    t.linea_orizzontale(q.x + 8, q.x + q.w - 9, azioni_da - 8, tinta::FUMO);
    for (int k = 0; k < static_cast<int>(a.size()); ++k) {
        const int r = azioni_da + k * 19;
        const bool qui = di_la_ && azione_ == k;
        if (qui) t.rettangolo_pieno(q.x + 8, r, q.w - 16, 18, tinta::BOTTIGLIA), t.cornice(q.x + 8, r, q.w - 16, 18, tinta::TURCHESE);
        piccolo_.disegna(t, q.x + 18, r + 6, a[static_cast<std::size_t>(k)].scritta, qui ? tinta::AVORIO : tinta::TURCHESE);
        zona({q.x + 8, r, q.w - 16, 19}, [this, k] { if (azione_ != k) sicuro_ = false; di_la_ = true, azione_ = k, conferma(); });
    }
}

void SchermataMod::disegna_dati(Tela& t) {
    const int VISTI = (FONDO - CIMA) / FITTA, largo = 262, n = static_cast<int>(mostrati_.size()), da = std::clamp(quale_ - VISTI / 2, 0, std::max(0, n - VISTI));
    int y = CIMA;
    for (int k = da; k < std::min(n, da + VISTI); ++k) {
        const std::string& f = mostrati_[static_cast<std::size_t>(k)];
        const bool cartella = f.back() == '/', qui = k == quale_;
        const std::string nome = cartella ? (f == aperta_ + "/" ? "- " : "+ ") + f : (f.find('/') == std::string::npos ? "" : "   ") + f.substr(f.rfind('/') + 1);
        if (qui) t.rettangolo_pieno(SINISTRA, y - 2, largo, FITTA, tinta::BOTTIGLIA);
        const bool cambiato = !cartella && coperto(f);
        piccolo_.disegna(t, SINISTRA + 6, y, corto(piccolo_, nome, largo - 12), qui ? tinta::AVORIO : cambiato ? tinta::VERDE : cartella ? tinta::TURCHESE : tinta::SABBIA);
        zona({SINISTRA, y - 2, largo, FITTA}, [this, k] { quale_ = k, di_la_ = false, leggi_file(), conferma(); });
        y += FITTA;
    }
    const Rettangolo q{SINISTRA + largo + 10, CIMA - 2, W - largo - 34, FONDO - CIMA + 4};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, di_la_ ? tinta::TURCHESE : tinta::FUMO);
    const Mod* m = g_.trova(lavoro_);
    piccolo_.disegna(t, q.x + 12, q.y + 10, letto_, tinta::AVORIO);
    piccolo_.disegna(t, q.x + q.w - 12, q.y + 10, m ? "COPIE E RITOCCHI IN: " + corto(piccolo_, grande_scritto(m->nome), 150) : "LA PRIMA COPIA CREA UNA MOD TUA", tinta::GRIGIO, Allinea::destra);
    t.linea_orizzontale(q.x + 8, q.x + q.w - 9, q.y + 24, tinta::FUMO);
    if (disegno_) {                                      // rimpicciolito quanto serve, mai sfumato
        const int passo = std::max(1, std::max((disegno_->w + q.w - 25) / (q.w - 24), (disegno_->h + q.h - 71) / (q.h - 70)));
        for (int j = 0; j * passo < disegno_->h; ++j) for (int i = 0; i * passo < disegno_->w; ++i) t.pixel(q.x + 12 + i, q.y + 32 + j, disegno_->at(i * passo, j * passo));
        piccolo_.disegna(t, q.x + 12, q.y + q.h - 18, std::to_string(disegno_->w) + " X " + std::to_string(disegno_->h) + " PIXEL" + (passo > 1 ? ", QUI A UNO OGNI " + std::to_string(passo) : ""), tinta::GRIGIO);
        return;
    }
    if (testo_.empty()) return piccolo_.disegna(t, q.x + 12, q.y + 36, "UNA CARTELLA: CONFERMA LA APRE E LA CHIUDE", tinta::GRIGIO), void();
    const int righe = static_cast<int>(testo_.size()), prima = std::clamp(cursore_ - NEL_TESTO / 2, 0, std::max(0, righe - NEL_TESTO));
    y = q.y + 32;
    t.imposta_ritaglio({q.x + 2, q.y + 26, q.w - 4, q.h - 28});
    for (int k = prima; k < std::min(righe, prima + NEL_TESTO); ++k) {
        const Riga& r = testo_[static_cast<std::size_t>(k)];
        const bool qui = di_la_ && k == cursore_;
        if (qui) t.rettangolo_pieno(q.x + 4, y - 2, q.w - 8, FITTA, tinta::BOTTIGLIA);
        const std::uint8_t c = r.cambiata ? tinta::VERDE : r.genere == 1 ? tinta::TURCHESE : r.genere == 4 ? tinta::GRIGIO : r.genere ? tinta::AVORIO : tinta::SABBIA;
        piccolo_.disegna(t, q.x + 12, y, corto(piccolo_, r.testo, q.w - (qui && r.genere >= 2 && r.genere < 4 ? 70 : 24)), c);
        zona({q.x + 4, y - 2, q.w - 8, FITTA}, [this, k] { di_la_ = true, cursore_ = k; });
        if (qui && (r.genere == 2 || r.genere == 3)) {
            piccolo_.disegna(t, q.x + q.w - 46, y, "<", tinta::TURCHESE), piccolo_.disegna(t, q.x + q.w - 22, y, ">", tinta::TURCHESE);
            zona({q.x + q.w - 56, y - 2, 24, FITTA}, [this] { ritocca(-1); }), zona({q.x + q.w - 32, y - 2, 24, FITTA}, [this] { ritocca(1); });
        }
        y += FITTA;
    }
    t.togli_ritaglio();
    piccolo_.disegna(t, q.x + 12, q.y + q.h - 16, "RIGA " + std::to_string(cursore_ + 1) + " DI " + std::to_string(righe), tinta::GRIGIO);
}

void SchermataMod::disegna_guida(Tela& t) {
    int y = CIMA;
    for (std::size_t k = static_cast<std::size_t>(guida_da_); k < guida_.size() && y < FONDO - 14; ++k) {
        const auto& [genere, s] = guida_[k];
        if (genere == 1) doppio_.disegna(t, 40, y, grande_scritto(s), tinta::AVORIO), y += 24;
        else if (genere == 3) t.rettangolo_pieno(36, y - 2, W - 72, 13, tinta::INCHIOSTRO), piccolo_.disegna(t, 52, y, s, s.find('#') == 0 ? tinta::GRIGIO : tinta::VERDE), y += 13;
        else piccolo_.disegna(t, 40, y, s, genere == 2 ? tinta::TURCHESE : tinta::SABBIA), y += 13;
    }
    if (guida_.empty()) piccolo_.disegna(t, 40, CIMA, "MANCA LA GUIDA: DATA/GUIDA_MOD.MD", tinta::ARANCIO);
    const int n = std::max(1, static_cast<int>(guida_.size())), alto = FONDO - CIMA, su = CIMA + alto * guida_da_ / n;
    t.rettangolo_pieno(W - 16, CIMA, 4, alto, tinta::INCHIOSTRO), t.rettangolo_pieno(W - 16, su, 4, std::min(FONDO - su, std::max(12, alto * 34 / n)), tinta::TURCHESE);
}

}  // namespace octane
