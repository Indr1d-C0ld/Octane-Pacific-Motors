// L'usato: il giornale con gli annunci, le proprie auto da vendere, il ferramenta, la visita a un'auto e la trattativa con chi la vende.
// Le regole stanno in usato.cpp e in partita.cpp; qui ci sono solo i tasti e il disegno.
#include <algorithm>
#include <cmath>
#include <filesystem>

#include "garage.hpp"
#include "scritte.hpp"
#include "grafica/dati.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr int W = LARGHEZZA_TELA, SCENA = 36, QUADRO = 400, COLONNA = 220, RIGHE = 4, PASSO_RIGA = 69;
constexpr const char* FOGLI_NOMI[] = {"IL GIORNALE", "LE TUE AUTO", "IL FERRAMENTA"};
constexpr const char* ZONE_NOMI[] = {"FUORI", "COFANO", "SOTTO", "DENTRO", "IN MOTO"};
constexpr int AMICO = ZONE, TAVOLO = ZONE + 1, LINGUE = ZONE + 2;   // dopo le zone: chi ti accompagna e la trattativa
constexpr std::uint8_t NERO_STAMPA = TERRA * 16, GRIGIO_STAMPA = TERRA * 16 + 3, ROSSO_MATITA = LUCI * 16 + 3;
const char* stato(double usura) { return usura < 0.15 ? "DA VETRINA" : usura < 0.45 ? "A POSTO" : usura < 0.7 ? "A METÀ VITA" : "ALLA FINE"; }
int scatto(int dollari) { return dollari >= 1000 ? 25 : dollari >= 200 ? 10 : 5; }
std::string soldi(int d) { return "$" + std::to_string(d); }
std::string migliaia(double v) {                // 84.210
    std::string s = std::to_string(static_cast<long>(std::lround(v)));
    for (int i = static_cast<int>(s.size()) - 3; i > 0; i -= 3) s.insert(static_cast<std::size_t>(i), ".");
    return s;
}
}  // namespace

// ---------------------------------------------------------------- dove si è

void Garage::sfoglia_giornale() {
    if (annunci_giorno_ != partita_.giorno || annunci_seme_ != partita_.seme) annunci_ = octane::annunci(partita_.seme, partita_.giorno), annunci_giorno_ = partita_.giorno, annunci_seme_ = partita_.seme;
    annuncio_ = std::clamp(annuncio_, 0, std::max(0, static_cast<int>(annunci_.size()) - 1));
    if (!volti_.quante()) volti_ = FoglioCose::carica(DATI + "/sprite/piloti");
}

void Garage::apri_usato(int foglio) {
    stanza_ = Stanza::usato, foglio_ = foglio, visita_ = tratta_ = false, ospite_.reset();
    sfoglia_giornale();
    if (foglio_ == MIE_AUTO) guarda_mia(static_cast<int>(partita_.scelta));
    else prendi_auto();
}

void Garage::guarda_mia(int quale) {
    const int n = static_cast<int>(partita_.rimessa.size());
    mia_ = (quale % n + n) % n, ospite_ = partita_.rimessa[static_cast<std::size_t>(mia_)];
    const Vendita& v = ospite_->vendita;
    chiedo_ = v.chiede > 0 ? v.chiede : octane::valore(*ospite_), dichiaro_ = v.dichiara;
    prendi_auto();
}

const Immagine& Garage::luogo(const std::string& nome) {
    if (const auto q = luoghi_.find(nome); q != luoghi_.end()) return q->second;
    const std::string p = DATI + "/sprite/usato/" + nome + ".png";
    return luoghi_[nome] = c_e_dato(p) ? Immagine::png(p) : piazzale_;   // una mod può aggiungere un luogo senza disegnarlo
}

bool Garage::visita(int quale) {
    if (quale < 0 || quale >= static_cast<int>(annunci_.size())) return false;
    annuncio_ = quale;
    const Annuncio& a = annunci_[static_cast<std::size_t>(quale)];
    Trattativa& t = partita_.tratta(a);
    if (t.stato != Trattativa::Stato::aperta) {
        avvisa(t.stato == Trattativa::Stato::comprata ? "QUESTA L'HAI GIÀ COMPRATA" : "CON TE NON PARLA PIÙ", true);
        return false;
    }
    stanza_ = Stanza::usato, foglio_ = ANNUNCI, visita_ = true, tratta_ = false, ospite_ = a.auto_, zona_ = 0, segno_ = 0, angolo_ = 122;
    t.viste |= 1, dice_ = saluto(a), nota_.clear(), offerta_ = 0, permuta_ = -1, parla_da_ = tempo_;
    prendi_auto(), partita_.salva();
    return true;
}

std::vector<int> Garage::segni_in(int zona) const {   // quelli che si possono notare con gli attrezzi che si hanno
    const Annuncio& a = annunci_[static_cast<std::size_t>(annuncio_)];
    std::vector<int> v;
    const auto t = partita_.trattative.find(a.chiave);
    for (int i = 0; i < static_cast<int>(a.segni.size()); ++i) {
        const Indizio& s = a.segni[static_cast<std::size_t>(i)];
        if (static_cast<int>(s.zona) != zona) continue;
        const Difetto* d = s.difetto.empty() ? nullptr : Usato::di(a.auto_.tipo->id).trova(s.difetto);
        if (d && !d->attrezzo.empty() && !partita_.ha(d->attrezzo) && !(t != partita_.trattative.end() && t->second.amico == i)) continue;
        v.push_back(i);
    }
    return v;
}

// ---------------------------------------------------------------- tasti

void Garage::premi_usato(Tasto t) {
    const int lato = t == Tasto::gira_a_destra ? 1 : t == Tasto::gira_a_sinistra ? -1 : 0, oriz = t == Tasto::destra ? 1 : t == Tasto::sinistra ? -1 : 0, vert = t == Tasto::giu ? 1 : t == Tasto::su ? -1 : 0;
    if (visita_) return tratta_ ? premi_tratta(oriz, vert, t) : premi_visita(lato, oriz, vert, t);
    if (lato) return apri_usato((foglio_ + lato + FOGLI) % FOGLI);
    if (t == Tasto::indietro) return ospite_.reset(), stanza_ = Stanza::piazzale, prendi_auto();
    if (foglio_ == ANNUNCI) {
        const int n = static_cast<int>(annunci_.size());
        if (!n) return;
        if (vert) annuncio_ = (annuncio_ + vert + n) % n;
        if (oriz) if (const int q = annuncio_ + oriz * RIGHE; q >= 0 && q / RIGHE <= (n - 1) / RIGHE) annuncio_ = std::min(q, n - 1);
        if (t == Tasto::conferma) visita(annuncio_);
    } else if (foglio_ == FERRAMENTA) {
        constexpr int n = static_cast<int>(ATTREZZI.size());
        attrezzo_ = (attrezzo_ + vert + oriz + n) % n;
        if (t != Tasto::conferma) return;
        const Attrezzo& a = ATTREZZI[static_cast<std::size_t>(attrezzo_)];
        const Conto c = partita_.prendi_attrezzo(a.id);
        avvisa(c == Conto::fatto ? std::string(a.nome) + ": " + soldi(a.prezzo) : c == Conto::gia_cosi ? "CE L'HAI GIÀ" : "NON BASTANO I SOLDI", c == Conto::pochi_soldi);
        if (c == Conto::fatto) partita_.salva();
    } else premi_mie(oriz, vert, t);
}

void Garage::premi_mie(int oriz, int vert, Tasto t) {
    enum { AUTO, PREZZO, DICHIARA, PUBBLICA, OFFERTA, LOTTO, VOCI };
    voce_mia_ = (voce_mia_ + vert + VOCI) % VOCI;
    const auto quale = static_cast<std::size_t>(mia_);
    const bool sul_giornale = partita_.rimessa[quale].vendita.chiede > 0;
    if (oriz && voce_mia_ == AUTO) return guarda_mia(mia_ + oriz);
    if (oriz && voce_mia_ == PREZZO) chiedo_ = std::max(5, chiedo_ + oriz * scatto(chiedo_));
    if ((oriz || t == Tasto::conferma) && voce_mia_ == DICHIARA) dichiaro_ = !dichiaro_;
    if (t != Tasto::conferma && !(oriz && sul_giornale)) return;
    const auto venduta = [&](bool al_lotto) {
        const int prima = partita_.cassa;
        if (!partita_.vendi(quale, al_lotto)) return avvisa(partita_.rimessa.size() < 2 ? "L'ULTIMA AUTO NON SI VENDE: POI COME TORNI A CASA?" : "NESSUNO HA FATTO UN'OFFERTA", true);
        guarda_mia(std::min(mia_, static_cast<int>(partita_.rimessa.size()) - 1));
        avvisa("VENDUTA: +" + soldi(partita_.cassa - prima), false), partita_.salva();
    };
    if (t == Tasto::conferma && voce_mia_ == OFFERTA) return venduta(false);
    if (t == Tasto::conferma && voce_mia_ == LOTTO) return venduta(true);
    if (t == Tasto::conferma && voce_mia_ == AUTO) return;
    if (voce_mia_ == PUBBLICA || sul_giornale) {   // un annuncio già uscito si corregge gratis
        const bool togli = voce_mia_ == PUBBLICA && sul_giornale;
        const Conto c = partita_.metti_in_vendita(quale, togli ? 0 : chiedo_, dichiaro_);
        if (c == Conto::pochi_soldi) return avvisa("L'INSERZIONE COSTA " + soldi(economia().inserzione), true);
        if (voce_mia_ == PUBBLICA) avvisa(togli ? "ANNUNCIO TOLTO" : "ANNUNCIO SUL GIORNALE: LE OFFERTE ARRIVANO NEI PROSSIMI GIORNI", false);
        ospite_->vendita = partita_.rimessa[quale].vendita, partita_.salva();
    }
}

void Garage::premi_visita(int lato, int oriz, int vert, Tasto t) {
    const Annuncio& a = annunci_[static_cast<std::size_t>(annuncio_)];
    Trattativa& q = partita_.tratta(a);
    if (lato) return ruota(-5.0 * lato);
    if (t == Tasto::indietro) return partita_.salva(), apri_usato(ANNUNCI);
    if (oriz) zona_ = (zona_ + oriz + LINGUE) % LINGUE, segno_ = 0, fermo_da_ = 0;
    if (zona_ < ZONE) q.viste |= 1 << zona_;
    if (zona_ == AMICO && t == Tasto::conferma) {
        const Conto c = partita_.chiama_amico(a);
        if (c == Conto::pochi_soldi) return avvisa("DORA VUOLE " + soldi(economia().amico) + " PER IL DISTURBO", true);
        if (c == Conto::gia_cosi) return avvisa("DORA HA GIÀ GUARDATO TUTTO", false);
        if (q.amico >= 0) zona_ = static_cast<int>(a.segni[static_cast<std::size_t>(q.amico)].zona), avvisa("DORA: «QUESTO. QUESTO NON MI PIACE PER NIENTE»", false);
        else avvisa("DORA: «PER ME VA BENE COSÌ COM'È»", false);
        return partita_.salva();
    }
    if (zona_ == TAVOLO) {
        if (t == Tasto::conferma) tratta_ = true, voce_tratta_ = 0, offerta_ = std::max(5, q.chiede - scatto(q.chiede)), nota_.clear();
        return;
    }
    if (zona_ >= ZONE) return;
    const auto v = segni_in(zona_);
    if (v.empty()) return;
    const int n = static_cast<int>(v.size());
    segno_ = (std::min(segno_, n - 1) + vert + n) % n;
    if (t != Tasto::conferma) return;
    const int i = v[static_cast<std::size_t>(segno_)];
    if (const auto s = std::find(q.segnati.begin(), q.segnati.end(), i); s == q.segnati.end()) q.segnati.push_back(i);
    else if (std::find(q.sul_tavolo.begin(), q.sul_tavolo.end(), i) == q.sul_tavolo.end()) q.segnati.erase(s);
}

int Garage::credito() const {                   // quanto vale, per chi vende, l'auto data in cambio
    return permuta_ < 0 || permuta_ >= static_cast<int>(partita_.rimessa.size()) ? 0 : octane::permuta(annunci_[static_cast<std::size_t>(annuncio_)], partita_.rimessa[static_cast<std::size_t>(permuta_)]);
}

void Garage::premi_tratta(int oriz, int vert, Tasto t) {
    const Annuncio& a = annunci_[static_cast<std::size_t>(annuncio_)];
    Trattativa& q = partita_.tratta(a);
    if (t == Tasto::indietro) return void(tratta_ = false);
    const auto da_dire = ancora_da_dire();
    const int n = static_cast<int>(da_dire.size()), OFFRI = n, CAMBIO = n + 1, voci = n + 2;
    voce_tratta_ = (std::min(voce_tratta_, voci - 1) + vert + voci) % voci;
    if (oriz && voce_tratta_ == OFFRI) offerta_ = std::clamp(offerta_ + oriz * scatto(offerta_ + std::min(0, oriz)), 5, q.chiede);
    if ((oriz || t == Tasto::conferma) && voce_tratta_ == CAMBIO) {
        const int auto_mie = static_cast<int>(partita_.rimessa.size()), giro = auto_mie + 1, da = permuta_ + 1;
        permuta_ = (da + (oriz ? oriz : 1) + giro) % giro - 1, parla_da_ = tempo_;
        if (permuta_ >= 0 && credito() == 0) dice_ = a.chi->niente_permuta, nota_.clear();
        return;
    }
    if (t != Tasto::conferma) return;
    Mossa m;
    if (voce_tratta_ < n) m = contesta(a, q, da_dire[static_cast<std::size_t>(voce_tratta_)]), partita_.conta(m.colpo ? "segni_giusti" : "segni_sbagliati");
    else {
        const int cambio = credito(), contanti = std::max(0, offerta_ - cambio);
        if (contanti > partita_.cassa) return avvisa("IN TASCA HAI " + soldi(partita_.cassa), true);
        m = octane::offri(a, q, offerta_), partita_.conta("offerte");
        if (m.esito == Mossa::Esito::affare) {
            const std::string da = a.chi->nome;
            if (partita_.compra(a, offerta_, cambio > 0 ? permuta_ : -1) != Conto::fatto) return avvisa("L'AFFARE È SALTATO", true);
            visita_ = tratta_ = false, ospite_.reset(), stanza_ = Stanza::piazzale, angolo_ = 90;
            prendi_auto(), partita_.salva();
            return avvisa(da + ": «" + grande_scritto(m.dice.substr(0, m.dice.find('.') + 1)) + "»", false);
        }
    }
    dice_ = m.dice, nota_ = m.nota, nota_buona_ = m.colpo, parla_da_ = tempo_, offerta_ = std::min(offerta_, q.chiede);
    voce_tratta_ = std::min(voce_tratta_, static_cast<int>(ancora_da_dire().size()) + 1);
    if (m.esito == Mossa::Esito::basta) partita_.conta("trattative_rotte"), apri_usato(ANNUNCI), avvisa(a.chi->nome + ": «" + grande_scritto(m.dice) + "»", true);
    partita_.salva();
}

std::vector<int> Garage::ancora_da_dire() const {
    std::vector<int> v;
    const auto t = partita_.trattative.find(annunci_[static_cast<std::size_t>(annuncio_)].chiave);
    if (t != partita_.trattative.end())
        for (const int i : t->second.segnati) if (std::find(t->second.sul_tavolo.begin(), t->second.sul_tavolo.end(), i) == t->second.sul_tavolo.end()) v.push_back(i);
    return v;
}

// ---------------------------------------------------------------- disegno

void Garage::disegna_usato(Tela& t) {
    if (visita_) return disegna_visita(t);
    if (foglio_ == ANNUNCI) disegna_giornale(t);
    else if (foglio_ == MIE_AUTO) disegna_mie(t);
    else disegna_ferramenta(t);
    int x = 18;
    for (int i = 0; i < FOGLI; ++i) {
        const int largo = piccolo_.misura(FOGLI_NOMI[i]) + 44;
        linguetta(t, x, largo, FOGLI_NOMI[i], i == foglio_, 0);
        zona({x, 383, largo, 17}, [this, i] { if (i != foglio_) apri_usato(i); });
        x += largo + 4;
    }
}

void Garage::linguetta(Tela& t, int x, int largo, const std::string& nome, bool questa, std::uint8_t segno) const {
    t.rettangolo_pieno(x - 4, 383, largo + 8, QUADRO - 383, tinta::INCHIOSTRO);
    t.rettangolo_pieno(x, 384, largo, QUADRO - 384, questa ? tinta::BOTTIGLIA : tinta::NOTTE);
    t.linea_orizzontale(x + 2, x + largo - 3, 383, questa ? tinta::TURCHESE : tinta::FUMO), t.linea_verticale(x, 385, QUADRO - 1, questa ? tinta::TURCHESE : tinta::FUMO), t.linea_verticale(x + largo - 1, 385, QUADRO - 1, questa ? tinta::TURCHESE : tinta::FUMO);
    if (questa) t.rettangolo_pieno(x + 1, QUADRO, largo - 2, 2, tinta::BOTTIGLIA);
    piccolo_.disegna(t, x + largo / 2, 389, nome, questa ? tinta::AVORIO : tinta::GRIGIO, Allinea::centro);
    if (segno) t.rettangolo_pieno(x + largo - 11, 390, 5, 5, segno);
}

void Garage::volto(Tela& t, const std::string& chi, const std::string& umore, int x, int y) {
    if (!volti_.ha(chi + "_fondo")) return;     // una mod può aggiungere un venditore senza ritratto
    Posa_sprite p;
    p.x = static_cast<float>(x + 84), p.y = static_cast<float>(y + 166);   // l'ancora è in basso al centro
    t.rettangolo_pieno(x - 4, y - 4, 176, 174, tinta::INCHIOSTRO), t.cornice(x - 4, y - 4, 176, 174, tinta::SABBIA), t.cornice(x - 2, y - 2, 172, 170, tinta::FUMO);
    const std::string u = umore == "serio" && std::fmod(tempo_, 3.7) < 0.14 ? "chiusi" : umore;
    volti_.incolla(t, volti_.trova(chi + "_fondo"), 1, p, tinte_uguali(), ombra_), volti_.incolla(t, volti_.trova(chi + "_" + u), 1, p, tinte_uguali(), ombra_);
}

void Garage::disegna_giornale(Tela& t) {
    fascia(t, "ANNUNCI"), sfondo(t, luogo("giornale"));
    const int oggi = partita_.giorno, uscita = primo_giorno(edizione(oggi));
    t.rettangolo_pieno(584, SCENA + 55, 114, 15, NERO_STAMPA);
    piccolo_.disegna(t, 694, SCENA + 59, std::string(nome_giorno(uscita)) + ", GIORNO " + std::to_string(uscita), tinta::AVORIO, Allinea::destra);   // sulla fascia nera, accanto al titolo
    for (int i = 0; i < static_cast<int>(annunci_.size()) && i < 3 * RIGHE; ++i) {
        const Annuncio& a = annunci_[static_cast<std::size_t>(i)];
        const auto q = partita_.trattative.find(a.chiave);
        const auto stato = q == partita_.trattative.end() ? Trattativa::Stato::aperta : q->second.stato;
        const Rettangolo r{40 + i / RIGHE * COLONNA, SCENA + 74 + i % RIGHE * PASSO_RIGA, COLONNA - 10, PASSO_RIGA - 3};
        int y = r.y + 3;
        const int fine = piccolo_.disegna(t, r.x + 4, y, grande_scritto(a.auto_.tipo->modello.nome), NERO_STAMPA);
        piccolo_.disegna(t, r.x + 5, y, grande_scritto(a.auto_.tipo->modello.nome), NERO_STAMPA);   // battuto due volte: è il neretto
        if (a.esce == uscita && fine < r.x + r.w - 40) piccolo_.disegna(t, r.x + r.w - 4, y, "NUOVO", ROSSO_MATITA, Allinea::destra);
        y += 11;
        for (const std::string& s : a_capo(piccolo_, a.testo, r.w - 8)) { if (y > r.y + r.h - 18) break; piccolo_.disegna(t, r.x + 4, y, s, GRIGIO_STAMPA), y += 9; }
        const int chiede = q == partita_.trattative.end() ? chiesto_oggi(a, oggi) : std::min(q->second.chiede, chiesto_oggi(a, oggi));
        piccolo_.disegna(t, r.x + r.w - 4, r.y + r.h - 9, soldi(chiede), NERO_STAMPA, Allinea::destra), piccolo_.disegna(t, r.x + r.w - 5, r.y + r.h - 9, soldi(chiede), NERO_STAMPA, Allinea::destra);
        piccolo_.disegna(t, r.x + 4, r.y + r.h - 9, stato == Trattativa::Stato::comprata ? "TUA" : stato == Trattativa::Stato::rotta ? "NON TI VUOLE VEDERE" : q != partita_.trattative.end() ? "GIÀ VISTA" : "", ROSSO_MATITA);
        if (stato != Trattativa::Stato::aperta) t.linea(r.x + 2, r.y + r.h - 12, r.x + r.w - 6, r.y + 4, ROSSO_MATITA), t.linea(r.x + 2, r.y + r.h - 11, r.x + r.w - 6, r.y + 5, ROSSO_MATITA);
        if (i == annuncio_) {                   // cerchiato con la matita rossa, a mano: due giri che non combaciano
            for (int giro = 0; giro < 2; ++giro) {
                int xa = 0, ya = 0;
                for (int k = 0; k <= 96; ++k) {
                    const double w = 2 * PI * k / 96, sq = 1.0 / std::pow(std::pow(std::abs(std::cos(w)), 6) + std::pow(std::abs(std::sin(w)), 6), 1.0 / 6);
                    const int xb = r.x + r.w / 2 - 1 + I(std::cos(w) * sq * (r.w / 2 + 1 - giro) + 1.4 * std::sin(3 * w + giro * 2)), yb = r.y + r.h / 2 - 1 + I(std::sin(w) * sq * (r.h / 2 + 1 - giro) + 1.2 * std::sin(2 * w + giro));
                    if (k) t.linea(xa, ya, xb, yb, ROSSO_MATITA);
                    xa = xb, ya = yb;
                }
            }
        }
        zona(r, [this, i] { if (annuncio_ == i) premi(Tasto::conferma); else annuncio_ = i; });
    }
    if (annunci_.empty()) return aiuto(t, "OGGI NESSUN ANNUNCIO   {indietro} PIAZZALE");
    const Annuncio& a = annunci_[static_cast<std::size_t>(annuncio_)];
    const Usato& u = Usato::di(a.auto_.tipo->id);
    volto(t, a.chi->id, "serio", 752, SCENA + 84);
    const int dopo = doppio_.disegna(t, 34, 412, grande_scritto(a.auto_.tipo->modello.nome), tinta::AVORIO);
    piccolo_.disegna(t, dopo + 16, 418, "VENDE " + a.chi->nome, tinta::SABBIA);
    doppio_.disegna(t, W - 34, 412, soldi(chiesto_oggi(a, oggi)), tinta::SABBIA, Allinea::destra);
    int y = 436;
    for (const std::string& s : a_capo(doppio_, "«" + a.testo + "»", W - 68)) doppio_.disegna(t, 34, y, s, tinta::GRIGIO), y += 18;
    y = std::max(y + 4, 490);
    piccolo_.disegna(t, 34, y, "DI SOLITO, DI SERIE: DA " + soldi(u.fascia[0]) + " A " + soldi(u.fascia[1]) + ", SECONDO COM'È MESSA", tinta::SABBIA);
    const int resta = a.scade - oggi;
    piccolo_.disegna(t, W - 34, y, resta == 0 ? "ULTIMO GIORNO" : resta == 1 ? "ANCORA FINO A DOMANI" : "ANCORA " + std::to_string(resta) + " GIORNI", resta <= 1 ? tinta::ARANCIO : tinta::GRIGIO, Allinea::destra);
    aiuto(t, "{sinistra}{destra}{su}{giu} SCEGLI   {conferma} VAI A VEDERLA   {gira_sinistra}{gira_destra} LE TUE AUTO, IL FERRAMENTA   {indietro} PIAZZALE");
}

void Garage::disegna_mie(Tela& t) {
    const Esemplare& e = auto_();
    fascia(t, "LE TUE AUTO"), sfondo(t, piazzale_, &buio_);
    foglio_rosa(t, 18, SCENA + 6, e, "TU", tinte_, false, e.record);
    // la storia, come un quaderno accanto al libretto
    const int x = 372, w = W - 18 - x;
    t.rettangolo_pieno(x, SCENA + 10, w, 322, tinta::INCHIOSTRO), t.cornice(x, SCENA + 10, w, 322, tinta::FUMO);
    // in fondo, com'è messa: un ricambio per riga, con la barra di quello che gli resta
    const auto& ricambi = e.tipo->catalogo.ricambi;
    const int file = (static_cast<int>(ricambi.size()) + 1) / 2, fondo = SCENA + 326 - 15 * file;
    t.linea_orizzontale(x + 14, x + w - 15, fondo - 8, tinta::FUMO);
    for (int i = 0; i < static_cast<int>(ricambi.size()); ++i) {
        const double resta = 1 - e.montati.usura[static_cast<std::size_t>(i)];
        const int cx = x + 14 + i / file * (w / 2 - 4), cy = fondo + i % file * 15, lunga = 84;
        piccolo_.disegna(t, cx, cy, ricambi[static_cast<std::size_t>(i)].nome, tinta::GRIGIO);
        t.cornice(cx + 170, cy, lunga + 2, 8, tinta::FUMO), t.rettangolo_pieno(cx + 171, cy + 1, I(lunga * resta), 6, resta < 0.3 ? tinta::ROSSO : resta < 0.55 ? tinta::ARANCIO : tinta::TURCHESE);
        for (int k = 12; k < I(lunga * resta); k += 12) t.linea_verticale(cx + 171 + k, cy + 1, cy + 6, tinta::INCHIOSTRO);
    }
    const int limite = fondo - 18;
    int y = SCENA + 22;
    doppio_.disegna(t, x + 14, y, "DA DOVE VIENE", tinta::TURCHESE), y += 24;
    const auto righe = [&](const std::string& s, std::uint8_t c, int rientro = 0) { for (const std::string& r : a_capo(piccolo_, s, w - 28 - rientro)) { if (y < limite) piccolo_.disegna(t, x + 14 + rientro, y, r, c); y += 11; } };
    if (e.storia.empty()) righe("Con te da sempre: è sua la prima pagina del quaderno.", tinta::GRIGIO);
    const std::size_t quante = e.storia.size(), da = quante > 9 ? quante - 9 : 0;   // le ultime, se sono tante
    for (std::size_t i = da; i < quante; ++i) {
        const Passaggio& p = e.storia[i];
        if (p.giorno > 0 && y < limite) piccolo_.disegna(t, x + 14, y, "GIORNO " + std::to_string(p.giorno), tinta::SABBIA);
        righe(p.testo, p.giorno > 0 ? tinta::AVORIO : tinta::GRIGIO, p.giorno > 0 ? 72 : 0), y += 3;
    }
    y += 6;
    if (e.guasti_noti()) {
        if (y < limite - 10) doppio_.disegna(t, x + 14, y, "DIFETTI CHE CONOSCI", tinta::ARANCIO);
        y += 22;
        for (const Guasto& g : e.guasti) if (const Difetto* d = g.noto ? Usato::di(e.tipo->id).trova(g.id) : nullptr) righe(d->nome + ", " + soldi(d->costo) + ". " + d->testo, tinta::SABBIA), y += 3;
    } else righe("Difetti che conosci: nessuno. Non vuol dire che non ce ne siano: in officina, una revisione li trova tutti.", tinta::GRIGIO);

    // che cosa farne
    const Vendita& v = partita_.rimessa[static_cast<std::size_t>(mia_)].vendita;
    const int vale = valore(e);
    const std::string n = std::to_string(mia_ + 1) + " DI " + std::to_string(partita_.rimessa.size());
    struct Riga { std::string nome, cosa; std::uint8_t tono; bool gira; };
    const Riga r[] = {{"AUTO", grande_scritto(e.tipo->modello.nome) + "   " + n, tinta::AVORIO, true}, {"CHIEDI", soldi(chiedo_) + (chiedo_ > vale * 1.25 ? "   TANTO" : chiedo_ < vale * 0.85 ? "   POCO" : ""), chiedo_ > vale * 1.25 ? tinta::ARANCIO : tinta::AVORIO, true},
        {"DIFETTI", e.guasti_noti() == 0 ? "NESSUNO DA DICHIARARE" : dichiaro_ ? "LI DICI" : "STAI ZITTO, E SPERI", dichiaro_ || !e.guasti_noti() ? tinta::AVORIO : tinta::ARANCIO, true},
        {"ANNUNCIO", v.chiede > 0 ? "SUL GIORNALE A " + soldi(v.chiede) + ": TOGLILO" : "METTILO SUL GIORNALE, " + soldi(economia().inserzione), v.chiede > 0 ? tinta::TURCHESE : tinta::AVORIO, false},
        {"OFFERTA", v.chi.empty() ? (v.chiede > 0 ? "ANCORA NESSUNA" : "PRIMA CI VUOLE L'ANNUNCIO") : soldi(v.offerta) + " DA " + v.chi, v.chi.empty() ? tinta::GRIGIO : tinta::VERDE, false},
        {"AL LOTTO", "SUBITO, A " + soldi(I(vale * economia().al_lotto)), tinta::AVORIO, false}};
    for (int i = 0; i < 6; ++i) {
        const Rettangolo q{18 + i % 2 * 464, 408 + i / 2 * 32, 460, 28};
        const bool qui = i == voce_mia_;
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, qui ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(q.x, q.y, q.w, q.h, qui ? tinta::TURCHESE : tinta::FUMO);
        piccolo_.disegna(t, q.x + 10, q.y + 11, r[i].nome, qui ? tinta::AVORIO : tinta::GRIGIO);
        const bool ci_sta = doppio_.misura(r[i].cosa) < q.w - 92;
        (ci_sta ? doppio_ : piccolo_).disegna(t, q.x + 74, q.y + (ci_sta ? 7 : 11), r[i].cosa, r[i].tono);
        if (r[i].gira && qui) for (int k = 0; k < 5; ++k) t.linea_verticale(q.x + q.w - 26 + k, q.y + 14 - k, q.y + 14 + k, tinta::SABBIA), t.linea_verticale(q.x + q.w - 10 - k, q.y + 14 - k, q.y + 14 + k, tinta::SABBIA);
        zona(q, [this, i] { if (voce_mia_ == i) premi(i < 3 ? Tasto::destra : Tasto::conferma); else voce_mia_ = i; });
    }
    piccolo_.disegna(t, 18, 507, (e.pagata > 0 ? "L'HAI PAGATA " + soldi(e.pagata) + "   " : std::string{}) + "VALE CIRCA " + soldi(vale) + "   CONTACHILOMETRI " + migliaia(e.km) + " KM", tinta::SABBIA);
    const char* fama = partita_.fama >= 2 ? "SI DICE CHE SEI UNA PERSONA ONESTA" : partita_.fama <= -2 ? "SI DICE CHE DA TE NON SI COMPRA" : partita_.fama < 0 ? "QUALCUNO BRONTOLA SUL TUO CONTO" : "";
    piccolo_.disegna(t, W - 18, 507, fama, partita_.fama > 0 ? tinta::VERDE : tinta::ARANCIO, Allinea::destra);
    aiuto(t, "{su}{giu} VOCE   {sinistra}{destra} CAMBIA   {conferma} FATTO   {gira_sinistra}{gira_destra} GIORNALE, FERRAMENTA   {indietro} PIAZZALE");
}

void Garage::disegna_ferramenta(Tela& t) {
    fascia(t, "IL FERRAMENTA"), sfondo(t, interno_, &buio_);
    for (int i = 0; i < static_cast<int>(ATTREZZI.size()); ++i) {
        const Attrezzo& a = ATTREZZI[static_cast<std::size_t>(i)];
        const Rettangolo q{90 + i * 270, SCENA + 60, 240, 220};
        const bool qui = i == attrezzo_, ce = partita_.ha(a.id);
        t.rettangolo_pieno(q.x, q.y, q.w, q.h, qui ? tinta::BOTTIGLIA : tinta::INCHIOSTRO), t.cornice(q.x, q.y, q.w, q.h, qui ? tinta::TURCHESE : tinta::FUMO);
        Posa_sprite p;
        p.x = static_cast<float>(q.x + q.w / 2), p.y = static_cast<float>(q.y + 62), p.scala = 1;
        icona(t, std::string("icona_") + a.id, p);
        doppio_.misura(a.nome) < q.w - 10 ? doppio_.disegna(t, q.x + q.w / 2, q.y + 118, a.nome, tinta::AVORIO, Allinea::centro) : piccolo_.disegna(t, q.x + q.w / 2, q.y + 122, a.nome, tinta::AVORIO, Allinea::centro);
        int y = q.y + 144;
        for (const std::string& s : a_capo(piccolo_, a.testo, q.w - 24)) piccolo_.disegna(t, q.x + 12, y, s, tinta::GRIGIO), y += 11;
        doppio_.disegna(t, q.x + q.w / 2, q.y + q.h - 24, ce ? "NELLA CASSETTA" : soldi(a.prezzo), ce ? tinta::TURCHESE : a.prezzo > partita_.cassa ? tinta::ROSSO : tinta::SABBIA, Allinea::centro);
        zona(q, [this, i] { if (attrezzo_ == i) premi(Tasto::conferma); else attrezzo_ = i; });
    }
    int y = 420;
    for (const std::string& s : a_capo(doppio_, "Certi segni a occhio nudo non si vedono. Con l'attrezzo giusto, quando si va a guardare un'auto, compaiono sul taccuino insieme agli altri.", W - 68)) doppio_.disegna(t, 34, y, s, tinta::GRIGIO), y += 18;
    aiuto(t, "{sinistra}{destra} SCEGLI   {conferma} COMPRA   {gira_sinistra}{gira_destra} GIORNALE, LE TUE AUTO   {indietro} PIAZZALE");
}

void Garage::disegna_visita(Tela& t) {
    const Annuncio& a = annunci_[static_cast<std::size_t>(annuncio_)];
    const Esemplare& e = auto_();
    const Trattativa& q = partita_.tratta(a);
    const Immagine& dove = luogo(a.chi->luogo);
    fascia(t, grande_scritto(e.tipo->modello.nome));
    const bool parla = tempo_ - parla_da_ < 0.045 * static_cast<double>(dice_.size());
    if (!tratta_ && zona_ == static_cast<int>(Zona::dentro)) posto_di_guida(t, dove);
    else if (!tratta_ && zona_ == static_cast<int>(Zona::cofano)) {
        sfondo(t, dove, &buio_), motore(t, 14, SCENA + 34);
        incolla_auto(t, 640, SCENA + 322, 1, 142, 0, e.montati);
    } else {
        sfondo(t, dove);
        const bool in_moto = !tratta_ && zona_ == static_cast<int>(Zona::prova);
        const int su = !tratta_ && zona_ == static_cast<int>(Zona::sotto) ? 34 : 0, trema = in_moto ? static_cast<int>(caso(static_cast<std::uint32_t>(tempo_ * 22)) % 3 == 0) : 0;
        const float gradi = in_moto ? 50.0f : su ? 90.0f : angolo_;
        if (su) for (const int cx : {436 - 112, 436 + 104}) {   // i cavalletti: piedi larghi, colonna con i denti, sella sotto il longherone
            constexpr int CIMA = SCENA + 276, PIEDI = SCENA + 345;
            for (int y = CIMA + 22; y <= PIEDI; ++y) {
                const int largo = 5 + (y - CIMA - 22) * 5 / 12;
                for (const int lato : {-1, 1}) for (int k = 0; k < 5; ++k) t.pixel(cx + lato * largo - 2 + k, y, static_cast<std::uint8_t>(LUCI * 16 + (k == 0 ? 6 : k == 4 ? 1 : lato < 0 ? 4 : 3)));
                if (y == CIMA + 40 || y == CIMA + 41) t.linea_orizzontale(cx - largo, cx + largo, y, LUCI * 16 + 2);
            }
            for (int y = CIMA; y < CIMA + 42; ++y) for (int k = -3; k <= 3; ++k) if (k < 3 || y % 4 < 2) t.pixel(cx + k, y, static_cast<std::uint8_t>(ASFALTO * 16 + (k == -3 ? 13 : k > 1 ? 4 : 9)));
            t.rettangolo_pieno(cx - 9, CIMA - 3, 19, 5, ASFALTO * 16 + 8), t.linea_orizzontale(cx - 9, cx + 9, CIMA - 3, ASFALTO * 16 + 13);
            for (const int lato : {-1, 1}) t.rettangolo_pieno(cx + lato * 30 - 6, PIEDI, 13, 3, LUCI * 16 + 1);
        }
        incolla_auto(t, 436, a_terra(SCENA + 322, 0, gradi) - trema, 0, gradi, su, e.montati);
        const Vignetta& sagoma = sprite_->scegli(false, gradi, scala_sprite::misura(0)).vista->scocca;
        const int coda = 436 + sagoma.w - sagoma.ax - 74;
        if (in_moto) for (std::uint32_t i = 0; i < 60; ++i) {   // il fumo dello scarico: sbuffi che salgono e si allargano
            const double vita = std::fmod(tempo_ * 0.7 + static_cast<double>(caso(i) % 1000) / 1000, 1.0), largo = 3 + 11 * vita;
            const int cx = coda + I(64 * vita) + static_cast<int>(caso(i * 31) % 13) - 6, cy = SCENA + 328 - I(52 * vita * vita) + static_cast<int>(caso(i * 57) % 7) - 3;
            for (int y = -I(largo); y <= I(largo); ++y) for (int x = -I(largo); x <= I(largo); ++x)
                if (x * x + y * y < largo * largo && (cx + x + cy + y) % 2 == 0 && caso(static_cast<std::uint32_t>((cx + x) * 91 + (cy + y) * 7 + static_cast<int>(tempo_ * 9))) % 100 < static_cast<std::uint32_t>(95 * (1 - vita)) && cy + y > SCENA && cy + y < QUADRO && cx + x >= 0) t.pixel(cx + x, cy + y, static_cast<std::uint8_t>(ASFALTO * 16 + 11 + (x + y < 0 ? 2 : 0)));
        }
        if (!su && !in_moto) zona({200, SCENA + 180, 236, 150}, [this] { premi(Tasto::gira_a_sinistra); }), zona({436, SCENA + 180, 236, 150}, [this] { premi(Tasto::gira_a_destra); });
    }
    // chi vende, e quello che dice
    volto(t, a.chi->id, parla ? "parla" : q.pazienza <= 1 ? "storto" : nota_buona_ && tratta_ ? "storto" : "serio", 772, SCENA + 14);
    t.rettangolo_pieno(768, SCENA + 182, 176, 17, tinta::INCHIOSTRO), t.cornice(768, SCENA + 182, 176, 17, tinta::SABBIA);
    piccolo_.disegna(t, 856, SCENA + 187, piccolo_.misura(a.chi->nome) < 168 ? a.chi->nome : a.chi->nome.substr(0, a.chi->nome.find(',')), tinta::AVORIO, Allinea::centro);
    const auto battuta = a_capo(doppio_, dice_, 400);
    const Rettangolo f{330, SCENA + 14, 424, 16 + 18 * static_cast<int>(battuta.size())};
    t.rettangolo_pieno(f.x + 2, f.y, f.w - 4, f.h, tinta::AVORIO), t.rettangolo_pieno(f.x, f.y + 2, f.w, f.h - 4, tinta::AVORIO);
    for (int k = 0; k < 9; ++k) t.linea_verticale(f.x + f.w + k, f.y + 12 + k / 2, f.y + 24 - k, tinta::AVORIO);   // la punta verso chi parla
    for (int i = 0; i < static_cast<int>(battuta.size()); ++i) doppio_.disegna(t, f.x + 12, f.y + 9 + 18 * i, battuta[static_cast<std::size_t>(i)], tinta::INCHIOSTRO);
    if (!nota_.empty()) {
        const auto r = a_capo(piccolo_, nota_, 400);
        const int h = 10 + 12 * static_cast<int>(r.size()), y = f.y + f.h + 8;
        t.rettangolo_pieno(f.x, y, f.w, h, tinta::INCHIOSTRO), t.cornice(f.x, y, f.w, h, nota_buona_ ? tinta::TURCHESE : tinta::FUMO);
        for (int i = 0; i < static_cast<int>(r.size()); ++i) piccolo_.disegna(t, f.x + 12, y + 7 + 12 * i, r[static_cast<std::size_t>(i)], nota_buona_ ? tinta::TURCHESE : tinta::SABBIA);
    }
    tratta_ ? quadro_tratta(t, a, q) : quadro_visita(t, a, q);
}

void Garage::quadro_visita(Tela& t, const Annuncio& a, const Trattativa& q) {
    int x = 18;
    for (int i = 0; i < LINGUE; ++i) {
        const std::string nome = i < ZONE ? ZONE_NOMI[i] : i == AMICO ? "CHIAMA DORA" : "PARLA DEL PREZZO";
        int suoi = 0;
        for (const int s : q.segnati) suoi += static_cast<int>(a.segni[static_cast<std::size_t>(s)].zona) == i;
        const int largo = piccolo_.misura(nome) + 40;
        linguetta(t, x, largo, nome, i == zona_, i >= ZONE ? 0 : suoi ? tinta::ARANCIO : q.viste >> i & 1 ? tinta::FUMO : tinta::TURCHESE);   // da guardare, guardata, con qualcosa annotato
        zona({x, 383, largo, 17}, [this, i] { if (i == zona_) premi(Tasto::conferma); else premi_usato_zona(i); });
        x += largo + 4;
    }
    const Esemplare& e = auto_();
    if (zona_ >= ZONE) {
        const bool amico = zona_ == AMICO;
        const std::string s = amico ? (q.amico == -1 ? "Dora Ramirez ripara auto da quando arrivava al parafango. Per " + soldi(economia().amico) + " viene a vedere, e ti indica una cosa che non va, se c'è e se non l'hai già annotata." : "Dora ha già guardato. Ha detto quello che aveva da dire, e adesso si sta pulendo le mani.")
                                    : "Chiede " + soldi(q.chiede) + ". Sul taccuino hai annotato " + (q.segnati.size() == 1 ? std::string("un segno") : std::to_string(q.segnati.size()) + " segni") + ". Quelli giusti fanno scendere il prezzo; quelli sbagliati fanno perdere la pazienza a chi vende.";
        int y = 418;
        for (const std::string& r : a_capo(doppio_, s, W - 68)) doppio_.disegna(t, 34, y, r, tinta::SABBIA), y += 18;
        return aiuto(t, amico ? "{sinistra}{destra} DOVE GUARDARE   {conferma} FALLA VENIRE   {indietro} IL GIORNALE" : "{sinistra}{destra} DOVE GUARDARE   {conferma} SIEDITI A TRATTARE   {indietro} IL GIORNALE");
    }
    const auto v = segni_in(zona_);
    int y = 412;
    for (int i = 0; i < static_cast<int>(v.size()); ++i) {
        const int k = v[static_cast<std::size_t>(i)];
        const bool qui = i == segno_, segnato = std::find(q.segnati.begin(), q.segnati.end(), k) != q.segnati.end();
        const Rettangolo r{18, y - 4, 740, 19};
        if (qui) t.rettangolo_pieno(r.x, r.y, r.w, r.h, tinta::BOTTIGLIA), t.cornice(r.x, r.y, r.w, r.h, tinta::TURCHESE);
        t.cornice(r.x + 6, y, 11, 11, segnato ? tinta::ARANCIO : tinta::GRIGIO);
        if (segnato) t.linea(r.x + 8, y + 5, r.x + 11, y + 9, tinta::ARANCIO), t.linea(r.x + 9, y + 5, r.x + 12, y + 9, tinta::ARANCIO), t.linea(r.x + 11, y + 9, r.x + 18, y - 2, tinta::ARANCIO), t.linea(r.x + 12, y + 9, r.x + 19, y - 2, tinta::ARANCIO);
        piccolo_.disegna(t, r.x + 26, y + 2, a.segni[static_cast<std::size_t>(k)].testo, segnato ? tinta::SABBIA : qui ? tinta::AVORIO : tinta::GRIGIO);
        zona(r, [this, i] { if (segno_ == i) premi(Tasto::conferma); else segno_ = i; });
        y += 21;
    }
    // quello che si legge e basta, senza doverlo interpretare
    const Catalogo& c = e.tipo->catalogo;
    std::vector<std::pair<std::string, std::string>> fatti;
    const auto usura = [&](const char* misura) {
        for (std::size_t i = 0; i < c.ricambi.size(); ++i) if (c.ricambi[i].misura == misura && fatti.size() < 5) { const double u = e.montati.usura[i]; fatti.push_back({c.ricambi[i].nome, stato(u)}); }
    };
    switch (static_cast<Zona>(zona_)) {
        case Zona::fuori: fatti = {{"COLORE", grande_scritto(e.colore)}, {"AMMACCATURE", e.danneggiata() ? "QUALCUNA" : "NESSUNA"}}, usura("gomme"); break;
        case Zona::cofano: fatti = {{"MOTORE", grande_scritto(e.scheda(e.montati).motore.sigla)}}, usura("giri"); break;
        case Zona::sotto: fatti = {{"PEZZI SPECIALI", e.modifiche() ? std::to_string(e.modifiche()) : "NESSUNO"}}, usura("freni"); break;
        case Zona::dentro: fatti = {{"CONTACHILOMETRI", migliaia(e.km)}, {"BENZINA", numero(e.benzina) + " L"}}; break;
        case Zona::prova: fatti = {{"CAMBIO", e.scheda(e.montati).trasmissione.tipo == TipoCambio::automatico ? "AUTOMATICO" : std::to_string(e.scheda(e.montati).trasmissione.rapporti.size()) + " MARCE"}}, usura("frizione"); break;
        default: break;
    }
    t.linea_verticale(766, 410, 512, tinta::FUMO);
    y = 412;
    for (const auto& [nome, come] : fatti) {
        piccolo_.disegna(t, 776, y, nome, tinta::GRIGIO);
        for (const std::string& riga : a_capo(piccolo_, come, 178)) piccolo_.disegna(t, 776, y += 10, riga, come == "ALLA FINE" ? tinta::ARANCIO : tinta::AVORIO);
        y += 14;
    }
    aiuto(t, "{sinistra}{destra} DOVE GUARDARE   {su}{giu} SEGNO   {conferma} ANNOTALO SUL TACCUINO   {gira_sinistra}{gira_destra} GIRALE INTORNO   {indietro} IL GIORNALE");
}

void Garage::quadro_tratta(Tela& t, const Annuncio& a, const Trattativa& q) {
    const auto v = ancora_da_dire();
    const int n = static_cast<int>(v.size()), qui = std::min(voce_tratta_, n + 1), visibili = 5, da = std::clamp(qui - visibili + 1, 0, std::max(0, n - visibili));
    piccolo_.disegna(t, 24, 408, n ? "SUL TACCUINO: QUALE METTI SUL TAVOLO?" : "SUL TACCUINO NON C'È PIÙ NIENTE DA DIRE", tinta::TURCHESE);
    for (int i = da; i < std::min(n, da + visibili); ++i) {
        const Rettangolo r{18, 420 + (i - da) * 19, 560, 18};
        if (i == qui) t.rettangolo_pieno(r.x, r.y, r.w, r.h, tinta::BOTTIGLIA), t.cornice(r.x, r.y, r.w, r.h, tinta::TURCHESE);
        std::string s = a.segni[static_cast<std::size_t>(v[static_cast<std::size_t>(i)])].testo;
        if (piccolo_.misura(s) > r.w - 16) s = a_capo(piccolo_, s, r.w - 28).front() + "…";
        piccolo_.disegna(t, r.x + 8, r.y + 6, s, i == qui ? tinta::AVORIO : tinta::GRIGIO);
        zona(r, [this, i] { if (voce_tratta_ == i) premi(Tasto::conferma); else voce_tratta_ = i; });
    }
    const int x = 590, w = W - 18 - x;
    piccolo_.disegna(t, x + 6, 412, "CHIEDE", tinta::GRIGIO), grande_.disegna(t, x + w - 6, 404, soldi(q.chiede), tinta::SABBIA, Allinea::destra);
    for (int i = 0; i < q.pazienza; ++i) t.rettangolo_pieno(x + 6 + i * 9, 424, 6, 6, q.pazienza <= 1 ? tinta::ROSSO : q.pazienza == 2 ? tinta::ARANCIO : tinta::TURCHESE);   // la pazienza che gli resta
    const int cambio = credito();
    const std::string mia = permuta_ < 0 ? "NESSUNA" : grande_scritto(partita_.rimessa[static_cast<std::size_t>(permuta_)].tipo->modello.nome);
    const std::pair<const char*, std::string> righe[] = {{"OFFRI", soldi(offerta_)}, {"DAI IN CAMBIO", permuta_ < 0 ? mia : mia + (cambio ? "  " + soldi(cambio) : "  NON LA VUOLE")}};
    for (int i = 0; i < 2; ++i) {
        const Rettangolo r{x, 440 + i * 32, w, 28};
        const bool questa = qui == n + i;
        t.rettangolo_pieno(r.x, r.y, r.w, r.h, questa ? tinta::BOTTIGLIA : tinta::NOTTE), t.cornice(r.x, r.y, r.w, r.h, questa ? tinta::TURCHESE : tinta::FUMO);
        piccolo_.disegna(t, r.x + 8, r.y + 11, righe[i].first, questa ? tinta::AVORIO : tinta::GRIGIO);
        const bool ci_sta = doppio_.misura(righe[i].second) < r.w - 120;
        (ci_sta ? doppio_ : piccolo_).disegna(t, r.x + r.w - 24, r.y + (ci_sta ? 7 : 11), righe[i].second, i == 1 && permuta_ >= 0 && !cambio ? tinta::ARANCIO : tinta::AVORIO, Allinea::destra);
        if (questa) for (int k = 0; k < 5; ++k) t.linea_verticale(r.x + r.w - 8 - k, r.y + 14 - k, r.y + 14 + k, tinta::SABBIA);
        zona(r, [this, n, i] { if (voce_tratta_ == n + i) premi(Tasto::conferma); else voce_tratta_ = n + i; });
    }
    const int contanti = std::max(0, offerta_ - cambio);
    piccolo_.disegna(t, x + w - 6, 506, "IN CONTANTI " + soldi(contanti) + "   IN TASCA " + soldi(partita_.cassa), contanti > partita_.cassa ? tinta::ROSSO : tinta::GRIGIO, Allinea::destra);
    aiuto(t, "{su}{giu} VOCE   {sinistra}{destra} CIFRA   {conferma} DILLO   {indietro} TORNA A GUARDARLA");
}

}  // namespace octane
