// La stanza delle quattro strade fuori città, il Passo, la Collina, l'Acquedotto e il Passo Alto: la strada sulla carta, chi si presenta stasera, quanto ci mette la Stradale (sulla Collina il caposquadra dei pozzi, all'Acquedotto il guardiano, sul Passo Alto il corriere della posta). Dopo la corsa, il foglio dei tempi
#include <algorithm>
#include <chrono>
#include <cmath>

#include "garage.hpp"
#include "gara_passo.hpp"
#include "scritte.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400, TERRA_Y = 378;
constexpr std::array<int, 5> POSTE{0, 10, 25, 50, 100};
constexpr double BUONA_MANO = 0.86, STRADALE = 0.90, CAPOSQUADRA = 0.92, GUARDIANO = 0.90, CORRIERE = 0.90;
constexpr double FILO = 2;                       // km/h sotto il limite: chi passa il varco così lo ha preso a filo
constexpr double SFIORATO = 0.5;                 // per cento di battistrada: chi arriva così vicino al limite ha fatto bene i conti
constexpr double PIUMA = 2.5;                    // sotto questa ricaduta, in pesi, il volo è finito da signori

std::string tre_cifre(int n) { const std::string s = std::to_string(n); return std::string(3 - std::min<std::size_t>(3, s.size()), '0') + s; }
}  // namespace

int Garage::codice_del_giorno() const { return Montagna::codice_di(static_cast<std::uint32_t>(partita_.seme), partita_.giorno); }

Passo& Garage::monte() {
    const int codice = cronaca_ ? cronaca_->codice : codice_del_giorno();
    const bool su = cronaca_ ? cronaca_->salita : salita_;
    if (codice != monte_codice_) monti_ = {}, stime_.clear(), monte_codice_ = codice;
    auto& m = monti_[su];
    if (!m) m = std::make_unique<Passo>(Passo::giornata_di(Passo::nome_di(codice, su), DATI + "/luoghi")), m->carica_sprite(DATI + "/sprite");
    return *m;
}

Collina& Garage::colle() {
    if (!colle_) colle_ = std::make_unique<Collina>(Collina::leggi(DATI + "/luoghi")), colle_->carica_sprite(DATI + "/sprite");
    return *colle_;
}

Acquedotto& Garage::canale() {
    const int codice = cronaca_ ? cronaca_->codice : codice_del_giorno();
    if (!canale_ || canale_->giornata().codice != codice) canale_ = std::make_unique<Acquedotto>(Acquedotto::leggi(Acquedotto::nome_di(codice), DATI + "/luoghi")), canale_->carica_sprite(DATI + "/sprite");
    return *canale_;
}

PassoAlto& Garage::valico() {
    const int codice = cronaca_ ? cronaca_->codice : codice_del_giorno();
    auto& v = valichi_[cronaca_ ? cronaca_->salita : salita_];
    if (!v || v->giornata().codice != codice) v = std::make_unique<PassoAlto>(PassoAlto::giornata_di(PassoAlto::nome_di(codice, cronaca_ ? cronaca_->salita : salita_), DATI + "/luoghi")), v->carica_sprite(DATI + "/sprite");
    return *v;
}

Versante& Garage::lassu() {
    if (stanza_ == Stanza::acquedotto) return canale();
    if (stanza_ == Stanza::collina) return colle();
    if (stanza_ == Stanza::alto) return valico();
    return monte();
}

const Montagna::Giornata& Garage::strada_di_gara() { return lassu().giornata(); }

// Quanto ci mette quell'auto su questa strada: la prova gira in sottofondo, e finché non è finita non si sa
const TempoMonte* Garage::stima(const std::string& chiave, const Allestimento& a, double curve, bool aspetta) {
    const bool colle_qui = stanza_ == Stanza::collina, canale_qui = stanza_ == Stanza::acquedotto, alto_qui = stanza_ == Stanza::alto;
    const std::string k = chiave + (alto_qui ? " alto " + tre_cifre(valico().giornata().codice) + (salita_ ? " est " : " ovest ") : canale_qui ? " acquedotto " + tre_cifre(canale().giornata().codice) + " " : colle_qui ? " collina " : salita_ ? " su " : " giu ") + numero(curve, 3);
    auto q = stime_.find(k);
    if (q == stime_.end()) {
        const auto in_corso = std::count_if(stime_.begin(), stime_.end(), [](const auto& x) { return x.second.wait_for(std::chrono::seconds(0)) != std::future_status::ready; });
        if (in_corso >= 2 && !aspetta) return nullptr;
        q = stime_.emplace(k, std::async(std::launch::async, [a, g = strada_di_gara(), curve, corsia = canale_qui || colle_qui || alto_qui ? lassu().ripresa().corsia_mia : -1.62f, dosso = colle_qui ? colle().dosso() : 0.0f] { return cronometra(a, g, curve, 0, 0.25, corsia, dosso); }).share()).first;
    }
    if (aspetta) q->second.wait();
    return q->second.wait_for(std::chrono::seconds(0)) == std::future_status::ready ? &q->second.get() : nullptr;
}
const TempoMonte* Garage::stima_mia(bool aspetta) { return stima(auto_().chiave(auto_().montati), auto_().allestimento(), BUONA_MANO, aspetta); }
const TempoMonte* Garage::stima_sua(bool aspetta) { return sfidante() ? stima(sua().chiave(sua().montati), sua().allestimento(), sfidante()->su(dove()).curve, aspetta) : nullptr; }
const TempoMonte* Garage::stima_stradale(bool aspetta) {
    const auto& [PATTUGLIA, POZZI, ACQUE, POSTA] = letto<std::array<Allestimento, 4>>([] { return std::array{Allestimento::di_serie("dodge_polara_1962"), Allestimento::di_serie("plymouth_belvedere_1958"), Allestimento::di_serie("chevrolet_impala_1958"), Allestimento::di_serie("oldsmobile_88_1949")}; });
    if (stanza_ == Stanza::alto) return stima("corriere", POSTA, CORRIERE, aspetta);
    if (stanza_ == Stanza::acquedotto) return stima("guardiano", ACQUE, GUARDIANO, aspetta);
    if (stanza_ == Stanza::collina) return stima("caposquadra", POZZI, CAPOSQUADRA, aspetta);
    return stima("stradale", PATTUGLIA, STRADALE, aspetta);
}

bool Garage::accetta_lassu() const {
    const Rivale* r = sfidante();
    if (!r || partita_.battuto(r->id) || partita_.diario.di("", dove() + "_vinte:" + r->id) > 0) return true;
    return std::max({static_cast<double>(partita_.battuti.size()), partita_.diario.quanto("passo_vinte:*"), partita_.diario.quanto("collina_vinte:*"), partita_.diario.quanto("acquedotto_vinte:*"), partita_.diario.quanto("alto_vinte:*")}) >= r->servono;   // il nome che ci si è fatti in pista vale anche lassù, e viceversa
}

// La posta più alta che il rivale accetta, dai tempi delle due auto su questa strada: un minuto e più di corsa sul Passo o all'Acquedotto vale quattro volte lo scatto della pista, la Collina una volta e mezza
int Garage::tetto_lassu() {
    if (!sfidante()) return 0;
    const TempoMonte *io = stima_mia(), *lui = stima_sua();
    const double quante = stanza_ == Stanza::collina ? 1.5 : 4;
    return io && lui ? posta_massima(io->tempo / quante, lui->tempo / quante) : -1;
}

int Garage::posta_lassu() {
    int k = 0;
    const int massimo = std::min(tetto_lassu(), partita_.cassa);
    for (int i = 1; i <= std::min(posta_, static_cast<int>(POSTE.size()) - 1); ++i) if (POSTE[static_cast<std::size_t>(i)] <= massimo) k = i;
    return POSTE[static_cast<std::size_t>(k)];
}

void Garage::premi_lassu(Tasto t) {
    if (cronaca_) {
        if (t == Tasto::conferma || t == Tasto::indietro) cronaca_.reset(), parla_da_ = tempo_, rivernicia();
        return;
    }
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::su ? 1 : t == Tasto::giu ? -1 : 0, n = static_cast<int>(piloti_.size()) + 1;
    if ((stanza_ == Stanza::passo || stanza_ == Stanza::alto) && (t == Tasto::gira_a_destra || t == Tasto::gira_a_sinistra)) salita_ = !salita_;
    if (oriz) chi_ = static_cast<std::size_t>((static_cast<int>(chi_) + oriz + n) % n), parla_da_ = tempo_;
    if (vert && sfidante()) {
        const int ora = posta_lassu(), massimo = tetto_lassu();
        int k = 0;
        while (POSTE[static_cast<std::size_t>(k)] != ora) ++k;
        const int nuova = std::clamp(k + vert, 0, static_cast<int>(POSTE.size()) - 1);
        if (POSTE[static_cast<std::size_t>(nuova)] <= std::min(massimo, partita_.cassa)) posta_ = nuova;
        else if (massimo >= 0) avvisa(partita_.cassa < massimo ? "DI PIÙ IN CASSA NON C'È" : sfidante()->nome + " NON PUNTA DI PIÙ CONTRO QUEST'AUTO", true);
    }
    if (t == Tasto::indietro) stanza_ = Stanza::piazzale;
    if (t != Tasto::conferma) return;
    if (!accetta_lassu()) return avvisa(sfidante()->nome + " CORRE SOLO CON CHI NE HA BATTUTI " + std::to_string(sfidante()->servono), true);
    if (auto_().benzina < 1) return avvisa("SERBATOIO QUASI VUOTO: IN OFFICINA, BENZINA", true);
    if (!stima_stradale() || (sfidante() && tetto_lassu() < 0)) return avvisa("UN MOMENTO: SI PREPARANO LE AUTO", false);
    uscita_ = Uscita::lassu;
}

std::unique_ptr<GaraPasso> Garage::corsa_lassu() {
    const bool colle_qui = stanza_ == Stanza::collina;
    const Rivale* r = sfidante();
    auto g = std::make_unique<GaraPasso>(auto_().allestimento(), r ? std::optional<Allestimento>{sua().allestimento()} : std::nullopt, r ? r->su(dove()).curve : BUONA_MANO, r ? r->mano : Mano{}, stanza_ == Stanza::alto ? GaraPasso::ALTO + codice_del_giorno() : stanza_ == Stanza::acquedotto ? GaraPasso::ACQUEDOTTO + codice_del_giorno() : colle_qui ? GaraPasso::COLLINA : codice_del_giorno(), (stanza_ != Stanza::passo && stanza_ != Stanza::alto) || salita_,
                                         static_cast<std::uint32_t>(partita_.giorno * 97 + static_cast<int>(partita_.diario.di("", dove() + "_corse")) * 13 + 5));
    g->stradale(*stima_stradale(true));
    return g;
}

void Garage::risultato(const GaraPasso& g) {
    stanza_ = g.alto() ? Stanza::alto : g.acquedotto() ? Stanza::acquedotto : g.collina() ? Stanza::collina : Stanza::passo, parla_da_ = tempo_;
    const std::string qui = dove() + "_";
    const bool colle_qui = g.collina(), canale_qui = g.acquedotto(), alto_qui = g.alto(), passo_qui = !colle_qui && !canale_qui && !alto_qui;
    const int messi = posta_lassu(), codice = g.giornata().codice;   // prima di toccare la cassa e l'auto
    const bool su = g.giornata().salita;
    const TempoMonte stradale = *stima_stradale(true);
    const FoglioPasso& f = g.mio();
    partita_.torna(g.guida());
    const Rivale* r = sfidante();
    if (!f.partito) return avvisa("RITIRATO PRIMA DEL VIA: NESSUNO HA CORSO", false);
    Cronaca c;
    c.io = f, c.lui = g.suo(), c.contro = r != nullptr, c.chi = r ? r->nome : "", c.ritirato = f.arrivo <= 0, c.codice = codice, c.salita = su, c.giorno = partita_.giorno, c.metri = static_cast<double>(g.giornata().arrivo - g.giornata().partenza), c.stradale = stradale, c.barili = static_cast<int>(g.giornata().barili.size());
    c.limite = g.giornata().usura, c.lastre = alto_qui ? static_cast<int>(g.giornata().pozze.size()) : 0;
    c.varchi = g.giornata().varchi, c.vinta = !c.ritirato && g.vinta(), c.mia = auto_();
    const auto conta = [&](const std::string& k, double q = 1) { if (q != 0) partita_.conta(k, q); };
    const std::string tempo_di = alto_qui ? "alto_tempo:" + tre_cifre(codice) + (su ? "_est_min" : "_ovest_min") : canale_qui ? "acquedotto_tempo:" + tre_cifre(codice) + "_min" : colle_qui ? std::string("collina_min") : "passo_tempo:" + tre_cifre(codice) + (su ? "_su_min" : "_giu_min");
    partita_.diario.a_parte = c.marca = g.guida().marca();
    c.prima = partita_.diario.di(auto_().tipo->id, tempo_di);
    if (colle_qui) {
        const bool vola = f.volo_m > 0;
        conta("collina_dosso_max", f.dosso_kmh), conta("collina_volo_max", f.volo_m), conta("collina_volo_s_max", f.volo_s), conta("collina_alto_max", f.volo_alto), conta("collina_voli_m", f.volo_m), conta("collina_salti", vola), conta("collina_fuori", f.voli);
        if (vola && !c.ritirato) conta("collina_botta_max", f.botta), conta("collina_piume", f.botta < PIUMA);
        if (!vola && !c.ritirato) conta("collina_a_terra"), conta("collina_a_terra_max", f.dosso_kmh);
    }
    if (canale_qui) {
        conta("acquedotto_bagnato_max", f.bagnato_kmh);
        int regola = 0, a_filo = 0;
        for (std::size_t i = 0; i < 2; ++i) {
            const double v = f.varco_kmh[i], sotto = c.varchi[i].kmh - v;
            if (v <= 0) continue;
            conta("acquedotto_multe", f.multa[i] > 0), conta("acquedotto_multa_s", f.multa[i]);
            if (f.multa[i] > 0) conta("acquedotto_sgarro_max", v);
            else ++regola, a_filo += sotto <= FILO, conta("acquedotto_filo_min", std::max(0.01, sotto)), conta("acquedotto_limite:" + std::to_string(c.varchi[i].kmh));
        }
        conta("acquedotto_varchi", regola), conta("acquedotto_a_filo", a_filo), conta("acquedotto_doppio_filo", a_filo == 2);
        double& in_regola = partita_.diario.conti["acquedotto_regola_fila"];
        in_regola = regola == 2 ? in_regola + 1 : 0, partita_.diario.primato("", "acquedotto_regola_serie_max", in_regola);
    }
    if (alto_qui) {
        conta("alto_urti", f.urti), conta("alto_voli", f.voli), conta("alto_lastre", f.lastre), conta("alto_ghiaccio_max", f.bagnato_kmh);
        double& fila = partita_.diario.conti["alto_limite_fila"];
        const bool dentro = !c.ritirato && f.usura <= c.limite;
        fila = dentro ? fila + 1 : 0, partita_.diario.primato("", "alto_limite_serie_max", fila);
        if (!c.ritirato) {
            conta(su ? "alto_est" : "alto_ovest"), conta(su ? "alto_est_min" : "alto_ovest_min", f.tempo()), conta("alto_min", f.tempo()), conta("alto_codice:" + tre_cifre(codice));
            conta("alto_lastre_schivate", c.lastre - f.lastre), conta("alto_usura_min", f.usura), conta("alto_usura_max", f.usura), conta("alto_pene_s", f.pene());
            conta(dentro ? "alto_limite" : "alto_sforate"), conta("alto_a_filo", dentro && c.limite - f.usura <= SFIORATO);
            if (dentro) conta("alto_limite:" + std::to_string(c.limite));
        }
    }
    conta("tornanti", f.tornanti), conta("tornante_kmh_max", f.tornante_max), conta("barili_schivati", f.barili_schivati), conta("barili_presi", f.barili_presi), conta("passo_barile_max", g.volo_di_un_barile());
    if (passo_qui) conta("passo_voli", f.voli);
    conta("soccorsi", f.soccorsi), conta(qui + "false", f.falsa);
    double& fila_pulite = partita_.diario.conti[qui + "pulite_fila"];
    if (c.ritirato || !f.pulita) fila_pulite = 0;
    if (!c.ritirato) {
        const double t = f.tempo();
        conta(qui + "corse"), conta(qui + "media_max", g.media());
        if (canale_qui) conta("acquedotto_min", t), conta("acquedotto_codice:" + tre_cifre(codice)), conta("acquedotto_regola", f.multa[0] + f.multa[1] == 0);
        if (passo_qui) conta(su ? "passo_salite" : "passo_discese"), conta("passo_codice:" + tre_cifre(codice));
        if (su && passo_qui) conta("passo_dislivello_m", static_cast<double>(g.giornata().strada.in(g.giornata().arrivo).p.z - g.giornata().strada.in(g.giornata().partenza).p.z));
        c.record = c.prima <= 0 || t < c.prima, conta(tempo_di, t);
        if (passo_qui) conta(su ? "passo_su_min" : "passo_giu_min", t);
        if (t < stradale.tempo) conta(qui + "battuta"), conta(qui + "margine_max", 100 * (1 - t / stradale.tempo));
        if (f.pulita) conta(qui + "pulite"), partita_.diario.primato("", qui + "pulite_serie_max", ++fila_pulite);
    }
    if (r) {
        c.sua = sua(), conta(qui + "gare");
        if (c.vinta) {
            if (alto_qui) conta(su ? "alto_vinte_est" : "alto_vinte_ovest"), conta("alto_vinta_con_pena", f.pene() > 0), conta("alto_alpinista", f.urti == 0 && f.voli == 0 && g.aiuti_usati() == 2);
            if (canale_qui) conta("acquedotto_vinta_con_multa", f.multa[0] + f.multa[1] > 0);
            if (passo_qui) conta(su ? "passo_vinte_salita" : "passo_vinte_discesa");
            if (g.aiuti_usati() == 2) conta(qui + "esperto");
            if (g.dal_posto_di_guida()) conta(qui + "abitacolo");
            if (auto_().modifiche() == 0) conta(qui + "serie");
            if (f.indietro >= 30) conta(qui + "rimonte");
            if (g.suo().arrivo > 0) conta(qui + "scarto_min", g.suo().tempo() - f.tempo());
        }
    }
    const std::string titolo = alto_qui ? "PASSO ALTO " + tre_cifre(codice) + " VERSO " + (su ? "EST" : "OVEST") : canale_qui ? "ACQUEDOTTO " + tre_cifre(codice) : colle_qui ? std::string("COLLINA") : "PASSO " + tre_cifre(codice) + (su ? " IN SALITA" : " IN DISCESA");
    partita_.annota("gara", titolo + ": " + (r ? (c.vinta ? "BATTUTO " : "BATTUTO DA ") + r->nome : c.ritirato ? std::string("RITIRATO") : c.vinta ? std::string(alto_qui ? "SEMINATO IL CORRIERE" : canale_qui ? "SEMINATO IL GUARDIANO" : colle_qui ? "SEMINATO IL CAPOSQUADRA" : "SEMINATA LA STRADALE") : std::string("CONTRO IL TEMPO")) + (c.ritirato ? "" : ", " + minuti(f.tempo(), 2)));
    partita_.diario.a_parte.clear();
    if (r) c.soldi = partita_.corsa_su(dove(), r->id, r->colletta(dove()), messi, c.vinta, !c.ritirato);
    cronaca_ = std::move(c);
}

// ---------------------------------------------------------------- disegno

// La carta: la strada dall'alto, com'è fatta, e i tempi di riferimento
void Garage::carta_del_passo(Tela& t) {
    const auto& g = monte().giornata();
    const Rettangolo q{16, SCENA + 14, 312, 170};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.linea_orizzontale(q.x, q.x + q.w - 1, q.y, tinta::TURCHESE);
    const Rettangolo p{q.x + 8, q.y + 9, 122, 152};
    t.rettangolo_pieno(p.x, p.y, p.w, p.h, tinta::NOTTE);
    for (int i = 1; i < 6; ++i) {               // le curve di livello: tutte salgono verso l'alto della carta
        const int y = p.y + p.h - i * p.h / 6;
        for (int x = p.x + 1; x < p.x + p.w - 1; ++x) if ((x / 3) % 2) t.pixel(x, y + I(3.0 * std::sin(x * 0.07 + i * 1.7) + 2.0 * std::sin(x * 0.17 + i)), tinta::BOTTIGLIA);
    }
    pianta(t, p, g, -1, -1);
    const int x = q.x + 142, xb = q.x + q.w - 12;
    doppio_.disegna(t, x, q.y + 12, su_e_giu(), tinta::SABBIA);
    piccolo_.disegna(t, x, q.y + 34, std::to_string(g.tornanti.size()) + " TORNANTI, " + std::to_string(g.barili.size()) + " BARILI", tinta::GRIGIO);
    float ripida = 0;
    for (float s = g.partenza; s < g.arrivo; s += 5) ripida = std::max(ripida, std::abs(g.strada.in(s).pendenza));
    piccolo_.disegna(t, x, q.y + 47, "1.350 M, FINO AL " + numero(100 * std::tan(static_cast<double>(ripida)), 0) + " %", tinta::GRIGIO);
    t.linea_orizzontale(x, xb, q.y + 62, tinta::NOTTE);
    const auto riga = [&](int y, const std::string& nome, const std::string& v, std::uint8_t c) { piccolo_.disegna(t, x, y + 4, nome, tinta::GRIGIO), doppio_.disegna(t, xb, y, v, c, Allinea::destra); };
    const TempoMonte *io = stima_mia(), *lui = stima_sua(), *polizia = stima_stradale();
    const double mio = this->mio("passo_tempo:" + tre_cifre(g.codice) + (g.salita ? "_su_min" : "_giu_min"));
    int y = q.y + 70;
    riga(y, "LA STRADALE", polizia ? minuti(polizia->tempo) : "…", tinta::AVORIO), y += 20;
    if (sfidante()) riga(y, sfidante()->nome, lui ? minuti(lui->tempo) : "…", tinta::ARANCIO), y += 20;
    riga(y, "TU, PREVISTO", io ? minuti(io->tempo) : "…", tinta::TURCHESE), y += 20;
    riga(y, "TU, FINORA", mio > 0 ? minuti(mio) : "-", mio > 0 ? tinta::VERDE : tinta::GRIGIO);
    piccolo_.disegna(t, x, q.y + 152, "OGNI GIORNO UN'ALTRA STRADA", tinta::GRIGIO);
}

// La stessa carta per la Collina, di profilo: quello che conta è dove si stacca
void Garage::carta_della_collina(Tela& t) {
    const auto& g = colle().giornata();
    const Rettangolo q{16, SCENA + 14, 312, 170};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.linea_orizzontale(q.x, q.x + q.w - 1, q.y, tinta::TURCHESE);
    const Rettangolo p{q.x + 8, q.y + 9, 296, 64};
    t.rettangolo_pieno(p.x, p.y, p.w, p.h, tinta::NOTTE);
    profilo(t, p, g, colle().dosso(), -1, -1);
    piccolo_.disegna(t, p.x + 6, p.y + 6, "805 M, UN DOSSO E UNA CURVA A DESTRA", tinta::SABBIA);
    const int x = q.x + 12, m = q.x + q.w / 2, xb = q.x + q.w - 12;
    const TempoMonte *io = stima_mia(), *lui = stima_sua(), *capo = stima_stradale();
    const double mio = this->mio("collina_min"), volo = partita_.diario.di("", "collina_volo_max");
    piccolo_.disegna(t, m + 34, q.y + 80, "TEMPO", tinta::GRIGIO, Allinea::destra), piccolo_.disegna(t, xb, q.y + 80, "SUL DOSSO", tinta::GRIGIO, Allinea::destra);
    int y = q.y + 92;
    const auto riga = [&](const std::string& nome, const TempoMonte* v, std::uint8_t c) {
        piccolo_.disegna(t, x, y + 4, nome, tinta::GRIGIO), doppio_.disegna(t, m + 34, y, v ? minuti(v->tempo, 2) : "…", c, Allinea::destra), doppio_.disegna(t, xb, y, v ? numero(v->dosso_kmh) : "…", c, Allinea::destra), y += 17;
    };
    riga("IL CAPOSQUADRA", capo, tinta::AVORIO);
    if (sfidante()) riga(sfidante()->nome, lui, tinta::ARANCIO);
    riga("TU, PREVISTO", io, tinta::TURCHESE);
    piccolo_.disegna(t, x, q.y + 154, mio > 0 ? "TU, FINORA " + minuti(mio, 2) : "CON QUEST'AUTO, MAI PROVATA", mio > 0 ? tinta::VERDE : tinta::GRIGIO);
    if (volo > 0) piccolo_.disegna(t, xb, q.y + 154, "VOLO MIGLIORE " + numero(volo, 1) + " M", tinta::VERDE, Allinea::destra);
}

// E l'Acquedotto, sdraiato: le quattro arcate, i due varchi con il limite di oggi, dove c'è acqua
void Garage::carta_dell_acquedotto(Tela& t) {
    const auto& g = canale().giornata();
    const Rettangolo q{16, SCENA + 14, 312, 170};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.linea_orizzontale(q.x, q.x + q.w - 1, q.y, tinta::TURCHESE);
    const Rettangolo p{q.x + 8, q.y + 9, 296, 62};
    t.rettangolo_pieno(p.x, p.y, p.w, p.h, tinta::NOTTE);
    piccolo_.disegna(t, p.x + 6, p.y + 5, "1.800 M, QUATTRO ARCATE", tinta::SABBIA), piccolo_.disegna(t, p.x + p.w - 6, p.y + 5, "N. " + tre_cifre(g.codice), tinta::GRIGIO, Allinea::destra);
    pianta_del_canale(t, p, g, canale().y(), -1, -1, &piccolo_);
    const int x = q.x + 12, xb = q.x + q.w - 12;
    piccolo_.disegna(t, x, q.y + 77, "VARCHI: " + std::to_string(g.varchi[0].kmh) + " E " + std::to_string(g.varchi[1].kmh) + " KM/H", tinta::GIALLO);
    piccolo_.disegna(t, xb, q.y + 77, "ACQUA SOTTO " + std::to_string(g.pozze.size()) + (g.pozze.size() == 1 ? " ARCATA" : " ARCATE"), static_cast<std::uint8_t>(MARE * 16 + 12), Allinea::destra);
    int y = q.y + 90;
    const auto riga = [&](const std::string& nome, const std::string& v, std::uint8_t c) { piccolo_.disegna(t, x, y + 4, nome, tinta::GRIGIO), doppio_.disegna(t, xb, y, v, c, Allinea::destra), y += 18; };
    const TempoMonte *io = stima_mia(), *lui = stima_sua(), *guardiano = stima_stradale();
    const double mio = this->mio("acquedotto_tempo:" + tre_cifre(g.codice) + "_min");
    riga("IL GUARDIANO", guardiano ? minuti(guardiano->tempo) : "…", tinta::AVORIO);
    if (sfidante()) riga(sfidante()->nome, lui ? minuti(lui->tempo) : "…", tinta::ARANCIO);
    riga("TU, PREVISTO", io ? minuti(io->tempo) : "…", tinta::TURCHESE);
    riga("TU, FINORA", mio > 0 ? minuti(mio) : "-", mio > 0 ? tinta::VERDE : tinta::GRIGIO);
}

// Il Passo Alto: la cresta vista dall'alto, il ghiaccio di stanotte, quanta gomma si può lasciare per strada
void Garage::carta_del_passo_alto(Tela& t) {
    const auto& g = valico().giornata();
    const Rettangolo q{16, SCENA + 14, 312, 186};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.linea_orizzontale(q.x, q.x + q.w - 1, q.y, tinta::TURCHESE);
    const Rettangolo p{q.x + 8, q.y + 9, 296, 80};
    t.rettangolo_pieno(p.x, p.y, p.w, p.h, tinta::NOTTE);
    for (int i = 1; i < 5; ++i)                 // le curve di livello
        for (int x = p.x + 1; x < p.x + p.w - 1; ++x) if ((x / 3) % 2) if (const int y = p.y + i * p.h / 5 + I(4.0 * std::sin(x * 0.035 + i * 1.3) + 2.0 * std::sin(x * 0.11 + i)); y > p.y && y < p.y + p.h - 1) t.pixel(x, y, tinta::BOTTIGLIA);
    pianta(t, p, g, -1, -1);
    piccolo_.disegna(t, p.x + 6, p.y + 5, "2.798 M, 4 SOTTO ZERO", tinta::SABBIA), piccolo_.disegna(t, p.x + p.w - 6, p.y + 5, "N. " + tre_cifre(g.codice), tinta::GRIGIO, Allinea::destra);
    const int x = q.x + 12, xb = q.x + q.w - 12;
    doppio_.disegna(t, x, q.y + 95, su_e_giu(), tinta::SABBIA), piccolo_.disegna(t, xb, q.y + 99, "GOMME: AL MASSIMO " + std::to_string(g.usura) + " %", tinta::GIALLO, Allinea::destra);
    int y = q.y + 113;
    const auto riga = [&](const std::string& nome, const std::string& v, std::uint8_t c) { piccolo_.disegna(t, x, y + 4, nome, tinta::GRIGIO), doppio_.disegna(t, xb, y, v, c, Allinea::destra), y += 17; };
    const auto scritto = [](const TempoMonte* v) { return v ? minuti(v->tempo) : std::string("…"); };
    const TempoMonte *io = stima_mia(), *lui = stima_sua(), *corriere = stima_stradale();
    const double mio = this->mio("alto_tempo:" + tre_cifre(g.codice) + (g.salita ? "_est_min" : "_ovest_min"));
    riga("IL CORRIERE", scritto(corriere), tinta::AVORIO);
    if (sfidante()) riga(sfidante()->nome, scritto(lui), tinta::ARANCIO);
    riga(io ? "TU, PREVISTO, CON " + numero(io->usura, 1) + " % DI GOMME" : "TU, PREVISTO", scritto(io), tinta::TURCHESE);
    riga("TU, FINORA", mio > 0 ? minuti(mio) : "-", mio > 0 ? tinta::VERDE : tinta::GRIGIO);
}

std::string Garage::su_e_giu() const {
    const bool su = cronaca_ ? cronaca_->salita : salita_;
    return stanza_ == Stanza::alto ? su ? "VERSO EST" : "VERSO OVEST" : su ? "IN SALITA" : "IN DISCESA";
}

// Il foglio dei tempi, scritto sul cofano di chi teneva il cronometro
void Garage::foglio_dei_tempi(Tela& t) {
    const Cronaca& s = *cronaca_;
    const bool colle_qui = stanza_ == Stanza::collina, canale_qui = stanza_ == Stanza::acquedotto, alto_qui = stanza_ == Stanza::alto;
    const std::uint8_t nero = ASFALTO * 16 + 2, grigio = NEUTRO * 16 + 5;
    const Rettangolo q{330, SCENA + 10, 300, 342};
    foglietto(t, q);
    const int cx = q.x + q.w / 2, xa = q.x + 172, xb = q.x + q.w - 18;
    int y = q.y + 14;
    doppio_.disegna(t, cx, y, alto_qui ? "PASSO ALTO " + tre_cifre(s.codice) + " " + su_e_giu() : canale_qui ? "ACQUEDOTTO " + tre_cifre(s.codice) : colle_qui ? std::string("LA COLLINA") : "PASSO " + tre_cifre(s.codice) + " " + su_e_giu(), nero, Allinea::centro), y += 19;
    piccolo_.disegna(t, cx, y, std::string(alto_qui ? "1.550" : canale_qui ? "1.800" : colle_qui ? "805" : "1.350") + " METRI   GIORNO " + std::to_string(s.giorno) + (s.contro ? "" : "   DA SOLI"), grigio, Allinea::centro), y += 15;
    const auto trattini = [&] { for (int x = q.x + 14; x < q.x + q.w - 14; x += 6) t.linea_orizzontale(x, x + 3, y, grigio); y += 8; };
    trattini();
    doppio_.disegna(t, xa, y, "TU", nero, Allinea::destra), doppio_.disegna(t, xb, y, s.contro ? s.chi : alto_qui ? "CORRIERE" : canale_qui ? "GUARDIANO" : colle_qui ? "CAPO" : "STRADALE", nero, Allinea::destra), y += 19;
    const auto riga = [&](const char* nome, const std::string& a, const std::string& b, bool forte = false) {
        const Carattere& c = forte ? doppio_ : piccolo_;
        c.disegna(t, q.x + 18, y, nome, forte ? nero : grigio), c.disegna(t, xa, y, a, nero, Allinea::destra), c.disegna(t, xb, y, b, nero, Allinea::destra), y += forte ? 19 : 13;
    };
    const auto o = [](double v, const std::string& scritto) { return v > 0 ? scritto : std::string("-"); };
    if (s.contro) riga("REAZIONE", numero(s.io.reazione, 2), s.lui.partito ? numero(s.lui.reazione, 2) : "-");
    static constexpr const char *NOMI[] = {"UN QUARTO", "METÀ STRADA", "TRE QUARTI"}, *METRI[] = {"A 200 METRI", "A 400 METRI", "A 600 METRI"}, *CANALE[] = {"A 450 METRI", "A 900 METRI", "A 1.350 METRI"};
    for (std::size_t i = 0; i < 3; ++i) {
        const double a = s.io.intertempi[i], b = s.contro ? s.lui.intertempi[i] : s.stradale.intertempi[i];
        riga((canale_qui ? CANALE : colle_qui ? METRI : NOMI)[i], o(a, minuti(a)), o(b, minuti(b)));
    }
    const double punta = s.contro ? s.lui.kmh_max : s.stradale.kmh_max, giro = s.contro ? s.lui.tornante_max : s.stradale.tornante_max, suo = s.contro ? s.lui.tempo() : s.stradale.tempo;
    riga("PUNTA KM/H", numero(s.io.kmh_max), numero(punta));
    if (canale_qui) {
        for (std::size_t i = 0; i < 2; ++i) {
            const int max = s.varchi[i].kmh;
            const auto al_varco = [&](double v) { return v <= 0 ? std::string("-") : numero(v) + (v > max ? " (+" + numero(FoglioPasso::multa_per(v, max), 1) + " S)" : ""); };
            riga(i ? "VARCO 2" : "VARCO 1", al_varco(s.io.varco_kmh[i]) , al_varco(s.contro ? s.lui.varco_kmh[i] : s.stradale.varco_kmh[i]));
            piccolo_.disegna(t, q.x + 66, y - 13, "MAX " + std::to_string(max), grigio);
        }
        riga("NELL'ACQUA KM/H", o(s.io.bagnato_kmh, numero(s.io.bagnato_kmh)), s.contro ? o(s.lui.bagnato_kmh, numero(s.lui.bagnato_kmh)) : "-");
    } else if (alto_qui) {
        const auto con_pena = [&](const std::string& v, double pena) { return v + (pena > 0 ? " (+" + numero(pena, 1) + " S)" : ""); };
        const double sue = s.contro ? s.lui.usura : s.stradale.usura;
        riga("GOMME CONSUMATE", con_pena(numero(s.io.usura, 1) + " %", s.io.pena_usura), con_pena(numero(sue, 1) + " %", FoglioPasso::pena_gomme(sue, s.limite)));
        riga("URTI", con_pena(std::to_string(s.io.urti), s.io.pena_urti), s.contro ? con_pena(std::to_string(s.lui.urti), s.lui.pena_urti) : "-");
        riga("SUL GHIACCIO KM/H", o(s.io.bagnato_kmh, numero(s.io.bagnato_kmh)), s.contro ? o(s.lui.bagnato_kmh, numero(s.lui.bagnato_kmh)) : "-");
    } else if (colle_qui) {
        const auto volo = [&](double v, const char* unita, int cifre) { return v > 0 ? numero(v, cifre) + unita : std::string("-"); };
        const double cima = s.contro ? s.lui.dosso_kmh : s.stradale.dosso_kmh;
        riga("SUL DOSSO KM/H", o(s.io.dosso_kmh, numero(s.io.dosso_kmh)), o(cima, numero(cima)));
        riga("VOLO", volo(s.io.volo_m, " M", 1), s.contro ? volo(s.lui.volo_m, " M", 1) : "-"), riga("RICADUTA", volo(s.io.botta, " VOLTE IL PESO", 1), s.contro ? volo(s.lui.botta, "", 1) : "-");
    } else riga("NEL TORNANTE MIGLIORE", o(s.io.tornante_max, numero(s.io.tornante_max)), o(giro, numero(giro)));
    const auto media = [&](double tempo) { return o(tempo, numero(s.metri / std::max(1.0, tempo) * 3.6, 1)); };
    riga("MEDIA KM/H", media(s.io.arrivo), media(s.contro ? s.lui.arrivo : s.stradale.tempo));
    y += 3;
    riga("TEMPO", o(s.io.tempo(), minuti(s.io.tempo(), 2)), o(suo, minuti(suo, 2)), true);
    trattini();
    std::vector<std::string> righe;
    if (s.ritirato) righe.push_back("RITIRATO");
    else if (suo > 0) righe.push_back(std::string(s.io.tempo() < suo ? "DAVANTI" : "DIETRO") + (s.contro ? "" : alto_qui ? " AL CORRIERE" : canale_qui ? " AL GUARDIANO" : colle_qui ? " AL CAPOSQUADRA" : " ALLA STRADALE") + " PER " + numero(std::abs(s.io.tempo() - suo), 2) + " S");
    else righe.push_back(s.chi + " NON È ARRIVATO IN TEMPO");
    if (s.io.falsa) righe.push_back("PARTENZA ANTICIPATA: DUE SECONDI IN PIÙ");
    if (alto_qui && !s.ritirato) righe.push_back(s.io.usura > s.limite ? "GOMME OLTRE IL " + std::to_string(s.limite) + " %: " + numero(s.io.pena_usura, 1) + " SECONDI, GIÀ NEL TEMPO" : "GOMME DENTRO IL LIMITE DEL " + std::to_string(s.limite) + " %");
    if (alto_qui && s.io.urti) righe.push_back((s.io.urti == 1 ? "UN URTO: " : std::to_string(s.io.urti) + " URTI: ") + numero(s.io.pena_urti) + " SECONDI, GIÀ NEL TEMPO");
    if (canale_qui && !s.ritirato) righe.push_back(s.io.multa[0] + s.io.multa[1] > 0 ? "MULTE AI VARCHI: " + numero(s.io.multa[0] + s.io.multa[1], 1) + " SECONDI, GIÀ NEL TEMPO" : std::string("TUTTI E DUE I VARCHI SOTTO IL LIMITE"));
    if (s.io.voli && (colle_qui || canale_qui)) righe.push_back("FUORI STRADA: C'È VOLUTO IL CARRO ATTREZZI");
    else if (s.io.voli) righe.push_back(s.io.voli == 1 ? "FINITO DI SOTTO UNA VOLTA" : "FINITO DI SOTTO " + std::to_string(s.io.voli) + " VOLTE");
    righe.push_back(s.io.pulita && !s.ritirato ? "CORSA PULITA: NEMMENO UN GRAFFIO" : colle_qui ? std::string("QUALCHE GRAFFIO C'È") : "BARILI PRESI " + std::to_string(s.io.barili_presi) + ", SCHIVATI " + std::to_string(s.io.barili_schivati) + " SU " + std::to_string(s.barili));
    for (const std::string& r : righe) piccolo_.disegna(t, cx, y, r, nero, Allinea::centro), y += 13;
    if (*a_parte(s.marca)) piccolo_.disegna(t, cx, y, a_parte(s.marca), LUCI * 16 + 3, Allinea::centro), y += 13;
    if (s.record) piccolo_.disegna(t, cx, y, s.prima > 0 ? "NUOVO RECORD SU QUESTA STRADA: ERA " + minuti(s.prima, 2) : "PRIMO TEMPO SU QUESTA STRADA CON QUEST'AUTO", LUCI * 16 + 3, Allinea::centro), y += 14;
    if (s.contro) {
        const auto soldi = [&](const std::string& nome, int v) { piccolo_.disegna(t, q.x + 18, y, nome, grigio), piccolo_.disegna(t, xb, y, (v < 0 ? "-$" : "$") + std::to_string(std::abs(v)), nero, Allinea::destra), y += 13; };
        if (s.soldi.borsa) soldi(!s.vinta ? "OFFRE LA CASA" : s.soldi.prima_volta ? "COLLETTA, PRIMA VITTORIA" : "COLLETTA", s.soldi.borsa);
        if (s.soldi.posta) soldi(s.vinta ? "POSTA DI " + s.chi : "LA TUA POSTA", s.soldi.posta);
        timbro(t, q, s.vinta ? "VINTA" : "PERSA", s.vinta);
    } else if (s.vinta) timbro(t, q, colle_qui || canale_qui || alto_qui ? "SEMINATO" : "SEMINATA", true);
}

void Garage::disegna_lassu(Tela& t) {
    const bool colle_qui = stanza_ == Stanza::collina, canale_qui = stanza_ == Stanza::acquedotto, alto_qui = stanza_ == Stanza::alto;
    Versante& p = lassu();
    const auto& giorno = p.giornata();
    const Esemplare& e = cronaca_ ? cronaca_->mia : auto_();
    const Rivale* r = sfidante();
    const Esemplare* lei = !r ? nullptr : cronaca_ ? &cronaca_->sua : &sua();
    if (cronaca_) tinte_ = tinte_auto(palette_, e.tipo->modello, e.colore, VERNICE_A, e.veste(e.stile));
    fascia(t, alto_qui ? "IL PASSO ALTO " + tre_cifre(giorno.codice) : canale_qui ? "L'ACQUEDOTTO " + tre_cifre(giorno.codice) : colle_qui ? std::string("LA COLLINA") : "PASSO " + tre_cifre(giorno.codice));
    // la piazzola della partenza, o dell'arrivo se si è già corso, guardata dal lato del monte: dietro le auto c'è la valle
    const auto lunga = [](const Esemplare& x) { return static_cast<float>(x.tipo->scheda.telaio.lunghezza); };
    const float insieme = lunga(e) + (r ? lunga(*lei) : 0.0f), misura = scala_sprite::misura(insieme * scala_sprite::misura(1) > W - 20 ? 2 : 1), qui = cronaca_ ? giorno.arrivo + 6 : giorno.partenza - 6;
    const bool monte_a_sinistra = p.rilievo().fianco(qui, true).monte > p.rilievo().fianco(qui, false).monte;
    const float corsia = std::abs(p.ripresa().corsia_mia), lato = monte_a_sinistra ? 1.0f : -1.0f;      // da che parte sta chi guarda
    Sguardo g;
    g.campo = {0, SCENA, W, QUADRO - SCENA};
    const auto q = giorno.strada.in(qui);
    g.cx = W / 2, g.dir = q.dir - lato * static_cast<float>(PI) / 2, g.pos = giorno.strada.punto_a(qui, lato * (corsia + g.focale / misura)), g.pos.z = q.p.z + scala_sprite::QUOTA_BASSA;
    g.orizzonte = static_cast<float>(TERRA_Y) - scala_sprite::QUOTA_BASSA * misura;
    Luogo::Segnali segnali;
    segnali.folla = cronaca_ ? 0.9f : 0.3f;
    p.segnali(segnali);
    std::vector<Luogo::Comparsa> scena;
    scena.push_back({qui, [&](Tela&, int) {
        const auto di_notte = [&](const Tinte& w) { return p.luce(0) ? tinte_di_notte(w, *p.luce(2), 2, false) : w; };   // i falò della partenza rischiarano le fiancate
        if (r) in_posa(t, *lei, di_notte(tinte_auto(palette_, lei->tipo->modello, lei->colore, VERNICE_B, lei->veste(lei->stile))), 90, W - 12, misura, TERRA_Y);
        in_posa(t, e, di_notte(tinte_), -90, r ? 12 : 0, misura, TERRA_Y);
    }});
    p.disegna_fianco(t, g, qui, lato * (corsia + g.focale / misura), tempo_, ombra_, std::move(scena));

    if (!cronaca_) alto_qui ? carta_del_passo_alto(t) : canale_qui ? carta_dell_acquedotto(t) : colle_qui ? carta_della_collina(t) : carta_del_passo(t);
    if (r) {
        const std::string& frase = !cronaca_ ? r->su(dove()).sfida : cronaca_->vinta ? r->su(dove()).perde : r->su(dove()).vince;
        ritratto(t, *r, *lei, frase, cronaca_ ? cronaca_->vinta ? 1 : -1 : 0, partita_.diario.di("", dove() + "_vinte:" + r->id) > 0 ? canale_qui ? "GIÀ BATTUTO QUAGGIÙ" : "GIÀ BATTUTO QUASSÙ" : "", tinta::VERDE);
    }
    if (cronaca_) foglio_dei_tempi(t);
    fila(t);
    if (cronaca_) return zona({0, SCENA, W, ALTEZZA_TELA - SCENA}, [this] { premi(Tasto::conferma); }), aiuto(t, "{conferma} CONTINUA");
    if (stanza_ == Stanza::passo || alto_qui) zona({16, SCENA + 14, 312, 170}, [this] { premi(Tasto::gira_a_destra); });
    if (r) {
        const int massimo = tetto_lassu(), messi = posta_lassu();
        doppio_.disegna(t, 18, 466, "POSTA", tinta::TURCHESE);
        for (std::size_t i = 0; i < POSTE.size(); ++i) {
            const Rettangolo c{92 + static_cast<int>(i) * 70, 460, 64, 26};
            const bool si = POSTE[i] <= massimo && POSTE[i] <= partita_.cassa, scelta = si && POSTE[i] == messi;
            t.rettangolo_pieno(c.x, c.y, c.w, c.h, scelta ? tinta::BOTTIGLIA : tinta::NOTTE);
            if (scelta) t.cornice(c.x, c.y, c.w, c.h, tinta::TURCHESE);
            doppio_.disegna(t, c.x + c.w / 2, c.y + 6, "$" + std::to_string(POSTE[i]), scelta ? tinta::AVORIO : si ? tinta::SABBIA : tinta::BOTTIGLIA, Allinea::centro);
            if (si) zona(c, [this, i] { posta_ = static_cast<int>(i); });
        }
        const bool gia = partita_.diario.di("", dove() + "_vinte:" + r->id) > 0;
        const std::string conto = !accetta_lassu() ? "PRIMA NE VANNO BATTUTI " + std::to_string(r->servono) : massimo < 0 ? "SI PREPARANO LE AUTO…" : "SE VINCI +$" + std::to_string(r->colletta(dove()) / (gia ? 4 : 1) + messi) + ", SE PERDI " + (messi ? "-$" + std::to_string(messi) : "NIENTE");
        doppio_.disegna(t, W - 18, 466, conto, accetta_lassu() ? tinta::AVORIO : tinta::ARANCIO, Allinea::destra);
        if (massimo >= 0 && massimo < 100) piccolo_.disegna(t, 18, 494, r->nome + (massimo == 0 ? " NON SCOMMETTE: SU QUESTA STRADA QUEST'AUTO VA TROPPO PIÙ FORTE DELLA SUA" : " NON PUNTA PIÙ DI $" + std::to_string(massimo) + ": CONOSCE LA TUA AUTO"), tinta::ARANCIO);
        else if (alto_qui) piccolo_.disegna(t, 18, 494, "SI PARTE QUANDO ABBASSA LE BRACCIA. OGNI URTO COSTA DUE SECONDI, LE GOMME OLTRE IL LIMITE TRE E DUE A PUNTO. LA CORSA PRENDE UN GIORNO", tinta::GRIGIO);
        else if (canale_qui) piccolo_.disegna(t, 18, 494, "SI PARTE QUANDO ABBASSA LE BRACCIA. CHI PASSA UN VARCO SOPRA IL LIMITE PAGA TRE SECONDI, E UNO OGNI DIECI KM/H DI TROPPO. LA CORSA PRENDE UN GIORNO", tinta::GRIGIO);
        else if (colle_qui) piccolo_.disegna(t, 18, 494, "SI PARTE QUANDO ABBASSA LA LANTERNA. SOPRA I 120 SUL DOSSO LE RUOTE SI STACCANO, E SUBITO DOPO C'È LA CURVA. LA CORSA PRENDE UN GIORNO", tinta::GRIGIO);
        else piccolo_.disegna(t, 18, 494, "SI PARTE QUANDO ABBASSA LE BRACCIA. I BARILI ROSSI SONO VUOTI, QUELLI AZZURRI PIENI D'ACQUA. LA CORSA PRENDE UN GIORNO", tinta::GRIGIO);
    } else {
        doppio_.disegna(t, 18, 466, alto_qui ? "DA SOLI, CONTRO IL TEMPO DEL CORRIERE" : canale_qui ? "DA SOLI, CONTRO IL TEMPO DEL GUARDIANO" : colle_qui ? "DA SOLI, CONTRO IL TEMPO DEL CAPOSQUADRA" : "DA SOLI, CONTRO IL TEMPO DELLA STRADALE", tinta::AVORIO);
        if (alto_qui) piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI. IL CORRIERE PORTA LA POSTA OLTRE IL VALICO TUTTE LE NOTTI, CON L'OLDSMOBILE DEL '49, E LE GOMME GLIELE PAGA L'UFFICIO", tinta::GRIGIO);
        else if (canale_qui) piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI. IL GUARDIANO FA IL GIRO TUTTE LE SERE CON L'IMPALA DEL '58: I LIMITI LI SCRIVE LUI, E LI RISPETTA AL CHILOMETRO", tinta::GRIGIO);
        else if (colle_qui) piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI. TUTTE LE SERE IL CAPOSQUADRA DEI POZZI TORNA A CASA CON LA BELVEDERE DEL '58, E NON HA MAI FRETTA DI FRENARE", tinta::GRIGIO);
        else piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI: LA STRADA RESTA QUESTA FINCHÉ NON PASSA IL GIORNO. I BARILI ROSSI SONO VUOTI, QUELLI AZZURRI PIENI D'ACQUA", tinta::GRIGIO);
    }
    aiuto(t, std::string("{sinistra}{destra} RIVALE   {su}{giu} POSTA   ") + (alto_qui ? "{gira_sinistra}{gira_destra} EST O OVEST   " : stanza_ != Stanza::passo ? "" : "{gira_sinistra}{gira_destra} SALITA O DISCESA   ") + "{conferma} ALLA PARTENZA   {indietro} PIAZZALE");
}

}  // namespace octane
