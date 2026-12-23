#pragma once
// Un'immagine a 256 colori letta da un PNG con tavolozza. I fogli di sprite sono PNG normali: si aprono e si ritoccano con Aseprite, GIMP o Krita.
// Contano gli indici, non i colori scritti nel file: a schermo valgono quelli della tavolozza del momento.

#include <cstdint>
#include <string>
#include <vector>

namespace octane {

struct Immagine {
    int w = 0, h = 0;
    std::vector<std::uint8_t> px;
    std::uint8_t at(int x, int y) const { return px[static_cast<std::size_t>(y) * static_cast<std::size_t>(w) + static_cast<std::size_t>(x)]; }
    const std::uint8_t* riga(int y) const { return px.data() + static_cast<std::size_t>(y) * static_cast<std::size_t>(w); }

    static Immagine png(const std::string& percorso);   // 8 bit con tavolozza, senza interlacciamento; lancia std::runtime_error
};

}  // namespace octane
