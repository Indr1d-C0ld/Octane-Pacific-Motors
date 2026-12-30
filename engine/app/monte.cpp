#include "monte.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

#include "gara.hpp"
#include "gara_passo.hpp"
#include "grafica/rumore.hpp"

namespace octane {

namespace {
float F(double v) { return static_cast<float>(v); }
constexpr int METRI = 2;                        // m fra un punto e l'altro mentre si cerca la linea
constexpr float G = 9.81f;

// Una strada senza niente ai lati: a chi fa solo un tempo non serve altro
struct Nudo : Luogo {
    explicit Nudo(const Montagna::Giornata& g) : Luogo({-1.62f, 1.62f, 8.6f, 0.86f, -7, 7, true}), g_(g) {}
    Suolo suolo(float s, float d) const override { return g_.fondo ? Suolo{g_.tiene(s, d), 0.5f} : Suolo{}; }   // sull'Acquedotto ci sono le pozze, sul Passo Alto il ghiaccio
    Aria aria() const override { return {g_.aria, g_.gradi}; }
    void carica_sprite(const std::string&) override {}
    void disegna(Tela&, const Sguardo&, float, double, const Tinte&, std::vector<Comparsa>) const override {}
    void disegna_fianco(Tela&, const Sguardo&, float, float, double, const Tinte&, std::vector<Comparsa>) const override {}
    const Montagna::Giornata& g_;
};
}  // namespace

float Traiettoria::leggi(const std::vector<float>& q, float s) {
    const float x = std::clamp(s, 0.0f, static_cast<float>(q.size()) - 1.001f);
    const auto i = static_cast<std::size_t>(x);
    return q[i] + (q[i + 1] - q[i]) * (x - static_cast<float>(i));
}

Traiettoria linea_piu_dolce(const Montagna::Giornata& g, float destra, float sinistra, float giro) {
    const int lunga = static_cast<int>(g.strada.lunghezza()), n = lunga / METRI + 1;
    const auto N = static_cast<std::size_t>(n);
    std::vector<float> d(N), k(N), basso(N, destra), alto(N, sinistra);
    for (int i = 0; i < n; ++i) k[static_cast<std::size_t>(i)] = g.strada.in(static_cast<float>(i * METRI)).curva;
    for (const auto& b : g.barili) {            // da un barile si passa dalla parte dove c'è più posto
        const float di_qua = b.d - giro - destra, di_la = sinistra - b.d - giro;   // il posto che resta dentro la metà che si tiene: solo se non ce n'è si va dall'altra
        const bool a_destra = std::max(di_qua, di_la) > 0.15f ? di_qua > di_la : b.d > 0;
        for (int i = std::max(0, static_cast<int>(b.s - 5) / METRI); i <= std::min(n - 1, static_cast<int>(b.s + 5) / METRI + 1); ++i) {
            const auto j = static_cast<std::size_t>(i);
            if (a_destra) alto[j] = std::min(alto[j], b.d - giro), basso[j] = std::min(basso[j], alto[j] - 0.15f);
            else basso[j] = std::max(basso[j], b.d + giro), alto[j] = std::max(alto[j], basso[j] + 0.15f);
        }
    }
    for (const auto& p : g.pozze) {             // una lastra di ghiaccio si scansa solo se di fianco resta la strada per passare; se no la si prende dritta
        if (p.larga <= 0) continue;
        const float via = p.larga + giro - 0.45f, di_qua = p.d - via - destra, di_la = sinistra - p.d - via;
        if (std::max(di_qua, di_la) < 0.10f) continue;
        for (int i = std::max(0, static_cast<int>(p.s - p.mezza - 3) / METRI); i <= std::min(n - 1, static_cast<int>(p.s + p.mezza + 3) / METRI + 1); ++i) {
            const auto j = static_cast<std::size_t>(i);
            if (di_qua > di_la) alto[j] = std::max(basso[j] + 0.10f, std::min(alto[j], p.d - via));
            else basso[j] = std::min(alto[j] - 0.10f, std::max(basso[j], p.d + via));
        }
    }
    for (std::size_t i = 0; i < N; ++i) d[i] = std::clamp(0.0f, basso[i], alto[i]);
    // la somma dei quadrati delle curvature più piccola che c'è: un punto alla volta, dal passo largo allo stretto
    for (const int passo : {8, 4, 2, 1}) {
        const auto P = static_cast<std::size_t>(passo);
        const float h2 = static_cast<float>(passo * METRI * passo * METRI);
        for (int giri = 0; giri < 260; ++giri)
            for (std::size_t i = 2 * P; i + 2 * P < N; i += P) {
                const float q = (4 * (d[i - P] + d[i + P]) - (d[i - 2 * P] + d[i + 2 * P]) - h2 * (k[i - P] - 2 * k[i] + k[i + P])) / 6;
                d[i] = std::clamp(d[i] + 1.3f * (q - d[i]), basso[i], alto[i]);
            }
        if (passo > 1)
            for (std::size_t i = 0; i + P < N; i += P)
                for (std::size_t j = 1; j < P; ++j) d[i + j] = std::clamp(d[i] + (d[i + P] - d[i]) * static_cast<float>(j) / static_cast<float>(P), basso[i + j], alto[i + j]);
    }
    Traiettoria t;
    std::vector<float> c(N, 0.0f);
    for (std::size_t i = 1; i + 1 < N; ++i) c[i] = k[i] / std::max(0.3f, 1 - k[i] * d[i]) + (d[i - 1] - 2 * d[i] + d[i + 1]) / static_cast<float>(METRI * METRI);
    const auto M = static_cast<std::size_t>(lunga) + 1;
    t.d.resize(M), t.curva.resize(M), t.v.assign(M, 70.0f);
    for (std::size_t m = 0; m < M; ++m) {
        const float x = static_cast<float>(m) / METRI;
        const auto i = std::min(N - 2, static_cast<std::size_t>(x));
        t.d[m] = d[i] + (d[i + 1] - d[i]) * (x - static_cast<float>(i));
        float somma = 0;                        // l'auto è lunga: sente la curva di qualche metro
        int quanti = 0;
        for (int j = -2; j <= 2; ++j) if (const int u = static_cast<int>(i) + j; u >= 0 && u < n) somma += c[static_cast<std::size_t>(u)], ++quanti;
        t.curva[m] = somma / static_cast<float>(quanti);
    }
    return t;
}

Scalatore::Scalatore(const Mezzo& m, const Montagna::Giornata& g, double curve, float corsia, std::uint32_t seme) : limite_(g.usura), da_(g.partenza), a_(g.arrivo) {
    const auto& sc = m.veicolo->scheda();
    const float mezza = 0.5f * F(sc.telaio.larghezza), bordo = g.strada.corsia - mezza + 0.10f, giro = mezza + 0.29f + 0.28f;
    linee_ = {linea_piu_dolce(g, -bordo, bordo, giro), linea_piu_dolce(g, mezza + 0.15f, bordo, giro), linea_piu_dolce(g, -bordo, -mezza - 0.15f, giro)};
    peso_[corsia > 0 ? 1 : 2] = 1;
    g_lat_ = sc.gomme.aderenza * sc.gomme.laterale * GRAVITA;
    const float lato = F(0.80 * curve * g_lat_), freno = F((0.22 + 0.16 * curve) * sc.gomme.aderenza * GRAVITA);
    for (Traiettoria& t : linee_) {
        for (std::size_t i = 0; i < t.v.size(); ++i) {
            const float oggi = 1 + 0.035f * (sorte(seme, static_cast<std::uint32_t>(i / 60)) - 0.5f) * (seme ? 1.0f : 0.0f);
            // nell'acqua ci si va piano, e l'acqua comincia qualche metro prima di dove la si vede
            const float s = static_cast<float>(i), acqua = std::max({g.bagnato(s - 4, t.d[i]), g.bagnato(s, t.d[i]), g.bagnato(s + 4, t.d[i])});
            t.v[i] = std::min(62.0f, oggi * std::sqrt(lato * (1 - 0.40f * acqua) / std::max(std::abs(t.curva[i]), 1e-4f)));
            // un dosso: a coraggio uno ci passa con le ruote che sfiorano, sopra vola, e ognuno sa quanto se la sente
            const float gobba = g.strada.gobba(static_cast<float>(i)), coraggio = 0.75f + 3.0f * F(curve - 0.72);
            if (gobba < -0.004f) t.v[i] = std::min(t.v[i], oggi * std::sqrt(coraggio * G / -gobba));
        }
        // ai varchi si rispetta il limite: tre secondi di multa non li vale nessuna frenata risparmiata
        for (const auto& v : g.varchi)
            for (int j = -5; j <= 3; ++j) { auto& w = t.v[static_cast<std::size_t>(v.s) + static_cast<std::size_t>(5 + j) - 5]; w = std::min(w, (static_cast<float>(v.kmh) - 3.0f) / 3.6f); }
        for (std::size_t i = t.v.size() - 1; i-- > 0;) {   // e prima di ogni curva bisogna aver già frenato: chi sta girando frena meno, chi scende pure
            const float gira = std::min(1.0f, t.v[i + 1] * t.v[i + 1] * std::abs(t.curva[i]) / F(g_lat_)), resta = std::sqrt(1 - gira * gira);
            const float frena = std::max(0.8f, freno * resta + G * std::sin(g.strada.in(static_cast<float>(i)).pendenza));
            t.v[i] = std::min(t.v[i], std::sqrt(t.v[i + 1] * t.v[i + 1] + 2 * frena));
        }
    }
}

ComandiGiocatore Scalatore::guida(const Mezzo& io, const Mezzo* altro, double dt) {
    ComandiGiocatore g;
    const auto& st = io.veicolo->stato();
    const auto& sc = io.veicolo->scheda();
    const float u = F(std::max(st.u, 2.0)), s = io.posto.s, davanti = altro ? altro->posto.s - s : 1e9f;
    // da solo usa tutta la strada; con qualcuno vicino tiene la metà libera
    std::size_t voglio = 0;
    if (altro && davanti > -11 && davanti < 9 + 0.7f * u) {
        const float lei = altro->posto.d;
        voglio = std::abs(lei) < 0.6f ? (io.posto.d > lei ? 1 : 2) : lei < 0 ? 1 : 2;
    }
    float d = 0, somma = 0;
    double voluta = 70;
    const float mira = s + 3.6f + 0.44f * u, presto = s + 0.20f * u;
    // spostarsi costa aderenza: chi sta già girando forte cambia traiettoria piano
    float gira = 0;
    for (const auto& l : linee_) gira = std::max(gira, u * u * std::abs(l.piega(presto)) / F(g_lat_));
    const float svelto = F(dt) * 0.8f * (1 - 0.75f * std::min(1.0f, gira));
    for (std::size_t i = 0; i < 3; ++i) {
        peso_[i] = std::clamp(peso_[i] + (i == voglio ? svelto : -svelto), 0.0f, 1.0f);
        d += peso_[i] * linee_[i].scarto(mira), somma += peso_[i];
        if (peso_[i] > 0.03f) voluta = std::min(voluta, static_cast<double>(linee_[i].velocita(presto)));
    }
    d /= std::max(0.01f, somma);
    d = std::clamp(d, io.posto.d - 0.25f * (mira - s), io.posto.d + 0.25f * (mira - s));   // da fermi la linea può stare dall'altra parte: ci si arriva in diagonale, non di traverso
    if (limite_ > 0) {                          // con il gommista all'arrivo le gomme si spendono un poco per volta: chi è avanti con il consumo gira più piano
        const double fatta = std::clamp(static_cast<double>((s - da_) / (a_ - da_)), 0.0, 1.0), conto = limite_ * (0.05 + 0.87 * fatta);
        voluta *= 1 - 0.30 * std::clamp(FoglioPasso::usura_di(io.fatica.gomme, sc.telaio.massa) - conto, 0.0, 1.0);
    }
    if (altro && davanti > 2.5f && davanti < 22 && std::abs(altro->posto.d - io.posto.d) < 1.95f)   // in coda: non si passa attraverso
        voluta = std::min(voluta, std::max(0.0, altro->veicolo->stato().u) + 0.55 * static_cast<double>(davanti - 6.2f));
    const V3 dove = io.strada().punto_a(mira, d), qui = io.a_terra().t;
    const float avanti = std::hypot(dove.x - qui.x, dove.y - qui.y), ang = std::remainder(std::atan2(dove.y - qui.y, dove.x - qui.x) - io.imbardata(), 2 * std::numbers::pi_v<float>);
    const double curva = 2.0 * std::sin(static_cast<double>(ang)) / static_cast<double>(std::max(2.0f, avanti)), stretta = std::tan(sc.sterzo.angolo_massimo) / sc.telaio.passo;
    const double tutto = curva / std::min(stretta, 0.94 * g_lat_ / static_cast<double>(u * u));
    g.sterzo = std::clamp(tutto, -1.0, 1.0);
    if (altro && std::abs(tutto) > 1.15 && u > 7) voluta = std::min(voluta, static_cast<double>(u) * (1 - 0.3 * std::min(1.0, std::abs(tutto) - 1.0)));   // le ruote non girano più di così: chi allarga alza il piede
    const double errore = voluta - st.u;
    g.gas = std::clamp(0.30 + 0.7 * errore, 0.0, 1.0), g.freno = std::clamp(-0.40 * (errore + 0.5), 0.0, 0.95);
    if (g.freno > 0.02) g.gas = 0;
    return g;
}

float intertempo(const Montagna::Giornata& g, int quale) { return g.partenza + (g.arrivo - g.partenza) * 0.25f * static_cast<float>(quale + 1); }

TempoMonte cronometra(const Allestimento& a, const Montagna::Giornata& g, double curve, std::uint32_t seme, double reazione, float corsia, float dosso, std::stop_token ferma) {
    const Nudo nudo(g);
    Mezzo m(a, g.strada, nudo, corsia);
    m.colloca(g.partenza - F(m.veicolo->braccio_ant()), 0.0), m.in_linea = true;
    const double regime = m.regime_linea = regime_ideale(a.scheda);
    Scalatore pilota(m, g, curve, corsia, seme);
    TempoMonte t;
    std::size_t tornante = 0;
    double minima = 1e9, multe = 0;
    for (double ora = -1.5; ora < 400 && !ferma.stop_requested(); ora += PASSO) {
        if (ora >= reazione && m.in_linea) m.in_linea = false, m.pilota.regime_partenza(regime);
        ComandiGiocatore c = pilota.guida(m, nullptr);
        if (m.in_linea) c.gas = 1, c.freno = 0;
        const float prima = m.posto.s;
        m.passo(c);
        const auto& st = m.veicolo->stato();
        const float s = m.posto.s + F(m.veicolo->braccio_ant()), da = prima + F(m.veicolo->braccio_ant());
        for (int i = 0; i < 3; ++i) if (const float w = intertempo(g, i); da < w && s >= w) t.intertempi[static_cast<std::size_t>(i)] = ora;
        t.kmh_max = std::max(t.kmh_max, st.u * 3.6), t.freni = std::max({t.freni, st.ruote[0].freno, st.ruote[2].freno});
        for (std::size_t i = 0; i < std::min<std::size_t>(2, g.varchi.size()); ++i) if (const float w = g.varchi[i].s; da < w && s >= w) t.varco_kmh[i] = std::hypot(st.u, st.v) * 3.6, multe += FoglioPasso::multa_per(t.varco_kmh[i], g.varchi[i].kmh);
        if (dosso > 0 && da < dosso && s >= dosso) t.dosso_kmh = std::hypot(st.u, st.v) * 3.6;
        if (std::abs(m.posto.d) > (g.varchi.empty() ? 7 : 13.6f)) { ++t.usciti, m.colloca(m.posto.s - 3, 0.0); continue; }
        if (tornante < g.tornanti.size()) {
            const auto& q = g.tornanti[tornante];
            const float mezzo = q.raggio * 1.2f;
            if (s > q.s - mezzo) minima = std::min(minima, st.u * 3.6);
            if (s > q.s + mezzo) t.tornante_max = std::max(t.tornante_max, minima), t.tornante_min = t.tornante_min == 0 ? minima : std::min(t.tornante_min, minima), minima = 1e9, ++tornante;
        }
        if (da < g.arrivo && s >= g.arrivo) { t.gomme = m.fatica.gomme, t.usura = FoglioPasso::usura_di(t.gomme, a.scheda.telaio.massa), t.tempo = ora + multe + FoglioPasso::pena_gomme(t.usura, g.usura); break; }
    }
    return t;
}

}  // namespace octane
