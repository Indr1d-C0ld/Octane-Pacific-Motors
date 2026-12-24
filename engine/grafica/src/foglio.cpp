#include "grafica/foglio.hpp"

#include <algorithm>
#include <atomic>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <future>
#include <sstream>
#include <stdexcept>
#include <thread>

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
    // Da pixel dello schermo a pixel del disegno si passa contando dall'ancora: così gli strati di una stessa vista, ritagliati ognuno per conto suo, restano a registro a ogni scala
    const auto sorgente = [inv](int q, float dove) { return static_cast<int>(std::floor((static_cast<float>(q) + 0.5f - dove) * inv)); };
    const auto colonna = [&](int x) { const int q = sorgente(x, p.x); return p.specchiata ? v.ax - 1 - q : v.ax + q; };
    const auto riga = [&](int y) { return v.ay + sorgente(y, p.y); };
    const int ax = p.specchiata ? v.w - v.ax : v.ax;
    int xa = std::max(r.x, static_cast<int>(std::floor(p.x - static_cast<float>(ax) * s)) - 1), xb = std::min(r.x + r.w, static_cast<int>(std::ceil(p.x + static_cast<float>(v.w - ax) * s)) + 1);
    int y0 = static_cast<int>(std::floor(p.y - static_cast<float>(v.ay) * s)) - 1, y1 = static_cast<int>(std::ceil(p.y + static_cast<float>(v.h - v.ay) * s)) + 1;
    const auto fuori = [](int q, int quanti) { return q < 0 || q >= quanti; };
    while (xa < xb && fuori(colonna(xa), v.w)) ++xa;
    while (xa < xb && fuori(colonna(xb - 1), v.w)) --xb;
    while (y0 < y1 && fuori(riga(y0), v.h)) ++y0;
    while (y0 < y1 && fuori(riga(y1 - 1), v.h)) --y1;
    const int fondo = std::min(r.y + r.h, p.fondo);
    if (xa >= xb || y0 >= y1 || y0 - 32 >= fondo || y1 + 32 <= r.y) return;
    // colonne: si calcolano una volta. Con la scala 1 ogni pixel del disegno è un pixel dello schermo
    static thread_local std::vector<int> col, giu;
    col.resize(static_cast<std::size_t>(xb - xa)), giu.resize(col.size());
    bool dritta = true;
    for (int x = xa; x < xb; ++x) {
        const auto k = static_cast<std::size_t>(x - xa);
        col[k] = v.x + std::clamp(colonna(x), 0, v.w - 1), giu[k] = static_cast<int>(std::lround(p.pende * (static_cast<float>(x) - p.x)));
        dritta = dritta && giu[k] == 0;
    }
    const auto pixel = [&](std::uint8_t& d, std::uint8_t c) {
        if (c > 1) d = tinte[c];
        else if (c == 1) d = ombra[d];
    };
    if (dritta) {
        for (int y = std::max(r.y, y0), yb = std::min(fondo, y1); y < yb; ++y) {
            const std::uint8_t* q = f.riga(v.y + std::clamp(riga(y), 0, v.h - 1));
            std::uint8_t* d = t.riga(y);
            for (int x = xa; x < xb; ++x) pixel(d[x], q[col[static_cast<std::size_t>(x - xa)]]);
        }
        return;
    }
    for (int x = xa; x < xb; ++x) {   // la cassa che rolla: le colonne scivolano su e giù di pixel interi
        const auto k = static_cast<std::size_t>(x - xa);
        for (int y = std::max(r.y, y0 + giu[k]), yb = std::min(fondo, y1 + giu[k]); y < yb; ++y)
            pixel(t.riga(y)[x], f.at(col[k], v.y + std::clamp(riga(y - giu[k]), 0, v.h - 1)));
    }
}

void incolla(Tela& t, const Immagine& f, const std::vector<Vignetta>& strati, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra) {
    for (const Vignetta& v : strati) incolla(t, f, v, p, tinte, ombra);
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

FoglioAuto FoglioAuto::apri(const std::string& cartella) {
    FoglioAuto u;
    for (const bool alta : {false, true})
        for (int g = alta ? scala_sprite::PRIMO_ALTO : 0; g < (alta ? scala_sprite::GRADINI_ALTI : scala_sprite::GRADINI); ++g) {
            auto p = std::make_shared<Pagina>();
            p->nome = cartella + (alta ? "/alta_" : "/bassa_") + std::to_string(g);
            for (const char* tipo : {".png", ".fgl"})
                if (!std::filesystem::exists(p->nome + tipo)) throw std::runtime_error(p->nome + tipo + ": non c'è, rifare il foglio con tools/stile/fogli.py");
            u.pagine_[alta][static_cast<std::size_t>(g)] = std::move(p);
        }
    return u;
}

FoglioAuto FoglioAuto::carica(const std::string& cartella) {
    FoglioAuto u = apri(cartella);
    std::vector<std::pair<bool, int>> da_leggere;
    for (const bool alta : {false, true})
        for (int g = 0; g < scala_sprite::GRADINI; ++g)
            if (u.pagine_[alta][static_cast<std::size_t>(g)]) da_leggere.emplace_back(alta, g);
    std::atomic<std::size_t> prossima{0};
    const auto lettore = [&] { for (std::size_t i; (i = prossima++) < da_leggere.size();) u.pagina(da_leggere[i].first, da_leggere[i].second); };
    std::vector<std::future<void>> altri;
    for (unsigned k = 1; k < std::clamp(std::thread::hardware_concurrency(), 1u, 8u); ++k) altri.push_back(std::async(std::launch::async, lettore));
    lettore();
    for (auto& a : altri) a.get();
    return u;
}

const FoglioAuto::Pagina& FoglioAuto::pagina(bool alta, int gradino) const {
    Pagina& p = *pagine_[alta][static_cast<std::size_t>(gradino)];
    std::call_once(p.letta, [&p] { leggi(p); });
    return p;
}

std::size_t FoglioAuto::viste() const {
    std::size_t n = 0;
    for (const auto& meta : pagine_)
        for (const auto& p : meta) n += p ? p->viste.size() : 0;
    return n;
}

void FoglioAuto::leggi(Pagina& p) {
    const auto angoli = scala_sprite::angoli();
    p.foglio = Immagine::png(p.nome + ".png"), p.viste.assign(angoli.size(), {});
    struct Strati { std::vector<Vignetta> comuni; std::map<std::string, std::vector<Vignetta>> propri; };   // ombra e gomme valgono per ogni cerchio
    std::vector<Strati> strati(angoli.size());
    std::size_t disegni = 0, scocche = 0;
    for (const auto& r : elenco(p.nome + ".fgl")) {
        if (r.size() < 8) throw std::runtime_error(p.nome + ".fgl: riga incompleta");
        const float a = std::stof(r[0]);
        const auto k = std::find_if(angoli.begin(), angoli.end(), [&](float x) { return std::abs(x - a) < 0.01f; });
        if (k == angoli.end()) throw std::runtime_error(p.nome + ".fgl: angolo fuori scala (" + r[0] + ")");
        const auto i = static_cast<std::size_t>(k - angoli.begin());
        const Vignetta q = vignetta(r, 2, p.foglio, p.nome + ".fgl");
        if (r[1] == "scocca") { p.viste[i].scocca = q, ++scocche; continue; }
        if (r[1] == "ombra" || r[1] == "gomme") { strati[i].comuni.push_back(q); continue; }
        strati[i].propri[r[1]].push_back(q);   // ruote, ruote_mosse, ruote1, ruote1_mosse, ruote2 …
        disegni = std::max(disegni, static_cast<std::size_t>(r[1].size() > 5 && r[1][5] >= '1' && r[1][5] <= '9' ? r[1][5] - '0' : 0) + 1);
    }
    if (scocche != angoli.size()) throw std::runtime_error(p.nome + ".fgl: mancano delle viste, rifare il foglio con tools/stile/fogli.py");
    for (std::size_t i = 0; i < angoli.size(); ++i) {
        Vista& v = p.viste[i];
        v.cerchi.resize(disegni);
        for (std::size_t d = 0; d < disegni; ++d)
            for (std::size_t mosse = 0; mosse < 2; ++mosse) {   // chi non ha strati suoi è uguale alle gomme e basta: da certi angoli il cerchio non si vede
                auto& w = v.cerchi[d][mosse];
                w = strati[i].comuni;
                const auto q = strati[i].propri.find("ruote" + (d ? std::to_string(d) : "") + (mosse ? "_mosse" : ""));
                if (q != strati[i].propri.end()) w.insert(w.end(), q->second.begin(), q->second.end());
                if (w.empty()) throw std::runtime_error(p.nome + ".fgl: mancano delle ruote, rifare il foglio con tools/stile/fogli.py");
            }
    }
}

FoglioAuto::Scelta FoglioAuto::scegli(bool alta, float gradi, float misura) const {
    static const auto ANGOLI = scala_sprite::angoli();
    int g = std::max(0, static_cast<int>(std::lround(2.0f * std::log2(133.0f / std::max(misura, 0.01f)))));
    if (alta && g >= scala_sprite::GRADINI_ALTI) alta = false;
    g = std::clamp(g, alta ? scala_sprite::PRIMO_ALTO : 0, scala_sprite::GRADINI - 1);
    const Pagina& p = pagina(alta, g);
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
