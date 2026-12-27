#include "gara_passo.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "grafica/rumore.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
constexpr double FA_DA_SOLO = 0.22;             // s dal via: in Turismo, con il gas premuto, la frizione si lascia da sola
constexpr double TIRARLA_SU = 2.4;              // s: il tempo di cadere, e quello del carro attrezzi
double campana(std::uint32_t seme, std::uint32_t k) {
    double s = 0;
    for (std::uint32_t i = 0; i < 6; ++i) s += static_cast<double>(sorte(seme * 31 + 7, k * 16 + i));
    return (s - 3.0) * 1.414;
}
float muso(const Mezzo& m) { return static_cast<float>(m.veicolo->braccio_ant()) + 0.8f; }
}  // namespace

GaraPasso::GaraPasso(const Allestimento& mia, const std::optional<Allestimento>& sua, double curve, const Mano& mano, int codice, bool salita, std::uint32_t seme)
    : guida_(mia, codice == COLLINA ? std::string(octane::Collina::NOME) : codice >= ALTO ? PassoAlto::nome_di(codice - ALTO, salita) : codice >= ACQUEDOTTO ? Acquedotto::nome_di(codice - ACQUEDOTTO) : Passo::nome_di(codice, salita), sua, 60.0f, 0.0, 0.0f), mano_(mano), c_e_rivale_(sua.has_value()) {
    guida_.dirige(this), guida_.inquadra(Inquadratura::inseguimento);
    regime_mio_ = regime_ideale(mia.scheda);
    const auto& g = giornata();
    const auto schiera = [&](std::size_t k, Mezzo& m, double regime) { m.colloca(g.partenza - muso(m), 0.0), m.in_linea = true, m.regime_linea = regime, s_[k] = g.partenza, minima_[k] = 1e9; };
    schiera(0, guida_.mia(), regime_mio_);
    if (sua) {
        regime_suo_ = regime_ideale(sua->scheda) * mano.giri * (1 + 0.04 * campana(seme, 1));
        schiera(1, *guida_.sua(), regime_suo_);
        guida_.sua()->pilota.aiuti().trazione = std::clamp(0.5 + 0.5 * mano.piede, 0.0, 1.0);
        lui_.emplace(*guida_.sua(), g, curve, guida_.luogo().ripresa().corsia_sua, seme | 1u);
    }
    braccia_ = 2.2 + 0.8 * static_cast<double>(sorte(seme, 2)), via_ = braccia_ + 1.1 + 1.3 * static_cast<double>(sorte(seme, 4));   // chi dà il via non è un orologio
    stacco_suo_ = via_ + mano.stacco + 0.08 + mano.incerto * campana(seme, 3);
    guida_.avanza(0, {});
}

ComandiGiocatore GaraPasso::da_sola(double curve) {
    if (!io_) io_.emplace(guida_.mia(), giornata(), curve, guida_.luogo().ripresa().corsia_mia);
    return io_->guida(guida_.mia(), guida_.sua(), 1.0 / 60);
}

void GaraPasso::soccorso() {
    if (fase_ != Fase::corsa || giu_[0] > 0 || !fogli_[0].partito) return;
    giu_[0] = 1e-9, ++fogli_[0].soccorsi;
    annota("ARRIVA IL CARRO ATTREZZI");
}

void GaraPasso::prima(ComandiGiocatore& miei, ComandiGiocatore& suoi) {
    Mezzo& io = guida_.mia();
    const bool turismo = guida_.aiuti() == 0;
    io.regime_linea = turismo ? regime_mio_ : 0;
    if (io.in_linea && (molla_ || (turismo && miei.gas > 0.3 && t_ >= via_ + FA_DA_SOLO)))
        io.in_linea = false, io.pilota.regime_partenza(turismo ? regime_mio_ : std::max(1.2 * io.veicolo->scheda().motore.omega_minimo, io.veicolo->stato().omega_motore));
    molla_ = false;
    const auto frena = [](const Mezzo& m, ComandiGiocatore& c) { c = m.pilota_automatico(0), c.gas = 0, c.freno = m.veicolo->stato().u > 1.0 ? 0.5 : 1.0, c.cambio = 0; };
    const auto fermo = [](ComandiGiocatore& c) { c = {}, c.freno = 1; };
    if (giu_[0] > 0) fermo(miei);
    else if (fogli_[0].arrivo > 0) frena(io, miei);
    if (Mezzo* lui = guida_.sua()) {
        if (giu_[1] > 0) fermo(suoi);
        else if (fogli_[1].arrivo > 0) frena(*lui, suoi);
        else suoi = lui_->guida(*lui, &io);
        if (lui->in_linea) suoi.gas = t_ > 1.2 ? 1.0 : 0.0, suoi.freno = 0;
        if (lui->in_linea && t_ >= stacco_suo_) lui->in_linea = false, lui->pilota.regime_partenza(regime_suo_);
    }
}

void GaraPasso::segui(std::size_t k, Mezzo& m) {
    FoglioPasso& f = fogli_[k];
    const auto& g = giornata();
    const auto& st = m.veicolo->stato();
    const float ciglio = guida_.luogo().ripresa().fuori_sinistra;
    // chi è finito di sotto cade dietro il ciglio, aspetta, e torna in strada
    if (giu_[k] > 0) {
        giu_[k] += PASSO;
        if (const V3 qui = m.a_terra().t; std::abs(m.posto.d) > ciglio - 1.4f) {   // giù finché trova il pendio, e poi lo segue. Chi insegue si ferma a guardare
            const float terra = guida_.versante()->rilievo().quota(qui.x, qui.y);
            m.di_sotto = true, m.cade = std::min(m.strada().in(m.posto.s).p.z - terra, std::max(m.cade, static_cast<float>(4.9 * giu_[k] * giu_[k])));
        }
        if (giu_[k] < TIRARLA_SU) return;
        giu_[k] = 0, guida_.tira_su(k == 0, std::clamp(m.posto.s - 4.0f, g.partenza - 4.0f, g.arrivo - 6.0f)), s_[k] = m.posto.s + muso(m);
        if (k == 0) annota("RIPARTI");
        return;
    }
    const float da = s_[k], a = m.posto.s + muso(m);
    s_[k] = a;
    const auto passa = [&](float dove) { return da < dove && a >= dove; };
    const auto quando = [&](float dove) { return t_ - via_ - PASSO * static_cast<double>((a - dove) / std::max(1e-6f, a - da)); };
    if (!f.partito && a > g.partenza + 0.25f) f.partito = true, f.reazione = t_ - via_, f.falsa = f.reazione < 0;
    if (collina()) vola(k, m, da, a);
    if (f.arrivo == 0 && g.bagnato(m.posto.s, m.posto.d) > 0.5f) f.bagnato_kmh = std::max(f.bagnato_kmh, std::hypot(st.u, st.v) * 3.6);
    for (std::size_t i = 0; i < g.varchi.size() && i < 2; ++i)
        if (const auto& v = g.varchi[i]; passa(v.s) && f.varco_kmh[i] == 0) {
            f.varco_kmh[i] = std::hypot(st.u, st.v) * 3.6, f.multa[i] = FoglioPasso::multa_per(f.varco_kmh[i], v.kmh);
            lampade_[i] = f.multa[i] > 0 ? 2 : 1;
            if (k == 0) annota("VARCO " + std::to_string(i + 1) + ": " + numero(f.varco_kmh[i]) + (f.multa[i] > 0 ? " SU " + std::to_string(v.kmh) + ", " + numero(f.multa[i], 1) + " SECONDI IN PIÙ" : ", IL GUARDIANO SALUTA"), 3.2);
        }
    if (f.arrivo > 0) return;
    if (alto()) {
        const auto& ghiaccio = g.pozze;
        for (std::size_t i = 0; i < ghiaccio.size(); ++i)
            if (!(gelo_[k] >> i & 1u) && std::abs(m.posto.s - ghiaccio[i].s) < ghiaccio[i].mezza * 1.3f && g.bagnato(m.posto.s, m.posto.d) > 0.5f) gelo_[k] |= 1u << i, ++f.lastre;
        if (st.urto.urti > visti_[k] && !guida_.contatto().attivo) {      // una sportellata fra i due non la paga nessuno: di chi è la colpa, lassù, non si sa mai
            ++f.urti, f.pena_urti = FoglioPasso::PENA_URTO * f.urti;
            if (k == 0) annota("URTO: DUE SECONDI", 2);
        }
        visti_[k] = st.urto.urti;
        f.usura = FoglioPasso::usura_di(m.fatica.gomme, m.veicolo->scheda().telaio.massa), f.pena_usura = FoglioPasso::pena_gomme(f.usura, g.usura);
        if (k == 0 && gomme_dette_ < 2 && f.pena_usura > 0) gomme_dette_ = 2, annota("GOMME OLTRE IL LIMITE: OGNI PUNTO COSTA DUE SECONDI", 3.2);
        else if (k == 0 && gomme_dette_ < 1 && f.usura > 0.8 * g.usura) gomme_dette_ = 1, annota("GOMME: " + numero(f.usura, 1) + " SU " + std::to_string(g.usura) + " PER CENTO");
    }
    for (int i = 0; i < 3; ++i)
        if (const float w = intertempo(g, i); passa(w) && f.intertempi[static_cast<std::size_t>(i)] == 0) f.intertempi[static_cast<std::size_t>(i)] = quando(w);
    f.kmh_max = std::max(f.kmh_max, std::hypot(st.u, st.v) * 3.6);
    if (tornante_[k] < g.tornanti.size()) {
        const auto& q = g.tornanti[tornante_[k]];
        const float mezzo = q.raggio * 1.2f;
        if (a > q.s - mezzo) minima_[k] = std::min(minima_[k], std::max(0.0, st.u) * 3.6);
        if (a > q.s + mezzo) f.tornante_max = std::max(f.tornante_max, minima_[k]), minima_[k] = 1e9, ++tornante_[k], ++f.tornanti;
    }
    // un barile è schivato quando è alle spalle e nessuno dei due l'ha spostato
    const auto& barili = guida_.barili();
    for (; barile_[k] < barili.size() && m.posto.s - 4.0f > barili[barile_[k]].prima.s; ++barile_[k]) {
        const Barile& b = barili[barile_[k]];
        if (b.colpito == static_cast<int>(k)) ++f.barili_presi;
        else if (b.colpito < 0) ++f.barili_schivati;
    }
    if (st.urto.urti > 0) f.pulita = false;
    if (guida_.tocca(k) || guida_.contatto().attivo) f.pulita = false;
    if (passa(g.arrivo)) f.arrivo = quando(g.arrivo);
    else if (std::abs(m.posto.d) > ciglio - 0.1f && f.partito) {      // oltre il ciglio
        giu_[k] = 1e-9, ++f.voli, f.pulita = false;
        if (k == 0) annota(collina() || acquedotto() ? "FUORI STRADA! ARRIVA IL CARRO ATTREZZI" : "DI SOTTO! ARRIVA IL CARRO ATTREZZI");
    }
}

void GaraPasso::vola(std::size_t k, const Mezzo& m, float da, float a) {
    FoglioPasso& f = fogli_[k];
    Volo& v = voli_[k];
    const auto& st = m.veicolo->stato();
    const float dosso = guida_.collina()->dosso();
    if (da < dosso && a >= dosso && f.dosso_kmh == 0) f.dosso_kmh = std::hypot(st.u, st.v) * 3.6, cifra_ = static_cast<int>(std::lround(f.dosso_kmh));
    const StatoVolo& w = st.volo;
    if (w.aria > 0) v.alto = std::max(v.alto, static_cast<double>(m.stacco()));
    if (w.voli != v.quanti) {                                 // è appena ricaduto. Meno di un metro e mezzo è un sussulto: può succedere su ogni toppa
        v.migliore = w.metri > std::max(1.5, f.volo_m);
        if (v.migliore) f.volo_m = w.metri, f.volo_s = w.durata, f.volo_alto = v.alto, f.botta = 0;
        if (v.migliore && k == 0) annota("VOLO DI " + numero(w.metri, 1) + " METRI", 3);
        if (v.migliore) v.dopo = 0;
        v.quanti = w.voli, v.alto = 0;
    }
    if ((v.dopo += PASSO) < 0.5 && v.migliore) f.botta = std::max(f.botta, w.picco_g);
}

void GaraPasso::dopo() {
    t_ += PASSO;
    Mezzo* const lui = guida_.sua();
    segui(0, guida_.mia());
    if (lui) {
        segui(1, *lui);
        if (fogli_[0].arrivo == 0 && fogli_[1].arrivo == 0) {
            const double scarto = static_cast<double>(lui->posto.s - guida_.mia().posto.s);
            fogli_[0].indietro = std::max(fogli_[0].indietro, scarto), fogli_[1].indietro = std::max(fogli_[1].indietro, -scarto);
        }
        fermo_ = fase_ == Fase::corsa && giu_[1] == 0 && fogli_[1].arrivo == 0 && fogli_[1].partito && lui->veicolo->stato().u < 0.8 ? fermo_ + PASSO : 0;
        if (fermo_ > 2.5) giu_[1] = 1e-9, ++fogli_[1].soccorsi, fermo_ = 0;   // incastrato: lo tirano su, come chiunque
    }
    Luogo::Segnali s;
    s.via = t_ < braccia_ ? 0 : t_ < via_ ? 1 : 2, s.folla = t_ < via_ ? 0.4f : 0.8f, s.cifra = cifra_, s.varchi = lampade_;
    guida_.luogo().segnali(s);
    if (fase_ == Fase::in_linea && t_ >= braccia_) fase_ = Fase::braccia;
    if (fase_ == Fase::braccia && t_ >= via_) fase_ = Fase::corsa;
    const bool io_ci_sono = fogli_[0].arrivo > 0, lui_c_e = !lui || fogli_[1].arrivo > 0;
    if (fase_ == Fase::corsa && !io_ci_sono) fine_ = t_;
    if (fase_ == Fase::corsa && io_ci_sono && (lui_c_e || t_ > fine_ + 9)) fase_ = Fase::frenata, fine_ = t_;   // chi arriva primo aspetta l'altro, ma non per sempre
    if (fase_ == Fase::frenata && (t_ > fine_ + 5 || (t_ > fine_ + 2 && guida_.veicolo().stato().u < 0.5))) fase_ = Fase::finita;
}

void GaraPasso::avanza(double dt, const ComandiGiocatore& g, bool molla) {
    if (finita()) return;
    molla_ = molla_ || molla;
    const auto prima = fogli_[0];
    if (fase_ == Fase::corsa && prima.arrivo == 0) aiuto_ = std::min(aiuto_, guida_.aiuti() % 3), dentro_ = dentro_ && guida_.inquadratura() == Inquadratura::abitacolo;
    guida_.annuncia(messaggio());
    guida_.avanza(dt, g);
    const FoglioPasso& f = fogli_[0];
    if (f.falsa && !prima.falsa) annota("PARTITO PRIMA DEL VIA: DUE SECONDI", 3.2);
    for (std::size_t i = 0; i < 3; ++i)
        if (f.intertempi[i] > 0 && prima.intertempi[i] == 0) {
            static constexpr const char *DOVE[] = {"UN QUARTO", "METÀ STRADA", "TRE QUARTI"}, *QUI[] = {"A 200 METRI", "A 400 METRI", "A 600 METRI"};
            if (voli_[0].dopo < 2 || guida_.veicolo().stato().volo.aria > 0.05) continue;    // il volo conta di più
            std::string s = std::string((collina() ? QUI : DOVE)[i]) + ": " + numero(f.intertempi[i], 1) + " S";
            if (const double x = stradale_.intertempi[i]; x > 0) s += (f.intertempi[i] < x ? ", -" : ", +") + numero(std::abs(f.intertempi[i] - x), 1) + (collina() ? " SUL CAPOSQUADRA" : acquedotto() ? " SUL GUARDIANO" : alto() ? " SUL CORRIERE" : " SULLA STRADALE");
            annota(s, 3.4);
        }
}

double GaraPasso::volo_di_un_barile() const {
    double v = 0;
    for (const Barile& b : guida_.barili()) if (b.colpito == 0) v = std::max(v, b.volo);
    return v;
}

bool GaraPasso::vinta() const {
    const double io = mio().tempo(), lui = suo().tempo();
    if (io <= 0) return false;
    if (!c_e_rivale_) return stradale_.tempo > 0 && io < stradale_.tempo;
    return lui <= 0 || io < lui;
}

std::string GaraPasso::messaggio() const {
    const FoglioPasso& f = fogli_[0];
    if (f.arrivo > 0) {
        std::string s = numero(f.tempo(), 2) + " S";
        if (c_e_rivale_ && suo().tempo() > 0) s += (f.tempo() < suo().tempo() ? ": DAVANTI PER " : ": DIETRO PER ") + numero(std::abs(f.tempo() - suo().tempo()), 2) + " S";
        else if (stradale_.tempo > 0) s += (f.tempo() < stradale_.tempo ? ", -" : ", +") + numero(std::abs(f.tempo() - stradale_.tempo), 2) + (collina() ? " SUL CAPOSQUADRA" : acquedotto() ? " SUL GUARDIANO" : alto() ? " SUL CORRIERE" : " SULLA STRADALE");
        return s;
    }
    if (t_ < detto_fino_) return detto_;
    if (guida_.veicolo().stato().liquidi.benzina <= 0) return "SENZA BENZINA";
    if (fase_ == Fase::in_linea || fase_ == Fase::braccia) return guida_.aiuti() == 0 ? "TIENI IL GAS: AL VIA PARTE DA SOLO" : guida_.legenda().testo("TIENI I GIRI COL GAS, {freno_a_mano} QUANDO ABBASSA ") + (collina() ? "LA LANTERNA" : "LE BRACCIA");
    if (!f.partito) return "VIA!";
    for (std::size_t i = 0; i < giornata().varchi.size(); ++i)     // il preavviso, 165 metri prima
        if (const auto& v = giornata().varchi[i]; f.varco_kmh[i] == 0 && s_[0] < v.s && s_[0] > v.s - 165) return "VARCO " + std::to_string(i + 1) + " FRA " + numero(static_cast<double>(v.s - s_[0])) + " M: MASSIMO " + std::to_string(v.kmh) + " KM/H";
    if (alto())
        for (const auto& p : giornata().pozze) if (s_[0] < p.s - p.mezza && s_[0] > p.s - 95) return "GHIACCIO FRA " + numero(static_cast<double>(p.s - p.mezza - s_[0])) + " M, A " + (p.d < 0 ? "DESTRA" : "SINISTRA");
    for (const auto& p : giornata().pozze) if (!alto() && s_[0] < p.s - p.mezza && s_[0] > p.s - 75) return "ACQUA SOTTO L'ARCATA";
    return {};
}

QuadroSonoro GaraPasso::suono() const {
    QuadroSonoro q = guida_.suono();
    const float s = guida_.posizione(), cima = collina() ? std::abs(s - guida_.collina()->dosso()) : 1e9f, vicino = std::min({std::abs(s - giornata().partenza), std::abs(s - giornata().arrivo), cima});   // la gente sta alle due linee
    q.folla = std::clamp(1.0 - static_cast<double>(vicino) / 90, 0.0, 1.0) * (t_ < via_ ? 0.35 : 0.8);
    return q;
}

// ---------------------------------------------------------------- disegno

void pianta(Tela& t, const Rettangolo& r, const Montagna::Giornata& g, float s_mio, float s_suo, const std::vector<Barile>* barili) {
    float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f;
    for (float s = g.partenza; s <= g.arrivo; s += 4) { const V3 p = g.strada.in(s).p; x0 = std::min(x0, p.x), x1 = std::max(x1, p.x), y0 = std::min(y0, p.y), y1 = std::max(y1, p.y); }
    const float m = std::min(static_cast<float>(r.w - 16) / (x1 - x0), static_cast<float>(r.h - 16) / (y1 - y0)), cx = static_cast<float>(r.x) + 0.5f * static_cast<float>(r.w), cy = static_cast<float>(r.y) + 0.5f * static_cast<float>(r.h);
    const auto qui = [&](V3 p) { return std::pair{static_cast<int>(std::lround(cx + (p.x - 0.5f * (x0 + x1)) * m)), static_cast<int>(std::lround(cy - (p.y - 0.5f * (y0 + y1)) * m))}; };   // il monte è in alto
    for (const bool sotto : {true, false})
        for (float s = g.partenza; s <= g.arrivo; s += 0.5f / m) {
            const auto [x, y] = qui(g.strada.in(s).p);
            const bool fatta = s <= s_mio;
            if (sotto) t.rettangolo_pieno(x - 2, y - 2, 5, 5, tinta::INCHIOSTRO);
            else t.rettangolo_pieno(x - 1, y - 1, 2, 2, fatta ? tinta::TURCHESE : tinta::SABBIA);
        }
    for (std::size_t i = 0; i < g.barili.size(); ++i) {
        const auto& b = g.barili[i];
        if (barili && (*barili)[i].colpito >= 0) continue;
        const auto [x, y] = qui(g.strada.punto_a(b.s, b.d));
        t.rettangolo_pieno(x - 1, y - 1, 3, 3, Passo::pieno(b) ? static_cast<std::uint8_t>(MARE * 16 + 12) : tinta::ROSSO);
    }
    for (const auto& p : g.pozze) {              // il ghiaccio: un trattino bianco dalla parte dov'è
        const auto [x, y] = qui(g.strada.punto_a(p.s, p.d * 5));
        t.rettangolo_pieno(x - 2, y - 1, 5, 3, tinta::INCHIOSTRO), t.linea_orizzontale(x - 1, x + 1, y, static_cast<std::uint8_t>(CROMO * 16 + 15));
    }
    const auto segno = [&](float s, std::uint8_t c, int raggio) {
        const auto [x, y] = qui(g.strada.in(s).p);
        for (int j = -raggio - 1; j <= raggio + 1; ++j) { const int w = raggio + 1 - std::abs(j); t.linea_orizzontale(x - w, x + w, y + j, tinta::INCHIOSTRO); }
        for (int j = -raggio; j <= raggio; ++j) { const int w = raggio - std::abs(j); t.linea_orizzontale(x - w, x + w, y + j, c); }
    };
    segno(g.partenza, tinta::GRIGIO, 2), segno(g.arrivo, tinta::AVORIO, 3);
    if (s_suo >= 0) segno(std::clamp(s_suo, g.partenza, g.arrivo), tinta::ARANCIO, 3);
    if (s_mio >= 0) segno(std::clamp(s_mio, g.partenza, g.arrivo), tinta::TURCHESE, 3);
}

void pianta_del_canale(Tela& t, const Rettangolo& r, const Montagna::Giornata& g, float y, float s_mio, float s_suo, const Carattere* scrivi, const std::vector<Barile>* barili) {
    const float x0 = g.strada.in(g.partenza - 25).p.x, x1 = g.strada.in(g.arrivo + 25).p.x, m = static_cast<float>(r.w - 12) / (x1 - x0);
    const int mezzo = r.y + (scrivi ? r.h / 2 + 4 : r.h / 2);
    const float alto = 11.0f / 25;                            // di traverso è allargata: in scala vera sarebbe un filo
    const auto qui = [&](V3 p) { return std::pair{r.x + 6 + static_cast<int>(std::lround((p.x - x0) * m)), mezzo - static_cast<int>(std::lround((p.y - y) * alto))}; };
    for (int x = r.x + 5; x < r.x + r.w - 5; ++x) {           // l'acquedotto: due righe e un pilastro ogni tanto
        t.pixel(x, mezzo - 2, tinta::GRIGIO), t.pixel(x, mezzo + 2, tinta::GRIGIO);
        if (x % 5 == 0) t.linea_verticale(x, mezzo - 1, mezzo + 1, tinta::FUMO);
    }
    for (const bool sotto : {true, false})
        for (float s = g.partenza; s <= g.arrivo; s += 0.4f / m) {
            const auto [x, yy] = qui(g.strada.in(s).p);
            if (sotto) t.rettangolo_pieno(x - 2, yy - 2, 5, 5, tinta::INCHIOSTRO);
            else t.rettangolo_pieno(x - 1, yy - 1, 2, 2, g.bagnato(s, 0) > 0.5f ? tinta::BLU : s <= s_mio ? tinta::TURCHESE : tinta::SABBIA);
        }
    for (std::size_t i = 0; i < g.barili.size(); ++i) {
        const auto& b = g.barili[i];
        if (barili && (*barili)[i].colpito >= 0) continue;
        const auto [x, yy] = qui(g.strada.punto_a(b.s, b.d));
        t.rettangolo_pieno(x - 1, yy - 1, 3, 3, Passo::pieno(b) ? static_cast<std::uint8_t>(MARE * 16 + 12) : tinta::ROSSO);
    }
    for (const auto& v : g.varchi) {
        const auto [x, yy] = qui(g.strada.in(v.s).p);
        t.linea_verticale(x, yy - 5, yy + 5, tinta::GIALLO), t.linea_verticale(x + 1, yy - 5, yy + 5, tinta::GIALLO);
        if (scrivi) scrivi->disegna(t, x, mezzo + 18, std::to_string(v.kmh), tinta::GIALLO, Allinea::centro);
    }
    const auto segno = [&](float s, std::uint8_t c, int raggio) {
        const auto [x, yy] = qui(g.strada.in(s).p);
        for (int j = -raggio - 1; j <= raggio + 1; ++j) { const int w = raggio + 1 - std::abs(j); t.linea_orizzontale(x - w, x + w, yy + j, tinta::INCHIOSTRO); }
        for (int j = -raggio; j <= raggio; ++j) { const int w = raggio - std::abs(j); t.linea_orizzontale(x - w, x + w, yy + j, c); }
    };
    segno(g.partenza, tinta::GRIGIO, 2), segno(g.arrivo, tinta::AVORIO, 3);
    if (s_suo >= 0) segno(std::clamp(s_suo, g.partenza, g.arrivo), tinta::ARANCIO, 3);
    if (s_mio >= 0) segno(std::clamp(s_mio, g.partenza, g.arrivo), tinta::TURCHESE, 3);
}

void profilo(Tela& t, const Rettangolo& r, const Montagna::Giornata& g, float dosso, float s_mio, float s_suo) {
    const float da = g.partenza - 20, a = g.arrivo + 20, basso = std::min(g.strada.in(da).p.z, g.strada.in(a).p.z), alto = g.strada.in(dosso).p.z;
    const int px = r.x + 6, w = r.w - 12, fondo = r.y + r.h - 8;
    const float mx = static_cast<float>(w) / (a - da), mz = static_cast<float>(r.h - 26) / (alto - basso);   // le altezze sono esagerate, come in ogni profilo
    const auto x_di = [&](float s) { return px + static_cast<int>((std::clamp(s, da, a) - da) * mx); };
    const auto y_di = [&](float s) { return fondo - static_cast<int>((g.strada.in(std::clamp(s, da, a)).p.z - basso) * mz); };
    for (int x = px; x < px + w; ++x) {
        const float s = da + (static_cast<float>(x - px) + 0.5f) / mx;
        const int y = y_di(s);
        for (int yy = y + 2; yy <= fondo + 3; ++yy) if ((x + yy) % 2 == 0) t.pixel(x, yy, tinta::BOTTIGLIA);
        t.linea_verticale(x, y - 1, y + 1, s < g.partenza || s > g.arrivo ? tinta::GRIGIO : s <= s_mio ? tinta::TURCHESE : tinta::SABBIA);
    }
    for (const float s : {g.partenza, g.arrivo}) t.linea_verticale(x_di(s), y_di(s) - 9, y_di(s) + 2, tinta::AVORIO), t.rettangolo_pieno(x_di(s) + 1, y_di(s) - 9, 5, 4, s == g.arrivo ? tinta::AVORIO : tinta::GRIGIO);
    const auto segno = [&](float s, std::uint8_t c) {
        const int x = x_di(s), y = y_di(s) - 5;
        for (int j = -4; j <= 4; ++j) t.linea_orizzontale(x - 4 + std::abs(j), x + 4 - std::abs(j), y + j, tinta::INCHIOSTRO);
        for (int j = -3; j <= 3; ++j) t.linea_orizzontale(x - 3 + std::abs(j), x + 3 - std::abs(j), y + j, c);
    };
    if (s_suo >= 0) segno(s_suo, tinta::ARANCIO);
    if (s_mio >= 0) segno(s_mio, tinta::TURCHESE);
}

void GaraPasso::disegna(Tela& t, const std::string& nome, bool strumenti) {
    guida_.disegna_scena(t);
    if (!strumenti || guida_.inquadratura() == Inquadratura::abitacolo) return;                 // dal posto di guida bastano la strada e gli strumenti
    const auto& g = giornata();
    const Mezzo* lui = guida_.sua();
    const std::string dove = (alto() ? grande_scritto(g.strada.nome).substr(6) : grande_scritto(g.strada.nome)) + verso();   // «ALTO 208 OVEST»: per intero non ci sta
    const float lunga = g.arrivo - g.partenza;
    const Abitacolo::Lettura l = guida_.lettura();
    disegna_strumenti(t, guida_.veicolo(), guida_.mia().ultimi, l, {dove.c_str(), (s_[0] - g.partenza) / lunga, nome.empty() ? "" : nome + " 1969", messaggio(), guida_.nome_aiuti(), guida_.distacco(), lui != nullptr, mio().arrivo > 0 ? mio().tempo() : orologio(), &guida_.legenda()},
                      guida_.piccolo(), guida_.doppio(), guida_.grande());
    if (collina()) {
        const Rettangolo r{12, FASCIA_ALTA + 10, 180, 60};
        for (int y = r.y; y < r.y + r.h; ++y) for (int x = r.x; x < r.x + r.w; ++x) if ((x + y) % 2) t.pixel(x, y, tinta::INCHIOSTRO);
        t.cornice(r.x, r.y, r.w, r.h, tinta::NOTTE);
        return profilo(t, r, g, guida_.collina()->dosso(), s_[0], lui ? s_[1] : -1.0f);
    }
    if (acquedotto()) {
        const Rettangolo r{12, FASCIA_ALTA + 10, 236, 42};
        for (int y = r.y; y < r.y + r.h; ++y) for (int x = r.x; x < r.x + r.w; ++x) if ((x + y) % 2) t.pixel(x, y, tinta::INCHIOSTRO);
        t.cornice(r.x, r.y, r.w, r.h, tinta::NOTTE);
        return pianta_del_canale(t, r, g, guida_.acquedotto()->y(), s_[0], lui ? s_[1] : -1.0f, nullptr, &guida_.barili());
    }
    if (alto()) {                                             // la carta, larga come la cresta, e sotto quello che costa secondi
        const Rettangolo r{12, FASCIA_ALTA + 10, 206, 92};
        const int sotto = 30;
        for (int y = r.y; y < r.y + r.h + sotto; ++y) for (int x = r.x; x < r.x + r.w; ++x) if ((x + y) % 2 || y >= r.y + r.h) t.pixel(x, y, tinta::INCHIOSTRO);
        t.cornice(r.x, r.y, r.w, r.h + sotto, tinta::NOTTE);
        pianta(t, r, g, s_[0], lui ? s_[1] : -1.0f, &guida_.barili());
        const FoglioPasso& f = fogli_[0];
        const int x = r.x + 8, y = r.y + r.h + 3, largo = 110, pieno = static_cast<int>(largo * std::min(1.0, f.usura / g.usura));
        const std::uint8_t c = f.usura > g.usura ? tinta::ROSSO : f.usura > 0.8 * g.usura ? tinta::ARANCIO : tinta::VERDE;
        guida_.piccolo().disegna(t, x, y, "GOMME " + numero(f.usura, 1) + " SU " + std::to_string(g.usura) + " %", f.usura > g.usura ? tinta::ROSSO : tinta::SABBIA);
        guida_.piccolo().disegna(t, r.x + r.w - 8, y, "URTI " + std::to_string(f.urti), f.urti ? tinta::ARANCIO : tinta::GRIGIO, Allinea::destra);
        t.rettangolo_pieno(x, y + 13, largo, 7, tinta::NOTTE), t.rettangolo_pieno(x, y + 13, pieno, 7, c);
        for (int k = 1; k < g.usura; ++k) t.linea_verticale(x + largo * k / g.usura, y + 13, y + 19, tinta::INCHIOSTRO);
        if (f.pene() > 0) guida_.piccolo().disegna(t, r.x + r.w - 8, y + 13, "+" + numero(f.pene(), 1) + " S", tinta::ROSSO, Allinea::destra);
        return;
    }
    // la carta della strada, in alto a sinistra, su un fondo che lascia passare il paesaggio a scacchi
    const Rettangolo r{12, FASCIA_ALTA + 10, 118, 132};
    for (int y = r.y; y < r.y + r.h; ++y) for (int x = r.x; x < r.x + r.w; ++x) if ((x + y) % 2) t.pixel(x, y, tinta::INCHIOSTRO);
    t.cornice(r.x, r.y, r.w, r.h, tinta::NOTTE);
    pianta(t, r, g, s_[0], lui ? s_[1] : -1.0f, &guida_.barili());
}

}  // namespace octane
