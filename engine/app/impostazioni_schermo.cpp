#include "impostazioni_schermo.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>

#include "scritte.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, FASCIA = 36, LISTA = 12, LARGA = 604, NOTA = 628, CIMA = 44, RIGA = 21, TITOLO = 19, BARRA = 344, LUNGA = 150;
constexpr double DURA_ASSAGGIO = 1.6;
}  // namespace

SchermataImpostazioni::SchermataImpostazioni(Impostazioni& i, const Legenda& l, int schermi)
    : i_(i), legenda_(l), schermi_(schermi), palette_(Palette::carica(DATI + "/palette/tramonto.pal")), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()) {
    vai(PaginaImpostazioni::video);
    if (!i_.avviso().empty()) avvisa(i_.avviso(), true);
}

void SchermataImpostazioni::vai(PaginaImpostazioni p, int riga) {
    pagina_ = p, righe_.clear(), sicuro_ = false;
    for (const auto& r : voci_impostazioni()) if (r.pagina == p) righe_.push_back(&r);
    riga_ = std::clamp(riga, 0, static_cast<int>(righe_.size()) + 1);
}

void SchermataImpostazioni::sposta(int di) {
    const int n = static_cast<int>(righe_.size()) + 2;
    riga_ = ((riga_ + di) % n + n) % n, sicuro_ = false;
}

bool SchermataImpostazioni::dorme(V v) const {
    if (v == V::finestra) return i_.si(V::schermo_intero);
    if (v == V::schermo) return schermi_ < 2;
    if (v == V::sterzo || v == V::trazione || v == V::frenata || v == V::frizione || v == V::cambio) return i_.di(V::aiuti) != 3;
    if (v == V::durata_annunci) return !i_.si(V::annunci);
    return voce(v).pagina == PaginaImpostazioni::audio && v != V::suono && !i_.si(V::suono);
}

void SchermataImpostazioni::toccata(V v) {
    if (voce(v).pagina == PaginaImpostazioni::audio) {
        if (!assaggio_ || *assaggio_ != v || tempo_ - assaggio_da_ > DURA_ASSAGGIO) colpi_ += v == V::urti, rintocchi_ += v == V::campanello;
        assaggio_ = v, assaggio_da_ = tempo_;
    }
    try { i_.salva(); }
    catch (const std::exception&) { avvisa("NON RIESCO A SALVARE LE IMPOSTAZIONI", true); }
}

void SchermataImpostazioni::cambia(int di) {
    const auto* v = qui();
    if (!v || v->apre) return;
    const int a = v->v == V::schermo ? std::min(v->a, schermi_ - 1) : v->a, prima = i_.di(v->v);
    int n = prima + di * v->passo;
    if (!*v->unita && a > v->da) n = n > a ? v->da : n < v->da ? a : n;        // le parole girano in tondo, i numeri si fermano
    i_.metti(v->v, std::clamp(n, v->da, a));
    if (i_.di(v->v) != prima) toccata(v->v);
}

void SchermataImpostazioni::ripristina() {
    if (const auto* v = qui(); v && !v->apre) i_.metti(v->v, v->serie), toccata(v->v), avvisa(std::string(v->nome) + ": DI SERIE", false);
}

void SchermataImpostazioni::conferma() {
    if (const auto* v = qui()) {
        if (v->apre) apre_ = v->v;
        else if (!*v->unita) cambia(1);
        else ripristina();
        return;
    }
    if (!sicuro_) return sicuro_ = true, avvisa("ANCORA UNA VOLTA PER CONFERMARE", false);
    sicuro_ = false;
    if (riga_ == static_cast<int>(righe_.size())) i_.di_serie(pagina_), avvisa(std::string(nome_pagina(pagina_)) + ": TUTTO DI SERIE", false);
    else { for (int p = 0; p < static_cast<int>(PaginaImpostazioni::N); ++p) i_.di_serie(static_cast<PaginaImpostazioni>(p)); avvisa("TUTTE LE IMPOSTAZIONI DI SERIE", false); }
    try { i_.salva(); }
    catch (const std::exception&) { avvisa("NON RIESCO A SALVARE LE IMPOSTAZIONI", true); }
}

void SchermataImpostazioni::premi(const Lettore& l) {
    if (l.scatta(Azione::indietro) || l.scatta(Azione::impostazioni)) { finita_ = true; return; }
    constexpr int n = static_cast<int>(PaginaImpostazioni::N);
    if (const int di = static_cast<int>(l.scatta(Azione::gira_destra)) - static_cast<int>(l.scatta(Azione::gira_sinistra))) return vai(static_cast<PaginaImpostazioni>((static_cast<int>(pagina_) + di + n) % n));
    if (const int di = static_cast<int>(l.scatta(Azione::giu)) - static_cast<int>(l.scatta(Azione::su))) sposta(di);
    if (const int di = static_cast<int>(l.scatta(Azione::destra)) - static_cast<int>(l.scatta(Azione::sinistra))) cambia(di);
    if (l.scatta(Azione::ripristina)) ripristina();
    if (l.scatta(Azione::conferma)) conferma();
}

void SchermataImpostazioni::clicca(int x, int y) {
    for (std::size_t k = zone_.size(); k-- > 0;)
        if (const auto& r = zone_[k].first; x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) { const auto f = zone_[k].second; return f(); }
}

QuadroSonoro SchermataImpostazioni::suono() const {
    QuadroSonoro q;
    q.urti = colpi_, q.colpo = 7, q.rintocchi = rintocchi_;
    const double t = tempo_ - assaggio_da_;
    if (!assaggio_ || t > DURA_ASSAGGIO) return q;
    const double su = std::sin(std::min(1.0, t / 0.9) * 1.5707963);              // una sgasata
    const auto sgasa = [&](SuonoAuto& a) { a.acceso = true, a.omega = 90 + 330 * su, a.carico = t < 0.9 ? 0.9 : 0.1, a.volume = 0.8; };
    switch (*assaggio_) {
        case V::soffio: sgasa(q.auto_[0]), q.auto_[0].voce.compressore = true; break;
        case V::gomme: q.auto_[0].gomme = 0.7; break;
        case V::vento: q.vento = 44; break;
        case V::rivale: case V::stereo: sgasa(q.auto_[1]), q.auto_[1].lato = 0.8; break;
        case V::folla: q.folla = 0.8; break;
        case V::mare: q.mare = 1; break;
        case V::urti: case V::campanello: break;
        default: sgasa(q.auto_[0]); break;
    }
    if (*assaggio_ != V::rivale && *assaggio_ != V::stereo) q.auto_[1].volume = 0;
    else q.auto_[0].volume = 0;
    return q;
}

// ---------------------------------------------------------------- disegno

void SchermataImpostazioni::disegna(Tela& t) {
    zone_.clear(), t.togli_ritaglio();
    for (int y = 0; y < ALTEZZA_TELA; ++y) for (int x = 0; x < W; ++x) t.pixel(x, y, (x + y) % 4 == 0 && y % 2 == 0 ? tinta::INCHIOSTRO : tinta::NERO);
    t.rettangolo_pieno(0, 0, W, FASCIA, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, FASCIA - 1, tinta::TURCHESE);
    int x = doppio_.disegna(t, 18, 11, "IMPOSTAZIONI", tinta::TURCHESE) + 20;
    for (int p = 0; p < static_cast<int>(PaginaImpostazioni::N); ++p) {
        const char* nome = nome_pagina(static_cast<PaginaImpostazioni>(p));
        const bool qui = p == static_cast<int>(pagina_);
        const int w = doppio_.misura(nome) + 22;
        t.rettangolo_pieno(x, 6, w, 24, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(x, 6, w, 24, qui ? tinta::TURCHESE : tinta::FUMO);
        doppio_.disegna(t, x + w / 2, 11, nome, qui ? tinta::AVORIO : tinta::GRIGIO, Allinea::centro);
        zona({x, 6, w, 24}, [this, p] { vai(static_cast<PaginaImpostazioni>(p)); });
        x += w + 6;
    }
    int y = CIMA;
    const char* gruppo = "";
    const int n = static_cast<int>(righe_.size());
    for (int r = 0; r < n + 2; ++r) {
        const bool qui = r == riga_;
        if (r < n && std::strcmp(gruppo, righe_[static_cast<std::size_t>(r)]->gruppo) != 0) {
            gruppo = righe_[static_cast<std::size_t>(r)]->gruppo;
            piccolo_.disegna(t, LISTA + 6, y + 8, gruppo, tinta::TURCHESE);
            t.linea_orizzontale(LISTA + 14 + piccolo_.misura(gruppo), LISTA + LARGA - 7, y + 11, tinta::FUMO), y += TITOLO;
        }
        if (r == n) y += 10;
        if (qui) t.rettangolo_pieno(LISTA, y, LARGA, RIGA - 1, tinta::BOTTIGLIA), t.cornice(LISTA, y, LARGA, RIGA - 1, tinta::TURCHESE);
        if (r >= n) {
            const std::string s = r == n ? std::string("RIMETTI DI SERIE TUTTA LA PAGINA ") + nome_pagina(pagina_) : "RIMETTI DI SERIE TUTTE LE IMPOSTAZIONI";
            piccolo_.disegna(t, LISTA + 12, y + 7, s, qui ? (sicuro_ ? tinta::ARANCIO : tinta::AVORIO) : tinta::GRIGIO);
            zona({LISTA, y, LARGA, RIGA}, [this, r] { if (riga_ != r) riga_ = r, sicuro_ = false; conferma(); });
            y += RIGA;
            continue;
        }
        const Voce_impostazione& v = *righe_[static_cast<std::size_t>(r)];
        const bool spenta = dorme(v.v);
        doppio_.misura(v.nome) < BARRA - LISTA - 24 ? doppio_.disegna(t, LISTA + 12, y + 3, v.nome, spenta ? tinta::GRIGIO : qui ? tinta::AVORIO : tinta::SABBIA)
                                                     : piccolo_.disegna(t, LISTA + 12, y + 7, v.nome, spenta ? tinta::GRIGIO : qui ? tinta::AVORIO : tinta::SABBIA);
        const std::uint8_t c = spenta ? tinta::FUMO : i_.di(v.v) == v.serie || v.apre ? tinta::TURCHESE : tinta::VERDE;   // verde quello che si è cambiato
        zona({LISTA, y, LARGA, RIGA}, [this, r] { riga_ = r, sicuro_ = false; if (const auto* q = this->qui(); q->apre || !*q->unita) conferma(); });
        if (v.apre) doppio_.disegna(t, LISTA + LARGA - 30, y + 3, "APRI", c, Allinea::destra), piccolo_.disegna(t, LISTA + LARGA - 18, y + 7, ">", c);
        else if (*v.unita) {
            const double k = static_cast<double>(i_.di(v.v) - v.da) / (v.a - v.da), s = static_cast<double>(v.serie - v.da) / (v.a - v.da);
            t.rettangolo_pieno(BARRA, y + 7, LUNGA, 7, tinta::NOTTE), t.rettangolo_pieno(BARRA, y + 7, I(LUNGA * k), 7, c);
            t.linea_verticale(BARRA + I((LUNGA - 1) * s), y + 5, y + 15, tinta::GRIGIO), t.rettangolo_pieno(BARRA + I((LUNGA - 4) * k), y + 4, 4, 13, spenta ? tinta::GRIGIO : tinta::AVORIO);
            doppio_.disegna(t, LISTA + LARGA - 18, y + 3, i_.scritto(v.v), c, Allinea::destra);
            for (int q = 0; q < 10; ++q) zona({BARRA - 7 + q * (LUNGA + 14) / 10, y, (LUNGA + 14) / 10 + 1, RIGA}, [this, r, q] { riga_ = r; const auto& w = *this->qui(); i_.metti(w.v, w.da + I((w.a - w.da) * q / 9.0)), toccata(w.v); });
        } else {
            const std::string s = i_.scritto(v.v);
            doppio_.disegna(t, LISTA + LARGA - 34, y + 3, s, c, Allinea::destra);
            if (qui) piccolo_.disegna(t, LISTA + LARGA - 18, y + 7, ">", c), piccolo_.disegna(t, LISTA + LARGA - 46 - doppio_.misura(s), y + 7, "<", c);
            zona({LISTA + LARGA - 60 - doppio_.misura(s), y, 24, RIGA}, [this, r] { riga_ = r, cambia(-1); });
        }
        y += RIGA;
    }
    spiegazione(t);
    t.rettangolo_pieno(0, 517, W, 23, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, 517, tinta::FUMO);
    if (tempo_ < fino_) doppio_.disegna(t, W / 2, 522, avviso_, male_ ? tinta::ARANCIO : tinta::VERDE, Allinea::centro);
    else legenda_.riga(t, W / 2, 526, "{su}{giu} VOCE   {sinistra}{destra} CAMBIA   {conferma} APRE, O AVANTI   {ripristina} DI SERIE   {gira_sinistra}{gira_destra} PAGINA   {indietro} CHIUDI", tinta::GRIGIO);
}

void SchermataImpostazioni::spiegazione(Tela& t) {
    const Rettangolo q{NOTA, CIMA, W - NOTA - 12, 466};
    t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, tinta::FUMO);
    int y = q.y + 14;
    const auto scrivi = [&](const std::string& s, std::uint8_t c) { for (const auto& r : a_capo(piccolo_, s, q.w - 32)) piccolo_.disegna(t, q.x + 16, y, r, c), y += 13; y += 7; };
    const auto* v = qui();
    if (!v) {
        for (const auto& s : a_capo(doppio_, "DI SERIE", q.w - 32)) doppio_.disegna(t, q.x + 16, y, s, tinta::AVORIO), y += 24;
        return scrivi(riga_ == static_cast<int>(righe_.size()) ? "Tutte le voci di questa pagina tornano come quando il gioco è nuovo. Le altre pagine restano come sono." :
                      "Tutte e cinque le pagine tornano come quando il gioco è nuovo. I tasti e i profili dei pad no: quelli si rimettono a posto in CHI FA COSA. La partita non si tocca.", tinta::SABBIA);
    }
    for (const auto& s : a_capo(doppio_, v->nome, q.w - 32)) doppio_.disegna(t, q.x + 16, y, s, tinta::AVORIO), y += 22;
    y += 6, scrivi(v->spiega, tinta::SABBIA);
    if (dorme(v->v)) scrivi(v->v == V::schermo ? "Adesso ce n'è uno solo." : v->v == V::finestra ? "Adesso il gioco è a schermo intero: si vedrà quando torna in finestra." : v->v == V::durata_annunci ? "Adesso i cartellini sono spenti." :
                            v->pagina == PaginaImpostazioni::audio ? "Adesso il suono è spento." : "Vale quando la voce AIUTI dice MIEI.", tinta::ARANCIO);
    if (v->apre) return;
    if (*v->unita) scrivi("Da " + std::to_string(v->da) + v->unita + " a " + std::to_string(v->a) + v->unita + ", di serie " + std::to_string(v->serie) + v->unita + ".", tinta::GRIGIO);
    else {
        const int n = v->v == V::schermo ? std::min(static_cast<int>(v->scelte.size()), schermi_) : static_cast<int>(v->scelte.size());
        for (int k = 0; k < n; ++k) {
            const bool si = i_.di(v->v) - v->da == k;
            t.cornice(q.x + 16, y - 1, 9, 9, si ? tinta::TURCHESE : tinta::FUMO);
            if (si) t.rettangolo_pieno(q.x + 18, y + 1, 5, 5, tinta::TURCHESE);
            piccolo_.disegna(t, q.x + 32, y, std::string(v->scelte[static_cast<std::size_t>(k)]) + (v->serie - v->da == k ? "   (DI SERIE)" : ""), si ? tinta::AVORIO : tinta::GRIGIO);
            const auto& chi = *v;
            zona({q.x + 12, y - 3, q.w - 24, 14}, [this, &chi, k] { i_.metti(chi.v, chi.da + k), toccata(chi.v); });
            y += 14;
        }
        y += 7;
    }
    esempio(t, *v, std::max(y + 6, q.y + 270));
}

// Un disegno dove le parole non bastano
void SchermataImpostazioni::esempio(Tela& t, const Voce_impostazione& v, int y) {
    const int x = NOTA + 16, w = W - NOTA - 44;
    if (v.v == V::riempimento) {                         // uno schermo più largo di 16:9, e dove ci finisce il gioco
        const Rettangolo s{x + 24, y, w - 48, 104};
        t.rettangolo_pieno(s.x - 4, s.y - 4, s.w + 8, s.h + 8, tinta::FUMO), t.rettangolo_pieno(s.x, s.y, s.w, s.h, tinta::NERO);
        const int modo = i_.di(v.v), alto = modo == 2 ? 72 : s.h, largo = modo == 1 ? s.w : alto * 16 / 9;
        const Rettangolo g{s.x + (s.w - largo) / 2, s.y + (s.h - alto) / 2, largo, alto};
        t.rettangolo_pieno(g.x, g.y, g.w, g.h / 2, CIELO * 16 + 6), t.rettangolo_pieno(g.x, g.y + g.h / 2, g.w, g.h - g.h / 2, tinta::NOTTE);
        for (int j = 0; j < g.h / 2; ++j) t.linea_orizzontale(g.x + g.w / 2 - 3 - j * g.w / (g.h * 2), g.x + g.w / 2 + 3 + j * g.w / (g.h * 2), g.y + g.h / 2 + j, tinta::GRIGIO);
        const int rx = g.w * alto / (alto * 16 / 9) / 9, ry = g.h / 9;       // il sole: tondo solo se le proporzioni tengono
        for (int j = -ry; j <= 0; ++j) { const int m = I(rx * std::sqrt(1.0 - static_cast<double>(j * j) / (ry * ry))); t.linea_orizzontale(g.x + g.w / 2 - m, g.x + g.w / 2 + m, g.y + g.h / 2 + j, LUCI * 16 + 6); }
        t.cornice(g.x, g.y, g.w, g.h, tinta::TURCHESE);
    } else if (std::strcmp(v.gruppo, "COLORI") == 0) {   // le sedici scale della tavolozza: la correzione vale per tutto lo schermo, qui si vede dove
        for (int r = 0; r < 16; ++r) for (int c = 0; c < 16; ++c) t.rettangolo_pieno(x + c * (w / 16), y + r * 9, w / 16, 9, static_cast<std::uint8_t>(r * 16 + c));
    } else if (v.v == V::velocita) {                     // la mezzeria che corre a quel ritmo
        t.rettangolo_pieno(x, y, w, 46, tinta::NOTTE), t.linea_orizzontale(x, x + w - 1, y + 3, tinta::AVORIO), t.linea_orizzontale(x, x + w - 1, y + 42, tinta::AVORIO);
        const int passo = I(std::fmod(tempo_ * i_.ritmo() * 130, 48.0));
        for (int k = -48; k < w; k += 48) for (int j = 0; j < 26; ++j) if (const int p = k + 48 - passo + j; p >= 0 && p < w) t.linea_verticale(x + p, y + 21, y + 24, LUCI * 16 + 6);
        piccolo_.disegna(t, x, y + 56, i_.ritmo() < 0.999 ? "TEMPI E PRIMATI: A PARTE" : "TEMPI E PRIMATI: VALGONO", i_.ritmo() < 0.999 ? tinta::ARANCIO : tinta::VERDE);
    }
}

}  // namespace octane
