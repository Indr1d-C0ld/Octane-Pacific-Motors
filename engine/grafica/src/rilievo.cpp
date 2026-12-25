#include "grafica/rilievo.hpp"

#include <algorithm>
#include <cmath>

#include "grafica/rumore.hpp"

namespace octane {

namespace {
constexpr float MAGLIA = 4.0f;                               // m: la rete su cui si tende il pendio
}  // namespace

Rilievo::Rilievo(const Percorso& p, std::uint32_t seme, float monte, const std::vector<Piazzola>& piazzole) {
    const int L = static_cast<int>(p.lunghezza());
    const float ux = std::cos(monte), uy = std::sin(monte);  // la direzione in cui il monte sale
    const Rumore largo(seme + 5), fino(seme + 9, 0.6f);
    std::vector<Percorso::Sezione> asse;
    x0_ = y0_ = 1e9f, x1_ = y1_ = -1e9f;
    double su = 0, sz = 0, suu = 0, suz = 0;
    for (int i = 0; i <= L; ++i) {
        asse.push_back(p.in(static_cast<float>(i)));
        const V3 q = asse.back().p;
        x0_ = std::min(x0_, q.x), y0_ = std::min(y0_, q.y), x1_ = std::max(x1_, q.x), y1_ = std::max(y1_, q.y);
        const double u = static_cast<double>(q.x * ux + q.y * uy), z = static_cast<double>(q.z);
        su += u, sz += z, suu += u * u, suz += u * z;
    }
    // il pendio: il piano che passa meglio per la strada, mai troppo dolce
    const double n = L + 1, b0 = (n * suz - su * sz) / std::max(1.0, n * suu - su * su);
    const float ripido = std::clamp(static_cast<float>(b0), 0.24f, 0.42f), z0 = static_cast<float>(sz / n) - ripido * static_cast<float>(su / n);
    x0_ = std::floor(x0_) - 280 - 100 * std::abs(ux), y0_ = std::floor(y0_) - 210, x1_ = std::ceil(x1_) + 281, y1_ = std::ceil(y1_) + 341;
    larga_ = static_cast<std::size_t>(x1_ - x0_) + 1, alta_ = static_cast<std::size_t>(y1_ - y0_) + 1;
    celle_.resize(larga_ * alta_);

    // i due fianchi della strada
    for (int lato = 0; lato < 2; ++lato) {
        const float segno = lato ? 1.0f : -1.0f;
        auto& f = fianchi_[lato];
        f.resize(asse.size());
        for (std::size_t i = 0; i < asse.size(); ++i) {
            const auto& q = asse[i];
            const float s = static_cast<float>(i);
            // la normale verso questo lato guarda il monte o la valle? L'esterno di un tornante sta sospeso
            const float val = segno * (-std::sin(q.dir) * ux + std::cos(q.dir) * uy) - 0.55f * std::clamp(-segno * q.curva * 22.0f, 0.0f, 1.0f);
            f[i].monte = val;
            f[i].parete = 4.7f * gradino(0.22f, 0.72f, val) * (0.95f + 0.35f * largo.morbido(s * 0.35f, segno * 40.0f));
            f[i].salto = 5.2f * gradino(0.15f, 0.65f, -val) * (1.0f + 0.35f * largo.morbido(s * 0.2f, 70.0f + segno * 20.0f));
            f[i].largo = 5.1f;
            for (const Piazzola& w : piazzole) f[i].largo += (w.largo - 5.1f) * (1 - gradino(w.mezza, w.mezza + 14, std::abs(s - w.s)));
        }
    }

    // ogni metro di terra vicino alla strada sa a che punto della strada sta
    const int raggio = static_cast<int>(VICINO) + 2;
    std::vector<float> vicina(celle_.size(), 1e9f);
    for (int i = 0; i <= L; ++i) {
        const auto& q = asse[static_cast<std::size_t>(i)];
        const int cx = static_cast<int>(std::lround(q.p.x - x0_)), cy = static_cast<int>(std::lround(q.p.y - y0_));
        const float c = std::cos(q.dir), s = std::sin(q.dir);
        for (int y = cy - raggio; y <= cy + raggio; ++y)
            for (int x = cx - raggio; x <= cx + raggio; ++x) {
                const float ex = x0_ + static_cast<float>(x) - q.p.x, ey = y0_ + static_cast<float>(y) - q.p.y, l = ex * ex + ey * ey;
                const std::size_t k = static_cast<std::size_t>(y) * larga_ + static_cast<std::size_t>(x);
                if (l >= vicina[k] || l > (VICINO + 1) * (VICINO + 1)) continue;
                const float avanti = ex * c + ey * s, d = -ex * s + ey * c;
                vicina[k] = l;
                celle_[k].s = std::clamp(static_cast<float>(i) + avanti / std::max(0.2f, 1 - q.curva * d), 0.0f, static_cast<float>(L)), celle_[k].d = (d < 0 ? -1.0f : 1.0f) * std::sqrt(std::max(0.0f, l - avanti * avanti));
            }
    }

    // la rete larga: tiene ferma la strada con i suoi fianchi e tende il resto verso il pendio, come una pelle
    rada_ = static_cast<std::size_t>(static_cast<float>(larga_) / MAGLIA) + 2;
    const std::size_t alte = static_cast<std::size_t>(static_cast<float>(alta_) / MAGLIA) + 2;
    std::vector<float> r(rada_ * alte, 0.0f);
    std::vector<std::uint8_t> ferma(r.size(), 0);
    lontana_.assign(r.size(), 1e6f);
    const auto piano = [&](float x, float y) { return z0 + ripido * (x * ux + y * uy); };
    const auto strada_z = [&](const Cella& c) { const Percorso::Sezione q = p.in(c.s); return q.p.z + std::sin(q.inclinazione) * std::clamp(c.d, -5.0f, 5.0f); };
    const auto lato_di = [&](const Cella& c) -> const Fianco& { return fianco(c.s, c.d > 0); };
    for (std::size_t y = 0; y < alte; ++y)
        for (std::size_t x = 0; x < rada_; ++x) {
            const std::size_t fx = std::min(larga_ - 1, x * 4), fy = std::min(alta_ - 1, y * 4), k = y * rada_ + x;
            const Cella& c = celle_[fy * larga_ + fx];
            if (c.d >= LONTANO) continue;
            const float a = std::abs(c.d);
            const Fianco& f = lato_di(c);
            lontana_[k] = a;
            if (a > f.largo + 8.5f) continue;
            const float w = f.parete > f.salto ? gradino(f.largo + 2.9f, f.largo + 4.5f, a) : gradino(f.largo, f.largo + 4.5f, a);
            r[k] = strada_z(c) + w * (f.parete - f.salto) - piano(x0_ + static_cast<float>(fx), y0_ + static_cast<float>(fy)), ferma[k] = 1;
        }
    const float molla = 4.0f + (MAGLIA / 55.0f) * (MAGLIA / 55.0f);
    for (int giro = 0; giro < 160; ++giro)
        for (std::size_t y = 1; y + 1 < alte; ++y)
            for (std::size_t x = 1; x + 1 < rada_; ++x) {
                const std::size_t k = y * rada_ + x;
                if (!ferma[k]) r[k] += 1.75f * ((r[k - 1] + r[k + 1] + r[k - rada_] + r[k + rada_]) / molla - r[k]);
            }
    for (int giro = 0; giro < 2; ++giro) {                   // quanto è lontana la strada: avanti e indietro
        for (std::size_t y = 1; y + 1 < alte; ++y)
            for (std::size_t x = 1; x + 1 < rada_; ++x) {
                float& q = lontana_[y * rada_ + x];
                const float* v = &q;
                q = std::min({q, v[-1] + 4, *(v - rada_) + 4, *(v - rada_ - 1) + 5.66f, *(v - rada_ + 1) + 5.66f});
            }
        for (std::size_t y = alte - 2; y > 0; --y)
            for (std::size_t x = rada_ - 2; x > 0; --x) {
                float& q = lontana_[y * rada_ + x];
                const float* v = &q;
                q = std::min({q, v[1] + 4, v[rada_] + 4, v[rada_ + 1] + 5.66f, v[rada_ - 1] + 5.66f});
            }
    }

    const auto rado = [&](const std::vector<float>& v, float x, float y) {
        const float fx = (x - x0_) / MAGLIA, fy = (y - y0_) / MAGLIA;
        const auto ix = std::min(static_cast<std::size_t>(fx), rada_ - 2), iy = std::min(static_cast<std::size_t>(fy), alte - 2);
        const float tx = fx - static_cast<float>(ix), ty = fy - static_cast<float>(iy);
        const float *a = &v[iy * rada_ + ix], *b = a + rada_;
        return mescola(mescola(a[0], a[1], tx), mescola(b[0], b[1], tx), ty);
    };
    for (std::size_t iy = 0; iy < alta_; ++iy)
        for (std::size_t ix = 0; ix < larga_; ++ix) {
            Cella& c = celle_[iy * larga_ + ix];
            const float x = x0_ + static_cast<float>(ix), y = y0_ + static_cast<float>(iy), via = rado(lontana_, x, y);
            // costoni e valloni, sempre più marcati lontano dalla strada; gobbe piccole appena fuori
            const float costoni = 17.0f * gradino(24, 130, via) * largo.morbido(x * 0.055f + 0.4f * y * 0.055f, y * 0.032f), gobbe = 1.1f * gradino(9, 22, via) * fino.morbido(x * 0.42f, y * 0.42f);
            const float naturale = piano(x, y) + rado(r, x, y) + costoni + gobbe;
            if (c.d >= LONTANO) { c.z = naturale; continue; }
            const float a = std::abs(c.d);
            const Fianco& f = lato_di(c);
            const float w = f.parete > f.salto ? gradino(f.largo + 2.9f, f.largo + 4.5f, a) : gradino(f.largo, f.largo + 4.5f, a), base = strada_z(c);
            const float mossa = 0.8f * w * fino.morbido(x * 0.9f, y * 0.9f), vicino = base + w * (f.parete - f.salto) + mossa * (f.parete > 1 ? 1.0f : 0.5f);
            c.z = mescola(vicino, naturale, gradino(f.largo + 4.5f, f.largo + 10.0f, a));
        }
    for (std::size_t iy = 0; iy < alta_; ++iy)               // di che terra è fatto, e da che parte guarda
        for (std::size_t ix = 0; ix < larga_; ++ix) {
            Cella& c = celle_[iy * larga_ + ix];
            const std::size_t e = std::min(ix + 1, larga_ - 1), w = ix ? ix - 1 : 0, u = std::min(iy + 1, alta_ - 1), v = iy ? iy - 1 : 0;
            const float gx = (celle_[iy * larga_ + e].z - celle_[iy * larga_ + w].z) * 0.5f, gy = (celle_[u * larga_ + ix].z - celle_[v * larga_ + ix].z) * 0.5f;
            const float x = static_cast<float>(ix), y = static_cast<float>(iy), pende = std::sqrt(gx * gx + gy * gy), macchia = largo.morbido(x * 0.35f, y * 0.35f), al_sole = ((gx * ux + gy * uy) * 0.98f + 0.2f) / std::sqrt(1 + pende * pende) + 0.07f * macchia;
            c.luce = al_sole > 0.55f ? 2 : al_sole > 0.26f ? 1 : 0;
            const float a = std::abs(c.d);
            c.suolo = pende > 0.8f ? ghiaione : macchia > 0.55f ? prato : bosco;
            if (c.d < LONTANO && a > 4.5f)                   // ai piedi della parete le pietre cadute, e la parete stessa dove gli sprite non arrivano
                if (const Fianco& f = lato_di(c); f.parete > 1.0f && a < f.largo + 5) c.suolo = roccia, c.luce = a < f.largo + 3 ? 0 : 1;
        }
    quote_.reserve(celle_.size());
    for (const Cella& c : celle_) quote_.push_back(c.z);
    x1_ -= 1.01f, y1_ -= 1.01f;                              // l'ultima fila serve solo a sfumare
}

Rilievo::Rilievo(const Percorso& p, float margine, const Forma& forma) {
    x0_ = y0_ = 1e9f, x1_ = y1_ = -1e9f;
    for (float s = 0; s <= p.lunghezza(); s += 1) {
        const V3 q = p.in(s).p;
        x0_ = std::min(x0_, q.x), y0_ = std::min(y0_, q.y), x1_ = std::max(x1_, q.x), y1_ = std::max(y1_, q.y);
    }
    x0_ = std::floor(x0_ - margine), y0_ = std::floor(y0_ - margine), x1_ = std::ceil(x1_ + margine), y1_ = std::ceil(y1_ + margine);
    larga_ = static_cast<std::size_t>(x1_ - x0_) + 1, alta_ = static_cast<std::size_t>(y1_ - y0_) + 1;
    celle_.resize(larga_ * alta_);
    for (std::size_t iy = 0; iy < alta_; ++iy) {
        const float y = y0_ + static_cast<float>(iy);
        float vicino = 1e18f, s = 0;                         // la strada più vicina all'inizio della fila; poi si segue
        for (float q = 0; q <= p.lunghezza(); q += 8) if (const V3 w = p.in(q).p; (w.x - x0_) * (w.x - x0_) + (w.y - y) * (w.y - y) < vicino) vicino = (w.x - x0_) * (w.x - x0_) + (w.y - y) * (w.y - y), s = q;
        for (std::size_t ix = 0; ix < larga_; ++ix) {
            const float x = x0_ + static_cast<float>(ix);
            const Percorso::Posto q = p.proietta(x, y, s);
            s = q.s;
            Cella& c = celle_[iy * larga_ + ix];
            const V3 w = p.in(s).p;                          // oltre i due capi la strada finisce: conta la distanza vera
            const float d = std::copysign(std::hypot(x - w.x, y - w.y), q.d);
            forma(c, x, y, s, d);
            if (std::abs(d) < VICINO && s > 0 && s < p.lunghezza()) c.s = s, c.d = d;
        }
    }
    fianchi_[0].resize(1), fianchi_[1].resize(1);
    quote_.reserve(celle_.size());
    for (const Cella& c : celle_) quote_.push_back(c.z);
    x1_ -= 1.01f, y1_ -= 1.01f;
}

float Rilievo::distanza(float x, float y) const {
    if (!dentro(x, y) || lontana_.empty()) return 1e6f;
    return lontana_[static_cast<std::size_t>((y - y0_) / MAGLIA) * rada_ + static_cast<std::size_t>((x - x0_) / MAGLIA)];
}

const Rilievo::Fianco& Rilievo::fianco(float s, bool sinistra) const {
    const auto& f = fianchi_[sinistra];
    return f[static_cast<std::size_t>(std::clamp(s, 0.0f, static_cast<float>(f.size()) - 1.0f))];
}

}  // namespace octane
