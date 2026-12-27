#include "suono.hpp"

#include <algorithm>
#include <cmath>
#include <fstream>
#include <stdexcept>

namespace octane {

namespace {
constexpr float DT = 1.0f / Sintesi::CAMPIONI;
constexpr double DUE_PI = 6.283185307179586;
float verso(float da, float a, float tau) { return da + (a - da) * std::min(1.0f, DT / tau); }   // un passo verso il valore nuovo: niente scatti
float taglio_a(float hz) { return 1.0f - std::exp(-6.2831853f * hz * DT); }

// Il tubo di scarico: lunghezza fino alla prima bocca (m), quanta onda torna, dove taglia il silenziatore (Hz)
struct Scarico { float lungo, ritorno, taglio, forza; bool uno; };
constexpr Scarico SCARICHI[] = {{2.9f, 0.45f, 430.0f, 0.82f, true}, {2.3f, 0.52f, 900.0f, 0.95f, false}, {0.95f, 0.62f, 3600.0f, 1.45f, false}};
constexpr float SUONO_CALDO = 520.0f;           // m/s nei gas di scarico
}  // namespace

void Sintesi::ricevi(const QuadroSonoro& q) {
    const std::lock_guard<std::mutex> chiave(serratura_);
    arrivato_ = q;
}

void Sintesi::volumi(const Volumi& v) {
    const std::lock_guard<std::mutex> chiave(serratura_);
    volumi_ = v;
}

float Sintesi::caso() {
    seme_ ^= seme_ << 13, seme_ ^= seme_ >> 17, seme_ ^= seme_ << 5;
    return static_cast<float>(seme_) * (2.0f / 4294967296.0f) - 1.0f;
}

float Sintesi::Tubo::passa(float x, float lungo, float ritorno, float k) {
    const float quanto = std::clamp(2.0f * lungo / SUONO_CALDO / DT, 2.0f, static_cast<float>(linea.size()) - 2.0f);
    const auto n = static_cast<std::size_t>(quanto);
    const float f = quanto - static_cast<float>(n);
    const float eco = linea[(i + linea.size() - n) % linea.size()] * (1 - f) + linea[(i + linea.size() - n - 1) % linea.size()] * f;
    fondo += (eco - fondo) * 0.35f;             // la bocca restituisce soprattutto i bassi
    const float y = x - ritorno * fondo;
    linea[i] = y, i = (i + 1) % linea.size();
    p1 += (y - p1) * k, p2 += (p1 - p2) * k;
    dc += (p2 - dc) * 0.0035f;                  // via la pressione media: sotto i 27 Hz non si sente, si spreca corsa della membrana
    return p2 - dc;
}

void Sintesi::motore(Motore& m, const SuonoAuto& a, float quanto_scarico, float quanto_soffio, float& sinistra, float& destra) {
    const bool gira = a.omega > 8;
    m.volume = verso(m.volume, static_cast<float>(a.volume), 0.03f), m.lato = verso(m.lato, static_cast<float>(a.lato), 0.05f), m.altezza = verso(m.altezza, static_cast<float>(a.altezza), 0.05f);
    m.dentro = verso(m.dentro, a.dentro ? 1.0f : 0.0f, 0.02f), m.gomme = verso(m.gomme, static_cast<float>(a.gomme), 0.06f);
    m.omega += (a.omega - m.omega) * DT / 0.012, m.carico += ((a.acceso ? a.carico : 0.0) - m.carico) * DT / 0.03;
    if (m.volume < 1e-4f) return;
    const double w = m.omega * static_cast<double>(m.altezza);
    float suono = 0;
    const int n = static_cast<int>(a.voce.scoppi.size());
    if (gira && n > 0) {
        m.fase += w * static_cast<double>(DT) / (2 * DUE_PI);                     // un ciclo ogni due giri
        m.fase -= std::floor(m.fase);
        const Scarico& sc = SCARICHI[std::clamp(a.voce.scarico, 0, 2)];
        const float regime = static_cast<float>(std::clamp((m.omega - a.minimo) / std::max(1.0, a.massimo - a.minimo), 0.0, 1.0)), carico = static_cast<float>(m.carico);
        const int adesso = static_cast<int>(m.fase * n) % n;
        if (adesso != m.ultimo) {               // scoppia il prossimo: al minimo, e con le camme spinte, uno vale l'altro molto meno
            m.ultimo = adesso;
            const float zoppo = (0.06f + 0.16f * static_cast<float>(a.voce.camme)) * (1 - 0.85f * std::min(1.0f, 2.2f * regime)) * (1 - 0.6f * carico);
            m.forza[static_cast<std::size_t>(adesso)] = (a.acceso ? 0.20f + 0.80f * carico : 0.05f) * (0.55f + 0.75f * regime) * (1 + zoppo * caso());
            if (a.voce.scarico == 2 && carico < 0.12f && regime > 0.35f && caso() > 0.86f) m.scoppietto = 0.8f;   // benzina che brucia nel collettore, in rilascio
        }
        // la pressione dura un millesimo di secondo a ogni regime: in gradi, quindi, sempre di più
        const float apre = std::clamp(static_cast<float>(w) * 0.00105f / 12.566f, 0.006f, 0.060f);
        std::array<float, 2> pressione{};
        for (int k = 0; k < n; ++k) {
            float da = static_cast<float>(m.fase) - static_cast<float>(k) / static_cast<float>(n);
            if (da < 0) da += 1;
            const float q = da / apre;
            if (q > 9) continue;
            pressione[a.voce.scoppi[static_cast<std::size_t>(k)] == 'S'] += m.forza[static_cast<std::size_t>(k)] * q * std::exp(1 - q);
        }
        m.scoppietto *= 1 - DT / 0.012f;
        const float ruvido = caso();
        for (float& p : pressione) p += p * ruvido * (0.10f + 0.22f * carico) + 0.5f * m.scoppietto * ruvido;
        const float k = taglio_a(sc.taglio * (0.70f + 0.50f * carico + 1.25f * regime));
        float fuori;
        if (sc.uno) fuori = 0.80f * m.tubi[0].passa(pressione[0], sc.lungo * 0.80f, sc.ritorno, k) + 0.62f * m.tubi[1].passa(pressione[1], sc.lungo * 1.28f, sc.ritorno, k);   // un tubo solo: la bancata lontana arriva dopo
        else fuori = 0.66f * (m.tubi[0].passa(pressione[0], sc.lungo, sc.ritorno, k) + m.tubi[1].passa(pressione[1], sc.lungo * 1.07f, sc.ritorno, k));
        fuori *= quanto_scarico * sc.forza * (0.86f + 0.03f * static_cast<float>(a.voce.litri));
        // l'aspirazione: il fruscio dell'aria che pulsa a ogni valvola, e il fischio dei lobi se c'è un compressore
        const float batte = 0.5f + 0.5f * static_cast<float>(std::sin(DUE_PI * m.fase * n));
        m.aspira1 += (ruvido - m.aspira1) * taglio_a(900 + 1500 * regime), m.aspira2 += (m.aspira1 - m.aspira2) * 0.06f;
        fuori += quanto_soffio * (m.aspira1 - m.aspira2) * batte * carico * (0.05f + 0.16f * regime);
        if (a.voce.compressore) {
            m.fischio += w / DUE_PI * 1.9 * 6 * static_cast<double>(DT), m.fischio -= std::floor(m.fischio);
            const float f = static_cast<float>(m.fischio * DUE_PI);
            fuori += quanto_soffio * (0.6f * std::sin(f) + 0.28f * std::sin(2 * f + 0.7f) + 0.12f * std::sin(3 * f)) * (0.03f + 0.10f * carico) * (0.25f + 0.75f * regime);
        }
        if (a.voce.aria) {                      // la ventola gira quasi al doppio dell'albero, e la lamiera delle alette la fa sentire
            m.pale += w / DUE_PI * 1.8 * 14 * static_cast<double>(DT), m.pale -= std::floor(m.pale);
            const float f = static_cast<float>(m.pale * DUE_PI);
            fuori += quanto_soffio * ((0.7f * std::sin(f) + 0.3f * std::sin(2 * f + 0.4f) + 0.8f * ruvido * batte) * 0.045f * regime * regime + ruvido * batte * 0.012f);
        }
        m.turbina = verso(m.turbina, static_cast<float>(a.turbina), 0.05f);
        if (m.turbina > 0.01f) {                // la turbina ha i suoi giri: sale di tono con la pressione, non con il motore
            m.sibilo += (2100 + 4300 * static_cast<double>(m.turbina)) * static_cast<double>(DT), m.sibilo -= std::floor(m.sibilo);
            fuori += quanto_soffio * std::sin(static_cast<float>(m.sibilo * DUE_PI)) * 0.035f * m.turbina * (0.3f + 0.7f * carico);
        }
        // la distribuzione: un ticchettio secco, che si sente solo piano
        const float tic = static_cast<float>(m.fase * n * 2) - std::floor(static_cast<float>(m.fase * n * 2));
        fuori += quanto_scarico * ruvido * std::exp(-tic * 26) * 0.020f;
        // da dentro lo scarico è lontano e la lamiera tiene i bassi
        m.cassa1 += (fuori - m.cassa1) * taglio_a(520), m.cassa2 += (m.cassa1 - m.cassa2) * taglio_a(1100);
        suono = fuori * (1 - m.dentro) + (1.25f * m.cassa2 + 0.10f * fuori) * m.dentro;
    }
    if (m.gomme > 0.004f) {                     // la gomma che striscia: due risonanze strette, che tremano
        m.vibra += 5.3 * static_cast<double>(DT), m.vibra -= std::floor(m.vibra);
        const float hz = (640 + 330 * m.gomme + 26 * static_cast<float>(std::sin(DUE_PI * m.vibra))) * m.altezza;
        m.stride += static_cast<double>(hz * DT), m.stride -= std::floor(m.stride);
        const float forza = caso() * 0.55f + 0.45f * (static_cast<float>(m.stride) * 2 - 1), r = 0.988f, c = 2 * r * std::cos(6.2831853f * hz * DT);
        const float y = forza * 0.030f + c * m.r1 - r * r * m.r2;
        m.r2 = m.r1, m.r1 = y;
        suono += vol_.gomme * y * m.gomme * (m.dentro > 0.5f ? 0.13f : 0.24f);
    }
    suono *= m.volume;
    const float l = std::clamp(m.lato, -1.0f, 1.0f) * 0.7f;
    sinistra += suono * std::sqrt(0.5f * (1 - l)) * 1.414f, destra += suono * std::sqrt(0.5f * (1 + l)) * 1.414f;
}

void Sintesi::suona(float* stereo, int coppie) {
    {
        const std::lock_guard<std::mutex> chiave(serratura_);
        q_ = arrivato_, vol_ = volumi_;
    }
    if (primo_) urti_ = q_.urti, rintocchi_ = q_.rintocchi, primo_ = false;
    if (q_.rintocchi > rintocchi_) campana_ = 0;
    rintocchi_ = q_.rintocchi;
    if (q_.urti > urti_) colpo_ = std::min(1.0f, 0.18f + 0.07f * static_cast<float>(q_.colpo)), botto_ = colpo_, ferro_ = colpo_, tonfo_ = 0;
    urti_ = q_.urti;
    const float v = static_cast<float>(q_.vento);
    for (int i = 0; i < coppie; ++i) {
        float s = 0, d = 0;
        for (std::size_t k = 0; k < 2; ++k) motore(motori_[k], q_.auto_[k], k ? vol_.rivale : vol_.motore, k ? vol_.rivale : vol_.soffio, s, d);
        const float r1 = caso(), r2 = caso();
        vento_ = verso(vento_, std::min(1.0f, v * v / 2600.0f), 0.1f), livello_folla_ = verso(livello_folla_, static_cast<float>(q_.folla), 0.35f), livello_mare_ = verso(livello_mare_, static_cast<float>(q_.mare), 0.5f);
        vento1_ += (r1 - vento1_) * taglio_a(240 + 700 * vento_), vento2_ += (r2 - vento2_) * taglio_a(240 + 700 * vento_);
        s += vento1_ * vento_ * 0.40f * vol_.vento, d += vento2_ * vento_ * 0.40f * vol_.vento;
        // la folla: voci, cioè rumore fra 350 e 1500 Hz che sale e scende per conto suo
        onda_ += 0.11 * static_cast<double>(DT), onda_ -= std::floor(onda_);
        const float o = static_cast<float>(onda_ * DUE_PI), respiro = 0.75f + 0.25f * std::sin(o * 3) * std::sin(o * 7 + 1);
        folla1_ += (r1 - folla1_) * taglio_a(1500), folla2_ += (folla1_ - folla2_) * taglio_a(1700), folla3_ += (folla2_ - folla3_) * taglio_a(350);
        const float urla = (folla2_ - folla3_) * livello_folla_ * livello_folla_ * respiro * 0.55f * vol_.folla;
        s += urla, d += urla * 0.8f + (r2 * 0.02f) * livello_folla_ * livello_folla_ * vol_.folla;
        // il mare sotto il piazzale: un'onda ogni nove secondi
        const float frangia = 0.35f + 0.65f * std::pow(0.5f + 0.5f * std::sin(o), 3.0f);
        mare1_ += (r1 - mare1_) * taglio_a(500 + 900 * frangia), mare2_ += (r2 - mare2_) * taglio_a(420 + 800 * frangia);
        s += mare1_ * livello_mare_ * frangia * 0.16f * vol_.mare, d += mare2_ * livello_mare_ * frangia * 0.16f * vol_.mare;
        if (botto_ > 1e-4f) {                   // l'urto: un tonfo che scende e la lamiera che si piega
            tonfo_ += static_cast<double>(DT) * (48 + 60 * static_cast<double>(botto_));
            const float b = std::sin(static_cast<float>(tonfo_ * DUE_PI)) * botto_ * 0.8f + r1 * ferro_ * ferro_ * 0.9f;
            s += b * vol_.urti, d += b * vol_.urti;
            botto_ *= 1 - DT / 0.16f, ferro_ *= 1 - DT / 0.07f;
        }
        if (campana_ < 1.8) {                   // il campanello del juke-box: quattro note che salgono, con l'armonica della barra di metallo
            static constexpr float NOTE[] = {783.99f, 987.77f, 1174.66f, 1567.98f};
            float c = 0;
            for (int k = 0; k < 4; ++k)
                if (const float q = static_cast<float>(campana_) - 0.085f * static_cast<float>(k); q > 0) {
                    const float w = q * NOTE[k] * static_cast<float>(DUE_PI);
                    c += (std::sin(w) + 0.32f * std::sin(w * 2.756f) * std::exp(-q * 9)) * std::exp(-q * (k == 3 ? 3.2f : 6.0f)) * std::min(1.0f, q * 400);
                }
            s += c * 0.075f * vol_.campanello, d += c * 0.075f * vol_.campanello, campana_ += static_cast<double>(DT);
        }
        // oltre metà corsa il fonico abbassa piano: due motori aperti restano forti senza squadrarsi. La tangente ferma solo i colpi secchi
        if (!vol_.stereo) s = d = 0.5f * (s + d);
        const float g = static_cast<float>(VOLUME) * vol_.generale * 1.05f, ora = std::max(std::abs(s), std::abs(d)) * g;
        livello_ = verso(livello_, ora, ora > livello_ ? 0.004f : 0.35f);
        const float mano = livello_ > 0.5f ? (0.5f + 0.35f * (livello_ - 0.5f)) / livello_ : 1.0f;
        stereo[2 * i] = std::tanh(s * g * mano), stereo[2 * i + 1] = std::tanh(d * g * mano);
    }
}

void scrivi_wav(const std::string& percorso, const std::vector<float>& v) {
    std::ofstream f(percorso, std::ios::binary);
    const auto quattro = [&](std::uint32_t n) { for (int i = 0; i < 4; ++i) f.put(static_cast<char>(n >> (8 * i) & 255)); };
    const auto due = [&](std::uint32_t n) { f.put(static_cast<char>(n & 255)), f.put(static_cast<char>(n >> 8 & 255)); };
    const auto dati = static_cast<std::uint32_t>(v.size() * 2);
    f << "RIFF", quattro(36 + dati), f << "WAVEfmt ", quattro(16), due(1), due(2), quattro(Sintesi::CAMPIONI), quattro(Sintesi::CAMPIONI * 4), due(4), due(16), f << "data", quattro(dati);
    for (const float x : v) due(static_cast<std::uint32_t>(static_cast<std::int32_t>(std::lround(std::clamp(x, -1.0f, 1.0f) * 32767))) & 0xFFFFu);
    if (!f.flush()) throw std::runtime_error("non riesco a scrivere " + percorso);
}

}  // namespace octane
