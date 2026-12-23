#pragma once
// La scheda audio, con SDL3. I campioni li chiede il filo audio di SDL: se il disegno rallenta, il motore non balbetta. Senza uscita audio il gioco va avanti muto

#include <functional>

struct SDL_AudioStream;

namespace octane {

class Altoparlante {
public:
    using Riempi = std::function<void(float* stereo, int coppie)>;
    Altoparlante(int campioni, Riempi r);
    ~Altoparlante();
    Altoparlante(const Altoparlante&) = delete;
    Altoparlante& operator=(const Altoparlante&) = delete;
    bool acceso() const { return flusso_ != nullptr; }
    void muto(bool si);
    void chiama(float* stereo, int coppie) { riempi_(stereo, coppie); }

private:
    Riempi riempi_;
    SDL_AudioStream* flusso_ = nullptr;
};

}  // namespace octane
