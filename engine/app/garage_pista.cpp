// La stanza della pista: si sceglie contro chi correre e che cosa mettere sul tavolo, e dopo la gara si legge lo scontrino del cronometrista
#include <algorithm>
#include <cmath>
#include <stdexcept>

#include "garage.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400;
constexpr std::array<int, 5> POSTE{0, 10, 25, 50, 100};
constexpr int TERRA_Y = 378;                    // dove poggiano le ruote, in pixel
}  // namespace

void Garage::sfida(const std::string& chi) {
    chi_ = 0;
    while (chi_ < piloti_.size() && piloti_[chi_].id != chi) ++chi_;
    if (chi_ == piloti_.size() && chi != "cronometro") throw std::runtime_error("pilota sconosciuto «" + chi + "»");
}

bool Garage::accetta() const {
    const Rivale* r = sfidante();
    if (!r) return true;
    const auto altri = std::count_if(partita_.battuti.begin(), partita_.battuti.end(), [&](const std::string& b) { return b != r->id; });
    return altri >= r->servono;
}

int Garage::tetto() const {
    const Rivale* r = sfidante();
    if (!r) return 0;
    const Esemplare& e = auto_();
    const Numeri mio = banco_.chiedi(e.chiave(e.montati), e.scheda(e.montati)), suo = banco_.chiedi(r->auto_.chiave(r->auto_.montati), r->auto_.scheda(r->auto_.montati));
    return mio.pronti && suo.pronti ? posta_massima(mio.t400, suo.t400) : -1;
}

int Garage::posta() const {
    const int massimo = std::min(tetto(), partita_.cassa);
    int p = 0;
    for (int i = 0; i <= posta_; ++i) if (POSTE[static_cast<std::size_t>(i)] <= massimo) p = POSTE[static_cast<std::size_t>(i)];
    return p;
}

void Garage::premi_pista(Tasto t) {
    if (scontrino_) {                           // qualunque tasto strappa il foglietto
        if (t == Tasto::conferma || t == Tasto::indietro) scontrino_.reset(), parla_da_ = tempo_;
        return;
    }
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::su ? 1 : t == Tasto::giu ? -1 : 0;
    const int n = static_cast<int>(piloti_.size()) + 1;
    if (oriz) chi_ = static_cast<std::size_t>((static_cast<int>(chi_) + oriz + n) % n), parla_da_ = tempo_;
    if (vert && sfidante()) {
        const int prima = posta(), tetto_ora = tetto();
        posta_ = std::clamp(posta_ + vert, 0, static_cast<int>(POSTE.size()) - 1);
        if (vert > 0 && posta() == prima && tetto_ora >= 0 && POSTE[static_cast<std::size_t>(posta_)] > prima) {
            --posta_;
            avvisa(partita_.cassa < tetto_ora ? "DI PIÙ IN CASSA NON C'È" : sfidante()->nome + " NON PUNTA DI PIÙ CONTRO QUEST'AUTO", true);
        }
    }
    if (t == Tasto::indietro) stanza_ = Stanza::piazzale;
    if (t != Tasto::conferma) return;
    if (!accetta()) return avvisa(sfidante()->nome + " CORRE SOLO CON CHI NE HA BATTUTI " + std::to_string(sfidante()->servono), true);
    if (auto_().benzina < 0.5) return avvisa("SERBATOIO VUOTO: IN OFFICINA, BENZINA", true);
    if (sfidante() && tetto() < 0) return avvisa("UN MOMENTO: SI PREPARANO LE AUTO", false);
    uscita_ = Uscita::gara;
}

void Garage::risultato(const Gara& g) {
    stanza_ = Stanza::pista, parla_da_ = tempo_;
    const int messi = posta();                  // prima di toccare la cassa e l'auto
    partita_.torna(g.guida());
    const Rivale* r = sfidante();
    if (g.fase() == Gara::Fase::in_linea) return avvisa("RITIRATO PRIMA DEL VIA: NESSUNO HA CORSO", false);
    Scontrino s;
    s.io = g.mio(), s.lui = g.suo(), s.contro = r != nullptr, s.chi = r ? r->nome : "", s.ritirato = !g.finita();
    s.vinta = !s.ritirato && g.vinta();
    const double tempo = s.io.valida() ? s.io.tempo() : 0;
    if (r) s.soldi = partita_.corsa(r->id, r->borsa, messi, s.vinta, tempo, s.io.v_quarto);
    else s.soldi.record = partita_.cronometro(tempo, s.io.v_quarto);
    s.numero = partita_.vinte + partita_.perse;
    scontrino_ = s;
}

// ---------------------------------------------------------------- disegno

void Garage::confronto(Tela& t) {
    const Esemplare& e = auto_();
    const Rivale* r = sfidante();
    const Rettangolo q{16, SCENA + 14, 312, 170};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.linea_orizzontale(q.x, q.x + q.w - 1, q.y, tinta::TURCHESE);
    const Numeri io = banco_.chiedi(e.chiave(e.montati), e.scheda(e.montati)), lui = r ? banco_.chiedi(r->auto_.chiave(r->auto_.montati), r->auto_.scheda(r->auto_.montati)) : Numeri{};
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
    piccolo_.disegna(t, q.x + 14, y + 11, e.record > 0 ? "IL TUO RECORD " + numero(e.record, 2) + " S A " + numero(e.record_kmh) + " KM/H" : "CON QUEST'AUTO NON HAI ANCORA UN TEMPO", tinta::GRIGIO);
}

// Lo scontrino del cronometrista: carta, due colonne, il timbro
void Garage::scontrino(Tela& t) {
    const Scontrino& s = *scontrino_;
    const std::uint8_t carta = NEUTRO * 16 + 14, piega = NEUTRO * 16 + 12, nero = ASFALTO * 16 + 2, grigio = NEUTRO * 16 + 5;
    const Rettangolo q{330, SCENA + 10, 300, 342};
    for (int j = 0; j < q.h; ++j) {             // l'ombra a scacchiera, e il bordo strappato in alto e in basso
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
    } else motivo = s.soldi.record ? "" : "RECORD " + numero(auto_().record, 2) + " S";
    if (!motivo.empty()) piccolo_.disegna(t, cx, y, motivo, nero, Allinea::centro), y += 14;
    if (s.soldi.record) piccolo_.disegna(t, cx, y, "NUOVO RECORD PER QUEST'AUTO", LUCI * 16 + 3, Allinea::centro), y += 14;
    if (s.contro) {
        const auto soldi = [&](const std::string& nome, int v) {
            piccolo_.disegna(t, q.x + 18, y, nome, grigio), piccolo_.disegna(t, xb, y, (v < 0 ? "-$" : "$") + std::to_string(std::abs(v)), nero, Allinea::destra), y += 13;
        };
        if (s.soldi.borsa) soldi(!s.vinta ? "PREMIO DI PRESENZA" : s.soldi.prima_volta ? "BORSA, PRIMA VITTORIA" : "BORSA", s.soldi.borsa);
        if (s.soldi.posta) soldi(s.vinta ? "POSTA DI " + s.chi : "LA TUA POSTA", s.soldi.posta);
        // il timbro: cornice doppia a inchiostro, un po' consumata
        const std::string esito = s.vinta ? "VINTA" : "PERSA";
        const std::uint8_t inchiostro = s.vinta ? CIPRESSO * 16 + 8 : LUCI * 16 + 2;
        const int larga = grande_.misura(esito) + 24, ty = q.y + q.h - 52;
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
}

void Garage::disegna_pista(Tela& t) {
    const Esemplare& e = auto_();
    const Rivale* r = sfidante();
    fascia(t, "PACIFIC DRAGSTRIP");
    // il rettilineo vero, visto dal bordo: le due auto stanno muso contro muso nella corsia di qua
    const auto lunga = [](const Esemplare& x) { return static_cast<float>(x.tipo->scheda.telaio.lunghezza); };
    const float insieme = lunga(e) + (r ? lunga(r->auto_) : 0.0f), misura = scala_sprite::misura(insieme * scala_sprite::misura(1) > W - 20 ? 2 : 1), via = Pista::PARTENZA - 11.0f;
    Sguardo g;
    g.campo = {0, SCENA, W, QUADRO - SCENA};
    g.cx = W / 2, g.dir = static_cast<float>(PI) / 2, g.pos = dritto_->punto_a(via, -Pista::CORSIA - g.focale / misura), g.pos.z = dritto_->in(1).p.z + scala_sprite::QUOTA_BASSA;
    g.orizzonte = static_cast<float>(TERRA_Y) - scala_sprite::QUOTA_BASSA * misura;
    Luogo::Segnali segnali;
    segnali.folla = scontrino_ ? 0.9f : 0.2f;
    pista_->segnali(segnali);
    const auto posa = [&](const Esemplare& chi, const Tinte& tinte, float gradi, int x) {
        auto& foglio = fogli_[chi.tipo->id];
        if (!foglio) foglio = fogli_di(chi.tipo->id);
        const auto s = foglio->scegli(false, gradi, misura);
        const auto basso = ribasso(chi.tipo->catalogo, chi.montati);
        Posa_sprite p;
        p.x = static_cast<float>(x), p.y = TERRA_Y;
        incolla(t, *s.foglio, s.vista->ruote, p, tinte, ombra_);
        p.y += static_cast<float>(std::lround(0.5 * (basso[0] + basso[1]) * static_cast<double>(misura)));
        p.pende = std::clamp(static_cast<float>((basso[0] - basso[1]) / chi.tipo->scheda.telaio.passo) * (gradi > 0 ? 1.0f : -1.0f), -0.08f, 0.08f);
        incolla(t, *s.foglio, s.vista->scocca, p, tinte, ombra_);
    };
    std::vector<Luogo::Comparsa> scena;
    scena.push_back({via, [&](Tela&, int) {
        if (r) {
            std::string c = r->auto_.colore;
            if (r->auto_.tipo->id == e.tipo->id && c == e.colore)
                for (const auto& [n, x] : r->auto_.tipo->modello.colori) if (n != e.colore) c = n;
            posa(r->auto_, tinte_auto(palette_, r->auto_.tipo->modello, c, VERNICE_B), 90, W - 12 - I(lunga(r->auto_) * misura / 2));
        }
        posa(e, tinte_, -90, r ? 12 + I(lunga(e) * misura / 2) : W / 2);
    }});
    pista_->disegna_fianco(t, g, via, g.pos.y, tempo_, ombra_, std::move(scena));

    if (!scontrino_) confronto(t);
    if (r) {                                    // il ritratto: serio, chiude gli occhi ogni tanto, muove la bocca finché parla
        const Rettangolo q{W - 16 - 172, SCENA + 14, 172, 170};
        const std::string& frase = !scontrino_ ? r->sfida : scontrino_->vinta ? r->perde : r->vince;
        const double da = tempo_ - parla_da_;
        const std::size_t detti = static_cast<std::size_t>(std::max(0.0, da) * 42);
        std::string umore = scontrino_ ? (scontrino_->vinta ? "storto" : "ride") : "serio";
        if (detti < frase.size()) { if (static_cast<int>(da * 9) % 2) umore = "parla"; }
        else if (umore != "ride" && std::fmod(tempo_, 3.7) < 0.14) umore = "chiusi";
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, CIELO * 16 + 3);
        for (int y = q.y + 60; y < q.y + q.h; ++y)
            for (int x = q.x; x < q.x + q.w; ++x) {
                const int k = (y - q.y - 60) / 28;
                t.pixel(x, y, static_cast<std::uint8_t>(CIELO * 16 + 3 + k + ((y - q.y - 60) % 28 > 21 && (x + y) % 2)));
            }
        Posa_sprite p;
        p.x = static_cast<float>(q.x + q.w / 2), p.y = static_cast<float>(q.y + q.h - 2);
        volti_.incolla(t, volti_.trova(r->id + "_" + umore), 1, p, tinte_uguali(), ombra_);
        t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO), t.cornice(q.x + 1, q.y + 1, q.w - 2, q.h - 2, tinta::INCHIOSTRO);
        const Rettangolo b = scontrino_ ? Rettangolo{16, SCENA + 14, 300, 170} : Rettangolo{340, SCENA + 14, W - 16 - 172 - 8 - 340, 170};
        t.rettangolo_pieno(b.x, b.y, b.w, b.h, tinta::INCHIOSTRO), t.cornice(b.x, b.y, b.w, b.h, tinta::FUMO), t.linea_orizzontale(b.x, b.x + b.w - 1, b.y, tinta::SABBIA);
        grande_.disegna(t, b.x + 14, b.y + 10, r->nome, tinta::SABBIA);
        piccolo_.disegna(t, b.x + 14, b.y + 42, r->detto, tinta::GRIGIO);
        if (partita_.battuto(r->id)) piccolo_.disegna(t, b.x + b.w - 12, b.y + 14, "GIÀ BATTUTO", tinta::VERDE, Allinea::destra);
        const std::string mezzo = grande_scritto(r->auto_.tipo->modello.nome);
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
    if (scontrino_) scontrino(t);

    // sotto: chi si può sfidare
    const int n = static_cast<int>(piloti_.size()) + 1;
    for (int i = 0; i < n; ++i) {
        const Rettangolo c{16 + i * 117, 408, 111, 42};
        const bool qui = static_cast<std::size_t>(i) == chi_, crono = i == n - 1, fatto = !crono && partita_.battuto(piloti_[static_cast<std::size_t>(i)].id);
        t.rettangolo_pieno(c.x, c.y, c.w, c.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE);
        if (qui) t.cornice(c.x, c.y, c.w, c.h, tinta::TURCHESE), t.cornice(c.x + 1, c.y + 1, c.w - 2, c.h - 2, tinta::TURCHESE);
        doppio_.disegna(t, c.x + 9, c.y + 7, crono ? "DA SOLI" : piloti_[static_cast<std::size_t>(i)].nome, qui ? tinta::AVORIO : tinta::SABBIA);
        piccolo_.disegna(t, c.x + 9, c.y + 27, crono ? "CRONOMETRO" : "BORSA $" + std::to_string(fatto ? piloti_[static_cast<std::size_t>(i)].borsa / 4 : piloti_[static_cast<std::size_t>(i)].borsa), tinta::GRIGIO);
        if (fatto) t.rettangolo_pieno(c.x + c.w - 11, c.y + 6, 5, 5, tinta::VERDE);
        if (!scontrino_) zona(c, [this, i] { chi_ = static_cast<std::size_t>(i), parla_da_ = tempo_; });
    }
    if (scontrino_) return zona({0, SCENA, W, ALTEZZA_TELA - SCENA}, [this] { premi(Tasto::conferma); }), aiuto(t, "INVIO CONTINUA");
    if (r) {
        const int massimo = tetto(), messi = posta();
        doppio_.disegna(t, 18, 466, "POSTA", tinta::TURCHESE);
        for (std::size_t i = 0; i < POSTE.size(); ++i) {
            const Rettangolo c{92 + static_cast<int>(i) * 70, 460, 64, 26};
            const bool si = POSTE[i] <= massimo && POSTE[i] <= partita_.cassa, qui = si && POSTE[i] == messi;
            t.rettangolo_pieno(c.x, c.y, c.w, c.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE);
            if (qui) t.cornice(c.x, c.y, c.w, c.h, tinta::TURCHESE);
            doppio_.disegna(t, c.x + c.w / 2, c.y + 6, "$" + std::to_string(POSTE[i]), qui ? tinta::AVORIO : si ? tinta::SABBIA : tinta::BOTTIGLIA, Allinea::centro);
            if (si) zona(c, [this, i] { posta_ = static_cast<int>(i); });
        }
        const bool gia = partita_.battuto(r->id);
        std::string conto = !accetta() ? "PRIMA NE VANNO BATTUTI " + std::to_string(r->servono) : massimo < 0 ? "SI PREPARANO LE AUTO…" : "SE VINCI +$" + std::to_string((gia ? r->borsa / 4 : r->borsa) + messi) + "   SE PERDI " + (messi > Partita::PRESENZA ? "-$" : "+$") + std::to_string(std::abs(Partita::PRESENZA - messi));
        doppio_.disegna(t, W - 18, 466, conto, accetta() ? tinta::AVORIO : tinta::ARANCIO, Allinea::destra);
        if (massimo >= 0 && massimo < 100) piccolo_.disegna(t, 18, 494, r->nome + (massimo == 0 ? " NON SCOMMETTE: QUEST'AUTO VA TROPPO PIÙ FORTE DELLA SUA" : " NON PUNTA PIÙ DI $" + std::to_string(massimo) + ": CONOSCE LA TUA AUTO"), tinta::ARANCIO);
        else piccolo_.disegna(t, 18, 494, "ALBERO A CINQUE GIALLE. CHI PARTE PRIMA DEL VERDE HA PERSO, CHI ARRIVA PRIMO HA VINTO. LA GARA PRENDE UN GIORNO", tinta::GRIGIO);
    } else {
        doppio_.disegna(t, 18, 466, "PROVA LIBERA CONTRO IL CRONOMETRO", tinta::AVORIO);
        piccolo_.disegna(t, 18, 494, "NIENTE PREMI E NIENTE GIORNI PERSI: SI CONSUMA SOLO BENZINA. IL TEMPO MIGLIORE RESTA SCRITTO", tinta::GRIGIO);
    }
    aiuto(t, "DESTRA E SINISTRA RIVALE   SU E GIÙ POSTA   INVIO IN GRIGLIA   ESC PIAZZALE");
}

}  // namespace octane
