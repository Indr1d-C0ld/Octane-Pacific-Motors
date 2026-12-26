// La strada che cambia pendenza: carichi sul dosso e nella conca, distacco, volo e ricaduta
#include <algorithm>
#include <cmath>
#include <future>
#include <string>
#include <vector>

#include "doctest/doctest.h"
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

double totale(const Veicolo& v) {
    double c = 0.0;
    for (const StatoRuota& r : v.stato().ruote) c += r.carico;
    return c / (v.massa() * GRAVITA);
}

// Un dosso fra due rampe, con la curvatura a campana. s in metri lungo la strada, la cima a metà
struct Dosso {
    double punta = 0.0072;                                       // 1/m
    double sale = std::atan(0.09), scende = std::atan(0.10);     // rad
    double cima = 80.0;
    double lungo() const { return 2.0 * (sale + scende) / punta; }
    double dove(double s) const { return std::clamp((s - cima) / lungo(), -0.5, 0.5); }
    double pendenza(double s) const { return sale - (sale + scende) * (dove(s) + 0.5 + std::sin(2.0 * PI * dove(s)) / (2.0 * PI)); }
    double curvatura(double s) const { return -punta * 0.5 * (1.0 + std::cos(2.0 * PI * dove(s))); }
    // Quota della strada a px metri dall'auto, rispetto alla sua tangente
    double quota(double s, double px) const {
        double z = 0.0;
        for (int i = 0; i < 8; ++i) z += (pendenza(s + px * (i + 0.5) / 8.0) - pendenza(s)) * px / 8.0;
        return z;
    }
    Fondo sotto(const Veicolo& v) const {
        const double s = v.stato().percorso;
        Fondo f;
        f.pendenza = pendenza(s);
        f.curvatura = curvatura(s);
        for (int i = 0; i < 4; ++i) f.quota[i] = quota(s, i == AS || i == AD ? v.braccio_ant() : -v.braccio_post());
        return f;
    }
};

struct Salto {
    StatoVolo primo;             // il volo più lungo
    double carico_minimo = 9.0;
    double beccheggio = 0.0;     // rad, il massimo
    double storta = 0.0;         // rad
    double molla = -1.0;         // m di affondamento massimo
    bool finito = true;
    StatoVeicolo fine;
};
Salto salta(const Scheda& s, double kmh, const Dosso& d = {}) {
    Veicolo v(s, s.telaio.carico_prova);
    v.lancia(kmh / 3.6, static_cast<int>(s.trasmissione.rapporti.size()));
    Pilota p(Aiuti::turismo());
    Salto r;
    int voli = 0;
    for (int i = 0; i < 240 * 15 && v.stato().percorso < 260; ++i) {
        const Fondo f = d.sotto(v);
        ComandiGiocatore g;
        g.gas = v.stato().percorso < d.cima && v.stato().u < kmh / 3.6 ? 0.7 : 0.0;
        v.passo(p.traduci(g, v, PASSO, f), f);
        const StatoVeicolo& st = v.stato();
        r.carico_minimo = std::min(r.carico_minimo, totale(v));
        r.beccheggio = std::max(r.beccheggio, std::abs(st.beccheggio));
        for (const StatoRuota& w : st.ruote) r.molla = std::max(r.molla, w.compressione);
        for (double x : {st.x, st.u, st.v, st.r, st.z, st.beccheggio, st.rollio, st.omega_motore}) r.finito = r.finito && std::isfinite(x);
        if (st.volo.voli != voli) {
            voli = st.volo.voli;
            if (st.volo.durata > r.primo.durata) r.primo = st.volo;
        } else if (voli > 0 && st.volo.durata == r.primo.durata) r.primo.picco_g = std::max(r.primo.picco_g, st.volo.picco_g);
    }
    r.fine = v.stato();
    for (double a : r.fine.urto.storta) r.storta = std::max(r.storta, std::abs(a));
    return r;
}
}  // namespace

TEST_CASE("dosso: a curvatura costante le ruote portano il peso meno la spinta che manca, e nella conca di più") {
    for (const char* id : {MUSTANG, IMPERIAL}) {
        for (const double parte : {-0.75, -0.5, -0.25, 0.25, 0.5}) {
            Scheda s = auto_(id);
            s.aero.cz_ant = s.aero.cz_post = 0.0;
            Veicolo v(s);
            v.lancia(25.0, 0);
            Fondo f;
            double carico = 0.0, davanti = 0.0;
            int voli = 0;                      // all'inizio la curvatura arriva di colpo, e qualche sobbalzo è giusto
            for (int i = 0; i < 240 * 6; ++i) {
                if (i == 240 * 5) voli = v.stato().volo.voli;
                f.curvatura = parte * GRAVITA / (v.stato().u * v.stato().u);
                for (int k = 0; k < 4; ++k) {   // la strada curva sotto le ruote
                    const double px = k == AS || k == AD ? v.braccio_ant() : -v.braccio_post();
                    f.quota[k] = 0.5 * f.curvatura * px * px;
                }
                Comandi c;
                c.marcia = 0;
                v.passo(c, f);
                if (i >= 240 * 5) carico += totale(v) / 240.0, davanti += (v.stato().ruote[AS].carico + v.stato().ruote[AD].carico) / (240.0 * 2.0 * v.carico_statico(AS));
            }
            INFO(std::string(id) << " " << parte);
            CHECK(carico == doctest::Approx(1.0 + parte).epsilon(0.02));
            CHECK(davanti == doctest::Approx(1.0 + parte).epsilon(0.06));
            CHECK(v.stato().volo.voli == voli);
        }
    }
}

TEST_CASE("dosso: quando la strada sparisce l'auto cade come un sasso, e le ruote non la tirano giù") {
    for (const Scheda& s : catalogo()) {
        Veicolo v(s);
        Comandi c;
        c.marcia = 0;
        for (int i = 0; i < 480; ++i) v.passo(c);
        const double z0 = v.stato().z;
        Fondo f;
        f.quota.fill(-1.5);
        // Le ruote scendono con la molla; da quando sono tutte staccate la cassa accelera a g
        double prima = 0.0, quando = 0.0;
        int passi = 0;
        while (v.stato().volo.aria <= 0.0 && passi++ < 240) v.passo(c, f);
        prima = v.stato().vz, quando = v.stato().tempo;
        for (int i = 0; i < 72; ++i) v.passo(c, f);
        INFO(s.id);
        REQUIRE(v.stato().volo.aria > 0.25);
        CHECK((v.stato().vz - prima) / (v.stato().tempo - quando) == doctest::Approx(-GRAVITA).epsilon(0.01));
        for (const StatoRuota& r : v.stato().ruote) {
            CHECK(r.carico == 0.0);
            CHECK(r.fx == 0.0);
            CHECK(r.compressione <= 0.0);
            CHECK(r.compressione >= -std::max(s.ant.corsa, s.post.corsa));   // appese in fondo alla corsa, non più giù
        }
        CHECK(std::abs(v.stato().beccheggio) < 0.05);
        CHECK(std::abs(v.stato().rollio) < 0.02);
        for (int i = 0; i < 240 * 6; ++i) v.passo(c, f);
        CHECK(v.stato().volo.voli >= 1);
        CHECK(v.stato().z == doctest::Approx(z0 - 1.5).epsilon(0.01));      // e alla fine sta sulle ruote come prima
        CHECK(totale(v) == doctest::Approx(1.0).epsilon(0.02));
    }
}

TEST_CASE("dosso: il volo è la parabola che farebbe un sasso lanciato allo stesso modo") {
    for (const char* id : {MUSTANG, IMPERIAL, "chevrolet_corvette_sting_ray_1963"}) {
        Scheda s = auto_(id);
        s.aero.cx = s.aero.cz_ant = s.aero.cz_post = 0.0;
        for (const double kmh : {140.0, 170.0}) {
            const Dosso d;
            Veicolo v(s);
            v.lancia(kmh / 3.6, 0);
            double x = 0.0, y = 0.0, peggio = 0.0;            // piede dell'auto in assi fissi
            double t0 = -1.0, x0 = 0.0, y0 = 0.0, vx = 0.0, vy = 0.0;
            for (int i = 0; i < 240 * 8 && v.stato().volo.voli == 0; ++i) {
                const double s0 = v.stato().percorso;
                Comandi c;
                c.marcia = 0;
                v.passo(c, d.sotto(v));
                const StatoVeicolo& st = v.stato();
                const double ds = st.percorso - s0, a = d.pendenza(s0 + 0.5 * ds), b = d.pendenza(st.percorso), n = s.telaio.baricentro + st.z;
                x += ds * std::cos(a);
                y += ds * std::sin(a);
                const double cx = x - n * std::sin(b), cy = y + n * std::cos(b);
                if (st.volo.aria > 0.0 && t0 < 0.0) {
                    t0 = st.tempo, x0 = cx, y0 = cy;
                    vx = st.u * std::cos(b) - st.vz * std::sin(b);
                    vy = st.u * std::sin(b) + st.vz * std::cos(b);
                }
                if (st.volo.aria <= 0.0) {
                    if (st.volo.voli == 0) t0 = -1.0;
                    continue;
                }
                const double t = st.tempo - t0;
                peggio = std::max(peggio, std::abs(cy - (y0 + vy * t - 0.5 * GRAVITA * t * t)));
                CHECK(std::abs(cx - (x0 + vx * t)) < 0.012 * vx * t + 0.01);
            }
            INFO(std::string(id) << " " << kmh);
            REQUIRE(v.stato().volo.voli == 1);
            CHECK(v.stato().volo.durata > 0.5);
            CHECK(peggio < 0.02);                              // m, su voli di decine di metri
            CHECK(v.stato().volo.metri == doctest::Approx(v.stato().u * v.stato().volo.durata).epsilon(0.03));
            CHECK(v.stato().volo.altezza > 0.1);
            CHECK(v.stato().volo.ricaduta > 0.8);
        }
    }
}

TEST_CASE("dosso: a 100 all'ora si passa senza drammi, a 125 al massimo un balzo, a 150 si vola e si batte") {
    std::vector<std::future<std::array<Salto, 3>>> f;
    for (const Scheda& s : catalogo()) f.push_back(std::async(std::launch::async, [&s] { return std::array{salta(s, 100), salta(s, 125), salta(s, 150)}; }));
    int volate = 0;
    for (std::size_t i = 0; i < f.size(); ++i) {
        const auto [piano, svelto, forte] = f[i].get();
        INFO(catalogo()[i].id);
        CHECK(piano.fine.volo.voli == 0);
        CHECK(piano.carico_minimo > 0.08);
        CHECK(piano.carico_minimo < 0.70);
        volate += svelto.primo.durata > 0.0;
        CHECK(svelto.primo.metri < 18.0);
        CHECK(svelto.primo.ricaduta < 1.0);
        CHECK(svelto.storta == 0.0);
        CHECK(forte.primo.durata > 0.6);
        CHECK(forte.primo.metri > 25.0);
        CHECK(forte.primo.ricaduta > 2.0 * svelto.primo.ricaduta);
        CHECK(forte.primo.picco_g > 2.5);
        CHECK(forte.molla > 0.08);
        CHECK(forte.beccheggio < 0.12);
        CHECK(std::abs(forte.fine.rollio) < 0.02);
    }
    CHECK(volate > static_cast<int>(catalogo().size()) / 2);
}

TEST_CASE("dosso: la ricaduta forte storce le ruote davanti, e riparare le raddrizza") {
    std::vector<std::future<std::array<Salto, 2>>> f;
    for (const Scheda& s : catalogo()) f.push_back(std::async(std::launch::async, [&s] { return std::array{salta(s, 140), salta(s, 190)}; }));
    int storte = 0;
    for (std::size_t i = 0; i < f.size(); ++i) {
        const auto [bene, male] = f[i].get();
        INFO(catalogo()[i].id);
        CHECK(bene.storta < 0.001);               // rad: sotto, il gioco le tratta come dritte. La Galaxie, molle da 82 libbre per pollice sotto 1.900 kg, le sfiora per prima
        storte += male.storta > 0.1 * PI / 180.0;
        CHECK(male.storta <= 3.0 * PI / 180.0);
        CHECK(male.fine.urto.storta[0] >= 0.0);   // i bracci piegati aprono le ruote
        CHECK(male.fine.urto.storta[1] <= 0.0);
        CHECK(male.fine.urto.urti == 0);          // non è un urto contro qualcosa
    }
    CHECK(storte > static_cast<int>(f.size()) * 9 / 10);

    Veicolo v(auto_(IMPERIAL));
    v.lancia(190 / 3.6, 3);
    const Dosso d;
    for (int i = 0; i < 240 * 5; ++i) v.passo({}, d.sotto(v));
    CHECK(std::abs(v.stato().urto.storta[0]) > 0.0);
    v.ripara();
    CHECK(v.stato().urto.storta[0] == 0.0);
}

TEST_CASE("dosso: anche a velocità assurde i numeri restano finiti e l'auto torna sulle ruote") {
    std::vector<std::future<std::array<Salto, 2>>> f;
    for (const Scheda& s : catalogo()) f.push_back(std::async(std::launch::async, [&s] { return std::array{salta(s, 220, {.punta = 0.0088}), salta(s, 320, {.punta = 0.0088})}; }));
    for (std::size_t i = 0; i < f.size(); ++i)
        for (const Salto& r : f[i].get()) {
            INFO(catalogo()[i].id);
            CHECK(r.finito);
            CHECK(r.beccheggio < 0.57);
            CHECK(r.primo.picco_g < 80.0);
        }
}

TEST_CASE("dosso: la ricaduta spegne il salto: si risale a metà della velocità con cui si è caduti") {
    double media = 0.0;
    for (const Scheda& s : catalogo()) {
        Veicolo v(s);
        Comandi c;
        c.marcia = 0;
        for (int i = 0; i < 240; ++i) v.passo(c);
        Fondo f;
        f.quota.fill(-1.6);
        double cade = 0.0, risale = 0.0;
        for (int i = 0; i < 240 * 5; ++i) {
            v.passo(c, f);
            if (v.stato().volo.voli == 0) continue;
            if (cade == 0.0) cade = v.stato().volo.ricaduta;
            risale = std::max(risale, v.stato().vz);
        }
        INFO(s.id << " " << cade << " poi " << risale);
        CHECK(cade > 4.5);
        CHECK(cade < std::sqrt(2.0 * GRAVITA * 1.6));
        CHECK(risale < 0.56 * cade);   // la Mini è quella che rimbalza di più: 0,55
        media += risale / cade / static_cast<double>(catalogo().size());
    }
    CHECK(media < 0.50);
    CHECK(media > 0.35);
}

TEST_CASE("dosso: in volo il peso non rovescia l'auto, gira solo per come è partita") {
    Veicolo v(auto_(IMPERIAL));
    Comandi c;
    c.marcia = 0;
    Fondo f;
    f.quota = {0.06, -0.06, 0.06, -0.06};
    for (int i = 0; i < 720; ++i) v.passo(c, f);
    REQUIRE(v.stato().rollio > 0.04);
    f.quota.fill(-2.0);
    for (int i = 0; i < 240 && v.stato().volo.aria < 0.02; ++i) v.passo(c, f);
    const double gira = v.stato().vrollio, punta = v.stato().vbeccheggio;
    for (int i = 0; i < 72; ++i) v.passo(c, f);
    REQUIRE(v.stato().volo.aria > 0.25);
    CHECK(std::abs(v.stato().vrollio - gira) < 0.01);
    CHECK(std::abs(v.stato().vbeccheggio - punta) < 0.01);
}

TEST_CASE("dosso: una strada rotta o una curva stretta non contano come voli") {
    for (const Scheda& s : catalogo()) {
        Veicolo v(s);
        v.lancia(25.0, static_cast<int>(s.trasmissione.rapporti.size()));
        Pilota p(Aiuti::turismo());
        for (int i = 0; i < 240 * 8; ++i) {
            Fondo f;
            for (int k = 0; k < 4; ++k) f.quota[k] = 0.012 * std::sin(i * PASSO * 31 + k * 1.7);
            ComandiGiocatore g;
            g.gas = 0.5;
            g.sterzo = std::sin(i * PASSO);
            v.passo(p.traduci(g, v, PASSO, f), f);
        }
        INFO(s.id);
        CHECK(v.stato().volo.voli == 0);
        CHECK(v.stato().volo.aria == 0.0);
        CHECK(v.stato().volo.picco_g == 0.0);
        CHECK(v.stato().volo.sotto == 0.0);
    }
}

TEST_CASE("dosso: chi viene posato sulla curva non riceve colpi, e chi ci entra piano nemmeno") {
    Veicolo v(auto_(MUSTANG));
    v.lancia(20.0, 0);
    Fondo f;
    f.curvatura = -0.006;
    Comandi c;
    c.marcia = 0;
    v.passo(c, f);
    CHECK(std::abs(v.stato().vbeccheggio) < 0.01);
    v.passo(c);                                     // e lo stesso se la si sposta dopo un giro in piano
    for (int i = 0; i < 480; ++i) v.passo(c);
    const double prima = v.stato().vbeccheggio;
    v.lancia(20.0, 0);
    v.passo(c, f);
    CHECK(std::abs(v.stato().vbeccheggio - prima) < 0.01);
    // Un gradino di curvatura, invece, fa girare la strada sotto la cassa, che resta com'era
    Veicolo w(auto_(MUSTANG));
    w.lancia(20.0, 0);
    w.passo(c);
    w.passo(c, f);
    CHECK(w.stato().vbeccheggio == doctest::Approx(-0.006 * 20.0).epsilon(0.1));
}
