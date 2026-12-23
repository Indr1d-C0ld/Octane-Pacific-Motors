#include "partita.hpp"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <numeric>
#include <sstream>
#include <stdexcept>

#include "toml.hpp"

namespace octane {

namespace {

const std::string DATI = OCTANE_DATI;
constexpr const char* IN_RIMESSA[] = {"ford_mustang_fastback_1965", "ford_v8_tudor_1932", "dodge_charger_daytona_1969"};   // finché non c'è il mercato dell'usato

// Un numero del salvataggio: nei limiti, e zero se non è un numero. Veicolo::liquidi non controlla niente, e i prezzi si calcolano da qui
double sano(double v, double minimo, double massimo) { return std::isfinite(v) ? std::clamp(v, minimo, massimo) : 0.0; }

}  // namespace

Esemplare Esemplare::nuovo(const std::string& id) {
    auto t = std::make_shared<Tipo>();
    t->id = id, t->scheda = Scheda::carica(DATI + "/auto/" + id + ".toml"), t->catalogo = Catalogo::carica(DATI + "/officina/" + id + ".toml"), t->modello = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml");
    Esemplare e;
    e.colore = t->modello.colore, e.montati = t->catalogo.di_serie(), e.benzina = std::round(t->scheda.liquidi.serbatoio * 0.5);
    for (const Pezzo& p : t->catalogo.pezzi) {
        e.scorte.emplace_back(p.scelte.size(), false);
        e.scorte.back()[0] = true;
    }
    e.tipo = std::move(t);
    return e;
}

std::string Esemplare::chiave(const Montaggio& m) const {
    std::string k = tipo->id;
    for (const int i : m) k += ' ' + std::to_string(i);
    return k;
}

Allestimento Esemplare::allestimento() const {
    Allestimento a;
    a.id = tipo->id, a.scheda = scheda(montati), a.colore = colore, a.ribasso = ribasso(tipo->catalogo, montati);
    a.benzina = benzina, a.ammaccatura = ammaccatura, a.storta = storta, a.danni_restano = true;
    a.voce = voce(tipo->catalogo, montati, a.scheda);
    return a;
}

int Esemplare::modifiche() const { return static_cast<int>(std::count_if(montati.begin(), montati.end(), [](int i) { return i != 0; })); }

bool Esemplare::danneggiata() const {
    return std::any_of(ammaccatura.begin(), ammaccatura.end(), [](double a) { return a > 0.005; }) || std::abs(storta[0]) > 0.001 || std::abs(storta[1]) > 0.001;
}

Partita Partita::nuova() {
    Partita p;
    for (const char* id : IN_RIMESSA) p.rimessa.push_back(Esemplare::nuovo(id));
    return p;
}

std::string Partita::percorso_normale() {
    const char *x = std::getenv("XDG_DATA_HOME"), *h = std::getenv("HOME");
    const std::filesystem::path base = x && *x ? std::filesystem::path(x) : std::filesystem::path(h && *h ? h : ".") / ".local/share";
    return (base / "octane" / "partita.toml").string();
}

Partita Partita::carica(const std::string& percorso) {
    Partita p = nuova();
    p.percorso_ = percorso;
    if (!std::filesystem::exists(percorso)) return p;
    try {
        const toml::table t = toml::parse_file(percorso);
        if (t["versione"].value_or(0) != 1) throw std::runtime_error("versione sconosciuta");
        p.giorno = std::max(1, t["giorno"].value_or(1)), p.cassa = std::max(0, t["cassa"].value_or(0));
        p.vinte = std::max(0, t["vinte"].value_or(0)), p.perse = std::max(0, t["perse"].value_or(0));
        if (const auto* b = t["battuti"].as_array())
            for (const auto& n : *b) if (const auto s = n.value<std::string>(); s && !p.battuto(*s)) p.battuti.push_back(*s);
        const toml::array* a = t["auto"].as_array();
        if (!a) throw std::runtime_error("mancano le auto");
        for (const auto& n : *a) {
            const toml::table& q = *n.as_table();
            const std::string id = q["id"].value_or(std::string{});
            const auto e = std::find_if(p.rimessa.begin(), p.rimessa.end(), [&](const Esemplare& x) { return x.tipo->id == id; });
            if (e == p.rimessa.end()) throw std::runtime_error("auto sconosciuta «" + id + "»");
            const auto& colori = e->tipo->modello.colori;
            if (const std::string c = q["colore"].value_or(std::string{}); std::any_of(colori.begin(), colori.end(), [&](const auto& x) { return x.first == c; })) e->colore = c;
            e->benzina = sano(q["benzina_l"].value_or(0.0), 0, e->tipo->scheda.liquidi.serbatoio), e->km = sano(q["km"].value_or(0.0), 0, 1e7);
            e->record = sano(q["record_s"].value_or(0.0), 0, 60), e->record_kmh = sano(q["record_kmh"].value_or(0.0), 0, 500);
            for (std::size_t i = 0; i < SPIGOLI; ++i) e->ammaccatura[i] = sano(q["ammaccatura_m"][i].value_or(0.0), 0, 0.80);   // gli stessi limiti di Veicolo::danni
            for (std::size_t i = 0; i < 2; ++i) e->storta[i] = sano(q["ruote_storte_rad"][i].value_or(0.0), -3 * PI / 180, 3 * PI / 180);
            for (std::size_t i = 0; i < e->montati.size(); ++i) {   // per nome: se il catalogo cambia, resta quello che esiste ancora
                const Pezzo& z = e->tipo->catalogo.pezzi[i];
                if (const auto* s = q["scorte"][z.id].as_array())
                    for (const auto& v : *s)
                        if (const int k = z.trova(v.value_or(std::string{})); k >= 0) e->scorte[i][static_cast<std::size_t>(k)] = true;
                if (const int k = z.trova(q["montati"][z.id].value_or(std::string{})); k >= 0) e->montati[i] = k, e->scorte[i][static_cast<std::size_t>(k)] = true;
            }
            if (q["attiva"].value_or(false)) p.scelta = static_cast<std::size_t>(e - p.rimessa.begin());
        }
    } catch (const std::exception& e) {   // non si riparte da zero in silenzio: il file resta dov'è
        throw std::runtime_error("il salvataggio " + percorso + " non si legge: " + e.what());
    }
    return p;
}

void Partita::salva() const {
    if (percorso_.empty()) return;
    std::ostringstream o;
    o.precision(10);
    const auto fila = [&](const auto& v) { for (std::size_t i = 0; i < v.size(); ++i) o << (i ? ", " : "") << std::fixed << v[i]; o << std::defaultfloat; };
    o << "# OCTANE, la partita. Si scrive da sola dal garage\nversione = 1\ngiorno = " << giorno << "\ncassa = " << cassa << "\nvinte = " << vinte << "\nperse = " << perse << "\nbattuti = [";
    for (std::size_t i = 0; i < battuti.size(); ++i) o << (i ? ", " : "") << '"' << battuti[i] << '"';
    o << "]\n";
    for (std::size_t i = 0; i < rimessa.size(); ++i) {
        const Esemplare& e = rimessa[i];
        o << "\n[[auto]]\nid = \"" << e.tipo->id << "\"\nattiva = " << (i == scelta ? "true" : "false") << "\ncolore = \"" << e.colore << "\"\nbenzina_l = " << std::fixed << e.benzina << "\nkm = " << e.km << "\nrecord_s = " << e.record << "\nrecord_kmh = " << e.record_kmh << std::defaultfloat;
        o << "\nammaccatura_m = [", fila(e.ammaccatura), o << "]\nruote_storte_rad = [", fila(e.storta), o << "]\n[auto.montati]\n";
        for (std::size_t k = 0; k < e.montati.size(); ++k) o << e.tipo->catalogo.pezzi[k].id << " = \"" << e.tipo->catalogo.pezzi[k].scelte[static_cast<std::size_t>(e.montati[k])].nome << "\"\n";
        o << "[auto.scorte]\n";
        for (std::size_t k = 0; k < e.scorte.size(); ++k) {
            o << e.tipo->catalogo.pezzi[k].id << " = [";
            const char* virgola = "";
            for (std::size_t j = 1; j < e.scorte[k].size(); ++j)
                if (e.scorte[k][j]) o << virgola << '"' << e.tipo->catalogo.pezzi[k].scelte[j].nome << '"', virgola = ", ";
            o << "]\n";
        }
    }
    // prima di fianco e poi al suo posto: se manca la corrente resta il salvataggio di prima
    std::filesystem::create_directories(std::filesystem::path(percorso_).parent_path());
    const std::string nuovo = percorso_ + ".nuovo";
    {
        std::ofstream f(nuovo, std::ios::binary);
        f << o.str();
        if (!f.flush()) throw std::runtime_error("non riesco a scrivere " + nuovo);
    }
    std::filesystem::rename(nuovo, percorso_);
}

bool Partita::paga(int quanto) {
    if (quanto > cassa) return false;
    cassa -= quanto;
    return true;
}

int Partita::prezzo(int pezzo, int v) const {
    const auto p = static_cast<std::size_t>(pezzo), k = static_cast<std::size_t>(v);
    return attiva().scorte.at(p).at(k) ? 0 : attiva().tipo->catalogo.pezzi[p].scelte[k].prezzo;
}

Conto Partita::monta(int pezzo, int v) {
    Esemplare& e = attiva();
    const auto p = static_cast<std::size_t>(pezzo);
    if (e.montati.at(p) == v) return Conto::gia_cosi;
    if (!paga(prezzo(pezzo, v))) return Conto::pochi_soldi;
    e.montati[p] = v, e.scorte[p][static_cast<std::size_t>(v)] = true;
    return Conto::fatto;
}

Conto Partita::vernicia(const std::string& colore) {
    if (attiva().colore == colore) return Conto::gia_cosi;
    if (!paga(VERNICIATURA)) return Conto::pochi_soldi;
    attiva().colore = colore;
    return Conto::fatto;
}

int Partita::prezzo_riparazione() const {   // lamiera a due dollari e mezzo il centimetro, trentacinque per ogni ruota da raddrizzare
    const Esemplare& e = attiva();
    if (!e.danneggiata()) return 0;
    double d = 5 + 250 * std::accumulate(e.ammaccatura.begin(), e.ammaccatura.end(), 0.0);
    for (const double r : e.storta) if (std::abs(r) > 0.001) d += 35;
    return static_cast<int>(std::ceil(d));
}

Conto Partita::ripara() {
    if (!attiva().danneggiata()) return Conto::gia_cosi;
    if (!paga(prezzo_riparazione())) return Conto::pochi_soldi;
    attiva().ammaccatura = {}, attiva().storta = {};
    return Conto::fatto;
}

int Partita::prezzo_benzina(double litri) const {
    const double entra = std::clamp(litri, 0.0, attiva().tipo->scheda.liquidi.serbatoio - attiva().benzina);
    return static_cast<int>(std::ceil(entra / GALLONE * AL_GALLONE - 1e-9));
}

Conto Partita::rifornisci(double litri) {
    Esemplare& e = attiva();
    const double entra = std::min(litri, e.tipo->scheda.liquidi.serbatoio - e.benzina);
    if (entra < 0.05) return Conto::gia_cosi;
    if (!paga(prezzo_benzina(litri))) return Conto::pochi_soldi;
    e.benzina += entra;
    return Conto::fatto;
}

void Partita::torna(const Guida& g) {
    Esemplare& e = attiva();
    const auto& st = g.veicolo().stato();
    e.benzina = std::clamp(st.liquidi.benzina, 0.0, e.tipo->scheda.liquidi.serbatoio), e.km += g.chilometri();
    e.ammaccatura = st.urto.ammaccatura, e.storta = st.urto.storta;
}

bool Partita::cronometro(double tempo, double kmh) {
    Esemplare& e = attiva();
    if (tempo <= 0 || (e.record > 0 && tempo >= e.record)) return false;
    e.record = tempo, e.record_kmh = kmh;
    return true;
}

Incasso Partita::corsa(const std::string& rivale, int borsa, int posta, bool vinta, double tempo, double kmh) {
    Incasso i;
    i.record = cronometro(tempo, kmh), i.prima_volta = vinta && !battuto(rivale);
    i.borsa = i.prima_volta ? borsa : vinta ? borsa / 4 : tempo > 0 ? PRESENZA : 0;
    i.posta = vinta ? posta : -std::min(posta, cassa);
    if (i.prima_volta) battuti.push_back(rivale);
    ++(vinta ? vinte : perse), ++giorno, cassa += i.totale();
    return i;
}

}  // namespace octane
