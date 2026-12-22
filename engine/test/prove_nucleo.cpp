#include "doctest/doctest.h"

#include <cmath>

#include "nucleo/curva.hpp"
#include "nucleo/freni.hpp"
#include "nucleo/gomma.hpp"
#include "nucleo/motore.hpp"
#include "nucleo/trasmissione.hpp"

using namespace octane;

TEST_CASE("curva: passa per i nodi, tiene gli estremi e rispetta le pendenze") {
    const Curva c({{0, 1, 0}, {2, 5, 1}, {4, 3, 0}});
    CHECK(c(0) == doctest::Approx(1));
    CHECK(c(2) == doctest::Approx(5));
    CHECK(c(-3) == doctest::Approx(1));
    CHECK(c(9) == doctest::Approx(3));
    CHECK((c(2.0001) - c(1.9999)) / 0.0002 == doctest::Approx(1).epsilon(0.001));
    CHECK_THROWS(Curva({{0, 1, 0}}));
    CHECK_THROWS(Curva({{1, 1, 0}, {1, 2, 0}}));
}

TEST_CASE("gomma: picco in uno, coda oltre, aderenza che cala col carico") {
    CHECK(forma_gomma(0, 0.8) == doctest::Approx(0));
    CHECK(forma_gomma(1, 0.8) == doctest::Approx(1));
    CHECK(forma_gomma(0.95, 0.8) < 1.0);
    CHECK(forma_gomma(1.05, 0.8) < 1.0);
    CHECK(forma_gomma(1e6, 0.8) == doctest::Approx(0.8).epsilon(0.01));
    DatiGomme d;
    d.carico_nominale = 4000;
    // A parità di carico totale, due gomme caricate in modo diverso tengono meno di due uguali: è quel che fanno le barre
    const double pari = 2 * 4000 * aderenza(d, 4000, 1, 60);
    const double dispari = 2000 * aderenza(d, 2000, 1, 60) + 6000 * aderenza(d, 6000, 1, 60);
    CHECK(dispari < pari);
    CHECK(aderenza(d, 4000, 1, 130) < aderenza(d, 4000, 1, 80));
}

TEST_CASE("gomma: ferma in salita fa da molla, frenando di lato divide l'aderenza") {
    DatiGomme d;
    d.carico_nominale = 4000;
    StatoGomma st;
    ForzaGomma f;
    for (int i = 0; i < 5000; ++i) f = avanza_gomma(st, d, 0, 0.0, 0.0, 4000, 1, 1e-3);
    CHECK(f.fx == doctest::Approx(0));
    StatoGomma solo, misto;
    ForzaGomma a, b;
    for (int i = 0; i < 3000; ++i) {
        a = avanza_gomma(solo, d, 20 / d.raggio, 20, 1.5, 4000, 1, 1e-3);
        b = avanza_gomma(misto, d, 0.8 * 20 / d.raggio, 20, 1.5, 4000, 1, 1e-3);
    }
    CHECK(a.fy < 0);
    CHECK(std::abs(b.fy) < std::abs(a.fy));
    CHECK(std::hypot(b.fx, b.fy) < 4000 * d.aderenza * 1.01);
}

namespace {
DatiMotore v8() {
    DatiMotore m;
    m.cilindrata = 4736e-6;
    m.compressione = 10;
    m.potenza = 225 * 745.7;
    m.omega_potenza = 4800 * 2 * PI / 60;
    m.coppia = 305 * 1.355818;
    m.omega_coppia = 3200 * 2 * PI / 60;
    m.omega_minimo = 60;
    m.omega_massimo = 5600 * 2 * PI / 60;
    return m;
}
}  // namespace

TEST_CASE("motore: ripassa per potenza e coppia dichiarate") {
    const DatiMotore d = v8();
    const Motore m(d);
    CHECK(m.coppia_piena(d.omega_coppia) == doctest::Approx(d.coppia).epsilon(0.001));
    CHECK(m.potenza_massima() == doctest::Approx(d.potenza).epsilon(0.003));
    CHECK(m.omega_potenza() == doctest::Approx(d.omega_potenza).epsilon(0.02));
    for (double w = 0; w < d.omega_massimo; w += 2) CHECK(m.coppia_piena(w) <= d.coppia * 1.0001);
}

TEST_CASE("motore: a gas chiuso frena, col gas la coppia cresce sempre") {
    const Motore m(v8());
    CHECK(m.coppia(400, 0) < 0);
    CHECK(m.coppia(400, 0) == doctest::Approx(-m.attrito(400)));
    for (double w : {80.0, 200.0, 400.0, 550.0}) {
        double prima = m.coppia(w, 0);
        for (double a = 0.05; a <= 1.0; a += 0.05) {
            CHECK(m.coppia(w, a) >= prima - 1e-9);
            prima = m.coppia(w, a);
        }
        CHECK(m.coppia(w, 1) == doctest::Approx(m.coppia_piena(w)).epsilon(0.02));
    }
    // Mezzo gas vale quasi tutto in basso e poco in alto
    CHECK(m.coppia(120, 0.5) / m.coppia_piena(120) > m.coppia(520, 0.5) / m.coppia_piena(520));
    CHECK(m.consumo(400, 300) > m.consumo(400, 100));
}

TEST_CASE("convertitore: moltiplica da fermo, poi accompagna") {
    const Convertitore c(200, 400, 2.2);
    const auto fermo = c.istante(200, 0);
    CHECK(fermo.coppia_pompa == doctest::Approx(400));
    CHECK(fermo.coppia_turbina == doctest::Approx(880));
    const auto quasi = c.istante(300, 285);
    CHECK(quasi.coppia_turbina == doctest::Approx(quasi.coppia_pompa));
    CHECK(c.istante(200, 260).coppia_turbina < 0);   // in rilascio tiene
    // Non crea potenza
    for (double sr = 0; sr <= 1.0; sr += 0.02) {
        const auto k = c.istante(300, 300 * sr);
        CHECK(k.coppia_turbina * sr <= k.coppia_pompa * 1.0001);
    }
}

TEST_CASE("freni: i tamburi con servo perdono prima e di più dei dischi") {
    CHECK(resa_freno(TipoFreno::tamburo_servo, 100) == doctest::Approx(1));
    CHECK(resa_freno(TipoFreno::disco, 300) == doctest::Approx(1));
    CHECK(resa_freno(TipoFreno::tamburo_servo, 320) < resa_freno(TipoFreno::tamburo_semplice, 320));
    CHECK(resa_freno(TipoFreno::tamburo_semplice, 320) < resa_freno(TipoFreno::disco, 320));
    CHECK(scalda_freno(TipoFreno::disco, 300, 0, 8, 30, 20, 1) < scalda_freno(TipoFreno::tamburo_servo, 300, 0, 8, 30, 20, 1));
}
