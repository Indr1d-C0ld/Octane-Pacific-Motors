// Prove delle periferiche con un pad finto: SDL lo tratta come uno vero, dal collegamento alla vibrazione.

#include <SDL3/SDL.h>

#include <algorithm>
#include <cmath>

#include "comandi.hpp"
#include "doctest/doctest.h"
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
