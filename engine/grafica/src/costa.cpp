#include "grafica/costa.hpp"

#include <numbers>

#include "grafica/scritte.hpp"

namespace octane {

namespace {
constexpr float LUNGO_TRATTO = 64.0f, VISIBILE = 2400.0f;
// Scarti laterali delle file di vertici: a destra il mare, a sinistra la collina
constexpr float COLONNE[] = {-125, -96, -78, -64, -53, -44, -36, -29, -23, -18, -14, -11, -9, -7.6f, -6.4f, -4.95f, -3.45f, 0, 3.45f, 4.95f, 6.0f, 6.9f, 8.0f, 9.6f, 12, 16, 22, 30, 40, 53, 70, 92, 120, 155, 200, 260, 340};
constexpr int NC = sizeof COLONNE / sizeof *COLONNE;
constexpr float PIG = std::numbers::pi_v<float>;
// Una gobba che somiglia a exp(-x²) e costa una divisione
float campana(float x) { return 1.0f / quarta(1.0f + 0.27f * x * x); }
}  // namespace

Costa::Costa(const Percorso& p, std::uint32_t seme) : p_(p), seme_(seme), fine_(seme + 1, 0.72f, 8), largo_(seme + 2, 0.5f, 4), nuvole_(seme + 3, 0.56f, 3) {
    terreno();
    arredo();
}

float Costa::quota(float s, float d) const {
    const V3 q = p_.punto_a(s, std::clamp(d, -4.95f, 4.95f));
    const float a = std::abs(d);
    if (a <= 4.95f) return q.z;
    const float n1 = largo_.morbido(s * 0.045f, d * 0.045f + 40.0f), n2 = largo_.morbido(s * 0.17f + 90.0f, d * 0.17f), n3 = largo_.morbido(s * 0.012f, 7.0f);
    if (d < 0) {   // la scogliera: un ciglio, poi giù fino alla risacca
        const float ciglio = 7.0f + 5.0f * std::max(0.0f, n3), base = 40.0f + 16.0f * n1 + 14.0f * n3;
        const float t = std::clamp((a - ciglio) / (base - ciglio), 0.0f, 1.2f);
        const float giu = t < 0.12f ? t * 1.2f : 0.144f + (t - 0.12f) * 0.98f;   // il ciglio si arrotonda
        return q.z - (a - 4.95f) * 0.03f - (q.z + 2.6f) * std::min(1.0f, giu) + (t > 0.02f ? 2.4f * n2 * std::min(1.0f, t * 4.0f) * (t < 1.0f ? 1.0f : 0.25f) : 0.0f);
    }
    const float taglio = 1.4f + 3.6f * std::max(0.0f, n3 + 0.55f);                 // altezza dello scavo nella collina
    const float fosso = a < 6.9f ? -0.22f * gradino(4.95f, 6.0f, a) : -0.22f;
    const float parete = taglio * gradino(6.6f, 9.8f, a);
    const float dolce = std::max(0.0f, a - 9.0f), monte = 95.0f * (1.0f - std::exp(-dolce / 190.0f)) * (0.85f + 0.4f * n3);
    return q.z + fosso + parete + monte + (3.8f * n1 + 1.0f * n2) * gradino(9.0f, 30.0f, a) * std::min(2.6f, 0.6f + dolce / 70.0f);
}

void Costa::terreno() {
    const int n = static_cast<int>(p_.lunghezza() / LUNGO_TRATTO);
    tratti_.resize(static_cast<std::size_t>(n)), fiocchi_.resize(static_cast<std::size_t>(n)), aste_.resize(static_cast<std::size_t>(n));
    const auto posto = [&](float s, float d) {   // dentro le curve le file lontane si avvicinano, così il terreno non si ripiega
        const float k = p_.raccolta(s) * d;
        const float dd = std::abs(d) > 9 && k > 0 ? d / (1.0f + 1.25f * k) : d;
        V3 v = p_.punto_a(s, dd);
        v.z = quota(s, dd);
        return v;
    };
    a_fasce(n * 20, [&](Fascia f) {   // una fascia, un tratto
        const int i = f.y0 / 20;
        auto& t = tratti_[static_cast<std::size_t>(i)];
        t.s0 = static_cast<float>(i) * LUNGO_TRATTO;
        t.centro = p_.punto_a(t.s0 + LUNGO_TRATTO * 0.5f, 0);
        for (const bool fitto : {true, false}) {
            Maglia& m = fitto ? t.vicino : t.lontano;
            const int ns = fitto ? 16 : 4;
            for (int j = 0; j <= ns; ++j) {
                const float s = t.s0 + LUNGO_TRATTO * static_cast<float>(j) / static_cast<float>(ns);
                for (const float d : COLONNE) {
                    const V3 v = posto(s, d);
                    const V3 ds = posto(s + 1.5f, d) - posto(s - 1.5f, d), dd = posto(s, d + 0.02f * std::abs(d) + 0.3f) - posto(s, d - 0.02f * std::abs(d) - 0.3f);
                    m.vertici.push_back({v, unita(vettore(ds, dd)), s, d});
                }
            }
            for (int j = 0; j < ns; ++j)
                for (int c = 0; c + 1 < NC; ++c) {
                    const float mezzo = 0.5f * (COLONNE[c] + COLONNE[c + 1]), am = std::abs(mezzo);
                    const Materiale mat = am < 3.45f ? STRADA : mezzo < 0 ? (am < 7.6f ? GHIAIA : SCOGLIERA) : am < 6.9f ? GHIAIA : am < 9.6f ? SCARPATA : COLLINA;
                    const auto a = static_cast<std::uint32_t>(j * NC + c), b = a + NC;
                    m.facce.push_back({a, b, b + 1, mat}), m.facce.push_back({a, b + 1, a + 1, mat});
                }
        }
    });
}

void Costa::arredo() {
    const auto tratto = [&](float s) { return static_cast<std::size_t>(std::clamp(s / LUNGO_TRATTO, 0.0f, static_cast<float>(tratti_.size()) - 1.0f)); };
    const auto a_terra = [&](float s, float d) { V3 v = p_.punto_a(s, d); v.z = quota(s, d); return v; };
    const auto albero = [&](float s, float d, float alto, std::uint32_t k) {
        auto &fi = fiocchi_[tratto(s)];
        auto &as = aste_[tratto(s)];
        const V3 piede = a_terra(s, d) - V3{0, 0, 0.3f};
        const float dir = p_.in(s).dir + PIG * 0.5f;   // il vento viene dal mare e piega verso terra
        const V3 vento{std::cos(dir), std::sin(dir), 0};
        const float piega = 0.10f + 0.22f * sorte(k, 1);
        const V3 cima = piede + vento * (alto * piega) + V3{0, 0, alto * 0.78f}, gomito = piede + vento * (alto * piega * 0.25f) + V3{0, 0, alto * 0.42f};
        as.push_back({piede, gomito, 0.045f * alto, 0.034f * alto, TERRA, 1.5f}), as.push_back({gomito, cima, 0.034f * alto, 0.015f * alto, TERRA, 1.5f});
        const int rami = 5 + static_cast<int>(sorte(k, 2) * 4);
        for (int r = 0; r < rami; ++r) {
            const float h = 0.46f + 0.50f * static_cast<float>(r) / static_cast<float>(rami - 1), a = 2.4f * static_cast<float>(r) + 6.0f * sorte(k, 3);
            const float lungo = alto * (0.42f - 0.24f * h) * (0.8f + 0.5f * sorte(k, 10u + static_cast<std::uint32_t>(r)));
            const V3 nodo = mescola(gomito, cima, std::clamp((h - 0.42f) / 0.36f, 0.0f, 1.0f)), punta = nodo + V3{std::cos(a), std::sin(a), 0.16f} * lungo + vento * (lungo * 0.35f);
            as.push_back({nodo, punta, 0.013f * alto, 0.006f * alto, TERRA, 1.0f});
            for (int g = 0; g < 4; ++g) {   // ripiani larghi e bassi
                const auto kk = static_cast<std::uint32_t>(r * 8 + g);
                const float q = 0.45f + 0.2f * static_cast<float>(g);
                const V3 c = mescola(nodo, punta, q) + V3{sorte(k, 100 + kk) - 0.5f, sorte(k, 200 + kk) - 0.5f, 0.35f * sorte(k, 300 + kk)} * (0.16f * alto);
                fi.push_back({c, alto * (0.085f + 0.045f * sorte(k, 400 + kk)), CIPRESSO, 0.6f, k * 64 + kk});
            }
        }
    };
    const auto ciuffo = [&](float s, float d, float r, std::uint32_t k, std::uint8_t rampa) {
        auto& fi = fiocchi_[tratto(s)];
        const V3 b = a_terra(s, d);
        const int n = 2 + static_cast<int>(3 * sorte(k, 5));
        for (int i = 0; i < n; ++i) {
            const auto ki = static_cast<std::uint32_t>(i);
            fi.push_back({b + V3{(sorte(k, 20 + ki) - 0.5f) * r * 1.8f, (sorte(k, 30 + ki) - 0.5f) * r * 1.8f, r * (0.25f + 0.4f * sorte(k, 40 + ki))}, r * (0.55f + 0.4f * sorte(k, 50 + ki)), rampa, 1.2f, k * 16 + ki});
        }
    };
    const float L = static_cast<float>(tratti_.size()) * LUNGO_TRATTO - 4.0f;
    for (float s = 20; s < L; s += 2.6f) {   // cespugli lungo la scarpata e sul ciglio
        const auto k = seme_ * 31u + static_cast<std::uint32_t>(s * 10);
        const float densita = 0.5f + 0.5f * largo_.morbido(s * 0.05f, 100.0f);
        if (sorte(k, 60) < 0.75f * densita) ciuffo(s, 9.5f + 7.0f * sorte(k, 61), 0.35f + 0.6f * sorte(k, 62), k, VERDE);
        if (sorte(k, 63) < 0.55f * densita) ciuffo(s, -8.2f - 5.0f * sorte(k, 64), 0.25f + 0.45f * sorte(k, 65), k + 1, sorte(k, 66) < 0.4f ? std::uint8_t{PAGLIA} : std::uint8_t{VERDE});
        if (sorte(k, 67) < 0.8f * densita) ciuffo(s, 18.0f + 75.0f * sorte(k, 68), 0.7f + 1.5f * sorte(k, 69), k + 2, sorte(k, 70) < 0.3f ? std::uint8_t{CIPRESSO} : std::uint8_t{VERDE});
    }
    for (float s = 60; s < L; s += 13.0f) {   // cipressi a gruppi
        const auto k = seme_ * 77u + static_cast<std::uint32_t>(s);
        const float gruppo = largo_.morbido(s * 0.022f, 180.0f);
        if (gruppo > 0.15f && sorte(k, 1) < 0.75f) albero(s + 6 * sorte(k, 2), 13.0f + 30.0f * sorte(k, 3) * sorte(k, 4), 5.5f + 5.0f * sorte(k, 5), k);
        if (gruppo < -0.42f && sorte(k, 6) < 0.6f) albero(s + 6 * sorte(k, 7), -8.6f - 2.5f * sorte(k, 8), 4.5f + 3.0f * sorte(k, 9), k + 7);
    }
    V3 prima[3];
    bool c_e = false;
    for (float s = 30; s < L; s += 42.0f) {   // linea telefonica a monte
        auto& as = aste_[tratto(s)];
        const V3 b = a_terra(s, 10.6f);
        const float dir = p_.in(s).dir;
        const V3 lato{-std::sin(dir), std::cos(dir), 0};
        as.push_back({b - V3{0, 0, 0.4f}, b + V3{0, 0, 8.6f}, 0.15f, 0.10f, TERRA, 1.0f});
        V3 ora[3];
        for (int i = 0; i < 2; ++i) {
            const V3 h = b + V3{0, 0, 8.1f - 0.75f * static_cast<float>(i)};
            as.push_back({h - lato * 1.1f, h + lato * 1.1f, 0.06f, 0.06f, TERRA, 1.0f});
        }
        for (int i = 0; i < 3; ++i) ora[i] = b + V3{0, 0, i == 2 ? 7.5f : 8.25f} + lato * (i == 0 ? -1.0f : i == 1 ? 1.0f : -0.8f);
        if (c_e)
            for (int i = 0; i < 3; ++i) {   // i fili pendono fra un palo e l'altro
                V3 q = prima[i];
                for (int j = 1; j <= 8; ++j) {
                    const float t = static_cast<float>(j) / 8;
                    const V3 r = mescola(prima[i], ora[i], t) - V3{0, 0, 3.0f * t * (1 - t)};
                    as.push_back({q, r, 0.012f, 0.012f, VETRO, 1.0f});
                    q = r;
                }
            }
        for (int i = 0; i < 3; ++i) prima[i] = ora[i];
        c_e = true;
    }
    for (float s = 8; s < L; s += 3.81f) {   // guardrail: paletti di legno e fascia d'acciaio, 12 piedi e mezzo di passo
        if (largo_.morbido(s * 0.02f, 30.0f) < -0.45f && std::abs(p_.in(s).curva) < 0.002f) continue;
        const std::size_t t = tratto(s);
        const V3 b = a_terra(s, -5.75f);
        aste_[t].push_back({b - V3{0, 0, 0.2f}, b + V3{0, 0, 0.72f}, 0.085f, 0.085f, NEUTRO, 3.5f});
        const float s1 = std::min(s + 3.81f, L);
        if (guardrail_.empty() || s - guardrail_.back().a > 0.1f) guardrail_.push_back({s, s1});
        else guardrail_.back().a = s1;
        for (Maglia* m : {&tratti_[t].vicino, &tratti_[t].lontano}) {
            const auto base = static_cast<std::uint32_t>(m->vertici.size());
            for (int e = 0; e < 2; ++e) {
                const float se = e ? s1 : s, dir = p_.in(se).dir;
                const V3 q = a_terra(se, FILO_GUARDRAIL - 0.07f), n{-std::sin(dir), std::cos(dir), 0};
                const float profilo[5][2] = {{0.42f, 0}, {0.50f, 0.07f}, {0.57f, 0.0f}, {0.64f, 0.07f}, {0.72f, 0}};
                for (const auto& r : profilo) m->vertici.push_back({q + V3{0, 0, r[0]} + n * r[1], n, se, r[0]});
            }
            for (std::uint32_t i = 0; i < 4; ++i) m->facce.push_back({base + i, base + 6 + i, base + 5 + i, LAMIERA}), m->facce.push_back({base + i, base + 1 + i, base + 6 + i, LAMIERA});
        }
    }
    const auto cartello = [&](float s, float d, int tipo, std::string testo, float largo, float alto, float su) {
        const V3 b = a_terra(s, d);
        const float dir = p_.in(s).dir;
        aste_[tratto(s)].push_back({b, b + V3{0, 0, su + alto * 0.8f}, 0.05f, 0.05f, NEUTRO, 5.0f});
        const V3 lato{-std::sin(dir), std::cos(dir), 0}, n{-std::cos(dir), -std::sin(dir), 0}, c = b + V3{0, 0, su + alto * 0.5f} + n * 0.07f;
        const auto base = static_cast<std::uint32_t>(cartelli_.vertici.size());
        for (int i = 0; i < 4; ++i) {   // u cresce verso destra di chi arriva
            const float u = i == 1 || i == 2 ? 1.0f : 0.0f, v = i >= 2 ? 1.0f : 0.0f;
            cartelli_.vertici.push_back({c + lato * ((0.5f - u) * largo) + V3{0, 0, (0.5f - v) * alto}, n, u + 2.0f * static_cast<float>(elenco_.size()), v});
        }
        cartelli_.facce.push_back({base, base + 2, base + 1, CARTELLO}), cartelli_.facce.push_back({base, base + 3, base + 2, CARTELLO});
        elenco_.push_back({c, dir, tipo, std::move(testo)});
    };
    cartello(95, -6.6f, 0, "1", 0.75f, 0.75f, 1.6f);
    cartello(150, -6.6f, 1, "55", 0.75f, 0.95f, 1.5f);
    // cartelloni come quelli di Street Rod, ridisegnati: due pali e un pannello dipinto
    const auto pannello = [&](float s, float d, int tipo) {
        const V3 b = a_terra(s, d);
        const float dir = p_.in(s).dir + (d > 0 ? -0.22f : 0.22f), largo = 5.6f, alto = 2.8f, su = 1.5f;
        const V3 lato{-std::sin(dir), std::cos(dir), 0}, n{-std::cos(dir), -std::sin(dir), 0};
        for (const float e : {-0.36f, 0.36f}) aste_[tratto(s)].push_back({b + lato * (e * largo) - V3{0, 0, 2.0f}, b + lato * (e * largo) + V3{0, 0, su + 0.2f}, 0.10f, 0.10f, TERRA, 4.0f});
        const V3 c = b + V3{0, 0, su + alto * 0.5f};
        const auto base = static_cast<std::uint32_t>(cartelli_.vertici.size());
        for (int i = 0; i < 4; ++i) {
            const float u = i == 1 || i == 2 ? 1.0f : 0.0f, v = i >= 2 ? 1.0f : 0.0f;
            cartelli_.vertici.push_back({c + lato * ((0.5f - u) * largo) + V3{0, 0, (0.5f - v) * alto}, n, u + 2.0f * static_cast<float>(elenco_.size()), v});
        }
        cartelli_.facce.push_back({base, base + 2, base + 1, CARTELLO}), cartelli_.facce.push_back({base, base + 3, base + 2, CARTELLO});
        elenco_.push_back({c, dir, tipo, ""});
    };
    for (int i = 0; 330.0f + 290.0f * static_cast<float>(i) < L - 60; ++i) pannello(330.0f + 290.0f * static_cast<float>(i), i % 3 == 1 ? -9.4f : 10.6f, 4 + i % 4);
    bool curva = false;
    for (float s = 120; s < L - 120; s += 4) {   // rombo giallo prima di ogni curva stretta
        const float k = p_.in(s + 85).curva;
        if (std::abs(k) > 1.0f / 260.0f && !curva) cartello(s, -6.6f, k > 0 ? 2 : 3, "", 0.95f, 0.95f, 1.5f);
        curva = std::abs(k) > 1.0f / 420.0f;
    }
}

void Costa::aggiorna_cielo(const Luce& l) {
    if (pano_tono_.empty() || l.sole.x != sole_cielo_.x || l.sole.y != sole_cielo_.y || l.sole.z != sole_cielo_.z) dipingi_cielo(l), sole_cielo_ = l.sole;
}

void Costa::prepara(const Camera& c, const Luce& l, float s, double tempo, float vista) {
    tempo_ = tempo;
    n_viste_ = 0, fiocchi_visti_.clear(), aste_viste_.clear();
    aggiorna_cielo(l);
    std::vector<std::pair<float, std::size_t>> ordine;   // dal più vicino: ciò che resta coperto non si calcola
    for (std::size_t i = 0; i < tratti_.size(); ++i) {
        const Tratto& t = tratti_[i];
        const V3 v = c.vista(t.centro);
        const float dist = lunghezza(v);
        if (dist > vista || t.s0 + LUNGO_TRATTO < s - 900.0f) continue;
        if (v.z < -380.0f || std::abs(v.x) > std::max(0.0f, v.z) * (std::max(c.cx, c.w - c.cx) / c.focale) + 420.0f) continue;
        ordine.emplace_back(dist, i);
        if (dist > 1500.0f) continue;
        for (const Fiocco& f : fiocchi_[i]) {
            const V3 q = c.vista(f.c);
            if (q.z < 0.6f) continue;
            const float iz = 1.0f / q.z, r = f.r * c.focale * iz;
            const float sx = c.cx + c.focale * q.x * iz, sy = c.cy - c.focale * q.y * iz;
            if (r < 0.35f || sx + r < 0 || sx - r > c.w || sy + r < 0 || sy - r > c.h) continue;
            fiocchi_visti_.push_back({sx, sy, iz, r, &f});
        }
        for (const Asta& a : aste_[i]) {
            const V3 q0 = c.vista(a.a), q1 = c.vista(a.b);
            if (q0.z < 0.5f || q1.z < 0.5f) continue;
            const float i0 = 1 / q0.z, i1 = 1 / q1.z;
            aste_viste_.push_back({c.cx + c.focale * q0.x * i0, c.cy - c.focale * q0.y * i0, c.cx + c.focale * q1.x * i1, c.cy - c.focale * q1.y * i1, i0, i1, a.r0 * c.focale * i0, a.r1 * c.focale * i1, a.rampa, a.base});
        }
    }
    std::sort(ordine.begin(), ordine.end());
    for (const auto& [dist, i] : ordine) {
        if (n_viste_ == viste_.size()) viste_.push_back(std::make_unique<MagliaVista>());
        viste_[n_viste_++]->prepara(dist < 420.0f ? tratti_[i].vicino : tratti_[i].lontano, {}, c);
    }
    std::sort(fiocchi_visti_.begin(), fiocchi_visti_.end(), [](const FioccoVisto& a, const FioccoVisto& b) { return a.iz != b.iz ? a.iz > b.iz : a.f < b.f; });
    vista_cartelli_.prepara(cartelli_, {}, c);
}

// Il paesaggio a campiture: ogni superficie ha una tinta piena, pochi segni di pennello e, dove due materie si toccano, un filo d'inchiostro
Esito Costa::cartellone(const Cartello& k, float u, float v, float px) const {
    // Un pannello da bordo strada, largo il doppio dell'altezza: cornice, disegno a tinte piatte, scritta
    const float bordo = std::max(0.018f, 0.25f * px), x = u * 2.0f;   // x e v nella stessa unità
    if (u < bordo * 0.5f || u > 1 - bordo * 0.5f || v < bordo || v > 1 - bordo) return {CROMO, 13.0f};
    if (u < bordo || u > 1 - bordo || v < 2 * bordo || v > 1 - 2 * bordo) return {VETRO, 0.0f};
    const auto in = [&](float u0, float v0, float u1, float v1, const char* t) { return u > u0 && u < u1 && v > v0 && v < v1 && scritta_accesa(t, (u - u0) / (u1 - u0), (v - v0) / (v1 - v0), 0.0f, 0.0f); };
    const auto cerchio = [&](float cx, float cy, float r) { return std::hypot(x - cx, v - cy) - r; };
    switch (k.tipo) {
        case 4: {   // confine di contea: palma, sabbia, cielo
            if (in(0.07f, 0.16f, 0.56f, 0.38f, "COUNTY") || in(0.07f, 0.46f, 0.40f, 0.68f, "LINE")) return {MARE, 7.0f};
            const float tronco = std::abs(x - 1.52f - 0.10f * std::sin(v * 3.0f));
            if (v > 0.34f && v < 0.84f && tronco < 0.022f + 0.012f * v) return {TERRA, static_cast<int>(v * 30.0f) % 2 ? 6.0f : 9.0f};
            for (int i = 0; i < 7; ++i) {
                const float a = -2.9f + 0.44f * static_cast<float>(i), dx = x - 1.53f, dy = v - 0.33f, lungo = dx * std::cos(a) + dy * std::sin(a), lato = -dx * std::sin(a) + dy * std::cos(a) - 0.9f * lungo * lungo;
                if (lungo > 0 && lungo < 0.34f && std::abs(lato) < 0.030f * (1.15f - lungo / 0.34f)) return {VERDE, lato < 0 ? 11.0f : 6.0f};
            }
            if (cerchio(1.80f, 0.24f, 0.09f) < 0) return {PAGLIA, 14.0f};
            return v > 0.80f ? Esito{PAGLIA, 13.0f} : Esito{NEUTRO, 15.0f};
        }
        case 5: {   // il drive-in: panino e insegna al neon
            if (in(0.42f, 0.14f, 0.93f, 0.36f, "DRIVE IN")) return {PAGLIA, 14.0f};
            if (in(0.46f, 0.46f, 0.89f, 0.60f, "BURGERS")) return {LUCI, 5.0f};
            if (in(0.50f, 0.70f, 0.85f, 0.84f, "5 MILES")) return {NEUTRO, 15.0f};
            const float dx = (x - 0.42f) / 0.30f, onda = 0.012f * std::sin(x * 46.0f);
            if (std::abs(dx) < 1.0f) {
                const float cupola = 0.46f - 0.22f * std::sqrt(1.0f - dx * dx);
                if (v > cupola && v < 0.46f) return std::fmod(x * 13.0f + v * 31.0f, 1.0f) < 0.16f && v < 0.38f ? Esito{PAGLIA, 14.0f} : Esito{TERRA, v < cupola + 0.05f ? 12.0f : 9.0f};
                if (v < 0.51f + onda && v >= 0.46f) return {VERDE, 11.0f};
                if (v < 0.55f && v >= 0.46f) return {LUCI, 3.0f};
                if (v < 0.63f && v >= 0.46f) return {TERRA, 4.0f};
                if (v < 0.655f + 1.5f * onda && v >= 0.46f) return {PAGLIA, 13.0f};
                if (v < 0.76f - 0.05f * dx * dx && v >= 0.46f) return {TERRA, 9.0f};
            }
            return {MARE, v < 0.5f ? 1.0f : 3.0f};
        }
        case 6: {   // l'officina, con la freccia
            if (in(0.38f, 0.18f, 0.92f, 0.44f, "GARAGE")) return {NEUTRO, 15.0f};
            if (v > 0.60f && v < 0.80f && u > 0.40f && u < 0.74f) return {PAGLIA, 14.0f};
            if (u >= 0.74f && u < 0.90f && std::abs(v - 0.70f) < 0.20f * (0.90f - u) / 0.16f) return {PAGLIA, 14.0f};
            const float dx = std::abs(x - 0.36f);   // un pistone
            if (v > 0.18f && v < 0.46f && dx < 0.15f) return {CROMO, std::fmod(v * 18.0f, 1.0f) < 0.30f && v < 0.36f ? 1.0f : dx < 0.04f ? 15.0f : dx < 0.10f ? 11.0f : 6.0f};
            if (v >= 0.46f && v < 0.80f && dx < 0.05f) return {CROMO, dx < 0.02f ? 13.0f : 6.0f};
            if (const float c = cerchio(0.36f, 0.80f, 0.085f); c < 0) return {CROMO, c > -0.03f ? 13.0f : 0.0f};
            return {CIELO, 5.0f};
        }
        default: {   // benzina
            if (in(0.10f, 0.16f, 0.52f, 0.46f, "GAS")) return {VERDE, 13.0f};
            if (in(0.10f, 0.60f, 0.52f, 0.80f, "29 C")) return {PAGLIA, 14.0f};
            const float dx = std::abs(x - 1.50f);
            if (v > 0.16f && v < 0.86f && dx < 0.20f) {
                if (dx > 0.17f || v < 0.20f) return {CROMO, 13.0f};
                if (v > 0.26f && v < 0.44f && dx < 0.12f) return {NEUTRO, std::fmod(x * 21.0f, 1.0f) < 0.4f && v > 0.31f && v < 0.38f ? 0.0f : 15.0f};
                return {LUCI, v < 0.52f ? 4.0f : 3.0f};
            }
            return {VETRO, 0.0f};
        }
    }
}

Esito Costa::suolo(const Frammento& f, const Luce& l, V3 occhio, const std::vector<const ModelloAuto::Vista*>& in_scena) const {
    const float s = f.u, d = f.v, a = std::abs(d);
    const V3 n = unita(f.n), vista = unita(occhio - f.p);
    const float radente = std::max(0.06f, std::abs(punto(n, vista))), px = f.px / std::sqrt(radente);   // via di mezzo fra i due lati del pixel
    const float nl = std::max(0.0f, punto(n, l.sole)) * l.forza;
    float ombra = 0.0f;
    if (a < 12)
        for (const auto* v : in_scena)
            if (const V3 r = f.p - v->inversa_ombra.t; std::abs(r.x) < 0.5f * ModelloAuto::CAMPO_OMBRA && std::abs(r.y) < 0.5f * ModelloAuto::CAMPO_OMBRA) ombra = std::max(ombra, ModelloAuto::ombra_al_suolo(*v, f.p));
    switch (f.materiale) {
        case STRADA:
        case GHIAIA: {
            const float segno = fine_.grana(s, d, px, 0.02f), orlo = p_.corsia + 0.10f * fine_.forma(s * 3.0f, d * 0.5f, px * 3.0f) + 0.06f;
            if (a < orlo) {
                if (a > orlo - std::max(0.05f, px * 0.8f)) return {ASFALTO, 0.0f};
                const float corsia = a - p_.corsia * 0.5f, ruote = campana((std::abs(corsia) - 0.72f) / 0.30f);
                float t = 8.1f - 1.1f * ruote + (segno > 0.62f ? 2.0f : segno < -0.62f ? -2.0f : 0.0f);
                if (px < 0.06f) {   // toppe di bitume e crepe, a inchiostro
                    const float toppa = largo_.forma(s * 0.9f + 17.0f, d * 1.6f, px * 1.6f);
                    if (toppa > 0.50f) t -= 2.0f;
                    if (std::abs(toppa - 0.18f) < 0.012f + 0.4f * px) t = 2.0f;
                }
                if (std::abs(std::fmod(s, 61.0f) - 30.0f) < std::max(0.04f, px * 0.5f)) t = 2.0f;   // giunti
                const float mezza = std::max(0.060f, px * 0.45f), curva = a < 0.12f + mezza ? std::abs(p_.in(s).curva) : 0.0f;
                const bool rettilineo = curva < 1.0f / 520.0f, scrostata = segno < -0.55f && px < 0.05f;
                std::uint8_t rampa = ASFALTO;
                if (!scrostata) {
                    if (rettilineo ? a < mezza && std::fmod(s, 12.2f) < 4.6f : std::abs(a - 0.11f) < mezza) rampa = PAGLIA, t = 12.6f;
                    else if (std::abs(a - (p_.corsia - 0.18f)) < mezza) rampa = NEUTRO, t = 14.4f;
                }
                return {rampa, ombra > 0.5f ? t * 0.42f : t};
            }
            const float erba = largo_.forma(s * 1.6f, d * 6.0f, px * 6.0f) + (a > 5.4f ? 0.30f : -0.40f);
            if (erba > 0.25f) {   // ciuffi: fili chiari su verde scuro
                const float filo = fine_.grana(s * 2.0f, d * 0.7f, px, 0.03f);
                return {VERDE, (filo > 0.35f ? 12.0f : filo < -0.45f ? 4.0f : 8.0f) * (ombra > 0.5f ? 0.45f : 1.0f)};
            }
            if (erba > 0.25f - 0.04f - px) return {CIPRESSO, 2.0f};
            return {TERRA, (9.8f + (segno > 0.55f ? 2.4f : segno < -0.55f ? -3.4f : 0.0f)) * (ombra > 0.5f ? 0.45f : 1.0f)};
        }
        case SCARPATA:
        case SCOGLIERA: {
            if (f.p.z < -0.6f && f.materiale == SCOGLIERA) return {0, 0, Esito::vuoto};
            const float z = f.p.z;
            if (f.materiale == SCOGLIERA) {
                const float onda = 0.5f + 0.5f * std::sin(static_cast<float>(tempo_) * 0.8f + s * 0.05f);
                if (z < 0.35f + 0.9f * onda + 0.8f * largo_.forma(s * 1.7f + 3.0f * onda, d * 1.7f, px * 1.7f)) return {MARE, 15.0f};
            }
            const float macchia = largo_.forma(s * 0.35f + 60.0f, d * 0.6f + z * 0.3f, px * 0.6f) + (f.materiale == SCOGLIERA ? 1.4f * (n.z - 0.62f) : 1.1f * (n.z - 0.94f));
            const float segno = fine_.grana(s, z + d, px, 0.03f);
            if (macchia > 0.20f) return {VERDE, (segno > 0.45f ? 11.6f : segno < -0.40f ? 4.0f : 7.6f) - (nl < 0.35f ? 2.0f : 0.0f)};
            if (macchia > 0.17f - 0.5f * px) return {CIPRESSO, 1.0f};
            // rocce: facce in luce e facce in ombra, spaccate da crepe nere
            const float faccia = fine_.forma(s * 0.9f + z * 0.8f, z * 2.6f + s * 0.35f, px * 2.6f), crepa = fine_.forma(s * 2.6f, z * 0.8f, px * 2.6f);
            if (std::abs(crepa) < 0.045f && px < 0.25f) return {TERRA, 1.0f};
            const float t = 7.4f + 3.2f * (nl - 0.45f) + (faccia > 0.22f ? 2.4f : faccia < -0.22f ? -2.6f : 0.0f) + (segno > 0.7f ? 1.6f : 0.0f);
            return {TERRA, ombra > 0.5f ? t * 0.45f : t};
        }
        case COLLINA: {
            const float segno = fine_.grana(s * 1.6f, d * 0.8f, px, 0.03f), macchia = largo_.forma(s * 0.16f + 20.0f, d * 0.22f + 70.0f, px * 0.22f) + 0.30f * fine_.forma(s * 0.9f, d * 0.9f, px * 0.9f);
            const float pendio = 5.0f * (nl - 0.62f);
            if (macchia > 0.30f) return {macchia > 0.75f ? std::uint8_t{CIPRESSO} : std::uint8_t{VERDE}, 7.8f + pendio + (segno > 0.45f ? 3.0f : segno < -0.45f ? -3.0f : 0.0f)};
            if (macchia > 0.26f - 0.2f * px) return {CIPRESSO, 1.0f};
            return {PAGLIA, 8.6f + pendio + (segno > 0.55f ? 2.4f : segno < -0.50f ? -2.6f : 0.0f)};
        }
        case LAMIERA: {
            if (f.retro) return {CROMO, 3.0f};
            const float z = f.v, q = (z - 0.42f) / 0.30f;   // le due onde della lamiera, a bande
            if (px < 0.04f && fine_.forma(s * 5.0f, z * 26.0f, px * 12.0f) > 0.70f) return {TERRA, 7.0f};
            if (px < 0.02f && std::abs(std::fmod(s, 3.81f) - 0.4f) < 0.02f && std::abs(q - 0.5f) < 0.06f) return {CROMO, 1.0f};   // bulloni
            return {CROMO, q > 0.86f ? 15.0f : q > 0.62f ? 11.0f : q > 0.44f ? 3.0f : q > 0.28f ? 14.0f : q > 0.10f ? 9.0f : 3.0f};
        }
        case CARTELLO: {
            const auto i = static_cast<std::size_t>(f.u * 0.5f);
            const float u = f.u - 2.0f * static_cast<float>(i), v = f.v;
            const Cartello& k = elenco_[std::min(i, elenco_.size() - 1)];
            const float du = u - 0.5f, dv = v - 0.5f, luce = 14.6f;
            if (k.tipo >= 4) return cartellone(k, u, v, px);
            if (k.tipo == 0) {   // lo scudo della statale
                const float largo = v < 0.18f ? 0.40f : v < 0.62f ? 0.48f - 0.10f * std::abs(v - 0.4f) : 0.48f * std::sqrt(std::max(0.0f, 1.0f - (v - 0.62f) / 0.38f * ((v - 0.62f) / 0.38f)));
                if (std::abs(du) > largo) return {0, 0, Esito::vuoto};
                if (std::abs(du) > largo - 0.05f || (v > 0.24f && v < 0.28f)) return {VETRO, 1.0f};
                return scritta_accesa(k.testo, u, v, 0.38f, 0.33f) ? Esito{VETRO, 1.0f} : Esito{NEUTRO, luce};
            }
            if (k.tipo == 1) {
                if (std::abs(du) > 0.46f || std::abs(dv) > 0.47f) return {VETRO, 2.0f};
                if (v < 0.24f && scritta_accesa("SPEED", u, v / 0.24f, 0.14f, 0.24f)) return {VETRO, 1.0f};
                if (v >= 0.24f && v < 0.44f && scritta_accesa("LIMIT", u, (v - 0.24f) / 0.20f, 0.14f, 0.16f)) return {VETRO, 1.0f};
                if (v >= 0.44f && scritta_accesa(k.testo, u, (v - 0.44f) / 0.56f, 0.20f, 0.14f)) return {VETRO, 1.0f};
                return {NEUTRO, luce};
            }
            const float rombo = std::abs(du) + std::abs(dv);
            if (rombo > 0.5f) return {0, 0, Esito::vuoto};
            if (rombo > 0.44f && rombo < 0.465f) return {VETRO, 1.0f};
            const float verso = k.tipo == 2 ? -1.0f : 1.0f, asta = std::abs(du + verso * 0.06f), piega = std::abs(du - verso * (0.30f * (0.5f - v) - 0.03f));
            if ((v > 0.48f && v < 0.74f && asta < 0.035f) || (v > 0.30f && v <= 0.48f && piega < 0.045f) || (v > 0.24f && v < 0.36f && std::abs(du - verso * 0.05f) < (v - 0.24f) * 0.9f)) return {VETRO, 1.0f};
            return {PAGLIA, luce + 1.5f};
        }
        default: return {TERRA, 6.0f};
    }
}

void Costa::disegna(Quadro& q, Fascia f, const Camera& c, const Luce& l, const std::vector<const ModelloAuto::Vista*>& a) const {
    const auto ombra = [&](const Frammento& fr) { return suolo(fr, l, c.pos, a); };
    for (const AstaVista& t : aste_viste_) {
        const float rm = std::max({t.r0, t.r1, 0.5f});
        const float ya = std::min(t.y0, t.y1) - rm, yb = std::max(t.y0, t.y1) + rm;
        if (yb < static_cast<float>(f.y0) || ya > static_cast<float>(f.y1)) continue;
        const float dx = t.x1 - t.x0, dy = t.y1 - t.y0, l2 = std::max(1e-6f, dx * dx + dy * dy), lung = std::sqrt(l2);
        const auto prova = [&](int x, int y) {
            const float ex = static_cast<float>(x) + 0.5f - t.x0, ey = static_cast<float>(y) + 0.5f - t.y0, k = std::clamp((ex * dx + ey * dy) / l2, 0.0f, 1.0f);
            const float r = std::max(0.5f, mescola(t.r0, t.r1, k)), lato = (ex * dy - ey * dx) / lung;
            if (std::abs(lato) > r || ex * dx + ey * dy < -r * lung || ex * dx + ey * dy > l2 + r * lung) return;
            q.scrivi(x, y, mescola(t.iz0, t.iz1, k), t.rampa, t.base + 2.0f + 5.0f * (lato / r > 0.2f) - (r > 1.5f && lato / r < -0.55f ? 3.0f : 0.0f), r > 1.6f ? 4 : 0);
        };
        if (std::abs(dy) > std::abs(dx)) {
            for (int y = std::max(f.y0, static_cast<int>(ya)); y < std::min(f.y1, static_cast<int>(yb) + 1); ++y) {
                const float xm = t.x0 + dx * std::clamp((static_cast<float>(y) + 0.5f - t.y0) / dy, 0.0f, 1.0f), am = rm * 1.5f + 1;
                for (int x = std::max(0, static_cast<int>(xm - am)); x < std::min(q.larghezza(), static_cast<int>(xm + am) + 1); ++x) prova(x, y);
            }
        } else {
            for (int x = std::max(0, static_cast<int>(std::min(t.x0, t.x1) - rm)); x < std::min(q.larghezza(), static_cast<int>(std::max(t.x0, t.x1) + rm) + 1); ++x) {
                const float ym = t.y0 + dy * std::clamp((static_cast<float>(x) + 0.5f - t.x0) / (std::abs(dx) < 1e-3f ? 1e-3f : dx), 0.0f, 1.0f), am = rm * 1.5f + 1;
                for (int y = std::max(f.y0, static_cast<int>(ym - am)); y < std::min(f.y1, static_cast<int>(ym + am) + 1); ++y) prova(x, y);
            }
        }
    }
    const V3 sole = c.r.inverso(l.sole);
    for (const FioccoVisto& t : fiocchi_visti_) {
        if (t.sy + t.r < static_cast<float>(f.y0) || t.sy - t.r > static_cast<float>(f.y1)) continue;
        const float ir = 1.0f / std::max(t.r, 0.5f), su = static_cast<float>(t.f->seme % 251u), sv = static_cast<float>(t.f->seme % 173u), m = t.f->r, pixel = m * ir;
        for (int y = std::max(f.y0, static_cast<int>(t.sy - t.r)); y < std::min(f.y1, static_cast<int>(t.sy + t.r) + 1); ++y)
            for (int x = std::max(0, static_cast<int>(t.sx - t.r)); x < std::min(q.larghezza(), static_cast<int>(t.sx + t.r) + 1); ++x) {
                const float a0 = (static_cast<float>(x) + 0.5f - t.sx) * ir, b0 = -(static_cast<float>(y) + 0.5f - t.sy) * ir, r2 = a0 * a0 + b0 * b0;
                if (r2 > 1.0f || t.iz * (1.0f + 0.75f * m * t.iz) <= q.iz(x, y)) continue;   // già coperto
                const float u = su + a0 * m, v = sv + b0 * m, foglia = fine_.grana(u, v, pixel, 0.05f), lobo = fine_.forma(u * 4.0f, v * 4.0f, pixel * 4.0f);
                if (r2 > 0.66f + 0.40f * lobo + 0.18f * foglia && t.r > 1.2f) continue;   // il contorno si sfrangia
                const float nz = std::sqrt(1.0f - r2), nl = a0 * sole.x + b0 * sole.y - nz * sole.z + 0.35f * lobo;
                // tre campiture e i colpi chiari delle foglie in luce
                const float tono = (nl > 0.42f ? 9.6f : nl > 0.02f ? 6.6f : 3.6f) + (foglia > 0.50f && nl > 0.1f ? 3.4f : foglia < -0.55f ? -2.6f : 0.0f);
                q.scrivi(x, y, t.iz * (1.0f + (0.5f * nz + 0.25f * lobo) * m * t.iz), t.f->rampa, tono, 3);
            }
    }
    for (std::size_t i = 0; i < n_viste_; ++i) q.disegna(*viste_[i], f, c.focale, 0, true, ombra);
    q.disegna(vista_cartelli_, f, c.focale, 0, false, ombra);
}

void Costa::sfondo(Quadro& q, Fascia f, const Camera& c, const Luce& l) const {
    const float t = static_cast<float>(tempo_), as = std::atan2(l.sole.y, l.sole.x);
    for (int y = f.y0; y < f.y1; ++y)
        for (int x = 0; x < q.larghezza(); ++x) {
            if (q.iz(x, y) > 0) continue;
            const V3 r = c.raggio(static_cast<float>(x) + 0.5f, static_cast<float>(y) + 0.5f);
            const float piano = std::sqrt(r.x * r.x + r.y * r.y);
            const float az = std::atan2(r.y, r.x);
            if (r.z < -0.0012f * piano) {   // il mare
                const float daz = std::remainder(az - as, 2 * PIG);
                const float k = -c.pos.z / r.z, dist = k * piano;
                const V3 p = c.pos + r * k;
                const float px = k / c.focale, passo = px * std::sqrt(piano / std::max(0.003f, -r.z));
                // onde a trattini orizzontali su due blu; verso il sole diventano bianche
                const float o1 = fine_.forma(p.x * 0.16f + t * 0.5f, p.y * 0.42f + t * 0.25f, passo * 0.30f), o2 = largo_.forma(p.x * 0.035f, p.y * 0.09f + t * 0.03f, passo * 0.06f);
                const float largo = 0.12f + 0.55f * std::min(1.0f, -r.z / piano * 3.0f), scia = std::exp(-daz * daz / (largo * largo)) * l.forza;
                float tono = 7.8f - 2.6f * std::min(1.0f, -r.z / piano * 4.0f) + (o2 > 0.22f ? 1.6f : o2 < -0.30f ? -1.6f : 0.0f);
                const float o3 = fine_.grana(p.x * 0.30f + t * 0.4f, p.y * 1.3f, passo * 1.1f, 0.10f);
                if (0.85f * scia + 0.55f * o1 + 0.50f * o3 > 0.92f) tono = 15.0f;
                else if (o1 > 0.50f - 0.25f * scia) tono = 12.4f;
                else if (o1 < -0.50f) tono -= 2.4f;
                if (-r.z < 0.0030f * piano) tono = 2.0f;   // il filo scuro dell'orizzonte
                q.scrivi(x, y, 1.0f / std::max(1.0f, dist * 0.8f), MARE, tono, 0);
                continue;
            }
            const int cx = std::clamp(static_cast<int>((az + PIG) * (PANO_L / (2 * PIG))), 0, PANO_L - 1), cy = std::clamp(static_cast<int>(std::atan2(r.z, piano) * (PANO_L / (2 * PIG))), 0, PANO_H - 1);
            const auto k = static_cast<std::size_t>(cy) * PANO_L + static_cast<std::size_t>(cx);
            q.scrivi(x, y, 1e-6f, pano_rampa_[k], pano_tono_[k], 0);
        }
}

// Il cielo e i monti lontani non dipendono da dove si è: si dipingono una volta sola, con un punto per pixel della vista d'inseguimento
void Costa::dipingi_cielo(const Luce& l) {
    pano_rampa_.resize(static_cast<std::size_t>(PANO_L) * PANO_H), pano_monte_.assign(pano_rampa_.size(), 0), pano_tono_.resize(pano_rampa_.size());
    const float as = std::atan2(l.sole.y, l.sole.x), es = std::asin(l.sole.z);
    a_fasce(PANO_H, [&](Fascia f) {
        for (int y = f.y0; y < f.y1; ++y)
            for (int x = 0; x < PANO_L; ++x) {
                const float az = (static_cast<float>(x) + 0.5f) * (2 * PIG / PANO_L) - PIG, el = (static_cast<float>(y) + 0.5f) * (2 * PIG / PANO_L);
                const auto k = static_cast<std::size_t>(y) * PANO_L + static_cast<std::size_t>(x);
                const auto [rampa, tono] = cielo(az, el, std::remainder(az - as, 2 * PIG), es);
                pano_rampa_[k] = rampa, pano_tono_[k] = tono, pano_monte_[k] = rampa == NUVOLE;
            }
    });
    dipingi_nuvole(l);
}

std::pair<std::uint8_t, float> Costa::cielo(float az, float el, float daz, float es) const {
    const float gradi = el * 180.0f / PIG;
    // montagne lontane, solo verso terra: due quinte, ognuna con i versanti in luce e in ombra
    const float terra = gradino(0.10f, 0.9f, az + 0.35f) * (1.0f - gradino(2.6f, 3.1f, std::abs(az)));
    const auto quinta = [&](float scala, float da, float base, float alto) {
        const auto h = [&](float a) { return terra * (base + alto * largo_.morbido(a * scala + 300.0f, da) + 0.5f * largo_.morbido(a * scala * 4.5f + 300.0f, da + 49.0f)); };
        const float qui = h(az), pendio = h(az + 0.006f) - qui + 0.25f * largo_.morbido(az * 90.0f, gradi * 5.0f);
        return std::pair{qui, pendio > 0.0f};
    };
    const auto [h1, luce1] = quinta(24.0f, 11.0f, 2.1f, 1.7f);
    if (gradi < h1) return {NUVOLE, h1 - gradi < 0.10f ? 0.0f : luce1 ? 4.2f : 1.6f};
    const auto [h2, luce2] = quinta(13.0f, 31.0f, 3.2f, 2.4f);
    if (gradi < h2) return {NUVOLE, luce2 ? 7.8f : 5.8f};
    const float sole = std::sqrt(daz * daz + (el - es) * (el - es));
    if (sole < 0.032f) return {PAGLIA, 15.0f};
    if (sole < 0.044f) return {PAGLIA, 12.6f};
    return {CIELO, 15.0f - 13.0f * std::pow(std::clamp(gradi / 38.0f, 0.0f, 1.0f), 0.60f)};
}

// Nuvole disegnate: ognuna è un mucchio di sbuffi con la base piatta. Bianche verso il sole, poi grigio chiaro, azzurro sotto
void Costa::dipingi_nuvole(const Luce& l) {
    const float as = std::atan2(l.sole.y, l.sole.x), P = PANO_L / (2 * PIG);
    for (std::uint32_t k = 900u; k < 900u + N_NUVOLE; ++k) {   // una alla volta: dove si sovrappongono conta l'ordine
        const float el0 = (2.2f + 24.0f * sorte(k, 1) * sorte(k, 2) + 3.0f * sorte(k, 9)) * PIG / 180.0f, az0 = (static_cast<float>(k - 900u) + 0.8f * sorte(k, 3)) * (2 * PIG / N_NUVOLE) - PIG;
        const float largo = (0.10f + 0.30f * sorte(k, 4)) * (0.5f + 1.6f * el0), alto = largo * (0.20f + 0.16f * sorte(k, 5));
        const float verso = std::remainder(as - az0, 2 * PIG) > 0 ? 0.55f : -0.55f;
        struct Sbuffo { float x, y, r; };
        std::vector<Sbuffo> sb;
        const int n = 9 + static_cast<int>(9 * sorte(k, 6));
        for (int i = 0; i < n; ++i) {
            const auto ki = static_cast<std::uint32_t>(i);
            const float q = (static_cast<float>(i) + 0.5f) / static_cast<float>(n) * 2 - 1, cupola = 1.0f - q * q;
            const float r = alto * (0.26f + 0.50f * cupola * (0.55f + 0.6f * sorte(k, 20 + ki)));
            sb.push_back({q * largo * 0.86f, r * 0.45f + alto * 0.55f * cupola * sorte(k, 40 + ki), r});
            for (std::uint32_t j = 0; j < 3; ++j) {   // sbuffi più piccoli sull'orlo di quelli grandi
                const float a = PIG * (0.12f + 0.76f * sorte(k + j, 60 + ki)), g = r * (0.30f + 0.28f * sorte(k + j, 90 + ki));
                sb.push_back({sb[sb.size() - 1 - j].x + r * 0.80f * std::cos(a), r * 0.45f + sb[sb.size() - 1 - j].y * 0.5f + r * 0.62f * std::sin(a), g});
            }
        }
        std::sort(sb.begin(), sb.end(), [](const Sbuffo& a, const Sbuffo& b) { return a.y - 0.4f * a.r > b.y - 0.4f * b.r; });   // i più bassi stanno davanti
        const int y0 = std::max(0, static_cast<int>(el0 * P)), y1 = std::min(PANO_H - 1, static_cast<int>((el0 + 2 * alto) * P));
        a_fasce(std::max(0, y1 - y0 + 1), [&](Fascia fa) {
        for (int y = y0 + fa.y0; y < y0 + fa.y1; ++y)
            for (int x = static_cast<int>(-1.3f * largo * P); x <= static_cast<int>(1.3f * largo * P); ++x) {
                const float px = static_cast<float>(x) / P, py = static_cast<float>(y) / P - el0;
                float cima = -1, nx = 0, ny = 0;
                for (const Sbuffo& q : sb) {
                    const float dx = (px - q.x) / q.r, dy = (py - q.y) / q.r, r2 = dx * dx + dy * dy;
                    if (r2 < 1) cima = 1, nx = dx, ny = dy;   // si dipinge da dietro in avanti: gli orli restano tondi
                }
                if (cima < 0 || py < alto * (0.05f + 0.05f * fine_.morbido(px * 60.0f, static_cast<float>(k)))) continue;
                const int xx = ((static_cast<int>((az0 + PIG) * P) + x) % PANO_L + PANO_L) % PANO_L;
                const auto i = static_cast<std::size_t>(y) * PANO_L + static_cast<std::size_t>(xx);
                if (pano_rampa_[i] != CIELO && (pano_rampa_[i] != NUVOLE || pano_monte_[i])) continue;   // dietro ai monti
                const float nl = 0.75f * ny + verso * nx, fondo = py / alto;
                pano_rampa_[i] = NUVOLE, pano_tono_[i] = std::min(15.0f, (nl > -0.12f ? 15.0f : nl > -0.52f ? 13.0f : 11.0f) - (fondo < 0.34f ? 5.0f * (0.34f - fondo) / 0.34f : 0.0f));
            }
        });
    }
}

}  // namespace octane
