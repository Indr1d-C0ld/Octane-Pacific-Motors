#include "grafica/passoalto.hpp"
#include "grafica/dati.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <stdexcept>

#include "grafica/palette.hpp"
#include "grafica/rumore.hpp"
#include "toml.hpp"

namespace octane {

namespace {

constexpr float CIGLIO = 4.55f;
std::uint8_t I(int rampa, int tono) { return static_cast<std::uint8_t>(rampa * 16 + std::clamp(tono, 0, 15)); }
std::uint32_t U(int v) { return static_cast<std::uint32_t>(v); }
std::uint32_t U(float v) { return static_cast<std::uint32_t>(pavimento(v)); }
std::size_t aria_a(float lontano) { return lontano < 60 ? 0 : lontano < 130 ? 1 : lontano < 260 ? 2 : 3; }

// Le tinte della notte: solo la luna, su chi le volta le spalle, di fianco e di fronte; poi le tre luci delle lampade. E le stesse per quello che ha una luce sua
struct Notte {
    std::array<std::array<Tinte, 4>, 3> luna;
    std::array<std::array<Tinte, 4>, 4> lume, accesa;        // 0 è la luna di fianco
};
const Notte& notte(const std::string& cartella = {}) {
    static const Notte n = [&] {
        const Palette pal = Palette::carica(cartella + "/../palette/tramonto.pal");
        static constexpr std::array<float, 3> ARIA{24, 30, 58};
        static constexpr std::array<std::array<float, 3>, 3> LUNA{{{0.24f, 0.29f, 0.48f}, {0.36f, 0.43f, 0.66f}, {0.52f, 0.62f, 0.88f}}};
        static constexpr std::array<std::array<float, 3>, 4> LUME{{LUNA[1], {0.58f, 0.57f, 0.60f}, {0.92f, 0.85f, 0.74f}, {1.32f, 1.20f, 0.98f}}};
        static constexpr float VELO[4] = {0, 0.14f, 0.30f, 0.48f};
        Notte q;
        for (std::size_t a = 0; a < 4; ++a) {
            for (std::size_t l = 0; l < 3; ++l) q.luna[l][a] = velate(pal, LUNA[l], ARIA, VELO[a], 0.60f);
            for (std::size_t l = 0; l < 4; ++l) {
                q.lume[l][a] = q.accesa[l][a] = velate(pal, LUME[l], ARIA, VELO[a] * (l ? 0.5f : 1.0f), l == 0 ? 0.60f : l == 1 ? 0.30f : 0.08f);
                for (int t = 0; t < 16; ++t) for (const int r : {LUCI, PAGLIA}) if (r == LUCI || t > 7) q.accesa[l][a][static_cast<std::size_t>(r * 16 + t)] = I(r, t);
            }
        }
        return q;
    }();
    return n;
}

std::vector<Rilievo::Piazzola> piazzole(const Montagna::Giornata& g, float valico) {
    return {{g.partenza, 34, 14}, {g.arrivo, 34, 14}, {valico, 30, 20}};
}

}  // namespace

// ---------------------------------------------------------------- il nome e la notte

std::string PassoAlto::nome_di(int codice, bool est) {
    char b[40];
    std::snprintf(b, sizeof b, "passoalto_%03d_%s", codice, est ? "est" : "ovest");
    return b;
}

Montagna::Giornata PassoAlto::giornata_di(const std::string& nome, const std::string& cartella) {
    int codice = -1;
    char verso[8]{};
    if (std::sscanf(nome.c_str(), "passoalto_%3d_%5s", &codice, verso) != 2 || codice < 0 || (std::string(verso) != "est" && std::string(verso) != "ovest")) throw std::runtime_error("luogo sconosciuto «" + nome + "»");
    const std::string file = cartella + "/passoalto.toml";
    Montagna::Giornata g;
    g.strada = Percorso::carica(file);
    const toml::table t = toml::parse_file(dato(file));
    const auto numero = [&](const char* k) {
        const auto v = t[k].value<double>();
        if (!v) throw std::runtime_error(file + ": manca " + k);
        return static_cast<float>(*v);
    };
    const float L = g.strada.lunghezza(), da = numero("partenza"), a = numero("arrivo");
    if (!(da > 40 && a > da + 400 && a < L - 160)) throw std::runtime_error(file + ": partenza e arrivo non stanno sulla strada");
    std::vector<int> limiti;
    if (const auto* v = t["usura"].as_array()) for (const auto& e : *v) limiti.push_back(e.value_or(0));
    const auto* lastre = t["ghiaccio"].as_array();
    if (limiti.empty() || !lastre || lastre->size() != 2) throw std::runtime_error(file + ": servono i limiti di usura e quante lastre di ghiaccio");
    g.codice = codice, g.salita = std::string(verso) == "est", g.partenza = da, g.arrivo = a;
    g.fondo = true, g.scivola = 0.52f, g.fuori = 0.60f, g.aria = numero("aria"), g.gradi = numero("gradi");
    char titolo[64];
    std::snprintf(titolo, sizeof titolo, "%s %03d", g.strada.nome.c_str(), codice);
    g.strada.nome = titolo;

    std::uint32_t n = 0;
    const std::uint32_t seme = U(codice) * 2003u + 2770u;
    const auto caso = [&] { return sorte(seme, ++n); };
    const auto uno_di = [&](int quanti) { return std::min(quanti - 1, static_cast<int>(caso() * static_cast<float>(quanti))); };
    g.usura = limiti[static_cast<std::size_t>(uno_di(static_cast<int>(limiti.size())))];
    // il ghiaccio: dove l'acqua dei nevai attraversa la strada, mai nel pieno di una curva e mai su tutta la larghezza
    const int minimo = std::max(0, (*lastre)[0].value_or(2)), quante = minimo + uno_di(std::max(0, (*lastre)[1].value_or(4) - minimo) + 1), barili = std::max(0, t["barili"].value_or(4));
    if (quante > 40 || barili > 60) throw std::runtime_error(file + ": al massimo 40 lastre di ghiaccio e 60 barili");
    const auto storta = [&](float s) { float k = 0; for (float q = -24; q <= 24; q += 6) k = std::max(k, std::abs(g.strada.in(s + q).curva)); return k; };
    const auto cerca = [&](float s0, float s1, auto&& va) {   // il punto migliore di una fetta di strada: il più dritto fra quelli che vanno bene
        float dove = -1, meglio = 1e9f;
        for (int j = 0; j < 14; ++j) if (const float s = s0 + (s1 - s0) * caso(), k = storta(s) + 0.004f * caso(); va(s) && k < meglio) meglio = k, dove = s;
        return dove;
    };
    const float primo = da + 170, ultimo = a - 90;
    for (int i = 0; i < quante; ++i) {
        const float fetta = (ultimo - primo) / static_cast<float>(quante), s = cerca(primo + fetta * static_cast<float>(i), primo + fetta * (static_cast<float>(i) + 0.8f), [](float) { return true; });
        const float mezza = 7.0f + 7.0f * caso(), larga = 1.35f + 0.55f * caso(), lato = caso() < 0.5f ? 1.0f : -1.0f;
        if (s > 0) g.pozze.push_back({s, mezza, lato * (3.35f - larga), larga});
    }
    for (int i = 0; i < barili; ++i) {
        const float fetta = (ultimo - primo + 40) / static_cast<float>(barili), qui = primo - 20 + fetta * static_cast<float>(i);
        const float s = cerca(qui, qui + fetta * 0.85f, [&](float w) { return std::none_of(g.pozze.begin(), g.pozze.end(), [&](const auto& p) { return std::abs(p.s - w) < p.mezza + 34; }); });
        const float lato = caso() < 0.5f ? 1.0f : -1.0f, d = 1.15f + 1.0f * caso();
        if (s > 0) g.barili.push_back({s, lato * d});
    }
    if (!g.salita) {
        g.strada = g.strada.rovescio();
        g.partenza = L - a, g.arrivo = L - da;
        for (auto& b : g.barili) b = {L - b.s, -b.d};
        for (auto& p : g.pozze) p.s = L - p.s, p.d = -p.d;
        std::reverse(g.barili.begin(), g.barili.end()), std::reverse(g.pozze.begin(), g.pozze.end());
    }
    return g;
}

namespace {
float colmo(const Percorso& p) {
    float s = 0, alto = -1e9f;
    for (float q = 0; q < p.lunghezza(); q += 1) if (const float z = p.in(q).p.z; z > alto) alto = z, s = q;
    return s;
}
}  // namespace

PassoAlto::PassoAlto(const Montagna::Giornata& g) : Passo(g, 2770u, piazzole(g, colmo(g.strada))), valico_(colmo(g.strada)) {   // il terreno è sempre lo stesso: di notte in notte cambia quello che ci si trova
    const auto spazi = piazzole(g_, valico_);
    ripara(spazi);
    larga_ = static_cast<std::size_t>(r_.x1() - r_.x0()) + 3;
    chiaro_.assign(larga_ * (static_cast<std::size_t>(r_.y1() - r_.y0()) + 3), 0);
    arreda_quassu(spazi);
}

// ---------------------------------------------------------------- la luce

void PassoAlto::accendi(float x, float y, float raggio) {
    const int R = static_cast<int>(raggio) + 2, cx = static_cast<int>(x - r_.x0()), cy = static_cast<int>(y - r_.y0());
    for (int j = cy - R; j <= cy + R; ++j)
        for (int i = cx - R; i <= cx + R; ++i) {
            if (i < 0 || j < 0 || static_cast<std::size_t>(i) >= larga_) continue;
            const std::size_t k = static_cast<std::size_t>(j) * larga_ + static_cast<std::size_t>(i);
            if (k >= chiaro_.size()) continue;
            const float dx = static_cast<float>(i - cx), dy = static_cast<float>(j - cy), q = std::hypot(dx, dy) / raggio * (1 + 0.07f * std::sin(5 * std::atan2(dy, dx) + x));
            chiaro_[k] = std::max<std::uint8_t>(chiaro_[k], q < 0.38f ? 3 : q < 0.70f ? 2 : q < 1 ? 1 : 0);
        }
}

int PassoAlto::fermo_in(float x, float y) const {
    if (!r_.dentro(x, y)) return 0;
    return chiaro_[static_cast<std::size_t>(y - r_.y0() + 0.5f) * larga_ + static_cast<std::size_t>(x - r_.x0() + 0.5f)];
}

void PassoAlto::fari(const std::vector<Faro>& f) {
    raggi_.clear();
    for (const Faro& q : f) raggi_.push_back({q.p.x, q.p.y, q.p.z, std::cos(q.dir), std::sin(q.dir), std::tan(q.pende)});
}

// Il fascio dei fanali del 1966: corto, largo quanto la strada, più forte in mezzo. A gradini netti, come lo si dipingeva con 256 colori
int PassoAlto::fari_in(float x, float y) const {
    float quanta = 0;
    for (const Raggio& r : raggi_) {
        const float ex = x - r.x, ey = y - r.y, u = ex * r.c + ey * r.s;
        if (u < 0.2f || u > PORTATA) continue;
        const float v = (ey * r.c - ex * r.s) / (0.95f + 0.175f * u);
        if (v < -1 || v > 1) continue;
        const float lontano = u * (1 / 40.0f);
        quanta = std::max(quanta, (1 - v * v) * std::min(1.0f, 0.4f + u * 0.12f) / (1 + lontano * lontano));
    }
    return quanta > 0.60f ? 3 : quanta > 0.34f ? 2 : quanta > 0.145f ? 1 : 0;
}

int PassoAlto::chiaro(const V3& p) const { return std::max(fermo_in(p.x, p.y), fari_in(p.x, p.y)); }

const Tinte* PassoAlto::luce(int quanta) const { return &notte().lume[static_cast<std::size_t>(std::clamp(quanta, 0, 3))][0]; }

const Tinte& PassoAlto::tono_a(const V3& p, float lontano, bool accesa) const {
    const auto l = static_cast<std::size_t>(chiaro(p));
    return (accesa ? notte().accesa : notte().lume)[l][aria_a(lontano)];
}

// ---------------------------------------------------------------- la terra

// Asfalto rappezzato, le righe, la neve portata dal vento, il ghiaccio. Il colore è quello di giorno: la luce gliela dà chi chiama
std::uint8_t PassoAlto::asfalto(float s, float d, float qs, float qd, float lontano) const {
    const Lato& qui = lati_[static_cast<std::size_t>(std::clamp(s, 0.0f, static_cast<float>(lati_.size()) - 1.0f))];
    const float a = std::abs(d), corsia = g_.strada.corsia, avanti = s - std::floor(s);
    const float x = qui.x + qui.cx * avanti - qui.cy * d, y = qui.y + qui.cy * avanti + qui.cx * d;
    const auto l = static_cast<std::size_t>(std::max(fermo_in(x, y), fari_in(x, y)));
    const Tinte& luce = notte().lume[l][aria_a(lontano)];
    const auto grana = [&](float fine, std::uint32_t quale) { return sorte(static_cast<std::uint32_t>(s / std::max(fine * 1.6f, qs)) * 7919u + U(d / std::max(fine, qd)), quale); };
    // la neve che il vento stende di traverso: lingue dai due lati, sempre allo stesso posto
    const float onda = std::sin(s * 0.21f + (d > 0 ? 1.3f : 4.0f)) * 0.5f + std::sin(s * 0.53f + (d > 0 ? 0.0f : 2.1f)) * 0.3f + std::sin(s * 1.7f) * 0.12f, lingua = corsia - 0.28f - 0.75f * std::max(0.0f, onda);
    const auto neve = [&](float q) { return luce[I(CROMO, 10 + (q > 0.82f) + (q > 0.97f) - (q < 0.16f))]; };
    if (a < corsia) {
        if (const float g = g_.bagnato(s, d); g > 0.5f) {    // il ghiaccio: scuro, con la luna dentro
            const float q = qd < 0.12f ? grana(0.05f, 71) : 0.5f, vena = std::sin(s * 1.1f + 2.2f * d) + std::sin(d * 5.0f - s * 0.7f);
            if (g < 0.98f) return luce[I(CROMO, 11)];        // l'orlo bianco
            const int tono = vena > 1.05f ? 2 : vena > 0.1f ? 1 : 0;
            return q > 0.985f ? I(CROMO, 14) : l ? I(l > 1 ? CROMO : VETRO, 6 + static_cast<int>(l) + tono) : luce[I(MARE, 10 + tono)];
        }
        for (const float linea : {g_.partenza, g_.arrivo})
            if (std::abs(s - linea) < std::max(0.16f, 0.6f * qs) && a < 3.0f) return luce[I(NEUTRO, 14)];
        if (a > lingua && (a > lingua + 0.22f || qd > 0.12f || grana(0.05f, 72) < 0.5f)) return neve(qd < 0.1f ? grana(0.06f, 73) : 0.5f);
        if (std::abs(a - LINEA) < std::max(0.055f, 0.52f * qd)) return luce[I(NEUTRO, 13)];
        if (qd < 0.11f ? std::abs(a - 0.155f) < std::max(0.05f, 0.5f * qd) : a < std::max(0.15f, 0.55f * qd)) return l ? I(PAGLIA, 5 + 2 * static_cast<int>(l)) : luce[I(PAGLIA, 12)];
        static constexpr int SALE[4] = {6, 8, 10, 11};
        const int base = SALE[l];                            // asfalto vecchio, schiarito dal sale: sotto i fari quasi bianco
        if (qd > 0.10f || qs > 1.6f) return luce[I(ASFALTO, base)];
        if (qui.derapa < 90) if (const float q = std::abs(d - qui.derapa); q < 0.11f || std::abs(q - 1.35f) < 0.10f) return luce[I(ASFALTO, base - 3)];
        if (d > qui.toppa && d < qui.toppa_a) return luce[I(ASFALTO, d - qui.toppa < 0.05f || qui.toppa_a - d < 0.05f ? 2 : base - 2)];
        if (qd < 0.03f && qui.crepa && a > 1.0f && a < 2.9f) {
            const float crepa = 0.35f * std::sin(s * 0.9f) + 0.22f * std::sin(s * 2.3f + 1) + 0.12f * std::sin(s * 6.1f);
            if (std::abs(d - 1.9f - crepa) < 0.022f || std::abs(d + 2.2f - 0.7f * crepa) < 0.018f) return luce[I(ASFALTO, 2)];
        }
        const float q = qd < 0.05f ? grana(0.03f, 74) : 0.5f;
        return luce[I(ASFALTO, base - (std::abs(a - 0.85f) < 0.22f || std::abs(a - 2.35f) < 0.22f) + (q > 0.95f ? 2 : 0))];
    }
    const float q = qd < 0.25f ? grana(0.06f, 75) : 0.5f;
    if (a < CIGLIO) {                                        // la banchina: ghiaia che affiora fra la neve pestata
        const float macchia = std::sin(s * 0.8f + d) + std::sin(s * 0.31f + 3 * d) + std::sin(s * 2.1f) + 1.1f * (qd < 0.25f ? grana(0.10f, 76) : 0.5f);
        return macchia > 1.75f ? luce[I(NEUTRO, 5 + (q > 0.7f) + (q > 0.93f) * 2)] : neve(q);
    }
    return neve(q);
}

std::uint8_t PassoAlto::colore_segno(bool strada, float chi) const { return strada ? I(ASFALTO, chi < 0.6f ? 4 : 9) : I(CROMO, chi < 0.5f ? 8 : chi < 0.8f ? 13 : 6); }

struct PassoAlto::Terra {
    const PassoAlto& p;
    const Notte& n;
    float ultimo() const { return p.g_.strada.lunghezza(); }
    std::array<float, 2> verso(float qui) const { const Lato& l = p.lati_[static_cast<std::size_t>(qui)]; return {l.cx, l.cy}; }
    float limite(const Rilievo::Cella& c) const { return p.r_.fianco(c.s, c.d > 0).largo; }
    int aria(float lontano) const { return static_cast<int>(aria_a(lontano)); }
    const std::uint8_t* suolo(const Rilievo::Cella& c) const { return p.d_->suoli[c.suolo].px.data(); }
    const std::uint8_t* tono(const Rilievo::Cella& c, int aria, float x, float y) const {
        int l = p.fermo_in(x, y);
        for (const Raggio& r : p.raggi_)                     // un fascio non sale oltre qualche metro: le pareti lontane si accendono solo in basso
            if (const float u = (x - r.x) * r.c + (y - r.y) * r.s; u > 0 && u < PORTATA && std::abs(c.z - r.z - r.sale * u) < 1.6f + 0.10f * u) { l = std::max(l, p.fari_in(x, y)); break; }
        const auto a = static_cast<std::size_t>(aria);
        return (l ? n.lume[static_cast<std::size_t>(l)][a] : n.luna[c.luce][a]).data();
    }
    std::uint8_t piano(float qui, float d, float qs, float qd, float lontano) const { return p.asfalto(qui, d, qs, qd, lontano); }
};

void PassoAlto::dipingi_terra(Tela& t, const Sguardo& g, Tenda& v) const { dipingi_colonne(t, g, v, r_, Terra{*this, notte()}); }

Passo::Disegni PassoAlto::leggi(const std::string& cartella) const {
    const Notte& n = notte(cartella);
    Disegni d{FoglioCose::carica(cartella + "/passo"), FoglioCose::carica(cartella + "/passoalto"), Immagine::png(cartella + "/passoalto_cielo.png"), Immagine::png(cartella + "/passoalto_valle.png"),
              Immagine::png(cartella + "/passo_parapetto.png"), {}, n.luna};
    const Immagine terra = Immagine::png(cartella + "/passoalto_suolo.png"), neve = Immagine::png(cartella + "/passoalto_neve.png");
    d.suoli = {neve, terra, terra, terra};                   // i nevai sono la regola; nude restano le gobbe e i ripidi
    for (const Immagine& s : d.suoli) if (s.w != 128 || s.h != 128) throw std::runtime_error("le tessiture del Passo Alto sono 128 × 128");
    return d;
}

// ---------------------------------------------------------------- quello che c'è lassù

void PassoAlto::arreda_quassu(const std::vector<Rilievo::Piazzola>& spazi) {
    const Percorso& p = g_.strada;
    const float L = p.lunghezza();
    std::uint32_t n = 9087u;
    const auto caso = [&] { return sorte(++n, 43); };
    const auto dal_basso = [&](float s) { return g_.salita ? s : L - s; };   // chi va a ovest trova le stesse cose agli stessi posti
    const auto uno = [&](const char* base, int quanti) { return std::string(base) + std::to_string(1 + static_cast<int>(caso() * 0.999f * static_cast<float>(quanti))); };
    const auto lungo = [&](float b, float d_est, float z, std::string nome, bool gira = false, float ritmo = 0, bool accesa = false) {
        const float s = dal_basso(b), d = g_.salita ? d_est : -d_est;
        V3 q = p.punto_a(s, d);
        q.z = (std::abs(d) < 5 ? p.in(s).p.z : r_.quota(q.x, q.y)) + z;
        cose_.push_back({q, s, d, std::move(nome), gira, true, ritmo});
        cose_.back().accesa = accesa;
        return q;
    };
    const auto in_piano = [&](float x, float y, std::string nome, bool gira, float giu = 0) { cose_.push_back({{x, y, r_.quota(x, y) - giu}, 0, 0, std::move(nome), gira, false}); };
    const auto fianco_b = [&](float b, float d) -> const Rilievo::Fianco& { return r_.fianco(dal_basso(b), g_.salita ? d > 0 : d < 0); };
    const auto riparo_b = [&](float b, float d) { return riparo(dal_basso(b), g_.salita ? d > 0 : d < 0); };
    const auto piazza = [&](float b) { return std::any_of(spazi.begin(), spazi.end(), [&](const auto& w) { return std::abs(dal_basso(b) - w.s) < w.mezza + 10; }); };

    // la parete, con la neve sulle cenge
    static constexpr float ALTE[5] = {3.2f, 4.0f, 4.8f, 3.6f, 5.4f};
    for (const float lato : {1.0f, -1.0f}) {
        int prima = -1;
        for (float b = 2; b < L; b += 3.7f) {
            const auto& f = fianco_b(b, lato);
            const float c1 = caso(), c2 = caso(), c3 = caso(), c4 = caso();
            if (f.parete < 1.3f) continue;
            int meglio = -1;
            for (int i = 0; i < 5; ++i) if (i != prima && (meglio < 0 || std::abs(ALTE[i] - f.parete) < std::abs(ALTE[meglio] - f.parete))) meglio = i;
            if (c1 < 0.35f) if (const int altra = static_cast<int>(c2 * 4.99f); altra != prima) meglio = altra;
            prima = meglio;
            const float s = dal_basso(b), d = g_.salita ? lato : -lato, dove = d * (f.largo + 3.0f + 0.5f * c3);
            V3 q = p.punto_a(s, dove);
            q.z = p.in(s).p.z - 0.15f;
            cose_.push_back({q, s, dove, "roccia_neve_" + std::to_string(meglio + 1), c4 < 0.5f, true});
        }
    }

    // gli alberi: radi, che qui finisce il bosco. Sotto la strada ancora fitti, sopra solo pini storti e sassi
    const Rumore macchia(77);
    const float passo = 8.4f;
    for (float y = r_.y0() + 4; y < r_.y1() - 4; y += passo)
        for (float x = r_.x0() + 4; x < r_.x1() - 4; x += passo) {
            const float c1 = caso(), c2 = caso(), c3 = caso(), c4 = caso(), qx = x + (c1 - 0.5f) * passo * 0.95f, qy = y + (c2 - 0.5f) * passo * 0.95f, via = r_.distanza(qx, qy);
            const bool gira = caso() < 0.5f;
            if (via > 52 || !r_.dentro(qx, qy)) continue;
            const auto c = r_.in(qx, qy);
            float fitto = 0.30f + 0.45f * macchia.morbido(qx * 0.24f, qy * 0.24f);
            if (c.d < Rilievo::LONTANO) {
                const float a = std::abs(c.d);
                const auto& f = r_.fianco(c.s, c.d > 0);
                if (a < f.largo + (f.parete > 1 ? 5.0f : 2.6f)) continue;
                const auto q = p.in(c.s);
                if (q.curva * (c.d > 0 ? 1.0f : -1.0f) > 0.01f) fitto *= 0.25f;       // dentro una curva si deve vedere dove si va
                else if (c.z < q.p.z - 0.8f) fitto *= 0.35f;
            }
            if (c3 > fitto) {
                if (c3 < fitto + 0.09f) in_piano(qx, qy, c4 < 0.7f ? "masso_neve_" + std::to_string(1 + static_cast<int>(c4 * 4.2f)) : c4 < 0.86f ? std::string("contorto_1") : std::string("contorto_2"), gira);
                continue;
            }
            in_piano(qx, qy, c4 < 0.12f ? std::string(c4 < 0.06f ? "contorto_1" : "contorto_2") : c4 < 0.82f ? "abete_neve_" + std::to_string(1 + static_cast<int>((c4 - 0.12f) * 5.7f)) : "pino_neve_" + std::to_string(1 + static_cast<int>((c4 - 0.82f) * 16.6f)), gira, 0.25f);
        }
    for (float y = r_.y0() + 8; y < r_.y1() - 8; y += 23)
        for (float x = r_.x0() + 8; x < r_.x1() - 8; x += 19) {
            const float c1 = caso(), c2 = caso(), qx = x + (c1 - 0.5f) * 14, qy = y + (c2 - 0.5f) * 17;
            const bool gira = caso() < 0.5f;
            const std::string nome = uno("cime_neve_", 3);
            if (!r_.dentro(qx, qy) || r_.distanza(qx, qy) < 54 || macchia.morbido(qx * 0.2f, qy * 0.2f) < -0.25f) continue;
            in_piano(qx, qy, nome, gira, 1.2f);
        }

    // il ciglio: paline a passo fisso, cumuli dello spazzaneve, sassi
    for (const float lato : {1.0f, -1.0f}) {
        for (float b = 12; b < L - 10; b += 15) if (fianco_b(b, lato).parete < 1.5f) lungo(b, lato * 4.60f, 0, "palina", false, 0, true);
        for (float b = 5; b < L - 5; b += 3.4f) {
            const float q = caso(), dove = caso();
            const bool gira = caso() < 0.5f;
            if (piazza(b)) continue;
            const Riparo r = riparo_b(b, lato);
            if (r == Riparo::massi) lungo(b, lato * (5.35f + 0.4f * dove), 0, q < 0.5f ? "masso_neve_1" : q < 0.8f ? "masso_neve_2" : "cumulo_1", gira);
            else if (r == Riparo::varco) { if (q < 0.18f) lungo(b, lato * (5.6f + 0.7f * dove), 0, "cumulo_3", gira); }
            else if (q < (r == Riparo::roccia ? 0.30f : 0.42f)) lungo(b, lato * (r == Riparo::roccia ? 4.9f + 0.2f * dove : 5.2f + 0.6f * dove), 0, q < 0.10f ? "cumulo_1" : q < 0.22f ? "cumulo_2" : "cumulo_3", gira);
        }
    }

    // i cartelli guardano chi arriva
    const auto cartello = [&](float s, std::string nome, float d = -4.95f, bool accesa = false) {
        if (s < 5 || s > L - 5) return;
        V3 q = p.punto_a(s, d);
        q.z = p.in(s).p.z;
        cose_.push_back({q, s, d, std::move(nome), false, true});
        cose_.back().accesa = accesa;
    };
    for (const auto& w : g_.pozze) cartello(w.s - w.mezza - 48, "ghiaccio", -4.95f, true);
    for (float s = g_.partenza + 40; s < g_.arrivo - 20; s += 9)                        // le frecce, all'esterno delle curve strette
        if (const float k = p.in(s).curva; std::abs(k) > 1 / 90.0f) cartello(s, k > 0 ? "freccia_s" : "freccia_d", k > 0 ? -5.30f : 5.30f, true);
    cartello(g_.partenza + 58, g_.salita ? "quota_o" : "quota_e"), cartello(g_.partenza - 34, "catene"), cartello(g_.arrivo + 70, g_.salita ? "quota_e" : "quota_o");

    // le lampade ferme si vedono e rischiarano
    const auto falo = [&](float b, float d, float ritmo) { const V3 q = lungo(b, d, 0, "fuoco_", false, ritmo, true); accendi(q.x, q.y, 11); };
    const auto lampione = [&](float b, float d, bool gira = false) { const V3 q = lungo(b, d, 0, "lampione", gira, 0, true); accendi(q.x, q.y, 15); };
    const auto gente = [&](float b, float da, float a, float quanta, int seme) {
        for (float q = da; q < a; q += 3.6f + 2.4f * caso())
            for (const float lato : {1.0f, -1.0f}) {
                const float c1 = caso(), c2 = caso(), c3 = caso();
                const bool gira = caso() < 0.5f;
                if (c1 < quanta) lungo(b + q, lato * (5.8f + 1.1f * c2), 0, "folla_" + std::to_string(1 + (seme + static_cast<int>(c3 * 3.99f)) % 4) + "_", gira, -1);
            }
    };
    const float P = dal_basso(g_.salita ? g_.partenza : g_.arrivo), A = dal_basso(g_.salita ? g_.arrivo : g_.partenza), V = dal_basso(valico_);   // i due capi, da ovest a est, e la cima
    for (const auto& [b, seme] : {std::pair{P, 0}, std::pair{A, 2}}) {
        gente(b, -13, 15, 0.74f, seme);
        falo(b - 6, 9.0f, 9), falo(b + 11, -9.2f, 8), lampione(b + 3, 7.8f);
        lungo(b - 15, 9.8f, 0, seme ? "pickup" : "familiare"), lungo(b - 18, -9.6f, 0, seme ? "familiare" : "pickup", true), lungo(b + 21, 9.9f, 0, seme ? "familiare" : "pickup", true);
    }
    lungo(P - 26, -11.0f, 0, "spazzaneve", false, 0, true);
    const float monte = fianco_b(V, 1).monte > fianco_b(V, -1).monte ? 1.0f : -1.0f;       // il rifugio sta dalla parte del monte
    const V3 casa = lungo(V + 2, monte * 17.0f, 0, "rifugio", false, 0, true);
    accendi(casa.x, casa.y - 5, 15), accendi(casa.x, casa.y, 12);
    lungo(V + 24, -monte * 8.6f, 0, "cima", false, 0, true), lampione(V - 12, monte * 9.4f), falo(V + 14, monte * 10.5f, 8);
    lungo(V - 6, monte * 11.6f, 0, "pickup"), lungo(V + 11, monte * 14.0f, 0, "familiare", true);
    gente(V, -10, 16, 0.36f, 1);

    // l'arrivo: lo striscione con le lampadine, e chi misura le gomme
    cartello(g_.arrivo, "traguardo", 0, true);
    {
        V3 q = p.punto_a(g_.arrivo + 17, -8.4f);
        q.z = r_.quota(q.x, q.y);
        cose_.push_back({q, g_.arrivo + 17, -8.4f, "gommista", false, true});
        cose_.back().accesa = true;
        accendi(q.x, q.y, 9);
    }
    const V3 sotto = p.in(g_.arrivo).p;
    accendi(sotto.x, sotto.y, 12);
    for (const float s : {g_.partenza - 3.5f, g_.arrivo})     // i bengala sulle due linee
        for (const float d : {-4.2f, 4.2f}) {
            V3 q = p.punto_a(s, d);
            q.z = p.in(s).p.z;
            cose_.push_back({q, s, d, "torcia_", false, true, 10});
            cose_.back().accesa = true;
            accendi(q.x, q.y, 6);
        }
}

}  // namespace octane
