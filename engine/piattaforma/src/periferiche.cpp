#include "piattaforma/periferiche.hpp"

#include <SDL3/SDL.h>

#include <algorithm>
#include <cmath>

namespace octane {

namespace {

constexpr SDL_GamepadButton PULSANTE[PULSANTI] = {SDL_GAMEPAD_BUTTON_SOUTH, SDL_GAMEPAD_BUTTON_EAST, SDL_GAMEPAD_BUTTON_WEST, SDL_GAMEPAD_BUTTON_NORTH, SDL_GAMEPAD_BUTTON_LEFT_SHOULDER, SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER, SDL_GAMEPAD_BUTTON_BACK,
    SDL_GAMEPAD_BUTTON_START, SDL_GAMEPAD_BUTTON_GUIDE, SDL_GAMEPAD_BUTTON_LEFT_STICK, SDL_GAMEPAD_BUTTON_RIGHT_STICK, SDL_GAMEPAD_BUTTON_DPAD_UP, SDL_GAMEPAD_BUTTON_DPAD_DOWN, SDL_GAMEPAD_BUTTON_DPAD_LEFT, SDL_GAMEPAD_BUTTON_DPAD_RIGHT,
    SDL_GAMEPAD_BUTTON_TOUCHPAD, SDL_GAMEPAD_BUTTON_MISC1, SDL_GAMEPAD_BUTTON_RIGHT_PADDLE1, SDL_GAMEPAD_BUTTON_LEFT_PADDLE1, SDL_GAMEPAD_BUTTON_RIGHT_PADDLE2, SDL_GAMEPAD_BUTTON_LEFT_PADDLE2};
constexpr SDL_GamepadAxis LEVA[ASSI] = {SDL_GAMEPAD_AXIS_LEFTX, SDL_GAMEPAD_AXIS_LEFTY, SDL_GAMEPAD_AXIS_RIGHTX, SDL_GAMEPAD_AXIS_RIGHTY, SDL_GAMEPAD_AXIS_LEFT_TRIGGER, SDL_GAMEPAD_AXIS_RIGHT_TRIGGER};
double misura(Sint16 v) { return v < 0 ? v / 32768.0 : v / 32767.0; }
double secondi() { return static_cast<double>(SDL_GetTicksNS()) * 1e-9; }
std::string guid(SDL_JoystickID id) {
    char b[33];
    SDL_GUIDToString(SDL_GetJoystickGUIDForID(id), b, sizeof b);
    return b;
}

}  // namespace

Periferiche::~Periferiche() {
    vibra(0, 0);
    for (auto& [id, a] : aperti_) if (a.pad) SDL_CloseGamepad(a.pad); else if (a.leve) SDL_CloseJoystick(a.leve);
}

const Apparecchio* Periferiche::attivo() const {
    const auto q = std::find_if(visti_.begin(), visti_.end(), [&](const Apparecchio& a) { return a.id == attivo_; });
    return q == visti_.end() ? nullptr : &*q;
}

void Periferiche::apri(std::uint32_t id) {
    if (aperti_.contains(id)) return;
    Apparecchio a;
    a.id = id, a.vid = SDL_GetJoystickVendorForID(id), a.pid = SDL_GetJoystickProductForID(id), a.guida = guid(id);
    const char* nome = SDL_GetJoystickNameForID(id);
    a.nome = nome ? nome : "PAD";
    // Certe tastiere e certi mouse si dichiarano joystick: senza un pad riconosciuto servono almeno due leve e quattro tasti
    if (const auto m = mappe_.find(a.sigla()); m != mappe_.end()) {
        std::string pulito = a.nome;
        std::replace(pulito.begin(), pulito.end(), ',', ' ');
        SDL_AddGamepadMapping((a.guida + "," + pulito + "," + m->second).c_str());
    }
    Aperto q;
    if (SDL_IsGamepad(id) && (q.pad = SDL_OpenGamepad(id))) q.leve = SDL_GetGamepadJoystick(q.pad), a.noto = true;
    else q.leve = SDL_OpenJoystick(id);
    if (!q.leve) return;
    if (!a.noto && (SDL_GetNumJoystickAxes(q.leve) < 2 || SDL_GetNumJoystickButtons(q.leve) < 4)) return SDL_CloseJoystick(q.leve);
    if (a.noto) a.vibra = SDL_GetBooleanProperty(SDL_GetGamepadProperties(q.pad), SDL_PROP_GAMEPAD_CAP_RUMBLE_BOOLEAN, false);
    a.senza_fili = SDL_GetJoystickConnectionState(q.leve) == SDL_JOYSTICK_CONNECTION_WIRELESS;
    aperti_[id] = q, visti_.push_back(a), arrivato_ = true;
    if (!attivo_ || (a.noto && attivo() && !attivo()->noto)) usa(id);
}

void Periferiche::usa(std::uint32_t id) {
    if (id == attivo_ || !aperti_.contains(id)) return;
    vibra(0, 0);
    attivo_ = id, ora_.pulsanti.fill(false), ora_.assi.fill(0), ultima_carica_ = -100;
}

void Periferiche::chiudi(std::uint32_t id) {
    const auto q = aperti_.find(id);
    if (q == aperti_.end()) return;
    if (q->second.pad) SDL_CloseGamepad(q->second.pad); else SDL_CloseJoystick(q->second.leve);
    aperti_.erase(q), std::erase_if(visti_, [&](const Apparecchio& a) { return a.id == id; });
    if (id != attivo_) return;
    attivo_ = 0, perso_ = true, ora_.pulsanti.fill(false), ora_.assi.fill(0), basso_ = alto_ = 0;
    if (!visti_.empty()) usa(visti_.back().id);
}

void Periferiche::mappa(const std::string& sigla, const std::string& tasti) {
    if (tasti.empty() || mappe_[sigla] == tasti) return;
    mappe_[sigla] = tasti;
    std::vector<std::uint32_t> suoi;                  // chi è già collegato si riapre con i tasti nuovi
    for (const Apparecchio& a : visti_) if (a.sigla() == sigla) suoi.push_back(a.id);
    const bool perso = perso_;
    for (const std::uint32_t id : suoi) chiudi(id), apri(id);
    perso_ = perso;
}

void Periferiche::segui(const SDL_Event& e) {
    switch (e.type) {
        case SDL_EVENT_JOYSTICK_ADDED: apri(e.jdevice.which); break;
        case SDL_EVENT_JOYSTICK_REMOVED: chiudi(e.jdevice.which); break;
        case SDL_EVENT_WINDOW_FOCUS_LOST: perso_ = true, ora_.tasti.fill(false), ora_.pulsanti.fill(false), ora_.assi.fill(0), vibra(0, 0); break;
        case SDL_EVENT_KEY_DOWN:
            if (e.key.repeat || e.key.scancode <= 0 || static_cast<std::size_t>(e.key.scancode) >= TASTI) break;
            ora_.premi(static_cast<int>(e.key.scancode));
            break;
        case SDL_EVENT_KEY_UP: if (e.key.scancode > 0 && static_cast<std::size_t>(e.key.scancode) < TASTI) ora_.lascia(static_cast<int>(e.key.scancode)); break;
        case SDL_EVENT_GAMEPAD_BUTTON_DOWN:
        case SDL_EVENT_GAMEPAD_BUTTON_UP: {
            if (e.gbutton.down) usa(e.gbutton.which);
            if (e.gbutton.which != attivo_) break;
            const auto* q = std::find(std::begin(PULSANTE), std::end(PULSANTE), static_cast<SDL_GamepadButton>(e.gbutton.button));
            if (q == std::end(PULSANTE)) break;
            const auto c = static_cast<Controllo>(q - std::begin(PULSANTE));
            if (e.gbutton.down) ora_.premi(c); else ora_.lascia(c);
            break;
        }
        case SDL_EVENT_GAMEPAD_AXIS_MOTION: if (std::abs(misura(e.gaxis.value)) > 0.6) usa(e.gaxis.which); break;   // spostare un pad con la mano non basta a farlo scegliere
        case SDL_EVENT_JOYSTICK_BUTTON_DOWN: if (const auto* a = attivo(); !a || !a->noto) usa(e.jbutton.which); break;
        default: break;
    }
}

const Ingressi& Periferiche::leggi() {
    const auto q = aperti_.find(attivo_);
    ora_.pad = q != aperti_.end() && q->second.pad;
    if (ora_.pad)
        for (std::size_t i = 0; i < ASSI; ++i) ora_.assi[i] = misura(SDL_GetGamepadAxis(q->second.pad, LEVA[i]));
    else ora_.assi.fill(0);
    if (q != aperti_.end() && secondi() - ultima_carica_ > 20) {   // la batteria non ha fretta
        ultima_carica_ = secondi();
        int carica = -1;
        const SDL_PowerState s = SDL_GetJoystickPowerInfo(q->second.leve, &carica);
        for (Apparecchio& a : visti_) if (a.id == attivo_) a.batteria = s == SDL_POWERSTATE_ON_BATTERY || s == SDL_POWERSTATE_CHARGING || s == SDL_POWERSTATE_CHARGED ? carica : -1;
    }
    return ora_;
}

Grezzo Periferiche::grezzo() const {
    Grezzo g;
    const auto q = aperti_.find(attivo_);
    if (q == aperti_.end()) return g;
    SDL_Joystick* j = q->second.leve;
    for (int i = 0; i < SDL_GetNumJoystickAxes(j); ++i) g.assi.push_back(misura(SDL_GetJoystickAxis(j, i)));
    for (int i = 0; i < SDL_GetNumJoystickButtons(j); ++i) g.pulsanti.push_back(SDL_GetJoystickButton(j, i));
    for (int i = 0; i < SDL_GetNumJoystickHats(j); ++i) g.croci.push_back(SDL_GetJoystickHat(j, i));   // SDL usa gli stessi numeri
    return g;
}

void Periferiche::vibra(double basso, double alto) {
    const auto q = aperti_.find(attivo_);
    if (q == aperti_.end() || !q->second.pad) return;
    const double t = secondi();
    const bool uguale = std::abs(basso - basso_) < 0.02 && std::abs(alto - alto_) < 0.02;
    if (uguale && (t - ultima_vibra_ < 0.10 || (basso_ == 0 && alto_ == 0))) return;   // via radio ogni comando costa: si rinnova solo quando serve
    basso_ = basso, alto_ = alto, ultima_vibra_ = t;
    SDL_RumbleGamepad(q->second.pad, static_cast<Uint16>(std::clamp(basso, 0.0, 1.0) * 65535), static_cast<Uint16>(std::clamp(alto, 0.0, 1.0) * 65535), 200);
}

}  // namespace octane
