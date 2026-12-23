#include "grafica/foglio.hpp"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>
#include <stdexcept>

#include "grafica/scala_sprite.hpp"

namespace octane {

Tinte tinte_uguali() {
    Tinte t{};
    for (std::size_t i = 0; i < 256; ++i) t[i] = static_cast<std::uint8_t>(i);
    return t;
}

void incolla(Tela& t, const Immagine& f, const Vignetta& v, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra) {
    const Rettangolo& r = t.ritaglio();
    const float s = p.scala, inv = 1.0f / s;
    const int ax = p.specchiata ? v.w - v.ax : v.ax;
    const int x0 = static_cast<int>(std::lround(p.x - static_cast<float>(ax) * s)), y0 = static_cast<int>(std::lround(p.y - static_cast<float>(v.ay) * s));
    const int w = std::max(1, static_cast<int>(std::lround(static_cast<float>(v.w) * s))), h = std::max(1, static_cast<int>(std::lround(static_cast<float>(v.h) * s)));
    const int xa = std::max(r.x, x0), xb = std::min(r.x + r.w, x0 + w), fondo = std::min(r.y + r.h, p.fondo);
    if (xa >= xb || y0 - 32 >= fondo || y0 + h + 32 <= r.y) return;
    // colonne: si calcolano una volta. Con la scala 1 ogni pixel del disegno è un pixel dello schermo
    static thread_local std::vector<int> col, giu;
    col.resize(static_cast<std::size_t>(xb - xa)), giu.resize(col.size());
    bool dritta = true;
    for (int x = xa; x < xb; ++x) {
        const int q = std::clamp(static_cast<int>((static_cast<float>(x - x0) + 0.5f) * inv), 0, v.w - 1);
        const auto k = static_cast<std::size_t>(x - xa);
        col[k] = v.x + (p.specchiata ? v.w - 1 - q : q), giu[k] = static_cast<int>(std::lround(p.pende * (static_cast<float>(x) - p.x)));
        dritta = dritta && giu[k] == 0;
    }
    const auto pixel = [&](std::uint8_t& d, std::uint8_t c) {
        if (c > 1) d = tinte[c];
        else if (c == 1) d = ombra[d];
    };
    if (dritta) {
        for (int y = std::max(r.y, y0), yb = std::min(fondo, y0 + h); y < yb; ++y) {
            const std::uint8_t* q = f.riga(v.y + std::clamp(static_cast<int>((static_cast<float>(y - y0) + 0.5f) * inv), 0, v.h - 1));
            std::uint8_t* d = t.riga(y);
            for (int x = xa; x < xb; ++x) pixel(d[x], q[col[static_cast<std::size_t>(x - xa)]]);
        }
        return;
    }
    for (int x = xa; x < xb; ++x) {   // la cassa che rolla: le colonne scivolano su e giù di pixel interi
        const auto k = static_cast<std::size_t>(x - xa);
        for (int y = std::max(r.y, y0 + giu[k]), yb = std::min(fondo, y0 + giu[k] + h); y < yb; ++y)
            pixel(t.riga(y)[x], f.at(col[k], v.y + std::clamp(static_cast<int>((static_cast<float>(y - y0 - giu[k]) + 0.5f) * inv), 0, v.h - 1)));
    }
}

namespace {

std::vector<std::vector<std::string>> elenco(const std::string& percorso) {
    std::ifstream f(percorso);
    if (!f) throw std::runtime_error("impossibile aprire " + percorso);
    std::vector<std::vector<std::string>> righe;
    for (std::string r; std::getline(f, r);) {
        if (r.empty() || r[0] == '#') continue;
        std::istringstream ss(r);
        std::vector<std::string> v;
        for (std::string x; ss >> x;) v.push_back(x);
        righe.push_back(std::move(v));
    }
    return righe;
}

Vignetta vignetta(const std::vector<std::string>& r, std::size_t da, const Immagine& f, const std::string& percorso) {
    if (r.size() < da + 6) throw std::runtime_error(percorso + ": riga incompleta (" + r[0] + ")");
    const auto n = [&](std::size_t i) { return std::stoi(r[da + i]); };
    const Vignetta v{n(0), n(1), n(2), n(3), n(4), n(5)};
    if (v.x < 0 || v.y < 0 || v.w < 1 || v.h < 1 || v.x + v.w > f.w || v.y + v.h > f.h) throw std::runtime_error(percorso + ": «" + r[0] + " " + r[1] + "» esce dal foglio");
    return v;
}

}  // namespace

FoglioAuto FoglioAuto::carica(const std::string& cartella) {
    FoglioAuto u;
    const auto angoli = scala_sprite::angoli();
    for (std::size_t alta = 0; alta < 2; ++alta)
        for (int g = alta ? scala_sprite::PRIMO_ALTO : 0; g < (alta ? scala_sprite::GRADINI_ALTI : scala_sprite::GRADINI); ++g) {
            const std::string nome = cartella + (alta ? "/alta_" : "/bassa_") + std::to_string(g);
            Pagina& p = u.pagine_[alta][static_cast<std::size_t>(g)];
            p.foglio = Immagine::png(nome + ".png"), p.viste.resize(angoli.size());
            std::size_t messe = 0;
            for (const auto& r : elenco(nome + ".fgl")) {
                if (r.size() < 8) throw std::runtime_error(nome + ".fgl: riga incompleta");
                const float a = std::stof(r[0]);
                const auto k = std::find_if(angoli.begin(), angoli.end(), [&](float x) { return std::abs(x - a) < 0.01f; });
                if (k == angoli.end()) throw std::runtime_error(nome + ".fgl: angolo fuori scala (" + r[0] + ")");
                Vista& v = p.viste[static_cast<std::size_t>(k - angoli.begin())];
                (r[1] == "scocca" ? v.scocca : r[1] == "ruote" ? v.ruote : v.ruote_mosse) = vignetta(r, 2, p.foglio, nome + ".fgl"), ++messe;
            }
            if (messe != 3 * p.viste.size()) throw std::runtime_error(nome + ".fgl: mancano delle viste, rifare il foglio con tools/stile/fogli.py");
            u.viste_ += p.viste.size();
        }
    return u;
}

FoglioAuto::Scelta FoglioAuto::scegli(bool alta, float gradi, float misura) const {
    static const auto ANGOLI = scala_sprite::angoli();
    int g = std::max(0, static_cast<int>(std::lround(2.0f * std::log2(133.0f / std::max(misura, 0.01f)))));
    if (alta && g >= scala_sprite::GRADINI_ALTI) alta = false;
    g = std::clamp(g, alta ? scala_sprite::PRIMO_ALTO : 0, scala_sprite::GRADINI - 1);
    const Pagina& p = pagine_[alta ? 1 : 0][static_cast<std::size_t>(g)];
    std::size_t meglio = 0;
    float lontano = 1e9f;
    for (std::size_t i = 0; i < ANGOLI.size(); ++i)
        if (const float d = std::abs(std::remainder(ANGOLI[i] - gradi, 360.0f)); d < lontano) lontano = d, meglio = i;
    return {&p.foglio, &p.viste[meglio], scala_sprite::misura(g)};
}

FoglioCose FoglioCose::carica(const std::string& base) {
    FoglioCose u;
    u.foglio_ = Immagine::png(base + ".png");
    for (const auto& r : elenco(base + ".fgl")) {
        if (r.size() < 8) throw std::runtime_error(base + ".fgl: riga incompleta");
        if (u.cose_.empty() || u.cose_.back().nome != r[0]) u.cose_.push_back({r[0], {}});
        u.cose_.back().misure.emplace_back(std::stof(r[1]), vignetta(r, 2, u.foglio_, base + ".fgl"));
    }
    for (Cosa& c : u.cose_) std::sort(c.misure.begin(), c.misure.end(), [](const auto& a, const auto& b) { return a.first > b.first; });
    return u;
}

int FoglioCose::trova(const std::string& nome) const {
    for (std::size_t i = 0; i < cose_.size(); ++i)
        if (cose_[i].nome == nome) return static_cast<int>(i);
    throw std::runtime_error("nel foglio manca «" + nome + "»");
}

void FoglioCose::incolla(Tela& t, int i, float misura, Posa_sprite p, const Tinte& tinte, const Tinte& ombra) const {
    const auto& m = cosa(i).misure;
    std::size_t k = 0;   // il disegno di misura più vicina: rimpicciolire un poco è meglio che ingrandire
    while (k + 1 < m.size() && m[k + 1].first >= misura * 0.90f) ++k;
    p.scala = misura / m[k].first;
    if (std::abs(p.scala - 1.0f) < 0.04f) p.scala = 1.0f;
    octane::incolla(t, foglio_, m[k].second, p, tinte, ombra);
}

}  // namespace octane
