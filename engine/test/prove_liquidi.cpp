#include "doctest/doctest.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>
#include <string>
#include <vector>

#include "nucleo/aiuti.hpp"
#include "nucleo/veicolo.hpp"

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

// Solo motore e liquidi, a passo lungo: per arrivare a regime senza simulare mezz'ora di strada
StatoLiquidi a_lungo(const Scheda& s, double giri, double kmh, double carico, double minuti, double ambiente, bool freddo = false) {
    const Motore m(s.motore);
    const Liquidi l(s.liquidi, m);
    StatoLiquidi t = freddo ? l.a_freddo(ambiente) : l.a_regime();
    const double w = giri * PI / 30.0, h = 0.05;
    const double coppia = carico * m.coppia_piena(w);
    for (int i = 0; i < minuti * 60 / h; ++i) {
        t.benzina = s.liquidi.serbatoio;
        l.avanza(t, {w, m.consumo(w, coppia) * h, kmh / 3.6, ambiente}, m, h);
    }
    return t;
}
double giri_a(const Scheda& s, double kmh) { return kmh / 3.6 / s.gomme.raggio * s.trasmissione.ponte * s.trasmissione.rapporti.back() * 30.0 / PI; }

}  // namespace

TEST_CASE("acqua: in viaggio sta vicino al termostato e l'olio un po' sopra o sotto") {
    for (const Scheda& s : catalogo()) {
        const StatoLiquidi t = a_lungo(s, giri_a(s, 88), 88, 0.30, 40, 20);
        INFO(s.id << " acqua " << t.acqua << " olio " << t.olio << " pressione " << t.pressione_olio);
        CHECK(t.acqua > 55);
        CHECK(t.acqua < (s.liquidi.acqua > 0.0 ? 95 : 140));   // ad aria è la temperatura delle teste
        CHECK(t.olio > 60);
        CHECK(t.olio < 115);
        CHECK_FALSE(t.bolle);
    }
}

TEST_CASE("acqua: a freddo si scalda in qualche minuto") {
    for (const Scheda& s : catalogo()) {
        const double prima = a_lungo(s, 1800, 50, 0.25, 1, 10, true).acqua, poi = a_lungo(s, 1800, 50, 0.25, 15, 10, true).acqua;
        INFO(s.id << " dopo un minuto " << prima << ", dopo un quarto d'ora " << poi);
        CHECK(prima < 45);
        CHECK(poi > (s.liquidi.termostato > 0 ? std::min(70.0, s.liquidi.termostato) : 42));   // senza termostato, d'inverno resta tiepida
    }
}

TEST_CASE("acqua: tirate a lungo d'estate bollono solo le auto senza un vero tappo a pressione") {
    for (const Scheda& s : catalogo()) {
        const StatoLiquidi t = a_lungo(s, s.motore.omega_potenza * 30 / PI, 97, 1.0, 30, 35);
        INFO(s.id << " acqua " << t.acqua << " olio " << t.olio);
        CHECK(t.bolle == (s.liquidi.ebollizione < 105.0));   // le due Ford del 1932 e la Styleline: tappo semplice o da poche libbre
        CHECK(t.olio < 150);
    }
}

TEST_CASE("olio: la pressione sale con i giri, la valvola la ferma, il freddo la alza") {
    for (const Scheda& s : catalogo()) {
        const double minimo = s.motore.omega_minimo * 30 / PI;
        const StatoLiquidi fermo = a_lungo(s, minimo, 0, 0.03, 15, 20), corsa = a_lungo(s, 2000, 80, 0.3, 15, 20), alto = a_lungo(s, 4000, 120, 0.6, 15, 20);
        const StatoLiquidi freddo = a_lungo(s, minimo, 0, 0.03, 0.2, 5, true);
        INFO(s.id << " minimo " << fermo.pressione_olio << " a 2000 " << corsa.pressione_olio << " a 4000 " << alto.pressione_olio << " freddo " << freddo.pressione_olio);
        CHECK(fermo.pressione_olio < corsa.pressione_olio);
        CHECK(corsa.pressione_olio < alto.pressione_olio + 0.15);
        CHECK(alto.pressione_olio <= s.liquidi.olio_valvola);
        CHECK(freddo.pressione_olio > fermo.pressione_olio);
        CHECK(fermo.pressione_olio > 0.25);
    }
    // 289 Ford: 35-55 libbre a caldo, a 2.000 giri
    const double libbre = a_lungo(auto_("ford_mustang_fastback_1965"), 2000, 80, 0.3, 30, 20).pressione_olio * 14.504;
    CHECK(libbre > 35);
    CHECK(libbre < 55);
}

TEST_CASE("benzina: scende di quanto si brucia, il pieno si ferma al bordo") {
    Veicolo v(auto_("ford_mustang_fastback_1965"));
    const double pieno = v.stato().liquidi.benzina;
    CHECK(pieno == v.scheda().liquidi.serbatoio);
    Comandi c;
    c.gas = 1.0;
    c.marcia = 1;
    for (int i = 0; i < 2400; ++i) v.passo(c);
    CHECK(v.stato().liquidi.benzina < pieno);
    CHECK(pieno - v.stato().liquidi.benzina == doctest::Approx(v.stato().carburante).epsilon(1e-9));
    CHECK(v.rifornisci(500) == doctest::Approx(v.stato().carburante).epsilon(1e-9));
    CHECK(v.stato().liquidi.benzina == doctest::Approx(pieno));
}

TEST_CASE("benzina: a secco il motore si spegne e non riparte finché non se ne mette") {
    Veicolo v(auto_("ford_mustang_fastback_1965"));
    StatoLiquidi quasi = v.stato().liquidi;
    quasi.benzina = 0.01;
    v.liquidi(quasi);
    Comandi c;
    c.gas = 0.8;
    c.marcia = 0;
    for (int i = 0; i < 240 * 20; ++i) v.passo(c);
    CHECK(v.stato().liquidi.benzina == 0.0);
    CHECK_FALSE(v.stato().acceso);
    CHECK(v.stato().liquidi.pressione_olio < 0.05);
    c.avviamento = true;
    v.passo(c);
    CHECK_FALSE(v.stato().acceso);
    v.rifornisci(5);
    for (int i = 0; i < 240; ++i) v.passo(c);
    CHECK(v.stato().acceso);
    CHECK(v.stato().liquidi.pressione_olio > 0.5);
}

TEST_CASE("freddo: una notte ferma non tocca la benzina") {
    Veicolo v(auto_("ford_v8_tudor_1932"));
    v.raffredda(8);
    CHECK(v.stato().liquidi.acqua == 8.0);
    CHECK(v.stato().liquidi.pressione_olio == 0.0);
    CHECK_FALSE(v.stato().acceso);
    CHECK(v.stato().liquidi.benzina == v.scheda().liquidi.serbatoio);
}
