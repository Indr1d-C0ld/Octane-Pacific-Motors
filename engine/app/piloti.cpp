#include "piloti.hpp"

#include <algorithm>
#include <stdexcept>

#include "toml.hpp"
#include "grafica/dati.hpp"

namespace octane {

std::vector<Rivale> carica_piloti(const std::string& percorso) {
    const toml::table t = toml::parse_file(dato(percorso));
    const toml::array* a = t["pilota"].as_array();
    if (!a || a->empty()) throw std::runtime_error(percorso + ": nessun pilota");
    std::vector<Rivale> v;
    for (const auto& n : *a) {
        const toml::table& q = *n.as_table();
        Rivale r;
        const auto testo = [&](const char* k) {
            const auto s = q[k].value<std::string>();
            if (!s || s->empty()) throw std::runtime_error(percorso + ": al pilota «" + r.id + "» manca " + k);
            return *s;
        };
        const auto numero = [&](const char* k, double minimo, double massimo) {
            const auto d = q[k].value<double>();
            if (!d || !(*d >= minimo && *d <= massimo)) throw std::runtime_error(percorso + ": «" + r.id + "», " + k + " deve stare fra " + std::to_string(minimo) + " e " + std::to_string(massimo));
            return *d;
        };
        r.id = testo("id"), r.nome = testo("nome"), r.detto = testo("detto"), r.sfida = testo("sfida"), r.vince = testo("vince"), r.perde = testo("perde");
        const auto esemplare = [&](const toml::table& e, const std::string& modello, const std::string& colore) {
            Esemplare x = Esemplare::nuovo(modello);
            x.colore = colore;
            const auto& colori = x.tipo->modello.colori;
            if (std::none_of(colori.begin(), colori.end(), [&](const auto& c) { return c.first == x.colore; })) throw std::runtime_error(percorso + ": «" + r.id + "», colore sconosciuto " + x.colore);
            if (const auto* p = e["pezzi"].as_table())
                for (const auto& [k, nome] : *p) {
                    const std::string pezzo(k.str());
                    const int i = x.tipo->catalogo.trova(pezzo), s = i < 0 ? -1 : x.tipo->catalogo.pezzi[static_cast<std::size_t>(i)].trova(nome.value_or(std::string{}));
                    if (s < 0) throw std::runtime_error(percorso + ": «" + r.id + "», pezzo sconosciuto " + pezzo + " = " + nome.value_or(std::string{"?"}));
                    x.montati[static_cast<std::size_t>(i)] = s, x.scorte[static_cast<std::size_t>(i)][static_cast<std::size_t>(s)] = true;
                }
            const Catalogo& c = x.tipo->catalogo;
            for (const Pezzo& p : c.pezzi) {    // un rivale rispetta le stesse regole di chi gioca
                const Scelta& s = p.scelte[static_cast<std::size_t>(x.montati[static_cast<std::size_t>(c.trova(p.id))])];
                if (const std::string m = c.manca(s.vuole, x.montati); !m.empty()) throw std::runtime_error(percorso + ": «" + r.id + "», " + s.nome + " vuole " + m);
            }
            if (e["a_punto"].value_or(false)) c.a_punto(x.montati);
            if (const auto* st = e["stile"].as_table())
                for (const auto& [k, nome] : *st) {
                    const int i = c.trova_stile(std::string(k.str())), s = i < 0 ? -1 : c.stili[static_cast<std::size_t>(i)].trova(nome.value_or(std::string{}));
                    if (s < 0) throw std::runtime_error(percorso + ": «" + r.id + "», stile sconosciuto " + std::string(k.str()) + " = " + nome.value_or(std::string{"?"}));
                    x.stile[static_cast<std::size_t>(i)] = s, x.pagati[static_cast<std::size_t>(i)][static_cast<std::size_t>(s)] = true;
                }
            return x;
        };
        r.auto_ = esemplare(q, testo("auto"), testo("colore"));
        const auto* s = q["riserva"].as_table();
        if (!s) throw std::runtime_error(percorso + ": al pilota «" + r.id + "» manca riserva");
        r.riserva = esemplare(*s, (*s)["auto"].value_or(std::string{}), (*s)["colore"].value_or(std::string{}));
        r.ha_la_tua = testo("ha_la_tua"), r.rivuole = testo("rivuole"), r.prende = testo("prende"), r.cede = testo("cede");
        r.mano = {numero("stacco_s", 0, 2), numero("incerto_s", 0, 0.5), numero("giri", 0.4, 1.6), numero("piede", 0, 1)};
        const auto lassu = [&](const char* luogo) {
            const auto* alto = q[luogo].as_table();
            if (!alto) throw std::runtime_error(percorso + ": al pilota «" + r.id + "» manca " + luogo);
            const Rivale::Lassu x{(*alto)["curve"].value_or(0.0), (*alto)["sfida"].value_or(std::string{}), (*alto)["vince"].value_or(std::string{}), (*alto)["perde"].value_or(std::string{})};
            if (!(x.curve >= 0.7 && x.curve <= 1.0) || x.sfida.empty() || x.vince.empty() || x.perde.empty()) throw std::runtime_error(percorso + ": «" + r.id + "», " + luogo + ": curve va da 0,70 a 1,00 e servono sfida, vince e perde");
            return x;
        };
        r.monte = lassu("passo"), r.colle = lassu("collina"), r.canale = lassu("acquedotto"), r.valico = lassu("alto");
        r.borsa = static_cast<int>(numero("borsa", 0, 10000)), r.servono = q["servono"].value_or(0);
        v.push_back(std::move(r));
    }
    return v;
}

const Esemplare& auto_di(const Rivale& r, const Partita& p) {
    const auto l = p.libretti.find(r.id);
    if (l == p.libretti.end()) return r.auto_;
    return !l->second.presi.empty() ? l->second.presi.back() : l->second.ceduto ? r.riserva : r.auto_;
}

int posta_massima(double mio, double suo) {
    const double vantaggio = suo - mio;
    return vantaggio > 1.5 ? 0 : vantaggio > 0.8 ? 10 : vantaggio > 0.4 ? 25 : vantaggio > 0.15 ? 50 : 100;
}

}  // namespace octane
