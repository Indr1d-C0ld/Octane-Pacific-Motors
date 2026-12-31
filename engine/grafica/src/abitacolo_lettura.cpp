#include <map>
#include <stdexcept>

#include "grafica/abitacolo.hpp"
#include "grafica/dati.hpp"
#include "toml.hpp"

namespace octane {

namespace {
[[noreturn]] void errore(const std::string& f, const std::string& m) { throw std::runtime_error(f + ": " + m); }

bool vicino(int v) { return v >= -4000 && v <= 4000; }   // allo schermo: un quadrante può uscirne, non perdersi

// Un contorno con gli angoli smussati: [x, y, raggio]
std::vector<Punto2> contorno(const toml::array& a, const std::string& f) {
    std::vector<std::array<float, 3>> p;
    for (const auto& n : a) {
        const auto* q = n.as_array();
        if (!q || q->size() < 2) errore(f, "vetro: ogni punto è [x, y] o [x, y, raggio]");
        p.push_back({q->get(0)->value_or(0.0f), q->get(1)->value_or(0.0f), q->size() > 2 ? q->get(2)->value_or(0.0f) : 0.0f});
    }
    if (p.size() < 3) errore(f, "vetro: servono almeno tre punti");
    std::vector<Punto2> o;
    for (std::size_t i = 0; i < p.size(); ++i) {
        const auto &b = p[i], &pr = p[(i + p.size() - 1) % p.size()], &su = p[(i + 1) % p.size()];
        if (b[2] <= 0) { o.push_back({b[0], b[1]}); continue; }
        const auto verso = [&](const std::array<float, 3>& q) { const float l = std::hypot(q[0] - b[0], q[1] - b[1]); return Punto2{b[0] + (q[0] - b[0]) / l * b[2], b[1] + (q[1] - b[1]) / l * b[2]}; };
        const Punto2 u = verso(pr), w = verso(su);
        for (int k = 0; k <= 8; ++k) {   // una curva di Bézier per angolo
            const float t = static_cast<float>(k) / 8, s = 1 - t;
            o.push_back({s * s * u.x + 2 * s * t * b[0] + t * t * w.x, s * s * u.y + 2 * s * t * b[1] + t * t * w.y});
        }
    }
    return o;
}
Rettangolo rett(const toml::node_view<const toml::node>& n) {
    const auto* a = n.as_array();
    if (!a || a->size() != 4) return {};
    return {a->get(0)->value_or(0), a->get(1)->value_or(0), a->get(2)->value_or(0), a->get(3)->value_or(0)};
}
}  // namespace

Abitacolo Abitacolo::carica(const std::string& percorso, const Carattere& piccolo, const Carattere& medio, const std::map<std::string, std::string>& arredo) {
    toml::table t;
    try {
        t = toml::parse_file(dato(percorso));
    } catch (const toml::parse_error& e) {
        errore(percorso, std::string(e.description()) + ", riga " + std::to_string(e.source().begin.line));
    }
    const toml::table& T = t;
    Abitacolo a;
    if (const auto* s = T["sguardo"].as_array(); s && s->size() == 3) a.cx = s->get(0)->value_or(430.0f), a.cy = s->get(1)->value_or(205.0f), a.focale = s->get(2)->value_or(620.0f);
    if (T["specchio"]) a.specchio = rett(T["specchio"]);
    a.gruppo_ = rett(T["gruppo"]), a.cassetto_ = rett(T["cassetto"]), a.radio_ = rett(T["radio"]);
    a.plancia_ = T["plancia"].value_or(a.plancia_), a.gruppo_materia_ = T["gruppo_materia"].value_or(a.gruppo_materia_), a.scritta_ = T["scritta"].value_or(std::string{});
    a.sopra_ = T["sopra"].value_or(a.sopra_), a.sotto_ = T["sotto"].value_or(a.sotto_), a.dadi_ = T["dadi"].value_or(false) ? "rossi" : "";
    a.statuina_x_ = T["statuina_x"].value_or(a.statuina_x_), a.specchio_in_piedi_ = T["specchio_in_piedi"].value_or(false), a.scoperta_ = T["scoperta"].value_or(false), a.manovella_ = T["manovella"].value_or(true);
    if (const auto* o = T["occhio"].as_array(); o && o->size() == 3) a.occhio = {o->get(0)->value_or(0.0f), o->get(1)->value_or(0.0f), o->get(2)->value_or(0.0f)};
    if (const auto* o = T["esterno"].as_array(); o && o->size() == 3) a.esterno_ = {o->get(0)->value_or(0.0f), o->get(1)->value_or(0.0f), o->get(2)->value_or(0.0f)};
    if (const auto* l = T["riduttore"].as_array(); l && l->size() == 2) a.riduttore_ = {l->get(0)->value_or(0.0f), l->get(1)->value_or(0.0f)};
    if (const auto* l = T["leva"].as_array(); l && l->size() == 2) a.leva_ = {l->get(0)->value_or(0.0f), l->get(1)->value_or(0.0f)};
    if (const auto* l = T["leva_da"].as_array(); l && l->size() == 2) {
        a.leva_da_ = {l->get(0)->value_or(0.0f), l->get(1)->value_or(0.0f)};
        if (a.leva_.x <= 0) errore(percorso, "«leva_da» senza «leva»");
    }
    if (const auto p = T["pomello"].value<std::string>()) {
        if (!arredo_noto("pomello", *p)) errore(percorso, "pomello sconosciuto «" + *p + "»");
        a.pomello_ = *p;
    }
    a.porta_ = T["porta"].value_or(true);
    const auto v = T["volante"];
    a.volante_x_ = v["x"].value_or(a.volante_x_), a.volante_y_ = v["y"].value_or(a.volante_y_), a.volante_r_ = v["r"].value_or(a.volante_r_), a.volante_s_ = v["spessore"].value_or(a.volante_s_);
    a.razze_ = v["razze"].value_or(a.razze_), a.fori_ = v["fori"].value_or(0), a.razze_giro_ = v["razze_giro_gradi"].value_or(0.0f) * 3.14159265f / 180, a.corona_ = v["corona"].value_or(a.corona_);
    a.razze_materia_ = v["razze_materia"].value_or(a.razze_materia_), a.stemma_ = v["stemma"].value_or(a.stemma_), a.clacson_ = v["clacson"].value_or(false);
    if (!(a.volante_r_ >= 20 && a.volante_r_ <= 400 && vicino(a.volante_x_) && vicino(a.volante_y_) && a.volante_s_ >= 0 && a.volante_s_ <= 100)) errore(percorso, "volante: r sta fra 20 e 400 pixel, spessore fino a 100, e il centro vicino allo schermo");
    if (a.razze_ < 0 || a.razze_ > 12 || a.fori_ < 0 || a.fori_ > 24) errore(percorso, "volante: al massimo 12 razze e 24 fori");
    a.volante_schiaccia_ = std::clamp(v["schiaccia"].value_or(0.0f), 0.0f, 0.6f);
    const auto cerca = [&](const auto& io, const toml::node& n) -> bool {
        if (const auto* s = n.as_string()) return s->get() == "vernice";
        if (const auto* e = n.as_array()) return std::any_of(e->begin(), e->end(), [&](const toml::node& x) { return io(io, x); });
        if (const auto* e = n.as_table()) return std::any_of(e->begin(), e->end(), [&](const auto& x) { return io(io, x.second); });
        return false;
    };
    a.vernice_ = cerca(cerca, T) || std::any_of(arredo.begin(), arredo.end(), [](const auto& x) { return x.second == "vernice"; });
    for (const auto& [voce, come] : arredo) {   // chi guida ci ha messo le mani
        if (!arredo_noto(voce, come)) errore(percorso, "arredo sconosciuto «" + voce + " = " + come + "»");
        if (voce == "corona") a.corona_ = come;
        if (voce == "razze_materia") a.razze_materia_ = come;
        if (voce == "razze") a.razze_ = std::stoi(come), a.razze_giro_ = a.razze_ == 4 ? 0.785f : a.razze_ == 3 ? 0.524f : a.razze_ == 5 ? 0.314f : 0.0f;
        if (voce == "fori") a.fori_ = std::stoi(come);
        if (voce == "schiaccia") a.volante_schiaccia_ = come == "0" ? 0.0f : 0.15f;
        if (voce == "clacson") a.clacson_ = come == "si";
        if (voce == "plancia") a.plancia_ = come;
        if (voce == "gruppo") a.gruppo_materia_ = come;
        if (voce == "pomello") a.pomello_ = come;
        if (voce == "dadi") a.dadi_ = come;
        if (voce == "statuina") a.statuina_ = come;
        if (voce == "capote") a.capote_su_ = come == "su";
        if (voce == "tela") a.tela_ = come;
    }
    if (const auto* e = T["cupola"].as_array())
        for (const auto& n : *e) {
            const auto* p = (*n.as_table())["punti"].as_array();
            if (!p) errore(percorso, "cupola senza punti");
            a.cupole_.push_back(contorno(*p, percorso));
        }
    if (const auto* e = T["tastiera"].as_array())
        for (const auto& n : *e) {
            const toml::table& g = *n.as_table();
            Tastiera k{rett(g["posto"]), {}, g["cambio"].value_or(false)};
            if (const auto* s = g["tasti"].as_array())
                for (const auto& x : *s) k.tasti.push_back(x.value_or(std::string{}));
            if (k.r.w == 0 || k.tasti.empty()) errore(percorso, "tastiera: servono posto e tasti");
            a.tastiere_.push_back(std::move(k));
        }
    if (const auto* e = T["vetro"].as_array())
        for (const auto& n : *e) {
            const auto& g = *n.as_table();
            const auto* p = g["punti"].as_array();
            if (!p) errore(percorso, "vetro senza punti");
            a.vetri_.push_back({contorno(*p, percorso), g["cornice"].value_or(std::string("cromo")), g["spessore"].value_or(7.0f)});
            if (arredo.contains("tetto"))                       // il tetto tagliato: il bordo alto del parabrezza scende, e si guarda da una feritoia
                for (Punto2& q : a.vetri_.back().contorno) if (q.y < static_cast<float>(a.sopra_) * 0.5f) q.y += 30;
        }
    if (a.vetri_.empty()) errore(percorso, "manca il parabrezza ([[vetro]])");
    static const std::map<std::string, Tipo> TIPI{{"velocita", Tipo::velocita}, {"giri", Tipo::giri}, {"benzina", Tipo::benzina}, {"acqua", Tipo::acqua}, {"olio", Tipo::olio}, {"ampere", Tipo::ampere}, {"orologio", Tipo::orologio}, {"soffio", Tipo::soffio}};
    if (const auto* e = T["strumento"].as_array())
        for (const auto& n : *e) {
            const auto& g = *n.as_table();
            const std::string tipo = g["tipo"].value_or(std::string{});
            if (!TIPI.contains(tipo)) errore(percorso, "strumento sconosciuto «" + tipo + "»");
            a.strumenti_.push_back({TIPI.at(tipo), g["x"].value_or(0), g["y"].value_or(0), g["r"].value_or(20), g["massimo"].value_or(1.0), g["largo"].value_or(0), g["fondo"].value_or(std::string("nero")), g["incassato"].value_or(false), g["tamburo"].value_or(false)});
            if (const auto& s = a.strumenti_.back(); s.r < 4 || s.r > 300 || !vicino(s.x) || !vicino(s.y) || s.largo < 0 || s.largo > 960 || !(s.massimo > 0 && s.massimo <= 20000)) errore(percorso, "strumento «" + tipo + "»: r fra 4 e 300 pixel, largo fino a 960, massimo fra 0 e 20000");
            if (const auto& s = a.strumenti_.back(); s.tamburo && (s.tipo != Tipo::velocita || s.largo < 20)) errore(percorso, "un tamburo segna la velocità e vuole «largo»");
            if (const auto& s = a.strumenti_.back(); s.fondo != "nero" && s.fondo != "chiaro" && s.fondo != "cono") errore(percorso, "fondo sconosciuto «" + s.fondo + "»");
        }
    if (const auto* e = T["spia"].as_array())
        for (const auto& n : *e) {
            const auto& g = *n.as_table();
            a.spie_.push_back({g["x"].value_or(0), g["y"].value_or(0), g["che"].value_or(std::string{})});
            if (const std::string& che = a.spie_.back().che; che != "miscela" && che != "olio" && che != "dinamo") errore(percorso, "spia sconosciuta «" + a.spie_.back().che + "»");
        }
    a.dipingi(piccolo, medio);
    return a;
}

}  // namespace octane
