#include "grafica/collina.hpp"

#include <cstdio>
#include <map>
#include <mutex>
#include <numbers>
#include <stdexcept>

#include "grafica/rumore.hpp"
#include "toml.hpp"

namespace octane {

namespace {

constexpr float PIG = std::numbers::pi_v<float>;
constexpr float SOLE = -0.25f;                               // rad: dov'è sceso, a destra di chi sale
constexpr float VISTA = 520.0f;                              // m: oltre c'è il fondale
constexpr float GHIAIA = 5.6f;                               // m: dove finisce la banchina
constexpr std::uint32_t SEME = 1969;
constexpr float CIFRE_X = 0.84f, CIFRE_Y = 2.34f, CIFRE_H = 0.64f;   // m: la finestra del tabellone, dal piede: il bordo destro delle cifre, la loro cima, quanto sono alte

std::uint8_t I(int rampa, int tono) { return static_cast<std::uint8_t>(rampa * 16 + std::clamp(tono, 0, 15)); }
std::uint32_t U(int v) { return static_cast<std::uint32_t>(v); }
std::uint32_t U(float v) { return static_cast<std::uint32_t>(pavimento(v)); }
const Tinte& uguali() { static const Tinte t = tinte_uguali(); return t; }
int aria_a(float lontano) { return lontano < 75 ? 0 : lontano < 150 ? 1 : lontano < 290 ? 2 : 3; }

// m dall'asse: fin dove è spianato. A sinistra di più, dove stanno i pozzi; in partenza e in cima c'è posto per la gente
float spianata(float s, float dosso, bool sinistra) {
    const float base = sinistra ? 19.0f : 11.5f, cima = 1 - gradino(20, 75, std::abs(s - dosso)), via = 1 - gradino(30, 80, std::abs(s - 60));
    return base + 5.0f * std::max(cima, via) + 1.6f * std::sin(s * 0.043f + (sinistra ? 0.0f : 2.0f));
}

}  // namespace

Collina::Strada Collina::leggi(const std::string& cartella) {
    const std::string file = cartella + "/collina.toml";
    Strada q;
    q.giornata.strada = Percorso::carica(file);
    const toml::table t = toml::parse_file(file);            // se non si legge l'ha già detto carica()
    q.giornata.partenza = t["partenza"].value_or(0.0f), q.giornata.arrivo = t["arrivo"].value_or(0.0f), q.dosso = t["dosso"].value_or(0.0f);
    if (!(q.giornata.partenza > 10 && q.dosso > q.giornata.partenza + 50 && q.giornata.arrivo > q.dosso + 50 && q.giornata.strada.lunghezza() > q.giornata.arrivo + 200))
        throw std::runtime_error(file + ": partenza, dosso e arrivo vanno in quest'ordine, con 200 metri per fermarsi");
    return q;
}

// Un crinale: spianato ai lati della strada, poi scende sempre più ripido, così la sua terra si nasconde da sola e sotto si vede la città
void Collina::modella(const Percorso& p, float dosso, Rilievo::Cella& c, float x, float y, float s, float d) {
    static const Rumore largo(SEME + 5), fino(SEME + 9, 0.6f);
    const auto q = p.in(s);
    const float a = std::abs(d), piano_a = spianata(s, dosso, d > 0), oltre = std::max(0.0f, a - piano_a);
    const float giu = oltre < 42 ? 0.04f * oltre + oltre * oltre / 140 : 0.04f * oltre + 12.6f + 0.6f * (oltre - 42);
    // a sinistra, a mezza salita, una gobba con i pozzi più vecchi
    const float gx = (s - 330) / 85, gy = (d - 58) / 27, poggio = d > 0 ? 15.0f * std::exp(-gx * gx - gy * gy) * gradino(GHIAIA, GHIAIA + 16, a) : 0.0f;
    const float mosso = gradino(GHIAIA + 0.6f, piano_a + 6, a);
    c.z = q.p.z + std::sin(q.inclinazione) * std::clamp(d, -5.0f, 5.0f) - giu + poggio + mosso * (0.55f * fino.morbido(x * 0.28f, y * 0.28f) + 0.9f * largo.morbido(x * 0.06f, y * 0.06f));
    const float macchia = largo.morbido(x * 0.30f, y * 0.30f);
    c.suolo = macchia > 0.45f || oltre > 24 ? Rilievo::bosco : macchia < -0.42f ? Rilievo::ghiaione : Rilievo::prato;
    // l'ultima luce viene da davanti a destra, radente: accende quello che guarda di là
    const float verso_sole = (d < 0 ? 1.0f : -1.0f) * gradino(0, 24, oltre) + 0.5f * fino.morbido(x * 0.22f + 7, y * 0.22f) + (s > dosso ? 0.35f : -0.1f);
    c.luce = verso_sole > 0.55f ? 2 : verso_sole > -0.35f || c.suolo == Rilievo::ghiaione ? 1 : 0;   // la ghiaia è chiara: in ombra piena sembrerebbe un buco
}

Collina::Collina(const Strada& q)
    : Versante({-2.05f, 2.05f, 8.6f, 0.86f, -10.6f, 10.6f, true}, q.giornata, 150.0f, [&q](Rilievo::Cella& c, float x, float y, float s, float d) { modella(q.giornata.strada, q.dosso, c, x, y, s, d); }), dosso_(q.dosso) {
    // il guardrail protegge la gente attorno al dosso, e a sinistra continua per tutta la curva
    bordi_.push_back({0, -FILO_GUARDRAIL, true, dosso_ - 44, dosso_ + 76});
    bordi_.push_back({1, FILO_GUARDRAIL, true, dosso_ - 44, dosso_ + 272});
    arreda();
}

bool Collina::guardrail(float s, bool sinistra) const { const Bordo& b = bordi_[sinistra]; return s >= b.da && s < b.a; }

Luogo::Gobba Collina::gobba(float s, float centro) const {
    const auto a = g_.strada.in(centro), b = g_.strada.in(s);
    return {b.p.z - a.p.z - std::tan(a.pendenza) * (std::clamp(s, 0.0f, g_.strada.lunghezza()) - std::clamp(centro, 0.0f, g_.strada.lunghezza())), b.pendenza - a.pendenza};
}

void Collina::arreda() {
    const Percorso& p = g_.strada;
    const float L = p.lunghezza(), P = g_.partenza, A = g_.arrivo, C = dosso_;
    std::uint32_t n = SEME;
    const auto caso = [&] { return sorte(++n, 43); };
    const auto metti = [&](float s, float d, std::string nome, bool gira = false, float ritmo = 0, float giu = 0) {
        V3 q = p.punto_a(s, d);
        q.z = (std::abs(d) < GHIAIA ? p.in(s).p.z : r_.quota(q.x, q.y)) - giu;
        cose_.push_back({q, s, d, std::move(nome), gira, ritmo});
    };
    const auto uno = [&](const char* base, int quanti) { return std::string(base) + std::to_string(1 + static_cast<int>(caso() * 0.999f * static_cast<float>(quanti))); };
    std::vector<std::array<float, 3>> occupato;              // s, d, raggio: lì l'erba non cresce e non ci si mette altro
    const auto grosso = [&](float s, float d, float raggio, const std::string& nome, bool gira = false, float ritmo = 0) { metti(s, d, nome, gira, ritmo), occupato.push_back({s, d, raggio}); };
    const auto libero = [&](float s, float d, float extra = 0) { return std::none_of(occupato.begin(), occupato.end(), [&](const auto& o) { return std::hypot(s - o[0], d - o[1]) < o[2] + extra; }); };

    // la partenza: la baracca, i fusti accesi, la gente
    grosso(P + 26, 17.5f, 7, "baracca"), grosso(P - 6, 14.5f, 4, "cofano_1"), grosso(P + 9, -12.5f, 4, "cofano_2", true), grosso(P + 44, -13.5f, 5, "serbatoio_1");
    grosso(P + 2, 9.3f, 1.2f, "falo_", false, 9), grosso(P + 15, -8.9f, 1.2f, "falo_", false, 8);
    for (float s = P - 5; s < P + 30; s += 4.2f + 2 * caso())
        for (const float lato : {1.0f, -1.0f}) if (caso() < 0.72f) metti(s, lato * (7.1f + 0.9f * caso()), uno("folla_", 3) + "_", caso() < 0.5f, -1);
    // il dosso: è lì che si viene a guardare
    grosso(C + 14, 13.5f, 6, "furgone_panini"), grosso(C - 12, 13.0f, 4, "cofano_2"), grosso(C - 27, 14.0f, 4, "cofano_1"), grosso(C + 4, -12.8f, 4, "cofano_1", true), grosso(C - 20, -12.0f, 4, "cofano_2", true);
    grosso(C - 3, 9.6f, 1.2f, "falo_", false, 9), grosso(C + 22, -9.2f, 1.2f, "falo_", false, 8);
    for (float s = C - 38; s < C + 60; s += 3.6f + 2.2f * caso())
        for (const float lato : {1.0f, -1.0f}) if (caso() < 0.80f) metti(s, lato * (6.9f + 1.2f * caso()), uno("folla_", 3) + "_", caso() < 0.5f, -1);
    grosso(C + 46, -8.9f, 2.5f, "tabellone");
    // l'arrivo
    metti(A, 0, "arrivo");
    for (float s = A - 12; s < A + 22; s += 4.5f + 2 * caso()) for (const float lato : {1.0f, -1.0f}) if (caso() < 0.6f) metti(s, lato * (7.3f + 1.0f * caso()), uno("folla_", 3) + "_", caso() < 0.5f, -1);
    grosso(A + 8, 12.0f, 4, "cofano_1"), grosso(A + 18, -10.5f, 4, "cofano_2", true);

    // i pozzi: pompe sulla spianata, torri più indietro. Ogni pompa va per conto suo
    for (float s = P + 78, k = 0; s < L - 40; s += 47 + 22 * caso(), ++k) {
        if (std::abs(s - C) < 46 || std::abs(s - A) < 24) continue;
        const float d = 12.0f + 4.5f * caso();
        if (libero(s, d, 5)) grosso(s, d, 5, caso() < 0.68f ? "pompa_" : "pompetta_", caso() < 0.4f, 4.6f + 2.2f * caso());
        if (caso() < 0.5f && libero(s + 9, -10.8f, 4)) grosso(s + 9, -10.8f - 1.5f * caso(), 3.5f, "pompetta_", caso() < 0.5f, 4 + 2 * caso());
    }
    static constexpr struct { float s, d; const char* nome; } TORRI[] = {
        {120, 34, "torre_legno"}, {176, -23, "torre_legno"}, {212, 47, "torre_acciaio"}, {268, 40, "torre_legno"}, {305, 62, "torre_mozza"}, {338, 55, "torre_legno"}, {372, 66, "torre_legno"}, {404, 38, "torre_acciaio"},
        {388, -24, "torre_mozza"}, {462, 31, "torre_legno"}, {486, -27, "torre_acciaio"}, {548, 42, "torre_legno"}, {628, 30, "torre_acciaio"}, {664, -22, "torre_legno"}, {742, 27, "torre_legno"}, {806, -25, "torre_mozza"},
        {880, 33, "torre_acciaio"}, {948, -24, "torre_legno"}, {1010, 28, "torre_legno"}, {1090, -27, "torre_acciaio"}, {1160, 30, "torre_legno"}};
    for (const auto& q : TORRI) if (q.s < L - 20) grosso(q.s, q.d, 5, q.nome, caso() < 0.5f);
    grosso(150, 24, 5, "serbatoio_2"), grosso(162, 26.5f, 5, "serbatoio_1"), grosso(440, 21, 5, "serbatoio_1"), grosso(452, 23, 5, "serbatoio_2"), grosso(715, 20.5f, 5, "serbatoio_2"), grosso(286, 25, 3, "fiaccola_", false, 9), grosso(690, -19, 3, "fiaccola_", true, 8);
    for (float s = P + 60; s < L - 30; s += 24 + 30 * caso()) if (const float d = 8.6f + 0.6f * caso(); std::abs(s - C) > 66 && libero(s, d, 2)) grosso(s, d, 2.2f, caso() < 0.75f ? uno("tubi_", 2) : caso() < 0.5f ? std::string("valvola") : std::string("fusti"), caso() < 0.5f);

    // lampioni a sinistra, fili a destra
    for (float s = P - 24; s < L - 10; s += 62) metti(s, 6.7f, "palo_luce"), lampioni_.push_back({s, 6.7f});
    for (float s = P - 40; s < L - 10; s += 44) if (std::abs(s - C - 46) > 6) metti(s, -9.9f, "palo_fili");
    // cartelli, a destra di chi sale
    metti(P + 38, -6.5f, "cartello_pozzo"), metti(P + 200, -6.4f, "metri_200"), metti(P + 400, -6.4f, "metri_400"), metti(P + 600, -6.4f, "metri_600");
    metti(C - 185, -6.4f, "cartello_scalare"), metti(C - 130, -6.4f, "cartello_dosso"), metti(C + 62, -6.4f, "cartello_curva_d");
    for (float s = C + 112; s < C + 236; s += 14) metti(s, 6.5f, "freccia_d");
    grosso(P + 128, -11.5f, 4, "cartellone_1"), grosso(P + 330, 14.5f, 4, "cartellone_2"), grosso(A + 90, -11.0f, 4, "cartellone_2");

    // staccionate dove non ci sono né gente né guardrail, a tratti: qualcuna è caduta
    for (const float lato : {1.0f, -1.0f})
        for (float s = 6; s < L - 6; s += 4) {
            const float d = lato * (lato > 0 ? 7.6f : 7.3f);
            if (guardrail(s, lato > 0) || (s > P - 10 && s < P + 34) || std::abs(s - A) < 30 || sorte(U(s / 30), lato > 0 ? 7 : 8) < 0.30f || !libero(s, d, 0.5f)) continue;
            metti(s, d, "staccionata");
        }
    // erba secca dappertutto, artemisia, sassi, qualche eucalipto
    for (float s = 2; s < L; s += 1.25f)
        for (const float lato : {1.0f, -1.0f}) {
            const float q = caso(), d = lato * (5.75f + 7.0f * caso() * caso());
            const bool calpestato = (s > P - 12 && s < P + 34) || std::abs(s - C) < 60 || std::abs(s - A) < 24;
            if (q < (calpestato ? 0.22f : 0.72f) && libero(s, d)) metti(s, d, q < 0.60f ? uno("erba_", 4) : q < 0.66f ? uno("sasso_", 2) : uno("cespuglio_", 2), caso() < 0.5f);
        }
    for (float s = 4; s < L; s += 3.1f)
        for (const float lato : {1.0f, -1.0f}) {
            const float q = caso(), d = lato * (12 + 26 * caso());
            if (libero(s, d, 1) && q < 0.75f) metti(s, d, q < 0.44f ? uno("erba_", 4) : q < 0.70f ? uno("cespuglio_", 2) : uno("sasso_", 2), caso() < 0.5f, 0, 0.05f);
        }
    for (float s = 30; s < L; s += 52 + 60 * caso()) {
        const float lato = caso() < 0.6f ? 1.0f : -1.0f, d = lato * ((lato > 0 ? 21.0f : 14.5f) + 10 * caso());
        if (libero(s, d, 4) && std::abs(s - C) > 50) grosso(s, d, 3, caso() < 0.75f ? uno("eucalipto_", 2) : std::string("palma_magra"), caso() < 0.5f);
    }
    for (int i = 0; i < 9; ++i) metti(80 + 118 * static_cast<float>(i) + 40 * caso(), (caso() < 0.5f ? 1.0f : -1.0f) * (6.2f + 2 * caso()), "rotolacampo", caso() < 0.5f);
}

void Collina::carica_sprite(const std::string& cartella) {
    static std::mutex m;
    static std::map<std::string, std::weak_ptr<const Disegni>> letti;
    {
        const std::lock_guard blocco(m);
        d_ = letti[cartella].lock();
        if (!d_) {
            auto d = std::make_shared<Disegni>(Disegni{FoglioCose::carica(cartella + "/collina"), Immagine::png(cartella + "/collina_cielo.png"), Immagine::png(cartella + "/collina_valle.png"), {}, {}, {}});
            // il suolo è quello del Passo con un'altra stagione addosso: gli aghi diventano erba secca
            const Immagine sottobosco = Immagine::png(cartella + "/passo_sottobosco.png"), ghiaione = Immagine::png(cartella + "/passo_ghiaione.png");
            d->suoli = {sottobosco, sottobosco, ghiaione, ghiaione};
            for (const auto& [quale, su] : {std::pair{static_cast<std::size_t>(Rilievo::bosco), 0}, std::pair{static_cast<std::size_t>(Rilievo::prato), 1}})
                for (std::uint8_t& c : d->suoli[quale].px) {
                    const int r = c / 16, q = c % 16;
                    c = r == TERRA ? I(PAGLIA, 2 + su + q) : r == CIPRESSO ? I(TERRA, 2 + su + q) : r == PAGLIA ? I(PAGLIA, q + 1 + su) : c;
                }
            for (const Immagine& s : d->suoli) if (s.w != 128 || s.h != 128) throw std::runtime_error("le tessiture del terreno sono 128 × 128");
            const Palette pal = Palette::carica(cartella + "/../palette/tramonto.pal");
            static constexpr std::array<std::array<float, 3>, 3> LUME{{{0.44f, 0.40f, 0.66f}, {0.66f, 0.54f, 0.76f}, {1.02f, 0.72f, 0.72f}}};
            static constexpr std::array<float, 3> ARIA{70, 48, 104};
            static constexpr std::array<float, 4> VELO{0, 0.18f, 0.34f, 0.50f};
            for (std::size_t l = 0; l < 3; ++l) for (std::size_t a = 0; a < 4; ++a) d->toni[l][a] = velate(pal, LUME[l], ARIA, VELO[a]);
            d->aria[0] = uguali();
            for (std::size_t a = 1; a < 4; ++a) d->aria[a] = velate(pal, {1, 1, 1}, ARIA, 0.8f * VELO[a]);
            letti[cartella] = d_ = d;
        }
    }
    for (Cosa& c : cose_) {
        const bool mossa = c.nome.back() == '_';
        c.id = d_->cose.trova(mossa ? c.nome + "0" : c.nome);
        if (mossa) while (d_->cose.ha(c.nome + std::to_string(c.quanti))) ++c.quanti;
        const auto& [misura, v] = d_->cose.cosa(c.id).misure.front();
        c.mezza = static_cast<float>(std::max(v.ax, v.w - v.ax)) / misura;
    }
    for (int i = 0; i < 3; ++i) via_[i] = d_->cose.trova("lanterna_" + std::to_string(i));
    via_[3] = d_->cose.trova("lanterna_dietro");
}

int Collina::fotogramma(const Cosa& c, double tempo) const {
    if (c.quanti == 1) return c.id;
    const float fase = sorte(static_cast<std::uint32_t>(static_cast<int>(c.p.x * 13.0f)), 3);
    if (c.ritmo < 0) return c.id + (std::fmod(static_cast<float>(tempo) * (0.6f + 2.4f * segnali_.folla) + 7 * fase, 1.0f) < 0.15f + 0.6f * segnali_.folla);
    return c.id + static_cast<int>(static_cast<float>(tempo) * c.ritmo + 8 * fase) % c.quanti;
}

// ---------------------------------------------------------------- la strada

struct Collina::Terra {
    const Collina& p;
    float ultimo() const { return p.g_.strada.lunghezza(); }
    std::array<float, 2> verso(float s) const { const float d = p.g_.strada.in(s).dir; return {std::cos(d), std::sin(d)}; }
    float limite(const Rilievo::Cella&) const { return GHIAIA + 0.5f; }
    int aria(float lontano) const { return aria_a(lontano); }
    const std::uint8_t* suolo(const Rilievo::Cella& c) const { return p.d_->suoli[c.suolo].px.data(); }
    const std::uint8_t* tono(const Rilievo::Cella& c, int aria) const { return p.d_->toni[c.luce][static_cast<std::size_t>(aria)].data(); }
    std::uint8_t piano(float s, float d, float qs, float qd, float lontano) const { return p.piano(s, d, qs, qd, lontano); }
};

std::uint8_t Collina::piano(float s, float d, float qs, float qd, float lontano, bool tinte) const {
    const float a = std::abs(d);
    const int aria = aria_a(lontano), alterna = tinte && qs < 2.6f ? pavimento(s * (1.0f / 6.0f)) & 1 : 0;
    const bool vicino = qd < 0.2f;
    // sotto ogni lampione una pozza di luce, che finisce a scacchi
    const float fila = std::clamp((s - lampioni_.front()[0]) / 62.0f, 0.0f, static_cast<float>(lampioni_.size() - 1)), ds = (s - lampioni_[static_cast<std::size_t>(fila + 0.5f)][0]) * 0.105f, dl = (d - 4.0f) * 0.20f, buio = ds * ds + dl * dl;
    const int luce = buio > 1 ? 0 : buio < 0.32f ? 2 : buio < 0.62f || ((pavimento(s * 9) + pavimento(d * 9)) & 1) ? 1 : 0;
    const auto frastaglio = [&](int quale, float quanto) { return vicino ? quanto * (sorte(static_cast<std::uint32_t>(std::max(0.0f, s) * 2.5f), U(quale + (d > 0))) - 0.5f) : 0.0f; };
    if (a < g_.strada.corsia - 0.12f || (a < g_.strada.corsia + 0.12f && a < g_.strada.corsia + frastaglio(1, 0.22f))) {
        const int asfalto = 3 + alterna + aria + luce;
        for (const float linea : {g_.partenza, g_.arrivo})
            if (std::abs(s - linea) < std::max(0.20f, 0.6f * qs) && a < LINEA && (qd > 0.05f || sorte(U(d * 11.0f), U(linea)) > 0.12f)) return I(NEUTRO, aria > 1 ? 9 : 11 + luce);
        const float bianca = std::max(0.055f, 0.52f * qd);
        if (std::abs(a - LINEA) < bianca && (qd > 0.06f || sorte(static_cast<std::uint32_t>(std::max(0.0f, s) * 8.0f), d > 0 ? 3 : 4) > 0.16f)) return I(NEUTRO, aria > 1 ? 7 : 9 + luce);
        if (qd < 0.11f ? std::abs(a - 0.155f) < std::max(0.05f, 0.5f * qd) : a < std::max(0.15f, 0.55f * qd)) return I(PAGLIA, aria > 1 ? 6 : 8 + luce);
        if (qd > 0.10f || qs > 1.6f) return I(ASFALTO, asfalto);
        const float dopo = s - dosso_;                       // dove si atterra: strisciate, e il graffio di qualche coppa dell'olio
        if (dopo > 11 && dopo < 52)
            for (int i = 0; i < 7; ++i) {
                const float da = 12 + 24 * sorte(U(i), 71), lungo = 4 + 11 * sorte(U(i), 72), dove = (i & 1 ? 2.05f : -2.05f) + 1.1f * (sorte(U(i), 73) - 0.5f);
                if (dopo < da || dopo > da + lungo) continue;
                if (i == 6 ? std::abs(d - dove) < 0.03f : std::abs(std::abs(d - dove) - 0.70f) < 0.10f) return i == 6 ? I(NEUTRO, 8) : I(ASFALTO, 1);
            }
        const auto lastra = U(s / 14.0f);                    // rappezzi e giunti di bitume
        const float q = s / 14.0f - std::floor(s / 14.0f), chi = sorte(lastra, 5);
        if (q < 0.004f && a < 4.0f) return I(ASFALTO, 1);
        if (chi > 0.62f && q > 0.2f && q < 0.2f + 0.7f * chi) {
            const float da = -3.4f + 4.4f * sorte(lastra, 6), a_ = da + 1.0f + 1.3f * sorte(lastra, 7);
            if (d > da && d < a_) return I(ASFALTO, d - da < 0.05f || a_ - d < 0.05f || q < 0.204f ? 1 : 2 + luce + (aria > 0));
        }
        if (qd < 0.05f && std::abs(a - 2.05f) < 0.28f && sorte(U(s * 5.0f), U(d * 7.0f)) < 0.05f) return I(ASFALTO, 1);   // gocce d'olio, nel mezzo di ogni corsia
        return I(ASFALTO, asfalto - (std::abs(a - 1.32f) < 0.22f || std::abs(a - 2.78f) < 0.22f));
    }
    const float grana = qd < 0.12f ? sorte(U(s / std::max(0.06f, qs)) * 7919u + U(d / std::max(0.04f, qd)), 61) : 0.5f;
    const int macchia = grana > 0.93f ? 2 : grana < 0.08f ? -1 : 0;
    return I(TERRA, 3 + alterna + aria + luce + macchia);
}

// ---------------------------------------------------------------- quello che ci sta sopra

// Le cifre del tabellone: sette lampadine per lato, come i segnapunti dei campi da baseball
void Collina::cifre(Tela& t, float x, float y, float misura) const {
    if (segnali_.cifra < 0 || misura < 7) return;
    static constexpr std::array<unsigned, 10> SEGNI{0b1110111, 0b0100100, 0b1011101, 0b1101101, 0b0101110, 0b1101011, 0b1111011, 0b0100101, 0b1111111, 0b1101111};   // alto, su sx, su dx, mezzo, giù sx, giù dx, basso
    char s[8];
    std::snprintf(s, sizeof s, "%d", std::min(999, segnali_.cifra));
    const std::string v = s;
    const float alto = CIFRE_H * misura, largo = 0.52f * alto, passo = 0.80f * alto, x0 = x + CIFRE_X * misura - passo * static_cast<float>(v.size()), y0 = y - CIFRE_Y * misura;
    const int spesso = std::max(1, static_cast<int>(std::lround(0.15f * alto)));
    const auto pieno = [&](float xa, float ya, float w, float h) {
        const Rettangolo& r = t.ritaglio();
        const std::int16_t* fondi = t.fondi();
        for (int yy = std::max(r.y, static_cast<int>(std::lround(ya))); yy < std::min(r.y + r.h, static_cast<int>(std::lround(ya)) + std::max(1, static_cast<int>(std::lround(h)))); ++yy)
            for (int xx = std::max(r.x, static_cast<int>(std::lround(xa))); xx < std::min(r.x + r.w, static_cast<int>(std::lround(xa)) + std::max(1, static_cast<int>(std::lround(w)))); ++xx)
                if (!fondi || yy < fondi[xx]) t.riga(yy)[xx] = I(PAGLIA, (xx + yy) % 2 && spesso > 2 ? 12 : 14);
    };
    const float w = static_cast<float>(spesso);
    for (std::size_t i = 0; i < v.size(); ++i) {
        const unsigned q = SEGNI[static_cast<std::size_t>(v[i] - '0')];
        const float a = x0 + passo * static_cast<float>(i) + 0.5f * (passo - largo), mezzo = y0 + 0.5f * alto;
        if (q & 1) pieno(a, y0, largo, w);
        if (q & 2) pieno(a, y0, w, 0.5f * alto);
        if (q & 4) pieno(a + largo - w, y0, w, 0.5f * alto);
        if (q & 8) pieno(a, mezzo - 0.5f * w, largo, w);
        if (q & 16) pieno(a, mezzo, w, 0.5f * alto);
        if (q & 32) pieno(a + largo - w, mezzo, w, 0.5f * alto);
        if (q & 64) pieno(a, y0 + alto - w, largo, w);
    }
}

void Collina::incolla_cosa(Tela& t, const Cosa& c, const Sguardo::Punto& q, double tempo, const Tinte& ombra) const {
    d_->cose.incolla(t, fotogramma(c, tempo), q.misura, {q.x, q.y, 1, 0, 1 << 20, c.specchiata}, d_->aria[static_cast<std::size_t>(aria_a(q.lontano))], ombra);
}

void Collina::fascia(Tela& t, const Sguardo& g, const std::int16_t* fondi, float s0, bool sinistra) const {
    const float d = sinistra ? FILO_GUARDRAIL : -FILO_GUARDRAIL;
    const auto punto_di = [&](float s, float z) { V3 p = g_.strada.punto_a(s, d); p.z += z; return g.proietta(p); };
    float sa = s0, sb = s0 + 4;
    auto a = punto_di(sa, 0.74f), b = punto_di(sb, 0.74f);
    if (a.lontano < 0.9f && b.lontano < 0.9f) return;
    if (a.lontano < 0.9f || b.lontano < 0.9f) {              // taglio davanti agli occhi
        const float s = sa + (sb - sa) * (0.9f - a.lontano) / (b.lontano - a.lontano);
        if (a.lontano < b.lontano) a = punto_di(s, 0.74f), sa = s;
        else b = punto_di(s, 0.74f), sb = s;
    }
    if (const auto q = punto_di(s0, 0.72f); q.lontano > 1.5f) {
        const int w = std::max(1, static_cast<int>(0.16f * q.misura)), h = static_cast<int>(0.76f * q.misura), x = static_cast<int>(q.x) - w / 2;
        for (int xx = std::max(x, g.campo.x); xx < std::min(x + w, g.campo.x + g.campo.w); ++xx)
            for (int y = std::max(g.campo.y, static_cast<int>(q.y)); y < std::min<int>(fondi[xx], static_cast<int>(q.y) + h + 1); ++y) t.riga(y)[xx] = I(TERRA, xx > x + w * 2 / 3 && w > 2 ? 5 : 1);
    }
    if (a.x > b.x) std::swap(a, b);
    static constexpr int TONO[10] = {11, 7, 5, 5, 2, 6, 5, 4, 3, 1};
    const int xa = std::max(g.campo.x, static_cast<int>(std::lround(a.x))), xb = std::min(g.campo.x + g.campo.w, std::max(static_cast<int>(std::lround(a.x)) + 1, static_cast<int>(std::lround(b.x))));
    for (int x = xa; x < xb; ++x) {
        const float k = b.x - a.x > 0.5f ? std::clamp((static_cast<float>(x) + 0.5f - a.x) / (b.x - a.x), 0.0f, 1.0f) : 0.0f;
        const int ya = static_cast<int>(std::lround(mescola(a.y, b.y, k))), alto = std::max(1, static_cast<int>(std::lround(0.32f * mescola(a.misura, b.misura, k)))), fondo = std::min<int>(fondi[x], g.campo.y + g.campo.h);
        for (int i = std::max(0, g.campo.y - ya); i < alto && ya + i < fondo; ++i) {
            const int f = alto < 3 ? (i == 0 ? 0 : 6) : i * 10 / alto;
            t.riga(ya + i)[x] = f == 0 ? I(PAGLIA, 10) : I(CROMO, TONO[f]);
        }
    }
}

void Collina::disegna(Tela& t, const Sguardo& g, float, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    const bool piccolo = g.campo.w < 300;
    stendi_fondale(t, d_->cielo, g, SOLE), stendi_fondale(t, d_->valle, g, SOLE, true);

    enum Che : std::uint8_t { cosa, riparo_d, riparo_s, comparsa, via };
    struct Voce { float z; Che che; int i; Sguardo::Punto q; float da = -1e9f, a = 1e9f, avanza = 0; };
    std::vector<Voce> voci;
    voci.reserve(1500);
    const float limite = piccolo ? 170.0f : VISTA, sx = static_cast<float>(g.campo.x), dx = static_cast<float>(g.campo.x + g.campo.w);
    const bool avanti = std::cos(g.dir) > 0;
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const Cosa& c = cose_[i];
        const auto q = g.proietta(c.p);
        if (q.lontano < 1.6f || q.lontano > limite || q.x + c.mezza * q.misura < sx || q.x - c.mezza * q.misura > dx) continue;
        const char k = c.nome[0];
        if ((k == 'e' && c.nome[1] == 'r' && q.lontano > 210) || (k == 's' && c.nome[1] == 'a' && q.lontano > 90)) continue;   // un ciuffo d'erba di due pixel non lo vede nessuno
        voci.push_back({q.lontano, cosa, static_cast<int>(i), q, q.x - c.mezza * q.misura - 4, q.x + c.mezza * q.misura + 4});
    }
    for (const bool lato : {false, true})
        for (float s = bordi_[lato].da; s < bordi_[lato].a; s += 4) {
            const float d = lato ? FILO_GUARDRAIL : -FILO_GUARDRAIL;
            const auto q = g.proietta(g_.strada.punto_a(s + 2, d)), a = g.proietta(g_.strada.punto_a(s, d)), b = g.proietta(g_.strada.punto_a(s + 4, d));
            if (q.lontano < -1.5f || q.lontano > limite) continue;
            Voce w{q.lontano, lato ? riparo_s : riparo_d, static_cast<int>(s), q};
            if (a.lontano > 1.6f && b.lontano > 1.6f) w.da = std::min(a.x, b.x) - 4 - 0.2f * a.misura, w.a = std::max(a.x, b.x) + 4 + 0.2f * a.misura;
            voci.push_back(w);
        }
    // chi sta sull'asfalto copre lamiere, erba e gente dei bordi anche quando sono un po' più vicine: chi guarda è sulla strada pure lui
    for (std::size_t i = 0; i < scena.size(); ++i) voci.push_back({g.proietta(g_.strada.punto_a(scena[i].s, scena[i].d)).lontano, comparsa, static_cast<int>(i), {}, -1e9f, 1e9f, std::abs(scena[i].d) < GHIAIA ? 5.0f : 0.0f});
    if (segnali_.via >= 0)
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
                    if (c.nome == "arrivo" && !avanti) d_->cose.incolla(mia, d_->cose.trova("arrivo_giu"), w.q.misura, {w.q.x, w.q.y}, d_->aria[static_cast<std::size_t>(aria_a(w.z))], ombra);
                    else incolla_cosa(mia, c, w.q, tempo, ombra);
                    if (c.nome == "tabellone" && avanti) cifre(mia, w.q.x, w.q.y, w.q.misura);
                    break;
                }
                case riparo_d: case riparo_s: fascia(mia, q, v.taglia(w.z - 2.2f), static_cast<float>(w.i), w.che == riparo_s); break;
                case comparsa: {
                    const Comparsa& c = scena[static_cast<std::size_t>(w.i)];
                    mia.imposta_fondi(v.taglia(w.z - c.mezza));
                    const std::lock_guard uno(turno_auto);   // chi porta le auto non sa che siamo in tanti
                    c.incolla(mia, 1 << 20);
                    break;
                }
                case via:
                    mia.imposta_fondi(nullptr);
                    d_->cose.incolla(mia, avanti ? via_[std::clamp(segnali_.via, 0, 2)] : via_[3], w.q.misura, {w.q.x, w.q.y}, uguali(), ombra);
                    break;
            }
            mia.imposta_fondi(nullptr);
        }
    });
    t.imposta_ritaglio(prima);
}

// ---------------------------------------------------------------- di fianco

// Chi guarda di fianco è appoggiato alla strada: se la strada sale, a inclinarsi sullo schermo è il mondo. Sul dosso l'asfalto si incurva davvero
void Collina::disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const {
    const Rettangolo prima = t.ritaglio();
    t.imposta_ritaglio(g.campo);
    const auto qui = g_.strada.in(s);
    const float h = g.pos.z - qui.p.z, lato = d_occhio > 0 ? 1.0f : -1.0f, L = g_.strada.lunghezza() - 1, pend = std::tan(qui.pendenza);
    const int sx = g.campo.x, dx = g.campo.x + g.campo.w;
    // il fondale, una colonna più su e una più giù
    static constexpr int GIOCO = 64;
    static thread_local Tela largo(LARGHEZZA_TELA, ALTEZZA_TELA + 2 * GIOCO);
    Sguardo w = g;
    w.campo.h += 2 * GIOCO, w.orizzonte += GIOCO;
    stendi_fondale(largo, d_->cielo, w, SOLE), stendi_fondale(largo, d_->valle, w, SOLE, true);
    static thread_local std::array<int, LARGHEZZA_TELA> giu;
    for (int x = sx; x < dx; ++x) giu[static_cast<std::size_t>(x)] = GIOCO - std::clamp(static_cast<int>(std::lround(-lato * (static_cast<float>(x) - g.cx) * pend)), -GIOCO, GIOCO);
    for (int y = g.campo.y; y < g.campo.y + g.campo.h; ++y) for (int x = sx; x < dx; ++x) t.riga(y)[x] = largo.riga(y + giu[static_cast<std::size_t>(x)])[x];

    // la terra. Prima quanto è lontana, poi di quanto lì la strada si incurva, poi di nuovo quanto è lontana
    in_parallelo(g.campo.h, [&](int riga) {
        const int y = g.campo.y + riga;
        const float sotto = static_cast<float>(y) + 0.5f - g.orizzonte;
        if (sotto < 4) return;
        std::uint8_t* r = t.riga(y);
        const float m0 = sotto / h, qd = g.focale / (m0 * m0 * h);
        for (int x = sx; x < dx; ++x) {
            const float fx = static_cast<float>(x) + 0.5f - g.cx;
            const float m = sotto / std::max(0.1f, h - gobba(s - lato * fx / m0, s).su), ss = std::clamp(s - lato * fx / m, 0.0f, L), d = d_occhio - lato * g.focale / m, a = std::abs(d);
            const bool di_la = d * lato < 0;
            if (di_la && a > spianata(ss, dosso_, d > 0) - 0.4f * sorte(U(ss * 6), 5)) continue;
            if (a < GHIAIA + 0.5f) r[x] = piano(ss, d, 1 / m, qd, 10, false);   // senza le due tinte alternate, che di fianco sarebbero pali
            else r[x] = d_->toni[1][0][d_->suoli[Rilievo::prato].at(pavimento(ss * 32) & 127, pavimento(a * 20) & 127)];
        }
    });

    const auto al = [&](float ss, float d, float su) { const float z = std::max(0.2f, lato * (d_occhio - d)), m = g.focale / z; return Sguardo::Punto{g.cx - lato * (ss - s) * m, g.orizzonte + (h - su) * m, m, z}; };
    struct Voce { float d; int che, i; };
    std::array<std::int16_t, LARGHEZZA_TELA> fondi;
    std::vector<Voce> voci;
    for (std::size_t i = 0; i < cose_.size(); ++i) {
        const Cosa& c = cose_[i];
        if (std::abs(c.s - s) > 30 + 1.4f * std::abs(c.d) || lato * (d_occhio - c.d) < 2.2f || std::abs(c.d) > 75) continue;
        if (c.nome[0] == 'm' || c.nome.starts_with("freccia") || c.nome.starts_with("cartell") || c.nome.starts_with("arrivo") || c.nome == "tabellone") continue;   // si leggono solo dalla strada
        if (c.d * lato > 0 && std::abs(c.d) > GHIAIA) continue;   // alle spalle, o davanti al naso
        voci.push_back({c.d, 0, static_cast<int>(i)});
    }
    const bool oltre = lato < 0;                             // il fianco che si ha davanti: quello di sinistra se si guarda da destra
    for (float p = bordi_[oltre].da; p < bordi_[oltre].a; p += 4) if (std::abs(p - s) < 40) voci.push_back({oltre ? FILO_GUARDRAIL : -FILO_GUARDRAIL, 1, static_cast<int>(p)});
    std::stable_sort(voci.begin(), voci.end(), [&](const Voce& a, const Voce& b) { return lato * a.d < lato * b.d; });
    for (const Voce& v : voci) {
        if (v.che == 0) {
            const Cosa& c = cose_[static_cast<std::size_t>(v.i)];
            if (const float ciglio = spianata(c.s, dosso_, c.d > 0); std::abs(c.d) > ciglio) {   // sta giù per il pendio: il piede lo copre il crinale
                fondi.fill(static_cast<std::int16_t>(std::clamp(al(c.s, c.d > 0 ? ciglio : -ciglio, gobba(c.s, s).su).y + 1, 0.0f, static_cast<float>(ALTEZZA_TELA))));
                t.imposta_fondi(fondi.data());
            }
            incolla_cosa(t, c, al(c.s, c.d, c.p.z - qui.p.z - pend * (c.s - s)), tempo, ombra);
            t.imposta_fondi(nullptr);
            continue;
        }
        static constexpr int TONO[10] = {11, 7, 5, 5, 2, 6, 5, 4, 3, 1};
        const auto a = al(static_cast<float>(v.i), v.d, gobba(static_cast<float>(v.i), s).su + 0.74f), b = al(static_cast<float>(v.i + 4), v.d, gobba(static_cast<float>(v.i + 4), s).su + 0.74f);
        const int alto = std::max(1, static_cast<int>(std::lround(0.32f * a.misura))), x0 = static_cast<int>(std::lround(std::min(a.x, b.x))), x1 = static_cast<int>(std::lround(std::max(a.x, b.x)));
        for (int y = std::max(g.campo.y, static_cast<int>(a.y)); y < std::min(g.campo.y + g.campo.h, static_cast<int>(a.y + 0.74f * a.misura)); ++y) striscia(t.riga(y), g.campo, a.x - 0.08f * a.misura, a.x + 0.08f * a.misura, I(TERRA, 1));
        for (int x = std::max(sx, x0); x < std::min(dx, x1); ++x) {
            const int ya = static_cast<int>(std::lround(mescola(a.y, b.y, (static_cast<float>(x) + 0.5f - a.x) / (b.x - a.x))));
            for (int i = 0; i < alto; ++i) if (const int y = ya + i, f = i * 10 / alto; y >= g.campo.y && y < g.campo.y + g.campo.h) t.riga(y)[x] = f == 0 ? I(PAGLIA, 10) : I(CROMO, TONO[f]);
        }
    }
    for (const Comparsa& c : scena) if (c.oltre) c.incolla(t, 1 << 20);
    if (segnali_.via >= 0)
        if (const auto q = al(g_.partenza + 5, 0, gobba(g_.partenza + 5, s).su); std::abs(q.x - g.cx) < 600) d_->cose.incolla(t, via_[std::clamp(segnali_.via, 0, 2)], q.misura, {q.x, q.y}, uguali(), ombra);
    for (const Comparsa& c : scena) if (!c.oltre) c.incolla(t, 1 << 20);
    t.imposta_ritaglio(prima);
}

}  // namespace octane
