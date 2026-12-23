#pragma once
// Lettere 5×7 per targhe e cartelli del mondo in tre dimensioni: si leggono in frazioni della superficie, non in pixel dello schermo.

#include <string_view>

namespace octane {

// Il punto (u, v), 0..1 dall'angolo in alto a sinistra, è acceso se cade su una lettera del testo che riempie la superficie con un margine
bool scritta_accesa(std::string_view testo, float u, float v, float margine_u = 0.08f, float margine_v = 0.20f);

}  // namespace octane
