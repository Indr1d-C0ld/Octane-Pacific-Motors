// La stanza della pista: si sceglie contro chi correre e che cosa mettere sul tavolo, e dopo la gara si legge lo scontrino del cronometrista
#include <algorithm>
#include <cmath>
#include <stdexcept>

#include "garage.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400;
constexpr std::array<int, 5> POSTE{0, 10, 25, 50, 100};
constexpr int TERRA_Y = 378;                    // dove poggiano le ruote, in pixel
constexpr int CI_STA = 25;                      // si gioca l'auto solo chi ci punterebbe sopra almeno questi dollari
}  // namespace

void Garage::sfida(const std::string& chi) {
    chi_ = 0;
    while (chi_ < piloti_.size() && piloti_[chi_].id != chi) ++chi_;
    if (chi_ == piloti_.size() && chi != "cronometro") throw std::runtime_error("pilota sconosciuto «" + chi + "»");
}

bool Garage::accetta() const {
    const Rivale* r = sfidante();
    if (!r) return true;
    const auto l = partita_.libretti.find(r->id);
    if (partita_.battuto(r->id) || (l != partita_.libretti.end() && !l->second.presi.empty())) return true;   // chi ha già corso con te non si tira indietro
    const auto altri = std::count_if(partita_.battuti.begin(), partita_.battuti.end(), [&](const std::string& b) { return b != r->id; });
    return altri >= r->servono;
}

int Garage::tetto() const {
    const Rivale* r = sfidante();
    if (!r) return 0;
    const Esemplare& e = auto_();
    const Numeri mio = banco_.chiedi(e.chiave(e.montati), e.scheda(e.montati)), suo = banco_.chiedi(sua().chiave(sua().montati), sua().scheda(sua().montati));
    return mio.pronti && suo.pronti ? posta_massima(mio.t400, suo.t400) : -1;
}

std::string Garage::niente_libretto() const {
    const Rivale* r = sfidante();
    if (!r || !accetta()) return "NESSUNO CON CUI GIOCARSELO";
    const auto l = partita_.libretti.find(r->id);
    const bool ha_la_mia = l != partita_.libretti.end() && !l->second.presi.empty();   // la rivincita non si nega a nessuno
    if (partita_.rimessa.size() < 2) return "PER GIOCARSI IL LIBRETTO SERVE UN'ALTRA AUTO IN RIMESSA";
    if (!ha_la_mia && l != partita_.libretti.end() && l->second.ceduto) return r->nome + " CORRE CON LA RISERVA, E QUELLA NON LA METTE IN PALIO";
    if (!partita_.battuto(r->id)) return r->nome + " SI GIOCA IL LIBRETTO SOLO CON CHI HA GIÀ VINTO UNA VOLTA";
    if (tetto() < 0) return "UN MOMENTO: SI PREPARANO LE AUTO";
    if (!ha_la_mia && tetto() < CI_STA) return r->nome + " NON RISCHIA IL LIBRETTO: QUEST'AUTO VA TROPPO PIÙ FORTE DELLA SUA";
    return {};
}

bool Garage::si_punta(int i) const {
    return i == LIBRETTO ? niente_libretto().empty() : POSTE[static_cast<std::size_t>(i)] <= std::min(tetto(), partita_.cassa);
}

int Garage::scelta_posta() const {
    if (posta_ == LIBRETTO && si_punta(LIBRETTO)) return LIBRETTO;
    int k = 0;
    for (int i = 1; i <= std::min(posta_, LIBRETTO - 1); ++i) if (si_punta(i)) k = i;
    return k;
}

int Garage::posta() const {
    const int k = scelta_posta();
    return k == LIBRETTO ? 0 : POSTE[static_cast<std::size_t>(k)];
}

void Garage::premi_pista(Tasto t) {
    if (scontrino_) {                           // qualunque tasto strappa il foglietto
        if (t == Tasto::conferma || t == Tasto::indietro) scontrino_.reset(), parla_da_ = tempo_, rivernicia();
        return;
    }
    if (firma_) {                               // la penna parte da «no»: due invii di fila non costano un'auto
        if (t == Tasto::destra || t == Tasto::sinistra) si_ = !si_;
        if (t == Tasto::indietro) firma_ = false;
        if (t == Tasto::conferma) firma_ = false, uscita_ = si_ ? Uscita::gara : Uscita::resta;
        return;
    }
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::su ? 1 : t == Tasto::giu ? -1 : 0;
    const int n = static_cast<int>(piloti_.size()) + 1;
    if (oriz) chi_ = static_cast<std::size_t>((static_cast<int>(chi_) + oriz + n) % n), parla_da_ = tempo_;
    if (vert && sfidante()) {
        const int ora = scelta_posta();
        int k = ora + vert;                     // la prossima casella buona, saltando quelle spente
        while (k >= 0 && k <= LIBRETTO && !si_punta(k)) k += vert;
        if (k >= 0 && k <= LIBRETTO) posta_ = k;
        else if (vert > 0 && ora == LIBRETTO - 1) avvisa(niente_libretto(), true);
        else if (vert > 0 && ora < LIBRETTO && tetto() >= 0) avvisa(partita_.cassa < tetto() ? "DI PIÙ IN CASSA NON C'È" : sfidante()->nome + " NON PUNTA DI PIÙ CONTRO QUEST'AUTO", true);
    }
    if (t == Tasto::indietro) stanza_ = Stanza::piazzale;
    if (t != Tasto::conferma) return;
    if (!accetta()) return avvisa(sfidante()->nome + " CORRE SOLO CON CHI NE HA BATTUTI " + std::to_string(sfidante()->servono), true);
    if (auto_().benzina < 0.5) return avvisa("SERBATOIO VUOTO: IN OFFICINA, BENZINA", true);
    if (sfidante() && tetto() < 0) return avvisa("UN MOMENTO: SI PREPARANO LE AUTO", false);
    if (libretto()) firma_ = true, si_ = false;
    else uscita_ = Uscita::gara;
}

void Garage::risultato(const Gara& g) {
    stanza_ = Stanza::pista, parla_da_ = tempo_, firma_ = false;
    const int messi = posta();                  // prima di toccare la cassa e l'auto
    const bool in_palio = libretto();
    partita_.torna(g.guida());
    const Rivale* r = sfidante();
    if (g.fase() == Gara::Fase::in_linea) return avvisa("RITIRATO PRIMA DEL VIA: NESSUNO HA CORSO", false);
    Scontrino s;
    s.io = g.mio(), s.lui = g.suo(), s.contro = r != nullptr, s.chi = r ? r->nome : "", s.ritirato = !g.decisa();
    s.vinta = !s.ritirato && g.vinta();
    const double tempo = s.io.valida() ? s.io.tempo() : 0;
    s.mia = auto_();
    // il taccuino: quello che si conta di una gara, prima che i libretti passino di mano
    partita_.diario.a_parte = g.guida().marca(), s.marca = g.guida().marca();
    partita_.conta("lanci");
    if (r) partita_.conta("gare");
    if (s.io.rossa) partita_.conta("rosse");
    else if (s.io.partita) partita_.conta("reazione_min", s.io.reazione);
    if (tempo > 0) partita_.conta("quarto_min", tempo), partita_.conta("trappola_max", s.io.v_quarto);
    if (tempo > 0 && auto_().modifiche() == 0) partita_.conta("quarto_di_serie_min", tempo);
    if (r && s.vinta && s.lui.valida()) partita_.conta("scarto_min", s.lui.al_traguardo - s.io.al_traguardo);
    partita_.annota("gara", (r ? std::string(s.vinta ? "BATTUTO " : "BATTUTO DA ") + r->nome : std::string("CONTRO IL CRONOMETRO")) + (tempo > 0 ? ": " + numero(tempo, 2) + " S A " + numero(s.io.v_quarto) + " KM/H" : s.io.rossa ? ": PARTENZA ROSSA" : ": NON ARRIVATO") + (messi && r ? s.vinta ? ", +$" + std::to_string(messi) : ", -$" + std::to_string(messi) : ""));
    if (r) s.sua = sua(), s.soldi = partita_.corsa(r->id, r->borsa, messi, s.vinta, tempo, s.io.v_quarto);
    else s.soldi.record = partita_.cronometro(tempo, s.io.v_quarto);
    s.numero = partita_.vinte + partita_.perse;
    partita_.diario.a_parte.clear();
    if (s.soldi.borsa > 0 && s.vinta) partita_.conta("borsa_max", s.soldi.borsa);
    if (in_palio) {
        s.libretto = true, s.ripresa = !partita_.libretti[r->id].presi.empty();
        if (const Mezzo* m = g.guida().rivale()) s.sua.segna(*m->veicolo, m->fatica);   // com'è adesso, botte comprese
        partita_.conta(!s.vinta ? "libretti_persi" : s.ripresa ? "libretti_ripresi" : "libretti_vinti");
        partita_.annota("gara", s.vinta ? "IL LIBRETTO DELLA " + grande_scritto(s.sua.tipo->modello.nome) + " È MIO" : "PERSO IL LIBRETTO DELLA " + grande_scritto(s.mia.tipo->modello.nome));
        partita_.passa_libretto(r->id, s.sua, s.vinta), posta_ = 0;
        partita_.diario.primato("", "auto_max", static_cast<double>(partita_.rimessa.size()));
        prendi_auto();
    }
    scontrino_ = std::move(s);
}

// ---------------------------------------------------------------- disegno

void Garage::confronto(Tela& t) {
    const Esemplare& e = auto_();
    const Rivale* r = sfidante();
    const Rettangolo q{16, SCENA + 14, 312, 170};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.linea_orizzontale(q.x, q.x + q.w - 1, q.y, tinta::TURCHESE);
    const Numeri io = banco_.chiedi(e.chiave(e.montati), e.scheda(e.montati)), lui = r ? banco_.chiedi(sua().chiave(sua().montati), sua().scheda(sua().montati)) : Numeri{};
    const int xa = q.x + 206, xb = q.x + q.w - 14;
    doppio_.disegna(t, r ? xa : xb, q.y + 12, "TU", tinta::TURCHESE, Allinea::destra);
    if (r) doppio_.disegna(t, xb, q.y + 12, r->nome, tinta::SABBIA, Allinea::destra);
    struct Riga { const char* nome; double a, b; int decimali; bool subito, meno_e_meglio; };
    const Riga righe[] = {{"POTENZA CV", io.cv, lui.cv, 0, true, false}, {"PESO KG", io.kg, lui.kg, 0, true, true}, {"KG PER CV", io.kg / io.cv, r ? lui.kg / lui.cv : 0, 1, true, true}, {"400 M  S", io.t400, lui.t400, 1, false, true}, {"USCITA KM/H", io.v400, lui.v400, 0, false, false}};
    int y = q.y + 38;
    for (const Riga& v : righe) {
        const std::string a = v.subito || io.pronti ? numero(v.a, v.decimali) : "…", b = v.subito || lui.pronti ? numero(v.b, v.decimali) : "…";
        const bool si_sa = r && a != b && (v.subito || (io.pronti && lui.pronti)), meglio = (v.a > v.b) != v.meno_e_meglio;
        doppio_.disegna(t, q.x + 14, y, v.nome, tinta::GRIGIO), doppio_.disegna(t, r ? xa : xb, y, a, !si_sa ? tinta::AVORIO : meglio ? tinta::TURCHESE : tinta::ARANCIO, Allinea::destra);
        if (r) doppio_.disegna(t, xb, y, b, tinta::AVORIO, Allinea::destra);
        y += 20;
    }
    t.linea_orizzontale(q.x + 12, q.x + q.w - 13, y + 2, tinta::NOTTE);
    piccolo_.disegna(t, q.x + 14, y + 11, e.primato(marca_adesso()).s > 0 ? "IL TUO RECORD " + numero(e.primato(marca_adesso()).s, 2) + " S A " + numero(e.primato(marca_adesso()).kmh) + " KM/H" : "CON QUEST'AUTO NON HAI ANCORA UN TEMPO", tinta::GRIGIO);
}

// Un foglietto di carta con il bordo strappato, e la sua ombra a scacchiera
void Garage::foglietto(Tela& t, const Rettangolo& q) {
    const std::uint8_t carta = NEUTRO * 16 + 14, piega = NEUTRO * 16 + 12;
    for (int j = 0; j < q.h; ++j) {
        const int denti = std::min(j, q.h - 1 - j), taglio = denti < 4 ? 4 - denti : 0;
        for (int i = 0; i < q.w; ++i) {
            const int x = q.x + i, y = q.y + j;
            if (((i % 8) < taglio || (i % 8) > 7 - taglio) && taglio) continue;
            if (y + 6 < QUADRO && (x + y) % 2 == 0) t.pixel(x + 6, y + 6, ombra_[t.at(x + 6, y + 6)]);
        }
    }
    for (int j = 0; j < q.h; ++j) {
        const int denti = std::min(j, q.h - 1 - j), taglio = denti < 4 ? 4 - denti : 0;
        for (int i = 0; i < q.w; ++i) {
            if (((i % 8) < taglio || (i % 8) > 7 - taglio) && taglio) continue;
            t.pixel(q.x + i, q.y + j, i < 2 || i > q.w - 3 || (j % 57 == 56 && (i + j) % 2) ? piega : carta);
        }
    }
}

// Il timbro in fondo: cornice doppia a inchiostro, un po' consumata
void Garage::timbro(Tela& t, const Rettangolo& q, const std::string& esito, bool buono) {
    const std::uint8_t inchiostro = buono ? CIPRESSO * 16 + 8 : LUCI * 16 + 2;
    const int cx = q.x + q.w / 2, larga = grande_.misura(esito) + 24, ty = q.y + q.h - 52;
    Tela velo;
    velo.riempi(0);
    velo.cornice(cx - larga / 2, ty, larga, 40, inchiostro), velo.cornice(cx - larga / 2 + 1, ty + 1, larga - 2, 38, inchiostro), velo.cornice(cx - larga / 2 + 4, ty + 4, larga - 8, 32, inchiostro);
    grande_.disegna(velo, cx, ty + 7, esito, inchiostro, Allinea::centro);
    for (int j = ty - 14; j < ty + 54; ++j)
        for (int i = cx - larga / 2 - 4; i < cx + larga / 2 + 4; ++i) {
            const int da = j + (i - cx) / 14;   // storto quanto basta: l'ha dato di fretta
            if (da < 0 || da >= ALTEZZA_TELA || j >= q.y + q.h - 4 || !velo.at(i, da) || caso(static_cast<std::uint32_t>(i / 2 + j / 2 * 977)) % 9 == 0) continue;
            t.pixel(i, j, inchiostro);
        }
}

// Lo scontrino del cronometrista: due colonne, i soldi, il timbro
void Garage::scontrino(Tela& t) {
    const Scontrino& s = *scontrino_;
    const std::uint8_t nero = ASFALTO * 16 + 2, grigio = NEUTRO * 16 + 5;
    const Rettangolo q{330, SCENA + 10, 300, 342};
    foglietto(t, q);
    const int cx = q.x + q.w / 2, xa = q.x + 194, xb = q.x + q.w - 18;
    int y = q.y + 14;
    doppio_.disegna(t, cx, y, "PACIFIC DRAGSTRIP", nero, Allinea::centro), y += 19;
    piccolo_.disegna(t, cx, y, "402,336 METRI   GIORNO " + std::to_string(partita_.giorno - (s.contro ? 1 : 0)) + (s.contro ? "   GARA " + std::to_string(s.numero) : "   PROVA LIBERA"), grigio, Allinea::centro), y += 15;
    const auto trattini = [&] { for (int x = q.x + 14; x < q.x + q.w - 14; x += 6) t.linea_orizzontale(x, x + 3, y, grigio); y += 8; };
    trattini();
    doppio_.disegna(t, s.contro ? xa : xb, y, "TU", nero, Allinea::destra);
    if (s.contro) doppio_.disegna(t, xb, y, s.chi, nero, Allinea::destra);
    y += 19;
    static constexpr const char* NOMI[] = {"60 PIEDI", "330 PIEDI", "1/8 MIGLIO", "1000 PIEDI", "1/4 MIGLIO"};
    const auto riga = [&](const char* nome, double a, double b, int decimali, bool sempre, bool forte) {
        const auto scritto = [&](double v) { return v != 0 || sempre ? numero(v, decimali) : std::string("-"); };
        const Carattere& c = forte ? doppio_ : piccolo_;
        c.disegna(t, q.x + 18, y, nome, forte ? nero : grigio), c.disegna(t, s.contro ? xa : xb, y, scritto(a), nero, Allinea::destra);
        if (s.contro) c.disegna(t, xb, y, scritto(b), nero, Allinea::destra);
        y += forte ? 19 : 13;
    };
    riga("REAZIONE", s.io.partita ? s.io.reazione : 0, s.lui.partita ? s.lui.reazione : 0, 3, s.io.partita, false);
    for (std::size_t i = 0; i < 4; ++i) riga(NOMI[i], s.io.parziali[i], s.lui.parziali[i], 2, false, false);
    riga("KM/H ALL'OTTAVO", s.io.v_ottavo, s.lui.v_ottavo, 0, false, false);
    y += 3;
    riga("TEMPO", s.io.tempo(), s.lui.tempo(), 2, false, true), riga("KM/H", s.io.v_quarto, s.lui.v_quarto, 1, false, true);
    trattini();
    std::string motivo;
    if (s.ritirato) motivo = "RITIRATO";
    else if (s.io.rossa) motivo = "ROSSA: PARTITO " + numero(-s.io.reazione, 3) + " S PRIMA DEL VERDE";
    else if (s.io.invasa) motivo = "USCITO DALLA TUA CORSIA";
    else if (s.contro && s.lui.rossa) motivo = s.chi + " HA PRESO LA ROSSA";
    else if (s.contro && s.lui.invasa) motivo = s.chi + " HA PERSO LA CORSIA";
    else if (!s.io.valida()) motivo = "NON SEI ARRIVATO";
    else if (s.contro && s.lui.valida()) {
        const double scarto = std::abs(s.io.al_traguardo - s.lui.al_traguardo);
        motivo = std::string(s.vinta ? "DAVANTI PER " : "DIETRO PER ") + numero(scarto, 3) + " S, " + numero(scarto * (s.vinta ? s.lui.v_quarto : s.io.v_quarto) / 3.6, 1) + " METRI";
        if (s.vinta == (s.io.tempo() > s.lui.tempo())) motivo += ", PER LA PARTENZA";
    } else motivo = s.soldi.record ? "" : "RECORD " + numero(auto_().primato(s.marca).s, 2) + " S";
    if (!motivo.empty()) piccolo_.disegna(t, cx, y, motivo, nero, Allinea::centro), y += 14;
    if (*a_parte(s.marca)) piccolo_.disegna(t, cx, y, a_parte(s.marca), LUCI * 16 + 3, Allinea::centro), y += 14;
    if (s.soldi.record) piccolo_.disegna(t, cx, y, "NUOVO RECORD PER QUEST'AUTO", LUCI * 16 + 3, Allinea::centro), y += 14;
    if (s.contro) {
        const auto soldi = [&](const std::string& nome, int v) {
            piccolo_.disegna(t, q.x + 18, y, nome, grigio), piccolo_.disegna(t, xb, y, (v < 0 ? "-$" : "$") + std::to_string(std::abs(v)), nero, Allinea::destra), y += 13;
        };
        if (s.soldi.borsa) soldi(!s.vinta ? "PREMIO DI PRESENZA" : s.soldi.prima_volta ? "BORSA, PRIMA VITTORIA" : "BORSA", s.soldi.borsa);
        if (s.soldi.posta) soldi(s.vinta ? "POSTA DI " + s.chi : "LA TUA POSTA", s.soldi.posta);
        if (s.libretto) piccolo_.disegna(t, q.x + 18, y, !s.vinta ? "CEDUTA" : s.ripresa ? "RIPRESA" : "VINTA", LUCI * 16 + 3), piccolo_.disegna(t, xb, y, grande_scritto((s.vinta ? s.sua : s.mia).tipo->modello.nome), nero, Allinea::destra), y += 13;
        timbro(t, q, s.vinta ? "VINTA" : "PERSA", s.vinta);
    }
}

// Il certificato di proprietà della California era davvero rosa: «pink slip»
void Garage::foglio_rosa(Tela& t, int x, int y, const Esemplare& e, const std::string& proprietario, const Tinte& tinte, bool firmato, double t400) {
    constexpr int w = 330, h = 336;
    const auto rosa = [](int k) { return static_cast<std::uint8_t>(VERNICE_C * 16 + k); };
    const std::uint8_t nero = rosa(0), scritto = rosa(2), stampa = rosa(5), penna = MARE * 16 + 3;
    for (int j = 0; j < h; ++j)
        for (int i = 0; i < w; ++i) if ((i + j) % 2 && y + j + 6 < QUADRO) t.pixel(x + i + 6, y + j + 6, ombra_[t.at(x + i + 6, y + j + 6)]);
    for (int j = 0; j < h; ++j)
        for (int i = 0; i < w; ++i) {           // carta con la filigrana: onde fini, più fitte nel riquadro della foto
            const int onda = I(3 * std::sin((i + j * 0.6) * 0.09) + 2 * std::sin((i - j) * 0.05));
            t.pixel(x + i, y + j, rosa(((j + onda) % 7 + 7) % 7 == 0 && (i % 3) ? 13 : 14));
        }
    // la cornice a greca, come sui titoli di borsa
    t.cornice(x + 3, y + 3, w - 6, h - 6, stampa), t.cornice(x + 11, y + 11, w - 22, h - 22, stampa);
    for (int i = 0; i < 2 * (w + h); ++i) {
        const auto punto = [&](int a, int lungo, bool verticale, int fisso) { if (a >= 5 && a < lungo - 5) { const int k = a % 8, z = k < 4 ? k : 7 - k; verticale ? t.pixel(x + fisso + z, y + a, rosa(9)) : t.pixel(x + a, y + fisso + z, rosa(9)); } };
        if (i < w) punto(i, w, false, 5), punto(i, w, false, h - 10);
        if (i < h) punto(i, h, true, 5), punto(i, h, true, w - 10);
    }
    const int cx = x + w / 2;
    piccolo_.disegna(t, cx, y + 19, "STATE OF CALIFORNIA", scritto, Allinea::centro);
    grande_.disegna(t, cx, y + 29, "LIBRETTO", nero, Allinea::centro);
    piccolo_.disegna(t, cx, y + 60, "CERTIFICATO DI PROPRIETÀ DEL VEICOLO", scritto, Allinea::centro);
    // la foto dell'auto di fianco
    const Rettangolo f{x + 22, y + 74, w - 44, 84};
    for (int j = 0; j < f.h; ++j) t.linea_orizzontale(f.x, f.x + f.w - 1, f.y + j, static_cast<std::uint8_t>(j > f.h - 18 ? ASFALTO * 16 + 5 : CIELO * 16 + 5 + j * 9 / f.h));
    auto& foglio = fogli_[e.tipo->id];
    if (!foglio) foglio = fogli_di(e.tipo->id);
    const auto s = foglio->scegli(false, 90, scala_sprite::misura(3));
    const Vignetta& sagoma = s.vista->scocca;
    Posa_sprite p;
    p.scala = std::min({1.0f, static_cast<float>(f.w - 10) / static_cast<float>(sagoma.w), static_cast<float>(f.h - 12) / static_cast<float>(sagoma.ay)});
    p.x = static_cast<float>(cx) + (static_cast<float>(sagoma.ax) - static_cast<float>(sagoma.w) / 2) * p.scala, p.y = static_cast<float>(f.y + f.h - 8);
    incolla(t, *s.foglio, s.vista->ruote(e.ruote()), p, tinte, ombra_), incolla(t, *s.foglio, s.vista->cassa(false, e.capote()), p, tinte, ombra_);
    t.cornice(f.x - 1, f.y - 1, f.w + 2, f.h + 2, nero);
    // le righe battute a macchina
    int extra = 0;
    for (std::size_t i = 0; i < e.scorte.size(); ++i) for (std::size_t k = 1; k < e.scorte[i].size(); ++k) extra += e.scorte[i][k];
    const std::pair<const char*, std::string> righe[] = {{"VEICOLO", grande_scritto(e.tipo->modello.nome)}, {"TARGA", e.tipo->modello.targa}, {"COLORE", grande_scritto(e.colore)},
        {"PEZZI SPECIALI", extra ? std::to_string(extra) + ", PASSANO CON L'AUTO" : "NESSUNO"}, {"400 METRI", t400 > 0 ? numero(t400, 1) + " S" : "…"}, {"PROPRIETARIO", proprietario}};
    int r = y + 170;
    for (const auto& [nome, valore] : righe) {
        piccolo_.disegna(t, x + 22, r, nome, stampa), piccolo_.disegna(t, x + 110, r, valore, nero);
        for (int i = x + 108; i < x + w - 22; i += 2) t.pixel(i, r + 10, rosa(8));
        r += 17;
    }
    // il sigillo dello Stato, a secco, e la firma
    const int sx = x + w - 58, sy = y + h - 48;
    for (int a = 0; a < 240; ++a) {
        const double g = a * PI / 120, raggio = 27 + (a % 10 < 5 ? 2 : 0);
        t.pixel(sx + I(raggio * std::cos(g)), sy + I(raggio * std::sin(g)), rosa(9)), t.pixel(sx + I(22 * std::cos(g)), sy + I(22 * std::sin(g)), rosa(9));
        const double stella = 8 + 9 * std::abs(std::fmod(g * 5 / (2 * PI) + 0.75, 1.0) - 0.5) * 2;   // la stella solitaria a cinque punte
        if (a % 2) t.pixel(sx + I(stella * std::cos(g)), sy + I(stella * std::sin(g)), rosa(8));
    }
    piccolo_.disegna(t, x + 22, y + h - 34, "FIRMA", stampa), doppio_.disegna(t, x + 56, y + h - 41, "X", penna), t.linea_orizzontale(x + 54, x + w - 96, y + h - 25, scritto);
    if (!firmato) return;
    std::uint32_t seme = 7;                      // ognuno ha la sua firma: occhielli a mano libera, sempre gli stessi
    for (const char c : proprietario) seme = caso(seme * 31 + static_cast<std::uint8_t>(c));
    const int lettere = 5 + static_cast<int>(seme % 3), base = y + h - 31;
    double u = x + 78;
    int px = 0, py = 0;
    for (int k = 0; k < lettere; ++k) {          // ogni lettera è un giro di penna: alto e largo a caso, la prima il doppio, l'ultima scappa via in una riga
        const std::uint32_t q = caso(seme + static_cast<std::uint32_t>(k) * 7919);
        const double alta = k == 0 ? 15 : q % 4 == 0 ? 11 : 3.5 + q % 3, larga = k == 0 ? 9 : 2 + (q >> 5) % 4, passo = k == 0 ? 17 : 8 + (q >> 9) % 6;
        const bool sotto = k && (q >> 13) % 4 == 0;   // una g, una y
        for (int i = 0; i <= 24; ++i) {
            const double a = i * PI / 12, cx_ = u + passo * i / 24 + larga * std::sin(a);
            const int qx = I(cx_), qy = base - I((sotto ? -0.8 : 1.0) * alta * (1 - std::cos(a)) / 2 + (u - x - 78) * 0.05);
            if (k || i) t.linea(px, py, qx, qy, penna);
            if (i > 12 && !sotto) t.pixel(qx + 1, qy, penna);   // in discesa la penna preme
            px = qx, py = qy;
        }
        u += passo;
    }
    t.linea(px, py, px + 26, py - 5, penna), t.linea(px + 26, py - 5, px - 60, py + 5, penna);
}

void Garage::disegna_firma(Tela& t) {
    const Esemplare &io = auto_(), &lei = sua();
    const Rivale& r = *sfidante();
    const bool tua = !partita_.libretti[r.id].presi.empty();
    for (int y = SCENA; y < QUADRO; ++y) for (int x = 0; x < W; ++x) t.pixel(x, y, ombra_[t.at(x, y)]);
    foglio_rosa(t, 112, SCENA + 14, io, "TU", tinte_, false, banco_.chiedi(io.chiave(io.montati), io.scheda(io.montati)).t400);
    foglio_rosa(t, 518, SCENA + 14, lei, r.nome, tinte_auto(palette_, lei.tipo->modello, lei.colore, VERNICE_B, lei.veste(lei.stile)), true, banco_.chiedi(lei.chiave(lei.montati), lei.scheda(lei.montati)).t400);
    doppio_.disegna(t, W / 2, 414, tua ? r.nome + " HA GIÀ FIRMATO. SE VINCI TI RIPRENDI L'AUTO, SE PERDI GLIENE LASCI UN'ALTRA" : r.nome + " HA GIÀ FIRMATO. CHI ARRIVA PRIMO TORNA A CASA CON TUTTE E DUE", tinta::SABBIA, Allinea::centro);
    piccolo_.disegna(t, W / 2, 438, "I PEZZI NELLE SCORTE PASSANO CON L'AUTO. DALLA PRIMA GIALLA IN POI RITIRARSI È PERDERE. UN'AUTO PERSA SI PUÒ RIPRENDERE, CORRENDO", tinta::GRIGIO, Allinea::centro);
    for (const bool si : {false, true}) {
        const Rettangolo b{si ? 490 : 270, 456, 200, 42};
        const bool qui = si == si_;
        t.rettangolo_pieno(b.x, b.y, b.w, b.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(b.x, b.y, b.w, b.h, qui ? tinta::TURCHESE : tinta::FUMO);
        if (qui) t.cornice(b.x + 1, b.y + 1, b.w - 2, b.h - 2, tinta::TURCHESE);
        doppio_.disegna(t, b.x + b.w / 2, b.y + 14, si ? "FIRMA E CORRI" : "NON FIRMO", qui ? tinta::AVORIO : si ? tinta::ARANCIO : tinta::SABBIA, Allinea::centro);
        zona(b, [this, si] { si_ = si, premi(Tasto::conferma); });
    }
    aiuto(t, "{sinistra}{destra} SCEGLI   {conferma} CONFERMA   {indietro} LASCIA STARE");
}

void Garage::in_posa(Tela& t, const Esemplare& chi, const Tinte& tinte, float gradi, int bordo, float misura, int terra) {
    auto& foglio = fogli_[chi.tipo->id];
    if (!foglio) foglio = fogli_di(chi.tipo->id);
    const auto s = foglio->scegli(false, gradi, misura);
    const auto basso = ribasso(chi.tipo->catalogo, chi.montati);
    Posa_sprite p;
    const Vignetta& v = s.vista->scocca;
    p.x = static_cast<float>(bordo == 0 ? W / 2 - v.w / 2 + v.ax : gradi > 0 ? bordo - v.w + v.ax : bordo + v.ax), p.y = static_cast<float>(terra);
    incolla(t, *s.foglio, s.vista->ruote(chi.ruote()), p, tinte, ombra_);
    p.y += static_cast<float>(std::lround(0.5 * (basso[0] + basso[1]) * static_cast<double>(misura)));
    p.pende = std::clamp(static_cast<float>((basso[0] - basso[1]) / chi.tipo->scheda.telaio.passo) * (gradi > 0 ? 1.0f : -1.0f), -0.08f, 0.08f);
    incolla(t, *s.foglio, s.vista->cassa(true, chi.capote()), p, tinte, ombra_);
}

// Chi si sfida: serio, chiude gli occhi ogni tanto, muove la bocca finché parla. esito: 0 prima della corsa, 1 se ha perso, -1 se ha vinto
void Garage::ritratto(Tela& t, const Rivale& r, const Esemplare& lei, const std::string& frase, int esito, const std::string& nota, std::uint8_t tono) {
    const Rettangolo q{W - 16 - 172, SCENA + 14, 172, 170};
    const double da = tempo_ - parla_da_;
    const std::size_t detti = static_cast<std::size_t>(std::max(0.0, da) * 42);
    std::string umore = esito ? (esito > 0 ? "storto" : "ride") : "serio";
    if (detti < frase.size()) { if (static_cast<int>(da * 9) % 2) umore = "parla"; }
    else if (umore != "ride" && std::fmod(tempo_, 3.7) < 0.14) umore = "chiusi";
    Posa_sprite p;                              // dietro c'è il suo posto: il drive-in, l'officina, la costa
    p.x = static_cast<float>(q.x + q.w / 2), p.y = static_cast<float>(q.y + q.h - 2);
    if (!volti_.ha(r.id + "_fondo") || !volti_.ha(r.id + "_" + umore)) {   // una mod può aggiungere un pilota senza ritratto: c'è la sua iniziale
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::NOTTE), grande_.disegna(t, q.x + q.w / 2, q.y + q.h / 2 - 14, r.nome.substr(0, 1), tinta::TURCHESE, Allinea::centro);
    } else volti_.incolla(t, volti_.trova(r.id + "_fondo"), 1, p, tinte_uguali(), ombra_), volti_.incolla(t, volti_.trova(r.id + "_" + umore), 1, p, tinte_uguali(), ombra_);
    t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.cornice(q.x + 1, q.y + 1, q.w - 2, q.h - 2, tinta::INCHIOSTRO);
    const Rettangolo b = esito ? Rettangolo{16, SCENA + 14, 300, 170} : Rettangolo{340, SCENA + 14, W - 16 - 172 - 8 - 340, 170};
    t.rettangolo_pieno(b.x, b.y, b.w, b.h, tinta::INCHIOSTRO), t.cornice(b.x, b.y, b.w, b.h, tinta::FUMO), t.linea_orizzontale(b.x, b.x + b.w - 1, b.y, tinta::SABBIA);
    grande_.disegna(t, b.x + 14, b.y + 10, r.nome, tinta::SABBIA);
    piccolo_.disegna(t, b.x + 14, b.y + 42, r.detto, tinta::GRIGIO);
    if (!nota.empty()) piccolo_.disegna(t, b.x + b.w - 12, b.y + 14, nota, tono, Allinea::destra);
    const std::string mezzo = grande_scritto(lei.tipo->modello.nome);
    const bool ci_sta = doppio_.misura(mezzo) < b.w - 24;
    (ci_sta ? doppio_ : piccolo_).disegna(t, b.x + 14, b.y + (ci_sta ? 56 : 60), mezzo, tinta::AVORIO);
    int y = b.y + 80;
    std::size_t resta = detti;
    for (const std::string& riga : a_capo(doppio_, frase, b.w - 26)) {   // la frase esce una lettera alla volta, senza cambiare gli a capo
        std::size_t n = std::min(resta, riga.size());
        while (n < riga.size() && (static_cast<unsigned char>(riga[n]) & 0xC0) == 0x80) ++n;
        doppio_.disegna(t, b.x + 14, y, riga.substr(0, n), tinta::TURCHESE), y += 17;
        resta -= std::min(resta, riga.size() + 1);
    }
}

// Chi si può sfidare, sette alla volta con chi è scelto in mezzo; l'ultima casella è sempre il cronometro
void Garage::fila(Tela& t) {
    const std::string luogo = dove();
    const bool lassu = !luogo.empty();
    const auto vinto = [&](const Rivale& x) { return lassu ? partita_.diario.di("", luogo + "_vinte:" + x.id) > 0 : partita_.battuto(x.id); };
    const auto borsa = [&](const Rivale& x) { return lassu ? x.colletta(luogo) : x.borsa; };
    const int n = static_cast<int>(piloti_.size()) + 1, visti = std::min(n - 1, 7), primo = std::clamp(static_cast<int>(chi_) - visti / 2, 0, n - 1 - visti);
    for (int k = 0; k <= visti; ++k) {
        const int i = k < visti ? primo + k : n - 1;
        const Rettangolo c{16 + k * 117, 408, 111, 42};
        const bool qui = static_cast<std::size_t>(i) == chi_, crono = i == n - 1, fatto = !crono && vinto(piloti_[static_cast<std::size_t>(i)]);
        const auto l = crono ? partita_.libretti.end() : partita_.libretti.find(piloti_[static_cast<std::size_t>(i)].id);
        const bool tua = !lassu && l != partita_.libretti.end() && !l->second.presi.empty();
        t.rettangolo_pieno(c.x, c.y, c.w, c.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE);
        if (qui) t.cornice(c.x, c.y, c.w, c.h, tinta::TURCHESE), t.cornice(c.x + 1, c.y + 1, c.w - 2, c.h - 2, tinta::TURCHESE);
        doppio_.disegna(t, c.x + 9, c.y + 7, crono ? "DA SOLI" : piloti_[static_cast<std::size_t>(i)].nome, qui ? tinta::AVORIO : tinta::SABBIA);
        piccolo_.disegna(t, c.x + 9, c.y + 27, crono ? (stanza_ == Stanza::collina ? "CAPOSQUADRA" : stanza_ == Stanza::acquedotto ? "IL GUARDIANO" : stanza_ == Stanza::alto ? "IL CORRIERE" : lassu ? "LA STRADALE" : "CRONOMETRO") : tua ? "HA LA TUA AUTO" : (lassu ? "COLLETTA $" : "BORSA $") + std::to_string(borsa(piloti_[static_cast<std::size_t>(i)]) / (fatto ? 4 : 1)), tua ? tinta::ARANCIO : tinta::GRIGIO);
        if (fatto) t.rettangolo_pieno(c.x + c.w - 11, c.y + 6, 5, 5, tinta::VERDE);
        if (!scontrino_ && !cronaca_) zona(c, [this, i] { chi_ = static_cast<std::size_t>(i), parla_da_ = tempo_; });
    }
    if (n - 1 > visti) {                        // una tacca per rivale, dal più debole al più forte: battuti, da battere, e dove si è
        const int largo = visti * 117 - 6;
        for (int i = 0; i < n - 1; ++i) {
            const int x = 16 + i * largo / (n - 1), x2 = 16 + (i + 1) * largo / (n - 1);
            t.rettangolo_pieno(x, 453, x2 - x - 2, 3, static_cast<std::size_t>(i) == chi_ ? tinta::AVORIO : vinto(piloti_[static_cast<std::size_t>(i)]) ? tinta::VERDE : i >= primo && i < primo + visti ? tinta::FUMO : tinta::BOTTIGLIA);
        }
    }
}

void Garage::disegna_pista(Tela& t) {
    const Esemplare& e = scontrino_ ? scontrino_->mia : auto_();   // finché c'è lo scontrino, in scena restano le auto che hanno corso
    const Rivale* r = sfidante();
    const Esemplare* lei = !r ? nullptr : scontrino_ ? &scontrino_->sua : &sua();
    if (scontrino_) tinte_ = tinte_auto(palette_, e.tipo->modello, e.colore, VERNICE_A, e.veste(e.stile));
    fascia(t, "PACIFIC DRAGSTRIP");
    // il rettilineo vero, visto dal bordo: le due auto stanno muso contro muso nella corsia di qua
    const auto lunga = [](const Esemplare& x) { return static_cast<float>(x.tipo->scheda.telaio.lunghezza); };
    const float insieme = lunga(e) + (r ? lunga(*lei) : 0.0f), misura = scala_sprite::misura(insieme * scala_sprite::misura(1) > W - 64 ? 2 : 1), via = Pista::PARTENZA - 11.0f;
    Sguardo g;
    g.campo = {0, SCENA, W, QUADRO - SCENA};
    g.cx = W / 2, g.dir = static_cast<float>(PI) / 2, g.pos = dritto_->punto_a(via, -Pista::CORSIA - g.focale / misura), g.pos.z = dritto_->in(1).p.z + scala_sprite::QUOTA_BASSA;
    g.orizzonte = static_cast<float>(TERRA_Y) - scala_sprite::QUOTA_BASSA * misura;
    Luogo::Segnali segnali;
    segnali.folla = scontrino_ ? 0.9f : 0.2f;
    pista_->segnali(segnali);
    const auto posa = [&](const Esemplare& chi, const Tinte& tinte, float gradi, int bordo) { in_posa(t, chi, tinte, gradi, bordo, misura, TERRA_Y); };
    std::vector<Luogo::Comparsa> scena;
    scena.push_back({via, [&](Tela&, int) {
        if (r) {
            posa(*lei, tinte_auto(palette_, lei->tipo->modello, lei->colore, VERNICE_B, lei->veste(lei->stile)), 90, W - 12);
        }
        posa(e, tinte_, -90, r ? 12 : 0);
    }});
    pista_->disegna_fianco(t, g, via, g.pos.y, tempo_, ombra_, std::move(scena));

    if (firma_) return disegna_firma(t);
    if (!scontrino_) confronto(t);
    const auto patto = partita_.libretti.find(r ? r->id : "");
    const bool ha_la_mia = patto != partita_.libretti.end() && !patto->second.presi.empty(), riserva = !ha_la_mia && patto != partita_.libretti.end() && patto->second.ceduto;
    if (r) {
        const bool palio = scontrino_ && scontrino_->libretto;
        const std::string& frase = !scontrino_ ? (ha_la_mia ? r->ha_la_tua : riserva ? r->rivuole : r->sfida) : scontrino_->vinta ? (palio && !scontrino_->ripresa ? r->cede : r->perde) : palio ? r->prende : r->vince;
        std::string nota;
        std::uint8_t tono = tinta::VERDE;
        if (!scontrino_ && (ha_la_mia || riserva)) nota = ha_la_mia ? "CORRE CON LA TUA AUTO" : "CORRE CON LA RISERVA", tono = ha_la_mia ? tinta::ARANCIO : tinta::GRIGIO;
        else if (partita_.battuto(r->id)) nota = "GIÀ BATTUTO";
        ritratto(t, *r, *lei, frase, scontrino_ ? scontrino_->vinta ? 1 : -1 : 0, nota, tono);
    }
    if (scontrino_) scontrino(t);

    fila(t);
    if (scontrino_) return zona({0, SCENA, W, ALTEZZA_TELA - SCENA}, [this] { premi(Tasto::conferma); }), aiuto(t, "{conferma} CONTINUA");
    if (r) {
        const int massimo = tetto(), messi = posta(), scelta = scelta_posta();
        const std::string niente = niente_libretto();
        doppio_.disegna(t, 18, 466, "POSTA", tinta::TURCHESE);
        for (std::size_t i = 0; i < POSTE.size(); ++i) {
            const Rettangolo c{92 + static_cast<int>(i) * 70, 460, 64, 26};
            const bool si = POSTE[i] <= massimo && POSTE[i] <= partita_.cassa, qui = si && static_cast<int>(i) == scelta;
            t.rettangolo_pieno(c.x, c.y, c.w, c.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE);
            if (qui) t.cornice(c.x, c.y, c.w, c.h, tinta::TURCHESE);
            doppio_.disegna(t, c.x + c.w / 2, c.y + 6, "$" + std::to_string(POSTE[i]), qui ? tinta::AVORIO : si ? tinta::SABBIA : tinta::BOTTIGLIA, Allinea::centro);
            if (si) zona(c, [this, i] { posta_ = static_cast<int>(i); });
        }
        {
            const Rettangolo c{92 + LIBRETTO * 70, 460, 112, 26};
            const bool si = niente.empty(), qui = scelta == LIBRETTO;
            t.rettangolo_pieno(c.x, c.y, c.w, c.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE);
            if (qui) t.cornice(c.x, c.y, c.w, c.h, tinta::ARANCIO);
            doppio_.disegna(t, c.x + c.w / 2, c.y + 6, "LIBRETTO", qui ? tinta::AVORIO : si ? tinta::ARANCIO : tinta::BOTTIGLIA, Allinea::centro);
            if (si) zona(c, [this] { posta_ = LIBRETTO; });
        }
        const bool gia = partita_.battuto(r->id);
        std::string conto = !accetta() ? "PRIMA NE VANNO BATTUTI " + std::to_string(r->servono) : massimo < 0 ? "SI PREPARANO LE AUTO…" : scelta == LIBRETTO ? (ha_la_mia ? "SE VINCI TORNA TUA" : "SE VINCI È TUA") + std::string(", SE PERDI È SUA") : "SE VINCI +$" + std::to_string((gia ? r->borsa / 4 : r->borsa) + messi) + "   SE PERDI " + (messi > economia().presenza ? "-$" : "+$") + std::to_string(std::abs(economia().presenza - messi));
        doppio_.disegna(t, W - 18, 466, conto, accetta() ? tinta::AVORIO : tinta::ARANCIO, Allinea::destra);
        if (scelta == LIBRETTO) piccolo_.disegna(t, 18, 494, "CI SI GIOCA L'AUTO, CON TUTTI I PEZZI NELLE SCORTE. DALLA PRIMA GIALLA IN POI CHI SI RITIRA HA PERSO", tinta::ARANCIO);
        else if (niente.empty()) piccolo_.disegna(t, 18, 494, r->nome + (ha_la_mia ? " TI DÀ LA RIVINCITA: PER RIPRENDERTI L'AUTO PUNTA IL LIBRETTO" : " ACCETTEREBBE DI GIOCARSI L'AUTO: PUNTA IL LIBRETTO"), tinta::VERDE);
        else if (gia && massimo >= CI_STA) piccolo_.disegna(t, 18, 494, niente, tinta::GRIGIO);
        else if (massimo >= 0 && massimo < 100) piccolo_.disegna(t, 18, 494, r->nome + (massimo == 0 ? " NON SCOMMETTE: QUEST'AUTO VA TROPPO PIÙ FORTE DELLA SUA" : " NON PUNTA PIÙ DI $" + std::to_string(massimo) + ": CONOSCE LA TUA AUTO"), tinta::ARANCIO);
        else piccolo_.disegna(t, 18, 494, "ALBERO A CINQUE GIALLE. CHI PARTE PRIMA DEL VERDE HA PERSO, CHI ARRIVA PRIMO HA VINTO. LA GARA PRENDE UN GIORNO", tinta::GRIGIO);
    } else {
        doppio_.disegna(t, 18, 466, "PROVA LIBERA CONTRO IL CRONOMETRO", tinta::AVORIO);
        piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI: SI CONSUMA SOLO BENZINA. IL TEMPO MIGLIORE RESTA SCRITTO", tinta::GRIGIO);
    }
    aiuto(t, "{sinistra}{destra} RIVALE   {su}{giu} POSTA   {conferma} IN GRIGLIA   {indietro} PIAZZALE");
}

}  // namespace octane
