// La lettura di data/modelli/<id>.toml. Sta da sola perché la libreria TOML è lenta da compilare.

#include <map>
#include <stdexcept>

#include "grafica/modello_auto.hpp"
#include "grafica/dati.hpp"
#include "toml.hpp"

namespace octane {

namespace {
const std::map<std::string, Materia> NOMI_MATERIA{
    {"vernice", Materia::vernice}, {"vernice2", Materia::vernice2}, {"cromo", Materia::cromo}, {"vetro", Materia::vetro}, {"nero", Materia::nero},
    {"griglia", Materia::griglia}, {"faro", Materia::faro}, {"rosso", Materia::rosso}, {"ambra", Materia::ambra}, {"retromarcia", Materia::retromarcia},
    {"targa", Materia::targa}, {"piega", Materia::piega}, {"fuga", Materia::fuga}, {"tela", Materia::tela}, {"pelle", Materia::pelle},
    {"legno", Materia::legno}, {"stoffa", Materia::stoffa}, {"incarnato", Materia::incarnato}, {"livrea", Materia::livrea}, {"fianchi", Materia::fianchi}, {"aperto", Materia::aperto}};

[[noreturn]] void errore(const std::string& file, const std::string& che) { throw std::runtime_error(file + ": " + che); }

}  // namespace

ModelloAuto ModelloAuto::carica(const std::string& percorso, Come come) {
    toml::table t;
    try {
        t = toml::parse_file(dato(percorso));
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
    const auto cerchio = [&](const toml::table& r, Stile_ruota s) {   // quello che non dice resta com'era in `s`
        const auto due = [&](const char* k, float& a, float& b) { a = static_cast<float>(r[k][0].value_or(static_cast<double>(a))), b = static_cast<float>(r[k][1].value_or(static_cast<double>(b))); };
        s.raggio = num(r, "raggio", s.raggio), s.larghezza = num(r, "larghezza", s.larghezza), s.cerchio = num(r, "cerchio", s.cerchio);
        due("fascia_bianca", s.bianco0, s.bianco1), due("fessure_raggi", s.fessura0, s.fessura1);
        s.fessure = r["fessure"].value_or(s.fessure), s.fessura_larga = num(r, "fessure_larghezza", s.fessura_larga), s.coppa = num(r, "borchia", s.coppa);
        s.dadi = r["dadi"].value_or(s.dadi), s.dadi_r = num(r, "dadi_raggio", s.dadi_r), s.verniciata = r["verniciata"].value_or(s.verniciata), s.anello = r["anello"].value_or(s.anello);
        s.raggio_dietro = num(r, "raggio_dietro", s.raggio_dietro), s.larghezza_dietro = num(r, "larghezza_dietro", s.larghezza_dietro);
        return s;
    };
    if (const auto* r = t["ruota"].as_table()) {
        m.ruota = cerchio(*r, m.ruota), m.fascia = (*r)["fascia"].value_or(m.fascia);
        if (m.fascia != "bianca" && m.fascia != "nera" && m.fascia != "rossa") errore(percorso, "ruota: la fascia è bianca, nera o rossa");
    }
    if (const auto* a = t["altra_ruota"].as_array())
        for (const auto& e : *a) m.altre_ruote.push_back(cerchio(*e.as_table(), m.ruota));
    m.tagliata = t["tagliata"].value_or(false);
    const char* tetto = m.tagliata && come.capote && t.contains("tetto_tagliata") ? "tetto_tagliata" : "tetto";
    if (t.contains(tetto)) {
        Segno& s = m.tetto_;
        s.punti = punti2(std::as_const(t)[tetto], tetto), s.x0 = s.y0 = 1e9f, s.x1 = s.y1 = -1e9f;
        for (const auto& p : s.punti) s.x0 = std::min(s.x0, p.x), s.x1 = std::max(s.x1, p.x), s.y0 = std::min(s.y0, p.y), s.y1 = std::max(s.y1, p.y);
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
    const auto tinta = [&](const char* k) {
        const auto* c = t[k].as_array();
        if (!c || c->size() != 3) errore(percorso, std::string(k) + ": servono rosso, verde e blu");
        return Rgb{static_cast<std::uint8_t>((*c)[0].value_or(0)), static_cast<std::uint8_t>((*c)[1].value_or(0)), static_cast<std::uint8_t>((*c)[2].value_or(0))};
    };
    if (t.contains("capote")) m.scoperta = true, m.capote = tinta("capote");
    if (m.tagliata && m.scoperta) errore(percorso, "tagliata: un'auto con la capote non ha una seconda forma");
    if (t.contains("sedili")) m.sedili = tinta("sedili");
    if (t.contains("livrea")) m.livrea = tinta("livrea");
    if (t.contains("fianchi")) m.fianchi = tinta("fianchi");
    if (t.contains("cerchi")) m.cerchi = tinta("cerchi");
    if (t.contains("cassone")) {
        const auto* c = t["cassone"].as_array();
        if (!c || c->size() != 4) errore(percorso, "cassone: servono testa, coda, mezza larghezza e altezza del pianale");
        const auto n = [&](std::size_t i) { return static_cast<float>((*c)[i].value_or(0.0)); };
        m.cassone = Cassone{n(0), n(1), n(2), n(3)};
        if (m.cassone->a - m.cassone->da < 0.5f || m.cassone->largo < 0.3f || m.cassone->fondo < 0.2f) errore(percorso, "cassone: misure impossibili");
        if (m.scoperta) errore(percorso, "cassone: un'auto con la capote non ha il cassone");
    }
    if (t.contains("seduta")) m.seduta = num(t, "seduta", 0.6);
    if (t.contains("panche")) {
        const auto* a = t["panche"].as_array();
        if (!a || a->size() > 3) errore(percorso, "panche: al massimo tre x, dal davanti alla coda; vuoto se dietro non c'è niente");
        m.panche.emplace();
        for (const auto& e : *a) m.panche->push_back(static_cast<float>(e.value_or(0.0)));
    }
    // «quando»: linee, segni e tubi che ci sono solo a capote su o giù, oppure solo nella forma intera o in quella tagliata
    const auto adesso = [&](const toml::table& g, const char* cosa) {
        if (!g.contains("quando")) return true;
        const std::string q = g["quando"].value_or(std::string{});
        if (!m.scoperta && !m.tagliata) errore(percorso, std::string(cosa) + ": «quando» vale solo per chi ha una capote o una seconda forma");
        const std::string su = m.scoperta ? "su" : "tagliata", giu = m.scoperta ? "giu" : "intera";
        if (q != su && q != giu) errore(percorso, std::string(cosa) + ": «quando» è " + su + " o " + giu);
        return (q == su) == come.capote;
    };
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
            if (g.contains("quando")) {   // una linea della seconda forma prende il posto di quella con lo stesso nome
                if (!m.tagliata || g["quando"].value_or(std::string{}) != "tagliata") errore(percorso, "linea " + l.nome + ": «quando» è tagliata, e serve una seconda forma");
                const auto k = std::find_if(m.linee_.begin(), m.linee_.end(), [&](const Linea& x) { return x.nome == l.nome; });
                if (k == m.linee_.end()) errore(percorso, "linea " + l.nome + ": quella intera va scritta prima");
                if (come.capote) *k = std::move(l);
                continue;
            }
            m.linee_.push_back(std::move(l));
        }
    if (m.linee_.size() < 5) errore(percorso, "servono almeno cinque linee");
    if (const auto* a = t["segno"].as_array())
        for (const auto& e : *a) {
            const auto& g = *e.as_table();
            if (!adesso(g, "segno")) continue;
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
            if (g.contains("parola")) {
                if (s.vista != Segno::lato) errore(percorso, "segno: «parola» vale solo di lato");
                s.parola = static_cast<float>(g["parola"][0].value_or(0.0) + g["parola"][1].value_or(0.0));
                if (s.parola == 0.0f) s.parola = 1e-6f;          // a cavallo del centro la somma è zero, che vuol dire «nessuna parola»
            }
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
            if (!adesso(g, "tubo")) continue;
            std::vector<V3> asse;
            const auto* punti = g["asse"].as_array();
            if (!punti || punti->size() < 2) errore(percorso, "tubo: asse vuole almeno due punti");
            for (const auto& q : *punti) {
                const auto* c = q.as_array();
                if (!c || c->size() < 3) errore(percorso, "tubo: ogni punto dell'asse vuole tre numeri");
                asse.push_back({static_cast<float>(-(*c)[0].value_or(0.0)), static_cast<float>((*c)[1].value_or(0.0)), static_cast<float>((*c)[2].value_or(0.0))});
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
    if (const auto* a = t["blocco"].as_array())
        for (const auto& e : *a) {
            const auto& g = *e.as_table();
            if (!adesso(g, "blocco")) continue;
            const auto tre = [&](const char* k) {
                const auto* c = g[k].as_array();
                if (!c || c->size() != 3) errore(percorso, std::string("blocco: ") + k + " vuole tre numeri");
                return V3{static_cast<float>((*c)[0].value_or(0.0)), static_cast<float>((*c)[1].value_or(0.0)), static_cast<float>((*c)[2].value_or(0.0))};
            };
            const V3 c = tre("centro"), k = tre("mezzi");
            const float stretto = std::min({k.x, k.y, k.z}), smusso = num(g, "smusso", 0.01);
            if (stretto < 0.004f || smusso <= 0 || smusso > stretto) errore(percorso, "blocco: misure impossibili");
            const std::string mat = g["materia"].value_or(std::string{"nero"});
            if (!NOMI_MATERIA.contains(mat)) errore(percorso, "blocco: materia sconosciuta «" + mat + "»");
            m.scatola(m.scocca_, {-c.x, c.y, c.z}, k, smusso, NOMI_MATERIA.at(mat));
            if (g["specchio"].value_or(false)) m.scatola(m.scocca_, {-c.x, -c.y, c.z}, k, smusso, NOMI_MATERIA.at(mat));
        }
    m.maglia_ruote();
    m.arreda(come.guida);
    return m;
}

}  // namespace octane
