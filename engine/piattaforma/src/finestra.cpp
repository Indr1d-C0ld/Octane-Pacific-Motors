#include "piattaforma/finestra.hpp"

#include <SDL3/SDL.h>

#include <algorithm>
#include <cmath>
#include <stdexcept>

#include "grafica/palette.hpp"
#include "grafica/tela.hpp"

namespace octane {

namespace {
[[noreturn]] void errore_sdl(const char* cosa) { throw std::runtime_error(std::string(cosa) + ": " + SDL_GetError()); }

SDL_DisplayID schermo_numero(int n) {
    int quanti = 0;
    SDL_DisplayID* v = SDL_GetDisplays(&quanti);
    const SDL_DisplayID d = v && n > 0 && n < quanti ? v[n] : SDL_GetPrimaryDisplay();
    SDL_free(v);
    return d;
}
}  // namespace

Riquadro riquadro(int largo, int alto, int riempimento) {
    const auto w = static_cast<float>(std::max(1, largo)), h = static_cast<float>(std::max(1, alto));
    if (riempimento == Aspetto::stirata) return {0, 0, w, h};
    float k = std::min(w / LARGHEZZA_TELA, h / ALTEZZA_TELA);
    if (riempimento == Aspetto::multipli_interi && k >= 1) k = std::floor(k);   // più piccola della tela non ha multipli: si rimpicciolisce
    const float u = std::round(LARGHEZZA_TELA * k), v = std::round(ALTEZZA_TELA * k);
    return {std::floor((w - u) / 2), std::floor((h - v) / 2), u, v};
}

std::uint32_t corretto(std::uint32_t argb, const Aspetto& a) {
    std::array<double, 3> c{static_cast<double>(argb >> 16 & 255) / 255, static_cast<double>(argb >> 8 & 255) / 255, static_cast<double>(argb & 255) / 255};
    if (a.gamma != 1) for (double& x : c) x = std::pow(x, 1 / a.gamma);
    if (a.contrasto != 1) for (double& x : c) x = std::clamp(0.5 + (x - 0.5) * a.contrasto, 0.0, 1.0);
    if (a.luminosita != 1) for (double& x : c) x = std::clamp(x * a.luminosita, 0.0, 1.0);
    if (a.saturazione != 1) {
        const double grigio = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2];
        for (double& x : c) x = std::clamp(grigio + (x - grigio) * a.saturazione, 0.0, 1.0);
    }
    if (a.occhi) {                                  // quello che quell'occhio non distingue passa sugli altri due colori (Fidaner e altri, 2005)
        const double l = 17.8824 * c[0] + 43.5161 * c[1] + 4.11935 * c[2], m = 3.45565 * c[0] + 27.1554 * c[1] + 3.86714 * c[2], s = 0.0299566 * c[0] + 0.184309 * c[1] + 1.46709 * c[2];
        const double l1 = a.occhi == 1 ? 2.02344 * m - 2.52581 * s : l, m1 = a.occhi == 2 ? 0.494207 * l + 1.24827 * s : m, s1 = a.occhi == 3 ? -0.395913 * l + 0.801109 * m : s;
        const std::array<double, 3> visto{0.0809444479 * l1 - 0.130504409 * m1 + 0.116721066 * s1, -0.0102485335 * l1 + 0.0540193266 * m1 - 0.113614708 * s1, -0.000365296938 * l1 - 0.00412161469 * m1 + 0.693511405 * s1};
        const double er = c[0] - visto[0], eg = c[1] - visto[1], eb = c[2] - visto[2];
        if (a.occhi == 3) c[0] += 0.7 * eb, c[1] += 0.7 * eb + eg;
        else c[1] += 0.7 * er + eg, c[2] += 0.7 * er + eb;
        for (double& x : c) x = std::clamp(x, 0.0, 1.0);
    }
    const auto otto = [](double x) { return static_cast<std::uint32_t>(std::lround(x * 255)); };
    return (argb & 0xff000000u) | otto(c[0]) << 16 | otto(c[1]) << 8 | otto(c[2]);
}

Finestra::Finestra(const std::string& titolo, const Aspetto& a) : a_(a), argb_(static_cast<std::size_t>(LARGHEZZA_TELA) * ALTEZZA_TELA) {
    if (!SDL_Init(SDL_INIT_VIDEO | SDL_INIT_GAMEPAD)) errore_sdl("SDL_Init");
    finestra_ = SDL_CreateWindow(titolo.c_str(), LARGHEZZA_TELA, ALTEZZA_TELA, SDL_WINDOW_RESIZABLE | SDL_WINDOW_HIDDEN);
    if (!finestra_) errore_sdl("SDL_CreateWindow");
    SDL_SetWindowMinimumSize(finestra_, 480, 270);
    renderer_ = SDL_CreateRenderer(finestra_, nullptr);
    if (!renderer_) errore_sdl("SDL_CreateRenderer");
    trama_ = SDL_CreateTexture(renderer_, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, LARGHEZZA_TELA, ALTEZZA_TELA);
    if (!trama_) errore_sdl("SDL_CreateTexture");
    SDL_SetRenderVSync(renderer_, a_.vsync ? 1 : 0);
    metti_finestra();
    SDL_ShowWindow(finestra_);
    if (a_.intero) SDL_SetWindowFullscreen(finestra_, true);
}

Finestra::~Finestra() {
    if (ingrandita_) SDL_DestroyTexture(ingrandita_);
    if (trama_) SDL_DestroyTexture(trama_);
    if (renderer_) SDL_DestroyRenderer(renderer_);
    if (finestra_) SDL_DestroyWindow(finestra_);
    SDL_Quit();
}

int Finestra::schermi() {
    int quanti = 0;
    SDL_free(SDL_GetDisplays(&quanti));
    return std::max(1, quanti);
}

void Finestra::metti_finestra() {
    const SDL_DisplayID d = schermo_numero(a_.schermo);
    SDL_Rect area{0, 0, LARGHEZZA_TELA, ALTEZZA_TELA};
    SDL_GetDisplayUsableBounds(d, &area);
    static constexpr int LARGHE[] = {0, 960, 1440, 1920};
    SDL_RestoreWindow(finestra_);
    int w = LARGHEZZA_TELA * std::max(1, std::min(area.w / LARGHEZZA_TELA, area.h / ALTEZZA_TELA));
    if (a_.misura >= 1 && a_.misura <= 3) w = LARGHE[a_.misura];
    SDL_SetWindowSize(finestra_, w, w * ALTEZZA_TELA / LARGHEZZA_TELA);
    const auto centro = static_cast<int>(SDL_WINDOWPOS_CENTERED_DISPLAY(d));
    SDL_SetWindowPosition(finestra_, centro, centro);
    if (a_.misura == 4) SDL_MaximizeWindow(finestra_);
}

void Finestra::aspetto(const Aspetto& a) {
    const Aspetto prima = a_;
    a_ = a;
    if (a.vsync != prima.vsync) SDL_SetRenderVSync(renderer_, a.vsync ? 1 : 0);
    const bool altrove = a.schermo != prima.schermo;
    if (altrove && prima.intero) SDL_SetWindowFullscreen(finestra_, false), SDL_SyncWindow(finestra_);
    if (altrove || (a.misura != prima.misura && !a.intero)) metti_finestra();
    if (a.intero != prima.intero || (altrove && a.intero)) {
        SDL_SetWindowFullscreen(finestra_, a.intero);
        if (!a.intero && a.misura != prima.misura) metti_finestra();
    }
}

void Finestra::rifai_ingrandita(int k) {
    if (k == volte_ && ingrandita_) return;
    if (ingrandita_) SDL_DestroyTexture(ingrandita_);
    ingrandita_ = SDL_CreateTexture(renderer_, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_TARGET, LARGHEZZA_TELA * k, ALTEZZA_TELA * k), volte_ = k;
    if (ingrandita_) SDL_SetTextureScaleMode(ingrandita_, SDL_SCALEMODE_LINEAR);
}

void Finestra::presenta(const Tela& t, const Palette& p) {
    std::uint32_t lut[256];
    for (int i = 0; i < 256; ++i) lut[i] = corretto(p.argb(i), a_);
    const std::uint8_t* src = t.dati();
    for (std::size_t i = 0; i < argb_.size(); ++i) argb_[i] = lut[src[i]];
    SDL_UpdateTexture(trama_, nullptr, argb_.data(), LARGHEZZA_TELA * 4);
    int w = 0, h = 0;
    SDL_GetCurrentRenderOutputSize(renderer_, &w, &h);
    const Riquadro q = riquadro(w, h, a_.riempimento);
    const SDL_FRect dove{q.x, q.y, q.w, q.h};
    const float kx = q.w / LARGHEZZA_TELA, ky = q.h / ALTEZZA_TELA;
    const bool precisa = std::abs(kx - std::round(kx)) < 1e-3f && std::abs(ky - std::round(ky)) < 1e-3f;
    const bool due_passi = a_.pixel == Aspetto::puliti && !precisa;
    if (due_passi) {
        rifai_ingrandita(std::clamp(static_cast<int>(std::ceil(std::max(kx, ky))), 1, 5));
        SDL_SetTextureScaleMode(trama_, SDL_SCALEMODE_NEAREST);
        if (ingrandita_ && SDL_SetRenderTarget(renderer_, ingrandita_)) SDL_RenderTexture(renderer_, trama_, nullptr, nullptr);
        SDL_SetRenderTarget(renderer_, nullptr);
    } else SDL_SetTextureScaleMode(trama_, a_.pixel == Aspetto::morbidi ? SDL_SCALEMODE_LINEAR : SDL_SCALEMODE_NEAREST);
    SDL_SetRenderDrawBlendMode(renderer_, SDL_BLENDMODE_NONE);
    SDL_SetRenderDrawColor(renderer_, 0, 0, 0, 255);
    SDL_RenderClear(renderer_);
    SDL_RenderTexture(renderer_, due_passi && ingrandita_ ? ingrandita_ : trama_, nullptr, &dove);
    if (a_.righe && ky >= 2) {                      // l'ultimo pixel di ogni riga del gioco si scurisce
        SDL_SetRenderDrawBlendMode(renderer_, SDL_BLENDMODE_BLEND);
        SDL_SetRenderDrawColor(renderer_, 0, 0, 0, a_.righe == 1 ? 56 : 120);
        std::vector<SDL_FRect> v(ALTEZZA_TELA);
        const float grossa = std::max(1.0f, std::floor(ky / 3));
        for (int y = 0; y < ALTEZZA_TELA; ++y) v[static_cast<std::size_t>(y)] = {q.x, std::round(q.y + static_cast<float>(y + 1) * ky) - grossa, q.w, grossa};
        SDL_RenderFillRects(renderer_, v.data(), ALTEZZA_TELA);
    }
    if (copia_)
        if (SDL_Surface* s = SDL_RenderReadPixels(renderer_, nullptr)) {
            copia_->w = s->w, copia_->h = s->h, copia_->argb.assign(static_cast<std::size_t>(s->w) * static_cast<std::size_t>(s->h), 0);
            SDL_ConvertPixels(s->w, s->h, s->format, s->pixels, s->pitch, SDL_PIXELFORMAT_ARGB8888, copia_->argb.data(), s->w * 4);
            SDL_DestroySurface(s);
        }
    SDL_RenderPresent(renderer_);
    if (limite_ > 0) {
        const double manca = ultimo_ + 1.0 / limite_ - secondi();
        if (manca > 0 && manca < 0.1) SDL_DelayPrecise(static_cast<Uint64>(manca * 1e9));
        ultimo_ = std::max(ultimo_ + 1.0 / limite_, secondi() - 1.0 / limite_);
    }
}

void Finestra::sulla_tela(SDL_Event& e) const {
    SDL_ConvertEventToRenderCoordinates(renderer_, &e);   // dai punti della finestra ai pixel dello schermo
    int w = 0, h = 0;
    SDL_GetCurrentRenderOutputSize(renderer_, &w, &h);
    const Riquadro q = riquadro(w, h, a_.riempimento);
    const auto porta = [&](float& x, float& y) { x = std::floor((x - q.x) * LARGHEZZA_TELA / q.w), y = std::floor((y - q.y) * ALTEZZA_TELA / q.h); };
    if (e.type == SDL_EVENT_MOUSE_BUTTON_DOWN || e.type == SDL_EVENT_MOUSE_BUTTON_UP) porta(e.button.x, e.button.y);
    else if (e.type == SDL_EVENT_MOUSE_MOTION) porta(e.motion.x, e.motion.y);
}

void Finestra::puntatore(bool si) {
    if (si == puntatore_) return;
    puntatore_ = si;
    if (si) SDL_ShowCursor();
    else SDL_HideCursor();
}

double Finestra::secondi() { return static_cast<double>(SDL_GetTicksNS()) * 1e-9; }

}  // namespace octane
