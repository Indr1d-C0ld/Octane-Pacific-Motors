// Prove del disegno: le carrozzerie rispettano le schede, il disegno non tocca la fisica, la strada torna su sé stessa.

#include <atomic>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <future>
#include <iterator>
#include <map>
#include <random>
#include <set>
#include <sstream>
#include <stop_token>
#include <thread>

#include "comandi_schermo.hpp"
#include "doctest/doctest.h"
#include "file_sicuro.hpp"
#include "gara.hpp"
#include "gara_passo.hpp"
#include "garage.hpp"
#include "grafica/costa.hpp"
#include "grafica/dati.hpp"
#include "grafica/strizza.hpp"
#include "guida.hpp"
#include "notifiche.hpp"
#include "nucleo/collaudo.hpp"
#include "nucleo/motore.hpp"
#include "piloti.hpp"
#include "scritte.hpp"
#include "suono.hpp"
#include "telemetria.hpp"
#include "tomlplusplus/toml.hpp"
#include "usato.hpp"

using namespace octane;

namespace {
// Le prove si lanciano in parallelo e a volte si interrompono: ognuna ha i suoi file, mai quelli di un'altra esecuzione
std::string solo_mio() { static std::random_device caso; return std::to_string(caso()) + "_" + std::to_string(caso()); }

const std::string DATI = OCTANE_DATI;
float F_(double v) { return static_cast<float>(v); }

const char* sola() { return std::getenv("OCTANE_SOLO"); }   // per chi disegna un'auto nuova: le prove che le passano tutte guardano solo questa
std::vector<std::string> modelli() {
    std::vector<std::string> v;
    for (const auto& f : std::filesystem::directory_iterator(DATI + "/modelli"))
        if (const std::string id = f.path().stem().string(); f.path().extension() == ".toml" && (!sola() || id == sola())) v.push_back(id);
    std::sort(v.begin(), v.end());
    return v;
}
}  // namespace

TEST_CASE("modelli: forma e scheda tecnica dicono le stesse misure") {
    const auto elenco = modelli();
    REQUIRE(elenco.size() >= (sola() ? 1u : 3u));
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
        CHECK(m.ruota.posteriore().raggio == doctest::Approx(s.gomme.raggio).epsilon(0.05));     // la scheda dice quello delle ruote dietro: una hot rod davanti le ha più piccole
    }
}

TEST_CASE("modelli: un file sbagliato dice dove") {
    const std::string f = (std::filesystem::temp_directory_path() / ("octane_prova_" + solo_mio() + ".toml")).string();
    std::FILE* p = std::fopen(f.c_str(), "w");
    REQUIRE(p);
    std::fputs("nome = \"x\"\npasso = 2.5\ncolore = \"a\"\n[colori]\na = [1, 2, 3]\n[[linea]]\nnome = \"fondo\"\npunti = [[1.0, 0.5, 0.2], [0.5, 0.5, 0.2]]\n", p);
    std::fclose(p);
    CHECK_THROWS_WITH_AS(ModelloAuto::carica(f), doctest::Contains("linea fondo"), std::runtime_error);
    std::filesystem::remove(f);
}

TEST_CASE("modelli: i cerchi cromati restano cromati anche sull'auto dalle ruote verniciate") {
    Palette p = Palette::carica(DATI + "/palette/tramonto.pal");
    const auto rampa = [&](const ModelloAuto& m, int cerchi) { return tinte_auto(p, m, m.colori.front().first, VERNICE_A, {}, cerchi)[static_cast<std::size_t>(zona::CERCHI) * 16 + 9] / 16; };
    const ModelloAuto toronado = ModelloAuto::carica(DATI + "/modelli/oldsmobile_toronado_1966.toml"), mustang = ModelloAuto::carica(DATI + "/modelli/ford_mustang_fastback_1965.toml");
    REQUIRE(toronado.ruota.verniciata);
    REQUIRE(!toronado.altre_ruote.at(1).verniciata);
    CHECK(rampa(toronado, 0) == VERNICE_A);
    CHECK(rampa(toronado, 2) == CROMO);
    for (int k = 0; k <= static_cast<int>(mustang.altre_ruote.size()); ++k) CHECK(rampa(mustang, k) == CROMO);   // di fabbrica erano cromati: chi li vuole tinti lo dice nello stile
}

TEST_CASE("modelli: dentro il cassone di un pick-up si vedono le assi") {
    // la Bronco con il tetto tagliato: dall'alto, in mezzo al cassone, c'è il legno, e fuori resta la lamiera
    std::ifstream da(DATI + "/modelli/ford_bronco_1966.toml");
    const std::string testo{std::istreambuf_iterator<char>(da), {}};
    REQUIRE(!testo.empty());
    const std::string f = (std::filesystem::temp_directory_path() / ("octane_cassone_" + solo_mio() + ".toml")).string();
    const auto con = [&](const std::string& cassone) { std::ofstream(f) << cassone << testo; return ModelloAuto::carica(f); };
    const auto dall_alto = [](const ModelloAuto& m, float x) {
        Camera c;
        c.pos = {-x, 0.05f, 6.0f}, c.r = {{0, -1, 0}, {1, 0, 0}, {0, 0, -1}}, c.focale = 200, c.cx = 50, c.cy = 50, c.w = 100, c.h = 100;
        Luce luce;
        luce.sole = unita(V3{0.3f, -0.4f, 0.8f});
        Quadro q(100, 100);
        ModelloAuto::Vista v;
        m.prepara(v, m.fermo({}), c, luce);
        a_fasce(100, [&](Fascia fa) { q.pulisci(fa), m.disegna_scocca(q, fa, v, c, luce, 1); });
        return q.campione(50, 50).rampa;
    };
    const ModelloAuto chiusa = con(""), aperta = con("cassone = [1.5, 2.7, 0.55, 0.75]\n");
    CHECK(!chiusa.cassone);
    REQUIRE(aperta.cassone);
    CHECK(dall_alto(chiusa, 2.1f) != TERRA);
    CHECK(dall_alto(aperta, 2.1f) == TERRA);
    CHECK(dall_alto(aperta, 0.0f) == dall_alto(chiusa, 0.0f));
    CHECK_THROWS_WITH_AS(con("cassone = [1.5, 2.7]\n"), doctest::Contains("cassone"), std::runtime_error);
    CHECK_THROWS_WITH_AS(con("cassone = [2.7, 1.5, 0.55, 0.75]\n"), doctest::Contains("cassone"), std::runtime_error);
    std::filesystem::remove(f);
}

TEST_CASE("modelli: gomme più grandi dietro, blocchi, divani e livrea di fabbrica") {
    std::ifstream da(DATI + "/modelli/ford_mustang_fastback_1965.toml");
    const std::string testo{std::istreambuf_iterator<char>(da), {}};
    const std::size_t r = testo.find("\n[ruota]");
    REQUIRE(r != std::string::npos);
    const std::size_t dopo = testo.find('\n', r + 1) + 1;
    const std::string f = (std::filesystem::temp_directory_path() / ("octane_novita_" + solo_mio() + ".toml")).string();
    const auto con = [&](const std::string& testata, const std::string& ruota, const std::string& coda) {
        std::ofstream(f) << testata << testo.substr(0, dopo) << ruota << testo.substr(dopo) << coda;
        return ModelloAuto::carica(f);
    };
    const ModelloAuto base = con("", "", ""), larga = con("", "raggio_dietro = 0.40\nlarghezza_dietro = 0.30\n", "");
    // ogni mozzo sta alto quanto la sua gomma, davanti come prima, e l'auto s'allarga
    CHECK(base.ruota.posteriore().raggio == base.ruota.raggio);
    const auto ferma = base.fermo({}), alta = larga.fermo({});
    CHECK(alta.ruote[0].t.z == doctest::Approx(ferma.ruote[0].t.z));
    CHECK(alta.ruote[2].t.z == doctest::Approx(0.40));
    CHECK(alta.ruote[3].t.z == doctest::Approx(0.40));
    CHECK(larga.facce() == base.facce());
    // il blocco è lamiera in più; con lo specchio sono due; sbagliato, si dice dove
    const std::string blocco = "\n[[blocco]]\ncentro = [0.4, 0.3, 1.0]\nmezzi = [0.2, 0.1, 0.05]\nmateria = \"rosso\"\n";
    const std::size_t uno = con("", "", blocco).facce() - base.facce(), due = con("", "", blocco + "specchio = true\n").facce() - base.facce();
    CHECK(uno > 0);
    CHECK(due == 2 * uno);
    CHECK_THROWS_WITH_AS(con("", "", "\n[[blocco]]\ncentro = [0.4, 0.3]\nmezzi = [0.2, 0.1, 0.05]\n"), doctest::Contains("blocco"), std::runtime_error);
    CHECK_THROWS_WITH_AS(con("", "", "\n[[blocco]]\ncentro = [0.4, 0.3, 1.0]\nmezzi = [0.2, 0.0, 0.05]\n"), doctest::Contains("blocco"), std::runtime_error);
    // i divani: nessuno, o quanti ne dice il file
    const std::size_t senza = con("panche = []\n", "", "").facce();
    CHECK(senza < base.facce());
    CHECK(con("panche = [1.9, 2.4]\n", "", "").facce() > base.facce());
    CHECK_THROWS_WITH_AS(con("panche = [1, 2, 3, 4]\n", "", ""), doctest::Contains("panche"), std::runtime_error);
    // la livrea di fabbrica si vede senza che nessuno la compri, e una veste può toglierla
    Palette p = Palette::carica(DATI + "/palette/tramonto.pal");
    const ModelloAuto rossa = con("livrea = [190, 30, 30]\n", "", ""), ruote = con("cerchi = [30, 60, 160]\n", "verniciata = true\n", "");
    CHECK(tinte_auto(p, ruote, ruote.colori.front().first, VERNICE_A, {}, 0, {-1, false})[static_cast<std::size_t>(zona::CERCHI) * 16 + 9] / 16 != VERNICE_A);
    CHECK(tinte_auto(p, ruote, ruote.colori.front().first, VERNICE_A, {}, 1)[static_cast<std::size_t>(zona::CERCHI) * 16 + 9] / 16 == VERNICE_A);   // montate altre ruote, il colore di fabbrica resta su quelle di serie
    const auto tinta = [&](const ModelloAuto& m, const std::vector<Veste>& v, Rampa z) { const Tinte t = tinte_auto(p, m, m.colori.front().first, VERNICE_A, v, 0); return p.rgb(t[static_cast<std::size_t>(z) * 16 + 9]); };
    CHECK(tinta(base, {}, zona::LIVREA) == tinta(base, {}, VERNICE_A));
    CHECK(tinta(rossa, {}, zona::LIVREA) != tinta(rossa, {}, VERNICE_A));
    CHECK(tinta(rossa, {}, zona::FIANCHI) == tinta(rossa, {}, VERNICE_A));
    const std::vector<Veste> via{{"livrea", {-1, -1, -1}}};
    CHECK(tinta(rossa, via, zona::LIVREA) == tinta(rossa, via, VERNICE_A));
    std::filesystem::remove(f);
}

TEST_CASE("modelli: un rosso o un blu pieno restano tali anche fuori dalla carrozzeria") {
    Palette p = Palette::carica(DATI + "/palette/tramonto.pal");
    ModelloAuto m = ModelloAuto::carica(DATI + "/modelli/ford_mustang_fastback_1965.toml");
    const auto rampe = [](const Tinte& t, Rampa z) { return t[static_cast<std::size_t>(z) * 16 + 7] / 16; };
    const Veste rosse{"livrea", {198, 26, 34}}, blu{"fianchi", {30, 78, 168}}, crema{"tetto", {238, 230, 206}};
    m.colori = {{"bianca", {238, 236, 226}}, {"ciclamino", {196, 40, 130}}};
    // una tinta sola: la rampa libera è sua, la carrozzeria tiene il banco, e la crema si accontenta dei colori fissi
    Tinte t = tinte_auto(p, m, "bianca", VERNICE_A, {rosse, crema}, 0, {VERNICE_C, true});
    CHECK(rampe(t, zona::LIVREA) == VERNICE_C);
    CHECK(rampe(t, VERNICE_A) == VERNICE_A);
    CHECK(rampe(t, zona::TETTO) < VERNICE_A);
    CHECK(p.rgb(VERNICE_C * 16 + 7)[0] > 2 * p.rgb(VERNICE_C * 16 + 7)[1]);
    // due tinte: la carrozzeria bianca cede il banco, quella ciclamino no, e nemmeno la bianca se glielo si vieta
    t = tinte_auto(p, m, "bianca", VERNICE_A, {rosse, blu}, 0, {VERNICE_C, true});
    CHECK(rampe(t, VERNICE_A) < VERNICE_A);
    CHECK(rampe(t, zona::LIVREA) + rampe(t, zona::FIANCHI) == VERNICE_A + VERNICE_C);
    t = tinte_auto(p, m, "ciclamino", VERNICE_A, {rosse, blu}, 0, {VERNICE_C, true});
    CHECK(rampe(t, VERNICE_A) == VERNICE_A);
    t = tinte_auto(p, m, "bianca", VERNICE_A, {rosse, blu}, 0, {VERNICE_C, false});
    CHECK(rampe(t, VERNICE_A) == VERNICE_A);
    // cerchi verniciati senza un colore loro: seguono la carrozzeria, finché in officina non se ne sceglie uno
    m.ruota.verniciata = true, m.cerchi.reset();
    CHECK(rampe(tinte_auto(p, m, "ciclamino", VERNICE_A, {}, 0, {VERNICE_C, true}), zona::CERCHI) == VERNICE_A);
    CHECK(rampe(tinte_auto(p, m, "ciclamino", VERNICE_A, {{"cerchi", {198, 26, 34}}}, 0, {VERNICE_C, true}), zona::CERCHI) == VERNICE_C);
    CHECK(rampe(tinte_auto(p, m, "ciclamino", VERNICE_A, {{"cerchi", {238, 230, 206}}}, 0, {VERNICE_C, true}), zona::CERCHI) < VERNICE_A);
    // il rivale non tocca la rampa di chi guida
    t = tinte_auto(p, m, "bianca", VERNICE_B, {rosse, blu}, 0);
    for (std::size_t i = 0; i < 256; ++i) if (i / 16 != VERNICE_A && i / 16 != LUCI) CHECK(t[i] / 16 != VERNICE_C);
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
        const auto misure = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml").ingombro();
        const float lungo = misure.lungo;
        for (const bool alta : {false, true})
            for (int g = alta ? scala_sprite::PRIMO_ALTO : 0; g < (alta ? scala_sprite::GRADINI_ALTI : scala_sprite::GRADINI); ++g)
                for (const float a : scala_sprite::angoli()) {
                    CAPTURE(alta);
                    CAPTURE(g);
                    CAPTURE(a);
                    const auto s = f.scegli(alta, a, scala_sprite::misura(g));
                    CHECK(s.misura == doctest::Approx(scala_sprite::misura(g)).epsilon(0.001));
                    for (const Vignetta& v : {s.vista->scocca, s.vista->ruote().front(), s.vista->ruote(0, true).back()}) {
                        CHECK((v.w > 0 && v.h > 0));
                        CHECK((v.x + v.w <= s.foglio->w && v.y + v.h <= s.foglio->h));
                    }
                    CHECK(static_cast<float>(s.vista->scocca.w) > 1.3f * s.misura);              // mai più stretta dell'auto vista da dietro
                    if (std::abs(a) == 90) {   // di fianco è lunga quanto dice la scheda, più la prospettiva: il lato vicino sta mezza larghezza più avanti del centro
                        const float vicino = 1 / (1 - 0.5f * misure.largo * s.misura / scala_sprite::FOCALE), vista = static_cast<float>(s.vista->scocca.w) / s.misura, pixel = 1 / s.misura;
                        CHECK(vista < lungo * vicino * 1.01f + 2 * pixel);
                        int da = -s.vista->scocca.ax, fin = s.vista->scocca.w - s.vista->scocca.ax;   // chi non ha parafanghi ha le punte del telaio dietro le gomme: conta l'auto intera
                        for (const Vignetta& v : s.vista->ruote()) da = std::min<int>(da, -v.ax), fin = std::max<int>(fin, v.w - v.ax);
                        CHECK(static_cast<float>(fin - da) / s.misura > lungo * 0.98f - 2 * pixel);
                    }
                }
    }
}

TEST_CASE("sprite: una scoperta ha chi guida e la capote, le altre no") {
    int scoperte = 0;
    for (const auto& id : modelli()) {
        CAPTURE(id);
        const bool scoperta = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml").scoperta;
        const FoglioAuto f = FoglioAuto::apri(DATI + "/sprite/auto/" + id);
        scoperte += scoperta;
        for (const float a : scala_sprite::angoli()) {
            CAPTURE(a);
            const auto s = f.scegli(false, a, scala_sprite::misura(2));
            CHECK(s.vista->capote.empty() != scoperta);
            const auto vuota = s.vista->cassa(false, false), guidata = s.vista->cassa(true, false), chiusa = s.vista->cassa(true, true);
            CHECK(vuota.size() == 1);
            if (!scoperta) {   // un'auto chiusa resta quella che era, qualunque cosa si chieda
                CHECK((guidata.size() == 1 && chiusa.size() == 1));
                continue;
            }
            if (std::abs(a) <= 120) CHECK(!s.vista->guida.empty());   // da davanti il parabrezza, scuro come su tutte, lo può nascondere
            CHECK((guidata.size() == 1 + s.vista->guida.size() && chiusa.size() == 1 + s.vista->capote.size()));
            for (const auto* strati : {&s.vista->guida, &s.vista->capote})
                for (const Vignetta& v : *strati) {
                    CHECK((v.w > 0 && v.h > 0 && v.x >= 0 && v.y >= 0));
                    CHECK((v.x + v.w <= s.foglio->w && v.y + v.h <= s.foglio->h));
                }
        }
    }
    CHECK(scoperte > 0);
}

TEST_CASE("sprite: chi si può far tagliare il tetto ha due carrozzerie intere, e la seconda è più bassa") {
    for (const auto& id : modelli()) {
        CAPTURE(id);
        const bool tagliata = ModelloAuto::carica(DATI + "/modelli/" + id + ".toml").tagliata;
        const FoglioAuto f = FoglioAuto::apri(DATI + "/sprite/auto/" + id);
        for (const float a : scala_sprite::angoli()) {
            CAPTURE(a);
            const auto s = f.scegli(false, a, scala_sprite::misura(2));
            REQUIRE(s.vista->tagliata.has_value() == tagliata);
            if (!tagliata) continue;
            const auto intera = s.vista->cassa(true, false), bassa = s.vista->cassa(true, true);
            REQUIRE((intera.size() == 1 && bassa.size() == 1));
            CHECK(bassa[0].ay < intera[0].ay);              // la cima sta più vicina a terra
            CHECK(bassa[0].w > intera[0].w * 9 / 10);       // ma non manca niente: è una scocca intera, non i soli pixel che cambiano
        }
    }
}

TEST_CASE("sprite: chi guarda da fermo legge solo le pagine che gli servono") {
    const std::string cartella = DATI + "/sprite/auto/ford_mustang_fastback_1965";
    const FoglioAuto intero = FoglioAuto::carica(cartella), uno = FoglioAuto::apri(cartella);
    CHECK(uno.viste() == 0);
    const float misura = scala_sprite::misura(2);
    const auto a = uno.scegli(false, 90, misura), b = intero.scegli(false, 90, misura);
    CHECK(uno.viste() == static_cast<std::size_t>(scala_sprite::ANGOLI));
    CHECK(a.foglio->px == b.foglio->px);
    CHECK((a.vista->scocca.x == b.vista->scocca.x && a.vista->scocca.w == b.vista->scocca.w && a.misura == b.misura));
    CHECK(uno.scegli(false, 45, misura).foglio == a.foglio);   // la stessa pagina non si rilegge
    CHECK(uno.viste() == static_cast<std::size_t>(scala_sprite::ANGOLI));
    CHECK_THROWS_AS(FoglioAuto::apri(DATI + "/sprite/auto/trabant"), std::runtime_error);
}

TEST_CASE("sprite: un foglio stretto torna uguale, pixel per pixel") {
    FoglioDisteso f;   // un foglio finto con quello che mette in difficoltà: viste gemelle, strati simili, doppi, un pixel solo, rumore, tutti i 256 indici
    std::mt19937 caso(1932);
    f.im.w = 300, f.im.h = 420, f.im.px.assign(300 * 420, 0);
    const auto metti = [&](float angolo, const char* strato, int x, int y, int w, int h, auto colore) {
        for (int j = 0; j < h; ++j)
            for (int i = 0; i < w; ++i) f.im.px[static_cast<std::size_t>((y + j) * 300 + x + i)] = static_cast<std::uint8_t>(colore(i, j));
        f.disegni.push_back({angolo, strato, {x, y, w, h, w / 2, h - 3}});
    };
    const auto lamiera = [](int i, int j) { return (i - 60) * (i - 60) + (j - 40) * (j - 40) < 1500 ? 192 + (i / 9 + ((i + j) & 1)) % 16 : 0; };
    metti(0, "scocca", 0, 0, 120, 80, lamiera);
    metti(20, "scocca", 120, 0, 120, 80, lamiera);
    metti(-20, "scocca", 0, 80, 120, 80, [&](int i, int j) { return i > 70 && j > 30 && i < 80 ? 7 : lamiera(119 - i, j); });
    metti(20, "ruote", 120, 80, 50, 50, [](int i, int j) { return 112 + (i * j) % 16; });
    metti(20, "ruote_mosse", 170, 80, 50, 50, [](int i, int j) { return 112 + (i * j) % 16 * (j > 20); });
    metti(20, "ruote1", 220, 80, 50, 50, [&](int, int) { return static_cast<int>(caso() & 255); });
    metti(180, "ombra", 299, 419, 1, 1, [](int, int) { return 1; });
    metti(-180, "gomme", 0, 200, 256, 200, [](int i, int j) { return j == 100 ? i : 0; });
    f.disegni.push_back({-20, "ruote", f.disegni[3].v});
    std::vector<std::uint8_t> z = strizza(f);
    CHECK(z.size() < 6000);   // il rumore da solo ne vuole 2500
    const auto torna = [&](const std::vector<std::uint8_t>& dati) {
        FoglioStretto s(dati);
        for (int k = s.blocchi() - 1; k >= 0; --k) s.distendi(k);
        const FoglioDisteso& g = s.foglio();
        REQUIRE(g.disegni.size() == f.disegni.size());
        for (std::size_t i = 0; i < f.disegni.size(); ++i) {
            const Disegno &p = f.disegni[i], &q = g.disegni[i];
            CHECK((p.angolo == q.angolo && p.strato == q.strato && p.v.w == q.v.w && p.v.h == q.v.h && p.v.ax == q.v.ax && p.v.ay == q.v.ay));
            for (int y = 0; y < p.v.h; ++y) CHECK(std::equal(f.im.riga(p.v.y + y) + p.v.x, f.im.riga(p.v.y + y) + p.v.x + p.v.w, g.im.riga(q.v.y + y) + q.v.x));
        }
    };
    torna(z);
    CHECK(z == strizza(f));   // e lo stesso foglio dà sempre lo stesso file
    // un file rovinato si riconosce, in qualunque punto: mai un disegno sbagliato, mai un accesso fuori posto
    int presi = 0, provati = 0;
    for (std::size_t i = 0; i < z.size(); i += 7, ++provati) {
        auto rotto = z;
        rotto[i] ^= static_cast<std::uint8_t>(1 + (caso() & 127));
        try {
            FoglioStretto s(rotto);
            for (int k = 0; k < s.blocchi(); ++k) s.distendi(k);
        } catch (const std::runtime_error&) { ++presi; }
    }
    CHECK(presi >= provati - 2);   // gli ultimi byte della codifica possono non contare niente
    for (const std::size_t n : {std::size_t{0}, std::size_t{3}, std::size_t{11}, z.size() / 2, z.size() - 1}) CHECK_THROWS_AS(FoglioStretto(std::vector(z.begin(), z.begin() + static_cast<std::ptrdiff_t>(n))), std::runtime_error);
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
        CHECK(coperti > (a.ha_porta() ? 0.40 : 0.35));   // senza porta di fianco c'è la strada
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
        static const std::set<std::string> A_ORECCHIO{"hudson_hornet_1951", "mercury_eight_1949", "nash_metropolitan_1956", "lincoln_continental_1961",
                                                       "ford_model_a_roadster_1929", "lincoln_zephyr_1940", "volkswagen_bus_1963", "meyers_manx_1966", "plymouth_valiant_v200_1961", "chrysler_imperial_1961", "chevrolet_bel_air_1955", "chevrolet_impala_1958", "plymouth_belvedere_1958",
                                                       "chevrolet_styleline_1949", "oldsmobile_88_1949", "ford_falcon_1963", "mercury_monterey_1954", "ford_fairlane_500_1957",
                                                       "dodge_polara_1962", "ford_deluxe_1940", "plymouth_savoy_1962", "ford_thunderbird_1961", "dodge_custom_royal_lancer_1955",
                                                       "pontiac_silver_streak_1950", "ford_fairlane_victoria_1955", "mercury_monterey_1960",
                                                       "chevrolet_master_deluxe_1938", "ford_victoria_1951", "mercury_custom_1956", "plymouth_fury_1962", "ford_galaxie_1966",
                                                       "chevrolet_coupe_1940", "chevrolet_cabriolet_1940", "oldsmobile_88_1952", "plymouth_valiant_v100_1963",
                                                       "mini_cooper_s_1965", "volkswagen_beetle_1963", "ford_bronco_1966", "oldsmobile_toronado_1966", "oldsmobile_jetfire_1962",
                                                       "chevrolet_3100_1953", "ford_super_deluxe_woodie_1948", "willys_americar_1941", "cadillac_eldorado_biarritz_1959",
                                                       "ford_model_t_roadster_1923", "packard_four_hundred_1955", "chevrolet_bel_air_1957", "dodge_a100_1965"};
        CHECK(a.contagiri() != A_ORECCHIO.contains(id));    // su queste, nel loro anno, non c'era
        l.giri = 0;
        for (const auto& [che, spia] : {std::pair{"olio", &Abitacolo::Lettura::spia_olio}, std::pair{"dinamo", &Abitacolo::Lettura::spia_dinamo}}) {   // la gemma si accende solo dove c'è
            CAPTURE(che);
            l.*spia = true;
            if (a.ha_spia(che)) CHECK(diversi() > 10);
            else CHECK(diversi() == 0);
            l.*spia = false;
        }
        l.volante = 0.8;
        CHECK(diversi() > 2000);
        for (const auto& v : visti) CHECK(v != fermo);
        visti.push_back(std::move(fermo));
    }
}

TEST_CASE("abitacolo: a capote giù il cielo sta anche sopra la testa") {
    const Carattere p = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), m = Carattere::carica(DATI + "/caratteri/stampino16.fnt");
    for (const auto& id : modelli()) {
        CAPTURE(id);
        const auto coperti = [&](const std::map<std::string, std::string>& arredo) {
            const Abitacolo a = Abitacolo::carica(DATI + "/abitacoli/" + id + ".toml", p, m, arredo);
            return std::count(a.maschera(), a.maschera() + static_cast<std::ptrdiff_t>(LARGHEZZA_TELA) * ALTEZZA_TELA, std::uint8_t{1});
        };
        const auto giu = coperti({}), su = coperti({{"capote", "su"}});
        if (ModelloAuto::carica(DATI + "/modelli/" + id + ".toml").scoperta) CHECK(su > giu + 5000);
        else CHECK(su == giu);   // un tetto di lamiera non si abbassa
    }
}

TEST_CASE("abitacolo: la capote si vede da sotto del colore della sua tela") {
    const Carattere p = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), m = Carattere::carica(DATI + "/caratteri/stampino16.fnt");
    const auto cielo = [&](const std::map<std::string, std::string>& arredo) {
        const Abitacolo a = Abitacolo::carica(DATI + "/abitacoli/shelby_cobra_427_1966.toml", p, m, arredo);
        Tela t(LARGHEZZA_TELA, ALTEZZA_TELA), vuoto(a.specchio.w, a.specchio.h);
        a.disegna(t, {}, vuoto);
        return std::vector<std::uint8_t>(t.riga(0), t.riga(0) + static_cast<std::ptrdiff_t>(LARGHEZZA_TELA) * 40);
    };
    const auto sabbia = cielo({{"capote", "su"}});
    CHECK(cielo({{"capote", "su"}, {"tela", "sabbia"}}) == sabbia);
    std::set<std::vector<std::uint8_t>> diverse{sabbia};
    for (const char* t : {"nera", "bianca", "crema", "azzurra", "blu", "vino", "rossa", "tabacco", "turchese", "verde", "arancio", "gialla", "oro"}) {
        CAPTURE(t);
        CHECK(diverse.insert(cielo({{"capote", "su"}, {"tela", t}})).second);
        CHECK(cielo({{"tela", t}}) == cielo({}));   // abbassata, il suo colore non conta
    }
    CHECK_FALSE(Abitacolo::arredo_noto("tela", "scozzese"));
    for (const auto& id : modelli()) {              // chi ha più di una capote le vede diverse anche da sotto
        const Catalogo c = Catalogo::carica(DATI + "/officina/" + id + ".toml");
        CAPTURE(id);
        std::set<std::string> tele;
        std::size_t alzate = 0;
        for (const Stile& s : c.stili)
            for (const auto& x : s.scelte)
                if (x.arredo.contains("capote")) ++alzate, tele.insert(x.arredo.contains("tela") ? x.arredo.at("tela") : "sabbia");
        CHECK(tele.size() == alzate);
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

TEST_CASE("riduttore: le leve della Bronco servono a qualcosa, e chi non le ha se lo sente dire") {
    Guida g("ford_bronco_1966", "", "litoranea", 300, 0);
    CHECK(g.lettura().riduttore == 0);
    g.leva_ridotte();                                            // da fermi: entrano, e portano con sé le quattro ruote
    ComandiGiocatore piano;
    piano.gas = 0.4;
    for (int i = 0; i < 6; ++i) g.avanza(1.0 / 60, piano);
    CHECK(g.lettura().riduttore == 2);
    CHECK(g.messaggio() == "RIDOTTE");
    g.leva_quattro_ruote();
    for (int i = 0; i < 6; ++i) g.avanza(1.0 / 60, {});
    CHECK(g.lettura().riduttore == 0);

    // rampa del 45 per cento: in due ruote scivola indietro, con le ridotte sale
    const Scheda s = Allestimento::di_serie("ford_bronco_1966").scheda;
    const auto rampa = [&](bool ridotte) {
        Veicolo v(s);
        Comandi c;
        Fondo f;
        c.marcia = 1, c.integrale = c.ridotte = ridotte, c.gas = 0.75, f.pendenza = std::atan(0.45);
        for (int i = 0; i < 240 * 8; ++i) c.frizione = std::max(0.0, 1 - i * PASSO / 1.6), v.passo(c, f);
        return v.stato().percorso;
    };
    CHECK(rampa(false) < 0);
    CHECK(rampa(true) > 20);

    Guida m("ford_mustang_fastback_1965", "", "litoranea", 300, 0);
    CHECK(m.lettura().riduttore < 0);
    m.leva_ridotte();
    for (int i = 0; i < 30; ++i) m.avanza(1.0 / 60, piano);
    CHECK_FALSE(m.veicolo().stato().ridotte);
}

TEST_CASE("miscela: si consuma quando il turbo spinge, finita non spinge più, e si ricompra") {
    Partita p = Partita::nuova();
    p.al_volante("oldsmobile_jetfire_1962");
    p.cassa = 100;
    const double pieno = p.attiva().scheda(p.attiva().montati).liquidi.miscela;
    REQUIRE(pieno > 3);
    CHECK(p.attiva().miscela == pieno);
    CHECK(p.rabbocca() == Conto::gia_cosi);

    // a fondo in terza, con il pieno e a secco: la differenza si sente, e solo il primo consuma
    const Scheda s = p.attiva().scheda(p.attiva().montati);
    const auto spinge = [&](double litri) {
        Veicolo v(s);
        v.lancia(18, 3);
        auto l = v.stato().liquidi;
        l.miscela = litri;
        v.liquidi(l);
        Comandi c;
        c.marcia = 3, c.gas = 1;
        double picco = 0;
        for (int i = 0; i < 240 * 6; ++i) v.passo(c), picco = std::max(picco, v.stato().sovrapressione);
        return std::array{v.stato().u, picco, v.stato().liquidi.miscela};
    };
    const auto col_pieno = spinge(pieno), a_secco = spinge(0);
    CHECK(col_pieno[2] < pieno);
    CHECK(col_pieno[1] > 0.2);
    CHECK(a_secco[1] < 0.1);
    CHECK(col_pieno[0] > a_secco[0] + 1);

    p.attiva().miscela = 0.5;
    const int costa = p.prezzo_miscela();
    CHECK(costa > 0);
    CHECK(p.rabbocca() == Conto::fatto);
    CHECK(p.cassa == 100 - costa);
    CHECK(p.attiva().miscela == pieno);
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

// Due vernici diverse possono stare negli stessi numeri, con un'altra tavolozza: qui si guardano i colori che arrivano a schermo
bool uguali_a_vista(const Tela& a, const Palette& pa, const Tela& b, const Palette& pb) {
    const std::size_t n = static_cast<std::size_t>(a.larghezza()) * static_cast<std::size_t>(a.altezza());
    return std::equal(a.dati(), a.dati() + n, b.dati(), [&](std::uint8_t x, std::uint8_t y) { return pa.rgb(x) == pb.rgb(y); });
}

void sana(const Scheda& s, bool registrata = true) {   // una scheda con cui il nucleo può lavorare, e un motore che fa quello che dichiara
    CHECK(s.telaio.massa > 500);
    CHECK(s.telaio.ripartizione > 0.29);   // la dune buggy ha quasi tutto dietro
    CHECK(s.telaio.ripartizione < 0.65);
    CHECK(s.telaio.baricentro > 0.35);
    CHECK(s.motore.resa <= 0.98);
    CHECK(s.motore.omega_massimo > s.motore.omega_potenza);
    CHECK(s.motore.omega_potenza > s.motore.omega_coppia * 1.15);
    CHECK(s.gomme.aderenza < 1.25);
    CHECK(s.ant.corsa > 0.035);   // la Daytona da superovale quasi tocca
    CHECK(s.post.corsa > 0.035);
    CHECK(s.trasmissione.rapporti.size() >= (s.trasmissione.tipo == TipoCambio::automatico ? 2u : 3u));   // la Corvette aveva a listino il Powerglide
    const Motore m(s.motore);
    if (!registrata) {   // fuori punto e consumato, il picco vero viene prima e può stare un po' più su di quello scritto
        CHECK(m.potenza_massima() > s.motore.potenza * s.motore.resa * 0.96);
        CHECK(m.potenza_massima() < s.motore.potenza * s.motore.resa * 1.30);
        return;
    }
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
    if (sola()) std::erase_if(p.rimessa, [](const Esemplare& e) { return e.tipo->id != sola(); });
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
        CHECK(c.pezzi.size() >= 18);
        CHECK(c.tarature.size() >= 5);
        CHECK(c.ricambi.size() == 7);
        CHECK(!c.messa_a_punto.testo.empty());
        sana(e.scheda(c.di_serie()));
        for (std::size_t i = 0; i < c.pezzi.size(); ++i)
            for (std::size_t k = 1; k < c.pezzi[i].scelte.size(); ++k) {
                CAPTURE(c.pezzi[i].scelte[k].nome);
                Montaggio m = c.di_serie();
                c.monta(m, i, static_cast<int>(k));
                CHECK(m[i] == static_cast<int>(k));
                CHECK(!c.pezzi[i].scelte[k].cambia.empty());
                CHECK(c.pezzi[i].scelte[k].prezzo > 0);
                sana(e.scheda(m));
            }
        // le parti del motore si moltiplicano fra loro: si provano tutte insieme, poi quattrocento auto a caso
        const auto a = static_cast<std::size_t>(c.trova("aspirazione")), t = static_cast<std::size_t>(c.trova("testate")), g = static_cast<std::size_t>(c.trova("camme")), s = static_cast<std::size_t>(c.trova("scarico"));
        for (int q = 0; q < 81; ++q) {   // i tre più spinti di ogni gruppo
            Montaggio m = c.di_serie();
            const auto alto = [&](std::size_t i, int k) { return static_cast<int>(c.pezzi[i].scelte.size()) - 1 - k; };
            c.monta(m, t, alto(t, q / 3 % 3)), c.monta(m, a, alto(a, q % 3)), c.monta(m, g, alto(g, q / 9 % 3)), c.monta(m, s, alto(s, q / 27));
            CAPTURE(q);
            sana(e.scheda(m));
        }
        std::srand(7);
        for (int q = 0; q < 400; ++q) {
            Montaggio m = c.di_serie();
            for (std::size_t i = 0; i < m.size(); ++i) if (const int k = std::rand() % static_cast<int>(c.pezzi[i].scelte.size()); c.va_bene(c.pezzi[i].scelte[static_cast<std::size_t>(k)].vuole, m)) c.monta(m, i, k);
            for (std::size_t i = 0; i < m.tarature.size(); ++i) m.tarature[i] = std::rand() % c.tarature[i].scatti();
            for (double& u : m.usura) u = std::rand() % 11 / 10.0;
            const Scheda x = e.scheda(m);
            sana(x, false);
            std::string fuori;                            // i limiti servono alle mod: niente di quello che c'è nel gioco li deve toccare
            (void)monta(e.tipo->scheda, c, m, {}, &fuori);
            const auto& difetti = Usato::di(e.tipo->id).difetti;   // e nemmeno con due difetti da usata addosso
            const std::vector<Modifica>&uno = difetti[static_cast<std::size_t>(q) % difetti.size()].cambia, &due = difetti[static_cast<std::size_t>(q * 7 + 3) % difetti.size()].cambia;
            (void)monta(e.tipo->scheda, c, m, {&uno, &due}, &fuori);
            CHECK(fuori == "");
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
        const auto con = [&](const char* pezzo, int k) {   // un indice negativo conta dal fondo
            Montaggio m = c.di_serie();
            const auto i = static_cast<std::size_t>(c.trova(pezzo));
            c.monta(m, i, k < 0 ? static_cast<int>(c.pezzi[i].scelte.size()) + k : k);
            return e.scheda(m);
        };
        const auto cv = [](const Scheda& s) { return Motore(s.motore).potenza_massima(); };
        for (const char* q : {"aspirazione", "testate", "camme", "scarico"}) {   // appena montati, senza toccare anticipo e getti
            CAPTURE(q);
            for (int k = 1; k < static_cast<int>(c.pezzi[static_cast<std::size_t>(c.trova(q))].scelte.size()); ++k) CHECK(cv(con(q, k)) > cv(serie));
            CHECK(cv(con(q, -1)) > cv(serie) * 1.03);
        }
        CHECK(con("peso", 2).telaio.massa < con("peso", 1).telaio.massa);
        CHECK(prova_frenata(con("freni", -1)) < prova_frenata(serie));
        CHECK(con("assetto", 1).telaio.baricentro < serie.telaio.baricentro);
        double prima = 0, dopo = 0, x = 0;
        prova_curva(serie, 60, prima, x), prova_curva(con("gomme", 2), 60, dopo, x);
        CHECK(dopo > prima * 1.05);
        Montaggio m = c.di_serie();
        m[static_cast<std::size_t>(c.trova("assetto"))] = 1;
        CHECK(ribasso(c, m)[0] > 0.005);
    }
}

TEST_CASE("pezzi: un compressore centrifugo spinge con i giri, e un cambio nuovo parte in prima") {
    const Partita p = tutte();
    int soffiate = 0, cambi = 0;
    for (const Esemplare& e : p.rimessa) {
        CAPTURE(e.tipo->id);
        const Catalogo& c = e.tipo->catalogo;
        for (std::size_t i = 0; i < c.pezzi.size(); ++i)
            for (std::size_t k = 1; k < c.pezzi[i].scelte.size(); ++k) {
                const auto& v = c.pezzi[i].scelte[k];
                const auto tocca = [&](const char* campo) { return std::any_of(v.cambia.begin(), v.cambia.end(), [&](const Modifica& m) { return m.campo == campo; }); };
                if (!tocca("motore.soffio") && !tocca("trasmissione.tipo") && !tocca("trasmissione.rapporti")) continue;
                CAPTURE(v.nome);
                Montaggio m = c.di_serie();
                c.monta(m, i, static_cast<int>(k));
                Scheda s = e.scheda(m);
                if (tocca("motore.soffio") && s.motore.soffio == Soffio::nessuno) {   // chi nasce col turbo può anche levarlo
                    CHECK(e.scheda(c.di_serie()).motore.soffio != Soffio::nessuno);
                    CHECK_FALSE(v.soffia);
                    CHECK(Motore(s.motore).sovrapressione(s.motore.omega_potenza) == 0.0);
                } else if (tocca("motore.soffio")) {
                    ++soffiate;
                    CHECK(v.soffia);
                    REQUIRE(s.motore.soffio == Soffio::centrifugo);
                    const Motore soffiato(s.motore);
                    const double basso = 1300 * PI / 30, alto = s.motore.omega_potenza;
                    CHECK(soffiato.sovrapressione(alto) == doctest::Approx(s.motore.sovrapressione));
                    CHECK(soffiato.sovrapressione(basso) < 0.3 * s.motore.sovrapressione);
                    s.motore.soffio = Soffio::nessuno;   // la stessa curva senza cinghia: in basso ne avrebbe di più, in alto uguale
                    CHECK(soffiato.coppia_piena(basso) < 0.95 * Motore(s.motore).coppia_piena(basso));
                    CHECK(soffiato.coppia_piena(alto) == doctest::Approx(Motore(s.motore).coppia_piena(alto)));
                } else {
                    ++cambi;
                    CHECK(s.trasmissione.parte_in == (tocca("trasmissione.parte_in") ? 2 : 1));   // solo Ford-O-Matic e Merc-O-Matic si muovono in seconda
                }
            }
    }
    CHECK(soffiate >= 8);
    CHECK(cambi >= 12);
}

TEST_CASE("partita: soldi, scorte, danni e benzina") {
    Partita p = Partita::nuova();
    CHECK(p.cassa == economia().cassa);
    const int ponte = p.attiva().tipo->catalogo.trova("ponte"), aria = p.attiva().tipo->catalogo.trova("aspirazione");
    const int costo = p.prezzo(ponte, 3);
    CHECK(p.monta(ponte, 3) == Conto::fatto);
    CHECK(p.cassa == economia().cassa - costo);
    CHECK(p.monta(ponte, 3) == Conto::gia_cosi);
    CHECK(p.monta(ponte, 0) == Conto::fatto);      // rimettere quello di serie non costa
    CHECK(p.monta(ponte, 3) == Conto::fatto);      // e nemmeno riprendere dalle scorte
    CHECK(p.cassa == economia().cassa - costo);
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
    const auto dir = std::filesystem::temp_directory_path() / ("octane_partita_" + solo_mio());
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

namespace {
struct Casa {                                             // una cartella per prova, e alla fine non resta niente
    std::filesystem::path dove = std::filesystem::temp_directory_path() / ("octane_casa_" + solo_mio());
    Casa() { std::filesystem::create_directories(dove); }
    ~Casa() { std::error_code e; std::filesystem::remove_all(dove, e); }
    std::string file(const std::string& n) const { return (dove / n).string(); }
};
std::string letto_da(const std::string& f) { std::ifstream q(f, std::ios::binary); return {std::istreambuf_iterator<char>(q), std::istreambuf_iterator<char>()}; }
void scritto_in(const std::string& f, const std::string& s) { std::ofstream(f, std::ios::binary) << s; }
}  // namespace

TEST_CASE("partita: qualunque testo torna uguale da un file TOML, o almeno si rilegge") {
    for (const std::string s : {"CERCHI DA 15\"", "C:\\MOTORI\\", "due\nrighe\te un tab", "Ì È ’ …", "'''\"\"\"", "", "]]\n[altro]\nx = 1", "\x01\x7f", "#"}) {
        CAPTURE(s);
        const toml::table t = toml::parse(chiave_toml(s) + " = " + fra_virgolette(s));
        REQUIRE(t.size() == 1);
        CHECK(std::string(t.begin()->first.str()) == s);
        CHECK(t.begin()->second.value_or(std::string("no")) == s);
    }
    for (const std::string s : {"\xff\xfe", "mezzo \xc3", "\xed\xa0\x80", "\xc0\xaf", "\xf5\x80\x80\x80"}) CHECK_NOTHROW((void)toml::parse("x = " + fra_virgolette(s)));   // non è UTF-8: il nome di un pad può esserlo
    CHECK(chiave_toml("ammortizzatori_1") == "ammortizzatori_1");
}

TEST_CASE("partita: se il disco non vuole si gioca lo stesso, lo si sa, e poi si salva") {
    const Casa c;
    scritto_in(c.file("ostacolo"), "un file dove dovrebbe esserci la cartella");
    const std::string f = c.file("ostacolo/partita.toml");
    Partita p = Partita::carica(f);
    p.cassa = 777;
    CHECK_NOTHROW(p.salva());
    CHECK_FALSE(p.guaio().empty());
    std::filesystem::remove(c.file("ostacolo"));
    p.salva();
    CHECK(p.guaio().empty());
    CHECK(Partita::carica(f).cassa == 777);
    CHECK_FALSE(std::filesystem::exists(f + ".nuovo"));
    // un salvataggio che non riesce non tocca quello di prima
    std::filesystem::create_directories(f + ".nuovo");    // al posto del file di passaggio c'è una cartella: non si apre
    const std::string prima = letto_da(f);
    p.cassa = 1, p.salva();
    CHECK_FALSE(p.guaio().empty());
    CHECK(letto_da(f) == prima);
}

TEST_CASE("partita: se non si legge si riprende dalla copia, e quella rovinata resta da parte") {
    const Casa c;
    const std::string f = c.file("partita.toml");
    for (int k = 1; k <= 5; ++k) {                        // cinque avvii: restano le ultime tre
        Partita p = Partita::riprendi(f);
        CHECK(p.avviso().empty());
        p.giorno = 10 * k, p.salva();
    }
    CHECK(Partita::carica(c.file("partita.copia1.toml")).giorno == 40);
    CHECK(Partita::carica(c.file("partita.copia3.toml")).giorno == 20);
    CHECK_FALSE(std::filesystem::exists(c.file("partita.copia4.toml")));
    (void)Partita::riprendi(f), (void)Partita::riprendi(f);   // due avvii senza giocare non mandano via le copie vecchie
    CHECK(Partita::carica(c.file("partita.copia1.toml")).giorno == 50);
    CHECK(Partita::carica(c.file("partita.copia2.toml")).giorno == 40);

    const std::string rotta = letto_da(f).substr(0, 900) + "\n= \"";
    scritto_in(f, rotta), scritto_in(c.file("partita.copia1.toml"), "[[[");
    {
        const Partita p = Partita::riprendi(f);
        CHECK(p.giorno == 40);
        CHECK(p.avviso().find("partita.rovinata1.toml") != std::string::npos);
        CHECK(letto_da(c.file("partita.rovinata1.toml")) == rotta);
        CHECK(Partita::carica(f).giorno == 40);
    }
    CHECK(Partita::riprendi(f).avviso().empty());         // e dal prossimo avvio è tutto a posto

    // di una versione che deve ancora venire: è buona, non si tocca e non si copre con una copia
    const std::string domani = "versione = 99\ngiorno = 3\n";
    scritto_in(f, domani);
    CHECK_THROWS_WITH_AS(Partita::riprendi(f), doctest::Contains("più nuova"), std::runtime_error);
    CHECK(letto_da(f) == domani);
    // senza copie non si riparte da zero in silenzio
    const Casa d;
    scritto_in(d.file("partita.toml"), "[[[");
    CHECK_THROWS_WITH_AS(Partita::riprendi(d.file("partita.toml")), doctest::Contains("non si legge"), std::runtime_error);
    CHECK(letto_da(d.file("partita.toml")) == "[[[");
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
    CHECK(dopo > prima * 1.05);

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
    const auto uno = [&](const char* id) -> const Rivale& { return *std::find_if(v.begin(), v.end(), [&](const Rivale& r) { return r.id == id; }); };
    const Rivale &milo = uno("milo"), &dora = uno("dora");
    const auto dir = std::filesystem::temp_directory_path() / ("octane_libretti_" + solo_mio());
    const std::string f = (dir / "partita.toml").string();
    Partita p = Partita::carica(f);
    REQUIRE(p.rimessa.size() == 2);
    CHECK(&auto_di(milo, p) == &milo.auto_);
    p.passa_libretto("milo", milo.auto_, true);
    REQUIRE(p.rimessa.size() == 3);
    CHECK(p.rimessa.back().tipo->id == milo.auto_.tipo->id);
    CHECK(p.rimessa.back().modifiche() == milo.auto_.modifiche());   // con i pezzi che c'erano sopra
    CHECK(p.rimessa.back().modifiche() > 0);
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
        CHECK(p.cassa == economia().cassa);   // guardare non costa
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
    g.scegli("assetto", 1);
    CHECK(g.variante() == 1);
    g.scegli("assetto", 0), g.assesta(), g.disegna(prima), g.scegli("assetto", 1);
    g.premi(T::giu);
    CHECK(g.variante() == 2);
    CHECK(p.attiva().montati[static_cast<std::size_t>(assetto)] == 0);   // per ora si guarda soltanto
    g.assesta(), g.disegna(dopo);
    CHECK(!uguali(prima, dopo));
    const auto tetto = [](const Tela& t) { for (int y = 200; y < 400; ++y) if (t.at(500, y) / 16 == VERNICE_A) return y; return 0; };
    MESSAGE("tetto a " << tetto(prima) << ", ribassata a " << tetto(dopo));
    CHECK(tetto(dopo) >= tetto(prima) + 3);
    g.premi(T::conferma);
    CHECK(p.attiva().montati[static_cast<std::size_t>(assetto)] == 2);   // i bracci spostati di Shelby
    CHECK(p.cassa == economia().cassa - 160);
    // il ponte sale da solo quando serve lavorare sotto
    g.scegli("scarico", 0);
    for (int i = 0; i < 180; ++i) g.avanza(1.0 / 60);
    CHECK(g.alzata() > 100);
    g.premi(T::indietro);
    CHECK(g.stanza() == Garage::Stanza::piazzale);
    // con il mouse: il quarto pulsante apre la nuvoletta delle salite, il quinto apre la nuvoletta della strada, il sesto paga la giornata
    g.disegna(prima);
    g.clicca(690, 480);
    CHECK(p.cassa == economia().cassa - 160 + economia().paga);
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.clicca(452, 480), g.disegna(prima);
    CHECK(g.stanza() == Garage::Stanza::piazzale);
    g.clicca(452, 405);
    CHECK(g.stanza() == Garage::Stanza::alto);
    g.premi(T::indietro), g.disegna(prima), g.clicca(452, 480), g.disegna(prima), g.clicca(452, 364);
    CHECK(g.stanza() == Garage::Stanza::acquedotto);
    g.premi(T::indietro), g.disegna(prima), g.clicca(452, 480), g.disegna(prima), g.clicca(452, 323);
    CHECK(g.stanza() == Garage::Stanza::collina);
    g.premi(T::indietro), g.disegna(prima), g.clicca(452, 480), g.disegna(prima), g.clicca(452, 282);
    CHECK(g.stanza() == Garage::Stanza::passo);
    g.premi(T::indietro);
    REQUIRE(g.stanza() == Garage::Stanza::piazzale);
    g.disegna(prima), g.clicca(580, 480);
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::da_solo);
    p.attiva().benzina = 0;
    g.disegna(prima), g.clicca(580, 480), g.premi(T::conferma);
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
    CHECK(i.totale() == economia().presenza - 100);
    CHECK(i.record);
    p.cassa = 30;
    p.corsa("dora", 75, 100, false, 0, 0);               // la cassa non va mai sotto zero
    CHECK(p.cassa == 0);
    CHECK(p.attiva().record == doctest::Approx(15.8));
    CHECK(p.battuti == std::vector<std::string>{"milo"});
    CHECK(p.vinte == 2);
    CHECK(p.perse == 2);
    const auto dir = std::filesystem::temp_directory_path() / ("octane_gare_" + solo_mio());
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
    return v[id] = fogli_interi(id);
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
        Scheda da_solo = a.scheda;
        da_solo.telaio.carico_prova = 75;                        // le riviste provavano in due: su un'auto da 700 kg il passeggero vale quattro decimi
        const Accelerazione banco = prova_scatto(da_solo);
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

TEST_CASE("gara: chi ha tagliato il traguardo tiene il risultato, anche se se ne va in frenata") {
    Partita p = Partita::nuova();
    Garage g(p);
    g.sfida("dora"), g.assesta();
    const Rivale& r = *g.sfidante();
    const auto corsa = [&](auto basta) {                  // con il gas a fondo, finché non succede quello che si aspetta
        auto x = std::make_unique<Gara>(p.attiva().allestimento(), r.auto_.allestimento(), r.mano, 7);
        ComandiGiocatore c;
        c.gas = 1;
        x->guida().aiuti(0);
        for (int i = 0; i < 60 * 70 && !basta(*x); ++i) x->avanza(1.0 / 60, c, false);
        return x;
    };
    {   // prima del traguardo ci si ritira, e si perde
        const auto x = corsa([](const Gara& q) { return q.mio().parziali[2] > 0; });
        CHECK_FALSE(x->decisa());
        g.risultato(*x);
        CHECK(p.vinte == 0);
        CHECK(p.perse == 1);
    }
    const auto intera = corsa([](const Gara& q) { return q.finita(); });
    REQUIRE(intera->vinta());
    g.sfida("dora"), g.assesta();
    const auto x = corsa([](const Gara& q) { return q.mio().tempo() > 0; });   // il rivale magari deve ancora arrivare
    REQUIRE_FALSE(x->finita());
    CHECK(x->decisa());
    CHECK(x->vinta());
    g.risultato(*x);
    CHECK(p.vinte == 1);
    CHECK(p.perse == 1);
    CHECK(p.battuto("dora"));
    CHECK(p.attiva().record == doctest::Approx(intera->mio().tempo()));
}

TEST_CASE("gara: la leva del cambio è di chi guida, negli altri livelli d'aiuto") {
    Gara g(Allestimento::di_serie("ford_mustang_fastback_1965"), std::nullopt, {}, 5);
    corri(g, g.verde() + 0.15, 1);                          // Sportivo: il cambio è manuale, e nessuno mette la seconda
    CHECK(g.guida().veicolo().stato().marcia == 1);
    CHECK(g.mio().tempo() > 17);
}

TEST_CASE("piloti: ognuno più forte del precedente, e tutti battibili") {
    const auto v = carica_piloti(DATI + "/piloti.toml");
    REQUIRE(v.size() >= 13);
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
    CHECK(v.back().servono == 6);
    CHECK(prima > 11);                                       // nessuno è fuori portata di una Daytona preparata
    int tetto = 100;
    for (double vantaggio = -2; vantaggio < 3; vantaggio += 0.1) {   // più si è forti, meno punta
        CHECK(posta_massima(15 - vantaggio, 15) <= tetto);
        tetto = posta_massima(15 - vantaggio, 15);
    }
    CHECK(tetto == 0);
}

TEST_CASE("piloti: un file sbagliato dice chi e che cosa") {
    const std::string f = (std::filesystem::temp_directory_path() / ("octane_piloti_" + solo_mio() + ".toml")).string();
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
    g.disegna(a), g.clicca(359, 480);
    REQUIRE(g.stanza() == Garage::Stanza::pista);
    REQUIRE(g.sfidante());
    CHECK(g.sfidante()->id == carica_piloti(DATI + "/piloti.toml").front().id);   // si comincia dal più lento
    g.assesta();
    g.premi(T::su);
    CHECK(g.posta() == 0);                                   // e il più lento non scommette contro una Mustang
    g.sfida("vega"), g.assesta(), g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::resta);              // prima ne vanno battuti sei
    {
        Partita q = Partita::nuova();
        q.battuti = {"vega"};                                // chi ha già perso non si tira indietro, quanti che siano gli altri
        Garage h(q);
        h.vai(Garage::Stanza::pista), h.sfida("vega"), h.assesta(), h.premi(T::conferma);
        CHECK(h.uscita() == Garage::Uscita::gara);
    }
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
    CHECK(p.cassa == economia().cassa + (gara.vinta() ? 200 : economia().presenza - 100));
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

// ---------------------------------------------------------------- il Passo

namespace {
Montagna::Giornata giornata(int codice, bool salita) { return Passo::giornata_di(Passo::nome_di(codice, salita), DATI + "/luoghi"); }
void corri(GaraPasso& g, double curve, double fino = 400) {
    for (double t = 0; t < fino && !g.finita(); t += 1.0 / 60) {
        ComandiGiocatore c = g.da_sola(curve);
        if (g.guida().mia().in_linea) c.gas = 1, c.freno = 0;
        g.avanza(1.0 / 60, c, false);
    }
}
}  // namespace

TEST_CASE("passo: ogni numero è una strada, sempre quella, e si lascia guidare") {
    std::set<std::pair<int, int>> forme;
    for (int codice = 0; codice < 1000; codice += 9) {
        CAPTURE(codice);
        const auto su = giornata(codice, true), giu = giornata(codice, false), ancora = giornata(codice, true);
        CHECK(su.arrivo - su.partenza == doctest::Approx(1350).epsilon(0.002));
        CHECK(su.tornanti.size() >= 3);
        CHECK(su.tornanti.size() <= 5);
        CHECK(su.barili.size() >= 3);
        CHECK(su.barili.size() <= 6);
        CHECK(su.strada.in(su.arrivo).p.z - su.strada.in(su.partenza).p.z == doctest::Approx(91.44).epsilon(0.02));
        CHECK(giu.strada.in(giu.partenza).p.z - giu.strada.in(giu.arrivo).p.z == doctest::Approx(91.44).epsilon(0.02));
        CHECK(giu.barili.size() == su.barili.size());
        REQUIRE(ancora.barili.size() == su.barili.size());
        for (std::size_t i = 0; i < su.barili.size(); ++i) {
            CHECK(ancora.barili[i].s == su.barili[i].s);
            CHECK(std::abs(su.barili[i].d) < 3.3f);          // sull'asfalto, e fuori dalla linea di partenza
            CHECK(su.barili[i].s > su.partenza + 60);
            CHECK(su.barili[i].s < su.arrivo - 20);
        }
        for (const auto& q : su.tornanti) CHECK(q.raggio >= 17.0f);
        // la strada non si interrompe e non si attraversa mai da sola
        std::vector<V3> punti;
        for (float s = 0; s < su.strada.lunghezza(); s += 6) punti.push_back(su.strada.in(s).p);
        float vicino = 1e9f;
        for (std::size_t i = 0; i < punti.size(); ++i) {
            if (i) CHECK(std::hypot(punti[i].x - punti[i - 1].x, punti[i].y - punti[i - 1].y) < 6.6f);
            for (std::size_t j = i + 12; j < punti.size(); ++j) vicino = std::min(vicino, std::hypot(punti[i].x - punti[j].x, punti[i].y - punti[j].y));
        }
        CHECK(vicino > 13.0f);
        forme.insert({static_cast<int>(su.tornanti.front().s), static_cast<int>(su.barili.front().s)});
    }
    CHECK(forme.size() > 100);                               // una al giorno, e quasi mai la stessa due volte
    CHECK(Montagna::codice_di(1965, 3) != Montagna::codice_di(1965, 4));
    CHECK_THROWS(Passo::giornata_di("passo_12x_su", DATI + "/luoghi"));
}

TEST_CASE("passo: si guida sulla strada che si vede, e il vuoto ha un riparo") {
    for (const int codice : {106, 208, 731}) for (const bool salita : {true, false}) {
        CAPTURE(codice); CAPTURE(salita);
        const Passo p(giornata(codice, salita));
        const auto& g = p.giornata();
        for (float s = g.partenza; s < g.arrivo; s += 3) {
            CAPTURE(s);
            for (const float d : {-3.0f, 0.0f, 3.0f}) {
                const V3 q = g.strada.punto_a(s, d);
                const auto c = p.rilievo().in(q.x, q.y);
                CHECK(c.z == doctest::Approx(q.z).epsilon(0.001));
                CHECK(std::abs(c.d - d) < 0.35f);
            }
            for (const bool sinistra : {false, true}) {
                const float lato = sinistra ? 1.0f : -1.0f;
                bool fermata = false;
                for (const auto& b : p.bordi()) fermata = fermata || (b.d * lato > 0 && s >= b.da - 1 && s <= b.a + 1);
                const auto r = p.riparo(s, sinistra);
                CHECK((fermata || r == Passo::Riparo::varco));   // dove si vede un muro c'è un muro, dove non c'è si vola
            }
        }
    }
}

TEST_CASE("passo: si dipinge identico due volte, da ogni vista, e non tocca la fisica") {
    const auto prova = [] { return Guida("pontiac_gto_1966", "", Passo::nome_di(208, true), 420, 15, "plymouth_belvedere_1958", 14); };
    Guida g = prova(), h = prova();
    Tela a, b;
    for (int i = 0; i < 90; ++i) {
        const auto c = g.pilota_automatico(15);
        g.avanza(1.0 / 60, c), h.avanza(1.0 / 60, c);
        if (i % 30 == 0) g.disegna(a);
    }
    CHECK(g.veicolo().stato().u == h.veicolo().stato().u);
    CHECK(g.posizione() == h.posizione());
    for (const auto v : {Inquadratura::inseguimento, Inquadratura::abitacolo, Inquadratura::fianco}) {
        g.inquadra(v), g.disegna(a), g.disegna(b);
        CHECK(uguali(a, b));
        if (v == Inquadratura::abitacolo) continue;          // là il nero dell'interno è l'indice 0
        for (int y = 0; y < ALTEZZA_TELA; y += 3) for (int x = 0; x < LARGHEZZA_TELA; x += 3) if (a.at(x, y) == 0) { CAPTURE(x); CAPTURE(y); FAIL_CHECK("un buco nel quadro"); y = ALTEZZA_TELA; break; }
    }
}

TEST_CASE("passo: chi conosce la strada arriva in fondo, e chi ha più coraggio ci mette meno") {
    const Allestimento a = Allestimento::di_serie("ford_mustang_fastback_1965");
    for (const int codice : {33, 208, 640}) for (const bool salita : {true, false}) {
        CAPTURE(codice); CAPTURE(salita);
        const auto g = giornata(codice, salita);
        const TempoMonte forte = cronometra(a, g, 1.0), piano = cronometra(a, g, 0.7);
        for (const TempoMonte* t : {&forte, &piano}) {
            CHECK(t->usciti == 0);
            CHECK(t->tempo > 55);
            CHECK(t->tempo < 130);
            CHECK(t->intertempi[0] > 0);
            CHECK(t->intertempi[0] < t->intertempi[1]);
            CHECK(t->intertempi[1] < t->intertempi[2]);
            CHECK(t->intertempi[2] < t->tempo);
        }
        CHECK(forte.tempo < piano.tempo - 2);
        CHECK(forte.tornante_max > piano.tornante_max);
    }
}

TEST_CASE("passo: dal via si raggiunge la linea in diagonale, anche con un'auto lunga e pesante") {
    const Allestimento a = Allestimento::di_serie("mercury_monterey_1960");
    for (const int codice : {127, 174, 644}) {               // in queste discese la linea comincia dall'altra parte della strada
        CAPTURE(codice);
        CHECK(cronometra(a, giornata(codice, false), 0.8).usciti == 0);
    }
}

TEST_CASE("passo: un barile vuoto è uno spavento, uno pieno d'acqua è un urto") {
    double volo[2]{}, resta[2]{};
    for (int codice = 0; codice < 40 && !(volo[0] > 0 && volo[1] > 0); ++codice) {
        const auto g = giornata(codice, true);
        for (std::size_t i = 0; i < g.barili.size(); ++i) {
            const auto& q = g.barili[i];
            const bool acqua = Passo::pieno(q);
            if (volo[acqua] > 0) continue;
            Guida guida("ford_mustang_fastback_1965", "", Passo::nome_di(codice, true), q.s - 12, 13.9);
            guida.mia().corsia = q.d, guida.mia().colloca(q.s - 12, 13.9);
            for (int k = 0; k < 150; ++k) { ComandiGiocatore c = guida.mia().pilota_automatico(13.9); if (guida.barili()[i].colpito == 0) c.gas = 0, c.freno = 0.5; guida.avanza(1.0 / 60, c); }
            CHECK(guida.barili()[i].colpito == 0);
            volo[acqua] = guida.barili()[i].volo, resta[acqua] = guida.veicolo().stato().urto.picco_g;
        }
    }
    MESSAGE("vuoto " << volo[0] << " m e " << resta[0] << " g, d'acqua " << volo[1] << " m e " << resta[1] << " g");
    CHECK(volo[0] > volo[1]);
    CHECK(volo[1] > 0);
    CHECK(resta[1] > 3 * resta[0]);
}

TEST_CASE("passo: dove manca il muretto si va di sotto, e il carro attrezzi riporta su") {
    int brecce = 0, tornanti = 0;
    float dove[2]{};                                         // la prima breccia della 200, in salita e in discesa
    for (int codice = 200; codice < 230; ++codice) {
        CAPTURE(codice);
        const Passo su(giornata(codice, true)), giu(giornata(codice, false));
        const auto &a = su.giornata().tornanti, &b = giu.giornata().tornanti;
        REQUIRE(a.size() == b.size());
        for (std::size_t i = 0; i < a.size(); ++i) {
            const float s = a[i].s, z = b[a.size() - 1 - i].s;
            const bool fuori_su = su.giornata().strada.in(s).curva < 0, fuori_giu = giu.giornata().strada.in(z).curva < 0;
            const auto r = su.riparo(s, fuori_su);
            CHECK(r == giu.riparo(z, fuori_giu));            // è la stessa montagna, da qualunque parte la si prenda
            brecce += r == Passo::Riparo::varco;
            if (codice == 200 && r == Passo::Riparo::varco) dove[0] = dove[0] > 0 ? dove[0] : s, dove[1] = z;
            ++tornanti;
        }
    }
    CHECK(brecce > tornanti / 10);
    CHECK(brecce < tornanti / 2);
    for (const bool salita : {true, false}) {
        CAPTURE(salita);
        const float qui = dove[salita ? 0 : 1];
        REQUIRE(qui > 0);
        GaraPasso g(Allestimento::di_serie("pontiac_gto_1966"), std::nullopt, 0.9, {}, 200, salita, 7);
        float giu = 0, peggio = 0;
        int sotto = 0;
        for (int i = 0; i < 60 * 200 && !g.finita(); ++i) {
            ComandiGiocatore c = g.da_sola(0.9);
            const Mezzo& m = g.guida().mia();
            if (m.in_linea) c.gas = 1, c.freno = 0;
            if (g.mio().voli == 0 && g.guida().posizione() > qui - 42) c.sterzo *= 0.35, c.freno = 0, c.gas = 0.4;   // si dimentica del tornante
            g.avanza(1.0 / 60, c, false);
            if (!m.di_sotto) continue;
            const V3 p = m.a_terra().t;
            giu = std::max(giu, m.cade);
            if (++sotto > 70) peggio = std::max(peggio, std::abs(m.strada().in(m.posto.s).p.z - m.cade - g.guida().passo()->rilievo().quota(p.x, p.y)));   // quando ha finito di cadere
        }
        CHECK(g.mio().voli == 1);
        CHECK_FALSE(g.mio().pulita);
        CHECK(sotto > 70);
        CHECK(peggio < 0.05f);                               // sta sul pendio: né sospesa né sepolta
        if (!salita) CHECK(giu > 1);
        CHECK(g.mio().arrivo > 0);                           // e poi riparte, e arriva
    }
}

TEST_CASE("passo: dove un muretto finisce c'è una testa vera, e l'auto non ci passa attraverso") {
    int pietra = 0, legno = 0, colpi = 0, ferme = 0;
    for (const int codice : {200, 208}) for (const bool salita : {true, false}) {
        CAPTURE(codice);
        CAPTURE(salita);
        Guida g("ford_mustang_fastback_1965", "", Passo::nome_di(codice, salita), 60);
        const Passo& p = *g.passo();
        Mezzo& m = g.mia();
        const float corsia = m.corsia;
        const auto muso = static_cast<float>(m.veicolo->sagoma().x[MUSO_S]);
        const std::vector<Testa> teste = g.teste();
        for (std::size_t i = 0; i < teste.size(); ++i) {
            const auto [s, d] = teste[i].posto;
            CAPTURE(s);
            CAPTURE(d);
            ++(teste[i].corpo.dati.raggio > 0.2 ? pietra : legno);
            const bool prima = p.riparo(s - 1.5f, d > 0) == Passo::Riparo::varco, dopo = p.riparo(s + 1.5f, d > 0) == Passo::Riparo::varco;
            CHECK(prima != dopo);                            // sta sul confine fra un varco e un riparo
            if (!prima) continue;
            m.corsia = d, m.colloca(s - 7, 50 / 3.6, true);  // dritta contro la testa, da dentro il varco
            bool preso = false;
            float dentro = 9;
            double v = 0;
            for (int k = 0; k < 75 && (k == 0 || !m.spostata) && std::abs(m.posto.d) < 6.8f; ++k) {
                g.avanza(1.0 / 60, {});
                preso = preso || g.tocca(0);
                const PostoAuto q = m.posto_comune();
                const double dx = teste[i].corpo.x - q.x, dy = teste[i].corpo.y - q.y, c = std::cos(q.direzione), z = std::sin(q.direzione);
                const double x = c * dx + z * dy, y = -z * dx + c * dy;
                if (std::abs(y) < 0.45) dentro = std::min(dentro, static_cast<float>(x));   // quanto le è entrata nel muso
                v = std::hypot(m.veicolo->stato().u, m.veicolo->stato().v);
            }
            m.corsia = corsia;
            if (!preso) continue;
            CAPTURE(v);
            ++colpi, ferme += v < 0.35 * 50 / 3.6;
            CHECK(dentro > muso - 0.9f);
        }
    }
    CHECK(pietra > 6);
    CHECK(legno > 6);
    CHECK_FALSE(Guida("ford_mustang_fastback_1965", "", "litoranea", 300).teste().empty());   // anche lì il guardrail ha dei varchi
    CHECK(colpi > 10);
    CHECK(ferme > colpi * 6 / 10);                           // le altre le hanno prese di spigolo, e scivolano fuori
}

TEST_CASE("passo: la corsa ha un via, un arrivo e un vincitore") {
    const Allestimento a = Allestimento::di_serie("pontiac_gto_1966"), b = Allestimento::di_serie("plymouth_belvedere_1958");
    {
        GaraPasso g(a, b, 0.75, {}, 208, true, 7), h(a, b, 0.75, {}, 208, true, 7);
        corri(g, 0.95), corri(h, 0.95);
        CHECK(g.mio().arrivo > 55);
        CHECK(g.suo().arrivo > g.mio().arrivo);
        CHECK(g.vinta());
        CHECK(g.mio().reazione > 0);
        CHECK_FALSE(g.mio().falsa);
        CHECK(g.mio().tornanti == static_cast<int>(g.giornata().tornanti.size()));
        CHECK(g.mio().barili_presi + g.mio().barili_schivati <= static_cast<int>(g.giornata().barili.size()));
        CHECK(g.mio().voli == 0);
        CHECK(g.guida().veicolo().stato().u < 15);           // ha frenato
        CHECK(g.mio().arrivo == h.mio().arrivo);             // stesso seme, stessa corsa
        CHECK(g.suo().arrivo == h.suo().arrivo);
    }
    {   // chi molla la frizione prima del via paga due secondi
        GaraPasso g(a, std::nullopt, 1, {}, 208, true, 7);
        for (int i = 0; i < 30; ++i) g.avanza(1.0 / 60, {}, false);
        g.avanza(1.0 / 60, g.da_sola(0.9), true);
        corri(g, 0.9);
        CHECK(g.mio().falsa);
        CHECK(g.mio().tempo() == doctest::Approx(g.mio().arrivo + 2));
    }
    {   // chi finisce di sotto torna su, e ci mette del suo
        GaraPasso g(a, std::nullopt, 1, {}, 208, true, 7), sana(a, std::nullopt, 1, {}, 208, true, 7);
        corri(sana, 0.9);
        corri(g, 0.9, 30);
        g.soccorso();
        const float prima = g.guida().posizione();
        corri(g, 0.9);
        CHECK(g.mio().soccorsi == 1);
        CHECK(g.guida().posizione() > prima);
        CHECK(g.mio().arrivo > sana.mio().arrivo + 2);
    }
    {   // da soli si batte la Stradale, se si sa quanto ci mette
        GaraPasso g(a, std::nullopt, 1, {}, 208, false, 7);
        corri(g, 0.95);
        CHECK_FALSE(g.vinta());
        TempoMonte t;
        t.tempo = g.mio().arrivo + 1, g.stradale(t);
        CHECK(g.vinta());
        t.tempo = g.mio().arrivo - 1, g.stradale(t);
        CHECK_FALSE(g.vinta());
    }
}

TEST_CASE("collina: mezzo miglio, un dosso vero a cinquecento metri e una curva dopo") {
    const auto q = Collina::leggi(DATI + "/luoghi");
    const auto& g = q.giornata;
    CHECK(g.arrivo - g.partenza == doctest::Approx(805).epsilon(0.002));
    CHECK(q.dosso - g.partenza == doctest::Approx(500).epsilon(0.01));
    CHECK(g.tornanti.empty());
    CHECK(g.barili.empty());
    float cima = 0, colma = 0;                               // il punto più alto, e la curvatura più forte
    for (float s = g.partenza; s < g.arrivo; s += 1) cima = g.strada.in(s).p.z > g.strada.in(cima).p.z ? s : cima, colma = std::min(colma, g.strada.gobba(s));
    CHECK(std::abs(cima - q.dosso) < 12);
    const double stacco = std::sqrt(9.80665 / static_cast<double>(-colma)) * 3.6;   // km/h: oltre, le ruote non seguono la strada
    CHECK(stacco > 110);
    CHECK(stacco < 125);
    const Collina c(q);
    CHECK(c.dosso() == q.dosso);
    for (float s = g.partenza; s < g.arrivo; s += 3) for (const float d : {-3.0f, 0.0f, 3.0f}) {
        CAPTURE(s);
        const V3 p = g.strada.punto_a(s, d);
        const auto r = c.rilievo().in(p.x, p.y);
        CHECK(std::abs(r.z - p.z) < 0.05f);                  // si guida sulla strada che si vede
        CHECK(std::abs(r.d - d) < 0.35f);
    }
}

TEST_CASE("collina: si dipinge identica due volte, da ogni vista, anche mentre si vola") {
    for (const float da : {80.0f, 480.0f, 640.0f}) {
        Guida g("pontiac_gto_1966", "", Collina::NOME, da, 38, "plymouth_belvedere_1958", 14);
        REQUIRE(g.collina());
        Tela a, b;
        for (int i = 0; i < 135; ++i) {
            g.avanza(1.0 / 60, g.pilota_automatico(38));
            if (i % 45) continue;
            for (const auto v : {Inquadratura::inseguimento, Inquadratura::abitacolo, Inquadratura::fianco}) {
                CAPTURE(da); CAPTURE(i);
                g.inquadra(v), g.disegna(a), g.disegna(b);
                CHECK(uguali(a, b));
                if (v == Inquadratura::abitacolo) continue;
                for (int y = 0; y < ALTEZZA_TELA; y += 3) for (int x = 0; x < LARGHEZZA_TELA; x += 3) if (a.at(x, y) == 0) { CAPTURE(x); CAPTURE(y); FAIL_CHECK("un buco nel quadro"); y = ALTEZZA_TELA; break; }
            }
        }
    }
}

TEST_CASE("collina: sotto i centodieci si resta a terra, sopra si vola, e l'ombra non vola") {
    const auto passa = [](double kmh) {
        struct { double secondi = 0, alto = 0; bool dritta = true; } q;
        Guida g("ford_mustang_fastback_1965", "", Collina::NOME, 470, kmh / 3.6);
        Mezzo& m = g.mia();
        while (m.posto.s < 640) {
            g.avanza(1.0 / 60, g.pilota_automatico(kmh / 3.6));
            const double su = static_cast<double>(m.stacco());
            q.secondi += su > 0.01 ? 1.0 / 60 : 0, q.alto = std::max(q.alto, su), q.dritta = q.dritta && std::abs(m.posto.d) < 5.5f;
        }
        return q;
    };
    const auto piano = passa(95), forte = passa(150), matto = passa(165);
    CHECK(piano.secondi < 0.05);
    CHECK(forte.secondi > 0.15);
    CHECK(matto.secondi > forte.secondi);
    CHECK(matto.alto > forte.alto);
    CHECK(matto.alto < 2.5);                                 // un salto, non un lancio
    CHECK(forte.dritta);
}

TEST_CASE("collina: chi ha più coraggio passa più forte sul dosso, e tutti arrivano in fondo") {
    const auto q = Collina::leggi(DATI + "/luoghi");
    for (const char* id : {"ford_mustang_fastback_1965", "dodge_charger_daytona_1969", "ford_v8_tudor_1932", "chrysler_imperial_1961"}) {
        CAPTURE(id);
        const Allestimento a = Allestimento::di_serie(id);
        const TempoMonte forte = cronometra(a, q.giornata, 1.0, 0, 0.25, -2.05f, q.dosso), piano = cronometra(a, q.giornata, 0.7, 0, 0.25, -2.05f, q.dosso);
        CHECK(forte.usciti == 0);
        CHECK(piano.usciti == 0);
        CHECK(forte.tempo > 20);
        CHECK(piano.tempo < 60);
        CHECK(forte.tempo <= piano.tempo + 0.05);
        CHECK(forte.dosso_kmh >= piano.dosso_kmh - 0.5);
    }
}

TEST_CASE("collina: la corsa ha un via, un volo, un arrivo e un vincitore") {
    const Allestimento a = Allestimento::di_serie("shelby_gt500_1969"), b = Allestimento::di_serie("chevrolet_styleline_1949");
    GaraPasso g(a, b, 0.75, {}, GaraPasso::COLLINA, true, 7), h(a, b, 0.75, {}, GaraPasso::COLLINA, true, 7);
    REQUIRE(g.collina());
    corri(g, 1.0), corri(h, 1.0);
    CHECK(g.vinta());
    CHECK(g.mio().arrivo == h.mio().arrivo);
    CHECK(g.mio().dosso_kmh > 125);
    CHECK(g.mio().volo_m > 1.5);
    CHECK(g.mio().volo_s > 0);
    CHECK(g.mio().botta > 1);
    CHECK(g.mio().voli == 0);
    CHECK(g.suo().dosso_kmh < g.mio().dosso_kmh);
    CHECK(g.suo().volo_m == 0);
    CHECK(g.guida().veicolo().stato().u < 15);
}

TEST_CASE("acquedotto: milleottocento metri, quattro arcate, due varchi, e ogni giorno è diverso") {
    std::set<std::pair<int, int>> limiti;
    std::set<std::size_t> pozze;
    for (const int codice : {0, 31, 106, 208, 555, 777, 999}) {
        CAPTURE(codice);
        const auto q = Acquedotto::leggi(Acquedotto::nome_di(codice), DATI + "/luoghi");
        const auto& g = q.giornata;
        CHECK(g.codice == codice);
        CHECK(g.arrivo - g.partenza == doctest::Approx(1800).epsilon(0.002));
        CHECK(q.sottopassi.size() == 4);
        CHECK(g.barili.size() == 5);
        CHECK(g.tornanti.empty());
        REQUIRE(g.varchi.size() == 2);
        for (const auto& v : g.varchi) CHECK((v.kmh >= 80 && v.kmh <= 110 && v.s > g.partenza + 200 && v.s < g.arrivo - 200));
        CHECK(!g.pozze.empty());
        limiti.insert({g.varchi[0].kmh, g.varchi[1].kmh}), pozze.insert(g.pozze.size());
        for (const auto& p : g.pozze) {                      // l'acqua è sotto un'arcata, e tiene meno
            CHECK(std::any_of(q.sottopassi.begin(), q.sottopassi.end(), [&](float s) { return std::abs(s - p.s) < 25; }));
            CHECK(g.bagnato(p.s, 0) > 0.8f);
            CHECK(g.tiene(p.s, 0) < 0.75f);
        }
        CHECK(g.tiene(g.partenza + 40, 0) == doctest::Approx(1));
        CHECK(g.tiene(g.partenza + 40, 9) < 1);
        const Acquedotto a(q);
        const auto pilastri = a.ostacoli();
        CHECK(pilastri.size() >= 8);
        for (const auto& o : pilastri) CHECK(std::abs(o.d) - o.raggio > Acquedotto::LINEA);   // la strada passa libera sotto ogni arcata
    }
    CHECK(limiti.size() >= 4);
    CHECK(pozze.size() >= 2);
    CHECK_THROWS(Acquedotto::leggi("acquedotto_", DATI + "/luoghi"));
}

TEST_CASE("acquedotto: si dipinge identico due volte, da ogni vista, anche sotto le arcate") {
    for (const float da : {80.0f, 345.0f, 600.0f, 1385.0f}) {
        Guida g("pontiac_gto_1966", "", Acquedotto::nome_di(208), da, 22, "plymouth_belvedere_1958", 14);
        REQUIRE(g.acquedotto());
        Tela a, b;
        for (int i = 0; i < 135; ++i) {
            g.avanza(1.0 / 60, g.pilota_automatico(22));
            if (i % 45) continue;
            for (const auto v : {Inquadratura::inseguimento, Inquadratura::abitacolo, Inquadratura::fianco}) {
                CAPTURE(da); CAPTURE(i);
                g.inquadra(v), g.disegna(a), g.disegna(b);
                CHECK(uguali(a, b));
                if (v == Inquadratura::abitacolo) continue;
                for (int y = 0; y < ALTEZZA_TELA; y += 3) for (int x = 0; x < LARGHEZZA_TELA; x += 3) if (a.at(x, y) == 0) { CAPTURE(x); CAPTURE(y); FAIL_CHECK("un buco nel quadro"); y = ALTEZZA_TELA; break; }
            }
        }
    }
}

TEST_CASE("acquedotto: ai varchi si paga, e solo sopra il limite") {
    CHECK(FoglioPasso::multa_per(80, 80) == 0);
    CHECK(FoglioPasso::multa_per(79, 80) == 0);
    CHECK(FoglioPasso::multa_per(81, 80) == doctest::Approx(3.1));
    CHECK(FoglioPasso::multa_per(130, 80) == doctest::Approx(8));
    FoglioPasso f;
    f.arrivo = 60, f.multa = {3.5, 0};
    CHECK(f.tempo() == doctest::Approx(63.5));
    f.falsa = true;
    CHECK(f.tempo() == doctest::Approx(65.5));
    // chi non alza il piede prima del varco la multa la prende davvero
    GaraPasso g(Allestimento::di_serie("dodge_charger_daytona_1969"), std::nullopt, 1, {}, GaraPasso::ACQUEDOTTO + 208, true, 7);
    const auto& v = g.giornata().varchi[0];
    for (int i = 0; i < 60 * 150 && !g.finita(); ++i) {
        auto k = g.da_sola(1);
        const float s = g.guida().mia().posto.s;
        if (g.guida().mia().in_linea || (s > v.s - 110 && s < v.s)) k.gas = 1, k.freno = 0;
        g.avanza(1.0 / 60, k, false);
    }
    CHECK(g.mio().varco_kmh[0] > v.kmh);
    CHECK(g.mio().multa[0] == doctest::Approx(FoglioPasso::multa_per(g.mio().varco_kmh[0], v.kmh)));
    CHECK(g.mio().multa[1] == 0);
    CHECK(g.mio().tempo() == doctest::Approx(g.mio().arrivo + g.mio().multa[0] + (g.mio().falsa ? FoglioPasso::PENALE : 0)));
}

TEST_CASE("acquedotto: tutti arrivano in fondo, dentro i limiti, e chi ha più mano ci mette meno") {
    const auto g = Acquedotto::leggi(Acquedotto::nome_di(208), DATI + "/luoghi").giornata;
    for (const char* id : {"ford_mustang_fastback_1965", "dodge_charger_daytona_1969", "ford_v8_tudor_1932", "chrysler_imperial_1961"}) {
        CAPTURE(id);
        const Allestimento a = Allestimento::di_serie(id);
        const TempoMonte forte = cronometra(a, g, 1.0, 0, 0.25, -2.3f), piano = cronometra(a, g, 0.7, 0, 0.25, -2.3f);
        CHECK(forte.usciti == 0);
        CHECK(piano.usciti == 0);
        CHECK(forte.tempo > 50);
        CHECK(piano.tempo < 100);
        CHECK(forte.tempo < piano.tempo);
        for (std::size_t i = 0; i < 2; ++i) CHECK((forte.varco_kmh[i] > 20 && forte.varco_kmh[i] <= g.varchi[i].kmh));
    }
}

TEST_CASE("garage: all'Acquedotto si corre, si passano i varchi e i conti restano") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    Garage g(p);
    Tela a, b;
    for (int i = 0; i < 3; ++i) g.premi(T::destra);
    g.premi(T::conferma), g.premi(T::giu), g.premi(T::giu), g.premi(T::conferma);
    REQUIRE(g.stanza() == Garage::Stanza::acquedotto);
    g.sfida("milo"), g.assesta(), g.disegna(a), g.disegna(b);
    CHECK(uguali(a, b));
    g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::lassu);
    const auto gara = g.corsa_lassu();
    REQUIRE(gara->acquedotto());
    corri(*gara, 0.95);
    g.risultato(*gara);
    CHECK(g.stanza() == Garage::Stanza::acquedotto);
    g.disegna(a);
    CHECK(p.giorno == 2);
    CHECK(p.diario.di("", "acquedotto_corse") == 1);
    CHECK(p.diario.di("", "acquedotto_gare") == 1);
    CHECK(p.diario.di("", "passo_corse") == 0);
    CHECK(p.diario.di("", gara->vinta() ? "acquedotto_vinte:milo" : "acquedotto_perse:milo") == 1);
    CHECK(p.diario.di("", "acquedotto_min") == doctest::Approx(gara->mio().tempo()));
    CHECK(p.diario.di("", "acquedotto_varchi") + p.diario.di("", "acquedotto_multe") == 2);
    CHECK(p.diario.di("", "acquedotto_bagnato_max") == doctest::Approx(gara->mio().bagnato_kmh));
    CHECK(p.cassa == economia().cassa + (gara->vinta() ? g.sfidante()->colletta("acquedotto") : economia().presenza));
}

TEST_CASE("alto: ogni notte barili, ghiaccio e limite diversi, e accanto a ogni lastra resta la strada") {
    std::set<int> limiti;
    std::set<std::size_t> lastre;
    for (const int codice : {0, 31, 106, 208, 511, 555, 777, 999}) for (const bool est : {true, false}) {
        CAPTURE(codice); CAPTURE(est);
        const auto g = PassoAlto::giornata_di(PassoAlto::nome_di(codice, est), DATI + "/luoghi");
        CHECK(g.codice == codice);
        CHECK(g.salita == est);
        CHECK(g.arrivo - g.partenza == doctest::Approx(1550).epsilon(0.002));
        CHECK(g.varchi.empty());
        CHECK((g.barili.size() >= 3 && g.pozze.size() >= 2 && g.pozze.size() <= 4));
        CHECK((g.usura >= 6 && g.usura <= 10));
        CHECK((g.aria > 0.7f && g.aria < 0.8f && g.gradi < 0));
        limiti.insert(g.usura), lastre.insert(g.pozze.size());
        for (const auto& p : g.pozze) {
            CHECK((p.s - p.mezza > g.partenza && p.s + p.mezza < g.arrivo));
            CHECK(g.tiene(p.s, p.d) < 0.75f);                // sul ghiaccio si scivola
            CHECK(std::max(3.45f + p.d - p.larga, 3.45f - p.d - p.larga) > 2.2f);   // di fianco un'auto ci passa
            for (const auto& b : g.barili) CHECK(std::abs(b.s - p.s) > p.mezza);
        }
        CHECK(g.tiene(g.partenza + 5, 0) == doctest::Approx(1));
    }
    CHECK(limiti.size() >= 4);
    CHECK(lastre.size() >= 2);
    for (const char* no : {"passoalto_", "passoalto_208", "passoalto_208_nord"}) CHECK_THROWS(PassoAlto::giornata_di(no, DATI + "/luoghi"));
}

TEST_CASE("alto: si dipinge identico due volte, da ogni vista, nei due versi, e i fari rischiarano davvero") {
    for (const bool est : {true, false}) for (const float da : {250.0f, 700.0f, 1090.0f, 1650.0f}) {
        Guida g("pontiac_gto_1966", "", PassoAlto::nome_di(208, est), da, 14, "plymouth_belvedere_1958", 14);
        REQUIRE(g.passo_alto());
        Tela a, b;
        for (int i = 0; i < 91; ++i) {
            g.avanza(1.0 / 60, g.pilota_automatico(14));
            if (i % 45) continue;
            for (const auto v : {Inquadratura::inseguimento, Inquadratura::abitacolo, Inquadratura::fianco}) {
                CAPTURE(est); CAPTURE(da); CAPTURE(i);
                g.inquadra(v), g.disegna(a), g.disegna(b);
                CHECK(uguali(a, b));
                if (v == Inquadratura::abitacolo) continue;
                for (int y = 0; y < ALTEZZA_TELA; y += 3) for (int x = 0; x < LARGHEZZA_TELA; x += 3) if (a.at(x, y) == 0) { CAPTURE(x); CAPTURE(y); FAIL_CHECK("un buco nel quadro"); y = ALTEZZA_TELA; break; }
            }
        }
    }
    // un punto della strada, lontano dai lampioni: buio finché nessuno lo illumina, chiaro davanti a un'auto, buio di nuovo alle sue spalle
    PassoAlto p(PassoAlto::giornata_di(PassoAlto::nome_di(208, true), DATI + "/luoghi"));
    const auto a_s = [&](float m) { return p.giornata().strada.punto_a(m, 0); };
    float s = 0;
    for (float q = p.giornata().partenza + 120; q < p.giornata().arrivo - 120 && s == 0; q += 5)
        if (p.chiaro(a_s(q)) == 0 && p.chiaro(a_s(q + 14)) == 0 && p.chiaro(a_s(q - 14)) == 0) s = q;
    REQUIRE(s > 0);
    const V3 q = a_s(s), poi = a_s(s + 6);
    p.fari(std::vector<Luogo::Faro>{{V3{q.x, q.y, q.z + 0.7f}, std::atan2(poi.y - q.y, poi.x - q.x), 0}});
    CHECK(p.chiaro(a_s(s + 14)) >= 2);
    CHECK(p.chiaro(a_s(s - 14)) == 0);
    p.fari({});
    CHECK(p.chiaro(a_s(s + 14)) == 0);
}

TEST_CASE("alto: lassù manca l'aria, e il gommista fa pagare chi consuma troppo") {
    const Scheda mare = Allestimento::di_serie("pontiac_gto_1966").scheda, su = in_quota(mare, 0.76);
    CHECK(su.telaio.massa == mare.telaio.massa);
    // la stessa auto, sei secondi a tavoletta in terza e in piano: in quota prende meno velocità
    const auto lancia = [](const Scheda& s) {
        Veicolo v(s);
        v.lancia(15, 3);
        Comandi k;
        k.gas = 1, k.marcia = 3;
        for (int i = 0; i < 240 * 6; ++i) v.passo(k);
        return v.stato().u;
    };
    CHECK(lancia(su) < lancia(mare) - 2);
    CHECK(FoglioPasso::usura_di(1, 1500) == doctest::Approx(FoglioPasso::PUNTI_MJ));
    CHECK(FoglioPasso::usura_di(1, 3000) == doctest::Approx(FoglioPasso::PUNTI_MJ / 2));   // a parità di fatica, un'auto pesante consuma meno del suo battistrada
    CHECK(FoglioPasso::pena_gomme(6, 6) == 0);
    CHECK(FoglioPasso::pena_gomme(7, 6) == doctest::Approx(5));
    CHECK(FoglioPasso::pena_gomme(50, 0) == 0);              // dove nessuno le misura
    FoglioPasso f;
    f.arrivo = 80, f.pena_urti = 2 * FoglioPasso::PENA_URTO, f.pena_usura = 3.5;
    CHECK(f.tempo() == doctest::Approx(87.5));
    f.falsa = true;
    CHECK(f.tempo() == doctest::Approx(89.5));
}

TEST_CASE("alto: tutti arrivano in fondo nei due versi senza finire di sotto, e il coraggio paga") {
    for (const bool est : {true, false}) {
        const auto g = PassoAlto::giornata_di(PassoAlto::nome_di(208, est), DATI + "/luoghi");
        for (const char* id : {"ford_mustang_fastback_1965", "dodge_charger_daytona_1969", "ford_v8_tudor_1932", "chrysler_imperial_1961"}) {
            CAPTURE(id); CAPTURE(est);
            const Allestimento a = Allestimento::di_serie(id);
            const TempoMonte forte = cronometra(a, g, 0.92, 0, 0.25, 0), piano = cronometra(a, g, 0.7, 0, 0.25, 0);
            CHECK(forte.usciti == 0);
            CHECK(piano.usciti == 0);
            CHECK((forte.tempo > 60 && forte.tempo < piano.tempo && piano.tempo < 115));
            CHECK(forte.usura > piano.usura);
            CHECK(piano.usura < g.usura);
        }
    }
}

TEST_CASE("alto: un urto contro il riparo costa due secondi, e le gomme fumanti si pagano") {
    GaraPasso g(Allestimento::di_serie("pontiac_gto_1966"), std::nullopt, 1, {}, GaraPasso::ALTO + 208, true, 7);
    REQUIRE(g.alto());
    for (int i = 0; i < 60 * 150 && !g.finita(); ++i) {
        auto k = g.da_sola(0.9);
        const float s = g.guida().mia().posto.s;
        if (g.guida().mia().in_linea) k.gas = 1, k.freno = 0;
        else if (s > g.giornata().partenza + 60 && s < g.giornata().partenza + 140) k.sterzo = 0.5;   // contro il bordo
        g.avanza(1.0 / 60, k, false);
    }
    const auto& f = g.mio();
    REQUIRE(f.arrivo > 0);
    CHECK(f.urti > 0);
    CHECK_FALSE(f.pulita);
    CHECK(f.pena_urti == doctest::Approx(f.urti * FoglioPasso::PENA_URTO));
    CHECK(f.usura > 0);
    CHECK(f.pena_usura == doctest::Approx(FoglioPasso::pena_gomme(f.usura, g.giornata().usura)));
    CHECK(f.tempo() == doctest::Approx(f.arrivo + f.pena_urti + f.pena_usura + (f.falsa ? FoglioPasso::PENALE : 0)));
}

TEST_CASE("garage: sul Passo Alto si sceglie il verso, si corre e i conti restano") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    Garage g(p);
    Tela a, b;
    for (int i = 0; i < 3; ++i) g.premi(T::destra);
    g.premi(T::conferma), g.premi(T::giu), g.premi(T::giu), g.premi(T::giu), g.premi(T::conferma);
    REQUIRE(g.stanza() == Garage::Stanza::alto);
    g.sfida("milo"), g.assesta(), g.disegna(a), g.disegna(b);
    CHECK(uguali(a, b));
    g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::lassu);
    const auto gara = g.corsa_lassu();
    REQUIRE(gara->alto());
    corri(*gara, 0.92);
    g.risultato(*gara);
    CHECK(g.stanza() == Garage::Stanza::alto);
    g.disegna(a);
    const auto di = [&](const char* k) { return p.diario.di("", k); };
    const auto& f = gara->mio();
    const auto& c = gara->giornata();
    REQUIRE(f.arrivo > 0);
    CHECK(p.giorno == 2);
    CHECK(di("alto_corse") == 1);
    CHECK(di("alto_gare") == 1);
    CHECK(di("passo_corse") == 0);
    CHECK(di("alto_est") + di("alto_ovest") == 1);
    CHECK(di(gara->vinta() ? "alto_vinte:milo" : "alto_perse:milo") == 1);
    CHECK(di("alto_min") == doctest::Approx(f.tempo()));
    CHECK(di("alto_limite") + di("alto_sforate") == 1);
    CHECK(di("alto_usura_min") == doctest::Approx(f.usura));
    CHECK(di("alto_lastre") + di("alto_lastre_schivate") == static_cast<double>(c.pozze.size()));
    CHECK(di("alto_urti") == f.urti);
    CHECK(p.cassa == economia().cassa + (gara->vinta() ? g.sfidante()->colletta("alto") : economia().presenza));
}

TEST_CASE("garage: sulla Collina si corre, si vola e i conti restano") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    Garage g(p);
    Tela a, b;
    for (int i = 0; i < 3; ++i) g.premi(T::destra);
    g.premi(T::conferma), g.premi(T::giu), g.premi(T::conferma);
    REQUIRE(g.stanza() == Garage::Stanza::collina);
    g.sfida("vega"), g.assesta(), g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.sfida("milo"), g.assesta(), g.disegna(a), g.disegna(b);
    CHECK(uguali(a, b));
    g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::lassu);
    const auto gara = g.corsa_lassu();
    REQUIRE(gara->collina());
    corri(*gara, 0.95);
    g.risultato(*gara);
    CHECK(g.stanza() == Garage::Stanza::collina);
    CHECK(p.giorno == 2);
    CHECK(p.diario.di("", "collina_corse") == 1);
    CHECK(p.diario.di("", "collina_gare") == 1);
    CHECK(p.diario.di("", "passo_corse") == 0);
    CHECK(p.diario.di("", gara->vinta() ? "collina_vinte:milo" : "collina_perse:milo") == 1);
    CHECK(p.diario.di("", "collina_min") == doctest::Approx(gara->mio().tempo()));
    CHECK(p.diario.di("", "collina_dosso_max") == doctest::Approx(gara->mio().dosso_kmh));
    CHECK(p.diario.di("", "collina_salti") + p.diario.di("", "collina_a_terra") == 1);
    CHECK(p.cassa == economia().cassa + (gara->vinta() ? g.sfidante()->colletta("collina") : economia().presenza));
    g.disegna(b);
    CHECK(!uguali(a, b));
}

TEST_CASE("garage: la telemetria del Passo si confronta con la stessa strada, non con un'altra") {
    const auto traccia = [](const std::string& titolo, double tempo, float kmh) {
        Traccia x;
        x.titolo = titolo, x.modello = "ford_mustang_fastback_1965", x.giorno = 3, x.tempo = tempo;
        for (int i = 0; i <= 700; ++i) {
            Campione c{};
            c.t = static_cast<float>(i) * 0.1f, c.metri = 230 + static_cast<float>(i) * 1.9f, c.kmh = kmh, c.giri = 3000, c.acqua = 85, c.freni = 60;
            x.punti.push_back(c);
        }
        return x;
    };
    const auto pagina = [&](const std::string& altra, double tempo) {
        Partita p = Partita::nuova();
        p.tracce.metti(traccia(altra, tempo, 90)), p.tracce.metti(traccia("PASSO 208 SU CONTRO MILO", 80.17, 60));
        Garage g(p);
        g.sfoglia(3, 0), g.assesta();
        Tela t;
        g.disegna(t);
        std::vector<std::uint8_t> grafico;                   // solo i grafici: a sinistra i titoli cambiano comunque
        for (int y = 90; y < 500; ++y) for (int x = 300; x < LARGHEZZA_TELA; ++x) grafico.push_back(t.at(x, y));
        return grafico;
    };
    const auto da_sola = pagina("PASSO 209 SU", 70);         // un'altra strada
    CHECK(pagina("PASSO 208 GIÙ", 70) == da_sola);           // la stessa, ma in discesa
    CHECK(pagina("LITORANEA", 70) == da_sola);
    CHECK(pagina("PASSO 208 SU", 0) == da_sola);             // chi si è ritirato non fa testo
    CHECK(pagina("PASSO 208 SU", 70) != da_sola);
}

TEST_CASE("garage: sul Passo si sceglie il verso, si corre e si legge il foglio dei tempi") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    Garage g(p);
    Tela a, b;
    for (int i = 0; i < 3; ++i) g.premi(T::destra);
    g.premi(T::conferma), g.premi(T::conferma);              // SALITE, e poi la prima voce della nuvoletta
    REQUIRE(g.stanza() == Garage::Stanza::passo);
    g.assesta(), g.disegna(a), g.disegna(b);
    CHECK(uguali(a, b));
    g.premi(T::gira_a_destra), g.assesta(), g.disegna(b);
    CHECK(!uguali(a, b));                                    // la discesa è un'altra strada
    g.sfida("vega"), g.assesta(), g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::resta);              // prima ne vanno battuti sei
    g.sfida("milo"), g.assesta(), g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::lassu);
    const auto gara = g.corsa_lassu();
    CHECK_FALSE(gara->giornata().salita);
    corri(*gara, 0.9);
    g.risultato(*gara);
    REQUIRE(gara->mio().arrivo > 0);
    CHECK(p.giorno == 2);
    CHECK(p.diario.di("", "passo_corse") == 1);
    CHECK(p.diario.di("", "passo_gare") == 1);
    CHECK(p.diario.di("", "passo_discese") == 1);
    CHECK(p.diario.di("", "passo_salite") == 0);
    CHECK(p.diario.di("", gara->vinta() ? "passo_vinte:milo" : "passo_perse:milo") == 1);
    CHECK(p.diario.quanto("passo_codice:*") == 1);
    CHECK(p.diario.di("", "passo_giu_min") == doctest::Approx(gara->mio().tempo()));
    CHECK(p.diario.di("", "tornanti") == gara->mio().tornanti);
    CHECK(p.cassa == economia().cassa + (gara->vinta() ? g.sfidante()->colletta("passo") : economia().presenza));
    CHECK(p.battuti.empty());                                // la pista è un'altra classifica
    g.disegna(b);
    g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::resta);
    // da soli non passa il giorno; ritirarsi prima del via non conta
    g.sfida("cronometro"), g.assesta(), g.premi(T::conferma);
    REQUIRE(g.uscita() == Garage::Uscita::lassu);
    const auto mancata = g.corsa_lassu();
    mancata->avanza(0.5, {}, false), g.risultato(*mancata);
    CHECK(p.diario.di("", "passo_corse") == 1);
    CHECK(p.giorno == 2);
    // la Litoranea sta nella nuvoletta di STRADA, da soli o in due
    g.vai(Garage::Stanza::piazzale), g.premi(T::destra), g.premi(T::conferma), g.disegna(a);
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::da_solo);
    g.premi(T::conferma), g.premi(T::giu), g.premi(T::conferma);
    CHECK(g.uscita() == Garage::Uscita::con_rivale);
}

TEST_CASE("officina: tarature, condizioni e ricambi") {
    const Partita p = tutte();
    const FoglioCose cose = FoglioCose::carica(DATI + "/sprite/officina/cose");
    for (const Esemplare& e : p.rimessa) {
        CAPTURE(e.tipo->id);
        const Catalogo& c = e.tipo->catalogo;
        const Montaggio serie = c.di_serie();
        CHECK(c.persa(serie) < 0.03);                            // esce dalla fabbrica quasi a punto
        const auto cv = [&](const Montaggio& m) { return Motore(e.scheda(m).motore).potenza_massima(); };
        // con il motore cambiato la messa a punto si sposta, e rifarla rende
        Montaggio m = serie;
        for (const char* q : {"aspirazione", "camme", "testate", "scarico"}) { const auto i = static_cast<std::size_t>(c.trova(q)); c.monta(m, i, static_cast<int>(c.pezzi[i].scelte.size()) - 1); }
        const double prima = cv(m);
        CHECK(c.persa(m) > 0.02);
        c.a_punto(m);
        CHECK(c.persa(m) < 0.01);
        CHECK(cv(m) > prima * 1.015);
        for (const Taratura& t : c.tarature) {
            CAPTURE(t.id);
            CHECK(t.scatti() >= 2);
            CHECK(t.di_serie() >= 0);
            CHECK(t.di_serie() < t.scatti());
            CHECK(t.valore(t.scatti() - 1) == doctest::Approx(t.a));
            CHECK((!t.curve.empty() || !t.cambia.empty()));
            CHECK(cose.ha("icona_" + t.icona));
        }
        // ogni condizione si può soddisfare, e quando non lo è più il pezzo torna di serie
        for (std::size_t i = 0; i < c.pezzi.size(); ++i) {
            CHECK(cose.ha("icona_" + c.pezzi[i].icona));
            for (std::size_t k = 1; k < c.pezzi[i].scelte.size(); ++k)
                for (const Condizione& q : c.pezzi[i].scelte[k].vuole) {
                    const int j = c.trova(q.pezzo);
                    REQUIRE(j >= 0);
                    for (const auto& s : q.scelte) CHECK(c.pezzi[static_cast<std::size_t>(j)].trova(s) >= 0);
                    Montaggio x = serie;
                    c.monta(x, static_cast<std::size_t>(j), c.pezzi[static_cast<std::size_t>(j)].trova(q.scelte.front()));
                    if (!c.va_bene(c.pezzi[i].scelte[k].vuole, x)) continue;
                    c.monta(x, i, static_cast<int>(k));
                    for (std::size_t z = 0; z < c.pezzi[static_cast<std::size_t>(j)].scelte.size(); ++z) {
                        if (!c.va_bene(c.pezzi[static_cast<std::size_t>(j)].scelte[z].vuole, x)) continue;
                        Montaggio y = x;
                        const auto via = c.monta(y, static_cast<std::size_t>(j), static_cast<int>(z));
                        CHECK((y[i] == static_cast<int>(k)) == via.empty());
                        for (std::size_t w = 0; w < c.pezzi.size(); ++w) CHECK(c.va_bene(c.pezzi[w].scelte[static_cast<std::size_t>(y[w])].vuole, y));
                    }
                }
        }
        // i ricambi: nuovi non cambiano niente, finiti si sentono ma l'auto va
        Montaggio logora = serie;
        for (std::size_t i = 0; i < c.ricambi.size(); ++i) {
            CAPTURE(c.ricambi[i].id);
            CHECK(cose.ha("icona_" + c.ricambi[i].icona));
            CHECK(!c.ricambi[i].cambia.empty());
            CHECK(c.ricambi[i].prezzo > 0);
            logora.usura[i] = 1;
        }
        sana(e.scheda(logora), false);
        CHECK(cv(logora) < cv(serie) * 0.95);
        CHECK(cv(logora) > cv(serie) * 0.75);
        CHECK(prova_frenata(e.scheda(logora)) > prova_frenata(e.scheda(serie)) * 1.02);
    }
}

TEST_CASE("officina: i testi stanno nel riquadro, in tutte le auto") {
    const Partita p = tutte();
    const Carattere largo = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt").doppio();
    const auto sta = [&](const std::string& s) { CAPTURE(s); CHECK(!s.empty()); CHECK(a_capo(largo, s, LARGHEZZA_TELA - 68).size() <= 2); };
    for (const Esemplare& e : p.rimessa) {
        CAPTURE(e.tipo->id);
        const Catalogo& c = e.tipo->catalogo;
        std::set<std::string> frasi;
        for (const Pezzo& q : c.pezzi) for (const Scelta& s : q.scelte) { sta(s.testo); CAPTURE(s.nome); CHECK(frasi.insert(s.testo).second); }
        for (const Stile& q : c.stili) for (const auto& s : q.scelte) sta(s.testo);
        for (const Taratura& q : c.tarature) sta(q.testo);
        for (const Ricambio& q : c.ricambi) sta(q.testo);
        sta(c.messa_a_punto.testo);
    }
}

TEST_CASE("officina: ogni voce si guarda, si compra e resta") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    p.cassa = 100000;
    Garage g(p);
    Tela a;
    g.vai(Garage::Stanza::officina);
    REQUIRE(g.quante_voci() > 40);
    for (int i = 0; i < g.quante_voci(); ++i) {   // un giro completo con le frecce torna da dove si era partiti
        g.disegna(a);
        g.premi(T::destra);
    }
    CHECK(g.voce() == 0);
    const Catalogo& c = p.attiva().tipo->catalogo;
    const auto pezzo = [&](const char* q) { return p.attiva().montati[static_cast<std::size_t>(c.trova(q))]; };
    g.scegli("frizione", 1), g.premi(T::conferma);
    CHECK(pezzo("frizione") == 1);
    g.scegli("cambio", 3), g.premi(T::conferma);                 // con l'automatico la frizione e la leva non servono più
    CHECK(pezzo("cambio") == 3);
    CHECK(pezzo("frizione") == 0);
    CHECK(g.avviso().find("FRIZIONE") != std::string::npos);
    g.scegli("leva", 1), g.premi(T::conferma);
    CHECK(pezzo("leva") == 0);                                   // manca il cambio che la vuole
    // le tarature non costano; la messa a punto sì, e le mette tutte sul loro punto
    const int cassa = p.cassa;
    g.scegli("anticipo", 0), g.premi(T::conferma);
    CHECK(p.cassa == cassa);
    CHECK(p.attiva().montati.tarature[static_cast<std::size_t>(c.trova_taratura("anticipo"))] == 0);
    CHECK(c.persa(p.attiva().montati) > 0.01);
    g.scegli("punto", 0), g.premi(T::conferma);
    CHECK(p.cassa == cassa - c.messa_a_punto.prezzo);
    CHECK(c.persa(p.attiva().montati) < 0.01);
    // le gomme nuove azzerano il consumo delle vecchie
    const auto gomme = static_cast<std::size_t>(c.trova_ricambio("gomme"));
    p.attiva().montati.usura[gomme] = 0.8;
    g.scegli("ricambio:gomme", 0), g.premi(T::conferma);
    CHECK(p.attiva().montati.usura[gomme] == 0);
    CHECK(p.diario.di("", "ricambi") == 1);
}

TEST_CASE("stile: si vede in tutte le viste e non cambia un numero") {
    const Partita p = tutte();
    const FoglioCose cose = FoglioCose::carica(DATI + "/sprite/officina/cose");
    const char* una = std::getenv("OCTANE_AUTO");
    for (const Esemplare& e : p.rimessa) {
        if (una && e.tipo->id != una) continue;                  // ctest ne lancia una per auto, insieme
        CAPTURE(e.tipo->id);
        const Catalogo& c = e.tipo->catalogo;
        CHECK(c.stili.size() >= 10);
        const auto fogli = tenuti(e.tipo->id);
        const auto foto = [&](const Esemplare& x, bool dentro) {
            Allestimento a = x.allestimento();
            Guida g(a, "litoranea", 300, 20);
            g.inquadra(dentro ? Inquadratura::abitacolo : Inquadratura::inseguimento);
            g.avanza(1.0 / 60, {});
            Tela t;
            g.disegna(t);
            return t;
        };
        const Tela fuori = foto(e, false), dentro = foto(e, true);
        const std::string scheda = e.chiave(e.montati);
        for (std::size_t i = 0; i < c.stili.size(); ++i) {
            CAPTURE(c.stili[i].id);
            CHECK(cose.ha("icona_" + c.stili[i].icona));
            CHECK(c.stili[i].scelte.size() >= 3);
            CHECK(c.stili[i].scelte.front().prezzo == 0);
            for (std::size_t k = 1; k < c.stili[i].scelte.size(); ++k) {
                const Stile::Scelta& s = c.stili[i].scelte[k];
                CAPTURE(s.nome);
                CHECK((s.prezzo > 0 || s.nome == "NIENTE"));    // togliere è gratis
                Esemplare x = e;
                x.stile[i] = static_cast<int>(k);
                CHECK(x.chiave(x.montati) == scheda);            // la fisica non se ne accorge
                if (!s.arredo.empty()) CHECK(!uguali(foto(x, true), dentro));
                else {   // fuori: di coda sulla strada, o almeno di fianco in garage
                    bool cambia = !uguali(foto(x, false), fuori);
                    if (!cambia) {
                        Partita q = Partita::nuova();
                        q.rimessa = {e}, q.scelta = 0;
                        Garage g(q);
                        Tela t1, t2;
                        g.vai(Garage::Stanza::officina), g.assesta(), g.disegna(t1);
                        q.rimessa[0].stile[i] = static_cast<int>(k);
                        Garage h(q);
                        h.vai(Garage::Stanza::officina), h.assesta(), h.disegna(t2);
                        cambia = !uguali_a_vista(t1, g.palette(), t2, h.palette());
                    }
                    CHECK(cambia);
                }
            }
        }
    }
}

// ---------------------------------------------------------------- l'usato

namespace {
std::string impronta_annuncio(const Annuncio& a) {   // tutto quello che deve restare fermo finché l'annuncio dura
    std::ostringstream o;
    o << a.chiave << '|' << a.chi->id << '|' << a.testo << '|' << a.storia << '|' << a.prezzo << '|' << a.minimo << '|' << a.esce << '|' << a.scade << '|' << a.auto_.colore << '|' << a.auto_.km << '|' << a.auto_.scalati << '|' << a.auto_.benzina;
    for (const double x : a.auto_.montati.usura) o << '|' << x;
    for (const int x : a.auto_.montati.pezzi) o << '|' << x;
    for (const Guasto& g : a.auto_.guasti) o << '|' << g.id << g.si_scopre;
    for (const Indizio& s : a.segni) o << '|' << s.testo;
    return o.str();
}
std::vector<double> impronta_scheda(const Scheda& s) {   // tutti i numeri che un difetto può toccare
    std::vector<double> v{s.motore.potenza, s.motore.omega_potenza, s.motore.coppia, s.motore.omega_coppia, s.motore.resa, s.motore.inerzia, s.motore.omega_minimo, s.motore.omega_massimo, s.motore.ritardo_gas,
        s.trasmissione.ponte, s.trasmissione.rendimento, s.trasmissione.tempo_cambiata, s.trasmissione.coppia_frizione, s.trasmissione.omega_stallo, s.trasmissione.moltiplicazione, s.trasmissione.precarico, s.trasmissione.rampa,
        s.telaio.massa, s.telaio.ripartizione, s.telaio.baricentro, s.gomme.aderenza, s.gomme.laterale, s.gomme.coda, s.gomme.rotolamento, s.gomme.rigidezza, s.gomme.deriva_picco, s.gomme.massa_ruota,
        s.freni.decelerazione, s.freni.ripartizione, s.freni.massa_ant, s.freni.massa_post, s.aero.cx, s.aero.cz_ant, s.aero.cz_post, s.sterzo.rapporto, s.sterzo.angolo_massimo,
        s.liquidi.acqua, s.liquidi.termostato, s.liquidi.ebollizione, s.liquidi.radiatore, s.liquidi.olio_minimo, s.liquidi.olio_valvola};
    for (const DatiAsse* a : {&s.ant, &s.post}) for (const double x : {a->molla, a->barra, a->smorz_compressione, a->smorz_estensione, a->corsa, a->sterzata_rollio, a->cedevolezza}) v.push_back(x);
    return v;
}
}  // namespace

TEST_CASE("usato: il giornale esce due volte la settimana ed è lo stesso ogni volta che lo si apre") {
    CHECK(primo_giorno(edizione(1)) == 1);
    CHECK(std::string(nome_giorno(1)) == "LUNEDÌ");
    for (int g = 1; g < 60; ++g) {
        const int e = edizione(g);
        CHECK(primo_giorno(e) <= g);
        CHECK(primo_giorno(e + 1) > g);
        const std::string n = nome_giorno(primo_giorno(e));
        CHECK((n == "LUNEDÌ" || n == "GIOVEDÌ"));
    }
    std::map<std::string, std::string> visti;
    std::map<std::string, std::pair<int, int>> durata;
    for (int g = 1; g <= 40; ++g) {
        const auto v = annunci(77, g);
        CHECK(v.size() >= 4);
        std::set<std::string> modelli;
        for (std::size_t i = 0; i < v.size(); ++i) {
            const Annuncio& a = v[i];
            CHECK(a.esce <= g);
            CHECK(a.scade >= g);
            if (i) CHECK(v[i - 1].esce >= a.esce);
            CHECK_MESSAGE(modelli.insert(a.auto_.tipo->id).second, "due " << a.auto_.tipo->id << " sul giornale del giorno " << g);
            const std::string s = impronta_annuncio(a);
            if (const auto [q, nuovo] = visti.emplace(a.chiave, s); !nuovo) CHECK(q->second == s);
            CHECK(chiesto_oggi(a, g) <= a.prezzo);
        }
    }
    CHECK(impronta_annuncio(annunci(77, 9)[0]) != impronta_annuncio(annunci(78, 9)[0]));
}

TEST_CASE("usato: ogni annuncio di ogni auto si può comporre, e i conti tornano") {
    std::set<std::string> attesi, visti;
    for (const std::string& id : Usato::modelli())
        for (const Proposta& p : Usato::di(id).proposte) attesi.insert(id + "/" + p.chi);
    CHECK(Usato::modelli().size() == modelli().size());   // chi si guida si compra e si vende
    int affari = 0, bidoni = 0, quanti = 0, guasti = 0;
    std::map<std::string, std::array<int, 2>> prezzi;
    for (std::uint64_t seme = 1; seme < 400 && visti.size() < attesi.size(); ++seme)
        for (int g = 1; g <= 60; g += 7)
            for (const Annuncio& a : annunci(seme, g)) {
                const Esemplare& e = a.auto_;
                visti.insert(e.tipo->id + "/" + a.chi->id), ++quanti;
                CHECK(a.minimo > 0);
                CHECK(a.minimo <= a.prezzo);
                CHECK(e.km >= 0);
                CHECK(e.benzina > 0);
                std::array<int, ZONE> per_zona{};
                for (const Indizio& s : a.segni) { ++per_zona[static_cast<std::size_t>(s.zona)]; CHECK(!s.spiega.empty()); }
                for (const int n : per_zona) { CHECK(n >= 2); CHECK(n <= 5); }
                for (const Guasto& x : e.guasti) {
                    ++guasti;
                    CHECK(!x.noto);
                    REQUIRE(Usato::di(e.tipo->id).trova(x.id));
                    CHECK(std::count_if(a.segni.begin(), a.segni.end(), [&](const Indizio& s) { return s.difetto == x.id; }) == 1);
                }
                const int vero = valore(e, true);
                CHECK(vero <= valore(e) + 5);
                Trattativa t = apri(a, a.esce, 0);                 // chi trova tutti i difetti e li mette sul tavolo
                for (int i = 0; i < static_cast<int>(a.segni.size()); ++i) if (!a.segni[static_cast<std::size_t>(i)].difetto.empty()) contesta(a, t, i);
                affari += t.minimo < 0.9 * vero, bidoni += a.prezzo > 1.1 * vero;
                auto& p = prezzi.try_emplace(e.tipo->id, std::array<int, 2>{1 << 30, 0}).first->second;
                p[0] = std::min(p[0], a.prezzo), p[1] = std::max(p[1], a.prezzo);
            }
    for (const auto& [id, p] : prezzi) MESSAGE(id << ": da $" << p[0] << " a $" << p[1] << ", fascia $" << Usato::di(id).fascia[0] << "-" << Usato::di(id).fascia[1]);
    MESSAGE(quanti << " annunci, " << guasti << " difetti, affari " << affari * 100 / quanti << "%, care " << bidoni * 100 / quanti << "%");
    CHECK(visti == attesi);
    CHECK(affari * 100 > quanti * 20);          // chi sa guardare fa un affare ogni tre o quattro auto
    CHECK(affari * 100 < quanti * 60);
    CHECK(bidoni * 100 > quanti * 45);          // chi paga quello che gli chiedono di solito ci rimette
    CHECK(bidoni * 100 < quanti * 90);
}

TEST_CASE("usato: ogni difetto peggiora l'auto, e ripararlo la rimette com'era") {
    for (const std::string& id : Usato::modelli()) {
        const Usato& u = Usato::di(id);
        const Esemplare sana = Esemplare::nuovo(id);
        for (const Difetto& d : u.difetti) {
            Esemplare e = sana;
            e.guasti.push_back({d.id, false, 1e9});
            CHECK_MESSAGE(e.chiave(e.montati) != sana.chiave(sana.montati), id << ": " << d.id << " non cambia la chiave");
            const Scheda s = e.scheda(e.montati);          // lancia se il campo non c'è
            const Scheda b = sana.scheda(sana.montati);
            if (!d.cambia.empty()) CHECK_MESSAGE(impronta_scheda(s) != impronta_scheda(b), id << ": " << d.id << " non cambia niente");
            CHECK(s.motore.potenza <= b.motore.potenza);
            CHECK(valore(e, true) <= valore(e));
            e.guasti.clear();
            CHECK(impronta_scheda(e.scheda(e.montati)) == impronta_scheda(b));
        }
        const toml::table comuni = toml::parse_file(DATI + "/usato/comuni.toml");   // quelli che possono capitare a tutte: nemmeno loro toccano i limiti messi per le mod
        REQUIRE(comuni["difetto"].as_array());
        for (const auto& x : *comuni["difetto"].as_array()) {
            const Difetto* d = u.trova((*x.as_table())["id"].value_or(std::string{}));
            REQUIRE(d);
            std::string fuori;
            (void)monta(sana.tipo->scheda, sana.tipo->catalogo, sana.montati, {&d->cambia}, &fuori);
            CHECK_MESSAGE(fuori == "", id << ": " << d->id);
        }
    }
}

TEST_CASE("usato: un segno giusto abbassa il prezzo, uno sbagliato costa pazienza, e chi mente si scopre dopo") {
    bool giusto = false, sbagliato = false, negato = false;
    for (std::uint64_t seme = 1; seme < 60 && !(giusto && sbagliato && negato); ++seme)
        for (const Annuncio& a : annunci(seme, 12)) {
            for (int i = 0; i < static_cast<int>(a.segni.size()); ++i) {
                Trattativa t = apri(a, 12, 0);
                const Trattativa prima = t;
                const Mossa m = contesta(a, t, i);
                CHECK(!m.dice.empty());
                CHECK(!m.nota.empty());
                CHECK(t.minimo <= t.chiede);
                CHECK(t.minimo > 0);
                const bool vero = !a.segni[static_cast<std::size_t>(i)].difetto.empty();
                if (m.colpo) { CHECK(vero); CHECK(t.chiede <= prima.chiede); CHECK(t.pazienza == prima.pazienza); giusto = true; }
                else if (!vero) { CHECK(t.chiede == prima.chiede); CHECK(t.pazienza == prima.pazienza - 1); sbagliato = true; }
                else {                          // l'ha negato: il prezzo non cambia, e comprandola il difetto resta ignoto
                    negato = true;
                    CHECK(nega(a, i));
                    CHECK(t.chiede == prima.chiede);
                    Partita p = Partita::nuova();
                    p.seme = seme, p.giorno = 12, p.cassa = 100000;
                    contesta(a, p.tratta(a), i);
                    REQUIRE(p.compra(a, a.prezzo, -1) == Conto::fatto);
                    for (const Guasto& g : p.attiva().guasti) if (g.id == a.segni[static_cast<std::size_t>(i)].difetto) CHECK(!g.noto);
                    CHECK(p.revisione() == Conto::fatto);
                    CHECK(p.attiva().guasti_noti() == static_cast<int>(p.attiva().guasti.size()));
                }
            }
            // a forza di offerte ridicole ci si fa cacciare; a forza di offerte vicine ci si incontra
            Trattativa t = apri(a, 12, 0);
            Mossa m;
            int mosse = 0;
            while (m.esito == Mossa::Esito::risponde && mosse < 40) m = offri(a, t, 1), ++mosse;
            CHECK(m.esito == Mossa::Esito::basta);
            CHECK(t.stato == Trattativa::Stato::rotta);
            t = apri(a, 12, 0);
            CHECK(offri(a, t, t.chiede).esito == Mossa::Esito::affare);
        }
    CHECK(giusto);
    CHECK(sbagliato);
    CHECK(negato);
}

TEST_CASE("usato: comprare, dare in cambio, riparare, vendere") {
    Partita p = Partita::nuova();
    p.cassa = 100000;
    const auto auto_prima = p.rimessa.size();
    const auto v = annunci(p.seme, p.giorno);
    REQUIRE(v.size() == 4);
    const Annuncio& a = v[0];
    CHECK(p.compra(a, a.prezzo, -1) == Conto::fatto);
    CHECK(p.rimessa.size() == auto_prima + 1);
    CHECK(p.cassa == 100000 - a.prezzo);
    CHECK(p.attiva().tipo->id == a.auto_.tipo->id);
    CHECK(p.attiva().pagata == a.prezzo);
    CHECK(p.attiva().storia.size() == 2);
    CHECK(p.compra(a, a.prezzo, -1) == Conto::non_va);   // è già tua
    CHECK(p.diario.di("", "comprate") == 1);
    // con la permuta l'auto vecchia se ne va e si paga la differenza
    const Annuncio* b = nullptr;
    for (const Annuncio& x : v) if (&x != &a && permuta(x, p.rimessa[0]) > 0) b = &x;
    if (b) {
        const int cassa = p.cassa, cambio = permuta(*b, p.rimessa[0]);
        CHECK(p.compra(*b, b->prezzo, 0) == Conto::fatto);
        CHECK(p.rimessa.size() == auto_prima + 1);
        CHECK(p.cassa == cassa - std::max(0, b->prezzo - cambio));
        CHECK(p.attiva().tipo->id == b->auto_.tipo->id);
    }
    // senza soldi non si compra niente, e non succede niente
    Partita povero = Partita::nuova();
    povero.cassa = 1;
    CHECK(povero.compra(a, a.prezzo, -1) == Conto::pochi_soldi);
    CHECK(povero.rimessa.size() == auto_prima);
    CHECK(povero.cassa == 1);
    // riparare: solo quello che si conosce
    Esemplare& e = p.attiva();
    e.guasti.assign(1, {Usato::di(e.tipo->id).difetti[0].id, false, 1e9});
    CHECK(p.aggiusta(e.guasti[0].id) == Conto::gia_cosi);
    CHECK(p.revisione() == Conto::fatto);
    CHECK(e.guasti_noti() == 1);
    CHECK(p.aggiusta(e.guasti[0].id) == Conto::fatto);
    CHECK(e.guasti.empty());
    // vendere: l'annuncio costa, a prezzo giusto qualcuno arriva, e l'ultima auto non si vende
    const std::size_t quale = p.scelta;
    const int cassa = p.cassa, vale = valore(p.rimessa[quale]);
    CHECK(p.metti_in_vendita(quale, vale, true) == Conto::fatto);
    CHECK(p.cassa == cassa - economia().inserzione);
    CHECK(!p.vendi(quale, false));              // nessuno ha ancora chiamato
    int giorni = 0;
    while (p.rimessa[quale].vendita.chi.empty() && giorni < 60) p.passa_giorno(), ++giorni;
    MESSAGE("offerta dopo " << giorni << " giorni: $" << p.rimessa[quale].vendita.offerta << " su $" << vale);
    CHECK(giorni < 30);
    CHECK(!p.novita.empty());
    const int offerta = p.rimessa[quale].vendita.offerta, prima = p.cassa;
    CHECK(p.vendi(quale, false));
    CHECK(p.cassa == prima + offerta);
    while (p.rimessa.size() > 1) REQUIRE(p.vendi(0, true));
    CHECK(!p.vendi(0, true));
    CHECK(p.scelta == 0);
}

TEST_CASE("usato: chi tace un difetto se lo vede tornare, chi lo dice si fa un nome") {
    int tornati = 0, vendite = 0;
    for (std::uint64_t seme = 1; seme <= 30; ++seme) {
        Partita p = Partita::nuova();
        p.seme = seme, p.cassa = 5000;
        Esemplare& e = p.rimessa[0];
        e.guasti.push_back({Usato::di(e.tipo->id).difetti[0].id, true, 0});
        REQUIRE(p.metti_in_vendita(0, valore(e), seme % 2 == 0) == Conto::fatto);
        for (int i = 0; i < 40 && p.rimessa[0].vendita.chi.empty(); ++i) p.passa_giorno();
        if (p.rimessa[0].vendita.chi.empty()) continue;
        REQUIRE(p.vendi(0, false));
        const int fama = p.fama;
        for (int i = 0; i < 12; ++i) p.passa_giorno();
        if (seme % 2 == 0) { CHECK(fama == 1); CHECK(p.fama == 1); CHECK(p.diario.di("", "compratori_tornati") == 0); }
        else ++vendite, tornati += p.fama < fama;
    }
    MESSAGE(tornati << " tornati su " << vendite);
    CHECK(tornati > 0);
    CHECK(tornati < vendite);
}

TEST_CASE("usato: un difetto nascosto si fa sentire per strada") {
    Partita p = Partita::nuova();
    Esemplare& e = p.attiva();
    const Difetto& d = Usato::di(e.tipo->id).difetti[0];
    e.guasti.push_back({d.id, false, e.km + 5});
    CHECK(e.scopri().empty());
    e.km += 6;
    CHECK(!e.scopri().empty());
    CHECK(e.guasti_noti() == 1);
    CHECK(e.scopri().empty());                  // una volta sola
}

TEST_CASE("usato: la partita con auto comprate, trattative e annunci si rilegge uguale") {
    const auto dir = std::filesystem::temp_directory_path() / ("octane_usato_" + solo_mio());
    const std::string f = (dir / "partita.toml").string();
    Partita p = Partita::carica(f);
    p.cassa = 100000, p.giorno = 12;
    const auto v = annunci(p.seme, p.giorno);
    REQUIRE(v.size() > 5);
    p.tratta(v[1]).segnati = {0, 2}, contesta(v[1], p.tratta(v[1]), 0), offri(v[1], p.tratta(v[1]), p.tratta(v[1]).chiede - 10);
    CHECK(p.prendi_attrezzo("torcia") == Conto::fatto);
    CHECK(p.prendi_attrezzo("torcia") == Conto::gia_cosi);
    CHECK(p.chiama_amico(v[2]) == Conto::fatto);
    REQUIRE(p.compra(v[0], v[0].prezzo, -1) == Conto::fatto);
    CHECK(p.metti_in_vendita(0, 700, false) == Conto::fatto);
    p.rimessa[0].vendita.chi = "SKEETER DOYLE", p.rimessa[0].vendita.offerta = 640, p.rimessa[0].vendita.fino = 14;
    p.ritorni.push_back({15, 60, "TORNA QUALCUNO «ARRABBIATO»"}), p.fama = -2;
    p.salva();
    Partita q = Partita::carica(f);
    CHECK(q.seme == p.seme);
    CHECK(q.fama == -2);
    CHECK(q.attrezzi == p.attrezzi);
    REQUIRE(q.ritorni.size() == 1);
    CHECK(q.ritorni[0].testo == p.ritorni[0].testo);
    CHECK(q.trattative.size() == p.trattative.size());
    for (const auto& [k, t] : p.trattative) {
        const Trattativa& u = q.trattative.at(k);
        CHECK(u.chiede == t.chiede); CHECK(u.minimo == t.minimo); CHECK(u.pazienza == t.pazienza); CHECK(u.viste == t.viste); CHECK(u.amico == t.amico); CHECK(u.stato == t.stato);
        CHECK(u.segnati == t.segnati); CHECK(u.sul_tavolo == t.sul_tavolo);
    }
    REQUIRE(q.rimessa.size() == p.rimessa.size());
    for (std::size_t i = 0; i < p.rimessa.size(); ++i) {
        const Esemplare &x = p.rimessa[i], &y = q.rimessa[i];
        CHECK(x.montati == y.montati); CHECK(x.pagata == y.pagata); CHECK(x.scalati == doctest::Approx(y.scalati)); CHECK(x.km == doctest::Approx(y.km));
        CHECK(x.vendita.chiede == y.vendita.chiede); CHECK(x.vendita.dichiara == y.vendita.dichiara); CHECK(x.vendita.chi == y.vendita.chi); CHECK(x.vendita.offerta == y.vendita.offerta); CHECK(x.vendita.fino == y.vendita.fino);
        REQUIRE(x.guasti.size() == y.guasti.size()); REQUIRE(x.storia.size() == y.storia.size());
        for (std::size_t k = 0; k < x.guasti.size(); ++k) { CHECK(x.guasti[k].id == y.guasti[k].id); CHECK(x.guasti[k].noto == y.guasti[k].noto); CHECK(x.guasti[k].si_scopre == doctest::Approx(y.guasti[k].si_scopre)); }
        for (std::size_t k = 0; k < x.storia.size(); ++k) { CHECK(x.storia[k].giorno == y.storia[k].giorno); CHECK(x.storia[k].testo == y.storia[k].testo); }
    }
    std::filesystem::remove_all(dir);
}

TEST_CASE("garage: dal giornale alla rimessa, solo con i tasti") {
    using T = Garage::Tasto;
    Partita p = Partita::nuova();
    p.cassa = 100000, p.giorno = 9;
    Garage g(p);
    Tela t;
    const auto prima = p.rimessa.size();
    g.vai(Garage::Stanza::usato), g.disegna(t);
    g.premi(T::giu), g.premi(T::su), g.premi(T::conferma), g.disegna(t);
    for (int z = 0; z < 5; ++z) {               // guarda dappertutto e annota il primo segno di ogni zona
        g.premi(T::conferma), g.assesta(), g.disegna(t);
        g.premi(T::destra);
    }
    g.disegna(t), g.premi(T::conferma), g.disegna(t);   // chi accompagna indica una cosa e porta lì
    CHECK(p.cassa <= 100000 - economia().amico);
    for (int i = 0; i < 7 && p.rimessa.size() == prima; ++i) {   // fino alla linguetta del prezzo, poi si offre quello che chiede
        g.premi(T::destra), g.disegna(t);
    }
    REQUIRE(p.trattative.size() == 1);
    CHECK(p.trattative.begin()->second.segnati.size() >= 4);
    CHECK(p.trattative.begin()->second.viste == 31);
    // le altre schermate si disegnano, e uscendo si torna alla propria auto
    g.premi(T::indietro);
    for (int i = 0; i < 3; ++i) { g.premi(T::gira_a_destra); for (const T x : {T::giu, T::destra, T::giu, T::su, T::sinistra}) g.premi(x), g.disegna(t); }
    g.premi(T::indietro);
    CHECK(g.stanza() == Garage::Stanza::piazzale);
    CHECK(p.rimessa.size() == prima);
    g.disegna(t);
}

TEST_CASE("diario: somme, primati, conti per modello") {
    Diario d;
    d.conta("a", "km", 3), d.conta("b", "km", 4), d.conta("a", "km", 1);
    CHECK(d.di("", "km") == doctest::Approx(8));
    CHECK(d.di("a", "km") == doctest::Approx(4));
    d.conta("a", "quarto_min", 15), d.conta("b", "quarto_min", 14), d.conta("a", "quarto_min", 16);
    CHECK(d.di("", "quarto_min") == 14);
    CHECK(d.di("a", "quarto_min") == 15);
    d.conta("a", "kmh_max", 100), d.conta("a", "kmh_max", 90);
    CHECK(d.di("", "kmh_max") == 100);
    d.conta("a", "vinte:milo"), d.conta("a", "vinte:milo"), d.conta("b", "vinte:dora");
    CHECK(d.quanto("vinte:*") == 2);
    CHECK(d.quanto("vinte:milo") == 2);
    CHECK(d.quanto("modelli:km:4") == 2);
    CHECK(d.quanto("modelli:km:5") == 0);
    CHECK(d.quanto("a|vinte:milo") == 2);
    for (int i = 0; i < 700; ++i) d.annota(i, "strada", "x");
    CHECK(d.note.size() == Diario::NOTE);
    CHECK(d.note.back().giorno == 699);
}

TEST_CASE("diario: si salva con la partita, e una partita vecchia parte da zero") {
    const auto dir = std::filesystem::temp_directory_path() / ("octane_diario_" + solo_mio());
    const std::string f = (dir / "partita.toml").string();
    Partita p = Partita::carica(f);
    const Catalogo& c = p.attiva().tipo->catalogo;
    p.cassa = 5000;
    REQUIRE(p.vesti(c.trova_stile("tetto"), 1) == Conto::fatto);
    REQUIRE(p.tara(c.trova_taratura("anticipo"), 2));
    p.attiva().montati.usura[2] = 0.37;
    p.conta("km", 12.5), p.annota("strada", "PROVA «CON» 'APICI'");
    p.diario.sbloccati["chilometri_bronzo"] = 4;
    p.salva();
    const Partita q = Partita::carica(f);
    CHECK(q.attiva().montati == p.attiva().montati);
    CHECK(q.attiva().stile == p.attiva().stile);
    CHECK(q.attiva().pagati == p.attiva().pagati);
    CHECK(q.diario.conti == p.diario.conti);
    CHECK(q.diario.note.size() == p.diario.note.size());
    CHECK(q.diario.note.back().testo == p.diario.note.back().testo);
    CHECK(q.diario.sbloccati == p.diario.sbloccati);
    // i nomi di prima restano buoni
    std::FILE* x = std::fopen(f.c_str(), "w");
    REQUIRE(x);
    std::fputs("versione = 1\n[[auto]]\nid = \"ford_mustang_fastback_1965\"\nmontati = { assetto = \"BASSO E RIGIDO\" }\n", x), std::fclose(x);
    const Partita v = Partita::carica(f);
    CHECK(v.attiva().montati[static_cast<std::size_t>(c.trova("assetto"))] == c.pezzi[static_cast<std::size_t>(c.trova("assetto"))].trova("BRACCI SHELBY"));
    CHECK(v.diario.sbloccati.empty());
    std::filesystem::remove_all(dir);
}

TEST_CASE("obiettivi: tanti, con la loro icona, e contano cose che succedono") {
    const Obiettivi& o = Obiettivi::del_gioco();
    CHECK(o.tutti.size() >= 300);
    const FoglioCose icone = FoglioCose::carica(DATI + "/sprite/traguardi");
    CHECK(icone.ha("ignota"));
    std::string codice;   // chi conta: tutto il gioco, tranne la pagina che mostra i conti
    for (const auto& f : std::filesystem::directory_iterator(DATI + "/../engine/app"))
        if (const auto n = f.path().filename().string(); n.size() > 4 && n.substr(n.size() - 4) == ".cpp" && n != "garage_diario.cpp") { std::ifstream i(f.path()); codice.append(std::istreambuf_iterator<char>(i), {}); }
    std::set<std::string> nomi, id;
    const Carattere largo = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt").doppio();
    const auto case_ = modelli();
    for (const Obiettivo& q : o.tutti) {
        CAPTURE(q.id);
        CHECK(id.insert(q.id).second);
        CHECK(nomi.insert(q.nome).second);
        CHECK(icone.ha(q.serie.empty() ? q.id : q.serie + "_" + std::to_string(q.grado)));
        CHECK(!q.testo.empty());
        CHECK(q.testo.find('{') == std::string::npos);
        CHECK(q.soglia > 0);
        std::string k = q.conta;
        if (const auto b = k.find('|'); b != std::string::npos) { CHECK(std::count(case_.begin(), case_.end(), k.substr(0, b)) == 1); k = k.substr(b + 1); }
        if (k.rfind("modelli:", 0) == 0) { k = k.substr(8, k.rfind(':') - 8); CHECK(q.soglia <= static_cast<double>(case_.size())); }
        const auto due = k.find(':');
        if (k.rfind("obiettivi_", 0) == 0) k = "obiettivi_";     // il grado si aggiunge contando
        const std::string cerca = due == std::string::npos ? "\"" + k + "\"" : "\"" + k.substr(0, due + 1);
        CAPTURE(cerca);
        bool conta = codice.find(cerca) != std::string::npos;
        for (const std::string luogo : {"passo", "collina", "acquedotto", "alto"})     // i conti che le quattro strade hanno in comune: il luogo si aggiunge contando
            if (cerca.rfind("\"" + luogo + "_", 0) == 0)
                for (const char* prima : {"qui + \"", "luogo + \"_"}) conta = conta || codice.find(prima + cerca.substr(luogo.size() + 2)) != std::string::npos;
        CHECK(conta);
        CHECK(q.sotto == (k.size() > 4 && k.substr(k.size() - 4) == "_min"));
        if (q.grado > 0 && q.grado < 4) {   // ogni grado è più difficile del precedente
            const Obiettivo& prima = o.tutti[static_cast<std::size_t>(&q - o.tutti.data()) - 1];
            CHECK(prima.serie == q.serie);
            CHECK((q.sotto ? q.soglia < prima.soglia : q.soglia > prima.soglia));
        }
    }
}

TEST_CASE("obiettivi: si raggiungono una volta sola, e il cartellino suona") {
    Partita p = Partita::nuova();
    Notifiche n;
    n.avanza(1, p);
    CHECK(n.ferme());
    p.diario.controlla(1, Obiettivi::del_gioco());
    const std::size_t gia = p.diario.sbloccati.size();
    p.conta("km", 200);
    CHECK(p.diario.avanzamento(*Obiettivi::del_gioco().trova("chilometri_oro")) == doctest::Approx(0.4));
    for (int i = 0; i < 60 && n.ferme(); ++i) n.avanza(1.0 / 60, p);
    REQUIRE_FALSE(n.ferme());
    CHECK(p.diario.raggiunto("chilometri_bronzo"));
    CHECK(p.diario.raggiunto("chilometri_argento"));
    CHECK_FALSE(p.diario.raggiunto("chilometri_oro"));
    CHECK(p.diario.sbloccati.size() >= gia + 2);
    CHECK(p.diario.note.back().tipo == "obiettivo");
    Tela a, b;
    a.riempi(3), b.riempi(3);
    for (int i = 0; i < 60; ++i) n.avanza(1.0 / 60, p);
    n.disegna(a);
    CHECK(!uguali(a, b));
    for (int i = 0; i < 60 * 60 && !n.ferme(); ++i) n.avanza(1.0 / 60, p);
    CHECK(n.ferme());
    CHECK(n.rintocchi() >= 2);
    const std::size_t adesso = p.diario.sbloccati.size();
    for (int i = 0; i < 120; ++i) n.avanza(1.0 / 60, p);
    CHECK(p.diario.sbloccati.size() == adesso);
}

TEST_CASE("telemetria: quello che si scrive è quello che si è guidato") {
    const auto dir = std::filesystem::temp_directory_path() / ("octane_tele_" + solo_mio());
    Partita p = Partita::carica((dir / "partita.toml").string());
    Guida g(p.attiva().allestimento(), "litoranea", 300, 0);
    Osservatore o(p, g, "PROVA", false);
    double punta = 0;
    for (int i = 0; i < 60 * 20; ++i) g.avanza(1.0 / 60, g.pilota_automatico(25)), o.guarda(), punta = std::max(punta, g.veicolo().stato().u * 3.6);
    o.chiudi();
    CHECK(p.diario.di("", "km") == doctest::Approx(g.chilometri()).epsilon(0.02));
    CHECK(p.diario.di(p.attiva().tipo->id, "kmh_max") == doctest::Approx(punta).epsilon(0.02));
    CHECK(p.diario.di("", "secondi") == doctest::Approx(20).epsilon(0.02));
    CHECK(p.diario.di("", "urti") == 0);
    REQUIRE(p.tracce.tracce().size() == 1);
    const Traccia t = p.tracce.tracce().front();                  // una copia: più sotto l'archivio cresce
    CHECK(t.punti.size() > 150);
    for (std::size_t i = 1; i < t.punti.size(); ++i) CHECK(t.punti[i].t > t.punti[i - 1].t);
    const std::string f = (dir / "copia.csv").string();
    t.scrivi(f);
    const Traccia r = Traccia::leggi(f);
    CHECK(r.titolo == t.titolo);
    CHECK(r.punti.size() == t.punti.size());
    CHECK(r.punti.back().kmh == doctest::Approx(t.punti.back().kmh).epsilon(0.001));
    p.torna(g);                                                  // e l'auto si è consumata, poco
    CHECK(p.attiva().usura_massima() > 0);
    CHECK(p.attiva().usura_massima() < 0.1);
    for (int i = 0; i < 30; ++i) { Traccia x = t; x.titolo = "N" + std::to_string(i), x.gara = true, x.tempo = 20 - (i == 3 ? 5 : 0); p.tracce.metti(std::move(x)); }
    CHECK(p.tracce.tracce().size() <= Archivio::QUANTE + 1);
    CHECK(std::any_of(p.tracce.tracce().begin(), p.tracce.tracce().end(), [](const Traccia& x) { return x.titolo == "N3"; }));   // la gara migliore non si butta
    std::filesystem::remove_all(dir);
}

TEST_CASE("telemetria: se la cartella non si scrive la traccia resta in memoria e il gioco va avanti") {
    const Casa c;
    scritto_in(c.file("telemetria"), "un file al posto della cartella");
    Partita p = Partita::carica(c.file("partita.toml"));
    Traccia t;
    t.titolo = "400 M CONTRO CHI;SA", t.modello = p.attiva().tipo->id, t.punti.resize(3);
    CHECK_NOTHROW(p.tracce.metti(t));
    CHECK(p.tracce.tracce().size() == 1);
    CHECK_FALSE(p.tracce.guaio().empty());
    std::filesystem::remove(c.file("telemetria"));
    p.tracce.metti(t);
    CHECK(p.tracce.guaio().empty());
    CHECK(p.tracce.tracce().size() == 2);
    CHECK(Partita::carica(c.file("partita.toml")).tracce.tracce().size() == 1);   // e quella scritta si rilegge, anche con un punto e virgola nel nome
}

TEST_CASE("telemetria: il taccuino si sfoglia tutto, vuoto e pieno") {
    using T = Garage::Tasto;
    Partita p = tutte();
    Garage g(p);
    Tela a, b;
    for (int giro = 0; giro < 2; ++giro) {
        for (int k = 0; k < 5; ++k) {
            g.sfoglia(k);
            g.disegna(a), g.disegna(b);
            CHECK(uguali(a, b));
            for (const T t : {T::giu, T::destra, T::giu, T::su, T::sinistra, T::su, T::su, T::sinistra}) g.premi(t), g.disegna(a);
        }
        g.sfoglia(0);
        for (int k = 0; k < 5; ++k) g.premi(T::gira_a_destra), g.disegna(a);
        g.premi(T::indietro);
        CHECK(g.stanza() == Garage::Stanza::piazzale);
        Guida s(p.attiva().allestimento(), "litoranea", 300, 20);
        Osservatore o(p, s, "PROVA", false);
        for (int i = 0; i < 300; ++i) s.avanza(1.0 / 60, s.pilota_automatico(25)), o.guarda();
        o.chiudi();
        for (int i = 0; i < 60; ++i) p.annota("strada", "RIGA " + std::to_string(i));
    }
}

TEST_CASE("taccuino: gli elenchi dei rivali ci stanno tutti, quanti che siano") {
    struct Fine { ~Fine() { raccogli_frasi(nullptr), strati_dati("", {}); } } fine;
    std::ostringstream letto_;
    letto_ << std::ifstream(DATI + "/piloti.toml").rdbuf();
    const std::string tutti = letto_.str();
    const auto primo = tutti.find("[[pilota]]"), secondo = tutti.find("[[pilota]]", primo + 1);
    REQUIRE(secondo != std::string::npos);
    const std::string greta = tutti.substr(primo, secondo - primo);
    const int di_serie = static_cast<int>(carica_piloti(DATI + "/piloti.toml").size());
    const auto cambia = [](std::string s, const std::string& a, const std::string& b) { return s.replace(s.find(a), a.size(), b); };
    const std::string file = (std::filesystem::temp_directory_path() / ("octane_tanti_" + solo_mio() + ".toml")).string();
    for (const int quanti : {di_serie, std::max(di_serie, 54), std::max(di_serie, 54) + 1, 120}) {
        CAPTURE(quanti);
        std::set<std::string> nomi;
        {
            std::ofstream f(file);
            f << tutti;
            for (int i = di_serie; i < quanti; ++i) {   // lettere e non cifre: chi raccoglie le frasi scambia i numeri per cancelletti
                const std::string sigla{static_cast<char>('A' + i / 26), static_cast<char>('A' + i % 26)};
                f << '\n' << cambia(cambia(greta, "\"greta\"", "\"nuovo_" + sigla + "\""), "\"GRETA\"", "\"NUOVO " + sigla + "\"");
            }
        }
        strati_dati(DATI, {{"piloti.toml", file}});
        const auto piloti = carica_piloti(DATI + "/piloti.toml");
        REQUIRE(static_cast<int>(piloti.size()) == quanti);
        for (const Rivale& r : piloti) nomi.insert(r.nome);
        Partita p = tutte();
        Garage g(p);
        Tela prima, t;
        g.sfoglia(0), g.disegna(prima);
        const int fogli = (quanti + 53) / 54;               // due mezze colonne da ventisette
        std::map<std::string, std::set<std::string>> visti;
        std::map<std::string, int> volte;
        for (int k = 0; k < 2 + 4 * fogli; ++k) {
            std::set<std::string> frasi;
            raccogli_frasi(&frasi), g.disegna(t), raccogli_frasi(nullptr);
            CHECK((k == 0) == uguali(prima, t));
            for (const char* titolo : {"BATTUTI LASSÙ", "BATTUTI FRA I POZZI", "BATTUTI QUAGGIÙ", "BATTUTI IN QUOTA"})
                if (frasi.contains(titolo)) {
                    ++volte[titolo];
                    std::set_intersection(frasi.begin(), frasi.end(), nomi.begin(), nomi.end(), std::inserter(visti[titolo], visti[titolo].end()));
                }
            g.premi(Garage::Tasto::giu);
        }
        g.disegna(t);
        CHECK(uguali(prima, t));                             // e dopo l'ultimo foglio si ricomincia dal primo
        CHECK(visti.size() == 4);
        for (const auto& [titolo, chi] : visti) { CAPTURE(titolo); CHECK(volte[titolo] == fogli); CHECK(chi == nomi); }
        g.sfoglia(0, 1000), g.disegna(t);                     // una pagina che non c'è più: l'ultima, senza cadere
    }
    std::filesystem::remove(file);
}

TEST_CASE("memoria: guardare tutte le auto non le tiene tutte") {
    if (sola()) return;
    const auto ids = modelli();
    REQUIRE(ids.size() > AUTO_PRONTE + 2);
    const auto mia = fogli_di(ids[0]);                       // quella che qualcuno tiene resta, e resta una sola
    for (const auto& id : ids) CHECK(fogli_di(id) != nullptr);
    CHECK(fogli_in_memoria() == AUTO_PRONTE + 1);
    CHECK(fogli_di(ids[0]) == mia);
    CHECK(fogli_di(ids.back()) == fogli_di(ids.back()));
    CHECK(fogli_di(ids[1])->scegli(false, 90, scala_sprite::misura(3)).foglio->w > 0);   // una lasciata andare si rilegge
    CHECK(fogli_in_memoria() <= AUTO_PRONTE + 1);
    Partita p = tutte();
    Garage g(p);
    Tela t;
    const auto piloti = carica_piloti(DATI + "/piloti.toml");
    g.vai(Garage::Stanza::pista);
    for (std::size_t i = 0; i < std::min(piloti.size(), AUTO_PRONTE + 5); ++i) g.sfida(piloti[i].id), g.disegna(t);
    CHECK(fogli_in_memoria() <= AUTO_PRONTE + 2);             // la prima di questa prova, e quella nel garage
}

TEST_CASE("lavori: chi lascia un calcolo non resta ad aspettarlo") {
    SUBCASE("uno che non si può fermare finisce per conto suo") {
        const auto via = std::make_shared<std::promise<void>>(), finito = std::make_shared<std::promise<void>>();
        auto fine = finito->get_future();
        { const Lavoro<int> l([via, finito] { via->get_future().wait(), finito->set_value(); return 1; }); CHECK_FALSE(l.pronto()); }   // se la chiusura aspettasse, da qui non si uscirebbe più
        via->set_value();
        fine.wait();
    }
    SUBCASE("uno che si può fermare si ferma, e quando se ne va ha finito") {
        const auto partito = std::make_shared<std::promise<void>>();
        const auto fermato = std::make_shared<std::atomic<bool>>(false);
        auto via = partito->get_future();
        {
            const Lavoro<int> l([partito, fermato](std::stop_token ferma) { partito->set_value(); while (!ferma.stop_requested()) std::this_thread::yield(); *fermato = true; return 0; });
            via.wait();
        }
        CHECK(*fermato);
        std::map<std::string, Lavoro<int>> tanti;              // anche a svuotare una mappa, o a metterci sopra un altro
        for (const char* k : {"a", "b", "c"}) tanti.emplace(k, Lavoro<int>([](std::stop_token ferma) { while (!ferma.stop_requested()) std::this_thread::yield(); return 0; }));
        tanti["a"] = Lavoro<int>([] { return 7; });
        CHECK(tanti["a"].esito() == 7);
        CHECK(tanti["a"].pronto());
        tanti.clear();
    }
    SUBCASE("un errore arriva a chi chiede l'esito") {
        const Lavoro<int> l([]() -> int { throw std::runtime_error("non torna"); });
        CHECK_THROWS_WITH_AS(l.esito(), "non torna", std::runtime_error);
        CHECK_FALSE(Lavoro<int>().pronto());
    }
}

TEST_CASE("lavori: il banco e il cronometro delle strade si lasciano a metà") {
    const Scheda s = Scheda::carica(DATI + "/auto/ford_v8_tudor_1932.toml");
    { Banco b; CHECK_FALSE(b.chiedi("ford", s).pronti); }       // le prove sono appena partite, e il banco non c'è più
    Banco b;
    const Numeri n = b.attendi("ford", s);
    CHECK(n.pronti);
    CHECK(n.t400 == prova_scatto(s).t_quarto);
    std::stop_source ferma;
    ferma.request_stop();
    CHECK(cronometra(Allestimento::di_serie("ford_v8_tudor_1932"), Passo::giornata_di(Passo::nome_di(208, true), DATI + "/luoghi"), 0.8, 0, 0.25, -1.62f, 0, ferma.get_token()).tempo == 0);
    Partita p = tutte();
    for (const auto stanza : {Garage::Stanza::passo, Garage::Stanza::collina, Garage::Stanza::acquedotto, Garage::Stanza::alto}) {   // si guarda una strada e si va via prima che i tempi siano pronti
        Garage g(p);
        Tela t;
        g.vai(stanza), g.sfida("milo"), g.disegna(t), g.verso(false), g.disegna(t);
        ++p.giorno, g.disegna(t);                             // il giorno dopo la strada è un'altra: i calcoli di ieri si buttano
    }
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

// ---------------------------------------------------------------- comandi

namespace {
Apparecchio muta() { Apparecchio a; a.id = 1, a.vid = 0x2563, a.pid = 0x0526, a.nome = "Trust GXT 542 Muta", a.noto = a.vibra = true; return a; }

struct Mani {   // libro, lettore e ingressi di uno che ha il pad in mano, un quadro alla volta
    LibroComandi libro = LibroComandi::carica("");
    Lettore l{libro};
    Ingressi i;
    explicit Mani(Contesto c) { i.pad = true, l.profilo(&libro.profilo(muta())), l.contesto(c), passa(); }
    void passa(int quadri = 1) { for (int k = 0; k < quadri; ++k) l.leggi(i, 1.0 / 60), i.quadro_nuovo(); }
};
}  // namespace

TEST_CASE("comandi: ogni preset è completo, ha il suo disegno e scritte che entrano a schermo") {
    const LibroComandi libro = LibroComandi::carica("");
    CHECK(libro.libreria().size() >= 14);
    std::set<std::string> nomi, sigle;
    const Legenda l(libro);
    for (const Preset& p : libro.libreria()) {
        CAPTURE(p.id);
        CHECK(quante_mancano(p.pad) == 0);
        CHECK(nomi.insert(p.nome).second);
        for (const std::string& s : p.riconosce) { CAPTURE(s); CHECK(s.size() == 9); CHECK(s[4] == ':'); CHECK_MESSAGE(sigle.insert(s).second, "lo stesso numero in due preset"); }
        CHECK(std::filesystem::exists(DATI + "/sprite/comandi/" + p.foggia + ".png"));
        for (std::size_t i = 0; i < AZIONI; ++i)
            for (const Controllo c : p.pad[i]) if (c != Controllo::nessuno) CHECK(l.largo(c, p) <= 108);
        for (const unsigned dove : {STRADA, PISTA, MENU}) {   // due azioni che si incontrano non stanno sullo stesso tasto
            std::set<Controllo> presi;
            for (std::size_t i = 0; i < AZIONI; ++i)
                if (dati(static_cast<Azione>(i)).contesti & dove) for (const Controllo c : p.pad[i]) if (c != Controllo::nessuno) { CAPTURE(id_controllo(c)); CHECK(presi.insert(c).second); }
        }
    }
    CHECK(libro.riconosci(muta()).id == "trust_gxt_542_muta");
    Apparecchio a;
    a.vid = 0x045e, a.pid = 0x028e, a.nome = "Xbox 360 Controller";
    CHECK(libro.riconosci(a).id == "xbox_360");
    a.vid = 1, a.pid = 2, a.nome = "Sony PS4 clone";
    CHECK(libro.riconosci(a).id == "playstation_4");
    a.nome = "Qualunque cosa";
    CHECK(libro.riconosci(a).id == "generico");
}

TEST_CASE("comandi: si salva e si rilegge tutto, e un file rovinato non perde niente") {
    const auto dove = std::filesystem::temp_directory_path() / ("octane_comandi_" + solo_mio());
    const std::string f = (dove / "comandi.toml").string();
    LibroComandi a = LibroComandi::carica(f);
    a.tasti[idx(Azione::gas)] = {tasto("I"), tasto("TN 8")}, a.tasti[idx(Azione::suono)] = {tasto("À"), 0}, a.mano.andata = 3.4;
    Profilo& p = a.profilo(muta());
    p.regole.curva_sterzo = 2.4, p.regole.vibra = 0.35, p.pad[idx(Azione::suono)] = {Controllo::ls, Controllo::nessuno};
    p.taratura.fatta = true, p.taratura.centro = {0.02, -0.03, 0, 0, 0, 0}, p.taratura.alto[LX] = 0.91, p.mappa = "a:b1,b:b0";
    a.salva();
    LibroComandi b = LibroComandi::carica(f);
    CHECK(b.avviso().empty());
    CHECK(b.tasti == a.tasti);
    CHECK(b.mano.andata == doctest::Approx(3.4));
    const Profilo& q = b.profilo(muta());
    CHECK(q.pad == p.pad);
    CHECK(q.preset == "trust_gxt_542_muta");
    CHECK(q.mappa == p.mappa);
    for (const Regola& r : regole()) { CAPTURE(r.id); CHECK(q.regole.*(r.campo) == doctest::Approx(p.regole.*(r.campo))); }
    CHECK(q.taratura.fatta);
    CHECK(q.taratura.centro[LY] == doctest::Approx(-0.03));
    CHECK(q.taratura.alto[LX] == doctest::Approx(0.91));
    // esportato, è un preset come gli altri: lo riconosce chi ha lo stesso pad
    const std::string mio = b.esporta(muta());
    CHECK(std::filesystem::exists(mio));
    LibroComandi c = LibroComandi::carica("", (dove / "comandi").string());
    CHECK(c.riconosci(muta()).mio);
    CHECK(c.profilo(muta()).regole.curva_sterzo == doctest::Approx(2.4));
    CHECK(c.profilo(muta()).pad == p.pad);
    // un preset di un altro che non si legge si salta e si dice; i comandi rovinati si mettono da parte
    std::ofstream(dove / "comandi" / "rotto.toml") << "versione = 1\nnome = \"X\"\nbreve = \"X\"\n[azioni]\nvolare = [\"a\"]\n";
    CHECK(!LibroComandi::carica(f).avviso().empty());
    std::ofstream(f) << "questo non è [ toml";
    const LibroComandi d = LibroComandi::carica(f);
    CHECK(d.tasti == tasti_di_serie());
    CHECK(!d.avviso().empty());
    CHECK(std::filesystem::exists(f + ".rovinato"));
    std::filesystem::remove_all(dove);
}

TEST_CASE("comandi: cambiare un tasto non lascia mai senza quello che serve") {
    Disposizione d = disposizione_di_serie();
    CHECK(assegna(d, Azione::vista, 0, Controllo::rb).fatto);      // era marcia su: se lo scambiano
    CHECK(d[idx(Azione::vista)][0] == Controllo::rb);
    CHECK(d[idx(Azione::marcia_su)][0] == Controllo::y);
    CHECK(d[idx(Azione::gira_destra)][0] == Controllo::rb);         // nei menu resta: strada e menu non si incontrano
    const Disposizione prima = d;
    CHECK(!assegna(d, Azione::vista, 1, Controllo::rt).fatto);     // toglierebbe il gas senza dargli niente in cambio
    CHECK(d == prima);
    CHECK(!libera(d, Azione::gas, 0).fatto);
    CHECK(libera(d, Azione::vista, 0).fatto);
    CHECK(quante_mancano(d) == 0);
    // mille cambi a caso, a mani di bambino: niente di quello che serve si perde, niente si raddoppia
    std::mt19937 caso(7);
    DisposizioneTasti k = tasti_di_serie();
    for (int i = 0; i < 1000; ++i) {
        const auto a = static_cast<Azione>(caso() % AZIONI);
        const std::size_t posto = caso() % 2;
        if (caso() % 4) assegna(d, a, posto, static_cast<Controllo>(caso() % CONTROLLI)), assegna(k, a, posto, static_cast<int>(4 + caso() % 60));
        else libera(d, a, posto), libera(k, a, posto);
        REQUIRE(quante_mancano(d) == 0);
        for (std::size_t x = 0; x < AZIONI; ++x) {
            const DatiAzione& q = dati(static_cast<Azione>(x));
            REQUIRE((!q.serve || k[x][0] || k[x][1]));
            for (std::size_t y = x + 1; y < AZIONI; ++y)
                if (q.contesti & dati(static_cast<Azione>(y)).contesti)
                    for (const int v : k[x]) REQUIRE((!v || (v != k[y][0] && v != k[y][1])));
        }
    }
}

TEST_CASE("comandi: la tastiera guida come ha sempre guidato") {
    Mani m(STRADA);
    m.i.premi(82), m.i.premi(80), m.passa();                      // su e sinistra
    CHECK(m.l.mani().gas == 1);
    CHECK(m.l.mani().sterzo == doctest::Approx(2.6 / 60));
    m.passa(30);
    CHECK(m.l.mani().sterzo == 1);
    m.i.lascia(80), m.passa(6);
    CHECK(m.l.mani().sterzo == doctest::Approx(1 - 5.5 * 6 / 60));
    m.passa(30);
    CHECK(m.l.mani().sterzo == 0);
    m.i.premi(8), m.passa();
    CHECK(m.l.mani().cambio == 1);
    m.passa();
    CHECK(m.l.mani().cambio == 0);                                 // tenuta giù non cambia due volte
    CHECK(!m.l.dal_pad());
}

TEST_CASE("comandi: levette e grilletti si dosano, e il centro è fermo") {
    Mani m(STRADA);
    const Regole& r = m.libro.profilo(muta()).regole;
    m.i.assi[LX] = r.zona_sinistra * 0.9, m.i.assi[RT] = r.zona_grilletti * 0.9, m.passa();
    CHECK(m.l.mani().sterzo == 0);
    CHECK(m.l.mani().gas == 0);
    double prima = 0;
    for (double v = 0.1; v <= 1.0; v += 0.1) {                     // sempre crescente, mai a scalini
        m.i.assi[LX] = v, m.i.assi[RT] = v, m.passa();
        const double s = -m.l.mani().sterzo;                       // sinistra è positiva
        CHECK(s > prima);
        CHECK(s - prima < 0.25);
        CHECK(s <= v + 1e-9);                                      // la curva addolcisce il centro
        prima = s;
    }
    CHECK(prima == doctest::Approx(1));
    CHECK(m.l.mani().gas == doctest::Approx(1));
    CHECK(m.l.dal_pad());
    m.i.assi = {}, m.passa(2);
    m.i.premi(Controllo::x), m.passa();                            // la frizione è un tasto: giù subito, su piano
    CHECK(m.l.mani().frizione == 1);
    m.i.lascia(Controllo::x), m.passa(10);
    CHECK(m.l.mani().frizione > 0.3);
    CHECK(m.l.mani().frizione < 0.7);
    m.passa(20);
    CHECK(m.l.mani().frizione == 0);
}

TEST_CASE("comandi: quello che si tiene premuto non passa da una scena all'altra") {
    Mani m(MENU);
    m.i.premi(82), m.i.premi(Controllo::a), m.i.assi[LX] = 1, m.passa();
    CHECK(m.l.scatta(Azione::conferma));
    m.l.contesto(STRADA), m.passa(3);
    CHECK(m.l.mani().gas == 0);                                     // la freccia del menu non è ancora il gas
    CHECK(m.l.mani().freno_a_mano == 0);
    CHECK(m.l.mani().sterzo == 0);
    m.i.lascia(82), m.i.lascia(Controllo::a), m.i.assi[LX] = 0, m.passa();
    m.i.premi(82), m.i.premi(Controllo::a), m.i.assi[LX] = 1, m.passa();
    CHECK(m.l.mani().gas == 1);
    CHECK(m.l.mani().freno_a_mano == 1);
    CHECK(m.l.mani().sterzo < 0);
    // nei menu le frecce ripetono: subito, poi dopo un attimo, poi svelte. Confermare no
    Mani n(MENU);
    int giu = 0, si = 0;
    n.i.premi(81), n.i.premi(40);
    for (int k = 0; k < 60; ++k) n.passa(), giu += n.l.scatta(Azione::giu), si += n.l.scatta(Azione::conferma);
    CHECK(si == 1);
    CHECK(giu >= 6);
    CHECK(giu <= 8);
}

TEST_CASE("comandi: la taratura trova centro ed estremi di un pad consumato") {
    Taratore t;
    Ingressi i;
    std::mt19937 caso(3);
    const auto trema = [&] { return (static_cast<int>(caso() % 2001) - 1000) / 1000.0 * 0.015; };
    for (int k = 0; k < 200 && t.passo() == Taratore::Passo::riposo; ++k) i.assi = {0.07 + trema(), -0.05 + trema(), trema(), trema(), 0.02, 0}, t.guarda(i, 1.0 / 60);
    REQUIRE(t.passo() == Taratore::Passo::giro);
    CHECK(t.rumore() > 0.008);
    for (int k = 0; k < 240; ++k) { const double a = k * 0.06; i.assi = {0.07 + 0.80 * std::cos(a), -0.05 + 0.85 * std::sin(a), std::cos(a), std::sin(a), k > 100 ? 0.9 : 0, k > 100 ? 1.0 : 0}, t.guarda(i, 1.0 / 60); }
    CHECK(t.completa());
    t.chiudi();
    const TaraturaPad p = t.risultato();
    CHECK(p.corretto(LX, 0.07) == doctest::Approx(0).epsilon(0.02));
    CHECK(p.corretto(LX, 0.87) == 1);
    CHECK(p.corretto(LX, -0.73) == -1);
    CHECK(p.corretto(LT, 0.9) == 1);
    CHECK(p.corretto(LT, 0.02) == 0);
    // una levetta che non si è mossa resta com'è di serie
    Taratore u;
    i.assi = {};
    for (int k = 0; k < 120; ++k) u.guarda(i, 1.0 / 60);
    u.chiudi();
    CHECK(u.risultato().corretto(RX, 1) == 1);
    CHECK(u.risultato().corretto(RX, -0.5) == doctest::Approx(-0.5));
}

TEST_CASE("comandi: un volante mai visto si insegna e ne esce una mappa") {
    Grezzo g;                                                       // sterzo sull'asse 0, pedali che partono da +1 e scendono, una croce
    g.assi = {0, 1, 1}, g.pulsanti.assign(8, false), g.croci = {0};
    Insegnante x(g);
    const auto tieni = [&](double s) { for (double t = 0; t < s; t += 1.0 / 60) x.guarda(g, 1.0 / 60); };
    const auto asse = [&](std::size_t k, double v) { const double r = g.assi[k]; g.assi[k] = v, tieni(0.3), g.assi[k] = r, tieni(0.3); };
    const auto pulsante = [&](std::size_t k) { g.pulsanti[k] = true, tieni(0.7), g.pulsanti[k] = false, tieni(0.3); };
    asse(0, 0.9), asse(1, -1), asse(2, -1);
    for (std::size_t k = 0; k < 4; ++k) pulsante(k);
    x.indietro(), tieni(0.2), pulsante(3);                         // ci si ripensa: l'ultimo si rifà
    pulsante(5), pulsante(4), pulsante(6);
    CHECK(x.qui() == 10);
    x.salta();
    for (const int c : {1, 2, 4, 8}) g.croci[0] = c, tieni(0.3), g.croci[0] = 0, tieni(0.3);
    while (!x.finito()) { const auto q = x.qui(); x.salta(); REQUIRE(x.qui() == q + 1); }
    CHECK(x.mappa() == "leftx:a0,righttrigger:a1~,lefttrigger:a2~,a:b0,b:b1,x:b2,y:b3,rightshoulder:b5,leftshoulder:b4,start:b6,dpup:h0.1,dpright:h0.2,dpdown:h0.4,dpleft:h0.8");
}

TEST_CASE("comandi: la vibrazione racconta motore, cambio e colpi, e a zero tace") {
    Regole r;
    QuadroSonoro q;
    SuonoAuto& a = q.auto_[0];
    a.acceso = true, a.omega = 300, a.volume = 1;
    Vibrazione v;
    const auto dopo = [&](int marcia) { return v.avanza(1.0 / 60, q, marcia, r); };
    dopo(1);
    CHECK(dopo(1).basso + dopo(1).alto < 0.02);                    // a mezzo regime il pad sta zitto
    CHECK(dopo(2).basso > 0.1);
    for (int i = 0; i < 20; ++i) dopo(2);
    q.urti = 1, q.colpo = 12;
    const Scossa forte = dopo(2);
    CHECK(forte.basso > 0.5);
    for (int i = 0; i < 60; ++i) dopo(2);
    CHECK(dopo(2).basso < 0.05);
    a.gomme = 1;
    CHECK(dopo(2).alto > 0.2);
    a.gomme = 0, a.omega = a.massimo, a.carico = 1;
    CHECK(dopo(2).alto > 0.1);
    r.vibra = 0, q.urti = 2;
    CHECK(dopo(3).basso == 0);
    CHECK(dopo(3).alto == 0);
}

TEST_CASE("comandi: le righe di aiuto dicono i tasti veri") {
    LibroComandi libro = LibroComandi::carica("");
    Legenda l(libro);
    CHECK(l.testo("{partenza} PER PARTIRE") == "SPAZIO PER PARTIRE");
    libro.tasti[idx(Azione::partenza)] = {tasto("P"), 0};
    CHECK(l.testo("{partenza} PER PARTIRE") == "P PER PARTIRE");
    l.mostra(&libro.profilo(muta()), true);
    CHECK(l.testo("{partenza} PER PARTIRE") == "A PER PARTIRE");
    CHECK(l.misura("{suono} SUONO") == 0);                         // sul pad il suono non ha un tasto: la voce sparisce
    CHECK(l.misura("{suono} SUONO   {vista} VISTA") == l.misura("{vista} VISTA"));
    l.mostra(nullptr, false);
    CHECK(l.misura("{suono} SUONO") > 0);
}

TEST_CASE("comandi: la schermata si usa tutta con il pad, e un tasto cambiato resta cambiato") {
    Mani m(MENU);
    const Apparecchio a = muta();
    const Legenda leg(m.libro);
    SchermataComandi s(m.libro, m.l, leg);
    Tela t;
    const auto quadro = [&] { m.l.leggi(m.i, 1.0 / 60), s.avanza(1.0 / 60, m.i, &a, {}), m.i.quadro_nuovo(); };
    const auto batti = [&](Controllo c) { m.i.premi(c), quadro(), m.i.lascia(c), quadro(), quadro(); };
    quadro(), s.disegna(t);
    batti(Controllo::rb);
    REQUIRE(s.pagina() == SchermataComandi::Pagina::azioni);
    for (int i = 0; i < static_cast<int>(idx(Azione::vista)); ++i) batti(Controllo::giu);
    REQUIRE(s.riga() == static_cast<int>(idx(Azione::vista)));
    m.i.premi(Controllo::a), quadro();
    REQUIRE(s.cattura());
    quadro(), s.disegna(t);
    m.i.lascia(Controllo::a), quadro();                             // l'A che apre la cattura non è la risposta
    REQUIRE(s.cattura());
    m.i.premi(Controllo::rs), quadro(), m.i.lascia(Controllo::rs), quadro();
    CHECK(!s.cattura());
    CHECK(m.libro.profilo(a).pad[idx(Azione::vista)][0] == Controllo::rs);
    m.i.premi(40), quadro(), m.i.lascia(40), quadro(), quadro();    // dalla tastiera, poi si lascia scadere
    REQUIRE(s.cattura());
    for (int i = 0; i < 380; ++i) quadro();
    CHECK(!s.cattura());
    CHECK(!s.finita());
    batti(Controllo::rb);
    REQUIRE(s.pagina() == SchermataComandi::Pagina::regolazioni);
    const double prima = m.libro.profilo(a).regole.curva_sterzo;
    batti(Controllo::destra), s.disegna(t);
    CHECK(m.libro.profilo(a).regole.curva_sterzo == doctest::Approx(prima + 0.1));
    batti(Controllo::a);                                            // conferma rimette il valore del preset
    CHECK(m.libro.profilo(a).regole.curva_sterzo == doctest::Approx(prima));
    // si scorre tutto senza cadere fuori, con e senza pad
    for (int i = 0; i < 40; ++i) batti(Controllo::giu), s.disegna(t);
    m.l.profilo(nullptr), m.i = {};
    for (const auto p : {SchermataComandi::Pagina::pad, SchermataComandi::Pagina::azioni, SchermataComandi::Pagina::regolazioni}) {
        s.vai(p);
        for (int i = 0; i < 6; ++i) { m.l.leggi(m.i, 1.0 / 60), s.avanza(1.0 / 60, m.i, nullptr, {}), s.disegna(t), m.i.quadro_nuovo(); if (i % 2) m.i.lascia(81); else m.i.premi(81); }
    }
    m.i = {}, m.i.premi(41), m.l.leggi(m.i, 1.0 / 60), s.avanza(1.0 / 60, m.i, nullptr, {});
    CHECK(s.finita());
}

TEST_CASE("comandi: con il pad dal gioco non si esce per sbaglio") {
    Partita p = Partita::nuova();
    LibroComandi libro = LibroComandi::carica("");
    Legenda l(libro);
    Garage g(p);
    g.legenda(l), l.mostra(&libro.profilo(muta()), true);
    g.premi(Garage::Tasto::indietro);
    CHECK(g.uscita() == Garage::Uscita::resta);
    g.premi(Garage::Tasto::indietro);
    CHECK(g.uscita() == Garage::Uscita::chiudi);
    Tela t;
    g.disegna(t), g.clicca(920, 480);
    CHECK(g.uscita() == Garage::Uscita::opzioni);
    // le righe di aiuto più lunghe stanno nello schermo, da tastiera e con ogni pad
    std::vector<std::string> righe;
    for (const char* f : {"garage.cpp", "garage_diario.cpp", "garage_officina.cpp", "garage_pista.cpp", "garage_usato.cpp", "strumenti.cpp", "gara.cpp", "comandi_schermo.cpp"}) {
        std::ifstream in(std::string(OCTANE_SORGENTI) + "/" + f);
        REQUIRE(in);
        for (std::string r; std::getline(in, r);)
            for (std::size_t i = r.find("\"{"); i != std::string::npos; i = r.find("\"{", i + 1)) righe.push_back(r.substr(i + 1, r.find('"', i + 1) - i - 1));
    }
    CHECK(righe.size() > 12);
    for (const Preset& q : libro.libreria()) {
        Apparecchio a = muta();
        a.vid = static_cast<std::uint16_t>(1 + (&q - libro.libreria().data())), libro.usa(a, q.id), l.mostra(&libro.profilo(a), true);
        for (const auto& r : righe) { CAPTURE(q.id); CAPTURE(r); CHECK(l.misura(r) < 950); }
    }
    l.mostra(nullptr, false);
    for (const auto& r : righe) { CAPTURE(r); CHECK(l.misura(r) < 950); }
}
