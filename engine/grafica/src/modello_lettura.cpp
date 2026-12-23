// La lettura di data/modelli/<id>.toml. Sta da sola perché la libreria TOML è lenta da compilare.

#include <map>
#include <stdexcept>

#include "grafica/modello_auto.hpp"
#include "toml.hpp"

namespace octane {

namespace {
const std::map<std::string, Materia> NOMI_MATERIA{
    {"vernice", Materia::vernice}, {"vernice2", Materia::vernice2}, {"cromo", Materia::cromo}, {"vetro", Materia::vetro}, {"nero", Materia::nero},
    {"griglia", Materia::griglia}, {"faro", Materia::faro}, {"rosso", Materia::rosso}, {"ambra", Materia::ambra}, {"retromarcia", Materia::retromarcia},
    {"targa", Materia::targa}, {"piega", Materia::piega}, {"fuga", Materia::fuga}, {"tela", Materia::tela}, {"pelle", Materia::pelle},
    {"legno", Materia::legno}, {"stoffa", Materia::stoffa}, {"incarnato", Materia::incarnato}};

[[noreturn]] void errore(const std::string& file, const std::string& che) { throw std::runtime_error(file + ": " + che); }

}  // namespace

ModelloAuto ModelloAuto::carica(const std::string& percorso) {
    toml::table t;
    try {
        t = toml::parse_file(percorso);
    } catch (const toml::parse_error& e) {
        errore(percorso, std::string(e.description()));
    }
    const auto num = [&](const toml::table& g, const char* k, double altrimenti) { return static_cast<float>(g[k].value_or(altrimenti)); };
    const auto punti2 = [&](const toml::node_view<const toml::node>& a, const std::string& dove) {
        std::vector<Punto2> v;
        if (!a.is_array()) errore(percorso, dove + ": mancano i punti");
        for (const auto& e : *a.as_array()) {
            const auto* c = e.as_array();
            if (!c || c->size() < 2) errore(percorso, dove + ": ogni punto vuole due numeri");
            v.push_back({static_cast<float>((*c)[0].value_or(0.0)), static_cast<float>((*c)[1].value_or(0.0))});
        }
        return v;
    };
    ModelloAuto m;
    m.nome = t["nome"].value_or(std::string{});
    m.colore = t["colore"].value_or(std::string{});
    m.targa = t["targa"].value_or(m.targa);
    m.passo = num(t, "passo", 0);
    if (m.passo <= 0) errore(percorso, "manca il passo");
    m.muso_ = num(t, "bombatura_muso", 0.04), m.coda_ = num(t, "bombatura_coda", 0.03);
    m.carreggiata = {static_cast<float>(t["carreggiata"][0].value_or(1.42)), static_cast<float>(t["carreggiata"][1].value_or(1.42))};
    for (std::size_t i = 0; i < 2; ++i) m.arco[i] = {static_cast<float>(t["arco"][i][0].value_or(0.37)), static_cast<float>(t["arco"][i][1].value_or(0.0))};
    if (const auto* r = t["ruota"].as_table()) {
        auto& s = m.ruota;
        s.raggio = num(*r, "raggio", 0.33), s.larghezza = num(*r, "larghezza", 0.17), s.cerchio = num(*r, "cerchio", 0.18);
        s.bianco0 = static_cast<float>((*r)["fascia_bianca"][0].value_or(0.0)), s.bianco1 = static_cast<float>((*r)["fascia_bianca"][1].value_or(0.0));
        s.fessure = (*r)["fessure"].value_or(0);
        s.fessura0 = static_cast<float>((*r)["fessure_raggi"][0].value_or(0.0)), s.fessura1 = static_cast<float>((*r)["fessure_raggi"][1].value_or(0.0));
        s.fessura_larga = num(*r, "fessure_larghezza", 0.4), s.coppa = num(*r, "borchia", 0.05), s.verniciata = (*r)["verniciata"].value_or(false);
    }
    if (const auto* c = t["colori"].as_table())
        for (const auto& [k, v] : *c)
            if (const auto* a = v.as_array(); a && a->size() == 3)
                m.colori.emplace_back(std::string(k.str()), Rgb{static_cast<std::uint8_t>((*a)[0].value_or(0)), static_cast<std::uint8_t>((*a)[1].value_or(0)),
                                                               static_cast<std::uint8_t>((*a)[2].value_or(0))});
    if (m.colori.empty()) errore(percorso, "manca la tabella dei colori");
    if (std::none_of(m.colori.begin(), m.colori.end(), [&](const auto& c) { return c.first == m.colore; })) errore(percorso, "colore non è fra i colori");
    if (const auto* c = t["seconda_tinta"].as_array(); c && c->size() == 3)
        for (std::size_t i = 0; i < 3; ++i) m.seconda[i] = static_cast<std::uint8_t>((*c)[i].value_or(0));
    if (const auto* a = t["linea"].as_array())
        for (const auto& e : *a) {
            const auto& g = *e.as_table();
            Linea l;
            l.nome = g["nome"].value_or(std::string{});
            l.spigolo = g["spigolo"].value_or(true);
            if (const auto* p = g["punti"].as_array())
                for (const auto& q : *p) {
                    const auto* c = q.as_array();
                    if (!c || c->size() < 3) errore(percorso, "linea " + l.nome + ": ogni punto vuole x, y, z");
                    l.punti.push_back({static_cast<float>((*c)[0].value_or(0.0)), static_cast<float>((*c)[1].value_or(0.0)), static_cast<float>((*c)[2].value_or(0.0))});
                    l.angolo.push_back(c->size() > 3);
                    if (l.punti.size() > 1 && l.punti[l.punti.size() - 2].x >= l.punti.back().x) errore(percorso, "linea " + l.nome + ": le x devono crescere");
                }
            if (l.punti.size() < 2) errore(percorso, "linea " + l.nome + ": servono almeno due punti");
            m.linee_.push_back(std::move(l));
        }
    if (m.linee_.size() < 5) errore(percorso, "servono almeno cinque linee");
    if (const auto* a = t["segno"].as_array())
        for (const auto& e : *a) {
            const auto& g = *e.as_table();
            Segno s;
            const std::string vista = g["vista"].value_or(std::string{"lato"}), mat = g["materia"].value_or(std::string{"fuga"});
            const std::map<std::string, Segno::Vista> viste{{"lato", Segno::lato}, {"sopra", Segno::sopra}, {"fronte", Segno::fronte}, {"retro", Segno::retro}};
            if (!viste.contains(vista)) errore(percorso, "segno: vista sconosciuta «" + vista + "»");
            if (!NOMI_MATERIA.contains(mat)) errore(percorso, "segno: materia sconosciuta «" + mat + "»");
            s.vista = viste.at(vista), s.materia = NOMI_MATERIA.at(mat);
            if (g.contains("cerchio")) {
                s.forma = Segno::cerchio;
                s.punti = {{static_cast<float>(g["cerchio"][0].value_or(0.0)), static_cast<float>(g["cerchio"][1].value_or(0.0))}};
                s.misura = static_cast<float>(g["cerchio"][2].value_or(0.05));
            } else if (g.contains("linea")) {
                s.forma = Segno::linea, s.punti = punti2(g["linea"], "segno"), s.misura = num(g, "spessore", 0.006);
            } else {
                s.punti = punti2(g["poligono"], "segno");
            }
            s.bordo = num(g, "bordo", 0), s.tono = num(g, "tono", 0), s.passo = num(g, "passo", 0.02), s.verticale = g["verticale"].value_or(false), s.testo = g["testo"].value_or(std::string{});
            s.x0 = s.y0 = 1e9f, s.x1 = s.y1 = -1e9f;
            const float ag = s.forma == Segno::poligono ? 0.0f : s.misura;
            for (const auto& p : s.punti)
                s.x0 = std::min(s.x0, p.x - ag), s.x1 = std::max(s.x1, p.x + ag), s.y0 = std::min(s.y0, p.y - ag), s.y1 = std::max(s.y1, p.y + ag);
            m.segni_.push_back(std::move(s));
        }
    std::stable_sort(m.segni_.begin(), m.segni_.end(), [](const Segno& a, const Segno& b) { return a.vista < b.vista; });
    for (const Segno& s : m.segni_)
        for (int v = s.vista + 1; v < 5; ++v) ++m.segni_vista_[v];
    m.tessi();
    if (const auto* a = t["tubo"].as_array())
        for (const auto& e : *a) {
            const auto& g = *e.as_table();
            std::vector<V3> asse;
            for (const auto& q : *g["asse"].as_array()) {
                const auto& c = *q.as_array();
                asse.push_back({static_cast<float>(-c[0].value_or(0.0)), static_cast<float>(c[1].value_or(0.0)), static_cast<float>(c[2].value_or(0.0))});
            }
            const std::string mat = g["materia"].value_or(std::string{"cromo"});
            if (!NOMI_MATERIA.contains(mat)) errore(percorso, "tubo: materia sconosciuta «" + mat + "»");
            const bool simmetrico = g["specchio"].value_or(false);
            if (g["chiudi_a_specchio"].value_or(false))   // la metà sinistra continua a destra: paraurti, alettoni
                for (std::size_t i = asse.size(); i-- > 0;)
                    if (asse[i].y > 1e-4f) asse.push_back({asse[i].x, -asse[i].y, asse[i].z});
            m.tubo(m.scocca_, asse, num(g, "alto", 0.05), num(g, "largo", 0.03), NOMI_MATERIA.at(mat), false, g["uovo"].value_or(false));
            if (simmetrico) {
                for (auto& p : asse) p.y = -p.y;
                m.tubo(m.scocca_, asse, num(g, "alto", 0.05), num(g, "largo", 0.03), NOMI_MATERIA.at(mat), false, g["uovo"].value_or(false));
            }
        }
    m.maglia_ruota();
    m.arreda();
    return m;
}

}  // namespace octane
