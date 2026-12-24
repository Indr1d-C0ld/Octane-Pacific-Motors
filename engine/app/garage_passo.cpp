// La stanza del Passo: la strada del giorno sulla carta, chi si presenta stasera, quanto ci mette la Stradale. Dopo la corsa, il foglio dei tempi
#include <algorithm>
#include <chrono>
#include <cmath>

#include "garage.hpp"
#include "gara_passo.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400, TERRA_Y = 378;
constexpr std::array<int, 5> POSTE{0, 10, 25, 50, 100};
constexpr double BUONA_MANO = 0.86, STRADALE = 0.90;   // quanta tenuta usano chi guida bene e la pattuglia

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

// Quanto ci mette quell'auto su questa strada: la prova gira in sottofondo, e finché non è finita non si sa
const TempoMonte* Garage::stima(const std::string& chiave, const Allestimento& a, double curve, bool aspetta) {
    const std::string k = chiave + (salita_ ? " su " : " giu ") + numero(curve, 3);
    auto q = stime_.find(k);
    if (q == stime_.end()) {
        const auto in_corso = std::count_if(stime_.begin(), stime_.end(), [](const auto& x) { return x.second.wait_for(std::chrono::seconds(0)) != std::future_status::ready; });
        if (in_corso >= 2 && !aspetta) return nullptr;
        q = stime_.emplace(k, std::async(std::launch::async, [a, g = monte().giornata(), curve] { return cronometra(a, g, curve); }).share()).first;
    }
    if (aspetta) q->second.wait();
    return q->second.wait_for(std::chrono::seconds(0)) == std::future_status::ready ? &q->second.get() : nullptr;
}
const TempoMonte* Garage::stima_mia(bool aspetta) { return stima(auto_().chiave(auto_().montati), auto_().allestimento(), BUONA_MANO, aspetta); }
const TempoMonte* Garage::stima_sua(bool aspetta) { return sfidante() ? stima(sua().chiave(sua().montati), sua().allestimento(), sfidante()->monte.curve, aspetta) : nullptr; }
const TempoMonte* Garage::stima_stradale(bool aspetta) {
    static const Allestimento PATTUGLIA = Allestimento::di_serie("dodge_polara_1962");
    return stima("stradale", PATTUGLIA, STRADALE, aspetta);
}

bool Garage::accetta_lassu() const {
    const Rivale* r = sfidante();
    if (!r || partita_.battuto(r->id) || partita_.diario.di("", "passo_vinte:" + r->id) > 0) return true;
    return std::max(static_cast<double>(partita_.battuti.size()), partita_.diario.quanto("passo_vinte:*")) >= r->servono;   // il nome che ci si è fatti in pista vale anche lassù, e viceversa
}

// La posta più alta che il rivale accetta, dai tempi delle due auto su questa strada: un minuto e più di corsa vale quattro volte lo scatto della pista
int Garage::tetto_lassu() {
    if (!sfidante()) return 0;
    const TempoMonte *io = stima_mia(), *lui = stima_sua();
    return io && lui ? posta_massima(io->tempo / 4, lui->tempo / 4) : -1;
}

int Garage::posta_lassu() {
    int k = 0;
    const int massimo = std::min(tetto_lassu(), partita_.cassa);
    for (int i = 1; i <= std::min(posta_, static_cast<int>(POSTE.size()) - 1); ++i) if (POSTE[static_cast<std::size_t>(i)] <= massimo) k = i;
    return POSTE[static_cast<std::size_t>(k)];
}

void Garage::premi_passo(Tasto t) {
    if (cronaca_) {
        if (t == Tasto::conferma || t == Tasto::indietro) cronaca_.reset(), parla_da_ = tempo_, rivernicia();
        return;
    }
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::su ? 1 : t == Tasto::giu ? -1 : 0, n = static_cast<int>(piloti_.size()) + 1;
    if (t == Tasto::gira_a_destra || t == Tasto::gira_a_sinistra) salita_ = !salita_;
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
    uscita_ = Uscita::passo;
}

std::unique_ptr<GaraPasso> Garage::corsa_sul_passo() {
    const Rivale* r = sfidante();
    auto g = std::make_unique<GaraPasso>(auto_().allestimento(), r ? std::optional<Allestimento>{sua().allestimento()} : std::nullopt, r ? r->monte.curve : BUONA_MANO, r ? r->mano : Mano{}, codice_del_giorno(), salita_,
                                         static_cast<std::uint32_t>(partita_.giorno * 97 + static_cast<int>(partita_.diario.di("", "passo_corse")) * 13 + 5));
    g->stradale(*stima_stradale(true));
    return g;
}

void Garage::risultato(const GaraPasso& g) {
    stanza_ = Stanza::passo, parla_da_ = tempo_;
    const int messi = posta_lassu(), codice = g.giornata().codice;   // prima di toccare la cassa e l'auto
    const bool su = g.giornata().salita;
    const TempoMonte stradale = *stima_stradale(true);
    const FoglioPasso& f = g.mio();
    partita_.torna(g.guida());
    const Rivale* r = sfidante();
    if (!f.partito) return avvisa("RITIRATO PRIMA DEL VIA: NESSUNO HA CORSO", false);
    Cronaca c;
    c.io = f, c.lui = g.suo(), c.contro = r != nullptr, c.chi = r ? r->nome : "", c.ritirato = f.arrivo <= 0, c.codice = codice, c.salita = su, c.giorno = partita_.giorno, c.metri = static_cast<double>(g.giornata().arrivo - g.giornata().partenza), c.stradale = stradale, c.barili = static_cast<int>(g.giornata().barili.size());
    c.vinta = !c.ritirato && g.vinta(), c.mia = auto_();
    const auto conta = [&](const std::string& k, double q = 1) { if (q != 0) partita_.conta(k, q); };
    const std::string tempo_di = "passo_tempo:" + tre_cifre(codice) + (su ? "_su_min" : "_giu_min");
    c.prima = partita_.diario.di(auto_().tipo->id, tempo_di);
    conta("tornanti", f.tornanti), conta("tornante_kmh_max", f.tornante_max), conta("barili_schivati", f.barili_schivati), conta("barili_presi", f.barili_presi), conta("passo_barile_max", g.volo_di_un_barile());
    conta("passo_voli", f.voli), conta("soccorsi", f.soccorsi), conta("passo_false", f.falsa);
    double& fila_pulite = partita_.diario.conti["passo_pulite_fila"];
    if (c.ritirato || !f.pulita) fila_pulite = 0;
    if (!c.ritirato) {
        const double t = f.tempo();
        conta("passo_corse"), conta(su ? "passo_salite" : "passo_discese"), conta("passo_codice:" + tre_cifre(codice)), conta("passo_media_max", g.media());
        if (su) conta("passo_dislivello_m", static_cast<double>(g.giornata().strada.in(g.giornata().arrivo).p.z - g.giornata().strada.in(g.giornata().partenza).p.z));
        c.record = c.prima <= 0 || t < c.prima, conta(tempo_di, t), conta(su ? "passo_su_min" : "passo_giu_min", t);
        if (t < stradale.tempo) conta("passo_battuta"), conta("passo_margine_max", 100 * (1 - t / stradale.tempo));
        if (f.pulita) conta("passo_pulite"), partita_.diario.primato("", "passo_pulite_serie_max", ++fila_pulite);
    }
    if (r) {
        c.sua = sua(), conta("passo_gare");
        if (c.vinta) {
            conta(su ? "passo_vinte_salita" : "passo_vinte_discesa");
            if (g.aiuti_usati() == 2) conta("passo_esperto");
            if (g.dal_posto_di_guida()) conta("passo_abitacolo");
            if (auto_().modifiche() == 0) conta("passo_serie");
            if (f.indietro >= 30) conta("passo_rimonte");
            if (g.suo().arrivo > 0) conta("passo_scarto_min", g.suo().tempo() - f.tempo());
        }
    }
    const std::string dove = "PASSO " + tre_cifre(codice) + (su ? " IN SALITA" : " IN DISCESA");
    partita_.annota("gara", dove + ": " + (r ? (c.vinta ? "BATTUTO " : "BATTUTO DA ") + r->nome : c.ritirato ? std::string("RITIRATO") : c.vinta ? std::string("SEMINATA LA STRADALE") : std::string("CONTRO IL TEMPO")) + (c.ritirato ? "" : ", " + minuti(f.tempo(), 2)));
    if (r) c.soldi = partita_.corsa_sul_passo(r->id, r->colletta(), messi, c.vinta, !c.ritirato);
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
    const double mio = partita_.diario.di(auto_().tipo->id, "passo_tempo:" + tre_cifre(g.codice) + (g.salita ? "_su_min" : "_giu_min"));
    int y = q.y + 70;
    riga(y, "LA STRADALE", polizia ? minuti(polizia->tempo) : "…", tinta::AVORIO), y += 20;
    if (sfidante()) riga(y, sfidante()->nome, lui ? minuti(lui->tempo) : "…", tinta::ARANCIO), y += 20;
    riga(y, "TU, PREVISTO", io ? minuti(io->tempo) : "…", tinta::TURCHESE), y += 20;
    riga(y, "TU, FINORA", mio > 0 ? minuti(mio) : "-", mio > 0 ? tinta::VERDE : tinta::GRIGIO);
    piccolo_.disegna(t, x, q.y + 152, "OGNI GIORNO UN'ALTRA STRADA", tinta::GRIGIO);
}

std::string Garage::su_e_giu() const { return (cronaca_ ? cronaca_->salita : salita_) ? "IN SALITA" : "IN DISCESA"; }

// Il foglio dei tempi, scritto sul cofano di chi teneva il cronometro
void Garage::foglio_dei_tempi(Tela& t) {
    const Cronaca& s = *cronaca_;
    const std::uint8_t nero = ASFALTO * 16 + 2, grigio = NEUTRO * 16 + 5;
    const Rettangolo q{330, SCENA + 10, 300, 342};
    foglietto(t, q);
    const int cx = q.x + q.w / 2, xa = q.x + 172, xb = q.x + q.w - 18;
    int y = q.y + 14;
    doppio_.disegna(t, cx, y, "PASSO " + tre_cifre(s.codice) + " " + su_e_giu(), nero, Allinea::centro), y += 19;
    piccolo_.disegna(t, cx, y, "1.350 METRI   GIORNO " + std::to_string(s.giorno) + (s.contro ? "" : "   DA SOLI"), grigio, Allinea::centro), y += 15;
    const auto trattini = [&] { for (int x = q.x + 14; x < q.x + q.w - 14; x += 6) t.linea_orizzontale(x, x + 3, y, grigio); y += 8; };
    trattini();
    doppio_.disegna(t, xa, y, "TU", nero, Allinea::destra), doppio_.disegna(t, xb, y, s.contro ? s.chi : "STRADALE", nero, Allinea::destra), y += 19;
    const auto riga = [&](const char* nome, const std::string& a, const std::string& b, bool forte = false) {
        const Carattere& c = forte ? doppio_ : piccolo_;
        c.disegna(t, q.x + 18, y, nome, forte ? nero : grigio), c.disegna(t, xa, y, a, nero, Allinea::destra), c.disegna(t, xb, y, b, nero, Allinea::destra), y += forte ? 19 : 13;
    };
    const auto o = [](double v, const std::string& scritto) { return v > 0 ? scritto : std::string("-"); };
    if (s.contro) riga("REAZIONE", numero(s.io.reazione, 2), s.lui.partito ? numero(s.lui.reazione, 2) : "-");
    static constexpr const char* NOMI[] = {"UN QUARTO", "METÀ STRADA", "TRE QUARTI"};
    for (std::size_t i = 0; i < 3; ++i) {
        const double a = s.io.intertempi[i], b = s.contro ? s.lui.intertempi[i] : s.stradale.intertempi[i];
        riga(NOMI[i], o(a, minuti(a)), o(b, minuti(b)));
    }
    const double punta = s.contro ? s.lui.kmh_max : s.stradale.kmh_max, giro = s.contro ? s.lui.tornante_max : s.stradale.tornante_max, suo = s.contro ? s.lui.tempo() : s.stradale.tempo;
    riga("PUNTA KM/H", numero(s.io.kmh_max), numero(punta)), riga("NEL TORNANTE MIGLIORE", o(s.io.tornante_max, numero(s.io.tornante_max)), o(giro, numero(giro)));
    const auto media = [&](double tempo) { return o(tempo, numero(s.metri / std::max(1.0, tempo) * 3.6, 1)); };
    riga("MEDIA KM/H", media(s.io.arrivo), media(s.contro ? s.lui.arrivo : s.stradale.tempo));
    y += 3;
    riga("TEMPO", o(s.io.tempo(), minuti(s.io.tempo(), 2)), o(suo, minuti(suo, 2)), true);
    trattini();
    std::vector<std::string> righe;
    if (s.ritirato) righe.push_back("RITIRATO");
    else if (suo > 0) righe.push_back(std::string(s.io.tempo() < suo ? "DAVANTI" : "DIETRO") + (s.contro ? "" : " ALLA STRADALE") + " PER " + numero(std::abs(s.io.tempo() - suo), 2) + " S");
    else righe.push_back(s.chi + " NON È ARRIVATO IN TEMPO");
    if (s.io.falsa) righe.push_back("PARTENZA ANTICIPATA: DUE SECONDI IN PIÙ");
    if (s.io.voli) righe.push_back(s.io.voli == 1 ? "FINITO DI SOTTO UNA VOLTA" : "FINITO DI SOTTO " + std::to_string(s.io.voli) + " VOLTE");
    righe.push_back(s.io.pulita && !s.ritirato ? "CORSA PULITA: NEMMENO UN GRAFFIO" : "BARILI PRESI " + std::to_string(s.io.barili_presi) + ", SCHIVATI " + std::to_string(s.io.barili_schivati) + " SU " + std::to_string(s.barili));
    for (const std::string& r : righe) piccolo_.disegna(t, cx, y, r, nero, Allinea::centro), y += 13;
    if (s.record) piccolo_.disegna(t, cx, y, s.prima > 0 ? "NUOVO RECORD SU QUESTA STRADA: ERA " + minuti(s.prima, 2) : "PRIMO TEMPO SU QUESTA STRADA CON QUEST'AUTO", LUCI * 16 + 3, Allinea::centro), y += 14;
    if (s.contro) {
        const auto soldi = [&](const std::string& nome, int v) { piccolo_.disegna(t, q.x + 18, y, nome, grigio), piccolo_.disegna(t, xb, y, (v < 0 ? "-$" : "$") + std::to_string(std::abs(v)), nero, Allinea::destra), y += 13; };
        if (s.soldi.borsa) soldi(!s.vinta ? "OFFRE LA CASA" : s.soldi.prima_volta ? "COLLETTA, PRIMA VITTORIA" : "COLLETTA", s.soldi.borsa);
        if (s.soldi.posta) soldi(s.vinta ? "POSTA DI " + s.chi : "LA TUA POSTA", s.soldi.posta);
        timbro(t, q, s.vinta ? "VINTA" : "PERSA", s.vinta);
    } else if (s.vinta) timbro(t, q, "SEMINATA", true);
}

void Garage::disegna_passo(Tela& t) {
    Passo& p = monte();
    const auto& giorno = p.giornata();
    const Esemplare& e = cronaca_ ? cronaca_->mia : auto_();
    const Rivale* r = sfidante();
    const Esemplare* lei = !r ? nullptr : cronaca_ ? &cronaca_->sua : &sua();
    if (cronaca_) tinte_ = tinte_auto(palette_, e.tipo->modello, e.colore, VERNICE_A, e.veste(e.stile));
    fascia(t, "PASSO " + tre_cifre(giorno.codice));
    // la piazzola della partenza, o dell'arrivo se si è già corso, guardata dal lato del monte: dietro le auto c'è la valle
    const auto lunga = [](const Esemplare& x) { return static_cast<float>(x.tipo->scheda.telaio.lunghezza); };
    const float insieme = lunga(e) + (r ? lunga(*lei) : 0.0f), misura = scala_sprite::misura(insieme * scala_sprite::misura(1) > W - 20 ? 2 : 1), qui = cronaca_ ? giorno.arrivo + 6 : giorno.partenza - 6;
    const bool monte_a_sinistra = p.rilievo().fianco(qui, true).monte > p.rilievo().fianco(qui, false).monte;
    const float lato = monte_a_sinistra ? 1.0f : -1.0f;      // da che parte sta chi guarda
    Sguardo g;
    g.campo = {0, SCENA, W, QUADRO - SCENA};
    const auto q = giorno.strada.in(qui);
    g.cx = W / 2, g.dir = q.dir - lato * static_cast<float>(PI) / 2, g.pos = giorno.strada.punto_a(qui, lato * (1.62f + g.focale / misura)), g.pos.z = q.p.z + scala_sprite::QUOTA_BASSA;
    g.orizzonte = static_cast<float>(TERRA_Y) - scala_sprite::QUOTA_BASSA * misura;
    Luogo::Segnali segnali;
    segnali.folla = cronaca_ ? 0.9f : 0.3f;
    p.segnali(segnali);
    std::vector<Luogo::Comparsa> scena;
    scena.push_back({qui, [&](Tela&, int) {
        if (r) in_posa(t, *lei, tinte_auto(palette_, lei->tipo->modello, lei->colore, VERNICE_B, lei->veste(lei->stile)), 90, W - 12, misura, TERRA_Y);
        in_posa(t, e, tinte_, -90, r ? 12 : 0, misura, TERRA_Y);
    }});
    p.disegna_fianco(t, g, qui, lato * (1.62f + g.focale / misura), tempo_, ombra_, std::move(scena));

    if (!cronaca_) carta_del_passo(t);
    if (r) {
        const std::string& frase = !cronaca_ ? r->monte.sfida : cronaca_->vinta ? r->monte.perde : r->monte.vince;
        ritratto(t, *r, *lei, frase, cronaca_ ? cronaca_->vinta ? 1 : -1 : 0, partita_.diario.di("", "passo_vinte:" + r->id) > 0 ? "GIÀ BATTUTO QUASSÙ" : "", tinta::VERDE);
    }
    if (cronaca_) foglio_dei_tempi(t);
    fila(t, true);
    if (cronaca_) return zona({0, SCENA, W, ALTEZZA_TELA - SCENA}, [this] { premi(Tasto::conferma); }), aiuto(t, "{conferma} CONTINUA");
    zona({16, SCENA + 14, 312, 170}, [this] { premi(Tasto::gira_a_destra); });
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
        const bool gia = partita_.diario.di("", "passo_vinte:" + r->id) > 0;
        const std::string conto = !accetta_lassu() ? "PRIMA NE VANNO BATTUTI " + std::to_string(r->servono) : massimo < 0 ? "SI PREPARANO LE AUTO…" : "SE VINCI +$" + std::to_string(r->colletta() / (gia ? 4 : 1) + messi) + ", SE PERDI " + (messi ? "-$" + std::to_string(messi) : "NIENTE");
        doppio_.disegna(t, W - 18, 466, conto, accetta_lassu() ? tinta::AVORIO : tinta::ARANCIO, Allinea::destra);
        if (massimo >= 0 && massimo < 100) piccolo_.disegna(t, 18, 494, r->nome + (massimo == 0 ? " NON SCOMMETTE: SU QUESTA STRADA QUEST'AUTO VA TROPPO PIÙ FORTE DELLA SUA" : " NON PUNTA PIÙ DI $" + std::to_string(massimo) + ": CONOSCE LA TUA AUTO"), tinta::ARANCIO);
        else piccolo_.disegna(t, 18, 494, "SI PARTE QUANDO ABBASSA LE BRACCIA. I BARILI ROSSI SONO VUOTI, QUELLI AZZURRI PIENI D'ACQUA. LA CORSA PRENDE UN GIORNO", tinta::GRIGIO);
    } else {
        doppio_.disegna(t, 18, 466, "DA SOLI, CONTRO IL TEMPO DELLA STRADALE", tinta::AVORIO);
        piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI: LA STRADA RESTA QUESTA FINCHÉ NON PASSA IL GIORNO. I BARILI ROSSI SONO VUOTI, QUELLI AZZURRI PIENI D'ACQUA", tinta::GRIGIO);
    }
    aiuto(t, "{sinistra}{destra} RIVALE   {su}{giu} POSTA   {gira_sinistra}{gira_destra} SALITA O DISCESA   {conferma} ALLA PARTENZA   {indietro} PIAZZALE");
}

}  // namespace octane
