#include "piattaforma/altoparlante.hpp"

#include <SDL3/SDL.h>

#include <algorithm>
#include <array>
#include <utility>

namespace octane {

namespace {
void SDLCALL serve(void* chi, SDL_AudioStream* flusso, int quanti, int) {
    std::array<float, 1024> pezzo{};
    for (int coppie = quanti / static_cast<int>(2 * sizeof(float)); coppie > 0;) {
        const int n = std::min(coppie, static_cast<int>(pezzo.size() / 2));
        static_cast<Altoparlante*>(chi)->chiama(pezzo.data(), n), coppie -= n;
        if (!SDL_PutAudioStreamData(flusso, pezzo.data(), n * static_cast<int>(2 * sizeof(float)))) return;
    }
}
}  // namespace

Altoparlante::Altoparlante(int campioni, Riempi r) : riempi_(std::move(r)) {
    SDL_SetHint(SDL_HINT_AUDIO_DEVICE_SAMPLE_FRAMES, "512");   // un centesimo di secondo di ritardo
    const SDL_AudioSpec come{SDL_AUDIO_F32, 2, campioni};
    if (SDL_InitSubSystem(SDL_INIT_AUDIO)) flusso_ = SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK, &come, serve, this);
    if (!flusso_) SDL_Log("niente suono: %s", SDL_GetError());
    else SDL_ResumeAudioStreamDevice(flusso_);
}

Altoparlante::~Altoparlante() {
    if (flusso_) SDL_DestroyAudioStream(flusso_);   // aspetta che il filo audio abbia finito
}

void Altoparlante::muto(bool si) {
    if (flusso_) SDL_SetAudioStreamGain(flusso_, si ? 0.0f : 1.0f);
}

}  // namespace octane
