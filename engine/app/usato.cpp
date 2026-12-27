#include "usato.hpp"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <numeric>
#include <stdexcept>

#include "scritte.hpp"
#include "toml.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {

const std::string DATI = OCTANE_DATI;
constexpr const char* NOMI_ZONE[] = {"fuori", "cofano", "sotto", "dentro", "prova"};
constexpr int PER_EDIZIONE = 4, INDIETRO = 3;   // auto nuove a ogni uscita; quante uscite indietro può restare un annuncio
constexpr std::size_t PER_ZONA = 5;             // più segni di così non stanno sul taccuino

std::uint64_t mescola(std::uint64_t x) {        // splitmix64
    x += 0x9e3779b97f4a7c15ull;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ull, x = (x ^ (x >> 27)) * 0x94d049bb133111ebull;
    return x ^ (x >> 31);
}
std::uint64_t impronta(const std::string& s) {
    std::uint64_t h = 1469598103934665603ull;
    for (const char c : s) h = (h ^ static_cast<unsigned char>(c)) * 1099511628211ull;
    return h;
}
class Dado {                                    // sempre gli stessi numeri per la stessa partita e lo stesso annuncio
public:
    Dado(std::uint64_t seme, std::uint64_t a, std::uint64_t b = 0) : s_(mescola(seme ^ mescola(a * 0x100000001b3ull + b))) {}
    double fra(double da, double a) { return da + (a - da) * static_cast<double>(tira() >> 11) / 9007199254740992.0; }
    std::size_t uno(std::size_t n) { return static_cast<std::size_t>(tira() % n); }
    template <class T> void mischia(std::vector<T>& v) { for (std::size_t i = v.size(); i > 1; --i) std::swap(v[i - 1], v[uno(i)]); }
private:
    std::uint64_t tira() { return s_ = mescola(s_); }
    std::uint64_t s_;
};

int tondo(double dollari) {                     // come si scrive un prezzo su un cartello
    const double passo = dollari >= 1000 ? 25 : 5;
    return static_cast<int>(std::max(passo, std::round(dollari / passo) * passo));
}

template <class Q> std::string parola(const Q& q, const char* k, const std::string& dove) {
    const auto s = q[k].template value<std::string>();
    if (!s || s->empty()) throw std::runtime_error(dove + ": manca " + k);
    return *s;
}

Zona zona(const std::string& s, const std::string& dove) {
    for (int i = 0; i < ZONE; ++i) if (s == NOMI_ZONE[i]) return static_cast<Zona>(i);
    throw std::runtime_error(dove + ": zona sconosciuta «" + s + "»");
}

template <class F> void ogni(const toml::table& t, const char* k, F f) {
    if (const auto* a = t[k].as_array()) for (const auto& n : *a) if (const auto* q = n.as_table()) f(*q);
}

Usato leggi(const std::string& percorso) {
    Usato u;
    const toml::table t = toml::parse_file(dato(percorso));
    ogni(t, "difetto", [&](const toml::table& q) {
        Difetto d;
        d.id = parola(q, "id", percorso);
        const std::string dove = percorso + ", difetto «" + d.id + "»";
        d.nome = parola(q, "nome", dove), d.segno = parola(q, "segno", dove), d.testo = parola(q, "testo", dove), d.zona = zona(parola(q, "zona", dove), dove);
        d.attrezzo = q["attrezzo"].value_or(std::string{}), d.costo = q["costo"].value_or(0);
        if (d.costo <= 0) throw std::runtime_error(dove + ": manca il costo");
        if (!d.attrezzo.empty() && std::none_of(ATTREZZI.begin(), ATTREZZI.end(), [&](const Attrezzo& a) { return d.attrezzo == a.id; })) throw std::runtime_error(dove + ": attrezzo sconosciuto «" + d.attrezzo + "»");
        try {
            if (const auto* c = q["cambia"].as_array()) for (const auto& r : *c) d.cambia.push_back(leggi_guasto(r.value_or(std::string{})));
        } catch (const std::exception& e) { throw std::runtime_error(dove + ": " + e.what()); }
        u.difetti.push_back(std::move(d));
    });
    ogni(t, "normale", [&](const toml::table& q) { u.normali.push_back({zona(parola(q, "zona", percorso), percorso), parola(q, "segno", percorso), parola(q, "testo", percorso)}); });
    ogni(t, "annuncio", [&](const toml::table& q) {
        Proposta p;
        p.chi = parola(q, "chi", percorso);
        const std::string dove = percorso + ", annuncio di «" + p.chi + "»";
        p.testo = parola(q, "testo", dove), p.storia = parola(q, "storia", dove), p.colore = q["colore"].value_or(std::string{}), p.prezzo = q["prezzo"].value_or(0);
        Venditore::di(p.chi);
        for (std::size_t i = 0; i < 2; ++i) p.stato[i] = std::clamp(q["stato"][i].value_or(static_cast<double>(i)), 0.0, 1.0);
        for (const auto& [chiave, mappa] : {std::pair{"pezzi", &p.pezzi}, std::pair{"stile", &p.stile}})
            if (const auto* m = q[chiave].as_table()) for (const auto& [k, v] : *m) (*mappa)[std::string(k.str())] = v.value_or(std::string{});
        u.proposte.push_back(std::move(p));
    });
    if (const auto* f = t["fascia"].as_array()) {
        u.fascia = {(*f)[0].value_or(0), (*f)[1].value_or(0)};
        if (u.fascia[0] <= 0 || u.fascia[1] <= u.fascia[0]) throw std::runtime_error(percorso + ": fascia sbagliata");
    }
    u.rarita = std::clamp(t["rarita"].value_or(0), 0, 5);
    if (const auto* k = t["km"].as_array()) u.km = {(*k)[0].value_or(0.0), (*k)[1].value_or(0.0)};
    if (u.km[1] <= u.km[0]) throw std::runtime_error(percorso + ": chilometri sbagliati");
    return u;
}

const Usato& comuni() {
    return letto<Usato>([] { return leggi(DATI + "/usato/comuni.toml"); });
}

// Veste l'auto come dice l'annuncio. Un nome sbagliato si scopre qui, e una prova li passa tutti
Esemplare vesti(const std::string& modello, const Proposta& p, Dado& d) {
    Esemplare e = Esemplare::nuovo(modello);
    const Catalogo& c = e.tipo->catalogo;
    const std::string dove = modello + ", annuncio di «" + p.chi + "»";
    const auto& colori = e.tipo->modello.colori;
    if (!p.colore.empty()) {
        if (std::none_of(colori.begin(), colori.end(), [&](const auto& x) { return x.first == p.colore; })) throw std::runtime_error(dove + ": colore sconosciuto «" + p.colore + "»");
        e.colore = p.colore;
    } else e.colore = colori[d.uno(std::max<std::size_t>(1, colori.size() * 2 / 3))].first;   // gli ultimi non sono quelli del listino
    for (const auto& [k, nome] : p.pezzi) {
        const int i = c.trova(k), s = i < 0 ? -1 : c.pezzi[static_cast<std::size_t>(i)].trova(nome);
        if (s < 0) throw std::runtime_error(dove + ": pezzo sconosciuto " + k + " = " + nome);
        e.montati[static_cast<std::size_t>(i)] = s, e.scorte[static_cast<std::size_t>(i)][static_cast<std::size_t>(s)] = true;
    }
    for (std::size_t i = 0; i < c.pezzi.size(); ++i)
        if (const std::string m = c.manca(c.pezzi[i].scelte[static_cast<std::size_t>(e.montati[i])].vuole, e.montati); !m.empty()) throw std::runtime_error(dove + ": " + c.pezzi[i].nome + " vuole " + m);
    for (const auto& [k, nome] : p.stile) {
        const int i = c.trova_stile(k), s = i < 0 ? -1 : c.stili[static_cast<std::size_t>(i)].trova(nome);
        if (s < 0) throw std::runtime_error(dove + ": stile sconosciuto " + k + " = " + nome);
        e.stile[static_cast<std::size_t>(i)] = s, e.pagati[static_cast<std::size_t>(i)][static_cast<std::size_t>(s)] = true;
    }
    return e;
}

double costo_guasti(const Esemplare& e, bool tutto) {
    double q = 0;
    for (const Guasto& g : e.guasti) if (tutto || g.noto) if (const Difetto* d = Usato::di(e.tipo->id).trova(g.id)) q += d->costo;
    return q;
}

Annuncio componi(std::uint64_t seme, int ed, int posto, const std::string& modello, const Proposta& p) {
    Dado d(seme, static_cast<std::uint64_t>(ed) * 16 + static_cast<std::uint64_t>(posto), 7);
    const Usato& u = Usato::di(modello);
    Annuncio a;
    a.chiave = std::to_string(ed) + "." + std::to_string(posto) + "." + modello, a.chi = &Venditore::di(p.chi), a.testo = p.testo, a.storia = p.storia;
    a.esce = primo_giorno(ed), a.scade = a.esce + 3 + static_cast<int>(d.uno(6));
    Esemplare& e = a.auto_ = vesti(modello, p, d);
    const double s = d.fra(p.stato[0], p.stato[1]), male = 1 - s;
    for (double& x : e.montati.usura) x = std::round(std::clamp(male * d.fra(0.5, 1.3), 0.0, 0.97) * 1e4) / 1e4;   // quattro cifre: tante ne tiene il salvataggio
    e.km = std::round(u.km[0] + (u.km[1] - u.km[0]) * std::clamp(male + d.fra(-0.1, 0.1), 0.0, 1.0));
    e.benzina = std::round(d.fra(3, 0.4 * e.serbatoio()));
    for (double& x : e.ammaccatura) if (d.fra(0, 1) < male * 0.45) x = 0.01 + 0.05 * male * d.fra(0.3, 1);
    // i difetti: tanti quanto è messa male, uno su cinque di quelli che capitano a tutte
    std::vector<const Difetto*> suoi, altri;
    for (const Difetto& x : u.difetti) suoi.push_back(&x);
    for (const Difetto& x : comuni().difetti) altri.push_back(&x);
    d.mischia(suoi), d.mischia(altri);
    std::array<std::vector<Indizio>, ZONE> per_zona;
    for (int quanti = std::min(5, static_cast<int>(male * 6 + d.fra(0, 1.2))); quanti > 0; --quanti) {
        auto& da = altri.empty() || (!suoi.empty() && d.fra(0, 1) > 0.2) ? suoi : altri;
        if (da.empty()) break;
        const Difetto& x = *da.back();
        da.pop_back();
        e.guasti.push_back({x.id, false, e.km + d.fra(3, 45)});
        per_zona[static_cast<std::size_t>(x.zona)].push_back({x.zona, x.segno, x.testo, x.id});
        if (x.id == "contachilometri") e.scalati = std::round(e.km * d.fra(0.35, 0.6)), e.km -= e.scalati, e.guasti.back().si_scopre -= e.scalati;
    }
    // e le stranezze, in ogni zona: dove ce n'è una sola non dev'essere per forza quella buona
    std::vector<const Stranezza*> strane, solite;
    for (const Stranezza& x : u.normali) strane.push_back(&x);
    for (const Stranezza& x : comuni().normali) solite.push_back(&x);
    d.mischia(strane), d.mischia(solite);
    strane.insert(strane.end(), solite.begin(), solite.end());   // prima quelle sue
    for (std::size_t z = 0; z < per_zona.size(); ++z) {
        std::size_t vuole = std::max(1 + d.uno(2), per_zona[z].size() < 2 ? 2 - per_zona[z].size() : 0);   // almeno due segni in ogni zona
        for (const Stranezza* x : strane)
            if (static_cast<std::size_t>(x->zona) == z && vuole > 0 && per_zona[z].size() < PER_ZONA) per_zona[z].push_back({x->zona, x->segno, x->testo, ""}), --vuole;
        d.mischia(per_zona[z]);
        a.segni.insert(a.segni.end(), per_zona[z].begin(), per_zona[z].end());
    }
    // il prezzo: quello che chi vende crede che valga, sbagliando tanto più quanto meno se ne intende
    const Venditore& v = *a.chi;
    double crede = valore(e) * (1 + d.fra(-1, 1) * (1 - v.occhio) * 0.3);
    if (v.onesta * v.occhio > 0.7) crede -= 0.6 * costo_guasti(e, true);   // chi se ne intende ed è onesto lo ha già tolto
    a.prezzo = p.prezzo > 0 ? p.prezzo : tondo(std::max(0.6 * u.fascia[0], crede * v.ricarico));
    a.minimo = tondo(a.prezzo * (1 - v.margine * d.fra(0.7, 1.0)));
    return a;
}

struct Posto { std::string modello, chi; std::size_t proposta; };
// Quali auto escono in un'edizione: le comuni spesso, le rare di rado, e nessuna che fosse nelle due edizioni prima
std::vector<Posto> impagina(std::uint64_t seme, int ed, const std::vector<Posto>& prima) {
    std::vector<std::string> v = Usato::modelli(), fuori;
    for (const Posto& q : prima) fuori.push_back(q.modello);
    if (v.size() >= fuori.size() + PER_EDIZIONE) std::erase_if(v, [&](const std::string& m) { return std::find(fuori.begin(), fuori.end(), m) != fuori.end(); });
    Dado d(seme, static_cast<std::uint64_t>(ed), 3);
    std::vector<Posto> p;
    while (p.size() < PER_EDIZIONE && !v.empty()) {
        double somma = 0;
        for (const auto& m : v) somma += std::pow(Usato::di(m).rarita, -1.4);
        double x = d.fra(0, somma);
        std::size_t i = 0;
        while (i + 1 < v.size() && (x -= std::pow(Usato::di(v[i]).rarita, -1.4)) > 0) ++i;
        const auto& chi = Usato::di(v[i]).proposte;
        const std::size_t n = chi.size(), da = static_cast<std::size_t>((mescola(seme ^ impronta(v[i])) + static_cast<std::uint64_t>(ed)) % n);   // un'edizione dopo l'altra cambia chi vende
        std::size_t scelta = da, meno = 99;     // e fra chi la vende si preferisce chi compare meno: un giornale pieno dello stesso nome sembra finto
        for (std::size_t k = 0; k < n; ++k) {
            const std::string& nome = chi[(da + k) % n].chi;
            std::size_t volte = 0;
            for (const std::vector<Posto>* w : {&prima, static_cast<const std::vector<Posto>*>(&p)}) for (const Posto& q : *w) volte += q.chi == nome;
            if (volte < meno) meno = volte, scelta = (da + k) % n;
        }
        p.push_back({v[i], chi[scelta].chi, scelta});
        v.erase(v.begin() + static_cast<std::ptrdiff_t>(i));
    }
    return p;
}

std::string con_prezzo(std::string s, int dollari) {
    if (const auto p = s.find("{n}"); p != std::string::npos) s.replace(p, 3, "$" + std::to_string(dollari));
    return s;
}

}  // namespace

const Difetto* Usato::trova(const std::string& id) const {
    for (const auto* v : {&difetti, &comuni().difetti}) for (const Difetto& d : *v) if (d.id == id) return &d;
    return nullptr;
}

const Usato& Usato::di(const std::string& modello) {
    static std::map<std::string, Usato> letti;                    // con il giro degli strati nel nome: cambiando le mod si rilegge
    const std::string chiave = std::to_string(giro_dati()) + " " + modello;
    if (const auto q = letti.find(chiave); q != letti.end()) return q->second;
    const std::string p = DATI + "/usato/" + modello + ".toml";
    return letti[chiave] = c_e_dato(p) ? leggi(p) : Usato{};   // un'auto senza il suo file (una mod) si guida lo stesso, ma nessuno la vende
}

const std::vector<std::string>& Usato::modelli() {
    return letto<std::vector<std::string>>([] {
        std::vector<std::string> r;
        for (const std::string& f : elenco_dati(DATI + "/usato", ".toml")) {
            const std::string id = std::filesystem::path(f).stem().string();
            if (id != "comuni" && c_e_dato(DATI + "/officina/" + id + ".toml") && di(id).rarita > 0 && !di(id).proposte.empty()) r.push_back(id);
        }
        std::sort(r.begin(), r.end());
        return r;
    });
}

const std::vector<Venditore>& Venditore::tutti() {
    return letto<std::vector<Venditore>>([] {
        const std::string percorso = DATI + "/venditori.toml";
        const toml::table t = toml::parse_file(dato(percorso));
        std::vector<Venditore> r;
        ogni(t, "venditore", [&](const toml::table& q) {
            Venditore x;
            x.id = parola(q, "id", percorso);
            const std::string dove = percorso + ", «" + x.id + "»";
            const auto numero = [&](const char* k, double da, double a) {
                const auto n = q[k].value<double>();
                if (!n || !(*n >= da && *n <= a)) throw std::runtime_error(dove + ": " + k + " fuori misura");
                return *n;
            };
            x.nome = parola(q, "nome", dove), x.luogo = parola(q, "luogo", dove);
            x.ricarico = numero("ricarico", 0.7, 2), x.margine = numero("margine", 0, 0.5), x.occhio = numero("occhio", 0, 1), x.onesta = numero("onesta", 0, 1), x.fretta = numero("fretta", 0, 0.1);
            x.permuta = numero("permuta", 0, 1), x.pazienza = static_cast<int>(numero("pazienza", 1, 12));
            x.basso = parola(q, "basso", dove), x.contro = parola(q, "contro", dove), x.affare = parola(q, "affare", dove), x.basta = parola(q, "basta", dove);
            x.ammette = parola(q, "ammette", dove), x.spiega = parola(q, "spiega", dove), x.niente_permuta = parola(q, "niente_permuta", dove);
            if (const auto* a = q["saluto"].as_array()) for (const auto& n : *a) if (const auto s = n.value<std::string>(); s && !s->empty()) x.saluti.push_back(*s);
            if (x.saluti.empty()) x.saluti.push_back(parola(q, "saluto", dove));   // una frase sola, senza elenco
            r.push_back(std::move(x));
        });
        return r;
    });
}

const Venditore& Venditore::di(const std::string& id) {
    const auto& v = tutti();
    const auto q = std::find_if(v.begin(), v.end(), [&](const Venditore& x) { return x.id == id; });
    if (q == v.end()) throw std::runtime_error("venditore sconosciuto «" + id + "»");
    return *q;
}

// ---------------------------------------------------------------- il giornale

int edizione(int giorno) { const int d = std::max(1, giorno) - 1; return d / 7 * 2 + (d % 7 >= 3 ? 1 : 0); }
int primo_giorno(int ed) { return ed / 2 * 7 + (ed % 2 ? 4 : 1); }
const char* nome_giorno(int giorno) {
    static constexpr const char* N[] = {"LUNEDÌ", "MARTEDÌ", "MERCOLEDÌ", "GIOVEDÌ", "VENERDÌ", "SABATO", "DOMENICA"};
    return N[(std::max(1, giorno) - 1) % 7];
}

std::vector<Annuncio> annunci(std::uint64_t seme, int giorno) {
    std::vector<Annuncio> v;
    const int ora = edizione(giorno);
    std::map<int, std::vector<Posto>> pagine;   // si parte dalla prima: ogni edizione guarda le due prima, e il risultato non dipende dal giorno in cui si legge
    for (int ed = 0; ed <= ora; ++ed) {
        std::vector<Posto> prima;
        for (const int e : {ed - 1, ed - 2}) if (const auto q = pagine.find(e); q != pagine.end()) prima.insert(prima.end(), q->second.begin(), q->second.end());
        pagine[ed] = impagina(seme, ed, prima), pagine.erase(ed - INDIETRO - 1);
    }
    for (int ed = ora; ed >= std::max(0, ora - INDIETRO); --ed) {
        const auto& posti = pagine.at(ed);
        for (std::size_t i = 0; i < posti.size(); ++i) {
            Annuncio a = componi(seme, ed, static_cast<int>(i), posti[i].modello, Usato::di(posti[i].modello).proposte[posti[i].proposta]);
            if (giorno <= a.scade) v.push_back(std::move(a));
        }
    }
    return v;
}

const std::string& saluto(const Annuncio& a) { return a.chi->saluti[mescola(impronta(a.chiave)) % a.chi->saluti.size()]; }

int chiesto_oggi(const Annuncio& a, int giorno) { return std::min(a.prezzo, tondo(a.prezzo * std::pow(1 - a.chi->fretta, std::max(0, giorno - a.esce)))); }   // l'arrotondamento non alza mai il prezzo stampato

int valore(const Esemplare& e, bool tutto) {
    const Usato& u = Usato::di(e.tipo->id);
    const Catalogo& c = e.tipo->catalogo;
    const double consumo = e.montati.usura.empty() ? 0 : std::accumulate(e.montati.usura.begin(), e.montati.usura.end(), 0.0) / static_cast<double>(e.montati.usura.size());
    const bool si_sa = tutto || std::any_of(e.guasti.begin(), e.guasti.end(), [](const Guasto& g) { return g.id == "contachilometri" && g.noto; });
    const double strada = std::clamp((e.km + (si_sa ? e.scalati : 0) - u.km[0]) / (u.km[1] - u.km[0]), 0.0, 1.0);
    double v = u.fascia[0] + (u.fascia[1] - u.fascia[0]) * std::clamp(1 - 0.45 * consumo - 0.55 * strada, 0.0, 1.0);
    for (std::size_t i = 0; i < c.pezzi.size(); ++i) v += 0.45 * c.pezzi[i].scelte[static_cast<std::size_t>(e.montati[i])].prezzo;
    for (std::size_t i = 0; i < c.stili.size(); ++i) v += 0.30 * c.stili[i].scelte[static_cast<std::size_t>(e.stile[i])].prezzo;
    v -= 0.9 * costo_guasti(e, tutto) + 150 * std::accumulate(e.ammaccatura.begin(), e.ammaccatura.end(), 0.0);
    return tondo(std::max(0.3 * u.fascia[0], v));
}

// ---------------------------------------------------------------- la trattativa

Trattativa apri(const Annuncio& a, int giorno, int fama) {
    Trattativa t;
    t.chiede = chiesto_oggi(a, giorno), t.minimo = std::min(t.chiede, tondo(static_cast<double>(a.minimo) * t.chiede / a.prezzo)), t.pazienza = std::max(2, a.chi->pazienza + (fama >= 2 ? 1 : fama <= -2 ? -1 : 0));
    return t;
}

bool nega(const Annuncio& a, int segno) {
    const Indizio& s = a.segni.at(static_cast<std::size_t>(segno));
    return !s.difetto.empty() && a.chi->onesta < 0.7 && Dado(impronta(a.chiave + a.testo), static_cast<std::uint64_t>(segno)).fra(0, 1) < 0.75 - a.chi->onesta;
}

Mossa contesta(const Annuncio& a, Trattativa& t, int segno) {
    const Indizio& s = a.segni.at(static_cast<std::size_t>(segno));
    const Venditore& v = *a.chi;
    Mossa m;
    t.sul_tavolo.push_back(segno);
    if (s.difetto.empty()) {                    // era una stranezza del modello: si impara, ma si fa la figura di chi non se ne intende
        m.dice = v.spiega, m.nota = s.spiega;
        if (--t.pazienza <= 0) t.stato = Trattativa::Stato::rotta, m.esito = Mossa::Esito::basta, m.dice = v.basta;
        return m;
    }
    // chi non è onesto a volte nega: dice che è normale, ma non sa spiegare perché
    if (nega(a, segno)) {
        m.dice = v.spiega, m.nota = "Dice che è normale. Perché, non lo spiega.";
        return m;
    }
    const Difetto* d = Usato::di(a.auto_.tipo->id).trova(s.difetto);
    const double taglio = (d ? d->costo : 0) * (0.45 + 0.55 * v.onesta), fondo = 0.2 * a.prezzo;
    t.minimo = tondo(std::max(fondo, t.minimo - taglio)), t.chiede = std::max(t.minimo, tondo(t.chiede - taglio));
    m.colpo = true, m.dice = v.ammette, m.nota = (d ? d->nome : std::string{}) + ". " + s.spiega;
    return m;
}

Mossa offri(const Annuncio& a, Trattativa& t, int dollari) {
    const Venditore& v = *a.chi;
    Mossa m;
    if (dollari >= t.minimo) {
        t.chiede = std::min(t.chiede, dollari), m.esito = Mossa::Esito::affare, m.dice = v.affare;
        return m;
    }
    const bool offesa = dollari < 0.6 * t.minimo;
    t.pazienza -= offesa ? 2 : 1;
    if (t.pazienza <= 0) {
        t.stato = Trattativa::Stato::rotta, m.esito = Mossa::Esito::basta, m.dice = v.basta;
        return m;
    }
    if (!offesa) t.chiede = std::max(t.minimo, tondo(t.chiede - 0.45 * (t.chiede - t.minimo)));   // si viene incontro, un po' per volta
    m.dice = offesa ? v.basso : con_prezzo(v.contro, t.chiede);
    return m;
}

int permuta(const Annuncio& a, const Esemplare& mia) {
    const int v = valore(mia);
    if (a.chi->permuta <= 0 || (a.chi->luogo == "vetrina" && v < 400)) return 0;
    return tondo(v * a.chi->permuta);
}

}  // namespace octane
