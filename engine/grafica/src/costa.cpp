#include "grafica/costa.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

#include "grafica/palette.hpp"
#include "grafica/rumore.hpp"

namespace octane {

namespace {

constexpr float PIG = std::numbers::pi_v<float>;
constexpr float LINEA = 3.25f, GHIAIA = 4.95f, CIGLIO = -7.3f;
constexpr float DISTRIBUTORE = 1445.0f, MOTEL = 3520.0f;

std::uint8_t I(int rampa, int tono) { return static_cast<std::uint8_t>(rampa * 16 + std::clamp(tono, 0, 15)); }
std::uint32_t U(int v) { return static_cast<std::uint32_t>(v); }

// Un tratto orizzontale fra due x qualunque, tagliato sul campo
void striscia(std::uint8_t* r, const Rettangolo& c, float a, float b, std::uint8_t col) {
    if (a > b) std::swap(a, b);
    const int x0 = std::max(c.x, static_cast<int>(std::lround(std::max(a, -1e6f)))), x1 = std::min(c.x + c.w, static_cast<int>(std::lround(std::min(b, 1e6f))));
    if (x1 > x0) std::fill(r + x0, r + x1, col);
}

constexpr float CARTELLONI[] = {300, 690, 1180, 1700, 2080, 2560, 2990, 3300, 3900, 4380};
// Chi arriva deve poterlo leggere: niente alberi per una trentina di metri prima
bool copre_cartellone(float s) {
    for (const float c : CARTELLONI) if (s > c - 34 && s < c + 5) return true;
    return false;
}

bool in_piazzola(float s) { return (s > DISTRIBUTORE - 34 && s < DISTRIBUTORE + 14) || (s > MOTEL - 36 && s < MOTEL + 16); }

}  // namespace

Costa::Costa(const Percorso& p, std::uint32_t seme) : p_(p), seme_(seme) {
    const Rumore varchi(seme + 2);
    for (float s = 8; s < p_.lunghezza(); s += 4.0f) {   // un varco qua e là, mai in curva
        if (varchi.morbido(s * 0.02f, 30.0f) < -0.45f && std::abs(p_.in(s).curva) < 0.002f) continue;
        const float s1 = std::min(s + 4.0f, p_.lunghezza());
        if (guardrail_.empty() || s - guardrail_.back().a > 0.1f) guardrail_.push_back({s, s1});
        else guardrail_.back().a = s1;
    }
    arreda();
}

void Costa::arreda() {
    const float L = p_.lunghezza();
    std::uint32_t n = seme_;
    const auto caso = [&] { return sorte(++n, 77); };
    const auto metti = [&](float s, float d, float z, std::string nome, bool gira = false) { cose_.push_back({s, d, z, std::move(nome), -1, gira}); };
    const auto uno = [&](const char* base, int quanti) { return std::string(base) + std::to_string(1 + static_cast<int>(caso() * 0.999f * static_cast<float>(quanti))); };

    for (float s = 3; s < L; s += 4.4f) {                // la scarpata: rocce una dietro l'altra
        if (in_piazzola(s)) continue;
        metti(s + caso(), 10.5f + 0.7f * caso(), 0, uno("banco_", 4), caso() < 0.5f);
        if (caso() < 0.42f && !copre_cartellone(s)) metti(s + 0.6f, 10.0f + 3.0f * caso(), 2.7f + 0.6f * caso(), uno("cespuglio_", 3), caso() < 0.5f);
    }
    for (float s = 14; s < L; s += 17.0f + 15.0f * caso()) {   // palme e cipressi in cima
        if (in_piazzola(s) || copre_cartellone(s)) continue;
        if (caso() < 0.62f) metti(s, 10.5f + 4.0f * caso(), 2.4f, uno("palma_", 3), caso() < 0.5f);
        else metti(s, 13.0f + 5.0f * caso(), 2.6f, uno("cipresso_", 2), caso() < 0.5f);
    }
    for (float s = 40; s < L + 500; s += 27.0f + 10.0f * caso()) metti(std::min(s, L - 1), 58.0f + 26.0f * caso(), 1.0f, uno("collina_", 3), caso() < 0.5f);
    for (float s = 24; s < L; s += 47.0f) metti(s, -6.15f, 0, "lampione");
    for (float s = 47; s < L; s += 29.0f + 34.0f * caso()) metti(s, -6.75f - 0.3f * caso(), -0.1f, uno("palma_", 3), caso() < 0.5f);
    for (float s = 5; s < L; s += 2.6f) {                // erba, sassi e agavi sui bordi
        const float q = caso();
        if (q < 0.55f) metti(s, 5.4f + 1.5f * caso(), 0, uno("ciuffo_", 2));
        else if (q < 0.72f) metti(s, 5.8f + 1.2f * caso(), 0, uno("sasso_", 2), caso() < 0.5f);
        if (q > 0.35f) metti(s + 1.1f, -5.95f - 1.2f * caso(), -0.05f, q > 0.988f ? std::string("agave_1") : q > 0.89f ? std::string("agave_2") : q > 0.82f ? std::string("cespuglio_2") : uno("ciuffo_", 2));
    }
    for (float s = 30; s < L; s += 42.0f) {
        pali_.push_back(s);
        metti(s, 9.4f, 1.6f, "palo");
    }
    // avvisi di curva sul bordo destro, frecce all'esterno
    int prima = 0;
    for (float s = 40; s < L - 60; s += 2.0f) {
        const float k = p_.in(s).curva;
        const int ora = std::abs(k) < 1.0f / 330 ? 0 : k > 0 ? 1 : -1;
        if (ora && ora != prima && s > 90) metti(s - 55, -5.05f, 0, ora > 0 ? "curva_s" : "curva_d");
        if (ora && static_cast<int>(s / 2) % 10 == 0) {
            if (ora > 0) metti(s, -6.0f, 0, "freccia_s");
            else if (!in_piazzola(s)) metti(s, 6.75f, 0, "freccia_d");
        }
        prima = ora;
    }
    int k = 0;
    for (const float s : CARTELLONI) metti(s, 13.2f, 3.0f, "cartellone_" + std::to_string(1 + k++ % 4));
    metti(150, -7.4f, 0, "distanze_1"), metti(2380, -7.4f, 0, "distanze_2");
    metti(DISTRIBUTORE, 18.5f, 0, "distributore"), metti(MOTEL, 19.5f, 0, "motel");
    for (const float s : {DISTRIBUTORE + 13, MOTEL + 15}) metti(s, 11.5f, 0, "palma_1"), metti(s + 1, 22.0f, 0, "cipresso_2");
    std::stable_sort(cose_.begin(), cose_.end(), [](const Cosa& a, const Cosa& b) { return a.s < b.s; });
}

void Costa::carica_sprite(const std::string& cartella) {
    foglio_ = FoglioCose::carica(cartella + "/paesaggio");
    fondale_ = Immagine::png(cartella + "/litoranea_cielo.png");
    for (Cosa& c : cose_) c.id = foglio_.trova(c.nome);
    faro_ = foglio_.trova("faro");
    for (int i = 0; i < 2; ++i) barche_[i] = foglio_.trova("barca_" + std::to_string(i + 1)), gabbiani_[i] = foglio_.trova("gabbiano_" + std::to_string(i + 1));
}

void Costa::metti(Tela& t, const Cosa& c, const Sguardo& g, int fondo, const Tinte& ombra) const {
    static const Tinte UGUALI = tinte_uguali();
    V3 p = p_.punto_a(c.s, c.d);
    p.z = p_.in(c.s).p.z + c.z;
    const auto q = g.proietta(p);
    if (q.lontano < 1.6f || q.misura < 0.5f) return;
    if (q.x < static_cast<float>(g.campo.x) - 30 * q.misura || q.x > static_cast<float>(g.campo.x + g.campo.w) + 30 * q.misura) return;
    foglio_.incolla(t, c.id, q.misura, {q.x, q.y, 1, 0, fondo, c.specchiata}, UGUALI, ombra);
}

// ---------------------------------------------------------------- cielo e mare

void Costa::cielo(Tela& t, const Sguardo& g, double tempo, const Tinte& ombra) const {
    static const Tinte UGUALI = tinte_uguali();
    const int oriz = static_cast<int>(std::lround(g.orizzonte)), W = fondale_.w;
    // il sole sta a metà del fondale; un radiante vale una focale di pixel, e i pixel del dipinto non si stirano mai
    const float az = std::remainder(g.dir - SOLE, 2 * PIG);
    const int da = W / 2 - static_cast<int>(std::lround(az * g.focale));
    const int y1 = std::min(oriz, g.campo.y + g.campo.h);
    for (int y = g.campo.y; y < y1; ++y) {
        const std::uint8_t* q = fondale_.riga(std::max(0, fondale_.h - (oriz - y)));
        std::uint8_t* r = t.riga(y);
        for (int x = g.campo.x; x < g.campo.x + g.campo.w; ++x) {
            const int dx = x - static_cast<int>(g.cx);
            r[x] = q[((da + dx) % W + W) % W];
        }
    }
    const auto a_largo = [&](int id, float rad, float su, float scala, bool gira = false) {   // cose ferme all'orizzonte, a un certo angolo dal sole
        const float x = g.cx + std::remainder(g.dir - SOLE - rad, 2 * PIG) * g.focale;
        if (x < static_cast<float>(g.campo.x) - 300 || x > static_cast<float>(g.campo.x + g.campo.w) + 300) return;
        const float m = foglio_.cosa(id).misure.front().first;
        foglio_.incolla(t, id, m * scala, {x, static_cast<float>(oriz) - su, 1, 0, 1 << 20, gira}, UGUALI, ombra);
    };
    const float k = g.campo.w < 300 ? 0.5f : 1.0f, T = static_cast<float>(tempo);
    a_largo(faro_, 0.30f, -3 * k, k);
    for (int i = 0; i < 5; ++i) a_largo(barche_[i % 2], -0.16f - 0.31f * static_cast<float>(i) - 0.0016f * T * static_cast<float>(1 + i % 3), -3 * k - static_cast<float>(i % 3) * 3 * k, k, i % 3 == 1);
    if (g.campo.w > 300)
        for (int i = 0; i < 7; ++i) {
            const float f = static_cast<float>(i);
            a_largo(gabbiani_[static_cast<int>(T * 3.5f + f * 1.7f) % 2], -0.30f + 0.045f * f + 0.35f * std::sin(T * 0.05f + f * 0.2f), 62.0f + 8.0f * static_cast<float>(i % 3) + 5.0f * std::sin(T * 0.6f + f), 1);
        }
}

void Costa::mare(Tela& t, const Sguardo& g, double tempo) const {
    const int oriz = static_cast<int>(std::lround(g.orizzonte)), x0 = g.campo.x, x1 = g.campo.x + g.campo.w;
    const float az = std::remainder(g.dir - SOLE, 2 * PIG) * g.focale, T = static_cast<float>(tempo);
    const float sole = g.cx + az;
    for (int y = std::max(oriz, g.campo.y); y < g.campo.y + g.campo.h; ++y) {
        std::uint8_t* r = t.riga(y);
        const float giu = static_cast<float>(y - oriz) * (g.campo.w < 300 ? 3.0f : 1.0f);
        const int fila = y - oriz;
        // in fondo il mare prende il colore del cielo, poi scende nel blu; fra una fascia e l'altra una riga di scacchiera
        const float q = 8.6f - 6.0f * std::min(1.0f, giu / 150.0f);
        const int b = static_cast<int>(q);
        const bool misto = q - static_cast<float>(b) > 0.72f;
        for (int x = x0; x < x1; ++x) r[x] = giu < 2 ? I(CIELO, 11) : giu < 5 ? I(MARE, 9) : I(MARE, b + (misto && ((x + y) & 1)));
        // le onde: trattini che scorrono, più lunghi e più radi da vicino
        const int n = std::max(3, 26 - static_cast<int>(giu / 9));
        for (int i = 0; i < n; ++i) {
            const float h = sorte(U(fila * 37 + 11), U(i)), lungo = (3.0f + giu * 0.10f) * (0.5f + 1.3f * sorte(U(fila), U(i + 900)));
            const float giro = std::max(1200.0f, static_cast<float>(g.campo.w) + 240.0f);
            const float x = std::fmod(h * giro + az + T * (4.0f + giu * 0.10f) * (i & 1 ? 1.0f : -0.6f) + 50 * giro, giro) - 120.0f + static_cast<float>(x0);
            if (sorte(U(fila), U(i + 300)) < 0.75f) striscia(r, g.campo, x, x + lungo, I(MARE, b + (i % 3 == 0 ? 3 : i % 3 == 1 ? 2 : -1)));
        }
        // la scia del sole
        const float mezza = 26.0f + giu * 0.42f;
        for (int i = 0; i < 5; ++i) {
            const float o = sorte(U(fila * 3 + static_cast<int>(T * 7.0f)), U(i + 40)), l = (6.0f + 26.0f * sorte(U(fila * 5 + static_cast<int>(T * 5.0f)), U(i + 60))) * (1.0f - std::min(0.8f, giu / 260.0f));
            if (g.campo.w < 300 && i > 1) break;
            const float x = sole + (2 * o - 1) * mezza * (0.4f + 0.6f * o);
            striscia(r, g.campo, x - l * 0.5f, x + l * 0.5f, giu < 60 ? I(PAGLIA, i < 2 ? 13 : 11) : I(CIELO, i < 2 ? 12 : 9));
        }
    }
}

// ---------------------------------------------------------------- la strada, una riga alla volta

void Costa::riga(Tela& t, const Sguardo& g, int y, float xc, float verso_k, float s, float misura) const {
    std::uint8_t* r = t.riga(y);
    const float lontano = g.focale / misura, k = std::abs(verso_k);
    const auto x = [&](float d) { return xc - verso_k * d; };
    const auto fra = [&](float d0, float d1, std::uint8_t c) { striscia(r, g.campo, x(d0), x(d1), c); };
    // le due tinte alternate che dicono la velocità; lontano, dove una striscia è più sottile di due righe, ne resta una
    const float alto = 6.0f * 2.0f * misura / lontano;   // sei metri visti da due metri d'altezza, in pixel
    const int alterna = alto > 2.0f ? static_cast<int>(std::floor(s / 6.0f)) & 1 : 0;
    const int aria = lontano < 70 ? 0 : lontano < 150 ? 1 : lontano < 300 ? 2 : 3;
    const auto cella = static_cast<std::uint32_t>(static_cast<int>(s * 2.5f));
    const float frastaglio = misura > 5 ? 0.22f * (sorte(cella, 1) - 0.5f) : 0.0f, frastaglio2 = misura > 5 ? 0.5f * (sorte(cella, 2) - 0.5f) : 0.0f;
    // terra a sinistra fino in fondo, terra a destra fino al ciglio, ghiaia, asfalto
    striscia(r, g.campo, x(GHIAIA), verso_k > 0 ? -1e5f : 1e5f, I(TERRA, 3 + alterna + aria));
    fra(-GHIAIA, CIGLIO + frastaglio2, I(TERRA, 3 + alterna + aria));
    if (misura > 7) fra(CIGLIO + frastaglio2 + 0.10f, CIGLIO + frastaglio2, I(PAGLIA, 8));
    fra(GHIAIA + frastaglio2, p_.corsia, I(TERRA, 6 + alterna + aria / 2)), fra(-p_.corsia, -GHIAIA - frastaglio2, I(TERRA, 6 + alterna + aria / 2));
    const int asfalto = 4 + alterna + aria;
    fra(p_.corsia + frastaglio, -p_.corsia - frastaglio, I(ASFALTO, asfalto));
    if (misura > 9) {
        for (const float d : {-2.45f, -1.00f, 1.00f, 2.45f}) fra(d + 0.24f, d - 0.24f, I(ASFALTO, asfalto - 1));   // dove passano le gomme
        const int toppa = static_cast<int>(std::floor(s / 21.0f));
        const float q = s / 21.0f - static_cast<float>(toppa), a = sorte(U(toppa), 5);
        if (a > 0.55f && q > 0.25f && q < 0.25f + 0.45f * a) {   // rappezzi, più scuri, con il bordo di bitume
            const float d0 = -3.0f + 4.0f * sorte(U(toppa), 6), d1 = d0 + 1.2f + 1.4f * sorte(U(toppa), 7);
            const bool capo = q < 0.255f || q > 0.245f + 0.45f * a;
            fra(d1, d0, I(ASFALTO, capo ? 1 : 2)), fra(d1, d1 - 0.05f, I(ASFALTO, 1)), fra(d0 + 0.05f, d0, I(ASFALTO, 1));
        }
    }
    const float filo = std::max(0.11f, 0.9f / k), doppia = std::max(0.10f, 0.55f / k);
    const std::uint8_t bianco = I(NEUTRO, aria > 1 ? 9 : 13), giallo = I(PAGLIA, aria > 1 ? 9 : 11);
    for (const float d : {LINEA, -LINEA}) {
        fra(d + filo * 0.5f, d - filo * 0.5f, bianco);
        const auto graffio = U(static_cast<int>(s * 9.0f)) * 2 + (d > 0);   // vernice consumata: qualche scheggia sul bordo, mai un buco
        if (misura > 16 && sorte(graffio, 3) < 0.13f) fra(d + filo * 0.5f, d + filo * (0.45f - 0.6f * sorte(graffio, 4)), I(NEUTRO, 9));
    }
    const bool sorpasso = std::abs(p_.in(s).curva) < 0.0012f;
    if (misura * 0.3f > 1.5f) {
        fra(0.18f + doppia * 0.5f, 0.18f - doppia * 0.5f, giallo);
        if (!sorpasso || static_cast<int>(std::floor(s / 4.0f)) % 3 != 0) fra(-0.18f + doppia * 0.5f, -0.18f - doppia * 0.5f, giallo);
    } else {
        fra(0.9f / k, -0.9f / k, giallo);
    }
}

// Graffi, sassolini, macchie: trattini fermi sulla strada, che passano sotto l'auto. Solo vicino, dove si leggono
void Costa::segni(Tela& t, const Sguardo& g, float s, const std::vector<Stazione>& st) const {
    const float verso = std::cos(p_.in(s).dir - g.dir) < 0 ? -1.0f : 1.0f;
    for (int i = 52; i >= 0; --i) {
        const int m = static_cast<int>(std::floor(s)) + static_cast<int>(verso) * i;
        if (m < 0 || static_cast<float>(m) >= p_.lunghezza()) continue;
        for (int j = 0; j < 22; ++j) {
            const auto a = U(m), b = U(j * 7 + 100);
            const float d = -7.0f + 14.6f * sorte(a, b), ss = static_cast<float>(m) + sorte(a, b + 1);
            V3 p = p_.punto_a(ss, d);
            p.z = p_.in(ss).p.z;
            const auto q = g.proietta(p);
            if (q.lontano < 2.0f || q.lontano > 50.0f) continue;
            const float largo = (0.08f + 0.42f * sorte(a, b + 2)) * q.misura, y = q.y;
            const int alto = std::max(1, static_cast<int>(0.05f * q.misura * (g.pos.z - p.z) / q.lontano));
            if (largo < 1.5f) continue;
            int fondo = 1 << 20;
            for (const Stazione& z : st) if (verso * (z.s - ss) <= 0) fondo = z.fondo; else break;
            const bool strada = std::abs(d) < p_.corsia - 0.1f, terra = std::abs(d) > GHIAIA;
            const float chi = sorte(a, b + 3);
            const std::uint8_t c = strada ? I(ASFALTO, chi < 0.5f ? 2 : chi < 0.85f ? 7 : 8) : terra ? (chi < 0.4f ? I(TERRA, 1) : chi < 0.7f ? I(TERRA, 6) : I(PAGLIA, 7)) : I(TERRA, chi < 0.5f ? 4 : 9);
            for (int r = 0; r < alto; ++r) {
                const int yy = static_cast<int>(y) + r;
                if (yy < std::max(g.campo.y, static_cast<int>(g.orizzonte)) || yy >= std::min(g.campo.y + g.campo.h, fondo)) continue;
                striscia(t.riga(yy), g.campo, q.x - largo * 0.5f, q.x + largo * (r % 2 ? 0.36f : 0.5f), c);
            }
        }
    }
}

// Un pezzo di guardrail fra due punti della strada: paletti, poi la lamiera ondulata colonna per colonna
void Costa::fascia(Tela& t, const Sguardo& g, float s0, float s1, int fondo) const {
    if (s0 > s1) std::swap(s0, s1);
    const auto tr = std::upper_bound(guardrail_.begin(), guardrail_.end(), s1, [](float s, const Tratta& q) { return s < q.a; });
    if (tr == guardrail_.end() || tr->a <= s0 || tr->da >= s1) return;
    s0 = std::max(s0, tr->da), s1 = std::min(s1, tr->a);
    const auto punto_di = [&](float s, float z) { V3 p = p_.punto_a(s, FILO_GUARDRAIL); p.z = p_.in(s).p.z + z; return g.proietta(p); };
    auto a = punto_di(s0, 0.74f), b = punto_di(s1, 0.74f);
    if (a.lontano < 0.9f && b.lontano < 0.9f) return;
    if (a.lontano < 0.9f || b.lontano < 0.9f) {      // taglio davanti agli occhi
        const float k = (0.9f - a.lontano) / (b.lontano - a.lontano), s = s0 + (s1 - s0) * k;
        (a.lontano < b.lontano ? a : b) = punto_di(s, 0.74f);
    }
    fondo = std::min(fondo, g.campo.y + g.campo.h);
    for (float s = std::ceil(s0 / 4.0f) * 4.0f; s < s1; s += 4.0f) {
        const auto q = punto_di(s, 0.72f);
        if (q.lontano < 1.5f) continue;
        const int w = std::max(1, static_cast<int>(0.16f * q.misura)), h = static_cast<int>(0.74f * q.misura), x = static_cast<int>(q.x) - w / 2;
        for (int y = std::max(g.campo.y, static_cast<int>(q.y)); y < std::min(fondo, static_cast<int>(q.y) + h + 1); ++y)
            for (int xx = std::max(x, g.campo.x); xx < std::min(x + w, g.campo.x + g.campo.w); ++xx) t.riga(y)[xx] = I(TERRA, xx > x + w * 2 / 3 && w > 2 ? 7 : 1);
        if (static_cast<int>(s) % 12 == 0 && w > 1)
            for (int y = std::max(g.campo.y, static_cast<int>(q.y) - w); y < std::min(fondo, static_cast<int>(q.y)); ++y) striscia(t.riga(y), g.campo, static_cast<float>(x), static_cast<float>(x + w), I(LUCI, 8));
    }
    if (a.x > b.x) std::swap(a, b);
    const int xa = std::max(g.campo.x, static_cast<int>(std::lround(a.x))), xb = std::min(g.campo.x + g.campo.w, std::max(static_cast<int>(std::lround(a.x)) + 1, static_cast<int>(std::lround(b.x))));
    // dall'alto: filo in luce, onda, solco, onda, ombra. È in controluce: solo il bordo prende il tramonto
    static constexpr int TONO[10] = {13, 9, 7, 6, 3, 8, 7, 6, 4, 2};
    for (int x = xa; x < xb; ++x) {
        const float k = b.x - a.x > 0.5f ? std::clamp((static_cast<float>(x) + 0.5f - a.x) / (b.x - a.x), 0.0f, 1.0f) : 0.0f, y0 = mescola(a.y, b.y, k), h = 0.32f * mescola(a.misura, b.misura, k);
        const int ya = static_cast<int>(std::lround(y0)), n = std::max(1, static_cast<int>(std::lround(h)));
        for (int i = 0; i < n; ++i) {
            const int y = ya + i;
            if (y < g.campo.y || y >= fondo) continue;
            const int f = n < 3 ? (i == 0 ? 0 : 6) : i * 10 / n;
            t.riga(y)[x] = f == 0 ? I(PAGLIA, 12) : I(CROMO, TONO[f]);
        }
    }
}

// I fili del telefono, da un palo all'altro
void Costa::fili(Tela& t, const Sguardo& g, float s, float verso) const {
    const auto cima = [&](float sp, float d, float z) { V3 p = p_.punto_a(sp, 9.4f + d); p.z = p_.in(sp).p.z + 1.6f + z; return p; };
    for (std::size_t i = 0; i + 1 < pali_.size(); ++i) {
        const float a = pali_[i], b = pali_[i + 1];
        if (verso * (std::max(verso * a, verso * b) * verso - s) < 2 || std::abs(a - s) > 330) continue;
        for (const auto& [d, z] : {std::pair{-1.35f, 8.95f}, std::pair{1.35f, 8.95f}, std::pair{-1.1f, 8.15f}, std::pair{1.1f, 8.15f}}) {
            const V3 p = cima(a, d, z), q = cima(b, d, z);
            Sguardo::Punto prima = g.proietta(p);
            for (int j = 1; j <= 10; ++j) {
                const float k = static_cast<float>(j) / 10;
                V3 r = mescola(p, q, k);
                r.z -= 3.0f * k * (1 - k);
                const auto ora = g.proietta(r);
                if (prima.lontano > 2 && ora.lontano > 2 && std::abs(ora.x) < 4000 && std::abs(prima.x) < 4000 && std::abs(ora.y) < 4000 && std::abs(prima.y) < 4000)
                    t.linea(static_cast<int>(prima.x), static_cast<int>(prima.y), static_cast<int>(ora.x), static_cast<int>(ora.y), I(ora.lontano > 120 ? NUVOLE : ASFALTO, 1));
                prima = ora;
            }
        }
    }
}

void Costa::disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    cielo(t, g, tempo, ombra), mare(t, g, tempo);
    const bool piccolo = g.campo.w < 300;
    const float verso = std::cos(p_.in(s).dir - g.dir) < 0 ? -1.0f : 1.0f, L = p_.lunghezza() - 0.01f, vista = piccolo ? 380.0f : 900.0f;

    // le sezioni della strada, dal più vicino: ognuna copre le righe che le precedenti hanno lasciato libere
    std::vector<Stazione> st;
    int libero = g.campo.y + g.campo.h;                  // la riga più alta già dipinta
    float ss = std::floor((s - verso * 4.0f) / 2.0f) * 2.0f;
    Stazione dietro{};
    bool c_e = false;
    V3 pp{};
    for (float percorsi = 0; percorsi < vista;) {
        if (ss < 0 || ss > L) { if ((verso > 0 && ss > L) || (verso < 0 && ss < 0)) break; ss += verso * 2, percorsi += 2; continue; }
        const auto q = p_.in(ss);
        const float cosi = std::max(0.30f, std::abs(std::cos(q.dir - g.dir)));
        auto z = g.proietta(q.p);
        if (z.lontano > 1.0f) {
            Stazione ora{ss, z.x, z.y, z.misura, verso * z.misura / cosi, libero};
            if (!c_e && pp.x != 0) {                     // il primo pezzo comincia davanti agli occhi, non dietro
                const auto w = g.proietta(pp);
                const float k = (1.0f - w.lontano) / std::max(0.01f, z.lontano - w.lontano);
                const auto v = g.proietta(mescola(pp, q.p, std::clamp(k, 0.0f, 1.0f)));
                dietro = {ss - verso * 2 * (1 - k), v.x, v.y, v.misura, verso * v.misura / cosi, libero}, c_e = true;
            }
            if (c_e) {
                const int alto = std::max(g.campo.y, static_cast<int>(std::ceil(ora.y - 0.5f)));
                if (dietro.y - ora.y > 1e-3f)
                    for (int y = libero - 1; y >= alto; --y) {
                        const float k = std::clamp((dietro.y - (static_cast<float>(y) + 0.5f)) / (dietro.y - ora.y), 0.0f, 1.0f), m = mescola(dietro.misura, ora.misura, k);
                        const float sp = mescola(dietro.s * dietro.misura, ora.s * ora.misura, k) / std::max(m, 1e-3f);   // corretta in prospettiva
                        riga(t, g, y, mescola(dietro.x, ora.x, k), mescola(dietro.k, ora.k, k), sp, m);
                    }
                libero = std::min(libero, alto);
            }
            dietro = ora, c_e = true;
            st.push_back(ora);
        }
        pp = q.p;
        const float passo = z.lontano < 90 ? 2.0f : z.lontano < 220 ? 4.0f : z.lontano < 460 ? 8.0f : 16.0f, nuovo = std::floor(ss / passo) * passo + verso * passo;
        percorsi += std::abs(nuovo - ss), ss = nuovo;
    }
    if (st.empty()) { t.imposta_ritaglio(prima); return; }
    for (int y = std::max(g.campo.y, static_cast<int>(std::lround(g.orizzonte))); y < libero; ++y)   // oltre l'ultima sezione, dal lato del monte, è terra e non mare
        striscia(t.riga(y), g.campo, verso > 0 ? -1e5f : st.back().x, verso > 0 ? st.back().x : 1e5f, I(TERRA, 6));
    if (!piccolo) segni(t, g, s, st);

    // gli sprite, dal più lontano. Le auto entrano al loro posto
    std::sort(scena.begin(), scena.end(), [&](const Comparsa& a, const Comparsa& b) { return verso * a.s > verso * b.s; });
    std::size_t prossima = 0;
    if (!piccolo) fili(t, g, s, verso);
    const auto per_s = [](const Cosa& c, float x) { return c.s < x; };
    for (std::size_t i = st.size(); i-- > 0;) {
        const float qui = st[i].s, oltre = i + 1 < st.size() ? st[i + 1].s : qui + verso * 16, da = std::min(qui, oltre), a = std::max(qui, oltre);
        const auto c0 = std::lower_bound(cose_.begin(), cose_.end(), da, per_s), c1 = std::lower_bound(c0, cose_.end(), a, per_s);
        while (prossima < scena.size() && verso * scena[prossima].s >= verso * oltre) scena[prossima++].incolla(t, st[i].fondo);
        const auto qui_dentro = [&](const Cosa& c) {
            while (prossima < scena.size() && verso * scena[prossima].s >= verso * c.s) scena[prossima++].incolla(t, st[i].fondo);
            metti(t, c, g, st[i].fondo, ombra);
        };
        fascia(t, g, da, a, st[i].fondo);
        if (verso > 0) for (auto c = c1; c != c0;) qui_dentro(*--c);
        else for (auto c = c0; c != c1; ++c) qui_dentro(*c);
        while (prossima < scena.size() && verso * scena[prossima].s >= verso * qui) scena[prossima++].incolla(t, st[i].fondo);
    }
    while (prossima < scena.size()) scena[prossima++].incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

// Di fianco. Dal monte si ha il mare davanti e si va verso sinistra; dal mare si hanno davanti le rocce e si va verso destra, e la ringhiera è alle spalle.
// Ogni riga di terra è a una distanza sola, quindi ha un colore solo
void Costa::disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    cielo(t, g, tempo, ombra), mare(t, g, tempo);
    const float h = g.pos.z - p_.in(s).p.z;
    const float lato = d_occhio > 0 ? 1.0f : -1.0f;
    const auto x_di = [&](float ss, float misura) { return g.cx - lato * (ss - s) * misura; };
    for (int y = g.campo.y + g.campo.h - 1; y > static_cast<int>(g.orizzonte); --y) {
        const float misura = (static_cast<float>(y) + 0.5f - g.orizzonte) / h, d = d_occhio - lato * g.focale / misura;
        if (d < CIGLIO) break;
        std::uint8_t* r = t.riga(y);
        const float a = std::abs(d), filo = 0.075f + 0.5f / misura;
        const bool strada = a < p_.corsia;
        std::uint8_t c = strada ? I(ASFALTO, std::abs(a - 1.0f) < 0.25f || std::abs(a - 2.45f) < 0.25f ? 3 : 4) : a < GHIAIA ? I(TERRA, 6) : I(TERRA, 3);
        if (std::abs(a - LINEA) < filo) c = I(NEUTRO, 13);
        if (std::abs(a - 0.18f) < filo) c = I(PAGLIA, 11);
        striscia(r, g.campo, 0, 1e5f, c);
        for (int m = static_cast<int>(s - 480 / misura) - 1; m < static_cast<int>(s + 480 / misura) + 2; ++m)   // trattini fermi a terra, una manciata per metro e per riga
            for (int j = 0; j < 2; ++j) {
                const float q = sorte(U(m), U(y * 5 + j)), lungo = (0.10f + 0.5f * sorte(U(m), U(y * 5 + j + 2000))) * misura;
                if (q > (strada ? 0.10f : 0.22f)) continue;
                const float x = x_di(static_cast<float>(m) + q * 9, misura);
                striscia(r, g.campo, x, x + lungo, strada ? I(ASFALTO, j ? 2 : 6) : a < GHIAIA ? I(TERRA, j ? 4 : 9) : j ? I(TERRA, 1) : I(PAGLIA, 7));
            }
    }
    const auto al = [&](float ss, float d) { const float z = lato * (d_occhio - d), m = g.focale / z; return Sguardo::Punto{x_di(ss, m), g.orizzonte + h * m, m, z}; };
    static const Tinte UGUALI = tinte_uguali();
    const auto incolla_cosa = [&](const Cosa& c) {
        const auto q = al(c.s, c.d);
        if (std::abs(q.x - g.cx) < 480 + 30 * q.misura) foglio_.incolla(t, c.id, q.misura, {q.x, q.y - c.z * q.misura, 1, 0, 1 << 20, c.specchiata}, UGUALI, ombra);
    };
    if (lato < 0) {                                      // il lato del monte, dal più lontano
        std::vector<const Cosa*> v;
        for (const Cosa& c : cose_)
            if (c.d > 5 && std::abs(c.s - s) < 130 && c.nome[0] != 'f') v.push_back(&c);     // le frecce di curva si leggono solo dalla strada
        std::stable_sort(v.begin(), v.end(), [](const Cosa* a, const Cosa* b) { return a->d > b->d; });
        for (const Cosa* c : v) incolla_cosa(*c);
        for (Comparsa& c : scena) c.incolla(t, 1 << 20);
        t.imposta_ritaglio(prima);
        return;
    }
    const auto da = [&](float limite, bool oltre) {      // le cose sul lato del mare, prima quelle oltre il guardrail
        for (const Cosa& c : cose_)
            if (c.d < -5.0f && (c.d < FILO_GUARDRAIL - 0.1f) == oltre && std::abs(c.s - s) < limite && c.nome[0] != 'c' && c.nome[0] != 'f' && c.nome[0] != 'd') incolla_cosa(c);
    };
    da(40, true);
    const float m = g.focale / (d_occhio - FILO_GUARDRAIL), y0 = g.orizzonte + (h - 0.74f) * m;
    for (float p = std::floor((s - 480 / m) / 4) * 4; p < s + 480 / m; p += 4) {
        const bool chiuso = std::any_of(guardrail_.begin(), guardrail_.end(), [&](const Tratta& q) { return p >= q.da && p + 4 <= q.a + 0.1f; });
        if (!chiuso) continue;
        const float x = x_di(p, m), xb = x_di(p + 4, m);
        for (int y = static_cast<int>(y0); y < static_cast<int>(y0 + 0.74f * m); ++y) striscia(t.riga(y), g.campo, x - 0.16f * m, x, I(TERRA, 1));
        static constexpr int TONO[10] = {13, 9, 7, 6, 3, 8, 7, 6, 4, 2};
        const int n = std::max(3, static_cast<int>(0.32f * m));
        for (int i = 0; i < n; ++i) striscia(t.riga(static_cast<int>(y0) + i), g.campo, xb, x, i == 0 ? I(PAGLIA, 12) : I(CROMO, TONO[i * 10 / n]));
    }
    da(40, false);
    for (Comparsa& c : scena) c.incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

}  // namespace octane
