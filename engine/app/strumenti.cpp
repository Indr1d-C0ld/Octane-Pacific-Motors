// I quadranti. Ogni lancetta mostra un numero del nucleo, nessuno è decorativo.

#include <cmath>
#include <cstdio>
#include <numbers>

#include "guida.hpp"

namespace octane {

namespace {
constexpr double PIG = std::numbers::pi;

struct Quadrante { int cx, cy, r; double massimo; int tacche, per_numero, divisore; double zona; const char *sopra, *nome; };

void quadrante(Tela& t, const Quadrante& q, double valore, const Carattere& c) {
    const double a0 = 225 * PIG / 180, arco = 270 * PIG / 180;
    for (int y = -q.r - 3; y <= q.r + 3; ++y)
        for (int x = -q.r - 3; x <= q.r + 3; ++x) {
            const double d = std::hypot(x, y);
            if (d > q.r + 2.6) continue;
            if (d > q.r - 0.4) {   // ghiera cromata: chiara in alto a sinistra, scura in basso, con il riflesso dell'orizzonte
                const double l = 7.5 - 5.0 * (x + 2.2 * y) / (2.4 * q.r) + (std::abs(y - 2) < 2 ? -4.0 : 0.0);
                t.pixel(q.cx + x, q.cy + y, static_cast<std::uint8_t>(CROMO * 16 + std::clamp(static_cast<int>(l + retino(q.cx + x, q.cy + y) + 0.5), 0, 15)));
            } else {
                const double l = 1.1 + 1.5 * (d / q.r) * (y > 0 ? 1.0 : 0.3);
                t.pixel(q.cx + x, q.cy + y, static_cast<std::uint8_t>(VETRO * 16 + std::clamp(static_cast<int>(l + retino(q.cx + x, q.cy + y) + 0.5), 0, 15)));
            }
        }
    for (int i = 0; i <= q.tacche; ++i) {
        const double f = static_cast<double>(i) / q.tacche, a = a0 - arco * f, ca = std::cos(a), sa = std::sin(a);
        const bool lunga = i % q.per_numero == 0, rossa = q.zona > 0 && f * q.massimo >= q.zona - 1e-6;
        const double r1 = q.r - 3, r0 = r1 - (lunga ? 6 : 3);
        t.linea(q.cx + static_cast<int>(std::lround(r0 * ca)), q.cy - static_cast<int>(std::lround(r0 * sa)), q.cx + static_cast<int>(std::lround(r1 * ca)), q.cy - static_cast<int>(std::lround(r1 * sa)), rossa ? tinta::ROSSO : tinta::AVORIO);
        if (lunga) {
            char s[8];
            std::snprintf(s, sizeof s, "%d", static_cast<int>(f * q.massimo + 0.5) / q.divisore);
            c.disegna(t, q.cx + static_cast<int>(std::lround((q.r - 15) * ca)) + 1, q.cy - static_cast<int>(std::lround((q.r - 15) * sa)) - 3, s, tinta::AVORIO, Allinea::centro);
        }
    }
    c.disegna(t, q.cx, q.cy + q.r / 2 - 4, q.sopra, tinta::SABBIA, Allinea::centro);
    c.disegna(t, q.cx, q.cy + q.r / 2 + 6, q.nome, tinta::SABBIA, Allinea::centro);
    const double a = a0 - arco * std::clamp(valore / q.massimo, 0.0, 1.02), ca = std::cos(a), sa = std::sin(a);
    for (int o = -1; o <= 1; ++o)
        t.linea(q.cx + static_cast<int>(std::lround(-8 * ca + o * sa)), q.cy + static_cast<int>(std::lround(8 * sa + o * ca)), q.cx + static_cast<int>(std::lround((q.r - 8) * ca)), q.cy - static_cast<int>(std::lround((q.r - 8) * sa)), o == 0 ? tinta::ARANCIO : tinta::ROSSO);
    for (int y = -4; y <= 4; ++y)
        for (int x = -4; x <= 4; ++x)
            if (x * x + y * y < 20) t.pixel(q.cx + x, q.cy + y, static_cast<std::uint8_t>(CROMO * 16 + std::clamp(9 - x - 2 * y, 2, 15)));
}
}  // namespace

void disegna_strumenti(Tela& t, const Veicolo& v, const Comandi& c, const Carattere& piccolo, const Carattere& medio, const char* aiuti) {
    const auto& st = v.stato();
    const double mph = std::hypot(st.u, st.v) / 0.44704, giri = v.giri(), rosso = v.scheda().motore.omega_massimo * 30 / PIG;
    const double fondo_giri = rosso > 6000 ? 8000 : 6000;
    quadrante(t, {72, 470, 56, 140, 28, 4, 1, 0, "", "MPH"}, mph, piccolo);
    quadrante(t, {888, 470, 56, fondo_giri, static_cast<int>(fondo_giri / 250), 4, 1000, rosso - 500, "GIRI", "X1000"}, giri, piccolo);
    char s[48];
    t.rettangolo_pieno(812, 500, 16, 24, tinta::INCHIOSTRO), t.cornice(811, 499, 18, 26, tinta::GRIGIO);
    std::snprintf(s, sizeof s, "%s", st.marcia < 0 ? "R" : st.marcia == 0 ? "F" : std::to_string(st.marcia).c_str());
    medio.disegna(t, 820, 504, s, tinta::AVORIO, Allinea::centro);
    const auto barra = [&](int x, double val, std::uint8_t col) {
        t.rettangolo_pieno(x, 500, 5, 24, tinta::INCHIOSTRO), t.cornice(x - 1, 499, 7, 26, tinta::GRIGIO);
        const int h = static_cast<int>(std::lround(24 * std::clamp(val, 0.0, 1.0)));
        t.rettangolo_pieno(x, 524 - h, 5, h, col);
    };
    barra(140, c.gas, tinta::VERDE), barra(150, c.freno, tinta::ROSSO), barra(160, c.frizione, tinta::TURCHESE);
    std::snprintf(s, sizeof s, "%.0f KM/H", mph * 1.609344);
    piccolo.disegna(t, 140, 486, s, tinta::AVORIO, Allinea::sinistra, tinta::INCHIOSTRO);
    piccolo.disegna(t, 828, 486, aiuti, tinta::AVORIO, Allinea::destra, tinta::INCHIOSTRO);
}

}  // namespace octane
