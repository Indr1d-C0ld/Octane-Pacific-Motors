#pragma once
// Tastiera, pad e volanti, attraverso SDL. Tiene lo stato delle mani (Ingressi) e sa chi è collegato: usa l'ultimo pad che si è mosso.

#include <map>
#include <string>
#include <vector>

#include "piattaforma/ingressi.hpp"

union SDL_Event;
struct SDL_Gamepad;
struct SDL_Joystick;

namespace octane {

class Periferiche {
public:
    Periferiche() = default;
    ~Periferiche();
    Periferiche(const Periferiche&) = delete;
    Periferiche& operator=(const Periferiche&) = delete;

    void mappa(const std::string& sigla, const std::string& tasti);   // «vid:pid» e i suoi tasti nella lingua di SDL; vale anche per chi si collega dopo
    void quadro_nuovo() { ora_.quadro_nuovo(), arrivato_ = perso_ = false; }
    void segui(const SDL_Event& e);
    const Ingressi& leggi();                                          // dopo aver seguito gli eventi del quadro
    const std::vector<Apparecchio>& collegati() const { return visti_; }
    const Apparecchio* attivo() const;                                // nullo se non c'è nessuno
    void usa(std::uint32_t id);
    Grezzo grezzo() const;                                            // quello attivo, letto senza mappa
    bool arrivato() const { return arrivato_; }                       // in questo quadro si è collegato qualcuno
    bool perso() const { return perso_; }                             // in questo quadro si è staccato il pad che si usava, o la finestra ha perso il fuoco
    void vibra(double basso, double alto);                            // 0–1; se nessuno la rinnova smette da sola

private:
    void apri(std::uint32_t id);
    void chiudi(std::uint32_t id);
    struct Aperto { SDL_Gamepad* pad = nullptr; SDL_Joystick* leve = nullptr; };
    std::map<std::uint32_t, Aperto> aperti_;
    std::vector<Apparecchio> visti_;
    std::map<std::string, std::string> mappe_;
    std::uint32_t attivo_ = 0;
    Ingressi ora_;
    bool arrivato_ = false, perso_ = false;
    double ultima_carica_ = -100, ultima_vibra_ = -1, basso_ = 0, alto_ = 0;
};

}  // namespace octane
