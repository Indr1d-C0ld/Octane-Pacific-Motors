#include "grafica/passo.hpp"

#include <algorithm>
#include <bit>
#include <cmath>
#include <cstdio>
#include <map>
#include <mutex>
#include <numbers>
#include <stdexcept>

#include "grafica/palette.hpp"
#include "grafica/resa.hpp"
#include "grafica/rumore.hpp"

namespace octane {

namespace {

constexpr float PIG = std::numbers::pi_v<float>;
constexpr float SOLE = -Montagna::MONTE + 0.22f;             // rad: dove tramonta, giù in valle
constexpr float VISTA = 560.0f;                              // m: oltre c'è il fondale
constexpr float CIGLIO = 4.55f;                              // m: dove finisce la ghiaia

std::uint8_t I(int rampa, int tono) { return static_cast<std::uint8_t>(rampa * 16 + std::clamp(tono, 0, 15)); }
std::uint32_t U(int v) { return static_cast<std::uint32_t>(v); }
int pavimento(float v) { const int i = static_cast<int>(v); return i - (static_cast<float>(i) > v); }   // std::floor qui costa una chiamata, e le chiamate sono milioni
int soffitto(float v) { const int i = static_cast<int>(v); return i + (static_cast<float>(i) < v); }
std::uint32_t U(float v) { return static_cast<std::uint32_t>(pavimento(v)); }
const Tinte& uguali() { static const Tinte t = tinte_uguali(); return t; }
int aria_a(float lontano) { return lontano < 75 ? 0 : lontano < 150 ? 1 : lontano < 290 ? 2 : 3; }

// Dove c'è spazio per la gente e per fermarsi a guardare
std::vector<Rilievo::Piazzola> piazzole(const Montagna::Giornata& g) {
    const float basso = g.salita ? g.partenza : g.arrivo, alto = g.salita ? g.arrivo : g.partenza;
    std::vector<Rilievo::Piazzola> v{{basso, 34, 13}, {alto, 40, 21}};
    // un belvedere fuori da un tornante: quello di mezzo
    if (!g.tornanti.empty()) v.push_back({g.tornanti[g.salita ? g.tornanti.size() / 2 : (g.tornanti.size() - 1) / 2].s, 6, 7.5f});
    return v;
}

}  // namespace

// ---------------------------------------------------------------- il nome e la giornata

std::string Passo::nome_di(int codice, bool salita) {
    char b[32];
    std::snprintf(b, sizeof b, "passo_%03d_%s", codice, salita ? "su" : "giu");
    return b;
}

Montagna::Giornata Passo::giornata_di(const std::string& nome, const std::string& cartella) {
    int codice = -1;
    char verso[8]{};
    if (std::sscanf(nome.c_str(), "passo_%3d_%3s", &codice, verso) != 2 || codice < 0 || (std::string(verso) != "su" && std::string(verso) != "giu")) throw std::runtime_error("luogo sconosciuto «" + nome + "»");
    return Montagna::carica(cartella + "/passo.toml").traccia(codice, std::string(verso) == "su");
}

Passo::Passo(Montagna::Giornata g)
    : Luogo({-1.62f, 1.62f, 8.6f, 0.86f, -7.0f, 7.0f, true}), g_(std::move(g)), r_(g_.strada, static_cast<std::uint32_t>(g_.codice) * 31u + 1965u, Montagna::MONTE, piazzole(g_)) {
    for (int i = 0; i <= static_cast<int>(g_.strada.lunghezza()); ++i) {
        const auto q = g_.strada.in(static_cast<float>(i));
        Lato w{std::cos(q.dir), std::sin(q.dir)};
        const float s = static_cast<float>(i) + 0.5f;
        if (const auto fetta = U(s / 9.0f); std::abs(q.curva) > 0.02f && sorte(fetta, 23) < 0.55f) w.derapa = -2.6f + 5.2f * sorte(fetta, 21) + 0.9f * std::sin(s * 0.13f + 5 * sorte(fetta, 22));
        const auto toppa = U(s / 17.0f);
        const float quanto = sorte(toppa, 5), da = std::floor(17 * (static_cast<float>(toppa) + 0.2f)), a = da + std::round(8.5f * quanto);
        if (quanto > 0.45f && s > da && s < a) w.toppa = -2.9f + 3.6f * sorte(toppa, 6), w.toppa_a = w.toppa + 1.0f + 1.4f * sorte(toppa, 7);
        w.crepa = sorte(U(s / 5.0f), 31) < 0.6f;
        lati_.push_back(w);
    }
    ripara(), arreda();
}

// Metro per metro e lato per lato: la roccia a monte, guardrail o parapetto a valle, i massi dove non c'è né l'una né l'altra, e qualche varco
void Passo::ripara() {
    const int L = static_cast<int>(g_.strada.lunghezza());
    const std::uint32_t seme = U(g_.codice) * 131u + 7u;
    const auto spazi = piazzole(g_);
    // in un tornante su tre il muretto l'ha già portato via qualcuno: chi arriva lungo va di sotto
    const auto breccia = [&](float s, bool lato) {
        for (std::size_t i = 0; i < g_.tornanti.size(); ++i)
            if (std::abs(s - g_.tornanti[i].s) < 9) return r_.fianco(g_.tornanti[i].s, lato).salto > 0.6f && sorte(seme + 170u, U(static_cast<int>(g_.salita ? i : g_.tornanti.size() - 1 - i))) < 0.36f;
        return false;
    };
    for (int lato = 0; lato < 2; ++lato) {
        auto& v = ripari_[lato];
        v.resize(static_cast<std::size_t>(L) + 1);
        for (int i = 0; i <= L; ++i) {
            // le due strade, in salita e in discesa, devono avere gli stessi ripari: il sorteggio va dal basso
            const float s = static_cast<float>(i), dal_basso = g_.salita ? s : static_cast<float>(L) - s;
            const bool lato_basso = g_.salita ? lato : !lato;
            const auto& f = r_.fianco(s, lato);
            const float k = g_.strada.in(s).curva * (lato ? -1.0f : 1.0f);   // + se questo lato è l'esterno della curva
            const bool spazio = std::any_of(spazi.begin(), spazi.end(), [&](const auto& w) { return std::abs(s - w.s) < w.mezza + 9; });
            const float pezzo = sorte(seme + (lato_basso ? 50u : 90u), U(dal_basso / 26.0f)), dentro = dal_basso - 26.0f * std::floor(dal_basso / 26.0f);
            Riparo r = Riparo::massi;
            if (spazio) r = Riparo::parapetto;
            else if (f.parete > 1.5f) r = Riparo::roccia;
            else if (k > 0.018f) r = breccia(s, lato) ? Riparo::varco : Riparo::parapetto;
            else if (f.salto > 1.0f || f.monte < -0.12f) r = pezzo < 0.30f ? Riparo::parapetto : pezzo > 0.86f && dentro > 2 && dentro < 24 && std::abs(k) < 0.004f ? Riparo::varco : Riparo::guardrail;
            v[static_cast<std::size_t>(i)] = r;
        }
        for (int i = 1, da = 0; i <= L + 1; ++i) {           // niente ripari di due metri
            if (i <= L && v[static_cast<std::size_t>(i)] == v[static_cast<std::size_t>(i - 1)]) continue;
            if (i - da < 7 && da > 0) std::fill(v.begin() + da, v.begin() + i, v[static_cast<std::size_t>(da - 1)]);
            else da = i;
            if (i - da == 0) continue;
            da = i;
        }
        for (int i = 0, da = 0; i <= L; ++i) {
            if (i < L && v[static_cast<std::size_t>(i) + 1] == v[static_cast<std::size_t>(da)]) continue;
            const Riparo r = v[static_cast<std::size_t>(da)];
            const float segno = lato ? 1.0f : -1.0f;
            if (r != Riparo::varco) bordi_.push_back({0, segno * (r == Riparo::guardrail || r == Riparo::parapetto ? FILO_GUARDRAIL : FILO_ROCCIA), r == Riparo::guardrail, static_cast<float>(da), static_cast<float>(i + 1), r == Riparo::parapetto});
            da = i + 1;
        }
    }
    std::stable_sort(bordi_.begin(), bordi_.end(), [](const Bordo& a, const Bordo& b) { return a.da < b.da; });
    for (std::size_t i = 0; i < bordi_.size(); ++i) bordi_[i].id = static_cast<int>(i);
}

void Passo::arreda() {
    const Percorso& p = g_.strada;
    const float L = p.lunghezza();
    std::uint32_t n = U(g_.codice) * 977u + 3u;
    const auto caso = [&] { return sorte(++n, 41); };
    const auto dal_basso = [&](float s) { return g_.salita ? s : L - s; };   // chi scende trova le stesse cose agli stessi posti
    const auto uno = [&](const char* base, int quanti) { return std::string(base) + std::to_string(1 + static_cast<int>(caso() * 0.999f * static_cast<float>(quanti))); };
    const auto lungo = [&](float basso, float d_basso, float z, std::string nome, bool gira = false, float ritmo = 0) {   // sul bordo: s e d contati salendo
        const float s = dal_basso(basso), d = g_.salita ? d_basso : -d_basso;
        V3 q = p.punto_a(s, d);
        q.z = (std::abs(d) < 5 ? p.in(s).p.z : r_.quota(q.x, q.y)) + z;
        cose_.push_back({q, s, d, std::move(nome), gira, true, ritmo});
    };
    const auto in_piano = [&](float x, float y, std::string nome, bool gira, float giu = 0) { cose_.push_back({{x, y, r_.quota(x, y) - giu}, 0, 0, std::move(nome), gira, false}); };
    const auto fianco_basso = [&](float basso, float d) -> const Rilievo::Fianco& { return r_.fianco(dal_basso(basso), g_.salita ? d > 0 : d < 0); };
    const auto riparo_basso = [&](float basso, float d) { return riparo(dal_basso(basso), g_.salita ? d > 0 : d < 0); };
    const float P = dal_basso(g_.salita ? g_.partenza : g_.arrivo), A = dal_basso(g_.salita ? g_.arrivo : g_.partenza);   // la linea in basso e quella in alto

    // la parete: pezzi di roccia uno dietro l'altro, alti come lo scavo. Una volta sola ci scende dell'acqua
    static constexpr float ALTE[5] = {3.2f, 4.0f, 4.8f, 3.6f, 5.4f};
    bool acqua = false;
    for (const float lato : {1.0f, -1.0f}) {
        int prima = -1;                                      // due pezzi uguali di fila si vedono
        for (float b = 2; b < L; b += 3.7f) {
            const auto& f = fianco_basso(b, lato);
            if (f.parete < 1.3f) continue;
            int meglio = -1;
            for (int i = 0; i < 5; ++i) if (i != prima && (meglio < 0 || std::abs(ALTE[i] - f.parete) < std::abs(ALTE[meglio] - f.parete))) meglio = i;
            if (caso() < 0.35f) if (const int altra = static_cast<int>(caso() * 4.99f); altra != prima) meglio = altra;
            prima = meglio;
            const float s = dal_basso(b), d = g_.salita ? lato : -lato, dove = d * (f.largo + 3.0f + 0.5f * caso());
            V3 q = p.punto_a(s, dove);
            q.z = p.in(s).p.z - 0.15f;
            const bool bagnata = !acqua && f.parete > 4.6f && b > P + 200 && caso() < 0.2f;
            acqua = acqua || bagnata;
            cose_.push_back({q, s, dove, bagnata ? "cascata_" : "roccia_" + std::to_string(meglio + 1), !bagnata && caso() < 0.5f, true, bagnata ? 7.0f : 0.0f});
        }
    }

    // i boschi. Vicino alla strada albero per albero; lontano a ciuffi di cime
    const Rumore macchia(U(g_.codice) + 11);
    const float passo = 7.6f;
    for (float y = r_.y0() + 4; y < r_.y1() - 4; y += passo)
        for (float x = r_.x0() + 4; x < r_.x1() - 4; x += passo) {
            const float qx = x + (caso() - 0.5f) * passo * 0.95f, qy = y + (caso() - 0.5f) * passo * 0.95f, via = r_.distanza(qx, qy), sorte_sua = caso(), quale = caso();
            const bool gira = caso() < 0.5f;
            if (via > 46 || !r_.dentro(qx, qy)) continue;
            const auto c = r_.in(qx, qy);
            float fitto = 0.52f + 0.5f * macchia.morbido(qx * 0.3f, qy * 0.3f);
            if (c.d < Rilievo::LONTANO) {
                const float a = std::abs(c.d);
                const auto& f = r_.fianco(c.s, c.d > 0);
                if (a < f.largo + (f.parete > 1 ? 4.8f : 2.2f)) continue;
                const auto q = p.in(c.s);
                const float k = q.curva * (c.d > 0 ? 1.0f : -1.0f);
                if (k > 0.02f) fitto *= a < 13 ? 0.10f : 0.35f;                         // dentro un tornante si deve vedere dove si va
                else if (c.z < q.p.z - 0.8f) fitto *= a < 11 ? 0.10f : 0.20f;           // a valle si vede il panorama
                else fitto += 0.15f;
            } else if (c.suolo == Rilievo::prato) fitto *= 0.3f;
            if (sorte_sua > fitto) {
                if (sorte_sua < fitto + 0.10f) in_piano(qx, qy, quale < 0.45f ? uno("manzanita_", 2) : quale < 0.62f ? uno("masso_", 3) : quale < 0.66f ? std::string("secco_1") : uno("felce_", 2), gira);
                continue;
            }
            const bool pini = macchia.morbido(qx * 0.12f + 90, qy * 0.12f) > 0.12f;
            in_piano(qx, qy, quale > 0.975f ? std::string("secco_1") : (quale < 0.8f) == pini ? uno("pino_", 3) : uno("abete_", 4), gira, 0.2f);
        }
    for (float y = r_.y0() + 8; y < r_.y1() - 8; y += 21)
        for (float x = r_.x0() + 8; x < r_.x1() - 8; x += 17) {
            const float qx = x + (caso() - 0.5f) * 13, qy = y + (caso() - 0.5f) * 15;
            const bool gira = caso() < 0.5f;
            const std::string nome = uno("cime_", 3);
            if (!r_.dentro(qx, qy) || r_.distanza(qx, qy) < 46 || macchia.morbido(qx * 0.3f, qy * 0.3f) < -0.72f) continue;
            in_piano(qx, qy, nome, gira, 1.2f);
        }

    // il ciglio: felci, sassi, ciuffi secchi, paletti
    for (const float lato : {1.0f, -1.0f}) {
        for (float b = 4; b < L - 3; b += 2.3f) {
            const float q = caso(), dove = lato * (4.95f + 1.5f * caso());
            if (std::abs(b - P) < 40 || std::abs(b - A) < 46) continue;
            const Riparo r = riparo_basso(b, lato);
            if (r == Riparo::massi) lungo(b, lato * (5.3f + 0.4f * caso()), 0, q < 0.6f ? "masso_1" : "masso_2", caso() < 0.5f);
            else if (r == Riparo::roccia ? q < 0.34f : q < 0.42f) lungo(b, r == Riparo::roccia ? lato * (4.75f + 0.3f * caso()) : dove, 0, q < 0.10f ? uno("felce_", 2) : q < 0.18f ? std::string("masso_1") : uno("ciuffo_", 2), caso() < 0.5f);
        }
        for (float b = 8; b < L - 3; b += 1) {
            const Riparo r = riparo_basso(b, lato);
            const int m = static_cast<int>(b);
            if (r == Riparo::varco ? m % 5 == 0 : r == Riparo::massi ? m % 9 == 0 : r == Riparo::guardrail && m % 48 == 0) lungo(b, lato * 4.62f, 0, "paletto");
        }
    }

    // i cartelli, a destra di chi passa: guardano da una parte sola, quindi dipendono dal verso
    const auto cartello = [&](float s, std::string nome, float d = -4.95f) {
        if (s < 5 || s > L - 5) return;
        V3 q = p.punto_a(s, d);
        q.z = p.in(s).p.z;
        cose_.push_back({q, s, d, std::move(nome), false, true});
    };
    for (const auto& q : g_.tornanti) {
        const bool sinistra = p.in(q.s).curva > 0;
        cartello(q.s - PIG * 0.5f * q.raggio - 58, sinistra ? "tornante_s" : "tornante_d");
        for (float a = -0.36f; a < 0.6f; a += 0.16f) cartello(q.s + a * PIG * q.raggio, sinistra ? "freccia_s" : "freccia_d", sinistra ? -5.25f : 5.25f);   // sull'esterno
    }
    if (!g_.salita) cartello(g_.partenza + 62, "pendenza");
    else cartello(g_.arrivo + 120, "pendenza");
    for (float s = g_.partenza + 130, l = 0; s < g_.arrivo - 40; s += 12) {
        const auto& f = r_.fianco(s, false);
        if (f.parete > 4.4f && s > l && std::abs(p.in(s).curva) < 0.012f) cartello(s, "frana"), l = s + 480;
    }
    cartello(g_.salita ? g_.partenza + 48 : g_.arrivo + 34, "quota_1"), cartello(g_.salita ? g_.arrivo + 52 : g_.partenza - 26, "quota_3");
    for (float s = g_.partenza; s < g_.arrivo; s += 1)
        if (std::abs(p.in(s).p.z - 0.5f * (p.in(g_.partenza).p.z + p.in(g_.arrivo).p.z)) < 0.12f) { cartello(s, "quota_2"); break; }
    if (!g_.tornanti.empty()) cartello(g_.tornanti[g_.tornanti.size() / 2].s - 34, "belvedere");

    // la gente, giù e su: una gara che non dovrebbe esserci
    const auto ritrovo = [&](float b, float da, float a, int tanta, int seme) {
        for (float q = da; q < a; q += 3.4f + 2.2f * caso())
            for (const float lato : {1.0f, -1.0f}) {
                if (caso() > (tanta > 1 ? 0.88f : 0.62f)) continue;
                lungo(b + q, lato * (5.7f + 1.1f * caso()), 0, "folla_" + std::to_string(1 + (seme + static_cast<int>(caso() * 3.99f)) % 4) + "_", caso() < 0.5f, -1);
            }
        lungo(b + da + 2, 8.6f, 0, "fuoco_", false, 9), lungo(b + a - 3, -8.8f, 0, "fuoco_", false, 8);
        lungo(b + da - 6, 9.4f, 0, seme % 2 ? "pickup" : "familiare"), lungo(b + da - 9, -9.6f, 0, seme % 2 ? "familiare" : "pickup", true), lungo(b + a + 6, 9.8f, 0, seme % 2 ? "familiare" : "pickup", true);
    };
    ritrovo(P, g_.salita ? -8.0f : -14.0f, g_.salita ? 24.0f : 12.0f, 2, g_.codice);
    ritrovo(A, g_.salita ? -14.0f : -22.0f, g_.salita ? 24.0f : 10.0f, 2, g_.codice + 1);
    const float monte = fianco_basso(A, 1).monte > fianco_basso(A, -1).monte ? 1.0f : -1.0f;   // il bar sta dalla parte del monte
    lungo(A + 13, monte * 15.5f, 0, "bar"), lungo(A + 34, -monte * 7.6f, 0, "valico"), lungo(A + 3, monte * 10.6f, 0, "pickup"), lungo(A - 3, monte * 12.4f, 0, "familiare", true);
    for (const float s : {g_.partenza - 3.5f, g_.arrivo})     // i bengala segnano le due linee
        for (const float d : {-4.2f, 4.2f}) {
            V3 q = p.punto_a(s, d);
            q.z = p.in(s).p.z;
            cose_.push_back({q, s, d, "torcia_", false, true, 10});
        }

    // la linea elettrica scavalca il pendio dalla valle alla cima, e in alto sorveglia la torre
    const V3 mezzo = p.in(L * 0.5f).p;
    const float storta = 0.22f - 0.44f * caso(), dove = mezzo.x + 60 - 120 * caso();
    V3 prima{};
    for (float y = r_.y0() + 30; y < r_.y1() - 20; y += 62) {
        float x = dove + storta * (y - mezzo.y);
        for (int k = 0; k < 12 && r_.distanza(x, y) < 9; ++k) x += 4;
        if (!r_.dentro(x, y)) continue;
        const V3 q{x, y, r_.quota(x, y)};
        in_piano(x, y, "traliccio", false);
        if (prima.x != 0) fili_.push_back({prima, q});
        prima = q;
    }
    V3 cima{0, 0, -1e9f};
    for (float x = mezzo.x - 160; x < mezzo.x + 160; x += 12)
        for (float y = r_.y1() - 190; y < r_.y1() - 60; y += 12) if (const float z = r_.quota(x, y) - 0.12f * std::abs(x - mezzo.x) - 0.2f * (y - r_.y1() + 190); z > cima.z) cima = {x, y, z};
    in_piano(cima.x, cima.y, "torre", false);
}

void Passo::carica_sprite(const std::string& cartella) {
    static std::mutex m;
    static std::map<std::string, std::weak_ptr<const Disegni>> letti;
    {
        const std::lock_guard blocco(m);
        d_ = letti[cartella].lock();
        if (!d_) {
            auto d = std::make_shared<Disegni>(Disegni{FoglioCose::carica(cartella + "/passo"), FoglioCose::carica(cartella + "/paesaggio"), Immagine::png(cartella + "/passo_cielo.png"), Immagine::png(cartella + "/passo_valle.png"),
                                                       Immagine::png(cartella + "/passo_parapetto.png"), {}, {}});
            const Immagine sottobosco = Immagine::png(cartella + "/passo_sottobosco.png"), ghiaione = Immagine::png(cartella + "/passo_ghiaione.png");
            d->suoli = {sottobosco, sottobosco, ghiaione, ghiaione};
            for (std::uint8_t& c : d->suoli[Rilievo::prato].px) {   // il prato è lo stesso suolo con l'erba secca di fine estate
                const int r = c / 16, q = c % 16;
                c = r == TERRA ? I(PAGLIA, 2 + q) : r == CIPRESSO ? I(TERRA, 3 + q) : r == PAGLIA ? I(PAGLIA, q + 2) : c;
            }
            for (const Immagine& s : d->suoli) if (s.w != 128 || s.h != 128) throw std::runtime_error("le tessiture del Passo sono 128 × 128");
            if (d->parapetto.w != 1024 || d->parapetto.h != 180) throw std::runtime_error("passo_parapetto.png: 1024 × 180");
            // Tre luci e quattro distanze, tutte dalla tavolozza: chi guarda il sole si scalda, chi è lontano prende il viola dell'aria
            const Palette pal = Palette::carica(cartella + "/../palette/tramonto.pal");
            for (std::size_t l = 0; l < 3; ++l)
                for (std::size_t a = 0; a < 4; ++a) {
                    static constexpr float LUME[3][3] = {{0.66f, 0.68f, 0.86f}, {1, 1, 1}, {1.42f, 1.18f, 0.98f}}, VELO[4] = {0, 0.20f, 0.36f, 0.52f}, ARIA[3] = {92, 58, 122};
                    Tinte& t = d->toni[l][a];
                    for (int i = 0; i < 256; ++i) {
                        t[static_cast<std::size_t>(i)] = static_cast<std::uint8_t>(i);
                        const int rampa = i / 16;
                        if (i < 16 || (rampa >= VERNICE_A && rampa <= VERNICE_C) || (l == 1 && a == 0)) continue;
                        const Rgb c = pal.rgb(i);
                        std::array<float, 3> v{};
                        for (std::size_t q = 0; q < 3; ++q) v[q] = mescola(std::min(255.0f, static_cast<float>(c[q]) * LUME[l][q]), ARIA[q], VELO[a]);
                        float vicino = 1e18f;
                        for (int j = 16; j < 256; ++j) {
                            if (j / 16 >= VERNICE_A && j / 16 <= VERNICE_C) continue;
                            const Rgb w = pal.rgb(j);
                            const float dr = v[0] - static_cast<float>(w[0]), dg = v[1] - static_cast<float>(w[1]), db = v[2] - static_cast<float>(w[2]), e = 0.35f * dr * dr + 0.5f * dg * dg + 0.25f * db * db;
                            if (e < vicino) vicino = e, t[static_cast<std::size_t>(i)] = static_cast<std::uint8_t>(j);
                        }
                    }
                }
            letti[cartella] = d_ = d;
        }
    }
    for (Cosa& c : cose_) {
        const bool mossa = c.nome.back() == '_';
        const std::string nome = mossa ? c.nome + "0" : c.nome;
        c.foglio = d_->passo.ha(nome) ? 0 : 1;
        const FoglioCose& f = c.foglio ? d_->paesaggio : d_->passo;
        c.id = f.trova(nome);
        if (mossa) while (f.ha(c.nome + std::to_string(c.quanti))) ++c.quanti;
        const auto& [misura, v] = f.cosa(c.id).misure.front();
        c.mezza = static_cast<float>(std::max(v.ax, v.w - v.ax)) / misura, c.alta = static_cast<float>(v.ay) / misura;
    }
    barile_ = d_->passo.trova("barile"), steso_ = d_->passo.trova("barile_giu_0");
    for (int i = 0; i < 3; ++i) via_[i] = d_->passo.trova("via_" + std::to_string(i));
    via_[3] = d_->passo.trova("via_dietro");
}

int Passo::fotogramma(const Cosa& c, double tempo) const {
    if (c.quanti == 1) return c.id;
    const float fase = sorte(static_cast<std::uint32_t>(static_cast<int>(c.p.x * 13.0f)), 3);
    if (c.ritmo < 0) return c.id + (std::fmod(static_cast<float>(tempo) * (0.6f + 2.4f * segnali_.folla) + 7 * fase, 1.0f) < 0.15f + 0.6f * segnali_.folla);   // la gente si scalda con la gara
    return c.id + static_cast<int>(static_cast<float>(tempo) * c.ritmo + 8 * fase) % c.quanti;
}

// ---------------------------------------------------------------- il cielo e la valle

void Passo::fondale(Tela& t, const Sguardo& g) const {
    stendi_fondale(t, d_->cielo, g, SOLE), stendi_fondale(t, d_->valle, g, SOLE, true);
}

// ---------------------------------------------------------------- il terreno, una colonna alla volta

// Una striscia verticale di schermo. Ogni filo dipinge la sua dal terreno alle auto, su una tela a parte: due fili che scrivono vicini si aspettano
struct Passo::Vista {
    std::vector<float> z;                                    // le distanze a cui si guarda il terreno
    std::vector<std::int16_t> coperto;                       // per distanza e per colonna: da quale riga in giù è già dipinto quello che sta più vicino
    Tela tela;
    int x0 = 0, larga = 0;

    // Il ritaglio di chi sta a questa distanza: si legge con la x dello schermo
    const std::int16_t* taglia(float lontano) const {
        const auto k = std::max<std::ptrdiff_t>(0, std::upper_bound(z.begin(), z.end(), lontano) - z.begin() - 1);
        return coperto.data() + k * larga - x0;
    }
};

// Asfalto, righe, ghiaia: di che colore è la strada in un punto. qs e qd: quanti metri copre un pixel lungo la strada e di traverso. La chiamano centinaia
// di migliaia di pixel per quadro: il sorteggio si fa solo dove serve, e rappezzi e frenate sono già decisi
std::uint8_t Passo::piano(float s, float d, float qs, float qd, float lontano) const {
    const float a = std::abs(d), corsia = g_.strada.corsia;
    const int alterna = qs < 2.2f ? static_cast<int>(s * (1 / 6.0f)) & 1 : 0, aria = lontano < 60 ? 0 : lontano < 130 ? 1 : lontano < 260 ? 2 : 3;
    const bool vicino = qd < 0.2f;
    const auto frastaglio = [&](int quale, float quanto) { return vicino ? quanto * (sorte(static_cast<std::uint32_t>(s * 2.5f), U(quale + (d > 0))) - 0.5f) : 0.0f; };
    if (a < corsia - 0.12f || (a < corsia + 0.12f && a < corsia + frastaglio(1, 0.20f))) {
        const int asfalto = 4 + alterna + aria;
        for (const float linea : {g_.partenza, g_.arrivo})   // le due linee, date con il pennello
            if (std::abs(s - linea) < std::max(0.16f, 0.6f * qs) && a < 3.0f && (qd > 0.05f || sorte(U(d * 11.0f), U(linea)) > 0.12f)) return I(NEUTRO, aria > 1 ? 10 : 13);
        const float bianca = std::max(0.055f, 0.52f * qd);
        if (std::abs(a - LINEA) < bianca && (qd > 0.06f || sorte(static_cast<std::uint32_t>(s * 8.0f), d > 0 ? 3 : 4) > 0.10f)) return I(NEUTRO, aria > 1 ? 9 : aria ? 11 : 13);
        if (qd < 0.11f ? std::abs(a - 0.155f) < std::max(0.05f, 0.5f * qd) : a < std::max(0.15f, 0.55f * qd)) return I(PAGLIA, aria > 1 ? 8 : 11);
        if (qd > 0.10f || qs > 1.6f) return I(ASFALTO, asfalto);
        const Lato& qui = lati_[static_cast<std::size_t>(s)];
        if (qui.derapa < 90) {                               // le frenate e le derapate degli altri
            const float q = std::abs(d - qui.derapa);
            if (q < 0.11f || std::abs(q - 1.35f) < 0.10f) return I(ASFALTO, sorte(static_cast<std::uint32_t>(s * 3.0f), 9) < 0.8f ? 1 : 2);
        }
        if (d > qui.toppa && d < qui.toppa_a) return I(ASFALTO, qui.capo || d - qui.toppa < 0.05f || qui.toppa_a - d < 0.05f ? 1 : 2 + (aria > 0));   // rappezzi con il bordo di bitume
        if (qd < 0.03f && qui.crepa && a > 1.0f && a < 2.9f) {
            const float crepa = 0.35f * std::sin(s * 0.9f) + 0.22f * std::sin(s * 2.3f + 1) + 0.12f * std::sin(s * 6.1f);
            if (std::abs(d - 1.9f - crepa) < 0.022f || std::abs(d + 2.2f - 0.7f * crepa) < 0.018f) return I(ASFALTO, 1);
        }
        return I(ASFALTO, asfalto - (std::abs(a - 0.85f) < 0.22f || std::abs(a - 2.35f) < 0.22f));   // dove passano le gomme
    }
    const auto grana = [&](float fine, std::uint32_t quale) { return sorte(static_cast<std::uint32_t>(s / std::max(fine * 1.6f, qs)) * 7919u + U(d / std::max(fine, qd)), quale); };
    if (a < CIGLIO - 0.18f || a < CIGLIO + frastaglio(7, 0.35f)) {
        const float q = qd < 0.06f ? grana(0.03f, 61) : 0.5f;
        return I(TERRA, 6 + alterna + aria / 2 + (q > 0.93f ? 2 : q < 0.07f ? -2 : 0));
    }
    // oltre la ghiaia: terra battuta con gli aghi di pino, e il piazzale dove la strada si allarga
    const float q = qd < 0.25f ? grana(0.05f, 62) : 0.5f;
    return q < 0.12f ? I(CIPRESSO, 2 + aria) : q > 0.93f ? I(PAGLIA, 6) : I(TERRA, 3 + alterna + aria);
}

void Passo::colonne(Tela& t, const Sguardo& g, Vista& v) const {
    const std::size_t K = v.z.size(), quante = static_cast<std::size_t>(g.campo.w);
    const float c = std::cos(g.dir), s = std::sin(g.dir), ultimo = g_.strada.lunghezza(), per_focale = 1 / g.focale;
    const int su = g.campo.y, giu = g.campo.y + g.campo.h;
    std::uint8_t* pix = t.riga(0);
    const auto W = static_cast<std::size_t>(t.larghezza());
    static thread_local std::vector<std::int16_t> mio;       // una colonna dopo l'altra: alla fine si gira, che chi incolla legge per righe
    mio.resize(quante * K);
    for (int x = g.campo.x; x < g.campo.x + g.campo.w; ++x) {
        const float trav = (static_cast<float>(x) + 0.5f - g.cx) / g.focale, rx = c + s * trav, ry = s - c * trav;
        std::int16_t* coperto = &mio[static_cast<std::size_t>(x - g.campo.x) * K];
        int libero = giu;
        Rilievo::Cella prima;
        float yp = 0;
        bool c_era = false, letta = false;                   // letta: di `prima` si sa tutto, e non solo la quota
        std::size_t k = 0;
        for (; k < K; ++k) {
            const float z = v.z[k], px = g.pos.x + rx * z, py = g.pos.y + ry * z;
            if (!r_.dentro(px, py)) { c_era = false, coperto[k] = static_cast<std::int16_t>(libero); continue; }
            const float quota = r_.altezza(px, py), y = g.orizzonte + (g.pos.z - quota) * g.focale / z;
            const int alto = std::max(su, soffitto(std::max(y, -9e8f) - 0.5f));
            const bool si_vede = alto < libero;
            if (si_vede) {
                const Rilievo::Cella ora = r_.in(px, py);
                if (!c_era) prima = ora, yp = y + 1;
                else if (!letta) prima = r_.in(g.pos.x + rx * v.z[k - 1], g.pos.y + ry * v.z[k - 1]);
                const float zp = c_era ? v.z[k - 1] : z - 0.2f, dz = z - zp, righe = std::max(1.0f, yp - y), per_riga = dz / righe, per_dz = 1 / dz, gr = (ora.z - prima.z) * per_dz;
                const float larga = z * per_focale;          // m per pixel, di traverso
                const int aria = aria_a(z);
                bool strada = prima.d < Rilievo::LONTANO && ora.d < Rilievo::LONTANO && std::abs(ora.s - prima.s) < 30;
                float qs = 1, qd = 1, limite = 0;
                if (strada) {
                    limite = r_.fianco(ora.s, ora.d > 0).largo;
                    strada = std::min(std::abs(prima.d), std::abs(ora.d)) < limite || (prima.d > 0) != (ora.d > 0);
                }
                if (strada) {
                    const Lato& l = lati_[static_cast<std::size_t>(std::clamp(ora.s, 0.0f, ultimo - 1))];
                    const float tx = l.cx, ty = l.cy;
                    const float ax = std::abs(s * tx - c * ty) * larga, ay = std::abs(rx * tx + ry * ty) * per_riga, bx = std::abs(-s * ty - c * tx) * larga, by = std::abs(-rx * ty + ry * tx) * per_riga;
                    qs = std::max(ax, ay), qd = std::max(bx, by);
                }
                // la cella della tessitura è la potenza di due più vicina a quello che copre un pixel, nei due versi
                const auto celle = [](float m) { return 1.0f / std::bit_cast<float>(std::bit_cast<std::uint32_t>(std::max(m, 0.011f) * 1.57f) & 0x7F800000u); };
                const float cu = celle(std::max(std::abs(s) * larga, std::abs(rx) * per_riga)), cv = celle(std::max(std::abs(c) * larga, std::abs(ry + gr) * per_riga));
                const std::uint8_t* const suolo = d_->suoli[ora.suolo].px.data();   // 128 × 128. Chi scrive un pixel può aver toccato qualunque cosa: gli indirizzi si tengono da parte
                const std::uint8_t* const tono = d_->toni[ora.suolo == Rilievo::roccia ? std::min<std::size_t>(ora.luce, 1) : ora.luce][static_cast<std::size_t>(aria)].data();
                const float alla_riga = g.pos.z - prima.z + gr * zp, x0 = g.pos.x, y0 = g.pos.y + prima.z;
                std::uint8_t* pixel = pix + static_cast<std::size_t>(libero - 1) * W + static_cast<std::size_t>(x);
                for (int riga = libero - 1; riga >= alto; --riga, pixel -= W) {
                    const float sotto = (static_cast<float>(riga) + 0.5f - g.orizzonte) * per_focale + gr;
                    const float zz = std::abs(sotto) < 1e-5f ? z : std::clamp(alla_riga / sotto, zp, z);
                    if (strada) {
                        const float q = (zz - zp) * per_dz, d = mescola(prima.d, ora.d, q);
                        if (std::abs(d) < limite) { *pixel = piano(mescola(prima.s, ora.s, q), d, qs, qd, zz); continue; }
                    }
                    const float mx = x0 + rx * zz, my = y0 + ry * zz + gr * (zz - zp);
                    *pixel = tono[suolo[static_cast<std::size_t>((pavimento(my * cv) & 127) * 128 + (pavimento(mx * cu) & 127))]];
                }
                libero = alto, prima = ora;
            }
            coperto[k] = static_cast<std::int16_t>(libero);
            letta = si_vede, yp = y, c_era = true;
            if (libero <= su) { ++k; break; }
        }
        for (; k < K; ++k) coperto[k] = static_cast<std::int16_t>(libero);
    }
    for (std::size_t k = 0; k < K; ++k) {
        std::int16_t* riga = &v.coperto[k * quante];
        for (std::size_t x = 0; x < quante; ++x) riga[x] = mio[x * K + k];
    }
}

// ---------------------------------------------------------------- quello che ci sta sopra

void Passo::incolla_cosa(Tela& t, const Cosa& c, float x, float y, float misura, float lontano, double tempo, const Tinte& ombra, int fondo) const {
    (c.foglio ? d_->paesaggio : d_->passo).incolla(t, fotogramma(c, tempo), misura, {x, y, 1, 0, fondo, c.specchiata}, d_->toni[1][static_cast<std::size_t>(aria_a(lontano))], ombra);
}

void Passo::incolla_barile(Tela& t, float x, float y, float misura, bool steso, double giro, bool pieno, const Tinte& ombra, int fondo) const {
    static const Tinte AZZURRE = [] {                        // le fasce arancioni dei vuoti diventano azzurre
        Tinte q = uguali();
        static constexpr int TONO[6] = {4, 5, 7, 9, 10, 12};
        for (std::size_t i = 0; i < 6; ++i) q[LUCI * 16 + i] = I(MARE, TONO[i]);
        return q;
    }();
    const int quarto = static_cast<int>(std::floor(giro / (2 * std::numbers::pi) * 8)) & 3;   // le fasce si ripetono ogni mezzo giro
    d_->passo.incolla(t, steso ? steso_ + quarto : barile_, misura, {x, y, 1, 0, fondo, false}, pieno ? AZZURRE : uguali(), ombra);
}

// Una colonna di guardrail o di parapetto, dall'alto in giù
void Passo::colonna_riparo(Tela& t, int x, float y0, float alto, float misura, float s, Riparo r, int fondo) const {
    const Rettangolo& c = t.ritaglio();
    if (r == Riparo::guardrail) {
        static constexpr int TONO[10] = {13, 9, 7, 6, 3, 8, 7, 6, 4, 2};   // filo in luce, onda, solco, onda, ombra
        const int ya = static_cast<int>(std::lround(y0)), n = std::max(1, static_cast<int>(std::lround(alto * 0.43f)));
        for (int i = std::max(0, c.y - ya); i < n && ya + i < fondo; ++i) {
            const int f = n < 3 ? (i == 0 ? 0 : 6) : i * 10 / n;
            t.riga(ya + i)[x] = f == 0 ? I(PAGLIA, 12) : I(CROMO, TONO[f]);
        }
        return;
    }
    // la pietra: il disegno alla misura più vicina
    int livello = 0;
    while (livello < 3 && misura < static_cast<float>(128 >> livello) * 0.70f) ++livello;
    static constexpr int DA[4] = {0, 96, 144, 168};
    const int px = 128 >> livello, righe = 96 >> livello, col = pavimento(s * static_cast<float>(px)) & (px * 8 - 1);
    const Immagine& f = d_->parapetto;
    const int ya = std::max(c.y, static_cast<int>(std::lround(y0))), yb = std::min(fondo, static_cast<int>(std::lround(y0 + alto)));
    for (int y = ya; y < yb; ++y)
        if (const std::uint8_t q = f.at(col, DA[livello] + std::clamp(static_cast<int>((static_cast<float>(y) + 0.5f - y0) / alto * static_cast<float>(righe)), 0, righe - 1)); q > 1) t.riga(y)[x] = q;
}

void Passo::fascia(Tela& t, const Sguardo& g, const std::int16_t* fondi, float s0, float s1, bool sinistra, Riparo r) const {
    const float d = sinistra ? FILO_GUARDRAIL : -FILO_GUARDRAIL, alto = 0.75f;
    const auto punto_di = [&](float s, float z) { V3 p = g_.strada.punto_a(s, d); p.z += z; return g.proietta(p); };
    auto a = punto_di(s0, alto), b = punto_di(s1, alto);
    float sa = s0, sb = s1;
    if (a.lontano < 0.9f && b.lontano < 0.9f) return;
    if (a.lontano < 0.9f || b.lontano < 0.9f) {              // taglio davanti agli occhi
        const float s = s0 + (s1 - s0) * (0.9f - a.lontano) / (b.lontano - a.lontano);
        if (a.lontano < b.lontano) a = punto_di(s, alto), sa = s;
        else b = punto_di(s, alto), sb = s;
    }
    if (a.x > b.x) std::swap(a, b), std::swap(sa, sb);
    const int xa = std::max(g.campo.x, static_cast<int>(std::lround(a.x))), xb = std::min(g.campo.x + g.campo.w, std::max(static_cast<int>(std::lround(a.x)) + 1, static_cast<int>(std::lround(b.x))));
    if (r == Riparo::guardrail) {                            // il paletto sta dietro la lamiera, e può cadere in una striscia dove la lamiera non c'è
        const auto q = punto_di(s0, 0.72f);
        const int w = std::max(1, static_cast<int>(0.16f * q.misura)), h = static_cast<int>(0.76f * q.misura), x = static_cast<int>(q.x) - w / 2;
        if (q.lontano > 1.5f)
            for (int xx = std::max(x, g.campo.x); xx < std::min(x + w, g.campo.x + g.campo.w); ++xx)
                for (int y = std::max(g.campo.y, static_cast<int>(q.y)); y < std::min<int>(fondi[xx], static_cast<int>(q.y) + h + 1); ++y) t.riga(y)[xx] = I(TERRA, xx > x + w * 2 / 3 && w > 2 ? 7 : 1);
    }
    for (int x = xa; x < xb; ++x) {
        const float k = b.x - a.x > 0.5f ? std::clamp((static_cast<float>(x) + 0.5f - a.x) / (b.x - a.x), 0.0f, 1.0f) : 0.0f, y0 = mescola(a.y, b.y, k), m = mescola(a.misura, b.misura, k);
        const float s = mescola(sa * a.misura, sb * b.misura, k) / m;   // corretta in prospettiva
        colonna_riparo(t, x, y0, alto * m, m, s, r, std::min<int>(fondi[x], g.campo.y + g.campo.h));
    }
}

// Graffi, sassolini, aghi: trattini fermi a terra. Solo vicino, dove si leggono
void Passo::segni(const Sguardo& g, float s, std::vector<Segno>& v) const {
    const int qui = pavimento(s);
    for (int i = -46; i <= 46; ++i) {
        const int m = qui + i;
        if (m < 0 || static_cast<float>(m) >= g_.strada.lunghezza() - 1) continue;
        for (int j = 0; j < 15; ++j) {
            const auto a = U(m), b = U(j * 7 + 100);
            const float d = -4.9f + 9.8f * sorte(a, b), ss = static_cast<float>(m) + sorte(a, b + 1);
            const V3 p = g_.strada.punto_a(ss, d);
            const auto q = g.proietta(p);
            if (q.lontano < 2.0f || q.lontano > 46.0f || q.x < static_cast<float>(g.campo.x) || q.x >= static_cast<float>(g.campo.x + g.campo.w)) continue;
            const float largo = (0.07f + 0.36f * sorte(a, b + 2)) * q.misura;
            if (largo < 1.5f) continue;
            const bool strada = std::abs(d) < g_.strada.corsia - 0.1f;
            const float chi = sorte(a, b + 3);
            v.push_back({q, largo, std::max(1, static_cast<int>(0.045f * q.misura * (g.pos.z - p.z) / q.lontano)),
                         strada ? I(ASFALTO, chi < 0.5f ? 2 : chi < 0.85f ? 7 : 8) : chi < 0.4f ? I(TERRA, 3) : chi < 0.75f ? I(TERRA, 9) : I(CIPRESSO, 3)});
        }
    }
}

void Passo::disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    const bool piccolo = g.campo.w < 300;
    fondale(t, g);
    std::vector<Segno> a_terra;
    if (!piccolo) segni(g, s, a_terra);

    // tutto quello che si vede, dal più lontano
    enum Che : std::uint8_t { cosa, riparo_s, riparo_d, comparsa, filo, via };
    struct Voce { float z; Che che; int i; Sguardo::Punto q; float da = -1e9f, a = 1e9f; };   // da … a: le colonne che può toccare
    std::vector<Voce> voci;
    voci.reserve(1200);
    const float mezzo = static_cast<float>(g.campo.x) + 0.5f * static_cast<float>(g.campo.w), limite = piccolo ? 200.0f : VISTA, sx = static_cast<float>(g.campo.x), dx = static_cast<float>(g.campo.x + g.campo.w);
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const auto q = g.proietta(cose_[i].p);
        if (q.lontano < 1.6f || q.lontano > limite || q.x + cose_[i].mezza * q.misura < sx || q.x - cose_[i].mezza * q.misura > dx) continue;
        voci.push_back({q.lontano, cosa, static_cast<int>(i), q, q.x - cose_[i].mezza * q.misura - 4, q.x + cose_[i].mezza * q.misura + 4});
    }
    for (int lato = 0; lato < 2; ++lato)
        for (int m = 0; m + 4 < static_cast<int>(g_.strada.lunghezza()); m += 4) {
            const Riparo r = ripari_[lato][static_cast<std::size_t>(m) + 2];
            if (r != Riparo::guardrail && r != Riparo::parapetto) continue;
            const auto q = g.proietta(g_.strada.punto_a(static_cast<float>(m) + 2, lato ? FILO_GUARDRAIL : -FILO_GUARDRAIL));
            if (q.lontano < -1.5f || q.lontano > limite || std::abs(q.x - mezzo) > 0.5f * static_cast<float>(g.campo.w) + 3 * q.misura + (q.lontano < 4 ? 1e5f : 0.0f)) continue;
            Voce w{q.lontano, lato ? riparo_s : riparo_d, m, q};
            const auto a = g.proietta(g_.strada.punto_a(static_cast<float>(m), lato ? FILO_GUARDRAIL : -FILO_GUARDRAIL)), b = g.proietta(g_.strada.punto_a(static_cast<float>(m) + 4, lato ? FILO_GUARDRAIL : -FILO_GUARDRAIL));
            if (a.lontano > 1.6f && b.lontano > 1.6f) w.da = std::min(a.x, b.x) - 4 - 0.2f * a.misura, w.a = std::max(a.x, b.x) + 4 + 0.2f * a.misura;
            voci.push_back(w);
        }
    for (std::size_t i = 0; i < scena.size(); ++i) {
        const auto q = g.proietta(g_.strada.punto_a(scena[i].s, scena[i].d));
        voci.push_back({q.lontano, comparsa, static_cast<int>(i), q});
    }
    if (!piccolo)
        for (std::size_t i = 0; i < fili_.size(); ++i) {
            const auto q = g.proietta(mescola(fili_[i][0], fili_[i][1], 0.5f));
            if (q.lontano > 5 && q.lontano < limite) voci.push_back({q.lontano, filo, static_cast<int>(i), q});
        }
    if (segnali_.via >= 0) {
        const auto q = g.proietta(g_.strada.in(g_.partenza + 5.0f).p);
        if (q.lontano > 1.6f && q.lontano < 120) voci.push_back({q.lontano, via, 0, q});
    }
    std::stable_sort(voci.begin(), voci.end(), [](const Voce& a, const Voce& b) { return a.z > b.z; });

    const int fetta = piccolo ? 32 : 48;
    std::mutex turno_auto;
    std::uint8_t* const quadro = t.riga(0);
    const auto riga_quadro = static_cast<std::size_t>(t.larghezza());
    in_parallelo((g.campo.w + fetta - 1) / fetta, [&](int i) {
        static thread_local Vista v;
        Sguardo q = g;                                       // lo stesso sguardo, ma si dipinge solo questa striscia
        q.campo.x = g.campo.x + i * fetta, q.campo.w = std::min(fetta, g.campo.x + g.campo.w - q.campo.x);
        v.z.clear(), v.x0 = q.campo.x, v.larga = q.campo.w;
        for (float z = 1.1f; z < (piccolo ? 300.0f : VISTA); z += std::max(0.22f, (piccolo ? 0.028f : 0.015f) * z)) v.z.push_back(z);
        v.coperto.resize(static_cast<std::size_t>(v.larga) * v.z.size());
        Tela& mia = v.tela;
        const auto ricopia = [&](bool andata) {
            for (int y = q.campo.y; y < q.campo.y + q.campo.h; ++y) {
                std::uint8_t *qui = mia.riga(y) + q.campo.x, *sua = quadro + static_cast<std::size_t>(y) * riga_quadro + q.campo.x;
                if (andata) std::copy_n(sua, q.campo.w, qui);
                else std::copy_n(qui, q.campo.w, sua);
            }
        };
        ricopia(true), mia.imposta_ritaglio(q.campo);
        colonne(mia, q, v);
        for (const Segno& w : a_terra) {
            if (w.q.x + w.largo < static_cast<float>(q.campo.x) || w.q.x - w.largo > static_cast<float>(q.campo.x + q.campo.w)) continue;
            const int fondo = v.taglia(w.q.lontano - 0.4f)[std::clamp(static_cast<int>(w.q.x), q.campo.x, q.campo.x + q.campo.w - 1)];
            for (int r = 0; r < w.alto; ++r) {
                const int yy = static_cast<int>(w.q.y) + r;
                if (yy >= q.campo.y && yy < std::min(q.campo.y + q.campo.h, fondo)) striscia(mia.riga(yy), q.campo, w.q.x - w.largo * 0.5f, w.q.x + w.largo * (r % 2 ? 0.36f : 0.5f), w.colore);
            }
        }
        for (const Voce& w : voci) {
            if (w.a < static_cast<float>(q.campo.x) || w.da > static_cast<float>(q.campo.x + q.campo.w)) continue;
            switch (w.che) {
                case cosa: {
                    const Cosa& c = cose_[static_cast<std::size_t>(w.i)];
                    mia.imposta_fondi(v.taglia(w.z - 0.5f - 0.012f * w.z));
                    incolla_cosa(mia, c, w.q.x, w.q.y, w.q.misura, w.z, tempo, ombra, 1 << 20);
                    break;
                }
                case riparo_s: case riparo_d: {
                    const bool sinistra = w.che == riparo_s;
                    fascia(mia, q, v.taglia(w.z - 2.2f), static_cast<float>(w.i), static_cast<float>(w.i + 4), sinistra, ripari_[sinistra][static_cast<std::size_t>(w.i) + 2]);
                    break;
                }
                case comparsa: {
                    const Comparsa& c = scena[static_cast<std::size_t>(w.i)];
                    mia.imposta_fondi(v.taglia(w.z - c.mezza));
                    std::lock_guard uno(turno_auto);        // chi porta le auto non sa che siamo in tanti
                    c.incolla(mia, 1 << 20);
                    break;
                }
                case filo: {
                    const auto& [a, b] = fili_[static_cast<std::size_t>(w.i)];
                    const std::int16_t* fondi = v.taglia(w.z);
                    for (const auto& [lato, alto] : {std::pair{-1.2f, 8.4f}, std::pair{1.2f, 8.4f}, std::pair{0.0f, 7.4f}}) {
                        Sguardo::Punto primo{};
                        for (int j = 0; j <= 12; ++j) {
                            const float k = static_cast<float>(j) / 12;
                            V3 r = mescola(a, b, k);
                            r.x += lato, r.z += alto - 8.0f * k * (1 - k);
                            const auto ora = g.proietta(r);
                            if (j && primo.lontano > 2 && ora.lontano > 2 && std::abs(ora.x) < 3000 && std::abs(primo.x) < 3000 && std::max(primo.x, ora.x) >= static_cast<float>(q.campo.x) &&
                                std::min(primo.x, ora.x) <= static_cast<float>(q.campo.x + q.campo.w)) {
                                const int n = std::max(1, static_cast<int>(std::max(std::abs(ora.x - primo.x), std::abs(ora.y - primo.y))));
                                for (int u = 0; u <= n && n < 4000; ++u) {
                                    const float f = static_cast<float>(u) / static_cast<float>(n);
                                    const int xx = static_cast<int>(mescola(primo.x, ora.x, f)), yy = static_cast<int>(mescola(primo.y, ora.y, f));
                                    if (xx >= q.campo.x && xx < q.campo.x + q.campo.w && yy >= q.campo.y && yy < std::min<int>(q.campo.y + q.campo.h, fondi[xx])) mia.riga(yy)[xx] = I(NUVOLE, 1);
                                }
                            }
                            primo = ora;
                        }
                    }
                    break;
                }
                case via: {
                    mia.imposta_fondi(nullptr);
                    const bool di_fronte = std::cos(g.dir - g_.strada.in(g_.partenza).dir) > 0;
                    d_->passo.incolla(mia, di_fronte ? via_[std::clamp(segnali_.via, 0, 2)] : via_[3], w.q.misura, {w.q.x, w.q.y}, uguali(), ombra);
                    break;
                }
            }
            mia.imposta_fondi(nullptr);
        }
        ricopia(false);
    });
    t.imposta_ritaglio(prima);
}

// ---------------------------------------------------------------- di fianco

// La strada è srotolata: ogni riga di terra è a una distanza sola, e il mondo scorre dietro. Dal lato del monte si ha davanti la valle, dall'altro la roccia
void Passo::disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    fondale(t, g);
    const float h = g.pos.z - g_.strada.in(s).p.z, lato = d_occhio > 0 ? 1.0f : -1.0f, L = g_.strada.lunghezza() - 1;
    const bool oltre = lato < 0;                             // il fianco che si ha davanti: quello di sinistra se si guarda da destra
    const auto x_di = [&](float ss, float misura) { return g.cx - lato * (ss - s) * misura; };
    const int sx = g.campo.x, dx = g.campo.x + g.campo.w;
    for (int y = g.campo.y + g.campo.h - 1; y > static_cast<int>(g.orizzonte); --y) {
        const float misura = (static_cast<float>(y) + 0.5f - g.orizzonte) / h, d = d_occhio - lato * g.focale / misura, a = std::abs(d);
        const bool di_la = (d > 0) == oltre;
        if (di_la && a > 30) break;
        std::uint8_t* r = t.riga(y);
        const float qd = g.focale / (misura * misura * h);
        for (int x = sx; x < dx; ++x) {
            const float ss = std::clamp(s - lato * (static_cast<float>(x) + 0.5f - g.cx) / misura, 0.0f, L);
            if (di_la && a > 5) {                            // oltre il ciglio: il prato in piano, il pendio che sale, o niente
                const auto& f = r_.fianco(ss, oltre);
                if (a > f.largo && f.salto > f.parete) continue;
                if (a > f.largo) { r[x] = d_->toni[0][0][d_->suoli[Rilievo::bosco].at(pavimento(ss * 32) & 127, pavimento(a * 16) & 127)]; continue; }
            }
            // senza le due tinte alternate, che di fianco sarebbero pali
            r[x] = piano(6.0f * std::floor(ss / 12.0f) * 2 + std::fmod(ss, 6.0f), d, 1 / misura, qd, 10);
        }
    }
    struct Voce { float d; int che, i; };
    std::vector<Voce> voci;
    const auto al = [&](float ss, float d) { const float z = std::max(0.2f, lato * (d_occhio - d)), m = g.focale / z; return Sguardo::Punto{x_di(ss, m), g.orizzonte + h * m, m, z}; };
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const Cosa& c = cose_[i];
        if (!c.ciglio || std::abs(c.s - s) > 60 || lato * (d_occhio - c.d) < 2.2f || c.nome[0] == 't' || c.nome.starts_with("freccia") || c.nome.starts_with("quota") || c.nome.starts_with("pend") || c.nome.starts_with("frana")) continue;
        voci.push_back({c.d, 0, static_cast<int>(i)});
    }
    for (int m = static_cast<int>(s / 4) * 4 - 40; m < static_cast<int>(s) + 44; m += 4)
        if (m >= 0 && static_cast<float>(m) + 4 < L)
            if (const Riparo r = ripari_[oltre][static_cast<std::size_t>(m) + 2]; r == Riparo::guardrail || r == Riparo::parapetto) voci.push_back({oltre ? FILO_GUARDRAIL : -FILO_GUARDRAIL, 1, m});
    std::stable_sort(voci.begin(), voci.end(), [&](const Voce& a, const Voce& b) { return lato * a.d < lato * b.d; });
    // dietro la parete il bosco: file di alberi a passo fisso, ognuno sempre al suo posto
    const auto alto = [&](const Rilievo::Fianco& f, float d) { return f.parete * 0.8f + (d - 13) * 0.35f * std::min(1.0f, f.parete / 1.5f); };   // m: il pendio sopra la parete
    for (const float d : {26.0f, 19.0f, 13.5f}) {
        const auto terra = al(s, oltre ? d : -d);
        for (int x = sx; x < dx; ++x) {                      // prima la terra su cui stanno, se no restano per aria
            const float ss = std::clamp(s - lato * (static_cast<float>(x) + 0.5f - g.cx) / terra.misura, 0.0f, L), su = alto(r_.fianco(ss, oltre), d);
            const int y0 = std::max(g.campo.y, static_cast<int>(terra.y - su * terra.misura + 5 * sorte(U(x / 3), U(d)))), y1 = std::min(g.campo.y + g.campo.h, static_cast<int>(terra.y));
            for (int y = y0; y < y1; ++y) t.pixel(x, y, d_->toni[0][y < y0 + 4 && d < 20 ? 1 : 0][d_->suoli[Rilievo::bosco].at(pavimento(ss * 26) & 127, (y - g.campo.y) & 127)]);
        }
        for (int m = pavimento((s - 40 - d) / 6); m < pavimento((s + 40 + d) / 6); ++m) {
            const float caso = sorte(U(m), U(d)), ss = (static_cast<float>(m) + 0.8f * caso) * 6;
            if (ss < 0 || ss > L) continue;
            const auto& f = r_.fianco(ss, oltre);
            if (f.parete < 1.5f || caso > 0.86f) continue;
            const auto q = al(ss, oltre ? d : -d);
            const int id = d_->passo.trova((caso < 0.3f ? "pino_" : "abete_") + std::to_string(1 + static_cast<int>(caso * 30) % 3));
            d_->passo.incolla(t, id, q.misura, {q.x, q.y - alto(f, d) * q.misura + 3, 1, 0, 1 << 20, static_cast<int>(caso * 100) % 2 == 0}, d_->toni[0][0], ombra);
        }
    }
    std::size_t messe = 0;
    const auto fino_a = [&](float d) {
        for (; messe < voci.size() && lato * voci[messe].d < lato * d; ++messe) {
            const Voce& w = voci[messe];
            if (w.che == 0) {
                const Cosa& c = cose_[static_cast<std::size_t>(w.i)];
                const auto q = al(c.s, c.d);
                if (std::abs(q.x - g.cx) < 480 + c.mezza * q.misura) incolla_cosa(t, c, q.x, q.y, q.misura, 10, tempo, ombra, 1 << 20);
                continue;
            }
            const auto q = al(static_cast<float>(w.i), w.d);
            const Riparo r = ripari_[oltre][static_cast<std::size_t>(w.i) + 2];
            const float x0 = std::min(q.x, q.x - lato * 4 * q.misura), x1 = std::max(q.x, q.x - lato * 4 * q.misura);
            if (r == Riparo::guardrail)
                for (int y = static_cast<int>(q.y - 0.72f * q.misura); y < static_cast<int>(q.y); ++y) if (y >= g.campo.y && y < g.campo.y + g.campo.h) striscia(t.riga(y), g.campo, q.x - 0.08f * q.misura, q.x + 0.08f * q.misura, I(TERRA, 1));
            for (int x = std::max(sx, static_cast<int>(std::lround(x0))); x < std::min(dx, static_cast<int>(std::lround(x1))); ++x)
                colonna_riparo(t, x, q.y - 0.75f * q.misura, 0.75f * q.misura, q.misura, s - lato * (static_cast<float>(x) + 0.5f - g.cx) / q.misura, r, g.campo.y + g.campo.h);
        }
    };
    fino_a(lato * 4.0f > 0 ? 4.0f : -4.0f);
    for (const Comparsa& c : scena) if (c.oltre) c.incolla(t, 1 << 20);
    if (segnali_.via >= 0) {
        const auto q = al(g_.partenza + 5, 0);
        if (std::abs(q.x - g.cx) < 600) d_->passo.incolla(t, via_[std::clamp(segnali_.via, 0, 2)], q.misura, {q.x, q.y}, uguali(), ombra);
    }
    for (const Comparsa& c : scena) if (!c.oltre) c.incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

}  // namespace octane
