#include "doctest/doctest.h"

#include <cmath>
#include <functional>
#include <future>
#include <map>
#include <random>

#include "nucleo/aiuti.hpp"
#include "nucleo/collaudo.hpp"

using namespace octane;

namespace {

const std::vector<Scheda>& catalogo() {
    static const std::vector<Scheda> c = carica_catalogo(OCTANE_DATI "/auto");
    return c;
}
const Scheda& auto_(const char* id) {
    for (const Scheda& s : catalogo())
        if (s.id == id) return s;
    throw std::runtime_error(std::string("manca ") + id);
}
const std::map<std::string, Collaudo>& prove() {   // tutte insieme, un filo per auto
    static const std::map<std::string, Collaudo> p = [] {
        std::map<std::string, std::future<Collaudo>> f;
        for (const Scheda& s : catalogo()) f[s.id] = std::async(std::launch::async, collauda, std::cref(s));
        std::map<std::string, Collaudo> r;
        for (auto& [id, c] : f) r[id] = c.get();
        return r;
    }();
    return p;
}
bool sano(const StatoVeicolo& s) {
    for (double x : {s.x, s.y, s.imbardata, s.u, s.v, s.r, s.z, s.beccheggio, s.rollio, s.omega_motore, s.carburante})
        if (!std::isfinite(x)) return false;
    return std::abs(s.u) < 120 && std::abs(s.v) < 80 && std::abs(s.r) < 15 && std::abs(s.rollio) < 0.6 && std::abs(s.beccheggio) < 0.6;
}

constexpr const char* MUSTANG = "ford_mustang_fastback_1965";
constexpr const char* CORVETTE = "chevrolet_corvette_sting_ray_1963";
constexpr const char* IMPERIAL = "chrysler_imperial_1961";
constexpr const char* DAYTONA = "dodge_charger_daytona_1969";
constexpr const char* VALIANT = "plymouth_valiant_v200_1961";
constexpr const char* FORD = "ford_v8_tudor_1932";
constexpr const char* CORVETTE_56 = "chevrolet_corvette_1956";
constexpr const char* CORVETTE_61 = "chevrolet_corvette_1961";
constexpr const char* SAVOY = "plymouth_savoy_1962";
constexpr const char* OLDS_442 = "oldsmobile_442_1966";
constexpr const char* SC_RAMBLER = "amc_sc_rambler_1969";

// La Savoy e la SC/Rambler arrivano a 60 miglia/h più tardi che sulle riviste, mentre quarto e uscita tornano: vedi FORMATO.md
double scarto_0_60(const std::string& id) { return id == SAVOY ? 0.16 : id == SC_RAMBLER ? 0.12 : 0.05; }

}  // namespace

TEST_CASE("epoca: scatto e quarto di miglio entro il 5% dalle riviste") {
    for (const Scheda& s : catalogo()) {
        const Collaudo& c = prove().at(s.id);
        INFO(s.id);
        // The Motor dà 16,8 s alla Ford del 1932: con 65 CV e questa massa non torna, vedi FORMATO.md
        if (s.id != FORD) CHECK(std::abs(s.prove.t_0_60.scarto(c.scatto.t_0_60)) < scarto_0_60(s.id));
        CHECK(std::abs(s.prove.t_quarto.scarto(c.scatto.t_quarto)) < 0.05);
        CHECK(std::abs(s.prove.v_quarto.scarto(c.scatto.v_quarto)) < 0.05);
    }
}

// Le auto che nella simulazione partono più lente che sulle riviste, dichiarate in FORMATO.md: secondi concessi sotto le 55 miglia/h.
// La Corvette 1968 è l'unica più svelta: i tempi sono di una sorella con il ponte più lungo
double partenza_lenta(const std::string& id) {
    static const std::map<std::string, double> note{{CORVETTE_56, 0.75}, {"chevrolet_impala_1958", 0.75}, {"dodge_charger_1966", 0.60},
                                                    {"chevrolet_camaro_1967", 0.60}, {"dodge_polara_1962", 0.60}, {SAVOY, 0.60},
                                                    {"dodge_custom_royal_lancer_1955", 0.60}, {"ford_thunderbird_1961", 0.65},
                                                    {"chevrolet_corvette_1968", 0.60}, {OLDS_442, 0.60},
                                                    {"oldsmobile_toronado_1966", 0.75}, {"plymouth_road_runner_1969", 0.95}};
    const auto n = note.find(id);
    return n == note.end() ? 0.35 : n->second;
}

// Sulla stessa 4-4-2 le riviste danno 6,3 e 7,2 s da 0 a 60, e i parziali sono della più svelta: la loro distanza si aggiunge alla tolleranza.
// Così la SC/Rambler: i parziali sono di Car Life, che esce dal quarto a 100,8 miglia/h dopo 14,2 s; Car and Driver a 96,3 dopo 14,7
double fra_riviste(const std::string& id) { return id == OLDS_442 ? 0.90 : id == SC_RAMBLER ? 0.70 : 0.0; }

// Road & Track dà alla Corvette del 1961 0,9 s da 60 a 70 miglia/h, cioè 0,51 g. Sulla stessa pagina la Tapley, in seconda, non passa mai 0,29 g:
// ce ne vogliono almeno 1,57. I 0,67 s che mancano si rimettono da lì in avanti, poi vale la tolleranza di tutti
double secondi_persi(const std::string& id, double u) { return id == CORVETTE_61 && u > 65 * MIGLIA_H ? 0.67 : 0.0; }

// Quota dei cavalli lordi che un intervallo pubblicato chiede per accelerare la massa e vincere l'aria, senza contare attriti, cambio e ruote che girano
double cavalli_chiesti(const Scheda& s, std::size_t i) {
    const auto [u0, t0] = s.prove.tempi[i - 1];
    const auto [u1, t1] = s.prove.tempi[i];
    const double massa = s.telaio.massa + s.telaio.carico_prova;
    return (0.5 * massa * (u1 * u1 - u0 * u0) / (t1 - t0) + 0.5 * 1.225 * s.aero.cx * s.aero.area * u0 * u0 * u0) / s.motore.potenza;
}

// Metri che servono almeno per uscire dal quarto di miglio a quella velocità, contando il tempo da fermo: se l'accelerazione cala, la velocità sta sopra le corde.
// Dove c'è un intervallo si prende l'estremo più comodo. Zero se manca un dato
double pista_minima(const ProveEpoca& p) {
    const double t = p.t_0_60.massimo, tempo = p.t_quarto.minimo, v = 60 * MIGLIA_H, uscita = p.v_quarto.minimo;
    if (t <= 0.0 || tempo <= t || uscita <= v) return 0.0;
    return 0.5 * v * t + 0.5 * (v + uscita) * (tempo - t);
}

TEST_CASE("epoca: 0–60, quarto e uscita pubblicati stanno in un quarto di miglio") {
    int guardate = 0;
    for (const Scheda& s : catalogo()) {
        const double metri = pista_minima(s.prove);
        guardate += metri > 0.0;
        CHECK_MESSAGE(metri < QUARTO_MIGLIO, s.id << ": " << metri << " m, i numeri vengono da prove diverse");
    }
    CHECK(guardate >= 20);
    // I numeri della Toronado che si leggono dappertutto: nessuna delle riviste lette li riporta insieme
    ProveEpoca sbagliate;
    sbagliate.t_0_60 = {7.5, 7.5};
    sbagliate.t_quarto = {16.4, 16.4};
    sbagliate.v_quarto = {93 * MIGLIA_H, 93 * MIGLIA_H};
    CHECK(pista_minima(sbagliate) > QUARTO_MIGLIO);
}

TEST_CASE("epoca: nessun tempo pubblicato chiede più cavalli di quelli che c'erano") {
    int impossibili = 0;
    for (const Scheda& s : catalogo())
        for (std::size_t i = 1; i < s.prove.tempi.size(); ++i) {
            INFO(s.id << " fino a " << s.prove.tempi[i].first / MIGLIA_H);
            const bool nota = s.id == CORVETTE_61 && std::abs(s.prove.tempi[i].first / MIGLIA_H - 70.0) < 0.5;
            if (nota) CHECK(cavalli_chiesti(s, i) > 0.90);   // se la scheda cambia, la deroga qui sopra va tolta
            else CHECK(cavalli_chiesti(s, i) < 0.75);
            impossibili += nota;
        }
    CHECK(impossibili == 1);
}

TEST_CASE("epoca: i tempi parziali seguono quelli misurati, per ogni auto che li ha") {
    int con_tempi = 0;
    for (const Scheda& s : catalogo()) {
        const auto& t = prove().at(s.id).scatto.tempi;
        REQUIRE(t.size() == s.prove.tempi.size());
        con_tempi += !t.empty();
        for (std::size_t i = 0; i < t.size() && s.prove.tempi[i].first < 95 * MIGLIA_H; ++i) {
            INFO(s.id << " a " << s.prove.tempi[i].first / MIGLIA_H << ": " << t[i] << " contro " << s.prove.tempi[i].second);
            const double partenza = s.prove.tempi[i].first < 55 * MIGLIA_H ? partenza_lenta(s.id) : 0.35;
            const double quota = s.prove.tempi[i].first < 65 * MIGLIA_H ? std::max(0.08, scarto_0_60(s.id)) : 0.08;   // a 60 è la stessa misura dello 0–60
            const double epoca = s.prove.tempi[i].second + secondi_persi(s.id, s.prove.tempi[i].first);
            CHECK(std::abs(t[i] - epoca) < std::max(partenza, quota * epoca) + fra_riviste(s.id));
        }
    }
    CHECK(con_tempi >= 6);
}

TEST_CASE("carattere: ogni auto è diversa come lo era davvero") {
    const auto& p = prove();
    CHECK(p.at(CORVETTE).scatto.t_quarto < p.at(DAYTONA).scatto.t_quarto);
    CHECK(p.at(DAYTONA).scatto.t_quarto < p.at(MUSTANG).scatto.t_quarto);
    CHECK(p.at(MUSTANG).scatto.t_quarto < p.at(IMPERIAL).scatto.t_quarto);
    CHECK(p.at(IMPERIAL).scatto.t_quarto < p.at(VALIANT).scatto.t_quarto);
    CHECK(p.at(VALIANT).scatto.t_quarto < p.at(FORD).scatto.t_quarto);
    CHECK(p.at(CORVETTE).sottosterzo < p.at(MUSTANG).sottosterzo);
    CHECK(p.at(FORD).frenata_60 > 1.1 * p.at(MUSTANG).frenata_60);
    CHECK(p.at(FORD).tenuta < p.at(IMPERIAL).tenuta);
    CHECK(p.at(IMPERIAL).tenuta < p.at(CORVETTE).tenuta);
}

TEST_CASE("curva: nessuna auto supera l'aderenza delle sue gomme") {
    for (const Scheda& s : catalogo()) {
        const double limite = s.gomme.aderenza * s.gomme.laterale * 1.12;
        CHECK_MESSAGE(prove().at(s.id).tenuta < limite, s.id);
        CHECK_MESSAGE(prove().at(s.id).tenuta > 0.75 * s.gomme.aderenza * s.gomme.laterale, s.id);
    }
}

TEST_CASE("preparate: con molta più coppia di quanta le gomme ne scaricano, la velocità massima resta una velocità massima") {
    // Il doppio e mezzo del motore con le gomme di fabbrica: a volante fermo l'auto si gira, e si misurava il testacoda
    for (const char* id : {MUSTANG, DAYTONA}) {
        Scheda s = auto_(id);
        s.motore.potenza *= 2.5;
        s.motore.coppia *= 2.5;
        for (double* w : {&s.motore.omega_coppia, &s.motore.omega_potenza, &s.motore.omega_massimo}) *w *= 1.4;   // chi gira più in alto rende più in alto
        s.trasmissione.ponte *= 1.3;
        INFO(id);
        CHECK(prova_velocita(s) > 1.1 * prove().at(id).v_massima);
    }
}

TEST_CASE("preparate: con una seconda cortissima la tenuta è quella delle gomme, non del limitatore") {
    for (const char* id : {MUSTANG, CORVETTE, DAYTONA}) {
        Scheda s = auto_(id);
        s.trasmissione.ponte *= 2.1;
        INFO(id);
        double tenuta = 0, sottosterzo = 0;
        prova_curva(s, 60.0, tenuta, sottosterzo);
        CHECK(tenuta == doctest::Approx(prove().at(id).tenuta).epsilon(0.02));
    }
}

TEST_CASE("preparate: con il ponte lungo e il minimo alto la prova di tenuta non si ferma da sola") {
    // Vista in officina: la Chevelle con 427 ZL1, camme a rullini e ponte 3,07 partiva in seconda sotto il minimo, si spegneva e dava 0,02 g
    for (const char* id : {CORVETTE, CORVETTE_56, "ford_deuce_coupe_1932"})
        for (double raggio : {30.0, 60.0}) {
            Scheda s = auto_(id);
            s.trasmissione.ponte = 2.73;
            s.motore.omega_minimo += 500 * 2 * PI / 60;
            INFO(id, " raggio ", raggio);
            double tenuta = 0, sottosterzo = 0;
            prova_curva(s, raggio, tenuta, sottosterzo);
            CHECK(tenuta == doctest::Approx(prove().at(id).tenuta).epsilon(0.08));
        }
}

TEST_CASE("preparate: un'automatica a quattro marce con motore forte e ponte corto esce dalla prima") {
    // Vista in officina: la Bel Air con l'Hydro-Stick e il ponte 4,56 restava a 35 km/h, con motore e ruote che rimbalzavano sul convertitore
    std::vector<std::future<double>> f;
    for (const Scheda& di_serie : catalogo())
        f.push_back(std::async(std::launch::async, [di_serie] {
            Scheda s = di_serie;
            s.motore.coppia *= 1.5;
            s.motore.potenza *= 1.5;
            s.trasmissione.tipo = TipoCambio::automatico;
            s.trasmissione.rapporti = {3.82, 2.63, 1.45, 1.0};
            s.trasmissione.cambiate.clear();
            s.trasmissione.omega_stallo = 1600 * PI / 30;
            s.trasmissione.moltiplicazione = 1.5;
            s.trasmissione.ponte = 4.56;
            // Regola di Hale: il quarto di miglio che ci si aspetta da peso e potenza
            const double libbre_hp = (s.telaio.massa + s.telaio.carico_prova) * 2.2046 / (Motore(s.motore).potenza_massima() / 745.7);
            const double t = prova_scatto(s).t_quarto;
            return t > 0.0 ? t / (5.825 * std::cbrt(libbre_hp)) : 99.0;
        }));
    for (std::size_t i = 0; i < f.size(); ++i) {
        const double scarto = f[i].get();
        CHECK_MESSAGE(scarto < 1.35, catalogo()[i].id << ": " << scarto << " volte il tempo atteso");
    }
}

TEST_CASE("determinismo: stessi comandi, stesso stato fino all'ultimo bit") {
    const auto corri = [](const Scheda& s) {
        Veicolo v(s);
        Pilota p(Aiuti::sportivo());
        for (int i = 0; i < 240 * 20; ++i) {
            ComandiGiocatore g;
            g.gas = i % 700 < 500 ? 1.0 : 0.0;
            g.freno = i % 700 > 600 ? 0.8 : 0.0;
            g.sterzo = std::sin(i * 0.004);
            g.cambio = i % 900 == 899 ? 1 : 0;
            v.passo(p.traduci(g, v, PASSO));
        }
        return v.stato();
    };
    for (const Scheda& s : catalogo()) {
        const StatoVeicolo a = corri(s), b = corri(s);
        CHECK_MESSAGE((a.x == b.x && a.y == b.y && a.r == b.r && a.omega_motore == b.omega_motore && a.carburante == b.carburante), s.id);
        CHECK(a.ruote[PS].gomma.temperatura == b.ruote[PS].gomma.temperatura);
    }
}

TEST_CASE("stabilità: comandi a caso, buche e fondo scivoloso non fanno esplodere nulla") {
    std::vector<std::future<int>> f;
    for (const Scheda& s : catalogo())
        f.push_back(std::async(std::launch::async, [&s] {
            for (unsigned seme = 1; seme <= 12; ++seme) {
                std::mt19937 g(seme);
                const auto caso = [&](double a, double b) { return a + (b - a) * (static_cast<double>(g()) / 4294967296.0); };
                Veicolo v(s);
                Comandi c;
                Fondo suolo;
                for (int i = 0; i < 240 * 40; ++i) {
                    if (i % 60 == 0) {
                        c.gas = caso(-0.2, 1.2);
                        c.freno = caso(-1.5, 1.2);
                        c.sterzo = caso(-1, 1);
                        c.frizione = caso(-1, 1);
                        c.freno_a_mano = caso(-3, 1);
                        c.marcia = static_cast<int>(caso(-1, 5.99));
                        c.avviamento = true;
                        for (double& a : suolo.aderenza) a = caso(0.05, 1.0);
                        suolo.pendenza = caso(-0.15, 0.15);
                        suolo.inclinazione = caso(-0.1, 0.1);
                    }
                    if (i % 24 == 0)
                        for (double& q : suolo.quota) q = caso(-0.02, 0.02);
                    v.passo(c, suolo);
                    if (!sano(v.stato())) return static_cast<int>(seme);
                }
            }
            return 0;
        }));
    for (std::size_t i = 0; i < f.size(); ++i) CHECK_MESSAGE(f[i].get() == 0, catalogo()[i].id);
}

TEST_CASE("ferma: in piano non striscia, in salita con il freno resta dov'è") {
    for (const Scheda& s : catalogo())
        for (const double pendenza : {0.0, 0.12}) {
            Veicolo v(s);
            Comandi c;
            c.freno = pendenza > 0 ? 1.0 : 0.0;
            c.marcia = 0;
            Fondo f;
            f.pendenza = pendenza;
            for (int i = 0; i < 240 * 20; ++i) v.passo(c, f);
            CHECK_MESSAGE(std::hypot(v.stato().x, v.stato().y) < 0.05, s.id << " pendenza " << pendenza);
            CHECK(v.stato().acceso);
        }
}

TEST_CASE("carichi: la somma sulle ruote è il peso, e in partenza passa dietro") {
    const Scheda& s = auto_(MUSTANG);
    Veicolo v(s);
    Comandi c;
    c.marcia = 0;
    for (int i = 0; i < 2400; ++i) v.passo(c);
    double somma = 0;
    for (const StatoRuota& r : v.stato().ruote) somma += r.carico;
    CHECK(somma == doctest::Approx(v.massa() * GRAVITA).epsilon(0.002));
    Pilota p;
    ComandiGiocatore g;
    g.gas = 1;
    for (int i = 0; i < 480; ++i) v.passo(p.traduci(g, v, PASSO));
    CHECK(v.stato().ruote[PS].carico + v.stato().ruote[PD].carico > 1.1 * (v.carico_statico(PS) + v.carico_statico(PD)));
}

TEST_CASE("aiuti: tutto gas e volante a fondo in curva, l'auto non si gira, asciutto e bagnato") {
    for (const Scheda& s : catalogo())
        for (const double da : {10.0, 14.0, 18.0, 22.0, 26.0, 32.0})
            for (const double fondo : {1.0, 0.6}) {
                Veicolo v(s);
                v.lancia(da, 2);
                Pilota p(Aiuti::turismo());
                Fondo f;
                f.aderenza.fill(fondo);
                ComandiGiocatore g;
                g.gas = 1;
                g.sterzo = 1;
                double peggiore = 0;
                for (int i = 0; i < 240 * 12; ++i) {
                    if (i == 240 * 6) g.sterzo = -1;   // cambio di direzione improvviso
                    v.passo(p.traduci(g, v, PASSO, f), f);
                    if (v.stato().u > 3) peggiore = std::max(peggiore, std::abs(std::atan2(v.stato().v, v.stato().u)));
                }
                CHECK_MESSAGE(peggiore < 0.45, s.id << " da " << da << " m/s, fondo " << fondo << ": " << peggiore * 57.3 << " gradi");
            }
}

namespace {
struct Frenata {
    double spazio = 0.0;
    bool blocca = false;      // una ruota che gira a meno di metà della strada mentre l'auto va ancora forte
    double assetto = 0.0;     // angolo massimo fra muso e traiettoria, rad
};
// Da 60 miglia/h; pedale negativo: con l'aiuto. Lo sterzo dà una curva leggera
Frenata frena(const Scheda& s, double pedale, double fondo, double sterzo = 0.0) {
    Veicolo v(s, s.telaio.carico_prova);
    const int marcia = static_cast<int>(s.trasmissione.rapporti.size());   // in prima il freno motore falserebbe la misura
    v.lancia(60 * MIGLIA_H, marcia);
    Pilota p(Aiuti::turismo());
    Fondo f;
    f.aderenza.fill(fondo);
    Frenata r;
    for (int i = 0; i < 240 * 40 && v.stato().u > 0.05; ++i) {
        ComandiGiocatore g;
        g.freno = i > 240 || sterzo == 0.0 ? 1.0 : 0.0;
        g.sterzo = sterzo;
        Comandi c = p.traduci(g, v, PASSO, f);
        if (pedale >= 0) c.freno = pedale * g.freno;
        c.marcia = marcia;
        c.frizione = 1;
        v.passo(c, f);
        // Non basta cercare la ruota ferma: con un automatico il minimo fa girare le motrici anche quando slittano al 60%
        for (const StatoRuota& w : v.stato().ruote) r.blocca = r.blocca || (v.stato().u > 6 && w.omega * s.gomme.raggio < 0.5 * v.stato().u);
        if (v.stato().u > 6) r.assetto = std::max(r.assetto, std::abs(std::atan2(v.stato().v, v.stato().u)));
    }
    r.spazio = v.stato().percorso;
    return r;
}
}  // namespace

namespace {
// Il Turismo già in marcia, con la marcia più bassa che tiene il motore sotto la quota data del regime di potenza
struct InMarcia {
    Veicolo v;
    Pilota p{Aiuti::turismo()};
    ComandiGiocatore g;
    InMarcia(const Scheda& s, double velocita, double quota) : v(s) {
        int m = 1;
        const int ultima = static_cast<int>(s.trasmissione.rapporti.size());
        while (m < ultima && velocita / s.gomme.raggio * v.rapporto(m) > quota * s.motore.omega_potenza) ++m;
        v.lancia(velocita, m);
        for (int i = 0; i < 400; ++i) {   // il tempo in cui vale la scelta a mano
            g.cambio = i == 0 ? m - 1 : 0;
            g.gas = v.velocita() < velocita ? 0.8 : 0.5;
            passo();
        }
    }
    void passo() { v.passo(p.traduci(g, v, PASSO)); }
    int marcia() const { return v.stato().marcia; }
};
}  // namespace

TEST_CASE("aiuti: con il cambio manuale in staccata si scala e basta, senza andare fuori giri") {
    for (const Scheda& s : catalogo()) {
        if (s.trasmissione.tipo != TipoCambio::manuale) continue;
        for (const double da : {14.0, 20.0, 28.0})
            for (const double pedale : {0.1, 0.4, 0.9}) {
                InMarcia a(s, da, 0.9);
                a.g.gas = 0;
                a.g.freno = pedale;
                int prima = a.marcia(), salite = 0;
                double giri = 0;
                for (int i = 0; i < 240 * 20 && a.v.velocita() > 8; ++i) {
                    a.passo();
                    salite += a.marcia() > prima;
                    prima = a.marcia();
                    giri = std::max(giri, a.v.stato().omega_motore);
                }
                INFO(s.id << " da " << da << " m/s con il freno a " << pedale << ": in " << prima << "ª a " << a.v.velocita() * 3.6 << " km/h");
                CHECK(salite == 0);
                CHECK(giri < s.motore.omega_massimo);
                // In seconda, a meno che sia già troppo: con i rapporti corti del Tipo 2, o i 2.900 giri della Model A, la terza qui è quella giusta
                const bool troppo = prima == 3 && a.v.velocita() / s.gomme.raggio * a.v.rapporto(2) > 0.5 * s.motore.omega_massimo;
                CHECK((prima <= 2 || troppo));
            }
    }
}

TEST_CASE("aiuti: alzando il piede il manuale tiene la marcia un secondo, l'automatico sale subito") {
    const auto sale = [](const char* id) {   // s da quando si lascia il gas alla prima cambiata in su
        InMarcia a(auto_(id), 17, 0.9);
        const int prima = a.marcia();
        a.g.gas = 0;
        int i = 0;
        for (; i < 240 * 6 && a.marcia() <= prima; ++i) a.passo();
        return i * PASSO;
    };
    for (const char* id : {MUSTANG, "chevrolet_corvette_sting_ray_1963", "chevrolet_chevelle_ss_1968"}) {
        CHECK(sale(id) > 0.95);
        CHECK(sale(id) < 1.3);
    }
    CHECK(sale("dodge_charger_1966") < 0.3);
}

TEST_CASE("aiuti: chi scala fa la doppietta, e la frizione non chiede i giri alle ruote") {
    for (const Scheda& s : catalogo()) {
        if (s.trasmissione.tipo != TipoCambio::manuale) continue;
        InMarcia a(s, 14, 0.85);
        a.g.gas = 0.3;
        for (int i = 0; i < 240; ++i) a.v.passo(a.p.traduci(a.g, a.v, PASSO));
        const int prima = a.v.stato().marcia;
        if (prima < 2) continue;
        double slitta = 0;
        for (int i = 0; i < 480; ++i) {
            a.g.cambio = i == 0 ? -1 : 0;
            a.v.passo(a.p.traduci(a.g, a.v, PASSO));
            for (const StatoRuota& r : a.v.stato().ruote) slitta = std::min(slitta, r.gomma.scorrimento);
        }
        CHECK_MESSAGE(slitta > -0.06, s.id << " scala da " << prima << ": " << slitta);
    }
}

TEST_CASE("aiuti: scalando in curva sullo scivoloso la coda si allarga poco, e nessuna auto si gira") {
    std::vector<std::future<std::array<double, 2>>> f;
    for (const Scheda& s : catalogo())
        if (s.trasmissione.tipo == TipoCambio::manuale)
            f.push_back(std::async(std::launch::async, [&s] {
                std::array<double, 2> r{};   // gradi fra muso e traiettoria: il massimo e la media dei massimi
                for (const double da : {12.0, 15.0, 18.0, 21.0, 25.0, 29.0, 33.0})
                    for (const double pedale : {0.05, 0.3, 0.6, 1.0})
                        for (const double sterzo : {0.8, 1.0}) {
                            InMarcia a(s, da, 0.85);
                            Fondo fondo;
                            fondo.aderenza.fill(0.6);
                            a.g.gas = 0;
                            a.g.freno = pedale;
                            a.g.sterzo = sterzo;
                            double storta = 0;
                            for (int i = 0; i < 240 * 8 && a.v.velocita() > 3; ++i) {
                                a.v.passo(a.p.traduci(a.g, a.v, PASSO, fondo), fondo);
                                storta = std::max(storta, std::abs(std::atan2(a.v.stato().v, std::max(1.0, a.v.stato().u))) * 180 / PI);
                            }
                            r[0] = std::max(r[0], storta);
                            r[1] += storta / 56;
                        }
                return r;
            }));
    double media = 0;
    for (auto& x : f) {
        const auto r = x.get();
        CHECK(r[0] < 27);
        media += r[1] / static_cast<double>(f.size());
    }
    CHECK(media < 13.6);   // 13,0; se scalando non si facesse la doppietta, 14,1
}

TEST_CASE("aiuti: la frenata assistita vale quella del miglior pedale che non blocca, asciutto e bagnato") {
    std::vector<std::future<std::string>> f;
    for (const Scheda& s : catalogo())
        for (const double fondo : {1.0, 0.55})
            f.push_back(std::async(std::launch::async, [&s, fondo] {
                double migliore = 1e9;
                for (double p = 0.2; p <= 1.0; p += 0.04)
                    if (const Frenata x = frena(s, p, fondo); !x.blocca) migliore = std::min(migliore, x.spazio);
                const Frenata a = frena(s, -1, fondo);
                const bool bene = !a.blocca && a.spazio < 1.05 * migliore;
                return bene ? std::string() : s.id + " fondo " + std::to_string(fondo) + ": " + std::to_string(a.spazio) + " contro " + std::to_string(migliore) + (a.blocca ? ", blocca" : "");
            }));
    for (auto& x : f) CHECK(x.get() == "");
}

TEST_CASE("aiuti: frenando in curva l'auto resta dritta") {
    for (const Scheda& s : catalogo()) {
        const Frenata a = frena(s, -1, 1.0, 0.5);
        CHECK_MESSAGE(a.assetto < 0.20, s.id << " " << a.assetto * 57.3 << " gradi con l'aiuto, " << frena(s, 1, 1.0, 0.5).assetto * 57.3 << " senza");
    }
}

TEST_CASE("freni: dieci frenate di fila allungano gli spazi") {
    CHECK(prova_frenata(auto_(MUSTANG), 80 * MIGLIA_H, 8) > prova_frenata(auto_(MUSTANG), 80 * MIGLIA_H, 1));
}

TEST_CASE("freni: caldi da prima frenano meno, e un'auto rimessa in strada se li porta dietro") {
    const auto ferma = [](double gradi) {   // m per fermarsi da 60 mph
        Veicolo v(auto_(MUSTANG));
        v.freni({gradi, gradi, gradi, gradi});
        v.lancia(60 * MIGLIA_H, 3);
        Comandi c;
        c.marcia = 0;
        c.freno = 0.5;                       // sotto il bloccaggio: conta quanto rende il freno
        for (int i = 0; i < 240 * 60 && v.velocita() > 0.5; ++i) v.passo(c);
        return v.stato().percorso;
    };
    const double freddi = ferma(20), tiepidi = ferma(120), stanchi = ferma(300);
    CHECK(tiepidi == doctest::Approx(freddi).epsilon(0.03));
    CHECK(stanchi > 1.15 * freddi);
    Veicolo v(auto_(MUSTANG));
    v.freni({250, std::nan(""), 5000, 90});
    CHECK(v.stato().ruote[0].freno == 250);
    CHECK(v.stato().ruote[1].freno == 20);
    CHECK(v.stato().ruote[2].freno == 900);
}

TEST_CASE("motore: consuma, si spegne se la frizione si lascia di colpo, riparte") {
    Veicolo v(auto_(FORD));
    Comandi c;
    c.marcia = 3;
    c.freno = 1;
    for (int i = 0; i < 240; ++i) v.passo(c);
    CHECK_FALSE(v.stato().acceso);
    c.marcia = 0;
    c.avviamento = true;
    for (int i = 0; i < 240; ++i) v.passo(c);
    CHECK(v.stato().acceso);
    CHECK(v.stato().carburante > 0);
}
