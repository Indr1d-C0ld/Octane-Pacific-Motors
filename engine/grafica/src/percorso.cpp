#include "grafica/percorso.hpp"
#include "grafica/dati.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>
#include <stdexcept>

#include "toml.hpp"

namespace octane {

namespace {
// Media mobile: una curva non comincia di colpo, chi traccia una strada vi raccorda il rettilineo
std::vector<float> liscia(const std::vector<float>& v, int mezza) {
    std::vector<double> somma(v.size() + 1, 0.0);
    for (std::size_t i = 0; i < v.size(); ++i) somma[i + 1] = somma[i] + static_cast<double>(v[i]);
    std::vector<float> u(v.size());
    for (std::size_t i = 0; i < v.size(); ++i) {
        const std::size_t a = i > static_cast<std::size_t>(mezza) ? i - static_cast<std::size_t>(mezza) : 0, b = std::min(v.size(), i + static_cast<std::size_t>(mezza) + 1);
        u[i] = static_cast<float>((somma[b] - somma[a]) / static_cast<double>(b - a));
    }
    return u;
}
}  // namespace

Percorso Percorso::carica(const std::string& file) {
    toml::table t;
    try {
        t = toml::parse_file(dato(file));
    } catch (const toml::parse_error& e) {
        throw std::runtime_error(file + ": " + std::string(e.description()));
    }
    Fattura f;
    f.quota = t["quota"].value_or(f.quota), f.corsia = t["corsia"].value_or(f.corsia), f.banchina = t["banchina"].value_or(f.banchina), f.raccordo = std::max(1, t["raccordo"].value_or(f.raccordo)), f.raccordo_quota = std::max(1, t["raccordo_quota"].value_or(f.raccordo_quota));
    std::vector<Tratto> tratti;
    if (const auto* a = t["tratti"].as_array())
        for (const auto& e : *a) {
            const auto* c = e.as_array();
            if (!c || c->size() < 3) throw std::runtime_error(file + ": ogni tratto vuole lunghezza, raggio, pendenza");
            tratti.push_back({(*c)[0].value_or(0.0f), (*c)[1].value_or(0.0f), (*c)[2].value_or(0.0f)});
        }
    try {
        return da_tratti(t["nome"].value_or(std::string{}), tratti, f);
    } catch (const std::runtime_error& e) {
        throw std::runtime_error(file + ": " + e.what());
    }
}

Percorso Percorso::da_tratti(std::string nome, const std::vector<Tratto>& tratti, const Fattura& f) {
    Percorso p;
    p.nome = std::move(nome), p.corsia = f.corsia, p.banchina = f.banchina;
    std::vector<float> curva, pend;
    double lunga = 0;                                    // chi disegna e chi guida contano su una strada che si può percorrere
    for (const Tratto& q : tratti) {
        if (!(q.lungo >= 0) || !std::isfinite(q.raggio) || !std::isfinite(q.pendenza) || std::abs(q.pendenza) > 40 || (q.raggio != 0 && std::abs(q.raggio) < 4)) throw std::runtime_error("un tratto con numeri impossibili: lunghezza, raggio di almeno 4 metri, pendenza fino al 40 %");
        if ((lunga += static_cast<double>(q.lungo)) > 30000) throw std::runtime_error("strada troppo lunga: al massimo 30 km");
    }
    for (const Tratto& q : tratti)
        for (int i = 0; i < static_cast<int>(q.lungo / PASSO_ASSE); ++i) curva.push_back(q.raggio != 0 ? 1.0f / q.raggio : 0.0f), pend.push_back(q.pendenza * 0.01f);
    if (curva.size() < 50) throw std::runtime_error("percorso troppo corto");
    curva = liscia(liscia(curva, f.raccordo), f.raccordo), pend = liscia(liscia(pend, f.raccordo_quota), f.raccordo_quota);
    p.raccolta_ = liscia(liscia(curva, 90), 60);
    double x = 0, y = 0, z = static_cast<double>(f.quota), dir = static_cast<double>(f.dir);
    for (std::size_t i = 0; i < curva.size(); ++i) {
        const float k = curva[i];
        p.sezioni_.push_back({{static_cast<float>(x), static_cast<float>(y), static_cast<float>(z)}, static_cast<float>(dir), k, std::atan(pend[i]),
                              std::clamp(-k * 13.0f, -0.07f, 0.07f)});   // in curva a sinistra si alza il lato destro
        x += std::cos(dir) * PASSO_ASSE, y += std::sin(dir) * PASSO_ASSE, z += static_cast<double>(pend[i]) * PASSO_ASSE, dir += static_cast<double>(k) * PASSO_ASSE;
    }
    return p;
}

Percorso Percorso::rovescio() const {
    Percorso p = *this;
    std::reverse(p.sezioni_.begin(), p.sezioni_.end()), std::reverse(p.raccolta_.begin(), p.raccolta_.end());
    for (Sezione& q : p.sezioni_) q.dir += std::numbers::pi_v<float>, q.curva = -q.curva, q.pendenza = -q.pendenza, q.inclinazione = -q.inclinazione;
    for (float& k : p.raccolta_) k = -k;
    return p;
}

Percorso::Sezione Percorso::in(float s) const {
    const float q = std::clamp(s / PASSO_ASSE, 0.0f, static_cast<float>(sezioni_.size()) - 1.001f);
    const auto i = static_cast<std::size_t>(q);
    const float t = q - static_cast<float>(i);
    const Sezione &a = sezioni_[i], &b = sezioni_[i + 1];
    return {mescola(a.p, b.p, t), mescola(a.dir, b.dir, t), mescola(a.curva, b.curva, t), mescola(a.pendenza, b.pendenza, t), mescola(a.inclinazione, b.inclinazione, t)};
}

float Percorso::raccolta(float s) const { return raccolta_[static_cast<std::size_t>(std::clamp(s / PASSO_ASSE, 0.0f, static_cast<float>(raccolta_.size()) - 1.0f))]; }

float Percorso::gobba(float s) const {
    static constexpr float LARGO = 1.5f;
    return (in(s + LARGO).pendenza - in(s - LARGO).pendenza) / (2 * LARGO);
}

V3 Percorso::punto_a(float s, float d) const {
    const Sezione q = in(s);
    return {q.p.x - std::sin(q.dir) * d, q.p.y + std::cos(q.dir) * d, q.p.z + std::sin(q.inclinazione) * d};
}

Percorso::Posto Percorso::proietta(float x, float y, float s) const {
    float d = 0;
    for (int i = 0; i < 6; ++i) {   // la tangente porta vicino, la curvatura corregge
        const Sezione q = in(s);
        const float ex = x - q.p.x, ey = y - q.p.y, avanti = ex * std::cos(q.dir) + ey * std::sin(q.dir);
        d = -ex * std::sin(q.dir) + ey * std::cos(q.dir);
        const float ds = avanti / std::max(0.2f, 1.0f - q.curva * d);
        s = std::clamp(s + ds, 0.0f, lunghezza());
        if (std::abs(ds) < 1e-3f) break;
    }
    return {s, d};
}

}  // namespace octane
