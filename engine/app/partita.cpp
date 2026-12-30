#include "partita.hpp"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <numeric>
#include <optional>
#include <sstream>
#include <random>
#include <stdexcept>

#include "toml.hpp"
#include "cartelle.hpp"
#include "file_sicuro.hpp"
#include "scritte.hpp"
#include "usato.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {

const std::string DATI = OCTANE_DATI;
constexpr int VERSIONE = 4;                              // del salvataggio
constexpr int COPIE = 3;
struct VersioneNuova : std::runtime_error { using std::runtime_error::runtime_error; };

// Un numero del salvataggio: nei limiti, e zero se non è un numero. Veicolo::liquidi non controlla niente, e i prezzi si calcolano da qui
double sano(double v, double minimo, double massimo) { return std::isfinite(v) ? std::clamp(v, minimo, massimo) : 0.0; }

// Un'auto nel salvataggio: gli stessi campi in rimessa e in mano ai rivali
void scrivi(std::ostream& o, const Esemplare& e) {
    const auto fila = [&](const auto& v) { for (std::size_t i = 0; i < v.size(); ++i) o << (i ? ", " : "") << std::fixed << v[i]; o << std::defaultfloat; };
    o << "colore = " << fra_virgolette(e.colore) << "\nbenzina_l = " << std::fixed << e.benzina << "\nmiscela_l = " << e.miscela << "\nkm = " << e.km << "\nrecord_s = " << e.record << "\nrecord_kmh = " << e.record_kmh << std::defaultfloat;
    o << "\nammaccatura_m = [", fila(e.ammaccatura), o << "]\nruote_storte_rad = [", fila(e.storta), o << "]\nmontati = { ";
    for (std::size_t k = 0; k < e.montati.size(); ++k) o << (k ? ", " : "") << chiave_toml(e.tipo->catalogo.pezzi[k].id) << " = " << fra_virgolette(e.tipo->catalogo.pezzi[k].scelte[static_cast<std::size_t>(e.montati[k])].nome);
    o << " }\nscorte = { ";
    for (std::size_t k = 0; k < e.scorte.size(); ++k) {
        o << (k ? ", " : "") << chiave_toml(e.tipo->catalogo.pezzi[k].id) << " = [";
        const char* virgola = "";
        for (std::size_t j = 1; j < e.scorte[k].size(); ++j)
            if (e.scorte[k][j]) o << virgola << fra_virgolette(e.tipo->catalogo.pezzi[k].scelte[j].nome), virgola = ", ";
        o << ']';
    }
    const Catalogo& c = e.tipo->catalogo;
    o << " }\ntarature = { ";
    for (std::size_t k = 0; k < c.tarature.size(); ++k) o << (k ? ", " : "") << chiave_toml(c.tarature[k].id) << " = " << std::fixed << c.tarature[k].valore(e.montati.tarature[k]) << std::defaultfloat;
    o << " }\nusura = { ";
    for (std::size_t k = 0; k < c.ricambi.size(); ++k) o << (k ? ", " : "") << chiave_toml(c.ricambi[k].id) << " = " << std::fixed << e.montati.usura[k] << std::defaultfloat;
    o << " }\nstile = { ";
    for (std::size_t k = 0; k < c.stili.size(); ++k) o << (k ? ", " : "") << chiave_toml(c.stili[k].id) << " = " << fra_virgolette(c.stili[k].scelte[static_cast<std::size_t>(e.stile[k])].nome);
    o << " }\nstili_pagati = { ";
    for (std::size_t k = 0; k < c.stili.size(); ++k) {
        o << (k ? ", " : "") << chiave_toml(c.stili[k].id) << " = [";
        const char* virgola = "";
        for (std::size_t j = 1; j < e.pagati[k].size(); ++j) if (e.pagati[k][j]) o << virgola << fra_virgolette(c.stili[k].scelte[j].nome), virgola = ", ";
        o << ']';
    }
    o << " }\n";
    if (!e.guasti.empty()) {
        o << "guasti = [";
        for (std::size_t k = 0; k < e.guasti.size(); ++k) o << (k ? ", " : "") << "{ id = " << fra_virgolette(e.guasti[k].id) << ", noto = " << (e.guasti[k].noto ? "true" : "false") << ", si_scopre_km = " << std::fixed << e.guasti[k].si_scopre << std::defaultfloat << " }";
        o << "]\n";
    }
    if (!e.storia.empty()) {
        o << "storia = [";
        for (std::size_t k = 0; k < e.storia.size(); ++k) o << (k ? ", " : "") << '[' << e.storia[k].giorno << ", " << fra_virgolette(e.storia[k].testo) << ']';
        o << "]\n";
    }
    if (!e.sospesi.empty()) {
        o << "sospesi = [";
        for (std::size_t k = 0; k < e.sospesi.size(); ++k) o << (k ? ", " : "") << '[' << fra_virgolette(e.sospesi[k][0]) << ", " << fra_virgolette(e.sospesi[k][1]) << ", " << fra_virgolette(e.sospesi[k][2]) << ']';
        o << "]\n";
    }
    for (const auto& [k, p] : e.a_parte) o << chiave_toml("record_" + k) << " = [" << std::fixed << p.s << ", " << p.kmh << std::defaultfloat << "]\n";
    if (e.scalati > 0) o << "scalati_km = " << std::fixed << e.scalati << std::defaultfloat << '\n';
    if (e.pagata > 0) o << "pagata = " << e.pagata << '\n';
    if (e.vendita.chiede > 0)
        o << "vendita = { chiede = " << e.vendita.chiede << ", dichiara = " << (e.vendita.dichiara ? "true" : "false") << ", chi = " << fra_virgolette(e.vendita.chi) << ", offerta = " << e.vendita.offerta << ", fino = " << e.vendita.fino << " }\n";
}

std::string scritta(const toml::table& t) { std::ostringstream o; o << t; return o.str(); }

Esemplare leggi(const toml::table& q) {
    const std::string id = q["id"].value_or(std::string{});
    if (id.empty() || id.find_first_of("/\\.") != std::string::npos || !c_e_dato(DATI + "/officina/" + id + ".toml")) throw std::runtime_error("auto sconosciuta «" + id + "»");
    Esemplare e = Esemplare::nuovo(id);
    const auto& colori = e.tipo->modello.colori;
    if (const std::string c = q["colore"].value_or(std::string{}); std::any_of(colori.begin(), colori.end(), [&](const auto& x) { return x.first == c; })) e.colore = c;
    e.km = sano(q["km"].value_or(0.0), 0, 1e7);
    e.record = sano(q["record_s"].value_or(0.0), 0, 60), e.record_kmh = sano(q["record_kmh"].value_or(0.0), 0, 500);
    for (const char* k : {"lento", "mod"})
        if (const double s = sano(q["record_" + std::string(k)][0].value_or(0.0), 0, 60); s > 0) e.a_parte[k] = {s, sano(q["record_" + std::string(k)][1].value_or(0.0), 0, 500)};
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
    const auto sospendi = [&](const std::string& genere, const std::string& chi, const std::string& nome) {   // pagato è pagato: se il catalogo non lo conosce si tiene da parte, se lo conosce torna suo
        if (nome.empty()) return;
        for (std::size_t i = 0; genere == "scorte" && i < c.pezzi.size(); ++i) if (c.pezzi[i].id == chi) if (const int k = c.pezzi[i].trova(nome); k >= 0) { e.scorte[i][static_cast<std::size_t>(k)] = true; return; }
        for (std::size_t i = 0; genere == "stile" && i < c.stili.size(); ++i) if (c.stili[i].id == chi) if (const int k = c.stili[i].trova(nome); k >= 0) { e.pagati[i][static_cast<std::size_t>(k)] = true; return; }
        if (std::array<std::string, 3> x{genere, chi, nome}; std::find(e.sospesi.begin(), e.sospesi.end(), x) == e.sospesi.end()) e.sospesi.push_back(std::move(x));
    };
    for (const auto& [dove, genere] : {std::pair{"scorte", "scorte"}, {"stili_pagati", "stile"}})
        if (const auto* a = q[dove].as_table()) for (const auto& [chi, nomi] : *a) if (const auto* v = nomi.as_array()) for (const auto& n : *v) sospendi(genere, std::string(chi.str()), n.value_or(std::string{}));
    if (const auto* a = q["sospesi"].as_array()) for (const auto& n : *a) if (const auto* v = n.as_array(); v && v->size() == 3) sospendi((*v)[0].value_or(std::string{}), (*v)[1].value_or(std::string{}), (*v)[2].value_or(std::string{}));
    if (const auto* a = q["guasti"].as_array())
        for (const auto& n : *a)
            if (const auto* g = n.as_table()) {
                const std::string chi = (*g)["id"].value_or(std::string{});
                if (Usato::di(id).trova(chi)) e.guasti.push_back({chi, (*g)["noto"].value_or(false), sano((*g)["si_scopre_km"].value_or(0.0), 0, 1e7)});   // se il difetto non esiste più, l'auto è guarita
            }
    if (const auto* a = q["storia"].as_array())
        for (const auto& n : *a) if (const auto* g = n.as_array()) e.storia.push_back({(*g)[0].value_or(0), (*g)[1].value_or(std::string{})});
    e.scalati = sano(q["scalati_km"].value_or(0.0), 0, 1e7), e.pagata = std::clamp(q["pagata"].value_or(0), 0, 1000000);
    if (const auto* v = q["vendita"].as_table()) {
        e.vendita.chiede = std::clamp((*v)["chiede"].value_or(0), 0, 1000000), e.vendita.dichiara = (*v)["dichiara"].value_or(true);
        e.vendita.chi = (*v)["chi"].value_or(std::string{}), e.vendita.offerta = std::clamp((*v)["offerta"].value_or(0), 0, 1000000), e.vendita.fino = (*v)["fino"].value_or(0);
    }
    e.benzina = sano(q["benzina_l"].value_or(0.0), 0, e.serbatoio());   // dopo i pezzi: il serbatoio può essere quello grande
    const double miscela = e.scheda(e.montati).liquidi.miscela;
    e.miscela = sano(q["miscela_l"].value_or(miscela), 0, miscela);
    return e;
}

std::shared_ptr<const Tipo> tipo_di(const std::string& id) {   // quello che non cambia si legge una volta sola, finché qualcuno lo usa
    static std::map<std::string, std::weak_ptr<const Tipo>> letti;
    const std::string chiave = std::to_string(giro_dati()) + " " + id;
    if (auto t = letti[chiave].lock()) return t;
    auto t = std::make_shared<Tipo>();
    t->id = id, t->scheda = Scheda::carica(dato(DATI + "/auto/" + id + ".toml")), t->catalogo = Catalogo::carica(DATI + "/officina/" + id + ".toml"), t->modello = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml");
    letti[chiave] = t;
    return t;
}

}  // namespace

Esemplare Esemplare::nuovo(const std::string& id) {
    const auto t = tipo_di(id);
    Esemplare e;
    e.colore = t->modello.colore, e.montati = t->catalogo.di_serie(), e.benzina = std::round(t->scheda.liquidi.serbatoio * 0.5), e.miscela = t->scheda.liquidi.miscela;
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
    for (const Guasto& g : guasti) k += " !" + g.id;
    return k;
}

Esemplare Esemplare::senza(const std::string& difetto) const {
    Esemplare e = *this;
    std::erase_if(e.guasti, [&](const Guasto& g) { return difetto.empty() || g.id == difetto; });
    return e;
}

Scheda Esemplare::scheda(const Montaggio& m) const {
    std::vector<const std::vector<Modifica>*> pesano;
    for (const Guasto& g : guasti) if (const Difetto* d = Usato::di(tipo->id).trova(g.id); d && !d->cambia.empty()) pesano.push_back(&d->cambia);
    return monta(tipo->scheda, tipo->catalogo, m, pesano);
}

std::vector<std::string> Esemplare::scopri() {
    std::vector<std::string> v;
    for (Guasto& g : guasti)
        if (!g.noto && km >= g.si_scopre) if (const Difetto* d = Usato::di(tipo->id).trova(g.id)) g.noto = true, v.push_back(d->nome);
    return v;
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
    a.benzina = benzina, a.miscela = std::min(miscela, a.scheda.liquidi.miscela), a.ammaccatura = ammaccatura, a.storta = storta, a.danni_restano = true;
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
    benzina = std::clamp(st.liquidi.benzina, 0.0, serbatoio()), miscela = std::max(0.0, st.liquidi.miscela), km += f.km;
    const Catalogo& c = tipo->catalogo;
    for (std::size_t i = 0; i < c.ricambi.size(); ++i) montati.usura[i] = std::min(1.0, montati.usura[i] + f.di(c.ricambi[i].misura) * logorio(c, montati, c.ricambi[i]) / c.ricambi[i].durata);
    ammaccatura = st.urto.ammaccatura, storta = st.urto.storta;
}

Partita Partita::nuova() {
    Partita p;
    for (const std::string& id : economia().rimessa) p.rimessa.push_back(Esemplare::nuovo(id));
    p.rimessa.back().storia.push_back({1, "Era in garage da prima di te. Nessuno ricorda chi ce l'ha portata."});
    return p;
}

std::string Partita::percorso_normale() {
    return (cartella_personale() / "partita.toml").string();
}

void Partita::accogli(const std::string& di, const std::string& pilota, const std::string& id, const std::string& testo) {
    if (!id.empty() && id.find_first_of("/\\.") == std::string::npos && !c_e_dato(DATI + "/officina/" + id + ".toml")) return deposito.push_back({di, pilota, id, testo}), void();
    const Esemplare e = leggi(toml::parse(testo));
    if (di == "persa") libretti[pilota].presi.push_back(e);
    else rimessa.push_back(e);
}

Partita Partita::carica(const std::string& percorso) {
    Partita p = nuova();
    p.percorso_ = percorso;
    p.tracce.apri((std::filesystem::path(percorso).parent_path() / "telemetria").string());
    if (!std::filesystem::exists(percorso)) {   // una partita nuova: un giornale tutto suo
        std::random_device r;
        p.seme = (static_cast<std::uint64_t>(r()) << 20 ^ r()) & 0xffffffffffffull;
        return p;
    }
    try {
        const toml::table t = toml::parse_file(percorso);
        if (const int v = t["versione"].value_or(0); v > VERSIONE) throw VersioneNuova("la partita " + percorso + " è di una versione più nuova di OCTANE: aggiorna il gioco, il file non è stato toccato");
        else if (v < 1) throw std::runtime_error("versione sconosciuta");   // la 1 non aveva i libretti, la 2 tarature, usura, stile e diario, la 3 l'usato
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
            p.accogli("auto", "", (*q)["id"].value_or(std::string{}), scritta(*q));
        }
        if (const auto* c = t["libretti_ceduti"].as_array())
            for (const auto& n : *c) if (const auto s = n.value<std::string>()) p.libretti[*s].ceduto = true;
        if (const auto* c = t["persa"].as_array())
            for (const auto& n : *c)
                if (const auto* q = n.as_table()) p.accogli("persa", (*q)["pilota"].value_or(std::string{}), (*q)["id"].value_or(std::string{}), scritta(*q));
        if (const auto* c = t["deposito"].as_array())
            for (const auto& n : *c)
                if (const auto* q = n.as_table()) p.accogli((*q)["di"].value_or(std::string{}), (*q)["pilota"].value_or(std::string{}), (*q)["id"].value_or(std::string{}), (*q)["testo"].value_or(std::string{}));
        if (p.rimessa.empty()) p.rimessa = nuova().rimessa;      // tutte le sue auto erano di mod spente: intanto si gira con quelle di partenza
        if (p.scelta >= p.rimessa.size()) p.scelta = 0;
        if (const auto* u = t["usato"].as_table()) {
            p.seme = static_cast<std::uint64_t>(std::max<std::int64_t>(0, (*u)["seme"].value_or(std::int64_t{1969}))), p.fama = std::clamp((*u)["fama"].value_or(0), -3, 3);
            if (const auto* v = (*u)["attrezzi"].as_array()) for (const auto& n : *v) if (const auto s = n.value<std::string>(); s && !p.ha(*s)) p.attrezzi.push_back(*s);
        } else p.seme = static_cast<std::uint64_t>(p.giorno) * 7919 + static_cast<std::uint64_t>(p.cassa);   // un salvataggio di prima: da oggi arriva il giornale
        if (const auto* v = t["trattativa"].as_array())
            for (const auto& n : *v)
                if (const auto* q = n.as_table()) {
                    Trattativa& x = p.trattative[(*q)["annuncio"].value_or(std::string{})];
                    x.chiede = std::max(0, (*q)["chiede"].value_or(0)), x.minimo = std::max(0, (*q)["minimo"].value_or(0)), x.pazienza = (*q)["pazienza"].value_or(1), x.viste = (*q)["viste"].value_or(0), x.amico = (*q)["amico"].value_or(-1);
                    x.stato = static_cast<Trattativa::Stato>(std::clamp((*q)["stato"].value_or(0), 0, 2));
                    for (const auto& [k, dove] : {std::pair{"segnati", &x.segnati}, std::pair{"sul_tavolo", &x.sul_tavolo}})
                        if (const auto* w = (*q)[k].as_array()) for (const auto& i : *w) if (const int j = i.value_or(-1); j >= 0) dove->push_back(j);
                }
        if (const auto* v = t["ritorno"].as_array())
            for (const auto& n : *v) if (const auto* q = n.as_table()) p.ritorni.push_back({(*q)["giorno"].value_or(0), std::max(0, (*q)["quanto"].value_or(0)), (*q)["testo"].value_or(std::string{})});
        if (const auto* c = t["diario"]["conti"].as_table())
            for (const auto& [k, v] : *c) if (const double q = v.value_or(0.0); std::isfinite(q)) p.diario.conti[std::string(k.str())] = q;
        if (const auto* c = t["diario"]["obiettivi"].as_table())
            for (const auto& [k, v] : *c) p.diario.sbloccati[std::string(k.str())] = v.value_or(1);
        if (const auto* c = t["diario"]["note"].as_array())
            for (const auto& v : *c) if (const auto* n = v.as_array()) p.diario.annota((*n)[0].value_or(0), (*n)[1].value_or(std::string{}), (*n)[2].value_or(std::string{}));
    } catch (const VersioneNuova&) { throw;
    } catch (const std::exception& e) {   // non si riparte da zero in silenzio: il file resta dov'è
        throw std::runtime_error("il salvataggio " + percorso + " non si legge: " + e.what());
    }
    return p;
}

// Le copie: partita.copia1.toml è la più nuova. Si fanno all'avvio, da una partita che si è appena letta bene
std::string Partita::copia(const std::string& percorso, int k) {
    const std::filesystem::path p = percorso;
    return (p.parent_path() / (p.stem().string() + ".copia" + std::to_string(k) + p.extension().string())).string();
}

Partita Partita::riprendi(const std::string& percorso) {
    namespace fs = std::filesystem;
    const auto testo = [](const std::string& f) { std::ifstream q(f, std::ios::binary); return q ? std::optional<std::string>(std::string{std::istreambuf_iterator<char>(q), std::istreambuf_iterator<char>()}) : std::nullopt; };
    std::error_code e;
    if (!fs::exists(percorso, e)) return carica(percorso);
    const auto ora = testo(percorso);
    try {
        Partita p = carica(percorso);
        try {                                            // tre avvii indietro. Se il disco non vuole, si gioca lo stesso
            if (ora && testo(copia(percorso, 1)) != ora) {
                for (int k = COPIE; k > 1; --k) if (fs::exists(copia(percorso, k - 1), e)) fs::rename(copia(percorso, k - 1), copia(percorso, k), e);
                scrivi_al_sicuro(copia(percorso, 1), *ora);
            }
        } catch (const std::exception&) {}
        return p;
    } catch (const VersioneNuova&) { throw;              // è buona, è il gioco che è vecchio: non si tocca
    } catch (const std::exception&) {
        if (!ora) throw;                                 // non si apre nemmeno: non è detto che sia rovinata
        for (int k = 1; k <= COPIE; ++k) {
            if (!fs::exists(copia(percorso, k), e)) continue;
            std::optional<Partita> p;
            try { p = carica(copia(percorso, k)); } catch (const std::exception&) { continue; }
            const fs::path f = percorso;
            fs::path via;
            for (int n = 1; via.empty() || fs::exists(via, e); ++n) via = f.parent_path() / (f.stem().string() + ".rovinata" + std::to_string(n) + f.extension().string());
            if (fs::rename(f, via, e); e) throw;         // se non si può mettere da parte, non la si copre
            p->percorso_ = percorso;
            p->avviso_ = "LA PARTITA NON SI LEGGEVA: RIPRENDO LA COPIA DEL GIORNO " + std::to_string(p->giorno) + ". L'ALTRA È IN " + via.filename().string();
            p->salva();
            return std::move(*p);
        }
        throw;
    }
}

void Partita::salva() const {
    if (percorso_.empty()) return;
    std::ostringstream o;
    o.precision(10);
    const auto nomi = [&](const std::vector<std::string>& v) { o << '['; for (std::size_t i = 0; i < v.size(); ++i) o << (i ? ", " : "") << fra_virgolette(v[i]); o << "]\n"; };
    o << "# OCTANE, la partita. Si scrive da sola dal garage\nversione = " << VERSIONE << "\ngiorno = " << giorno << "\ncassa = " << cassa << "\nvinte = " << vinte << "\nperse = " << perse << "\nserie = " << serie << "\nbattuti = ";
    nomi(battuti);
    std::vector<std::string> ceduti;
    for (const auto& [chi, l] : libretti) if (l.ceduto) ceduti.push_back(chi);
    o << "libretti_ceduti = ", nomi(ceduti);
    for (std::size_t i = 0; i < rimessa.size(); ++i) o << "\n[[auto]]\nid = " << fra_virgolette(rimessa[i].tipo->id) << "\nattiva = " << (i == scelta ? "true" : "false") << '\n', scrivi(o, rimessa[i]);
    for (const auto& [chi, l] : libretti)
        for (const Esemplare& e : l.presi) o << "\n[[persa]]\npilota = " << fra_virgolette(chi) << "\nid = " << fra_virgolette(e.tipo->id) << "\n", scrivi(o, e);
    for (const Deposito& x : deposito) o << "\n[[deposito]]\ndi = " << fra_virgolette(x.di) << "\npilota = " << fra_virgolette(x.pilota) << "\nid = " << fra_virgolette(x.id) << "\ntesto = " << fra_virgolette(x.testo) << '\n';
    o << "\n[usato]\nseme = " << seme << "\nfama = " << fama << "\nattrezzi = ", nomi(attrezzi);
    for (const auto& [k, x] : trattative) {
        const auto fila = [&](const std::vector<int>& v) { o << '['; for (std::size_t i = 0; i < v.size(); ++i) o << (i ? ", " : "") << v[i]; o << "]\n"; };
        o << "\n[[trattativa]]\nannuncio = " << fra_virgolette(k) << "\nchiede = " << x.chiede << "\nminimo = " << x.minimo << "\npazienza = " << x.pazienza << "\nviste = " << x.viste << "\namico = " << x.amico << "\nstato = " << static_cast<int>(x.stato) << "\nsegnati = ";
        fila(x.segnati), o << "sul_tavolo = ", fila(x.sul_tavolo);
    }
    for (const Ritorno& x : ritorni) o << "\n[[ritorno]]\ngiorno = " << x.giorno << "\nquanto = " << x.quanto << "\ntesto = " << fra_virgolette(x.testo) << '\n';
    diario.scrivi(o);
    try {
        try { (void)toml::parse(o.str()); }              // quello che si è scritto si deve rileggere: se no resta il salvataggio di prima, che è buono
        catch (const toml::parse_error& e) { throw std::runtime_error("la partita scritta non si rilegge, riga " + std::to_string(e.source().begin.line) + ": " + std::string(e.description())); }
        scrivi_al_sicuro(percorso_, o.str());
        guaio_.clear();
    } catch (const std::exception& e) { guaio_ = e.what(); }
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
    cassa += economia().paga, conta("giorni_lavoro"), conta("paghe", economia().paga);
    diario.primato("", "cassa_max", cassa), passa_giorno();
}

// ---------------------------------------------------------------- l'usato

void Partita::passa_giorno() {
    ++giorno;
    std::erase_if(trattative, [&](const auto& x) { return edizione(giorno) - std::atoi(x.first.c_str()) > 4; });   // quel giornale è già nella stufa
    for (std::size_t i = 0; i < rimessa.size(); ++i) {
        Esemplare& e = rimessa[i];
        Vendita& v = e.vendita;
        if (v.chiede <= 0) continue;
        if (!v.chi.empty() && v.fino < giorno) v.chi.clear(), v.offerta = 0;
        if (!v.chi.empty()) continue;
        double costi = 0;
        for (const Guasto& g : e.guasti) if (g.noto) if (const Difetto* d = Usato::di(e.tipo->id).trova(g.id)) costi += d->costo;
        const double vale = valore(e) + (v.dichiara ? 0 : 0.9 * costi);
        std::mt19937_64 caso_(seme * 31 + static_cast<std::uint64_t>(giorno) * 1009 + i * 97);
        const auto tira = [&] { return static_cast<double>(caso_() >> 11) / 9007199254740992.0; };
        if (tira() > std::clamp(0.5 + 0.9 * (vale / v.chiede - 1) + 0.05 * fama, 0.04, 0.85)) continue;
        const auto& chi = Venditore::tutti();
        v.chi = chi[static_cast<std::size_t>(caso_() % chi.size())].nome, v.fino = giorno + 2;
        v.offerta = std::min(v.chiede, std::max(5, static_cast<int>(std::lround(vale * (0.80 + 0.26 * tira()) / 5)) * 5));
        novita.push_back("OFFERTA DI $" + std::to_string(v.offerta) + " PER LA " + grande_scritto(e.tipo->modello.nome));
    }
    for (const Ritorno& r : ritorni)
        if (r.giorno <= giorno) {
            const int q = std::min(cassa, r.quanto);
            cassa -= q, fama = std::max(-3, fama - 1), conta("compratori_tornati"), novita.push_back(r.testo + ": -$" + std::to_string(q)), annota("affari", novita.back());
        }
    std::erase_if(ritorni, [&](const Ritorno& r) { return r.giorno <= giorno; });
}

Trattativa& Partita::tratta(const Annuncio& a) {
    const auto [q, nuova] = trattative.try_emplace(a.chiave);
    if (nuova) q->second = apri(a, giorno, fama), conta("visite");
    const auto fuori = [&](int i) { return i >= static_cast<int>(a.segni.size()); };   // un salvataggio può venire da dati diversi
    std::erase_if(q->second.segnati, fuori), std::erase_if(q->second.sul_tavolo, fuori);
    if (nuova) return q->second;
    if (const int oggi = chiesto_oggi(a, giorno); oggi < q->second.chiede) q->second.chiede = oggi, q->second.minimo = std::min(q->second.minimo, oggi);
    return q->second;
}

Conto Partita::compra(const Annuncio& a, int dollari, int in_cambio) {
    Trattativa& t = tratta(a);
    if (t.stato != Trattativa::Stato::aperta) return Conto::non_va;
    const bool cambio = in_cambio >= 0 && static_cast<std::size_t>(in_cambio) < rimessa.size();
    const int da_pagare = std::max(0, dollari - (cambio ? permuta(a, rimessa[static_cast<std::size_t>(in_cambio)]) : 0));
    if (!paga(da_pagare)) return Conto::pochi_soldi;
    Esemplare e = a.auto_;
    int trovati = 0;
    for (const int s : t.sul_tavolo) {          // quello che chi vende ha ammesso adesso si sa; quello che ha negato resta da scoprire
        if (nega(a, s)) continue;
        const std::string& id = a.segni.at(static_cast<std::size_t>(s)).difetto;
        for (Guasto& g : e.guasti) if (g.id == id && !g.noto) g.noto = true, ++trovati;
    }
    e.pagata = dollari, e.storia.push_back({0, a.storia});
    std::string riga = "Comprata da " + a.chi->nome + " per $" + std::to_string(dollari);
    if (cambio) {
        riga += ", dando in cambio una " + rimessa[static_cast<std::size_t>(in_cambio)].tipo->modello.nome;
        rimessa.erase(rimessa.begin() + in_cambio);
    }
    e.storia.push_back({giorno, riga + "."});
    t.stato = Trattativa::Stato::comprata;
    rimessa.push_back(std::move(e)), scelta = rimessa.size() - 1;
    conta("comprate"), conta("spesa_auto", dollari), conta("comprata_da:" + a.chi->id), conta("difetti_scoperti", trovati), conta("risparmiati", std::max(0, a.prezzo - dollari));
    if (cambio) conta("permute");
    if (dollari <= 0.7 * valore(attiva(), true)) conta("affaroni");
    diario.primato("", "rimessa_max", static_cast<double>(rimessa.size()));
    annota("affari", grande_scritto(attiva().tipo->modello.nome) + " DA " + a.chi->nome + ", $" + std::to_string(dollari));
    return Conto::fatto;
}

Conto Partita::chiama_amico(const Annuncio& a) {
    Trattativa& t = tratta(a);
    if (t.amico != -1) return Conto::gia_cosi;
    if (!paga(economia().amico)) return Conto::pochi_soldi;
    t.amico = -2, conta("amico");               // -2: è venuto e non ha trovato altro
    for (int i = 0; i < static_cast<int>(a.segni.size()); ++i)
        if (!a.segni[static_cast<std::size_t>(i)].difetto.empty() && std::find(t.segnati.begin(), t.segnati.end(), i) == t.segnati.end()) {
            t.amico = i, t.segnati.push_back(i), t.viste |= 1 << static_cast<int>(a.segni[static_cast<std::size_t>(i)].zona);
            break;
        }
    return Conto::fatto;
}

Conto Partita::prendi_attrezzo(const std::string& id) {
    const auto q = std::find_if(ATTREZZI.begin(), ATTREZZI.end(), [&](const Attrezzo& a) { return id == a.id; });
    if (q == ATTREZZI.end()) return Conto::non_va;
    if (ha(id)) return Conto::gia_cosi;
    if (!paga(q->prezzo)) return Conto::pochi_soldi;
    attrezzi.push_back(id), conta("attrezzi");
    return Conto::fatto;
}

Conto Partita::revisione() {
    if (!paga(economia().revisione)) return Conto::pochi_soldi;
    int trovati = 0;
    for (Guasto& g : attiva().guasti) trovati += !g.noto, g.noto = true;
    conta("revisioni"), conta("difetti_scoperti", trovati), conta("spesa_officina", economia().revisione), annota("officina", trovati ? "REVISIONE: " + std::to_string(trovati) + (trovati == 1 ? " DIFETTO" : " DIFETTI") : std::string("REVISIONE: TUTTO IN ORDINE"));
    return Conto::fatto;
}

Conto Partita::aggiusta(const std::string& id) {
    Esemplare& e = attiva();
    const auto g = std::find_if(e.guasti.begin(), e.guasti.end(), [&](const Guasto& x) { return x.id == id && x.noto; });
    const Difetto* d = Usato::di(e.tipo->id).trova(id);
    if (g == e.guasti.end() || !d) return Conto::gia_cosi;
    if (!paga(d->costo)) return Conto::pochi_soldi;
    e.guasti.erase(g);
    if (id == "contachilometri") e.km += e.scalati, e.scalati = 0;   // da adesso segna i chilometri veri
    e.storia.push_back({giorno, "Riparata: " + d->nome + ", $" + std::to_string(d->costo) + "."});
    conta("difetti_riparati"), conta("spesa_officina", d->costo), annota("officina", d->nome + " A POSTO, $" + std::to_string(d->costo));
    return Conto::fatto;
}

Conto Partita::metti_in_vendita(std::size_t quale, int dollari, bool dichiara) {
    Vendita& v = rimessa.at(quale).vendita;
    if (dollari <= 0) {
        if (v.chiede <= 0) return Conto::gia_cosi;
        v = {};
        return Conto::fatto;
    }
    if (v.chiede <= 0) {
        if (!paga(economia().inserzione)) return Conto::pochi_soldi;
        conta("inserzioni");
    }
    v.chiede = dollari, v.dichiara = dichiara;
    return Conto::fatto;
}

bool Partita::vendi(std::size_t quale, bool al_lotto) {
    if (rimessa.size() < 2 || quale >= rimessa.size()) return false;
    const Esemplare& e = rimessa[quale];
    if (!al_lotto && e.vendita.chi.empty()) return false;
    const int noti = e.guasti_noti(), prezzo = al_lotto ? static_cast<int>(std::lround(valore(e) * economia().al_lotto)) : e.vendita.offerta;
    if (!al_lotto && noti > 0) {
        if (e.vendita.dichiara) fama = std::min(3, fama + 1), conta("vendite_oneste");
        else {                                  // tre volte su cinque se ne accorge, e torna
            std::mt19937_64 caso_(seme + static_cast<std::uint64_t>(giorno) * 7 + quale);
            int costi = 0;
            for (const Guasto& g : e.guasti) if (g.noto) if (const Difetto* d = Usato::di(e.tipo->id).trova(g.id)) costi += d->costo;
            conta("vendite_furbe");
            if (caso_() % 5 < 3) ritorni.push_back({giorno + 2 + static_cast<int>(caso_() % 5), costi, "TORNA " + e.vendita.chi + ": NON AVEVI DETTO TUTTO"});
        }
    }
    cassa += prezzo, diario.primato("", "cassa_max", cassa);
    diario.conta(e.tipo->id, "vendute"), diario.conta(e.tipo->id, "incasso_auto", prezzo);
    if (e.pagata > 0 && prezzo > e.pagata) diario.conta(e.tipo->id, "guadagno_auto", prezzo - e.pagata), diario.primato(e.tipo->id, "guadagno_max", prezzo - e.pagata);
    annota("affari", grande_scritto(e.tipo->modello.nome) + (al_lotto ? " AL LOTTO, $" : " A " + e.vendita.chi + ", $") + std::to_string(prezzo));
    rimessa.erase(rimessa.begin() + static_cast<std::ptrdiff_t>(quale));
    if (scelta > quale || scelta >= rimessa.size()) scelta = scelta > 0 ? scelta - 1 : 0;
    return true;
}

Conto Partita::vernicia(const std::string& colore) {
    if (attiva().colore == colore) return Conto::gia_cosi;
    if (!paga(economia().verniciatura)) return Conto::pochi_soldi;
    attiva().colore = colore, conta("verniciature"), conta("spesa_stile", economia().verniciatura), conta("tinta:" + attiva().tipo->id + ":" + colore);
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
    return static_cast<int>(std::ceil(entra / GALLONE * economia().al_gallone - 1e-9));
}

int Partita::prezzo_miscela() const {
    const Esemplare& e = attiva();
    return static_cast<int>(std::ceil(std::max(0.0, e.scheda(e.montati).liquidi.miscela - e.miscela) * economia().al_litro_miscela - 1e-9));
}

Conto Partita::rabbocca() {
    Esemplare& e = attiva();
    const double pieno = e.scheda(e.montati).liquidi.miscela;
    if (pieno - e.miscela < 0.02) return Conto::gia_cosi;
    const int costa = prezzo_miscela();
    if (!paga(costa)) return Conto::pochi_soldi;
    e.miscela = pieno, conta("spesa_benzina", costa);
    return Conto::fatto;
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
    for (const std::string& d : attiva().scopri()) novita.push_back("È VENUTO FUORI UN DIFETTO: " + d), conta("difetti_scoperti"), annota("officina", "DIFETTO: " + d);
}

bool Partita::cronometro(double tempo, double kmh) {
    Esemplare& e = attiva();
    if (const double prima = e.primato(diario.a_parte).s; tempo <= 0 || (prima > 0 && tempo >= prima)) return false;
    if (!diario.a_parte.empty()) return e.a_parte[diario.a_parte] = {tempo, kmh}, true;
    e.record = tempo, e.record_kmh = kmh;
    return true;
}

Incasso Partita::corsa(const std::string& rivale, int borsa, int posta, bool vinta, double tempo, double kmh) {
    Incasso i;
    i.record = cronometro(tempo, kmh), i.prima_volta = vinta && !battuto(rivale);
    i.borsa = i.prima_volta ? economia().borsa(borsa) : vinta ? economia().borsa(borsa) / 4 : tempo > 0 ? economia().presenza : 0;
    i.posta = vinta ? posta : -std::min(posta, cassa);
    if (i.prima_volta) battuti.push_back(rivale);
    ++(vinta ? vinte : perse), cassa += i.totale();
    conta(vinta ? "vinte" : "perse"), conta(vinta ? "vinte:" + rivale : "perse:" + rivale), conta("incassi", std::max(0, i.totale()));
    if (vinta) ++serie, diario.primato("", "serie_max", serie);
    else serie = 0;
    diario.primato("", "cassa_max", cassa), passa_giorno();
    return i;
}

Incasso Partita::corsa_su(const std::string& luogo, const std::string& rivale, int colletta, int posta, bool vinta, bool arrivata) {
    Incasso i;
    i.prima_volta = vinta && diario.di("", luogo + "_vinte:" + rivale) == 0;
    i.borsa = i.prima_volta ? economia().borsa(colletta) : vinta ? economia().borsa(colletta) / 4 : arrivata ? economia().presenza : 0;
    i.posta = vinta ? posta : -std::min(posta, cassa);
    cassa += i.totale();
    conta(vinta ? luogo + "_vinte" : luogo + "_perse"), conta((vinta ? luogo + "_vinte:" : luogo + "_perse:") + rivale), conta("incassi", std::max(0, i.totale()));
    double& di_fila = diario.conti[luogo + "_vinte_fila"];
    di_fila = vinta ? di_fila + 1 : 0;
    diario.primato("", luogo + "_serie_max", di_fila), diario.primato("", "cassa_max", cassa), passa_giorno();
    return i;
}

void Partita::passa_libretto(const std::string& rivale, Esemplare sua, bool vinta) {
    if (!vinta && rimessa.size() < 2) throw std::logic_error("non si mette in palio l'ultima auto");
    Libretti& l = libretti[rivale];
    if (vinta) {
        if (l.presi.empty()) l.ceduto = true;
        else l.presi.pop_back();
        sua.storia.push_back({giorno, "Vinta a " + grande_scritto(rivale) + ", con il libretto sul tavolo."});
        rimessa.push_back(std::move(sua));
        diario.primato("", "rimessa_max", static_cast<double>(rimessa.size()));
        return;
    }
    Esemplare mia = std::move(attiva());
    mia.vendita = {}, mia.guasti.clear(), mia.km += std::exchange(mia.scalati, 0);   // lui la rimette a posto: anche quello che non si vedeva
    mia.ammaccatura = {}, mia.storta = {}, mia.benzina = std::max(mia.benzina, mia.serbatoio() * 0.5);
    std::fill(mia.montati.usura.begin(), mia.montati.usura.end(), 0.0);
    l.presi.push_back(std::move(mia)), rimessa.erase(rimessa.begin() + static_cast<std::ptrdiff_t>(scelta)), scelta = 0;
}

void Partita::al_volante(const std::string& id) {
    const auto e = std::find_if(rimessa.begin(), rimessa.end(), [&](const Esemplare& x) { return x.tipo->id == id; });
    scelta = static_cast<std::size_t>(e - rimessa.begin());
    if (e == rimessa.end()) rimessa.push_back(Esemplare::nuovo(id));
}

}  // namespace octane
