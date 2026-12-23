#include "garage.hpp"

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
constexpr const char* ICONE_SERVIZI[] = {"vernice", "ripara", "benzina"};

struct Bottone { const char *icona, *nome, *sotto; int larga; };
constexpr Bottone BOTTONI[] = {{"icona_ripara", "OFFICINA", "PEZZI E COLORI", 164}, {"icona_camme", "BANCO", "MOTORE E PROVE", 152}, {"icona_ponte", "PISTA", "SFIDE E PREMI", 146},
                               {"icona_gomme", "STRADA", "DA SOLI", 140}, {"icona_cambio", "IN DUE", "CON UN RIVALE", 146}, {"icona_testate", "LAVORA", "$50 AL GIORNO", 146}};

}  // namespace

void Garage::vai(Stanza s) {
    stanza_ = s;
    if (s != Stanza::pista) return;
    parla_da_ = tempo_, scontrino_.reset();
    if (pista_) return;
    dritto_ = Percorso::carica(DATI + "/luoghi/pista.toml");
    pista_ = std::make_unique<Pista>(*dritto_, 1965);
    pista_->carica_sprite(DATI + "/sprite"), volti_ = FoglioCose::carica(DATI + "/sprite/piloti");
}

Garage::Garage(Partita& p)
    : partita_(p), palette_(Palette::carica(DATI + "/palette/tramonto.pal")), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()), grande_(doppio_.doppio()),
      piazzale_(Immagine::png(DATI + "/sprite/officina/piazzale.png")), acqua_(Immagine::png(DATI + "/sprite/officina/piazzale_acqua.png")), interno_(Immagine::png(DATI + "/sprite/officina/interno.png")),
      cose_(FoglioCose::carica(DATI + "/sprite/officina/cose")), piloti_(carica_piloti(DATI + "/piloti.toml")) {
    ombra_ = palette_.ombra(0.62), buio_ = palette_.ombra(0.66);
    static constexpr std::array<std::pair<int, Rgb>, 5> CARTA{{{0, {58, 20, 48}}, {5, {158, 66, 100}}, {9, {222, 134, 154}}, {14, {250, 208, 208}}, {15, {255, 230, 226}}}};   // il rosa dei libretti
    for (std::size_t i = 1; i < CARTA.size(); ++i)   // nella rampa della seconda tinta, che il garage non usa: i fogli la ritingono con i colori fissi
        for (int k = CARTA[i - 1].first; k <= CARTA[i].first; ++k) {
            const double f = static_cast<double>(k - CARTA[i - 1].first) / (CARTA[i].first - CARTA[i - 1].first);
            Rgb c{};
            for (std::size_t j = 0; j < 3; ++j) c[j] = static_cast<std::uint8_t>(std::lround(CARTA[i - 1].second[j] * (1 - f) + CARTA[i].second[j] * f));
            palette_.imposta(VERNICE_C * 16 + k, c);
        }
    prendi_auto();
}

void Garage::prendi_auto() {
    const Tipo& t = *auto_().tipo;
    sprite_ = fogli_di(t.id);
    if (motore_di_ != t.catalogo.motore) motore_ = FoglioCose::carica(DATI + "/sprite/officina/motore_" + t.catalogo.motore), motore_di_ = t.catalogo.motore;
    pezzo_ = std::min(pezzo_, quante_voci() - 1), variante_ = std::max(0, montata());
    provata_ = 0, tirata_ = false, giri_ = 0;
    rivernicia();
}

void Garage::rivernicia() {
    const auto& m = auto_().tipo->modello;
    std::string c = auto_().colore;
    if (stanza_ == Stanza::officina && vernice()) c = m.colori[static_cast<std::size_t>(variante_)].first;
    tinte_ = tinte_auto(palette_, m, c, VERNICE_A);
    const Tinte spento = palette_.ombra(0.30);
    for (std::size_t i = 0; i < 256; ++i) riflesso_[i] = spento[i];
}

void Garage::rientra() {
    stanza_ = Stanza::piazzale, variante_ = std::max(0, montata());
    if (auto_().danneggiata()) avvisa("L'AUTO HA PRESO COLPI: IN OFFICINA, RIPARAZIONI", true);
    rivernicia();
}

Allestimento Garage::compagno() const {   // uno al giorno, a turno, fra chi accetterebbe anche in pista; meglio se con un'auto diversa
    const std::size_t n = piloti_.size(), da = static_cast<std::size_t>(partita_.giorno);
    for (std::size_t i = 0; i < n; ++i) {
        const Rivale& r = piloti_[(da + i) % n];
        const Esemplare& e = auto_di(r, partita_);
        if (static_cast<int>(partita_.battuti.size()) >= r.servono && e.tipo->id != auto_().tipo->id) return e.allestimento();
    }
    return auto_di(piloti_[da % n], partita_).allestimento();
}

// ---------------------------------------------------------------- che cosa si sta guardando

int Garage::varianti() const {
    if (vernice()) return static_cast<int>(auto_().tipo->modello.colori.size());
    if (ripara()) return 1;
    if (benzina()) return 2;
    return static_cast<int>(auto_().tipo->catalogo.pezzi[static_cast<std::size_t>(pezzo_)].scelte.size());
}

int Garage::montata() const {
    if (vernice()) {
        const auto& c = auto_().tipo->modello.colori;
        return static_cast<int>(std::find_if(c.begin(), c.end(), [&](const auto& x) { return x.first == auto_().colore; }) - c.begin());
    }
    return pezzo_ < voci_pezzi() ? auto_().montati[static_cast<std::size_t>(pezzo_)] : -1;
}

Montaggio Garage::visto() const {
    Montaggio m = auto_().montati;
    if (stanza_ == Stanza::officina && pezzo_ < voci_pezzi()) m[static_cast<std::size_t>(pezzo_)] = variante_;
    return m;
}

void Garage::cambia_pezzo(int di) {
    pezzo_ = (pezzo_ + di + quante_voci()) % quante_voci(), variante_ = std::max(0, montata()), fermo_da_ = 0;
    rivernicia();
}

void Garage::cambia_auto(int di) {
    const std::size_t n = partita_.rimessa.size();
    partita_.scelta = (partita_.scelta + n + static_cast<std::size_t>(di + static_cast<int>(n))) % n;
    prendi_auto(), partita_.salva();
}

void Garage::scegli(const std::string& pezzo, int v) {
    int k = auto_().tipo->catalogo.trova(pezzo);
    for (int i = 0; i < 3; ++i) if (pezzo == ICONE_SERVIZI[i]) k = voci_pezzi() + i;
    if (k < 0) throw std::runtime_error("pezzo sconosciuto «" + pezzo + "»");
    pezzo_ = k;
    if (v < 0 || v >= varianti()) throw std::runtime_error(pezzo + ": variante inesistente");
    variante_ = v, rivernicia();
}

float Garage::quota_ponte() const {   // quanto serve alzarla per lavorarci, in pixel
    if (stanza_ != Stanza::officina || pezzo_ >= voci_pezzi()) return 0;
    const std::string& p = auto_().tipo->catalogo.pezzi[static_cast<std::size_t>(pezzo_)].id;
    if (p == "gomme" || p == "freni") return 46;
    return p == "scarico" || p == "frizione" || p == "cambio" || p == "ponte" || p == "differenziale" ? 118.0f : 0.0f;
}

void Garage::avvisa(const std::string& s, bool male) { avviso_ = s, avviso_male_ = male, avviso_fino_ = tempo_ + 2.6; }

void Garage::compra() {
    Conto e;
    std::string fatto;
    const int prima = partita_.cassa;
    if (vernice()) e = partita_.vernicia(auto_().tipo->modello.colori[static_cast<std::size_t>(variante_)].first), fatto = "VERNICIATA";
    else if (ripara()) e = partita_.ripara(), fatto = "COME NUOVA";
    else if (benzina()) e = partita_.rifornisci(variante_ == 0 ? 20.0 : 1e3), fatto = "RIFORNITA";
    else e = partita_.monta(pezzo_, variante_), fatto = "MONTATO";
    if (e == Conto::pochi_soldi) return avvisa("NON BASTANO I SOLDI: DAL PIAZZALE SI PUÒ LAVORARE", true);
    if (e == Conto::gia_cosi) return avvisa(ripara() ? "NON C'È NIENTE DA RIPARARE" : benzina() ? "IL SERBATOIO È PIENO" : "È GIÀ COSÌ", false);
    avvisa(prima == partita_.cassa ? fatto + " DALLE SCORTE" : fatto + ": $" + std::to_string(prima - partita_.cassa), false);
    rivernicia(), partita_.salva();
}

// ---------------------------------------------------------------- comandi e tempo

void Garage::premi(Tasto t) {
    if (t == Tasto::gira_a_sinistra || t == Tasto::gira_a_destra) {
        angolo_ = std::remainder(angolo_ + (t == Tasto::gira_a_sinistra ? 5.0f : -5.0f), GIRO);
        return;
    }
    const int oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::giu ? 1 : t == Tasto::su ? -1 : 0;
    switch (stanza_) {
        case Stanza::piazzale: {
            constexpr int n = static_cast<int>(std::size(BOTTONI));
            bottone_ = (bottone_ + oriz + n) % n;
            if (vert) cambia_auto(vert);
            if (t == Tasto::indietro) uscita_ = Uscita::chiudi;
            if (t != Tasto::conferma) return;
            if (bottone_ == 0) stanza_ = Stanza::officina, fermo_da_ = 0, variante_ = std::max(0, montata()), rivernicia();
            if (bottone_ == 1) stanza_ = Stanza::banco, provata_ = 0, giri_ = 0, tirata_ = false;
            if (bottone_ >= 2 && bottone_ <= 4) {
                if (auto_().benzina < 0.5) avvisa("SERBATOIO VUOTO: IN OFFICINA, BENZINA", true);
                else if (bottone_ == 2) vai(Stanza::pista);
                else uscita_ = bottone_ == 3 ? Uscita::da_solo : Uscita::con_rivale;
            }
            if (bottone_ == 5) partita_.lavora(), partita_.salva(), avvisa("UN GIORNO DI LAVORO: +$" + std::to_string(Partita::PAGA), false);
            return;
        }
        case Stanza::officina:
            if (oriz) cambia_pezzo(oriz);
            if (vert) variante_ = (variante_ + vert + varianti()) % varianti(), fermo_da_ = 0, rivernicia();
            if (t == Tasto::conferma) compra();
            if (t == Tasto::indietro) stanza_ = Stanza::piazzale, rivernicia();
            return;
        case Stanza::banco:
            if (vert) cambia_auto(vert);
            if (t == Tasto::conferma) tirata_ = true, provata_ = 0, giri_ = auto_().scheda(auto_().montati).motore.omega_minimo * 30 / PI;
            if (t == Tasto::indietro) stanza_ = Stanza::piazzale;
            return;
        case Stanza::pista: return premi_pista(t);
    }
}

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
    if (stanza_ != Stanza::banco) return;
    const DatiMotore m = auto_().scheda(auto_().montati).motore;
    const double minimo = m.omega_minimo * 30 / PI, massimo = m.omega_massimo * 30 / PI;
    if (tirata_ && giri_ < massimo) giri_ = std::min(massimo, giri_ + (massimo - minimo) / 6.0 * dt), provata_ = giri_;   // sei secondi dal minimo al limite
    else tirata_ = false, giri_ = std::max(minimo + 12 * std::sin(tempo_ * 9), giri_ - 2600 * dt);
    fase_ = std::fmod(fase_ + giri_ / 120 * dt / 25, 1.0);   // venticinque volte più lento del vero, se no non si vede niente
}

void Garage::assesta() {
    alzata_ = quota_ponte(), fermo_da_ = 1;
    const Esemplare& e = auto_();
    for (const Montaggio& m : {e.tipo->catalogo.di_serie(), e.montati, visto()}) banco_.attendi(e.chiave(m), e.scheda(m));
    if (sfidante() && stanza_ == Stanza::pista) banco_.attendi(sua().chiave(sua().montati), sua().scheda(sua().montati));
}

QuadroSonoro Garage::suono() const {
    QuadroSonoro q;
    q.auto_[0].volume = q.auto_[1].volume = 0;
    if (stanza_ == Stanza::piazzale) q.mare = 1;
    if (stanza_ == Stanza::officina) q.mare = 0.3;
    if (stanza_ == Stanza::pista) q.folla = scontrino_ ? (scontrino_->vinta ? 0.85 : 0.5) : 0.32;
    if (stanza_ != Stanza::banco) return q;
    const Scheda s = auto_().scheda(auto_().montati);
    SuonoAuto& a = q.auto_[0];
    a.voce = voce(auto_().tipo->catalogo, auto_().montati, s), a.omega = giri_ * PI / 30, a.minimo = s.motore.omega_minimo, a.massimo = s.motore.omega_massimo;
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
    else piccolo_.disegna(t, W / 2, 528, s, tinta::GRIGIO, Allinea::centro);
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
    incolla(velo_, *s.foglio, s.vista->ruote, p, tinte_, segna);
    p.y = std::round(static_cast<float>(y) - (z + becc * 1.35f * ca) * misura), p.pende = std::clamp(-becc * sa, -0.08f, 0.08f);
    incolla(velo_, *s.foglio, s.vista->scocca, p, tinte_, segna);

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
        auto& foglio = fogli_[x.tipo->id];
        if (!foglio) foglio = fogli_di(x.tipo->id);
        const float misura = scala_sprite::misura(0) * 0.35f;
        const auto v = foglio->scegli(false, 90, misura);
        const Tinte sue = tinte_auto(palette_, x.tipo->modello, x.colore, VERNICE_B);
        Posa_sprite p;
        p.x = static_cast<float>(W - 14) - static_cast<float>(x.tipo->scheda.telaio.lunghezza) * misura / 2, p.y = SCENA + 264, p.scala = misura / v.misura;
        incolla(t, *v.foglio, v.vista->ruote, p, sue, ombra_), incolla(t, *v.foglio, v.vista->scocca, p, sue, ombra_);
    }
    const int lunga = I(tipo.scheda.telaio.lunghezza * scala_sprite::misura(0));
    const Vignetta& sagoma = sprite_->scegli(false, angolo_, scala_sprite::misura(0)).vista->scocca;   // tutta dentro lo schermo, anche la coda di un'Imperial
    const int cx = std::max(8 + sagoma.ax, std::min(590, W - 8 - sagoma.w + sagoma.ax));
    incolla_auto(t, cx, SCENA + 334, 0, angolo_, 0, e.montati, &acqua_, SCENA);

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

    int bx = 18;
    for (int i = 0; i < static_cast<int>(std::size(BOTTONI)); ++i) {
        const Rettangolo b{bx, 450, BOTTONI[i].larga, 62};
        bx += b.w + 6;
        const bool qui = i == bottone_;
        t.rettangolo_pieno(b.x, b.y, b.w, b.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(b.x, b.y, b.w, b.h, qui ? tinta::TURCHESE : tinta::FUMO);
        if (qui) t.cornice(b.x + 1, b.y + 1, b.w - 2, b.h - 2, tinta::TURCHESE);
        Posa_sprite p;
        p.x = static_cast<float>(b.x + 30), p.y = static_cast<float>(b.y + 31);
        cose_.incolla(t, cose_.trova(BOTTONI[i].icona), 1, p, tinte_uguali(), ombra_);
        doppio_.disegna(t, b.x + 60, b.y + 16, BOTTONI[i].nome, qui ? tinta::AVORIO : tinta::SABBIA);
        piccolo_.disegna(t, b.x + 60, b.y + 39, BOTTONI[i].sotto, qui ? tinta::SABBIA : tinta::GRIGIO);
        zona(b, [this, i] { bottone_ = i, premi(Tasto::conferma); });
    }
    zona({cx - lunga / 2, SCENA + 150, lunga / 2, 190}, [this] { premi(Tasto::gira_a_sinistra); }), zona({cx, SCENA + 150, lunga / 2, 190}, [this] { premi(Tasto::gira_a_destra); });
    aiuto(t, "DESTRA E SINISTRA SCEGLI   INVIO ENTRA   SU E GIÙ CAMBIA AUTO   Q/E GIRA L'AUTO   M SUONO   F11 SCHERMO INTERO   ESC ESCE");
}

void Garage::disegna_officina(Tela& t) {
    const Esemplare& e = auto_();
    const Tipo& tipo = *e.tipo;
    fascia(t, "OFFICINA");
    sfondo(t, interno_);
    lavagna(t);
    const int su = I(static_cast<double>(alzata_)), terra = SCENA + 330;
    const Vignetta& v = sprite_->scegli(false, 90, scala_sprite::misura(1)).vista->scocca;
    const int cx = std::min(PONTE_X, 712 - (v.w - v.ax));   // la coda non copre la lavagna
    if (su > 0) {   // il ponte esce dal pavimento: pistone fino alla botola, poi la testa sotto il telaio
        const int sotto = terra - su - 14;
        Posa_sprite p;
        p.x = PONTE_X, p.y = static_cast<float>(sotto + 28), p.fondo = terra + 4;
        cose_.incolla(t, cose_.trova("pistone"), 1, p, tinte_uguali(), ombra_);
        p.y = static_cast<float>(sotto);
        cose_.incolla(t, cose_.trova("ponte_testa"), 1, p, tinte_uguali(), ombra_);
    }
    incolla_auto(t, cx, terra, 1, 90, su, visto(), nullptr, 0);

    // le icone: un punto turchese dove il pezzo non è più quello di serie
    for (int i = 0; i < quante_voci(); ++i) {
        const Rettangolo c{33 + i * 56, 404, 54, 52};
        const bool qui = i == pezzo_;
        t.rettangolo_pieno(c.x, c.y, c.w, c.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE);
        if (qui) t.cornice(c.x, c.y, c.w, c.h, tinta::TURCHESE), t.cornice(c.x + 1, c.y + 1, c.w - 2, c.h - 2, tinta::TURCHESE);
        Posa_sprite p;
        p.x = static_cast<float>(c.x + 27), p.y = static_cast<float>(c.y + 26);
        cose_.incolla(t, cose_.trova("icona_" + (i < voci_pezzi() ? tipo.catalogo.pezzi[static_cast<std::size_t>(i)].id : std::string(ICONE_SERVIZI[i - voci_pezzi()]))), 1, p, tinte_uguali(), ombra_);
        if (i < voci_pezzi() && e.montati[static_cast<std::size_t>(i)] != 0) t.rettangolo_pieno(c.x + c.w - 9, c.y + 4, 5, 5, tinta::TURCHESE);
        if (i == voci_pezzi() + 1 && e.danneggiata()) t.rettangolo_pieno(c.x + c.w - 9, c.y + 4, 5, 5, tinta::ROSSO);
        zona(c, [this, i] { if (i != pezzo_) cambia_pezzo(i - pezzo_); });
    }

    std::string nome, scelta, testo, prezzo;
    std::uint8_t tono = tinta::AVORIO;
    const auto costa = [&](int q) { prezzo = "$" + std::to_string(q), tono = q > partita_.cassa ? tinta::ROSSO : tinta::AVORIO; };
    if (vernice()) {
        nome = "VERNICE", scelta = grande_scritto(tipo.modello.colori[static_cast<std::size_t>(variante_)].first), testo = "Una mano di fondo, tre di smalto e la cera. I colori sono quelli del listino dell'epoca.";
        if (variante_ == montata()) prezzo = "È LA SUA", tono = tinta::TURCHESE;
        else costa(Partita::VERNICIATURA);
    } else if (ripara()) {
        nome = "RIPARAZIONI", scelta = e.danneggiata() ? "RADDRIZZA TUTTO" : "TUTTO A POSTO";
        double peggio = 0;
        for (const double a : e.ammaccatura) peggio = std::max(peggio, a);
        const double storta = std::max(std::abs(e.storta[0]), std::abs(e.storta[1])) * 180 / PI;
        testo = e.danneggiata() ? "Ammaccatura più profonda: " + numero(peggio * 100) + " cm. " + (storta > 0.06 ? "Ruote davanti storte di " + numero(storta, 1) + " gradi: l'auto tira da una parte." : "Le ruote davanti sono dritte.") : "Nessuna ammaccatura e ruote dritte. Meglio così.";
        if (e.danneggiata()) costa(partita_.prezzo_riparazione());
    } else if (benzina()) {
        nome = "BENZINA", scelta = variante_ == 0 ? "20 LITRI" : "IL PIENO";
        testo = "Nel serbatoio ci sono " + numero(e.benzina, 1) + " litri su " + numero(tipo.scheda.liquidi.serbatoio) + ". Costa 29,9 centesimi al gallone, come dice l'insegna.";
        costa(partita_.prezzo_benzina(variante_ == 0 ? 20.0 : 1e3));
    } else {
        const Pezzo& p = tipo.catalogo.pezzi[static_cast<std::size_t>(pezzo_)];
        const Scelta& s = p.scelte[static_cast<std::size_t>(variante_)];
        nome = p.nome, scelta = s.nome, testo = s.testo;
        if (variante_ == montata()) prezzo = "MONTATO", tono = tinta::TURCHESE;
        else if (const int q = partita_.prezzo(pezzo_, variante_); q == 0) prezzo = "NELLE SCORTE", tono = tinta::VERDE;
        else costa(q);
    }
    doppio_.disegna(t, 34, 466, nome, tinta::TURCHESE);
    const int x = 214, n = varianti();
    if (n > 1) {   // su e giù scorrono le varianti
        for (int k = 0; k < 5; ++k) t.linea_orizzontale(x - k, x + k, 463 + k, tinta::SABBIA), t.linea_orizzontale(x - k, x + k, 482 - k, tinta::SABBIA);
        zona({x - 14, 458, 28, 15}, [this] { premi(Tasto::su); }), zona({x - 14, 473, 28, 15}, [this] { premi(Tasto::giu); });
    }
    const int fine = doppio_.disegna(t, x + 18, 466, scelta, tinta::AVORIO);
    if (n > 1) piccolo_.disegna(t, fine + 6, 472, std::to_string(variante_ + 1) + "/" + std::to_string(n), tinta::GRIGIO);
    if (!prezzo.empty()) {
        const int largo = doppio_.misura(prezzo) + 28;
        t.rettangolo_pieno(W - 34 - largo, 461, largo, 24, tinta::NOTTE), t.cornice(W - 34 - largo, 461, largo, 24, tinta::FUMO);
        doppio_.disegna(t, W - 48, 466, prezzo, tono, Allinea::destra);
        zona({W - 34 - largo, 461, largo, 24}, [this] { premi(Tasto::conferma); });
    }
    int y = 490;
    for (const std::string& r : a_capo(doppio_, testo, W - 68)) doppio_.disegna(t, 34, y, r, tinta::GRIGIO), y += 17;
    aiuto(t, "DESTRA E SINISTRA PEZZO   SU E GIÙ VARIANTE   INVIO MONTA   ESC PIAZZALE");
}

// Il gesso sulla lavagna: come va l'auto adesso e come andrebbe con il pezzo che si guarda
void Garage::lavagna(Tela& t) {
    const Esemplare& e = auto_();
    const Montaggio nuovo = visto(), serie = e.tipo->catalogo.di_serie();
    const bool confronto = nuovo != e.montati;   // altrimenti si confronta con come è uscita dalla fabbrica
    const Montaggio &a = confronto ? e.montati : serie, &b = confronto ? nuovo : e.montati;
    const Numeri na = banco_.chiedi(e.chiave(a), e.scheda(a));
    // le prove della variante partono quando la scelta sta ferma un momento, se no ogni tasto ne lancerebbe quattro
    const bool aspetta = confronto && fermo_da_ < 0.25 && !banco_.pronti(e.chiave(b));
    const Numeri nb = aspetta ? Numeri{} : banco_.chiedi(e.chiave(b), e.scheda(b));
    const int x = 716, y = SCENA + 44;
    const auto gesso = [&](int px, int py, const std::string& s, std::uint8_t c, Allinea al = Allinea::sinistra) { piccolo_.disegna(t, px, py, s, c, al); };
    gesso(x + 14, y + 10, "PROVA SU STRADA", tinta::SABBIA);
    gesso(x + 162, y + 10, confronto ? "ORA" : "SERIE", tinta::GRIGIO, Allinea::destra), gesso(x + 218, y + 10, confronto ? "DOPO" : "ORA", tinta::AVORIO, Allinea::destra);
    for (int i = x + 13; i < x + 219; ++i) if (caso(static_cast<std::uint32_t>(i)) % 5) t.pixel(i, y + 21, tinta::GRIGIO);
    const std::string calda = "QUINTA DA " + numero(da_caldi(e.tipo->scheda)) + " M";   // cinque di fila: chi ha i tamburi se ne accorge
    struct Riga { const char* nome; double a, b; int decimali; bool subito, meno_e_meglio; };
    const Riga righe[] = {{"POTENZA CV", na.cv, nb.cv, 0, true, false}, {"COPPIA NM", na.nm, nb.nm, 0, true, false}, {"PESO KG", na.kg, nb.kg, 0, true, true}, {"0-100 KM/H S", na.t100, nb.t100, 1, false, true},
                          {"400 METRI S", na.t400, nb.t400, 1, false, true}, {"USCITA KM/H", na.v400, nb.v400, 0, false, false}, {"MASSIMA KM/H", na.massima, nb.massima, 0, false, false},
                          {"FRENATA 97-0 M", na.frenata, nb.frenata, 1, false, true}, {calda.c_str(), na.calda, nb.calda, 0, false, true}, {"CURVA G", na.tenuta, nb.tenuta, 2, false, false}};
    int r = y + 27;
    for (const Riga& q : righe) {
        const bool ha = q.subito || na.pronti, hb = !aspetta && (q.subito || nb.pronti);
        const std::string sa = ha ? numero(q.a, q.decimali) : "…", sb = hb ? numero(q.b, q.decimali) : "…";
        gesso(x + 14, r, q.nome, tinta::GRIGIO), gesso(x + 162, r, sa, tinta::GRIGIO, Allinea::destra);
        const bool meglio = (q.b > q.a) != q.meno_e_meglio;
        gesso(x + 218, r, sb, !ha || !hb || sa == sb ? tinta::AVORIO : meglio ? tinta::TURCHESE : tinta::ARANCIO, Allinea::destra);
        r += 11;
    }
}

// Il motore in sezione, con sopra e ai lati i pezzi scelti
void Garage::motore(Tela& t, int x, int y) {
    const Esemplare& e = auto_();
    const Catalogo& c = e.tipo->catalogo;
    const Tinte uguali = tinte_uguali();
    const auto figura = [&](const char* pezzo) { const auto i = static_cast<std::size_t>(c.trova(pezzo)); return std::to_string(c.pezzi[i].scelte[static_cast<std::size_t>(e.montati[i])].figura); };
    const auto metti = [&](const FoglioCose& f, const std::string& nome, int px, int py) {
        Posa_sprite p;
        p.x = static_cast<float>(px), p.y = static_cast<float>(py), p.fondo = QUADRO;
        f.incolla(t, f.trova(nome), 1, p, uguali, ombra_);
    };
    const auto punto = [&](const std::string& nome) { const Vignetta& v = motore_.cosa(motore_.trova("punto_" + nome)).misure[0].second; return std::pair{x - v.ax, y - v.ay}; };
    for (const char* lato : {"s", "d"}) {
        if (!motore_.ha(std::string("punto_scarico_") + lato)) continue;   // un motore in linea scarica da una parte sola
        const auto [px, py] = punto(std::string("scarico_") + lato);
        metti(cose_, "scarico_" + figura("scarico") + "_" + lato, px, py);
    }
    metti(motore_, "fermo", x, y), metti(motore_, "moto_" + std::to_string(static_cast<int>(fase_ * 48) % 48), x, y);
    const auto [px, py] = punto("presa");
    metti(cose_, "presa_" + figura("aspirazione"), px, py);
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
    doppio_.disegna(t, 18, 410, grande_scritto(tipo.modello.nome), tinta::AVORIO);
    piccolo_.disegna(t, W - 18, 414, grande_scritto(s.motore.sigla) + "   " + numero(s.motore.cilindrata * 1e6) + " CC   COMPRESSIONE " + numero(s.motore.compressione, 1) + ":1", tinta::GRIGIO, Allinea::destra);
    const Montaggio serie = tipo.catalogo.di_serie();
    const Numeri na = banco_.chiedi(e.chiave(serie), tipo.scheda), nb = banco_.chiedi(e.chiave(e.montati), s);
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
    aiuto(t, "INVIO TIRATA A TUTTO GAS   SU E GIÙ CAMBIA AUTO   ESC PIAZZALE   IL MOTORE GIRA 25 VOLTE PIÙ LENTO DEL VERO");
}

void Garage::disegna(Tela& t) {
    zone_.clear();
    t.togli_ritaglio();
    if (stanza_ == Stanza::piazzale) disegna_piazzale(t);
    else if (stanza_ == Stanza::officina) disegna_officina(t);
    else if (stanza_ == Stanza::pista) disegna_pista(t);
    else disegna_banco(t);
}

}  // namespace octane
