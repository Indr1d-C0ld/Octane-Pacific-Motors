// OCTANE, simulatore. Guida libera sulla Litoranea.
//   octane [--auto id] [--colore nome] [--rivale id|nessuno] [--da m] [--vista nome]
//   octane --foto cartella [...]    senza finestra: guida da solo e scrive un'immagine a ogni istante chiesto con --a 5,12,20 (s)
//                                   [--vista inseguimento|abitacolo|fianco|tutte] [--velocita km/h] [--lancio km/h] [--pulita]

#include <SDL3/SDL.h>

#include <chrono>
#include <ctime>
#include <filesystem>
#include <iostream>
#include <sstream>

#include "guida.hpp"
#include "piattaforma/finestra.hpp"

using namespace octane;

namespace {

struct Pad {
    SDL_Gamepad* p = nullptr;
    ~Pad() { if (p) SDL_CloseGamepad(p); }
    double asse(SDL_GamepadAxis a) const {
        const double v = p ? SDL_GetGamepadAxis(p, a) / 32767.0 : 0.0;
        return std::abs(v) < 0.10 ? 0.0 : (v - (v > 0 ? 0.10 : -0.10)) / 0.90;
    }
};

int gioca(Guida& g) {
    Finestra f("OCTANE");
    Tela t;
    Pad pad;
    double prima = Finestra::secondi(), sterzo = 0;
    bool automatico = false, pausa = false, strumenti = true;
    struct Conto {   // alla chiusura dice com'è andata
        long quadri = 0;
        double somma = 0, migliore = 1e9, peggiore = 0;
        ~Conto() { if (quadri) std::cout << quadri << " quadri, disegno in media " << somma / static_cast<double>(quadri) << " ms, migliore " << migliore << ", peggiore " << peggiore << " ms\n"; }
    } conto;
    while (true) {
        int leva = 0;
        for (SDL_Event e; SDL_PollEvent(&e);) {
            if (e.type == SDL_EVENT_QUIT) return 0;
            if (e.type == SDL_EVENT_GAMEPAD_ADDED && !pad.p) pad.p = SDL_OpenGamepad(e.gdevice.which);
            if (e.type == SDL_EVENT_GAMEPAD_REMOVED && pad.p && SDL_GetGamepadID(pad.p) == e.gdevice.which) SDL_CloseGamepad(pad.p), pad.p = nullptr;
            if (e.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN) {
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER) ++leva;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_LEFT_SHOULDER) --leva;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_NORTH) g.cambia_inquadratura();
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_START) pausa = !pausa;
            }
            if (e.type != SDL_EVENT_KEY_DOWN || e.key.repeat) continue;
            switch (e.key.key) {
                case SDLK_ESCAPE: return 0;
                case SDLK_E: ++leva; break;
                case SDLK_Q: --leva; break;
                case SDLK_V: g.cambia_inquadratura(); break;
                case SDLK_F1: g.cambia_aiuti(); break;
                case SDLK_F2: strumenti = !strumenti; break;
                case SDLK_F11: f.schermo_intero(); break;
                case SDLK_G: automatico = !automatico; break;
                case SDLK_R: g.soccorso(); break;
                case SDLK_P: pausa = !pausa; break;
                default: break;
            }
        }
        const double ora = Finestra::secondi(), dt = std::min(0.05, ora - prima);
        prima = ora;
        ComandiGiocatore c;
        if (automatico) c = g.pilota_automatico(27.0);
        else {
            const bool* k = SDL_GetKeyboardState(nullptr);
            const double voluto = (k[SDL_SCANCODE_LEFT] || k[SDL_SCANCODE_A] ? 1.0 : 0.0) - (k[SDL_SCANCODE_RIGHT] || k[SDL_SCANCODE_D] ? 1.0 : 0.0);
            const double passo = (voluto == 0.0 || voluto * sterzo < 0 ? 5.5 : 2.6) * dt;   // il tasto è tutto o niente, le mani no
            sterzo += std::clamp(voluto - sterzo, -passo, passo);
            const double stick = -pad.asse(SDL_GAMEPAD_AXIS_LEFTX);
            c.sterzo = stick != 0.0 ? stick * std::abs(stick) : sterzo;
            c.gas = std::max(k[SDL_SCANCODE_UP] || k[SDL_SCANCODE_W] ? 1.0 : 0.0, pad.asse(SDL_GAMEPAD_AXIS_RIGHT_TRIGGER));
            c.freno = std::max(k[SDL_SCANCODE_DOWN] || k[SDL_SCANCODE_S] ? 1.0 : 0.0, pad.asse(SDL_GAMEPAD_AXIS_LEFT_TRIGGER));
            c.freno_a_mano = k[SDL_SCANCODE_SPACE] || (pad.p && SDL_GetGamepadButton(pad.p, SDL_GAMEPAD_BUTTON_SOUTH)) ? 1.0 : 0.0;
            c.frizione = k[SDL_SCANCODE_LSHIFT] ? 1.0 : 0.0;
        }
        c.cambio = std::clamp(leva, -1, 1);
        if (!pausa) g.avanza(dt, c);
        g.disegna(t, strumenti);
        const double ms = 1000 * (Finestra::secondi() - ora);
        ++conto.quadri, conto.somma += ms, conto.migliore = std::min(conto.migliore, ms), conto.peggiore = std::max(conto.peggiore, ms);
        f.presenta(t, g.palette());
    }
}

}  // namespace

int main(int argc, char** argv) try {
    std::string auto_id = "ford_mustang_fastback_1965", colore, foto, vista = "inseguimento", istanti = "8", rivale = "dodge_charger_daytona_1969";
    float da = 12.0f;
    double velocita = 100, lancio = 0;
    bool pulita = false;
    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        const auto prossimo = [&] { return i + 1 < argc ? std::string(argv[++i]) : throw std::runtime_error(a + ": manca il valore"); };
        if (a == "--auto") auto_id = prossimo();
        else if (a == "--colore") colore = prossimo();
        else if (a == "--rivale") rivale = prossimo();
        else if (a == "--da") da = std::stof(prossimo());
        else if (a == "--foto") foto = prossimo();
        else if (a == "--a") istanti = prossimo();
        else if (a == "--vista") vista = prossimo();
        else if (a == "--velocita") velocita = std::stod(prossimo());
        else if (a == "--lancio") lancio = std::stod(prossimo());
        else if (a == "--pulita") pulita = true;
        else throw std::runtime_error("opzione sconosciuta " + a);
    }
    if (vista != "inseguimento" && vista != "abitacolo" && vista != "fianco" && vista != "tutte") throw std::runtime_error("vista sconosciuta " + vista);
    Guida g(auto_id, colore, "litoranea", da, lancio / 3.6, rivale == "nessuno" ? "" : rivale);
    if (foto.empty()) {
        if (vista != "tutte") g.inquadra(vista == "abitacolo" ? Inquadratura::abitacolo : vista == "fianco" ? Inquadratura::fianco : Inquadratura::inseguimento);
        return gioca(g);
    }

    std::filesystem::create_directories(foto);
    const std::vector<std::string> nomi{"inseguimento", "abitacolo", "fianco"};
    Tela t;
    double tempo = 0;
    std::stringstream ss(istanti);
    for (std::string v; std::getline(ss, v, ',');) {
        const double fine = std::stod(v);
        for (; tempo < fine - 1e-9; tempo += 1.0 / 60) g.avanza(1.0 / 60, g.pilota_automatico(velocita / 3.6));
        for (std::size_t i = 0; i < nomi.size(); ++i) {
            if (vista != "tutte" && vista != nomi[i]) continue;
            g.inquadra(static_cast<Inquadratura>(i));
            const auto t0 = std::chrono::steady_clock::now();
            const std::clock_t c0 = std::clock();
            g.disegna(t, !pulita);
            const double cpu = 1000.0 * static_cast<double>(std::clock() - c0) / CLOCKS_PER_SEC;   // somma dei fili: non dipende da chi altro usa la macchina
            const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
            const std::string nome = foto + "/" + nomi[i] + "_" + v + "s.bmp";
            t.salva_bmp(nome, g.palette());
            const auto& st = g.veicolo().stato();
            std::cout << nome << "  s " << g.posizione() << " m  d " << g.scarto() << " m  " << st.u * 3.6 << " km/h  marcia " << st.marcia << "  " << g.veicolo().giri() << " giri  rientri " << g.rientri() << "  disegno " << ms << " ms, " << cpu << " di processore\n";
        }
    }
    return 0;
} catch (const std::exception& e) {
    std::cerr << "errore: " << e.what() << '\n';
    return 1;
}
