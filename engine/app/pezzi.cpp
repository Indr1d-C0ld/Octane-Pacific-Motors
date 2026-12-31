#include "pezzi.hpp"

#include <algorithm>
#include <cmath>
#include <locale>
#include <sstream>
#include <stdexcept>

#include "nucleo/collaudo.hpp"
#include "grafica/abitacolo.hpp"
#include "toml.hpp"
#include "economia.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {

constexpr double GIRI = 2 * PI / 60, MM = 1e-3, LBFT = 1.3558179483, CAVALLI = 745.69987, GRADI = PI / 180, KG_CM2 = 1e-6;

struct Campo { const char* nome; double& (*dove)(Scheda&); double unita; };
#define CAMPO(nome, espressione, unita) {nome, [](Scheda& s) -> double& { return s.espressione; }, unita}
const Campo CAMPI[] = {
    CAMPO("motore.potenza_hp", motore.potenza, CAVALLI), CAMPO("motore.potenza_giri", motore.omega_potenza, GIRI), CAMPO("motore.coppia_lbft", motore.coppia, LBFT),
    CAMPO("motore.coppia_giri", motore.omega_coppia, GIRI), CAMPO("motore.compressione", motore.compressione, 1), CAMPO("motore.resa", motore.resa, 1), CAMPO("motore.cilindrata_cc", motore.cilindrata, KG_CM2),
    CAMPO("motore.inerzia_kgm2", motore.inerzia, 1), CAMPO("motore.minimo_giri", motore.omega_minimo, GIRI), CAMPO("motore.massimo_giri", motore.omega_massimo, GIRI), CAMPO("motore.ritardo_gas_s", motore.ritardo_gas, 1),
    CAMPO("motore.sovrapressione_bar", motore.sovrapressione, 1), CAMPO("motore.soffio_giri", motore.omega_soffio, GIRI), CAMPO("motore.ritardo_soffio_s", motore.ritardo_soffio, 1), CAMPO("trasmissione.ridotte", trasmissione.ridotte, 1), CAMPO("liquidi.miscela_l", liquidi.miscela, 1), CAMPO("motore.soffio_pieno_giri", motore.omega_soffio_pieno, GIRI),
    CAMPO("trasmissione.ponte", trasmissione.ponte, 1), CAMPO("trasmissione.retromarcia", trasmissione.retromarcia, 1), CAMPO("trasmissione.rendimento", trasmissione.rendimento, 1), CAMPO("trasmissione.tempo_cambiata_s", trasmissione.tempo_cambiata, 1),
    CAMPO("trasmissione.frizione_nm", trasmissione.coppia_frizione, 1), CAMPO("trasmissione.stallo_giri", trasmissione.omega_stallo, GIRI), CAMPO("trasmissione.moltiplicazione", trasmissione.moltiplicazione, 1),
    CAMPO("trasmissione.precarico_nm", trasmissione.precarico, 1), CAMPO("trasmissione.rampa", trasmissione.rampa, 1),
    CAMPO("telaio.massa_kg", telaio.massa, 1), CAMPO("telaio.ripartizione_ant", telaio.ripartizione, 1), CAMPO("telaio.baricentro_mm", telaio.baricentro, MM),
    CAMPO("telaio.carreggiata_ant_mm", telaio.carreggiata_ant, MM), CAMPO("telaio.carreggiata_post_mm", telaio.carreggiata_post, MM),
    CAMPO("sospensioni_ant.molla_n_mm", ant.molla, 1000), CAMPO("sospensioni_ant.barra_n_mm", ant.barra, 1000), CAMPO("sospensioni_ant.compressione_ns_m", ant.smorz_compressione, 1),
    CAMPO("sospensioni_ant.estensione_ns_m", ant.smorz_estensione, 1), CAMPO("sospensioni_ant.corsa_mm", ant.corsa, MM), CAMPO("sospensioni_ant.antiaffondamento", ant.antiaffondamento, 1),
    CAMPO("sospensioni_ant.centro_rollio_mm", ant.centro_rollio, MM), CAMPO("sospensioni_ant.cedevolezza_gradi_kn", ant.cedevolezza, GRADI / 1000), CAMPO("sospensioni_ant.sterzata_rollio", ant.sterzata_rollio, 1),
    CAMPO("sospensioni_post.campanatura_gradi", post.campanatura, GRADI),
    CAMPO("sospensioni_post.molla_n_mm", post.molla, 1000), CAMPO("sospensioni_post.barra_n_mm", post.barra, 1000), CAMPO("sospensioni_post.compressione_ns_m", post.smorz_compressione, 1),
    CAMPO("sospensioni_post.estensione_ns_m", post.smorz_estensione, 1), CAMPO("sospensioni_post.corsa_mm", post.corsa, MM), CAMPO("sospensioni_post.antiaffondamento", post.antiaffondamento, 1),
    CAMPO("sospensioni_post.centro_rollio_mm", post.centro_rollio, MM), CAMPO("sospensioni_post.cedevolezza_gradi_kn", post.cedevolezza, GRADI / 1000), CAMPO("sospensioni_post.sterzata_rollio", post.sterzata_rollio, 1),
    CAMPO("gomme.aderenza", gomme.aderenza, 1), CAMPO("gomme.quota_laterale", gomme.laterale, 1), CAMPO("gomme.coda", gomme.coda, 1), CAMPO("gomme.rotolamento", gomme.rotolamento, 1),
    CAMPO("gomme.sensibilita_carico", gomme.sensibilita_carico, 1), CAMPO("gomme.carico_nominale_n", gomme.carico_nominale, 1), CAMPO("gomme.massa_ruota_kg", gomme.massa_ruota, 1),
    CAMPO("gomme.raggio_mm", gomme.raggio, MM), CAMPO("gomme.rigidezza_n_mm", gomme.rigidezza, 1000), CAMPO("gomme.scorrimento_picco", gomme.scorrimento_picco, 1),
    CAMPO("freni.decelerazione_g", freni.decelerazione, 1), CAMPO("freni.ripartizione_ant", freni.ripartizione, 1), CAMPO("freni.massa_ant_kg", freni.massa_ant, 1), CAMPO("freni.massa_post_kg", freni.massa_post, 1),
    CAMPO("aerodinamica.cx", aero.cx, 1), CAMPO("aerodinamica.area_m2", aero.area, 1), CAMPO("aerodinamica.portanza_ant", aero.cz_ant, 1), CAMPO("aerodinamica.portanza_post", aero.cz_post, 1),
    CAMPO("sterzo.rapporto", sterzo.rapporto, 1), CAMPO("sterzo.angolo_massimo_gradi", sterzo.angolo_massimo, GRADI),
    CAMPO("liquidi.serbatoio_l", liquidi.serbatoio, 1), CAMPO("liquidi.acqua_l", liquidi.acqua, 1), CAMPO("liquidi.termostato_c", liquidi.termostato, 1), CAMPO("liquidi.radiatore", liquidi.radiatore, 1),
    CAMPO("liquidi.ebollizione_c", liquidi.ebollizione, 1), CAMPO("liquidi.calore_acqua", liquidi.calore_acqua, 1), CAMPO("liquidi.olio_minimo_bar", liquidi.olio_minimo, 1), CAMPO("liquidi.olio_valvola_bar", liquidi.olio_valvola, 1),
};
#undef CAMPO

const Campo& campo(const std::string& nome) {
    const auto c = std::find_if(std::begin(CAMPI), std::end(CAMPI), [&](const Campo& x) { return nome == x.nome; });
    if (c == std::end(CAMPI)) throw std::runtime_error("campo sconosciuto «" + nome + "»");
    return *c;
}

std::vector<double> numeri(const std::string& t) {   // separati da spazi, e nient'altro: «4.10 circa» non è un numero
    std::stringstream ss(t);
    std::vector<double> v;
    for (std::string p; ss >> p;) {
        std::istringstream uno(p);
        uno.imbue(std::locale::classic());
        double x = 0;
        if (!(uno >> x) || uno.peek() != std::char_traits<char>::eof() || !std::isfinite(x)) throw std::runtime_error("«" + p + "» non è un numero");
        v.push_back(x);
    }
    return v;
}

// Le voci che si scrivono a parole, e si possono solo sostituire
bool a_parole(const std::string& c) {
    for (const char* k : {"motore.sigla", "gomme.misura", "motore.soffio", "trasmissione.rapporti", "trasmissione.tipo", "trasmissione.autobloccante", "freni.ant", "freni.post"}) if (c == k) return true;
    return false;
}

Soffio soffio(const std::string& t) {   // il turbo vuole anche i suoi tempi: soffio_giri e ritardo_soffio_s
    if (t == "nessuno") return Soffio::nessuno;
    if (t == "centrifugo") return Soffio::centrifugo;
    if (t == "turbo") return Soffio::turbo;
    throw std::runtime_error("soffio sconosciuto «" + t + "»");
}

TipoFreno freno(const std::string& t) {
    if (t == "tamburo") return TipoFreno::tamburo_semplice;
    if (t == "tamburo_servo") return TipoFreno::tamburo_servo;
    if (t == "disco") return TipoFreno::disco;
    throw std::runtime_error("freno sconosciuto «" + t + "»");
}

enum class Tornata { assoluti, relativi };
constexpr const char* CAMBIATE = "trasmissione.cambiate";

// Applica una modifica sola, se è del suo giro. `quanto`: per le tarature gli scatti dal valore di serie, per l'usura quota del danno
void applica(Scheda& s, const Modifica& m, Tornata giro, double quanto = 1) {
    const bool assoluta = m.segno == '=';
    if (m.campo == "trasmissione.sovramarcia") {   // un'altra marcia sopra l'ultima, di quel tanto più lunga
        if (giro == Tornata::relativi) s.trasmissione.rapporti.push_back(s.trasmissione.rapporti.back() * m.valore), s.trasmissione.cambiate.clear();
        return;
    }
    if (m.campo == CAMBIATE) {      // a che regime lascia le marce un automatico
        if (giro == Tornata::assoluti) return;
        if (s.trasmissione.cambiate.empty() && s.trasmissione.tipo == TipoCambio::automatico) s.trasmissione.cambiate.assign(s.trasmissione.rapporti.size() - 1, 0.97 * s.motore.omega_potenza);
        for (double& w : s.trasmissione.cambiate) w *= std::pow(m.valore, quanto);
        return;
    }
    if (assoluta != (giro == Tornata::assoluti)) return;
    if (m.campo == "motore.sigla") { s.motore.sigla = m.testo; return; }
    if (m.campo == "gomme.misura") { s.gomme.misura = m.testo; return; }
    if (m.campo == "motore.soffio") { s.motore.soffio = soffio(m.testo); return; }
    // un altro cambio ha i suoi regimi, e parte in prima: a muoversi in seconda erano solo il Ford-O-Matic e il Merc-O-Matic
    if (m.campo == "trasmissione.rapporti") { s.trasmissione.rapporti = numeri(m.testo), s.trasmissione.cambiate.clear(), s.trasmissione.parte_in = 1; return; }
    if (m.campo == "trasmissione.tipo") { s.trasmissione.tipo = m.testo == "automatico" ? TipoCambio::automatico : TipoCambio::manuale, s.trasmissione.cambiate.clear(), s.trasmissione.parte_in = 1; return; }
    if (m.campo == "trasmissione.parte_in") { s.trasmissione.parte_in = std::clamp(static_cast<int>(m.valore), 1, 2); return; }   // va scritto dopo il tipo e i rapporti
    if (m.campo == "trasmissione.autobloccante") { s.trasmissione.autobloccante = m.testo == "si", s.trasmissione.precarico = 80, s.trasmissione.rampa = 0.25; return; }   // gli stessi valori comuni delle schede
    if (m.campo == "freni.ant") { s.freni.ant = freno(m.testo); return; }
    if (m.campo == "freni.post") { s.freni.post = freno(m.testo); return; }
    const auto nuovo = [&](double v, double unita) { return assoluta ? m.valore * unita : m.segno == '*' ? v * std::pow(m.valore, quanto) : v + m.valore * unita * quanto; };
    if (m.campo == "gomme.deriva_picco_gradi") {   // la scheda tiene la tangente
        s.gomme.deriva_picco = std::tan(nuovo(std::atan(s.gomme.deriva_picco) * 180 / PI, 1) * PI / 180);
        return;
    }
    const Campo& c = campo(m.campo);
    double& v = c.dove(s);
    v = nuovo(v, c.unita);
}

Modifica leggi(const std::string& riga) {   // "motore.potenza_hp * 1.08"
    std::stringstream ss(riga);
    Modifica m;
    std::string segno;
    if (!(ss >> m.campo >> segno) || segno.size() != 1 || std::string("=*+-").find(segno) == std::string::npos) throw std::runtime_error("modifica illeggibile «" + riga + "»");
    std::getline(ss >> std::ws, m.testo);
    m.segno = segno[0];
    if (a_parole(m.campo)) {
        if (m.segno != '=') throw std::runtime_error("questa voce si può solo sostituire: «" + riga + "»");
        if (m.testo.empty()) throw std::runtime_error("manca il valore in «" + riga + "»");
        if (m.campo == "trasmissione.rapporti") {
            const auto r = numeri(m.testo);
            if (r.empty() || r.size() > 8 || std::any_of(r.begin(), r.end(), [](double x) { return x < 0.2 || x > 12; })) throw std::runtime_error("i rapporti sono da uno a otto, fra 0.2 e 12: «" + riga + "»");
        }
        if (m.campo == "trasmissione.tipo" && m.testo != "manuale" && m.testo != "automatico") throw std::runtime_error("il cambio è manuale o automatico: «" + riga + "»");
        if (m.campo == "trasmissione.autobloccante" && m.testo != "si" && m.testo != "no") throw std::runtime_error("autobloccante vuole si o no: «" + riga + "»");
        return m;
    }
    const auto n = numeri(m.testo);
    if (n.size() != 1) throw std::runtime_error("ci vuole un numero solo in «" + riga + "»");
    m.valore = n[0];
    if (m.segno == '*' && m.valore <= 0) throw std::runtime_error("un fattore dev'essere positivo in «" + riga + "»");
    if (m.segno == '-') m.segno = '+', m.valore = -m.valore;
    return m;
}

// Oltre questi numeri non è più un'auto, e chi fa i conti dopo si fida: una divisione per zero ferma il gioco. Sono molto più larghi di quello che il gioco usa:
// nessun pezzo di serie ci arriva (lo dice una prova), servono per chi scrive una mod e per le somme di più pezzi
struct Limite { const char* nome; double& (*dove)(Scheda&); double minimo, massimo; };
#define LIMITE(espressione, minimo, massimo) {#espressione, [](Scheda& s) -> double& { return s.espressione; }, minimo, massimo}
const Limite LIMITI[] = {
    LIMITE(motore.potenza, 1e3, 3e6), LIMITE(motore.omega_potenza, 80, 1800), LIMITE(motore.coppia, 10, 8000), LIMITE(motore.omega_coppia, 30, 1800), LIMITE(motore.compressione, 2, 25), LIMITE(motore.resa, 0.2, 1.5),
    LIMITE(motore.cilindrata, 1e-4, 0.03), LIMITE(motore.inerzia, 0.01, 4), LIMITE(motore.omega_minimo, 20, 300), LIMITE(motore.omega_massimo, 150, 2000), LIMITE(motore.ritardo_gas, 0, 3), LIMITE(motore.sovrapressione, 0, 5),
    LIMITE(motore.omega_soffio, 0, 1000), LIMITE(motore.omega_soffio_pieno, 0, 2000), LIMITE(motore.ritardo_soffio, 0, 8),
    LIMITE(trasmissione.ridotte, 1, 8), LIMITE(trasmissione.retromarcia, 0.5, 15), LIMITE(trasmissione.ponte, 0.8, 15), LIMITE(trasmissione.rendimento, 0.3, 1), LIMITE(trasmissione.tempo_cambiata, 0.005, 5),
    LIMITE(trasmissione.coppia_frizione, 0, 20000), LIMITE(trasmissione.omega_stallo, 0, 1500), LIMITE(trasmissione.moltiplicazione, 1, 8), LIMITE(trasmissione.precarico, 0, 5000), LIMITE(trasmissione.rampa, 0, 2),
    LIMITE(telaio.massa, 150, 8000), LIMITE(telaio.ripartizione, 0.1, 0.9), LIMITE(telaio.baricentro, 0.1, 2), LIMITE(telaio.carreggiata_ant, 0.6, 3), LIMITE(telaio.carreggiata_post, 0.6, 3),
    LIMITE(ant.molla, 1000, 2e6), LIMITE(ant.barra, -1e6, 2e6), LIMITE(ant.smorz_compressione, 0, 1e5), LIMITE(ant.smorz_estensione, 0, 1e5), LIMITE(ant.corsa, 0.01, 0.6), LIMITE(ant.antiaffondamento, -2, 3),
    LIMITE(ant.centro_rollio, -0.6, 1.2), LIMITE(ant.cedevolezza, -2e-4, 2e-4), LIMITE(ant.sterzata_rollio, -2, 2), LIMITE(post.campanatura, -0.6, 0.6),
    LIMITE(post.molla, 1000, 2e6), LIMITE(post.barra, -1e6, 2e6), LIMITE(post.smorz_compressione, 0, 1e5), LIMITE(post.smorz_estensione, 0, 1e5), LIMITE(post.corsa, 0.01, 0.6), LIMITE(post.antiaffondamento, -2, 3),
    LIMITE(post.centro_rollio, -0.6, 1.2), LIMITE(post.cedevolezza, -2e-4, 2e-4), LIMITE(post.sterzata_rollio, -2, 2),
    LIMITE(gomme.raggio, 0.15, 0.8), LIMITE(gomme.carico_nominale, 500, 40000), LIMITE(gomme.aderenza, 0.1, 4), LIMITE(gomme.laterale, 0.3, 2), LIMITE(gomme.coda, 0.2, 1.3), LIMITE(gomme.deriva_picco, 0.02, 1.5),
    LIMITE(gomme.scorrimento_picco, 0.02, 1), LIMITE(gomme.sensibilita_carico, 0, 0.8), LIMITE(gomme.rotolamento, 0.001, 0.2), LIMITE(gomme.rigidezza, 2e4, 3e6), LIMITE(gomme.massa_ruota, 1, 200),
    LIMITE(freni.decelerazione, 0.05, 5), LIMITE(freni.ripartizione, 0.05, 0.95), LIMITE(freni.massa_ant, 0.5, 100), LIMITE(freni.massa_post, 0.5, 100),
    LIMITE(aero.cx, 0.05, 3), LIMITE(aero.area, 0.3, 12), LIMITE(aero.cz_ant, -4, 2), LIMITE(aero.cz_post, -4, 2), LIMITE(sterzo.rapporto, 3, 100), LIMITE(sterzo.angolo_massimo, 0.3, 0.95),
    LIMITE(liquidi.serbatoio, 1, 600), LIMITE(liquidi.acqua, 0, 100), LIMITE(liquidi.termostato, 0, 150), LIMITE(liquidi.ebollizione, 50, 250), LIMITE(liquidi.calore_acqua, 0.01, 1), LIMITE(liquidi.radiatore, 0.02, 20),
    LIMITE(liquidi.miscela, 0, 200), LIMITE(liquidi.olio_minimo, 0, 15), LIMITE(liquidi.olio_valvola, 0.1, 30),
};
#undef LIMITE

// Un numero fuori dai limiti ci torna; il primo che ne usciva finisce in `fuori`
void stringi(double& v, double minimo, double massimo, const char* nome, std::string* fuori) {
    if (v >= minimo && v <= massimo) return;                  // così ci casca anche quello che non è un numero
    if (fuori && fuori->empty()) {
        std::ostringstream o;
        o << nome << " vale " << v << ", fuori da " << minimo << " … " << massimo;
        *fuori = o.str();
    }
    v = v > massimo ? massimo : minimo;
}

void nei_limiti(Scheda& s, std::string* fuori) {
    for (const Limite& l : LIMITI) stringi(l.dove(s), l.minimo, l.massimo, l.nome, fuori);
    if (s.trasmissione.rapporti.empty()) s.trasmissione.rapporti = {1.0};
    for (double& r : s.trasmissione.rapporti) stringi(r, 0.1, 12, "trasmissione.rapporti", fuori);
    for (double& w : s.trasmissione.cambiate) stringi(w, 30, 2000, "trasmissione.cambiate", fuori);
}

// Quelli che valgono uno rispetto all'altro: si guardano alla fine, quando i regimi sono quelli definitivi
void a_vicenda(Scheda& s, std::string* fuori) {
    DatiMotore& m = s.motore;
    DatiTrasmissione& t = s.trasmissione;
    stringi(s.ant.barra, -0.4 * s.ant.molla, 2e6, "ant.barra", fuori);     // l'asse resiste al rollio finché molla / 2 + barra resta sopra lo zero. Sotto zero ci va davvero
    stringi(s.post.barra, -0.4 * s.post.molla, 2e6, "post.barra", fuori);  // la balestra compensatrice di Porsche e Maggiolino: porta carico e non tiene il rollio
    stringi(m.omega_minimo, 20, 0.8 * m.omega_massimo, "motore.omega_minimo", fuori);
    if (m.soffio == Soffio::turbo) stringi(m.omega_soffio, 0, 0.95 * m.omega_coppia, "motore.omega_soffio", fuori), stringi(m.ritardo_soffio, 0.02, 8, "motore.ritardo_soffio", fuori);
    if (t.tipo == TipoCambio::automatico) stringi(t.omega_stallo, 60, 0.95 * m.omega_massimo, "trasmissione.omega_stallo", fuori);
    else stringi(t.coppia_frizione, 20, 20000, "trasmissione.coppia_frizione", fuori);
}

using Tavola = toml::table;

std::vector<Modifica> modifiche(const toml::node_view<const toml::node>& n, bool relative) {
    std::vector<Modifica> v;
    if (const auto* a = n.as_array())
        for (const auto& r : *a) {
            v.push_back(leggi(r.value_or(std::string{})));
            if (relative && v.back().segno == '=') throw std::runtime_error("qui una modifica può solo moltiplicare o aggiungere: " + v.back().campo);
            Scheda prova;                       // un nome di campo sbagliato si scopre qui, non a metà partita
            prova.trasmissione.rapporti = {1.0};
            applica(prova, v.back(), Tornata::assoluti), applica(prova, v.back(), Tornata::relativi);
        }
    return v;
}

std::map<std::string, double> quantita(const toml::node_view<const toml::node>& n) {
    std::map<std::string, double> m;
    if (const auto* t = n.as_table())
        for (const auto& [k, v] : *t) m[std::string(k.str())] = v.value_or(0.0);
    return m;
}

std::vector<std::string> elenco(const toml::node_view<const toml::node>& n) {
    std::vector<std::string> v;
    if (const auto* a = n.as_array()) for (const auto& x : *a) v.push_back(x.value_or(std::string{}));
    return v;
}

std::vector<Condizione> condizioni(const toml::node_view<const toml::node>& n) {   // { testate = ["IN ALLUMINIO", "ARDUN"] }
    std::vector<Condizione> v;
    if (const auto* t = n.as_table())
        for (const auto& [k, x] : *t) v.push_back({std::string(k.str()), elenco(toml::node_view<const toml::node>(x))});
    return v;
}

int altezza(const Tavola& t, const char* di_solito) {   // quanto sale il ponte
    const std::string q = t["ponte"].value_or(std::string(di_solito));
    if (q == "terra") return 0;
    if (q == "ruote") return 46;
    if (q == "alto") return 118;
    throw std::runtime_error("ponte vuole terra, ruote o alto, non «" + q + "»");
}

struct Solito { const char *id, *nome; Reparto reparto; const char* ponte; };   // i gruppi che hanno quasi tutte: gli altri dicono da soli come si chiamano
constexpr Solito SOLITI[] = {
    {"monoblocco", "MOTORE", Reparto::motore, "terra"}, {"aspirazione", "ASPIRAZIONE", Reparto::motore, "terra"}, {"testate", "TESTATE", Reparto::motore, "terra"}, {"camme", "ALBERO A CAMME", Reparto::motore, "terra"},
    {"accensione", "ACCENSIONE", Reparto::motore, "terra"}, {"scarico", "SCARICO", Reparto::motore, "alto"}, {"radiatore", "RADIATORE", Reparto::motore, "terra"},
    {"frizione", "FRIZIONE", Reparto::trasmissione, "alto"}, {"cambio", "CAMBIO", Reparto::trasmissione, "alto"}, {"ponte", "PONTE", Reparto::trasmissione, "alto"}, {"differenziale", "DIFFERENZIALE", Reparto::trasmissione, "alto"},
    {"gomme", "GOMME", Reparto::telaio, "ruote"}, {"freni", "FRENI", Reparto::telaio, "ruote"}, {"assetto", "ASSETTO", Reparto::telaio, "terra"}, {"peso", "PESO", Reparto::carrozzeria, "terra"}};
constexpr const char* ZONE[] = {"tetto", "livrea", "fianchi", "seconda", "cerchi", "borchie", "fascia", "vetri", "cromature", "sedili"};   // quelle che i disegni sanno ritingere
constexpr const char* REPARTI[] = {"motore", "trasmissione", "telaio", "carrozzeria"};

template <class T> int posto_di(const std::vector<T>& v, const std::string& id) {
    for (std::size_t i = 0; i < v.size(); ++i) if (v[i].id == id) return static_cast<int>(i);
    return -1;
}

double fattore(const Taratura::Curva& c, const Taratura& t, double x, double spostato) {   // di serie, con i pezzi di serie, vale uno
    const auto f = [&](double d) { return std::max(0.55, 1 - c.perdita * d * d); };
    return f(x - c.ottimo - spostato) / f(t.serie - c.ottimo);
}

double spostato(const Catalogo& c, const Montaggio& m, const std::string& taratura) {
    double d = 0;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i) {
        const auto& s = c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).sposta;
        if (const auto q = s.find(taratura); q != s.end()) d += q->second;
    }
    return d;
}

bool del_motore(const Taratura& t) { return std::any_of(t.curve.begin(), t.curve.end(), [](const auto& c) { return c.campo == "motore.resa"; }); }

}  // namespace

int Pezzo::trova(const std::string& s) const {
    for (std::size_t i = 0; i < scelte.size(); ++i) if (scelte[i].nome == s) return static_cast<int>(i);
    for (std::size_t i = 0; i < scelte.size(); ++i) if (std::find(scelte[i].era.begin(), scelte[i].era.end(), s) != scelte[i].era.end()) return static_cast<int>(i);
    return -1;
}

int Stile::trova(const std::string& s) const {
    for (std::size_t i = 0; i < scelte.size(); ++i) if (scelte[i].nome == s) return static_cast<int>(i);
    return -1;
}

std::string Taratura::scritto(int k) const {
    if (!posizioni.empty()) return posizioni[static_cast<std::size_t>(std::clamp(k, 0, static_cast<int>(posizioni.size()) - 1))];
    char b[32];
    std::snprintf(b, sizeof b, da < 0 ? "%+.*f" : "%.*f", decimali, valore(k));
    std::string s = b;
    if (s.find_first_not_of("+-0.") == std::string::npos) s = s.substr(s[0] == '+' || s[0] == '-');   // lo zero non ha segno
    for (char& x : s) if (x == '.') x = ',';
    return s + (unita.empty() || unita == "°" ? "" : " ") + unita;
}

double Fatica::di(const std::string& m) const { return m == "km" ? km : m == "gomme" ? gomme : m == "freni" ? freni : m == "frizione" ? frizione : giri; }

Catalogo Catalogo::carica(const std::string& percorso) {
    std::string dove;
    try {
        const Tavola t = toml::parse_file(dato(percorso));
        Catalogo c;
        c.motore = t["motore"].value_or(std::string{});
        c.scoppi = t["scoppi"].value_or(std::string{});
        const auto accensione = [](const std::string& q) { if (q.empty() || q.size() > 16 || q.find_first_not_of("DS") != std::string::npos) throw std::runtime_error("«scoppi» vuole una D o una S per cilindro"); };
        accensione(c.scoppi);
        const toml::array* pezzi = t["pezzo"].as_array();
        if (c.motore.empty() || !pezzi) throw std::runtime_error("mancano «motore» o i pezzi");
        for (const auto& e : *pezzi) {
            const Tavola& p = *e.as_table();
            Pezzo z;
            z.id = dove = p["id"].value_or(std::string{});
            if (z.id.empty() || z.id.find_first_not_of("abcdefghijklmnopqrstuvwxyz_") != std::string::npos || c.trova(z.id) >= 0) throw std::runtime_error("nome del gruppo mancante, ripetuto o con caratteri strani");
            const auto q = std::find_if(std::begin(SOLITI), std::end(SOLITI), [&](const Solito& x) { return z.id == x.id; });
            const bool noto = q != std::end(SOLITI);
            z.nome = p["nome"].value_or(std::string(noto ? q->nome : "")), z.icona = p["icona"].value_or(z.id), z.alzata = altezza(p, noto ? q->ponte : "terra");
            const std::string r = p["reparto"].value_or(std::string(noto ? REPARTI[static_cast<int>(q->reparto)] : ""));
            const auto n = std::find(std::begin(REPARTI), std::end(REPARTI), r);
            if (z.nome.empty() || n == std::end(REPARTI)) throw std::runtime_error("un gruppo fuori dai soliti vuole nome e reparto (motore, trasmissione, telaio, carrozzeria)");
            z.reparto = static_cast<Reparto>(n - std::begin(REPARTI));
            if (const auto* scelte = p["scelte"].as_array())
                for (const auto& v : *scelte) {
                    const Tavola& w = *v.as_table();
                    Scelta s;
                    s.nome = w["nome"].value_or(std::string{}), s.testo = w["testo"].value_or(std::string{});
                    s.prezzo = economia().in_officina(w["prezzo"].value_or(0)), s.figura = w["figura"].value_or(0), s.motore = w["motore"].value_or(std::string{}), s.presa = w["presa"].value_or(-1), s.ruote = w["ruote"].value_or(-1), s.soffia = w["soffia"].value_or(false);
                    if (w.contains("scoppi")) accensione(s.scoppi = w["scoppi"].value_or(std::string{}));
                    for (std::size_t i = 0; i < 2; ++i) s.ribasso[i] = w["ribasso"][i].value_or(0.0) * MM;
                    s.cambia = modifiche(w["cambia"], false), s.vuole = condizioni(w["vuole"]), s.sposta = quantita(w["sposta"]), s.logora = quantita(w["logora"]), s.era = elenco(w["era"]);
                    if (s.nome.empty() || s.testo.empty()) throw std::runtime_error("scelta senza nome o senza testo");
                    if (z.trova(s.nome) >= 0) throw std::runtime_error("due scelte si chiamano " + s.nome);
                    z.scelte.push_back(std::move(s));
                }
            if (z.scelte.empty() || !z.scelte[0].cambia.empty() || z.scelte[0].prezzo || !z.scelte[0].vuole.empty() || !z.scelte[0].sposta.empty())
                throw std::runtime_error("la prima scelta è quella di serie: niente prezzo, niente modifiche, niente condizioni");
            c.pezzi.push_back(std::move(z));
        }
        std::stable_sort(c.pezzi.begin(), c.pezzi.end(), [](const Pezzo& a, const Pezzo& b) { return a.reparto < b.reparto; });
        for (const char* q : {"aspirazione", "scarico", "camme"}) if (c.trova(dove = q) < 0) throw std::runtime_error("non può mancare: il motore si disegna e si sente da lì");
        if (const auto* a = t["taratura"].as_array())
            for (const auto& e : *a) {
                const Tavola& p = *e.as_table();
                Taratura z;
                z.id = dove = p["id"].value_or(std::string{}), z.nome = p["nome"].value_or(std::string{}), z.testo = p["testo"].value_or(std::string{}), z.unita = p["unita"].value_or(std::string{});
                z.icona = p["icona"].value_or(z.id), z.da = p["da"].value_or(0.0), z.a = p["a"].value_or(0.0), z.passo = p["passo"].value_or(1.0), z.serie = p["serie"].value_or(0.0);
                z.decimali = p["decimali"].value_or(0), z.al_banco = p["al_banco"].value_or(false), z.alzata = altezza(p, "terra"), z.posizioni = elenco(p["posizioni"]), z.vuole = condizioni(p["vuole"]), z.cambia = modifiche(p["cambia"], true);
                for (std::size_t i = 0; i < 2; ++i) z.ribasso[i] = p["ribasso"][i].value_or(0.0) * MM;
                if (const auto* k = p["curve"].as_array())
                    for (const auto& x : *k) {
                        const Tavola& w = *x.as_table();
                        z.curve.push_back({w["campo"].value_or(std::string{}), w["ottimo"].value_or(0.0), w["perdita"].value_or(0.0)});
                        campo(z.curve.back().campo);
                        if (z.curve.back().perdita <= 0) throw std::runtime_error("una curva vuole una perdita maggiore di zero");
                    }
                if (z.id.empty() || z.nome.empty() || z.testo.empty() || c.trova_taratura(z.id) >= 0) throw std::runtime_error("taratura senza id, nome o testo, o ripetuta");
                if (!(z.a > z.da) || z.passo <= 0 || z.serie < z.da || z.serie > z.a || std::abs(z.valore(z.di_serie()) - z.serie) > 1e-9) throw std::runtime_error("il valore di serie deve stare su uno scatto fra «da» e «a»");
                if ((z.a - z.da) / z.passo > 1000 || z.decimali < 0 || z.decimali > 6) throw std::runtime_error("una taratura ha al massimo mille scatti e sei decimali");
                if (!z.posizioni.empty() && static_cast<int>(z.posizioni.size()) != z.scatti()) throw std::runtime_error("le posizioni devono essere tante quanti gli scatti");
                if (z.curve.empty() && z.cambia.empty()) throw std::runtime_error("una taratura che non cambia niente");
                c.tarature.push_back(std::move(z));
            }
        if (const auto* a = t["ricambio"].as_array())
            for (const auto& e : *a) {
                const Tavola& p = *e.as_table();
                Ricambio z;
                z.id = dove = p["id"].value_or(std::string{}), z.nome = p["nome"].value_or(std::string{}), z.testo = p["testo"].value_or(std::string{}), z.icona = p["icona"].value_or(z.id), z.pezzo = p["pezzo"].value_or(std::string{});
                z.misura = p["misura"].value_or(std::string{}), z.prezzo = economia().in_officina(p["prezzo"].value_or(0)), z.durata = p["durata"].value_or(0.0), z.alzata = altezza(p, "terra"), z.cambia = modifiche(p["cambia"], true);
                if (z.id.empty() || z.nome.empty() || z.testo.empty() || c.trova_ricambio(z.id) >= 0 || z.prezzo <= 0 || z.durata <= 0 || z.cambia.empty()) throw std::runtime_error("a un ricambio servono id, nome, testo, prezzo, durata e quello che succede quando è finito");
                if (z.misura != "km" && z.misura != "gomme" && z.misura != "freni" && z.misura != "frizione" && z.misura != "giri") throw std::runtime_error("misura sconosciuta «" + z.misura + "»");
                if (!z.pezzo.empty() && c.trova(z.pezzo) < 0) throw std::runtime_error("quest'auto non ha il gruppo «" + z.pezzo + "»");
                c.ricambi.push_back(std::move(z));
            }
        if (const auto* a = t["stile"].as_array())
            for (const auto& e : *a) {
                const Tavola& p = *e.as_table();
                Stile z;
                z.id = dove = p["id"].value_or(std::string{}), z.nome = p["nome"].value_or(std::string{}), z.icona = p["icona"].value_or(z.id), z.gradi = std::clamp(p["gradi"].value_or(90.0f), 0.0f, 180.0f);
                if (const auto* scelte = p["scelte"].as_array())
                    for (const auto& v : *scelte) {
                        const Tavola& w = *v.as_table();
                        Stile::Scelta s;
                        s.nome = w["nome"].value_or(std::string{}), s.testo = w["testo"].value_or(std::string{}), s.prezzo = economia().in_officina(w["prezzo"].value_or(0));
                        if (const auto* q = w["veste"].as_table())
                            for (const auto& [zona, tinta] : *q) {
                                Veste x{std::string(zona.str()), {-1, -1, -1}};
                                if (const auto* rgb = tinta.as_array()) for (std::size_t i = 0; i < 3; ++i) x.tinta[i] = std::clamp((*rgb)[i].value_or(0), 0, 255);
                                if (std::find(std::begin(ZONE), std::end(ZONE), x.zona) == std::end(ZONE)) throw std::runtime_error("zona sconosciuta «" + x.zona + "»");
                                s.veste.push_back(x);
                            }
                        if (const auto* q = w["arredo"].as_table())
                            for (const auto& [voce, come] : *q) {
                                const std::string k(voce.str()), x = come.value_or(std::string{});
                                if (!Abitacolo::arredo_noto(k, x)) throw std::runtime_error("arredo sconosciuto «" + k + " = " + x + "»");
                                s.arredo[k] = x;
                            }
                        s.ruote = w["ruote"].value_or(-1);
                        if (s.nome.empty() || s.testo.empty() || z.trova(s.nome) >= 0) throw std::runtime_error("scelta senza nome o testo, o ripetuta");
                        z.scelte.push_back(std::move(s));
                    }
                if (z.id.empty() || z.nome.empty() || c.trova_stile(z.id) >= 0 || z.scelte.size() < 2 || z.scelte[0].prezzo || !z.scelte[0].veste.empty() || !z.scelte[0].arredo.empty()) throw std::runtime_error("uno stile vuole id, nome e almeno due scelte; la prima è quella di fabbrica, senza prezzo né veste");
                c.stili.push_back(std::move(z));
            }
        dove = "messa_a_punto";
        c.messa_a_punto.chi = t[dove]["chi"].value_or(std::string{}), c.messa_a_punto.testo = t[dove]["testo"].value_or(std::string{}), c.messa_a_punto.prezzo = economia().in_officina(t[dove]["prezzo"].value_or(0));
        if (c.messa_a_punto.chi.empty() || c.messa_a_punto.testo.empty() || c.messa_a_punto.prezzo <= 0) throw std::runtime_error("servono chi, testo e prezzo");
        // le condizioni e gli spostamenti nominano cose che esistono
        const auto controlla = [&](const std::vector<Condizione>& v) {
            for (const Condizione& q : v) {
                const int k = c.trova(q.pezzo);
                if (k < 0 || q.scelte.empty()) throw std::runtime_error("vuole un gruppo che non c'è: " + q.pezzo);
                for (const std::string& s : q.scelte) if (c.pezzi[static_cast<std::size_t>(k)].trova(s) < 0) throw std::runtime_error("vuole una scelta che non c'è: " + q.pezzo + " = " + s);
            }
        };
        for (const Pezzo& p : c.pezzi)
            for (const Scelta& s : p.scelte) {
                dove = p.id + ", " + s.nome, controlla(s.vuole);
                for (const auto& [k, v] : s.sposta) if (c.trova_taratura(k) < 0) throw std::runtime_error("sposta una taratura che non c'è: " + k);
                for (const auto& [k, v] : s.logora) if (c.trova_ricambio(k) < 0 || v <= 0) throw std::runtime_error("logora un ricambio che non c'è: " + k);
            }
        for (const Taratura& z : c.tarature) dove = z.id, controlla(z.vuole);
        return c;
    } catch (const std::exception& e) {
        throw std::runtime_error(percorso + (dove.empty() ? "" : ", «" + dove + "»") + ": " + e.what());
    }
}

int Catalogo::trova(const std::string& id) const { return posto_di(pezzi, id); }
int Catalogo::trova_taratura(const std::string& id) const { return posto_di(tarature, id); }
int Catalogo::trova_ricambio(const std::string& id) const { return posto_di(ricambi, id); }
int Catalogo::trova_stile(const std::string& id) const { return posto_di(stili, id); }

Montaggio Catalogo::di_serie() const {
    Montaggio m;
    m.pezzi.assign(pezzi.size(), 0), m.usura.assign(ricambi.size(), 0);
    for (const Taratura& t : tarature) m.tarature.push_back(t.di_serie());
    return m;
}

bool Catalogo::va_bene(const std::vector<Condizione>& vuole, const Montaggio& m) const { return manca(vuole, m).empty(); }

std::string Catalogo::manca(const std::vector<Condizione>& vuole, const Montaggio& m) const {
    for (const Condizione& q : vuole) {
        const auto k = static_cast<std::size_t>(trova(q.pezzo));
        const int ha = m.at(k);
        if (std::none_of(q.scelte.begin(), q.scelte.end(), [&](const std::string& s) { return pezzi[k].trova(s) == ha; })) return pezzi[k].nome + ": " + pezzi[k].scelte[static_cast<std::size_t>(pezzi[k].trova(q.scelte[0]))].nome;
    }
    return "";
}

std::vector<std::string> Catalogo::monta(Montaggio& m, std::size_t pezzo, int scelta) const {
    std::vector<std::string> tolti;
    m.at(pezzo) = scelta;
    for (bool ancora = true; ancora;) {         // togliere un pezzo può scontentarne un altro
        ancora = false;
        for (std::size_t i = 0; i < pezzi.size(); ++i) {
            const Scelta& s = pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i)));
            if (i == pezzo || va_bene(s.vuole, m)) continue;
            tolti.push_back(pezzi[i].nome), m.at(i) = 0, ancora = true;
        }
    }
    return tolti;
}

double Catalogo::ottimo(const Taratura& t, const Montaggio& m) const {
    const auto q = std::find_if(t.curve.begin(), t.curve.end(), [](const auto& c) { return c.campo == "motore.resa"; });
    return (q == t.curve.end() ? t.serie : q->ottimo) + spostato(*this, m, t.id);
}

double Catalogo::persa(const Montaggio& m) const {
    double f = 1;
    for (std::size_t i = 0; i < tarature.size(); ++i)
        for (const auto& c : tarature[i].curve) {
            const double d = tarature[i].valore(m.tarature.at(i)) - ottimo(tarature[i], m);
            if (c.campo == "motore.resa" && va_bene(tarature[i].vuole, m)) f *= std::max(0.55, 1 - c.perdita * d * d);
        }
    return 1 - f;
}

void Catalogo::a_punto(Montaggio& m) const {
    for (std::size_t i = 0; i < tarature.size(); ++i)
        if (del_motore(tarature[i])) m.tarature.at(i) = std::clamp(static_cast<int>(std::lround((ottimo(tarature[i], m) - tarature[i].da) / tarature[i].passo)), 0, tarature[i].scatti() - 1);
}

Modifica leggi_guasto(const std::string& riga) {
    toml::array a;
    a.push_back(riga);
    const toml::table t{{"cambia", a}};
    return modifiche(t["cambia"], true).at(0);
}

Scheda monta(const Scheda& di_serie, const Catalogo& c, const Montaggio& m, const std::vector<const std::vector<Modifica>*>& guasti, std::string* fuori) {
    Scheda s = di_serie;
    for (const Tornata giro : {Tornata::assoluti, Tornata::relativi})
        for (std::size_t i = 0; i < c.pezzi.size(); ++i)
            for (const Modifica& q : c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).cambia) if (q.campo != CAMBIATE) applica(s, q, giro);
    for (double& w : s.trasmissione.cambiate) w *= s.motore.omega_potenza / di_serie.motore.omega_potenza;   // chi alza i giri del motore regola anche il cambio automatico
    for (std::size_t i = 0; i < c.pezzi.size(); ++i)
        for (const Modifica& q : c.pezzi[i].scelte[static_cast<std::size_t>(m.at(i))].cambia) if (q.campo == CAMBIATE) applica(s, q, Tornata::relativi);
    for (std::size_t i = 0; i < c.tarature.size(); ++i) {
        const Taratura& t = c.tarature[i];
        if (!c.va_bene(t.vuole, m)) continue;
        const double x = t.valore(m.tarature.at(i)), dove = spostato(c, m, t.id);
        if (std::abs(x - t.serie) > 1e-9) for (const Modifica& q : t.cambia) applica(s, q, Tornata::relativi, x - t.serie);
        for (const auto& k : t.curve) campo(k.campo).dove(s) *= fattore(k, t, x, dove);
    }
    for (std::size_t i = 0; i < c.ricambi.size(); ++i)   // si comincia ad accorgersene a metà strada
        if (const double u = std::clamp(m.usura.at(i), 0.0, 1.0); u > 0) for (const Modifica& q : c.ricambi[i].cambia) applica(s, q, Tornata::relativi, u * u);
    for (const auto* g : guasti) for (const Modifica& q : *g) applica(s, q, Tornata::relativi);
    nei_limiti(s, fuori);
    s.motore.resa = std::min(s.motore.resa, 0.98);
    // Testate e camme che respirano più in alto di quanto l'albero motore possa girare: il picco è quello che si raggiunge, con la coppia che c'è lì
    if (const double tetto = 0.97 * s.motore.omega_massimo; s.motore.omega_potenza > tetto) s.motore.potenza *= tetto / s.motore.omega_potenza, s.motore.omega_potenza = tetto;
    // E una curva sola: il picco di coppia viene prima di quello di potenza e non può essere più basso della coppia che c'è lì
    DatiMotore& q = s.motore;
    q.omega_coppia = std::min(q.omega_coppia, q.omega_potenza / 1.18);
    q.coppia = std::max(q.coppia, q.potenza / q.omega_potenza * (1 + (1 - q.omega_coppia / q.omega_potenza) / 3));
    for (double& w : s.trasmissione.cambiate) w = std::min(w, 0.98 * s.motore.omega_massimo);   // un automatico che non arriva al suo regime di cambio resterebbe in prima
    a_vicenda(s, fuori);
    return s;
}

std::array<double, 2> ribasso(const Catalogo& c, const Montaggio& m) {
    std::array<double, 2> r{0, 0};
    for (std::size_t k = 0; k < 2; ++k) {
        for (std::size_t i = 0; i < c.pezzi.size(); ++i) r[k] += c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).ribasso[k];
        for (std::size_t i = 0; i < c.tarature.size(); ++i) r[k] += c.tarature[i].ribasso[k] * (c.tarature[i].valore(m.tarature.at(i)) - c.tarature[i].serie);
    }
    return r;
}

Figure figure(const Catalogo& c, const Montaggio& m) {
    Figure f{c.motore, 0, 0};
    const auto scelta = [&](const char* id) -> const Scelta& { const auto i = static_cast<std::size_t>(c.trova(id)); return c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))); };
    f.presa = scelta("aspirazione").figura, f.scarico = scelta("scarico").figura;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i) {
        const Scelta& s = c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i)));
        if (!s.motore.empty()) f.motore = s.motore;
        if (s.presa >= 0 && m.at(static_cast<std::size_t>(c.trova("aspirazione"))) == 0) f.presa = s.presa;
    }
    return f;
}

bool capote_su(const Catalogo& c, const std::vector<int>& stile) {
    bool su = false;
    for (std::size_t i = 0; i < c.stili.size() && i < stile.size(); ++i)
        if (const auto& a = c.stili[i].scelte.at(static_cast<std::size_t>(stile[i])).arredo; a.contains("capote")) su = a.at("capote") == "su";
        else if (a.contains("tetto")) su = a.at("tetto") == "tagliato";
    return su;
}

int cerchi(const Catalogo& c, const Montaggio& m, const std::vector<int>& stile) {
    int d = 0;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i) if (const int q = c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).ruote; q >= 0) d = q;
    for (std::size_t i = 0; i < stile.size(); ++i) if (const int q = c.stili.at(i).scelte.at(static_cast<std::size_t>(stile[i])).ruote; q >= 0) d = q;
    return d;
}

double logorio(const Catalogo& c, const Montaggio& m, const Ricambio& r) {
    double f = 1;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i) {
        const auto& l = c.pezzi[i].scelte.at(static_cast<std::size_t>(m.at(i))).logora;
        if (const auto q = l.find(r.id); q != l.end()) f *= q->second;
    }
    return f;
}

Voce voce(const Catalogo& c, const Montaggio& m, const Scheda& s) {
    Voce v;
    const auto k = static_cast<std::size_t>(c.trova("camme"));
    v.scoppi = c.scoppi, v.scarico = std::min(2, figure(c, m).scarico), v.camme = std::min(2, c.pezzi[k].scelte[static_cast<std::size_t>(m.at(k))].figura), v.litri = s.motore.cilindrata * 1000, v.aria = s.liquidi.acqua <= 0;
    for (std::size_t i = 0; i < c.pezzi.size(); ++i) {
        const Scelta& montata = c.pezzi[i].scelte[static_cast<std::size_t>(m.at(i))];
        v.compressore = v.compressore || montata.soffia;
        if (!montata.scoppi.empty()) v.scoppi = montata.scoppi;   // un V8 al posto del sei in linea si sente, prima di vederlo
    }
    return v;
}

}  // namespace octane
