// Prove del disegno: le carrozzerie rispettano le schede, il disegno non tocca la fisica, la strada torna su sé stessa.

#include <cstdlib>
#include <cstring>
#include <ctime>
#include <filesystem>
#include <map>

#include "doctest/doctest.h"
#include "gara.hpp"
#include "garage.hpp"
#include "grafica/costa.hpp"
#include "guida.hpp"
#include "nucleo/collaudo.hpp"
#include "nucleo/motore.hpp"
#include "piloti.hpp"
#include "scritte.hpp"
#include "suono.hpp"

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

TEST_CASE("colori: rampe dal buio alla luce, ombra che scurisce") {
    Palette p = Palette::carica(DATI + "/palette/tramonto.pal");
    p.vernicia(VERNICE_A, {176, 24, 28});
    for (int r = SISTEMA + 1; r < LUCI; ++r)   // ogni rampa sale dal buio alla luce
        for (int i = 1; i < 16; ++i) {
            const auto a = p.rgb(r * 16 + i - 1), b = p.rgb(r * 16 + i);
            CHECK(3 * b[0] + 6 * b[1] + b[2] >= 3 * a[0] + 6 * a[1] + a[2]);
        }
    const auto chiaro = [&](int i) { const auto c = p.rgb(i); return 3 * c[0] + 6 * c[1] + c[2]; };
    const Tinte o = p.ombra(0.62);
    for (int i = 16; i < LUCI * 16; ++i) {
        CHECK(chiaro(o[static_cast<std::size_t>(i)]) <= chiaro(i));
        CHECK(o[static_cast<std::size_t>(i)] / 16 == i / 16);   // una riga gialla in ombra resta gialla
    }
    Tinte t = tinte_uguali();
    p.ritingi(t, VERNICE_C, {20, 20, 24});
    for (int i = 0; i < 256; ++i) {
        CAPTURE(i);
        if (i / 16 != VERNICE_C) CHECK(t[static_cast<std::size_t>(i)] == i);
        else CHECK(t[static_cast<std::size_t>(i)] / 16 < VERNICE_A);   // la seconda tinta non prende in prestito la vernice di un'altra auto
    }
}

TEST_CASE("sprite: ogni auto ha tutte le sue vedute") {
    for (const auto& id : modelli()) {
        CAPTURE(id);
        const FoglioAuto f = FoglioAuto::carica(DATI + "/sprite/auto/" + id);
        CHECK(f.viste() == static_cast<std::size_t>(scala_sprite::ANGOLI * (scala_sprite::GRADINI + scala_sprite::GRADINI_ALTI - scala_sprite::PRIMO_ALTO)));
        const float lungo = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml").ingombro().lungo;
        for (const bool alta : {false, true})
            for (int g = alta ? scala_sprite::PRIMO_ALTO : 0; g < (alta ? scala_sprite::GRADINI_ALTI : scala_sprite::GRADINI); ++g)
                for (const float a : scala_sprite::angoli()) {
                    CAPTURE(alta);
                    CAPTURE(g);
                    CAPTURE(a);
                    const auto s = f.scegli(alta, a, scala_sprite::misura(g));
                    CHECK(s.misura == doctest::Approx(scala_sprite::misura(g)).epsilon(0.001));
                    for (const Vignetta& v : {s.vista->scocca, s.vista->ruote, s.vista->ruote_mosse}) {
                        CHECK((v.w > 0 && v.h > 0));
                        CHECK((v.x + v.w <= s.foglio->w && v.y + v.h <= s.foglio->h));
                    }
                    CHECK(static_cast<float>(s.vista->scocca.w) > 1.3f * s.misura);              // mai più stretta dell'auto vista da dietro
                    if (std::abs(a) == 90) CHECK(std::abs(static_cast<float>(s.vista->scocca.w) / s.misura / lungo - 1) < 0.17f);   // di fianco è lunga quanto dice la scheda, più la prospettiva, che con un'Imperial si sente di più
                }
    }
}

TEST_CASE("sprite: due vedute vicine non sono la stessa") {   // l'auto gira davvero: fra un angolo e il prossimo il disegno cambia
    const FoglioAuto f = FoglioAuto::carica(DATI + "/sprite/auto/ford_mustang_fastback_1965");
    auto angoli = scala_sprite::angoli();
    std::sort(angoli.begin(), angoli.end());
    for (std::size_t i = 1; i < angoli.size(); ++i) {
        const auto a = f.scegli(true, angoli[i - 1], scala_sprite::misura(1)), b = f.scegli(true, angoli[i], scala_sprite::misura(1));
        CHECK(a.vista != b.vista);
        CHECK(f.scegli(true, angoli[i] + 0.4f, scala_sprite::misura(1)).vista == b.vista);
    }
    CHECK(f.scegli(true, 181, scala_sprite::misura(1)).vista == f.scegli(true, -179, scala_sprite::misura(1)).vista);
}

TEST_CASE("sprite: un PNG sbagliato si rifiuta") {
    CHECK_THROWS_AS(Immagine::png(DATI + "/palette/tramonto.pal"), std::runtime_error);
    CHECK_THROWS_AS(Immagine::png(DATI + "/sprite/che_non_esiste.png"), std::runtime_error);
    CHECK_THROWS_AS(FoglioCose::carica(DATI + "/sprite/paesaggio").trova("astronave"), std::runtime_error);
}

TEST_CASE("disegno: l'auto sta sulla strada, intera, in tutte le viste") {
    Guida g("dodge_charger_daytona_1969", "", "litoranea", 300, 20);
    for (int i = 0; i < 90; ++i) g.avanza(1.0 / 60, g.pilota_automatico(20));
    Tela t;
    for (const Inquadratura v : {Inquadratura::inseguimento, Inquadratura::fianco}) {
        g.inquadra(v), g.disegna(t);
        int n = 0, x0 = LARGHEZZA_TELA, x1 = 0, y1 = 0;
        for (int y = FASCIA_ALTA; y < FASCIA_BASSA; ++y)
            for (int x = 0; x < LARGHEZZA_TELA; ++x)
                if (t.at(x, y) / 16 == VERNICE_A) ++n, x0 = std::min(x0, x), x1 = std::max(x1, x), y1 = std::max(y1, y);
        CHECK(n > 8000);
        CHECK(x0 > 150);
        CHECK(x1 < LARGHEZZA_TELA - 150);
        CHECK(y1 < FASCIA_BASSA - 6);
    }
}

TEST_CASE("disegno: il rivale si vede da ogni vista") {
    for (const Inquadratura v : {Inquadratura::inseguimento, Inquadratura::abitacolo, Inquadratura::fianco}) {
        const float davanti = v == Inquadratura::fianco ? 3.0f : 12.0f;
        Guida g("ford_v8_tudor_1932", "", "litoranea", 300, 15, "dodge_charger_daytona_1969", davanti);
        g.inquadra(v);
        Tela t;
        g.disegna(t);
        int n = 0;
        for (int y = 0; y < ALTEZZA_TELA; ++y)
            for (int x = 0; x < LARGHEZZA_TELA; ++x) n += t.at(x, y) / 16 == VERNICE_B;
        CAPTURE(davanti);
        CHECK(n > 900);
    }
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
    for (const Inquadratura v : {Inquadratura::inseguimento, Inquadratura::abitacolo, Inquadratura::fianco}) {
        a.inquadra(v), b.inquadra(v);
        a.disegna(ta), b.disegna(tb);
        CHECK(std::memcmp(ta.dati(), tb.dati(), static_cast<std::size_t>(LARGHEZZA_TELA) * ALTEZZA_TELA) == 0);
    }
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
        if (a.contagiri()) CHECK(diversi() > 20);
        else CHECK(diversi() == 0);
        const bool sportiva = id != "plymouth_valiant_v200_1961" && id != "chrysler_imperial_1961";
        CHECK(a.contagiri() == sportiva);                   // sulle altre, nel loro anno, non c'era: si cambia a orecchio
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
    sola.inquadra(Inquadratura::abitacolo), due.inquadra(Inquadratura::abitacolo);
    sola.disegna(a), due.disegna(b);
    const Rettangolo s = Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), Carattere::carica(DATI + "/caratteri/stampino16.fnt")).specchio;
    int vetro = 0, fuori = 0;
    for (int y = 0; y < ALTEZZA_TELA - 16; ++y)   // la riga in fondo dice chi c'è e a che distanza
        for (int x = 0; x < LARGHEZZA_TELA; ++x)
            if (a.at(x, y) != b.at(x, y)) ++(x >= s.x && x < s.x + s.w && y >= s.y && y < s.y + s.h ? vetro : fuori);
    CHECK(vetro > 150);
    CHECK(fuori == 0);
    int mare[2] = {0, 0};   // il mare sta alla destra dell'auto: si vede a destra anche nello specchietto
    for (int y = s.y; y < s.y + s.h; ++y)
        for (int x = s.x; x < s.x + s.w; ++x) mare[x >= s.x + s.w / 2] += a.at(x, y) / 16 == MARE;
    CHECK(mare[1] > 4 * mare[0]);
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

namespace {
bool uguali(const Tela& a, const Tela& b) { return std::memcmp(a.dati(), b.dati(), static_cast<std::size_t>(a.larghezza()) * static_cast<std::size_t>(a.altezza())) == 0; }

void sana(const Scheda& s) {   // una scheda con cui il nucleo può lavorare, e un motore che fa quello che dichiara
    CHECK(s.telaio.massa > 700);
    CHECK(s.telaio.ripartizione > 0.35);
    CHECK(s.telaio.ripartizione < 0.65);
    CHECK(s.telaio.baricentro > 0.35);
    CHECK(s.motore.resa <= 0.98);
    CHECK(s.motore.omega_massimo > s.motore.omega_potenza);
    CHECK(s.motore.omega_potenza > s.motore.omega_coppia * 1.15);
    CHECK(s.gomme.aderenza < 1.25);
    CHECK(s.ant.corsa > 0.04);
    CHECK(s.post.corsa > 0.04);
    CHECK(s.trasmissione.rapporti.size() >= (s.trasmissione.tipo == TipoCambio::automatico ? 2u : 3u));   // la Corvette aveva a listino il Powerglide
    const Motore m(s.motore);
    CHECK(m.potenza_massima() == doctest::Approx(s.motore.potenza * s.motore.resa).epsilon(0.04));
    double alta = 0;
    for (double w = s.motore.omega_minimo; w < s.motore.omega_massimo; w += 2) alta = std::max(alta, m.coppia_piena(w));
    CHECK(alta == doctest::Approx(s.motore.coppia * s.motore.resa).epsilon(0.03));
}
}  // namespace

namespace {
Partita tutte() {   // una rimessa con un'auto per ogni modello che c'è
    Partita p = Partita::nuova();
    for (const auto& id : modelli()) p.al_volante(id);
    p.scelta = 0;
    return p;
}
}  // namespace

TEST_CASE("pezzi: ogni variante cambia davvero la scheda, e nessuna combinazione la rompe") {
    const Partita p = tutte();
    REQUIRE(p.rimessa.size() == modelli().size());
    for (const Esemplare& e : p.rimessa) {
        CAPTURE(e.tipo->id);
        const Catalogo& c = e.tipo->catalogo;
        CHECK(c.pezzi.size() == 13);
        sana(e.scheda(c.di_serie()));
        for (std::size_t i = 0; i < c.pezzi.size(); ++i)
            for (std::size_t k = 1; k < c.pezzi[i].scelte.size(); ++k) {
                CAPTURE(c.pezzi[i].scelte[k].nome);
                Montaggio m = c.di_serie();
                m[i] = static_cast<int>(k);
                CHECK(!c.pezzi[i].scelte[k].cambia.empty());
                CHECK(c.pezzi[i].scelte[k].prezzo > 0);
                sana(e.scheda(m));
            }
        // le parti del motore si moltiplicano fra loro: si provano tutte insieme, poi quattrocento auto a caso
        const auto a = static_cast<std::size_t>(c.trova("aspirazione")), t = static_cast<std::size_t>(c.trova("testate")), g = static_cast<std::size_t>(c.trova("camme")), s = static_cast<std::size_t>(c.trova("scarico"));
        for (int q = 0; q < 81; ++q) {
            Montaggio m = c.di_serie();
            m[a] = q % 3, m[t] = q / 3 % 3, m[g] = q / 9 % 3, m[s] = q / 27;
            CAPTURE(q);
            sana(e.scheda(m));
        }
        std::srand(7);
        for (int q = 0; q < 400; ++q) {
            Montaggio m = c.di_serie();
            for (std::size_t i = 0; i < m.size(); ++i) m[i] = std::rand() % static_cast<int>(c.pezzi[i].scelte.size());
            const Scheda x = e.scheda(m);
            sana(x);
            if (q % 40) continue;
            Veicolo v(x);   // e l'auto parte
            Pilota pilota(Aiuti::turismo());
            ComandiGiocatore k;
            k.gas = 1;
            for (int i = 0; i < 240 * 4; ++i) v.passo(pilota.traduci(k, v, PASSO));
            CHECK(v.stato().u > 4);
            CHECK(v.stato().u < 60);
        }
    }
}

TEST_CASE("pezzi: gli effetti vanno nel verso che la descrizione promette") {
    const Partita p = tutte();
    for (const Esemplare& e : p.rimessa) {
        CAPTURE(e.tipo->id);
        const Catalogo& c = e.tipo->catalogo;
        const Scheda serie = e.scheda(c.di_serie());
        const auto con = [&](const char* pezzo, int k) { Montaggio m = c.di_serie(); m[static_cast<std::size_t>(c.trova(pezzo))] = k; return e.scheda(m); };
        const auto cv = [](const Scheda& s) { return Motore(s.motore).potenza_massima(); };
        for (const char* q : {"aspirazione", "testate", "camme", "scarico"}) {
            CHECK(cv(con(q, 1)) > cv(serie));
            CHECK(cv(con(q, 2)) > cv(con(q, 1)));
        }
        CHECK(con("peso", 2).telaio.massa < con("peso", 1).telaio.massa);
        CHECK(prova_frenata(con("freni", 2)) < prova_frenata(serie));
        CHECK(con("assetto", 1).telaio.baricentro < serie.telaio.baricentro);
        double prima = 0, dopo = 0, x = 0;
        prova_curva(serie, 60, prima, x), prova_curva(con("gomme", 2), 60, dopo, x);
        CHECK(dopo > prima * 1.1);
        Montaggio m = c.di_serie();
        m[static_cast<std::size_t>(c.trova("assetto"))] = 1;
        CHECK(ribasso(c, m)[0] > 0.03);
    }
}

TEST_CASE("partita: soldi, scorte, danni e benzina") {
    Partita p = Partita::nuova();
    CHECK(p.cassa == Partita::CASSA_INIZIALE);
    const int ponte = p.attiva().tipo->catalogo.trova("ponte"), aria = p.attiva().tipo->catalogo.trova("aspirazione");
    const int costo = p.prezzo(ponte, 3);
    CHECK(p.monta(ponte, 3) == Conto::fatto);
    CHECK(p.cassa == Partita::CASSA_INIZIALE - costo);
    CHECK(p.monta(ponte, 3) == Conto::gia_cosi);
    CHECK(p.monta(ponte, 0) == Conto::fatto);      // rimettere quello di serie non costa
    CHECK(p.monta(ponte, 3) == Conto::fatto);      // e nemmeno riprendere dalle scorte
    CHECK(p.cassa == Partita::CASSA_INIZIALE - costo);
    p.cassa = 100;
    CHECK(p.monta(aria, 2) == Conto::pochi_soldi);
    CHECK(p.attiva().montati[static_cast<std::size_t>(aria)] == 0);
    CHECK(p.cassa == 100);
    p.lavora();
    CHECK(p.cassa == 150);
    CHECK(p.giorno == 2);
    CHECK(p.ripara() == Conto::gia_cosi);
    p.attiva().ammaccatura[0] = 0.20, p.attiva().storta[1] = 0.03;
    CHECK(p.prezzo_riparazione() == 90);
    CHECK(p.ripara() == Conto::fatto);
    CHECK(!p.attiva().danneggiata());
    CHECK(p.cassa == 60);
    p.attiva().benzina = 0;
    CHECK(p.rifornisci(20) == Conto::fatto);
    CHECK(p.cassa == 58);
    CHECK(p.rifornisci(1e3) == Conto::fatto);
    CHECK(p.attiva().benzina == doctest::Approx(p.attiva().tipo->scheda.liquidi.serbatoio));
    CHECK(p.rifornisci(5) == Conto::gia_cosi);
    CHECK(p.vernicia("un_colore_qualsiasi_gia_suo") == Conto::fatto);
}

TEST_CASE("partita: si salva e si rilegge uguale; un file rotto non si butta") {
    const auto dir = std::filesystem::temp_directory_path() / ("octane_partita_" + std::to_string(std::rand()));
    const std::string f = (dir / "partita.toml").string();
    Partita p = Partita::carica(f);                // non c'è: partita nuova
    CHECK(p.giorno == 1);
    p.scelta = 1, p.giorno = 9, p.cassa = 1234;
    Esemplare& e = p.attiva();
    e.colore = "blu_washington", e.montati[0] = 1, e.scorte[0][1] = e.scorte[3][2] = true, e.benzina = 12.5, e.km = 345.6, e.ammaccatura[7] = 0.123, e.storta[0] = -0.02;
    p.salva();
    const Partita q = Partita::carica(f);
    CHECK(q.scelta == 1);
    CHECK(q.giorno == 9);
    CHECK(q.cassa == 1234);
    CHECK(q.attiva().colore == "blu_washington");
    CHECK(q.attiva().benzina == doctest::Approx(12.5));
    CHECK(q.attiva().km == doctest::Approx(345.6));
    CHECK(q.attiva().ammaccatura[7] == doctest::Approx(0.123));
    CHECK(q.attiva().storta[0] == doctest::Approx(-0.02));
    for (std::size_t i = 0; i < p.rimessa.size(); ++i) {
        CHECK(q.rimessa[i].montati == p.rimessa[i].montati);
        CHECK(q.rimessa[i].scorte == p.rimessa[i].scorte);
    }
    std::FILE* x = std::fopen(f.c_str(), "w");
    REQUIRE(x);
    std::fputs("versione = 1\nauto = [ rotto", x), std::fclose(x);
    CHECK_THROWS_WITH_AS(Partita::carica(f), doctest::Contains("non si legge"), std::runtime_error);
    CHECK(std::filesystem::file_size(f) > 10);
    // valori impossibili, scritti a mano o da un disco guasto: l'auto resta possibile e il preventivo pagabile
    x = std::fopen(f.c_str(), "w");
    REQUIRE(x);
    std::fputs("versione = 1\ngiorno = -4\ncassa = -9\n[[auto]]\nid = \"ford_v8_tudor_1932\"\nattiva = true\nbenzina_l = nan\nkm = inf\nammaccatura_m = [inf, nan, -1.0, 99.0]\nruote_storte_rad = [nan, -7.0]\n", x), std::fclose(x);
    const Partita g = Partita::carica(f);
    CHECK(g.giorno == 1);
    CHECK(g.cassa == 0);
    CHECK(g.attiva().tipo->id == "ford_v8_tudor_1932");
    CHECK(g.attiva().benzina == 0);
    CHECK(g.attiva().km == 0);
    CHECK(g.attiva().ammaccatura[0] == 0);
    CHECK(g.attiva().ammaccatura[1] == 0);
    CHECK(g.attiva().ammaccatura[2] == 0);
    CHECK(g.attiva().ammaccatura[3] == doctest::Approx(0.80));
    CHECK(g.attiva().storta[0] == 0);
    CHECK(g.attiva().storta[1] == doctest::Approx(-0.0524).epsilon(0.01));
    CHECK(g.prezzo_riparazione() < 1000);
    std::filesystem::remove(f), std::filesystem::remove(dir);
}

TEST_CASE("partita: quello che si monta arriva in strada, e quello che si rompe torna in officina") {
    Partita p = Partita::nuova();
    const Catalogo& c = p.attiva().tipo->catalogo;
    const auto velocita = [&] {   // dopo sei secondi a tavoletta da 30 km/h
        Guida g(p.attiva().allestimento(), "litoranea", 300, 8.4);
        for (int i = 0; i < 360; ++i) { ComandiGiocatore k = g.pilota_automatico(60); k.gas = 1, k.freno = 0; g.avanza(1.0 / 60, k); }
        return g.veicolo().stato().u;
    };
    const double prima = velocita();
    for (const char* q : {"aspirazione", "testate", "camme", "scarico"}) p.attiva().montati[static_cast<std::size_t>(c.trova(q))] = 2;
    const double dopo = velocita();
    MESSAGE("dopo sei secondi: di serie " << prima * 3.6 << " km/h, motore preparato " << dopo * 3.6);
    CHECK(dopo > prima * 1.06);

    p.attiva().benzina = 15, p.attiva().storta = {0.02, 0.0}, p.attiva().ammaccatura[1] = 0.15;
    Guida g(p.attiva().allestimento(), "litoranea", 300, 20);
    CHECK(g.veicolo().stato().liquidi.benzina == doctest::Approx(15));
    CHECK(g.veicolo().stato().urto.ammaccatura[1] == doctest::Approx(0.15));
    CHECK(g.veicolo().stato().urto.storta[0] == doctest::Approx(0.02));
    for (int i = 0; i < 300; ++i) g.avanza(1.0 / 60, g.pilota_automatico(20));
    g.soccorso();   // raddrizza le ruote per tornare a casa; la lamiera resta
    CHECK(g.veicolo().stato().urto.storta[0] == 0);
    CHECK(g.veicolo().stato().urto.ammaccatura[1] >= 0.149);
    p.torna(g);
    CHECK(p.attiva().benzina < 15);
    CHECK(p.attiva().km > 0.05);
    CHECK(p.attiva().danneggiata());
}

TEST_CASE("partita: il libretto passa di mano, si salva e si può riprendere") {
    const auto v = carica_piloti(DATI + "/piloti.toml");
    const Rivale &milo = v[0], &dora = v[1];
    const auto dir = std::filesystem::temp_directory_path() / ("octane_libretti_" + std::to_string(std::rand()));
    const std::string f = (dir / "partita.toml").string();
    Partita p = Partita::carica(f);
    REQUIRE(p.rimessa.size() == 2);
    CHECK(&auto_di(milo, p) == &milo.auto_);
    p.passa_libretto("milo", milo.auto_, true);
    REQUIRE(p.rimessa.size() == 3);
    CHECK(p.rimessa.back().tipo->id == milo.auto_.tipo->id);
    CHECK(p.rimessa.back().modifiche() == 1);               // con i pezzi che c'erano sopra
    CHECK(&auto_di(milo, p) == &milo.riserva);
    p.al_volante("ford_v8_tudor_1932");
    REQUIRE(p.rimessa.size() == 3);
    const auto camme = static_cast<std::size_t>(p.attiva().tipo->catalogo.trova("camme"));
    p.attiva().montati[camme] = 1, p.attiva().scorte[camme][1] = p.attiva().scorte[camme][2] = true, p.attiva().km = 77, p.attiva().ammaccatura[0] = 0.2;
    p.passa_libretto("dora", {}, false);
    REQUIRE(p.rimessa.size() == 2);
    p.salva();
    Partita q = Partita::carica(f);
    REQUIRE(q.rimessa.size() == 2);
    CHECK(auto_di(milo, q).tipo->id == milo.riserva.tipo->id);
    const Esemplare persa = auto_di(dora, q);
    CHECK(persa.tipo->id == "ford_v8_tudor_1932");
    CHECK(persa.montati[camme] == 1);
    CHECK(persa.scorte[camme][2]);                          // le scorte vanno con l'auto
    CHECK(persa.km == doctest::Approx(77));
    CHECK(!persa.danneggiata());                            // l'ha rimessa a posto
    q.passa_libretto("dora", persa, true);
    CHECK(q.rimessa.size() == 3);
    CHECK(&auto_di(dora, q) == &dora.auto_);                // la sua non l'aveva mai persa
    while (q.rimessa.size() > 1) q.passa_libretto("rex", {}, false);
    CHECK(q.libretti["rex"].presi.size() == 2);
    CHECK_THROWS_AS(q.passa_libretto("rex", {}, false), std::logic_error);
    CHECK(q.rimessa.size() == 1);
    // i salvataggi di prima avevano tre auto e nessun libretto: restano tutte
    std::FILE* x = std::fopen(f.c_str(), "w");
    REQUIRE(x);
    std::fputs("versione = 1\ncassa = 12\nbattuti = [\"milo\"]\n[[auto]]\nid = \"ford_mustang_fastback_1965\"\n[[auto]]\nid = \"ford_v8_tudor_1932\"\n[[auto]]\nid = \"dodge_charger_daytona_1969\"\nattiva = true\n", x), std::fclose(x);
    const Partita vecchia = Partita::carica(f);
    CHECK(vecchia.rimessa.size() == 3);
    CHECK(vecchia.attiva().tipo->id == "dodge_charger_daytona_1969");
    CHECK(vecchia.libretti.empty());
    std::filesystem::remove(f), std::filesystem::remove(dir);
}

TEST_CASE("garage: le tre stanze si disegnano per ogni auto, sempre uguali") {
    Partita p = tutte();
    Tela a, b;
    for (std::size_t i = 0; i < p.rimessa.size(); ++i) {
        p.scelta = i;
        Garage g(p);
        for (const auto s : {Garage::Stanza::piazzale, Garage::Stanza::officina, Garage::Stanza::banco}) {
            g.vai(s), g.scegli("ponte", 1), g.assesta();
            g.disegna(a), g.disegna(b);
            CHECK(uguali(a, b));
            int colori[256]{}, quanti = 0;
            for (int k = 0; k < LARGHEZZA_TELA * ALTEZZA_TELA; ++k) quanti += colori[a.dati()[k]]++ == 0;
            CHECK(quanti > 90);
        }
        CHECK(p.cassa == Partita::CASSA_INIZIALE);   // guardare non costa
    }
}

TEST_CASE("garage: dai tasti alla partita") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    Garage g(p);
    Tela prima, dopo;
    g.premi(T::conferma);
    REQUIRE(g.stanza() == Garage::Stanza::officina);
    const int assetto = p.attiva().tipo->catalogo.trova("assetto");
    while (g.pezzo() != assetto) g.premi(T::destra);
    g.assesta(), g.disegna(prima);
    g.premi(T::giu);
    CHECK(g.variante() == 1);
    CHECK(p.attiva().montati[static_cast<std::size_t>(assetto)] == 0);   // per ora si guarda soltanto
    g.assesta(), g.disegna(dopo);
    CHECK(!uguali(prima, dopo));
    const auto tetto = [](const Tela& t) { for (int y = 200; y < 400; ++y) if (t.at(500, y) / 16 == VERNICE_A) return y; return 0; };
    MESSAGE("tetto a " << tetto(prima) << ", ribassata a " << tetto(dopo));
    CHECK(tetto(dopo) >= tetto(prima) + 3);
    g.premi(T::conferma);
    CHECK(p.attiva().montati[static_cast<std::size_t>(assetto)] == 1);
    CHECK(p.cassa == Partita::CASSA_INIZIALE - 160);
    // il ponte sale da solo quando serve lavorare sotto
    g.scegli("scarico", 0);
    for (int i = 0; i < 180; ++i) g.avanza(1.0 / 60);
    CHECK(g.alzata() > 100);
    g.premi(T::indietro);
    CHECK(g.stanza() == Garage::Stanza::piazzale);
    // con il mouse: il quarto pulsante porta in strada, l'ultimo paga la giornata
    g.disegna(prima);
    g.clicca(850, 480);
    CHECK(p.cassa == Partita::CASSA_INIZIALE - 160 + Partita::PAGA);
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.clicca(560, 480);
    CHECK(g.uscita() == Garage::Uscita::da_solo);
    p.attiva().benzina = 0;
    g.clicca(560, 480);
    CHECK(g.uscita() == Garage::Uscita::resta);   // a secco non si parte
    CHECK(g.compagno().id != p.attiva().tipo->id);
}

TEST_CASE("partita: la gara muove soldi, giorni e record") {
    Partita p = Partita::nuova();
    p.cassa = 100;
    Incasso i = p.corsa("milo", 50, 25, true, 15.9, 145);
    CHECK(i.borsa == 50);
    CHECK(i.posta == 25);
    CHECK((i.prima_volta && i.record));
    CHECK(p.cassa == 175);
    CHECK(p.giorno == 2);
    i = p.corsa("milo", 50, 0, true, 16.2, 143);        // la seconda volta vale un quarto, e il tempo è peggiore
    CHECK(i.borsa == 12);
    CHECK_FALSE((i.prima_volta || i.record));
    i = p.corsa("dora", 75, 100, false, 15.8, 146);     // perde ma arriva: il tempo conta lo stesso
    CHECK(i.totale() == Partita::PRESENZA - 100);
    CHECK(i.record);
    p.cassa = 30;
    p.corsa("dora", 75, 100, false, 0, 0);               // la cassa non va mai sotto zero
    CHECK(p.cassa == 0);
    CHECK(p.attiva().record == doctest::Approx(15.8));
    CHECK(p.battuti == std::vector<std::string>{"milo"});
    CHECK(p.vinte == 2);
    CHECK(p.perse == 2);
    const auto dir = std::filesystem::temp_directory_path() / ("octane_gare_" + std::to_string(std::rand()));
    const std::string f = (dir / "partita.toml").string();
    Partita a = Partita::carica(f);
    a.battuti = p.battuti, a.vinte = 2, a.perse = 2, a.attiva().record = 15.8, a.attiva().record_kmh = 146;
    a.salva();
    const Partita b = Partita::carica(f);
    CHECK(b.battuti == p.battuti);
    CHECK(b.vinte == 2);
    CHECK(b.perse == 2);
    CHECK(b.attiva().record == doctest::Approx(15.8));
    CHECK(b.attiva().record_kmh == doctest::Approx(146));
    std::filesystem::remove(f), std::filesystem::remove(dir);
}

namespace {
std::shared_ptr<const FoglioAuto> tenuti(const std::string& id) {   // gli sprite restano in memoria fra una gara e l'altra
    static std::map<std::string, std::shared_ptr<const FoglioAuto>> v;
    return v[id] = fogli_di(id);
}
// Una gara con il gas sempre a fondo. `molla`: a che secondo si lascia la frizione, zero se ci pensa il Turismo
void corri(Gara& g, double molla = 0, int aiuti = 0) {
    g.guida().aiuti(aiuti);
    ComandiGiocatore c;
    c.gas = 1;
    for (int i = 0; i < 60 * 70 && !g.finita(); ++i) {
        if (aiuti) c.sterzo = g.guida().pilota_automatico(60).sterzo;
        g.avanza(1.0 / 60, c, molla > 0 && std::abs(i / 60.0 - molla) < 0.009);
    }
}
}  // namespace

TEST_CASE("gara: il tempo in pista è quello del banco") {
    for (const auto& id : modelli()) {
        CAPTURE(id);
        const Allestimento a = Allestimento::di_serie(id);
        Gara g(a, std::nullopt, {}, 3);
        ComandiGiocatore c;
        c.gas = 1;
        while (g.orologio() < g.verde()) g.avanza(1.0 / 60, c, false);
        CHECK(std::abs(g.guida().veicolo().stato().x) < 0.05);   // sui freni e con il gas a fondo non si muove
        corri(g);
        REQUIRE(g.finita());
        const Biglietto& b = g.mio();
        const Accelerazione banco = prova_scatto(a.scheda);
        MESSAGE(std::string(id) << ": in pista " << b.tempo() << " s a " << b.v_quarto << " km/h, al banco " << banco.t_quarto << " a " << banco.v_quarto * 3.6);
        CHECK(b.valida());
        CHECK(g.vinta());
        CHECK(b.tempo() == doctest::Approx(banco.t_quarto).epsilon(0.02));
        CHECK(b.reazione > 0.3);
        CHECK(b.reazione < 0.9);
        for (std::size_t i = 1; i < b.parziali.size(); ++i) CHECK(b.parziali[i] > b.parziali[i - 1]);
    }
}

TEST_CASE("gara: prima del verde è rossa, e vince chi arriva prima") {
    const Allestimento a = Allestimento::di_serie("ford_mustang_fastback_1965"), b = Allestimento::di_serie("ford_mustang_fastback_1965");
    tenuti(a.id);
    {
        Gara g(a, b, {}, 5);
        corri(g, g.verde() - 0.8);
        CHECK(g.mio().rossa);
        CHECK(g.mio().reazione < 0);
        CHECK_FALSE(g.vinta());
        CHECK(g.mio().tempo() > 0);
    }
    {   // l'altro dorme: stessa auto, stesso tempo, ma arriva dopo
        Mano sonno;
        sonno.stacco = 1.0, sonno.incerto = 0;
        Gara g(a, b, sonno, 5);
        corri(g);
        CHECK(g.vinta());
        CHECK(g.suo().tempo() == doctest::Approx(g.mio().tempo()).epsilon(0.01));
        CHECK(g.suo().al_traguardo > g.mio().al_traguardo + 0.5);
        CHECK(std::abs(g.guida().scarto() - g.guida().luogo().ripresa().corsia_mia) < 0.5f);
        CHECK(g.guida().veicolo().stato().u < 40);          // ha frenato
    }
    {   // stesso seme, stessa gara
        Mano m;
        m.incerto = 0.08;
        Gara g(a, b, m, 9), h(a, b, m, 9), k(a, b, m, 10);
        corri(g), corri(h), corri(k);
        CHECK(g.suo().al_traguardo == h.suo().al_traguardo);
        CHECK(g.mio().tempo() == h.mio().tempo());
        CHECK(g.suo().reazione != k.suo().reazione);
    }
}

TEST_CASE("gara: la leva del cambio è di chi guida, negli altri livelli d'aiuto") {
    Gara g(Allestimento::di_serie("ford_mustang_fastback_1965"), std::nullopt, {}, 5);
    corri(g, g.verde() + 0.15, 1);                          // Sportivo: il cambio è manuale, e nessuno mette la seconda
    CHECK(g.guida().veicolo().stato().marcia == 1);
    CHECK(g.mio().tempo() > 17);
}

TEST_CASE("piloti: ognuno più forte del precedente, e tutti battibili") {
    const auto v = carica_piloti(DATI + "/piloti.toml");
    REQUIRE(v.size() == 7);
    const FoglioCose volti = FoglioCose::carica(DATI + "/sprite/piloti");
    const Carattere largo = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt").doppio();
    Banco banco;
    double prima = 99;
    for (const Rivale& r : v) {
        CAPTURE(r.id);
        for (const char* u : {"serio", "ride", "storto", "chiusi", "parla"}) CHECK_NOTHROW(volti.trova(r.id + "_" + u));
        const Numeri n = banco.attendi(r.auto_.chiave(r.auto_.montati), r.auto_.scheda(r.auto_.montati));
        MESSAGE(r.nome << ": " << n.t400 << " s a " << n.v400 << " km/h");
        CHECK(n.t400 < prima);
        prima = n.t400;
        const Numeri s = banco.attendi(r.riserva.chiave(r.riserva.montati), r.riserva.scheda(r.riserva.montati));
        CHECK(s.t400 > n.t400);                              // chi perde l'auto buona va più piano
        for (const std::string* f : {&r.sfida, &r.ha_la_tua, &r.rivuole}) CHECK(a_capo(largo, *f, 398).size() <= 5);   // le frasi stanno nei loro riquadri
        for (const std::string* f : {&r.vince, &r.perde, &r.prende, &r.cede}) CHECK(a_capo(largo, *f, 274).size() <= 5);
    }
    CHECK(v.back().servono == 3);
    CHECK(prima > 11);                                       // nessuno è fuori portata di una Daytona preparata
    int tetto = 100;
    for (double vantaggio = -2; vantaggio < 3; vantaggio += 0.1) {   // più si è forti, meno punta
        CHECK(posta_massima(15 - vantaggio, 15) <= tetto);
        tetto = posta_massima(15 - vantaggio, 15);
    }
    CHECK(tetto == 0);
}

TEST_CASE("piloti: un file sbagliato dice chi e che cosa") {
    const std::string f = (std::filesystem::temp_directory_path() / ("octane_piloti_" + std::to_string(std::rand()) + ".toml")).string();
    std::FILE* x = std::fopen(f.c_str(), "w");
    REQUIRE(x);
    std::fputs("[[pilota]]\nid = \"tizio\"\nnome = \"T\"\ndetto = \"D\"\nsfida = \"a\"\nvince = \"b\"\nperde = \"c\"\nauto = \"ford_v8_tudor_1932\"\ncolore = \"blu_washington\"\npezzi = { camme = \"DI LEGNO\" }\n", x), std::fclose(x);
    CHECK_THROWS_WITH_AS(carica_piloti(f), doctest::Contains("camme = DI LEGNO"), std::runtime_error);
    std::filesystem::remove(f);
}

TEST_CASE("libretto: si firma, e chi si ritira l'ha perso") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    p.al_volante("ford_v8_tudor_1932");
    const Catalogo& c = p.attiva().tipo->catalogo;
    for (const auto& [pezzo, k] : {std::pair{"testate", 2}, {"aspirazione", 1}, {"scarico", 2}, {"camme", 1}, {"gomme", 1}}) p.attiva().montati[static_cast<std::size_t>(c.trova(pezzo))] = k, p.attiva().scorte[static_cast<std::size_t>(c.trova(pezzo))][static_cast<std::size_t>(k)] = true;
    p.battuti = {"milo"};
    p.cassa = 0;                                             // anche chi è al verde può giocarsi l'auto
    Garage g(p);
    Tela a, b;
    g.vai(Garage::Stanza::pista), g.sfida("dora"), g.assesta();
    for (int i = 0; i < 9; ++i) g.premi(T::su);
    CHECK_FALSE(g.libretto());                               // Dora non ha ancora perso
    g.sfida("milo"), g.assesta(), g.premi(T::su);
    REQUIRE(g.libretto());
    CHECK(g.posta() == 0);
    g.disegna(a), g.premi(T::conferma);
    CHECK(g.firma());
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.disegna(b);
    CHECK(!uguali(a, b));
    g.premi(T::conferma);                                    // la penna parte da «non firmo»
    CHECK_FALSE(g.firma());
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.premi(T::conferma), g.premi(T::destra), g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::gara);
    const auto corsa = [&] { return Gara(p.attiva().allestimento(), auto_di(*g.sfidante(), p).allestimento(), g.sfidante()->mano, 7); };
    {   // tornare indietro prima dell'albero: nessuno ha corso
        Gara gara = corsa();
        gara.avanza(0.5, {}, false), g.risultato(gara);
        CHECK(p.rimessa.size() == 2);
        CHECK(g.libretto());
    }
    {   // a gialle accese non si torna più indietro
        Gara gara = corsa();
        while (gara.fase() == Gara::Fase::in_linea) gara.avanza(1.0 / 60, {}, false);
        g.risultato(gara);
        REQUIRE(p.rimessa.size() == 1);
        CHECK(p.attiva().tipo->id == "ford_mustang_fastback_1965");
        CHECK(auto_di(*g.sfidante(), p).tipo->id == "ford_v8_tudor_1932");
        CHECK(auto_di(*g.sfidante(), p).modifiche() == 5);
        g.disegna(a), g.disegna(b);
        CHECK(uguali(a, b));
        g.premi(T::conferma), g.assesta(), g.punta(Garage::LIBRETTO);
        CHECK_FALSE(g.libretto());                           // con una sola auto non si può
    }
    // la rivincita: accetta anche contro un'auto molto più forte della sua
    p.al_volante("plymouth_valiant_v200_1961"), p.al_volante("ford_mustang_fastback_1965");
    g.vai(Garage::Stanza::piazzale), g.premi(T::giu), g.premi(T::su), g.vai(Garage::Stanza::pista), g.assesta(), g.punta(Garage::LIBRETTO);
    REQUIRE(g.libretto());
    {
        Gara gara = corsa();
        corri(gara);
        REQUIRE(gara.vinta());
        g.risultato(gara);
        CHECK(p.rimessa.size() == 3);
        CHECK(p.rimessa.back().tipo->id == "ford_v8_tudor_1932");
        CHECK(p.rimessa.back().modifiche() == 5);
        CHECK(auto_di(*g.sfidante(), p).tipo->id == "plymouth_valiant_v200_1961");   // torna alla sua
        CHECK_FALSE(g.libretto());
    }
}

TEST_CASE("garage: in pista si sceglie, si punta, si corre e si legge lo scontrino") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();                            // la Mustang di serie
    Garage g(p);
    Tela a, b;
    g.disegna(a), g.clicca(420, 480);
    REQUIRE(g.stanza() == Garage::Stanza::pista);
    REQUIRE(g.sfidante());
    CHECK(g.sfidante()->id == "milo");
    g.assesta();
    g.premi(T::su);
    CHECK(g.posta() == 0);                                   // Milo non scommette contro una Mustang
    g.sfida("vega"), g.assesta(), g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::resta);              // prima ne vanno battuti tre
    g.sfida("luna"), g.assesta();
    for (int i = 0; i < 9; ++i) g.premi(T::su);
    CHECK(g.posta() == 100);
    g.disegna(a), g.disegna(b);
    CHECK(uguali(a, b));
    g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::gara);
    const Rivale& r = *g.sfidante();
    Gara gara(p.attiva().allestimento(), r.auto_.allestimento(), r.mano, 7);
    corri(gara);
    const double benzina = p.attiva().benzina;
    g.risultato(gara);
    CHECK(p.cassa == Partita::CASSA_INIZIALE + (gara.vinta() ? 200 : Partita::PRESENZA - 100));
    CHECK(p.giorno == 2);
    CHECK(p.battuto("luna") == gara.vinta());
    CHECK(p.attiva().record == doctest::Approx(gara.mio().tempo()));
    CHECK(p.attiva().benzina < benzina);
    g.disegna(b);
    CHECK(!uguali(a, b));
    g.premi(T::conferma);                                    // strappa il foglietto: per ripartire serve un altro invio
    CHECK(g.uscita() == Garage::Uscita::resta);
    // ritirarsi prima che l'albero parta non costa niente
    const int cassa = p.cassa;
    Gara mancata(p.attiva().allestimento(), r.auto_.allestimento(), r.mano, 7);
    mancata.avanza(0.5, {}, false);
    g.risultato(mancata);
    CHECK(p.cassa == cassa);
    CHECK(p.giorno == 2);
}

namespace {
// Quanta energia c'è a una certa frequenza (Goertzel) in un secondo di suono mono
double energia(const std::vector<float>& v, double hz) {
    const double c = 2 * std::cos(2 * PI * hz / Sintesi::CAMPIONI);
    double a = 0, b = 0;
    for (std::size_t i = 0; i < v.size(); i += 2) { const double s = static_cast<double>(v[i] + v[i + 1]) + c * a - b; b = a, a = s; }
    return std::sqrt(std::max(0.0, a * a + b * b - c * a * b));
}
std::vector<float> un_secondo(const QuadroSonoro& q) {
    Sintesi s;
    std::vector<float> v(2 * Sintesi::CAMPIONI);
    s.ricevi(q);
    s.suona(v.data(), Sintesi::CAMPIONI / 4), s.suona(v.data(), Sintesi::CAMPIONI);   // il primo quarto di secondo prende velocità
    return v;
}
QuadroSonoro motore(double giri, double carico, const Voce& voce) {
    QuadroSonoro q;
    q.auto_[1].volume = 0;
    q.auto_[0].voce = voce, q.auto_[0].omega = giri * PI / 30, q.auto_[0].carico = carico, q.auto_[0].acceso = true;
    return q;
}
}  // namespace

TEST_CASE("suono: il V8 scoppia quattro volte a giro, e borbotta perché le bancate non si alternano") {
    Voce vero;
    vero.scarico = 1;
    Voce pari = vero;
    pari.scoppi = "DSDSDSDS";
    for (const double giri : {900.0, 3000.0, 5400.0}) {
        CAPTURE(giri);
        const auto v = un_secondo(motore(giri, 1, vero));
        const double scoppi = giri / 60 * 4;
        for (const double fuori : {0.83, 0.91, 1.09, 1.18}) CHECK(energia(v, scoppi) > 6 * energia(v, scoppi * fuori));
    }
    // il mezzo ordine: c'è nel motore vero, manca in uno che alterna destra e sinistra
    const double giro = 3000.0 / 60;
    const auto v = un_secondo(motore(3000, 1, vero)), u = un_secondo(motore(3000, 1, pari));
    const double a = energia(v, 2.5 * giro) + energia(v, 1.5 * giro), b = energia(u, 2.5 * giro) + energia(u, 1.5 * giro);
    MESSAGE("mezzi ordini: vero " << a << ", alternato " << b);
    CHECK(a > 3 * b);
}

TEST_CASE("suono: lo scarico libero si sente più di quello di serie") {
    // l'orecchio conta poco i bassi: si misura quello che resta sopra i 500 Hz, più o meno
    const auto forte = [](double giri, int scarico) {
        Voce voce;
        voce.scarico = scarico;
        const auto v = un_secondo(motore(giri, 1, voce));
        double basso = 0, somma = 0;
        for (std::size_t i = 0; i < v.size(); i += 2) { const double x = static_cast<double>(v[i]); basso += (x - basso) * 0.063, somma += (x - basso) * (x - basso); }
        return std::sqrt(somma / Sintesi::CAMPIONI);
    };
    for (const double giri : {900.0, 2500.0, 4000.0, 5500.0}) {
        const double serie = forte(giri, 0), doppio = forte(giri, 1), aperto = forte(giri, 2);
        MESSAGE(giri << " giri: di serie " << serie << ", doppio " << doppio << ", aperto " << aperto);
        CHECK(doppio > serie);
        CHECK(aperto > 1.5 * serie);
    }
}

TEST_CASE("suono: forte ma mai squadrato, e zitto quando deve") {
    QuadroSonoro q = motore(5800, 1, {"SDDSDSSD", 2, 2, true, 7.2});
    q.auto_[1] = q.auto_[0], q.auto_[1].omega = 560, q.auto_[0].gomme = q.auto_[1].gomme = 1, q.vento = 70, q.folla = 1;
    Sintesi s;
    s.ricevi({});
    std::vector<float> v(2 * Sintesi::CAMPIONI);
    s.suona(v.data(), 4800);
    q.urti = 1, q.colpo = 20;
    s.ricevi(q);
    const std::clock_t t0 = std::clock();
    s.suona(v.data(), Sintesi::CAMPIONI);
    const double cpu = static_cast<double>(std::clock() - t0) / CLOCKS_PER_SEC;
    double picco = 0, somma = 0;
    for (const float x : v) { REQUIRE(std::isfinite(x)); picco = std::max(picco, std::abs(static_cast<double>(x))), somma += static_cast<double>(x) * static_cast<double>(x); }
    MESSAGE("picco " << picco << ", medio " << std::sqrt(somma / static_cast<double>(v.size())) << ", un secondo in " << cpu * 1000 << " ms");
    CHECK(picco < 1.0);
    CHECK(picco > 0.4);
    CHECK(std::sqrt(somma / static_cast<double>(v.size())) < 0.55);   // resta della dinamica
    CHECK(cpu < 0.4);                                        // due auto, folla, vento e un urto: meno di mezzo processore anche su una macchina carica
    QuadroSonoro zitto;
    zitto.auto_[0].volume = zitto.auto_[1].volume = 0;
    const auto z = un_secondo(zitto);
    for (std::size_t i = 0; i < z.size(); ++i) REQUIRE(std::abs(z[i]) < 1e-3f);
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
