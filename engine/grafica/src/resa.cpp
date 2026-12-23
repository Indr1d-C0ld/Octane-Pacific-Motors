#include "grafica/resa.hpp"

#include <atomic>
#include <condition_variable>
#include <mutex>
#include <thread>

namespace octane {

Camera Camera::guarda(V3 da, V3 verso, float focale) {
    Camera c;
    c.pos = da, c.focale = focale;
    const V3 avanti = unita(verso - da), destra = unita(vettore(avanti, {0, 0, 1}));
    c.r = {destra, vettore(destra, avanti), avanti};
    return c;
}

void Maglia::aggiungi(const Maglia& m, const Posa& p) {
    const auto base = static_cast<std::uint32_t>(vertici.size());
    for (const Vertice& v : m.vertici) vertici.push_back({p * v.p, p.r * v.n, v.u, v.v});
    for (const Faccia& f : m.facce) facce.push_back({f.a + base, f.b + base, f.c + base, f.materiale});
}

void MagliaVista::prepara(const Maglia& maglia, const Posa& posa, const Camera& c) {
    m = &maglia, cx = c.cx, cy = c.cy;
    punti.resize(maglia.vertici.size());
    for (std::size_t i = 0; i < punti.size(); ++i) {
        const V3 v = c.vista(posa * maglia.vertici[i].p);
        const float iz = v.z > 1e-3f ? 1.0f / v.z : 0.0f;
        punti[i] = {v, c.cx + c.focale * v.x * iz, c.cy - c.focale * v.y * iz, iz};
    }
}

Quadro::Quadro(int w, int h) : w_(w), h_(h) {
    const auto n = static_cast<std::size_t>(w) * h;
    iz_.resize(n), tono_.resize(n), iz_vetro_.resize(n), tono_vetro_.resize(n), rampa_.resize(n), oggetto_.resize(n);
}

void Quadro::pulisci(Fascia f) {
    const auto a = static_cast<std::ptrdiff_t>(f.y0) * w_, b = static_cast<std::ptrdiff_t>(f.y1) * w_;
    std::fill(iz_.begin() + a, iz_.begin() + b, 0.0f);
    if (maschera_)
        for (auto k = a; k < b; ++k)
            if (maschera_[k]) iz_[static_cast<std::size_t>(k)] = COPERTO;
    std::fill(iz_vetro_.begin() + a, iz_vetro_.begin() + b, 0.0f);
    std::fill(oggetto_.begin() + a, oggetto_.begin() + b, std::uint8_t{0});
}

namespace {

// I fili restano in attesa fra un quadro e l'altro: crearli ogni volta costa più del disegno
class Squadra {
public:
    Squadra() {
        const unsigned n = std::clamp(std::thread::hardware_concurrency(), 1u, 16u) - 1;
        for (unsigned i = 0; i < n; ++i) fili_.emplace_back([this](std::stop_token s) { attendi(s); });
    }
    ~Squadra() {
        for (auto& f : fili_) f.request_stop();
        sveglia_.notify_all();
    }
    void esegui(int n, const std::function<void(int)>& f) {
        {
            std::lock_guard l(mutex_);
            lavoro_ = &f, totale_ = n, prossimo_ = 0, ++turno_;
        }
        sveglia_.notify_all();
        consuma(f, n);
        std::unique_lock l(mutex_);
        lavoro_ = nullptr;   // chi si sveglia tardi non trova più niente da fare, e nessuno lo aspetta
        fine_.wait(l, [this] { return dentro_ == 0; });
    }

private:
    void consuma(const std::function<void(int)>& f, int n) {
        for (int i = prossimo_++; i < n; i = prossimo_++) f(i);
    }
    void attendi(std::stop_token s) {
        std::uint64_t visto = 0;
        while (true) {
            const std::function<void(int)>* f = nullptr;
            int n = 0;
            {
                std::unique_lock l(mutex_);
                if (!sveglia_.wait(l, s, [&] { return turno_ != visto; })) return;
                visto = turno_;
                if (!lavoro_) continue;
                f = lavoro_, n = totale_, ++dentro_;
            }
            consuma(*f, n);
            std::lock_guard l(mutex_);
            if (--dentro_ == 0) fine_.notify_one();
        }
    }
    std::mutex mutex_;
    std::condition_variable_any sveglia_;
    std::condition_variable fine_;
    const std::function<void(int)>* lavoro_ = nullptr;
    int totale_ = 0, dentro_ = 0;
    std::atomic<int> prossimo_{0};
    std::uint64_t turno_ = 0;
    std::vector<std::jthread> fili_;
};

}  // namespace

void in_parallelo(int n, const std::function<void(int)>& f) {
    static Squadra squadra;
    squadra.esegui(n, f);
}

void a_fasce(int altezza, const std::function<void(Fascia)>& f) {
    constexpr int PASSO_FASCIA = 20;
    in_parallelo((altezza + PASSO_FASCIA - 1) / PASSO_FASCIA, [&](int i) { f({i * PASSO_FASCIA, std::min(altezza, (i + 1) * PASSO_FASCIA)}); });
}

}  // namespace octane
