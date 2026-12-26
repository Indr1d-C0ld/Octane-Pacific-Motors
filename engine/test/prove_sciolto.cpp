#include "doctest/doctest.h"

#include <cmath>
#include <future>
#include <random>
#include <string>
#include <vector>

#include "nucleo/sciolto.hpp"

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

Sciolto oggetto(const DatiSciolto& d, double x, double y) {
    Sciolto o;
    o.dati = d;
    o.x = x;
    o.y = y;
    return o;
}
Sciolto coricato(const DatiSciolto& d, double asse) {
    Sciolto o = oggetto(d, 0, 0);
    o.caduta = PI / 2.0;
    o.asse = asse;
    return o;
}
PostoAuto posto(const Veicolo& v) { return {v.stato().x, v.stato().y, v.stato().imbardata}; }
double inerzia(const Veicolo& v) {
    const DatiTelaio& t = v.scheda().telaio;
    return (t.inerzia_imbardata > 0 ? t.inerzia_imbardata : t.massa * t.passo * t.lunghezza * 0.23) * v.massa() / t.massa;
}
double giratore(const Sciolto& o) {   // come in sciolto.cpp
    const double s = std::sin(o.caduta), r2 = o.dati.raggio * o.dati.raggio;
    return 0.7 * r2 * (1 - s * s) + (r2 / 2 + o.dati.altezza * o.dati.altezza / 12) * s * s;
}
struct Moto {
    double x, y, giro, energia;
};
Moto moto(const Veicolo& v, const Sciolto& o) {
    const StatoVeicolo& s = v.stato();
    const double c = std::cos(s.imbardata), n = std::sin(s.imbardata), vx = s.u * c - s.v * n, vy = s.u * n + s.v * c, M = v.massa(), m = o.dati.massa, j = m * giratore(o);
    return {M * vx + m * o.vx, M * vy + m * o.vy, M * (s.x * vy - s.y * vx) + inerzia(v) * s.r + m * (o.x * o.vy - o.y * o.vx) + j * o.giro,
            0.5 * (M * (vx * vx + vy * vy) + inerzia(v) * s.r * s.r + m * (o.vx * o.vx + o.vy * o.vy) + j * o.giro * o.giro)};
}
// Quanto il barile è entrato nell'auto, misurato dal muso, se le sta davanti
double dentro(const Veicolo& v, const Sciolto& o) {
    const StatoVeicolo& s = v.stato();
    const double c = std::cos(s.imbardata), n = std::sin(s.imbardata), x = c * (o.x - s.x) + n * (o.y - s.y), y = c * (o.y - s.y) - n * (o.x - s.x);
    const Sagoma& g = v.sagoma();
    if (std::abs(y) > g.y[FIANCO_AS] || x < g.x[CODA_S]) return 0.0;
    return std::max(0.0, std::min(g.x[MUSO_S] - x, g.y[FIANCO_AS] - std::abs(y)) + o.dati.raggio);
}

struct Esito {
    double prima = 0, dopo = 0;        // m/s dell'auto
    double barile = 0;                 // m/s, la massima
    double fondo = 0;                  // m
    double moto_ = 0, giro = 0;        // quantità di moto e momento angolare creati, il passo peggiore
    double creata = 0;                 // J in più dell'inizio del contatto, i peggiori, solo per opera dell'urto
    double picco_g = 0;
    int urti = 0;
};
Esito urta(Veicolo& v, Sciolto& o, double secondi = 1.0) {
    Comandi g;
    g.marcia = 0;
    ContattoSciolto c;
    Esito e;
    double conto = 0;
    int dal_tocco = -1;
    for (int i = 0; i < 240 * secondi; ++i) {
        v.passo(g);
        avanza(o);
        const Moto a = moto(v, o);
        const double u = std::hypot(v.stato().u, v.stato().v);
        travolgi(v, posto(v), o, c);
        const Moto b = moto(v, o);
        if (c.attivo && dal_tocco < 0) dal_tocco = i, e.prima = u;
        if (dal_tocco < 0) continue;
        if (!o.dati.fisso) {
            e.moto_ = std::max(e.moto_, std::hypot(b.x - a.x, b.y - a.y));
            e.giro = std::max(e.giro, std::abs(b.giro - a.giro));
            conto += b.energia - a.energia;
            e.creata = std::max(e.creata, conto);
        }
        e.barile = std::max(e.barile, std::hypot(o.vx, o.vy));
        e.fondo = std::max(e.fondo, dentro(v, o));
        e.picco_g = std::max(e.picco_g, v.stato().urto.picco_g);
        if (i - dal_tocco < 60) e.dopo = std::hypot(v.stato().u, v.stato().v);   // un quarto di secondo
    }
    e.urti = v.stato().urto.urti;
    return e;
}
double muso(const Veicolo& v) { return std::max(v.stato().urto.ammaccatura[MUSO_S], v.stato().urto.ammaccatura[MUSO_D]); }

}  // namespace

TEST_CASE("sciolto: da 5 a 60 m/s ogni auto perde quel che il barile prende, e non gli passa attraverso") {
    std::vector<std::future<std::string>> f;
    for (const Scheda& s : catalogo())
        f.push_back(std::async(std::launch::async, [&s]() -> std::string {
            for (const DatiSciolto& d : {barile_vuoto(), barile_acqua(), barile_sabbia()})
                for (const double lato : {0.0, 0.35, -0.6, 0.95})
                    for (const double v0 : {5.0, 12.0, 25.0, 40.0, 60.0}) {
                        Veicolo v(s);
                        v.lancia(v0, static_cast<int>(s.trasmissione.rapporti.size()));
                        Sciolto o = oggetto(d, 7, lato);
                        const Esito e = urta(v, o, 7 / v0 + 1.0);
                        const double insieme = d.massa / (d.massa + v.massa()) * v0;
                        const std::string dove = s.id + " barile da " + std::to_string(int(d.massa)) + " kg, lato " + std::to_string(lato) + ", " + std::to_string(int(v0)) + " m/s: ";
                        if (!std::isfinite(e.dopo + e.barile + o.x + o.y + o.asse)) return dove + "numeri rotti";
                        if (e.moto_ > 1e-6 || e.giro > 1e-5) return dove + "quantità di moto " + std::to_string(e.moto_) + " " + std::to_string(e.giro);
                        if (e.creata > 1e-6) return dove + "energia creata " + std::to_string(e.creata);
                        if (e.fondo > 1.5) return dove + "dentro di " + std::to_string(e.fondo);
                        if (std::abs(lato) < 0.5 && e.prima - e.dopo < 0.9 * insieme) return dove + "ha perso solo " + std::to_string(e.prima - e.dopo) + " su " + std::to_string(insieme);
                        if (e.prima - e.dopo > 1.6 * insieme + 0.5) return dove + "ha perso troppo, " + std::to_string(e.prima - e.dopo) + " su " + std::to_string(insieme);
                        if (e.barile > 1.5 * v0) return dove + "il barile va a " + std::to_string(e.barile);
                        if (e.urti < 1) return dove + "nessun urto contato";
                    }
            return {};
        }));
    for (auto& x : f) CHECK(x.get() == "");
}

TEST_CASE("sciolto: il barile vuoto si sente appena, quello pieno rovina il muso") {
    const auto colpo = [](const DatiSciolto& d, double v0) {
        Veicolo v(auto_(MUSTANG));
        v.lancia(v0, 4);
        Sciolto o = oggetto(d, 7, 0.1);
        const Esito e = urta(v, o, 7 / v0 + 0.3);
        return std::array{e.prima - e.dopo, muso(v), e.picco_g};
    };
    const auto vuoto = colpo(barile_vuoto(), 15), acqua = colpo(barile_acqua(), 15), sabbia = colpo(barile_sabbia(), 15);
    CHECK(vuoto[0] < 0.6);
    CHECK(vuoto[1] == 0.0);
    CHECK(acqua[0] > 3 * vuoto[0]);
    CHECK(sabbia[0] > acqua[0]);
    CHECK(sabbia[1] > acqua[1]);
    CHECK(acqua[1] > 0.10);
    CHECK(sabbia[2] > acqua[2]);
    CHECK(sabbia[2] < 20);
    CHECK(colpo(barile_vuoto(), 40)[1] > 0.10);
}

TEST_CASE("sciolto: spinto piano resta in piedi, colpito cade e ci resta") {
    for (const DatiSciolto& d : {barile_vuoto(), barile_sabbia()}) {
        Veicolo piano(auto_(MUSTANG)), forte(auto_(MUSTANG));
        piano.lancia(1.8, 1);
        forte.lancia(8, 2);
        Sciolto a = oggetto(d, 3.5, 0.2), b = oggetto(d, 5, 0.2);
        urta(piano, a, 2);
        urta(forte, b, 3);
        CHECK(a.in_piedi());
        CHECK(a.x > 3.55);
        CHECK(b.caduta == PI / 2.0);
        CHECK(b.x > 6.0);
    }
}

TEST_CASE("sciolto: sul muso finisce di lato, dalla parte da cui è stato preso") {
    for (const double lato : {0.3, 0.6}) {
        Veicolo a(auto_(MUSTANG)), b(auto_(MUSTANG));
        a.lancia(15, 4);
        b.lancia(15, 4);
        Sciolto s = oggetto(barile_vuoto(), 7, lato), d = oggetto(barile_vuoto(), 7, -lato);
        urta(a, s, 3);
        urta(b, d, 3);
        CHECK(s.y > lato + 0.5);
        // Lo specchio è lo stesso urto
        CHECK(s.x == doctest::Approx(d.x).epsilon(1e-6));
        CHECK(s.y == doctest::Approx(-d.y).epsilon(1e-6));
        CHECK(a.stato().imbardata == doctest::Approx(-b.stato().imbardata).epsilon(1e-6));
        CHECK(a.stato().urto.ammaccatura[MUSO_S] == b.stato().urto.ammaccatura[MUSO_D]);
    }
}

TEST_CASE("sciolto: in discesa il vuoto di traverso rotola, quello di sabbia e quelli in piedi no") {
    const Terreno giu{1.0, -0.07, 0.0};   // scende verso x
    const auto lascia = [&](Sciolto o, double secondi, const Terreno& t) {
        for (int i = 0; i < 240 * secondi; ++i) avanza(o, t);
        return o;
    };
    const Sciolto traverso = lascia(coricato(barile_vuoto(), PI / 2), 12, giu), acqua = lascia(coricato(barile_acqua(), PI / 2), 12, giu);
    CHECK(traverso.x > 8);
    CHECK(traverso.vx > 1.0);
    CHECK(traverso.vx < 8.0);            // l'aria lo tiene
    CHECK(std::abs(traverso.rotola) == doctest::Approx(traverso.vx).epsilon(0.02));
    CHECK(std::abs(traverso.y) < 1e-6);
    CHECK(acqua.vx > traverso.vx);       // pesa di più e l'acqua non gira
    CHECK(lascia(coricato(barile_sabbia(), PI / 2), 12, giu).fermo());
    CHECK(lascia(coricato(barile_vuoto(), 0.0), 12, giu).fermo());        // punta a valle: striscerebbe
    CHECK(lascia(oggetto(barile_vuoto(), 0, 0), 12, giu).x == 0.0);
    CHECK(lascia(coricato(barile_vuoto(), PI / 2), 5, {1.0, -0.02, 0.0}).x == doctest::Approx(0.0).epsilon(1e-3));   // pendenza da nulla
}

TEST_CASE("sciolto: in piano tutto si ferma, e per il lungo striscia come dice l'attrito") {
    for (const DatiSciolto& d : {barile_vuoto(), barile_acqua(), barile_sabbia()})
        for (const double asse : {0.0, 0.7, PI / 2}) {
            Sciolto o = coricato(d, asse);
            o.vx = 12;
            o.giro = 4;
            int i = 0;
            for (; i < 240 * 90 && !o.fermo(); ++i) avanza(o);
            INFO(d.massa << " kg, asse " << asse << ": fermo dopo " << i * PASSO << " s a " << o.x << " m");
            CHECK(o.fermo());
        }
    Sciolto o = coricato(barile_sabbia(), 0.0);
    o.vx = 10;
    while (!o.fermo()) avanza(o);
    CHECK(o.x == doctest::Approx(100 / (2 * 0.45 * GRAVITA)).epsilon(0.05));
}

TEST_CASE("sciolto: contro un paracarro l'auto si ferma, di striscio devia") {
    for (const char* id : {MUSTANG, "chrysler_imperial_1961", "ford_v8_tudor_1932"})
        for (const double v0 : {6.0, 13.4, 25.0, 45.0}) {
            Veicolo v(auto_(id)), w(auto_(id));
            v.lancia(v0, 3);
            w.lancia(v0, 3);
            Sciolto pieno = oggetto(paracarro(), 8, 0.0), filo = oggetto(paracarro(), 8, w.sagoma().y[FIANCO_AS] + 0.10);
            const Esito e = urta(v, pieno, 8 / v0 + 1.0), z = urta(w, filo, 8 / v0 + 1.0);
            INFO(id << " " << v0 << " dentro " << e.fondo << " g " << e.picco_g << " di striscio da " << z.prima << " a " << z.dopo);
            CHECK(pieno.x == 8);
            CHECK(e.dopo < 0.30 * v0);
            CHECK(v.stato().x + v.sagoma().x[MUSO_S] < 8 + 2.2);
            CHECK(z.dopo > 0.75 * v0);
            CHECK(z.urti >= 1);
            CHECK(z.fondo < 0.45);                // lo sfiora: non lo attraversa
        }
}

TEST_CASE("sciolto: fra l'auto e il guardrail il barile si schiaccia, ma nessuno passa") {
    for (const DatiSciolto& d : {barile_vuoto(), barile_sabbia()})
        for (const double v0 : {5.0, 15.0, 30.0}) {
            Veicolo v(auto_(MUSTANG));
            v.lancia(v0, 3);
            const Barriera muro{1, TipoBarriera::muro, 10, 0, -1, 0};
            Sciolto o = oggetto(d, 9.6, 0.1);
            ContattoSciolto c;
            Comandi g;
            g.marcia = 0;
            double avanti = 0, fondo = 0;
            for (int i = 0; i < 240 * 3; ++i) {
                v.passo(g, {}, std::span(&muro, 1));
                avanza(o);
                rimbalza(o, muro);
                travolgi(v, posto(v), o, c);
                avanti = std::max(avanti, v.stato().x + v.sagoma().x[MUSO_S]);
                fondo = std::max(fondo, o.x);
            }
            INFO(d.massa << " kg a " << v0 << " m/s: muso fino a " << avanti << ", barile a " << o.x << ", " << v.stato().urto.picco_g << " g");
            CHECK(fondo < 10 - d.raggio + 0.15);
            CHECK(avanti < 10 + 0.045 * v0);      // il muro si schiaccia contro il muso come senza barile
            CHECK(v.stato().u < 1.0);
            CHECK(std::isfinite(o.x + o.y + v.stato().r));
        }
}

TEST_CASE("sciolto: un barile con le spalle al muro ferma l'auto da solo") {
    for (const DatiSciolto& d : {barile_vuoto(), barile_sabbia()})
        for (const double v0 : {3.0, 5.0, 9.0, 13.0, 20.0, 30.0}) {
            Veicolo v(auto_(MUSTANG));
            v.lancia(v0, 3);
            const Barriera muro{1, TipoBarriera::muro, 10, 0, -1, 0};   // lo sa solo il barile: l'auto trova lui
            Sciolto o = oggetto(d, 9.6, 0.0);
            ContattoSciolto c;
            Comandi g;
            g.marcia = 0;
            double avanti = 0;
            for (int i = 0; i < 240 * 3; ++i) {
                v.passo(g);
                avanza(o);
                rimbalza(o, muro);
                travolgi(v, posto(v), o, c);
                avanti = std::max(avanti, v.stato().x + v.sagoma().x[MUSO_S]);
            }
            INFO(d.massa << " kg a " << v0 << " m/s: muso fino a " << avanti);
            CHECK(avanti < 10.25 + 0.04 * v0);
            CHECK(v.stato().u < 0.5);
        }
}

TEST_CASE("sciolto: spinto a lungo resta davanti al muso, non affonda piano piano") {
    for (const double v0 : {10.0, 30.0, 60.0}) {
        Veicolo v(auto_(MUSTANG));
        v.lancia(v0, 4);
        Sciolto o = oggetto(barile_vuoto(), 8, 0.0);
        const Esito e = urta(v, o, 8);
        INFO(v0 << " m/s: dentro di " << e.fondo);
        CHECK(e.fondo < 0.95);
    }
}

TEST_CASE("sciolto: rimbalza sulla barriera, che finisce dove finisce") {
    Barriera b{1, TipoBarriera::guardrail, 0, 5, 0, -1};   // la tangente è (ny, -nx) = (-1, 0)
    b.da = -10;
    b.a = 10;
    for (const double x : {0.0, 30.0}) {
        Sciolto o = coricato(barile_vuoto(), 0.0);
        o.x = x;
        o.vy = 8;
        for (int i = 0; i < 480; ++i) avanza(o), rimbalza(o, b);
        CHECK((o.y < 5) == (x == 0.0));
    }
}

TEST_CASE("sciolto: lontano o messo dentro a mano, l'auto non se ne accorge") {
    Veicolo a(auto_(MUSTANG)), b = a;
    a.lancia(20, 3);
    b.lancia(20, 3);
    Sciolto lato = oggetto(barile_sabbia(), 20, 1.6), sopra = oggetto(barile_sabbia(), 0.3, 0.2);
    ContattoSciolto c, k;
    Comandi g;
    g.gas = 0.4;
    g.marcia = 3;
    for (int i = 0; i < 480; ++i) {
        a.passo(g);
        b.passo(g);
        travolgi(a, posto(a), lato, c);
        travolgi(a, posto(a), sopra, k);
    }
    CHECK(a.stato().x == b.stato().x);
    CHECK(a.stato().omega_motore == b.stato().omega_motore);
    CHECK(a.stato().urto.urti == 0);
    CHECK(sopra.vx == 0.0);
}

TEST_CASE("sciolto: comandi a caso in un recinto pieno di barili, niente esplode e niente sparisce") {
    std::vector<std::future<std::string>> f;
    for (const Scheda& s : catalogo())
        f.push_back(std::async(std::launch::async, [&s]() -> std::string {
            int colpi = 0;   // in tutto: un'auto piccola e poco potente può girare fra i barili senza toccarne uno
            for (unsigned seme = 1; seme <= 4; ++seme) {
                std::mt19937 caos(seme);
                const auto caso = [&](double p, double q) { return p + (q - p) * (static_cast<double>(caos()) / 4294967296.0); };
                Veicolo v(s);
                v.lancia(16, 2);
                std::vector<Sciolto> o;
                for (int i = 0; i < 6; ++i) o.push_back(oggetto(i % 3 == 0 ? barile_vuoto() : i % 3 == 1 ? barile_acqua() : barile_sabbia(), caso(5, 16), caso(-10, 10)));
                o.push_back(oggetto(paracarro(), -8, 5));
                std::vector<ContattoSciolto> k(o.size());
                std::vector<Barriera> recinto;
                int id = 1;
                for (auto [x, y, nx, ny] : {std::array{0.0, 14.0, 0.0, -1.0}, {0.0, -14.0, 0.0, 1.0}, {20.0, 0.0, -1.0, 0.0}, {-20.0, 0.0, 1.0, 0.0}}) recinto.push_back({id++, TipoBarriera::muro, x, y, nx, ny});
                Comandi g;
                for (int i = 0; i < 240 * 40; ++i) {
                    if (i % 80 == 0) {
                        g.gas = caso(0, 1.4);
                        g.freno = caso(-4, 1);
                        g.sterzo = caso(-0.6, 0.6);
                        g.marcia = caso(0, 1) < 0.35 ? -1 : 1;
                        g.avviamento = true;
                    }
                    v.passo(g, {}, recinto);
                    for (std::size_t j = 0; j < o.size(); ++j) {
                        avanza(o[j]);
                        for (const Barriera& b : recinto) rimbalza(o[j], b);
                        travolgi(v, posto(v), o[j], k[j]);
                        if (k[j].forza > 0) ++colpi;
                        const std::string dove = s.id + " seme " + std::to_string(seme) + " passo " + std::to_string(i) + " oggetto " + std::to_string(j) + ": ";
                        if (!std::isfinite(o[j].x + o[j].y + o[j].asse + o[j].rotola)) return dove + "numeri rotti";
                        if (std::hypot(o[j].vx, o[j].vy) > 40) return dove + "vola a " + std::to_string(std::hypot(o[j].vx, o[j].vy));
                        if (std::abs(o[j].x) > 20 || std::abs(o[j].y) > 14) return dove + "fuori dal recinto";
                    }
                    const StatoVeicolo& t = v.stato();
                    if (!std::isfinite(t.x + t.y + t.r + t.rollio) || std::abs(t.r) > 12 || std::hypot(t.u, t.v) > 50 || std::abs(t.x) > 20.6 || std::abs(t.y) > 14.6) return s.id + " seme " + std::to_string(seme) + ": auto persa";
                }
            }
            if (colpi == 0) return s.id + ": non ha toccato niente";
            return {};
        }));
    for (auto& x : f) CHECK(x.get() == "");
}
