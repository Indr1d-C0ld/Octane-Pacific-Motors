#include "grafica/modello_auto.hpp"

#include <numbers>

#include "grafica/scritte.hpp"

namespace octane {

namespace {

constexpr float PIG = std::numbers::pi_v<float>;
// Materiali della maglia: sotto MATERIA le quattro pelli della scocca, sopra i pezzi con la loro materia
enum Pelle : std::uint8_t { FIANCO, DORSO, FRONTE, RETRO, MATERIA };

// Quanto pesa la tangente comune a due tratti: proporzionale al tratto in esame
float lunghezza_media(V3 qui, V3 altro) {
    const float a = lunghezza(qui), b = lunghezza(altro);
    return a + b > 1e-6f ? a / (a + b) : 0.5f;
}

float distanza_segmento(Punto2 p, Punto2 a, Punto2 b) {
    const float dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
    const float t = l2 > 0 ? std::clamp(((p.x - a.x) * dx + (p.y - a.y) * dy) / l2, 0.0f, 1.0f) : 0.0f;
    return std::hypot(p.x - a.x - dx * t, p.y - a.y - dy * t);
}

}  // namespace

float Segno::distanza(Punto2 p) const {
    if (forma == cerchio) return std::hypot(p.x - punti[0].x, p.y - punti[0].y) - misura;
    float d = 1e9f;
    bool dentro = false;
    const std::size_t n = punti.size();
    if (forma == linea) {
        for (std::size_t i = 0; i + 1 < n; ++i) d = std::min(d, distanza_segmento(p, punti[i], punti[i + 1]));
        return d - misura * 0.5f;
    }
    for (std::size_t i = 0, j = n - 1; i < n; j = i++) {
        d = std::min(d, distanza_segmento(p, punti[j], punti[i]));
        if ((punti[i].y > p.y) != (punti[j].y > p.y) && p.x < (punti[j].x - punti[i].x) * (p.y - punti[i].y) / (punti[j].y - punti[i].y) + punti[i].x) dentro = !dentro;
    }
    return dentro ? -d : d;
}

// Interpolazione cubica monotona in x: niente gobbe che nessuno ha chiesto
V3 ModelloAuto::Linea::in(float x) const {
    const std::size_t n = punti.size();
    if (x <= punti.front().x) return punti.front();
    if (x >= punti.back().x) return punti.back();
    std::size_t i = 0;
    while (i + 2 < n && x > punti[i + 1].x) ++i;
    const float h = punti[i + 1].x - punti[i].x, t = (x - punti[i].x) / h;
    const auto valore = [&](auto campo) {
        const auto pend = [&](std::size_t k) { return (campo(punti[k + 1]) - campo(punti[k])) / (punti[k + 1].x - punti[k].x); };
        const auto tangente = [&](std::size_t k, bool da_destra) {
            if (k == 0) return pend(0);
            if (k == n - 1) return pend(n - 2);
            if (angolo[k]) return da_destra ? pend(k) : pend(k - 1);
            const float a = pend(k - 1), b = pend(k);
            if (a * b <= 0) return 0.0f;
            const float ha = punti[k].x - punti[k - 1].x, hb = punti[k + 1].x - punti[k].x;
            return (ha + hb) * 3.0f / ((2 * hb + ha) / a + (hb + 2 * ha) / b);
        };
        const float p0 = campo(punti[i]), p1 = campo(punti[i + 1]), m0 = tangente(i, true) * h, m1 = tangente(i + 1, false) * h;
        const float t2 = t * t, t3 = t2 * t;
        return (2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + t) * m0 + (3 * t2 - 2 * t3) * p1 + (t3 - t2) * m1;
    };
    return {x, valore([](V3 p) { return p.y; }), valore([](V3 p) { return p.z; })};
}

void ModelloAuto::tessi() {
    constexpr int NX = 112, NT = 5;
    const std::size_t nl = linee_.size(), ns = nl - 1;
    float xa = 1e9f, xb = -1e9f, zt = 0, yt = 0;
    for (const auto& l : linee_) {
        xa = std::min(xa, l.punti.front().x), xb = std::max(xb, l.punti.back().x);
        for (const V3& p : l.punti) zt = std::max(zt, p.z), yt = std::max(yt, p.y);
    }
    lunghezza = xb - xa, altezza = zt, larghezza = 2 * yt;
    std::vector<float> stazioni;   // uniformi, più quelle dove una linea fa angolo
    for (int i = 0; i <= NX; ++i) stazioni.push_back(mescola(xa, xb, static_cast<float>(i) / NX));
    for (const auto& l : linee_)
        for (std::size_t i = 0; i < l.punti.size(); ++i)
            if (l.angolo[i] || i == 0 || i + 1 == l.punti.size()) stazioni.push_back(l.punti[i].x);
    std::sort(stazioni.begin(), stazioni.end());
    stazioni.erase(std::unique(stazioni.begin(), stazioni.end(), [](float a, float b) { return b - a < 0.004f; }), stazioni.end());
    const std::size_t nx = stazioni.size();

    // Un punto della sezione: fra due linee, cubica di Hermite; negli spigoli la tangente è quella del proprio lato
    const auto sezione = [&](float x, std::size_t s, float t) {
        const auto P = [&](std::size_t k) { return linee_[k].in(x); };
        const V3 p0 = P(s), p1 = P(s + 1), d = p1 - p0;
        V3 m0 = d, m1 = d;
        if (s > 0 && !linee_[s].spigolo) m0 = (p1 - P(s - 1)) * (lunghezza_media(d, p0 - P(s - 1)));
        if (s + 2 < nl && !linee_[s + 1].spigolo) m1 = (P(s + 2) - p0) * (lunghezza_media(d, P(s + 2) - p1));
        if (s + 2 == nl) m1 = {0, d.y * 1.15f, 0};   // sul colmo la lamiera passa piana
        const float t2 = t * t, t3 = t2 * t;
        return p0 * (2 * t3 - 3 * t2 + 1) + m0 * (t3 - 2 * t2 + t) + p1 * (3 * t2 - 2 * t3) + m1 * (t3 - t2);
    };
    const auto cassa = [](V3 p, float lato) { return V3{-p.x, p.y * lato, p.z}; };   // x del modello: indietro dall'asse anteriore

    for (const float lato : {1.0f, -1.0f}) {
        const std::size_t base = scocca_.vertici.size();
        const auto ind = [&](std::size_t s, std::size_t i, int j) { return static_cast<std::uint32_t>(base + (s * nx + i) * (NT + 1) + static_cast<std::size_t>(j)); };
        for (std::size_t s = 0; s < ns; ++s)
            for (std::size_t i = 0; i < nx; ++i)
                for (int j = 0; j <= NT; ++j) {
                    const V3 p = cassa(sezione(stazioni[i], s, static_cast<float>(j) / NT), lato);
                    scocca_.vertici.push_back({p, {}, -p.x, static_cast<float>(s) + static_cast<float>(j) / NT});
                }
        // dalla gronda in su la lamiera si legge dall'alto, sotto di fianco
        for (std::size_t s = 0; s < ns; ++s) {
            const std::uint8_t pelle = s + 1 == ns ? DORSO : FIANCO;
            for (std::size_t i = 0; i + 1 < nx; ++i)
                for (int j = 0; j < NT; ++j) {
                    std::uint32_t a = ind(s, i, j), b = ind(s, i + 1, j), c = ind(s, i + 1, j + 1), d = ind(s, i, j + 1);
                    if (lato > 0) std::swap(b, d);
                    for (const Faccia& f : {Faccia{a, d, c, pelle}, Faccia{a, c, b, pelle}}) {
                        auto &va = scocca_.vertici[f.a], &vb = scocca_.vertici[f.b], &vc = scocca_.vertici[f.c];
                        const V3 n = vettore(vb.p - va.p, vc.p - va.p);
                        if (punto(n, n) < 1e-14f) continue;
                        va.n = va.n + n, vb.n = vb.n + n, vc.n = vc.n + n;
                        scocca_.facce.push_back(f);
                    }
                }
        }
        for (std::size_t s = 0; s + 1 < ns; ++s)
            if (!linee_[s + 1].spigolo)
                for (std::size_t i = 0; i < nx; ++i) {
                    auto &a = scocca_.vertici[ind(s, i, NT)], &b = scocca_.vertici[ind(s + 1, i, 0)];
                    a.n = b.n = a.n + b.n;
                }
        for (std::size_t i = 0; i < nx; ++i) scocca_.vertici[ind(ns - 1, i, NT)].n.y = 0;
    }
    // Frontale e coda: fra il lato sinistro e il destro, con la loro bombatura
    for (const bool davanti : {true, false}) {
        constexpr int NY = 16;
        const float x = davanti ? xa : xb;
        std::vector<V3> riga;
        for (std::size_t s = 0; s < ns; ++s)
            for (int j = s == 0 ? 0 : 1; j <= NT; ++j) riga.push_back(sezione(x, s, static_cast<float>(j) / NT));
        const auto sporge = [&](V3 p, float q) {
            const float ampio = std::min(1.0f, p.y / 0.5f);   // sul colmo la bombatura si annulla: lì c'è già il punto più sporgente
            return V3{-p.x + (davanti ? muso_ : -coda_) * (1.0f - q * q) * ampio, p.y * q, p.z};
        };
        const auto rete = [&](std::size_t base, std::size_t righe, std::size_t colonne) {
            for (std::size_t i = 0; i + 1 < righe; ++i)
                for (std::size_t k = 0; k + 1 < colonne; ++k) {
                    const auto a = static_cast<std::uint32_t>(base + i * colonne + k), b = a + 1, c = static_cast<std::uint32_t>(b + colonne), d = static_cast<std::uint32_t>(a + colonne);
                    for (Faccia f : {Faccia{a, d, c, davanti ? FRONTE : RETRO}, Faccia{a, c, b, davanti ? FRONTE : RETRO}}) {
                        if (!davanti) std::swap(f.b, f.c);
                        auto &va = scocca_.vertici[f.a], &vb = scocca_.vertici[f.b], &vc = scocca_.vertici[f.c];
                        const V3 n = vettore(vb.p - va.p, vc.p - va.p);
                        if (punto(n, n) < 1e-14f) continue;
                        va.n = va.n + n, vb.n = vb.n + n, vc.n = vc.n + n;
                        scocca_.facce.push_back(f);
                    }
                }
        };
        // Le pinne: se dopo la cresta la sezione scende verso il centro, sopra quel fondo la parete non va da un lato all'altro. Ogni pinna si chiude da sola
        std::size_t cresta = 0, valle = 0;
        for (std::size_t i = 1; i < riga.size(); ++i) {
            if (valle == 0 && riga[i].z >= riga[cresta].z) cresta = i;
            else if (riga[i].z < riga[valle ? valle : cresta].z) valle = i;
        }
        if (valle && riga[cresta].z - riga[valle].z > 0.04f) {
            const auto a_quota = [&](std::size_t da, std::size_t a, float z) {   // il punto della sezione a una certa altezza, fra due indici
                const bool sale = riga[a].z > riga[da].z;
                std::size_t i = da;
                while (i + 1 < a && (sale ? riga[i + 1].z < z : riga[i + 1].z > z)) ++i;
                const float h = riga[i + 1].z - riga[i].z, k = std::abs(h) < 1e-5f ? 0.0f : std::clamp((z - riga[i].z) / h, 0.0f, 1.0f);
                return riga[i] + (riga[i + 1] - riga[i]) * k;
            };
            const float fondo = riga[valle].z;
            std::vector<V3> sotto;
            for (std::size_t i = 0; i < cresta && riga[i].z < fondo; ++i) sotto.push_back(riga[i]);
            sotto.push_back(a_quota(0, cresta, fondo));
            constexpr int PIANI = 8;
            for (const float lato : {1.0f, -1.0f}) {
                const std::size_t base = scocca_.vertici.size();
                for (int i = 0; i <= PIANI; ++i) {
                    const float z = mescola(fondo, riga[cresta].z, static_cast<float>(i) / PIANI);
                    const V3 fuori = a_quota(0, cresta, z), dentro = a_quota(cresta, valle, z);
                    for (const V3& p : {lato > 0 ? fuori : dentro, lato > 0 ? dentro : fuori}) scocca_.vertici.push_back({{-p.x, p.y * lato, p.z}, {}, 0, 0});
                }
                rete(base, PIANI + 1, 2);
            }
            sotto.insert(sotto.end(), riga.begin() + static_cast<std::ptrdiff_t>(valle), riga.end());
            riga = std::move(sotto);
        }
        const std::size_t base = scocca_.vertici.size();
        for (const V3& p : riga)
            for (int k = 0; k <= NY; ++k) scocca_.vertici.push_back({sporge(p, 1.0f - 2.0f * static_cast<float>(k) / NY), {}, 0, 0});
        rete(base, riga.size(), NY + 1);
    }
}

void ModelloAuto::tubo(Maglia& m, const std::vector<V3>& asse, float alto, float largo, Materia mat, bool chiuso, bool uovo) const {
    constexpr int NG = 14, SUDD = 4;
    std::vector<V3> c;   // il percorso, ammorbidito
    const std::size_t n = asse.size();
    for (std::size_t i = 0; i + 1 < n; ++i) {
        const V3 p0 = asse[i > 0 ? i - 1 : i], p1 = asse[i], p2 = asse[i + 1], p3 = asse[i + 2 < n ? i + 2 : i + 1];
        for (int k = 0; k < SUDD; ++k) {
            const float t = static_cast<float>(k) / SUDD, t2 = t * t, t3 = t2 * t;
            c.push_back((p1 * 2.0f + (p2 - p0) * t + (p0 * 2.0f - p1 * 5.0f + p2 * 4.0f - p3) * t2 + (p1 * 3.0f - p0 - p2 * 3.0f + p3) * t3) * 0.5f);
        }
    }
    c.push_back(asse.back());
    const auto base = static_cast<std::uint32_t>(m.vertici.size());
    V3 lato_prima{};
    for (std::size_t i = 0; i < c.size(); ++i) {
        const V3 dir = unita(c[i + 1 < c.size() ? i + 1 : i] - c[i > 0 ? i - 1 : i]);
        V3 lato = std::abs(dir.z) > 0.96f ? unita(V3{1, 0, 0} - dir * dir.x) : unita(vettore(dir, {0, 0, 1}));
        if (punto(lato, lato_prima) < 0) lato = -lato;   // la sezione non si ribalta quando il percorso passa per la verticale
        lato_prima = lato;
        const V3 su = vettore(lato, dir);
        const float t = 2.0f * static_cast<float>(i) / static_cast<float>(c.size() - 1) - 1.0f;
        const float punta = uovo ? std::sqrt(std::max(0.02f, 1.0f - t * t)) : !chiuso && (i == 0 || i + 1 == c.size()) ? 0.35f : 1.0f;
        for (int k = 0; k < NG; ++k) {
            const float a = 2 * PIG * static_cast<float>(k) / NG, ca = std::cos(a), sa = std::sin(a);
            m.vertici.push_back({c[i] + lato * (ca * largo * punta) + su * (sa * alto * punta), unita(lato * (ca / largo) + su * (sa / alto) + dir * (uovo ? 1.3f * t / std::max(alto, largo) : 0.0f)), 0, 0});
        }
    }
    const auto mm = static_cast<std::uint8_t>(MATERIA + static_cast<int>(mat));
    for (std::uint32_t i = 0; i + 1 < c.size(); ++i)
        for (std::uint32_t k = 0; k < NG; ++k) {
            const std::uint32_t a = base + i * NG + k, b = base + i * NG + (k + 1) % NG;
            m.facce.push_back({a, b + NG, b, mm}), m.facce.push_back({a, a + NG, b + NG, mm});
        }
    for (std::uint32_t k = 1; k + 1 < NG; ++k) {
        const std::uint32_t z = base + static_cast<std::uint32_t>(c.size() - 1) * NG;
        m.facce.push_back({base, base + k, base + k + 1, mm}), m.facce.push_back({z, z + k + 1, z + k, mm});
    }
}

void ModelloAuto::scatola(Maglia& m, V3 centro, V3 mezzi, float smusso, Materia mat) const {
    // Un cubo suddiviso i cui angoli si arrotondano: la normale guida la luce, la forma resta compatta
    constexpr int N = 4;
    const auto mm = static_cast<std::uint8_t>(MATERIA + static_cast<int>(mat));
    for (int asse = 0; asse < 3; ++asse)
        for (const float segno : {1.0f, -1.0f}) {
            const auto base = static_cast<std::uint32_t>(m.vertici.size());
            for (int i = 0; i <= N; ++i)
                for (int j = 0; j <= N; ++j) {
                    const float u = 2.0f * static_cast<float>(i) / N - 1.0f, v = 2.0f * static_cast<float>(j) / N - 1.0f;
                    const V3 q = asse == 0 ? V3{segno, u, v} : asse == 1 ? V3{v, segno, u} : V3{u, v, segno};
                    const V3 p{q.x * mezzi.x, q.y * mezzi.y, q.z * mezzi.z};
                    const V3 nocciolo{std::clamp(p.x, -mezzi.x + smusso, mezzi.x - smusso), std::clamp(p.y, -mezzi.y + smusso, mezzi.y - smusso),
                                      std::clamp(p.z, -mezzi.z + smusso, mezzi.z - smusso)};
                    const V3 n = unita(p - nocciolo);
                    m.vertici.push_back({centro + nocciolo + n * smusso, n, u, v});
                }
            for (std::uint32_t i = 0; i < N; ++i)
                for (std::uint32_t j = 0; j < N; ++j) {
                    const std::uint32_t a = base + i * (N + 1) + j, b = a + N + 1;
                    if (segno > 0) m.facce.push_back({a, b, b + 1, mm}), m.facce.push_back({a, b + 1, a + 1, mm});
                    else m.facce.push_back({a, b + 1, b, mm}), m.facce.push_back({a, a + 1, b + 1, mm});
                }
        }
}

void ModelloAuto::arreda(bool guida) {
    // Misure prese dalla sagoma: il pavimento, i sedili e chi guida stanno dove li mette la linea del tetto
    const Linea &colmo = linee_.back(), &cintura = linee_[linee_.size() - 3];
    float picco = 0, parabrezza = 1.1f;
    for (const V3& p : colmo.punti) picco = std::max(picco, p.z);
    for (std::size_t i = 0; i < colmo.punti.size(); ++i)
        if (colmo.angolo[i]) base_parabrezza_ = parabrezza, parabrezza = colmo.punti[i].x;   // gli ultimi due spigoli del colmo sono base e testa del parabrezza
    const float pavimento = linee_.front().in(passo * 0.5f).z;
    const float piano = seduta.value_or(std::min(picco - 0.93f, pavimento + 0.32f)), xs = parabrezza + 0.55f, yb = cintura.in(xs).y;
    occhio_ = {-(parabrezza + 0.40f), std::min(0.37f, yb - 0.33f), picco - 0.21f};
    float fondo_sedili = xs + 0.98f;                          // il divano posteriore sta dove il tetto è ancora alto
    while (fondo_sedili > xs + 0.4f && colmo.in(fondo_sedili + 0.12f).z < piano + 0.50f) fondo_sedili -= 0.05f;
    const auto B = [&](float x, float y, float z, float mx, float my, float mz, float s, Materia mat) { scatola(interni_, {-x, y, z}, {mx, my, mz}, s, mat); };
    // telaio, vano motore e coda: chiudono la luce sotto. Restano dentro la sagoma, larga o stretta che sia
    const Linea& fianco = linee_[1];
    const float davanti = linee_.front().punti.front().x + 0.08f, dietro = linee_.front().punti.back().x - 0.08f, terra = pavimento;
    const auto cuneo = [&](float a, float b, float tetto) {   // dal pavimento a `tetto`, se la fiancata lì è abbastanza alta
        a = std::max(a, davanti), b = std::min(b, dietro);
        if (b - a < 0.08f) return;
        const float sotto = std::max({linee_.front().in(a).z, linee_.front().in(b).z, terra}) + 0.02f, sopra = std::min({tetto, linee_[2].in(a).z - 0.03f, linee_[2].in(b).z - 0.03f});
        if (sopra - sotto < 0.04f) return;
        const float su = (sopra + sotto) * 0.5f, alto = (sopra - sotto) * 0.5f;
        const float y = std::min({0.50f, fianco.in(a).y, fianco.in(b).y, fianco.in((a + b) * 0.5f).y}) - 0.05f;
        B((a + b) * 0.5f, 0, su, (b - a) * 0.5f, y, alto, 0.015f, Materia::nero);
    };
    cuneo(davanti, -0.45f, terra + 0.5f), cuneo(-0.45f, 0.45f, terra + 0.5f), cuneo(0.45f, parabrezza - 0.35f, terra + 0.5f), cuneo(parabrezza - 0.35f, passo - 0.45f, terra + 0.2f), cuneo(passo - 0.45f, dietro, cassone ? cassone->fondo - 0.05f : terra + 0.4f);
    B(parabrezza - 0.22f, 0, cintura.in(parabrezza - 0.22f).z - 0.09f, 0.12f, cintura.in(parabrezza - 0.34f).y - 0.05f, 0.07f, 0.04f, Materia::pelle);   // plancia
    for (const float y : {0.36f, -0.36f}) {
        B(xs - 0.12f, y, piano - 0.02f, 0.26f, 0.25f, 0.09f, 0.06f, Materia::pelle);
        B(xs + 0.17f, y, piano + 0.27f, 0.07f, 0.24f, 0.28f, 0.06f, Materia::pelle);
    }
    if (panche) for (const float x : *panche) {
        const float largo = std::min(yb, cintura.in(x).y) - 0.12f;
        B(x - 0.24f, 0, piano - 0.02f, 0.24f, largo, 0.09f, 0.06f, Materia::pelle), B(x, 0, piano + 0.22f, 0.07f, largo, 0.28f, 0.06f, Materia::pelle);
    }
    else if (!cassone) B(fondo_sedili, 0, piano + 0.16f, 0.08f, std::min(yb, cintura.in(fondo_sedili).y) - 0.12f, 0.24f, 0.06f, Materia::pelle);
    if (cassone) {   // il pianale di assi con le stecche di ferro in mezzo, e le quattro sponde viste da dentro
        const auto& k = *cassone;
        const float centro = (k.da + k.a) * 0.5f, mezzo = (k.a - k.da) * 0.5f, orlo = cintura.in(centro).z - 0.02f, su = (orlo + k.fondo) * 0.5f, alto = (orlo - k.fondo) * 0.5f;
        constexpr int ASSI = 8;
        const float asse = 2 * k.largo / ASSI;
        B(centro, 0, k.fondo - 0.03f, mezzo, k.largo, 0.015f, 0.005f, Materia::nero);
        for (int i = 0; i < ASSI; ++i) B(centro, -k.largo + asse * (static_cast<float>(i) + 0.5f), k.fondo - 0.008f, mezzo, asse * 0.41f, 0.010f, 0.004f, Materia::legno);
        for (const float s : {1.0f, -1.0f}) B(centro, s * (k.largo + 0.012f), su, mezzo, 0.012f, alto, 0.004f, Materia::vernice);
        B(k.da - 0.012f, 0, su, 0.012f, k.largo, alto, 0.004f, Materia::vernice), B(k.a + 0.012f, 0, su, 0.012f, k.largo, alto, 0.004f, Materia::vernice);
    }
    // chi guida: busto, spalle, testa, braccia al volante
    if (guida) {
        B(xs + 0.02f, 0.36f, piano + 0.30f, 0.11f, 0.19f, 0.24f, 0.09f, Materia::stoffa);
        B(xs + 0.00f, 0.36f, piano + 0.60f, 0.035f, 0.05f, 0.05f, 0.03f, Materia::incarnato);
        B(xs - 0.02f, 0.36f, piano + 0.71f, 0.10f, 0.078f, 0.115f, 0.075f, Materia::incarnato);
        B(xs + 0.015f, 0.36f, piano + 0.755f, 0.105f, 0.086f, 0.085f, 0.08f, Materia::legno);
    }
    const float xv = xs - 0.52f, zv = piano + 0.33f;
    for (const float s : {1.0f, -1.0f}) if (guida) tubo(interni_, {{-xs, 0.36f + s * 0.2f, piano + 0.44f}, {-(xs - 0.22f), 0.36f + s * 0.25f, piano + 0.22f}, {-xv, 0.36f + s * 0.15f, zv + 0.06f}}, 0.04f, 0.04f, Materia::stoffa, false);
    std::vector<V3> corona;
    for (int i = 0; i <= 12; ++i) {
        const float a = 2 * PIG * static_cast<float>(i) / 12;
        corona.push_back({-xv - 0.08f * std::sin(a), 0.36f + 0.19f * std::cos(a), zv + 0.17f * std::sin(a)});
    }
    tubo(interni_, corona, 0.011f, 0.011f, Materia::nero, true);
}

namespace {
void tornisci(Maglia& m, const Stile_ruota& s) {
    // Profilo tornito: raggio e y verso l'esterno dell'auto
    const float R = s.raggio, L = s.larghezza * 0.5f, C = s.cerchio;
    const std::vector<Punto2> prof{{0.0f, -L * 0.2f}, {C, -L * 0.9f}, {mescola(C, R, 0.55f), -L * 1.04f}, {R * 0.972f, -L * 0.86f}, {R, -L * 0.62f}, {R, L * 0.62f}, {R * 0.972f, L * 0.86f},
                                   {mescola(C, R, 0.55f), L * 1.04f}, {C * 1.04f, L * 0.90f}, {C, L * 0.80f}, {C * 0.93f, L * 0.72f}, {C * 0.70f, L * 0.66f}, {C * 0.45f, L * 0.80f},
                                   {s.coppa, L * 0.86f}, {s.coppa * 0.8f, L * 1.02f}, {0.0f, L * 1.10f}};
    constexpr int N = 40;
    for (std::size_t i = 0; i + 1 < prof.size(); ++i) {
        const auto base = static_cast<std::uint32_t>(m.vertici.size());
        const Punto2 a = prof[i], b = prof[i + 1];
        const V3 np = unita({b.y - a.y, -(b.x - a.x), 0});   // normale nel piano raggio-y: radiale e laterale
        const auto normale = [&](std::size_t k, V3 qui) {    // spigoli vivi solo dove il profilo gira molto
            if (k == 0 || k + 1 >= prof.size()) return qui;
            const V3 pr = unita({prof[k].y - prof[k - 1].y, -(prof[k].x - prof[k - 1].x), 0}), po = unita({prof[k + 1].y - prof[k].y, -(prof[k + 1].x - prof[k].x), 0});
            return punto(pr, po) > 0.55f ? unita(pr + po) : qui;
        };
        const V3 n0 = normale(i, np), n1 = normale(i + 1, np);
        for (int k = 0; k <= N; ++k) {
            const float t = 2 * PIG * static_cast<float>(k) / N, ct = std::cos(t), st = std::sin(t);
            m.vertici.push_back({{a.x * ct, a.y, a.x * st}, {n0.x * ct, n0.y, n0.x * st}, 0, 0});
            m.vertici.push_back({{b.x * ct, b.y, b.x * st}, {n1.x * ct, n1.y, n1.x * st}, 0, 0});
        }
        for (std::uint32_t k = 0; k < N; ++k) {
            const std::uint32_t q = base + 2 * k;
            m.facce.push_back({q, q + 1, q + 3, 0}), m.facce.push_back({q, q + 3, q + 2, 0});
        }
    }
}
}  // namespace

void ModelloAuto::maglia_ruote() { tornisci(ruote_[0], ruota), tornisci(ruote_[1], ruota.posteriore()); }

ModelloAuto ModelloAuto::con_ruota(std::size_t disegno) const {
    ModelloAuto m = *this;
    if (disegno == 0) return m;
    m.ruota = altre_ruote.at(disegno - 1), m.ruote_ = {};
    m.maglia_ruote();
    return m;
}

ModelloAuto::Ingombro ModelloAuto::ingombro() const {
    float x0 = 1e9f, x1 = -1e9f, y = 0.5f * std::max(carreggiata[0] + ruota.larghezza, carreggiata[1] + ruota.posteriore().larghezza);
    for (const Vertice& v : scocca_.vertici) x0 = std::min(x0, v.p.x), x1 = std::max(x1, v.p.x), y = std::max(y, -v.p.y);
    return {x1 - x0, 2 * y, 0.5f * (x0 + x1)};
}

AspettoAuto ModelloAuto::fermo(const Posa& terra) const {
    AspettoAuto a;
    a.cassa = terra;
    for (int i = 0; i < 4; ++i) {
        const float lato = i % 2 == 0 ? 1.0f : -1.0f, x = i < 2 ? 0.0f : -passo, c = carreggiata[static_cast<std::size_t>(i / 2)] * 0.5f;
        a.ruote[static_cast<std::size_t>(i)] = terra * Posa{lato > 0 ? Giro{} : giro_z(PIG), {x, lato * c, i < 2 ? ruota.raggio : ruota.posteriore().raggio}};
    }
    return a;
}

void ModelloAuto::prepara(Vista& v, const AspettoAuto& a, const Camera& c, const Luce& l) const {
    v.aspetto = a;
    v.scocca.prepara(scocca_, a.cassa, c), v.interni.prepara(interni_, a.cassa, c);
    for (std::size_t i = 0; i < 4; ++i) v.ruote[i].prepara(ruote_[i / 2], a.ruote[i], c);
    v.occhio = a.cassa.r.inverso(c.pos - a.cassa.t), v.sole = a.cassa.r.inverso(l.sole), v.su = a.cassa.r.inverso({0, 0, 1});
    // L'ombra: ogni faccia proiettata a terra lungo il sole, in una maschera attorno all'auto
    v.ombra.assign(static_cast<std::size_t>(LATO_OMBRA) * LATO_OMBRA, 0);
    v.inversa_ombra = {{}, a.cassa * V3{-passo * 0.5f, 0, 0}};
    constexpr float K = LATO_OMBRA / CAMPO_OMBRA;
    const auto a_terra = [&](V3 p) {
        const V3 d = p - v.inversa_ombra.t;
        const float t = std::max(d.z, 0.0f) / std::max(l.sole.z, 0.15f);
        return Punto2{(d.x - l.sole.x * t) * K + LATO_OMBRA * 0.5f, (d.y - l.sole.y * t) * K + LATO_OMBRA * 0.5f};
    };
    const auto stendi = [&](const Maglia& m, const Posa& p, std::size_t salta) {
        for (std::size_t i = 0; i < m.facce.size(); i += salta) {
            const Punto2 q[3] = {a_terra(p * m.vertici[m.facce[i].a].p), a_terra(p * m.vertici[m.facce[i].b].p), a_terra(p * m.vertici[m.facce[i].c].p)};
            const int y0 = std::max(0, static_cast<int>(std::floor(std::min({q[0].y, q[1].y, q[2].y})))), y1 = std::min(LATO_OMBRA - 1, static_cast<int>(std::max({q[0].y, q[1].y, q[2].y})));
            for (int y = y0; y <= y1; ++y) {
                float sx = 1e9f, dx = -1e9f;
                for (int k = 0; k < 3; ++k) {   // copertura prudente della riga: niente buchi fra triangoli più piccoli di una cella
                    const Punto2 u = q[k], w = q[(k + 1) % 3];
                    for (const float yy : {static_cast<float>(y), static_cast<float>(y) + 1.0f})
                        if ((u.y <= yy) != (w.y <= yy)) { const float x = u.x + (w.x - u.x) * (yy - u.y) / (w.y - u.y); sx = std::min(sx, x), dx = std::max(dx, x); }
                    if (u.y >= static_cast<float>(y) && u.y < static_cast<float>(y) + 1.0f) sx = std::min(sx, u.x), dx = std::max(dx, u.x);
                }
                for (int x = std::max(0, static_cast<int>(sx)); x <= std::min(LATO_OMBRA - 1, static_cast<int>(dx)); ++x) v.ombra[static_cast<std::size_t>(y) * LATO_OMBRA + static_cast<std::size_t>(x)] = 1;
            }
        }
    };
    stendi(scocca_, a.cassa, 1);
    for (std::size_t i = 0; i < 4; ++i) stendi(ruote_[i / 2], a.ruote[i], 1);
}

float ModelloAuto::ombra_al_suolo(const Vista& v, V3 p) {
    const V3 d = p - v.inversa_ombra.t;
    constexpr float K = LATO_OMBRA / CAMPO_OMBRA;
    const float fx = d.x * K + LATO_OMBRA * 0.5f - 0.5f, fy = d.y * K + LATO_OMBRA * 0.5f - 0.5f;
    const int x = static_cast<int>(std::floor(fx)), y = static_cast<int>(std::floor(fy));
    if (x < 0 || y < 0 || x + 1 >= LATO_OMBRA || y + 1 >= LATO_OMBRA) return 0.0f;
    const auto o = [&](int xx, int yy) { return static_cast<float>(v.ombra[static_cast<std::size_t>(yy) * LATO_OMBRA + static_cast<std::size_t>(xx)]); };
    const float tx = fx - static_cast<float>(x), ty = fy - static_cast<float>(y);
    return gradino(0.35f, 0.65f, mescola(mescola(o(x, y), o(x + 1, y), tx), mescola(o(x, y + 1), o(x + 1, y + 1), tx), ty));
}

void ModelloAuto::disegna_scocca(Quadro& q, Fascia f, const Vista& v, const Camera& c, const Luce& l, std::uint8_t oggetto) const {
    q.disegna(v.scocca, f, c.focale, oggetto, true, [&](const Frammento& fr) { return lamiera(fr, v, l); });
    if (!v.dall_interno) q.disegna(v.interni, f, c.focale, oggetto, false, [&](const Frammento& fr) {
        return materiale(static_cast<Materia>(fr.materiale - MATERIA), unita(fr.n), unita(v.occhio - fr.p), v, l, 0.25f);
    });
}

void ModelloAuto::disegna_ruote(Quadro& q, Fascia f, const Vista& v, const Camera& c, const Luce& l, std::uint8_t oggetto) const {
    for (int i = 0; i < (v.dall_interno ? 2 : 4); ++i) {
        const Posa& p = v.aspetto.ruote[static_cast<std::size_t>(i)];
        const V3 occhio = p.r.inverso(c.pos - p.t), sole = p.r.inverso(l.sole), su = p.r.inverso({0, 0, 1});
        q.disegna(v.ruote[static_cast<std::size_t>(i)], f, c.focale, oggetto, false, [&](const Frammento& fr) { return gomma(fr, v, l, i, occhio, sole, su); });
    }
}

// I materiali come li disegnavano nel 1989: una tinta piena, la spalla che riflette il cielo in grigio, il fondo che scende nel nero a scacchiera,
// le cromature a bande nette. Il tono resta un numero con la virgola: è il tratto a farne campiture.
Esito ModelloAuto::materiale(Materia m, V3 n, V3 vista, const Vista& v, const Luce& l, float diretta) {
    const float su = punto(n, v.su), nv = std::max(0.0f, punto(n, vista)), nl = std::max(0.0f, punto(n, v.sole)) * l.forza * diretta, cielo = 0.5f + 0.5f * su;
    const V3 r = n * (2 * nv) - vista;
    const float rz = punto(r, v.su), rs = std::max(0.0f, punto(r, v.sole)), lampo = quarta(quarta(rs)) * diretta, luce = 0.30f + 0.26f * cielo + 0.50f * nl;
    switch (m) {
        case Materia::vernice:
        case Materia::vernice2:
        case Materia::livrea:
        case Materia::fianchi:
        case Materia::piega:
        case Materia::fuga: {
            const std::uint8_t tinta = m == Materia::vernice2 ? v.aspetto.vernice2 : m == Materia::livrea ? zona::LIVREA : m == Materia::fianchi ? zona::FIANCHI : v.aspetto.vernice;
            // la spalla prende la luce del tramonto, il fianco resta pieno, il tetto un tono sopra, il sottoscocca va in ombra
            float t = su > 0.70f ? 8.6f : su > 0.34f ? 10.6f : su > -0.06f ? 6.0f : 6.0f + 7.0f * su;
            t += 2.6f * nl * nl + (lampo > 0.55f ? 3.0f : 0.0f);
            return {tinta, std::clamp(t, 1.0f, 14.0f)};
        }
        case Materia::cromo: {   // cielo, filo dell'orizzonte, terra: tre bande e niente in mezzo
            static constexpr float Q[] = {-1.0f, -0.62f, -0.40f, -0.16f, -0.05f, 0.03f, 0.10f, 0.42f, 0.62f, 1.0f}, T[] = {8.0f, 7.0f, 4.0f, 2.6f, 0.0f, 0.0f, 13.0f, 15.0f, 10.5f, 9.0f};
            int i = 0;
            while (i < 8 && rz > Q[i + 1]) ++i;
            return {CROMO, mescola(T[i], T[i + 1], std::clamp((rz - Q[i]) / (Q[i + 1] - Q[i]), 0.0f, 1.0f)) * (0.72f + 0.28f * diretta)};
        }
        case Materia::vetro: return {zona::VETRI, rz > 0.62f ? 2.0f : rz > 0.30f ? 3.6f : rz > 0.02f ? 5.4f : 1.4f};   // il cielo riflesso a bande, più chiaro verso l'orizzonte
        case Materia::nero: return {VETRO, 0.4f + 2.2f * luce};
        case Materia::griglia: return {CROMO, 0.4f};
        case Materia::faro: return {v.aspetto.luci ? LUCI : NEUTRO, v.aspetto.luci ? 15.0f : 8.0f + 7.0f * std::clamp(0.5f + rz, 0.0f, 1.0f)};
        case Materia::rosso: return {LUCI, v.aspetto.freno ? 5.0f : v.aspetto.luci ? 4.0f : lampo > 0.5f ? 4.0f : 2.4f + 0.7f * luce};
        case Materia::ambra: return {LUCI, luce > 0.7f ? 8.0f : 7.0f};
        case Materia::retromarcia: return {NEUTRO, 9.0f + 5.0f * luce};
        case Materia::targa: return {SISTEMA, 3.0f};   // il giallo su cui il programma delle fotografie scrive le lettere
        case Materia::tela: return {NEUTRO, 5.0f + 8.0f * luce};
        case Materia::pelle: return {zona::SEDILI, 2.0f + 5.0f * luce};
        case Materia::legno: return {TERRA, 2.0f + 6.0f * luce};
        case Materia::stoffa: return {NEUTRO, 4.0f + 10.0f * luce};
        case Materia::incarnato: return {TERRA, 8.0f + 5.0f * luce};
        case Materia::aperto: break;
    }
    return {VETRO, 0.0f};
}

Esito ModelloAuto::lamiera(const Frammento& f, const Vista& v, const Luce& l) const {
    // dal posto di guida si vede solo ciò che sta oltre il parabrezza
    if (v.dall_interno && (f.retro || -f.p.x > base_parabrezza_ - 0.01f)) return {0, 0, Esito::vuoto};
    const V3 vista = unita(v.occhio - f.p);
    V3 n = unita(f.n);
    if (scoperta && f.materiale == MATERIA + static_cast<int>(Materia::tela) && !f.retro) return {zona::TETTO, std::clamp(materiale(Materia::tela, n, vista, v, l, v.aspetto.ombra_propria).tono - 3.0f, 1.0f, 14.0f)};
    if (f.materiale >= MATERIA) return f.retro ? Esito{0, 0, Esito::vuoto} : materiale(static_cast<Materia>(f.materiale - MATERIA), n, vista, v, l, v.aspetto.ombra_propria);
    const float x = -f.p.x, y = std::abs(f.p.y), z = f.p.z;
    const float largo = std::abs(n.y);
    // passaruota: la lamiera non c'è
    const float mozzi[2] = {ruota.raggio, ruota.raggio_dietro > 0 ? ruota.raggio_dietro : ruota.raggio};
    if (f.materiale == FIANCO && z < std::max(mozzi[0], mozzi[1]) + 0.32f)
        for (int i = 0; i < 2; ++i) {
            const float d = std::hypot(x - (i == 0 ? 0.0f : passo), z - mozzi[i] - arco[static_cast<std::size_t>(i)].y), r = arco[static_cast<std::size_t>(i)].x;
            if (d < r) return {0, 0, Esito::vuoto};
            if (r > 0 && !f.retro && d < r + std::max(0.014f, f.px * v.grana)) {   // labbro del parafango
                Esito e = materiale(Materia::vernice, n, vista, v, l, v.aspetto.ombra_propria);
                return z > mozzi[i] + 0.1f ? Esito{e.rampa, 11.0f} : Esito{e.rampa, 2.0f};
            }
        }
    const Segno::Vista sv = f.materiale == FRONTE ? Segno::fronte : f.materiale == RETRO ? Segno::retro : f.materiale == DORSO ? Segno::sopra : Segno::lato;
    const Punto2 dove = sv == Segno::lato ? Punto2{x, z} : sv == Segno::sopra ? Punto2{x, y} : Punto2{y, z};
    if (cassone && sv == Segno::sopra && x > cassone->da && x < cassone->a && y < cassone->largo) return {0, 0, Esito::vuoto};
    if (scoperta)   // prima di tutto i buchi: lì non c'è più niente, nemmeno i giunti e i riflessi dei cristalli abbassati
        for (int i = segni_vista_[sv]; i < segni_vista_[sv + 1]; ++i)
            if (const Segno& s = segni_[static_cast<std::size_t>(i)]; s.materia == Materia::aperto && s.distanza(dove) <= 0) return {0, 0, Esito::vuoto};
    // di sbieco un pixel copre più lamiera: lo spessore minimo delle linee segue la vista
    const float px = f.px * v.grana * std::min(3.0f, 0.8f + 0.2f / std::max(0.08f, std::abs(punto(n, vista))));
    if (f.retro) n = -n;
    Materia mat = Materia::vernice;
    std::uint8_t pelle = v.aspetto.vernice;   // la rampa della lamiera nuda: cambia dove si può ritingere
    if (!tetto_.punti.empty() && x > tetto_.x0 && x < tetto_.x1 && z > tetto_.y0 && z < tetto_.y1 && tetto_.distanza({x, z}) < 0) pelle = zona::TETTO;
    float aggiunta = 0.0f;
    for (int i = segni_vista_[sv]; i < segni_vista_[sv + 1]; ++i) {
        const Segno& s = segni_[static_cast<std::size_t>(i)];
        const float ag = px;
        const Punto2 p = s.parola != 0.0f && f.p.y < 0 ? Punto2{s.parola - dove.x, dove.y} : dove;
        if (p.x < s.x0 - ag || p.x > s.x1 + ag || p.y < s.y0 - ag || p.y > s.y1 + ag) continue;
        const float d = s.distanza(p);
        if (s.materia == Materia::livrea || s.materia == Materia::fianchi) {   // sta sotto a tutto il resto: cambia il colore della lamiera, non quello che c'è sopra
            bool dentro = d <= 0;
            if (dentro && !s.testo.empty()) {
                const float q = sv == Segno::lato || sv == Segno::sopra ? (p.x - s.x0) / (s.x1 - s.x0) : 0.5f - 0.5f * (sv == Segno::retro ? f.p.y : -f.p.y) / s.x1;
                dentro = scritta_accesa(s.testo, sv == Segno::lato && f.p.y < 0 ? 1.0f - q : q, (s.y1 - p.y) / (s.y1 - s.y0), 0.0f, 0.0f);
            }
            if (dentro) pelle = s.materia == Materia::livrea ? zona::LIVREA : zona::FIANCHI;
            continue;
        }
        if (s.forma == Segno::linea) {   // le linee non spariscono: sotto il pixel restano larghe uno, ma si attenuano
            const float mezzo = s.misura * 0.5f, visto = std::max(mezzo, px * 0.5f);
            if (d + mezzo > visto) {
                continue;
            }
            const float forza = std::min(1.0f, mezzo / (px * 0.22f));
            if (s.materia == Materia::fuga) { if (forza > 0.35f) return {v.aspetto.vernice, 0.0f}; }
            else if (s.materia == Materia::piega) aggiunta += s.tono * forza;
            else if (forza > 0.45f) mat = s.materia, aggiunta = 0;
            continue;
        }
        if (d > 0) continue;
        if (!s.testo.empty()) {
            const bool specchio = sv == Segno::lato ? f.p.y < 0 : false;
            const float q = sv == Segno::lato || sv == Segno::sopra ? (p.x - s.x0) / (s.x1 - s.x0) : 0.5f - 0.5f * (sv == Segno::retro ? f.p.y : -f.p.y) / s.x1;
            if (scritta_accesa(s.testo, specchio ? 1.0f - q : q, (s.y1 - p.y) / (s.y1 - s.y0), 0.0f, 0.0f)) mat = s.materia, aggiunta = 0;
            continue;
        }
        if (s.bordo > 0 && d > -std::max(s.bordo, px * 0.8f)) { mat = Materia::cromo; continue; }
        if (s.materia == Materia::piega) { aggiunta += s.tono; continue; }
        mat = s.materia, aggiunta = 0;
        if (s.materia == Materia::vetro) {   // i graffi bianchi: tre, inclinati, a mezza altezza
            const bool piano = sv != Segno::lato;
            const float ampio = piano ? 2 * (sv == Segno::sopra ? s.y1 : s.x1) : s.x1 - s.x0;
            const float a0 = piano ? f.p.y / ampio + 0.5f : (p.x - s.x0) / ampio, b0 = sv == Segno::sopra ? (p.x - s.x0) / (s.x1 - s.x0) : (p.y - s.y0) / (s.y1 - s.y0);
            for (const float c : {0.24f, 0.52f, 0.80f}) {
                const float l0 = c == 0.52f ? 0.44f : 0.36f, l1 = c == 0.52f ? 0.58f : 0.70f;
                if (b0 > l0 && b0 < l1 && std::abs((a0 - c) * ampio - 0.22f * (b0 - 0.5f)) < std::max(0.006f, px * 0.62f)) return {CROMO, 12.0f};
            }
        }
        if (s.materia == Materia::griglia && s.passo > px * 1.6f) {
            const float q = (s.verticale ? p.x : p.y) / s.passo, fr = q - static_cast<float>(basso(q));
            if (fr < std::max(0.34f, px / s.passo)) return {CROMO, 12.0f};
        } else if (s.materia == Materia::griglia) {
            return {CROMO, 4.6f};
        } else if (s.materia == Materia::targa) {
            // si legge da sinistra a destra di chi guarda: dietro l'auto la sinistra è +y, davanti è -y
            const float u = 0.5f - 0.5f * (sv == Segno::retro ? f.p.y : -f.p.y) / s.x1, w = (s.y1 - p.y) / (s.y1 - s.y0);
            // nei fogli la targa resta liscia: le lettere le mette fogli.py, pixel per pixel
            if (v.grana <= 1.0f && scritta_accesa(v.aspetto.targa, u, w)) return {SISTEMA, 6.0f};
            return {SISTEMA, 3.0f};
        }
    }
    if (scoperta && mat == Materia::tela) {
        const Esito tela = materiale(mat, n, vista, v, l, v.aspetto.ombra_propria);
        return {zona::TETTO, std::clamp(tela.tono + aggiunta - 3.0f, 1.0f, 14.0f)};   // la capote si ritinge come un tetto
    }
    if (f.retro) {   // dentro l'abitacolo si vede il rivestimento; sotto la cintura, il buio
        if (mat == Materia::vetro) return {0, 0, Esito::vuoto};
        if (z < 0.55f || x < std::min(0.45f, base_parabrezza_)) return {VETRO, 0.3f};
        if (scoperta && z > linee_[linee_.size() - 3].in(x).z + 0.01f && mat != Materia::tela) return materiale(mat == Materia::cromo ? mat : Materia::vernice, n, vista, v, l, 0.5f);   // la cornice del parabrezza
        return materiale(Materia::pelle, n, vista, v, l, 0.2f);
    }
    Esito e = materiale(mat, n, vista, v, l, v.aspetto.ombra_propria);
    if (e.rampa == v.aspetto.vernice || e.rampa == v.aspetto.vernice2) {   // verso terra la tinta scende nel nero
        e.tono += aggiunta;
        if (largo > 0.4f) e.tono += 1.9f * gradino(0.60f, 0.70f, z) - 4.6f * (1.0f - gradino(0.18f, 0.48f, z));   // tre fasce: cielo, tinta piena, terra
        e.tono = std::max(e.tono, 1.0f);
        if (mat == Materia::vernice) e.rampa = pelle;
    }
    return e;
}

Esito ModelloAuto::gomma(const Frammento& f, const Vista& v, const Luce& l, int i, V3 occhio, V3 sole, V3 su) const {
    const Stile_ruota s = i < 2 ? ruota : ruota.posteriore();
    const V3 n = unita(f.n), vista = unita(occhio - f.p);
    const float r = std::hypot(f.p.x, f.p.z), nl = std::max(0.0f, punto(n, sole)) * l.forza * v.aspetto.ombra_propria, cielo = 0.5f + 0.5f * punto(n, su);
    const float luce = 0.16f + 0.36f * cielo + 0.62f * nl;
    const auto iu = static_cast<std::size_t>(i);
    const float alfa = std::atan2(f.p.z, f.p.x) - (i % 2 == 0 ? -1.0f : 1.0f) * v.aspetto.giro[iu];
    const float mosso = v.aspetto.strisciata[iu];
    if (r > s.cerchio * 1.02f) {
        if (f.p.y > 0 && s.bianco1 > 0 && r > s.bianco0 && r < std::max(s.bianco1, s.bianco0 + f.px)) return {zona::FASCIA, 8.0f};
        float tono = r > s.raggio * 0.93f ? 1.0f : r > s.raggio * 0.86f ? 4.2f : 2.4f;   // spalla, filo di luce, fianco
        if (r > s.raggio * 0.985f && f.px < 0.012f) {   // battistrada a nervature, intagli solo da fermi o quasi
            const float q = f.p.y / s.larghezza * 6.0f + 0.5f;
            if (q - static_cast<float>(basso(q)) < 0.24f) tono -= 1.6f;
            if (mosso < 0.03f) { const float t = alfa * 9.0f + f.p.y * 30.0f; if (t - static_cast<float>(basso(t)) < 0.22f) tono -= 0.9f; }
        }
        return {VETRO, tono};
    }
    if (f.p.y < 0) return {VETRO, 0.6f + 1.5f * luce};
    Vista locale;   // gli stessi materiali della carrozzeria, visti dalla ruota
    locale.aspetto.vernice = v.aspetto.vernice, locale.sole = sole, locale.su = su;
    const float bordo = s.cerchio * 0.93f;
    const Materia mat = s.verniciata && r > s.coppa && r < bordo ? Materia::vernice : Materia::cromo;
    Esito e = materiale(mat, n, vista, locale, l, v.aspetto.ombra_propria);
    if (s.fessure > 0 && r > s.fessura0 && r < s.fessura1) {
        const float passo_ang = 2 * PIG / static_cast<float>(s.fessure), q = alfa / passo_ang;
        const float pieno = std::clamp(mosso / passo_ang, 0.0f, 1.0f);   // in velocità le fessure si fondono in un anello
        const float buio = q - static_cast<float>(basso(q)) < s.fessura_larga ? 1.0f : 0.0f;
        e.tono = mescola(e.tono, 1.2f, mescola(buio, s.fessura_larga, pieno));
    }
    if (std::abs(r - s.coppa) < std::max(0.004f, f.px * 0.5f)) e.tono -= 4.0f;
    if (r > bordo) e.tono -= 1.5f;
    if (s.dadi > 0 && f.px < 0.012f && mosso < 0.03f) {
        const float q = alfa / (2 * PIG) * static_cast<float>(s.dadi) + 0.25f, da_dado = (q - static_cast<float>(basso(q)) - 0.5f) * 2 * PIG / static_cast<float>(s.dadi) * s.dadi_r;
        if (std::hypot(da_dado, r - s.dadi_r) < std::max(0.008f, f.px * 0.7f)) e.tono = e.tono > 7.0f ? 2.0f : 13.0f;
    }
    e.rampa = r <= s.coppa ? zona::BORCHIE : r > bordo && s.anello ? CROMO : zona::CERCHI;
    return e;
}

}  // namespace octane
