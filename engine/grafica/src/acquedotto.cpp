#include "grafica/acquedotto.hpp"
#include "grafica/dati.hpp"

#include <cstdio>
#include <map>
#include <mutex>
#include <numbers>
#include <stdexcept>

#include "grafica/passo.hpp"
#include "grafica/rumore.hpp"
#include "toml.hpp"

namespace octane {

namespace {

constexpr float VISTA = 520.0f;                              // m: oltre c'è il fondale
constexpr float LETTO = 58.0f, SPONDA = 15.0f, ARGINE = 9.0f;   // m: mezza larghezza del fondo piano, quanto è larga la sponda, quanto è alta
constexpr float SOLE_DIR = -0.66f;                           // rad: è basso, davanti a destra, come negli altri luoghi
constexpr float SOLE_SALE = 0.27f;                           // quanto sale per ogni metro in piano: 15 gradi
constexpr float IMPOSTA = 8.2f, FRECCIA = 4.6f, CORNICE = 14.2f;   // m: dove comincia l'arco, quanto è alto, dove comincia il canale di sopra
constexpr float CEMENTO = 14.2f;                             // m dall'asse: fin qui il letto si dipinge pixel per pixel
constexpr float RIVO = -39.0f, MEZZO_RIVO = 2.6f;            // m dall'acquedotto: il filo d'acqua che resta d'estate
constexpr std::uint32_t SEME = 1968;

std::uint8_t I(int rampa, int tono) { return static_cast<std::uint8_t>(rampa * 16 + std::clamp(tono, 0, 15)); }
std::uint32_t U(int v) { return static_cast<std::uint32_t>(v); }
std::uint32_t U(float v) { return static_cast<std::uint32_t>(pavimento(v)); }
const Tinte& uguali() { static const Tinte t = tinte_uguali(); return t; }
int aria_a(float lontano) { return lontano < 80 ? 0 : lontano < 170 ? 1 : lontano < 330 ? 2 : 3; }

using Scala = std::array<std::uint8_t, 8>;
constexpr std::uint8_t K(int r, int t) { return static_cast<std::uint8_t>(r * 16 + t); }
// La pietra al sole e in ombra, dal buio alla luce
constexpr Scala SOLE{K(TERRA, 3), K(TERRA, 5), K(TERRA, 7), K(TERRA, 9), K(LUCI, 10), K(LUCI, 11), K(LUCI, 13), K(LUCI, 14)};
constexpr Scala OMBRA{K(ASFALTO, 1), K(ASFALTO, 3), K(ASFALTO, 4), K(CIELO, 0), K(ASFALTO, 7), K(CIELO, 1), K(CIELO, 2), K(CIELO, 4)};
std::uint8_t in_scala(const Scala& q, int k) { return q[static_cast<std::size_t>(std::clamp(k, 0, 7))]; }

}  // namespace

// ---------------------------------------------------------------- com'è fatto

std::string Acquedotto::nome_di(int codice) {
    char b[32];
    std::snprintf(b, sizeof b, "acquedotto_%03d", codice);
    return b;
}

Acquedotto::Strada Acquedotto::leggi(const std::string& nome, const std::string& cartella) {
    int codice = -1;
    if (std::sscanf(nome.c_str(), "acquedotto_%3d", &codice) != 1 || codice < 0) throw std::runtime_error("luogo sconosciuto «" + nome + "»");
    const std::string file = cartella + "/acquedotto.toml";
    Strada q;
    Montagna::Giornata& g = q.giornata;
    g.strada = Percorso::carica(file), g.codice = codice;
    const toml::table t = toml::parse_file(dato(file));            // se non si legge l'ha già detto carica()
    const auto numeri = [&](const char* k) {
        std::vector<float> v;
        if (const auto* a = t[k].as_array()) for (const auto& e : *a) v.push_back(e.value_or(0.0f));
        return v;
    };
    g.partenza = t["partenza"].value_or(0.0f), g.arrivo = t["arrivo"].value_or(0.0f), q.sottopassi = numeri("sottopassi");
    const std::vector<float> varchi = numeri("varchi"), limiti = numeri("limiti");
    if (!(g.partenza > 10 && g.arrivo > g.partenza + 200 && g.strada.lunghezza() > g.arrivo + 200)) throw std::runtime_error(file + ": partenza e arrivo vanno in quest'ordine, con 200 metri per fermarsi");
    if (q.sottopassi.empty() || varchi.size() != 2 || limiti.empty()) throw std::runtime_error(file + ": servono sottopassi, due varchi e almeno un limite");
    const auto seme = static_cast<std::uint32_t>(codice) * 7u + 3u;
    g.fondo = true;
    for (std::size_t i = 0; i < 2; ++i) g.varchi.push_back({varchi[i], static_cast<int>(limiti[static_cast<std::size_t>(sorte(seme, U(static_cast<int>(i))) * 0.999f * static_cast<float>(limiti.size()))])});
    // gocciolano sempre almeno due arcate: la prima si sorteggia, le altre tirano a sorte
    const auto n = q.sottopassi.size(), prima = static_cast<std::size_t>(sorte(seme, 11) * 0.999f * static_cast<float>(n));
    for (std::size_t i = 0; i < n; ++i)
        if (i == prima || i == (prima + n / 2) % n || sorte(seme, 12 + U(static_cast<int>(i))) < 0.3f) g.pozze.push_back({q.sottopassi[i] - 2 + 4 * sorte(seme, 20 + U(static_cast<int>(i))), 7.0f + 6.0f * sorte(seme, 30 + U(static_cast<int>(i)))});
    // i barili: mai in partenza, sotto un'arcata, a un varco o all'arrivo
    const int quanti = std::min(60, t["barili"].value_or(0));
    for (std::uint32_t k = 0; static_cast<int>(g.barili.size()) < quanti && k < 400; ++k) {
        const float s = g.partenza + 130 + (g.arrivo - g.partenza - 200) * sorte(seme, 100 + 2 * k), d = (sorte(seme, 101 + 2 * k) < 0.5f ? -1.0f : 1.0f) * (0.9f + 1.7f * sorte(seme, 600 + k));
        const auto vicino = [&](float dove, float quanto) { return std::abs(dove - s) < quanto; };
        if (std::any_of(q.sottopassi.begin(), q.sottopassi.end(), [&](float w) { return vicino(w, 80); }) || std::any_of(g.varchi.begin(), g.varchi.end(), [&](const auto& w) { return s > w.s - 110 && s < w.s + 30; })
            || std::any_of(g.barili.begin(), g.barili.end(), [&](const auto& w) { return vicino(w.s, 55); })) continue;
        g.barili.push_back({s, d});
    }
    std::sort(g.barili.begin(), g.barili.end(), [](const auto& a, const auto& b) { return a.s < b.s; });
    q.y = 0;
    for (const float s : q.sottopassi) q.y += g.strada.in(s).p.y / static_cast<float>(n);
    return q;
}

namespace {
// Il canale non segue la strada: è dritto come l'acquedotto, che gli corre in mezzo
void modella(const Percorso& p, float mezzo, Rilievo::Cella& c, float x, float y, float s, float d) {
    static const Rumore largo(SEME + 5);
    const float via = std::abs(y - mezzo), base = p.in(0).p.z, a = std::abs(d);
    const float sale = std::clamp((via - LETTO) / SPONDA, 0.0f, 1.0f), cima = std::max(0.0f, via - LETTO - SPONDA);
    c.z = base + ARGINE * sale + (cima > 0 ? std::min(1.6f, 0.1f * cima) * (0.6f + 0.5f * largo.morbido(x * 0.05f, y * 0.05f)) : 0.0f);
    if (a < 14 && via < LETTO) c.z += std::sin(p.in(s).inclinazione) * std::clamp(d, -6.0f, 6.0f) * (1 - gradino(6, 14, a));
    const float rivo = std::abs(y - mezzo - RIVO - 1.6f * std::sin(x * 0.021f)) - MEZZO_RIVO - 0.8f * std::sin(x * 0.11f);
    if (rivo < 0.5f && via < LETTO) c.z -= 0.25f;
    c.suolo = cima > 0.5f ? Rilievo::bosco : sale > 0 ? Rilievo::roccia : rivo < 0 ? Rilievo::ghiaione : Rilievo::prato;
    c.luce = 2;
}
}  // namespace

Acquedotto::Acquedotto(const Strada& q)
    : Versante({-2.3f, 2.3f, 8.6f, 0.80f, -13.6f, 13.6f, true}, q.giornata, 112.0f, [&q](Rilievo::Cella& c, float x, float y, float s, float d) { modella(q.giornata.strada, q.y, c, x, y, s, d); }), y_(q.y), base_(q.giornata.strada.in(0).p.z), sottopassi_(q.sottopassi) {
    innalza(), arreda();
}

// Un'arcata larga al centro di ogni sottopasso, e fra un sottopasso e l'altro tante arcate uguali quante ce ne stanno
void Acquedotto::innalza() {
    static constexpr float LARGA = 25.0f, SOLITA = 21.0f, MEZZA = 1.65f;
    const float x0 = r_.x0() - 380, x1 = r_.x1() + 700;
    std::vector<float> qui;
    std::vector<float> centri;
    for (const float s : sottopassi_) centri.push_back(g_.strada.in(s).p.x);
    for (float x = centri.front() - LARGA / 2; x > x0; x -= SOLITA) qui.push_back(x);
    for (std::size_t i = 0; i < centri.size(); ++i) {
        const float da = centri[i] + LARGA / 2, a = i + 1 < centri.size() ? centri[i + 1] - LARGA / 2 : x1;
        const float n = std::max(1.0f, std::round((a - da) / SOLITA));
        for (float k = 0; k <= n; ++k) qui.push_back(da + (a - da) * k / n);
    }
    std::sort(qui.begin(), qui.end());
    for (std::size_t i = 0; i < qui.size(); ++i) {
        const float su = i ? qui[i - 1] : qui[i] - SOLITA, giu = i + 1 < qui.size() ? qui[i + 1] : qui[i] + SOLITA;
        Pila p{qui[i], MEZZA, (su + qui[i]) / 2, (qui[i] + giu) / 2};
        for (const auto& w : g_.pozze) p.bagnata = p.bagnata || std::abs(g_.strada.in(w.s).p.x - p.x) < 0.6f * LARGA;
        pile_.push_back(p);
    }
    for (int m = 0; m <= static_cast<int>(x1 - x0); ++m) {
        const float x = x0 + static_cast<float>(m) + 0.5f;
        std::size_t k = quale_pila_.empty() ? 0 : quale_pila_.back();
        while (k + 1 < pile_.size() && x > pile_[k].dx) ++k;
        quale_pila_.push_back(static_cast<std::uint16_t>(k));
    }
    // quelli fra cui passa la strada fermano le auto: due cerchi l'uno, ai due capi dello spessore
    for (const Pila& p : pile_)
        for (const float s : sottopassi_)
            if (std::abs(p.x - g_.strada.in(s).p.x) < 0.6f * LARGA)
                for (const float y : {y_ - 0.35f, y_ + 0.35f}) {
                    const auto w = g_.strada.proietta(p.x, y, s);
                    ostacoli_.push_back({w.s, w.d, 1.75f});
                }
}

const Acquedotto::Pila& Acquedotto::pila_a(float x) const {
    const float x0 = r_.x0() - 380;
    const auto m = static_cast<std::size_t>(std::clamp(x - x0, 0.0f, static_cast<float>(quale_pila_.size()) - 1.0f));
    std::size_t k = quale_pila_[m];
    if (x > pile_[k].dx && k + 1 < pile_.size()) ++k;
    else if (x < pile_[k].sx && k > 0) --k;
    return pile_[k];
}

bool Acquedotto::pieno(const Pila& p, float x, float h) {
    if (h >= CORNICE) return h < ALTO;
    const float a = std::abs(x - p.x), larga = p.mezza + (h < 1.3f ? 0.32f : 0.22f * std::max(0.0f, 1 - h / IMPOSTA));
    if (a < larga) return true;
    if (h < IMPOSTA) return false;
    const float apre = (x > p.x ? p.dx - p.x : p.x - p.sx) - p.mezza, q = std::max(0.0f, 1 - (a - p.mezza) / apre), u = (h - IMPOSTA) / FRECCIA;
    return q * q + u * u > 1;
}

bool Acquedotto::in_ombra(float x, float y, float h) const {
    static const float c = std::cos(SOLE_DIR) / -std::sin(SOLE_DIR), t = SOLE_SALE / -std::sin(SOLE_DIR);
    for (const float faccia : {-SPESSO, 0.0f, SPESSO}) {
        const float via = y - y_ - faccia;                   // quanto manca alla pietra, andando verso il sole
        if (via < 0) continue;
        const float hh = h + via * t;
        if (hh >= ALTO) return false;
        const float xx = x + via * c;
        if (pieno(pila_a(xx), xx, hh)) return true;
    }
    return false;
}

void Acquedotto::arreda() {
    const Percorso& p = g_.strada;
    const float L = p.lunghezza(), P = g_.partenza, A = g_.arrivo;
    std::uint32_t n = SEME;
    const auto caso = [&] { return sorte(++n, 43); };
    const auto metti = [&](float s, float d, std::string nome, bool gira = false, float ritmo = 0) {
        V3 q = p.punto_a(s, d);
        q.z = std::abs(d) < 6 ? p.in(s).p.z : r_.quota(q.x, q.y);
        cose_.push_back({q, s, d, std::move(nome), gira, ritmo});
    };
    const auto lontano = [&](float x, float y, std::string nome, bool gira = false, float giu = 0) {   // dove la strada non conta
        V3 q{x, y_ + y, 0};
        q.z = r_.dentro(q.x, q.y) ? r_.altezza(q.x, q.y) - giu : base_ + ARGINE - giu;
        cose_.push_back({q, -1e6f, y, std::move(nome), gira});
    };
    const auto uno = [&](const char* base, int quanti) { return std::string(base) + std::to_string(1 + static_cast<int>(caso() * 0.999f * static_cast<float>(quanti))); };
    const auto alla_pietra = [&](float s, float d, float quanto) { const V3 q = p.punto_a(s, d); return std::abs(q.y - y_) < quanto; };
    const auto libero = [&](float s) { return std::none_of(sottopassi_.begin(), sottopassi_.end(), [&](float w) { return std::abs(w - s) < 34; }) && std::none_of(g_.varchi.begin(), g_.varchi.end(), [&](const auto& w) { return std::abs(w.s - s) < 9; }); };

    // la partenza, l'arrivo: gente, auto ferme, fuochi nei bidoni
    metti(A, 0, "arrivo");
    for (const float dove : {P, A})
        for (float s = dove - 14; s < dove + 26; s += 3.6f + 2 * caso())
            for (const float lato : {1.0f, -1.0f}) if (caso() < 0.74f) metti(s, lato * (7.0f + 1.6f * caso()), uno("folla_", 4) + "_", caso() < 0.5f, -1);
    metti(P + 14, -11.5f, "pickup"), metti(P - 6, 11.5f, "familiare", true), metti(A + 12, 11.0f, "pickup", true), metti(A - 9, -11.5f, "familiare");
    metti(P + 3, 9.6f, "fuoco_", false, 9), metti(P + 22, -9.4f, "fuoco_", false, 8), metti(A + 4, 9.8f, "fuoco_", false, 9);
    metti(P + 38, 12.5f, "casotto");
    // i varchi: il portale con le lampade e il guardiano con il cronometro
    for (const auto& w : g_.varchi) {
        metti(w.s, 0, "varco_" + std::to_string(w.kmh)), metti(w.s + 3, -9.0f, "guardiano"), metti(w.s + 6, 10.5f, "casotto");
        for (const float prima : {165.0f, 80.0f}) metti(w.s - prima, -6.1f, "limite_" + std::to_string(w.kmh)), metti(w.s - prima, 6.1f, "limite_" + std::to_string(w.kmh));
    }
    for (int k = 1; k < 9; ++k) if (const float s = P + 200 * static_cast<float>(k); k != 3 && k != 6 && libero(s)) metti(s, -6.2f, "metri_" + std::to_string(200 * k));
    // i sottopassi: frecce prima e dentro, l'altezza sul primo pilastro
    for (const float s : sottopassi_) {
        const bool sale = std::sin(p.in(s).dir) > 0;         // da destra a sinistra: prima si gira a sinistra, poi a destra
        for (const float w : {-52.0f, -43.0f, -34.0f}) metti(s + w, sale ? -6.6f : 6.6f, sale ? "freccia_s" : "freccia_d");
        for (const float w : {24.0f, 33.0f, 42.0f}) metti(s + w, sale ? 6.6f : -6.6f, sale ? "freccia_d" : "freccia_s");
        metti(s - 95, sale ? -6.2f : 6.2f, "cartello_archi");
    }
    for (const auto& w : g_.pozze) metti(w.s - 68, 6.1f, "cartello_acqua"), metti(w.s - 68, -6.1f, "cartello_acqua");
    // quello che la piena lascia: calcinacci, erba nelle crepe, copertoni, un carrello della spesa
    for (float s = 4; s < L; s += 2.1f)
        for (const float lato : {1.0f, -1.0f}) {
            const float q = caso(), d = lato * (5.6f + 9.5f * caso());
            if (q > 0.52f || alla_pietra(s, d, 3.2f)) continue;
            metti(s, d, q < 0.36f ? uno("crepa_", 3) : q < 0.45f ? s > g_.partenza + 8 ? uno("calcinaccio_", 2) : "crepa_1" : q < 0.485f ? "copertone" : q < 0.50f ? "carrello" : "rami", caso() < 0.5f);
        }
    for (float x = r_.x0() + 6; x < r_.x1(); x += 3.3f) {
        const float y = -54 + 108 * caso();
        if (std::abs(y) > 4 && std::abs(y - RIVO) > 5) lontano(x, y, caso() < 0.8f ? uno("crepa_", 3) : uno("calcinaccio_", 2), caso() < 0.5f);
        if (caso() < 0.5f) lontano(x, RIVO + (caso() < 0.5f ? -1 : 1) * (4 + 1.5f * caso()), "canne", caso() < 0.5f);
    }
    // ai piedi dei pilastri
    for (const Pila& w : pile_) {
        if (w.x < r_.x0() + 5 || w.x > r_.x1() - 5) continue;
        for (const float lato : {-1.0f, 1.0f}) if (caso() < 0.6f) lontano(w.x + 2.5f * (caso() - 0.5f), lato * (2.1f + 0.5f * caso()), caso() < 0.6f ? uno("crepa_", 3) : "canne", caso() < 0.5f);
    }
    // sugli argini: la rete, le palme, i lampioni, i tralicci, i retri dei capannoni
    const float ciglio = LETTO + SPONDA + 1.0f;
    for (const float lato : {1.0f, -1.0f}) {
        for (float x = r_.x0() + 3; x < r_.x1(); x += 6) if (sorte(U(x), lato > 0 ? 3 : 4) < 0.93f) lontano(x, lato * ciglio, "rete");
        for (float x = r_.x0() + 20; x < r_.x1(); x += 22 + 30 * caso()) lontano(x, lato * (ciglio + 4 + 12 * caso()), caso() < 0.7f ? uno("palma_", 2) : uno("cipresso_", 2), caso() < 0.5f, 0.1f);
        for (float x = r_.x0() + 30 + 18 * lato; x < r_.x1(); x += 74) lontano(x, lato * (ciglio + 2.5f), "palo");
        for (float x = r_.x0() + 10; x < r_.x1(); x += 46 + 26 * caso()) lontano(x, lato * (ciglio + 19 + 5 * caso()), uno("capannone_", 3), false, 0.2f);
        for (float x = r_.x0() + 90 + 60 * lato; x < r_.x1(); x += 210) lontano(x, lato * (ciglio + 12), "traliccio");
        for (float x = r_.x0() + 60 - 30 * lato; x < r_.x1(); x += 160) lontano(x, lato * (LETTO + 0.6f), "scolo", lato < 0);
    }
}

void Acquedotto::carica_sprite(const std::string& cartella) {
    static std::mutex m;
    static std::map<std::string, std::weak_ptr<const Disegni>> letti;
    {
        const std::lock_guard blocco(m);
        d_ = letti[cartella].lock();
        if (!d_) {
            auto d = std::make_shared<Disegni>(Disegni{{FoglioCose::carica(cartella + "/acquedotto"), FoglioCose::carica(cartella + "/passo"), FoglioCose::carica(cartella + "/paesaggio")}, Immagine::png(cartella + "/acquedotto_cielo.png"), {}, {}, {}});
            const Immagine suoli = Immagine::png(cartella + "/acquedotto_suoli.png");   // argine, letto, acqua, sponda: nell'ordine di Rilievo::Suolo
            if (suoli.w != 512 || suoli.h != 128) throw std::runtime_error("acquedotto_suoli.png: 512 × 128");
            for (std::size_t i = 0; i < 4; ++i) {
                Immagine& q = d->suoli[i];
                q.w = q.h = 128, q.px.resize(128 * 128);
                for (int y = 0; y < 128; ++y) std::copy_n(suoli.riga(y) + 128 * i, 128, q.px.begin() + 128 * y);
            }
            const Palette pal = Palette::carica(cartella + "/../palette/tramonto.pal");
            static constexpr std::array<std::array<float, 3>, 3> LUME{{{0.52f, 0.46f, 0.72f}, {0.76f, 0.64f, 0.78f}, {1.0f, 1.0f, 1.0f}}};
            static constexpr std::array<float, 3> ARIA{188, 96, 104};
            static constexpr std::array<float, 4> VELO{0, 0.12f, 0.26f, 0.40f};
            for (std::size_t l = 0; l < 3; ++l) for (std::size_t a = 0; a < 4; ++a) d->toni[l][a] = l == 2 && a == 0 ? uguali() : velate(pal, LUME[l], ARIA, VELO[a]);
            d->aria[0] = uguali();
            for (std::size_t a = 1; a < 4; ++a) d->aria[a] = velate(pal, {1, 1, 1}, ARIA, VELO[a]);
            letti[cartella] = d_ = d;
        }
    }
    for (Cosa& c : cose_) {
        const bool mossa = c.nome.back() == '_';
        const std::string nome = mossa ? c.nome + "0" : c.nome;
        c.foglio = d_->fogli[0].ha(nome) ? 0 : d_->fogli[1].ha(nome) ? 1 : 2;
        const FoglioCose& f = d_->fogli[static_cast<std::size_t>(c.foglio)];
        c.id = f.trova(nome);
        if (mossa) while (f.ha(c.nome + std::to_string(c.quanti))) ++c.quanti;
        const auto& [misura, v] = f.cosa(c.id).misure.front();
        c.mezza = static_cast<float>(std::max(v.ax, v.w - v.ax)) / misura;
    }
    const FoglioCose& passo = d_->fogli[1];
    barile_ = passo.trova("barile"), steso_ = passo.trova("barile_giu_0");
    for (int i = 0; i < 3; ++i) via_[i] = passo.trova("via_" + std::to_string(i));
    via_[3] = passo.trova("via_dietro");
}

void Acquedotto::incolla_barile(Tela& t, float x, float y, float misura, bool steso, double giro, bool pieno, const Tinte& ombra, int fondo, const V3&) const {
    static const Tinte AZZURRE = [] {                        // le fasce arancioni dei vuoti diventano azzurre, come sul Passo
        Tinte q = uguali();
        static constexpr int TONO[6] = {4, 5, 7, 9, 10, 12};
        for (std::size_t i = 0; i < 6; ++i) q[LUCI * 16 + i] = I(MARE, TONO[i]);
        return q;
    }();
    const int quarto = static_cast<int>(std::floor(giro / (2 * std::numbers::pi) * 8)) & 3;
    d_->fogli[1].incolla(t, steso ? steso_ + quarto : barile_, misura, {x, y, 1, 0, fondo, false}, pieno ? AZZURRE : uguali(), ombra);
}

int Acquedotto::fotogramma(const Cosa& c, double tempo) const {
    if (c.quanti == 1) return c.id;
    const float fase = sorte(static_cast<std::uint32_t>(static_cast<int>(c.p.x * 13.0f)), 3);
    if (c.ritmo < 0) return c.id + (std::fmod(static_cast<float>(tempo) * (0.6f + 2.4f * segnali_.folla) + 7 * fase, 1.0f) < 0.15f + 0.6f * segnali_.folla);
    return c.id + static_cast<int>(static_cast<float>(tempo) * c.ritmo + 8 * fase) % c.quanti;
}

// ---------------------------------------------------------------- il letto e la strada

struct Acquedotto::Terra {
    const Acquedotto& p;
    float ultimo() const { return p.g_.strada.lunghezza(); }
    std::array<float, 2> verso(float s) const { const float d = p.g_.strada.in(s).dir; return {std::cos(d), std::sin(d)}; }
    float limite(const Rilievo::Cella&) const { return CEMENTO; }
    int aria(float lontano) const { return aria_a(lontano); }
    const std::uint8_t* suolo(const Rilievo::Cella& c) const { return p.d_->suoli[c.suolo].px.data(); }
    const std::uint8_t* tono(const Rilievo::Cella& c, int aria) const { return p.d_->toni[c.luce][static_cast<std::size_t>(aria)].data(); }
    std::uint8_t piano(float s, float d, float qs, float qd, float lontano) const { return p.piano(s, d, qs, qd, lontano); }
};

std::uint8_t Acquedotto::piano(float s, float d, float qs, float qd, float lontano) const {
    const V3 w = g_.strada.punto_a(s, d);
    const float a = std::abs(d), corsia = g_.strada.corsia;
    const int aria = aria_a(lontano);
    const bool ombra = in_ombra(w.x, w.y), scacco = ((pavimento(s * 16) + pavimento(d * 16)) & 1) != 0;
    const float bagnato = lontano < 260 ? g_.bagnato(s, d) : 0;
    if (bagnato > 0.5f || (bagnato > 0.1f && scacco)) {      // l'acqua è uno specchio: il cielo a righe, più chiaro verso il fondo, e il buio della volta
        const float riga = std::sin(s * 2.3f + 1.3f * std::sin(d * 0.9f)) + 0.6f * std::sin(s * 5.1f + d);
        if (ombra) return riga > 1.05f ? I(CIELO, 4) : riga > 0.3f ? I(ASFALTO, 4) : I(ASFALTO, 2);
        return riga > 0.9f ? I(LUCI, 13) : riga > 0.1f ? I(CIELO, 9) : I(CIELO, 6);
    }
    const auto velo = [&](std::uint8_t c) { return d_->toni[ombra ? 0 : 2][static_cast<std::size_t>(aria)][c]; };
    if (a < corsia) {
        for (const float linea : {g_.partenza, g_.arrivo}) if (std::abs(s - linea) < std::max(0.20f, 0.6f * qs) && a < LINEA) return velo(I(NEUTRO, 13));
        for (const auto& v : g_.varchi)                      // davanti al varco le righe si stringono: chi arriva forte le sente correre
            if (s < v.s && s > v.s - 60 && a < LINEA) { const float q = (v.s - s) / 60; if (std::fmod(60 * std::sqrt(q), 5.0f) < 0.55f + qs) return velo(I(PAGLIA, 12)); }
        const float bianca = std::max(0.055f, 0.52f * qd);
        if (std::abs(a - LINEA) < bianca && (qd > 0.06f || sorte(U(std::max(0.0f, s) * 8.0f), d > 0 ? 3 : 4) > 0.14f)) return velo(I(NEUTRO, 13));
        if (qd < 0.11f ? std::abs(a - 0.155f) < std::max(0.05f, 0.5f * qd) : a < std::max(0.15f, 0.55f * qd)) return velo(I(PAGLIA, 11));
        int k = ombra ? 3 : 5;
        if (qd < 0.10f && qs < 1.6f) {
            const auto lastra = U(s / 12.0f);
            const float q = s / 12.0f - std::floor(s / 12.0f), chi = sorte(lastra, 5);
            if (q < 0.005f) return I(ASFALTO, k - 2);
            if (chi > 0.6f && q > 0.2f && q < 0.2f + 0.7f * chi) {
                const float da = -3.8f + 4.8f * sorte(lastra, 6), a_ = da + 1.0f + 1.4f * sorte(lastra, 7);
                if (d > da && d < a_) k -= d - da < 0.05f || a_ - d < 0.05f || q < 0.205f ? 2 : 1;
            }
            if (std::abs(a - 1.5f) < 0.24f || std::abs(a - 3.0f) < 0.24f) --k;
            for (const float sotto : sottopassi_)            // le strisciate di chi ha preso larga la curva
                if (const float da = std::abs(s - sotto) - 22; da > 0 && da < 34)
                    if (const float dove = 1.9f * std::sin(s * 0.09f + sotto) + 0.8f; std::abs(std::abs(d - dove) - 0.72f) < 0.09f) return I(ASFALTO, 1);
        }
        return I(ASFALTO, k + (aria > 1) + (aria > 2));
    }
    // il cemento: lastre di cinque metri per sei, una diversa dall'altra, con l'erba e la sabbia nei giunti
    const int cx = pavimento(s / 6.0f), cy = pavimento((d + 40) / 4.8f);
    const float gs = s - 6.0f * static_cast<float>(cx), gd = d + 40 - 4.8f * static_cast<float>(cy), giunto = std::max(0.045f, 0.4f * std::max(qs, qd));
    if (qs < 1.4f && qd < 0.9f && (gs < giunto || gd < giunto)) return velo(I(TERRA, 5));
    const std::uint8_t c = d_->suoli[Rilievo::prato].at(pavimento(s * (qs < 0.12f ? 24.0f : 5.0f)) & 127, pavimento(d * (qd < 0.06f ? 24.0f : 9.0f)) & 127);
    const float macchia = sorte(U(cx), U(cy));
    if (a < corsia + 0.7f && sorte(U(s * 7.0f), U(d * 9.0f)) < 0.5f * (corsia + 0.7f - a)) return velo(I(TERRA, 7));   // sabbia sul bordo
    return velo(macchia > 0.72f && c / 16 == NEUTRO ? static_cast<std::uint8_t>(c + 1) : macchia < 0.2f && c / 16 == NEUTRO ? static_cast<std::uint8_t>(c - 1) : c);
}

// ---------------------------------------------------------------- la pietra

// La faccia di un pilastro e delle sue due mezze arcate. `grana`: metri per pixel
std::uint8_t Acquedotto::facciata(const Pila& p, float x, float h, float grana, int aria, bool al_sole) const {
    static const Rumore macchie(SEME + 21);
    const Scala& q = al_sole ? SOLE : OMBRA;
    const bool fine = grana < 0.11f;
    int k = 4;
    const float a = std::abs(x - p.x);
    if (h > ALTO - 0.35f) k = 7;
    else if (h > CORNICE + 0.55f) {                          // il canale di sopra: specchiature fra una lesena e l'altra
        const float w = std::fmod(a + 1.0f, 3.5f);
        k = w < 0.55f ? 6 : 4;
        if (h < CORNICE + 0.9f || h > ALTO - 0.65f) k = 3;
        if (fine && w > 0.55f && w < 0.55f + 1.2f * grana + 0.06f) k = 2;
    } else if (h > CORNICE) k = h > CORNICE + 0.38f ? 7 : 6;
    else if (h > CORNICE - 0.55f) k = 1;                     // l'ombra della cornice
    else {
        const float apre = (x > p.x ? p.dx - p.x : p.x - p.sx) - p.mezza, u = 1 - (a - p.mezza) / apre, su = (h - IMPOSTA) / FRECCIA, r = std::sqrt(std::max(0.0f, u * u + su * su));
        const float dal_filo = (r - 1) * 0.5f * (apre + FRECCIA);
        if (h > IMPOSTA && a > p.mezza - 0.2f && dal_filo < 1.0f) {   // i conci dell'arco
            k = 5;
            if (fine) { const float g = std::fmod(std::atan2(su, u) * 0.5f * (apre + FRECCIA), 0.85f); if (g < 0.07f + 0.5f * grana) k = 2; }
            if (dal_filo > 0.92f - grana) k = 2;
        } else if (h > IMPOSTA - 0.5f && h < IMPOSTA && a < p.mezza + 0.3f) k = h > IMPOSTA - 0.12f - grana ? 7 : 6;
        else if (h > IMPOSTA - 0.9f && h < IMPOSTA && a < p.mezza + 0.3f) k = 2;
        else if (fine || grana < 0.2f) {                     // i corsi: blocchi sfalsati, ognuno con il suo tono
            const int riga = pavimento(h / 0.95f);
            const float sfalsa = x + (riga & 1 ? 0.8f : 0.0f), gh = h - 0.95f * static_cast<float>(riga), gx = sfalsa - 1.6f * std::floor(sfalsa / 1.6f);
            const float chi = sorte(U(sfalsa / 1.6f), U(riga));
            k = chi > 0.80f ? 5 : chi < 0.24f ? 3 : 4;
            if (fine && (gh < 0.04f + 0.6f * grana || gx < 0.04f + 0.6f * grana)) k = 2;
            else if (fine && gh > 0.95f - 0.05f - 0.7f * grana) ++k;
        }
        if (h < 1.3f && a < p.mezza + 0.4f) k = h > 1.3f - 0.12f - grana ? 6 : 3;
    }
    // colature sotto la cornice, umido al piede
    const float cola = macchie.morbido(x * 1.1f, h * 0.07f + 3);
    if (h < CORNICE && cola > 0.30f + 0.05f * (CORNICE - h)) k -= 1 + (cola > 0.62f);
    if (h < 3.0f && macchie.morbido(x * 0.7f, h * 0.9f + 50) > 0.25f + 0.3f * h) k -= 1;
    if (p.bagnata && a < p.mezza + 0.4f && h < IMPOSTA + 1) {
        const float verde = macchie.morbido(x * 0.9f + 9, h * 0.22f);
        if (verde > 0.05f) return d_->aria[static_cast<std::size_t>(aria)][al_sole ? I(CIPRESSO, 5 + k / 2) : I(CIPRESSO, 1 + k / 2)];
    }
    return d_->aria[static_cast<std::size_t>(aria)][in_scala(q, k)];
}

// Quello che si vede dentro un'arcata: il fianco del pilastro e la volta
std::uint8_t Acquedotto::spessore(const Pila& p, float x, float y, float h, float grana, int aria) const {
    const bool volta = h > IMPOSTA + 0.4f, verso_sole = x > p.x;
    const float dentro = (y_ - y) / SPESSO;                  // da -1, il lato in ombra, a 1, quello del sole
    int k = volta ? 1 + (dentro > 0.2f) : 2;
    if (grana < 0.11f) {
        const float gh = std::fmod(h, 0.95f), gy = std::fmod(y - y_ + 6, 0.75f);
        if (!volta && gh < 0.05f + 0.6f * grana) --k;
        if (volta && gy < 0.05f + 0.6f * grana) --k;
    }
    if (h < 2.2f && !volta) ++k;                             // la luce che torna su dal cemento
    if (verso_sole && !volta && dentro > -0.4f && !in_ombra(x + 0.4f, y, h)) return d_->aria[static_cast<std::size_t>(aria)][in_scala(SOLE, 3 + k / 2)];
    return d_->aria[static_cast<std::size_t>(aria)][p.bagnata && !volta && h < 6 && sorte(U(y * 3), U(h * 2)) < 0.4f ? I(CIPRESSO, 1 + k) : in_scala(OMBRA, k)];
}

// Una colonna alla volta: dove lo sguardo entra nello spessore e dove ne esce, e in mezzo la prima pietra che incontra
void Acquedotto::alza(Tela& t, const Sguardo& g, const Tenda& v, const Pila& p) const {
    const float c = std::cos(g.dir), s = std::sin(g.dir), oy = y_ - g.pos.y;
    const int su = g.campo.y, giu = g.campo.y + g.campo.h;
    const std::size_t K_ = v.z.size();
    for (int col = g.campo.x; col < g.campo.x + g.campo.w; ++col) {
        const float trav = (static_cast<float>(col) + 0.5f - g.cx) / g.focale, rx = c + s * trav, ry = s - c * trav;
        // il tratto di sguardo dentro la fetta di questo pilastro
        float za = 0.45f, zb = 2400;
        bool di_faccia = false;
        if (std::abs(ry) < 1e-5f) { if (std::abs(oy) > SPESSO) continue; }
        else {
            const float z1 = (oy - SPESSO) / ry, z2 = (oy + SPESSO) / ry;
            if (std::min(z1, z2) > za) za = std::min(z1, z2), di_faccia = true;
            zb = std::min(zb, std::max(z1, z2));
        }
        if (std::abs(rx) < 1e-5f) { if (g.pos.x < p.sx || g.pos.x > p.dx) continue; }
        else {
            const float z1 = (p.sx - g.pos.x) / rx, z2 = (p.dx - g.pos.x) / rx;
            if (std::min(z1, z2) > za) za = std::min(z1, z2), di_faccia = false;
            zb = std::min(zb, std::max(z1, z2));
        }
        if (za >= zb) continue;
        const float quota = g.pos.z - base_, per_px = 1 / g.focale;
        const auto alt = [&](float z, int y) { return quota - (static_cast<float>(y) + 0.5f - g.orizzonte) * z * per_px; };
        const int cima = std::max(su, static_cast<int>(std::ceil(std::min(g.orizzonte - (ALTO - quota) * g.focale / za, g.orizzonte - (ALTO - quota) * g.focale / zb) - 0.5f)));
        const auto k = static_cast<std::size_t>(std::max<std::ptrdiff_t>(0, std::upper_bound(v.z.begin(), v.z.end(), za - 0.3f) - v.z.begin() - 1));
        const int fondo = std::min<int>(giu, v.coperto[std::min(k, K_ - 1) * static_cast<std::size_t>(v.larga) + static_cast<std::size_t>(col - v.x0)]);
        const float xa = g.pos.x + rx * za, xb = g.pos.x + rx * zb, dritto = std::abs(ry) / std::sqrt(rx * rx + ry * ry);
        const int aria = aria_a(za);
        const bool al_sole = ry > 0;                         // si guarda la faccia a destra di chi parte, quella del sole
        const float grana = za * per_px / std::max(0.12f, dritto);
        for (int y = cima; y < fondo; ++y) {
            const float ha = alt(za, y);
            if (di_faccia && ha < ALTO && ha > -0.5f && pieno(p, xa, ha)) { t.riga(y)[col] = facciata(p, xa, std::max(0.0f, ha), grana, aria, al_sole); continue; }
            const float hb = alt(zb, y);
            if (std::max(ha, hb) < 0 || (ha >= ALTO && hb >= ALTO)) continue;
            constexpr int PASSI = 9;
            float prima = 0;
            for (int i = 1; i <= PASSI; ++i) {
                const float q = static_cast<float>(i) / PASSI;
                if (!pieno(p, mescola(xa, xb, q), mescola(ha, hb, q))) { prima = q; continue; }
                float lo = prima, hi = q;
                for (int n = 0; n < 4; ++n) { const float m = 0.5f * (lo + hi); (pieno(p, mescola(xa, xb, m), mescola(ha, hb, m)) ? hi : lo) = m; }
                const float h = mescola(ha, hb, hi);
                if (h > -0.1f && h < ALTO) t.riga(y)[col] = spessore(p, mescola(xa, xb, hi), g.pos.y + ry * mescola(za, zb, hi), h, za * per_px, aria);
                break;
            }
        }
    }
}

// ---------------------------------------------------------------- il quadro

void Acquedotto::incolla_cosa(Tela& t, const Cosa& c, const Sguardo::Punto& q, double tempo, const Tinte& ombra) const {
    const auto aria = static_cast<std::size_t>(aria_a(q.lontano));
    const bool buia = c.s > -1e5f && in_ombra(c.p.x, c.p.y, 1.0f);
    d_->fogli[static_cast<std::size_t>(c.foglio)].incolla(t, fotogramma(c, tempo), q.misura, {q.x, q.y, 1, 0, 1 << 20, c.specchiata}, buia ? d_->toni[1][aria] : d_->aria[aria], ombra);
}

void Acquedotto::dipingi(Tela& t, const Sguardo& g, double tempo, const Tinte& ombra, const std::vector<Comparsa>& scena, float da_vicino) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    const bool piccolo = g.campo.w < 300;
    stendi_fondale(t, d_->cielo, g, SOLE_DIR);
    for (int y = std::max(g.campo.y, static_cast<int>(std::lround(g.orizzonte))); y < g.campo.y + g.campo.h; ++y) striscia(t.riga(y), g.campo, static_cast<float>(g.campo.x), static_cast<float>(g.campo.x + g.campo.w), d_->toni[2][3][I(NEUTRO, 8)]);

    enum Che : std::uint8_t { cosa, pietra, comparsa, via };
    struct Voce { float z; Che che; int i; Sguardo::Punto q; float da = -1e9f, a = 1e9f, avanza = 0; };
    std::vector<Voce> voci;
    voci.reserve(1500);
    const float limite = piccolo ? 190.0f : VISTA, sx = static_cast<float>(g.campo.x), dx = static_cast<float>(g.campo.x + g.campo.w);
    const bool avanti = std::cos(g.dir) > 0;
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const Cosa& c = cose_[i];
        const auto q = g.proietta(c.p);
        if (q.lontano < std::max(1.6f, da_vicino) || q.lontano > limite || q.x + c.mezza * q.misura < sx || q.x - c.mezza * q.misura > dx) continue;
        const char k = c.nome[0];
        if (c.nome.starts_with("crepa") && q.lontano > 120) continue;
        if (!avanti && (k == 'l' || k == 'm' || c.nome.starts_with("cartello") || c.nome.starts_with("freccia"))) continue;   // si leggono solo venendo avanti
        voci.push_back({q.lontano, cosa, static_cast<int>(i), q, q.x - c.mezza * q.misura - 4, q.x + c.mezza * q.misura + 4});
    }
    for (std::size_t i = 0; i < pile_.size(); ++i) {
        const Pila& p = pile_[i];
        float da = 1e9f, a = -1e9f, zmin = 1e9f, zmax = -1e9f;
        for (const float x : {p.sx, p.dx}) for (const float y : {y_ - SPESSO, y_ + SPESSO}) {
            const auto q = g.proietta({x, y, base_});
            zmin = std::min(zmin, q.lontano), zmax = std::max(zmax, q.lontano), da = std::min(da, q.x), a = std::max(a, q.x);
        }
        const auto q = g.proietta({p.x, y_, base_});
        if (zmax < 0.5f || zmin > (piccolo ? 260.0f : 900.0f) || q.lontano < da_vicino) continue;
        if (zmin > 0.5f && (a < sx || da > dx)) continue;
        voci.push_back({q.lontano, pietra, static_cast<int>(i), q, zmin > 0.5f ? da - 2 : -1e9f, zmin > 0.5f ? a + 2 : 1e9f});
    }
    if (da_vicino <= 0) for (std::size_t i = 0; i < scena.size(); ++i) voci.push_back({g.proietta(g_.strada.punto_a(scena[i].s, scena[i].d)).lontano, comparsa, static_cast<int>(i), {}, -1e9f, 1e9f, std::abs(scena[i].d) < 5.6f ? 2.0f : 0.0f});
    if (segnali_.via >= 0 && da_vicino <= 0)
        if (const auto q = g.proietta(g_.strada.in(g_.partenza + 5.0f).p); q.lontano > 1.6f && q.lontano < 120) voci.push_back({q.lontano, via, 0, q});
    std::stable_sort(voci.begin(), voci.end(), [](const Voce& a, const Voce& b) { return a.z - a.avanza > b.z - b.avanza; });

    std::mutex turno_auto;
    a_strisce(t, g, VISTA, [&](Tela& mia, const Sguardo& q, Tenda& v) {
        dipingi_colonne(mia, q, v, r_, Terra{*this});
        for (const Voce& w : voci) {
            if (w.a < static_cast<float>(q.campo.x) || w.da > static_cast<float>(q.campo.x + q.campo.w)) continue;
            switch (w.che) {
                case cosa: {
                    const Cosa& c = cose_[static_cast<std::size_t>(w.i)];
                    mia.imposta_fondi(v.taglia(w.z - 0.5f - 0.012f * w.z));
                    incolla_cosa(mia, c, w.q, tempo, ombra);
                    if (c.nome.starts_with("varco") && avanti && w.q.misura > 3) {   // le due lampade, sopra la cifra
                        const int acceso = segnali_.varchi[std::abs(c.s - g_.varchi[0].s) < 1 ? 0 : 1], r = std::max(1, static_cast<int>(0.17f * w.q.misura));
                        if (acceso) for (const float lato : {-1.0f, 1.0f}) {
                            const int cx = static_cast<int>(w.q.x + lato * 1.72f * w.q.misura), cy = static_cast<int>(w.q.y - 5.72f * w.q.misura);
                            for (int j = -r; j <= r; ++j) for (int i = -r; i <= r; ++i) if (i * i + j * j <= r * r + r / 2) mia.pixel(cx + i, cy + j, acceso == 1 ? I(VERDE, i * i + j * j < r * r / 3 ? 15 : 12) : I(LUCI, i * i + j * j < r * r / 3 ? 6 : 4));
                        }
                    }
                    break;
                }
                case pietra: mia.imposta_fondi(nullptr), alza(mia, q, v, pile_[static_cast<std::size_t>(w.i)]); break;
                case comparsa: {
                    const Comparsa& c = scena[static_cast<std::size_t>(w.i)];
                    mia.imposta_fondi(v.taglia(w.z - c.mezza));
                    const std::lock_guard uno(turno_auto);   // chi porta le auto non sa che siamo in tanti
                    c.incolla(mia, 1 << 20);
                    break;
                }
                case via:
                    mia.imposta_fondi(nullptr);
                    d_->fogli[1].incolla(mia, avanti ? via_[std::clamp(segnali_.via, 0, 2)] : via_[3], w.q.misura, {w.q.x, w.q.y}, uguali(), ombra);
                    break;
            }
            mia.imposta_fondi(nullptr);
        }
    });
    t.imposta_ritaglio(prima);
}

void Acquedotto::disegna(Tela& t, const Sguardo& g, float, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const { dipingi(t, g, tempo, ombra, scena, 0); }

// Il letto è piano: di fianco si può guardare il mondo com'è, senza srotolarlo. Quello che sta fra chi guarda e le auto non si disegna
void Acquedotto::disegna_fianco(Tela& t, const Sguardo& g, float, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    dipingi(t, g, tempo, ombra, scena, std::abs(d_occhio) + 4.0f);
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    for (const Comparsa& c : scena) if (c.oltre) c.incolla(t, 1 << 20);
    if (segnali_.via >= 0)
        if (const auto q = g.proietta(g_.strada.in(g_.partenza + 5).p); q.lontano > 2 && std::abs(q.x - g.cx) < 600) d_->fogli[1].incolla(t, via_[std::clamp(segnali_.via, 0, 2)], q.misura, {q.x, q.y}, uguali(), ombra);
    for (const Comparsa& c : scena) if (!c.oltre) c.incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

}  // namespace octane
