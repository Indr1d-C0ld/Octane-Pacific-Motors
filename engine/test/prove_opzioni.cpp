// Prove delle impostazioni, della velocità di gioco e delle mod.

#include <cmath>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <random>
#include <set>
#include <sstream>

#include "doctest/doctest.h"
#include "gara.hpp"
#include "garage.hpp"
#include "guida.hpp"
#include "impostazioni.hpp"
#include "impostazioni_schermo.hpp"
#include "economia.hpp"
#include "grafica/dati.hpp"
#include "legenda.hpp"
#include "mod.hpp"
#include "mod_schermo.hpp"
#include "pacco.hpp"
#include "piloti.hpp"
#include "usato.hpp"
#include "notifiche.hpp"
#include "partita.hpp"
#include "suono.hpp"

using namespace octane;

namespace {
const std::string DATI = OCTANE_DATI;
struct Cartella {                                  // una per prova, e alla fine non resta niente
    std::filesystem::path dove;
    Cartella() { std::random_device c; dove = std::filesystem::temp_directory_path() / ("octane_opzioni_" + std::to_string(c()) + "_" + std::to_string(c())); std::filesystem::create_directories(dove); }
    ~Cartella() { std::error_code e; std::filesystem::remove_all(dove, e); }
    std::string file(const std::string& n) const { return (dove / n).string(); }
};
struct DiSerie { DiSerie() { impostazioni() = Impostazioni{}; } ~DiSerie() { impostazioni() = Impostazioni{}; } };
}  // namespace

TEST_CASE("impostazioni: ogni voce ha nome, spiegazione e un valore di partenza che esiste") {
    std::set<std::string> visti;
    std::set<V> voci;
    const Carattere piccolo = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt");
    for (const auto& r : voci_impostazioni()) {
        CAPTURE(r.nome);
        CHECK(voci.insert(r.v).second);
        CHECK(std::string(r.spiega).size() > 20);
        CHECK(&voce(r.v) == &r);
        if (r.apre) continue;
        CHECK(visti.insert(std::string(nome_pagina(r.pagina)) + "." + r.id).second);
        CHECK((r.da < r.a && r.serie >= r.da && r.serie <= r.a));
        CHECK((r.serie - r.da) % r.passo == 0);
        if (!*r.unita) CHECK(static_cast<int>(r.scelte.size()) == r.a - r.da + 1);
        else CHECK(r.scelte.empty());
    }
    CHECK(voci.size() == QUANTE_VOCI);
}

TEST_CASE("impostazioni: si salvano a parole, si rileggono uguali, e i numeri strani restano nei limiti") {
    const Cartella c;
    Impostazioni a = Impostazioni::carica(c.file("impostazioni.toml"));
    int k = 0;
    for (const auto& r : voci_impostazioni()) if (!r.apre) a.metti(r.v, r.da + (++k % ((r.a - r.da) / r.passo + 1)) * r.passo);
    a.salva();
    CHECK(Impostazioni::carica(c.file("impostazioni.toml")) == a);
    std::ofstream(c.file("impostazioni.toml")) << "[gioco]\nvelocita = 9999\naiuti = \"miei\"\nvista = \"DALL'ALTO\"\n[audio]\ngenerale = -3\nmotore = \"forte\"\n[video]\nluminosita = 103\n";
    const Impostazioni b = Impostazioni::carica(c.file("impostazioni.toml"));
    CHECK(b.di(V::velocita) == 200);
    CHECK(b.di(V::aiuti) == 3);
    CHECK(b.di(V::vista) == 0);
    CHECK(b.di(V::generale) == 0);
    CHECK(b.di(V::motore) == 100);
    CHECK(b.di(V::luminosita) == 105);
    std::ofstream(c.file("impostazioni.toml")) << "[gioco\nvelocita = ";
    const Impostazioni d = Impostazioni::carica(c.file("impostazioni.toml"));
    CHECK(d == Impostazioni{});
    CHECK(!d.avviso().empty());
    CHECK(std::filesystem::exists(c.file("impostazioni.toml.rovinato")));
}

TEST_CASE("impostazioni: dalla schermata si cambia, si ripristina una voce, una pagina, tutto") {
    const Cartella c;
    Impostazioni i = Impostazioni::carica(c.file("i.toml"));
    SchermataImpostazioni s(i, Legenda::di_serie(), 1);
    Tela t;
    for (int p = 0; p < static_cast<int>(PaginaImpostazioni::N); ++p) {
        s.vai(static_cast<PaginaImpostazioni>(p));
        const auto* prima = s.qui();
        do {
            s.disegna(t);
            const auto* v = s.qui();
            if (v && !v->apre && v->v != V::schermo) {
                CAPTURE(v->nome);
                const int era = i.di(v->v);
                s.cambia(era == v->a && *v->unita ? -1 : 1);
                CHECK(i.di(v->v) != era);
                CHECK(Impostazioni::carica(c.file("i.toml")).di(v->v) == i.di(v->v));   // vale ed è già scritto
                s.avanza(0.1), (void)s.suono();
                s.ripristina();
                CHECK(i.di(v->v) == v->serie);
                s.cambia(v->serie == v->a && *v->unita ? -1 : 1);
            }
            s.sposta(1);
        } while (s.qui() != prima);
    }
    CHECK(!(i == Impostazioni{}));
    s.vai(PaginaImpostazioni::video, 99);                       // l'ultima riga: tutte, e chiede due volte
    s.conferma();
    CHECK(!(i == Impostazioni{}));
    s.conferma();
    CHECK(i == Impostazioni{});
    s.vai(PaginaImpostazioni::gioco, 99), s.sposta(-2);
    REQUIRE(s.qui());
    CHECK(s.qui()->v == V::mod);
    s.conferma();
    CHECK(s.apre() == V::mod);
    s.vai(PaginaImpostazioni::video);
    s.sposta(1);
    REQUIRE(s.qui()->v == V::schermo);
    s.cambia(1);
    CHECK(i.di(V::schermo) == 0);                               // c'è uno schermo solo
}

TEST_CASE("impostazioni: i volumi si sentono, uno per uno, e a quelli di serie il suono è quello di sempre") {
    const auto forte = [](const QuadroSonoro& q, const Volumi& v) {
        Sintesi s;
        s.volumi(v), s.ricevi(q);
        std::vector<float> n(48000);
        s.suona(n.data(), 24000);
        double e = 0;
        for (const float x : n) e += static_cast<double>(x) * static_cast<double>(x);
        return std::sqrt(e / static_cast<double>(n.size()));
    };
    QuadroSonoro motore, gomme, vento, folla, mare, lui;
    for (auto* q : {&motore, &gomme, &vento, &folla, &mare, &lui}) for (auto& a : q->auto_) a.volume = 0;
    motore.auto_[0].volume = 1, motore.auto_[0].omega = 300, motore.auto_[0].acceso = true, motore.auto_[0].carico = 1;
    lui.auto_[1] = motore.auto_[0], lui.auto_[1].lato = 0.9;
    gomme.auto_[0].volume = 1, gomme.auto_[0].gomme = 0.8;
    vento.vento = 45, folla.folla = 1, mare.mare = 1;
    const auto zero = [](float Volumi::*q) { Volumi v; v.*q = 0; return v; };
    CHECK(forte(motore, {}) > 0.02);
    Volumi nessuno; nessuno.motore = nessuno.soffio = 0;
    CHECK(forte(motore, nessuno) < 1e-3);
    CHECK(forte(motore, zero(&Volumi::gomme)) == doctest::Approx(forte(motore, {})));
    CHECK(forte(gomme, zero(&Volumi::gomme)) < 1e-4);
    CHECK(forte(vento, zero(&Volumi::vento)) < 1e-4);
    CHECK(forte(folla, zero(&Volumi::folla)) < 1e-4);
    CHECK(forte(mare, zero(&Volumi::mare)) < 1e-4);
    CHECK(forte(lui, zero(&Volumi::rivale)) < 1e-4);
    CHECK(forte(lui, zero(&Volumi::motore)) == doctest::Approx(forte(lui, {})));
    CHECK(forte(motore, zero(&Volumi::generale)) == 0);
    Volumi mono; mono.stereo = false;
    Sintesi s;
    s.volumi(mono), s.ricevi(lui);
    std::vector<float> n(9600);
    s.suona(n.data(), 4800);
    bool uguali = true;
    for (std::size_t i = 0; i < n.size(); i += 2) uguali = uguali && n[i] == n[i + 1];
    CHECK(uguali);
}

TEST_CASE("impostazioni: i cartellini degli obiettivi aspettano il garage, o non escono") {
    const DiSerie serie;
    Partita p = Partita::nuova();
    const Obiettivo* o = &Obiettivi::del_gioco().tutti.front();
    Tela pulita, t;
    const auto disegnato = [&](const Notifiche& n) { t = pulita, n.disegna(t); return std::memcmp(t.dati(), pulita.dati(), static_cast<std::size_t>(LARGHEZZA_TELA) * ALTEZZA_TELA) != 0; };
    Notifiche n;
    n.mostra(*o), n.per_strada(true);
    impostazioni().metti(V::annunci, 1);
    n.avanza(0.2, p), n.avanza(0.2, p);
    CHECK(!disegnato(n));
    CHECK(n.rintocchi() == 0);
    n.per_strada(false), n.avanza(0.2, p), n.avanza(0.2, p);
    CHECK(disegnato(n));
    CHECK(n.rintocchi() == 1);
}

TEST_CASE("velocita: a metà ritmo la fisica fa gli stessi passi e la gara finisce con lo stesso tempo") {
    const Allestimento a = Allestimento::di_serie("ford_mustang_fastback_1965");
    const auto corsa = [&](double k) {
        Gara g(a, Allestimento::di_serie("dodge_charger_daytona_1969"), {}, 5);
        ComandiGiocatore c;
        c.gas = 1;
        for (int i = 0; i < 20000 && !g.finita(); ++i) g.guida().ritmo(k), g.avanza(1.0 / 64 * k, c, false);   // sessantaquattresimi: in binario sono esatti, e la somma non si sporca
        REQUIRE(g.finita());
        return std::array<double, 3>{g.mio().tempo(), g.mio().v_quarto, g.suo().tempo()};
    };
    const auto pieno = corsa(1), meta = corsa(0.5), doppio = corsa(2);
    for (std::size_t i = 0; i < 3; ++i) { CHECK(pieno[i] == doctest::Approx(meta[i]).epsilon(1e-9)); CHECK(pieno[i] == doctest::Approx(doppio[i]).epsilon(1e-9)); }
}

TEST_CASE("velocita: basta un momento al rallentatore e la corsa si segna a parte") {
    Guida g(Allestimento::di_serie("ford_mustang_fastback_1965"), "litoranea");
    CHECK(g.marca().empty());
    g.ritmo(1.5), g.ritmo(1);
    CHECK(g.marca().empty());
    g.ritmo(0.9), g.ritmo(1);
    CHECK(g.marca() == "lento");
}

TEST_CASE("velocita: i primati a parte non toccano quelli veri, le somme sì, e si salvano") {
    const Cartella c;
    Partita p = Partita::carica(c.file("partita.toml"));
    const std::string id = p.attiva().tipo->id;
    p.diario.primato(id, "collina_min", 30), p.diario.primato(id, "kmh_max", 150);
    CHECK(p.cronometro(16, 140));
    p.diario.a_parte = "lento";
    CHECK(p.diario.primato(id, "collina_min", 25));
    CHECK(!p.diario.primato(id, "collina_min", 26));
    CHECK(p.diario.di(id, "collina_min") == 25);
    p.diario.primato(id, "kmh_max", 200);
    p.conta("vittorie");
    CHECK(p.diario.primato("", "cassa_max", 5000));             // i soldi non sanno a che velocità sono arrivati
    CHECK(p.cronometro(14, 160));
    CHECK(!p.cronometro(15, 160));
    p.diario.a_parte.clear();
    CHECK(p.diario.di(id, "collina_min") == 30);
    CHECK(p.diario.di(id, "kmh_max") == 150);
    CHECK(p.diario.di("", "cassa_max") == 5000);
    CHECK(p.attiva().record == 16);
    CHECK(p.attiva().primato("lento").s == 14);
    CHECK(p.attiva().primato("mod").s == 0);
    p.salva();
    const Partita q = Partita::carica(c.file("partita.toml"));
    CHECK(q.attiva().record == doctest::Approx(16));
    CHECK(q.attiva().primato("lento").s == doctest::Approx(14));
    CHECK(q.attiva().primato("lento").kmh == doctest::Approx(160));
    CHECK(q.diario.conti == p.diario.conti);
}

TEST_CASE("velocita: gli aiuti MIEI sono quelli regolati, e non valgono come Esperto") {
    const DiSerie serie;
    Guida g(Allestimento::di_serie("ford_mustang_fastback_1965"), "litoranea");
    impostazioni().metti(V::sterzo, 30), impostazioni().metti(V::cambio, 1);
    g.aiuti(2), g.cambia_aiuti();
    CHECK(g.aiuti() == 0);                                      // chi non li ha scelti non li incontra
    impostazioni().metti(V::aiuti, 3);
    g.aiuti(2), g.cambia_aiuti();
    CHECK(g.aiuti() == 3);
    CHECK(std::string(g.nome_aiuti()) == "MIEI");
    CHECK(g.mia().pilota.aiuti().sterzo == doctest::Approx(0.3));
    CHECK(g.mia().pilota.aiuti().cambio_automatico);
}

// ---------------------------------------------------------------- le mod

namespace {
struct Banco_mod {                                 // una cartella di mod vuota, e alla fine il gioco torna com'era
    Cartella c;
    GestoreMod g{GestoreMod::Cartelle{DATI, std::filesystem::path(DATI).parent_path() / "mod", c.dove / "mod"}};
    ~Banco_mod() { strati_dati("", {}), frasi_dati({}); }
    void scrivi(const std::string& rel, const std::string& testo) {
        const auto p = c.dove / "mod" / rel;
        std::filesystem::create_directories(p.parent_path());
        std::ofstream(p, std::ios::binary) << testo;
    }
    void mod(const std::string& id, const std::string& altro = "") { scrivi(id + "/cartellino.toml", "nome = \"" + id + "\"\n" + altro), g.rileggi(); }
    const Mod& prova(const std::string& id) { g.accendi(id, true), g.applica(); return *g.trova(id); }
};
bool contiene(const std::string& s, const std::string& x) { return s.find(x) != std::string::npos; }
double di_lavoro(std::clock_t da) { return static_cast<double>(std::clock() - da) / CLOCKS_PER_SEC; }   // secondi di processore: con il computer carico l'orologio va avanti anche se il gioco è svelto
}  // namespace

TEST_CASE("mod: quelle che arrivano con il gioco vanno, da sole e tutte insieme, e spente non lasciano niente") {
    Banco_mod b;
    REQUIRE(b.g.tutte().size() >= 5);
    std::vector<std::string> ids;
    for (const Mod& m : b.g.tutte()) ids.push_back(m.id);
    for (const auto& id : ids) {
        CAPTURE(id);
        b.g.solo({id}), b.g.applica();
        CHECK(b.g.trova(id)->errore == "");
        CHECK(b.g.trova(id)->in_uso);
        CHECK_FALSE(b.g.trova(id)->descrizione.empty());
        CHECK_FALSE(b.g.da_applicare());
        for (const auto& n : b.g.trova(id)->note) { CAPTURE(n); CHECK_FALSE(contiene(n, "non conosce")); CHECK_FALSE(contiene(n, "non legge")); }
    }
    b.g.solo(ids), b.g.applica();
    for (const Mod& m : b.g.tutte()) { CAPTURE(m.id); CAPTURE(m.errore); CHECK(m.in_uso); }
    CHECK(economia().cassa == 400);
    CHECK(economia().in_officina(100) == 125);
    CHECK(tradotta("GIORNO 12") == "DAY 12");
    CHECK(tradotta("  GIORNO 12 ") == "  DAY 12 ");
    const Esemplare e = Esemplare::nuovo("mustang_fastback_leggera"), v = Esemplare::nuovo("ford_mustang_fastback_1965");
    CHECK(e.scheda(e.montati).telaio.massa < v.scheda(v.montati).telaio.massa - 150);
    CHECK(e.colore == "alluminio_nudo");
    const auto piloti = carica_piloti(DATI + "/piloti.toml");
    const auto june = std::find_if(piloti.begin(), piloti.end(), [](const Rivale& r) { return r.id == "june"; });
    REQUIRE(june != piloti.end());
    CHECK((june - 1)->id == "luna");
    CHECK(FoglioCose::carica(DATI + "/sprite/piloti").ha("june_ride"));
    CHECK(coperto("auto/mustang_fastback_leggera."));
    CHECK_FALSE(coperto("auto/ford_mustang_fastback_1965."));
    b.g.spegni_tutte(), b.g.applica();
    CHECK(economia().cassa == 950);
    CHECK(tradotta("GIORNO 12") == "GIORNO 12");
    CHECK(carica_piloti(DATI + "/piloti.toml").size() == piloti.size() - 1);
    CHECK_THROWS(Esemplare::nuovo("mustang_fastback_leggera"));
}

TEST_CASE("mod: i ritocchi cambiano, contano, aggiungono, tolgono, e chi viene dopo vince") {
    Banco_mod b;
    const std::string A = "auto/ford_falcon_1963.toml";
    const double massa = Esemplare::nuovo("ford_falcon_1963").tipo->scheda.telaio.massa;
    b.scrivi("uno/ritocchi/" + A, "[telaio]\nmassa_kg = \"- 10\"\n[auto]\nnome = \"Uno\"\n"), b.mod("uno");
    b.scrivi("due/ritocchi/" + A, "[telaio]\nmassa_kg = \"- 15\"\n[auto]\nnome = \"Due\"\n"), b.mod("due");
    b.g.solo({"uno", "due"}), b.g.applica();
    CHECK(b.g.trova("due")->errore == "");
    CHECK(Esemplare::nuovo("ford_falcon_1963").tipo->scheda.telaio.massa == doctest::Approx(massa - 25));
    CHECK(Esemplare::nuovo("ford_falcon_1963").tipo->scheda.nome == "Due");
    CHECK(std::any_of(b.g.trova("due")->note.begin(), b.g.trova("due")->note.end(), [](const auto& n) { return contiene(n, "auto.nome") && contiene(n, "uno"); }));
    b.g.solo({"due", "uno"}), b.g.applica();
    CHECK(Esemplare::nuovo("ford_falcon_1963").tipo->scheda.nome == "Uno");

    b.scrivi("tre/ritocchi/piloti.toml", "[[pilota]]\nid = \"dick\"\n_togli = true\n[[pilota]]\nid = \"greta\"\nborsa = 77\n"), b.mod("tre");
    b.g.solo({"tre"}), b.g.applica();
    CHECK(b.g.trova("tre")->errore == "");
    const auto p = carica_piloti(DATI + "/piloti.toml");
    CHECK(p.front().borsa == 77);
    CHECK(std::none_of(p.begin(), p.end(), [](const Rivale& r) { return r.id == "dick"; }));
    CHECK(p.front().sfida.size() > 10);              // il resto di Greta è rimasto

    const auto prima = Usato::di("ford_falcon_1963").proposte.size();
    b.scrivi("quattro/ritocchi/usato/ford_falcon_1963.toml", "[[annuncio]]\n_svuota = true\nchi = \"maestra\"\ntesto = \"Una sola.\"\nstato = [0.5, 0.6]\nstoria = \"Sola.\"\n"), b.mod("quattro");
    b.g.solo({"quattro"}), b.g.applica();
    CHECK(b.g.trova("quattro")->errore == "");
    CHECK(prima > 1);
    CHECK(Usato::di("ford_falcon_1963").proposte.size() == 1);
}

TEST_CASE("mod: una sbagliata resta ferma, dice dove, e le altre vanno") {
    Banco_mod b;
    const auto prova = [&](const std::string& id, const std::string& file, const std::string& testo, std::vector<std::string> dice, const std::string& cartellino = "") {
        CAPTURE(id);
        if (!file.empty()) b.scrivi(id + "/" + file, testo);
        b.mod(id, cartellino);
        b.g.solo({"tempi_duri", id}), b.g.applica();
        const Mod& m = *b.g.trova(id);
        CHECK_FALSE(m.in_uso);
        CAPTURE(m.errore);
        CHECK_FALSE(m.errore.empty());
        for (const auto& d : dice) { CAPTURE(d); CHECK(contiene(m.errore, d)); }
        CHECK_FALSE(contiene(m.errore, DATI + "/"));
        CHECK(b.g.trova("tempi_duri")->in_uso);
        CHECK(economia().cassa == 400);              // l'altra è rimasta al suo posto
    };
    prova("a-virgole", "ritocchi/regole.toml", "[paga]\ngiorno_di_lavoro = \n", {"ritocchi/regole.toml", "riga 2"});
    prova("a-tipo", "ritocchi/auto/ford_falcon_1963.toml", "[motore]\npotenza_hp = \"tanta\"\n", {"auto/ford_falcon_1963.toml", "motore.potenza_hp", "un numero"});
    prova("a-conto", "ritocchi/auto/ford_falcon_1963.toml", "[motore]\npotenza_hp = \"* molto\"\n", {"motore.potenza_hp", "conto"});
    prova("a-tabella", "ritocchi/auto/ford_falcon_1963.toml", "motore = 3\n", {"motore", "una tabella"});
    prova("a-manca", "ritocchi/auto/ford_inventata_1970.toml", "[motore]\npotenza_hp = 3\n", {"ford_inventata_1970", "nessun file"});
    prova("a-monca", "dati/auto/ford_inventata_1970.toml", "[auto]\nnome = \"x\"\n", {"ford_inventata_1970", "manca", "eredita"});
    prova("a-regole", "ritocchi/regole.toml", "[partenza]\nrimessa = [\"ford_che_non_ce\"]\n", {"ford_che_non_ce"});
    prova("a-pilota", "ritocchi/piloti.toml", "[[pilota]]\nid = \"nuovo\"\nnome = \"NUOVO\"\n", {"nuovo", "manca"});
    prova("a-togli", "ritocchi/piloti.toml", "[[pilota]]\nid = \"nessuno\"\n_togli = true\n", {"nessuno"});
    prova("a-ordine", "ritocchi/piloti.toml", "[[pilota]]\nid = \"greta\"\n_cancella = true\n", {"_cancella"});
    prova("a-png", "dati/sprite/passo_cielo.png", "non è un png", {"passo_cielo"});
    prova("a-pal", "dati/palette/tramonto.pal", "corta", {"tramonto.pal"});
    prova("a-obiettivo", "ritocchi/obiettivi.toml", "[[impresa]]\nid = \"x\"\nnome = \"X\"\ncategoria = \"boh\"\nconta = \"km\"\ntesto = \"x\"\n", {"boh"});
    prova("a-bisogno", "", "", {"manca_tutto"}, "richiede = [\"manca_tutto\"]\n");
    prova("a-litigio", "", "", {"Tempi duri"}, "esclude = [\"tempi_duri\"]\n");
    prova("a-testi", "testi.toml", "[frasi]\n\"GIORNO\" = \"DAY #\"\n", {"testi.toml", "#"});
    // scritti male in tutti i modi: un errore, mai una caduta
    int n = 0;
    for (const char* male : {"[[[", "[", "[[", "[paga", "[[paga]", "[]", "[[ ]]", "[.]", "[paga.]", "= 3", "a", "a.", "a = ", "a = [", "a = [1,", "a = {", "a = { b", "a = { = 1 }", "a = \"", "a = \"\"\"", "a = '", "\"", "\"a\\", "a = 1 b = 2", "a = 1\na = 2", "a = \"\\u12\"", "a = 0x", "a = 1e", "a = 1979-", "]", "\xff\xfe", "a = \"\xc3\"", "a = \x01"}) {
        const std::string id = "b-" + std::to_string(n++);
        prova(id, "ritocchi/regole.toml", male, {"regole.toml"});
        b.scrivi(id + "/ritocchi/regole.toml", ""), b.scrivi(id + "/testi.toml", male), b.scrivi(id + "/cartellino.toml", male);
        CHECK_NOTHROW(b.g.rileggi());
        CHECK_FALSE(b.g.trova(id)->errore.empty());
    }
    b.scrivi("Maiuscola/cartellino.toml", "nome = \"x\"\n"), b.g.rileggi();
    CHECK(contiene(b.g.trova("Maiuscola")->errore, "minuscole"));
    std::filesystem::create_directories(b.c.dove / "mod" / "vuota"), b.g.rileggi();
    CHECK(contiene(b.g.trova("vuota")->errore, "cartellino.toml"));
}

TEST_CASE("mod: un valore rovinato a caso in qualunque file non fa mai cadere il gioco") {
    Banco_mod b;
    b.mod("caso");
    const auto da_fuori = [](const char* nome, int normale) { const char* v = std::getenv(nome); return v ? std::atoi(v) : normale; };   // per cercare più a lungo: OCTANE_GIRI=2000 OCTANE_SEME=7
    const int giri = da_fuori("OCTANE_GIRI", 70);
    std::mt19937 r(static_cast<unsigned>(da_fuori("OCTANE_SEME", 1965)));
    const std::vector<std::string> strani{"-1", "0", "1e300", "nan", "\"\"", "[]", "true", "999999999", "{}", "[[]]", "\"greta\"", "-0.0001", "1e8", "2147483647", "-2147483648", "\"* 1e9\"", "[0, 0, 0]", "\"\\\"\""};
    std::vector<std::string> file;
    for (const std::string& f : b.g.elenco()) if (f.ends_with(".toml")) file.push_back(f);
    int ferme = 0, vive = 0;
    for (int giro = 0; giro < giri; ++giro) {
        const std::string f = file[r() % file.size()];
        const std::clock_t da = std::clock();
        std::vector<std::string> righe;
        std::istringstream s(b.g.testo(f));
        for (std::string x; std::getline(s, x);) righe.push_back(x);
        std::size_t k = r() % righe.size();
        for (int q = 0; q < 200 && (righe[k].empty() || righe[k][0] == '#' || righe[k].find(" = ") == std::string::npos); ++q) k = r() % righe.size();
        if (const auto u = righe[k].find(" = "); u != std::string::npos) righe[k] = r() % 5 ? righe[k].substr(0, u + 3) + strani[r() % strani.size()] : "";
        std::string tutto;
        for (const auto& x : righe) tutto += x + "\n";
        std::filesystem::remove_all(b.c.dove / "mod" / "caso" / "dati");
        b.scrivi("caso/dati/" + f, tutto);
        CAPTURE(f); CAPTURE(righe[k]);
        b.g.solo({"caso"});
        CHECK_NOTHROW(b.g.applica());
        const Mod& m = *b.g.trova("caso");
        CHECK(m.in_uso == m.errore.empty());
        ++(m.in_uso ? vive : ferme);
        if (!m.in_uso) continue;                     // passata: allora il gioco ci deve andare davvero
        Partita p = Partita::carica(b.c.file("mai_salvata.toml"));
        p.salva();
        CHECK_NOTHROW(Partita::carica(b.c.file("mai_salvata.toml")));
        std::filesystem::remove(b.c.dove / "mai_salvata.toml");
        Garage g(p);
        Tela t;
        for (const auto stanza : {Garage::Stanza::piazzale, Garage::Stanza::officina, Garage::Stanza::pista, Garage::Stanza::usato, Garage::Stanza::passo}) g.vai(stanza), g.avanza(0.1), g.disegna(t);
        CHECK(di_lavoro(da) < 90);   // e senza restare fermo a disegnare
    }
    MESSAGE("ferme " << ferme << ", accettate " << vive);
    CHECK(ferme > 5);
    CHECK(vive > 3);
}

namespace {
// Un PNG senza compressione di un solo colore. `troppi`: byte in più di quelli che servono alle sue misure
std::string png_piatto(int w, int h, std::size_t troppi = 0) {
    std::string s = "\x89PNG\r\n\x1a\n";
    const auto quattro = [](std::size_t n) { std::string x; for (int k = 3; k >= 0; --k) x += static_cast<char>(n >> (8 * k) & 255); return x; };
    const auto pezzo = [&](const char* nome, const std::string& d) { s += quattro(d.size()) + nome + d + std::string(4, '\0'); };
    pezzo("IHDR", quattro(static_cast<std::size_t>(w)) + quattro(static_cast<std::size_t>(h)) + std::string("\x08\x03\0\0\0", 5));
    pezzo("PLTE", std::string(768, '\x20'));
    std::string z = "\x78\x01";
    for (std::size_t n = static_cast<std::size_t>(w + 1) * static_cast<std::size_t>(h) + troppi; n > 0;) {
        const std::size_t q = std::min<std::size_t>(n, 65535);
        n -= q;
        z += static_cast<char>(n == 0), z += static_cast<char>(q & 255), z += static_cast<char>(q >> 8), z += static_cast<char>(~q & 255), z += static_cast<char>(~q >> 8 & 255), z += std::string(q, '\0');
    }
    pezzo("IDAT", z + std::string(4, '\0')), pezzo("IEND", "");
    return s;
}
}  // namespace

TEST_CASE("mod: quelle che facevano cadere o bloccare il gioco restano ferme e dicono perché") {
    Banco_mod b;
    const auto prova = [&](const std::string& id, const std::string& file, const std::string& testo, const std::string& dice) {
        CAPTURE(id);
        b.scrivi(id + "/" + file, testo), b.mod(id);
        const std::clock_t da = std::clock();
        CHECK_NOTHROW(b.prova(id));
        CHECK(di_lavoro(da) < 60);   // prima erano minuti, o per sempre
        const Mod& m = *b.g.trova(id);
        CAPTURE(m.errore);
        CHECK_FALSE(m.in_uso);
        CHECK(contiene(m.errore, dice));
        b.g.butta(id);
    };
    const std::string MUSTANG = "ritocchi/officina/ford_mustang_fastback_1965.toml", FALCON = "ford_falcon_1963.toml";
    const auto pezzo = [](const std::string& cambia) { return "[[pezzo]]\nid = \"cambio\"\nscelte = [ { nome = \"NUOVO\", prezzo = 10, testo = \"x\", cambia = [\"" + cambia + "\"] } ]\n"; };
    prova("c-rapporti", MUSTANG, pezzo("trasmissione.rapporti = "), "manca il valore");
    prova("c-rapporto-zero", MUSTANG, pezzo("trasmissione.rapporti = 0 0 0"), "trasmissione.rapporti");
    prova("c-massa", MUSTANG, pezzo("telaio.massa * 0"), "telaio.massa");
    prova("c-potenza", MUSTANG, pezzo("motore.potenza * -1"), "motore.potenza");
    prova("c-infinito", MUSTANG, pezzo("telaio.massa * 1e308"), "telaio.massa");
    prova("c-bloccante", MUSTANG, pezzo("trasmissione.autobloccante = true"), "si o no");
    prova("c-barili", "ritocchi/luoghi/passoalto.toml", "barili = 2000000000\n", "barili");
    prova("c-volante", "ritocchi/abitacoli/" + FALCON, "[volante]\nr = 1e8\n", "volante.r");
    prova("c-razze", "ritocchi/abitacoli/" + FALCON, "[volante]\nr = 900\n", "volante");
    prova("c-modello", "ritocchi/modelli/" + FALCON, "passo = 200\n", "passo");
    {
        std::string t = b.g.testo("modelli/" + FALCON) + "\n[[tubo]]\nraggio = 0.02\ncolore = \"cromo\"\n";
        prova("c-tubo", "dati/modelli/" + FALCON, t, "tubo");
    }
    // i fogli di disegni
    const auto foglio = [&](const std::string& id, const std::string& fgl, const std::string& png, const std::string& dice) {
        b.scrivi(id + "/dati/sprite/passo+mia.png", png);
        prova(id, "dati/sprite/passo+mia.fgl", fgl, dice);
    };
    foglio("c-ritaglio", "folla_1_0 96 2147483647 0 20 20 5 19\n", png_piatto(64, 64), "esce dal foglio");
    foglio("c-ancora", "folla_1_0 96 0 0 20 20 2147483647 19\n", png_piatto(64, 64), "esce dal foglio");
    foglio("c-misura", "folla_1_0 1e-30 0 0 20 20 5 19\n", png_piatto(64, 64), "folla_1_0");
    foglio("c-gonfio", "folla_1_0 96 0 0 20 20 5 19\n", png_piatto(64, 64, 300000), "più dati");
    foglio("c-enorme", "folla_1_0 96 0 0 20 20 5 19\n", png_piatto(16384, 1).replace(20, 4, std::string("\0\1\0\0", 4)), "troppo grande");
    // un TOML fatto apposta per far cadere chi lo legge
    std::string profondo = "a";
    for (int i = 0; i < 200000; ++i) profondo += ".a";
    prova("c-punti", "ritocchi/regole.toml", profondo + " = 1\n", "troppi punti");
    prova("c-parentesi", "ritocchi/regole.toml", "a = " + std::string(200000, '['), "troppe parentesi");
    prova("c-tabelle", "ritocchi/regole.toml", "a = " + [] { std::string s; for (int i = 0; i < 9000; ++i) s += "{a="; return s; }(), "troppe parentesi");
    prova("c-pesante", "ritocchi/regole.toml", std::string(5u << 20, '#'), "troppo grande");
    // e gli obiettivi scritti a metà
    const auto obiettivo = [](const std::string& conta, const std::string& soglia) { return "[[impresa]]\nid = \"x\"\nnome = \"X\"\ncategoria = \"strada\"\nconta = \"" + conta + "\"\nsoglia = " + soglia + "\ntesto = \"x\"\n"; };
    prova("c-modelli", "ritocchi/obiettivi.toml", obiettivo("modelli:km", "3"), "modelli:conto:quanto");
    prova("c-modelli-x", "ritocchi/obiettivi.toml", obiettivo("modelli:km:x", "3"), "modelli:conto:quanto");
    prova("c-soglia", "ritocchi/obiettivi.toml", obiettivo("km", "0"), "soglia");

    // anche dal cartellino, che si legge a ogni avvio
    for (const std::string& male : {profondo + " = 1\n", std::string(1u << 20, ' ')}) {
        b.scrivi("d-cartellino/cartellino.toml", male);
        CHECK_NOTHROW(b.g.rileggi());
        CHECK_FALSE(b.g.trova("d-cartellino")->errore.empty());
    }
    // i punti dentro una stringa o un commento non contano, e nemmeno quelli di trentadue nomi diversi
    std::string buono = "# " + profondo.substr(0, 400) + "\nnome = \"" + std::string(300, '.') + "\"\nautore = '" + std::string(90, '[') + "'\n";
    b.scrivi("e-buona/cartellino.toml", buono), b.g.rileggi();
    CHECK(b.g.trova("e-buona")->errore == "");
}

TEST_CASE("mod: un foglio che ridisegna un solo fotogramma lascia gli altri al loro posto") {
    Banco_mod b;
    const FoglioCose prima = FoglioCose::carica(DATI + "/sprite/passo");
    b.scrivi("folla/dati/sprite/passo+mia.png", png_piatto(64, 64)), b.scrivi("folla/dati/sprite/passo+mia.fgl", "folla_1_0 96 0 0 20 20 5 19\nnuova_0 40 20 20 9 9 4 8\nnuova_1 40 30 20 9 9 4 8\n"), b.mod("folla");
    REQUIRE(b.prova("folla").errore == "");
    const FoglioCose dopo = FoglioCose::carica(DATI + "/sprite/passo");
    CHECK(dopo.quante() == prima.quante() + 2);
    CHECK(dopo.cosa(dopo.trova("folla_1_0")).misure.size() == 1);
    CHECK(dopo.trova("nuova_1") == dopo.trova("nuova_0") + 1);
    int in_fila = 0;
    for (int i = 0; i < prima.quante(); ++i) {               // chi disegna prende «folla_1_0» e va avanti di uno: i fotogrammi devono restare vicini
        const std::string& n = prima.cosa(i).nome;
        if (!n.ends_with("_0")) continue;
        for (int k = 1; prima.ha(n.substr(0, n.size() - 1) + std::to_string(k)); ++k, ++in_fila) {
            CAPTURE(n); CAPTURE(k);
            CHECK(dopo.trova(n.substr(0, n.size() - 1) + std::to_string(k)) - dopo.trova(n) == k);
        }
    }
    CHECK(in_fila > 10);
}

TEST_CASE("mod: i nomi che servono al gestore, o che Windows non dà, non si possono prendere") {
    Banco_mod b;
    for (const std::string id : {"unione", "cestino", "pacchetti"}) {
        CAPTURE(id);
        Pacco p;
        p.voci = {{id + "/cartellino.toml", "nome = \"X\"\n"}};
        std::ofstream(b.c.dove / "x.zip", std::ios::binary) << p.zip();
        std::string dove;
        CHECK_NOTHROW(dove = b.g.importa(b.c.dove / "x.zip"));   // entra con un altro nome, e la cartella del gestore resta sua
        CHECK(dove != id);
        CHECK(b.g.trova(id) == nullptr);
        REQUIRE(b.g.trova(dove) != nullptr);
        CHECK(b.g.trova(dove)->errore == "");
        CHECK(b.g.trova(b.g.crea(id))->id != id);
    }
    for (const std::string id : {"con", "nul", "com1", "in_corso"}) {
        CAPTURE(id);
        CHECK(b.g.crea(id) != id);
    }
}

TEST_CASE("mod: chi importa un pacchetto lo ritrova spento, anche se ne sostituisce una accesa") {
    Banco_mod b;
    const std::string id = b.g.crea("Prova");
    b.g.ritocca(id, "regole.toml", {"paga", "presenza"}, "7");
    const std::string pacchetto = b.g.esporta(id);
    b.g.accendi(id, true);
    REQUIRE(b.g.importa(pacchetto) == id);
    CHECK_FALSE(b.g.trova(id)->accesa);
    b.g.rileggi();
    CHECK_FALSE(b.g.trova(id)->accesa);
}

TEST_CASE("mod: se il gioco cade mentre ne prova una, alla ripartenza si spegne solo quella") {
    Cartella c;
    const GestoreMod::Cartelle dove{DATI, std::filesystem::path(DATI).parent_path() / "mod", c.dove / "mod"};
    struct Fine { ~Fine() { strati_dati("", {}), frasi_dati({}); } } fine;
    std::string scritto;
    {
        GestoreMod g(dove);
        g.accendi("tempi_duri", true), g.accendi("june", true);
        g.applica([&](const std::string& nome) {             // a metà della prova: quello che si troverebbe se il gioco cadesse qui
            std::getline(std::ifstream(c.dove / "mod" / "in_corso"), scritto);
            CHECK(g.trova(scritto)->nome == nome);
        });
        std::getline(std::ifstream(c.dove / "mod" / "in_corso"), scritto);
        CHECK(scritto == "");                                // provate tutte: se cade adesso non si sa di chi è la colpa
    }
    std::ofstream(c.dove / "mod" / "in_corso") << "june\n";
    {
        GestoreMod g(dove);
        CHECK_FALSE(g.trova("june")->accesa);
        CHECK(g.trova("tempi_duri")->accesa);
        CHECK(contiene(g.avviso(), "june"));
    }
    CHECK_FALSE(std::filesystem::exists(c.dove / "mod" / "in_corso"));
    // senza mod non si apre nemmeno la cartella: è la via d'uscita se una non lascia partire il gioco
    std::ofstream(c.dove / "mod" / "in_corso") << "\n";
    {
        GestoreMod g(dove, false);
        CHECK(g.tutte().empty());
        CHECK_NOTHROW(g.applica());
        g.chiudi();
    }
    CHECK(std::filesystem::exists(c.dove / "mod" / "in_corso"));
}

TEST_CASE("mod: se la cartella non si scrive il gioco parte lo stesso") {
    Cartella c;
    std::ofstream(c.dove / "mod") << "un file al posto della cartella";
    const GestoreMod::Cartelle dove{DATI, std::filesystem::path(DATI).parent_path() / "mod", c.dove / "mod"};
    struct Fine { ~Fine() { strati_dati("", {}), frasi_dati({}); } } fine;
    std::unique_ptr<GestoreMod> g;
    REQUIRE_NOTHROW(g = std::make_unique<GestoreMod>(dove));
    CHECK(g->tutte().size() >= 5);
    CHECK_NOTHROW(g->solo({"tempi_duri"}));
    CHECK_NOTHROW(g->applica());
    CHECK_NOTHROW((void)g->da_applicare());
    CHECK_NOTHROW(g->chiudi());
}

TEST_CASE("mod: l'auto e i pezzi di una mod spenta aspettano in deposito e tornano") {
    Banco_mod b;
    const std::string file = b.c.file("partita.toml");
    b.g.solo({"fastback_leggera"}), b.g.applica();
    {
        Partita p = Partita::carica(file);
        Esemplare e = Esemplare::nuovo("mustang_fastback_leggera");
        const int i = e.tipo->catalogo.trova("camme"), k = e.tipo->catalogo.pezzi[static_cast<std::size_t>(i)].trova("A MANO, UN PEZZO SOLO");
        REQUIRE(k > 0);
        e.km = 1234, e.scorte[static_cast<std::size_t>(i)][static_cast<std::size_t>(k)] = true;
        p.rimessa = {e}, p.scelta = 0, p.libretti["greta"].presi.push_back(e);
        p.salva();
    }
    b.g.solo({}), b.g.applica();
    for (int volta = 0; volta < 2; ++volta) {
        Partita p = Partita::carica(file);
        CHECK(p.deposito.size() == 2);
        REQUIRE_FALSE(p.rimessa.empty());            // intanto si gira con quelle di partenza
        CHECK(p.rimessa.front().tipo->id == "ford_mustang_fastback_1965");
        CHECK(p.libretti["greta"].presi.empty());
        p.salva();
    }
    b.g.solo({"fastback_leggera"}), b.g.applica();
    Partita p = Partita::carica(file);
    CHECK(p.deposito.empty());
    REQUIRE(p.rimessa.back().tipo->id == "mustang_fastback_leggera");
    CHECK(p.rimessa.back().km == doctest::Approx(1234));
    CHECK(p.libretti["greta"].presi.size() == 1);

    // un pezzo che c'è solo con la mod, su un'auto che c'è sempre
    b.scrivi("pezzo/ritocchi/officina/ford_falcon_1963.toml", "[[pezzo]]\nid = \"scarico\"\nscelte = [ { nome = \"TROMBONE\", prezzo = 10, testo = \"x\", cambia = [\"motore.resa * 1.01\"] } ]\n"), b.mod("pezzo");
    b.g.solo({"pezzo"}), b.g.applica();
    REQUIRE(b.g.trova("pezzo")->errore == "");
    const auto scarico = [](const Esemplare& e) { return static_cast<std::size_t>(e.tipo->catalogo.trova("scarico")); };
    {
        Esemplare e = Esemplare::nuovo("ford_falcon_1963");
        const std::size_t i = scarico(e);
        e.montati[i] = e.tipo->catalogo.pezzi[i].trova("TROMBONE"), e.scorte[i][static_cast<std::size_t>(e.montati[i])] = true;
        p.rimessa = {e}, p.scelta = 0, p.salva();
    }
    b.g.solo({}), b.g.applica();
    {
        Partita q = Partita::carica(file);
        CHECK(q.rimessa.front().sospesi.size() == 1);
        CHECK(q.rimessa.front().montati[scarico(q.rimessa.front())] == 0);
        q.salva();
    }
    b.g.solo({"pezzo"}), b.g.applica();
    const Partita q = Partita::carica(file);
    const std::size_t i = scarico(q.rimessa.front());
    CHECK(q.rimessa.front().sospesi.empty());
    CHECK(q.rimessa.front().scorte[i][static_cast<std::size_t>(q.rimessa.front().tipo->catalogo.pezzi[i].trova("TROMBONE"))]);
}

TEST_CASE("mod: si creano, si copiano, si esportano, si importano, e un pacchetto cattivo resta fuori") {
    Banco_mod b;
    const std::string id = b.g.crea("La mia Mod più bella!");
    CHECK(id == "la-mia-mod-pi-bella");
    CHECK(b.g.trova(id)->nome == "La mia Mod più bella!");
    CHECK(b.g.crea("La mia Mod più bella!") != id);
    b.g.ritocca(id, "auto/ford_falcon_1963.toml", {"motore", "potenza_hp"}, "123"), b.g.ritocca(id, "auto/ford_falcon_1963.toml", {"motore", "potenza_hp"}, "124");
    b.g.ritocca(id, "piloti.toml", {"pilota", "greta", "borsa"}, "99");
    CHECK(b.prova(id).errore == "");
    CHECK(carica_piloti(DATI + "/piloti.toml").front().borsa == 99);
    CHECK_THROWS(b.g.ritocca(id, "auto/ford_falcon_1963.toml", {"motore", "potenza_hp"}, "= boh ["));
    CHECK_THROWS(b.g.ritocca(id, "../fuori.toml", {"x"}, "1"));
    CHECK_THROWS(b.g.ritocca("june", "regole.toml", {"paga", "presenza"}, "1"));   // quelle del gioco non si toccano
    b.g.copia_dato(id, "venditori.toml");
    CHECK_THROWS(b.g.copia_dato(id, "venditori.toml"));
    CHECK_THROWS(b.g.copia_dato(id, "../../etc/passwd"));
    const std::string copia = b.g.copia("june");
    CHECK_FALSE(b.g.trova(copia)->compresa);
    CHECK(b.g.trova(copia)->dati.size() == 2);

    const std::string pacchetto = b.g.esporta(id);
    b.g.butta(id);
    CHECK(b.g.trova(id) == nullptr);
    CHECK_FALSE(std::filesystem::is_empty(b.c.dove / "mod" / "cestino"));
    CHECK(b.g.importa(pacchetto) == id);
    CHECK_FALSE(b.g.trova(id)->accesa);
    CHECK(b.g.trova(id)->ritocchi.size() == 2);
    CHECK(b.prova(id).errore == "");
    CHECK(b.g.importa(pacchetto) == id);             // una seconda volta la sostituisce

    const auto cattivo = [&](std::vector<Pacco::Voce> v) {
        Pacco p;
        p.voci = std::move(v);
        std::ofstream(b.c.dove / "x.zip", std::ios::binary) << p.zip();
        const auto prima = b.g.tutte().size();
        CHECK_THROWS(b.g.importa(b.c.dove / "x.zip"));
        CHECK(b.g.tutte().size() == prima);
        CHECK_FALSE(std::filesystem::exists(b.c.dove / "mod" / ".in_arrivo"));
    };
    cattivo({{"m/cartellino.toml", "nome=\"x\""}, {"m/../../fuori.toml", "x"}});
    cattivo({{"m/cartellino.toml", "nome=\"x\""}, {"m/dati/programma.exe", "x"}});
    cattivo({{"m/cartellino.toml", "nome=\"x\""}, {"m/avvia.sh", "x"}});
    cattivo({{"m/leggimi.txt", "x"}});
    std::ofstream(b.c.dove / "x.zip", std::ios::binary) << "PK che non è";
    CHECK_THROWS(b.g.importa(b.c.dove / "x.zip"));
    CHECK_FALSE(std::filesystem::exists(b.c.dove / "fuori.toml"));
}

TEST_CASE("mod: ordine e accensione si ricordano, e dopo una chiusura brutta ripartono spente") {
    Cartella c;
    const GestoreMod::Cartelle dove{DATI, std::filesystem::path(DATI).parent_path() / "mod", c.dove / "mod"};
    struct Fine { ~Fine() { strati_dati("", {}), frasi_dati({}); } } fine;
    {
        GestoreMod g(dove);
        g.accendi("tempi_duri", true), g.sposta("tempi_duri", -10), g.applica();
        CHECK(std::filesystem::exists(c.dove / "mod" / "in_corso"));
        g.chiudi();
    }
    {
        GestoreMod g(dove);
        CHECK(g.tutte().front().id == "tempi_duri");
        CHECK(g.trova("tempi_duri")->accesa);
        CHECK(g.avviso().empty());
        g.applica();                                 // e qui il gioco cade
    }
    GestoreMod g(dove);
    CHECK_FALSE(g.trova("tempi_duri")->accesa);
    CHECK_FALSE(g.avviso().empty());
    CHECK_FALSE(GestoreMod(dove).trova("tempi_duri")->accesa);
    std::ofstream(c.dove / "mod" / "ordine.toml") << "[[[";
    CHECK_FALSE(GestoreMod(dove).avviso().empty());
}

TEST_CASE("mod: dalla schermata si accende, si cambia un numero, si copia, si legge la guida") {
    Banco_mod b;
    SchermataMod s(b.g, Legenda::di_serie());
    Tela t;
    REQUIRE(s.scegli("june"));
    s.conferma();
    CHECK(b.g.trova("june")->accesa);
    s.disegna(t), s.conferma();
    CHECK_FALSE(b.g.trova("june")->accesa);
    REQUIRE(s.apri("auto/ford_falcon_1963.toml"));
    for (int k = 0; k < 400 && b.g.trova("la-mia-mod") == nullptr; ++k) s.lato(1), s.sposta(1);   // la prima riga che è un numero crea la mod e ci scrive
    REQUIRE(b.g.trova("la-mia-mod"));
    CHECK(s.lavoro() == "la-mia-mod");
    CHECK(b.g.trova("la-mia-mod")->ritocchi == std::vector<std::string>{"auto/ford_falcon_1963.toml"});
    for (int k = 0; k < 40; ++k) s.lato(1), s.sposta(1);
    s.disegna(t), s.conferma();
    CHECK(b.g.trova("la-mia-mod")->dati.size() == 1);
    REQUIRE(s.apri("piloti.toml"));
    for (int k = 0; k < 60; ++k) s.sposta(1), s.lato(-1);
    s.disegna(t);
    CHECK(b.g.trova("la-mia-mod")->ritocchi.size() == 2);
    REQUIRE(s.apri("sprite/piloti.png"));
    s.disegna(t);
    s.vai(SchermataMod::Pagina::guida), s.disegna(t);
    for (int k = 0; k < 30; ++k) s.lato(1), s.disegna(t);
    s.vai(SchermataMod::Pagina::mie);
    for (int k = 0; k < 2 * s.righe(); ++k) {        // ogni bottone di ogni riga, con il mouse, dovunque caschi
        s.sposta(1), s.disegna(t);
        for (int y = 20; y < 540; y += 37) for (int x = 20; x < 960; x += 97) s.clicca(x, y), s.disegna(t);
    }
    b.g.applica();
    for (const Mod& m : b.g.tutte()) { CAPTURE(m.id); CHECK(m.in_uso == (m.accesa && m.errore.empty())); }
}
