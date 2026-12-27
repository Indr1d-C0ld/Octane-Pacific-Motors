#include "comandi_schermo.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>

#include "scritte.hpp"

namespace octane {

namespace {

const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, FASCIA = 36, CX = 480, CY = 214;       // il centro del pad disegnato
constexpr int RIGA = 14, PRIMA = 58;                                      // la tabella delle azioni
constexpr const char* PAGINE[] = {"IL PAD", "CHI FA COSA", "REGOLAZIONI"};
constexpr const char* BOTTONI_NOMI[] = {"PROFILO", "TARA LE LEVE", "INSEGNA I TASTI", "PROVA A VIBRARE", "TORNA DI SERIE", "ESPORTA", "ALTRO PAD"};
constexpr const char* BOTTONI_SPIEGA[] = {"SU E GIÙ CAMBIA PRESET: DISPOSIZIONE, NOMI DEI TASTI E REGOLAZIONI. LA TARATURA RESTA",
                                          "TROVA IL CENTRO E GLI ESTREMI VERI DI LEVETTE E GRILLETTI: DIECI SECONDI, UNA VOLTA SOLA",
                                          "PER UN PAD O UN VOLANTE CHE IL GIOCO NON CONOSCE, O QUANDO I TASTI SONO SCAMBIATI",
                                          "PRIMA IL MOTORINO PESANTE, POI QUELLO LEGGERO",
                                          "RIMETTE DISPOSIZIONE E REGOLAZIONI COM'ERANO NEL PRESET",
                                          "SCRIVE IL TUO PROFILO IN UN FILE DA TENERE O DA DARE A UN ALTRO",
                                          "PASSA AL PROSSIMO COLLEGATO"};

const char* breve(Azione a) {
    switch (a) {
        case Azione::sterzo_sinistra: case Azione::sterzo_destra: return "STERZO";
        case Azione::su: case Azione::giu: case Azione::sinistra: case Azione::destra: return "SCORRI";
        case Azione::gira_sinistra: case Azione::gira_destra: return "GIRA";
        case Azione::vista: return "VISTA";
        case Azione::aiuti: return "AIUTI";
        case Azione::schermo_intero: return "SCHERMO";
        default: return dati(a).nome;
    }
}

std::string per_cento(double v) { return numero(v * 100) + " %"; }

}  // namespace

SchermataComandi::SchermataComandi(LibroComandi& libro, const Lettore& lettore, const Legenda& legenda)
    : libro_(libro), lettore_(lettore), legenda_(legenda), palette_(Palette::carica(DATI + "/palette/tramonto.pal")), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()),
      medio_(Carattere::carica(DATI + "/caratteri/stampino16.fnt")) {
    ombra_ = palette_.ombra(0.62), buio_ = palette_.ombra(0.35);
    libro_.rileggi();
    if (!libro_.avviso().empty()) avvisa(libro_.avviso(), true);
    const auto& v = libro_.libreria();           // senza pad si comincia da quello per cui il gioco è nato
    const auto muta = std::find_if(v.begin(), v.end(), [](const Preset& p) { return p.id == "trust_gxt_542_muta"; });
    if (muta != v.end()) vetrina_ = static_cast<std::size_t>(muta - v.begin());
}

const Preset& SchermataComandi::preset() const {
    if (const Profilo* p = mio()) return libro_.preset(p->preset);
    if (attivo_) return libro_.riconosci(*attivo_);
    return libro_.libreria()[std::min(vetrina_, libro_.libreria().size() - 1)];
}

const Disposizione& SchermataComandi::disposizione() const { const Profilo* p = mio(); return p ? p->pad : preset().pad; }

void SchermataComandi::scegli(const std::string& id) {
    for (std::size_t i = 0; i < libro_.libreria().size(); ++i) if (libro_.libreria()[i].id == id) vetrina_ = i;
}

bool SchermataComandi::ha(Bottone b) const {
    if (b == PROFILO) return !attivo_ || attivo_->noto;
    if (b == INSEGNA) return attivo_.has_value();
    if (b == ALTRO) return quanti_ > 1;
    if (b == VIBRA) return mio() && attivo_->vibra;
    return mio() != nullptr;
}

double SchermataComandi::quanto(Controllo c) const {
    static const TaraturaPad CRUDA;
    const Profilo* p = mio();
    return premuto(ora_, c, p ? p->taratura : CRUDA, p ? p->regole : preset().regole);
}

void SchermataComandi::salva() {
    try { libro_.salva(); }
    catch (const std::exception&) { avvisa("NON RIESCO A SALVARE I COMANDI", true); }
}

Scossa SchermataComandi::scossa() const {
    const double t = tempo_ - prova_da_;
    if (t < 0 || t > 1.3) return {};
    if (saggio_.basso > 0 || saggio_.alto > 0) return t < 0.35 ? saggio_ : Scossa{};   // l'assaggio di una regolazione
    const double v = mio() ? std::max(0.2, mio()->regole.vibra) : 0;
    return t < 0.6 ? Scossa{v, 0} : t > 0.7 ? Scossa{0, v} : Scossa{};
}

// ---------------------------------------------------------------- comandi

void SchermataComandi::avanza(double dt, const Ingressi& i, const Apparecchio* a, const Grezzo& g) {
    tempo_ += dt, ora_ = i, grezzo_ = g;
    const std::string prima = attivo_ ? attivo_->sigla() : "", adesso = a ? a->sigla() : "";
    attivo_ = a ? std::optional<Apparecchio>{*a} : std::nullopt;
    if (prima != adesso) {                       // collegato o staccato mentre si guardava
        taratore_.reset(), insegnante_.reset(), cattura_ = false, riga_ = 0;
        if (a) (void)libro_.profilo(*a);
        bottone_ = a && !a->noto ? INSEGNA : PROFILO;
    }
    if (insegnante_) {                           // qui il pad non sa ancora dire «conferma»: si va avanti con la tastiera
        insegnante_->guarda(g, dt);
        if (i.tasti_scesi[40]) insegnante_->salta();
        if (i.tasti_scesi[42]) insegnante_->indietro();
        if (insegnante_->finito()) {
            Profilo& p = libro_.profilo(*attivo_);
            p.mappa = insegnante_->mappa(), p.taratura = {}, mappa_nuova_ = Mappa{attivo_->sigla(), p.mappa};
            insegnante_.reset(), rilascio_ = true, bottone_ = TARATURA, salva(), avvisa("IMPARATO. ORA CONVIENE TARARE LE LEVE", false);
        } else if (i.tasti_scesi[41]) insegnante_.reset(), rilascio_ = true, avvisa("LASCIATO COM'ERA", false);
        return;
    }
    if (taratore_) {
        const auto passo = taratore_->passo();
        taratore_->guarda(i, dt);
        const bool chiudi = passo == Taratore::Passo::giro && (lettore_.scatta(Azione::conferma) || i.tasti_scesi[40]);
        if (i.tasti_scesi[41] || lettore_.scatta(Azione::indietro)) return taratore_.reset(), rilascio_ = true, avvisa("TARATURA LASCIATA COM'ERA", false);
        if (!chiudi) return;
        taratore_->chiudi();
        Profilo& p = libro_.profilo(*attivo_);
        p.taratura = taratore_->risultato();
        const double serve = std::ceil((taratore_->rumore() * 3 + 0.01) * 100) / 100;   // le leve che tremano vogliono più zona morta
        const bool alza = serve > p.regole.zona_sinistra;
        p.regole.zona_sinistra = std::max(p.regole.zona_sinistra, serve), p.regole.zona_destra = std::max(p.regole.zona_destra, serve);
        avvisa(alza ? "TARATE. A RIPOSO TREMANO: ZONA MORTA ALZATA AL " + per_cento(serve) : "TARATE. LA ZONA MORTA VA BENE COSÌ", false);
        taratore_.reset(), rilascio_ = true, salva();
        return;
    }
    if (cattura_) return prendi(i, dt);
    if (rilascio_) {                             // il tasto che ha appena finito un lavoro non ne comincia un altro
        rilascio_ = std::find(i.tasti.begin(), i.tasti.end(), true) != i.tasti.end() || std::find(i.pulsanti.begin(), i.pulsanti.end(), true) != i.pulsanti.end();
        return;
    }
    const auto s = [&](Azione x) { return lettore_.scatta(x); };
    if (s(Azione::indietro)) { finita_ = true, salva(); return; }
    if (const int lato = s(Azione::gira_destra) - s(Azione::gira_sinistra); lato) pagina_ = static_cast<Pagina>((static_cast<int>(pagina_) + lato + 3) % 3), riga_ = colonna_ = 0;
    if (pagina_ == Pagina::pad) premi_pad();
    else if (pagina_ == Pagina::azioni) premi_azioni();
    else premi_regolazioni();
}

void SchermataComandi::cambia_preset(int di) {
    const auto& l = libro_.libreria();
    const int quanti = static_cast<int>(l.size());
    if (!mio()) { vetrina_ = static_cast<std::size_t>((static_cast<int>(vetrina_) + di + quanti) % quanti); return; }
    const auto q = std::find_if(l.begin(), l.end(), [&](const Preset& p) { return p.id == mio()->preset; });
    const int qui = q == l.end() ? 0 : static_cast<int>(q - l.begin());
    libro_.usa(*attivo_, l[static_cast<std::size_t>((qui + di + quanti) % quanti)].id), salva();
}

void SchermataComandi::premi_pad() {
    const int oriz = lettore_.scatta(Azione::destra) - lettore_.scatta(Azione::sinistra), vert = lettore_.scatta(Azione::giu) - lettore_.scatta(Azione::su);
    if (oriz) do bottone_ = (bottone_ + oriz + BOTTONI) % BOTTONI; while (!ha(static_cast<Bottone>(bottone_)));
    if (!ha(static_cast<Bottone>(bottone_))) bottone_ = ha(PROFILO) ? PROFILO : INSEGNA;
    if (vert && ha(PROFILO)) bottone_ = PROFILO, cambia_preset(vert);
    if (lettore_.scatta(Azione::conferma)) fai(static_cast<Bottone>(bottone_));
}

void SchermataComandi::fai(Bottone b) {
    if (!ha(b)) return;
    bottone_ = b;
    switch (b) {
        case PROFILO: cambia_preset(1); break;
        case TARATURA: taratore_.emplace(); break;
        case INSEGNA: insegnante_.emplace(grezzo_); break;
        case VIBRA: saggio_ = {}, prova_da_ = tempo_; break;
        case DI_SERIE: libro_.usa(*attivo_, mio()->preset), salva(), avvisa("DISPOSIZIONE E REGOLAZIONI DI SERIE", false); break;
        case ESPORTA:
            try {
                const std::string f = libro_.esporta(*attivo_);
                salva(), avvisa("SCRITTO " + f, false);
            } catch (const std::exception&) { avvisa("NON RIESCO A SCRIVERE IL FILE", true); }
            break;
        case ALTRO: altro_pad_ = true; break;
        default: break;
    }
}

void SchermataComandi::premi_azioni() {
    const int righe = static_cast<int>(AZIONI) + 1;   // l'ultima rimette i tasti di serie
    const int oriz = lettore_.scatta(Azione::destra) - lettore_.scatta(Azione::sinistra), vert = lettore_.scatta(Azione::giu) - lettore_.scatta(Azione::su), da = mio() ? 0 : 2;
    riga_ = (riga_ + vert + righe) % righe;
    colonna_ = std::clamp(colonna_, da, 3), colonna_ = da + (colonna_ - da + oriz + 4 - da) % (4 - da);
    if (!lettore_.scatta(Azione::conferma)) return;
    if (riga_ == righe - 1) { libro_.tasti = tasti_di_serie(), salva(), avvisa("TASTIERA DI SERIE", false); return; }
    cattura_ = true, pronta_ = false, scade_ = 6;
}

void SchermataComandi::prendi(const Ingressi& i, double dt) {
    const bool vuole_pad = colonna_ < 2;
    std::optional<Controllo> c;
    int k = 0;
    if (mio())
        for (std::size_t j = 0; j < CONTROLLI && !c; ++j)
            if (j < PULSANTI ? i.pulsanti[j] : quanto(static_cast<Controllo>(j)) > 0.65) c = static_cast<Controllo>(j);
    for (std::size_t j = 1; j < TASTI && !k; ++j) if (i.tasti[j]) k = static_cast<int>(j);
    scade_ -= dt;
    if (!pronta_) { pronta_ = !c && !k; return; }   // prima si lascia quello che si stava premendo
    const auto smetti = [&](const std::string& s, bool male) { cattura_ = false, rilascio_ = true; if (!s.empty()) avvisa(s, male); };
    if (scade_ <= 0) return smetti("LASCIATO COM'ERA", false);
    if (vuole_pad ? k != 0 : c.has_value()) return smetti(vuole_pad ? "QUESTA COLONNA È DEL PAD" : "QUESTA COLONNA È DELLA TASTIERA", true);
    if (!c && !k) return;
    const Azione a = static_cast<Azione>(riga_);
    const auto posto = static_cast<std::size_t>(colonna_ % 2);
    EsitoComando e;
    if (vuole_pad) {
        Disposizione& d = libro_.profilo(*attivo_).pad;
        e = d[idx(a)][posto] == *c ? libera(d, a, posto) : assegna(d, a, posto, *c);
    } else e = libro_.tasti[idx(a)][posto] == k ? libera(libro_.tasti, a, posto) : assegna(libro_.tasti, a, posto, k);
    smetti(e.detto.empty() ? "FATTO" : e.detto, !e.fatto);
    if (e.fatto) salva();
}

void SchermataComandi::premi_regolazioni() {
    const int vert = lettore_.scatta(Azione::giu) - lettore_.scatta(Azione::su), oriz = lettore_.scatta(Azione::destra) - lettore_.scatta(Azione::sinistra), righe = righe_regole();
    riga_ = (riga_ + vert + righe) % righe;
    const bool serie = lettore_.scatta(Azione::conferma);
    if (!oriz && !serie) return;
    const int pad = mio() ? static_cast<int>(regole().size()) : 0;
    const auto muovi = [&](double& v, double da, double a, double passo, double di_serie) { v = serie ? di_serie : std::clamp(std::round((v + oriz * passo) / passo) * passo, da, a); };
    if (riga_ < pad) {
        const Regola& r = regole()[static_cast<std::size_t>(riga_)];
        Regole& mie = libro_.profilo(*attivo_).regole;
        muovi(mie.*(r.campo), r.da, r.a, r.passo, preset().regole.*(r.campo));
        if (std::string(r.gruppo) == "VIBRAZIONE") {   // si sente subito quanto vale
            const double v = mie.vibra * (r.campo == &Regole::vibra ? 0.7 : mie.*(r.campo));
            saggio_ = r.campo == &Regole::vibra_gomme ? Scossa{0.3 * v, 0.8 * v} : r.campo == &Regole::vibra_urti ? Scossa{v, 0.6 * v} : Scossa{0.7 * v, 0.2 * v}, prova_da_ = tempo_;
        }
    } else {
        const RegolaTasti& r = regole_tasti()[static_cast<std::size_t>(riga_ - pad)];
        muovi(libro_.mano.*(r.campo), r.da, r.a, r.passo, ManoTastiera{}.*(r.campo));
    }
    salva();
}

void SchermataComandi::clicca(int x, int y) {
    if (cattura_ || taratore_ || insegnante_) return;
    for (const auto& [r, f] : zone_)
        if (x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h) {
            const auto fai_ = f;
            return fai_();
        }
}

// ---------------------------------------------------------------- disegno

const FoglioCose& SchermataComandi::foglio(const std::string& foggia) {
    auto q = fogli_.find(foggia);
    if (q == fogli_.end()) {
        std::string f = DATI + "/sprite/comandi/" + foggia;
        try { q = fogli_.emplace(foggia, FoglioCose::carica(f)).first; }
        catch (const std::exception&) { q = fogli_.emplace(foggia, FoglioCose::carica(DATI + "/sprite/comandi/generico")).first; }   // una foggia inventata da un altro
    }
    return q->second;
}

SchermataComandi::Posto SchermataComandi::posto(const FoglioCose& f, Controllo c) const {
    const auto centro = [&](const std::string& n, double su) {
        if (!f.ha(n)) return Posto{};
        const Vignetta& v = f.cosa(f.trova(n)).misure[0].second;
        return Posto{-v.ax + v.w * 0.5, -v.ay + v.h * su, true};
    };
    if (idx(c) >= idx(Controllo::lx_meno) || c == Controllo::ls || c == Controllo::rs) {
        const bool destra = c == Controllo::rs || (idx(c) >= idx(Controllo::rx_meno) && c != Controllo::ls);
        const Posto p = centro(destra ? "centro_d" : "centro_s", 0.5);
        return p.c_e || destra ? p : Posto{0, -116, true};   // un volante: il segno rosso in cima alla corona
    }
    if (c == Controllo::lt || c == Controllo::rt) return centro(std::string(id_controllo(c)) + "_su", f.ha("centro_s") ? 0.30 : 0.5);
    if (c == Controllo::lb || c == Controllo::rb) return centro(f.ha(std::string(id_controllo(c)) + "_su") ? std::string(id_controllo(c)) + "_su" : id_controllo(c), 0.35);
    return centro(id_controllo(c), 0.5);
}

std::pair<std::string, std::string> SchermataComandi::mestiere(std::initializer_list<Controllo> c) const {
    std::pair<std::string, std::string> m;
    for (std::size_t a = 0; a < AZIONI; ++a) {
        const auto& d = disposizione()[a];
        if (std::none_of(c.begin(), c.end(), [&](Controllo x) { return x == d[0] || x == d[1]; })) continue;
        const std::string s = breve(static_cast<Azione>(a));
        const auto metti = [&](std::string& v) { if (v.find(s) == std::string::npos) v += (v.empty() ? "" : ", ") + s; };
        if (dati(static_cast<Azione>(a)).contesti & (STRADA | PISTA)) metti(m.first);
        if (dati(static_cast<Azione>(a)).contesti == MENU) metti(m.second);
    }
    return m;
}

void SchermataComandi::testata(Tela& t) {
    t.rettangolo_pieno(0, 0, W, ALTEZZA_TELA, tinta::NOTTE);
    for (int y = FASCIA; y < 516; y += 2) for (int x = (y / 2) % 4; x < W; x += 4) t.pixel(x, y, tinta::INCHIOSTRO);   // un fondo di trama, non un muro
    t.rettangolo_pieno(0, 0, W, FASCIA, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, FASCIA - 1, tinta::TURCHESE);
    doppio_.disegna(t, 18, 11, "COMANDI", tinta::TURCHESE);
    int x = 160;
    for (int i = 0; i < 3; ++i) {
        const bool qui = i == static_cast<int>(pagina_);
        const int w = doppio_.misura(PAGINE[i]) + 28;
        t.rettangolo_pieno(x, 6, w, 24, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(x, 6, w, 24, qui ? tinta::TURCHESE : tinta::FUMO);
        doppio_.disegna(t, x + w / 2, 11, PAGINE[i], qui ? tinta::AVORIO : tinta::GRIGIO, Allinea::centro);
        zona({x, 6, w, 24}, [this, i] { pagina_ = static_cast<Pagina>(i), riga_ = colonna_ = 0; });
        x += w + 6;
    }
    std::string chi = attivo_ ? grande_scritto(attivo_->nome) : "SOLO TASTIERA";
    if (attivo_) chi += attivo_->senza_fili ? "   SENZA FILI" : "   VIA CAVO";
    if (attivo_ && attivo_->batteria >= 0) chi += "   BATTERIA " + std::to_string(attivo_->batteria) + " %";
    piccolo_.disegna(t, W - 18, 9, chi, attivo_ ? tinta::SABBIA : tinta::GRIGIO, Allinea::destra);
    if (attivo_) piccolo_.disegna(t, W - 18, 21, grande_scritto(attivo_->sigla()) + (quanti_ > 1 ? "   " + std::to_string(quanti_) + " COLLEGATI" : ""), tinta::GRIGIO, Allinea::destra);
}

void SchermataComandi::piede(Tela& t, const std::string& s) {
    t.rettangolo_pieno(0, 517, W, 23, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, 517, tinta::FUMO);
    if (tempo_ < avviso_fino_) doppio_.misura(avviso_) < W - 30 ? doppio_.disegna(t, W / 2, 522, avviso_, avviso_male_ ? tinta::ARANCIO : tinta::VERDE, Allinea::centro) : piccolo_.disegna(t, W / 2, 526, avviso_, avviso_male_ ? tinta::ARANCIO : tinta::VERDE, Allinea::centro);
    else legenda_.riga(t, W / 2, 526, s, tinta::GRIGIO);
}

void SchermataComandi::disegna_pad(Tela& t, int cx, int cy) {
    const FoglioCose& f = foglio(preset().foggia);
    const Tinte uguali = tinte_uguali();
    const auto metti = [&](const std::string& n, double dx = 0, double dy = 0) {
        if (!f.ha(n)) return;
        Posa_sprite p;
        p.x = static_cast<float>(cx + std::lround(dx)), p.y = static_cast<float>(cy + std::lround(dy));
        f.incolla(t, f.trova(n), 1, p, uguali, ombra_);
    };
    const bool levette = f.ha("centro_s");
    const auto grilletti = [&](double corsa) { for (const Controllo c : {Controllo::lt, Controllo::rt}) { const double q = quanto(c); metti(std::string(id_controllo(c)) + (q > 0.02 ? "" : "_su"), 0, corsa * q); } };
    if (levette) {
        grilletti(10);
        for (const Controllo c : {Controllo::lb, Controllo::rb}) { const bool giu = quanto(c) > 0.5; metti(std::string(id_controllo(c)) + (giu ? "" : "_su"), 0, giu ? 2 : 0); }
    }
    metti("base");
    if (!levette) {                              // un volante: i pedali accanto, e un segno che corre sulla corona
        grilletti(6);
        const double a = std::clamp(ora_.assi[LX], -1.0, 1.0) * 2.3 - 1.5708;
        for (int i = -3; i <= 3; ++i) for (int j = 0; j < 8; ++j) t.pixel(cx + I(std::cos(a + i * 0.012) * (109 + j)), cy - 4 + I(std::sin(a + i * 0.012) * (109 + j)), PAGLIA * 16 + 12);
    }
    for (std::size_t k = 0; k < PULSANTI; ++k) {
        const auto c = static_cast<Controllo>(k);
        if (ora_.pulsanti[k] && c != Controllo::ls && c != Controllo::rs && !(levette && (c == Controllo::lb || c == Controllo::rb))) metti(id_controllo(c));
    }
    if (!levette) return;
    for (const bool destra : {false, true}) {
        const Posto p = posto(f, destra ? Controllo::rs : Controllo::ls);
        const double x = ora_.assi[destra ? RX : LX], y = ora_.assi[destra ? RY : LY], lungo = std::max(1.0, std::hypot(x, y));
        metti(ora_.pulsanti[idx(destra ? Controllo::rs : Controllo::ls)] ? "levetta_giu" : "levetta", p.x + 8 * x / lungo, p.y + 8 * y / lungo);
    }
}

void SchermataComandi::pagina_pad(Tela& t) {
    const Preset& p = preset();
    const FoglioCose& f = foglio(p.foggia);
    // Chi fa che cosa, dai due lati, in ordine di altezza: così le linee non si incrociano
    struct Voce { std::vector<Controllo> c; Posto dove; std::string strada, menu; double quanto; };
    std::array<std::vector<Voce>, 2> lati;
    const auto aggiungi = [&](std::initializer_list<Controllo> c) {
        const Posto q = posto(f, *c.begin());
        const auto [strada, menu] = mestiere(c);
        if (strada.empty() && menu.empty()) return;
        double v = 0;
        for (const Controllo x : c) v = std::max(v, quanto(x));
        lati[q.c_e ? q.x >= 0 : idx(*c.begin()) % 2].push_back({c, q, strada, menu, v});
    };
    using C = Controllo;
    for (const C c : {C::lt, C::rt, C::lb, C::rb, C::a, C::b, C::x, C::y, C::back, C::start, C::home, C::ls, C::rs, C::su, C::giu, C::sinistra, C::destra, C::toccato, C::extra, C::p1, C::p2, C::p3, C::p4}) aggiungi({c});
    aggiungi({C::lx_meno, C::lx_piu, C::ly_meno, C::ly_piu}), aggiungi({C::rx_meno, C::rx_piu, C::ry_meno, C::ry_piu});
    for (int lato = 0; lato < 2; ++lato) {
        auto& v = lati[static_cast<std::size_t>(lato)];
        std::stable_sort(v.begin(), v.end(), [](const Voce& a, const Voce& b) { return a.dove.y < b.dove.y; });
        const int passo = std::min(38, 340 / std::max<int>(1, static_cast<int>(v.size()))), alto = static_cast<int>(v.size()) * passo, y0 = std::max(56, CY - 10 - alto / 2);
        for (std::size_t i = 0; i < v.size(); ++i) {
            const Voce& q = v[i];
            const int y = y0 + static_cast<int>(i) * passo, w = legenda_.largo(q.c[0], p), x = lato ? 700 : 260 - w;
            const std::uint8_t linea = q.quanto > 0.05 ? static_cast<std::uint8_t>(PAGLIA * 16 + 11) : tinta::FUMO;
            if (q.dove.c_e) {
                const int px = CX + I(q.dove.x), py = CY + I(q.dove.y), ax = lato ? x - 5 : x + w + 4, gomito = lato ? ax - 14 : ax + 14;
                t.linea(ax, y, gomito, y, linea), t.linea(gomito, y, px, py, linea);
            }
        }
    }
    disegna_pad(t, CX, CY);
    for (int lato = 0; lato < 2; ++lato) {       // le scritte sopra le linee e sopra il pad
        const auto& v = lati[static_cast<std::size_t>(lato)];
        const int passo = std::min(38, 340 / std::max<int>(1, static_cast<int>(v.size()))), alto = static_cast<int>(v.size()) * passo, y0 = std::max(56, CY - 10 - alto / 2);
        for (std::size_t i = 0; i < v.size(); ++i) {
            const Voce& q = v[i];
            const int y = y0 + static_cast<int>(i) * passo, w = legenda_.largo(q.c[0], p), x = lato ? 700 : 260 - w;
            const bool acceso = q.quanto > 0.05, due = !q.strada.empty() && !q.menu.empty() && passo >= 24;
            if (q.dove.c_e) { const int px = CX + I(q.dove.x), py = CY + I(q.dove.y); t.rettangolo_pieno(px - 1, py - 1, 3, 3, acceso ? static_cast<std::uint8_t>(PAGLIA * 16 + 13) : tinta::TURCHESE); }
            legenda_.controllo(t, x, y, q.c[0], p, acceso && w > 19);
            const Allinea al = lato ? Allinea::sinistra : Allinea::destra;
            const int tx = lato ? x + w + 8 : x - 8;
            const std::string& sopra = q.strada.empty() ? q.menu : q.strada;
            piccolo_.disegna(t, tx, y - (due ? 8 : 3), sopra, acceso ? tinta::SABBIA : q.strada.empty() ? tinta::GRIGIO : tinta::AVORIO, al);
            if (due) piccolo_.disegna(t, tx, y + 3, "MENU: " + q.menu, tinta::GRIGIO, al);
            if (acceso && q.quanto < 0.999) t.rettangolo_pieno(lato ? tx : tx - 60, y + (due ? 13 : 6), static_cast<int>(60 * q.quanto), 2, PAGLIA * 16 + 11);
        }
    }
    // sotto: il profilo e quello che ci si può fare
    t.rettangolo_pieno(12, 398, W - 24, 112, tinta::INCHIOSTRO), t.cornice(12, 398, W - 24, 112, tinta::FUMO);
    if (attivo_ && !attivo_->noto) {
        medio_.disegna(t, CX, 410, "QUESTO NON LO CONOSCO", tinta::ARANCIO, Allinea::centro);
        piccolo_.disegna(t, CX, 434, "PUÒ ESSERE UN VOLANTE O UN PAD RARO. INSEGNAMI I TASTI UNA VOLTA SOLA: UN MINUTO, POI LO RICORDO", tinta::SABBIA, Allinea::centro);
    } else {
        const int meta = doppio_.misura(p.nome) / 2;
        doppio_.disegna(t, CX, 408, p.nome, p.mio ? tinta::VERDE : tinta::AVORIO, Allinea::centro);
        for (const int s : {-1, 1}) for (int i = 0; i < 6; ++i) t.linea_verticale(CX + s * (meta + 22 - i), 414 - i, 414 + i, bottone_ == PROFILO ? tinta::TURCHESE : tinta::FUMO);
        zona({CX - meta - 40, 402, 40, 24}, [this] { bottone_ = PROFILO, cambia_preset(-1); }), zona({CX + meta, 402, 40, 24}, [this] { bottone_ = PROFILO, cambia_preset(1); });
        const auto righe = a_capo(piccolo_, attivo_ ? p.nota : "NESSUN PAD COLLEGATO: QUESTI SONO I PRESET IN LIBRERIA. " + p.nota, W - 80);
        for (std::size_t i = 0; i < std::min<std::size_t>(2, righe.size()); ++i) piccolo_.disegna(t, CX, 430 + 11 * static_cast<int>(i), righe[i], tinta::GRIGIO, Allinea::centro);
        if (const int m = quante_mancano(disposizione()); m) piccolo_.disegna(t, W - 24, 408, std::to_string(m) + (m == 1 ? " AZIONE SENZA TASTO" : " AZIONI SENZA TASTO"), tinta::ARANCIO, Allinea::destra);
        if (const Profilo* q = mio()) piccolo_.disegna(t, 24, 408, q->taratura.fatta ? "LEVE TARATE" : "LEVE NON ANCORA TARATE", q->taratura.fatta ? tinta::VERDE : tinta::SABBIA);
    }
    std::vector<int> ci;
    for (int i = 0; i < BOTTONI; ++i) if (ha(static_cast<Bottone>(i))) ci.push_back(i);
    int larghi = -8;
    for (const int i : ci) larghi += piccolo_.misura(BOTTONI_NOMI[i]) + 32;
    int x = CX - larghi / 2;
    for (const int i : ci) {
        const int w = piccolo_.misura(BOTTONI_NOMI[i]) + 24;
        const bool qui = i == bottone_;
        t.rettangolo_pieno(x, 458, w, 22, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(x, 458, w, 22, qui ? tinta::TURCHESE : tinta::FUMO);
        piccolo_.disegna(t, x + w / 2, 466, BOTTONI_NOMI[i], qui ? tinta::AVORIO : tinta::SABBIA, Allinea::centro);
        zona({x, 458, w, 22}, [this, i] { fai(static_cast<Bottone>(i)); });
        x += w + 8;
    }
    piccolo_.disegna(t, CX, 492, BOTTONI_SPIEGA[bottone_], tinta::GRIGIO, Allinea::centro);
    piede(t, "{sinistra}{destra} SCEGLI   {conferma} FAI   {su}{giu} CAMBIA PRESET   {gira_sinistra}{gira_destra} PAGINA   {indietro} CHIUDI");
}

void SchermataComandi::pagina_azioni(Tela& t) {
    constexpr int NOME = 18, DOVE = 206, COLONNE[] = {300, 412, 532, 650}, LARGA = 108, NOTA = 782;
    const auto capo = [&](int x, const char* s) { piccolo_.disegna(t, x, 45, s, tinta::TURCHESE); };
    capo(NOME, "AZIONE"), capo(DOVE, "DOVE"), capo(COLONNE[0], mio() ? preset().breve.c_str() : "PAD"), capo(COLONNE[2], "TASTIERA");
    const int righe = static_cast<int>(AZIONI) + 1;
    for (int i = 0; i < righe; ++i) {
        const int y = PRIMA + i * RIGA;
        const bool qui = i == riga_;
        if (qui) t.rettangolo_pieno(12, y - 1, NOTA - 24, RIGA, tinta::BOTTIGLIA);
        else if (i % 2) t.rettangolo_pieno(12, y - 1, NOTA - 24, RIGA, tinta::INCHIOSTRO);
        if (i == righe - 1) {
            piccolo_.disegna(t, NOME, y + 4, "RIMETTI LA TASTIERA DI SERIE", qui ? tinta::AVORIO : tinta::SABBIA);
            zona({12, y - 1, NOTA - 24, RIGA}, [this, i] { riga_ = i, libro_.tasti = tasti_di_serie(), salva(), avvisa("TASTIERA DI SERIE", false); });
            break;
        }
        const DatiAzione& a = dati(static_cast<Azione>(i));
        piccolo_.disegna(t, NOME, y + 4, a.nome, qui ? tinta::AVORIO : tinta::SABBIA);
        int x = DOVE;
        for (const auto& [bit, s] : {std::pair{STRADA, "S"}, {PISTA, "P"}, {MENU, "M"}}) piccolo_.disegna(t, x, y + 4, s, a.contesti & bit ? tinta::TURCHESE : tinta::FUMO), x += 12;
        for (int c = 0; c < 4; ++c) {
            const int cx = COLONNE[c];
            const bool cella = qui && c == colonna_;
            if (cella) t.cornice(cx - 6, y - 1, LARGA, RIGA, cattura_ ? tinta::ARANCIO : tinta::TURCHESE);
            zona({cx - 6, y - 1, LARGA, RIGA}, [this, i, c] { if (c < 2 && !mio()) return; riga_ = i, colonna_ = c, cattura_ = true, pronta_ = false, scade_ = 6; });
            if (cella && cattura_) {
                piccolo_.disegna(t, cx, y + 4, pronta_ ? (c < 2 ? "PREMI SUL PAD" : "PREMI UN TASTO") : "LASCIA...", tinta::ARANCIO);
                t.rettangolo_pieno(cx - 5, y + RIGA - 4, static_cast<int>((LARGA - 2) * std::clamp(scade_ / 6, 0.0, 1.0)), 2, tinta::ARANCIO);
                continue;
            }
            const auto posto = static_cast<std::size_t>(c % 2);
            if (c < 2) {
                if (!mio()) { if (c == 0) piccolo_.disegna(t, cx, y + 4, "-", tinta::FUMO); continue; }
                const Controllo k = disposizione()[static_cast<std::size_t>(i)][posto];
                if (k != Controllo::nessuno) legenda_.controllo(t, cx, y + 7, k, preset(), legenda_.largo(k, preset()) > 19 && quanto(k) > 0.5);
            } else if (const int k = libro_.tasti[static_cast<std::size_t>(i)][posto]) legenda_.tasto(t, cx, y + 7, k, ora_.tasti[static_cast<std::size_t>(k)]);
        }
    }
    t.rettangolo_pieno(NOTA, 44, W - NOTA - 12, 466, tinta::INCHIOSTRO), t.cornice(NOTA, 44, W - NOTA - 12, 466, tinta::FUMO);
    int y = 56;
    const auto scrivi = [&](const std::string& s, std::uint8_t c) { for (const auto& r : a_capo(piccolo_, s, W - NOTA - 34)) piccolo_.disegna(t, NOTA + 11, y, r, c), y += 11; y += 7; };
    if (riga_ < static_cast<int>(AZIONI)) {
        const DatiAzione& a = dati(static_cast<Azione>(riga_));
        scrivi(a.nome, tinta::AVORIO), scrivi(grande_scritto(a.spiega), tinta::SABBIA);
        if (a.leva) scrivi("SU UNA LEVA O UN GRILLETTO SI DOSA, SU UN TASTO È TUTTO O NIENTE.", tinta::GRIGIO);
        if (a.serve) scrivi("SERVE PER GIOCARE: UN COMANDO DEVE RESTARLE.", tinta::GRIGIO);
    }
    y = 290;
    scrivi("STRADA, PISTA, MENU", tinta::TURCHESE);
    scrivi("LO STESSO TASTO PUÒ FARE DUE COSE SE NON SI INCONTRANO MAI: UNA IN STRADA E UNA NEI MENU.", tinta::GRIGIO);
    scrivi("SE È GIÀ PRESO, LE DUE AZIONI SE LO SCAMBIANO.", tinta::GRIGIO);
    scrivi("PER TOGLIERE UN TASTO, SCEGLI LA SUA CASELLA E PREMILO DI NUOVO.", tinta::GRIGIO);
    scrivi("ASPETTA SEI SECONDI PER LASCIARE COM'ERA.", tinta::GRIGIO);
    piede(t, "{su}{giu} AZIONE   {sinistra}{destra} CASELLA   {conferma} CAMBIA   {gira_sinistra}{gira_destra} PAGINA   {indietro} CHIUDI");
}

void SchermataComandi::grafico(Tela& t, Rettangolo r, const std::string& titolo, const std::function<double(double)>& f, bool due, double qui) const {
    t.rettangolo_pieno(r.x, r.y, r.w, r.h, tinta::NOTTE), t.cornice(r.x - 1, r.y - 1, r.w + 2, r.h + 2, tinta::FUMO);
    const double da = due ? -1 : 0;
    const auto px = [&](double v) { return r.x + I((v - da) / (1 - da) * (r.w - 1)); };
    const auto py = [&](double v) { return r.y + r.h - 1 - I((v - da) / (1 - da) * (r.h - 1)); };
    for (int i = 1; i < 4; ++i) t.linea_verticale(px(da + (1 - da) * i / 4), r.y, r.y + r.h - 1, tinta::INCHIOSTRO), t.linea_orizzontale(r.x, r.x + r.w - 1, py(da + (1 - da) * i / 4), tinta::INCHIOSTRO);
    for (int i = 0; i < r.w; i += 6) t.pixel(r.x + i, r.y + r.h - 1 - i * (r.h - 1) / (r.w - 1), tinta::FUMO);   // la diagonale: tanto dai, tanto prendi
    int prima = py(f(da));
    for (int i = 0; i < r.w; ++i) {
        const int y = py(f(da + (1 - da) * i / (r.w - 1)));
        t.linea_verticale(r.x + i, std::min(prima, y), std::max(prima, y), tinta::TURCHESE), t.pixel(r.x + i, std::min(r.y + r.h - 1, std::max(prima, y) + 1), tinta::BOTTIGLIA), prima = y;
    }
    const int x = px(std::clamp(qui, da, 1.0)), y = py(f(std::clamp(qui, da, 1.0)));
    t.linea_verticale(x, y, r.y + r.h - 1, PAGLIA * 16 + 6), t.linea_orizzontale(r.x, x, y, PAGLIA * 16 + 6);
    t.rettangolo_pieno(x - 3, y - 3, 7, 7, PAGLIA * 16 + 12), t.rettangolo_pieno(x - 1, y - 1, 3, 3, tinta::INCHIOSTRO);
    piccolo_.disegna(t, r.x, r.y - 13, titolo, tinta::SABBIA), piccolo_.disegna(t, r.x + r.w - 1, r.y - 13, per_cento(f(std::clamp(qui, da, 1.0))), tinta::AVORIO, Allinea::destra);
}

void SchermataComandi::levetta(Tela& t, int cx, int cy, int r, Asse ax, Asse ay, double zona_morta, double fondo) const {
    static const TaraturaPad CRUDA;
    const TaraturaPad& c = mio() ? mio()->taratura : CRUDA;
    for (int j = -r; j <= r; ++j)
        for (int i = -r; i <= r; ++i) {
            const double d = std::hypot(i, j) / r, m = std::max(std::abs(i), std::abs(j)) / static_cast<double>(r);
            if (d > 1) continue;
            const bool morta = std::abs(i) < zona_morta * r || std::abs(j) < zona_morta * r;   // ogni asse ha la sua: il centro è una croce
            t.pixel(cx + i, cy + j, d > 0.975 ? tinta::GRIGIO : m > fondo ? ((i + j) & 1 ? tinta::VERDE : tinta::BOTTIGLIA) : morta ? ((i + j) & 1 ? tinta::ROSSO : tinta::VINO) : tinta::NOTTE);
        }
    if (zona_morta * r < 1) t.linea_orizzontale(cx - r, cx + r, cy, tinta::FUMO), t.linea_verticale(cx, cy - r, cy + r, tinta::FUMO);
    const double gx = ora_.assi[ax], gy = ora_.assi[ay], x = c.corretto(ax, gx), y = c.corretto(ay, gy);
    t.rettangolo_pieno(cx + I(gx * r) - 1, cy + I(gy * r) - 1, 3, 3, tinta::GRIGIO);
    t.rettangolo_pieno(cx + I(x * r) - 3, cy + I(y * r) - 3, 7, 7, PAGLIA * 16 + 12), t.rettangolo_pieno(cx + I(x * r) - 1, cy + I(y * r) - 1, 3, 3, tinta::INCHIOSTRO);
}

void SchermataComandi::pagina_regolazioni(Tela& t) {
    const Profilo* p = mio();
    const int pad = p ? static_cast<int>(regole().size()) : 0;
    int y = p ? 44 : 70;
    std::string gruppo;
    if (!p) piccolo_.disegna(t, 18, 48, "COLLEGA UN PAD PER REGOLARNE LEVE, GRILLETTI E VIBRAZIONE", tinta::GRIGIO);
    const auto riga = [&](int i, const char* nome, double v, double da, double a, const std::string& scritto, double serie, const std::function<void(double)>& metti) {
        const bool qui = i == riga_;
        if (qui) t.rettangolo_pieno(12, y - 1, 464, 18, tinta::BOTTIGLIA);
        piccolo_.disegna(t, 18, y + 4, nome, qui ? tinta::AVORIO : tinta::SABBIA);
        const int x0 = 262, x1 = 410, yb = y + 7;
        t.rettangolo_pieno(x0, yb, x1 - x0, 3, tinta::FUMO), t.rettangolo_pieno(x0, yb, I((x1 - x0) * (v - da) / (a - da)), 3, qui ? tinta::TURCHESE : tinta::GRIGIO);
        t.linea_verticale(x0 + I((x1 - x0) * (serie - da) / (a - da)), yb - 3, yb + 5, tinta::SABBIA);   // il segno di dov'era di serie
        t.rettangolo_pieno(x0 + I((x1 - x0) * (v - da) / (a - da)) - 2, yb - 4, 5, 11, qui ? tinta::AVORIO : tinta::GRIGIO);
        piccolo_.disegna(t, 470, y + 4, scritto, qui ? tinta::AVORIO : tinta::SABBIA, Allinea::destra);
        zona({12, y - 1, 240, 18}, [this, i] { riga_ = i; });
        for (int k = 0; k < 16; ++k) { const double f = (k + 0.5) / 16; zona({x0 + k * (x1 - x0) / 16, y - 1, (x1 - x0) / 16 + 1, 18}, [this, i, metti, f] { riga_ = i, metti(f), salva(); }); }
        y += 18;
    };
    const auto titolo = [&](const std::string& s) { if (s == gruppo) return; gruppo = s, y += 2, piccolo_.disegna(t, 18, y + 2, s, tinta::TURCHESE), t.linea_orizzontale(24 + piccolo_.misura(s), 474, y + 5, tinta::FUMO), y += 13; };
    for (int i = 0; i < pad; ++i) {
        const Regola& r = regole()[static_cast<std::size_t>(i)];
        titolo(r.gruppo);
        const double v = p->regole.*(r.campo);
        riga(i, r.nome, v, r.da, r.a, r.cento ? per_cento(v) : numero(v, r.decimali) + (r.decimali == 2 ? " S" : ""), preset().regole.*(r.campo), [this, &r](double f) { libro_.profilo(*attivo_).regole.*(r.campo) = std::clamp(std::round((r.da + (r.a - r.da) * f) / r.passo) * r.passo, r.da, r.a); });
    }
    for (int i = 0; i < static_cast<int>(regole_tasti().size()); ++i) {
        const RegolaTasti& r = regole_tasti()[static_cast<std::size_t>(i)];
        titolo("TASTIERA");
        const double v = libro_.mano.*(r.campo);
        riga(pad + i, r.nome + std::strlen("TASTIERA: "), v, r.da, r.a, numero(v, r.decimali) + (r.decimali == 2 ? " S" : ""), ManoTastiera{}.*(r.campo), [this, &r](double f) { libro_.mano.*(r.campo) = std::clamp(std::round((r.da + (r.a - r.da) * f) / r.passo) * r.passo, r.da, r.a); });
    }
    // a destra: che cosa cambia, dal vivo
    const int X = 494, L = W - X - 12;
    t.rettangolo_pieno(X, 44, L, 466, tinta::INCHIOSTRO), t.cornice(X, 44, L, 466, tinta::FUMO);
    const bool tasti = riga_ >= pad;
    const Regola* r = tasti ? nullptr : &regole()[static_cast<std::size_t>(riga_)];
    const std::string g = tasti ? "TASTIERA" : r->gruppo;
    const RegolaTasti* k = tasti ? &regole_tasti()[static_cast<std::size_t>(riga_ - pad)] : nullptr;
    doppio_.disegna(t, X + 16, 58, r ? r->nome : k->nome, tinta::AVORIO);
    int ty = 82;
    for (const auto& s : a_capo(piccolo_, grande_scritto(r ? r->spiega : k->spiega), L - 34)) piccolo_.disegna(t, X + 16, ty, s, tinta::SABBIA), ty += 11;
    if (g == "STERZO" || g == "LEVETTE") {
        const Regole& q = p->regole;
        const bool destra = r->campo == &Regole::zona_destra;
        const double z = destra ? q.zona_destra : q.zona_sinistra;
        levetta(t, X + 110, 240, 84, destra ? RX : LX, destra ? RY : LY, z, q.fondo_levette);
        piccolo_.disegna(t, X + 110, 334, destra ? "LEVETTA DESTRA" : "LEVETTA SINISTRA", tinta::GRIGIO, Allinea::centro);
        const auto f = [&](double v) { const double m = std::clamp((std::abs(v) - z) / std::max(0.05, q.fondo_levette - z), 0.0, 1.0); return destra ? std::copysign(m, v) : curvo(std::copysign(m, v), q.curva_sterzo) * q.sterzo_massimo; };
        const Asse a = destra ? RX : LX;
        const double v = p->taratura.corretto(a, ora_.assi[a]);
        grafico(t, {X + 222, 156, 212, 168}, destra ? "RISPOSTA" : "VOLANTE", f, true, v);
        const int bx = X + 16, bw = L - 32, m = bx + bw / 2, s = I(f(v) * bw / 2);
        piccolo_.disegna(t, m, 372, destra ? "A DESTRA, A SINISTRA" : "QUELLO CHE ARRIVA AL VOLANTE", tinta::GRIGIO, Allinea::centro);
        t.rettangolo_pieno(bx, 386, bw, 12, tinta::NOTTE), t.rettangolo_pieno(std::min(m, m + s), 386, std::abs(s), 12, tinta::TURCHESE), t.linea_verticale(m, 383, 400, tinta::AVORIO);
        piccolo_.disegna(t, bx, 412, "IL QUADRATINO GRIGIO È LA LEVETTA COM'È, QUELLO GIALLO DOPO LA TARATURA.", tinta::GRIGIO);
        piccolo_.disegna(t, bx, 424, "LA CROCE ROSSA È LA ZONA MORTA, IL BORDO VERDE IL FONDO CORSA.", tinta::GRIGIO);
    } else if (g == "PEDALI") {
        const Regole& q = p->regole;
        const auto f = [&](double esp) { return [&q, esp](double v) { return curvo(std::clamp((v - q.zona_grilletti) / std::max(0.05, q.fondo_grilletti - q.zona_grilletti), 0.0, 1.0), esp); }; };
        const double gas = p->taratura.corretto(RT, ora_.assi[RT]), freno = p->taratura.corretto(LT, ora_.assi[LT]);
        grafico(t, {X + 16, 156, 200, 180}, "FRENO", f(q.curva_freno), false, freno), grafico(t, {X + 236, 156, 200, 180}, "GAS", f(q.curva_gas), false, gas);
        const auto barra = [&](int x, double v, std::uint8_t c) { t.rettangolo_pieno(x, 352, 200, 12, tinta::NOTTE), t.rettangolo_pieno(x, 352, I(200 * v), 12, c); };
        barra(X + 16, f(q.curva_freno)(freno), tinta::ROSSO), barra(X + 236, f(q.curva_gas)(gas), tinta::TURCHESE);
        piccolo_.disegna(t, X + 16, 384, "IN ORIZZONTALE QUANTO PREMI, IN VERTICALE QUANTO ARRIVA AL PEDALE.", tinta::GRIGIO);
    } else if (g == "VIBRAZIONE") {
        const Scossa s = scossa();
        const auto motorino = [&](int x, const char* nome, double v, int raggio) {
            const int dx = v > 0.02 ? I(std::sin(tempo_ * 90) * (1 + 3 * v)) : 0;
            for (int j = -raggio; j <= raggio; ++j) for (int i = -raggio; i <= raggio; ++i) if (std::hypot(i, j) <= raggio) t.pixel(x + dx + i, 240 + j, static_cast<std::uint8_t>(CROMO * 16 + 4 + std::clamp(I((i - j) * 5.0 / raggio + (j > i / 3 ? 1 : 5)), 0, 10)));
            piccolo_.disegna(t, x, 310, nome, tinta::GRIGIO, Allinea::centro);
            t.rettangolo_pieno(x - 60, 326, 120, 10, tinta::NOTTE), t.rettangolo_pieno(x - 60, 326, I(120 * v), 10, tinta::ARANCIO);
        };
        motorino(X + 116, "MOTORINO PESANTE", s.basso, 46), motorino(X + 330, "MOTORINO LEGGERO", s.alto, 28);
        piccolo_.disegna(t, X + 16, 372, attivo_->vibra ? "OGNI VOLTA CHE LA CAMBI NE SENTI UN ASSAGGIO." : "QUESTO PAD DICE DI NON SAPER VIBRARE, ALMENO COLLEGATO COSÌ.", attivo_->vibra ? tinta::GRIGIO : tinta::ARANCIO);
    } else {
        const ManoTastiera& m = libro_.mano;
        Rettangolo q{X + 16, 156, L - 32, 170};
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, tinta::NOTTE), t.cornice(q.x - 1, q.y - 1, q.w + 2, q.h + 2, tinta::FUMO);
        double v = 0, pi = 0;
        int py = q.y + q.h - 1, pp = py;
        for (int i = 0; i < q.w; ++i) {          // un secondo e mezzo: mezzo premuta, il resto lasciata
            const double s = i * 1.5 / q.w, dt = 1.5 / q.w;
            const bool giu = s < 0.6;
            v = giu ? std::min(1.0, v + m.andata * dt) : std::max(0.0, v - m.ritorno * dt), pi = giu ? (m.pedali > 0 ? std::min(1.0, pi + dt / m.pedali) : 1) : 0;
            const int y1 = q.y + q.h - 2 - I(v * (q.h - 12)), y2 = q.y + q.h - 2 - I(pi * (q.h - 12));
            t.linea_verticale(q.x + i, std::min(pp, y2), std::max(pp, y2), tinta::VINO), t.linea_verticale(q.x + i, std::min(py, y1), std::max(py, y1), tinta::TURCHESE), py = y1, pp = y2;
        }
        const int fine = q.x + I(q.w * 0.6 / 1.5);
        for (int j = q.y; j < q.y + q.h; j += 4) t.pixel(fine, j, tinta::SABBIA);
        piccolo_.disegna(t, q.x + 4, q.y - 13, "TASTO PREMUTO", tinta::SABBIA), piccolo_.disegna(t, fine + 4, q.y - 13, "LASCIATO", tinta::GRIGIO), piccolo_.disegna(t, q.x + q.w - 1, q.y - 13, "UN SECONDO E MEZZO", tinta::GRIGIO, Allinea::destra);
        piccolo_.disegna(t, X + 16, 340, "TURCHESE IL VOLANTE, ROSSO I PEDALI.", tinta::GRIGIO);
    }
    piede(t, "{su}{giu} VOCE   {sinistra}{destra} CAMBIA   {conferma} DI SERIE   {gira_sinistra}{gira_destra} PAGINA   {indietro} CHIUDI");
}

// ---------------------------------------------------------------- i due fogli guidati

void SchermataComandi::foglio_taratura(Tela& t) {
    const Rettangolo r{170, 74, 620, 316};
    t.rettangolo_pieno(r.x, r.y, r.w, r.h, tinta::INCHIOSTRO), t.cornice(r.x, r.y, r.w, r.h, tinta::TURCHESE), t.cornice(r.x + 2, r.y + 2, r.w - 4, r.h - 4, tinta::FUMO);
    const bool riposo = taratore_->passo() == Taratore::Passo::riposo;
    medio_.disegna(t, CX, r.y + 14, riposo ? "TOGLI LE DITA" : "GIRA TUTTO FINO IN FONDO", tinta::AVORIO, Allinea::centro);
    piccolo_.disegna(t, CX, r.y + 40, riposo ? "APPOGGIA IL PAD O TIENILO FERMO: CERCO IL CENTRO DELLE LEVETTE" : "FAI FARE ALLE DUE LEVETTE DUE GIRI LARGHI E PREMI A FONDO I DUE GRILLETTI", tinta::SABBIA, Allinea::centro);
    for (const bool destra : {false, true}) {
        const int cx = destra ? r.x + 430 : r.x + 190, cy = r.y + 146, raggio = 66;
        const Asse ax = destra ? RX : LX, ay = destra ? RY : LY;
        for (int j = -raggio; j <= raggio; ++j) for (int i = -raggio; i <= raggio; ++i) if (std::hypot(i, j) <= raggio) t.pixel(cx + i, cy + j, std::hypot(i, j) > raggio - 2 ? tinta::GRIGIO : tinta::NOTTE);
        if (!riposo) {                           // fin dove è arrivata finora
            const int x0 = cx + I(taratore_->visto_basso()[ax] * raggio), x1 = cx + I(taratore_->visto_alto()[ax] * raggio), y0 = cy + I(taratore_->visto_basso()[ay] * raggio), y1 = cy + I(taratore_->visto_alto()[ay] * raggio);
            t.cornice(x0, y0, x1 - x0 + 1, y1 - y0 + 1, tinta::TURCHESE);
        }
        t.rettangolo_pieno(cx + I(ora_.assi[ax] * raggio) - 3, cy + I(ora_.assi[ay] * raggio) - 3, 7, 7, PAGLIA * 16 + 12);
        const Asse g = destra ? RT : LT;
        const int gx = destra ? r.x + 540 : r.x + 60;
        t.rettangolo_pieno(gx, cy - 60, 20, 120, tinta::NOTTE), t.cornice(gx - 1, cy - 61, 22, 122, tinta::FUMO);
        if (!riposo) t.rettangolo_pieno(gx, cy + 60 - I(120 * taratore_->visto_alto()[g]), 20, I(120 * taratore_->visto_alto()[g]), tinta::BOTTIGLIA);
        t.rettangolo_pieno(gx, cy + 60 - I(120 * ora_.assi[g]), 20, I(120 * ora_.assi[g]), PAGLIA * 16 + 11);
    }
    const double q = taratore_->quanto();
    t.rettangolo_pieno(r.x + 110, r.y + 232, 400, 10, tinta::NOTTE), t.rettangolo_pieno(r.x + 110, r.y + 232, I(400 * q), 10, taratore_->completa() ? tinta::VERDE : tinta::TURCHESE);
    piccolo_.disegna(t, CX, r.y + 254, riposo ? "A RIPOSO TREMANO DEL " + numero(taratore_->rumore() * 100, 1) + " %" : taratore_->completa() ? "HO VISTO TUTTO: CONFERMA PER FINIRE" : "MANCA ANCORA QUALCOSA. SE UNA LEVA NON C'È, CONFERMA LO STESSO", taratore_->completa() ? tinta::VERDE : tinta::GRIGIO, Allinea::centro);
    legenda_.riga(t, CX, r.y + 284, riposo ? "{indietro} LASCIA COM'ERA" : "{conferma} FINITO   {indietro} LASCIA COM'ERA", tinta::SABBIA);
}

// «b3», «-a2», «h0.4»: come SDL chiama un tasto, una leva, la croce
static std::string a_parole(const std::string& s) {
    const auto n = s.find_first_of("0123456789");
    if (n == std::string::npos || n == 0) return grande_scritto(s);
    const char che = s[n - 1];
    return che == 'h' ? "LA CROCE" : (che == 'b' ? "TASTO " : "LEVA ") + std::to_string(std::stoi(s.substr(n)) + 1);
}

void SchermataComandi::foglio_insegna(Tela& t) {
    const Rettangolo r{130, 92, 700, 270};
    t.rettangolo_pieno(r.x, r.y, r.w, r.h, tinta::INCHIOSTRO), t.cornice(r.x, r.y, r.w, r.h, tinta::TURCHESE), t.cornice(r.x + 2, r.y + 2, r.w - 4, r.h - 4, tinta::FUMO);
    const auto& d = Insegnante::domande();
    const std::size_t i = insegnante_->qui();
    piccolo_.disegna(t, CX, r.y + 16, std::to_string(i + 1) + " DI " + std::to_string(d.size()), tinta::TURCHESE, Allinea::centro);
    const bool attende = insegnante_->attende_rilascio();
    int y = r.y + 40;
    for (const auto& s : a_capo(medio_, attende ? "LASCIA TUTTO" : d[i].chiede, r.w - 60)) medio_.disegna(t, CX, y, s, attende ? tinta::GRIGIO : tinta::AVORIO, Allinea::centro), y += 24;
    for (std::size_t k = 0; k < d.size(); ++k) {   // un quadratino per domanda: fatta, saltata, da fare
        const int x = CX - static_cast<int>(d.size()) * 13 + static_cast<int>(k) * 26;
        t.rettangolo_pieno(x, r.y + 130, 22, 12, k < i ? (insegnante_->trovato(k).empty() ? tinta::FUMO : tinta::TURCHESE) : tinta::NOTTE), t.cornice(x, r.y + 130, 22, 12, k == i ? tinta::AVORIO : tinta::FUMO);
    }
    if (i > 0) piccolo_.disegna(t, CX, r.y + 156, insegnante_->trovato(i - 1).empty() ? "SALTATO" : "CAPITO: " + a_parole(insegnante_->trovato(i - 1)), tinta::GRIGIO, Allinea::centro);
    piccolo_.disegna(t, CX, r.y + 184, "QUI SI VA AVANTI CON LA TASTIERA, PERCHÉ IL PAD NON SA ANCORA DIRE DI SÌ", tinta::GRIGIO, Allinea::centro);
    if (!d[i].salta) piccolo_.disegna(t, CX, r.y + 198, "QUESTO SERVE PER GIOCARE: NON SI PUÒ SALTARE", tinta::SABBIA, Allinea::centro);
    int x = d[i].salta ? CX - 200 : CX - 124;
    for (const auto& [k, s] : {std::pair{40, "NON CE L'HA, SALTA"}, {42, "TORNA AL PRECEDENTE"}, {41, "LASCIA COM'ERA"}}) if (k != 40 || d[i].salta) x = piccolo_.disegna(t, legenda_.tasto(t, x, r.y + 224, k) + 5, r.y + 221, s, tinta::SABBIA) + 18;
}

void SchermataComandi::disegna(Tela& t) {
    zone_.clear(), t.togli_ritaglio();
    testata(t);
    if (pagina_ == Pagina::pad) pagina_pad(t);
    else if (pagina_ == Pagina::azioni) pagina_azioni(t);
    else pagina_regolazioni(t);
    if (taratore_ || insegnante_)                // il foglio sta davanti: quello che c'è sotto si spegne
        for (int y = 0; y < ALTEZZA_TELA; ++y) for (std::uint8_t *q = t.riga(y), *f = q + W; q < f; ++q) *q = buio_[*q];
    if (taratore_) foglio_taratura(t);
    if (insegnante_) foglio_insegna(t);
}

// ---------------------------------------------------------------- la pausa

Pausa::Pausa(bool pista) : piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()), pista_(pista) {
    if (pista) voci_ = {Voce::riprendi, Voce::vista, Voce::suono, Voce::comandi, Voce::impostazioni, Voce::esci};
    else voci_ = {Voce::riprendi, Voce::vista, Voce::aiuti, Voce::strumenti, Voce::soccorso, Voce::suono, Voce::comandi, Voce::impostazioni, Voce::esci};
}

std::optional<Pausa::Voce> Pausa::premi(const Lettore& l) {
    qui_ = (qui_ + voci_.size() + static_cast<std::size_t>(l.scatta(Azione::giu)) - static_cast<std::size_t>(l.scatta(Azione::su))) % voci_.size();
    if (l.scatta(Azione::indietro)) return Voce::riprendi;
    if (l.scatta(Azione::comandi)) return Voce::comandi;
    if (l.scatta(Azione::impostazioni)) return Voce::impostazioni;
    if (l.scatta(Azione::conferma)) return voci_[qui_];
    return std::nullopt;
}

namespace {
constexpr int PX = 330, PY = 104, PW = 300, PRIGA = 30;
}

std::optional<Pausa::Voce> Pausa::clicca(int x, int y) {
    const int i = (y - PY - 44) / PRIGA;
    if (x < PX || x >= PX + PW || y < PY + 44 || i >= static_cast<int>(voci_.size())) return std::nullopt;
    return voci_[qui_ = static_cast<std::size_t>(i)];
}

void Pausa::disegna(Tela& t, const Legenda& l, const std::string& vista, const std::string& aiuti, bool muto) {
    const int h = 44 + static_cast<int>(voci_.size()) * PRIGA + 30;
    for (int y = PY - 6; y < PY + h + 6; ++y) for (int x = PX - 6 + (y & 1); x < PX + PW + 6; x += 2) t.pixel(x, y, tinta::NERO);
    t.rettangolo_pieno(PX, PY, PW, h, tinta::INCHIOSTRO), t.cornice(PX, PY, PW, h, tinta::TURCHESE);
    doppio_.disegna(t, PX + PW / 2, PY + 14, "PAUSA", tinta::TURCHESE, Allinea::centro);
    for (std::size_t i = 0; i < voci_.size(); ++i) {
        const int y = PY + 44 + static_cast<int>(i) * PRIGA;
        const bool qui = i == qui_;
        if (qui) t.rettangolo_pieno(PX + 8, y - 4, PW - 16, 24, tinta::BOTTIGLIA), t.cornice(PX + 8, y - 4, PW - 16, 24, tinta::TURCHESE);
        std::string s, v;
        switch (voci_[i]) {
            case Voce::riprendi: s = "RIPRENDI"; break;
            case Voce::vista: s = "VISTA", v = vista; break;
            case Voce::aiuti: s = "AIUTI", v = aiuti; break;
            case Voce::strumenti: s = "STRUMENTI"; break;
            case Voce::soccorso: s = "SOCCORSO"; break;
            case Voce::suono: s = "SUONO", v = muto ? "SPENTO" : "ACCESO"; break;
            case Voce::comandi: s = "COMANDI"; break;
            case Voce::impostazioni: s = "IMPOSTAZIONI"; break;
            case Voce::esci: s = pista_ ? "RITIRATI" : "TORNA AL GARAGE"; break;
        }
        doppio_.disegna(t, PX + 22, y + 1, s, qui ? tinta::AVORIO : tinta::SABBIA);
        if (!v.empty()) piccolo_.disegna(t, PX + PW - 22, y + 5, v, tinta::TURCHESE, Allinea::destra);
    }
    l.riga(t, PX + PW / 2, PY + h - 18, "{su}{giu} SCEGLI   {conferma} FAI   {indietro} RIPRENDI", tinta::GRIGIO);
}

}  // namespace octane
