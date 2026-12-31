#include "grafica/abitacolo.hpp"

#include <algorithm>
#include <cstdio>
#include <numbers>

#include "grafica/rumore.hpp"

namespace octane {

namespace {
constexpr float PIG = std::numbers::pi_v<float>;
constexpr Punto2 LUCE{-0.45f, -0.893f};   // viene dall'alto a sinistra

struct Tinta { std::uint8_t rampa; float tono; };

// Il profilo di un tondino, da q = -1 (lato in ombra) a q = +1 (lato in luce). Le bande nette del cromo sono quelle degli originali
Tinta profilo(const std::string& materia, float q) {
    static constexpr float Q[] = {-1.0f, -0.80f, -0.62f, -0.22f, 0.0f, 0.22f, 0.45f, 0.80f, 0.93f, 1.0f};
    static constexpr float CR[] = {7.0f, 7.0f, 0.5f, 2.0f, 6.0f, 9.5f, 13.5f, 15.0f, 9.0f, 6.0f}, NE[] = {4.0f, 2.0f, 0.0f, 0.0f, 1.0f, 2.0f, 3.5f, 9.5f, 5.0f, 2.0f};
    static constexpr float LE[] = {3.0f, 2.0f, 1.5f, 4.0f, 6.0f, 7.5f, 9.0f, 13.5f, 10.0f, 5.0f}, VE[] = {3.0f, 2.0f, 2.0f, 4.0f, 6.0f, 8.0f, 8.5f, 13.0f, 10.0f, 4.0f};
    static constexpr float TE[] = {2.0f, 2.0f, 3.0f, 5.5f, 7.5f, 9.0f, 10.5f, 14.0f, 11.5f, 5.0f};     // teak oliato: più chiaro e dorato del noce
    static constexpr float SM[] = {4.0f, 3.0f, 4.0f, 6.0f, 8.0f, 9.5f, 11.0f, 14.5f, 12.0f, 7.0f};   // smalto: bianco, avorio, rosso, azzurro
    struct Materiale { const char* nome; std::uint8_t rampa; const float* toni; float su; };
    static constexpr Materiale MATERIE[] = {{"cromo", CROMO, CR, 0}, {"nero", VETRO, NE, 0}, {"legno", TERRA, LE, 0}, {"teak", PAGLIA, TE, 0}, {"vernice", VERNICE_A, VE, 0}, {"bianco", NEUTRO, SM, 2}, {"avorio", PAGLIA, SM, 0}, {"rosso", LUCI, nullptr, 0},
                                            {"azzurro", CIELO, SM, -1}, {"verde", CIPRESSO, SM, -1}, {"pelle", TERRA, NE, 1}};
    const Materiale* m = std::find_if(std::begin(MATERIE), std::end(MATERIE), [&](const Materiale& x) { return materia == x.nome; });
    if (m == std::end(MATERIE)) m = MATERIE;
    if (!m->toni) return {LUCI, q > 0.72f ? 5.0f : q > 0.30f ? 4.0f : q > -0.35f ? 3.0f : 2.0f};   // il rosso sta nella rampa delle luci: quattro toni pieni
    const float* t = m->toni;
    int i = 0;
    while (i < 8 && q > Q[i + 1]) ++i;
    return {m->rampa, std::clamp(m->su + mescola(t[i], t[i + 1], std::clamp((q - Q[i]) / (Q[i + 1] - Q[i]), 0.0f, 1.0f)), 0.0f, 15.0f)};
}

float a_segmento(Punto2 p, Punto2 a, Punto2 b, Punto2& vicino) {
    const float dx = b.x - a.x, dy = b.y - a.y, l2 = std::max(1e-6f, dx * dx + dy * dy), t = std::clamp(((p.x - a.x) * dx + (p.y - a.y) * dy) / l2, 0.0f, 1.0f);
    vicino = {a.x + t * dx, a.y + t * dy};
    return std::hypot(p.x - vicino.x, p.y - vicino.y);
}
bool dentro(const std::vector<Punto2>& c, Punto2 p) {
    bool si = false;
    for (std::size_t i = 0, j = c.size() - 1; i < c.size(); j = i++)
        if ((c[i].y > p.y) != (c[j].y > p.y) && p.x < (c[j].x - c[i].x) * (p.y - c[i].y) / (c[j].y - c[i].y) + c[i].x) si = !si;
    return si;
}

// La mano che disegna: campiture e tondini, sempre con il contorno d'inchiostro
struct Mano {
    Tela& t;
    std::vector<std::uint8_t>* m = nullptr;
    void punto(int x, int y, Tinta c) const {
        if (x < 0 || y < 0 || x >= t.larghezza() || y >= t.altezza()) return;
        t.pixel(x, y, static_cast<std::uint8_t>(c.rampa * 16 + (c.rampa == SISTEMA || c.rampa == LUCI ? static_cast<int>(c.tono) : tratto(c.tono, x, y))));
        if (m) (*m)[static_cast<std::size_t>(y) * static_cast<std::size_t>(t.larghezza()) + static_cast<std::size_t>(x)] = 1;
    }
    template <class F>
    void area(float x0, float y0, float x1, float y1, F&& f) const {
        for (int y = std::max(0, static_cast<int>(y0)); y <= std::min(t.altezza() - 1, static_cast<int>(y1)); ++y)
            for (int x = std::max(0, static_cast<int>(x0)); x <= std::min(t.larghezza() - 1, static_cast<int>(x1)); ++x) f(x, y, Punto2{static_cast<float>(x) + 0.5f, static_cast<float>(y) + 0.5f});
    }
    template <class F>
    void campitura(const std::vector<Punto2>& c, F&& tinta, bool filo = true) const {
        float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f;
        for (const Punto2& p : c) x0 = std::min(x0, p.x), x1 = std::max(x1, p.x), y0 = std::min(y0, p.y), y1 = std::max(y1, p.y);
        area(x0 - 2, y0 - 2, x1 + 2, y1 + 2, [&](int x, int y, Punto2 p) {
            const bool in = dentro(c, p);
            if (filo) {
                Punto2 v;
                for (std::size_t i = 0, j = c.size() - 1; i < c.size(); j = i++)
                    if (a_segmento(p, c[j], c[i], v) < 0.9f) { punto(x, y, {SISTEMA, 0}); return; }
            }
            if (in) punto(x, y, tinta(p));
        });
    }
    void tondino(const std::vector<Punto2>& c, float r, bool chiuso, const std::string& materia) const {
        float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f;
        for (const Punto2& p : c) x0 = std::min(x0, p.x), x1 = std::max(x1, p.x), y0 = std::min(y0, p.y), y1 = std::max(y1, p.y);
        area(x0 - r - 2, y0 - r - 2, x1 + r + 2, y1 + r + 2, [&](int x, int y, Punto2 p) {
            float d = 1e9f;
            Punto2 q{}, v;
            for (std::size_t i = chiuso ? 0 : 1; i < c.size(); ++i)
                if (const float e = a_segmento(p, c[(i + c.size() - 1) % c.size()], c[i], v); e < d) d = e, q = v;
            if (d > r + 1.3f) return;
            punto(x, y, d > r ? Tinta{SISTEMA, 0} : profilo(materia, ((p.x - q.x) * LUCE.x + (p.y - q.y) * LUCE.y) / r));
        });
    }
    void anello(float cx, float cy, float R, float r, const std::string& materia) const {
        area(cx - R - r - 2, cy - R - r - 2, cx + R + r + 2, cy + R + r + 2, [&](int x, int y, Punto2 p) {
            const float dx = p.x - cx, dy = p.y - cy, h = std::hypot(dx, dy), d = h - R;
            if (std::abs(d) > r + 1.3f) return;
            punto(x, y, std::abs(d) > r ? Tinta{SISTEMA, 0} : profilo(materia, d * (dx * LUCE.x + dy * LUCE.y) / (std::max(h, 1.0f) * r)));
        });
    }
    void sfera(float cx, float cy, float r, const std::string& materia) const {
        area(cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2, [&](int x, int y, Punto2 p) {
            const float d = std::hypot(p.x - cx, p.y - cy);
            if (d <= r + 1.3f) punto(x, y, d > r ? Tinta{SISTEMA, 0} : profilo(materia, ((p.x - cx) * LUCE.x + (p.y - cy) * LUCE.y) / r));
        });
    }
};

std::vector<Punto2> tondo(const Rettangolo& r, float g) {
    std::vector<Punto2> o;
    const auto x0 = static_cast<float>(r.x), y0 = static_cast<float>(r.y), x1 = x0 + static_cast<float>(r.w), y1 = y0 + static_cast<float>(r.h);
    const Punto2 c[4] = {{x1 - g, y0 + g}, {x1 - g, y1 - g}, {x0 + g, y1 - g}, {x0 + g, y0 + g}};
    for (int i = 0; i < 4; ++i)
        for (int k = 0; k <= 5; ++k) { const float a = PIG * 0.5f * (static_cast<float>(i) - 1 + static_cast<float>(k) / 5); o.push_back({c[i].x + g * std::cos(a), c[i].y + g * std::sin(a)}); }
    return o;
}

// La materia di plancia e gruppo strumenti: righe orizzontali, venature, damasco
Tinta superficie(const std::string& materia, Punto2 p, float y0, float y1) {
    const float q = (p.y - y0) / (y1 - y0);
    const auto x = static_cast<std::uint32_t>(p.x), y = static_cast<std::uint32_t>(p.y);
    if (materia == "legno") {
        const float vena = std::sin(p.y * 0.55f + 2.2f * std::sin(p.x * 0.021f) + 1.3f * std::sin(p.x * 0.063f + p.y * 0.04f));
        return {TERRA, 5.6f + (vena > 0.55f ? 2.4f : vena < -0.62f ? -3.0f : 0.0f) - 1.5f * q};
    }
    if (materia == "alluminio") {   // tornito a cerchi sovrapposti
        const float cx = std::fmod(p.x, 11.0f) - 5.5f, cy = std::fmod(p.y, 11.0f) - 5.5f, a = std::atan2(cy, cx) * 2;
        return {CROMO, 9.5f + 4.0f * std::sin(a) - (cx * cx + cy * cy > 27 ? 3.0f : 0.0f)};
    }
    if (materia == "trapuntato" || materia == "trapuntato_bianco" || materia == "trapuntato_rosso") {   // a rombi, con il bottone dove le cuciture si incrociano
        const float u = std::fmod(p.x + p.y * 1.6f + 960, 24.0f) - 12, v = std::fmod(p.x - p.y * 1.6f + 960, 24.0f) - 12, orlo = std::min(12 - std::abs(u), 12 - std::abs(v));
        const float t = orlo < 1.1f ? 0.5f : 5.0f - 1.6f * q + 0.18f * orlo - 0.10f * (u - v);
        if (materia == "trapuntato_rosso") return {LUCI, orlo < 1.1f ? 0.0f : t > 6.4f ? 4.0f : t > 4.6f ? 3.0f : 2.0f};
        return materia == "trapuntato" ? Tinta{VETRO, t * 0.8f} : Tinta{NEUTRO, orlo < 1.1f ? 8.0f : std::min(14.0f, t + 7.6f)};
    }
    if (materia == "pelle") {   // cuoio marrone, cucito in cima e in fondo
        const bool punto = (q > 0.10f && q < 0.16f) || (q > 0.86f && q < 0.92f);
        return {TERRA, punto && std::fmod(p.x, 6.0f) < 3.5f ? 10.0f : (sorte(x * 5 + y * 7919, 7) < 0.08f ? 6.0f : 4.6f) - 1.8f * q};
    }
    if (materia == "bianco") return {NEUTRO, q < 0.10f ? 15.0f : 13.0f - 3.5f * q};
    if (materia == "vernice") return {VERNICE_A, q < 0.10f ? 12.6f : q < 0.62f ? 8.0f : 8.0f - 6.5f * (q - 0.62f) / 0.38f};
    // vinile a buccia: nero con una grana rada
    return {VETRO, (sorte(x * 3 + y * 7919, 5) < 0.10f ? 6.0f : 3.6f) - 2.4f * q};
}
}  // namespace

int Abitacolo::margine(const Strumento& s) { return s.tipo == Tipo::velocita || s.tipo == Tipo::giri ? 14 : 7; }

double Abitacolo::angolo(const Strumento& s, double f) {
    const bool grande = s.tipo == Tipo::velocita || s.tipo == Tipo::giri;
    if (s.tipo == Tipo::orologio) return PIG * 0.5 - 2 * std::numbers::pi * f;
    return (grande ? 225.0 - 270.0 * std::clamp(f, 0.0, 1.03) : 200.0 - 220.0 * std::clamp(f, 0.0, 1.0)) * std::numbers::pi / 180.0;
}

void Abitacolo::quadrante(Tela& t, const Strumento& s, const Carattere& c) const {
    const Mano mano{t, nullptr};
    const auto qx = static_cast<float>(s.x), qy = static_cast<float>(s.y), r = static_cast<float>(s.r);
    mano.area(qx - r, qy - r, qx + r, qy + r, [&](int x, int y, Punto2 p) {
        const float d = std::hypot(p.x - qx, p.y - qy);
        if (d >= r) return;
        if (s.fondo == "chiaro") { mano.punto(x, y, {NEUTRO, d > r * 0.90f ? 8.0f : p.y < qy - r * 0.45f ? 11.0f : 13.0f}); return; }
        if (s.fondo == "cono" && d < r * 0.46f) {   // il centro tornito della Sting Ray: riflessi a ventaglio
            const float a = std::atan2(p.y - qy, p.x - qx);
            mano.punto(x, y, d > r * 0.41f ? Tinta{SISTEMA, 0} : Tinta{CROMO, 8.5f + 5.5f * std::sin(2 * a + 0.9f)});
            return;
        }
        mano.punto(x, y, {VETRO, d > r * 0.90f ? 0.0f : 1.0f});
    });
    const std::uint8_t segno = s.fondo == "chiaro" ? tinta::NERO : tinta::BIANCO;
    const bool grande = s.tipo == Tipo::velocita || s.tipo == Tipo::giri;
    const int tacche = s.tipo == Tipo::velocita ? static_cast<int>(s.massimo / 5) : s.tipo == Tipo::giri ? static_cast<int>(s.massimo / 250) : s.tipo == Tipo::orologio ? 12 : 4;
    const int numero = s.tipo == Tipo::velocita ? (r < 46 && s.massimo > 100 ? 8 : 4) : s.tipo == Tipo::giri ? (r < 34 ? 8 : 4) : 1;
    for (int i = 0; i <= tacche; ++i) {
        const double a = angolo(s, static_cast<double>(i) / tacche), ca = std::cos(a), sa = std::sin(a);
        const bool lunga = i % (grande ? (s.tipo == Tipo::velocita ? 2 : 4) : 2) == 0;
        const double r1 = r - 5, r0 = r1 - (lunga ? 5 : 2);
        const auto X = [&](double q) { return s.x + static_cast<int>(std::lround(q * ca)); };
        const auto Y = [&](double q) { return s.y - static_cast<int>(std::lround(q * sa)); };
        t.linea(X(r0), Y(r0), X(r1), Y(r1), segno);
        if (grande && i % numero == 0 && r > 22) {
            char b[16];
            std::snprintf(b, sizeof b, "%d", s.tipo == Tipo::velocita ? i * 5 : i / 4);
            c.disegna(t, X(r - (s.tipo == Tipo::velocita ? 18 : 16)) + 1, Y(r - (s.tipo == Tipo::velocita ? 17 : 16)) - 3, b, segno, Allinea::centro);
        }
    }
    const char* nome = s.tipo == Tipo::velocita ? "MPH" : s.tipo == Tipo::giri ? "RPM" : s.tipo == Tipo::benzina ? "FUEL" : s.tipo == Tipo::acqua ? "TEMP" : s.tipo == Tipo::olio ? "OIL" : s.tipo == Tipo::ampere ? "AMP" : s.tipo == Tipo::soffio ? "BOOST" : "";
    c.disegna(t, s.x + 1, s.y + static_cast<int>(r * (grande ? 0.52f : 0.34f)), nome, s.fondo == "chiaro" ? tinta::NERO : grande ? tinta::SABBIA : tinta::GIALLO, Allinea::centro);
    mano.anello(qx, qy, r, grande ? 3.2f : 2.4f, "cromo");
}

// Il quadro elettroluminescente dell'Imperial: scale diritte color acqua sul nero, con la barra che cresce
void Abitacolo::nastro(Tela& t, const Strumento& s, const Carattere& c) const {
    const Mano mano{t, nullptr};
    const auto bordo = tondo({s.x - s.largo, s.y - s.r, 2 * s.largo, 2 * s.r}, static_cast<float>(std::min(s.r / 2, 6)));
    mano.campitura(bordo, [&](Punto2 p) { return Tinta{VETRO, p.y < static_cast<float>(s.y - s.r + 3) ? 0.0f : 1.0f}; });
    if (s.tamburo) { mano.tondino(bordo, 2.6f, true, "cromo"); return; }   // i numeri scorrono: li disegna tamburo()
    const bool grande = s.tipo == Tipo::velocita || s.tipo == Tipo::giri;
    const int x0 = s.x - s.largo + margine(s), x1 = s.x + s.largo - margine(s), giu = s.y + s.r - 4;
    if (grande) {
        const double salto = s.tipo == Tipo::velocita ? 5 : 250;
        const int tacche = static_cast<int>(s.massimo / salto), ogni = s.largo > 90 ? 2 : 4;
        for (int i = 0; i <= tacche; ++i) {
            const int x = x0 + (x1 - x0) * i / tacche;
            t.linea_verticale(x, giu - (i % 2 ? 11 : 14), giu - 8, tinta::TURCHESE);
            if (i % (2 * ogni) == 0) c.disegna(t, x + 1, s.y - s.r + 5, std::to_string(s.tipo == Tipo::velocita ? i * 5 : i / 4), tinta::TURCHESE, Allinea::centro);
        }
    } else {
        const char* nome = s.tipo == Tipo::benzina ? "FUEL" : s.tipo == Tipo::acqua ? "TEMP" : s.tipo == Tipo::olio ? "OIL" : "AMP";
        c.disegna(t, s.x + 1, s.y - s.r + 4, nome, tinta::TURCHESE, Allinea::centro);
    }
    mano.tondino(bordo, grande ? 2.6f : 1.8f, true, "cromo");
}

// Il tachimetro della Toronado: un cilindro coi numeri che gira dietro a una finestra, e un filo rosso fermo a metà
void Abitacolo::tamburo(Tela& t, const Strumento& s, double mph) const {
    constexpr double RAGGI = 1.35;                                   // rad fra il centro della finestra e il suo bordo
    const int x0 = s.x - s.largo + 5, x1 = s.x + s.largo - 5, alto = s.r - 4;
    const double passo = 0.066;                                      // rad per miglio
    for (int v = 0; v <= static_cast<int>(s.massimo); v += 5) {
        const double a = (v - std::clamp(mph, 0.0, s.massimo)) * passo;
        if (std::abs(a) > RAGGI) continue;
        const int y = s.y - static_cast<int>(std::lround(std::sin(a) / std::sin(RAGGI) * alto));
        const bool lontano = std::abs(a) > 0.95;                     // verso i bordi il cilindro volta e si legge meno
        const std::uint8_t tinta_ = lontano ? tinta::GRIGIO : tinta::BIANCO;
        t.linea_orizzontale(x0, x0 + (v % 10 ? 6 : 11), y, tinta_), t.linea_orizzontale(x1 - (v % 10 ? 6 : 11), x1, y, tinta_);
        if (v % 10 == 0 && std::abs(y - s.y) < alto - 5) (lontano ? piccolo_ : medio_)->disegna(t, s.x + 1, y - (lontano ? 3 : 7), std::to_string(v), tinta_, Allinea::centro);
    }
    t.linea_orizzontale(x0 - 2, x0 + 14, s.y, tinta::ARANCIO), t.linea_orizzontale(x1 - 14, x1 + 2, s.y, tinta::ARANCIO);
}

void Abitacolo::dipingi(const Carattere& piccolo, const Carattere& medio) {
    piccolo_ = &piccolo, medio_ = &medio;
    maschera_.assign(static_cast<std::size_t>(LARGHEZZA_TELA) * ALTEZZA_TELA, 1);
    const Mano mano{strato_, &maschera_};
    const auto W = static_cast<float>(LARGHEZZA_TELA), H = static_cast<float>(ALTEZZA_TELA), sopra = static_cast<float>(sopra_), sotto = static_cast<float>(sotto_);
    // il cielo dell'abitacolo: finta pelle a forellini, cucita a teli, più buia negli angoli
    const bool cielo = scoperta_ && !capote_su_;   // a capote giù sopra il parabrezza non c'è niente: si vede fuori
    if (cielo) std::fill(maschera_.begin(), maschera_.end(), std::uint8_t{0});
    else if (scoperta_) {                          // la tela vista da sotto, con le centine di legno: del colore di cui è fatta
        static const std::map<std::string, Tinta> TELE{{"sabbia", {PAGLIA, 2.2f}}, {"nera", {ASFALTO, 1.4f}}, {"bianca", {NEUTRO, 7.6f}}, {"crema", {LUCI, 11.4f}}, {"azzurra", {VETRO, 6.8f}}, {"blu", {MARE, 0.8f}}, {"vino", {TERRA, 0.8f}}, {"rossa", {LUCI, 1.4f}},
                                                       {"tabacco", {TERRA, 3.8f}}, {"turchese", {CIPRESSO, 4.8f}}, {"verde", {VERDE, 3.6f}}, {"arancio", {TERRA, 6.4f}}, {"gialla", {PAGLIA, 6.6f}}, {"oro", {PAGLIA, 4.8f}}};
        const Tinta tela = TELE.at(tela_);
        mano.area(0, 0, W, H, [&](int x, int y, Punto2 p) {
            const float arco = p.y + 0.00006f * (p.x - 480) * (p.x - 480), legno = std::fmod(arco + 8, 34.0f), luce = std::max(0.0f, 1.0f - std::hypot((p.x - 520) / 620, p.y / 420));
            if (legno < 7) return mano.punto(x, y, {TERRA, legno < 1.2f ? 9.0f : legno > 5.8f ? 2.0f : 5.5f});
            mano.punto(x, y, {tela.rampa, std::clamp(tela.tono + 3.6f * luce + ((x + y) % 4 == 0 ? 0.8f : 0.0f) - (legno < 11 ? 1.4f : 0.0f), 0.0f, tela.rampa == LUCI ? 14.0f : 15.0f)});
        });
    }
    else mano.area(0, 0, W, H, [&](int x, int y, Punto2 p) {
        const float luce = std::max(0.0f, 1.0f - std::hypot((p.x - 520) / 560, p.y / 420)), telo = std::fmod(p.x + 60 + (p.x - 480) * p.y * 0.0006f, 120.0f);
        const bool foro = y % 6 == 2 && (x + (y / 6 % 2) * 3) % 6 == 1;
        mano.punto(x, y, {CROMO, std::clamp((telo < 1.2f ? 0.0f : telo < 2.6f ? 4.6f : foro ? 0.6f : 2.0f) + 2.4f * luce, 0.0f, 15.0f)});
    });
    // aletta parasole, con le cuciture
    if (!cielo) mano.campitura({{212, -6}, {664, -6}, {650, 27}, {640, 32}, {238, 32}, {226, 27}}, [&](Punto2 p) { return Tinta{CROMO, p.y > 27 ? 4.0f : std::fmod(p.y, 7.0f) < 1.0f ? 6.0f : 9.0f + 2.0f * (p.y < 6)}; });
    if (porta_) {   // la porta: strisce in diagonale, bracciolo, manovella
        mano.campitura({{-4, 316}, {96, 330}, {206, sopra + 8}, {262, H + 4}, {-4, H + 4}}, [&](Punto2 p) {
            const float k = (p.x * 0.80f - (p.y - 330) * 0.60f + 140) / 260;
            return Tinta{CROMO, std::clamp(1.0f + 7.5f * k + (std::fmod(p.x * 0.80f + 400 - p.y * 0.60f, 22.0f) < 2.5f ? -2.4f : 0.0f), 0.0f, 9.0f)};
        });
        mano.tondino({{-6, 452}, {70, 470}, {128, 548}}, 9, false, plancia_ == "vernice" ? "vernice" : "nero");
    } else {        // niente porta: la fiancata del guscio, che scende a metà coscia, e di là la strada. Anche sotto il tettuccio
        const std::vector<Punto2> bordo{{-8, 474}, {52, 476}, {112, 462}, {158, 430}, {208, sopra + 6}};
        if (!cielo) mano.area(0, 0, 160, H, [&](int x, int y, Punto2 p) { if (dentro({{-8, 84}, {128, 62}, {158, 362}, {158, 480}, {-8, 480}}, p)) maschera_[static_cast<std::size_t>(y) * LARGHEZZA_TELA + static_cast<std::size_t>(x)] = 0; });
        const std::uint8_t lamiera = plancia_ == "vernice" ? std::uint8_t{VERNICE_A} : std::uint8_t{VETRO};
        std::vector<Punto2> guscio = bordo;
        guscio.insert(guscio.end(), {{262, H + 4}, {-8, H + 4}});
        mano.campitura(guscio, [&](Punto2 p) { return Tinta{lamiera, std::clamp(5.4f - 0.045f * (p.y - 440) + 0.008f * p.x, 0.0f, 7.0f)}; });
        mano.tondino(bordo, 6, false, plancia_ == "vernice" ? "vernice" : "nero");
    }
    if (porta_ && manovella_) mano.tondino({{40, 508}, {74, 486}}, 3.5f, false, "cromo"), mano.sfera(76, 484, 7, "nero"), mano.sfera(38, 509, 6, "cromo");
    // plancia: imbottitura, filo di luce, fascia, parte bassa
    mano.campitura({{168, sopra}, {W + 6, sopra - 4}, {W + 6, H + 6}, {214, H + 6}}, [&](Punto2 p) {
        const float y = p.y - sopra;
        if (y < 3) return Tinta{plancia_ == "vernice" ? std::uint8_t{VERNICE_A} : std::uint8_t{CROMO}, plancia_ == "vernice" ? 13.0f : 9.0f};
        if (y < 24 && plancia_ != "vernice") return Tinta{VETRO, y < 7 ? 6.6f : 4.6f - 0.22f * y};
        if (p.y < sotto) return superficie(plancia_, p, sopra + (plancia_ == "vernice" ? 0.0f : 24.0f), sotto);
        return Tinta{VETRO, 4.4f - 0.06f * (p.y - sotto)};
    });
    if (plancia_ != "vernice") mano.tondino({{188, sopra + 25}, {W + 8, sopra + 22}}, 2.6f, false, "cromo");
    mano.tondino({{204, sotto}, {W + 8, sotto - 2}}, plancia_ == "vernice" ? 2.0f : 3.4f, false, "cromo");
    if (cassetto_.w) {
        const auto c = tondo(cassetto_, 7);
        mano.campitura(c, [&](Punto2 p) { Tinta t = superficie(plancia_, p, static_cast<float>(cassetto_.y), static_cast<float>(cassetto_.y + cassetto_.h)); t.tono += p.y < static_cast<float>(cassetto_.y + 4) ? 3.0f : 0.8f; return t; });
        mano.sfera(static_cast<float>(cassetto_.x + cassetto_.w / 2), static_cast<float>(cassetto_.y + 13), 6, "cromo");
        const bool chiara = plancia_ == "bianco" || plancia_ == "trapuntato_bianco";
        piccolo.doppio().disegna(strato_, cassetto_.x + cassetto_.w / 2, cassetto_.y + cassetto_.h - 27, scritta_, chiara ? std::uint8_t{VETRO * 16 + 2} : std::uint8_t{CROMO * 16 + 14}, Allinea::centro, chiara ? std::uint8_t{NEUTRO * 16 + 10} : std::uint8_t{0});   // una targhetta cromata, non la mascherina delle casse
    }
    if (gruppo_.w) {
        const auto c = tondo(gruppo_, static_cast<float>(std::min(gruppo_.h / 2 - 1, 26)));
        mano.campitura(c, [&](Punto2 p) { return superficie(gruppo_materia_, p, static_cast<float>(gruppo_.y), static_cast<float>(gruppo_.y + gruppo_.h)); });
        mano.tondino(c, 3.0f, true, "cromo");
    }
    if (radio_.w) {   // autoradio: scala, due manopole, cinque tasti
        mano.campitura(tondo(radio_, 5), [&](Punto2 p) { return Tinta{CROMO, p.y < static_cast<float>(radio_.y + 3) ? 15.0f : std::fmod(p.y, 4.0f) < 1.0f ? 8.0f : 11.0f}; });
        const bool ritta = radio_.h > radio_.w;   // nella Sting Ray l'autoradio sta in piedi: scala verticale, manopole sotto
        const Rettangolo v = ritta ? Rettangolo{radio_.x + radio_.w / 2 - 10, radio_.y + 7, 20, radio_.h - 34} : Rettangolo{radio_.x + 24, radio_.y + 7, radio_.w - 48, 17};
        mano.campitura(tondo(v, 3), [&](Punto2) { return Tinta{VETRO, 1.0f}; });
        if (ritta) {
            const char* scala[] = {"16", "12", "8", "6"};
            for (int i = 0; i < 4; ++i) piccolo.disegna(strato_, v.x + v.w / 2 + 1, v.y + 3 + i * (v.h - 11) / 3, scala[i], LUCI * 16 + 8, Allinea::centro);
            for (int x = v.x + 2; x < v.x + v.w - 2; ++x) strato_.pixel(x, v.y + v.h * 4 / 9, tinta::ROSSO);
        } else {
            const char* scala = "6 8 10 14";   // le radio strette ne mostrano meno, mai un numero tagliato
            for (const char* corta : {"6 8 10", "8 10"}) if (piccolo.misura(scala) > v.w) scala = corta;
            piccolo.disegna(strato_, v.x + v.w / 2 + 1, v.y + 3, scala, LUCI * 16 + 8, Allinea::centro);
            strato_.linea_verticale(v.x + v.w * 5 / 9, v.y + 2, v.y + v.h - 3, tinta::ROSSO);
        }
        for (const int x : {radio_.x + 12, radio_.x + radio_.w - 12}) mano.sfera(static_cast<float>(x), static_cast<float>(ritta ? radio_.y + radio_.h - 14 : radio_.y + 16), 7, "cromo");
        for (int i = 0; i < 5 && !ritta; ++i) mano.campitura(tondo({v.x + 1 + i * (v.w / 5), radio_.y + radio_.h - 14, v.w / 5 - 3, 8}, 2), [&](Punto2 p) { return Tinta{NEUTRO, p.y < static_cast<float>(radio_.y + radio_.h - 11) ? 15.0f : 9.0f}; });
    }
    // gli strumenti aggiunti sulla colonna hanno il loro sostegno, dietro a tutti gli altri, e il loro guscio; quelli incassati nella plancia no
    const auto fuori = [&](const Strumento& s) { return s.incassato ? false : gruppo_.w == 0 || s.y < gruppo_.y || s.x < gruppo_.x || s.x > gruppo_.x + gruppo_.w; };
    for (const Strumento& s : strumenti_)
        if (fuori(s)) mano.tondino({{static_cast<float>(s.x), static_cast<float>(s.y + s.r)}, {static_cast<float>(s.x + volante_x_) * 0.5f, static_cast<float>(s.y + s.r + 44)}}, 7, false, "cromo");
    for (const Strumento& s : strumenti_) {
        const auto y = static_cast<float>(s.y), x = static_cast<float>(s.x), r = static_cast<float>(s.r);
        if (fuori(s)) mano.sfera(x, y, r + 5, "nero");
        if (s.largo > 0) { nastro(strato_, s, piccolo); continue; }
        quadrante(strato_, s, piccolo);
        mano.area(x - r - 4, y - r - 4, x + r + 4, y + r + 4, [&](int xx, int yy, Punto2 p) { if (std::hypot(p.x - x, p.y - y) < r + 4) maschera_[static_cast<std::size_t>(yy) * LARGHEZZA_TELA + static_cast<std::size_t>(xx)] = 1; });
    }
    for (const Tastiera& k : tastiere_) {   // i pulsanti: una cornice di cromo, i tasti d'avorio uno sotto l'altro
        mano.campitura(tondo({k.r.x - 4, k.r.y - 4, k.r.w + 8, k.r.h + 8}, 5), [&](Punto2 p) { return Tinta{CROMO, p.y < static_cast<float>(k.r.y - 1) ? 15.0f : 10.0f - 4.0f * (p.y - static_cast<float>(k.r.y)) / static_cast<float>(k.r.h)}; });
        const int alto = k.r.h / static_cast<int>(k.tasti.size());
        for (std::size_t i = 0; i < k.tasti.size(); ++i) {
            const Rettangolo b{k.r.x, k.r.y + static_cast<int>(i) * alto, k.r.w, alto - 2};
            mano.campitura(tondo(b, 2), [&](Punto2 p) { return Tinta{NEUTRO, p.y < static_cast<float>(b.y + 3) ? 15.0f : p.y > static_cast<float>(b.y + b.h - 2) ? 8.0f : 12.0f}; });
            piccolo.disegna(strato_, b.x + b.w / 2 + 1, b.y + (b.h - 7) / 2 + 1, k.tasti[i], tinta::NERO, Allinea::centro);
        }
    }
    // i vetri: si ritagliano, poi la cornice. Le parti della plancia davanti al vetro restano
    const std::vector<std::uint8_t> prima(strato_.dati(), strato_.dati() + maschera_.size());
    for (const Vetro& v : vetri_)
        mano.area(0, 0, W, H, [&](int x, int y, Punto2 p) { if (dentro(v.contorno, p)) maschera_[static_cast<std::size_t>(y) * LARGHEZZA_TELA + static_cast<std::size_t>(x)] = 0; });
    if (esterno_[2] > 0) {   // specchietto tondo sulla porta, visto da dietro il vetro: riflette cielo e terra
        const float x = esterno_[0], y = esterno_[1], r = esterno_[2];
        mano.tondino({{x + r * 0.3f, y + r * 0.7f}, {x + r * 0.9f, y + r * 2.3f}}, r * 0.17f, false, "cromo");
        mano.area(x - r - 2, y - r - 2, x + r + 2, y + r + 2, [&](int xx, int yy, Punto2 p) {
            const float d = std::hypot(p.x - x, p.y - y), q = (p.y - y) / r;
            if (d > r + 1.3f) return;
            mano.punto(xx, yy, d > r ? Tinta{SISTEMA, 0} : d > r * 0.80f ? profilo("cromo", ((p.x - x) * LUCE.x + (p.y - y) * LUCE.y) / r) : d > r * 0.74f ? Tinta{SISTEMA, 0} : q < -0.02f ? Tinta{CIELO, 11.0f + 3.0f * q} : q < 0.06f ? Tinta{CIPRESSO, 2.0f} : Tinta{PAGLIA, 8.0f});
        });
    }
    for (const Vetro& v : vetri_) mano.tondino(v.contorno, v.spessore, true, v.cornice);
    for (const auto& c : cupole_)   // imbottitura: filo di luce sul bordo alto, poi il vinile che scende nel buio
        mano.campitura(c, [&](Punto2 p) {
            float orlo = p.y;   // il bordo alto della cupola su questa colonna
            for (std::size_t i = 0, j = c.size() - 1; i < c.size(); j = i++)
                if ((c[i].x > p.x) != (c[j].x > p.x)) orlo = std::min(orlo, c[j].y + (p.x - c[j].x) * (c[i].y - c[j].y) / (c[i].x - c[j].x));
            const float su = p.y - orlo;
            const auto x = static_cast<std::uint32_t>(p.x), y = static_cast<std::uint32_t>(p.y);
            return su < 2.5f ? Tinta{CROMO, 8.0f} : su < 6 ? Tinta{VETRO, 7.0f} : Tinta{VETRO, std::max(1.0f, (sorte(x * 3 + y * 7919, 5) < 0.10f ? 6.4f : 4.8f) - 0.07f * su)};
        });
    for (const Strumento& s : strumenti_) {   // un contagiri sulla colonna sta davanti al parabrezza: si ridipinge sopra
        const auto y = static_cast<float>(s.y), x = static_cast<float>(s.x), r = static_cast<float>(s.r) + 6.4f;
        if (s.y - s.r > sopra_ + 8) continue;
        mano.area(x - r, y - r, x + r, y + r, [&](int xx, int yy, Punto2 p) {
            if (std::hypot(p.x - x, p.y - y) > r) return;
            const auto k = static_cast<std::size_t>(yy) * LARGHEZZA_TELA + static_cast<std::size_t>(xx);
            strato_.pixel(xx, yy, prima[k]), maschera_[k] = 1;
        });
    }
    // specchietto
    const Rettangolo& s = specchio;
    const float sx = static_cast<float>(s.x) + static_cast<float>(s.w) * 0.5f;
    if (specchio_in_piedi_) {   // poggia sulla plancia: gambo corto e piede tondo
        const float base = static_cast<float>(sopra_) + 5;
        mano.tondino({{sx, static_cast<float>(s.y + s.h) + 3}, {sx, base}}, 5, false, "cromo"), mano.sfera(sx, base - 1, 10, "cromo");
    } else if (cielo) {           // senza tetto pende dal bordo del parabrezza
        float bordo = static_cast<float>(s.y) - 8;
        for (const Vetro& v : vetri_)
            for (std::size_t i = 0, j = v.contorno.size() - 1; i < v.contorno.size(); j = i++)
                if ((v.contorno[i].x > sx) != (v.contorno[j].x > sx)) bordo = std::min(bordo, v.contorno[j].y + (sx - v.contorno[j].x) * (v.contorno[i].y - v.contorno[j].y) / (v.contorno[i].x - v.contorno[j].x));
        mano.tondino({{sx, bordo}, {sx, static_cast<float>(s.y) - 4}}, 5, false, "cromo"), mano.sfera(sx, bordo, 7, "cromo");
    } else
        mano.tondino({{sx, -8}, {sx, static_cast<float>(s.y) - 4}}, 5, false, "cromo"), mano.sfera(sx, static_cast<float>(s.y) - 9, 8, "cromo");
    mano.campitura(tondo({s.x - 5, s.y - 5, s.w + 10, s.h + 10}, 8), [](Punto2) { return Tinta{VETRO, 0.0f}; });
    mano.tondino(tondo({s.x - 3, s.y - 3, s.w + 6, s.h + 6}, 7), 3.2f, true, "cromo");
    // la riga di stato in fondo, della stessa mano delle fasce delle viste esterne
    mano.area(0, H - 16, W, H, [&](int x, int y, Punto2) { mano.punto(x, y, {SISTEMA, y < ALTEZZA_TELA - 14 ? 12.0f : 6.0f}); });
}

// Quello che ondeggia sulla plancia. Disegnato a mano, una lettera per pixel; la parte che si muove scivola di pixel interi
void Abitacolo::statuetta(Tela& t, float oscilla) const {
    struct Disegno { const char* nome; int mobile; std::vector<std::string> righe; };   // mobile: quante righe dall'alto dondolano
    static const std::vector<Disegno> DISEGNI{
        {"cane", 11, {"......kkkkkkk.........", "....kkaaaaaabkk.......", "...kbaaaaaaaabbk......", "..kcbkaaaaaabkbck.....", "..kccbwkaawkabcck.....", "..kccbaaaaaaabcck.....", "..kcckaakkkaabcck.....", "...kkkaannnaakkk......",
                      "....kbaakkaabk........", ".....kbbaabbk.........", "......krrrrkkkkkk.....", ".....kaaobbaaaabbkk...", "....kaaaabaaaaaabbbkk.", "....kaaaabaaaaaaabbbbk", "....kaaabaaaaaaabbbkbk", "....kaabkkabbbaabbkkbk", "...kaaak.kaaakkaaak.k.", "...kkkkk.kkkkk.kkkkk.."}},
        {"tiki", 0, {"...kkkkkkkkk....", "..kaabaabaabk...", ".kabaabaabaabk..", ".kkkkkkkkkkkkk..", ".kaaaaaaaaaabk..", ".kakkkaakkkabk..", ".kkwwkkkwwkkbk..", ".kkwkkkkkwkkbk..", ".kakkkaakkkabk..", ".kaaakaakaaabk..", ".kaakaaaakaabk..", ".kaakkkkkkaabk..",
                     ".kabbbbbbbbbbk..", ".kkkkkkkkkkkkk..", ".kkwkwkwkwkkbk..", ".kkkwkwkwkwkbk..", ".kkkkkkkkkkkkk..", ".kaabaaaabaabk..", "kaabkaaaakbaabk.", "kabkaaaaaakbabk.", "kabkabaababkabk.", "kaabkkkkkkbaabk.", ".kkaaaaaaaabkk..", ".kaaabkkabaabk..", ".kaabk..kbaabk..", "kkkkkkkkkkkkkkk.", "kccccccccccccck.", "kkkkkkkkkkkkkkk."}},
        {"palma", 14, {"....kkk....kkkk.....", "..kkvvvk.kkvvuvkk...", ".kvvuuvvkvvuukkuvk..", "kvukkkuvvvukkk.kkvk.", "kuk.kkvvuvvvvkk..kk.", "kk.kvvuuvvuuvvvk....", "..kvukkkccukkuuvk...", "..kvk.kcoock.kkuk...", "..kk..kkoockk..kk...", ".......kbakk........", ".......kabk.........", "........kabk........", "........kbak........",
                      "........kabk........", ".........kabk.......", ".........kbak.......", ".........kabk.......", ".........kbak.......", "....kkkkkkabkkkkk...", "..kkpppppppppppppkk.", ".kppqppppqpppppqpppk", "..kkkkkkkkkkkkkkkkk."}},
        {"bussola", 0, {"......kkkkkk......", "....kkddddddkk....", "...kdwwwwwwwwdk...", "..kdwkkkkkkkkwdk..", ".kdkkwkkrrkkwkkdk.", ".kdkwkkkrrkkkwkdk.", ".kdkkkkkkkkkkkkdk.", ".kdkwwkwkkwkwwkdk.", ".kedkkkkkkkkkkdek.", "..keddkkkkkkddek..", "...kkeeeeeeeekk...", ".....kkkkkkkk.....", "....kddeeeedek....", "...kddeeeeeeeek...", "...kkkkkkkkkkkk..."}},
    };
    const auto q = std::find_if(DISEGNI.begin(), DISEGNI.end(), [&](const Disegno& d) { return statuina_ == d.nome; });
    if (q == DISEGNI.end()) return;
    const auto indice = [](char c, bool legno) -> int {
        switch (c) {
            case 'k': return tinta::NERO;
            case 'a': return legno ? TERRA * 16 + 9 : TERRA * 16 + 10;
            case 'b': return TERRA * 16 + 6;
            case 'c': return TERRA * 16 + 3;
            case 'w': return NUVOLE * 16 + 14;
            case 'n': return tinta::NERO;
            case 'r': return LUCI * 16 + 3;
            case 'o': return PAGLIA * 16 + 11;
            case 'v': return CIPRESSO * 16 + 9;
            case 'u': return CIPRESSO * 16 + 5;
            case 'p': return PAGLIA * 16 + 12;
            case 'q': return PAGLIA * 16 + 8;
            case 'd': return CROMO * 16 + 14;
            case 'e': return CROMO * 16 + 6;
            default: return -1;
        }
    };
    const int n = static_cast<int>(q->righe.size()), x0 = statuina_x_ - static_cast<int>(q->righe[0].size()), y0 = sopra_ + 5 - 2 * n;   // due pixel per pixel: è vicina a chi guarda
    for (int j = 0; j < n; ++j) {
        const float su = q->mobile ? std::max(0.0f, static_cast<float>(q->mobile - j) / static_cast<float>(q->mobile)) : 0.0f;
        const int dx = static_cast<int>(std::lround(oscilla * 22.0f * su)), dy = statuina_ == "cane" && j < q->mobile ? static_cast<int>(std::lround(std::abs(oscilla) * 9.0f)) : 0;
        const std::string& r = q->righe[static_cast<std::size_t>(j)];
        for (int i = 0; i < static_cast<int>(r.size()); ++i)
            if (const int c = indice(r[static_cast<std::size_t>(i)], statuina_ == "tiki"); c >= 0) t.rettangolo_pieno(x0 + 2 * i + dx, y0 + 2 * j + dy, 2, 2, static_cast<std::uint8_t>(c));
    }
}

bool Abitacolo::arredo_noto(const std::string& voce, const std::string& valore) {
    static const std::map<std::string, std::vector<std::string>> NOTI{
        {"corona", {"cromo", "nero", "legno", "teak", "vernice", "bianco", "avorio", "rosso", "azzurro", "verde", "pelle"}}, {"razze_materia", {"cromo", "nero", "legno", "teak", "vernice", "bianco", "avorio", "rosso", "azzurro", "verde", "pelle"}},
        {"razze", {"2", "3", "4", "5"}}, {"fori", {"0", "1", "2", "3"}}, {"schiaccia", {"0", "1"}}, {"clacson", {"si", "no"}}, {"plancia", {"nero", "vernice", "legno", "alluminio", "trapuntato", "trapuntato_bianco", "trapuntato_rosso", "pelle", "bianco"}},
        {"gruppo", {"nero", "vernice", "legno", "alluminio", "bianco", "pelle"}}, {"pomello", {"bianco", "otto", "teschio", "traversa", "pistola", "cromo", "legno", "teak", "rosso", "avorio"}},
        {"dadi", {"niente", "rossi", "bianchi", "neri", "azzurri", "verdi", "alberello"}}, {"statuina", {"cane", "tiki", "palma", "bussola"}}, {"capote", {"su"}}, {"tela", {"sabbia", "nera", "bianca", "crema", "azzurra", "blu", "vino", "rossa", "tabacco", "turchese", "verde", "arancio", "gialla", "oro"}}, {"tetto", {"tagliato"}}};
    const auto q = NOTI.find(voce);
    return q != NOTI.end() && std::find(q->second.begin(), q->second.end(), valore) != q->second.end();
}

void Abitacolo::disegna(Tela& t, const Lettura& l, const Tela& riflesso, const Tinte* buio) const {
    if (!buio) return disegna_tutto(t, l, &riflesso);
    static constexpr std::uint8_t VUOTO = VERNICE_B * 16;     // una tinta che dentro un'auto non c'è mai: segna dove si vede fuori
    if (!scure_) scure_ = std::make_unique<std::array<Tela, 2>>();
    auto& [q, dietro] = *scure_;
    q.riempi(VUOTO), disegna_tutto(q, l, nullptr, &dietro);
    a_fasce(t.altezza(), [&](Fascia f) {
        for (int y = f.y0; y < f.y1; ++y) {
            std::uint8_t* riga = t.riga(y);
            const std::uint8_t *s = q.riga(y), *b = dietro.riga(y);
            const bool scritte = y >= ALTEZZA_TELA - 16;
            for (int x = 0; x < LARGHEZZA_TELA; ++x) if (s[x] != VUOTO) riga[x] = scritte ? s[x] : (*buio)[s[x]];
            for (const Strumento& k : strumenti_) {           // la lampadina dietro ogni quadrante
                const int dy = y - k.y;
                if (std::abs(dy) >= k.r) continue;
                const int w = k.largo > 0 ? k.largo : static_cast<int>(std::sqrt(static_cast<float>(k.r * k.r - dy * dy)));
                for (int x = std::max(0, k.x - w); x <= std::min(LARGHEZZA_TELA - 1, k.x + w); ++x) if (s[x] != VUOTO && s[x] == b[x]) riga[x] = s[x];
            }
        }
    });
    for (int y = 0; y < std::min(specchio.h, riflesso.altezza()); ++y)
        for (int x = 0; x < std::min(specchio.w, riflesso.larghezza()); ++x) t.pixel(specchio.x + x, specchio.y + y, riflesso.at(riflesso.larghezza() - 1 - x, y));
}

void Abitacolo::disegna_tutto(Tela& t, const Lettura& l, const Tela* riflesso, Tela* prima_del_volante) const {
    a_fasce(t.altezza(), [&](Fascia f) {
        for (int y = f.y0; y < f.y1; ++y) {
            const auto k = static_cast<std::size_t>(y) * LARGHEZZA_TELA;
            std::uint8_t* riga = t.riga(y);
            const std::uint8_t *s = strato_.dati() + k, *m = maschera_.data() + k;
            for (int x = 0; x < LARGHEZZA_TELA; ++x)
                if (m[x]) riga[x] = s[x];
        }
    });
    if (riflesso)
        for (int y = 0; y < std::min(specchio.h, riflesso->altezza()); ++y)   // destra e sinistra scambiate, com'è giusto
            for (int x = 0; x < std::min(specchio.w, riflesso->larghezza()); ++x) t.pixel(specchio.x + x, specchio.y + y, riflesso->at(riflesso->larghezza() - 1 - x, y));
    const Mano mano{t, nullptr};
    for (const Strumento& s : strumenti_) {
        double f = 0;
        switch (s.tipo) {
            case Tipo::velocita: f = l.mph / s.massimo; break;
            case Tipo::giri: f = l.giri / s.massimo; break;
            case Tipo::benzina: f = l.benzina; break;
            case Tipo::acqua: f = l.acqua; break;
            case Tipo::olio: f = l.olio; break;
            case Tipo::ampere: f = l.ampere; break;
            case Tipo::orologio: f = 0.42; break;
            case Tipo::soffio: f = l.turbo ? l.soffio : 0.5; break;
        }
        if (s.tamburo) { tamburo(t, s, l.mph); continue; }
        if (s.largo > 0) {   // la barra luminosa e il suo indice
            const int g = margine(s), x0 = s.x - s.largo + g, x1 = s.x + s.largo - g, x = x0 + static_cast<int>(std::lround((x1 - x0) * std::clamp(f, 0.0, 1.0))), giu = s.y + s.r - 4;
            for (int y = giu - 5; y < giu - 1; ++y)
                for (int k = x0; k <= x; ++k) t.pixel(k, y, k > x - 2 ? tinta::BIANCO : tinta::ARANCIO);
            continue;
        }
        if (s.tipo == Tipo::giri)   // l'arco rosso del fuorigiri di questo motore
            for (double g = l.rosso; g <= s.massimo; g += s.massimo / 400) {
                const double a = angolo(s, g / s.massimo);
                for (const double q : {s.r - 5.0, s.r - 6.0}) t.pixel(s.x + static_cast<int>(std::lround(q * std::cos(a))), s.y - static_cast<int>(std::lround(q * std::sin(a))), tinta::ROSSO);
            }
        const double a = angolo(s, f), ca = std::cos(a), sa = std::sin(a);
        const bool grande = s.tipo == Tipo::velocita || s.tipo == Tipo::giri;   // lancetta arancio: sui numeri bianchi si deve leggere
        for (int o = 0; o < (grande ? 2 : 1); ++o)
            t.linea(s.x + o - static_cast<int>(std::lround(5 * ca)), s.y + static_cast<int>(std::lround(5 * sa)), s.x + o + static_cast<int>(std::lround((s.r - 8) * ca)), s.y - static_cast<int>(std::lround((s.r - 8) * sa)), s.fondo == "chiaro" ? tinta::ROSSO : grande ? tinta::ARANCIO : tinta::BIANCO);
        mano.sfera(static_cast<float>(s.x), static_cast<float>(s.y), s.r > 30 ? 4.0f : 2.0f, "cromo");
    }
    for (const Spia& s : spie_) {                 // la gemma rossa: la miscela sta per finire, l'olio non ha pressione, la dinamo non carica
        const bool accesa = s.che == "olio" ? l.spia_olio : s.che == "dinamo" ? l.spia_dinamo : l.miscela >= 0 && l.miscela < 0.15;
        mano.sfera(static_cast<float>(s.x), static_cast<float>(s.y), 6, "cromo");
        for (int y = -3; y <= 3; ++y) for (int x = -3; x <= 3; ++x) if (x * x + y * y < 12) t.pixel(s.x + x, s.y + y, accesa ? (x + y < -2 ? tinta::BIANCO : tinta::ROSSO) : tinta::VINO);
    }
    for (const Tastiera& k : tastiere_) {
        if (!k.cambio) continue;
        const int alto = k.r.h / static_cast<int>(k.tasti.size());
        const char* premuto = l.marcia < 0 ? "R" : l.marcia == 0 ? "N" : "D";
        for (std::size_t i = 0; i < k.tasti.size(); ++i)   // il tasto premuto è rientrato e acceso
            if (k.tasti[i] == premuto) {
                const Rettangolo b{k.r.x, k.r.y + static_cast<int>(i) * alto, k.r.w, alto - 2};
                mano.campitura(tondo(b, 2), [&](Punto2 p) { return Tinta{LUCI, p.y < static_cast<float>(b.y + 3) ? 7.0f : 9.0f}; });
                piccolo_->disegna(t, b.x + b.w / 2 + 1, b.y + (b.h - 7) / 2 + 1, k.tasti[i], tinta::NERO, Allinea::centro);
            }
    }
    if (prima_del_volante) *prima_del_volante = t;
    // volante: corona con le impugnature, razze, anello del clacson, mozzo. Gira con le ruote, moltiplicato per il rapporto dello sterzo
    const auto vx = static_cast<float>(volante_x_), vy = static_cast<float>(volante_y_), R = static_cast<float>(volante_r_), r = static_cast<float>(volante_s_), giro = static_cast<float>(l.volante);
    const float mozzo = R * 0.17f;
    std::array<Punto2, 8> assi{};   // la direzione di ogni razza: coseno e seno, y verso l'alto
    const int razze = std::min(razze_, 8);
    for (int i = 0; i < razze; ++i) {
        const float a = giro + razze_giro_ + 2 * PIG * static_cast<float>(i) / static_cast<float>(razze_);
        assi[static_cast<std::size_t>(i)] = {std::cos(a), std::sin(a)};
    }
    const float cgiro = std::cos(giro), sgiro = std::sin(giro), basso_v = 1.0f - volante_schiaccia_;
    a_fasce(t.altezza(), [&](Fascia fa) {
        for (int y = std::max(fa.y0, static_cast<int>(vy - R - r - 2)); y < std::min(fa.y1, ALTEZZA_TELA - 16); ++y)
            for (int x = static_cast<int>(vx - R - r - 2); x <= static_cast<int>(vx + R + r + 2); ++x) {
                const float dx = static_cast<float>(x) + 0.5f - vx, dy = static_cast<float>(y) + 0.5f - vy, h = std::sqrt(dx * dx + dy * dy);
                float raggio = R;
                if (volante_schiaccia_ > 0 && h > 1) {   // squadrato: un'ellisse piena, che gira con le ruote
                    const float u = std::abs(dx * cgiro - dy * sgiro) / h, w = std::abs(dx * sgiro + dy * cgiro) / (h * basso_v);
                    raggio = R / std::pow(u * u * u + w * w * w, 1.0f / 3.0f);
                    raggio = std::min(raggio, R * 1.04f);
                }
                const float d = h - raggio;
                if (d > r + 1.3f) continue;
                const float verso = (dx * LUCE.x + dy * LUCE.y) / std::max(h, 1.0f);
                if (d > -r - 1.3f) {
                    Tinta c = profilo(corona_, d * verso / r);
                    const float dita = (std::atan2(-dy, dx) - giro) * R / 9.0f, fr = dita - static_cast<float>(basso(dita));
                    if (d < -0.15f * r && fr < 0.34f) c.tono = std::max(0.0f, c.tono - 4.0f);   // le impugnature, dalla parte interna
                    mano.punto(x, y, std::abs(d) > r ? Tinta{SISTEMA, 0} : c);
                    continue;
                }
                if (h > mozzo) {
                    for (int i = 0; i < razze; ++i) {
                        const auto [ca, sa] = assi[static_cast<std::size_t>(i)];
                        const float lungo = dx * ca - dy * sa, lato = -dy * ca - dx * sa, q = (h - mozzo) / (raggio - mozzo), mezza = razze_ > 3 ? 5.5f : mescola(17.0f, 10.0f, q);
                        if (lungo < 0 || std::abs(lato) > mezza + 1.3f) continue;
                        if (std::abs(lato) > mezza) { mano.punto(x, y, {SISTEMA, 0}); break; }
                        bool foro = false;
                        for (int k = 0; k < fori_; ++k) {
                            const float c = mozzo + (R - mozzo) * (0.24f + 0.24f * static_cast<float>(k)), e = std::hypot((lungo - c) / 1.7f, lato);
                            if (e < mezza * 0.52f) foro = true;
                            else if (e < mezza * 0.52f + 1.4f) { mano.punto(x, y, {SISTEMA, 0}); foro = true; }
                        }
                        if (!foro) mano.punto(x, y, profilo(razze_materia_, std::clamp(lato / mezza * (-sa * LUCE.x - ca * LUCE.y), -1.0f, 1.0f)));
                        break;
                    }
                    if (clacson_) {
                        const float e = h - raggio * 0.58f;
                        if (std::abs(e) < 4.4f) mano.punto(x, y, std::abs(e) > 3.2f ? Tinta{SISTEMA, 0} : profilo("cromo", e * verso / 3.2f));
                    }
                    if (h < mozzo + 1.4f) mano.punto(x, y, {SISTEMA, 0});
                    continue;
                }
                const float q = h / mozzo;
                mano.punto(x, y, q > 0.86f ? profilo("cromo", verso * 0.9f) : q > 0.80f ? Tinta{SISTEMA, 0} : q > 0.52f ? profilo(corona_ == "legno" || corona_ == "teak" ? "nero" : corona_, verso * 0.7f) : q > 0.47f ? Tinta{CROMO, 14.0f} : Tinta{MARE, 7.4f - 3.0f * dy / mozzo});
            }
    });
    if (vy < static_cast<float>(ALTEZZA_TELA) - 18) piccolo_->disegna(t, volante_x_ + 1, volante_y_ - 3, stemma_, tinta::BIANCO, Allinea::centro);
    if (riduttore_.x > 0) {   // la leva corta del riduttore: avanti due ruote, in mezzo quattro, indietro ridotte
        const float kx = riduttore_.x, ky = riduttore_.y + 9 * static_cast<float>(std::max(0, l.riduttore));
        mano.tondino({{kx + 6, 548}, {kx + 3, mescola(544.0f, ky, 0.5f)}, {kx, ky}}, 3.4f, false, "cromo");
        mano.sfera(kx, ky, 10, "nero");
        piccolo_->disegna(t, static_cast<int>(kx) + 1, static_cast<int>(ky) - 3, l.riduttore == 2 ? "4L" : l.riduttore == 1 ? "4H" : "2H", tinta::BIANCO, Allinea::centro);
    }
    if (leva_.x > 0) {   // la leva sta dove sta la marcia
        const int m = l.marcia;
        const float col = l.automatico ? 0.0f : m <= 0 ? (m == 0 ? 0.0f : -1.0f) : static_cast<float>((m - 1) / 2) - 0.5f, rig = l.automatico ? static_cast<float>(m) * 0.5f - 1.0f : m == 0 ? 0.0f : m < 0 || m % 2 == 1 ? -1.0f : 1.0f;
        const float kx = leva_.x + 15 * col, ky = leva_.y + 10 * rig;
        const bool corta = leva_da_.x > 0;   // il bastoncino che esce dalla plancia
        if (corta) mano.tondino({leva_da_, {kx, ky}}, 2.6f, false, "cromo");
        else mano.tondino({{leva_.x + 12, 548}, {mescola(leva_.x + 12, kx, 0.55f), mescola(540.0f, ky, 0.5f)}, {kx, ky}}, 4, false, "cromo");
        const std::string segno = l.automatico ? "D" : m < 0 ? "R" : m == 0 ? "N" : std::to_string(m);
        const auto tondo_pieno = [&](float x0, float y0, float g, Tinta c) { mano.area(x0 - g - 1, y0 - g - 1, x0 + g + 1, y0 + g + 1, [&](int x, int y, Punto2 p) { if (std::hypot(p.x - x0, p.y - y0) < g) mano.punto(x, y, c); }); };
        if (pomello_ == "otto") {                 // la palla da biliardo
            mano.sfera(kx, ky, 14, "nero"), tondo_pieno(kx, ky, 6.6f, {NEUTRO, 15.0f});
            piccolo_->disegna(t, static_cast<int>(kx) + 1, static_cast<int>(ky) - 3, "8", tinta::NERO, Allinea::centro);
        } else if (pomello_ == "teschio") {
            mano.sfera(kx, ky - 2, 13, "avorio"), mano.campitura({{kx - 7, ky + 6}, {kx + 7, ky + 6}, {kx + 5, ky + 15}, {kx - 5, ky + 15}}, [](Punto2) { return Tinta{PAGLIA, 11.0f}; });
            for (const float d : {-5.0f, 5.0f}) tondo_pieno(kx + d, ky, 3.6f, {SISTEMA, 0});
            tondo_pieno(kx, ky + 6, 1.6f, {SISTEMA, 0});
            for (const int d : {-3, 0, 3}) t.linea_verticale(static_cast<int>(kx) + d, static_cast<int>(ky) + 10, static_cast<int>(ky) + 14, tinta::NERO);
        } else if (pomello_ == "traversa") {      // la maniglia a T cromata delle Hurst
            mano.tondino({{kx - 17, ky - 1}, {kx + 17, ky - 1}}, 6, false, "cromo");
            piccolo_->disegna(t, static_cast<int>(kx) + 1, static_cast<int>(ky) - 3, segno, tinta::NERO, Allinea::centro);
        } else if (pomello_ == "pistola") {       // l'impugnatura di legno delle Mopar
            mano.tondino({{kx + 3, ky + 16}, {kx + 1, ky + 4}, {kx - 3, ky - 14}}, 9, false, "legno"), mano.tondino({{kx - 9, ky - 21}, {kx + 7, ky - 19}}, 5, false, "cromo");
            for (const float d : {-6.0f, 1.0f, 8.0f}) tondo_pieno(kx + 1, ky + d, 1.7f, {CROMO, 14.0f});
        } else if (corta) {                       // troppo piccolo per la lettera: la dice la piastra
            mano.sfera(kx, ky, 8, pomello_ == "bianco" ? "nero" : pomello_);
        } else {
            mano.sfera(kx, ky, 13, pomello_ == "bianco" ? "nero" : pomello_);
            if (pomello_ != "cromo") tondo_pieno(kx, ky, 6.2f, {NEUTRO, 15.0f});
            piccolo_->disegna(t, static_cast<int>(kx) + 1, static_cast<int>(ky) - 3, segno, tinta::NERO, Allinea::centro);
        }
    }
    if (!statuina_.empty()) statuetta(t, l.oscilla);
    if (dadi_ == "alberello") {   // il pino profumato, legato allo specchietto
        const float ax = static_cast<float>(specchio.x) + static_cast<float>(specchio.w) * 0.5f, ay = static_cast<float>(specchio.y + specchio.h) + 6, a = l.oscilla;
        const auto in = [&](float u, float v) { return Punto2{ax + u * std::cos(a) + v * std::sin(a), ay + v * std::cos(a) - u * std::sin(a)}; };
        const Punto2 g = in(0, 24);
        t.linea(static_cast<int>(ax), static_cast<int>(ay), static_cast<int>(g.x), static_cast<int>(g.y), tinta::AVORIO);
        mano.campitura({in(-3.5f, 62), in(-3.5f, 72), in(3.5f, 72), in(3.5f, 62)}, [](Punto2) { return Tinta{TERRA, 6.0f}; });
        mano.campitura({in(0, 24), in(9, 36), in(5, 36), in(14, 49), in(8, 49), in(18, 63), in(-18, 63), in(-8, 49), in(-14, 49), in(-5, 36), in(-9, 36)}, [&](Punto2 p) { return Tinta{CIPRESSO, 8.0f - 0.16f * (p.x - ax) - (std::fmod(p.y, 9.0f) < 2 ? 2.0f : 0.0f)}; });
    } else if (dadi_ != "niente" && !dadi_.empty())   // due dadi di stoffa: pendono, e l'accelerazione li sposta
        for (int i = 0; i < 2; ++i) {
            const float ax = static_cast<float>(specchio.x) + static_cast<float>(specchio.w) * 0.5f + (i ? 9.0f : -7.0f), ay = static_cast<float>(specchio.y + specchio.h) + 6, a = l.oscilla * (i ? 1.12f : 0.94f) + (i ? 0.05f : -0.05f), lungo = i ? 38.0f : 26.0f;
            const Punto2 c{ax + lungo * std::sin(a), ay + lungo * std::cos(a)};
            t.linea(static_cast<int>(ax), static_cast<int>(ay), static_cast<int>(c.x), static_cast<int>(c.y), tinta::SABBIA);
            const float g = a * 0.8f + (i ? 0.30f : -0.22f), cg = std::cos(g), sg = std::sin(g), m = 12.5f;
            mano.area(c.x - 19, c.y - 19, c.x + 19, c.y + 19, [&](int x, int y, Punto2 p) {
                const float u = (p.x - c.x) * cg + (p.y - c.y) * sg, v = -(p.x - c.x) * sg + (p.y - c.y) * cg, b = std::max(std::abs(u), std::abs(v));
                if (b > m + 1.2f) return;
                if (b > m) { mano.punto(x, y, {SISTEMA, 0}); return; }
                bool punto = false;
                for (const auto& [pu, pv] : {std::pair{-6.5f, -6.5f}, {6.5f, 6.5f}, {-6.5f, 6.5f}, {6.5f, -6.5f}, {0.0f, 0.0f}})
                    if ((i == 0 || pu != 0.0f || pv != 0.0f) && std::hypot(u - pu, v - pv) < 2.7f) punto = true;
                const float luce = u + v > 11 ? -1.0f : u + v < -13 ? 1.0f : 0.0f;
                if (dadi_ == "rossi") mano.punto(x, y, punto ? Tinta{SISTEMA, 0} : Tinta{LUCI, luce < 0 ? 2.0f : luce > 0 ? 5.0f : 3.0f});
                else if (dadi_ == "bianchi") mano.punto(x, y, punto ? Tinta{SISTEMA, 0} : Tinta{NEUTRO, 12.0f + 2.5f * luce});
                else if (dadi_ == "azzurri") mano.punto(x, y, punto ? Tinta{NEUTRO, 15.0f} : Tinta{MARE, 11.0f + 2.5f * luce});
                else if (dadi_ == "verdi") mano.punto(x, y, punto ? Tinta{NEUTRO, 15.0f} : Tinta{CIPRESSO, 7.0f + 3.0f * luce});
                else mano.punto(x, y, punto ? Tinta{NEUTRO, 15.0f} : Tinta{VETRO, 3.0f + 2.0f * luce});
            });
        }
    const int y = ALTEZZA_TELA - 10;
    piccolo_->disegna(t, 8, y, l.sinistra, tinta::TURCHESE), piccolo_->disegna(t, LARGHEZZA_TELA / 2, y, l.centro, tinta::ARANCIO, Allinea::centro), piccolo_->disegna(t, LARGHEZZA_TELA - 8, y, l.destra, tinta::AVORIO, Allinea::destra);
}

}  // namespace octane
