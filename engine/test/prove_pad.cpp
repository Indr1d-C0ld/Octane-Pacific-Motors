// Prove delle periferiche con un pad finto: SDL lo tratta come uno vero, dal collegamento alla vibrazione.

#include <SDL3/SDL.h>

#include <algorithm>
#include <cmath>

#include "comandi.hpp"
#include "doctest/doctest.h"
#include "grafica/palette.hpp"
#include "grafica/tela.hpp"
#include "piattaforma/finestra.hpp"
#include "piattaforma/periferiche.hpp"

using namespace octane;

namespace {

struct Banco {   // SDL acceso, un pad finto e le periferiche che lo guardano
    struct Scosse { int quante = 0; Uint16 basso = 0, alto = 0; } scosse;
    SDL_JoystickID id = 0;
    SDL_Joystick* dita = nullptr;
    Periferiche p;
    Banco() { REQUIRE(SDL_Init(SDL_INIT_GAMEPAD | SDL_INIT_EVENTS)); }
    ~Banco() { stacca(); }
    void attacca(Uint16 vid, Uint16 pid, const char* nome, int assi, int pulsanti, int croci) {
        SDL_VirtualJoystickDesc d;
        SDL_INIT_INTERFACE(&d);
        d.type = SDL_JOYSTICK_TYPE_UNKNOWN, d.vendor_id = vid, d.product_id = pid, d.name = nome;
        d.naxes = static_cast<Uint16>(assi), d.nbuttons = static_cast<Uint16>(pulsanti), d.nhats = static_cast<Uint16>(croci), d.userdata = &scosse;
        d.Rumble = [](void* u, Uint16 b, Uint16 a) { auto& s = *static_cast<Scosse*>(u); ++s.quante, s.basso = b, s.alto = a; return true; };
        id = SDL_AttachVirtualJoystick(&d);
        REQUIRE_MESSAGE(id != 0, SDL_GetError());
        dita = SDL_OpenJoystick(id);
        REQUIRE(dita);
    }
    void stacca() {
        if (dita) SDL_CloseJoystick(dita), dita = nullptr;
        if (id) SDL_DetachVirtualJoystick(id), id = 0;
    }
    const Ingressi& quadro() {
        p.quadro_nuovo();
        SDL_UpdateJoysticks();
        for (SDL_Event e; SDL_PollEvent(&e);) p.segui(e);
        return p.leggi();
    }
    bool mio() const { return p.attivo() && p.attivo()->id == id; }
};

}  // namespace

TEST_CASE("il Muta via cavo si riconosce e ogni tasto è al suo posto") {
    const LibroComandi libro = LibroComandi::carica("");
    Banco b;
    for (const Preset& p : libro.libreria()) for (const auto& s : p.riconosce) b.p.mappa(s, p.mappa);
    b.quadro();
    b.attacca(0x2563, 0x0526, "TRUST GXT 542, FINTO", 6, 15, 1);
    b.quadro();
    b.p.usa(b.id);
    REQUIRE(b.mio());
    CHECK(b.p.attivo()->noto);
    CHECK(b.p.attivo()->sigla() == "2563:0526");
    CHECK(libro.riconosci(*b.p.attivo()).id == "trust_gxt_542_muta");
    for (const auto& [k, c] : {std::pair{0, Controllo::a}, {1, Controllo::b}, {3, Controllo::x}, {4, Controllo::y}, {6, Controllo::lb}, {7, Controllo::rb}, {10, Controllo::back}, {11, Controllo::start}, {12, Controllo::home}, {13, Controllo::ls}, {14, Controllo::rs}}) {
        CAPTURE(k);
        SDL_SetJoystickVirtualButton(b.dita, k, true);
        const Ingressi i = b.quadro();
        CHECK(std::count(i.pulsanti.begin(), i.pulsanti.end(), true) == 1);
        CHECK(i.pulsanti[idx(c)]);
        CHECK(i.pulsanti_scesi[idx(c)]);
        if (c == Controllo::home) SDL_Delay(260);                    // SDL tiene giù il tasto Home almeno un quarto di secondo, sennò il sistema non lo vede
        SDL_SetJoystickVirtualButton(b.dita, k, false);
        CHECK(!b.quadro().pulsanti[idx(c)]);
    }
    for (const auto& [h, c] : {std::pair{SDL_HAT_UP, Controllo::su}, {SDL_HAT_RIGHT, Controllo::destra}, {SDL_HAT_DOWN, Controllo::giu}, {SDL_HAT_LEFT, Controllo::sinistra}}) {
        SDL_SetJoystickVirtualHat(b.dita, 0, static_cast<Uint8>(h));
        CHECK(b.quadro().pulsanti[idx(c)]);
    }
    SDL_SetJoystickVirtualHat(b.dita, 0, SDL_HAT_CENTERED);
    SDL_SetJoystickVirtualAxis(b.dita, 0, 32767), SDL_SetJoystickVirtualAxis(b.dita, 1, -32768), SDL_SetJoystickVirtualAxis(b.dita, 4, -32768), SDL_SetJoystickVirtualAxis(b.dita, 5, 32767);
    const Ingressi i = b.quadro();
    CHECK(i.assi[LX] == doctest::Approx(1));
    CHECK(i.assi[LY] == doctest::Approx(-1));
    CHECK(i.assi[RT] == doctest::Approx(0));                        // il grilletto a riposo sta in fondo al suo asse
    CHECK(i.assi[LT] == doctest::Approx(1));
}

TEST_CASE("premuto e lasciato nello stesso quadro si sente lo stesso") {
    Banco b;
    b.p.mappa("2563:0526", LibroComandi::carica("").preset("trust_gxt_542_muta").mappa);
    b.attacca(0x2563, 0x0526, "FINTO", 6, 15, 1), b.quadro(), b.p.usa(b.id);
    REQUIRE(b.mio());
    SDL_SetJoystickVirtualButton(b.dita, 7, true), SDL_UpdateJoysticks(), SDL_SetJoystickVirtualButton(b.dita, 7, false);
    const Ingressi i = b.quadro();
    CHECK(i.pulsanti_scesi[idx(Controllo::rb)]);
    CHECK(!i.pulsanti[idx(Controllo::rb)]);
}

TEST_CASE("vibra, si rinnova, si ferma; staccato non fa cadere niente") {
    Banco b;
    b.p.mappa("2563:0526", LibroComandi::carica("").preset("trust_gxt_542_muta").mappa);
    b.attacca(0x2563, 0x0526, "FINTO", 6, 15, 1), b.quadro(), b.p.usa(b.id);
    REQUIRE(b.mio());
    CHECK(b.p.attivo()->vibra);
    b.p.vibra(0.5, 1.0);
    CHECK(b.scosse.basso == doctest::Approx(32767).epsilon(0.01));
    CHECK(b.scosse.alto == 65535);
    const int prima = b.scosse.quante;
    for (int i = 0; i < 20; ++i) b.p.vibra(0.5, 1.0);
    CHECK(b.scosse.quante <= prima + 1);                             // uguale a prima: non si intasa la radio
    b.p.vibra(0, 0);
    CHECK(b.scosse.basso == 0);
    SDL_SetJoystickVirtualButton(b.dita, 0, true), b.quadro();
    b.stacca();
    const Ingressi i = b.quadro();
    CHECK(b.p.perso());
    CHECK(!i.pulsanti[idx(Controllo::a)]);
    b.p.vibra(1, 1);
    b.quadro();
    CHECK(!b.p.perso());
}

TEST_CASE("un volante sconosciuto si collega, si insegna e da lì in poi è un pad come gli altri") {
    Banco b;
    b.attacca(0x1234, 0x5678, "VOLANTE FINTO", 3, 10, 1);
    SDL_SetJoystickVirtualAxis(b.dita, 1, 32767), SDL_SetJoystickVirtualAxis(b.dita, 2, 32767);
    b.quadro(), b.p.usa(b.id);
    REQUIRE(b.mio());
    if (b.p.attivo()->noto) { MESSAGE("SDL si inventa una mappa per gli sconosciuti: niente da insegnare"); return; }
    CHECK(b.p.grezzo().assi.size() == 3);
    CHECK(b.p.grezzo().pulsanti.size() == 10);
    SDL_SetJoystickVirtualButton(b.dita, 2, true), b.quadro();
    CHECK(b.p.grezzo().pulsanti[2]);
    SDL_SetJoystickVirtualButton(b.dita, 2, false), b.quadro();
    b.p.mappa("1234:5678", "leftx:a0,righttrigger:a1~,lefttrigger:a2~,a:b0,b:b1,start:b6");
    b.quadro();
    REQUIRE(b.mio());
    CHECK(b.p.attivo()->noto);
    CHECK(b.quadro().assi[RT] == doctest::Approx(0));
    SDL_SetJoystickVirtualAxis(b.dita, 1, -32768), SDL_SetJoystickVirtualButton(b.dita, 1, true);
    const Ingressi i = b.quadro();
    CHECK(i.assi[RT] == doctest::Approx(1));
    CHECK(i.assi[LT] == doctest::Approx(0));
    CHECK(i.pulsanti[idx(Controllo::b)]);
}

TEST_CASE("finestra: l'immagine riempie, nelle tre maniere") {
    const auto e = [](Riquadro r, float x, float y, float w, float h) { return r.x == x && r.y == y && r.w == w && r.h == h; };
    CHECK(e(riquadro(1920, 1080, Aspetto::in_proporzione), 0, 0, 1920, 1080));
    CHECK(e(riquadro(1366, 768, Aspetto::in_proporzione), 0, 0, 1365, 768));
    CHECK(e(riquadro(2560, 1080, Aspetto::in_proporzione), 320, 0, 1920, 1080));
    CHECK(e(riquadro(1280, 1024, Aspetto::in_proporzione), 0, 152, 1280, 720));
    CHECK(e(riquadro(1280, 1024, Aspetto::stirata), 0, 0, 1280, 1024));
    CHECK(e(riquadro(1900, 1000, Aspetto::multipli_interi), 470, 230, 960, 540));
    CHECK(e(riquadro(3840, 2160, Aspetto::multipli_interi), 0, 0, 3840, 2160));
    CHECK(riquadro(640, 480, Aspetto::multipli_interi).w == 640);   // più piccola della tela: si vede tutta lo stesso
}

TEST_CASE("finestra: i colori di serie sono quelli della tavolozza, e le regolazioni fanno quello che dicono") {
    const std::uint32_t c = 0xffc04020u;
    Aspetto a;
    CHECK(corretto(c, a) == c);
    a.saturazione = 0;
    const std::uint32_t g = corretto(c, a);
    CHECK((g >> 16 & 255) == (g & 255));
    a = {}, a.luminosita = 1.5;
    CHECK((corretto(c, a) >> 8 & 255) == 96);
    a = {}, a.contrasto = 0.5;
    CHECK((corretto(0xff000000u, a) & 255) == 64);
    a = {}, a.gamma = 2;
    CHECK(corretto(0xffffffffu, a) == 0xffffffffu);
    CHECK((corretto(c, a) & 255) > 0x20);
    for (a = {}, a.occhi = 1; a.occhi <= 3; ++a.occhi) {
        CHECK(std::abs(static_cast<int>(corretto(0xff808080u, a) & 255) - 128) <= 4);      // i grigi non prendono colore
        CHECK(corretto(0xffff0000u, a) != corretto(0xff00ff00u, a));
    }
}

TEST_CASE("finestra: a ogni misura si vede la tela intera, e il mouse trova il pixel giusto") {
    Tela t;
    const Palette p = Palette::carica(std::string(OCTANE_DATI) + "/palette/tramonto.pal");
    t.rettangolo_pieno(0, 0, LARGHEZZA_TELA, ALTEZZA_TELA, 40);
    t.rettangolo_pieno(0, 0, 20, 20, 200), t.rettangolo_pieno(LARGHEZZA_TELA - 20, ALTEZZA_TELA - 20, 20, 20, 120);
    Aspetto a;
    a.vsync = false, a.misura = 1;
    Finestra f("prova", a);
    Finestra::Copia c;
    f.copia(&c);
    for (const int misura : {1, 2, 3})
        for (int modo = 0; modo < 3; ++modo)
            for (int pixel = 0; pixel < 3; ++pixel)
                for (int righe = 0; righe < 2; ++righe) {
                    CAPTURE(misura); CAPTURE(modo); CAPTURE(pixel);
                    a.misura = misura, a.riempimento = modo, a.pixel = pixel, a.righe = righe;
                    f.aspetto(a);
                    for (SDL_Event e; SDL_PollEvent(&e);) {}
                    f.presenta(t, p);
                    REQUIRE(c.w == 480 * (misura + 1));
                    const Riquadro q = riquadro(c.w, c.h, modo);
                    const auto lo = [&](float x, float y) { return c.argb[static_cast<std::size_t>(q.y + y * q.h / ALTEZZA_TELA) * static_cast<std::size_t>(c.w) + static_cast<std::size_t>(q.x + x * q.w / LARGHEZZA_TELA)] | 0xff000000u; };
                    CHECK(lo(10, 10) == (p.argb(200) | 0xff000000u));
                    CHECK(lo(950, 530) == (p.argb(120) | 0xff000000u));
                    CHECK(lo(480, 270) == (p.argb(40) | 0xff000000u));
                    SDL_Event e{};
                    e.type = SDL_EVENT_MOUSE_BUTTON_DOWN, e.button.windowID = 1;
                    e.button.x = q.x + 700.5f * q.w / LARGHEZZA_TELA, e.button.y = q.y + 100.5f * q.h / ALTEZZA_TELA;
                    f.sulla_tela(e);
                    CHECK(e.button.x == 700);
                    CHECK(e.button.y == 100);
                }
    a = {}, a.vsync = false, a.intero = true;                    // schermo intero, qualunque misura abbia
    f.aspetto(a), f.presenta(t, p);
    CHECK((c.w >= 960 || c.h >= 540));
    a.intero = false, f.aspetto(a), f.presenta(t, p);
    CHECK(c.w > 0);
}
