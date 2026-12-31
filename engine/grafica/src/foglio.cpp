#include "grafica/foglio.hpp"
#include "grafica/dati.hpp"

#include <algorithm>
#include <charconv>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <map>
#include <optional>
#include <set>
#include <sstream>
#include <stdexcept>

#include "grafica/scala_sprite.hpp"
#include "grafica/strizza.hpp"

namespace octane {

Tinte tinte_uguali() {
    Tinte t{};
    for (std::size_t i = 0; i < 256; ++i) t[i] = static_cast<std::uint8_t>(i);
    return t;
}

namespace {
template <bool SOLO_OMBRA>
void stendi(Tela& t, const Immagine& f, const Vignetta& v, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra) {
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
        if (c == 1) d = ombra[d];
        else if (!SOLO_OMBRA && c > 1) d = tinte[c];
    };
    const std::int16_t* fondi = t.fondi();
    if (fondi && std::all_of(fondi + xa, fondi + xb, [&](int q) { return q <= y0 - 32; })) return;   // tutto dietro il terreno
    if (fondi && std::all_of(fondi + xa, fondi + xb, [&](int q) { return q >= std::min(fondo, y1 + 32); })) fondi = nullptr;
    if (dritta && fondi) {
        for (int y = std::max(r.y, y0), yb = std::min(fondo, y1); y < yb; ++y) {
            const std::uint8_t* q = f.riga(v.y + std::clamp(riga(y), 0, v.h - 1));
            std::uint8_t* d = t.riga(y);
            for (int x = xa; x < xb; ++x) if (y < fondi[x]) pixel(d[x], q[col[static_cast<std::size_t>(x - xa)]]);
        }
        return;
    }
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
        for (int y = std::max(r.y, y0 + giu[k]), yb = std::min({fondo, y1 + giu[k], fondi ? static_cast<int>(fondi[x]) : 1 << 20}); y < yb; ++y)
            pixel(t.riga(y)[x], f.at(col[k], v.y + std::clamp(riga(y - giu[k]), 0, v.h - 1)));
    }
}
}  // namespace

void incolla(Tela& t, const Immagine& f, const Vignetta& v, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra) { stendi<false>(t, f, v, p, tinte, ombra); }

void incolla_ombra(Tela& t, const Immagine& f, const std::vector<Vignetta>& strati, const Posa_sprite& p, const Tinte& ombra) {
    for (const Vignetta& v : strati) stendi<true>(t, f, v, p, ombra, ombra);
}

void incolla(Tela& t, const Immagine& f, const std::vector<Vignetta>& strati, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra) {
    for (const Vignetta& v : strati) incolla(t, f, v, p, tinte, ombra);
}

namespace {

std::vector<std::vector<std::string>> elenco(const std::string& percorso) {
    std::ifstream f(dato(percorso));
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
    const auto n = [&](std::size_t i) {
        int q = 0;
        const char *a = r[da + i].data(), *b = a + r[da + i].size();
        if (const auto [fin, e] = std::from_chars(a, b, q); e != std::errc{} || fin != b) throw std::runtime_error(percorso + ": «" + r[0] + " " + r[1] + "»: " + r[da + i] + " non è un numero intero");
        return q;
    };
    const Vignetta v{n(0), n(1), n(2), n(3), n(4), n(5)};
    if (!sta_nel_foglio(v, f)) throw std::runtime_error(percorso + ": «" + r[0] + " " + r[1] + "» esce dal foglio");
    return v;
}

float misura(const std::vector<std::string>& r, const std::string& percorso) {   // pixel per metro
    float v = 0;
    try { v = std::stof(r[1]); } catch (const std::exception&) {}
    if (!(v >= 0.01f && v <= 10000.0f)) throw std::runtime_error(percorso + ": «" + r[0] + "»: la misura " + r[1] + " non va bene");
    return v;
}

}  // namespace

struct FoglioAuto::Pagina {
    std::string nome;
    std::once_flag letta;
    std::optional<FoglioStretto> stretto;   // solo mentre si legge
    FoglioDisteso disteso;
    std::vector<Vista> viste;

    void apri() {
        if (c_e_dato(nome + ".png")) disteso = leggi_disteso(nome);
        else stretto.emplace(leggi_file(nome + ".fgs"));
    }
    int blocchi() const { return stretto ? stretto->blocchi() : 0; }
    void monta() {
        if (stretto) disteso = std::move(stretto->foglio()), stretto.reset();
        const auto angoli = scala_sprite::angoli();
        viste.assign(angoli.size(), {});
        struct Strati { std::vector<Vignetta> comuni; std::map<std::string, std::vector<Vignetta>> propri; };   // ombra e gomme valgono per ogni cerchio
        std::vector<Strati> strati(angoli.size());
        std::size_t disegni = 0, scocche = 0, tagliate = 0;
        for (const Disegno& d : disteso.disegni) {
            const auto k = std::find_if(angoli.begin(), angoli.end(), [&](float x) { return std::abs(x - d.angolo) < 0.01f; });
            if (k == angoli.end()) throw std::runtime_error("angolo fuori scala (" + std::to_string(d.angolo) + ")");
            const auto i = static_cast<std::size_t>(k - angoli.begin());
            if (d.strato == "scocca") { viste[i].scocca = d.v, ++scocche; continue; }
            if (d.strato == "tagliata") { viste[i].tagliata = d.v, ++tagliate; continue; }
            if (d.strato == "guida") { viste[i].guida.push_back(d.v); continue; }
            if (d.strato == "capote") { viste[i].capote.push_back(d.v); continue; }
            if (d.strato == "ombra" || d.strato == "gomme") { strati[i].comuni.push_back(d.v); continue; }
            strati[i].propri[d.strato].push_back(d.v);   // ruote, ruote_mosse, ruote1, ruote1_mosse, ruote2 …
            disegni = std::max(disegni, static_cast<std::size_t>(d.strato.size() > 5 && d.strato[5] >= '1' && d.strato[5] <= '9' ? d.strato[5] - '0' : 0) + 1);
        }
        if (scocche != angoli.size() || (tagliate && tagliate != angoli.size())) throw std::runtime_error("mancano delle viste, rifare il foglio con tools/stile/fogli.py");
        for (std::size_t i = 0; i < angoli.size(); ++i) {
            Vista& v = viste[i];
            v.cerchi.resize(disegni);
            for (std::size_t d = 0; d < disegni; ++d)
                for (std::size_t mosse = 0; mosse < 2; ++mosse) {   // chi non ha strati suoi è uguale alle gomme e basta: da certi angoli il cerchio non si vede
                    auto& w = v.cerchi[d][mosse];
                    w = strati[i].comuni;
                    const auto q = strati[i].propri.find("ruote" + (d ? std::to_string(d) : "") + (mosse ? "_mosse" : ""));
                    if (q != strati[i].propri.end()) w.insert(w.end(), q->second.begin(), q->second.end());
                    if (w.empty()) throw std::runtime_error("mancano delle ruote, rifare il foglio con tools/stile/fogli.py");
                }
        }
    }
    template <class F> void provaci(F f) try { f(); } catch (const std::runtime_error& e) {   // chi sbaglia dice quale foglio
        const std::string che = e.what();
        throw std::runtime_error(che.find(nome) == std::string::npos ? nome + ": " + che : che);
    }
};

FoglioAuto FoglioAuto::apri(const std::string& cartella) {
    FoglioAuto u;
    for (const bool alta : {false, true})
        for (int g = alta ? scala_sprite::PRIMO_ALTO : 0; g < (alta ? scala_sprite::GRADINI_ALTI : scala_sprite::GRADINI); ++g) {
            auto p = std::make_shared<Pagina>();
            p->nome = cartella + (alta ? "/alta_" : "/bassa_") + std::to_string(g);
            const auto ha = [&](const char* tipo) { return c_e_dato(p->nome + tipo); };
            if (ha(".png") ? !ha(".fgl") : !ha(".fgs")) throw std::runtime_error(p->nome + (ha(".png") ? ".fgl" : ".fgs") + ": non c'è, rifare il foglio con tools/stile/fogli.py");
            u.pagine_[alta][static_cast<std::size_t>(g)] = std::move(p);
        }
    return u;
}

FoglioAuto FoglioAuto::carica(const std::string& cartella) {
    FoglioAuto u = apri(cartella);
    std::vector<Pagina*> pagine;
    for (std::size_t g = 0; g < scala_sprite::GRADINI; ++g)   // le grandi per prime, così nessuno resta ad aspettare l'ultima
        for (const std::size_t alta : {0u, 1u})
            if (u.pagine_[alta][g]) pagine.push_back(u.pagine_[alta][g].get());
    const auto tante = [](const auto& v) { return static_cast<int>(v.size()); };
    leggi_insieme(tante(pagine), [&](int i) { Pagina& p = *pagine[static_cast<std::size_t>(i)]; p.provaci([&] { p.apri(); }); });
    std::vector<std::pair<Pagina*, int>> blocchi;
    for (Pagina* p : pagine)
        for (int k = 0; k < p->blocchi(); ++k) blocchi.emplace_back(p, k);
    leggi_insieme(tante(blocchi), [&](int i) { const auto [p, k] = blocchi[static_cast<std::size_t>(i)]; p->provaci([p, k] { p->stretto->distendi(k); }); });
    for (Pagina* p : pagine) std::call_once(p->letta, [p] { p->provaci([p] { p->monta(); }); });
    return u;
}

const FoglioAuto::Pagina& FoglioAuto::pagina(bool alta, int gradino) const {
    Pagina& p = *pagine_[alta][static_cast<std::size_t>(gradino)];
    std::call_once(p.letta, [&p] {
        p.provaci([&p] {
            p.apri();
            leggi_insieme(p.blocchi(), [&p](int k) { p.stretto->distendi(k); });
            p.monta();
        });
    });
    return p;
}

std::size_t FoglioAuto::viste() const {
    std::size_t n = 0;
    for (const auto& meta : pagine_)
        for (const auto& p : meta) n += p ? p->viste.size() : 0;
    return n;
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
    return {&p.disteso.im, &p.viste[meglio], scala_sprite::misura(g)};
}

// I fotogrammi di una cosa che si muove (folla_1_0, folla_1_1 …) uno dopo l'altro, come li conta chi li disegna: un foglio rifatto o aggiunto può averli sparsi.
// Il primo resta dov'è e gli altri lo seguono; tutto il resto non si sposta
void FoglioCose::accosta() {
    std::map<std::string, std::size_t> dove;
    for (std::size_t i = 0; i < cose_.size(); ++i) dove.emplace(cose_[i].nome, i);   // con due voci uguali vale la prima, come in trova()
    const auto numero = [&](const std::string& base, int k) { const auto q = dove.find(base + std::to_string(k)); return q == dove.end() ? cose_.size() : q->second; };
    std::vector<std::size_t> ordine;
    std::vector<bool> messa(cose_.size(), false);
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const std::string& n = cose_[i].nome;
        if (n.size() > 2 && n.compare(n.size() - 2, 2, "_0") == 0)
            for (int k = 0; numero(n.substr(0, n.size() - 1), k) < cose_.size(); ++k) messa[numero(n.substr(0, n.size() - 1), k)] = true;
    }
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const std::string& n = cose_[i].nome;
        if (dove.at(n) != i) continue;
        if (!messa[i]) { ordine.push_back(i); continue; }
        if (n.compare(n.size() - 2, 2, "_0") == 0)
            for (int k = 0; numero(n.substr(0, n.size() - 1), k) < cose_.size(); ++k) ordine.push_back(numero(n.substr(0, n.size() - 1), k));
    }
    std::vector<Cosa> v;
    v.reserve(ordine.size());
    for (const std::size_t i : ordine) v.push_back(std::move(cose_[i]));
    cose_ = std::move(v);
}

FoglioCose FoglioCose::carica(const std::string& base) {
    FoglioCose u;
    u.foglio_ = Immagine::png(base + ".png");
    for (const auto& r : elenco(base + ".fgl")) {
        if (r.size() < 8) throw std::runtime_error(base + ".fgl: riga incompleta");
        if (u.cose_.empty() || u.cose_.back().nome != r[0]) u.cose_.push_back({r[0], {}});
        u.cose_.back().misure.emplace_back(misura(r, base + ".fgl"), vignetta(r, 2, u.foglio_, base + ".fgl"));
    }
    // Una mod può aggiungere disegni senza rifare il foglio: «piloti+gino.png» e «piloti+gino.fgl» si attaccano sotto. Con lo stesso nome vincono loro
    const std::string cartella = base.substr(0, base.rfind('/')), nome = base.substr(cartella.size() + 1) + "+";
    for (const std::string& f : elenco_dati(cartella, ".fgl")) {
        if (f.compare(cartella.size() + 1, nome.size(), nome) != 0) continue;
        const Immagine im = Immagine::png(f.substr(0, f.size() - 4) + ".png");
        const int larga = std::max(u.foglio_.w, im.w), sotto = u.foglio_.h;
        Immagine tutto;
        tutto.w = larga, tutto.h = sotto + im.h, tutto.px.assign(static_cast<std::size_t>(larga) * static_cast<std::size_t>(tutto.h), 0);
        for (int y = 0; y < tutto.h; ++y) {
            const Immagine& da = y < sotto ? u.foglio_ : im;
            std::copy_n(da.riga(y < sotto ? y : y - sotto), da.w, tutto.px.begin() + static_cast<std::ptrdiff_t>(y) * larga);
        }
        u.foglio_ = std::move(tutto);
        std::set<std::string> rifatte;
        for (const auto& r : elenco(f)) {
            if (r.size() < 8) throw std::runtime_error(f + ": riga incompleta");
            Vignetta v = vignetta(r, 2, im, f);
            v.y += sotto;
            auto c = std::find_if(u.cose_.begin(), u.cose_.end(), [&](const Cosa& x) { return x.nome == r[0]; });
            if (c == u.cose_.end()) c = u.cose_.insert(c, {r[0], {}});
            if (rifatte.insert(r[0]).second) c->misure.clear();   // al posto di quella che c'era: chi viene dopo non si sposta
            c->misure.emplace_back(misura(r, f), v);
        }
    }
    u.accosta();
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
