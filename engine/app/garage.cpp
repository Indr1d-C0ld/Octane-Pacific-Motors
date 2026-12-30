#include "garage.hpp"
#include "impostazioni.hpp"

#include <algorithm>
#include <cmath>
#include <cstdio>

#include "nucleo/motore.hpp"
#include "scritte.hpp"

namespace octane {

namespace {

const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400, PONTE_X = 436;   // il centro della botola in tools/stile/officina.py
constexpr float GIRO = 360.0f;

struct Bottone { const char *icona, *nome, *sotto; int larga; };
constexpr Bottone BOTTONI[] = {{"icona_ripara", "OFFICINA", "PEZZI E STILE", 150}, {"icona_camme", "BANCO", "MOTORE", 111}, {"icona_ponte", "PISTA", "LE SFIDE", 110}, {"icona_passo", "FUORI", "4 STRADE", 123},
                               {"icona_gomme", "STRADA", "SUL MARE", 123}, {"icona_testate", "LAVORA", "$50 AL DÌ", 123}, {"icona_giornale", "", "GIORNALE", 58}, {"icona_diario", "", "DIARIO", 58}, {"", "", "OPZIONI", 58}};   // senza nome: stretto, con la scritta sotto

constexpr int FUORI = 3;                     // il suo posto nella riga
constexpr Garage::Stanza STRADE[] = {Garage::Stanza::passo, Garage::Stanza::collina, Garage::Stanza::acquedotto, Garage::Stanza::alto};
constexpr int voci_di(int bottone) { return bottone == FUORI ? 4 : 2; }

}  // namespace

void Garage::vai(Stanza s) {
    stanza_ = s;
    if (s == Stanza::usato) return apri_usato(ANNUNCI);
    if (s != Stanza::pista && s != Stanza::passo && s != Stanza::collina && s != Stanza::acquedotto && s != Stanza::alto) return;
    parla_da_ = tempo_, scontrino_.reset(), cronaca_.reset();
    if (volti_.quante() == 0) volti_ = FoglioCose::carica(DATI + "/sprite/piloti");
    if (s != Stanza::pista) return;
    if (pista_) return;
    dritto_ = Percorso::carica(DATI + "/luoghi/pista.toml");
    pista_ = std::make_unique<Pista>(*dritto_, 1965);
    pista_->carica_sprite(DATI + "/sprite");
}

Garage::Garage(Partita& p)
    : partita_(p), palette_(Palette::carica(DATI + "/palette/tramonto.pal")), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()), grande_(doppio_.doppio()), medio_(Carattere::carica(DATI + "/caratteri/stampino16.fnt")),
      piazzale_(Immagine::png(DATI + "/sprite/officina/piazzale.png")), acqua_(Immagine::png(DATI + "/sprite/officina/piazzale_acqua.png")), interno_(Immagine::png(DATI + "/sprite/officina/interno.png")),
      cose_(FoglioCose::carica(DATI + "/sprite/officina/cose")), piloti_(carica_piloti(DATI + "/piloti.toml")) {
    ombra_ = palette_.ombra(0.62), buio_ = palette_.ombra(0.66);
    prendi_auto();
}

void Garage::carta(bool rosa) {   // la terza rampa di vernice: rosa finché c'è in tavola un libretto, altrimenti dell'auto che si guarda
    if (rosa_ == rosa) return;
    rosa_ = rosa;
    if (!rosa) return rivernicia();
    static constexpr std::array<std::pair<int, Rgb>, 5> CARTA{{{0, {58, 20, 48}}, {5, {158, 66, 100}}, {9, {222, 134, 154}}, {14, {250, 208, 208}}, {15, {255, 230, 226}}}};   // il rosa dei libretti
    for (std::size_t i = 1; i < CARTA.size(); ++i)
        for (int k = CARTA[i - 1].first; k <= CARTA[i].first; ++k) {
            const double f = static_cast<double>(k - CARTA[i - 1].first) / (CARTA[i].first - CARTA[i - 1].first);
            Rgb c{};
            for (std::size_t j = 0; j < 3; ++j) c[j] = static_cast<std::uint8_t>(std::lround(CARTA[i - 1].second[j] * (1 - f) + CARTA[i].second[j] * f));
            palette_.imposta(VERNICE_C * 16 + k, c);
        }
    rivernicia();
}

void Garage::prendi_auto() {
    const Tipo& t = *auto_().tipo;
    sprite_ = fogli_di(t.id);
    elenca(), prendi_motore();
    voce_ = std::min(voce_, quante_voci() - 1), variante_ = std::max(0, montata()), registro_ = 0;
    provata_ = 0, tirata_ = false, giri_ = 0;
    rivernicia();
}

void Garage::prendi_motore() {   // il disegno in sezione: cambia con l'auto, e con il blocco se se ne monta uno di un'altra famiglia
    const std::string m = figure(auto_().tipo->catalogo, auto_().montati).motore;
    if (motore_di_ != m) motore_ = FoglioCose::carica(DATI + "/sprite/officina/motore_" + m), motore_di_ = m;
}

void Garage::rivernicia() {
    const auto& m = auto_().tipo->modello;
    std::string c = auto_().colore;
    if (stanza_ == Stanza::officina && guarda(Genere::vernice)) c = m.colori[static_cast<std::size_t>(variante_)].first;
    tinte_ = tinte_auto(palette_, m, c, VERNICE_A, auto_().veste(stile_visto()), cerchi(auto_().tipo->catalogo, visto(), stile_visto()), vere());
    const Tinte spento = palette_.ombra(0.30);
    for (std::size_t i = 0; i < 256; ++i) riflesso_[i] = spento[i];
}

void Garage::rientra() {
    stanza_ = Stanza::piazzale, variante_ = std::max(0, montata());
    if (!partita_.novita.empty()) avvisa(partita_.novita.back(), true), partita_.novita.clear();
    else if (auto_().danneggiata()) avvisa("L'AUTO HA PRESO COLPI: IN OFFICINA, RIPARAZIONI", true);
    rivernicia();
}

Allestimento Garage::compagno() const { return auto_di(compagno_di_oggi(), partita_).allestimento(); }
std::string Garage::compagno_nome() const { return compagno_di_oggi().nome; }

const Rivale& Garage::compagno_di_oggi() const {   // uno al giorno, a turno, fra chi accetterebbe anche in pista; meglio se con un'auto diversa
    const std::size_t n = piloti_.size(), da = static_cast<std::size_t>(partita_.giorno);
    for (std::size_t i = 0; i < n; ++i) {
        const Rivale& r = piloti_[(da + i) % n];
        const Esemplare& e = auto_di(r, partita_);
        if (static_cast<int>(partita_.battuti.size()) >= r.servono && e.tipo->id != auto_().tipo->id) return r;
    }
    return piloti_[da % n];
}

void Garage::cambia_auto(int di) {
    const std::size_t n = partita_.rimessa.size();
    partita_.scelta = (partita_.scelta + n + static_cast<std::size_t>(di + static_cast<int>(n))) % n;
    prendi_auto(), partita_.salva();
}

void Garage::avvisa(const std::string& s, bool male) { avviso_ = s, avviso_male_ = male, avviso_fino_ = tempo_ + 2.6; }

// ---------------------------------------------------------------- comandi e tempo

void Garage::premi(Tasto t) {
    const int lato = t == Tasto::gira_a_destra ? 1 : t == Tasto::gira_a_sinistra ? -1 : 0;
    if (lato && stanza_ == Stanza::officina) return cambia_linguetta(lato);
    if (lato && stanza_ == Stanza::banco) return cambia_auto(lato);
    if (lato && stanza_ == Stanza::diario) return premi_diario(t);
    if (lato && stanza_ == Stanza::usato) return premi_usato(t);
    if (lato && !dove().empty()) return premi_lassu(t);
    if (lato) return ruota(-5.0 * lato);
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::giu ? 1 : t == Tasto::su ? -1 : 0;
    switch (stanza_) {
        case Stanza::piazzale: {
            constexpr int n = static_cast<int>(std::size(BOTTONI));
            if (nuvola_ >= 0) {                 // sopra FUORI: il Passo, la Collina, l'Acquedotto o il Passo Alto. Sopra STRADA: da soli, o con chi passa oggi
                const bool altrove = nuvola_ == FUORI;
                int& voce = altrove ? dove_si_va_ : con_chi_;
                const int n_voci = voci_di(nuvola_);
                if (oriz || vert) voce = (voce + (vert ? vert : oriz) + n_voci) % n_voci;
                if (t == Tasto::indietro || t == Tasto::conferma) nuvola_ = -1;
                if (t == Tasto::conferma && altrove) vai(STRADE[voce]);
                else if (t == Tasto::conferma) uscita_ = voce ? Uscita::con_rivale : Uscita::da_solo;
                return;
            }
            bottone_ = (bottone_ + oriz + n) % n;
            if (vert) cambia_auto(vert);
            if (t == Tasto::indietro) {         // sul pad il tasto per tornare indietro si preme anche per sbaglio
                if (const int chiede = impostazioni().di(V::uscita); chiede == 0 || (chiede == 1 && !legenda_->dal_pad()) || tempo_ < esce_fino_) uscita_ = Uscita::chiudi;
                else esce_fino_ = tempo_ + 2.6, avvisa("ANCORA UNA VOLTA PER USCIRE DAL GIOCO", false);
            }
            if (t != Tasto::conferma) return;
            if (bottone_ == 0) stanza_ = Stanza::officina, fermo_da_ = 0, variante_ = std::max(0, montata()), rivernicia();
            if (bottone_ == 1) stanza_ = Stanza::banco, provata_ = 0, giri_ = 0, tirata_ = false;
            if (bottone_ >= 2 && bottone_ <= 4) {
                if (auto_().benzina < 0.5) avvisa("SERBATOIO VUOTO: IN OFFICINA, BENZINA", true);
                else if (bottone_ == 2) vai(Stanza::pista);
                else nuvola_ = bottone_;
            }
            if (bottone_ == 6) apri_usato(partita_.novita.empty() ? ANNUNCI : MIE_AUTO), partita_.novita.clear();
            if (bottone_ == 7) vai(Stanza::diario);
            if (bottone_ == 8) uscita_ = Uscita::opzioni;
            if (bottone_ == 5) {
                partita_.lavora(), partita_.salva();
                avvisa("UN GIORNO DI LAVORO: +$" + std::to_string(economia().paga) + (partita_.novita.empty() ? "" : ". " + partita_.novita.back()), false);
            }
            return;
        }
        case Stanza::officina:
            if (oriz) cambia_voce(oriz);
            if (vert) variante_ = (variante_ + vert + varianti()) % varianti(), fermo_da_ = 0, rivernicia();
            if (t == Tasto::conferma) compra();
            if (t == Tasto::indietro) stanza_ = Stanza::piazzale, rivernicia();
            return;
        case Stanza::banco:
            if (const auto r = registri(); !r.empty()) {
                if (oriz) registro_ = (registro_ + oriz + static_cast<int>(r.size())) % static_cast<int>(r.size());
                if (vert) {                    // la vite si gira a motore acceso: gratis, e la curva si sposta subito
                    const int i = r[static_cast<std::size_t>(std::min(registro_, static_cast<int>(r.size()) - 1))];
                    partita_.tara(i, auto_().montati.tarature[static_cast<std::size_t>(i)] - vert), partita_.salva();
                }
            }
            if (t == Tasto::conferma) tirata_ = true, provata_ = 0, giri_ = auto_().scheda(auto_().montati).motore.omega_minimo * 30 / PI;
            if (t == Tasto::indietro) stanza_ = Stanza::piazzale;
            return;
        case Stanza::pista: return premi_pista(t);
        case Stanza::diario: return premi_diario(t);
        case Stanza::usato: return premi_usato(t);
        case Stanza::passo:
        case Stanza::collina:
        case Stanza::acquedotto:
        case Stanza::alto: return premi_lassu(t);
    }
}

std::string Garage::marca_adesso() const { return marca_di(auto_().tipo->id, impostazioni().ritmo(), stanza_ == Stanza::pista ? "pista" : stanza_ == Stanza::collina ? "collina" : stanza_ == Stanza::acquedotto ? "acquedotto" : stanza_ == Stanza::alto ? "passoalto" : "passo"); }
const char* Garage::a_parte(const std::string& m) { return m == "lento" ? "AL RALLENTATORE: TEMPO SEGNATO A PARTE" : m == "mod" ? "CON UNA MOD ACCESA: TEMPO SEGNATO A PARTE" : ""; }
double Garage::mio(const std::string& chiave) const {
    const std::string m = marca_adesso();
    if (m.empty() || !Diario::da_confrontare(chiave)) return partita_.diario.di(auto_().tipo->id, chiave);
    const auto q = partita_.diario.conti.find("~" + m + " " + auto_().tipo->id + "/" + chiave);
    return q == partita_.diario.conti.end() ? 0.0 : q->second;
}

void Garage::ruota(double gradi) { angolo_ = std::remainder(angolo_ + static_cast<float>(gradi), GIRO); }

void Garage::clicca(int x, int y) {
    for (const auto& [r, f] : zone_)
        if (x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) {
            const auto fai = f;   // premere può ridisegnare le zone
            return fai();
        }
}

void Garage::avanza(double dt) {
    tempo_ += dt, fermo_da_ += dt;
    const float meta = quota_ponte(), passo = 95.0f * static_cast<float>(dt);
    alzata_ += std::clamp(meta - alzata_, -passo, passo);
    const float vista = guarda_in_alto() ? 0.0f : 1.0f, scatto = 3.2f * static_cast<float>(dt);   // da seduti: lo sguardo sale allo specchietto e torna giù
    sguardo_ += std::clamp(vista - sguardo_, -scatto, scatto);
    posa_ += std::clamp(da_che_parte() - posa_, -scatto * 90, scatto * 90);   // l'auto si gira sul posto
    if (stanza_ != Stanza::banco) return;
    const DatiMotore m = auto_().scheda(auto_().montati).motore;
    const double minimo = m.omega_minimo * 30 / PI, massimo = m.omega_massimo * 30 / PI;
    if (tirata_ && giri_ < massimo) {           // sei secondi dal minimo al limite
        giri_ = std::min(massimo, giri_ + (massimo - minimo) / 6.0 * dt), provata_ = giri_;
        if (giri_ >= massimo) partita_.conta("banco"), partita_.conta("banco_cv_max", banco_.chiedi(auto_().chiave(auto_().montati), auto_().scheda(auto_().montati)).cv);
    }
    else tirata_ = false, giri_ = std::max(minimo + 12 * std::sin(tempo_ * 9), giri_ - 2600 * dt);
    fase_ = std::fmod(fase_ + giri_ / 120 * dt / 25, 1.0);   // venticinque volte più lento del vero, se no non si vede niente
}

void Garage::assesta() {
    alzata_ = quota_ponte(), posa_ = da_che_parte(), sguardo_ = guarda_in_alto() ? 0.0f : 1.0f, fermo_da_ = 1;
    const Esemplare& e = auto_();
    const Montaggio serie = e.tipo->catalogo.di_serie();
    const Esemplare sana = e.senza(), dopo = riparata();
    banco_.attendi(sana.chiave(serie), sana.scheda(serie)), banco_.attendi(dopo.chiave(e.montati), dopo.scheda(e.montati));
    for (const Montaggio& m : {e.montati, visto()}) banco_.attendi(e.chiave(m), e.scheda(m));
    if (!dove().empty()) stima_mia(true), stima_sua(true), stima_stradale(true);
    if (sfidante() && stanza_ == Stanza::pista) banco_.attendi(sua().chiave(sua().montati), sua().scheda(sua().montati));
}

QuadroSonoro Garage::suono() const {
    QuadroSonoro q;
    q.auto_[0].volume = q.auto_[1].volume = 0;
    if (stanza_ == Stanza::piazzale) q.mare = 1;
    if (stanza_ == Stanza::officina) q.mare = 0.3;
    if (stanza_ == Stanza::usato) {
        q.mare = 0.4;
        if (visita_ && !tratta_ && zona_ == static_cast<int>(Zona::prova)) {   // in moto, al minimo, con una sgasata ogni tanto
            const Scheda s = auto_().scheda(auto_().montati);
            SuonoAuto& a = q.auto_[0];
            const double colpo = std::max(0.0, std::sin(tempo_ * 0.9) - 0.7) / 0.3;
            a.voce = octane::voce(auto_().tipo->catalogo, auto_().montati, s), a.minimo = s.motore.omega_minimo, a.massimo = s.motore.omega_massimo;
            a.omega = a.minimo + colpo * 0.45 * (a.massimo - a.minimo), a.acceso = true, a.carico = 0.08 + 0.5 * colpo, a.volume = 0.8;
        }
    }
    if (!dove().empty()) q.folla = cronaca_ ? (cronaca_->vinta ? 0.7 : 0.35) : 0.2;
    if (stanza_ == Stanza::pista) q.folla = scontrino_ ? (scontrino_->vinta ? 0.85 : 0.5) : 0.32;
    if (stanza_ != Stanza::banco) return q;
    const Scheda s = auto_().scheda(auto_().montati);
    SuonoAuto& a = q.auto_[0];
    a.voce = octane::voce(auto_().tipo->catalogo, auto_().montati, s), a.omega = giri_ * PI / 30, a.minimo = s.motore.omega_minimo, a.massimo = s.motore.omega_massimo;
    a.acceso = true, a.carico = tirata_ ? 1.0 : 0.08, a.volume = 0.9;
    return q;
}

// ---------------------------------------------------------------- disegno

void Garage::sfondo(Tela& t, const Immagine& i, const Tinte* tinte) const {
    for (int y = 0; y < i.h; ++y) {
        const std::uint8_t* da = i.riga(y);
        std::uint8_t* a = t.riga(SCENA + y);
        if (tinte) for (int x = 0; x < W; ++x) a[x] = (*tinte)[da[x]];
        else std::copy(da, da + W, a);
    }
}

void Garage::fascia(Tela& t, const std::string& titolo) {
    t.rettangolo_pieno(0, 0, W, SCENA, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, SCENA - 1, tinta::NOTTE);
    Posa_sprite p;
    p.x = 6, p.y = 3;
    cose_.incolla(t, cose_.trova("logo"), 1, p, tinte_uguali(), ombra_);
    doppio_.disegna(t, W / 2, 11, titolo, tinta::TURCHESE, Allinea::centro);
    const std::string cassa = "$" + std::to_string(partita_.cassa);
    grande_.disegna(t, W - 18, 4, cassa, tinta::SABBIA, Allinea::destra);
    doppio_.disegna(t, W - 34 - grande_.misura(cassa), 11, "GIORNO " + std::to_string(partita_.giorno), tinta::GRIGIO, Allinea::destra);
    // il quadro in basso, vuoto
    t.rettangolo_pieno(0, QUADRO, W, ALTEZZA_TELA - QUADRO, tinta::INCHIOSTRO), t.rettangolo_pieno(0, QUADRO, W, 2, tinta::TURCHESE);
}

void Garage::aiuto(Tela& t, const std::string& s) {
    if (tempo_ < avviso_fino_) t.rettangolo_pieno(0, 520, W, 20, tinta::NOTTE), doppio_.disegna(t, W / 2, 523, avviso_, avviso_male_ ? tinta::ARANCIO : tinta::VERDE, Allinea::centro);
    else if (impostazioni().si(V::tasti)) legenda_->riga(t, W / 2, 527, s, tinta::GRIGIO, Allinea::centro);
}

int Garage::a_terra(int y, int gradino, float gradi, int fondo) const {
    const auto s = sprite_->scegli(false, gradi, scala_sprite::misura(gradino));
    int sotto = s.vista->scocca.h - s.vista->scocca.ay;      // di solito comanda la ruota; dietro a un'ammiraglia con la coda lunga, il paraurti
    const auto& ruote = s.vista->ruote();
    for (std::size_t i = 1; i < ruote.size(); ++i) sotto = std::max(sotto, ruote[i].h - ruote[i].ay);   // la prima è l'ombra, che può uscire
    return std::min(y, fondo - sotto);
}

void Garage::incolla_auto(Tela& t, int x, int y, int gradino, float gradi, int su, const Montaggio& m, const Immagine* acqua, int zero_acqua) {
    const Tipo& tipo = *auto_().tipo;
    const float misura = scala_sprite::misura(gradino), rad = gradi * static_cast<float>(PI) / 180, ca = std::cos(rad), sa = std::sin(rad);
    const auto s = sprite_->scegli(false, gradi, misura);
    const auto bassa = ribasso(tipo.catalogo, m);
    const float becc = static_cast<float>((bassa[0] - bassa[1]) / tipo.scheda.telaio.passo), z = static_cast<float>(-0.5 * (bassa[0] + bassa[1]));
    Tinte segna = tinte_uguali();   // sul velo l'ombra resta un segno: la si stende a terra, non sotto le ruote sollevate
    segna[0] = 1;
    velo_.riempi(0);
    Posa_sprite p;
    p.x = static_cast<float>(x), p.y = static_cast<float>(y);
    // alzata sul ponte, le ruote pendono per quanto lo permettono le molle
    p.y += std::round(std::min(1.0f, static_cast<float>(su) / 30.0f) * 0.065f * misura);
    incolla(velo_, *s.foglio, s.vista->ruote(cerchi(tipo.catalogo, m, stile_visto())), p, tinte_, segna);
    p.y = std::round(static_cast<float>(y) - (z + becc * 1.35f * ca) * misura), p.pende = std::clamp(-becc * sa, -0.08f, 0.08f);
    incolla(velo_, *s.foglio, s.vista->cassa(false, capote_su(tipo.catalogo, stile_visto())), p, tinte_, segna);

    if (su > 0) {   // l'ombra sotto un'auto alzata è una macchia morbida, più stretta man mano che sale
        const float a = static_cast<float>(s.vista->scocca.w) * (0.50f - 0.0008f * static_cast<float>(su)), b = 11;
        for (int j = -12; j <= 12; ++j)
            for (int i = -I(a); i <= I(a); ++i) {
                const float q = std::hypot(static_cast<float>(i) / a, static_cast<float>(j) / b);
                const int px = x + i, py = y - 6 + j;
                if (q < 1 && px >= 0 && px < W && py < QUADRO && (q < 0.72f || (px + py) % 2 == 0)) t.pixel(px, py, ombra_[t.at(px, py)]);
            }
    }
    for (int j = SCENA; j < QUADRO; ++j) {
        const std::uint8_t* v = velo_.riga(j);
        if (su == 0) {
            std::uint8_t* a = t.riga(j);
            for (int i = 0; i < W; ++i) if (v[i] == 1) a[i] = ombra_[a[i]];
        }
        if (j - su < SCENA) continue;
        std::uint8_t* a = t.riga(j - su);
        for (int i = 0; i < W; ++i) if (v[i] > 1) a[i] = v[i];
    }
    if (!acqua) return;
    // le pozze: l'auto capovolta sotto la linea delle ruote, mossa da un'onda lenta; sul cemento bagnato solo un pixel su tre
    for (int j = y - 6; j < QUADRO; ++j) {
        const int da = 2 * (y - 5) - j;
        if (da < SCENA || j - zero_acqua >= acqua->h) continue;
        const int onda = I(1.4 * std::sin(j * 0.8 + tempo_ * 2.1));
        std::uint8_t* a = t.riga(j);
        const std::uint8_t *v = velo_.riga(da), *w = acqua->riga(j - zero_acqua), *qui = velo_.riga(j);
        for (int i = 2; i < W - 2; ++i) {
            if (!w[i] || qui[i] > 1 || v[i + onda] < 2) continue;
            if (w[i] > 200 || caso(static_cast<std::uint32_t>(i / 5 + j * 977)) % 3 == 0) a[i] = riflesso_[v[i + onda]];
        }
    }
}

void Garage::disegna_piazzale(Tela& t) {
    const Esemplare& e = auto_();
    const Tipo& tipo = *e.tipo;
    const Scheda s = e.scheda(e.montati);
    fascia(t, "PACIFIC MOTORS");
    sfondo(t, piazzale_);
    // il mare luccica: tratti brevi che si accendono e si spengono, più fitti sotto il sole
    for (std::uint32_t i = 0; i < 240; ++i) {
        const double vita = tempo_ * 0.9 + static_cast<double>(caso(i) % 1000) / 1000;
        const std::uint32_t c = caso(i * 7919 + static_cast<std::uint32_t>(vita) * 104729);
        if (vita - std::floor(vita) > 0.35) continue;
        const int y = SCENA + 192 + static_cast<int>(c % 52), larga = 2 + static_cast<int>(c >> 8) % 5;
        const int x = i % 2 ? 372 + static_cast<int>(c >> 12) % 580 : 716 + static_cast<int>(c >> 12) % 120 - 60;
        for (int k = 0; k < larga; ++k)
            if (x + k < W && t.at(x + k, y) / 16 == MARE) t.pixel(x + k, y, static_cast<std::uint8_t>(i % 2 ? MARE * 16 + 13 : PAGLIA * 16 + 14));
    }
    if (partita_.rimessa.size() > 1 && tipo.scheda.telaio.lunghezza < 5.4) {   // la prossima auto aspetta alla ringhiera, a metà strada fra qui e il mare; le più lunghe la coprirebbero
        const Esemplare& x = partita_.rimessa[(partita_.scelta + 1) % partita_.rimessa.size()];
        const auto foglio = fogli_di(x.tipo->id);
        const float misura = scala_sprite::misura(0) * 0.35f;
        const auto v = foglio->scegli(false, 90, misura);
        const Tinte sue = tinte_auto(palette_, x.tipo->modello, x.colore, VERNICE_B, x.veste(x.stile), x.ruote());
        Posa_sprite p;
        p.x = static_cast<float>(W - 14) - static_cast<float>(x.tipo->scheda.telaio.lunghezza) * misura / 2, p.y = SCENA + 264, p.scala = misura / v.misura;
        incolla(t, *v.foglio, v.vista->ruote(x.ruote()), p, sue, ombra_), incolla(t, *v.foglio, v.vista->cassa(false, x.capote()), p, sue, ombra_);
    }
    const int lunga = I(tipo.scheda.telaio.lunghezza * scala_sprite::misura(0));
    const Vignetta& sagoma = sprite_->scegli(false, angolo_, scala_sprite::misura(0)).vista->scocca;   // tutta dentro lo schermo, anche la coda di un'Imperial
    const int cx = std::max(8 + sagoma.ax, std::min(590, W - 8 - sagoma.w + sagoma.ax));
    incolla_auto(t, cx, a_terra(SCENA + 334, 0, angolo_), 0, angolo_, 0, e.montati, &acqua_, SCENA);

    const int dopo = doppio_.disegna(t, 18, 410, grande_scritto(tipo.modello.nome), tinta::AVORIO);
    if (partita_.rimessa.size() > 1) piccolo_.disegna(t, dopo + 14, 415, std::to_string(partita_.scelta + 1) + " DI " + std::to_string(partita_.rimessa.size()) + " IN RIMESSA", tinta::GRIGIO);
    doppio_.disegna(t, W - 18, 410, grande_scritto(e.colore), tinta::SABBIA, Allinea::destra);
    const Numeri& n = banco_.chiedi(e.chiave(e.montati), s);
    const int modifiche = e.modifiche();
    std::string r = numero(n.cv) + " CV A " + numero(std::round(n.giri_cv / 50) * 50) + " GIRI   " + numero(n.nm) + " NM   " + numero(n.kg) + " KG   " + std::to_string(s.trasmissione.rapporti.size()) + " MARCE, " +
                    (s.trasmissione.tipo == TipoCambio::automatico ? "AUTOMATICO" : "MANUALE") + "   " + (modifiche == 0 ? "TUTTA DI SERIE" : modifiche == 1 ? "UN PEZZO MONTATO" : std::to_string(modifiche) + " PEZZI MONTATI");
    piccolo_.disegna(t, 18, 432, r, tinta::GRIGIO);
    r = "BENZINA " + numero(e.benzina) + "/" + numero(s.liquidi.serbatoio) + " L   " + numero(e.km, 1) + " KM";
    if (e.danneggiata()) r = "DA RIPARARE   " + r;
    piccolo_.disegna(t, W - 18, 432, r, e.danneggiata() ? tinta::ARANCIO : tinta::GRIGIO, Allinea::destra);

    int bx = 7;
    for (int i = 0; i < static_cast<int>(std::size(BOTTONI)); ++i) {
        const Rettangolo b{bx, 450, BOTTONI[i].larga, 62};
        bx += b.w + 4;
        const bool qui = i == bottone_;
        t.rettangolo_pieno(b.x, b.y, b.w, b.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(b.x, b.y, b.w, b.h, qui ? tinta::TURCHESE : tinta::FUMO);
        if (qui) t.cornice(b.x + 1, b.y + 1, b.w - 2, b.h - 2, tinta::TURCHESE);
        Posa_sprite p;
        const bool stretto = !*BOTTONI[i].nome;
        p.x = static_cast<float>(stretto ? b.x + b.w / 2 : b.x + 21), p.y = static_cast<float>(b.y + (stretto ? 25 : 31));
        if (*BOTTONI[i].icona) icona(t, BOTTONI[i].icona, p);
        else for (int k = 0; k < 3; ++k) {       // tre cursori
            const int cx5 = b.x + b.w / 2, y5 = b.y + 13 + k * 12, dove5 = cx5 - 18 + (k == 0 ? 24 : k == 1 ? 9 : 17);
            t.rettangolo_pieno(cx5 - 18, y5 - 1, 37, 3, tinta::GRIGIO), t.rettangolo_pieno(cx5 - 18, y5 - 1, dove5 - cx5 + 18, 3, tinta::TURCHESE);
            t.rettangolo_pieno(dove5 - 3, y5 - 5, 7, 11, tinta::INCHIOSTRO), t.rettangolo_pieno(dove5 - 2, y5 - 4, 5, 9, tinta::AVORIO), t.linea_verticale(dove5 + 2, y5 - 4, y5 + 4, tinta::SABBIA);
        }
        doppio_.disegna(t, b.x + 49, b.y + 16, BOTTONI[i].nome, qui ? tinta::AVORIO : tinta::SABBIA);
        if (stretto) piccolo_.disegna(t, b.x + b.w / 2, b.y + 51, BOTTONI[i].sotto, qui ? tinta::AVORIO : tinta::SABBIA, Allinea::centro);
        else piccolo_.disegna(t, b.x + 49, b.y + 39, BOTTONI[i].sotto, qui ? tinta::SABBIA : tinta::GRIGIO);
        zona(b, [this, i] { bottone_ = i, nuvola_ = -1, premi(Tasto::conferma); });
        if (i == nuvola_) {                     // la nuvoletta: le voci sopra il bottone
            const bool altrove = i == FUORI;
            const int n_voci = voci_di(i), scelta = altrove ? dove_si_va_ : con_chi_, alta = 14 + 41 * n_voci;
            const Rettangolo f{b.x + b.w / 2 - 120, 434 - alta, 240, alta};
            const std::string voci[4][2] = {{altrove ? "IL PASSO" : "DA SOLI", altrove ? "TORNANTI, OGNI GIORNO DIVERSI" : "LA LITORANEA, IL MARE, NIENT'ALTRO"},
                                            {altrove ? "LA COLLINA" : "CON " + compagno_nome(), altrove ? "MEZZO MIGLIO E UN DOSSO IN CIMA" : "OGGI PASSA DI QUI"},
                                            {"L'ACQUEDOTTO", "SOTTO LE ARCATE, CON DUE VARCHI"},
                                            {"IL PASSO ALTO", "DI NOTTE, NEVE E GHIACCIO IN CRESTA"}};
            t.rettangolo_pieno(f.x, f.y, f.w, f.h, tinta::INCHIOSTRO), t.cornice(f.x, f.y, f.w, f.h, tinta::TURCHESE);
            for (int j = 0; j < 9; ++j) t.linea_orizzontale(b.x + b.w / 2 - 8 + j, b.x + b.w / 2 + 8 - j, f.y + f.h - 1 + j, tinta::INCHIOSTRO), t.pixel(b.x + b.w / 2 - 8 + j, f.y + f.h - 1 + j, tinta::TURCHESE), t.pixel(b.x + b.w / 2 + 8 - j, f.y + f.h - 1 + j, tinta::TURCHESE);
            for (int k = 0; k < n_voci; ++k) {
                const Rettangolo v{f.x + 8, f.y + 8 + k * 41, f.w - 16, 37};
                t.rettangolo_pieno(v.x, v.y, v.w, v.h, k == scelta ? tinta::BOTTIGLIA : tinta::NOTTE);
                if (k == scelta) t.cornice(v.x, v.y, v.w, v.h, tinta::TURCHESE);
                doppio_.disegna(t, v.x + 12, v.y + 7, voci[k][0], k == scelta ? tinta::AVORIO : tinta::SABBIA);
                piccolo_.disegna(t, v.x + 12, v.y + 24, voci[k][1], tinta::GRIGIO);
            }
        }
    }
    if (nuvola_ >= 0) {                            // le voci si prendono anche con il clic, e un clic fuori chiude
        int cx4 = 7 + BOTTONI[nuvola_].larga / 2;
        for (int i = 0; i < nuvola_; ++i) cx4 += BOTTONI[i].larga + 4;
        zone_.clear();
        const int n_voci = voci_di(nuvola_);
        for (int k = 0; k < n_voci; ++k) zona({cx4 - 112, 428 - 41 * (n_voci - k), 224, 37}, [this, k] { (nuvola_ == FUORI ? dove_si_va_ : con_chi_) = k, premi(Tasto::conferma); });
        zona({0, 0, W, ALTEZZA_TELA}, [this] { nuvola_ = -1; });
    }
    zona({cx - lunga / 2, SCENA + 150, lunga / 2, 190}, [this] { premi(Tasto::gira_a_sinistra); }), zona({cx, SCENA + 150, lunga / 2, 190}, [this] { premi(Tasto::gira_a_destra); });
    aiuto(t, "{sinistra}{destra} SCEGLI   {conferma} ENTRA   {su}{giu} CAMBIA AUTO   {gira_sinistra}{gira_destra} GIRA L'AUTO   {suono} SUONO   {impostazioni} IMPOSTAZIONI   {comandi} COMANDI   {indietro} ESCE");
}

// Il motore in sezione, con sopra e ai lati i pezzi scelti
void Garage::motore(Tela& t, int x, int y) {
    const Esemplare& e = auto_();
    const Catalogo& c = e.tipo->catalogo;
    const Tinte uguali = tinte_uguali();
    const Figure f = figure(c, e.montati);
    const auto metti = [&](const FoglioCose& foglio, const std::string& nome, int px, int py) {
        Posa_sprite p;
        p.x = static_cast<float>(px), p.y = static_cast<float>(py), p.fondo = QUADRO;
        foglio.incolla(t, foglio.trova(nome), 1, p, uguali, ombra_);
    };
    const auto punto = [&](const std::string& nome) { const Vignetta& v = motore_.cosa(motore_.trova("punto_" + nome)).misure[0].second; return std::pair{x - v.ax, y - v.ay}; };
    for (const char* lato : {"s", "d"}) {
        if (!motore_.ha(std::string("punto_scarico_") + lato)) continue;   // un motore in linea scarica da una parte sola
        const auto [px, py] = punto(std::string("scarico_") + lato);
        metti(cose_, "scarico_" + std::to_string(f.scarico) + "_" + lato, px, py);
    }
    metti(motore_, "fermo", x, y), metti(motore_, "moto_" + std::to_string(static_cast<int>(fase_ * 48) % 48), x, y);
    const auto [px, py] = punto("presa");
    metti(cose_, "presa_" + std::to_string(f.presa), px, py);
}

void Garage::curve(Tela& t, Rettangolo r) {
    const Esemplare& e = auto_();
    const Scheda ora = e.scheda(e.montati);
    const Motore mio(ora.motore), serie(e.tipo->scheda.motore);
    const auto cv = [](const Motore& m, double giri) { const double w = giri * PI / 30; return m.coppia_piena(w) * w / 735.49875; };
    const auto nm = [](const Motore& m, double giri) { return m.coppia_piena(giri * PI / 30); };
    const double limite_mio = ora.motore.omega_massimo * 30 / PI, limite_serie = e.tipo->scheda.motore.omega_massimo * 30 / PI;
    const double fine = std::ceil(std::max(limite_mio, limite_serie) / 1000) * 1000;
    double alto = 0;
    for (double g = 500; g <= fine; g += 50) alto = std::max({alto, g <= limite_mio ? std::max(cv(mio, g), nm(mio, g)) : 0, g <= limite_serie ? std::max(cv(serie, g), nm(serie, g)) : 0});
    const double passo = alto > 400 ? 100 : 50;
    alto = std::ceil(alto * 1.04 / passo) * passo;
    t.rettangolo_pieno(r.x, r.y, r.w, r.h, tinta::INCHIOSTRO), t.cornice(r.x, r.y, r.w, r.h, tinta::FUMO), t.cornice(r.x - 1, r.y - 1, r.w + 2, r.h + 2, tinta::NERO);
    const int x0 = r.x + 40, x1 = r.x + r.w - 18, y0 = r.y + r.h - 28, y1 = r.y + 44;
    const auto px = [&](double g) { return x0 + I((x1 - x0) * g / fine); };
    const auto py = [&](double v) { return y0 - I((y0 - y1) * v / alto); };
    for (double g = 0; g <= fine; g += 1000) t.linea_verticale(px(g), y1, y0, tinta::NOTTE), piccolo_.disegna(t, px(g), y0 + 6, numero(g / 1000), tinta::GRIGIO, Allinea::centro);
    for (double v = 0; v <= alto; v += passo) t.linea_orizzontale(x0, x1, py(v), tinta::NOTTE), piccolo_.disegna(t, x0 - 6, py(v) - 3, numero(v), tinta::GRIGIO, Allinea::destra);
    piccolo_.disegna(t, x1, y0 + 16, "MIGLIAIA DI GIRI", tinta::GRIGIO, Allinea::destra);
    const auto traccia = [&](const auto& f, const Motore& m, double da, double a, std::uint8_t c, bool spessa) {
        int xa = px(da), ya = py(f(m, da));
        for (double g = da + 40; g <= a; g += 40) {
            const int xb = px(g), yb = py(f(m, g));
            if (spessa) t.linea(xa, ya, xb, yb, c), t.linea(xa, ya + 1, xb, yb + 1, c);
            else if (static_cast<int>(g / 40) % 3) t.linea(xa, ya, xb, yb, c);   // tratteggiata: com'era di serie
            xa = xb, ya = yb;
        }
    };
    const double da = 700, a = tirata_ || provata_ > 0 ? provata_ : limite_mio;
    traccia(nm, serie, da, limite_serie, CIPRESSO * 16 + 8, false), traccia(cv, serie, da, limite_serie, TERRA * 16 + 8, false);
    traccia(nm, mio, da, a, tinta::TURCHESE, true), traccia(cv, mio, da, a, tinta::ARANCIO, true);
    if (tirata_) t.linea_verticale(px(giri_), y1, y0, tinta::AVORIO);
    // la legenda porta i numeri del punto in cui sta la lancetta, o i massimi a motore fermo
    const Numeri& n = banco_.chiedi(e.chiave(e.montati), ora);
    const double g = tirata_ ? giri_ : 0;
    doppio_.disegna(t, r.x + 14, r.y + 12, numero(tirata_ ? nm(mio, g) : n.nm) + " NM", tinta::TURCHESE), doppio_.disegna(t, r.x + 150, r.y + 12, numero(tirata_ ? cv(mio, g) : n.cv) + " CV", tinta::ARANCIO);
    doppio_.disegna(t, r.x + r.w - 14, r.y + 12, numero(std::round((tirata_ ? g : giri_) / 10) * 10) + " GIRI", tinta::AVORIO, Allinea::destra);
    if (!tirata_) {
        const auto segno = [&](double giri, double v, std::uint8_t c) { t.rettangolo_pieno(px(giri) - 3, py(v) - 3, 7, 7, c), t.rettangolo_pieno(px(giri) - 1, py(v) - 1, 3, 3, tinta::INCHIOSTRO); };
        if (provata_ == 0 || provata_ >= n.giri_nm) segno(n.giri_nm, n.nm, tinta::TURCHESE);
        if (provata_ == 0 || provata_ >= n.giri_cv) segno(n.giri_cv, n.cv, tinta::ARANCIO);
    }
}

void Garage::disegna_banco(Tela& t) {
    const Esemplare& e = auto_();
    const Tipo& tipo = *e.tipo;
    const Scheda s = e.scheda(e.montati);
    fascia(t, "BANCO PROVA");
    sfondo(t, interno_, &buio_);
    motore(t, 14, SCENA + 34);
    curve(t, {500, SCENA + 24, 436, 316});
    // i registri che si raggiungono a cofano aperto, in fila sotto la curva: su e giù girano la vite, la curva si sposta
    const auto r = registri();
    const int qui = std::min(registro_, static_cast<int>(r.size()) - 1), larga = r.empty() ? 0 : (W - 36 + 6) / static_cast<int>(r.size());
    for (int i = 0; i < static_cast<int>(r.size()); ++i) {
        const Taratura& x = tipo.catalogo.tarature[static_cast<std::size_t>(r[static_cast<std::size_t>(i)])];
        const int scatto = e.montati.tarature[static_cast<std::size_t>(r[static_cast<std::size_t>(i)])];
        const Rettangolo q{18 + i * larga, 404, larga - 6, 30};
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, i == qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(q.x, q.y, q.w, q.h, i == qui ? tinta::TURCHESE : tinta::FUMO);
        std::uint8_t tono = 0;
        std::string come = lettura(x, e.montati, scatto, tono);
        const int dopo = piccolo_.disegna(t, q.x + 8, q.y + 6, x.nome, i == qui ? tinta::AVORIO : tinta::GRIGIO);
        const int posto = q.x + q.w - 16 - (dopo + 8 + piccolo_.misura(x.scritto(scatto)));   // con tre registri in fila certi nomi non lasciano spazio: prima si perde il giudizio, poi la percentuale
        if (piccolo_.misura(come) > posto) come = come.starts_with("UN PELO ") ? come.substr(8) : come.starts_with("TROPPO ") ? come.substr(7) : come;
        if (piccolo_.misura(come) > posto) come = come.substr(0, come.find("  "));
        piccolo_.disegna(t, dopo + 8, q.y + 6, x.scritto(scatto), tinta::SABBIA), piccolo_.disegna(t, q.x + q.w - 8, q.y + 6, come, tono, Allinea::destra);
        cursore(t, x, scatto, q.x + 10, q.x + q.w - 12, q.y + 24);
        zona(q, [this, i] { registro_ = i; });
    }
    piccolo_.disegna(t, W - 24, SCENA + 10, grande_scritto(tipo.modello.nome) + "   " + grande_scritto(s.motore.sigla) + "   " + numero(s.motore.cilindrata * 1e6) + " CC   COMPRESSIONE " + numero(s.motore.compressione, 1) + ":1", tinta::SABBIA, Allinea::destra);
    const Montaggio serie = tipo.catalogo.di_serie();
    const Numeri na = banco_.chiedi(e.senza().chiave(serie), tipo.scheda), nb = banco_.chiedi(e.chiave(e.montati), s);
    struct Misura { const char *nome, *unita; double a, b; int decimali; bool subito, meno_e_meglio; };
    const Misura voci[] = {{"KG PER CV", "", na.kg / na.cv, nb.kg / nb.cv, 1, true, true}, {"0-100 KM/H", "S", na.t100, nb.t100, 1, false, true}, {"400 METRI", "S", na.t400, nb.t400, 1, false, true},
                         {"USCITA", "KM/H", na.v400, nb.v400, 0, false, false}, {"MASSIMA", "KM/H", na.massima, nb.massima, 0, false, false}, {"FRENATA 97-0", "M", na.frenata, nb.frenata, 1, false, true}, {"CURVA", "G", na.tenuta, nb.tenuta, 2, false, false}};
    int x = 18;
    for (const Misura& v : voci) {
        t.rettangolo_pieno(x, 438, 124, 72, tinta::NOTTE);
        piccolo_.disegna(t, x + 10, 446, v.nome, tinta::GRIGIO);
        const std::string sa = v.subito || na.pronti ? numero(v.a, v.decimali) : "…", sb = v.subito || nb.pronti ? numero(v.b, v.decimali) : "…";
        const bool uguali = sa == sb || !(v.subito || (na.pronti && nb.pronti)), meglio = (v.b > v.a) != v.meno_e_meglio;
        const int dopo = doppio_.disegna(t, x + 10, 464, sb, uguali ? tinta::AVORIO : meglio ? tinta::TURCHESE : tinta::ARANCIO);
        piccolo_.disegna(t, dopo + 4, 471, v.unita, tinta::GRIGIO);
        piccolo_.disegna(t, x + 10, 492, "DI SERIE " + sa, tinta::GRIGIO);
        x += 133;
    }
    zona({500, SCENA + 24, 436, 316}, [this] { premi(Tasto::conferma); });
    aiuto(t, "{conferma} TIRATA A TUTTO GAS   {sinistra}{destra} REGISTRO   {su}{giu} GIRA LA VITE   {gira_sinistra}{gira_destra} AUTO   {indietro} PIAZZALE   IL MOTORE GIRA 25 VOLTE PIÙ LENTO DEL VERO");
}

void Garage::disegna(Tela& t) {
    zone_.clear();
    t.togli_ritaglio();
    carta((stanza_ == Stanza::usato && !visita_ && foglio_ == MIE_AUTO) || (stanza_ == Stanza::pista && firma_));
    if (stanza_ == Stanza::piazzale) disegna_piazzale(t);
    else if (stanza_ == Stanza::officina) disegna_officina(t);
    else if (stanza_ == Stanza::pista) disegna_pista(t);
    else if (!dove().empty()) disegna_lassu(t);
    else if (stanza_ == Stanza::diario) disegna_diario(t);
    else if (stanza_ == Stanza::usato) disegna_usato(t);
    else disegna_banco(t);
}

}  // namespace octane
