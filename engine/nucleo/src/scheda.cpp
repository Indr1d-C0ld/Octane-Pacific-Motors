#include "nucleo/scheda.hpp"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <optional>
#include <set>
#include <stdexcept>

#include "toml.hpp"

namespace octane {

namespace {

constexpr double GIRI = 2.0 * PI / 60.0;
constexpr double MIGLIO_ORA = 0.44704;

// Una sezione del file: legge i campi, ne controlla i limiti e alla fine segnala quelli che nessuno ha chiesto
class Sezione {
public:
    Sezione(const toml::table& radice, std::string file, std::string nome, bool obbligatoria = true)
        : file_(std::move(file)), nome_(std::move(nome)), t_(radice[nome_].as_table()) {
        if (!t_ && obbligatoria) errore("", "sezione mancante");
    }

    double numero(const char* campo, double minimo, double massimo) {
        const auto v = leggi<double>(campo);
        if (!v) errore(campo, "campo mancante o non numerico");
        return controlla(campo, *v, minimo, massimo);
    }
    double numero(const char* campo, double minimo, double massimo, double predefinito) {
        if (!presente(campo)) return predefinito;
        return numero(campo, minimo, massimo);
    }
    std::string testo(const char* campo, bool obbligatorio = true) {
        const auto v = leggi<std::string>(campo);
        if (!v && obbligatorio) errore(campo, "campo mancante o non testuale");
        return v.value_or("");
    }
    bool vero(const char* campo, bool predefinito) {
        if (!presente(campo)) return predefinito;
        const auto v = leggi<bool>(campo);
        if (!v) errore(campo, "deve valere true o false");
        return *v;
    }
    std::vector<double> elenco(const char* campo, double minimo, double massimo) {
        letti_.insert(campo);
        const toml::array* a = t_ ? (*t_)[campo].as_array() : nullptr;
        if (!a || a->empty()) errore(campo, "elenco mancante o vuoto");
        std::vector<double> r;
        for (const auto& e : *a) {
            const auto v = e.value<double>();
            if (!v) errore(campo, "elemento non numerico");
            r.push_back(controlla(campo, *v, minimo, massimo));
        }
        return r;
    }
    // Un numero solo oppure [minimo, massimo]; se manca resta vuoto
    Intervallo intervallo(const char* campo, double minimo, double massimo, double unita) {
        if (!presente(campo)) return {};
        if (!(*t_)[campo].is_array()) {
            const double v = numero(campo, minimo, massimo) * unita;
            return {v, v};
        }
        const std::vector<double> v = elenco(campo, minimo, massimo);
        if (v.size() != 2 || v[0] > v[1]) errore(campo, "serve [minimo, massimo]");
        return {v[0] * unita, v[1] * unita};
    }
    void chiudi() const {
        if (!t_) return;
        for (const auto& [k, v] : *t_)
            if (!letti_.count(std::string(k.str()))) errore(std::string(k.str()), "campo sconosciuto");
    }
    [[noreturn]] void errore(const std::string& campo, const std::string& perche) const {
        throw std::runtime_error(file_ + ": [" + nome_ + "] " + campo + ": " + perche);
    }
    bool presente(const char* campo) const { return t_ && t_->contains(campo); }

private:
    template <class T>
    std::optional<T> leggi(const char* campo) {
        letti_.insert(campo);
        if (!t_) return std::nullopt;
        return (*t_)[campo].value<T>();
    }
    double controlla(const char* campo, double v, double minimo, double massimo) const {
        if (!std::isfinite(v) || v < minimo || v > massimo)
            errore(campo, "valore " + std::to_string(v) + " fuori da " + std::to_string(minimo) + ".." + std::to_string(massimo));
        return v;
    }

    std::string file_, nome_;
    const toml::table* t_;
    std::set<std::string> letti_;
};

DatiAsse leggi_asse(const toml::table& radice, const std::string& file, const char* nome) {
    Sezione s(radice, file, nome);
    DatiAsse a;
    const std::string schema = s.testo("schema");
    const bool oscilla = schema == "oscillante";
    if (schema != "rigido" && schema != "indipendente" && !oscilla) s.errore("schema", "deve essere rigido, indipendente o oscillante");
    a.rigido = schema == "rigido";
    if (oscilla) {   // il centro di rollio lo decide la geometria: lo calcola Veicolo da ruota, carreggiata e semiasse
        a.semiasse = s.numero("semiasse_mm", 250.0, 900.0) / 1000.0;
        a.campanatura = s.numero("campanatura_gradi", -8.0, 8.0, 0.0) * PI / 180.0;
    }
    a.molla = s.numero("molla_n_mm", 5.0, 120.0) * 1000.0;
    a.barra = s.numero("barra_n_mm", 0.0, 60.0, 0.0) * 1000.0;
    a.smorz_compressione = s.numero("compressione_ns_m", 200.0, 8000.0);
    a.smorz_estensione = s.numero("estensione_ns_m", 200.0, 12000.0);
    a.corsa = s.numero("corsa_mm", 30.0, 200.0) / 1000.0;
    if (!oscilla) a.centro_rollio = s.numero("centro_rollio_mm", -100.0, 600.0) / 1000.0;
    a.antiaffondamento = s.numero("antiaffondamento", 0.0, 1.0, 0.0);
    a.sterzata_rollio = s.numero("sterzata_rollio", -0.2, 0.2, 0.0);
    a.cedevolezza = s.numero("cedevolezza_gradi_kn", -0.5, 1.0, 0.0) * PI / 180.0 / 1000.0;
    s.chiudi();
    return a;
}

TipoFreno tipo_freno(Sezione& s, const char* campo) {
    const std::string t = s.testo(campo);
    if (t == "tamburo") return TipoFreno::tamburo_semplice;
    if (t == "tamburo_servo") return TipoFreno::tamburo_servo;
    if (t == "disco") return TipoFreno::disco;
    s.errore(campo, "deve essere tamburo, tamburo_servo o disco");
}

}  // namespace

Scheda Scheda::carica(const std::string& percorso) {
    toml::table t;
    try {
        t = toml::parse_file(percorso);
    } catch (const toml::parse_error& e) {
        throw std::runtime_error(percorso + ": " + std::string(e.description()) + " alla riga " + std::to_string(e.source().begin.line));
    }
    const std::string file = std::filesystem::path(percorso).filename().string();
    static const std::set<std::string> sezioni{"auto", "motore", "trasmissione", "telaio", "sospensioni_ant", "sospensioni_post", "gomme",
                                               "freni", "aerodinamica", "sterzo", "liquidi", "prove", "fonti"};
    for (const auto& [k, v] : t)
        if (!sezioni.count(std::string(k.str()))) throw std::runtime_error(file + ": sezione sconosciuta [" + std::string(k.str()) + "]");

    Scheda s;
    s.id = std::filesystem::path(percorso).stem().string();
    {
        Sezione a(t, file, "auto");
        s.nome = a.testo("nome");
        s.marca = a.testo("marca");
        s.allestimento = a.testo("allestimento");
        s.anno = static_cast<int>(a.numero("anno", 1900, 1975));
        s.indice = static_cast<int>(a.numero("indice", 0, 999));
        a.chiudi();
    }
    {
        Sezione m(t, file, "motore");
        DatiMotore& d = s.motore;
        d.sigla = m.testo("sigla");
        d.cilindrata = m.numero("cilindrata_cc", 500, 10000) * 1e-6;
        d.cilindri = static_cast<int>(m.numero("cilindri", 4, 12));
        d.compressione = m.numero("compressione", 4.0, 13.5);
        d.potenza = m.numero("potenza_hp", 20, 600) * 745.7;
        d.omega_potenza = m.numero("potenza_giri", 2000, 8000) * GIRI;
        d.coppia = m.numero("coppia_lbft", 40, 600) * 1.355818;
        d.omega_coppia = m.numero("coppia_giri", 800, 6000) * GIRI;
        d.resa = m.numero("resa", 0.60, 1.0);
        d.inerzia = m.numero("inerzia_kgm2", 0.05, 0.8);
        d.omega_minimo = m.numero("minimo_giri", 350, 1200) * GIRI;
        d.omega_massimo = m.numero("massimo_giri", 2200, 8500) * GIRI;
        const std::string soffio = m.testo("soffio", false);
        if (!soffio.empty()) {
            if (soffio != "turbo" && soffio != "centrifugo") m.errore("soffio", "deve essere turbo o centrifugo");
            d.soffio = soffio == "turbo" ? Soffio::turbo : Soffio::centrifugo;
            d.sovrapressione = m.numero("sovrapressione_bar", 0.05, 1.5);
            if (d.soffio == Soffio::turbo) {
                d.omega_soffio = m.numero("soffio_giri", 500, 4000) * GIRI;
                d.ritardo_soffio = m.numero("ritardo_soffio_s", 0.05, 3.0);
                if (d.omega_soffio >= d.omega_coppia) m.errore("soffio_giri", "deve stare sotto coppia_giri");
            } else {
                d.omega_soffio_pieno = m.numero("soffio_pieno_giri", 1000, 7000, d.omega_potenza / GIRI) * GIRI;
            }
        }
        m.chiudi();
        if (d.omega_coppia >= d.omega_potenza) m.errore("coppia_giri", "deve stare sotto potenza_giri");
        const double al_picco = d.potenza / d.omega_potenza;
        if (al_picco > d.coppia * 1.001) m.errore("potenza_hp", "a quel regime la coppia supererebbe la massima dichiarata");
    }
    {
        Sezione r(t, file, "trasmissione");
        DatiTrasmissione& d = s.trasmissione;
        const std::string tipo = r.testo("tipo");
        if (tipo != "manuale" && tipo != "automatico") r.errore("tipo", "deve essere manuale o automatico");
        d.tipo = tipo == "manuale" ? TipoCambio::manuale : TipoCambio::automatico;
        d.rapporti = r.elenco("rapporti", 0.6, 5.0);
        for (std::size_t i = 1; i < d.rapporti.size(); ++i)
            if (d.rapporti[i] >= d.rapporti[i - 1]) r.errore("rapporti", "devono calare di marcia in marcia");
        const std::string trazione = r.testo("trazione", false);
        if (trazione == "anteriore") d.trazione = Trazione::anteriore;
        else if (trazione == "integrale") d.trazione = Trazione::integrale;
        else if (!trazione.empty() && trazione != "posteriore") r.errore("trazione", "deve essere posteriore, anteriore o integrale");
        if (d.trazione == Trazione::integrale) d.ridotte = r.numero("ridotte", 1.0, 4.0, 1.0);
        d.retromarcia = r.numero("retromarcia", 1.5, 5.0);
        d.ponte = r.numero("ponte", 2.0, 6.0);
        d.rendimento = r.numero("rendimento", 0.75, 0.99);
        d.tempo_cambiata = r.numero("tempo_cambiata_s", 0.1, 2.0);
        if (d.tipo == TipoCambio::manuale) {
            d.coppia_frizione = r.numero("frizione_nm", 100, 1500);
        } else {
            d.omega_stallo = r.numero("stallo_giri", 1000, 3500) * GIRI;
            d.moltiplicazione = r.numero("moltiplicazione", 1.0, 4.0);
            d.parte_in = static_cast<int>(r.numero("parte_in", 1, 2, 1));
            if (d.parte_in >= static_cast<int>(d.rapporti.size()) && d.parte_in > 1) r.errore("parte_in", "serve almeno una marcia più alta");
        }
        if (r.presente("cambiate_giri")) {
            d.cambiate = r.elenco("cambiate_giri", 1500, 8000);
            if (d.cambiate.size() + 1 != d.rapporti.size()) r.errore("cambiate_giri", "serve un regime per ogni passaggio di marcia");
            for (double& w : d.cambiate) w *= GIRI;
        }
        d.autobloccante = r.vero("autobloccante", false);
        d.precarico = r.numero("precarico_nm", 0, 400, 80.0);
        d.rampa = r.numero("rampa", 0.0, 0.8, 0.25);
        r.chiudi();
    }
    {
        Sezione l(t, file, "telaio");
        DatiTelaio& d = s.telaio;
        d.massa = l.numero("massa_kg", 500, 3500);
        d.carico_prova = l.numero("carico_prova_kg", 0, 400, 150.0);
        d.ripartizione = l.numero("ripartizione_ant", 0.28, 0.65);
        d.passo = l.numero("passo_mm", 1800, 4000) / 1000.0;
        d.carreggiata_ant = l.numero("carreggiata_ant_mm", 1000, 1900) / 1000.0;
        d.carreggiata_post = l.numero("carreggiata_post_mm", 1000, 1900) / 1000.0;
        d.baricentro = l.numero("baricentro_mm", 350, 800) / 1000.0;
        d.lunghezza = l.numero("lunghezza_mm", 2500, 6500) / 1000.0;
        d.larghezza = l.numero("larghezza_mm", 1200, 2200) / 1000.0;
        d.altezza = l.numero("altezza_mm", 900, 2000) / 1000.0;
        const double sporge = d.lunghezza - d.passo;
        if (sporge <= 0.0) l.errore("lunghezza_mm", "deve superare il passo");
        d.sbalzo_ant = l.numero("sbalzo_ant_mm", 0, 2000, sporge * 430.0) / 1000.0;
        if (d.sbalzo_ant >= sporge) l.errore("sbalzo_ant_mm", "non lascia posto alla coda");
        d.inerzia_imbardata = l.numero("inerzia_imbardata_kgm2", 200, 12000, 0.0);
        l.chiudi();
    }
    s.ant = leggi_asse(t, file, "sospensioni_ant");
    s.post = leggi_asse(t, file, "sospensioni_post");
    {
        Sezione g(t, file, "gomme");
        DatiGomme& d = s.gomme;
        d.misura = g.testo("misura");
        d.tipo = g.testo("tipo");
        d.raggio = g.numero("raggio_mm", 220, 420) / 1000.0;
        d.carico_nominale = g.numero("carico_nominale_n", 1800, 10000);
        d.aderenza = g.numero("aderenza", 0.4, 1.4);
        d.laterale = g.numero("quota_laterale", 0.7, 1.1);
        d.coda = g.numero("coda", 0.5, 0.95);
        d.deriva_picco = std::tan(g.numero("deriva_picco_gradi", 4, 22) * PI / 180.0);
        d.scorrimento_picco = g.numero("scorrimento_picco", 0.05, 0.35);
        d.sensibilita_carico = g.numero("sensibilita_carico", 0.0, 0.4);
        d.rotolamento = g.numero("rotolamento", 0.006, 0.035);
        d.rigidezza = g.numero("rigidezza_n_mm", 80, 400) * 1000.0;
        d.massa_ruota = g.numero("massa_ruota_kg", 6, 45);
        g.chiudi();
        if (s.ant.semiasse > 0.0) throw std::runtime_error(file + ": [sospensioni_ant] schema: i semiassi oscillanti si possono avere solo dietro");
        if (s.post.semiasse >= s.telaio.carreggiata_post / 2.0) throw std::runtime_error(file + ": [sospensioni_post] semiasse_mm: deve stare in mezza carreggiata");
    }
    {
        Sezione f(t, file, "freni");
        DatiFreni& d = s.freni;
        d.ant = tipo_freno(f, "ant");
        d.post = tipo_freno(f, "post");
        d.decelerazione = f.numero("decelerazione_g", 0.3, 1.6);
        d.ripartizione = f.numero("ripartizione_ant", 0.4, 0.8);
        d.massa_ant = f.numero("massa_ant_kg", 2, 25);
        d.massa_post = f.numero("massa_post_kg", 2, 25);
        f.chiudi();
    }
    {
        Sezione a(t, file, "aerodinamica");
        s.aero.cx = a.numero("cx", 0.2, 0.9);
        s.aero.area = a.numero("area_m2", 1.2, 3.5);
        s.aero.cz_ant = a.numero("portanza_ant", -0.3, 0.5);
        s.aero.cz_post = a.numero("portanza_post", -0.5, 0.5);
        a.chiudi();
    }
    {
        Sezione v(t, file, "sterzo");
        s.sterzo.rapporto = v.numero("rapporto", 8, 40);
        s.sterzo.angolo_massimo = v.numero("angolo_massimo_gradi", 20, 50) * PI / 180.0;
        v.chiudi();
    }
    {
        Sezione q(t, file, "liquidi", false);
        DatiLiquidi& d = s.liquidi;
        d.serbatoio = q.numero("serbatoio_l", 20, 160, d.serbatoio);
        d.acqua = q.numero("acqua_l", 0, 35, d.acqua);
        if (d.acqua > 0.0 && d.acqua < 2.0) q.errore("acqua_l", "meno di due litri non bastano; zero vuol dire raffreddamento ad aria");
        d.miscela = q.numero("miscela_l", 0, 20, 0.0);
        d.termostato = q.numero("termostato_c", 0, 100, d.termostato);
        d.ebollizione = q.numero("ebollizione_c", 98, 135, d.ebollizione);
        d.calore_acqua = q.numero("calore_acqua", 0.10, 0.45, d.calore_acqua);
        d.radiatore = q.numero("radiatore", 0.4, 2.0, d.radiatore);
        d.olio_minimo = q.numero("olio_minimo_bar", 0.2, 3.0, d.olio_minimo);
        d.olio_valvola = q.numero("olio_valvola_bar", 1.0, 7.0, d.olio_valvola);
        q.chiudi();
        if (d.termostato + 10.0 > d.ebollizione) q.errore("termostato_c", "deve aprirsi del tutto prima dell'ebollizione");
        if (d.olio_minimo >= d.olio_valvola) q.errore("olio_minimo_bar", "deve stare sotto olio_valvola_bar");
    }
    {
        Sezione p(t, file, "prove", false);
        s.prove.t_0_60 = p.intervallo("da_0_a_60_s", 2, 60, 1.0);
        s.prove.t_quarto = p.intervallo("quarto_miglio_s", 8, 40, 1.0);
        s.prove.v_quarto = p.intervallo("quarto_miglio_mph", 30, 180, MIGLIO_ORA);
        s.prove.v_massima = p.intervallo("massima_mph", 40, 220, MIGLIO_ORA);
        if (p.presente("tempi_mph")) {
            const std::vector<double> v = p.elenco("tempi_mph", 10, 150), t0 = p.elenco("tempi_s", 0.5, 90);
            if (v.size() != t0.size()) p.errore("tempi_s", "deve avere tanti valori quanti tempi_mph");
            for (std::size_t i = 0; i < v.size(); ++i) s.prove.tempi.emplace_back(v[i] * MIGLIO_ORA, t0[i]);
        }
        s.prove.frenata_60 = p.intervallo("frenata_60_piedi", 80, 350, 0.3048);
        p.chiudi();
    }
    const toml::table* f = t["fonti"].as_table();
    if (!f) throw std::runtime_error(file + ": manca la sezione [fonti]");
    for (const auto& [k, v] : *f) {
        const auto riga = v.value<std::string>();
        if (!riga || riga->size() < 4 || (*riga)[1] != ' ' || std::string("ABC").find((*riga)[0]) == std::string::npos)
            throw std::runtime_error(file + ": [fonti] " + std::string(k.str()) + ": deve cominciare con A, B o C e uno spazio");
        s.fonti[std::string(k.str())] = {(*riga)[0], riga->substr(2)};
    }
    for (const std::string& sezione : sezioni)
        if (sezione != "auto" && sezione != "fonti" && (sezione != "liquidi" || t.contains("liquidi")) && !s.fonti.count(sezione))
            throw std::runtime_error(file + ": [fonti] manca la voce «" + sezione + "»");
    return s;
}

double Intervallo::scarto(double v) const {
    if (!c_e() || (v >= minimo && v <= massimo)) return 0.0;
    return v < minimo ? v / minimo - 1.0 : v / massimo - 1.0;
}

const Fonte* Scheda::fonte(const std::string& campo) const {
    auto i = fonti.find(campo);
    if (i == fonti.end()) i = fonti.find(campo.substr(0, campo.find('.')));
    return i == fonti.end() ? nullptr : &i->second;
}

std::vector<Scheda> carica_catalogo(const std::string& cartella) {
    std::vector<Scheda> r;
    for (const auto& e : std::filesystem::directory_iterator(cartella))
        if (e.path().extension() == ".toml") r.push_back(Scheda::carica(e.path().string()));
    std::sort(r.begin(), r.end(), [](const Scheda& a, const Scheda& b) { return a.indice != b.indice ? a.indice < b.indice : a.id < b.id; });
    return r;
}

}  // namespace octane
