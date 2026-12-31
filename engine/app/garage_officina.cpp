// L'officina: linguette di reparto, e in ogni linguetta quello che quest'auto permette di montare, registrare, sostituire e dipingere.
// Ogni auto ha voci sue: vengono tutte da data/officina/<id>.toml.
#include <algorithm>
#include <cmath>
#include <stdexcept>

#include "garage.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400, PONTE_X = 436;   // il centro della botola in tools/stile/officina.py
constexpr const char* NOMI[] = {"MOTORE", "TRASMISSIONE", "TELAIO", "CARROZZERIA", "TARATURE", "RICAMBI", "STILE", "SERVIZI"};
constexpr double DA_REGISTRARE = 0.008, DA_CAMBIARE = 0.70;   // quando compare il punto sull'icona: potenza persa, usura

// Quanta potenza si perde a tenere una taratura lì; solo per quelle che toccano la resa del motore
const Taratura::Curva* resa(const Taratura& t) {
    const auto q = std::find_if(t.curve.begin(), t.curve.end(), [](const Taratura::Curva& c) { return c.campo == "motore.resa"; });
    return q == t.curve.end() ? nullptr : &*q;
}
double persa_con(const Catalogo& c, const Taratura& t, const Montaggio& m, double valore) {
    const double d = valore - c.ottimo(t, m);
    return resa(t) ? resa(t)->perdita * d * d : 0;
}
}  // namespace

// ---------------------------------------------------------------- le voci

void Garage::elenca() {
    const Catalogo& c = auto_().tipo->catalogo;
    voci_.clear(), ultima_.fill(-1);
    const auto tutte = [&](const auto& v, Genere g, auto linguetta) {
        for (std::size_t i = 0; i < v.size(); ++i) voci_.push_back({g, static_cast<int>(i), linguetta(v[i]), v[i].nome, v[i].id, "icona_" + (v[i].icona.empty() ? v[i].id : v[i].icona)});
    };
    tutte(c.pezzi, Genere::pezzo, [](const Pezzo& p) { return static_cast<Linguetta>(p.reparto); });
    std::stable_sort(voci_.begin(), voci_.end(), [](const auto& a, const auto& b) { return a.linguetta < b.linguetta; });
    voci_.push_back({Genere::punto, 0, TARATURE, "MESSA A PUNTO", "punto", "icona_punto"});
    tutte(c.tarature, Genere::taratura, [](const Taratura&) { return TARATURE; }), tutte(c.ricambi, Genere::ricambio, [](const Ricambio&) { return RICAMBI; });
    voci_.push_back({Genere::vernice, 0, STILE, "VERNICE", "vernice", "icona_vernice"});
    tutte(c.stili, Genere::stile, [](const Stile&) { return STILE; });
    voci_.push_back({Genere::ripara, 0, SERVIZI, "RIPARAZIONI", "ripara", "icona_ripara"}), voci_.push_back({Genere::revisione, 0, SERVIZI, "REVISIONE", "revisione", "icona_revisione"});
    for (std::size_t i = 0; i < auto_().guasti.size(); ++i)   // i difetti che si conoscono: ognuno è un lavoro
        if (const Difetto* d = auto_().guasti[i].noto ? Usato::di(auto_().tipo->id).trova(auto_().guasti[i].id) : nullptr) voci_.push_back({Genere::guasto, static_cast<int>(i), SERVIZI, d->nome, d->id, "icona_guasto", d->zona == Zona::sotto ? 104 : 0});
    voci_.push_back({Genere::benzina, 0, SERVIZI, "BENZINA", "benzina", "icona_benzina"});
    for (Voce_officina& v : voci_) {
        const auto i = static_cast<std::size_t>(v.indice);
        v.alzata = v.genere == Genere::pezzo ? c.pezzi[i].alzata : v.genere == Genere::taratura ? c.tarature[i].alzata : v.genere == Genere::ricambio ? c.ricambi[i].alzata : v.alzata;
    }
}

int Garage::varianti() const {
    const Tipo& t = *auto_().tipo;
    const auto i = static_cast<std::size_t>(qui().indice);
    switch (qui().genere) {
        case Genere::pezzo: return static_cast<int>(t.catalogo.pezzi[i].scelte.size());
        case Genere::taratura: return t.catalogo.tarature[i].scatti();
        case Genere::stile: return static_cast<int>(t.catalogo.stili[i].scelte.size());
        case Genere::vernice: return static_cast<int>(t.modello.colori.size());
        case Genere::benzina: return auto_().scheda(auto_().montati).liquidi.miscela > 0 ? 3 : 2;
        default: return 1;
    }
}

int Garage::montata() const {
    const auto i = static_cast<std::size_t>(qui().indice);
    switch (qui().genere) {
        case Genere::pezzo: return auto_().montati.pezzi[i];
        case Genere::taratura: return auto_().montati.tarature[i];
        case Genere::stile: return auto_().stile[i];
        case Genere::vernice: {
            const auto& c = auto_().tipo->modello.colori;
            const auto q = std::find_if(c.begin(), c.end(), [&](const auto& x) { return x.first == auto_().colore; });
            return q == c.end() ? -1 : static_cast<int>(q - c.begin());
        }
        default: return -1;
    }
}

Montaggio Garage::visto() const {
    Montaggio m = auto_().montati;
    if (stanza_ != Stanza::officina) return m;
    const Catalogo& c = auto_().tipo->catalogo;
    const auto i = static_cast<std::size_t>(qui().indice);
    if (guarda(Genere::pezzo) && c.va_bene(c.pezzi[i].scelte[static_cast<std::size_t>(variante_)].vuole, m)) c.monta(m, i, variante_);
    if (guarda(Genere::taratura) && c.va_bene(c.tarature[i].vuole, m)) m.tarature[i] = variante_;
    if (guarda(Genere::punto)) c.a_punto(m);
    if (guarda(Genere::ricambio)) m.usura[i] = 0;
    return m;
}

std::vector<int> Garage::stile_visto() const {
    std::vector<int> s = auto_().stile;
    if (stanza_ == Stanza::officina && guarda(Genere::stile)) s[static_cast<std::size_t>(qui().indice)] = variante_;
    return s;
}

bool Garage::dentro() const {
    if (stanza_ != Stanza::officina || !guarda(Genere::stile)) return false;
    const auto& s = auto_().tipo->catalogo.stili[static_cast<std::size_t>(qui().indice)].scelte;
    return std::any_of(s.begin(), s.end(), [](const Stile::Scelta& x) { return x.arredo.size() > x.arredo.count("capote") + x.arredo.count("tela") + x.arredo.count("tetto"); });   // capote, tela e tetto si guardano da fuori
}

bool Garage::guarda_in_alto() const { return dentro() && qui().icona == "icona_dadi"; }

void Garage::cambia_voce(int di) {
    voce_ = (voce_ + di % quante_voci() + quante_voci()) % quante_voci(), variante_ = std::max(0, montata()), fermo_da_ = 0;
    ultima_[qui().linguetta] = voce_;
    rivernicia();
}

void Garage::cambia_linguetta(int di) {
    int l = qui().linguetta;
    for (int prove = 0; prove < LINGUETTE; ++prove) {
        l = (l + di + LINGUETTE) % LINGUETTE;
        const auto q = std::find_if(voci_.begin(), voci_.end(), [&](const Voce_officina& v) { return v.linguetta == l; });
        if (q == voci_.end()) continue;
        const int ricordo = ultima_[static_cast<std::size_t>(l)];
        return cambia_voce((ricordo >= 0 ? ricordo : static_cast<int>(q - voci_.begin())) - voce_);
    }
}

void Garage::scegli(const std::string& nome, int v) {   // «stile:tetto» se lo stesso nome c'è in più di una linguetta
    const auto due = nome.find(':');
    const std::string dove = due == std::string::npos ? "" : nome.substr(0, due), id = due == std::string::npos ? nome : nome.substr(due + 1);
    const auto q = std::find_if(voci_.begin(), voci_.end(), [&](const Voce_officina& x) {
        const char* genere = x.genere == Genere::pezzo ? "pezzo" : x.genere == Genere::taratura ? "taratura" : x.genere == Genere::ricambio ? "ricambio" : x.genere == Genere::stile ? "stile" : "servizio";
        return x.id == id && (dove.empty() || dove == genere);
    });
    if (q == voci_.end()) throw std::runtime_error("in officina, per quest'auto, non c'è «" + nome + "»");
    voce_ = static_cast<int>(q - voci_.begin()), ultima_[q->linguetta] = voce_;
    if (v < 0 || v >= varianti()) throw std::runtime_error(nome + ": variante inesistente");
    variante_ = v, rivernicia();
}

float Garage::da_che_parte() const { return guarda(Genere::stile) ? auto_().tipo->catalogo.stili[static_cast<std::size_t>(qui().indice)].gradi : 90.0f; }

float Garage::quota_ponte() const { return stanza_ == Stanza::officina && !voci_.empty() ? static_cast<float>(qui().alzata) : 0.0f; }   // quanto serve alzarla per lavorarci, in pixel

std::vector<int> Garage::registri() const {
    std::vector<int> r;
    const auto& t = auto_().tipo->catalogo.tarature;
    for (std::size_t i = 0; i < t.size(); ++i) if (t[i].al_banco && auto_().tipo->catalogo.va_bene(t[i].vuole, auto_().montati)) r.push_back(static_cast<int>(i));
    return r;
}

void Garage::icona(Tela& t, const std::string& nome, const Posa_sprite& p) const { cose_.incolla(t, cose_.trova(cose_.ha(nome) ? nome : "icona_ripara"), 1, p, tinte_uguali(), ombra_); }

// ---------------------------------------------------------------- si paga e si monta

void Garage::compra() {
    Conto e = Conto::fatto;
    std::string fatto, serve;
    const int prima = partita_.cassa, i = qui().indice;
    const Catalogo& c = auto_().tipo->catalogo;
    bool gratis = false;
    switch (qui().genere) {
        case Genere::pezzo:
            serve = c.manca(c.pezzi[static_cast<std::size_t>(i)].scelte[static_cast<std::size_t>(variante_)].vuole, auto_().montati);
            e = partita_.monta(i, variante_), fatto = "MONTATO";
            if (e == Conto::fatto && !partita_.tolti.empty()) {
                fatto = "MONTATO. TORNA DI SERIE:";
                for (std::size_t k = 0; k < partita_.tolti.size(); ++k) fatto += (k ? ", " : " ") + partita_.tolti[k];
            }
            break;
        case Genere::taratura:
            serve = c.manca(c.tarature[static_cast<std::size_t>(i)].vuole, auto_().montati);
            if (variante_ == montata()) e = Conto::gia_cosi;
            else e = partita_.tara(i, variante_) ? Conto::fatto : Conto::non_va;
            fatto = "REGISTRATO: " + c.tarature[static_cast<std::size_t>(i)].scritto(variante_), gratis = true;
            break;
        case Genere::punto: e = partita_.a_punto(), fatto = "A PUNTO"; break;
        case Genere::ricambio: e = partita_.sostituisci(i), fatto = "SOSTITUITO"; break;
        case Genere::vernice: e = partita_.vernicia(auto_().tipo->modello.colori[static_cast<std::size_t>(variante_)].first), fatto = "VERNICIATA"; break;
        case Genere::stile: e = partita_.vesti(i, variante_), fatto = "FATTO"; break;
        case Genere::ripara: e = partita_.ripara(), fatto = "COME NUOVA"; break;
        case Genere::revisione: {
            const int noti = auto_().guasti_noti();
            e = partita_.revisione();
            const int trovati = auto_().guasti_noti() - noti;
            fatto = trovati == 0 ? "TUTTO IN ORDINE" : trovati == 1 ? "TROVATO UN DIFETTO" : "TROVATI " + std::to_string(trovati) + " DIFETTI";
            break;
        }
        case Genere::guasto: e = partita_.aggiusta(qui().id), fatto = "RIPARATO"; break;
        case Genere::benzina: e = variante_ == 2 ? partita_.rabbocca() : partita_.rifornisci(variante_ == 0 ? 20.0 : 1e3), fatto = "RIFORNITA"; break;
    }
    if (e == Conto::pochi_soldi) return avvisa("NON BASTANO I SOLDI: DAL PIAZZALE SI PUÒ LAVORARE", true);
    if (e == Conto::non_va) return avvisa("NON SI MONTA: SERVE " + serve, true);
    if (e == Conto::gia_cosi)
        return avvisa(guarda(Genere::ripara) ? "NON C'È NIENTE DA RIPARARE" : guarda(Genere::benzina) ? "IL SERBATOIO È PIENO" : guarda(Genere::punto) ? "È GIÀ A PUNTO" : guarda(Genere::ricambio) ? "È ANCORA NUOVO" : "È GIÀ COSÌ", false);
    avvisa(gratis ? fatto : prima == partita_.cassa ? fatto + ", DALLO SCAFFALE" : fatto + ": $" + std::to_string(prima - partita_.cassa), false);
    if (guarda(Genere::revisione) || guarda(Genere::guasto)) elenca(), voce_ = std::min(voce_, quante_voci() - 1), variante_ = std::max(0, montata());   // l'elenco dei lavori è cambiato
    prendi_motore(), rivernicia(), partita_.salva();
}

// ---------------------------------------------------------------- disegno

// Il posto di guida come lo si vede da seduti, in mezzo all'officina
void Garage::posto_di_guida(Tela& t, const Immagine& fuori) {
    const Esemplare& e = auto_();
    const auto arredo = e.arredo(stile_visto());
    std::string chiave = e.tipo->id;
    for (const auto& [k, v] : arredo) chiave += "|" + k + "=" + v;
    if (abitacolo_di_ != chiave) abitacolo_ = std::make_unique<Abitacolo>(Abitacolo::carica(DATI + "/abitacoli/" + e.tipo->id + ".toml", piccolo_, medio_, arredo)), abitacolo_di_ = chiave;
    velo_.riempi(tinta::INCHIOSTRO);
    for (int y = 0; y < fuori.h; ++y) {         // fuori dal parabrezza il posto dove si è, in penombra
        const std::uint8_t* da = fuori.riga(y);
        std::uint8_t* a = velo_.riga(y + 40);
        for (int x = 0; x < W; ++x) a[x] = buio_[da[x]];
    }
    const Scheda s = e.scheda(e.montati);
    Abitacolo::Lettura l;
    l.benzina = e.benzina / s.liquidi.serbatoio, l.acqua = 0.12, l.olio = 0, l.ampere = 0.5, l.marcia = 0, l.automatico = s.trasmissione.tipo == TipoCambio::automatico;
    l.rosso = s.motore.omega_massimo * 30 / PI, l.oscilla = static_cast<float>(0.07 * std::sin(tempo_ * 2.4)), l.volante = guarda(Genere::stile) && qui().icona == "icona_volante" ? 0.35 * std::sin(tempo_ * 0.9) : 0;
    riflesso_nero_ = Tela(abitacolo_->specchio.w, abitacolo_->specchio.h), riflesso_nero_.riempi(VETRO * 16 + 2);
    abitacolo_->disegna(velo_, l, riflesso_nero_);
    const int alto = QUADRO - SCENA, da = I(static_cast<double>(sguardo_) * (ALTEZZA_TELA - 16 - alto));
    for (int y = 0; y < alto; ++y) std::copy(velo_.riga(da + y), velo_.riga(da + y) + W, t.riga(SCENA + y));
}

void Garage::consumo(Tela& t, double u, int x, int y, int largo) const {
    t.rettangolo_pieno(x, y, largo, 9, tinta::NOTTE), t.cornice(x, y, largo, 9, tinta::FUMO);
    const int n = I((largo - 4) * std::clamp(u, 0.0, 1.0));
    for (int i = 0; i < n; ++i) if (i % 4 != 3) t.linea_verticale(x + 2 + i, y + 2, y + 6, u > DA_CAMBIARE ? tinta::ROSSO : u > 0.4 ? tinta::ARANCIO : tinta::TURCHESE);
}

void Garage::cursore(Tela& t, const Taratura& x, int scatto, int sinistra, int destra, int y) const {
    const int n = x.scatti();
    const auto dove = [&](int k) { return sinistra + (destra - sinistra) * k / std::max(1, n - 1); };
    t.linea_orizzontale(sinistra, destra, y, tinta::FUMO);
    const int ogni = (n + 19) / 20;
    for (int k = 0; k < n; ++k) if (k % ogni == 0 || k == n - 1) t.linea_verticale(dove(k), y - 3, y, tinta::GRIGIO);
    const int s = dove(x.di_serie());
    t.linea_verticale(s, y - 7, y + 3, tinta::SABBIA);
    const int q = dove(scatto);                 // la lancetta: un triangolo che poggia sulla scala
    for (int k = 0; k < 6; ++k) t.linea_orizzontale(q - k, q + k, y - 2 - k, tinta::TURCHESE);
    t.linea_verticale(q, y - 1, y + 4, tinta::TURCHESE);
}

std::string Garage::lettura(const Taratura& r, const Montaggio& m, int scatto, std::uint8_t& tono) const {   // come si leggono le candele: sotto, giusto, sopra
    const Catalogo& c = auto_().tipo->catalogo;
    tono = tinta::GRIGIO;
    if (!resa(r) || !c.va_bene(r.vuole, m)) return "";
    const double d = r.valore(scatto) - c.ottimo(r, m), male = persa_con(c, r, m, r.valore(scatto));
    tono = std::abs(d) <= r.passo * 0.51 ? tinta::TURCHESE : male < 0.01 ? tinta::SABBIA : tinta::ARANCIO;
    if (std::abs(d) <= r.passo * 0.51) return "A PUNTO";
    return std::string(male < 0.01 ? "UN PELO " : male < 0.04 ? "" : "TROPPO ") + (d < 0 ? "BASSO" : "ALTO") + (male >= 0.0005 ? "  -" + numero(male * 100, 1) + "%" : "");
}

void Garage::disegna_officina(Tela& t) {
    const Esemplare& e = auto_();
    const Tipo& tipo = *e.tipo;
    const Catalogo& c = tipo.catalogo;
    fascia(t, "OFFICINA");
    if (dentro()) posto_di_guida(t, interno_);
    else {
        sfondo(t, interno_);
        lavagna(t);
        const int su = I(static_cast<double>(alzata_)), terra = SCENA + 330;   // l'occhio della stanza sta a 1,15 m, come nelle viste basse: così l'orizzonte dell'auto cade sul punto di fuga del pavimento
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
        incolla_auto(t, cx, a_terra(terra, 1, posa_, 380), 1, posa_, su, visto());
    }

    // quello che chiede attenzione: rosso se è da cambiare, arancio se è da registrare
    const auto punto = [&](const Voce_officina& v) -> std::uint8_t {
        const auto i = static_cast<std::size_t>(v.indice);
        switch (v.genere) {
            case Genere::pezzo: return e.montati.pezzi[i] ? tinta::TURCHESE : 0;
            case Genere::taratura: return c.va_bene(c.tarature[i].vuole, e.montati) && persa_con(c, c.tarature[i], e.montati, c.tarature[i].valore(e.montati.tarature[i])) > DA_REGISTRARE ? tinta::ARANCIO : 0;
            case Genere::punto: return c.persa(e.montati) > DA_REGISTRARE ? tinta::ARANCIO : 0;
            case Genere::ricambio: return e.montati.usura[i] > DA_CAMBIARE ? tinta::ROSSO : 0;
            case Genere::stile: return e.stile[i] ? tinta::TURCHESE : 0;
            case Genere::ripara: return e.danneggiata() ? tinta::ROSSO : 0;
            case Genere::guasto: return tinta::ROSSO;
            case Genere::benzina: return e.benzina < 8 ? tinta::ARANCIO : 0;
            case Genere::revisione: case Genere::vernice: return 0;
        }
        return 0;
    };

    // le linguette: una per reparto, con il punto di quello che c'è dentro
    int lx = 18;
    for (int l = 0; l < LINGUETTE; ++l) {
        std::uint8_t segno = 0;
        for (const Voce_officina& v : voci_) if (v.linguetta == l) if (const std::uint8_t q = punto(v); q != 0 && q != tinta::TURCHESE && segno != tinta::ROSSO) segno = q;
        const int largo = piccolo_.misura(NOMI[l]) + 44;
        linguetta(t, lx, largo, NOMI[l], l == qui().linguetta, segno);
        zona({lx, 383, largo, 17}, [this, l] { if (l != qui().linguetta) cambia_linguetta(l - qui().linguetta); });
        lx += largo + 4;
    }

    // le voci della linguetta
    int x = 34;
    for (int i = 0; i < quante_voci(); ++i) {
        const Voce_officina& v = voci_[static_cast<std::size_t>(i)];
        if (v.linguetta != qui().linguetta) continue;
        const Rettangolo q{x, 406, 54, 50};
        const bool questa = i == voce_;
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, questa ? tinta::BOTTIGLIA : tinta::NOTTE);
        if (questa) t.cornice(q.x, q.y, q.w, q.h, tinta::TURCHESE), t.cornice(q.x + 1, q.y + 1, q.w - 2, q.h - 2, tinta::TURCHESE);
        Posa_sprite p;
        p.x = static_cast<float>(q.x + 27), p.y = static_cast<float>(q.y + 25);
        icona(t, v.icona, p);
        if (const std::uint8_t s = punto(v)) t.rettangolo_pieno(q.x + q.w - 9, q.y + 4, 5, 5, s);
        if (v.genere == Genere::ricambio) consumo(t, e.montati.usura[static_cast<std::size_t>(v.indice)], q.x + 3, q.y + q.h - 11, q.w - 6);
        zona(q, [this, i] { if (i != voce_) cambia_voce(i - voce_); });
        x += 57;
    }

    std::string scelta, testo, prezzo, nota;
    std::uint8_t tono = tinta::AVORIO, tono_nota = tinta::GRIGIO;
    const auto costa = [&](int q) { prezzo = "$" + std::to_string(q), tono = q > partita_.cassa ? tinta::ROSSO : tinta::AVORIO; };
    const auto i = static_cast<std::size_t>(qui().indice), k = static_cast<std::size_t>(variante_);
    const auto offri = [&](int q, const char* gia) {   // montato, sullo scaffale o da pagare
        if (variante_ == montata()) prezzo = gia, tono = tinta::TURCHESE;
        else if (q == 0) prezzo = "GIÀ TUO", tono = tinta::VERDE;
        else costa(q);
    };
    std::string serve, toglie;
    switch (qui().genere) {
        case Genere::pezzo: {
            const Scelta& s = c.pezzi[i].scelte[k];
            scelta = s.nome, testo = s.testo, offri(partita_.prezzo(static_cast<int>(i), variante_), "MONTATO");
            serve = c.manca(s.vuole, e.montati);
            Montaggio prova = e.montati;
            if (serve.empty() && variante_ != montata()) for (const std::string& q : c.monta(prova, i, variante_)) toglie += (toglie.empty() ? "" : ", ") + q;
            break;
        }
        case Genere::taratura: {
            const Taratura& r = c.tarature[i];
            scelta = r.scritto(variante_), testo = r.testo, serve = c.manca(r.vuole, e.montati);
            prezzo = variante_ == montata() ? "COSÌ" : "REGISTRA", tono = variante_ == montata() ? tinta::TURCHESE : tinta::AVORIO;
            nota = lettura(r, visto(), variante_, tono_nota);
            break;
        }
        case Genere::punto: {
            const double p = c.persa(e.montati);
            scelta = c.messa_a_punto.chi, testo = c.messa_a_punto.testo;
            nota = p < 0.0005 ? "NIENTE DA REGISTRARE" : "ORA SI PERDE IL " + numero(p * 100, 1) + "%", tono_nota = p > DA_REGISTRARE ? tinta::ARANCIO : tinta::TURCHESE;
            costa(c.messa_a_punto.prezzo);
            break;
        }
        case Genere::ricambio: {
            const double u = e.montati.usura[i];
            scelta = u < 0.01 ? "NUOVO" : "CONSUMATO AL " + numero(u * 100) + "%", testo = c.ricambi[i].testo, costa(partita_.prezzo_ricambio(static_cast<int>(i)));
            if (u > DA_CAMBIARE) nota = u >= 1 ? "FINITO" : "DA CAMBIARE", tono_nota = tinta::ROSSO;
            break;
        }
        case Genere::vernice:
            scelta = grande_scritto(tipo.modello.colori[k].first), testo = "Una mano di fondo, tre di smalto e la cera. I primi colori sono quelli del listino dell'epoca, gli ultimi no.";
            if (variante_ == montata()) prezzo = "È LA SUA", tono = tinta::TURCHESE;
            else costa(economia().verniciatura);
            break;
        case Genere::stile: scelta = c.stili[i].scelte[k].nome, testo = c.stili[i].scelte[k].testo, offri(partita_.prezzo_stile(static_cast<int>(i), variante_), "COSÌ"); break;
        case Genere::ripara: {
            scelta = e.danneggiata() ? "RADDRIZZA TUTTO" : "TUTTO A POSTO";
            double peggio = 0;
            for (const double a : e.ammaccatura) peggio = std::max(peggio, a);
            const double storta = std::max(std::abs(e.storta[0]), std::abs(e.storta[1])) * 180 / PI;
            testo = e.danneggiata() ? "Ammaccatura più profonda: " + numero(peggio * 100) + " cm. " + (storta > 0.06 ? "Ruote davanti storte di " + numero(storta, 1) + " gradi: l'auto tira da una parte." : "Le ruote davanti sono dritte.") : "Nessuna ammaccatura e ruote dritte. Meglio così.";
            if (e.danneggiata()) costa(partita_.prezzo_riparazione());
            break;
        }
        case Genere::revisione:
            scelta = "DA CIMA A FONDO", testo = "Un'ora sul ponte con la lampada, il compressimetro e uno che non ha interesse a vendertela. Se c'è un difetto nascosto, viene fuori.";
            costa(economia().revisione);
            break;
        case Genere::guasto:
            if (const Difetto* d = Usato::di(tipo.id).trova(qui().id)) scelta = "DA RIPARARE", testo = d->testo, costa(d->costo);
            break;
        case Genere::benzina:
            if (variante_ == 2) {
                scelta = "MISCELA DEL TURBO", testo = "Acqua distillata, metanolo e un anticorrosivo: ce ne sono " + numero(e.miscela, 1) + " litri su " + numero(e.scheda(e.montati).liquidi.miscela, 1) + ". Quando finisce, la valvola chiude e il turbo non spinge.";
                costa(partita_.prezzo_miscela());
                break;
            }
            scelta = variante_ == 0 ? "20 LITRI" : "IL PIENO";
            testo = "Nel serbatoio ci sono " + numero(e.benzina, 1) + " litri su " + numero(e.serbatoio()) + ". Costa 29,9 centesimi al gallone, come dice l'insegna.";
            costa(partita_.prezzo_benzina(variante_ == 0 ? 20.0 : 1e3));
            break;
    }
    if (!serve.empty()) prezzo = "NON VA", tono = tinta::ARANCIO;
    const int fine_nome = doppio_.disegna(t, 34, 466, qui().nome, tinta::TURCHESE), n = varianti();
    x = std::max(214, fine_nome + 22);
    if (n > 1) {   // su e giù scorrono le varianti
        for (int j = 0; j < 5; ++j) t.linea_orizzontale(x - j, x + j, 463 + j, tinta::SABBIA), t.linea_orizzontale(x - j, x + j, 482 - j, tinta::SABBIA);
        zona({x - 14, 458, 28, 15}, [this] { premi(Tasto::su); }), zona({x - 14, 473, 28, 15}, [this] { premi(Tasto::giu); });
    }
    int dopo = doppio_.disegna(t, x + 18, 466, scelta, tinta::AVORIO);
    if (n > 1 && !guarda(Genere::taratura)) dopo = piccolo_.disegna(t, dopo + 6, 472, std::to_string(variante_ + 1) + "/" + std::to_string(n), tinta::GRIGIO);
    int libero = W - 34;                        // fin dove arriva la riga prima del cartellino del prezzo
    if (!prezzo.empty()) {
        const int largo = doppio_.misura(prezzo) + 28;
        libero -= largo;
        t.rettangolo_pieno(libero, 461, largo, 24, tinta::NOTTE), t.cornice(libero, 461, largo, 24, tinta::FUMO);
        doppio_.disegna(t, W - 48, 466, prezzo, tono, Allinea::destra);
        zona({libero, 461, largo, 24}, [this] { premi(Tasto::conferma); });
    }
    if (!nota.empty()) doppio_.disegna(t, libero - 14, 466, nota, tono_nota, Allinea::destra), libero -= 26 + doppio_.misura(nota);
    if (guarda(Genere::taratura) && libero - dopo > 90) cursore(t, c.tarature[i], variante_, std::max(dopo + 20, x + 130), libero - 8, 477);
    int y = 487;
    for (const std::string& r : a_capo(doppio_, testo, W - 68)) doppio_.disegna(t, 34, y, r, tinta::GRIGIO), y += 16;
    if (tempo_ >= avviso_fino_ && !(serve.empty() && toglie.empty())) {
        t.rettangolo_pieno(0, 524, W, 16, tinta::NOTTE);
        piccolo_.disegna(t, W / 2, 528, serve.empty() ? "CON QUESTO TORNA DI SERIE: " + toglie : "PRIMA SERVE " + serve, serve.empty() ? tinta::SABBIA : tinta::ARANCIO, Allinea::centro);
    } else aiuto(t, "{sinistra}{destra} VOCE   {su}{giu} VARIANTE   {gira_sinistra}{gira_destra} REPARTO   {conferma} MONTA   {indietro} PIAZZALE");
}

// Il gesso sulla lavagna: come va l'auto adesso e come andrebbe con il pezzo che si guarda
void Garage::lavagna(Tela& t) {
    const Esemplare& e = auto_();
    const Montaggio nuovo = visto(), serie = e.tipo->catalogo.di_serie();
    const Esemplare dopo = riparata();
    const bool ripara = dopo.guasti.size() != e.guasti.size(), confronto = nuovo != e.montati || ripara;   // altrimenti si confronta con come è uscita dalla fabbrica
    const Montaggio &a = confronto ? e.montati : serie, &b = confronto ? nuovo : e.montati;
    const Esemplare prima = confronto ? e : e.senza();   // dalla fabbrica è uscita senza difetti: se ne ha, anche nascosti, qui si vede
    const Numeri na = banco_.chiedi(prima.chiave(a), prima.scheda(a));
    // le prove della variante partono quando la scelta sta ferma un momento, se no ogni tasto ne lancerebbe quattro
    const bool aspetta = confronto && fermo_da_ < 0.25 && !banco_.pronti(dopo.chiave(b));
    const Numeri nb = aspetta ? Numeri{} : banco_.chiedi(dopo.chiave(b), dopo.scheda(b));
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

}  // namespace octane
