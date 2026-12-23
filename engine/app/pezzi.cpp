#include "pezzi.hpp"

#include <algorithm>
#include <cmath>
#include <sstream>
#include <stdexcept>

#include "nucleo/collaudo.hpp"
#include "toml.hpp"

namespace octane {

namespace {

constexpr double GIRI = 2 * PI / 60, MM = 1e-3, LBFT = 1.3558179483, CAVALLI = 745.69987;

struct Campo { const char* nome; double& (*dove)(Scheda&); double unita; };
#define CAMPO(nome, espressione, unita) {nome, [](Scheda& s) -> double& { return s.espressione; }, unita}
const Campo CAMPI[] = {
    CAMPO("motore.potenza_hp", motore.potenza, CAVALLI), CAMPO("motore.potenza_giri", motore.omega_potenza, GIRI), CAMPO("motore.coppia_lbft", motore.coppia, LBFT),
    CAMPO("motore.coppia_giri", motore.omega_coppia, GIRI), CAMPO("motore.compressione", motore.compressione, 1), CAMPO("motore.resa", motore.resa, 1),
    CAMPO("motore.inerzia_kgm2", motore.inerzia, 1), CAMPO("motore.minimo_giri", motore.omega_minimo, GIRI), CAMPO("motore.massimo_giri", motore.omega_massimo, GIRI),
    CAMPO("trasmissione.ponte", trasmissione.ponte, 1), CAMPO("trasmissione.rendimento", trasmissione.rendimento, 1), CAMPO("trasmissione.tempo_cambiata_s", trasmissione.tempo_cambiata, 1),
    CAMPO("trasmissione.frizione_nm", trasmissione.coppia_frizione, 1), CAMPO("trasmissione.stallo_giri", trasmissione.omega_stallo, GIRI), CAMPO("trasmissione.moltiplicazione", trasmissione.moltiplicazione, 1),
    CAMPO("telaio.massa_kg", telaio.massa, 1), CAMPO("telaio.ripartizione_ant", telaio.ripartizione, 1), CAMPO("telaio.baricentro_mm", telaio.baricentro, MM),
    CAMPO("sospensioni_ant.molla_n_mm", ant.molla, 1000), CAMPO("sospensioni_ant.barra_n_mm", ant.barra, 1000), CAMPO("sospensioni_ant.compressione_ns_m", ant.smorz_compressione, 1),
    CAMPO("sospensioni_ant.estensione_ns_m", ant.smorz_estensione, 1), CAMPO("sospensioni_ant.corsa_mm", ant.corsa, MM), CAMPO("sospensioni_ant.antiaffondamento", ant.antiaffondamento, 1),
    CAMPO("sospensioni_post.molla_n_mm", post.molla, 1000), CAMPO("sospensioni_post.barra_n_mm", post.barra, 1000), CAMPO("sospensioni_post.compressione_ns_m", post.smorz_compressione, 1),
    CAMPO("sospensioni_post.estensione_ns_m", post.smorz_estensione, 1), CAMPO("sospensioni_post.corsa_mm", post.corsa, MM), CAMPO("sospensioni_post.antiaffondamento", post.antiaffondamento, 1),
    CAMPO("gomme.aderenza", gomme.aderenza, 1), CAMPO("gomme.quota_laterale", gomme.laterale, 1), CAMPO("gomme.coda", gomme.coda, 1), CAMPO("gomme.rotolamento", gomme.rotolamento, 1),
    CAMPO("gomme.sensibilita_carico", gomme.sensibilita_carico, 1), CAMPO("gomme.carico_nominale_n", gomme.carico_nominale, 1), CAMPO("gomme.massa_ruota_kg", gomme.massa_ruota, 1),
    CAMPO("freni.decelerazione_g", freni.decelerazione, 1), CAMPO("freni.ripartizione_ant", freni.ripartizione, 1), CAMPO("freni.massa_ant_kg", freni.massa_ant, 1), CAMPO("freni.massa_post_kg", freni.massa_post, 1),
    CAMPO("aerodinamica.cx", aero.cx, 1), CAMPO("liquidi.radiatore", liquidi.radiatore, 1), CAMPO("liquidi.ebollizione_c", liquidi.ebollizione, 1), CAMPO("liquidi.calore_acqua", liquidi.calore_acqua, 1),
};
#undef CAMPO

std::vector<double> numeri(const std::string& t) {
    std::stringstream ss(t);
    std::vector<double> v;
    for (double x; ss >> x;) v.push_back(x);
    return v;
}

TipoFreno freno(const std::string& t) {
    if (t == "tamburo") return TipoFreno::tamburo_semplice;
    if (t == "tamburo_servo") return TipoFreno::tamburo_servo;
    if (t == "disco") return TipoFreno::disco;
    throw std::runtime_error("freno sconosciuto «" + t + "»");
}

// Applica una modifica sola; false se è un fattore o un'aggiunta e si è al giro dei valori assoluti, o viceversa
void applica(Scheda& s, const Modifica& m, bool assoluti) {
    if ((m.segno == '=') != assoluti) return;
    if (m.campo == "trasmissione.rapporti") { s.trasmissione.rapporti = numeri(m.testo), s.trasmissione.cambiate.clear(); return; }
    if (m.campo == "trasmissione.tipo") { s.trasmissione.tipo = m.testo == "automatico" ? TipoCambio::automatico : TipoCambio::manuale; return; }
    if (m.campo == "trasmissione.autobloccante") { s.trasmissione.autobloccante = m.testo == "si", s.trasmissione.precarico = 80, s.trasmissione.rampa = 0.25; return; }   // gli stessi valori comuni delle schede
    if (m.campo == "freni.ant") { s.freni.ant = freno(m.testo); return; }
    if (m.campo == "freni.post") { s.freni.post = freno(m.testo); return; }
    if (m.campo == "gomme.deriva_picco_gradi") {   // la scheda tiene la tangente
        double g = std::atan(s.gomme.deriva_picco) * 180 / PI;
        g = m.segno == '=' ? m.valore : m.segno == '*' ? g * m.valore : g + m.valore;
        s.gomme.deriva_picco = std::tan(g * PI / 180);
        return;
    }
    const auto c = std::find_if(std::begin(CAMPI), std::end(CAMPI), [&](const Campo& x) { return m.campo == x.nome; });
    if (c == std::end(CAMPI)) throw std::runtime_error("campo sconosciuto «" + m.campo + "»");
    double& v = c->dove(s);
    v = m.segno == '=' ? m.valore * c->unita : m.segno == '*' ? v * m.valore : v + m.valore * c->unita;
}

Modifica leggi(const std::string& riga) {   // "motore.potenza_hp * 1.08"
    std::stringstream ss(riga);
    Modifica m;
    std::string segno;
    if (!(ss >> m.campo >> segno) || segno.size() != 1 || std::string("=*+-").find(segno) == std::string::npos) throw std::runtime_error("modifica illeggibile «" + riga + "»");
    std::getline(ss >> std::ws, m.testo);
    const auto n = numeri(m.testo);
    m.segno = segno[0], m.valore = n.empty() ? 0 : n[0];
    if (m.segno != '=' && n.size() != 1) throw std::runtime_error("manca il numero in «" + riga + "»");
    if (m.segno == '-') m.segno = '+', m.valore = -m.valore;
    return m;
}

}  // namespace

Catalogo Catalogo::carica(const std::string& percorso) {
    static const std::pair<const char*, const char*> NOMI[] = {{"aspirazione", "ASPIRAZIONE"}, {"testate", "TESTATE"}, {"camme", "ALBERO A CAMME"}, {"scarico", "SCARICO"}, {"radiatore", "RADIATORE"},
        {"frizione", "FRIZIONE"}, {"cambio", "CAMBIO"}, {"ponte", "PONTE"}, {"differenziale", "DIFFERENZIALE"}, {"gomme", "GOMME"}, {"freni", "FRENI"}, {"assetto", "ASSETTO"}, {"peso", "PESO"}};
    std::string dove;
    try {
        const toml::table t = toml::parse_file(percorso);
        Catalogo c;
        c.motore = t["motore"].value_or(std::string{});
        c.scoppi = t["scoppi"].value_or(std::string{});
        if (c.scoppi.empty() || c.scoppi.size() > 16 || c.scoppi.find_first_not_of("DS") != std::string::npos) throw std::runtime_error("«scoppi» vuole una D o una S per cilindro");
        const toml::array* pezzi = t["pezzo"].as_array();
        if (c.motore.empty() || !pezzi) throw std::runtime_error("mancano «motore» o i pezzi");
        for (const auto& e : *pezzi) {
            const toml::table& p = *e.as_table();
            Pezzo z;
            z.id = dove = p["id"].value_or(std::string{});
            const auto n = std::find_if(std::begin(NOMI), std::end(NOMI), [&](const auto& x) { return z.id == x.first; });
            if (n == std::end(NOMI) || c.trova(z.id) >= 0) throw std::runtime_error("pezzo sconosciuto o ripetuto");
            z.nome = p["nome"].value_or(std::string(n->second));
            if (const auto* scelte = p["scelte"].as_array())
                for (const auto& v : *scelte) {
                    const toml::table& q = *v.as_table();
                    Scelta s;
                    s.nome = q["nome"].value_or(std::string{}), s.testo = q["testo"].value_or(std::string{});
                    s.prezzo = q["prezzo"].value_or(0), s.figura = q["figura"].value_or(0);
                    for (std::size_t i = 0; i < 2; ++i) s.ribasso[i] = q["ribasso"][i].value_or(0.0) * MM;
                    if (const auto* cambia = q["cambia"].as_array())
                        for (const auto& r : *cambia) s.cambia.push_back(leggi(r.value_or(std::string{})));
                    if (s.nome.empty() || s.testo.empty()) throw std::runtime_error("scelta senza nome o senza testo");
                    z.scelte.push_back(std::move(s));
                }
            if (z.scelte.empty() || !z.scelte[0].cambia.empty() || z.scelte[0].prezzo) throw std::runtime_error("la prima scelta è quella di serie: niente prezzo e niente modifiche");
            Scheda prova;                       // un nome di campo sbagliato si scopre qui, non a metà partita
            for (const Scelta& s : z.scelte)
                for (const Modifica& m : s.cambia) applica(prova, m, true), applica(prova, m, false);
            c.pezzi.push_back(std::move(z));
        }
        return c;
    } catch (const std::exception& e) {
        throw std::runtime_error(percorso + (dove.empty() ? "" : ", pezzo «" + dove + "»") + ": " + e.what());
    }
}

int Catalogo::trova(const std::string& id) const {
    for (std::size_t i = 0; i < pezzi.size(); ++i) if (pezzi[i].id == id) return static_cast<int>(i);
    return -1;
}

Scheda monta(const Scheda& di_serie, const Catalogo& c, const Montaggio& m) {
    Scheda s = di_serie;
    for (const bool assoluti : {true, false})
        for (std::size_t i = 0; i < c.pezzi.size(); ++i)
            for (const Modifica& q : c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).cambia) applica(s, q, assoluti);
    s.motore.resa = std::min(s.motore.resa, 0.98);
    for (double& w : s.trasmissione.cambiate) w *= s.motore.omega_potenza / di_serie.motore.omega_potenza;   // chi alza i giri del motore regola anche il cambio automatico
    return s;
}

std::array<double, 2> ribasso(const Catalogo& c, const Montaggio& m) {
    std::array<double, 2> r{0, 0};
    for (std::size_t i = 0; i < c.pezzi.size(); ++i)
        for (std::size_t k = 0; k < 2; ++k) r[k] += c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).ribasso[k];
    return r;
}

Voce voce(const Catalogo& c, const Montaggio& m, const Scheda& s) {
    Voce v;
    const auto figura = [&](const char* id) { const int i = c.trova(id); return i < 0 ? 0 : c.pezzi[static_cast<std::size_t>(i)].scelte[static_cast<std::size_t>(m[static_cast<std::size_t>(i)])].figura; };
    const int k = c.trova("camme");
    v.scoppi = c.scoppi, v.scarico = figura("scarico"), v.compressore = figura("aspirazione") == 2, v.camme = k < 0 ? 0 : m[static_cast<std::size_t>(k)], v.litri = s.motore.cilindrata * 1000;
    return v;
}

}  // namespace octane
