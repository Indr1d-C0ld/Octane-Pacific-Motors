#include "piloti.hpp"

#include <algorithm>
#include <stdexcept>

#include "toml.hpp"

namespace octane {

std::vector<Rivale> carica_piloti(const std::string& percorso) {
    const toml::table t = toml::parse_file(percorso);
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
        r.auto_ = Esemplare::nuovo(testo("auto")), r.auto_.colore = testo("colore");
        r.auto_.benzina = r.auto_.tipo->scheda.liquidi.serbatoio * 0.5;
        const auto& colori = r.auto_.tipo->modello.colori;
        if (std::none_of(colori.begin(), colori.end(), [&](const auto& c) { return c.first == r.auto_.colore; })) throw std::runtime_error(percorso + ": «" + r.id + "», colore sconosciuto " + r.auto_.colore);
        if (const auto* p = q["pezzi"].as_table())
            for (const auto& [k, nome] : *p) {
                const std::string pezzo(k.str());
                const int i = r.auto_.tipo->catalogo.trova(pezzo), s = i < 0 ? -1 : r.auto_.tipo->catalogo.pezzi[static_cast<std::size_t>(i)].trova(nome.value_or(std::string{}));
                if (s < 0) throw std::runtime_error(percorso + ": «" + r.id + "», pezzo sconosciuto " + pezzo + " = " + nome.value_or(std::string{"?"}));
                r.auto_.montati[static_cast<std::size_t>(i)] = s;
            }
        r.mano = {numero("stacco_s", 0, 2), numero("incerto_s", 0, 0.5), numero("giri", 0.4, 1.6), numero("piede", 0, 1)};
        r.borsa = static_cast<int>(numero("borsa", 0, 10000)), r.servono = q["servono"].value_or(0);
        v.push_back(std::move(r));
    }
    return v;
}

int posta_massima(double mio, double suo) {
    const double vantaggio = suo - mio;
    return vantaggio > 1.5 ? 0 : vantaggio > 0.8 ? 10 : vantaggio > 0.4 ? 25 : vantaggio > 0.15 ? 50 : 100;
}

}  // namespace octane
