#include "gara.hpp"
#include "impostazioni.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "grafica/rumore.hpp"
#include "nucleo/collaudo.hpp"

namespace octane {

namespace {
constexpr double GIALLA = 0.5;                  // s fra una lampada e l'altra, come nell'albero del 1963
constexpr double FA_DA_SOLO = 0.22;             // s dal verde: in Turismo, con il gas premuto, la frizione si lascia da sola

// Un caso con media zero e scarto uno, più o meno a campana
double campana(std::uint32_t seme, std::uint32_t k) {
    double s = 0;
    for (std::uint32_t i = 0; i < 6; ++i) s += static_cast<double>(sorte(seme * 31 + 7, k * 16 + i));
    return (s - 3.0) * 1.414;
}
float linea_di(const Mezzo& m) { return Pista::PARTENZA - static_cast<float>(m.veicolo->braccio_ant()); }   // il baricentro, quando la ruota davanti sta sulla fotocellula
}  // namespace

double regime_ideale(const Scheda& s) {
    if (s.trasmissione.tipo == TipoCambio::automatico) return 0;
    double migliore = 0, meno = 1e9;
    const auto prova = [&](double q) {
        const double w = std::clamp(q * s.motore.omega_coppia, 1.6 * s.motore.omega_minimo, 0.95 * s.motore.omega_potenza);
        Veicolo v(s);
        Pilota p(Aiuti::turismo());
        p.regime_partenza(w);
        for (int i = 0; i < 200; ++i) {
            Comandi c;
            c.freno = c.frizione = 1, c.gas = std::clamp((w - v.stato().omega_motore) * 0.02 + 0.08, 0.0, 1.0);
            v.passo(c);
        }
        ComandiGiocatore g;
        g.gas = 1;
        double t = 0;
        for (; v.stato().x < 60 && t < std::min(meno + 0.1, 12.0); t += PASSO) v.passo(p.traduci(g, v, PASSO));
        if (v.stato().x < 60) return 1e9;
        t -= (v.stato().x - 60) / std::max(1.0, v.stato().u);
        if (t < meno) meno = t, migliore = w;
        return t;
    };
    double q = 0.8, minimo = 1e9;                             // prima a passi larghi, poi intorno al migliore
    for (const double k : {0.8, 0.55, 1.05, 1.3}) if (const double t = prova(k); t < minimo) minimo = t, q = k;
    prova(q - 0.1), prova(q + 0.1);
    return migliore;
}

Gara::Gara(const Allestimento& mia, const std::optional<Allestimento>& sua, const Mano& mano, std::uint32_t seme)
    : guida_(mia, "pista", sua, 30.0f, 0.0, 0.0f), mano_(mano), c_e_rivale_(sua.has_value()) {
    guida_.dirige(this), guida_.inquadra(Inquadratura::fianco);
    regime_mio_ = regime_ideale(mia.scheda);
    const auto schiera = [](Mezzo& m, double regime) { m.colloca(linea_di(m), 0.0), m.in_linea = true, m.regime_linea = regime; };
    schiera(guida_.mia(), regime_mio_);
    if (sua) {
        regime_suo_ = regime_ideale(sua->scheda) * mano.giri * (1 + 0.04 * campana(seme, 1));
        schiera(*guida_.sua(), regime_suo_);
        guida_.sua()->pilota.aiuti().trazione = std::clamp(mano.piede, 0.0, 1.0);
    }
    inizio_albero_ = 3.0 + 0.9 * static_cast<double>(sorte(seme, 2));     // chi dà il via non è un orologio
    verde_ = inizio_albero_ + 5 * GIALLA;
    stacco_suo_ = verde_ + mano.stacco + mano.incerto * campana(seme, 3);
    guida_.avanza(0, {});
    semaforo();
}

void Gara::lascia(Mezzo& m, double regime) {
    if (!m.in_linea) return;
    m.in_linea = false;
    m.pilota.regime_partenza(regime);
}

void Gara::prima(ComandiGiocatore& miei, ComandiGiocatore& suoi) {
    Mezzo& io = guida_.mia();
    const bool turismo = guida_.aiuti() == 0;
    io.regime_linea = turismo ? regime_mio_ : 0;              // negli altri livelli il gas è vero: i giri li tiene il piede
    if (io.in_linea && (molla_ || (turismo && miei.gas > 0.3 && t_ >= verde_ + FA_DA_SOLO)))
        lascia(io, turismo ? regime_mio_ : std::max(1.2 * io.veicolo->scheda().motore.omega_minimo, io.veicolo->stato().omega_motore));
    molla_ = false;
    const auto frena = [](const Mezzo& m, ComandiGiocatore& c) {
        c = m.pilota_automatico(0);
        c.gas = 0, c.freno = m.veicolo->stato().u > 1.0 ? 0.55 : 1.0, c.cambio = 0;
    };
    if (biglietti_[0].tempo() > 0 || biglietti_[0].invasa) frena(io, miei);   // dopo il traguardo l'auto si ferma da sola
    else if (turismo && std::abs(miei.sterzo) < 0.05) miei.sterzo = io.pilota_automatico(60).sterzo;
    if (Mezzo* lui = guida_.sua()) {
        if (biglietti_[1].tempo() > 0 || biglietti_[1].invasa) { frena(*lui, suoi); return; }
        suoi = lui->pilota_automatico(200);
        suoi.gas = t_ > 1.2 ? 1.0 : 0.0, suoi.freno = 0;
        if (t_ >= stacco_suo_) lascia(*lui, regime_suo_);
    }
}

void Gara::cronometra(std::size_t k, const Mezzo& m, double da) {
    Biglietto& b = biglietti_[k];
    const double x = m.veicolo->stato().x, u = m.veicolo->stato().u;
    const auto passa = [&](double dove) { return da < dove && x >= dove; };
    const auto quando = [&](double dove) { return t_ - PASSO * (x - dove) / std::max(1e-9, x - da); };
    if (!b.partita && passa(AVVIO_FOTOCELLULA)) b.partita = true, b.reazione = quando(AVVIO_FOTOCELLULA) - verde_, b.rossa = b.reazione < 0;
    for (std::size_t i = 0; i < FOTOCELLULE.size(); ++i) {
        const double dove = AVVIO_FOTOCELLULA + FOTOCELLULE[i];
        if (!passa(dove)) continue;
        b.parziali[i] = quando(dove) - (verde_ + b.reazione);
        if (i == 2) b.v_ottavo = u * 3.6;
        if (i == 4) b.v_quarto = u * 3.6, b.al_traguardo = quando(dove);
    }
    const float mezza = 0.5f * static_cast<float>(m.veicolo->scheda().telaio.larghezza);
    if (b.tempo() == 0 && std::abs(m.posto.d) < mezza - 0.05f) b.invasa = true;
}

void Gara::dopo() {
    t_ += PASSO;
    const std::array<const Mezzo*, 2> chi{&guida_.mia(), guida_.sua()};
    for (std::size_t k = 0; k < 2; ++k)
        if (chi[k]) cronometra(k, *chi[k], x_[k]), x_[k] = chi[k]->veicolo->stato().x;
    semaforo();
    if (fase_ == Fase::in_linea && t_ >= inizio_albero_) fase_ = Fase::albero;
    if (fase_ == Fase::albero && t_ >= verde_) fase_ = Fase::corsa;
    const auto chiuso = [&](std::size_t k) { return !chi[k] || biglietti_[k].tempo() > 0 || biglietti_[k].invasa || t_ > verde_ + 45 || !chi[k]->veicolo->stato().acceso; };
    if (fase_ == Fase::corsa && chiuso(0) && (chiuso(1) || t_ > fine_ + 12)) fase_ = Fase::frenata, fine_ = t_;
    if (fase_ == Fase::corsa && !chiuso(0)) fine_ = t_;       // chi arriva primo aspetta l'altro, ma non per sempre
    if (fase_ == Fase::frenata && (t_ > fine_ + 5 || (t_ > fine_ + 1.5 && chi[0]->veicolo->stato().u < 0.5))) fase_ = Fase::finita;
}

void Gara::semaforo() {
    Luogo::Segnali s;
    for (std::size_t k = 0; k < 2; ++k) {
        if (k == 1 && !c_e_rivale_) continue;
        const Biglietto& b = biglietti_[k];
        unsigned l = 0;
        const auto accendi = [&](int quale) { l |= 1u << quale; };
        const double arriva = k == 0 ? 0.5 : 0.9;             // prima una coppia bianca, poi l'altra: l'auto è in posizione
        if (t_ > arriva && !b.partita) accendi(Pista::quasi);
        if (t_ > arriva + 0.6 && !b.partita) accendi(Pista::in_posizione);
        if (b.rossa) accendi(Pista::rossa);
        else if (t_ >= verde_) accendi(Pista::verde);
        else if (t_ >= inizio_albero_) accendi(Pista::gialla_1 - std::min(4, static_cast<int>((t_ - inizio_albero_) / GIALLA)));
        s.lampade[k] = l;
    }
    const double dal_verde = t_ - verde_;
    s.folla = static_cast<float>(dal_verde < -2.5 ? 0.15 : dal_verde < 0 ? 0.45 : fase_ == Fase::frenata ? 1.0 : 0.8);
    folla_ = static_cast<double>(s.folla);
    guida_.luogo().segnali(s);
}

void Gara::avanza(double dt, const ComandiGiocatore& g, bool molla) {
    if (finita()) return;
    molla_ = molla_ || molla;
    guida_.annuncia(messaggio());
    guida_.avanza(dt, g);
}

bool Gara::vinta() const {
    const Biglietto &io = biglietti_[0], &lui = biglietti_[1];
    if (!c_e_rivale_) return io.valida();
    if (io.rossa && lui.rossa) return io.reazione > lui.reazione && !io.invasa;   // con due rosse perde chi è partito prima
    if (!io.valida()) return false;
    return !lui.valida() || io.al_traguardo < lui.al_traguardo;
}

std::string Gara::messaggio() const {
    const Biglietto& b = biglietti_[0];
    char s[96];
    if (b.rossa && t_ < verde_ + 4) return "ROSSA: PARTITO TROPPO PRESTO";
    if (b.invasa) return "FUORI DALLA CORSIA";
    if (b.tempo() > 0) {
        std::snprintf(s, sizeof s, "%.2f S A %.0f KM/H", b.tempo(), b.v_quarto);
        for (char& c : s) if (c == '.') c = ',';
        return s;
    }
    if (guida_.veicolo().stato().liquidi.benzina <= 0) return "SENZA BENZINA";
    if (fase_ == Fase::in_linea || fase_ == Fase::albero) return guida_.aiuti() == 0 ? "TIENI IL GAS: COL VERDE PARTE DA SOLO" : guida_.legenda().testo("TIENI I GIRI COL GAS, {partenza} PER PARTIRE");
    if (fase_ == Fase::corsa && !b.partita) return "VERDE: VIA!";
    if (b.partita && t_ < verde_ + b.reazione + 2.5) {
        std::snprintf(s, sizeof s, "REAZIONE %.3f S", b.reazione);
        for (char& c : s) if (c == '.') c = ',';
        return s;
    }
    return {};
}

// ---------------------------------------------------------------- le fasce

void Gara::disegna(Tela& t, const std::string& nome) {
    guida_.disegna_scena(t);
    const Carattere &piccolo = guida_.piccolo(), &doppio = guida_.doppio(), &grande = guida_.grande();
    const Mezzo& io = guida_.mia();
    const Mezzo* lui = guida_.sua();
    const auto virgola = [](std::string s) { std::replace(s.begin(), s.end(), '.', ','); return s; };
    const auto& pista = static_cast<const Pista&>(guida_.luogo());
    if (guida_.inquadratura() == Inquadratura::abitacolo) return;                 // dal posto di guida bastano l'albero vero e gli strumenti
    if (guida_.inquadratura() == Inquadratura::fianco && t_ < verde_ + 1.6) {     // di fianco l'albero si vede di taglio: eccolo di fronte
        const int x = LARGHEZZA_TELA / 2, y = FASCIA_ALTA + 8, w = 128, h = 172;
        t.rettangolo_pieno(x - w / 2, y, w, h, tinta::INCHIOSTRO), t.cornice(x - w / 2, y, w, h, tinta::FUMO), t.linea_orizzontale(x - w / 2, x + w / 2 - 1, y, tinta::TURCHESE);
        pista.albero_di_fronte(t, x, y + h - 6, 48);
        if (lui) piccolo.disegna(t, x - w / 2 + 6, y + 8, "LUI", tinta::SABBIA);
        piccolo.disegna(t, x + w / 2 - 6, y + 8, "TU", tinta::TURCHESE, Allinea::destra);
    }
    // sopra: due barre, come in gioco/
    constexpr int W = LARGHEZZA_TELA;
    t.rettangolo_pieno(0, 0, W, FASCIA_ALTA, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, FASCIA_ALTA - 1, tinta::NOTTE);
    doppio.disegna(t, 18, 11, "TU", tinta::TURCHESE);
    const int x0 = 74, x1 = lui ? 700 : 880;
    const auto barra = [&](int y, double x, std::uint8_t c) {
        t.rettangolo_pieno(x0, y, x1 - x0, 8, tinta::NOTTE), t.rettangolo_pieno(x0, y, static_cast<int>((x1 - x0) * std::clamp(x / QUARTO_MIGLIO, 0.0, 1.0)), 8, c);
        for (const double f : FOTOCELLULE) { const int q = x0 + static_cast<int>((x1 - x0) * f / QUARTO_MIGLIO); t.linea_verticale(q - 1, y, y + 7, tinta::GRIGIO); }
    };
    barra(lui ? 8 : 14, x_[0], tinta::TURCHESE);
    if (lui) {
        barra(20, x_[1], tinta::SABBIA);
        char s[32];
        std::snprintf(s, sizeof s, std::abs(guida_.distacco()) < 0.5f ? "PARI" : "%+.0f M", static_cast<double>(guida_.distacco()));
        doppio.disegna(t, W - 18, 11, s, std::abs(guida_.distacco()) < 0.5f ? tinta::AVORIO : guida_.distacco() > 0 ? tinta::ARANCIO : tinta::TURCHESE, Allinea::destra), doppio.disegna(t, 716, 11, nome, tinta::SABBIA);
    }
    // sotto: gli strumenti di sempre, ma il tempo è quello della pista
    const auto l = guida_.lettura();
    const int y = FASCIA_BASSA;
    char s[96];
    t.rettangolo_pieno(0, y, W, ALTEZZA_TELA - y, tinta::INCHIOSTRO), t.rettangolo_pieno(0, y, W, 3, tinta::TURCHESE);
    const bool miglia = impostazioni().si(V::unita);
    std::snprintf(s, sizeof s, "%03.0f", l.mph * (miglia ? 1.0 : 1.609344));
    doppio.disegna(t, grande.disegna(t, 18, y + 14, s, tinta::AVORIO) + 4, y + 28, miglia ? "MPH" : "KM/H", tinta::GRIGIO);
    std::snprintf(s, sizeof s, "%s%d", l.automatico ? "A" : "M", l.marcia);
    grande.disegna(t, 206, y + 14, s, tinta::SABBIA);
    std::snprintf(s, sizeof s, "%04.0f GIRI", l.giri);
    doppio.disegna(t, 294, y + 14, s, tinta::AVORIO);
    const double fondo = std::ceil((l.rosso + 900) / 1000) * 1000, giusto = regime_mio_ * 30 / PI;
    for (int i = 0; i < 58; ++i) {
        const double g = (i + 0.5) / 58 * fondo;
        const bool acceso = g <= l.giri;
        t.rettangolo_pieno(294 + i * 7, y + 36, 5, 10, g > l.rosso ? (acceso ? tinta::ROSSO : tinta::VINO) : g > l.rosso - 900 ? (acceso ? tinta::SABBIA : tinta::BOTTIGLIA) : acceso ? tinta::TURCHESE : tinta::BOTTIGLIA);
        if (io.in_linea && giusto > 0 && std::abs(g - giusto) < 0.07 * giusto) t.rettangolo_pieno(294 + i * 7, y + 48, 5, 3, tinta::VERDE);   // qui la frizione rende di più
    }
    const Biglietto& b = biglietti_[0];
    const double corre = b.tempo() > 0 ? b.tempo() : b.partita ? t_ - verde_ - b.reazione : 0.0;
    std::snprintf(s, sizeof s, "%.2f", corre);
    grande.disegna(t, W - 18, y + 14, virgola(s), b.rossa || b.invasa ? tinta::ARANCIO : tinta::AVORIO, Allinea::destra);
    piccolo.disegna(t, 722, y + 14, "SECONDI", tinta::GRIGIO);
    std::snprintf(s, sizeof s, "%.0f M", std::clamp(x_[0], 0.0, QUARTO_MIGLIO));
    doppio.disegna(t, 722, y + 28, s, tinta::TURCHESE);
    const auto pedale = [&](int x, const char* n, double f, std::uint8_t col) {
        piccolo.disegna(t, x, y + 60, n, tinta::GRIGIO);
        t.rettangolo_pieno(x + 38, y + 59, 52, 8, tinta::NOTTE), t.rettangolo_pieno(x + 38, y + 59, static_cast<int>(52 * std::clamp(f, 0.0, 1.0)), 8, col);
    };
    if (impostazioni().si(V::pedali)) pedale(18, "GAS", io.ultimi.gas, tinta::TURCHESE), pedale(120, "FRENO", io.ultimi.freno, tinta::ROSSO);
    if (const std::string m = messaggio(); !m.empty()) doppio.disegna(t, 294, y + 56, m, b.rossa || b.invasa ? tinta::ROSSO : tinta::SABBIA);
    for (int i = 0; i < 5; ++i) {                             // i parziali, man mano che le fotocellule scattano
        static constexpr const char* NOMI[] = {"60 FT", "330", "1/8 MI", "1000", "1/4 MI"};
        const auto k = static_cast<std::size_t>(i);
        if (b.parziali[k] <= 0) continue;
        std::snprintf(s, sizeof s, "%s %.2f", NOMI[i], b.parziali[k]);
        piccolo.disegna(t, 722 + (i % 3) * 74, y + 58 + (i / 3) * 11, virgola(s), tinta::GRIGIO);
    }
    if (impostazioni().si(V::tasti)) guida_.legenda().riga(t, W / 2, y + 86, std::string("{gas} GAS   {freno} FRENO   {partenza} PARTENZA   {marcia_giu}{marcia_su} MARCIA   {vista} VISTA   {aiuti} AIUTI: ") + guida_.nome_aiuti() + "   {pausa} PAUSA", tinta::GRIGIO);
}

}  // namespace octane
