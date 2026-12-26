#include "nucleo/aiuti.hpp"

#include <algorithm>
#include <cmath>

namespace octane {

namespace {
constexpr double RILASCIO = 1.0;       // s senza pedali prima di allungare la marcia: prima di una curva serve quella che c'è
constexpr double SCALATA = 0.65;       // quota del regime di cambiata a cui guarda chi scala in frenata
constexpr double IN_CURVA = 0.40, CODA_PARTE = 1.20;   // quote della deriva di picco: le scalate si finiscono prima di girare
constexpr double CORREGGE = 0.22, CODA_PERSA = 1.2;      // quanto controsterza se l'auto ruota troppo, e da quale quota della deriva di picco pensa solo alla coda
constexpr double CORREGGE_SEMIASSI = 0.50, CODA_SEMIASSI = 0.6;   // con i semiassi oscillanti la coda che parte si solleva e tiene ancora meno: va presa prima
constexpr double DOPPIETTA = 60.0;     // rad/s che mancano al motore per aprire tutto il gas in scalata
constexpr double GAS_A_FONDO = 0.90;   // oltre, il pedale preme lo scatto in basso dell'automatico
}

double omega_cambiata(const Veicolo& v, int marcia) {
    const Motore& m = v.motore();
    const double limite = 0.97 * m.dati().omega_massimo;
    const double r0 = v.rapporto(marcia), r1 = v.rapporto(marcia + 1);
    if (r1 >= r0) return 1e9;   // ultima marcia
    for (double w = 0.75 * m.omega_potenza(); w < limite; w += 1.0)
        if (m.coppia_piena(w) * r0 < m.coppia_piena(w * r1 / r0) * r1) return w;
    return limite;
}

double Pilota::sterza(const ComandiGiocatore& g, const Veicolo& auto_, const Fondo& strada) const {
    const Scheda& s = auto_.scheda();
    const StatoVeicolo& st = auto_.stato();
    const double diretto = g.sterzo * s.sterzo.angolo_massimo;
    if (a_.sterzo <= 0.0 || st.u < 1.0) return diretto;
    // Il volante chiede una curva, non un angolo: la più stretta che le gomme reggono a questa velocità
    const double u = std::max(st.u, 3.0), passo = s.telaio.passo;
    const double stretta = std::tan(s.sterzo.angolo_massimo) / passo;
    const double curva = g.sterzo * std::min(stretta, 0.94 * s.gomme.aderenza * s.gomme.laterale * 0.5 * (strada.aderenza[AS] + strada.aderenza[AD]) * GRAVITA / (u * u));
    double d = std::atan(curva * passo) + 0.10 * s.gomme.deriva_picco * g.sterzo;
    // Se l'auto ruota più di quanto si chiede, il pilota controsterza
    const bool semiassi = s.post.semiasse > 0.0;
    d += (semiassi ? CORREGGE_SEMIASSI : CORREGGE) * (curva * u - st.r);
    // Mai oltre l'angolo in cui l'avantreno rende di più
    const double direzione = std::atan2(st.v + auto_.braccio_ant() * st.r, u), utile = 0.95 * std::atan(s.gomme.deriva_picco);
    d = std::clamp(d, direzione - utile, direzione + utile);
    // Se la coda è già partita, oltre l'angolo in cui le gomme dietro rendono di più, conta solo riprenderla: ruote verso dove va l'auto
    const double coda = std::atan2(st.v - auto_.braccio_post() * st.r, u);
    const double persa = std::clamp((std::abs(coda) / std::atan(s.gomme.deriva_picco) - (semiassi ? CODA_SEMIASSI : CODA_PERSA)) / 0.5, 0.0, 1.0);
    d += persa * (std::clamp(direzione - CORREGGE * st.r, -s.sterzo.angolo_massimo, s.sterzo.angolo_massimo) - d);
    const double peso = a_.sterzo * std::clamp((st.u - 1.0) / 3.0, 0.0, 1.0);
    return diretto * (1.0 - peso) + d * peso;
}

double Pilota::frizione(double gas, const Veicolo& auto_) const {
    const StatoVeicolo& st = auto_.stato();
    const DatiMotore& m = auto_.scheda().motore;
    const double disco = auto_.omega_motrici() * auto_.rapporto(st.marcia);
    const double partenza = omega_partenza_ > 0.0 ? omega_partenza_ : m.omega_minimo + gas * (0.75 * m.omega_coppia + 60.0 - m.omega_minimo);
    if (disco > std::max(1.15 * m.omega_minimo, 0.92 * partenza)) return 0.0;
    if (gas < 0.03) return disco > 1.15 * m.omega_minimo ? 0.0 : 1.0;
    // Lascia salire il pedale quel tanto che tiene il motore al regime scelto
    return 1.0 - std::clamp((st.omega_motore - 0.80 * partenza) / (0.30 * partenza), 0.0, 1.0);
}

int Pilota::marcia(const ComandiGiocatore& g, const Veicolo& auto_, double dt) {
    const Scheda& s = auto_.scheda();
    const StatoVeicolo& st = auto_.stato();
    const int ultima = static_cast<int>(s.trasmissione.rapporti.size());
    const bool frena = g.freno > 0.02;
    rilascio_ = frena || g.gas > 0.05 ? 0.0 : rilascio_ + dt;
    if (g.cambio != 0) {
        marcia_ = std::clamp(marcia_ + g.cambio, -1, ultima);
        attesa_ = 1.5;   // la scelta del giocatore vale più dell'automatismo
        return marcia_;
    }
    attesa_ = std::max(0.0, attesa_ - dt);
    const bool automatica = a_.cambio_automatico || s.trasmissione.tipo == TipoCambio::automatico;
    if (!automatica || marcia_ < 1 || attesa_ > 0.0 || st.cambiata > 0.0) return marcia_;
    if (cambiate_.empty())
        for (int i = 1; i < ultima; ++i)
            cambiate_.push_back(s.trasmissione.cambiate.empty() ? omega_cambiata(auto_, i) : s.trasmissione.cambiate[i - 1]);
    // Il regime si legge dalla velocità dell'auto: una pattinata non fa cambiare
    const double w = std::max(0.0, st.u) / s.gomme.raggio;
    const double carico = 0.42 + 0.58 * std::clamp(g.gas, 0.0, 1.0);
    // Chi ha la leva in mano non sale di marcia frenando, né appena alza il piede; e frenando scala prima, per uscire dalla curva già in tiro
    double sale = carico, scende = carico;
    if (s.trasmissione.tipo == TipoCambio::manuale) {
        // Quanto lavorano già di lato le gomme dietro: 1 dove rendono di più. Lì il freno motore porta via la coda
        const double coda = std::max(std::abs(st.ruote[PS].gomma.deriva), std::abs(st.ruote[PD].gomma.deriva)) / s.gomme.deriva_picco;
        if (coda < CODA_PARTE && (frena || (rilascio_ > 0.0 && rilascio_ < RILASCIO))) sale = 1.0;   // solo per non andare fuori giri
        if (coda < IN_CURVA && frena) scende = std::max(carico, SCALATA);
    }
    // Certi automatici si muovono in seconda, e la prima la danno solo con il pedale a fondo
    const int bassa = s.trasmissione.tipo == TipoCambio::automatico && g.gas < GAS_A_FONDO ? std::min(s.trasmissione.parte_in, ultima) : 1;
    if (marcia_ < bassa) {
        marcia_ = bassa;
        attesa_ = 0.35;
    } else if (marcia_ < ultima && w * auto_.rapporto(marcia_) > cambiate_[marcia_ - 1] * sale) {
        ++marcia_;
        attesa_ = 0.35;
    } else if (marcia_ > bassa && w * auto_.rapporto(marcia_ - 1) < cambiate_[marcia_ - 2] * scende * 0.80) {
        --marcia_;
        attesa_ = 0.35;
    }
    return marcia_;
}

// Il pilota attento sente quanto peso ha sulle ruote motrici e dà la coppia che possono scaricare. Se slittano un poco
// di più o di meno del previsto corregge la stima, senza chiudere e riaprire.
double Pilota::gas_utile(const Veicolo& auto_, double dt, const Fondo& strada) {
    const Scheda& s = auto_.scheda();
    const StatoVeicolo& st = auto_.stato();
    const double tot = std::abs(auto_.rapporto(st.marcia));
    if (tot == 0.0) return 1.0;
    double presa = 0.0, impegno = 0.0;
    for (const int asse : {AS, PS}) {
        if (!auto_.motrice(asse)) continue;
        double debole = 1e9;
        for (const int i : {asse, asse + 1}) {
            const StatoRuota& r = st.ruote[i];
            // Con il differenziale libero comanda la ruota più scarica
            const double di_lato = std::min(0.95, std::abs(r.fy) / std::max(1.0, r.carico * s.gomme.aderenza * s.gomme.laterale * strada.aderenza[i]));
            const double tiene = aderenza(s.gomme, r.carico, strada.aderenza[i], r.gomma.temperatura) * r.carico * std::sqrt(1.0 - di_lato * di_lato);
            debole = std::min(debole, tiene);
            impegno = std::max(impegno, r.impegno);
        }
        presa += debole;
    }
    fiducia_gas_ = std::clamp(fiducia_gas_ + dt * 1.5 * std::clamp(0.92 - impegno, -1.0, 0.4), 0.25, 1.15);
    double coppia = 2.0 * presa * s.gomme.raggio * fiducia_gas_ / (tot * s.trasmissione.rendimento);
    if (s.trasmissione.tipo == TipoCambio::automatico) {   // il convertitore moltiplica
        const double sr = std::clamp(auto_.omega_motrici() * tot / std::max(1.0, st.omega_motore), 0.0, 1.0);
        coppia /= std::max(1.0, s.trasmissione.moltiplicazione + (1.0 - s.trasmissione.moltiplicazione) * sr / 0.88);
    }
    // Se le ruote slittano davvero la coppia chiesta scende in proporzione, così il motore non prende giri a vuoto
    coppia *= std::clamp(1.0 - 0.35 * (impegno - 1.0), 0.0, 1.0);
    return auto_.motore().farfalla_per(st.omega_motore, coppia, auto_.resa_soffio());
}

// Con i freni la ripartizione è fissa: il pedale utile è quello che porta al limite il primo dei due assi
double Pilota::freno_utile(const Veicolo& auto_, double dt, const Fondo& strada) {
    const Scheda& s = auto_.scheda();
    const StatoVeicolo& st = auto_.stato();
    if (st.u < 2.0) return 1.0;
    double pedale = 1.0, impegno = 0.0;
    for (int i = 0; i < 4; ++i) {
        const StatoRuota& r = st.ruote[i];
        const bool dav = i == AS || i == AD;
        const double quota = dav ? s.freni.ripartizione : 1.0 - s.freni.ripartizione;
        const double forza = s.freni.decelerazione * auto_.massa() * GRAVITA * quota / 2.0 * resa_freno(dav ? s.freni.ant : s.freni.post, r.freno);
        const double di_lato = std::min(0.95, std::abs(r.fy) / std::max(1.0, r.carico * s.gomme.aderenza * s.gomme.laterale * strada.aderenza[i]));
        const double tiene = aderenza(s.gomme, r.carico, strada.aderenza[i], r.gomma.temperatura) * r.carico * std::sqrt(1.0 - di_lato * di_lato);
        pedale = std::min(pedale, tiene / forza);
        if (r.gomma.scorrimento < 0.0) impegno = std::max(impegno, r.impegno);
    }
    fiducia_freno_ = std::clamp(fiducia_freno_ + dt * 3.0 * std::clamp(1.0 - impegno, -1.5, 0.5), 0.15, 1.30);
    return std::clamp(pedale * fiducia_freno_ * std::clamp(1.0 - 0.5 * (impegno - 1.15), 0.1, 1.0), 0.0, 1.0);
}

Comandi Pilota::traduci(const ComandiGiocatore& g, const Veicolo& auto_, double dt, const Fondo& strada) {
    const StatoVeicolo& st = auto_.stato();
    Comandi c;
    c.sterzo = sterza(g, auto_, strada);
    c.freno_a_mano = g.freno_a_mano;
    c.integrale = g.integrale;
    c.ridotte = g.ridotte;
    c.marcia = marcia(g, auto_, dt);

    c.gas = std::min(g.gas, 1.0 - a_.trazione * (1.0 - gas_utile(auto_, dt, strada)));
    c.freno = std::min(g.freno, 1.0 - a_.frenata * (1.0 - freno_utile(auto_, dt, strada)));

    const bool manuale = auto_.scheda().trasmissione.tipo == TipoCambio::manuale;
    c.frizione = g.frizione;
    if (manuale && a_.frizione_automatica) {
        c.frizione = std::max(g.frizione, frizione(g.gas, auto_));
        // Fra una marcia e l'altra si alza il piede. Scalando invece si fa la doppietta: un colpo di gas porta il motore
        // ai giri che troverà, se no la frizione li chiede alle ruote e in curva la coda parte
        if (st.cambiata > 0.0) c.gas = std::clamp((std::min(auto_.omega_motrici() * auto_.rapporto(st.marcia), auto_.scheda().motore.omega_massimo) - st.omega_motore) / DOPPIETTA, 0.0, 1.0);
        c.avviamento = !st.acceso;
    }
    return c;
}

}  // namespace octane
