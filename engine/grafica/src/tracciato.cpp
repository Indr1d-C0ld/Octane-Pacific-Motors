#include "grafica/tracciato.hpp"
#include "grafica/dati.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <numbers>
#include <stdexcept>

#include "grafica/rumore.hpp"
#include "toml.hpp"

namespace octane {

namespace {

constexpr float PIG = std::numbers::pi_v<float>, GRADO = PIG / 180;

struct Dado {   // un sorteggio dietro l'altro dallo stesso numero
    std::uint32_t seme, n = 0;
    float operator()() { return sorte(seme, ++n); }
    float fra(float a, float b) { return a + (b - a) * (*this)(); }
    float fra(const std::array<float, 2>& q) { return fra(q[0], q[1]); }
    int quanti(const std::array<int, 2>& q) { return std::min(q[1], q[0] + static_cast<int>((*this)() * static_cast<float>(q[1] - q[0] + 1))); }
    float segno() { return (*this)() < 0.5f ? 1.0f : -1.0f; }
};

}  // namespace

Montagna Montagna::carica(const std::string& file) {
    toml::table t;
    try {
        t = toml::parse_file(dato(file));
    } catch (const toml::parse_error& e) {
        throw std::runtime_error(file + ": " + std::string(e.description()));
    }
    Montagna m;
    m.nome = t["nome"].value_or(std::string{});
    const auto uno = [&](const char* k, float& v) { v = t[k].value_or(v); if (!(v > 0)) throw std::runtime_error(file + ": " + k + " deve essere positivo"); };
    const auto due = [&](const char* k, auto& v) {
        for (std::size_t i = 0; i < 2; ++i) v[i] = t[k][i].value_or(v[i]);
        if (!(v[0] > 0 && v[1] >= v[0])) throw std::runtime_error(file + ": " + k + " vuole due numeri, il minimo e il massimo");
    };
    uno("quota", m.quota), uno("dislivello", m.dislivello), uno("lunga", m.lunga), uno("coda", m.coda), uno("corsia", m.corsia), uno("banchina", m.banchina);
    due("tornanti", m.tornanti), due("barili", m.barili), due("raggio", m.raggio), due("traversa", m.traversa), due("pendenza", m.pendenza), due("pendenza_tornante", m.pendenza_tornante);
    return m;
}

Montagna::Giornata Montagna::traccia(int codice, bool salita) const {
    Giornata g;
    g.codice = codice, g.salita = salita;
    char titolo[64];
    std::snprintf(titolo, sizeof titolo, "%s %03d", nome.c_str(), codice);
    for (std::uint32_t prova = 0; prova < 400; ++prova) {   // quasi sempre va bene la prima: si riprova se la strada si tocca da sola
        Dado dado{static_cast<std::uint32_t>(codice) * 1009u + prova * 7919u + 17u};
        const int n = dado.quanti(tornanti);
        const float primo = dado.segno();
        std::vector<float> sale, raggi, archi, pesi;         // sale: di quanto ogni traversa punta verso il monte, in gradi
        for (int i = 0; i <= n; ++i) sale.push_back(dado.fra(traversa)), pesi.push_back(dado.fra(0.72f, 1.35f));
        float curve = 0;
        for (int i = 0; i < n; ++i) {
            raggi.push_back(dado.fra(raggio));
            archi.push_back(std::round((180 - sale[static_cast<std::size_t>(i)] - sale[static_cast<std::size_t>(i) + 1]) * GRADO * raggi.back()));
            curve += archi.back();
        }
        pesi.front() *= 1.15f, pesi.back() *= 1.1f;           // spazio per lanciarsi e per arrivare
        float somma = 0;
        for (const float p : pesi) somma += p;
        const float dritte = lunga - curve;
        std::vector<Percorso::Tratto> v{{coda, 0, 1.2f}};
        std::vector<std::pair<std::size_t, std::size_t>> gare{{1, 0}};
        float fatta = 0;
        g.tornanti.clear();
        for (int i = 0; i <= n; ++i) {
            const auto k = static_cast<std::size_t>(i);
            const float lungo = i == n ? lunga - fatta : std::round(dritte * pesi[k] / somma), p = dado.fra(pendenza);
            // una traversa non è mai dritta: si piega e si raddrizza, una volta o due
            float resta = lungo;
            const auto metti = [&](float l, float r) { l = std::round(std::min(l, resta)); if (l >= 1) v.push_back({l, r, p}), resta -= l; };
            metti(i == 0 ? 74.0f : dado.fra(16, 34), 0);
            const int pieghe = lungo > 235 && dado() < 0.7f ? 2 : lungo > 95 ? 1 : 0;
            for (int j = 0; j < pieghe; ++j) {
                const float verso = dado.segno(), r = dado.fra(42, 105), piega = dado.fra(14, 40) * GRADO, arco = r * piega;
                if (resta < 2 * arco + 45) break;
                metti(arco, verso * r), metti(dado.fra(6, 34), 0), metti(arco, -verso * r), metti(dado.fra(10, 40), 0);
            }
            const float finale = std::floor(resta);
            if (finale >= 1) v.push_back({finale, 0, p});
            fatta += lungo;
            if (i == n) break;
            const float verso = i % 2 == 0 ? primo : -primo;
            g.tornanti.push_back({coda + fatta + archi[k] * 0.5f, raggi[k]});
            v.push_back({archi[k], verso * raggi[k], dado.fra(pendenza_tornante)}), fatta += archi[k];
        }
        double sale_in_tutto = 0;
        for (std::size_t i = 1; i < v.size(); ++i) sale_in_tutto += static_cast<double>(v[i].lungo * v[i].pendenza) * 0.01;
        const float torna = dislivello / static_cast<float>(sale_in_tutto);
        bool ripida = false;
        for (std::size_t i = 1; i < v.size(); ++i) v[i].pendenza *= torna, ripida = ripida || v[i].pendenza > 11.0f;
        v.push_back({coda, 0, 0.6f});
        Percorso::Fattura f;
        f.quota = quota - coda * 0.012f, f.corsia = corsia, f.banchina = banchina, f.raccordo = 5, f.raccordo_quota = 12;
        // la prima traversa va di traverso al pendio: dal lato da cui il primo tornante gira verso il monte
        f.dir = MONTE - primo * (PIG * 0.5f - sale.front() * GRADO);
        g.strada = Percorso::da_tratti(titolo, v, f);
        const float L = g.strada.lunghezza();
        bool tocca = ripida || sale_in_tutto <= 0;
        for (float a = 0; a < L && !tocca; a += 6)
            for (float b = a + 105; b < L; b += 6)
                if (const V3 q = g.strada.in(a).p, w = g.strada.in(b).p; std::hypot(q.x - w.x, q.y - w.y) < 37) { tocca = true; break; }
        if (tocca) continue;
        g.partenza = coda, g.arrivo = coda + lunga;
        // i barili: uno per fetta di strada, dove si vedono per tempo da tutte e due le parti
        g.barili.clear();
        const int quanti = dado.quanti(barili);
        const float da = g.partenza + 150, a = g.arrivo - 110, fetta = (a - da) / static_cast<float>(quanti);
        for (int i = 0; i < quanti; ++i) {
            float meglio = -1, dove = 0;
            for (int j = 0; j < 16; ++j) {
                const float s = da + fetta * (static_cast<float>(i) + dado.fra(0.12f, 0.88f));
                float storta = 0;
                for (float q = -36; q <= 36; q += 6) storta = std::max(storta, std::abs(g.strada.in(s + q).curva));
                if (const float bella = 1 - storta * 40 + 0.25f * dado(); bella > meglio || j == 0) meglio = bella, dove = s;
            }
            const float x = dado();
            g.barili.push_back({dove, (x < 0.4f ? 1.55f : x < 0.8f ? -1.55f : 0.0f) + dado.fra(-0.35f, 0.35f)});
        }
        if (!salita) {
            g.strada = g.strada.rovescio();
            g.partenza = L - coda - lunga, g.arrivo = L - coda;
            for (Barile& b : g.barili) b = {L - b.s, -b.d};
            for (Tornante& q : g.tornanti) q.s = L - q.s;
            std::reverse(g.barili.begin(), g.barili.end()), std::reverse(g.tornanti.begin(), g.tornanti.end());
        }
        return g;
    }
    throw std::runtime_error("nessuna strada per il codice " + std::to_string(codice));
}

// Una pozza ha il bordo frastagliato, e verso l'asse è più lunga: l'acqua cerca il punto più basso
float Montagna::Giornata::bagnato(float s, float d) const {
    float b = 0;
    for (const Pozza& p : pozze) {
        const float da = std::abs(s - p.s);
        if (p.larga > 0) {                                       // una lastra: tonda, con il bordo a lobi, uguale nei due versi
            if (da > p.mezza * 1.3f) continue;
            const float u = (s - p.s) / p.mezza, v = (d - p.d) / p.larga, giro = std::atan2(v, u);
            b = std::max(b, std::clamp((1 + 0.10f * std::cos(4 * giro + p.mezza) + 0.07f * std::cos(6 * giro + 2 * p.mezza) - std::hypot(u, v)) * p.larga / 0.35f, 0.0f, 1.0f));
            continue;
        }
        if (da > p.mezza + 3 || std::abs(d) > 9.5f) continue;
        const float larga = p.mezza * (1 - 0.0035f * d * d) + 0.9f * std::sin(d * 1.7f + p.s) + 0.5f * std::sin(d * 4.1f + 2 * p.s);
        b = std::max(b, std::clamp((larga - da) / 1.2f, 0.0f, 1.0f));
    }
    return b;
}

float Montagna::Giornata::tiene(float s, float d) const {
    const float asciutto = std::abs(d) < strada.corsia + 0.08f ? 1.0f : fuori;   // sull'Acquedotto il cemento è lo stesso, ma pieno di polvere e di sabbia; sul Passo Alto è neve
    return asciutto * (1 - scivola * bagnato(s, d));
}

}  // namespace octane
