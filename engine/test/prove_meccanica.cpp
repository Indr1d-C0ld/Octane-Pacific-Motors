// Trazione davanti e integrale, semiassi oscillanti, turbo e compressore, giunto idraulico, raffreddamento ad aria.
// Le auto campione, quando servono, stanno in test/campioni e non fanno parte del catalogo del gioco.
#include "doctest/doctest.h"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <functional>
#include <future>
#include <random>
#include <sstream>
#include <string>

#include <unistd.h>

#include "nucleo/aiuti.hpp"
#include "nucleo/collaudo.hpp"

using namespace octane;
namespace fs = std::filesystem;

namespace {

// Oggi nessuna: le auto campione sono arrivate tutte nel gioco, e senza file Git non tiene la cartella
const std::vector<Scheda>& campioni() {
    static const std::vector<Scheda> c = fs::is_directory(OCTANE_CAMPIONI) ? carica_catalogo(OCTANE_CAMPIONI) : std::vector<Scheda>{};
    return c;
}
const std::vector<Scheda>& catalogo() {
    static const std::vector<Scheda> c = carica_catalogo(OCTANE_DATI "/auto");
    return c;
}
// Prima i campioni, poi le auto del gioco: quando di un campione arriva la scheda vera, il campione si toglie
const Scheda& auto_(const char* id) {
    for (const auto* elenco : {&campioni(), &catalogo()})
        for (const Scheda& s : *elenco)
            if (s.id == id) return s;
    throw std::runtime_error(std::string("manca ") + id);
}
// Le auto di meccanica diversa, dovunque stia la loro scheda
const std::vector<Scheda>& diverse() {
    static const std::vector<Scheda> d = [] {
        std::vector<Scheda> v;
        for (const char* id : {"volkswagen_beetle_1963", "porsche_356_1960", "mini_cooper_s_1965", "oldsmobile_toronado_1966", "ford_bronco_1966", "oldsmobile_jetfire_1962", "chevrolet_corvair_corsa_1965", "studebaker_avanti_1963"}) v.push_back(auto_(id));
        return v;
    }();
    return d;
}
Collaudo prova(const char* id) { return collauda(auto_(id)); }

constexpr const char* MAGGIOLINO = "volkswagen_beetle_1963";
constexpr const char* PORSCHE = "porsche_356_1960";
constexpr const char* MINI = "mini_cooper_s_1965";
constexpr const char* TORONADO = "oldsmobile_toronado_1966";
constexpr const char* BRONCO = "ford_bronco_1966";
constexpr const char* JETFIRE = "oldsmobile_jetfire_1962";
constexpr const char* CORVAIR = "chevrolet_corvair_corsa_1965";
constexpr const char* AVANTI = "studebaker_avanti_1963";
constexpr const char* ROCKET = "oldsmobile_88_1949";

bool sano(const StatoVeicolo& s) {
    for (double x : {s.x, s.y, s.imbardata, s.u, s.v, s.r, s.z, s.beccheggio, s.rollio, s.omega_motore, s.carburante, s.sovrapressione, s.liquidi.acqua, s.liquidi.olio})
        if (!std::isfinite(x)) return false;
    return std::abs(s.u) < 120 && std::abs(s.v) < 80 && std::abs(s.r) < 15 && std::abs(s.rollio) < 0.6 && std::abs(s.beccheggio) < 0.6;
}

// In curva costante di 60 m, poi il volante resta dov'è e il gas cambia: raggio della traiettoria due secondi dopo
struct Traiettoria {
    StatoVeicolo regime;
    double raggio = 0.0;
};
Traiettoria curva(const Scheda& s, double g_laterali, double gas_dopo) {
    Veicolo v(s, s.telaio.carico_prova);
    const double raggio = 60.0, u = std::sqrt(g_laterali * GRAVITA * raggio);
    v.lancia(u, 2);
    Comandi c;
    c.marcia = 2;
    double integrale = 0.0;
    for (int i = 0; i < 240 * 8; ++i) {
        const StatoVeicolo& t = v.stato();
        const double errore = t.u / raggio - t.r;
        integrale = std::clamp(integrale + errore * PASSO * 0.6, -0.4, 0.4);
        c.sterzo = std::atan(s.telaio.passo / raggio) + integrale + 0.10 * errore;
        c.gas = std::clamp(0.10 + 0.35 * (u - t.u), 0.0, 1.0);
        v.passo(c);
    }
    Traiettoria r;
    r.regime = v.stato();
    c.gas = gas_dopo;
    for (int i = 0; i < 480; ++i) v.passo(c);
    r.raggio = v.stato().u / std::max(1e-3, v.stato().r);
    return r;
}

// L'errore del lettore se nella scheda la prima riga di quel campo diventa un'altra
std::string errore_con(const char* id, const std::string& campo, const std::string& riga) {
    std::ifstream f(std::string(OCTANE_CAMPIONI "/") + id + ".toml");
    if (!f) f = std::ifstream(std::string(OCTANE_DATI "/auto/") + id + ".toml");
    std::string t, r;
    bool trovato = false;
    while (std::getline(f, r)) {
        const bool questa = !trovato && r.starts_with(campo + " = ");
        t += (questa ? riga : r) + "\n";
        trovato = trovato || questa;
    }
    REQUIRE(trovato);
    const fs::path p = fs::temp_directory_path() / ("octane_campione_" + std::to_string(getpid()) + ".toml");
    std::ofstream(p) << t;
    std::string e;
    try {
        Scheda::carica(p.string());
    } catch (const std::exception& x) {
        e = x.what();
    }
    fs::remove(p);
    return e;
}

}  // namespace

TEST_CASE("campioni: contro le prove d'epoca") {
    auto mini = std::async(std::launch::async, prova, MINI), toro = std::async(std::launch::async, prova, TORONADO), jet = std::async(std::launch::async, prova, JETFIRE);
    auto corvair = std::async(std::launch::async, prova, CORVAIR), rocket = std::async(std::launch::async, prova, ROCKET), vw = std::async(std::launch::async, prova, MAGGIOLINO);
    auto porsche = std::async(std::launch::async, prova, PORSCHE);
    const auto vicino = [](const Intervallo& epoca, double valore, double quanto) { return std::abs(epoca.scarto(valore)) < quanto; };
    const Collaudo m = mini.get(), t = toro.get(), j = jet.get(), c = corvair.get(), r = rocket.get(), v = vw.get(), p = porsche.get();
    CHECK(vicino(auto_(MINI).prove.t_0_60, m.scatto.t_0_60, 0.10));
    CHECK(vicino(auto_(MINI).prove.v_massima, m.v_massima, 0.05));
    CHECK(vicino(auto_(TORONADO).prove.t_0_60, t.scatto.t_0_60, 0.05));
    CHECK(vicino(auto_(TORONADO).prove.v_quarto, t.scatto.v_quarto, 0.05));
    CHECK(vicino(auto_(TORONADO).prove.t_quarto, t.scatto.t_quarto, 0.03));
    CHECK(vicino(auto_(TORONADO).prove.v_massima, t.v_massima, 0.06));
    CHECK(vicino(auto_(TORONADO).prove.frenata_60, t.frenata_60, 0.06));
    CHECK(vicino(auto_(JETFIRE).prove.t_0_60, j.scatto.t_0_60, 0.05));
    CHECK(vicino(auto_(JETFIRE).prove.v_massima, j.v_massima, 0.05));
    CHECK(vicino(auto_(CORVAIR).prove.t_0_60, c.scatto.t_0_60, 0.05));      // la resa è tarata sulla sola velocità d'uscita
    CHECK(vicino(auto_(CORVAIR).prove.v_massima, c.v_massima, 0.05));
    const Accelerazione a = prova_scatto(auto_(AVANTI));   // lo 0–60 no: come le altre parte tardi nei primi metri
    CHECK(vicino(auto_(AVANTI).prove.t_quarto, a.t_quarto, 0.03));
    CHECK(vicino(auto_(AVANTI).prove.v_quarto, a.v_quarto, 0.03));
    CHECK(vicino(auto_(AVANTI).prove.t_0_60, a.t_0_60, 0.12));
    CHECK(vicino(auto_(ROCKET).prove.t_0_60, r.scatto.t_0_60, 0.05));
    CHECK(vicino(auto_(ROCKET).prove.v_massima, r.v_massima, 0.05));
    CHECK(vicino(auto_(MAGGIOLINO).prove.v_massima, v.v_massima, 0.05));
    CHECK(vicino(auto_(PORSCHE).prove.t_0_60, p.scatto.t_0_60, 0.06));
    CHECK(vicino(auto_(PORSCHE).prove.t_quarto, p.scatto.t_quarto, 0.03));
    CHECK(vicino(auto_(PORSCHE).prove.v_quarto, p.scatto.v_quarto, 0.03));   // la resa è tarata qui
    CHECK(vicino(auto_(PORSCHE).prove.v_massima, p.v_massima, 0.05));
    CHECK(v.sottosterzo < 0.5);          // motore dietro: neutra o sovrasterzante
    CHECK(p.sottosterzo < 0.5);
    CHECK(m.sottosterzo > v.sottosterzo + 1.0);
    CHECK(t.sottosterzo > v.sottosterzo + 1.0);
}

TEST_CASE("trazione: chi tira davanti slitta davanti, e in curva il gas allarga invece di far girare") {
    for (const char* id : {MINI, TORONADO}) {
        INFO(id);
        Veicolo v(auto_(id));
        Comandi c;
        c.marcia = 1;
        c.gas = 1.0;
        Fondo f;
        f.aderenza.fill(0.4);
        double davanti = 0.0, dietro = 0.0;
        for (int i = 0; i < 480; ++i) {
            c.frizione = std::max(0.0, 1.0 - i / 120.0);
            v.passo(c, f);
            davanti = std::max(davanti, v.stato().ruote[AS].impegno);
            dietro = std::max(dietro, v.stato().ruote[PS].impegno);
        }
        CHECK(v.motrice(AS));
        CHECK_FALSE(v.motrice(PS));
        CHECK(davanti > 1.5);
        CHECK(dietro < 0.5);
        CHECK(v.stato().u > 2.0);
        CHECK(curva(auto_(id), 0.5, 1.0).raggio > 70.0);
        CHECK(curva(auto_(id), 0.5, 0.0).raggio < 58.0);   // a gas chiuso rientra
    }
}

TEST_CASE("trazione: la stessa auto con le ruote motrici dall'altra parte non è più la stessa auto") {
    Scheda s = auto_(TORONADO);
    const double tira = curva(s, 0.5, 1.0).raggio;
    s.trasmissione.trazione = Trazione::posteriore;
    CHECK(curva(s, 0.5, 1.0).raggio < 0.7 * tira);
}

TEST_CASE("integrale: sale dove due ruote non bastano, e le ridotte entrano solo quasi da fermi") {
    const auto sali = [](bool integrale, bool ridotte) {
        Veicolo v(auto_(BRONCO));
        Pilota p(Aiuti::turismo());
        Fondo f;
        f.pendenza = 0.18;
        f.aderenza.fill(0.4);
        ComandiGiocatore g;
        g.gas = 1.0;
        g.integrale = integrale;
        g.ridotte = ridotte;
        for (int i = 0; i < 2400; ++i) v.passo(p.traduci(g, v, PASSO, f), f);
        return v.stato();
    };
    CHECK(sali(false, false).x < 0.0);
    CHECK(sali(true, false).x > 30.0);
    const StatoVeicolo corto = sali(false, true);
    CHECK(corto.x > 20.0);
    CHECK(corto.integrale);              // le ridotte portano con sé le quattro ruote motrici

    Veicolo v(auto_(BRONCO));
    const double lungo = v.rapporto(1);
    v.lancia(15.0, 2);
    Comandi c;
    c.marcia = 2;
    c.gas = 0.3;
    c.integrale = c.ridotte = true;
    for (int i = 0; i < 240; ++i) v.passo(c);
    CHECK(v.stato().integrale);
    CHECK_FALSE(v.stato().ridotte);      // a 50 km/h la leva non entra
    CHECK(std::abs(0.5 * (v.stato().ruote[AS].omega + v.stato().ruote[AD].omega) - 0.5 * (v.stato().ruote[PS].omega + v.stato().ruote[PD].omega)) < 0.05);
    v.lancia(0.0, 1);
    c = Comandi{};
    c.frizione = c.freno = 1.0;
    c.ridotte = true;
    c.marcia = 1;
    v.passo(c);
    CHECK(v.stato().ridotte);
    CHECK(v.rapporto(1) == doctest::Approx(lungo * auto_(BRONCO).trasmissione.ridotte));
}

TEST_CASE("integrale: chi non ce l'ha ignora le leve") {
    Veicolo v(auto_(JETFIRE));
    Comandi c;
    c.integrale = c.ridotte = true;
    c.marcia = 0;
    const double r = v.rapporto(1);
    for (int i = 0; i < 240; ++i) v.passo(c);
    CHECK_FALSE(v.stato().integrale);
    CHECK_FALSE(v.motrice(AS));
    CHECK(v.rapporto(1) == r);
}

TEST_CASE("semiassi: oscillanti, in curva la coda si alza, il peso resta il peso, e a gas chiuso si stringe") {
    for (const char* id : {MAGGIOLINO, PORSCHE}) {
        INFO(id);
        const Scheda& s = auto_(id);
        const Traiettoria piano = curva(s, 0.15, 0.0), forte = curva(s, 0.60, 0.0);
        CHECK(forte.regime.z > piano.regime.z + 0.004);
        double somma = 0.0;
        for (const StatoRuota& r : forte.regime.ruote) somma += r.carico;
        CHECK(somma == doctest::Approx((s.telaio.massa + s.telaio.carico_prova) * GRAVITA).epsilon(0.015));
        CHECK(forte.raggio < 45.0);
        // Con un retrotreno indipendente normale, allo stesso peso, la stessa manovra stringe meno e la cassa non sale
        Scheda n = s;
        n.post.semiasse = 0.0;
        n.post.centro_rollio = 0.10;
        const Traiettoria altra = curva(n, 0.60, 0.0);
        CHECK(altra.regime.z < forte.regime.z - 0.004);
        CHECK(altra.raggio > forte.raggio);
    }
}

TEST_CASE("semiassi: oscillanti, simmetrici a destra e a sinistra") {
    const auto gira = [](double verso) {
        Veicolo v(auto_(MAGGIOLINO));
        v.lancia(18.0, 3);
        Comandi c;
        c.marcia = 3;
        c.gas = 0.3;
        c.sterzo = 0.06 * verso;
        for (int i = 0; i < 960; ++i) v.passo(c);
        return v.stato();
    };
    const StatoVeicolo a = gira(1.0), b = gira(-1.0);
    CHECK(a.r == doctest::Approx(-b.r).epsilon(1e-6));
    CHECK(a.y == doctest::Approx(-b.y).epsilon(1e-6));
    CHECK(a.z == doctest::Approx(b.z).epsilon(1e-6));
}

TEST_CASE("turbo: la spinta arriva dopo, e prima ai giri alti che ai bassi") {
    const auto pressione = [](const char* id, double giri, double secondi) {
        const Scheda& s = auto_(id);
        Veicolo v(s);
        v.lancia(giri * PI / 30.0 * s.gomme.raggio / v.rapporto(3), 3);
        Comandi c;
        c.marcia = 3;
        c.gas = 0.1;
        for (int i = 0; i < 240; ++i) v.passo(c);
        c.gas = 1.0;
        for (int i = 0; i < static_cast<int>(secondi * 240); ++i) v.passo(c);
        return v.stato().sovrapressione;
    };
    for (const char* id : {JETFIRE, CORVAIR}) {
        INFO(id);
        const double piena = auto_(id).motore.sovrapressione;
        CHECK(pressione(id, 3000, 0.1) < 0.25 * piena);
        CHECK(pressione(id, 3000, 3.0) > 0.85 * piena);
        CHECK(pressione(id, 1500, 0.5) < 0.15 * piena);
    }
    // Il compressore a cinghia non aspetta: dopo un quarto di secondo la pressione è già quella del regime
    const Scheda& s = auto_(AVANTI);
    CHECK(pressione(AVANTI, 3200, 0.25) > 0.9 * Motore(s.motore).sovrapressione(3200 * PI / 30));
}

TEST_CASE("centrifugo: con il regolatore la pressione sale con il quadrato dei giri e poi si ferma, e i valori pubblicati restano") {
    Scheda s = auto_(AVANTI);
    s.motore.omega_soffio_pieno = 3500 * PI / 30;   // il compressore vero dell'Avanti non ha regolatore: qui gliene si mette uno che si ferma ben prima del regime di potenza
    DatiMotore libero = s.motore;
    libero.omega_soffio_pieno = 0.0;   // senza il campo cresce fino al regime di potenza
    const Motore con(s.motore), senza(libero);
    const double pieno = s.motore.omega_soffio_pieno, bar = s.motore.sovrapressione;
    CHECK(con.sovrapressione(0.5 * pieno) == doctest::Approx(0.25 * bar));
    CHECK(con.sovrapressione(pieno) == doctest::Approx(bar));
    CHECK(con.sovrapressione(1.4 * pieno) == doctest::Approx(bar));
    CHECK(senza.sovrapressione(pieno) < 0.6 * bar);
    CHECK(senza.sovrapressione(s.motore.omega_potenza) == doctest::Approx(bar));
    for (const Motore* m : {&con, &senza}) {
        CHECK(m->coppia_piena(s.motore.omega_coppia) == doctest::Approx(s.motore.coppia * s.motore.resa));
        CHECK(m->potenza_massima() == doctest::Approx(s.motore.potenza * s.motore.resa).epsilon(0.01));
    }
}

TEST_CASE("automatico che parte in seconda: con poco gas la prima non entra, con il pedale a fondo sì") {
    Scheda s = auto_(TORONADO);
    const auto guida = [](const Scheda& x, std::initializer_list<std::pair<double, double>> gas) {   // gas e secondi
        Veicolo v(x);
        Pilota p(Aiuti::turismo());
        ComandiGiocatore g;
        std::vector<int> marce;
        for (const auto& [quanto, secondi] : gas) {
            g.gas = quanto;
            int piu_bassa = 9;
            for (int i = 0; i < static_cast<int>(secondi * 240); ++i) {
                v.passo(p.traduci(g, v, PASSO));
                if (i > 120) piu_bassa = std::min(piu_bassa, v.stato().marcia);
            }
            marce.push_back(piu_bassa);
        }
        CHECK(v.stato().u > 3.0);
        return marce;
    };
    CHECK(guida(s, {{0.3, 2.0}}) == std::vector<int>{1});       // di serie parte in prima
    s.trasmissione.parte_in = 2;
    CHECK(guida(s, {{0.3, 3.0}}) == std::vector<int>{2});
    CHECK(guida(s, {{1.0, 1.5}}) == std::vector<int>{1});
    CHECK(guida(s, {{0.2, 1.5}, {1.0, 1.0}, {0.3, 2.0}}) == std::vector<int>{2, 1, 2});   // schiacci, scala; alzi, torna in seconda
    // Le prove su strada sono a gas a fondo: non cambiano
    CHECK(prova_scatto(s).t_quarto == prova_scatto(auto_(TORONADO)).t_quarto);
}

TEST_CASE("turbo: il ritardo costa tempo, e la potenza a regime resta quella pubblicata") {
    const Scheda& s = auto_(CORVAIR);
    const Motore m(s.motore);
    CHECK(m.potenza_massima() == doctest::Approx(s.motore.potenza * s.motore.resa).epsilon(0.02));
    CHECK(m.resa_soffio(s.motore.omega_potenza, s.motore.sovrapressione) == doctest::Approx(1.0));
    CHECK(m.resa_soffio(s.motore.omega_potenza, 0.0) == doctest::Approx(1.0 / (1.0 + s.motore.sovrapressione)));
    Scheda pronto = s;
    pronto.motore.ritardo_soffio = 0.05;
    CHECK(prova_scatto(s).t_0_60 > prova_scatto(pronto).t_0_60 + 0.3);
}

TEST_CASE("campioni: nessun motore supera la potenza dichiarata, nemmeno con il fuorigiri lontano") {
    for (const Scheda& s : diverse())
        for (const double oltre : {1.10, 1.25, 1.35, 1.45, 1.70}) {
            DatiMotore d = s.motore;
            d.omega_massimo = oltre * d.omega_potenza;
            const Motore m(d);
            CHECK_MESSAGE(m.potenza_massima() == doctest::Approx(d.potenza * d.resa).epsilon(0.01), s.id << " " << oltre);
        }
}

TEST_CASE("turbo: finita la miscela non spinge più, e si può rabboccare") {
    Scheda s = auto_(JETFIRE);
    const auto corri = [](Veicolo& v) {
        v.lancia(18.0, 3);   // 2.900 giri, dove il turbo spinge
        Comandi c;
        c.marcia = 3;
        c.gas = 1.0;
        for (int i = 0; i < 960; ++i) v.passo(c);
        return v.stato().u;
    };
    Veicolo piena(s);
    const double con = corri(piena);
    CHECK(piena.stato().liquidi.miscela < s.liquidi.miscela);
    s.liquidi.miscela = 0.001;
    Veicolo secca(s);
    const double senza = corri(secca);
    CHECK(secca.stato().liquidi.miscela == 0.0);
    CHECK(secca.stato().sovrapressione < SOFFIO_A_SECCO + 0.002);
    CHECK(senza < con - 1.0);
    CHECK(secca.stato().acceso);         // resta un motore aspirato, non si ferma
    CHECK(secca.rabbocca(5.0) == doctest::Approx(0.001));
    CHECK(secca.rabbocca(5.0) == 0.0);
}

TEST_CASE("giunto: idraulico, non moltiplica la coppia, e in piano al minimo l'auto striscia avanti") {
    const Scheda& s = auto_(ROCKET);
    const Convertitore giunto(s.trasmissione.omega_stallo, s.motore.coppia * s.motore.resa, s.trasmissione.moltiplicazione);
    for (const double sr : {0.0, 0.3, 0.6, 0.9}) {
        const ConvertitoreIstante i = giunto.istante(200.0, 200.0 * sr);
        CHECK(i.coppia_turbina == doctest::Approx(i.coppia_pompa));
    }
    Veicolo v(s);
    Comandi c;
    c.marcia = 1;
    for (int i = 0; i < 1200; ++i) v.passo(c);
    CHECK(v.stato().u > 0.3);
    CHECK(v.stato().acceso);
    // In terza, dove le gomme non sono il limite, un convertitore che moltiplica parte più forte
    const auto parte = [](const Scheda& x) {
        Veicolo a(x);
        Comandi g;
        g.marcia = 3;
        g.gas = 1.0;
        for (int i = 0; i < 720; ++i) a.passo(g);
        return a.stato().u;
    };
    Scheda con = s;
    con.trasmissione.moltiplicazione = 2.1;
    CHECK(parte(con) > 1.25 * parte(s));
}

TEST_CASE("ad aria: niente acqua che bolle, teste e olio seguono la ventola") {
    for (const char* id : {MAGGIOLINO, PORSCHE, CORVAIR}) {
        INFO(id);
        const Scheda& s = auto_(id);
        const Motore m(s.motore);
        const Liquidi l(s.liquidi, m);
        const auto a_lungo = [&](double giri, double kmh, double carico, double minuti, double ambiente) {
            StatoLiquidi t = l.a_regime();
            const double w = giri * PI / 30.0, litri = m.consumo(w, carico * m.coppia_piena(w)) * 0.05;
            for (int i = 0; i < static_cast<int>(minuti * 1200); ++i) l.avanza(t, {w, litri, kmh / 3.6, ambiente, 0.0}, m, 0.05);
            return t;
        };
        const double giri = s.motore.omega_potenza * 30.0 / PI;
        const StatoLiquidi viaggio = a_lungo(0.8 * giri, 88, 0.45, 30, 20), salita = a_lungo(0.8 * giri, 40, 1.0, 20, 35);
        CHECK(viaggio.acqua > 85.0);
        CHECK(viaggio.acqua < 160.0);
        CHECK(viaggio.olio > 60.0);
        CHECK(viaggio.olio < 110.0);
        CHECK(salita.acqua > viaggio.acqua + 30.0);
        CHECK(salita.acqua < 260.0);
        CHECK(salita.olio < 175.0);
        CHECK_FALSE(salita.bolle);
        // Con gli stessi giri la velocità conta poco: è la ventola a fare l'aria
        CHECK(a_lungo(0.8 * giri, 0, 0.45, 30, 20).acqua < viaggio.acqua + 45.0);
    }
}

TEST_CASE("campioni: stessi comandi stesso stato, comandi a caso senza esplosioni, ferme restano ferme") {
    std::vector<std::future<int>> f;
    for (const Scheda& s : diverse())
        f.push_back(std::async(std::launch::async, [&s] {
            const auto corri = [&s](unsigned seme, bool& bene) {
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
                        c.integrale = caso(0, 1) > 0.5;
                        c.ridotte = caso(0, 1) > 0.6;
                        for (double& a : suolo.aderenza) a = caso(0.05, 1.0);
                        suolo.pendenza = caso(-0.15, 0.15);
                        suolo.inclinazione = caso(-0.1, 0.1);
                    }
                    if (i % 24 == 0)
                        for (double& q : suolo.quota) q = caso(-0.02, 0.02);
                    v.passo(c, suolo);
                    if (!sano(v.stato())) bene = false;
                }
                return v.stato();
            };
            bool bene = true;
            for (unsigned seme = 1; seme <= 12; ++seme) corri(seme, bene);
            if (!bene) return 1;
            const StatoVeicolo a = corri(77, bene), b = corri(77, bene);
            if (a.x != b.x || a.y != b.y || a.omega_motore != b.omega_motore || a.sovrapressione != b.sovrapressione || a.liquidi.olio != b.liquidi.olio) return 2;
            for (const double pendenza : {0.0, 0.12}) {
                Veicolo v(s);
                Comandi c;
                c.marcia = 0;
                c.freno = pendenza > 0.0 ? 1.0 : 0.0;
                Fondo p;
                p.pendenza = pendenza;
                for (int i = 0; i < 240 * 20; ++i) v.passo(c, p);
                if (std::hypot(v.stato().x, v.stato().y) > 0.05) return 3;
            }
            return 0;
        }));
    for (std::size_t i = 0; i < f.size(); ++i) CHECK_MESSAGE(f[i].get() == 0, diverse()[i].id);
}

TEST_CASE("Turismo: in curva col gas le auto nuove non si girano") {
    std::vector<std::future<int>> f;
    for (const Scheda& s : diverse())
        f.push_back(std::async(std::launch::async, [&s] {
            int girate = 0;
            for (const double u : {12.0, 20.0, 28.0, 35.0})
                for (const double sterzo : {0.3, 0.6, 1.0})
                    for (const double aderenza : {1.0, 0.6})
                        for (const bool stacca : {false, true}) {
                            Veicolo v(s);
                            v.lancia(u, u < 16.0 ? 2 : 3);
                            Pilota p(Aiuti::turismo());
                            Fondo suolo;
                            suolo.aderenza.fill(aderenza);
                            ComandiGiocatore g;
                            for (int i = 0; i < 240 * 8; ++i) {
                                g.sterzo = i % 960 < 600 ? sterzo : -sterzo;
                                g.gas = stacca && i % 600 >= 300 ? 0.0 : 1.0;
                                v.passo(p.traduci(g, v, PASSO, suolo), suolo);
                                if (std::abs(v.stato().v) > std::abs(v.stato().u) + 1.0) {
                                    ++girate;
                                    break;
                                }
                            }
                        }
            return girate;
        }));
    for (std::size_t i = 0; i < f.size(); ++i) CHECK_MESSAGE(f[i].get() == 0, diverse()[i].id);
}

TEST_CASE("schede: i campi nuovi si controllano come gli altri") {
    CHECK(errore_con(MINI, "trazione", "trazione = \"posteriore\"").empty());
    CHECK(errore_con(MINI, "trazione", "trazione = \"laterale\"").find("trazione") != std::string::npos);
    CHECK(errore_con(MINI, "trazione", "trazione = \"anteriore\"\nridotte = 2.0").find("ridotte") != std::string::npos);
    CHECK(errore_con(BRONCO, "ridotte", "ridotte = 9").find("ridotte") != std::string::npos);
    CHECK(errore_con(JETFIRE, "soffio", "soffio = \"mantice\"").find("soffio") != std::string::npos);
    CHECK(errore_con(JETFIRE, "soffio_giri", "soffio_giri = 3500").find("soffio_giri") != std::string::npos);
    CHECK(errore_con(AVANTI, "soffio", "soffio = \"centrifugo\"\nsoffio_giri = 1500").find("sconosciuto") != std::string::npos);
    CHECK(errore_con(AVANTI, "soffio_pieno_giri", "soffio_pieno_giri = 300").find("soffio_pieno_giri") != std::string::npos);
    CHECK(errore_con(JETFIRE, "soffio_giri", "soffio_giri = 1000\nsoffio_pieno_giri = 3000").find("sconosciuto") != std::string::npos);
    CHECK(errore_con(TORONADO, "tipo", "tipo = \"automatico\"\nparte_in = 2").empty());
    CHECK(errore_con(TORONADO, "tipo", "tipo = \"automatico\"\nparte_in = 3").find("parte_in") != std::string::npos);
    CHECK(errore_con(MINI, "tipo", "tipo = \"manuale\"\nparte_in = 2").find("sconosciuto") != std::string::npos);
    CHECK(errore_con(MAGGIOLINO, "semiasse_mm", "semiasse_mm = 700").find("semiasse_mm") != std::string::npos);
    CHECK(errore_con(MAGGIOLINO, "semiasse_mm", "semiasse_mm = 560\ncentro_rollio_mm = 300").find("centro_rollio_mm") != std::string::npos);
    CHECK(errore_con(CORVAIR, "acqua_l", "acqua_l = 1").find("acqua_l") != std::string::npos);
}
