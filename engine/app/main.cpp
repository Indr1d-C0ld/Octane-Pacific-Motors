// OCTANE, simulatore: il garage, la Litoranea e la pista.
//   octane [--partita file]         dal garage, con la partita salvata
//   octane --strada [--auto id] [--colore nome] [--rivale id|nessuno] [--da m] [--vista nome]    subito in strada con un'auto di serie, senza partita
//   octane --foto cartella [...]    senza finestra: guida da solo e scrive un'immagine a ogni istante chiesto con --a 5,12,20 (s)
//                                   [--vista inseguimento|abitacolo|fianco|tutte] [--velocita km/h] [--lancio km/h] [--pulita]
//                                   [--pista] una gara sul quarto di miglio invece della Litoranea
//                                   [--vista piazzale|officina|banco] [--pezzo nome:variante] [--monta nome:variante,...] [--gira gradi] [--giri n]
//                                   [--vista pista] [--sfida pilota|cronometro] [--scontrino] [--libretto] la schermata della sfida, prima o dopo averla corsa; con il libretto, il documento da firmare
//   octane --wav file.wav [--pista] [--auto id] [--monta ...] [--rivale id|nessuno] [--vista nome]    il suono di una tirata al banco o di una gara

#include <SDL3/SDL.h>

#include <chrono>
#include <ctime>
#include <filesystem>
#include <iostream>
#include <sstream>

#include "gara.hpp"
#include "garage.hpp"
#include "guida.hpp"
#include "piattaforma/altoparlante.hpp"
#include "piattaforma/finestra.hpp"

using namespace octane;

namespace {

// La sintesi e la scheda audio che la suona. M la zittisce
struct Suono {
    Sintesi sintesi;
    bool muto = false;
    Altoparlante uscita{Sintesi::CAMPIONI, [this](float* s, int n) { sintesi.suona(s, n); }};
    void zitto() { muto = !muto, uscita.muto(muto); }
};

struct Pad {
    SDL_Gamepad* p = nullptr;
    ~Pad() { if (p) SDL_CloseGamepad(p); }
    void segui(const SDL_Event& e) {
        if (e.type == SDL_EVENT_GAMEPAD_ADDED && !p) p = SDL_OpenGamepad(e.gdevice.which);
        if (e.type == SDL_EVENT_GAMEPAD_REMOVED && p && SDL_GetGamepadID(p) == e.gdevice.which) SDL_CloseGamepad(p), p = nullptr;
    }
    double asse(SDL_GamepadAxis a) const {
        const double v = p ? SDL_GetGamepadAxis(p, a) / 32767.0 : 0.0;
        return std::abs(v) < 0.10 ? 0.0 : (v - (v > 0 ? 0.10 : -0.10)) / 0.90;
    }
};

// Volante e pedali, da tastiera o da pad
ComandiGiocatore mani(const Pad& pad, double& sterzo, double dt) {
    ComandiGiocatore c;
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
    return c;
}

enum class Fine { esce, chiude };   // si torna indietro, o si chiude la finestra

Fine guida(Finestra& f, Pad& pad, Suono& suono, Guida& g) {
    Tela t;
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
            if (e.type == SDL_EVENT_QUIT) return Fine::chiude;
            pad.segui(e);
            if (e.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN) {
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER) ++leva;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_LEFT_SHOULDER) --leva;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_NORTH) g.cambia_inquadratura();
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_START) pausa = !pausa;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_BACK) return Fine::esce;
            }
            if (e.type != SDL_EVENT_KEY_DOWN || e.key.repeat) continue;
            switch (e.key.key) {
                case SDLK_ESCAPE: return Fine::esce;
                case SDLK_E: ++leva; break;
                case SDLK_Q: --leva; break;
                case SDLK_V: g.cambia_inquadratura(); break;
                case SDLK_F1: g.cambia_aiuti(); break;
                case SDLK_F2: strumenti = !strumenti; break;
                case SDLK_F11: f.schermo_intero(); break;
                case SDLK_G: automatico = !automatico; break;
                case SDLK_R: g.soccorso(); break;
                case SDLK_P: pausa = !pausa; break;
                case SDLK_M: suono.zitto(); break;
                default: break;
            }
        }
        const double ora = Finestra::secondi(), dt = std::min(0.05, ora - prima);
        prima = ora;
        ComandiGiocatore c;
        if (automatico) c = g.pilota_automatico(27.0);
        else c = mani(pad, sterzo, dt);
        c.cambio = std::clamp(leva, -1, 1);
        if (!pausa) g.avanza(dt, c);
        suono.sintesi.ricevi(pausa ? QuadroSonoro{} : g.suono());
        g.disegna(t, strumenti);
        const double ms = 1000 * (Finestra::secondi() - ora);
        ++conto.quadri, conto.somma += ms, conto.migliore = std::min(conto.migliore, ms), conto.peggiore = std::max(conto.peggiore, ms);
        f.presenta(t, g.palette());
    }
}

// Una gara, dalla linea alla frenata. Chi si ritira prima che l'albero parta non ha corso
Fine corri(Finestra& f, Pad& pad, Suono& suono, Gara& gara, const std::string& nome) {
    Tela t;
    double prima = Finestra::secondi(), sterzo = 0;
    while (!gara.finita()) {
        int leva = 0;
        bool molla = false;
        for (SDL_Event e; SDL_PollEvent(&e);) {
            if (e.type == SDL_EVENT_QUIT) return Fine::chiude;
            pad.segui(e);
            if (e.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN) {
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER) ++leva;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_LEFT_SHOULDER) --leva;
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_NORTH) gara.guida().cambia_inquadratura();
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_SOUTH) molla = true, gara.salta();
                if (e.gbutton.button == SDL_GAMEPAD_BUTTON_BACK) return Fine::esce;
            }
            if (e.type != SDL_EVENT_KEY_DOWN || e.key.repeat) continue;
            switch (e.key.key) {
                case SDLK_ESCAPE: return Fine::esce;
                case SDLK_SPACE: case SDLK_RETURN: molla = true, gara.salta(); break;
                case SDLK_E: ++leva; break;
                case SDLK_Q: --leva; break;
                case SDLK_V: gara.guida().cambia_inquadratura(); break;
                case SDLK_M: suono.zitto(); break;
                case SDLK_F1: if (gara.fase() == Gara::Fase::in_linea) gara.guida().cambia_aiuti(); break;
                case SDLK_F11: f.schermo_intero(); break;
                default: break;
            }
        }
        const double ora = Finestra::secondi(), dt = std::min(0.05, ora - prima);
        prima = ora;
        ComandiGiocatore c = mani(pad, sterzo, dt);
        c.freno_a_mano = 0, c.cambio = std::clamp(leva, -1, 1);
        gara.avanza(dt, c, molla);
        suono.sintesi.ricevi(gara.suono());
        gara.disegna(t, nome);
        f.presenta(t, gara.guida().palette());
    }
    return Fine::esce;
}

int garage(const std::string& salvataggio) {
    using Tasto = Garage::Tasto;
    Partita partita = Partita::carica(salvataggio);
    Garage g(partita);
    Finestra f("OCTANE");
    Pad pad;
    Suono suono;
    Tela t;
    double prima = Finestra::secondi();
    while (true) {
        for (SDL_Event e; SDL_PollEvent(&e);) {
            if (e.type == SDL_EVENT_QUIT) return partita.salva(), 0;
            pad.segui(e);
            if (e.type == SDL_EVENT_MOUSE_BUTTON_DOWN && e.button.button == SDL_BUTTON_LEFT) f.sulla_tela(e), g.clicca(static_cast<int>(e.button.x), static_cast<int>(e.button.y));
            if (e.type == SDL_EVENT_GAMEPAD_BUTTON_DOWN)
                switch (e.gbutton.button) {
                    case SDL_GAMEPAD_BUTTON_DPAD_UP: g.premi(Tasto::su); break;
                    case SDL_GAMEPAD_BUTTON_DPAD_DOWN: g.premi(Tasto::giu); break;
                    case SDL_GAMEPAD_BUTTON_DPAD_LEFT: g.premi(Tasto::sinistra); break;
                    case SDL_GAMEPAD_BUTTON_DPAD_RIGHT: g.premi(Tasto::destra); break;
                    case SDL_GAMEPAD_BUTTON_SOUTH: g.premi(Tasto::conferma); break;
                    case SDL_GAMEPAD_BUTTON_EAST: if (g.stanza() != Garage::Stanza::piazzale) g.premi(Tasto::indietro); break;
                    case SDL_GAMEPAD_BUTTON_LEFT_SHOULDER: g.premi(Tasto::gira_a_sinistra); break;
                    case SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER: g.premi(Tasto::gira_a_destra); break;
                    default: break;
                }
            if (e.type != SDL_EVENT_KEY_DOWN) continue;
            switch (e.key.key) {   // la ripetizione serve a girare l'auto e a scorrere; non a comprare due volte
                case SDLK_UP: g.premi(Tasto::su); break;
                case SDLK_DOWN: g.premi(Tasto::giu); break;
                case SDLK_LEFT: g.premi(Tasto::sinistra); break;
                case SDLK_RIGHT: g.premi(Tasto::destra); break;
                case SDLK_Q: g.premi(Tasto::gira_a_sinistra); break;
                case SDLK_E: g.premi(Tasto::gira_a_destra); break;
                case SDLK_RETURN: case SDLK_KP_ENTER: case SDLK_SPACE: if (!e.key.repeat) g.premi(Tasto::conferma); break;
                case SDLK_ESCAPE: if (!e.key.repeat) g.premi(Tasto::indietro); break;
                case SDLK_F11: if (!e.key.repeat) f.schermo_intero(); break;
                case SDLK_M: if (!e.key.repeat) suono.zitto(); break;
                default: break;
            }
        }
        const double ora = Finestra::secondi();
        g.avanza(std::min(0.05, ora - prima)), prima = ora;
        suono.sintesi.ricevi(g.suono());
        const auto u = g.uscita();
        if (u == Garage::Uscita::chiudi) return partita.salva(), 0;
        g.disegna(t);
        f.presenta(t, g.palette());
        if (u == Garage::Uscita::resta) continue;
        if (u == Garage::Uscita::gara) {
            const Rivale* r = g.sfidante();
            Gara gara(partita.attiva().allestimento(), r ? std::optional<Allestimento>{auto_di(*r, partita).allestimento()} : std::nullopt, r ? r->mano : Mano{}, static_cast<std::uint32_t>(partita.giorno * 97 + partita.vinte * 13 + partita.perse * 7));
            const Fine fine = corri(f, pad, suono, gara, r ? r->nome : "");
            g.risultato(gara), partita.salva();
            if (fine == Fine::chiude) return 0;
            prima = Finestra::secondi();
            continue;
        }
        Guida strada(partita.attiva().allestimento(), "litoranea", u == Garage::Uscita::con_rivale ? std::optional<Allestimento>{g.compagno()} : std::nullopt, 12.0f, 0.0, 15.0f);
        const Fine fine = guida(f, pad, suono, strada);
        partita.torna(strada), partita.salva(), g.rientra();
        if (fine == Fine::chiude) return 0;
        prima = Finestra::secondi();
    }
}

// «nome:variante», con le varianti contate da zero come nel catalogo
std::pair<std::string, int> pezzo_scritto(const std::string& s) {
    const auto p = s.find(':');
    if (p == std::string::npos) throw std::runtime_error("«" + s + "»: serve nome:variante");
    return {s.substr(0, p), std::stoi(s.substr(p + 1))};
}

}  // namespace

int main(int argc, char** argv) try {
    std::string auto_id = "ford_mustang_fastback_1965", colore, foto, vista = "inseguimento", istanti = "8", chi, wav, rivale = "dodge_charger_daytona_1969", salvataggio = Partita::percorso_normale(), pezzo, montati;
    float da = 12.0f;
    double velocita = 100, lancio = 0;
    bool pulita = false, subito = false, in_pista = false, scontrino = false, libretto = false;
    float gradi = 90;
    double giri = 0;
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
        else if (a == "--strada") subito = true;
        else if (a == "--pista") in_pista = true;
        else if (a == "--sfida") chi = prossimo();
        else if (a == "--wav") wav = prossimo();
        else if (a == "--scontrino") scontrino = true;
        else if (a == "--libretto") libretto = true;
        else if (a == "--partita") salvataggio = prossimo();
        else if (a == "--pezzo") pezzo = prossimo();
        else if (a == "--monta") montati = prossimo();
        else if (a == "--gira") gradi = std::stof(prossimo());
        else if (a == "--giri") giri = std::stod(prossimo());
        else throw std::runtime_error("opzione sconosciuta " + a);
    }
    const std::vector<std::string> stanze{"piazzale", "officina", "banco", "pista"}, nomi{"inseguimento", "abitacolo", "fianco"};
    const auto stanza = std::find(stanze.begin(), stanze.end(), vista);
    if (vista != "tutte" && std::find(nomi.begin(), nomi.end(), vista) == nomi.end() && stanza == stanze.end()) throw std::runtime_error("vista sconosciuta " + vista);
    if (foto.empty() && !subito && wav.empty()) return garage(salvataggio);
    if (stanza != stanze.end()) {   // una foto del garage, su una partita nuova che non si salva
        if (foto.empty()) throw std::runtime_error("--strada non va in " + vista);
        Partita p = Partita::nuova();
        p.al_volante(auto_id);
        Esemplare* const e = &p.attiva();
        if (libretto) p.battuti.push_back(chi);     // chi non ha mai perso non si gioca l'auto
        if (!colore.empty()) e->colore = colore;
        std::stringstream ss(montati);
        for (std::string v; std::getline(ss, v, ',');) {
            const auto [nome, k] = pezzo_scritto(v);
            const int i = e->tipo->catalogo.trova(nome);
            if (i < 0) throw std::runtime_error("pezzo sconosciuto " + nome);
            e->montati[static_cast<std::size_t>(i)] = k, e->scorte.at(static_cast<std::size_t>(i)).at(static_cast<std::size_t>(k)) = true;
        }
        Garage g(p);
        g.vai(static_cast<Garage::Stanza>(stanza - stanze.begin())), g.gira(gradi);
        if (!pezzo.empty()) { const auto [nome, k] = pezzo_scritto(pezzo); g.scegli(nome, k); }
        g.avanza(1.0 / 60);
        if (giri > 0) g.tira(giri);
        if (!chi.empty()) g.sfida(chi);
        g.assesta();
        if (libretto) g.punta(Garage::LIBRETTO);
        if (libretto && !scontrino) g.premi(Garage::Tasto::conferma);
        if (scontrino) {                            // corre davvero, con il gas a fondo e gli aiuti del Turismo
            const Rivale* r = g.sfidante();
            Gara gara(p.attiva().allestimento(), r ? std::optional<Allestimento>{auto_di(*r, p).allestimento()} : std::nullopt, r ? r->mano : Mano{}, 7);
            ComandiGiocatore c;
            for (c.gas = 1; !gara.finita();) gara.avanza(1.0 / 60, c, false);
            g.risultato(gara);
            for (const Biglietto* b : {&gara.mio(), &gara.suo()}) std::cout << "reazione " << b->reazione << "  60 piedi " << b->parziali[0] << "  quarto " << b->tempo() << " s a " << b->v_quarto << " km/h\n";
        }
        for (int i = 0; i < 300; ++i) g.avanza(1.0 / 60);   // il tempo di finire la frase
        std::filesystem::create_directories(foto);
        Tela t;
        const auto t0 = std::chrono::steady_clock::now();
        g.disegna(t);
        const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
        t.salva_bmp(foto + "/" + vista + ".bmp", g.palette());
        std::cout << foto << "/" << vista << ".bmp  disegno " << ms << " ms\n";
        return 0;
    }
    if (!wav.empty()) {                             // una gara o una tirata al banco, senza finestra, in un file da ascoltare
        Sintesi sint;
        std::vector<float> nastro;
        const auto registra = [&](const QuadroSonoro& q) { sint.ricevi(q), nastro.resize(nastro.size() + 1600), sint.suona(nastro.data() + nastro.size() - 1600, 800); };
        Partita p = Partita::nuova();
        p.al_volante(auto_id);
        std::stringstream ss(montati);
        for (std::string v; std::getline(ss, v, ',');) { const auto [nome, k] = pezzo_scritto(v); p.attiva().montati.at(static_cast<std::size_t>(p.attiva().tipo->catalogo.trova(nome))) = k; }
        if (in_pista) {
            Gara gara(p.attiva().allestimento(), rivale == "nessuno" ? std::optional<Allestimento>{} : std::optional<Allestimento>{Allestimento::di_serie(rivale)}, {}, 7);
            gara.guida().inquadra(vista == "abitacolo" ? Inquadratura::abitacolo : vista == "fianco" ? Inquadratura::fianco : Inquadratura::inseguimento);
            for (double s = 0; !gara.finita() && s < 60; s += 1.0 / 60) { ComandiGiocatore c; c.gas = s > 1 ? 1 : 0; gara.avanza(1.0 / 60, c, false), registra(gara.suono()); }
        } else {
            Garage g(p);
            g.vai(Garage::Stanza::banco);
            for (int i = 0; i < 9 * 60; ++i) { if (i == 90) g.premi(Garage::Tasto::conferma); g.avanza(1.0 / 60), registra(g.suono()); }
        }
        scrivi_wav(wav, nastro);
        std::cout << wav << "  " << static_cast<double>(nastro.size()) / 2 / Sintesi::CAMPIONI << " s\n";
        return 0;
    }
    if (in_pista && !foto.empty()) {   // una gara guidata da sola: gas a fondo e la frizione la lascia il Turismo
        std::filesystem::create_directories(foto);
        const auto sua = rivale == "nessuno" ? std::optional<Allestimento>{} : std::optional<Allestimento>{Allestimento::di_serie(rivale)};
        Gara gara(Allestimento::di_serie(auto_id, colore), sua, {}, 7);
        Tela t;
        double tempo = 0;
        std::stringstream ss(istanti);
        for (std::string v; std::getline(ss, v, ',');) {
            ComandiGiocatore c;
            for (; tempo < std::stod(v) - 1e-9 && !gara.finita(); tempo += 1.0 / 60) c.gas = tempo > 1 ? 1 : 0, gara.avanza(1.0 / 60, c, false);
            for (std::size_t i = 0; i < nomi.size(); ++i) {
                if (vista != "tutte" && vista != nomi[i]) continue;
                gara.guida().inquadra(static_cast<Inquadratura>(i));
                const auto t0 = std::chrono::steady_clock::now();
                gara.disegna(t, "REX");
                const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
                t.salva_bmp(foto + "/" + nomi[i] + "_" + v + "s.bmp", gara.guida().palette());
                std::cout << nomi[i] << " " << v << " s  disegno " << ms << " ms  verde " << gara.verde() << "\n";
            }
        }
        for (const Biglietto* b : {&gara.mio(), &gara.suo()}) {
            std::cout << "reazione " << b->reazione << "  parziali";
            for (const double p : b->parziali) std::cout << ' ' << p;
            std::cout << "  " << b->v_quarto << " km/h\n";
        }
        return 0;
    }
    Guida g(auto_id, colore, "litoranea", da, lancio / 3.6, rivale == "nessuno" ? "" : rivale);
    if (foto.empty()) {
        if (vista != "tutte") g.inquadra(vista == "abitacolo" ? Inquadratura::abitacolo : vista == "fianco" ? Inquadratura::fianco : Inquadratura::inseguimento);
        Finestra f("OCTANE");
        Pad pad;
        Suono suono;
        guida(f, pad, suono, g);
        return 0;
    }

    std::filesystem::create_directories(foto);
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
