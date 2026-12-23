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
constexpr const char* IN_RIMESSA[] = {"ford_mustang_fastback_1965", "ford_v8_tudor_1932"};   // la prima come in gioco/, la seconda per avere una riserva. Le altre si vincono

// Un numero del salvataggio: nei limiti, e zero se non è un numero. Veicolo::liquidi non controlla niente, e i prezzi si calcolano da qui
double sano(double v, double minimo, double massimo) { return std::isfinite(v) ? std::clamp(v, minimo, massimo) : 0.0; }

// Un'auto nel salvataggio: gli stessi campi in rimessa e in mano ai rivali
void scrivi(std::ostream& o, const Esemplare& e) {
    const auto fila = [&](const auto& v) { for (std::size_t i = 0; i < v.size(); ++i) o << (i ? ", " : "") << std::fixed << v[i]; o << std::defaultfloat; };
    o << "colore = \"" << e.colore << "\"\nbenzina_l = " << std::fixed << e.benzina << "\nkm = " << e.km << "\nrecord_s = " << e.record << "\nrecord_kmh = " << e.record_kmh << std::defaultfloat;
    o << "\nammaccatura_m = [", fila(e.ammaccatura), o << "]\nruote_storte_rad = [", fila(e.storta), o << "]\nmontati = { ";
    for (std::size_t k = 0; k < e.montati.size(); ++k) o << (k ? ", " : "") << e.tipo->catalogo.pezzi[k].id << " = \"" << e.tipo->catalogo.pezzi[k].scelte[static_cast<std::size_t>(e.montati[k])].nome << '"';
    o << " }\nscorte = { ";
    for (std::size_t k = 0; k < e.scorte.size(); ++k) {
        o << (k ? ", " : "") << e.tipo->catalogo.pezzi[k].id << " = [";
        const char* virgola = "";
        for (std::size_t j = 1; j < e.scorte[k].size(); ++j)
            if (e.scorte[k][j]) o << virgola << '"' << e.tipo->catalogo.pezzi[k].scelte[j].nome << '"', virgola = ", ";
        o << ']';
    }
    const Catalogo& c = e.tipo->catalogo;
    o << " }\ntarature = { ";
    for (std::size_t k = 0; k < c.tarature.size(); ++k) o << (k ? ", " : "") << c.tarature[k].id << " = " << std::fixed << c.tarature[k].valore(e.montati.tarature[k]) << std::defaultfloat;
    o << " }\nusura = { ";
    for (std::size_t k = 0; k < c.ricambi.size(); ++k) o << (k ? ", " : "") << c.ricambi[k].id << " = " << std::fixed << e.montati.usura[k] << std::defaultfloat;
    o << " }\nstile = { ";
    for (std::size_t k = 0; k < c.stili.size(); ++k) o << (k ? ", " : "") << c.stili[k].id << " = \"" << c.stili[k].scelte[static_cast<std::size_t>(e.stile[k])].nome << '"';
    o << " }\nstili_pagati = { ";
    for (std::size_t k = 0; k < c.stili.size(); ++k) {
        o << (k ? ", " : "") << c.stili[k].id << " = [";
        const char* virgola = "";
        for (std::size_t j = 1; j < e.pagati[k].size(); ++j) if (e.pagati[k][j]) o << virgola << '"' << c.stili[k].scelte[j].nome << '"', virgola = ", ";
        o << ']';
    }
    o << " }\n";
}

Esemplare leggi(const toml::table& q) {
    const std::string id = q["id"].value_or(std::string{});
    if (id.empty() || id.find_first_of("/\\.") != std::string::npos || !std::filesystem::exists(DATI + "/officina/" + id + ".toml")) throw std::runtime_error("auto sconosciuta «" + id + "»");
    Esemplare e = Esemplare::nuovo(id);
    const auto& colori = e.tipo->modello.colori;
    if (const std::string c = q["colore"].value_or(std::string{}); std::any_of(colori.begin(), colori.end(), [&](const auto& x) { return x.first == c; })) e.colore = c;
    e.km = sano(q["km"].value_or(0.0), 0, 1e7);
    e.record = sano(q["record_s"].value_or(0.0), 0, 60), e.record_kmh = sano(q["record_kmh"].value_or(0.0), 0, 500);
    for (std::size_t i = 0; i < SPIGOLI; ++i) e.ammaccatura[i] = sano(q["ammaccatura_m"][i].value_or(0.0), 0, 0.80);   // gli stessi limiti di Veicolo::danni
    for (std::size_t i = 0; i < 2; ++i) e.storta[i] = sano(q["ruote_storte_rad"][i].value_or(0.0), -3 * PI / 180, 3 * PI / 180);
    for (std::size_t i = 0; i < e.montati.size(); ++i) {   // per nome: se il catalogo cambia, resta quello che esiste ancora
        const Pezzo& z = e.tipo->catalogo.pezzi[i];
        if (const auto* s = q["scorte"][z.id].as_array())
            for (const auto& v : *s)
                if (const int k = z.trova(v.value_or(std::string{})); k >= 0) e.scorte[i][static_cast<std::size_t>(k)] = true;
        if (const int k = z.trova(q["montati"][z.id].value_or(std::string{})); k >= 0) e.montati[i] = k, e.scorte[i][static_cast<std::size_t>(k)] = true;
    }
    const Catalogo& c = e.tipo->catalogo;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i)   // un catalogo rifatto può avere condizioni nuove
        if (!c.va_bene(c.pezzi[i].scelte[static_cast<std::size_t>(e.montati[i])].vuole, e.montati)) e.montati[i] = 0;
    for (std::size_t i = 0; i < c.tarature.size(); ++i) {
        const Taratura& x = c.tarature[i];
        if (const auto v = q["tarature"][x.id].value<double>(); v && std::isfinite(*v)) e.montati.tarature[i] = std::clamp(static_cast<int>(std::lround((std::clamp(*v, x.da, x.a) - x.da) / x.passo)), 0, x.scatti() - 1);
    }
    for (std::size_t i = 0; i < c.ricambi.size(); ++i) e.montati.usura[i] = sano(q["usura"][c.ricambi[i].id].value_or(0.0), 0, 1);
    for (std::size_t i = 0; i < c.stili.size(); ++i) {
        const Stile& x = c.stili[i];
        if (const auto* a = q["stili_pagati"][x.id].as_array())
            for (const auto& v : *a) if (const int k = x.trova(v.value_or(std::string{})); k >= 0) e.pagati[i][static_cast<std::size_t>(k)] = true;
        if (const int k = x.trova(q["stile"][x.id].value_or(std::string{})); k >= 0) e.stile[i] = k, e.pagati[i][static_cast<std::size_t>(k)] = true;
    }
    e.benzina = sano(q["benzina_l"].value_or(0.0), 0, e.serbatoio());   // dopo i pezzi: il serbatoio può essere quello grande
    return e;
}

std::shared_ptr<const Tipo> tipo_di(const std::string& id) {   // quello che non cambia si legge una volta sola, finché qualcuno lo usa
    static std::map<std::string, std::weak_ptr<const Tipo>> letti;
    if (auto t = letti[id].lock()) return t;
    auto t = std::make_shared<Tipo>();
    t->id = id, t->scheda = Scheda::carica(DATI + "/auto/" + id + ".toml"), t->catalogo = Catalogo::carica(DATI + "/officina/" + id + ".toml"), t->modello = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml");
    letti[id] = t;
    return t;
}

}  // namespace

Esemplare Esemplare::nuovo(const std::string& id) {
    const auto t = tipo_di(id);
    Esemplare e;
    e.colore = t->modello.colore, e.montati = t->catalogo.di_serie(), e.benzina = std::round(t->scheda.liquidi.serbatoio * 0.5);
    for (const Pezzo& p : t->catalogo.pezzi) {
        e.scorte.emplace_back(p.scelte.size(), false);
        e.scorte.back()[0] = true;
    }
    for (const Stile& x : t->catalogo.stili) e.stile.push_back(0), e.pagati.emplace_back(x.scelte.size(), false), e.pagati.back()[0] = true;
    e.tipo = t;
    return e;
}

std::string Esemplare::chiave(const Montaggio& m) const {
    std::string k = tipo->id;
    for (const int i : m.pezzi) k += ' ' + std::to_string(i);
    k += " /";
    for (const int i : m.tarature) k += ' ' + std::to_string(i);
    k += " /";
    for (const double u : m.usura) k += ' ' + std::to_string(static_cast<int>(u * 10));
    return k;
}

std::vector<Veste> Esemplare::veste(const std::vector<int>& scelte) const {
    std::vector<Veste> v;
    for (std::size_t i = 0; i < scelte.size(); ++i)
        for (const Veste& x : tipo->catalogo.stili.at(i).scelte.at(static_cast<std::size_t>(scelte[i])).veste) v.push_back(x);
    return v;
}

std::map<std::string, std::string> Esemplare::arredo(const std::vector<int>& scelte) const {
    std::map<std::string, std::string> a;
    for (std::size_t i = 0; i < scelte.size(); ++i)
        for (const auto& [k, v] : tipo->catalogo.stili.at(i).scelte.at(static_cast<std::size_t>(scelte[i])).arredo) a[k] = v;
    return a;
}

Allestimento Esemplare::allestimento() const {
    Allestimento a;
    a.id = tipo->id, a.scheda = scheda(montati), a.colore = colore, a.ribasso = ribasso(tipo->catalogo, montati);
    a.benzina = benzina, a.ammaccatura = ammaccatura, a.storta = storta, a.danni_restano = true;
    a.voce = voce(tipo->catalogo, montati, a.scheda), a.veste = veste(stile), a.arredo = arredo(stile), a.cerchi = ruote();
    return a;
}

int Esemplare::modifiche() const { return static_cast<int>(std::count_if(montati.pezzi.begin(), montati.pezzi.end(), [](int i) { return i != 0; })); }

bool Esemplare::danneggiata() const {
    return std::any_of(ammaccatura.begin(), ammaccatura.end(), [](double a) { return a > 0.005; }) || std::abs(storta[0]) > 0.001 || std::abs(storta[1]) > 0.001;
}

double Esemplare::usura_massima() const { return montati.usura.empty() ? 0.0 : *std::max_element(montati.usura.begin(), montati.usura.end()); }

void Esemplare::segna(const Veicolo& v, const Fatica& f) {
    const auto& st = v.stato();
    benzina = std::clamp(st.liquidi.benzina, 0.0, serbatoio()), km += f.km;
    const Catalogo& c = tipo->catalogo;
    for (std::size_t i = 0; i < c.ricambi.size(); ++i) montati.usura[i] = std::min(1.0, montati.usura[i] + f.di(c.ricambi[i].misura) * logorio(c, montati, c.ricambi[i]) / c.ricambi[i].durata);
    ammaccatura = st.urto.ammaccatura, storta = st.urto.storta;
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
    p.tracce.apri((std::filesystem::path(percorso).parent_path() / "telemetria").string());
    if (!std::filesystem::exists(percorso)) return p;
    try {
        const toml::table t = toml::parse_file(percorso);
        if (const int v = t["versione"].value_or(0); v < 1 || v > 3) throw std::runtime_error("versione sconosciuta");   // la 1 non aveva i libretti, la 2 tarature, usura, stile e diario
        p.giorno = std::max(1, t["giorno"].value_or(1)), p.cassa = std::max(0, t["cassa"].value_or(0));
        p.vinte = std::max(0, t["vinte"].value_or(0)), p.perse = std::max(0, t["perse"].value_or(0)), p.serie = std::max(0, t["serie"].value_or(0));
        if (const auto* b = t["battuti"].as_array())
            for (const auto& n : *b) if (const auto s = n.value<std::string>(); s && !p.battuto(*s)) p.battuti.push_back(*s);
        const toml::array* a = t["auto"].as_array();
        if (!a || a->empty()) throw std::runtime_error("mancano le auto");
        p.rimessa.clear(), p.scelta = 0;
        for (const auto& n : *a) {
            const auto* q = n.as_table();
            if (!q) throw std::runtime_error("un'auto non è una tabella");
            if ((*q)["attiva"].value_or(false)) p.scelta = p.rimessa.size();
            p.rimessa.push_back(leggi(*q));
        }
        if (const auto* c = t["libretti_ceduti"].as_array())
            for (const auto& n : *c) if (const auto s = n.value<std::string>()) p.libretti[*s].ceduto = true;
        if (const auto* c = t["persa"].as_array())
            for (const auto& n : *c)
                if (const auto* q = n.as_table()) p.libretti[(*q)["pilota"].value_or(std::string{})].presi.push_back(leggi(*q));
        if (const auto* c = t["diario"]["conti"].as_table())
            for (const auto& [k, v] : *c) if (const double q = v.value_or(0.0); std::isfinite(q)) p.diario.conti[std::string(k.str())] = q;
        if (const auto* c = t["diario"]["obiettivi"].as_table())
            for (const auto& [k, v] : *c) p.diario.sbloccati[std::string(k.str())] = v.value_or(1);
        if (const auto* c = t["diario"]["note"].as_array())
            for (const auto& v : *c) if (const auto* n = v.as_array()) p.diario.annota((*n)[0].value_or(0), (*n)[1].value_or(std::string{}), (*n)[2].value_or(std::string{}));
    } catch (const std::exception& e) {   // non si riparte da zero in silenzio: il file resta dov'è
        throw std::runtime_error("il salvataggio " + percorso + " non si legge: " + e.what());
    }
    return p;
}

void Partita::salva() const {
    if (percorso_.empty()) return;
    std::ostringstream o;
    o.precision(10);
    const auto nomi = [&](const std::vector<std::string>& v) { o << '['; for (std::size_t i = 0; i < v.size(); ++i) o << (i ? ", " : "") << '"' << v[i] << '"'; o << "]\n"; };
    o << "# OCTANE, la partita. Si scrive da sola dal garage\nversione = 3\ngiorno = " << giorno << "\ncassa = " << cassa << "\nvinte = " << vinte << "\nperse = " << perse << "\nserie = " << serie << "\nbattuti = ";
    nomi(battuti);
    std::vector<std::string> ceduti;
    for (const auto& [chi, l] : libretti) if (l.ceduto) ceduti.push_back(chi);
    o << "libretti_ceduti = ", nomi(ceduti);
    for (std::size_t i = 0; i < rimessa.size(); ++i) o << "\n[[auto]]\nid = \"" << rimessa[i].tipo->id << "\"\nattiva = " << (i == scelta ? "true" : "false") << '\n', scrivi(o, rimessa[i]);
    for (const auto& [chi, l] : libretti)
        for (const Esemplare& e : l.presi) o << "\n[[persa]]\npilota = \"" << chi << "\"\nid = \"" << e.tipo->id << "\"\n", scrivi(o, e);
    diario.scrivi(o);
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
    const Catalogo& c = e.tipo->catalogo;
    const Scelta& s = c.pezzi.at(p).scelte.at(static_cast<std::size_t>(v));
    tolti.clear();
    if (e.montati.at(p) == v) return Conto::gia_cosi;
    if (!c.va_bene(s.vuole, e.montati)) return Conto::non_va;
    const int costa = prezzo(pezzo, v);
    if (!paga(costa)) return Conto::pochi_soldi;
    tolti = c.monta(e.montati, p, v), e.scorte[p][static_cast<std::size_t>(v)] = true;
    if (costa > 0)                              // un pezzo appena comprato è nuovo; uno ripreso dallo scaffale si porta dietro la sua età
        for (std::size_t i = 0; i < c.ricambi.size(); ++i) if (c.ricambi[i].pezzo == c.pezzi[p].id) e.montati.usura[i] = 0;
    e.benzina = std::min(e.benzina, e.serbatoio());
    conta("montaggi");
    if (costa > 0) conta("pezzi"), conta("spesa_pezzi", costa), annota("officina", c.pezzi[p].nome + ": " + s.nome + ", $" + std::to_string(costa));
    diario.primato(e.tipo->id, "modifiche_max", e.modifiche());
    return Conto::fatto;
}

bool Partita::tara(int t, int scatto) {
    Esemplare& e = attiva();
    const Taratura& x = e.tipo->catalogo.tarature.at(static_cast<std::size_t>(t));
    int& ora = e.montati.tarature.at(static_cast<std::size_t>(t));
    if (!e.tipo->catalogo.va_bene(x.vuole, e.montati)) return false;
    scatto = std::clamp(scatto, 0, x.scatti() - 1);
    if (scatto != ora) ora = scatto, conta("tarature");
    return true;
}

Conto Partita::a_punto() {
    Esemplare& e = attiva();
    Montaggio m = e.montati;
    e.tipo->catalogo.a_punto(m);
    if (m == e.montati) return Conto::gia_cosi;
    if (!paga(e.tipo->catalogo.messa_a_punto.prezzo)) return Conto::pochi_soldi;
    e.montati = m, conta("messe_a_punto"), conta("spesa_officina", e.tipo->catalogo.messa_a_punto.prezzo);
    annota("officina", "MESSA A PUNTO DA " + e.tipo->catalogo.messa_a_punto.chi + ", $" + std::to_string(e.tipo->catalogo.messa_a_punto.prezzo));
    return Conto::fatto;
}

Conto Partita::sostituisci(int r) {
    double& u = attiva().montati.usura.at(static_cast<std::size_t>(r));
    if (u < 0.01) return Conto::gia_cosi;
    if (!paga(prezzo_ricambio(r))) return Conto::pochi_soldi;
    if (u >= 0.99) conta("ricambi_finiti");
    u = 0, conta("ricambi"), conta("spesa_officina", prezzo_ricambio(r));
    annota("officina", attiva().tipo->catalogo.ricambi[static_cast<std::size_t>(r)].nome + " NUOVI, $" + std::to_string(prezzo_ricambio(r)));
    return Conto::fatto;
}

int Partita::prezzo_stile(int s, int k) const {
    const auto i = static_cast<std::size_t>(s), j = static_cast<std::size_t>(k);
    return attiva().pagati.at(i).at(j) ? 0 : attiva().tipo->catalogo.stili[i].scelte[j].prezzo;
}

Conto Partita::vesti(int s, int k) {
    Esemplare& e = attiva();
    const auto i = static_cast<std::size_t>(s);
    if (e.stile.at(i) == k) return Conto::gia_cosi;
    const int costa = prezzo_stile(s, k);
    if (!paga(costa)) return Conto::pochi_soldi;
    e.stile[i] = k, e.pagati[i][static_cast<std::size_t>(k)] = true, conta("stili"), conta("spesa_stile", costa);
    if (costa > 0) annota("carrozziere", e.tipo->catalogo.stili[i].nome + ": " + e.tipo->catalogo.stili[i].scelte[static_cast<std::size_t>(k)].nome + ", $" + std::to_string(costa));
    diario.primato(e.tipo->id, "stile_max", static_cast<double>(std::count_if(e.stile.begin(), e.stile.end(), [](int q) { return q != 0; })));
    return Conto::fatto;
}

void Partita::lavora() {
    cassa += PAGA, ++giorno, conta("giorni_lavoro"), conta("paghe", PAGA);
    diario.primato("", "cassa_max", cassa);
}

Conto Partita::vernicia(const std::string& colore) {
    if (attiva().colore == colore) return Conto::gia_cosi;
    if (!paga(VERNICIATURA)) return Conto::pochi_soldi;
    attiva().colore = colore, conta("verniciature"), conta("spesa_stile", VERNICIATURA), conta("tinta:" + attiva().tipo->id + ":" + colore);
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
    const int costa = prezzo_riparazione();
    if (!paga(costa)) return Conto::pochi_soldi;
    conta("riparazioni"), conta("spesa_officina", costa), annota("officina", "CARROZZERIA RADDRIZZATA, $" + std::to_string(costa));
    attiva().ammaccatura = {}, attiva().storta = {};
    return Conto::fatto;
}

int Partita::prezzo_benzina(double litri) const {
    const double entra = std::clamp(litri, 0.0, std::max(0.0, attiva().serbatoio() - attiva().benzina));
    return static_cast<int>(std::ceil(entra / GALLONE * AL_GALLONE - 1e-9));
}

Conto Partita::rifornisci(double litri) {
    Esemplare& e = attiva();
    const double entra = std::min(litri, e.serbatoio() - e.benzina);
    if (entra < 0.05) return Conto::gia_cosi;
    const int costa = prezzo_benzina(litri);
    if (!paga(costa)) return Conto::pochi_soldi;
    e.benzina += entra, conta("litri_comprati", entra), conta("spesa_benzina", costa);
    return Conto::fatto;
}

void Partita::torna(const Guida& g) {
    attiva().segna(g.veicolo(), g.fatica());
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
    ++(vinta ? vinte : perse), cassa += i.totale();
    conta(vinta ? "vinte" : "perse"), conta(vinta ? "vinte:" + rivale : "perse:" + rivale), conta("incassi", std::max(0, i.totale()));
    if (vinta) ++serie, diario.primato("", "serie_max", serie);
    else serie = 0;
    diario.primato("", "cassa_max", cassa);
    ++giorno;
    return i;
}

void Partita::passa_libretto(const std::string& rivale, Esemplare sua, bool vinta) {
    if (!vinta && rimessa.size() < 2) throw std::logic_error("non si mette in palio l'ultima auto");
    Libretti& l = libretti[rivale];
    if (vinta) {
        if (l.presi.empty()) l.ceduto = true;
        else l.presi.pop_back();
        rimessa.push_back(std::move(sua));
        return;
    }
    Esemplare mia = std::move(attiva());
    mia.ammaccatura = {}, mia.storta = {}, mia.benzina = std::max(mia.benzina, mia.serbatoio() * 0.5);   // lui la rimette a posto
    std::fill(mia.montati.usura.begin(), mia.montati.usura.end(), 0.0);
    l.presi.push_back(std::move(mia)), rimessa.erase(rimessa.begin() + static_cast<std::ptrdiff_t>(scelta)), scelta = 0;
}

void Partita::al_volante(const std::string& id) {
    const auto e = std::find_if(rimessa.begin(), rimessa.end(), [&](const Esemplare& x) { return x.tipo->id == id; });
    scelta = static_cast<std::size_t>(e - rimessa.begin());
    if (e == rimessa.end()) rimessa.push_back(Esemplare::nuovo(id));
}

}  // namespace octane
