#include "doctest/doctest.h"

#include <cmath>
#include <future>
#include <random>
#include <vector>

#include "nucleo/scontro.hpp"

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
constexpr const char* FORD = "ford_v8_tudor_1932";
constexpr const char* MUSTANG = "ford_mustang_fastback_1965";
constexpr const char* IMPERIAL = "chrysler_imperial_1961";
constexpr double GRADI = PI / 180.0;

// Un'auto con il suo punto di partenza nel mondo, come fa la guida
struct Corpo {
    Veicolo v;
    PostoAuto da;
    Corpo(const Scheda& s, double x, double y, double gradi, double kmh) : v(s), da{x, y, gradi * GRADI} { v.lancia(kmh / 3.6, 3); }
    PostoAuto posto() const {
        const StatoVeicolo& s = v.stato();
        const double c = std::cos(da.direzione), n = std::sin(da.direzione);
        return {da.x + c * s.x - n * s.y, da.y + n * s.x + c * s.y, da.direzione + s.imbardata};
    }
    double vx() const { return v.stato().u * std::cos(posto().direzione) - v.stato().v * std::sin(posto().direzione); }
    double vy() const { return v.stato().u * std::sin(posto().direzione) + v.stato().v * std::cos(posto().direzione); }
    double inerzia() const {
        const DatiTelaio& t = v.scheda().telaio;
        return (t.inerzia_imbardata > 0 ? t.inerzia_imbardata : t.massa * t.passo * t.lunghezza * 0.23) * v.massa() / t.massa;
    }
    double cinetica() const { return 0.5 * v.massa() * (vx() * vx() + vy() * vy()) + 0.5 * inerzia() * v.stato().r * v.stato().r; }
};

struct Esito {
    double supera = 0, risale = 0;     // J, dell'energia di tutte e due
    double moto = 0, giro = 0;         // la quantità di moto e il momento angolare che la spinta ha creato
    double va = 0, vb = 0;             // m/s, un secondo dopo il contatto
    double salto_a = 0, salto_b = 0;   // m/s persi o presi nel contatto
};
Esito scontro(Corpo& a, Corpo& b, double secondi = 4.0) {
    Comandi c;
    c.marcia = 0;
    ContattoAuto k;
    Esito e;
    const double inizio = a.cinetica() + b.cinetica();
    double minima = inizio, contatto = -1, ax = 0, ay = 0, bx = 0, by = 0;
    for (int i = 0; i < 240 * secondi; ++i) {
        a.v.passo(c);
        b.v.passo(c);
        const PostoAuto pa = a.posto(), pb = b.posto();
        const auto moto = [&](int asse) { return a.v.massa() * (asse ? a.vy() : a.vx()) + b.v.massa() * (asse ? b.vy() : b.vx()); };
        const auto giro = [&] {
            return a.v.massa() * (pa.x * a.vy() - pa.y * a.vx()) + b.v.massa() * (pb.x * b.vy() - pb.y * b.vx()) + a.inerzia() * a.v.stato().r + b.inerzia() * b.v.stato().r;
        };
        const double mx = moto(0), my = moto(1), g = giro(), ax0 = a.vx(), ay0 = a.vy(), bx0 = b.vx(), by0 = b.vy();
        scontra(a.v, pa, b.v, pb, k);
        e.moto = std::max(e.moto, std::hypot(moto(0) - mx, moto(1) - my));
        e.giro = std::max(e.giro, std::abs(giro() - g));
        ax += a.vx() - ax0, ay += a.vy() - ay0, bx += b.vx() - bx0, by += b.vy() - by0;
        const double ora = a.cinetica() + b.cinetica();
        minima = std::min(minima, ora);
        e.supera = std::max(e.supera, ora - inizio);
        e.risale = std::max(e.risale, ora - minima);
        if (k.forza > 0 && contatto < 0) contatto = i * PASSO;
        if (contatto >= 0 && i * PASSO - contatto <= 1.0) e.va = std::hypot(a.vx(), a.vy()), e.vb = std::hypot(b.vx(), b.vy());
    }
    e.salto_a = std::hypot(ax, ay), e.salto_b = std::hypot(bx, by);
    return e;
}
double zona(const Corpo& c, int primo, int secondo) { return std::max(c.v.stato().urto.ammaccatura[primo], c.v.stato().urto.ammaccatura[secondo]); }

}  // namespace

TEST_CASE("frontale: due auto uguali si fermano a vicenda come contro un muro") {
    for (const Scheda& s : catalogo()) {
        Corpo a(s, 0, 0, 0, 48.3), b(s, 25, 0, 180, 48.3);
        const Esito e = scontro(a, b);
        INFO(s.id << " musi " << zona(a, MUSO_S, MUSO_D) << " " << zona(b, MUSO_S, MUSO_D) << " dopo " << e.va << " " << e.vb << " g " << a.v.stato().urto.picco_g);
        CHECK(zona(a, MUSO_S, MUSO_D) > 0.35);
        CHECK(zona(a, MUSO_S, MUSO_D) < 0.60);
        CHECK(zona(a, MUSO_S, MUSO_D) == doctest::Approx(zona(b, MUSO_S, MUSO_D)).epsilon(0.01));
        CHECK(e.va < 2.7);
        CHECK(a.v.stato().urto.urti == 1);
        CHECK(a.v.stato().urto.velocita == doctest::Approx(2 * 48.3 / 3.6).epsilon(0.05));
        CHECK(a.v.stato().urto.picco_g < 45);
    }
}

TEST_CASE("massa: nel frontale la leggera prende il colpo più grosso, in proporzione inversa alla massa") {
    Corpo a(auto_(IMPERIAL), 0, 0, 0, 40), b(auto_(FORD), 25, 0, 180, 40);
    const Esito e = scontro(a, b);
    INFO("Imperial " << e.salto_a << " Ford " << e.salto_b);
    CHECK(e.salto_b / e.salto_a == doctest::Approx(a.v.massa() / b.v.massa()).epsilon(0.001));
    CHECK(b.vx() > 0.0);   // la Ford torna indietro
}

TEST_CASE("quantità di moto: la spinta è uguale e contraria, da ogni angolo") {
    for (const double gradi : {0.0, 25.0, 90.0, 140.0, 180.0})
        for (const double lato : {-1.2, 0.0, 0.9}) {
            Corpo a(auto_(IMPERIAL), 0, 0, 0, 90), b(auto_(MUSTANG), 14, lato, gradi, 20);
            const Esito e = scontro(a, b, 2);
            INFO(gradi << " " << lato << " moto " << e.moto << " giro " << e.giro);
            CHECK(e.moto < 1e-6);
            CHECK(e.giro < 1e-5);
        }
}

TEST_CASE("tamponamento: chi sta fermo parte in avanti, coda e muso si schiacciano") {
    Corpo a(auto_(MUSTANG), 0, 0, 0, 50), b(auto_(MUSTANG), 12, 0, 0, 0);
    const Esito e = scontro(a, b, 2.5);
    INFO("da 13,9 a " << e.va << " e " << e.vb);
    CHECK(e.vb > e.va);
    CHECK(e.vb > 5.5);
    CHECK(e.vb < 9.5);
    CHECK(zona(a, MUSO_S, MUSO_D) > 0.05);
    CHECK(zona(b, CODA_S, CODA_D) > 0.05);
    CHECK(zona(b, MUSO_S, MUSO_D) == 0.0);
    CHECK(zona(b, FIANCO_AS, FIANCO_PS) == 0.0);
}

TEST_CASE("sportellata: due auto affiancate che si toccano piano vanno avanti tutte e due") {
    for (const Scheda& s : catalogo()) {
        Corpo a(s, 0, 0, 3, 90), b(auto_(MUSTANG), 0.5, 2.4, 0, 88);   // a stringe verso b, che le sta a sinistra
        const Esito e = scontro(a, b, 3);
        INFO(s.id << " " << e.va << " " << e.vb << " urti " << a.v.stato().urto.urti << " r " << a.v.stato().r);
        CHECK(a.v.stato().urto.urti >= 1);
        CHECK(e.va > 0.90 * 25);
        CHECK(e.vb > 0.90 * 24.4);
        CHECK(zona(a, FIANCO_AS, FIANCO_PS) < 0.03);
        CHECK(std::abs(a.v.stato().r) < 0.3);
        CHECK(std::abs(b.v.stato().r) < 0.3);
        CHECK(a.posto().y < b.posto().y);   // nessuna passa attraverso l'altra
    }
}

TEST_CASE("fianco: il colpo davanti o dietro al baricentro gira l'auto da una parte o dall'altra") {
    const auto giro = [](double dove) {
        Corpo a(auto_(MUSTANG), dove, -12, 90, 50), b(auto_(MUSTANG), 0, 0, 0, 0);
        scontro(a, b, 2);
        CHECK(zona(b, FIANCO_AD, FIANCO_PD) > 0.03);
        CHECK(zona(b, FIANCO_AS, FIANCO_PS) == 0.0);
        CHECK(zona(a, MUSO_S, MUSO_D) < 0.30);   // il fianco cede: il muso soffre meno che contro un muro alla stessa velocità
        return b.v.stato().imbardata;
    };
    CHECK(giro(1.4) > 0.3);
    CHECK(giro(-1.4) < -0.3);
}

TEST_CASE("coda agganciata: una spinta di lato dietro manda in testacoda chi sta davanti") {
    Corpo a(auto_(MUSTANG), 0, 0, 8, 100), b(auto_(MUSTANG), 4.0, 2.2, 0, 90);
    scontro(a, b, 3);
    INFO("imbardata " << b.v.stato().imbardata);
    CHECK(b.v.stato().imbardata < -0.5);
}

TEST_CASE("energia: uno scontro non ne crea mai") {
    std::vector<std::future<std::pair<double, double>>> f;
    for (const Scheda& s : catalogo())
        f.push_back(std::async(std::launch::async, [&s] {
            std::pair<double, double> peggio{0, 0};
            for (const char* altra : {FORD, IMPERIAL})
                for (const double gradi : {0.0, 20.0, 60.0, 90.0, 135.0, 180.0})
                    for (const double lato : {-0.8, 0.0, 1.3})
                        for (const double kmh : {20.0, 70.0, 140.0}) {
                            Corpo a(s, 0, 0, 0, kmh), b(auto_(altra), 9, lato, gradi, 10);
                            const double intera = a.cinetica() + b.cinetica();
                            const Esito e = scontro(a, b, 1.5);
                            peggio = {std::max(peggio.first, e.supera / intera), std::max(peggio.second, e.risale / intera)};
                        }
            return peggio;
        }));
    for (std::size_t i = 0; i < f.size(); ++i) {
        const auto [supera, risale] = f[i].get();
        INFO(catalogo()[i].id << " supera " << supera << " risale " << risale);
        CHECK(supera < 0.002);
        CHECK(risale < 0.21);
    }
}

TEST_CASE("specchio e scambio: l'esito non dipende dal lato né da quale auto è la prima") {
    for (const double gradi : {15.0, 80.0, 170.0}) {
        Corpo a(auto_(MUSTANG), 0, 0, 0, 80), b(auto_(FORD), 12, 0.7, gradi, 30);
        Corpo c(auto_(MUSTANG), 0, 0, 0, 80), d(auto_(FORD), 12, -0.7, -gradi, 30);
        Corpo g(auto_(MUSTANG), 0, 0, 0, 80), h(auto_(FORD), 12, 0.7, gradi, 30);
        scontro(a, b, 1.5);
        scontro(c, d, 1.5);
        scontro(h, g, 1.5);
        INFO(gradi);
        CHECK(a.posto().x == doctest::Approx(c.posto().x).epsilon(1e-6));
        CHECK(a.posto().y == doctest::Approx(-c.posto().y).epsilon(1e-6));
        CHECK(b.posto().direzione == doctest::Approx(-d.posto().direzione).epsilon(1e-6));
        CHECK(b.v.stato().urto.ammaccatura[FIANCO_AS] == doctest::Approx(d.v.stato().urto.ammaccatura[FIANCO_AD]).epsilon(1e-6));
        CHECK(a.posto().x == doctest::Approx(g.posto().x).epsilon(1e-6));
        CHECK(b.posto().direzione == doctest::Approx(h.posto().direzione).epsilon(1e-6));
    }
}

TEST_CASE("lontane: senza contatto nessuna delle due cambia di un bit") {
    Corpo a(auto_(MUSTANG), 0, 0, 0, 80), b(auto_(FORD), 0, 2.6, 0, 80), c = a;
    ContattoAuto k;
    Comandi g;
    g.gas = 0.4;
    g.marcia = 3;
    for (int i = 0; i < 480; ++i) {
        a.v.passo(g);
        b.v.passo(g);
        c.v.passo(g);
        scontra(a.v, a.posto(), b.v, b.posto(), k);
    }
    CHECK(a.v.stato().x == c.v.stato().x);
    CHECK(a.v.stato().omega_motore == c.v.stato().omega_motore);
    CHECK(a.v.stato().urto.urti == 0);
}

TEST_CASE("sovrapposte: due auto messe una sull'altra non vengono scagliate via") {
    Corpo a(auto_(MUSTANG), 0, 0, 0, 60), b(auto_(MUSTANG), 1.0, 0.3, 0, 20);
    const Esito e = scontro(a, b, 2);
    CHECK(e.salto_a == 0.0);
    CHECK(e.salto_b == 0.0);
}

TEST_CASE("autoscontro: comandi a caso in un recinto, nessuna esplode e nessuna attraversa l'altra") {
    std::vector<std::future<std::string>> f;
    for (std::size_t n = 0; n < catalogo().size(); ++n)
        f.push_back(std::async(std::launch::async, [n]() -> std::string {
            const Scheda &s = catalogo()[n], &z = catalogo()[(n + 1) % catalogo().size()];
            int colpi = 0;   // in tutto: con comandi a caso due auto piccole e poco potenti possono non incontrarsi, una volta su sei
            for (unsigned seme = 1; seme <= 6; ++seme) {
                std::mt19937 caos(seme);
                const auto caso = [&](double p, double q) { return p + (q - p) * (static_cast<double>(caos()) / 4294967296.0); };
                Corpo a(s, -12, 0, 0, 60), b(z, 12, 0.5, 180, 60);
                ContattoAuto k;
                Comandi ca, cb;
                for (int i = 0; i < 240 * 30; ++i) {
                    if (i % 80 == 0)
                        for (Comandi* c : {&ca, &cb}) {
                            c->gas = caso(0, 1.4);
                            c->freno = caso(-4, 1);
                            c->sterzo = caso(-0.6, 0.6);
                            c->marcia = caso(0, 1) < 0.35 ? -1 : 1;
                            c->avviamento = true;
                        }
                    for (auto [c, g] : {std::pair{&a, &ca}, {&b, &cb}}) {   // le barriere vogliono le coordinate dell'auto
                        const double co = std::cos(c->da.direzione), si = std::sin(c->da.direzione);
                        std::vector<Barriera> recinto;
                        int id = 1;
                        for (auto [x, y, nx, ny] : {std::array{0.0, 14.0, 0.0, -1.0}, {0.0, -14.0, 0.0, 1.0}, {20.0, 0.0, -1.0, 0.0}, {-20.0, 0.0, 1.0, 0.0}}) {
                            const double dx = x - c->da.x, dy = y - c->da.y;
                            recinto.push_back({id++, TipoBarriera::muro, co * dx + si * dy, co * dy - si * dx, co * nx + si * ny, co * ny - si * nx});
                        }
                        c->v.passo(*g, {}, recinto);
                    }
                    const PostoAuto pa = a.posto(), pb = b.posto();
                    scontra(a.v, pa, b.v, pb, k);
                    if (k.forza > 0) ++colpi;
                    for (const Corpo* c : {&a, &b}) {
                        const StatoVeicolo& t = c->v.stato();
                        const PostoAuto p = c->posto();
                        const bool sano = std::isfinite(p.x + p.y + p.direzione + t.u + t.v + t.r + t.rollio + t.beccheggio) && std::abs(t.r) < 12 && std::hypot(t.u, t.v) < 50 && std::abs(t.rollio) < 0.6;
                        if (!sano || std::abs(p.x) > 20.5 || std::abs(p.y) > 14.5)
                            return s.id + " seme " + std::to_string(seme) + " passo " + std::to_string(i) + " x " + std::to_string(p.x) + " y " + std::to_string(p.y) + " r " + std::to_string(t.r);
                    }
                    if (std::hypot(pa.x - pb.x, pa.y - pb.y) < 0.9)
                        return s.id + " attraversa, seme " + std::to_string(seme) + " passo " + std::to_string(i) + " distanza " + std::to_string(std::hypot(pa.x - pb.x, pa.y - pb.y));
                }
            }
            if (colpi == 0) return s.id + ": non si sono mai toccate";
            return {};
        }));
    for (auto& x : f) CHECK(x.get() == "");
}
