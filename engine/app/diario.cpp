#include "diario.hpp"

#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <ostream>
#include <stdexcept>

#include "toml.hpp"
#include "file_sicuro.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {
bool finisce(const std::string& s, const char* con) { const std::string c = con; return s.size() >= c.size() && s.compare(s.size() - c.size(), c.size(), c) == 0; }
constexpr const char* GRADI[] = {"bronzo", "argento", "oro", "platino"};
}  // namespace

// ---------------------------------------------------------------- gli obiettivi

Obiettivi Obiettivi::carica(const std::string& percorso) {
    std::string dove;
    try {
        const toml::table t = toml::parse_file(dato(percorso));
        Obiettivi o;
        if (const auto* a = t["categoria"].as_array())
            for (const auto& e : *a) o.categorie.emplace_back((*e.as_table())["id"].value_or(std::string{}), (*e.as_table())["nome"].value_or(std::string{}));
        const auto nota = [&](const std::string& c) { return std::any_of(o.categorie.begin(), o.categorie.end(), [&](const auto& x) { return x.first == c; }); };
        const auto metti = [&](Obiettivo x) {
            dove = x.id;
            if (x.id.empty() || x.nome.empty() || x.testo.empty() || x.conta.empty()) throw std::runtime_error("mancano id, nome, testo o conta");
            if (!(x.soglia > 0)) throw std::runtime_error("la soglia dev'essere maggiore di zero");   // a zero sarebbe già preso, appena si comincia
            if (x.conta.compare(0, 8, "modelli:") == 0) {        // modelli:<conto>:<almeno>, con un numero in fondo
                const auto due = x.conta.rfind(':');
                char* fine = nullptr;
                const std::string almeno = x.conta.substr(due + 1);
                const double n = std::strtod(almeno.c_str(), &fine);
                if (due < 9 || almeno.empty() || *fine || !(n > 0) || !std::isfinite(n)) throw std::runtime_error("conta: «" + x.conta + "» si scrive modelli:conto:quanto, per esempio modelli:km:100");
            }
            if (!nota(x.categoria)) throw std::runtime_error("categoria sconosciuta «" + x.categoria + "»");
            if (o.trova(x.id)) throw std::runtime_error("due obiettivi con lo stesso id");
            o.tutti.push_back(std::move(x));
        };
        if (const auto* a = t["serie"].as_array())
            for (const auto& e : *a) {
                const auto& q = *e.as_table();
                const std::string id = dove = q["id"].value_or(std::string{}), testo = q["testo"].value_or(std::string{});
                const auto *nomi = q["nomi"].as_array(), *soglie = q["soglie"].as_array();
                if (!nomi || !soglie || nomi->size() != 4 || soglie->size() != 4 || testo.find("{n}") == std::string::npos) throw std::runtime_error("una serie vuole quattro nomi, quattro soglie e un testo con {n}");
                const bool sotto = q["sotto"].value_or(false);
                for (std::size_t i = 0; i < 4; ++i) {
                    const double s = (*soglie)[i].value_or(0.0), prima = i ? (*soglie)[i - 1].value_or(0.0) : s;
                    if (s <= 0 || (i && (sotto ? s >= prima : s <= prima))) throw std::runtime_error("le soglie devono farsi sempre più difficili");
                    char n[24];
                    std::snprintf(n, sizeof n, std::floor(s) == s ? "%.0f" : "%.1f", s);
                    std::string frase = testo, numero = n;
                    std::replace(numero.begin(), numero.end(), '.', ',');
                    if (const auto v = numero.find(','); v == std::string::npos) for (int k = static_cast<int>(numero.size()) - 3; k > 0; k -= 3) numero.insert(static_cast<std::size_t>(k), ".");
                    const std::string uno = q["uno"].value_or(std::string{});   // il testo al singolare, se la prima soglia è uno
                    if (s == 1 && !uno.empty()) frase = uno;
                    else frase.replace(frase.find("{n}"), 3, numero);
                    metti({id + "_" + GRADI[i], (*nomi)[i].value_or(std::string{}), frase, q["categoria"].value_or(std::string{}), q["conta"].value_or(std::string{}), static_cast<int>(i), s, sotto, false, id});
                }
            }
        if (const auto* a = t["impresa"].as_array())
            for (const auto& e : *a) {
                const auto& q = *e.as_table();
                metti({q["id"].value_or(std::string{}), q["nome"].value_or(std::string{}), q["testo"].value_or(std::string{}), q["categoria"].value_or(std::string("imprese")), q["conta"].value_or(std::string{}), 4, q["soglia"].value_or(1.0), q["sotto"].value_or(false), q["segreta"].value_or(false), ""});
            }
        std::stable_sort(o.tutti.begin(), o.tutti.end(), [&](const Obiettivo& x, const Obiettivo& y) {
            const auto posto = [&](const Obiettivo& q) { return std::find_if(o.categorie.begin(), o.categorie.end(), [&](const auto& c) { return c.first == q.categoria; }) - o.categorie.begin(); };
            return posto(x) < posto(y);
        });
        return o;
    } catch (const std::exception& e) {
        throw std::runtime_error(percorso + (dove.empty() ? "" : ", «" + dove + "»") + ": " + e.what());
    }
}

const Obiettivi& Obiettivi::del_gioco() {
    return letto<Obiettivi>([] { return carica(std::string(OCTANE_DATI) + "/obiettivi.toml"); });
}

const Obiettivo* Obiettivi::trova(const std::string& id) const {
    const auto q = std::find_if(tutti.begin(), tutti.end(), [&](const Obiettivo& x) { return x.id == id; });
    return q == tutti.end() ? nullptr : &*q;
}

// ---------------------------------------------------------------- i conti

void Diario::conta(const std::string& modello, const std::string& chiave, double quanto) {
    if (finisce(chiave, "_max") || finisce(chiave, "_min")) { primato(modello, chiave, quanto); return; }
    if (!std::isfinite(quanto) || quanto == 0) return;
    conti[chiave] += quanto;
    if (!modello.empty()) conti[modello + "|" + chiave] += quanto;
}

bool Diario::primato(const std::string& modello, const std::string& chiave, double v) {
    if (!std::isfinite(v) || v <= 0) return false;
    const bool basso = finisce(chiave, "_min");
    if (!a_parte.empty() && da_confrontare(chiave)) {
        double& ora = conti["~" + a_parte + " " + modello + "/" + chiave];   // con la barra, i conti per modello non la vedono
        if (ora > 0 && (basso ? v >= ora : v <= ora)) return false;
        ora = v;
        return true;
    }
    const auto batte = [&](const std::string& k) {
        double& ora = conti[k];
        if (ora > 0 && (basso ? v >= ora : v <= ora)) return false;
        ora = v;
        return true;
    };
    if (!modello.empty()) batte(modello + "|" + chiave);
    return batte(chiave);
}

void Diario::annota(int giorno, const std::string& tipo, const std::string& testo) {
    note.push_back({giorno, tipo, testo});
    if (note.size() > NOTE) note.erase(note.begin(), note.begin() + static_cast<std::ptrdiff_t>(note.size() - NOTE));
}

bool Diario::da_confrontare(const std::string& chiave) {
    static constexpr const char* NO[] = {"cassa_max", "auto_max", "borsa_max", "guadagno_max", "modifiche_max", "stile_max", "banco_cv_max", "uscita_max"};
    return !finisce(chiave, "serie_max") && std::none_of(std::begin(NO), std::end(NO), [&](const char* k) { return chiave == k; });
}

double Diario::di(const std::string& modello, const std::string& chiave) const {
    if (!a_parte.empty() && (finisce(chiave, "_min") || finisce(chiave, "_max")) && da_confrontare(chiave)) {
        const auto p = conti.find("~" + a_parte + " " + modello + "/" + chiave);
        return p == conti.end() ? 0.0 : p->second;
    }
    const auto q = conti.find(modello.empty() ? chiave : modello + "|" + chiave);
    return q == conti.end() ? 0.0 : q->second;
}

double Diario::quanto(const std::string& e) const {
    if (!e.empty() && e.back() == '*') {        // quante chiavi del totale cominciano così
        const std::string inizio = e.substr(0, e.size() - 1);
        double n = 0;
        for (auto q = conti.lower_bound(inizio); q != conti.end() && q->first.compare(0, inizio.size(), inizio) == 0; ++q) n += q->second > 0;
        return n;
    }
    if (e.compare(0, 8, "modelli:") == 0) {     // modelli:<conto>:<almeno>
        const auto due = e.rfind(':');
        const std::string coda = "|" + e.substr(8, due - 8);
        const double almeno = std::stod(e.substr(due + 1));
        return static_cast<double>(std::count_if(conti.begin(), conti.end(), [&](const auto& c) { return finisce(c.first, coda.c_str()) && c.second >= almeno; }));
    }
    return di("", e);
}

double Diario::avanzamento(const Obiettivo& o) const {
    if (raggiunto(o.id)) return 1;
    const double q = quanto(o.conta);
    if (o.sotto) return q <= 0 ? 0 : q <= o.soglia ? 1 : std::clamp(o.soglia / q, 0.0, 0.99);
    return std::clamp(q / o.soglia, 0.0, 1.0);
}

std::vector<const Obiettivo*> Diario::controlla(int giorno, const Obiettivi& o) {
    std::vector<const Obiettivo*> nuovi;
    for (int giro = 0; giro < 2; ++giro) {      // al secondo giro quelli che contano gli altri obiettivi
        for (const Obiettivo& x : o.tutti) {
            if (raggiunto(x.id) || avanzamento(x) < 1) continue;
            sbloccati[x.id] = giorno, nuovi.push_back(&x);
            conta("", "obiettivi"), conta("", std::string("obiettivi_") + (x.grado < 4 ? GRADI[x.grado] : "imprese"));
        }
    }
    return nuovi;
}

void Diario::scrivi(std::ostream& o) const {
    o << "\n[diario]\nnote = [";
    for (std::size_t i = 0; i < note.size(); ++i) o << (i ? ",\n    " : "\n    ") << '[' << note[i].giorno << ", " << fra_virgolette(note[i].tipo) << ", " << fra_virgolette(note[i].testo) << ']';
    o << "]\n\n[diario.conti]\n";
    for (const auto& [k, v] : conti) o << fra_virgolette(k) << " = " << std::fixed << v << std::defaultfloat << '\n';
    o << "\n[diario.obiettivi]\n";
    for (const auto& [k, g] : sbloccati) o << fra_virgolette(k) << " = " << g << '\n';
}

}  // namespace octane
