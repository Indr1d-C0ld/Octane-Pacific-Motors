// Prove del disegno: le carrozzerie rispettano le schede, il disegno non tocca la fisica, la strada torna su sé stessa.

#include <cstdlib>
#include <cstring>
#include <filesystem>

#include "doctest/doctest.h"
#include "guida.hpp"

using namespace octane;

namespace {
const std::string DATI = OCTANE_DATI;
float F_(double v) { return static_cast<float>(v); }

std::vector<std::string> modelli() {
    std::vector<std::string> v;
    for (const auto& f : std::filesystem::directory_iterator(DATI + "/modelli"))
        if (f.path().extension() == ".toml") v.push_back(f.path().stem().string());
    std::sort(v.begin(), v.end());
    return v;
}
}  // namespace

TEST_CASE("modelli: forma e scheda tecnica dicono le stesse misure") {
    const auto elenco = modelli();
    REQUIRE(elenco.size() >= 3);
    for (const auto& id : elenco) {
        CAPTURE(id);
        const ModelloAuto m = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml");
        const Scheda s = Scheda::carica(DATI + "/auto/" + id + ".toml");
        CHECK(m.passo == doctest::Approx(s.telaio.passo).epsilon(0.001));
        CHECK(m.carreggiata[0] == doctest::Approx(s.telaio.carreggiata_ant).epsilon(0.006));
        CHECK(m.carreggiata[1] == doctest::Approx(s.telaio.carreggiata_post).epsilon(0.006));
        CHECK(m.ingombro().lungo == doctest::Approx(s.telaio.lunghezza).epsilon(0.02));
        CHECK(m.ingombro().largo == doctest::Approx(s.telaio.larghezza).epsilon(0.03));
        CHECK(m.altezza == doctest::Approx(s.telaio.altezza).epsilon(0.01));
        CHECK(m.ruota.raggio == doctest::Approx(s.gomme.raggio).epsilon(0.05));
    }
}

TEST_CASE("modelli: un file sbagliato dice dove") {
    const std::string f = (std::filesystem::temp_directory_path() / ("octane_prova_" + std::to_string(std::rand()) + ".toml")).string();
    std::FILE* p = std::fopen(f.c_str(), "w");
    REQUIRE(p);
    std::fputs("nome = \"x\"\npasso = 2.5\ncolore = \"a\"\n[colori]\na = [1, 2, 3]\n[[linea]]\nnome = \"fondo\"\npunti = [[1.0, 0.5, 0.2], [0.5, 0.5, 0.2]]\n", p);
    std::fclose(p);
    CHECK_THROWS_WITH_AS(ModelloAuto::carica(f), doctest::Contains("linea fondo"), std::runtime_error);
    std::filesystem::remove(f);
}

TEST_CASE("percorso: da distanza e scarto al mondo, e ritorno") {
    const Percorso p = Percorso::carica(DATI + "/luoghi/litoranea.toml");
    CHECK(p.lunghezza() > 4500);
    for (float s = 30; s < p.lunghezza() - 30; s += 37.3f)
        for (const float d : {-5.5f, -1.7f, 0.0f, 3.0f}) {
            const V3 v = p.punto_a(s, d);
            const auto q = p.proietta(v.x, v.y, s + 6.0f);
            CHECK(std::abs(q.s - s) < 0.05f);
            CHECK(std::abs(q.d - d) < 0.02f);
        }
}

TEST_CASE("percorso: pendenze da strada vera") {
    const Percorso p = Percorso::carica(DATI + "/luoghi/litoranea.toml");
    for (float s = 0; s < p.lunghezza(); s += 5) {
        const auto q = p.in(s);
        CHECK(std::abs(std::tan(q.pendenza)) < 0.08f);
        CHECK(std::abs(q.inclinazione) <= 0.0701f);
        CHECK(q.p.z > 12.0f);   // mai vicino al mare
        CHECK(q.curva * q.inclinazione <= 1e-6f);   // l'inclinazione aiuta la curva, non la contrasta
    }
}

TEST_CASE("colori: 256 voci, foschia che parte da niente") {
    Palette p = Palette::carica(DATI + "/palette/giorno.pal");
    p.vernicia(VERNICE_A, {176, 24, 28});
    for (int r = SISTEMA + 1; r < LUCI; ++r)   // ogni rampa sale dal buio alla luce
        for (int i = 1; i < 16; ++i) {
            const auto a = p.rgb(r * 16 + i - 1), b = p.rgb(r * 16 + i);
            CHECK(3 * b[0] + 6 * b[1] + b[2] >= 3 * a[0] + 6 * a[1] + a[2]);
        }
    Foschia f;
    f.calcola(p, {238, 212, 180});
    for (int i = 0; i < 256; ++i) CHECK(f(0, static_cast<std::uint8_t>(i)) == i);
}

TEST_CASE("disegno: non tocca la fisica e si ripete identico") {
    Guida a("ford_mustang_fastback_1965", "", "litoranea", 300, 20), b("ford_mustang_fastback_1965", "", "litoranea", 300, 20);
    Tela ta, tb;
    for (int i = 0; i < 180; ++i) {
        a.avanza(1.0 / 60, a.pilota_automatico(25)), b.avanza(1.0 / 60, b.pilota_automatico(25));
        if (i % 45 == 0) a.disegna(ta);   // solo la prima disegna strada facendo
    }
    CHECK(a.veicolo().stato().x == b.veicolo().stato().x);
    CHECK(a.veicolo().stato().imbardata == b.veicolo().stato().imbardata);
    CHECK(a.veicolo().stato().omega_motore == b.veicolo().stato().omega_motore);
    a.disegna(ta), b.disegna(tb);
    CHECK(std::memcmp(ta.dati(), tb.dati(), static_cast<std::size_t>(LARGHEZZA_TELA) * ALTEZZA_TELA) == 0);
}

TEST_CASE("abitacolo: ogni auto ha il suo, e lascia vedere la strada") {
    const Carattere p = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), m = Carattere::carica(DATI + "/caratteri/stampino16.fnt");
    constexpr std::size_t PIXEL = static_cast<std::size_t>(LARGHEZZA_TELA) * ALTEZZA_TELA;
    std::vector<std::vector<std::uint8_t>> visti;
    for (const auto& id : modelli()) {
        CAPTURE(id);
        const Abitacolo a = Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", p, m);
        const auto coperti = static_cast<double>(std::count(a.maschera(), a.maschera() + PIXEL, std::uint8_t{1})) / PIXEL;
        CHECK(coperti > 0.40);
        CHECK(coperti < 0.70);
        Tela t;
        const Tela s(a.specchio.w, a.specchio.h);
        Abitacolo::Lettura l;
        a.disegna(t, l, s);
        std::vector<std::uint8_t> fermo(t.dati(), t.dati() + PIXEL);
        const auto diversi = [&] {   // quanti pixel si muovono quando cambia la lettura
            a.disegna(t, l, s);
            std::size_t n = 0;
            for (std::size_t i = 0; i < PIXEL; ++i) n += t.dati()[i] != fermo[i];
            return n;
        };
        CHECK(diversi() == 0);
        l.mph = 60;
        CHECK(diversi() > 20);
        l.mph = 0, l.giri = 3000;
        CHECK(diversi() > 20);
        l.giri = 0, l.volante = 0.8;
        CHECK(diversi() > 2000);
        for (const auto& v : visti) CHECK(v != fermo);
        visti.push_back(std::move(fermo));
    }
}

TEST_CASE("abitacolo: nello specchietto si vede chi sta dietro") {
    // stessa strada e stesso istante, con e senza un'auto dietro: cambia il vetro dello specchietto, non il resto del mondo davanti
    const std::string id = "ford_mustang_fastback_1965", altra = "dodge_charger_daytona_1969";
    Guida sola(id, "", "litoranea", 300, 25), due(id, "", "litoranea", 300, 25, altra, -14.0f);
    REQUIRE(due.distacco() < -10.0f);
    Tela a, b;
    sola.disegna(a), due.disegna(b);
    const Rettangolo s = Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), Carattere::carica(DATI + "/caratteri/stampino16.fnt")).specchio;
    int vetro = 0, fuori = 0;
    for (int y = 0; y < ALTEZZA_TELA - 15; ++y)   // la riga in fondo dice chi c'è e a che distanza
        for (int x = 0; x < LARGHEZZA_TELA; ++x)
            if (a.at(x, y) != b.at(x, y)) ++(x >= s.x && x < s.x + s.w && y >= s.y && y < s.y + s.h ? vetro : fuori);
    CHECK(vetro > 150);
    CHECK(fuori == 0);
}

TEST_CASE("bordi: guardrail e scarpata fermano l'auto") {
    // a 70 km/h si sterza finché non si tocca, poi si frena: l'auto resta in strada e porta il segno
    for (const double lato : {-1.0, 1.0}) {
        CAPTURE(lato);
        Guida g("ford_mustang_fastback_1965", "", "litoranea", 300, 19.5);
        float estremo = 0;
        double forte = 0, picco = 0;
        for (int i = 0; i < 480; ++i) {
            const bool toccato = g.veicolo().stato().urto.urti > 0;
            ComandiGiocatore c;
            c.sterzo = toccato ? 0.0 : lato * 0.6, c.freno = toccato ? 0.6 : 0.0;
            g.avanza(1.0 / 60, c);
            estremo = std::max(estremo, F_(lato) * g.scarto());
            forte = std::max(forte, g.veicolo().stato().urto.velocita), picco = std::max(picco, g.veicolo().stato().urto.picco_g);
        }
        const auto& u = g.veicolo().stato().urto;
        MESSAGE("lato " << lato << ": urti " << u.urti << ", " << forte * 3.6 << " km/h, " << picco << " g, ammaccatura " << *std::max_element(u.ammaccatura.begin(), u.ammaccatura.end()) << " m, scarto massimo " << estremo << " m");
        CHECK(u.urti >= 1);
        CHECK(forte * 3.6 > 5.0);
        CHECK(u.sfondata < 0);
        CHECK(g.rientri() == 0);
        CHECK(estremo < 7.3f);
        g.soccorso();
        CHECK(g.veicolo().stato().urto.urti == 0);
        CHECK(std::abs(g.scarto() + 1.72f) < 0.01f);
    }
}

TEST_CASE("bordi: il guardrail della fisica è quello disegnato") {
    const Percorso p = Percorso::carica(DATI + "/luoghi/litoranea.toml");
    const Costa c(p, 1965);
    const auto& g = c.guardrail();
    REQUIRE(!g.empty());
    float coperti = 0;
    for (std::size_t i = 0; i < g.size(); ++i) {
        CHECK(g[i].a > g[i].da);
        if (i) CHECK(g[i].da > g[i - 1].a + 1.0f);
        coperti += g[i].a - g[i].da;
    }
    MESSAGE(g.size() << " tratti di guardrail, " << 100 * coperti / p.lunghezza() << "% della strada");
    CHECK(coperti < p.lunghezza());
}

TEST_CASE("liquidi: le lancette leggono il motore, e spostare l'auto non fa il pieno") {
    for (const auto& id : modelli()) {
        CAPTURE(id);
        Guida g(id, "", "litoranea", 300, 20);
        const auto prima = g.lettura();
        for (int i = 0; i < 600; ++i) g.avanza(1.0 / 60, g.pilota_automatico(20));
        const auto l = g.lettura();
        MESSAGE(id << ": benzina " << l.benzina << ", acqua " << l.acqua << ", olio " << l.olio);
        CHECK(prima.benzina > 0.99);
        CHECK(l.benzina < prima.benzina);
        CHECK(l.benzina > 0.98);
        CHECK(l.acqua > 0.2);
        CHECK(l.acqua < 0.8);
        CHECK(l.olio > 0.15);
        CHECK(l.olio < 0.95);
    }
    const Percorso p = Percorso::carica(DATI + "/luoghi/litoranea.toml");
    const Costa c(p, 1965);
    Mezzo m("ford_mustang_fastback_1965", p, c, -1.72f);
    auto quasi_secca = m.veicolo->stato().liquidi;
    quasi_secca.benzina = 3, quasi_secca.acqua = 101;
    m.veicolo->liquidi(quasi_secca);
    m.colloca(100, 0);
    CHECK(m.veicolo->stato().liquidi.benzina == 3);
    CHECK(m.veicolo->stato().liquidi.acqua == 101);
    m.colloca(100, 0, true);
    CHECK(m.veicolo->stato().liquidi.benzina == 10);
    CHECK(m.veicolo->stato().liquidi.acqua < 95);
}

TEST_CASE("rivale: si tocca e non si attraversa") {
    // affiancati a 70 km/h, il giocatore gli va addosso e insiste
    Guida g("ford_mustang_fastback_1965", "", "litoranea", 300, 19.5, "dodge_charger_daytona_1969", 0.0f);
    REQUIRE(g.rivale());
    float vicino = 1e9f;
    double forza = 0;
    for (int i = 0; i < 300; ++i) {
        ComandiGiocatore c = g.pilota_automatico(19.5);
        c.sterzo = i < 150 ? 0.5 : c.sterzo;
        g.avanza(1.0 / 60, c);
        if (std::abs(g.distacco()) < 3.0f) vicino = std::min(vicino, g.rivale()->posto.d - g.scarto());
        forza = std::max(forza, g.contatto().forza);
    }
    MESSAGE("distanza minima fra gli assi " << vicino << " m, spinta massima " << forza / 1000 << " kN, urti " << g.veicolo().stato().urto.urti << " e " << g.rivale()->veicolo->stato().urto.urti);
    CHECK(forza > 1000);
    CHECK(g.veicolo().stato().urto.urti >= 1);
    CHECK(g.rivale()->veicolo->stato().urto.urti >= 1);
    CHECK(vicino > 1.6f);   // affiancate starebbero a 1,84 m: il margine è lamiera schiacciata e auto di traverso
    CHECK(vicino < 2.2f);
    g.soccorso();
    g.avanza(1.0 / 60, {});
    CHECK(g.veicolo().stato().urto.urti == 0);
}

TEST_CASE("strada: tutta la Litoranea senza uscire") {
    const char* id = std::getenv("OCTANE_AUTO");
    Guida g(id ? id : "ford_mustang_fastback_1965", "", "litoranea", 12);
    float massimo = 0, prima = g.posizione();
    double tempo = 0;
    for (; tempo < 260 && g.posizione() >= prima - 1.0f; tempo += 1.0 / 60) {
        prima = g.posizione();
        g.avanza(1.0 / 60, g.pilota_automatico(25));
        massimo = std::max(massimo, std::abs(g.scarto() + 1.72f));
    }
    MESSAGE((id ? id : "") << ": " << tempo << " s, scarto massimo dalla corsia " << massimo << " m");
    CHECK(g.rientri() == 0);
    CHECK(prima > 4300);
    CHECK(massimo < 1.6f);
}
