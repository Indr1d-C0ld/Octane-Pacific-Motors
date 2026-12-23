#include "grafica/pista.hpp"

#include <algorithm>
#include <cmath>
#include <map>
#include <mutex>
#include <numbers>

#include "grafica/palette.hpp"
#include "grafica/rumore.hpp"

namespace octane {

namespace {

constexpr float PIG = std::numbers::pi_v<float>;
constexpr float ASFALTO_A = 5.4f, CORDOLO = 5.95f, FILO = 5.05f, ALTO_PARAPETTO = 0.86f;
constexpr float LAMPADE[9] = {0.62f, 0.90f, 1.18f, 1.46f, 1.74f, 2.02f, 2.30f, 2.56f, 2.76f};   // m da terra: gli stessi di tools/stile/pista.py

std::uint8_t I(int rampa, int tono) { return static_cast<std::uint8_t>(rampa * 16 + std::clamp(tono, 0, 15)); }
std::uint32_t U(int v) { return static_cast<std::uint32_t>(v); }
int pavimento(float v) { return static_cast<int>(std::floor(v)); }

// La gomma lasciata dalle partenze, da 0 a 1: tanta sulla linea, sempre meno verso l'arrivo
float gommata(float s) {
    const float x = s - Pista::PARTENZA;
    return x < -16 ? 0.0f : x < 0 ? 0.65f : std::max(0.15f, std::exp(-x / 75.0f)) * (x < 480 ? 1.0f : 0.0f);
}

}  // namespace

Pista::Pista(const Percorso& p, std::uint32_t seme) : Luogo({-CORSIA, CORSIA, 12.03f, 0.45f, -7.6f, 7.6f, true}), p_(p), seme_(seme) {
    bordi_ = {{1, -PARAPETTO, true, 0, p.lunghezza()}, {2, PARAPETTO, true, 0, p.lunghezza()}};
    arreda();
}

void Pista::arreda() {
    std::uint32_t n = seme_;
    const auto caso = [&] { return sorte(++n, 55); };
    const auto uno = [&](const char* base, int quanti) { return std::string(base) + std::to_string(1 + static_cast<int>(caso() * 0.999f * static_cast<float>(quanti))); };
    const auto fuori = [&](float s, float d, float z, std::string nome, bool gira = false) { fuori_.push_back({s, d, z, std::move(nome), -1, -1, gira}); };
    // le tribune: a sinistra lunghe, a destra solo vicino alla partenza. «tribuna» si vede di fianco, «scorcio» dalla pista
    int k = 0;
    for (float s = PARTENZA - 38; s < PARTENZA + 235; s += 12.7f, ++k) {
        if (k == 3) { fuori(s, 12.5f, 0, "torre"); continue; }        // sulla linea ci stanno i cronometristi
        fuori(s, 10.4f, 0, "tribuna_" + std::to_string(1 + k % 3) + "_"), fuori(s - 6, 9.6f, 0, "scorcio_" + std::to_string(1 + k % 2) + "_");
    }
    for (float s = PARTENZA - 25; s < PARTENZA + 150; s += 12.7f, ++k) fuori(s - 6, -9.6f, 0, "scorcio_" + std::to_string(1 + k % 2) + "_", true);
    for (const float d : {17.5f, -17.5f})
        for (float s = 45; s < 720; s += 62) fuori(s + (d > 0 ? 0.0f : 31.0f), d, 0, "traliccio");
    for (float s = PARTENZA + 246; s < 560; s += 5.0f + 9.0f * caso()) fuori(s, 7.9f + 1.4f * caso(), 0, uno("gente_", 3), caso() < 0.5f);
    for (float s = PARTENZA + 160; s < 560; s += 6.0f + 12.0f * caso()) fuori(s, -7.9f - 1.4f * caso(), 0, uno("gente_", 3), caso() < 0.5f);
    for (const float s : {PARTENZA - 47, PARTENZA + 240, 505.0f, 511.0f, 518.0f}) fuori(s, 8.6f, 0, "balle"), fuori(s + 3, -8.6f, 0, "balle", true);
    for (float s = 8; s < 1140; s += 15.0f + 22.0f * caso()) {
        const float lato = caso() < 0.5f ? 1.0f : -1.0f;
        fuori(s, lato * (21.0f + 9.0f * caso()), 0, uno("palma_", 3), caso() < 0.5f);
        if (s > 560 || caso() < 0.3f) fuori(s + 5, -lato * (12.0f + 14.0f * caso()), 0, caso() < 0.6f ? uno("cespuglio_", 3) : uno("cipresso_", 2));
    }
    for (float s = 600; s < 1140; s += 55 + 40 * caso()) fuori(s, caso() < 0.5f ? 15.0f : -15.0f, 0, uno("cartellone_", 4));
    fuori(PARTENZA + QUARTO, 0, 0, "arrivo");
    // sul parapetto: la pubblicità, e i cartelli delle distanze
    for (float s = 20; s < 620; s += 6.3f) fuori(s, PARAPETTO + 0.02f, 0, uno("pubblicita_", 5));
    for (const auto& [m, nome] : {std::pair{18.288f, "piedi_60"}, std::pair{100.584f, "piedi_330"}, std::pair{201.168f, "piedi_660"}, std::pair{304.8f, "piedi_1000"}})
        fuori(PARTENZA + m, 7.3f, 0, nome), fuori(PARTENZA + m, -7.3f, 0, nome);
    dentro_.push_back({PARTENZA + 2.4f, 0, 0, "mossiere_"});
    std::stable_sort(fuori_.begin(), fuori_.end(), [](const Cosa& a, const Cosa& b) { return a.s < b.s; });
}

void Pista::carica_sprite(const std::string& cartella) {
    static std::mutex m;
    static std::map<std::string, std::weak_ptr<const Disegni>> letti;
    {
        const std::lock_guard blocco(m);
        d_ = letti[cartella].lock();
        if (!d_) letti[cartella] = d_ = std::make_shared<const Disegni>(Disegni{FoglioCose::carica(cartella + "/pista"), FoglioCose::carica(cartella + "/paesaggio"), Immagine::png(cartella + "/pista_cielo.png")});
    }
    for (auto* v : {&fuori_, &dentro_})
        for (Cosa& c : *v) {
            if (c.nome.ends_with('_')) c.id = d_->foglio.trova(c.nome + "0"), c.altra = d_->foglio.trova(c.nome + "1");
            else if (c.nome.starts_with("palma") || c.nome.starts_with("ce") || c.nome.starts_with("cip") || c.nome.starts_with("cartellone")) c.id = -2 - d_->paesaggio.trova(c.nome);   // sotto -1: dall'altro foglio
            else c.id = d_->foglio.trova(c.nome);
        }
    albero_ = d_->foglio.trova("albero"), albero_fianco_ = d_->foglio.trova("albero_fianco");
}

// Il pubblico: ogni tribuna si agita per conto suo, tanto più spesso quanto più la gara lo tiene in piedi. Il mossiere alza il braccio con le gialle
int Pista::disegno(const Cosa& c, double tempo) const {
    if (c.altra < 0) return c.id;
    if (c.nome[0] == 'm') return (segnali_.lampade[0] | segnali_.lampade[1]) & (0x1fu << gialla_5 | 1u << verde) ? c.altra : c.id;
    const auto battito = U(static_cast<int>(tempo * 5.0)), chi = U(static_cast<int>(c.s * 3) + (c.d < 0 ? 7000 : 0));
    return sorte(chi, battito) < 0.12f + 0.55f * segnali_.folla ? c.altra : c.id;
}

void Pista::metti(Tela& t, const Cosa& c, const Sguardo& g, double tempo, const Tinte& ombra) const {
    static const Tinte UGUALI = tinte_uguali();
    V3 p = p_.punto_a(c.s, c.d);
    p.z += c.z;
    const auto q = g.proietta(p);
    if (q.lontano < 2.2f || q.misura < 0.6f) return;
    if (std::abs(q.x - g.cx) > static_cast<float>(g.campo.w) * 0.5f + 18 * q.misura) return;
    const int id = disegno(c, tempo);
    (id < -1 ? d_->paesaggio : d_->foglio).incolla(t, id < -1 ? -2 - id : id, q.misura, {q.x, q.y, 1, 0, 1 << 20, c.specchiata}, UGUALI, ombra);
}

// Le lampade accese: disco pieno, cuore chiaro e un alone a scacchiera. Da lontano resta un punto di colore
void Pista::lampade(Tela& t, float x, float y, float misura) const {
    for (int l = 0; l < 2; ++l)
        for (int i = 0; i < 9; ++i) {
            if (!(segnali_.lampade[static_cast<std::size_t>(l)] >> i & 1u)) continue;
            const std::uint8_t pieno = i == rossa ? I(LUCI, 4) : i == verde ? tinta::VERDE : i >= in_posizione ? I(LUCI, 13) : I(LUCI, 9), cuore = i == rossa ? I(LUCI, 5) : I(LUCI, 15), alone = i == rossa ? I(LUCI, 2) : i == verde ? I(VERDE, 7) : I(PAGLIA, 7);
            const float cx = x + (l == 0 ? 0.21f : -0.21f) * misura, cy = y - LAMPADE[i] * misura;
            const int n = i >= in_posizione ? 2 : 1;
            for (int k = 0; k < n; ++k) {
                const float xx = cx + (n == 2 ? (k ? 0.07f : -0.07f) * misura : 0.0f), r = std::max(0.8f, (n == 2 ? 0.045f : 0.105f) * misura), a = r * (n == 2 ? 1.5f : 1.75f);
                for (int yy = static_cast<int>(cy - a); yy <= static_cast<int>(cy + a) + 1; ++yy)
                    for (int xp = static_cast<int>(xx - a); xp <= static_cast<int>(xx + a) + 1; ++xp) {
                        const float dx = static_cast<float>(xp) + 0.5f - xx, dy = static_cast<float>(yy) + 0.5f - cy, d = std::sqrt(dx * dx + dy * dy);
                        if (d < r) t.pixel(xp, yy, d < r * 0.55f && r > 2 ? cuore : pieno);
                        else if (d < a && r > 1.5f && (xp + yy) % 2 == 0) t.pixel(xp, yy, alone);
                    }
            }
        }
}

void Pista::albero_di_fronte(Tela& t, int x, int y, float misura) const {
    static const Tinte UGUALI = tinte_uguali();
    d_->foglio.incolla(t, albero_, misura, {static_cast<float>(x), static_cast<float>(y)}, UGUALI, UGUALI);
    lampade(t, static_cast<float>(x), static_cast<float>(y), misura);
}

// ---------------------------------------------------------------- la pista, una riga alla volta

void Pista::riga(Tela& t, const Sguardo& g, int y, float xc, float verso_k, float s, float passo_s, float misura) const {
    std::uint8_t* r = t.riga(y);
    const float lontano = g.focale / misura, k = std::abs(verso_k);
    const auto x = [&](float d) { return xc - verso_k * d; };
    const auto fra = [&](float d0, float d1, std::uint8_t c) { striscia(r, g.campo, x(d0), x(d1), c); };
    const auto passa = [&](float qui, float largo) { return s + passo_s * 0.5f >= qui - largo * 0.5f && s - passo_s * 0.5f < qui + largo * 0.5f; };   // questa riga tocca una linea di traverso?
    const float alto = 12.0f * misura / lontano;
    const int alterna = alto > 2.0f ? pavimento(s / 6.0f) & 1 : 0, aria = lontano < 70 ? 0 : lontano < 150 ? 1 : lontano < 300 ? 2 : 3;
    // campo secco, poi la banchina, il cordolo bianco e rosso, l'asfalto
    striscia(r, g.campo, -1e5f, 1e5f, I(TERRA, 2 + alterna + aria));
    fra(PARAPETTO, -PARAPETTO, I(ASFALTO, 5 + aria + (pavimento(s / 3.0f) & 1)));
    const bool rosso = pavimento(s / 2.0f) & 1;
    const std::uint8_t cordolo = alto > 0.8f ? (rosso ? I(LUCI, 3 - (aria > 1)) : I(NEUTRO, 13 - aria)) : I(NUVOLE, 9);
    fra(CORDOLO, ASFALTO_A, cordolo), fra(-ASFALTO_A, -CORDOLO, cordolo);
    const int base = 4 + aria + alterna;
    fra(ASFALTO_A, -ASFALTO_A, I(ASFALTO, base));
    // la gomma: due binari scuri per corsia, con i bordi mangiati
    if (misura > 6)
        for (const float c : {CORSIA, -CORSIA}) {
            const float q = gommata(s), largo = 0.16f + 0.26f * q, dente = 0.10f * (sorte(U(pavimento(s * 3)), 9) - 0.5f);
            if (q > 0.35f) fra(c + 0.55f, c - 0.55f, I(ASFALTO, base - 1));
            for (const float a : {0.74f, -0.74f}) fra(c + a + largo + dente, c + a - largo + dente, I(ASFALTO, q > 0.5f ? 1 : q > 0.25f ? 2 : base - 1));
        }
    if (misura > 9) {                                    // giunti e rappezzi
        const int lastra = pavimento(s / 15.0f);
        if (passa(static_cast<float>(lastra) * 15.0f + 7.5f, 0.05f)) fra(ASFALTO_A, -ASFALTO_A, I(ASFALTO, 2));
        const float a = sorte(U(lastra), 5), q = s / 15.0f - static_cast<float>(lastra);
        if (a > 0.7f && q > 0.2f && q < 0.5f) { const float d = -4.6f + 8.0f * sorte(U(lastra), 6); fra(d + 0.9f, d, I(ASFALTO, 2)); }
    }
    const float filo = std::max(0.12f, 0.9f / k);
    const std::uint8_t bianco = I(NEUTRO, aria > 1 ? 9 : 13);
    fra(FILO + filo * 0.5f, FILO - filo * 0.5f, bianco), fra(-FILO + filo * 0.5f, -FILO - filo * 0.5f, bianco);
    fra(filo * 0.75f, -filo * 0.75f, I(PAGLIA, aria > 1 ? 9 : 11));   // la mezzeria gialla
    // le linee di traverso: partenza e arrivo
    if (passa(PARTENZA - 0.18f, 0.06f)) fra(FILO, -FILO, I(NEUTRO, 9));
    if (passa(PARTENZA, 0.16f)) fra(FILO, -FILO, I(NEUTRO, 14));
    const float al = s - (PARTENZA + QUARTO);
    if (std::abs(al) < 1.0f + passo_s * 0.5f)
        for (int i = 0; i < 20; ++i) fra(ASFALTO_A - 0.54f * static_cast<float>(i), ASFALTO_A - 0.54f * static_cast<float>(i + 1), (i + pavimento(al / 0.5f)) & 1 ? I(NEUTRO, 14) : I(SISTEMA, 6));
}

// Il parapetto: una fascia rossa e bianca in cima, cemento chiaro sotto. Colonna per colonna, perché fugge verso l'arrivo
void Pista::parapetto(Tela& t, const Sguardo& g, float d) const {
    const float c = std::cos(g.dir), s = std::sin(g.dir), h = g.pos.z - p_.in(1).p.z;
    for (int x = g.campo.x; x < g.campo.x + g.campo.w; ++x) {
        const float q = (static_cast<float>(x) + 0.5f - g.cx) / g.focale, verso = s - c * q;      // quanto si sposta di lato per ogni metro in avanti
        if (std::abs(verso) < 1e-4f) continue;
        const float z = (d - g.pos.y) / verso;
        if (z < 0.8f || z > 700) continue;
        const float ss = g.pos.x + z * (c + s * q), m = g.focale / z;
        if (ss < 0 || ss > p_.lunghezza()) continue;
        const int y0 = static_cast<int>(std::lround(g.orizzonte + (h - ALTO_PARAPETTO) * m)), y1 = static_cast<int>(std::lround(g.orizzonte + h * m)), n = std::max(1, y1 - y0);
        const bool rosso = pavimento(ss / 2.0f) & 1, giunto = m > 14 && ss - 4.0f * std::floor(ss / 4.0f) < 1.6f / m;
        const int aria = z < 70 ? 0 : z < 150 ? 1 : 2, buio = d < 0 ? 2 : 0;                       // il lato destro è in controluce
        const bool fitto = m < 5;                                                                  // da lontano le bande non si leggono: una tinta sola
        for (int y = std::max(g.campo.y, y0); y < std::min(g.campo.y + g.campo.h, y1); ++y) {
            const int f = (y - y0) * 12 / n;
            std::uint8_t col;
            if (y == y0) col = I(PAGLIA, 13 - buio);
            else if (f < 4) col = fitto ? I(NUVOLE, 9) : rosso ? I(LUCI, 3 - (aria > 1) - (d < 0)) : I(NEUTRO, 13 - aria - buio);
            else if (f == 4) col = I(ASFALTO, 3);
            else col = giunto ? I(NEUTRO, 5) : I(NEUTRO, 9 - buio - (f > 9 ? 2 : 0));
            t.riga(y)[x] = col;
        }
    }
}

void Pista::disegna(Tela& t, const Sguardo& g, float, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    stendi_fondale(t, d_->fondale, g, SOLE);
    const float c = std::cos(g.dir), si = std::sin(g.dir), h = g.pos.z - p_.in(1).p.z, verso = c < 0 ? -1.0f : 1.0f;
    for (int y = std::max(g.campo.y, static_cast<int>(std::lround(g.orizzonte))); y < g.campo.y + g.campo.h; ++y) {
        const float giu = std::max(0.35f, static_cast<float>(y) + 0.5f - g.orizzonte), m = giu / h, z = g.focale / m;
        // lungo questa riga lo scarto cambia di 1/k metri a pixel; l'asse della pista cade in xc
        const float k = m / (std::abs(c) > 0.2f ? c : 0.2f * verso), xc = g.cx + k * (g.pos.y + z * si);
        riga(t, g, y, xc, k, g.pos.x + z * c + si * (g.pos.y + z * si) / (std::abs(c) > 0.2f ? c : 0.2f * verso), z / giu, m);
    }
    // prima quello che sta oltre i parapetti, dal più lontano; poi i parapetti; poi quello che sta sulla pista
    const auto tutte = [&](const std::vector<Cosa>& v) {
        if (verso > 0) for (auto i = v.rbegin(); i != v.rend(); ++i) { if (!i->nome.starts_with("tribuna")) metti(t, *i, g, tempo, ombra); }
        else for (const Cosa& i : v) if (!i.nome.starts_with("tribuna")) metti(t, i, g, tempo, ombra);
    };
    tutte(fuori_);
    parapetto(t, g, PARAPETTO), parapetto(t, g, -PARAPETTO);
    scena.push_back({ALBERO, [&](Tela& u, int) {
                         const auto q = g.proietta(p_.punto_a(ALBERO, 0));
                         if (q.lontano < 1.6f || std::abs(q.x - g.cx) > static_cast<float>(g.campo.w) * 0.5f + q.misura) return;
                         static const Tinte UGUALI = tinte_uguali();
                         d_->foglio.incolla(u, albero_, q.misura, {q.x, q.y}, UGUALI, ombra);
                         if (verso > 0) lampade(u, q.x, q.y, q.misura);
                     }});
    for (const Cosa& d : dentro_) scena.push_back({d.s, [&, d](Tela& u, int) { metti(u, d, g, tempo, ombra); }});
    std::stable_sort(scena.begin(), scena.end(), [&](const Comparsa& a, const Comparsa& b) { return verso * a.s > verso * b.s; });
    for (Comparsa& a : scena) a.incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

// Di fianco si guarda da destra, da oltre il parapetto: si vedono le due corsie, le tribune e la luna
void Pista::disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    static const Tinte UGUALI = tinte_uguali();
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    stendi_fondale(t, d_->fondale, g, SOLE);
    const float h = g.pos.z - p_.in(1).p.z, lato = d_occhio > 0 ? 1.0f : -1.0f;
    const auto x_di = [&](float ss, float misura) { return g.cx - lato * (ss - s) * misura; };
    const auto al = [&](float ss, float d) { const float z = std::max(0.5f, lato * (d_occhio - d)), m = g.focale / z; return Sguardo::Punto{x_di(ss, m), g.orizzonte + h * m, m, z}; };
    for (int y = g.campo.y + g.campo.h - 1; y > static_cast<int>(g.orizzonte); --y) {
        const float misura = (static_cast<float>(y) + 0.5f - g.orizzonte) / h, d = d_occhio - lato * g.focale / misura, a = std::abs(d), filo = 0.075f + 0.5f / misura;
        std::uint8_t* r = t.riga(y);
        const float da_corsia = std::abs(a - CORSIA);
        const bool binario = std::abs(da_corsia - 0.74f) < 0.24f;
        std::uint8_t col = a > PARAPETTO ? I(TERRA, a > 12 ? 2 : 3) : a > CORDOLO ? I(ASFALTO, 6) : binario ? I(ASFALTO, 2) : da_corsia < 0.5f ? I(ASFALTO, 3) : I(ASFALTO, 4);
        striscia(r, g.campo, 0, 1e5f, col);
        const float mezzo = static_cast<float>(g.campo.w) * 0.5f / misura;
        if (a > ASFALTO_A && a <= CORDOLO)
            for (int b = pavimento((s - mezzo) / 2) - 1; b <= pavimento((s + mezzo) / 2) + 1; ++b) striscia(r, g.campo, x_di(static_cast<float>(b) * 2, misura), x_di(static_cast<float>(b + 1) * 2, misura), b & 1 ? I(LUCI, 3) : I(NEUTRO, 13));
        else
            for (int m = pavimento(s - mezzo) - 1; m < static_cast<int>(s + mezzo) + 2; ++m) {   // trattini fermi a terra: sono loro a dire la velocità
                const float gomma = a < ASFALTO_A ? gommata(static_cast<float>(m)) : 0.0f;
                if (binario && gomma > 0.3f) { const float x = x_di(static_cast<float>(m), misura); striscia(r, g.campo, x, x + 1.02f * misura, I(ASFALTO, 1)); }
                for (int j = 0; j < 2; ++j) {
                    const float q = sorte(U(m), U(y * 5 + j)), lungo = (0.15f + 0.8f * sorte(U(m), U(y * 5 + j + 2000))) * misura;
                    if (q > (a < CORDOLO ? 0.13f : 0.25f)) continue;
                    const float x = x_di(static_cast<float>(m) + q * 7, misura);
                    striscia(r, g.campo, x, x + lungo, a < CORDOLO ? I(ASFALTO, j ? (binario ? 1 : 2) : 7) : a < PARAPETTO ? I(ASFALTO, j ? 4 : 8) : I(TERRA, j ? 1 : 5));
                }
            }
        if (std::abs(a - FILO) < filo) striscia(r, g.campo, 0, 1e5f, I(NEUTRO, 13));
        if (a < 0.10f + filo * 0.5f) striscia(r, g.campo, 0, 1e5f, I(PAGLIA, 11));
        if (a < FILO) {
            const auto linea = [&](float ss, float largo, std::uint8_t cc) { striscia(r, g.campo, x_di(ss - largo * 0.5f, misura), x_di(ss + largo * 0.5f, misura), cc); };
            linea(PARTENZA - 0.18f, 0.06f, I(NEUTRO, 9)), linea(PARTENZA, 0.16f, I(NEUTRO, 14));
            const float fine = PARTENZA + QUARTO;
            if (std::abs(fine - s) < mezzo + 2)
                for (int i = 0; i < 4; ++i) linea(fine - 0.75f + 0.5f * static_cast<float>(i), 0.5f, (i + pavimento(d / 0.54f)) & 1 ? I(NEUTRO, 14) : I(SISTEMA, 6));
        }
    }
    // oltre il parapetto di sinistra, dal più lontano
    std::vector<const Cosa*> v;
    for (const Cosa& c : fuori_)
        if (c.d > 5 && std::abs(c.s - s) < 60 && !c.nome.starts_with("scorcio")) v.push_back(&c);
    std::stable_sort(v.begin(), v.end(), [](const Cosa* a, const Cosa* b) { return a->d > b->d; });
    const auto incolla_cosa = [&](const Cosa& c) {
        const auto q = al(c.s, c.d);
        if (std::abs(q.x - g.cx) > static_cast<float>(g.campo.w) * 0.5f + 9 * q.misura) return;
        const int id = disegno(c, tempo);
        (id < -1 ? d_->paesaggio : d_->foglio).incolla(t, id < -1 ? -2 - id : id, q.misura, {q.x, q.y, 1, 0, 1 << 20, c.specchiata}, UGUALI, ombra);
    };
    for (const Cosa* c : v) if (c->d > PARAPETTO + 0.1f) incolla_cosa(*c);
    const float m = g.focale / (PARAPETTO - d_occhio), y0 = g.orizzonte + (h - ALTO_PARAPETTO) * m, alto = ALTO_PARAPETTO * m;
    for (int b = pavimento((s - 480 / m) / 2) - 1; b <= pavimento((s + 480 / m) / 2) + 1; ++b)
        for (int i = 0; i < static_cast<int>(alto); ++i) {
            const int f = i * 12 / std::max(1, static_cast<int>(alto));
            const float xa = x_di(static_cast<float>(b) * 2, m), xb = x_di(static_cast<float>(b + 1) * 2, m);
            striscia(t.riga(static_cast<int>(y0) + i), g.campo, xa, xb, i == 0 ? I(PAGLIA, 13) : f < 4 ? (b & 1 ? I(LUCI, 3) : I(NEUTRO, 13)) : f == 4 ? I(ASFALTO, 3) : I(NEUTRO, f > 9 ? 7 : 9));
        }
    for (const Cosa* c : v) if (c->d <= PARAPETTO + 0.1f) incolla_cosa(*c);
    const auto palo = [&](const char* nome, float ss, float d) { const auto q = al(ss, d); if (std::abs(q.x - g.cx) < 560) d_->foglio.incolla(t, d_->foglio.trova(nome), q.misura, {q.x, q.y}, UGUALI, ombra); };
    palo("arrivo_palo", PARTENZA + QUARTO, 7.9f);
    // in ordine di corsia: chi sta più lontano è già il primo della lista. L'albero sta in mezzo
    const auto albero = [&] {
        const auto q = al(ALBERO, 0);
        if (std::abs(q.x - g.cx) > 540) return;
        d_->foglio.incolla(t, albero_fianco_, q.misura, {q.x, q.y}, UGUALI, ombra);
        const unsigned accese = segnali_.lampade[0] | segnali_.lampade[1];
        for (int i = 0; i < 7; ++i)                      // di taglio si vede solo il riverbero
            if (accese >> i & 1u) t.rettangolo_pieno(static_cast<int>(q.x - 0.30f * q.misura), static_cast<int>(q.y - (LAMPADE[i] + 0.09f) * q.misura), static_cast<int>(0.14f * q.misura), static_cast<int>(0.13f * q.misura), i == rossa ? I(LUCI, 4) : i == verde ? tinta::VERDE : I(LUCI, 9));
    };
    const auto in_mezzo = [&] { for (const Cosa& c : dentro_) incolla_cosa(c); albero(); };
    for (const Comparsa& c : scena) if (c.oltre) c.incolla(t, 1 << 20);
    in_mezzo();
    for (const Comparsa& c : scena) if (!c.oltre) c.incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

}  // namespace octane
