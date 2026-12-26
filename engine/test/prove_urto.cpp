#include "doctest/doctest.h"

#include <cmath>
#include <future>
#include <random>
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
constexpr const char* MUSTANG = "ford_mustang_fastback_1965";
constexpr const char* IMPERIAL = "chrysler_imperial_1961";
constexpr const char* DAYTONA = "dodge_charger_daytona_1969";

double cinetica(const Veicolo& v) {
    const StatoVeicolo& s = v.stato();
    const DatiTelaio& t = v.scheda().telaio;
    return 0.5 * v.massa() * (s.u * s.u + s.v * s.v) + 0.5 * t.massa * t.passo * t.lunghezza * 0.23 * s.r * s.r;
}
double lontana(const Barriera& b, double x, double y) { return (x - b.x) * b.nx + (y - b.y) * b.ny; }

// L'auto parte dall'origine lungo x; la barriera le taglia la strada con questo angolo. lato +1: sta a sinistra
Barriera di_traverso(TipoBarriera tipo, double gradi, double distanza, int lato = 1) {
    const double a = gradi * PI / 180.0;
    return {7, tipo, distanza, 0.0, -std::sin(a), -lato * std::cos(a)};
}

struct Esito {
    StatoVeicolo fine;
    double prima = 0, dopo = 0;        // m/s, dopo = un secondo dal primo contatto
    double angolo_uscita = -90;        // gradi fra traiettoria e barriera: il massimo, positivo se se ne allontana
    double rotazione = 0;              // gradi, massima
    double risale = 0, supera = 0;     // J: quanta energia torna dopo il minimo, e di quanto supera quella iniziale
};
Esito lancia(const Scheda& s, const Barriera& b, double kmh, double secondi = 4.0) {
    Veicolo v(s, 75);
    v.lancia(kmh / 3.6, static_cast<int>(s.trasmissione.rapporti.size()));
    Comandi c;
    c.marcia = 0;   // in folle: resta solo l'urto
    Esito e;
    e.prima = kmh / 3.6;
    const double inizio = cinetica(v);
    double minima = inizio, contatto = -1;
    for (int i = 0; i < 240 * secondi; ++i) {
        v.passo(c, {}, {&b, 1});
        const double ora = cinetica(v);
        minima = std::min(minima, ora);
        e.risale = std::max(e.risale, ora - minima);
        e.supera = std::max(e.supera, ora - inizio);
        e.rotazione = std::max(e.rotazione, std::abs(v.stato().imbardata) * 180.0 / PI);
        if (v.stato().urto.urti > 0 && contatto < 0) contatto = v.stato().tempo;
        if (contatto >= 0 && v.stato().tempo - contatto <= 1.0) {   // un secondo dopo il primo contatto
            const StatoVeicolo& t = v.stato();
            e.dopo = std::hypot(t.u, t.v);
            const double vx = t.u * std::cos(t.imbardata) - t.v * std::sin(t.imbardata), vy = t.u * std::sin(t.imbardata) + t.v * std::cos(t.imbardata);
            e.angolo_uscita = std::max(e.angolo_uscita, std::atan2(vx * b.nx + vy * b.ny, std::abs(vx * b.ny - vy * b.nx)) * 180.0 / PI);
        }
    }
    e.fine = v.stato();
    return e;
}
double muso(const StatoVeicolo& s) { return std::max(s.urto.ammaccatura[MUSO_S], s.urto.ammaccatura[MUSO_D]); }

}  // namespace

TEST_CASE("frontale: a 30 miglia/h contro un muro il muso si accorcia di mezzo metro e l'auto rimbalza poco") {
    for (const Scheda& s : catalogo()) {
        const Esito e = lancia(s, di_traverso(TipoBarriera::muro, 90, 12), 48.3, 2.5);
        INFO(s.id << ": muso " << muso(e.fine) << " m, picco " << e.fine.urto.picco_g << " g, dopo " << e.dopo << " m/s");
        CHECK(muso(e.fine) > 0.35);
        CHECK(muso(e.fine) < 0.60);
        CHECK(e.dopo < 0.20 * e.prima);
        CHECK(e.fine.urto.picco_g > 15);
        CHECK(e.fine.urto.picco_g < 45);
        CHECK(e.rotazione < 3);
        CHECK(e.fine.urto.velocita == doctest::Approx(e.prima).epsilon(0.05));
        CHECK(e.fine.urto.energia > 0.90 * 0.5 * s.telaio.massa * e.prima * e.prima);
    }
}

TEST_CASE("frontale: a passo d'uomo non resta il segno") {
    for (const Scheda& s : catalogo()) {
        const Esito e = lancia(s, di_traverso(TipoBarriera::muro, 90, 4), 6);
        CHECK_MESSAGE(e.fine.urto.urti >= 1, s.id);
        CHECK_MESSAGE(muso(e.fine) == 0.0, s.id);
    }
}

TEST_CASE("guardrail: a 100 km/h e 25 gradi trattiene e raddrizza, piegandosi circa di un metro") {
    const Esito e = lancia(auto_(IMPERIAL), di_traverso(TipoBarriera::guardrail, 25, 25), 96.6);
    INFO("piega " << e.fine.urto.piega << " uscita " << e.angolo_uscita << " da " << e.prima << " a " << e.dopo << " rotazione " << e.rotazione);
    CHECK(e.fine.urto.sfondata == -1);
    CHECK(e.fine.urto.piega > 0.75);
    CHECK(e.fine.urto.piega < 1.10);
    CHECK(e.angolo_uscita > 0);
    CHECK(e.angolo_uscita < 15);   // il criterio delle prove su strada: non oltre il 60% dell'angolo d'arrivo
    CHECK(e.dopo > 0.5 * e.prima);
    CHECK(e.dopo < 0.9 * e.prima);
}

TEST_CASE("guardrail: una strisciata leggera costa poco e non gira l'auto") {
    for (const Scheda& s : catalogo()) {
        const Esito e = lancia(s, di_traverso(TipoBarriera::guardrail, 6, 14), 80);
        INFO(s.id << " da " << e.prima << " a " << e.dopo << " uscita " << e.angolo_uscita << " rotazione " << e.rotazione);
        CHECK(e.fine.urto.urti >= 1);
        CHECK(e.dopo > 0.80 * e.prima);
        CHECK(e.angolo_uscita > 0);
        CHECK(e.angolo_uscita < 6);
        CHECK(e.rotazione < 20);
    }
}

TEST_CASE("guardrail: un colpo troppo forte lo apre, e l'auto passa") {
    const Barriera b = di_traverso(TipoBarriera::guardrail, 60, 20);
    const Esito e = lancia(auto_(DAYTONA), b, 180, 2);
    CHECK(e.fine.urto.sfondata == 7);
    CHECK(lontana(b, e.fine.x, e.fine.y) < -3);
}

TEST_CASE("guardrail: dove finisce si passa, e chi è già dietro non viene scagliato via") {
    Barriera b = di_traverso(TipoBarriera::guardrail, 90, 12);
    b.da = 3.0;   // comincia tre metri di lato alla traiettoria
    Esito e = lancia(auto_(MUSTANG), b, 60, 2);
    CHECK(e.fine.urto.urti == 0);
    CHECK(e.fine.x > 20);
    Barriera dietro{9, TipoBarriera::guardrail, 0.0, 2.5, 0.0, 1.0};   // l'auto le sta un metro e mezzo oltre
    e = lancia(auto_(MUSTANG), dietro, 60, 2);
    CHECK(e.fine.urto.urti == 0);
    CHECK(std::abs(e.fine.y) < 0.05);
}

TEST_CASE("scarpata: la terra frena più del guardrail") {
    const Esito terra = lancia(auto_(MUSTANG), di_traverso(TipoBarriera::scarpata, 12, 18), 80), ferro = lancia(auto_(MUSTANG), di_traverso(TipoBarriera::guardrail, 12, 18), 80);
    INFO("terra " << terra.dopo << " ferro " << ferro.dopo);
    CHECK(terra.dopo < ferro.dopo);
    CHECK(terra.fine.urto.sfondata == -1);
}

TEST_CASE("massa: a pari velocità l'auto pesante piega di più la barriera") {
    const auto piega = [](const char* id) { return lancia(auto_(id), di_traverso(TipoBarriera::guardrail, 20, 20), 80).fine.urto.piega; };
    CHECK(piega(IMPERIAL) > 1.15 * piega("plymouth_valiant_v200_1961"));
}

TEST_CASE("energia: un urto non ne crea mai") {
    std::vector<std::future<std::pair<double, double>>> f;
    for (const Scheda& s : catalogo())
        f.push_back(std::async(std::launch::async, [&s] {
            std::pair<double, double> peggio{0, 0};
            for (const TipoBarriera t : {TipoBarriera::guardrail, TipoBarriera::scarpata, TipoBarriera::muro})
                for (const double gradi : {4.0, 20.0, 45.0, 70.0, 90.0})
                    for (const double kmh : {15.0, 60.0, 130.0}) {
                        const Esito e = lancia(s, di_traverso(t, gradi, 10 + kmh / 8), kmh, 3);
                        const double intera = 0.5 * s.telaio.massa * kmh * kmh / 12.96;
                        peggio = {std::max(peggio.first, e.supera / intera), std::max(peggio.second, e.risale / intera)};
                    }
            return peggio;
        }));
    // Dal minimo un poco risale davvero, perché la lamiera restituisce: al più 0,45 al quadrato
    for (std::size_t i = 0; i < f.size(); ++i) {
        const auto [supera, risale] = f[i].get();
        INFO(catalogo()[i].id << " supera " << supera << " risale " << risale);
        CHECK(supera < 0.002);
        CHECK(risale < 0.21);
    }
}

TEST_CASE("specchio: la stessa barriera a destra e a sinistra dà lo stesso moto") {
    for (const Scheda& s : catalogo())
        for (const double gradi : {8.0, 35.0, 75.0}) {
            const Esito a = lancia(s, di_traverso(TipoBarriera::guardrail, gradi, 20, 1), 70), b = lancia(s, di_traverso(TipoBarriera::guardrail, gradi, 20, -1), 70);
            INFO(s.id << " " << gradi);
            CHECK(a.fine.x == doctest::Approx(b.fine.x).epsilon(1e-6));
            CHECK(a.fine.y == doctest::Approx(-b.fine.y).epsilon(1e-6));
            CHECK(a.fine.imbardata == doctest::Approx(-b.fine.imbardata).epsilon(1e-6));
            CHECK(a.fine.urto.ammaccatura[MUSO_S] == doctest::Approx(b.fine.urto.ammaccatura[MUSO_D]).epsilon(1e-6));
            CHECK(a.fine.urto.storta[0] == doctest::Approx(-b.fine.urto.storta[1]).epsilon(1e-6));
        }
}

TEST_CASE("danni: restano, fanno tirare l'auto, e la riparazione li toglie") {
    const Scheda& s = auto_(MUSTANG);
    Veicolo v(s);
    v.lancia(25, 3);
    const Barriera b = di_traverso(TipoBarriera::muro, 30, 15);
    Comandi c;
    c.marcia = 0;
    for (int i = 0; i < 480; ++i) v.passo(c, {}, {&b, 1});
    CHECK(v.stato().urto.ammaccatura[MUSO_S] > 0.1);
    CHECK(v.stato().urto.storta[0] > 0);
    const auto deriva = [&] {
        v.lancia(20, 3);
        const double prima = v.stato().imbardata;
        for (int i = 0; i < 480; ++i) v.passo(c);
        return std::abs(v.stato().imbardata - prima);
    };
    const double storta = deriva();
    CHECK(storta > 0.02);
    v.ripara();
    CHECK(deriva() < 0.2 * storta);
    CHECK(v.stato().urto.ammaccatura[MUSO_S] == 0.0);
}

TEST_CASE("danni salvati: un'auto nuova riparte ammaccata e storta come l'altra") {
    const Scheda& s = auto_(MUSTANG);
    const Barriera b = di_traverso(TipoBarriera::muro, 30, 15);
    Comandi c;
    c.marcia = 0;
    Veicolo rotta(s);
    rotta.lancia(25, 3);
    for (int i = 0; i < 480; ++i) rotta.passo(c, {}, {&b, 1});
    const StatoUrto prima = rotta.stato().urto;
    REQUIRE(prima.storta[0] > 0);

    Veicolo nuova(s);
    nuova.danni(prima.ammaccatura, prima.storta);
    CHECK(nuova.stato().urto.ammaccatura == prima.ammaccatura);
    CHECK(nuova.stato().urto.storta == prima.storta);
    CHECK(nuova.stato().urto.urti == 0);
    CHECK(nuova.stato().urto.forza == 0.0);
    CHECK(nuova.stato().urto.sfondata == -1);
    for (const PuntoUrto& p : nuova.stato().urto.punti) CHECK_FALSE(p.attivo);

    // Tira dalla stessa parte e quanto quella che ha preso il colpo; i danni non svaniscono guidando
    const auto deriva = [&](Veicolo& v) {
        v.lancia(20, 3);
        const double da = v.stato().imbardata;
        for (int i = 0; i < 480; ++i) v.passo(c);
        return v.stato().imbardata - da;
    };
    const double sua = deriva(nuova);
    CHECK(std::abs(sua) > 0.02);
    CHECK(sua == doctest::Approx(deriva(rotta)).epsilon(0.1));
    CHECK(nuova.stato().urto.storta == prima.storta);

    // Un altro colpo si somma a quelli di prima
    Veicolo ancora(s);
    ancora.danni(prima.ammaccatura, prima.storta);
    ancora.lancia(25, 3);
    for (int i = 0; i < 480; ++i) ancora.passo(c, {}, {&b, 1});
    CHECK(ancora.stato().urto.urti > 0);
    CHECK(ancora.stato().urto.ammaccatura[MUSO_S] > prima.ammaccatura[MUSO_S]);

    // Con i propri danni non cambia niente, con zero torna sana
    ancora.danni(ancora.stato().urto.ammaccatura, ancora.stato().urto.storta);
    CHECK(ancora.stato().urto.ammaccatura[MUSO_S] > prima.ammaccatura[MUSO_S]);
    ancora.danni({}, {});
    CHECK(ancora.stato().urto.ammaccatura[MUSO_S] == 0.0);
    CHECK(ancora.stato().urto.storta[0] == 0.0);
}

TEST_CASE("danni salvati: un salvataggio guasto non fa un'auto impossibile") {
    Veicolo v(auto_(MUSTANG));
    const double nan = std::nan(""), inf = INFINITY;
    v.danni({9.0, -1.0, 9.0, nan, inf, 0.1, 0.1, -inf}, {5.0, nan});
    const StatoUrto& u = v.stato().urto;
    CHECK(u.ammaccatura == std::array<double, SPIGOLI>{0.80, 0.0, 0.40, 0.0, 0.40, 0.1, 0.1, 0.0});
    CHECK(u.storta[0] == doctest::Approx(3.0 * PI / 180.0));
    CHECK(u.storta[1] == 0.0);
    v.lancia(20, 3);
    for (int i = 0; i < 480; ++i) v.passo({});
    CHECK(std::isfinite(v.stato().x));
}

TEST_CASE("recinto: comandi a caso fra quattro muri, nessuna auto esce o esplode") {
    std::vector<std::future<std::string>> f;
    for (const Scheda& s : catalogo())
        f.push_back(std::async(std::launch::async, [&s]() -> std::string {
            const std::vector<Barriera> recinto{{1, TipoBarriera::muro, 0, 25, 0, -1}, {2, TipoBarriera::scarpata, 0, -25, 0, 1}, {3, TipoBarriera::muro, 60, 0, -1, 0}, {4, TipoBarriera::scarpata, -60, 0, 1, 0}};
            for (unsigned seme = 1; seme <= 8; ++seme) {
                std::mt19937 g(seme);
                const auto caso = [&](double a, double b) { return a + (b - a) * (static_cast<double>(g()) / 4294967296.0); };
                Veicolo v(s);
                v.lancia(30, 2);
                Comandi c;
                for (int i = 0; i < 240 * 30; ++i) {
                    if (i % 90 == 0) {
                        c.gas = caso(0, 1.3);
                        c.freno = caso(-3, 1);
                        c.sterzo = caso(-0.7, 0.7);
                        c.marcia = caso(0, 1) < 0.25 ? -1 : 1 + static_cast<int>(caso(0, 2.99));
                        c.avviamento = true;
                    }
                    v.passo(c, {}, recinto);
                    const StatoVeicolo& t = v.stato();
                    const bool sano = std::isfinite(t.x + t.y + t.imbardata + t.u + t.v + t.r + t.rollio + t.beccheggio) && std::abs(t.r) < 12 && std::hypot(t.u, t.v) < 80 && std::abs(t.rollio) < 0.6;
                    // Di fianco contro il muro a 80 km/h un Maggiolino, largo un metro e mezzo, si schiaccia fino alla mezzeria
                    if (!sano || std::abs(t.x) > 60.1 || std::abs(t.y) > 25.1) return s.id + " seme " + std::to_string(seme) + " passo " + std::to_string(i) + " x " + std::to_string(t.x) + " y " + std::to_string(t.y) + " r " + std::to_string(t.r);
                }
            }
            return {};
        }));
    for (auto& x : f) CHECK(x.get() == "");
}

TEST_CASE("curva: il guardrail passato come tangente accompagna l'auto senza strappi") {
    const double raggio = 120, fuori = 3;   // curva a sinistra, guardrail all'esterno
    for (const Scheda& s : catalogo()) {
        Veicolo v(s);
        v.lancia(70 / 3.6, 3);
        Comandi c;
        c.marcia = 0;
        double oltre = 0, prima = 0, strappo = 0;
        for (int i = 0; i < 240 * 5; ++i) {
            const double dx = v.stato().x, dy = v.stato().y - raggio, l = std::hypot(dx, dy), k = raggio + fuori;
            const Barriera b{4, TipoBarriera::guardrail, dx / l * k, raggio + dy / l * k, -dx / l, -dy / l};
            v.passo(c, {}, {&b, 1});
            const double f = v.stato().urto.forza;
            oltre = std::max(oltre, l - k + s.telaio.larghezza / 2);
            strappo = std::max(strappo, f - prima);
            prima = f;
        }
        const double angolo = std::atan2(v.stato().x, raggio - v.stato().y);
        INFO(s.id << " oltre " << oltre << " strappo " << strappo << " angolo " << angolo << " velocità " << v.velocita() << " urti " << v.stato().urto.urti);
        CHECK(v.stato().urto.sfondata == -1);
        CHECK(oltre < 0.6);
        CHECK(v.stato().imbardata == doctest::Approx(angolo).epsilon(0.25));   // ha girato con la strada
        CHECK(v.velocita() > 5);
        CHECK(strappo < 40e3);
    }
}
