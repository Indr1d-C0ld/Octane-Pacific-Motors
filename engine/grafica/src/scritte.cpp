#include "grafica/scritte.hpp"

#include <array>
#include <cmath>
#include <cstdint>

namespace octane {

namespace {
// Una riga per byte, bit 4 a sinistra
constexpr std::array<std::array<std::uint8_t, 7>, 36> GLIFI{{
    {14, 17, 19, 21, 25, 17, 14}, {4, 12, 4, 4, 4, 4, 14}, {14, 17, 1, 6, 8, 16, 31}, {31, 2, 4, 6, 1, 17, 14}, {2, 6, 10, 18, 31, 2, 2},
    {31, 16, 30, 1, 1, 17, 14}, {6, 8, 16, 30, 17, 17, 14}, {31, 1, 2, 4, 8, 8, 8}, {14, 17, 17, 14, 17, 17, 14}, {14, 17, 17, 15, 1, 2, 12},
    {14, 17, 17, 31, 17, 17, 17}, {30, 17, 17, 30, 17, 17, 30}, {14, 17, 16, 16, 16, 17, 14}, {30, 17, 17, 17, 17, 17, 30}, {31, 16, 16, 30, 16, 16, 31},
    {31, 16, 16, 30, 16, 16, 16}, {14, 17, 16, 23, 17, 17, 15}, {17, 17, 17, 31, 17, 17, 17}, {14, 4, 4, 4, 4, 4, 14}, {7, 2, 2, 2, 2, 18, 12},
    {17, 18, 20, 24, 20, 18, 17}, {16, 16, 16, 16, 16, 16, 31}, {17, 27, 21, 21, 17, 17, 17}, {17, 25, 21, 19, 17, 17, 17}, {14, 17, 17, 17, 17, 17, 14},
    {30, 17, 17, 30, 16, 16, 16}, {14, 17, 17, 17, 21, 18, 13}, {30, 17, 17, 30, 20, 18, 17}, {15, 16, 16, 14, 1, 1, 30}, {31, 4, 4, 4, 4, 4, 4},
    {17, 17, 17, 17, 17, 17, 14}, {17, 17, 17, 17, 17, 10, 4}, {17, 17, 17, 21, 21, 27, 17}, {17, 17, 10, 4, 10, 17, 17}, {17, 17, 10, 4, 4, 4, 4},
    {31, 1, 2, 4, 8, 16, 31}}};
}  // namespace

bool scritta_accesa(std::string_view testo, float u, float v, float mu, float mv) {
    if (testo.empty() || u < mu || v < mv || u >= 1 - mu || v >= 1 - mv) return false;
    const float col = (u - mu) / (1 - 2 * mu) * (static_cast<float>(testo.size()) * 6.0f - 1.0f), rig = (v - mv) / (1 - 2 * mv) * 7.0f;
    const auto i = static_cast<std::size_t>(col / 6.0f);
    const int c = static_cast<int>(col) - static_cast<int>(i) * 6;
    if (c > 4 || i >= testo.size()) return false;
    const char ch = testo[i];
    const int g = ch >= '0' && ch <= '9' ? ch - '0' : ch >= 'A' && ch <= 'Z' ? ch - 'A' + 10 : -1;
    return g >= 0 && (GLIFI[static_cast<std::size_t>(g)][static_cast<std::size_t>(rig)] >> (4 - c) & 1);
}

}  // namespace octane
