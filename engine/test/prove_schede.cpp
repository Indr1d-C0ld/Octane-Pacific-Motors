#include "doctest/doctest.h"

#include <filesystem>
#include <fstream>
#include <set>
#include <sstream>
#include <string>
#include <tuple>

#include <unistd.h>

#include "nucleo/scheda.hpp"

using namespace octane;
namespace fs = std::filesystem;

namespace {

std::string leggi(const std::string& p) {
    std::ifstream f(p);
    std::stringstream s;
    s << f.rdbuf();
    return s.str();
}

// Carica la Mustang con una riga cambiata e restituisce l'errore, vuoto se va tutto bene
std::string errore_con(const std::string& da, const std::string& a) {
    std::string t = leggi(OCTANE_DATI "/auto/ford_mustang_fastback_1965.toml");
    const auto i = t.find(da);
    REQUIRE(i != std::string::npos);
    t.replace(i, da.size(), a);
    const fs::path p = fs::temp_directory_path() / ("octane_prova_" + std::to_string(getpid()) + ".toml");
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

TEST_CASE("schede: si leggono tutte, con nomi e posti diversi") {
    const auto c = carica_catalogo(OCTANE_DATI "/auto");
    CHECK(c.size() >= 6);
    std::set<int> posti;
    for (const Scheda& s : c) CHECK_MESSAGE(posti.insert(s.indice).second, s.id);
}

TEST_CASE("schede: nessuna auto è la copia di un'altra") {
    std::set<std::tuple<double, double, double, double, double, double>> firme;
    for (const Scheda& s : carica_catalogo(OCTANE_DATI "/auto"))
        CHECK_MESSAGE(firme.insert({s.motore.potenza, s.motore.coppia, s.telaio.massa, s.trasmissione.ponte, s.telaio.passo, s.gomme.raggio}).second, s.id);
}

TEST_CASE("schede: ogni valore ha una fonte con il suo grado") {
    for (const Scheda& s : carica_catalogo(OCTANE_DATI "/auto"))
        for (const char* campo : {"motore.potenza_hp", "trasmissione.ponte", "telaio.massa_kg", "sospensioni_ant.molla_n_mm", "gomme.aderenza",
                                  "freni.decelerazione_g", "aerodinamica.cx", "sterzo.rapporto"}) {
            const Fonte* f = s.fonte(campo);
            REQUIRE_MESSAGE(f, s.id << " " << campo);
            CHECK(std::string("ABC").find(f->grado) != std::string::npos);
        }
}

TEST_CASE("schede: gli errori dicono dove") {
    CHECK(errore_con("ponte = 3.00", "ponte = 3.01").empty());
    CHECK(errore_con("ponte = 3.00", "ponte = 30").find("ponte") != std::string::npos);
    CHECK(errore_con("ponte = 3.00", "ponte = nan").find("ponte") != std::string::npos);
    CHECK(errore_con("ponte = 3.00", "pontte = 3.00").find("ponte") != std::string::npos);
    CHECK(errore_con("minimo_giri = 600", "minimo_giri = 600\nturbo = true").find("sconosciuto") != std::string::npos);
    CHECK(errore_con("[2.78, 1.93, 1.36, 1.00]", "[2.78, 1.93, 1.95, 1.00]").find("rapporti") != std::string::npos);
    CHECK(errore_con("coppia_lbft = 305", "coppia_lbft = 200").find("potenza_hp") != std::string::npos);
    CHECK(errore_con("freni = \"C", "freni = \"X").find("freni") != std::string::npos);
    CHECK(errore_con("[sterzo]", "[sterzo").find("riga") != std::string::npos);
    CHECK_THROWS(Scheda::carica("/non/esiste.toml"));
}
