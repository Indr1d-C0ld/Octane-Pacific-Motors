#include "nucleo/veicolo.hpp"

#include <algorithm>
#include <cmath>

#include "lamiera.hpp"

namespace octane {

namespace {
double segno(double x) { return x > 0.0 ? 1.0 : x < 0.0 ? -1.0 : 0.0; }
bool davanti(int i) { return i == AS || i == AD; }
bool sinistra(int i) { return i == AS || i == PS; }

// Gomme inclinate dai semiassi oscillanti. Gradi C, da tele incrociate
constexpr double SPINTA_CAMPANATURA = 0.20;   // un radiante di inclinazione spinge come questo di deriva
constexpr double PERDITA_CAMPANATURA = 0.70;  // aderenza persa per radiante, quando la gomma è coricata dalla parte sbagliata

// Una ricaduta forte finisce i tamponi e schiaccia le gomme fino al cerchio: lì toccano anche i longheroni. Gradi C
constexpr double SCHIACCIATO = 0.035;         // m oltre la fine della corsa: più in là tampone e gomma non restituiscono tutto
constexpr double RESA_TAMPONE = 0.45;
constexpr double GOMMA_A_TERRA = 0.09;        // m oltre la fine della corsa
constexpr double LUCE = 0.24;                 // m sotto i paraurti, ad auto ferma
constexpr double DURO = 6.0e5;                // N/m per angolo
constexpr double BOTTA_CHE_STORCE = 25.0e3;   // N su una ruota davanti
constexpr double SOBBALZO = 0.03;             // s: sotto, le ruote hanno solo saltellato
constexpr double RITORNO = 0.15;              // la parte che torna indietro: il resto piega e raschia
constexpr double RIBALTATA = 32.0 * PI / 180.0;   // il modello non sa capottare: beccheggio e rollio si fermano qui
}  // namespace

Veicolo::Veicolo(Scheda scheda, double carico) : s_(std::move(scheda)), motore_(s_.motore), liquidi_(s_.liquidi, motore_) {
    const DatiTelaio& t = s_.telaio;
    massa_ = t.massa + carico;
    // Le persone siedono circa a metà passo
    const double sull_ant = (t.massa * t.ripartizione + carico * 0.5) / massa_;
    b_ = t.passo * sull_ant;
    a_ = t.passo - b_;
    sagoma_ = Sagoma(t, a_);
    // Semiassi oscillanti: la spinta di lato risale lungo la retta dalla gomma al giunto, che sta all'altezza del mozzo
    if (s_.post.semiasse > 0.0) s_.post.centro_rollio = s_.gomme.raggio / s_.post.semiasse * t.carreggiata_post / 2.0;
    const double non_sospesa = 4.0 * s_.gomme.massa_ruota + (s_.post.rigido ? 70.0 : 35.0) + (s_.ant.rigido ? 45.0 : 25.0);
    massa_cassa_ = massa_ - non_sospesa;
    for (int i = 0; i < 4; ++i) appesa_[i] = s_.gomme.massa_ruota + (davanti(i) ? (s_.ant.rigido ? 45.0 : 25.0) : (s_.post.rigido ? 70.0 : 35.0)) / 2.0;
    const double scala = massa_ / t.massa;
    // Stime dalle misure esterne, per un'auto a motore anteriore: raggi d'inerzia proporzionali agli ingombri
    jz_ = (t.inerzia_imbardata > 0.0 ? t.inerzia_imbardata : t.massa * t.passo * t.lunghezza * 0.23) * scala;
    jy_ = (t.inerzia_beccheggio > 0.0 ? t.inerzia_beccheggio : t.massa * t.passo * t.lunghezza * 0.20) * scala;
    jx_ = (t.inerzia_rollio > 0.0 ? t.inerzia_rollio : t.massa * t.larghezza * t.larghezza * 0.125) * scala;
    arco_ant_ = s_.ant.molla * s_.gomme.rigidezza / (s_.ant.molla + s_.gomme.rigidezza);
    arco_post_ = s_.post.molla * s_.gomme.rigidezza / (s_.post.molla + s_.gomme.rigidezza);
    inerzia_ruota_ = s_.gomme.massa_ruota * s_.gomme.raggio * s_.gomme.raggio * 0.70 + 0.12;   // con tamburo e semiasse
    for (int i = 0; i < 4; ++i) statico_[i] = massa_ * GRAVITA * (davanti(i) ? b_ : a_) / t.passo / 2.0;
    if (s_.trasmissione.tipo == TipoCambio::automatico)
        convertitore_.emplace(s_.trasmissione.omega_stallo, motore_.coppia_piena(s_.trasmissione.omega_stallo), s_.trasmissione.moltiplicazione);
    st_.liquidi = liquidi_.a_regime();
    st_.omega_motore = s_.motore.omega_minimo;
    for (int i = 0; i < 4; ++i) st_.ruote[i].carico = statico_[i];
}

void Veicolo::danni(const std::array<double, SPIGOLI>& ammaccatura, const std::array<double, 2>& storta) {
    StatoUrto nuovo;   // a parte: gli argomenti possono essere quelli di questa stessa auto
    for (int i = 0; i < SPIGOLI; ++i)
        if (ammaccatura[i] > 0.0) nuovo.ammaccatura[i] = std::min(ammaccatura[i], limite(i));
    for (int i = 0; i < 2; ++i)
        if (std::isfinite(storta[i])) nuovo.storta[i] = std::clamp(storta[i], -STORTA_MASSIMA, STORTA_MASSIMA);
    st_.urto = nuovo;
}

double Veicolo::rifornisci(double litri) {
    const double entrano = std::clamp(litri, 0.0, std::max(0.0, s_.liquidi.serbatoio - st_.liquidi.benzina));
    st_.liquidi.benzina += entrano;
    return entrano;
}

double Veicolo::rabbocca(double litri) {
    const double entrano = std::clamp(litri, 0.0, std::max(0.0, s_.liquidi.miscela - st_.liquidi.miscela));
    st_.liquidi.miscela += entrano;
    return entrano;
}

void Veicolo::raffredda(double ambiente) {
    const double benzina = st_.liquidi.benzina, miscela = st_.liquidi.miscela;
    st_.liquidi = liquidi_.a_freddo(ambiente);
    st_.liquidi.benzina = benzina;
    st_.liquidi.miscela = miscela;
    st_.acceso = false;
    st_.omega_motore = 0.0;
    st_.sovrapressione = 0.0;
}

double Veicolo::giri() const { return st_.omega_motore * 60.0 / (2.0 * PI); }
double Veicolo::velocita() const { return std::hypot(st_.u, st_.v); }

double Veicolo::rapporto(int marcia) const {
    const DatiTrasmissione& t = s_.trasmissione;
    if (marcia == 0) return 0.0;
    const double r = marcia < 0 ? -t.retromarcia * t.ponte : t.rapporti[std::min<std::size_t>(marcia, t.rapporti.size()) - 1] * t.ponte;
    return st_.ridotte ? r * t.ridotte : r;
}

bool Veicolo::motrice(int i) const {
    switch (s_.trasmissione.trazione) {
        case Trazione::posteriore: return !davanti(i);
        case Trazione::anteriore: return davanti(i);
        default: return !davanti(i) || st_.integrale;
    }
}

double Veicolo::omega_motrici() const {
    double ant = 0.5 * (st_.ruote[AS].omega + st_.ruote[AD].omega), post = 0.5 * (st_.ruote[PS].omega + st_.ruote[PD].omega);
    if (!motrice(AS)) return post;
    return motrice(PS) ? 0.5 * (ant + post) : ant;
}

void Veicolo::lancia(double velocita, int marcia) {
    st_.u = velocita;
    st_.v = st_.r = 0.0;
    st_.marcia = marcia;
    st_.cambiata = 0.0;
    posata_ = false;
    for (StatoRuota& r : st_.ruote) {
        r.omega = velocita / s_.gomme.raggio;
        r.gomma.scorrimento = r.gomma.deriva = 0.0;
    }
    st_.omega_motore = std::max(s_.motore.omega_minimo, velocita / s_.gomme.raggio * std::abs(rapporto(marcia)));
}

void Veicolo::freni(const std::array<double, 4>& gradi) {
    for (std::size_t i = 0; i < 4; ++i)
        if (std::isfinite(gradi[i])) st_.ruote[i].freno = std::clamp(gradi[i], -40.0, 900.0);
}

void Veicolo::passo(const Comandi& c, const Fondo& f, std::span<const Barriera> barriere) {
    const DatiTrasmissione& t = s_.trasmissione;
    const int marcia = std::clamp(c.marcia, -1, static_cast<int>(t.rapporti.size()));
    if (t.trazione == Trazione::integrale) {   // il riduttore si innesta solo quasi da fermi, e solo con le quattro ruote motrici
        st_.integrale = c.integrale || c.ridotte;
        if (std::abs(st_.u) < 1.5) st_.ridotte = c.ridotte && t.ridotte > 1.0;
        if (st_.ridotte) st_.integrale = true;
    }
    if (marcia != st_.marcia) {
        st_.rapporto_da = rapporto(st_.marcia);
        st_.marcia = marcia;
        st_.cambiata = t.tempo_cambiata;
    }
    if (c.avviamento && !st_.acceso && st_.liquidi.benzina > 0.0) {
        st_.acceso = true;
        st_.omega_motore = std::max(st_.omega_motore, s_.motore.omega_minimo);
    }
    const double consumati = st_.carburante;
    if (!posata_) quota_prec_ = f.quota;
    for (int i = 0; i < SOTTOPASSI; ++i) sottopasso(c, f, barriere, PASSO / SOTTOPASSI);
    quota_prec_ = f.quota;
    liquidi_.avanza(st_.liquidi, {st_.omega_motore, st_.carburante - consumati, st_.u, f.ambiente, st_.sovrapressione}, motore_, PASSO);
    if (st_.liquidi.benzina <= 0.0) st_.acceso = false;
    st_.tempo += PASSO;
    st_.cambiata = std::max(0.0, st_.cambiata - PASSO);
}

// Il turbo vive dei gas di scarico: più aria passa, più in fretta prende giri. Il compressore a cinghia non aspetta niente
void Veicolo::soffia(double farfalla, double h) {
    const DatiMotore& m = s_.motore;
    const double carico = motore_.riempimento(st_.omega_motore, farfalla), regime = motore_.sovrapressione(st_.omega_motore);
    if (m.soffio == Soffio::centrifugo) {
        st_.sovrapressione = regime * carico;
        return;
    }
    double meta = st_.acceso ? regime * carico * carico : 0.0;
    if (s_.liquidi.miscela > 0.0 && st_.liquidi.miscela <= 0.0) meta = std::min(meta, SOFFIO_A_SECCO);   // la valvola di sicurezza strozza
    const double flusso = std::clamp(st_.omega_motore / m.omega_coppia, 0.25, 1.5);
    const double ritardo = meta > st_.sovrapressione ? m.ritardo_soffio / flusso : 0.4 * m.ritardo_soffio;
    st_.sovrapressione += (meta - st_.sovrapressione) * std::min(1.0, h / ritardo);
}

// Fa avanzare il motore e restituisce la coppia all'uscita del cambio, prima del ponte.
// resistente: coppia che frena ciascuna ruota (contatto, rotolamento e freni)
double Veicolo::coppia_motrice(const Comandi& c, const std::array<double, 4>& resistente, double h) {
    const DatiTrasmissione& t = s_.trasmissione;
    const DatiMotore& m = s_.motore;
    double& wm = st_.omega_motore;
    // Il regolatore del minimo apre quanto serve
    const double minimo = st_.acceso ? std::clamp((m.omega_minimo - wm) / m.omega_minimo * 1.6 + 0.10, 0.0, 0.35) : 0.0;
    st_.farfalla += (std::max(c.gas, 0.0) - st_.farfalla) * std::min(1.0, h / m.ritardo_gas);
    double soffio = 1.0;
    if (m.soffio != Soffio::nessuno) {
        soffia(std::max(st_.farfalla, minimo), h);
        // Il compressore a gas parzializzato soffia meno, ma questo lo dice già la farfalla
        if (m.soffio == Soffio::turbo) soffio = resa_soffio();
    }
    const double te = st_.acceso ? motore_.coppia(wm, std::max(st_.farfalla, minimo), soffio) : -motore_.attrito(wm);
    st_.carburante += h * (st_.acceso ? motore_.consumo(wm, te) : 0.0);

    const bool ant = motrice(AS), post = motrice(PS);
    const double wr = omega_motrici(), quante = ant && post ? 4.0 : 2.0;
    const double frena = (ant ? resistente[AS] + resistente[AD] : 0.0) + (post ? resistente[PS] + resistente[PD] : 0.0);
    double uscita = 0.0, ingresso = 0.0;   // coppia al ponte e sul motore
    if (convertitore_) {
        double tot = rapporto(st_.marcia);
        if (st_.cambiata > 0.0 && st_.rapporto_da * tot > 0.0) {   // le frizioni interne passano dall'una all'altra
            const double q = 1.0 - st_.cambiata / t.tempo_cambiata, dolce = q * q * (3.0 - 2.0 * q);
            tot = st_.rapporto_da + (tot - st_.rapporto_da) * dolce;
        }
        if (tot != 0.0) {
            const double wt = wr * tot, iw = quante * inerzia_ruota_;
            const ConvertitoreIstante k = convertitore_->passo(wm, std::max(0.0, wt), te / m.inerzia, -tot * frena / iw,
                                                               1.0 / m.inerzia, tot * tot * t.rendimento / iw, h);
            ingresso = k.coppia_pompa;
            uscita = k.coppia_turbina * tot;
        }
    } else {
        const double tot = rapporto(st_.marcia);
        const double chiusa = (st_.cambiata > 0.0 || tot == 0.0) ? 0.0 : std::clamp(1.0 - c.frizione, 0.0, 1.0);
        if (chiusa > 0.0) {
            const double iw = quante * inerzia_ruota_;
            const double massima = t.coppia_frizione * chiusa;
            const double tc = coppia_vincolo(wm, wr * tot, te / m.inerzia, -tot * frena / iw,
                                             1.0 / m.inerzia + tot * tot * t.rendimento / iw, h, massima);
            ingresso = tc;
            uscita = tc * tot;
        }
    }
    wm = std::max(0.0, wm + h * (te - ingresso) / m.inerzia);
    if (st_.acceso && wm < 0.45 * m.omega_minimo) st_.acceso = false;
    st_.coppia_albero = uscita / t.ponte;
    albero_post_ = ant ? 0.0 : st_.coppia_albero;   // con le quattro ruote motrici lo dice poi il riduttore
    // Il rendimento toglie in tiro e in rilascio
    return uscita >= 0.0 ? uscita * t.rendimento : uscita / t.rendimento;
}

void Veicolo::colpisci(const ForzaUrto& f, double h) {
    st_.ax += f.fx / massa_;
    st_.ay += f.fy / massa_;
    st_.u += h * f.fx / massa_;
    st_.v += h * f.fy / massa_;
    st_.r += h * f.mz / jz_;
    st_.vrollio += h * f.mx / jx_;
    st_.vbeccheggio += h * f.my / jy_;
}

void Veicolo::batti_sotto(int i, double botta) {
    const auto gradi = [](double n) { return 0.5 * std::clamp(n / BOTTA_CHE_STORCE - 1.0, 0.0, 4.0); };
    double& prima = botta_prec_[i];
    if (botta > prima) {   // come negli urti: il danno cresce con il colpo, e i bracci piegati aprono le ruote
        double& a = st_.urto.storta[i];
        a = std::clamp(a + (sinistra(i) ? 1.0 : -1.0) * (gradi(botta) - gradi(prima)) * PI / 180.0, -STORTA_MASSIMA, STORTA_MASSIMA);
        prima = botta;
    } else if (botta <= 0.0) prima = 0.0;
}

void Veicolo::segna_volo(double h) {
    StatoVolo& w = st_.volo;
    double carico = 0.0;
    for (const StatoRuota& r : st_.ruote) carico += r.carico;
    if (carico > 0.0) {
        if (w.aria >= SOBBALZO) {   // la prima ruota che tocca
            ++w.voli;
            w.durata = w.aria;
            w.metri = st_.percorso - stacco_percorso_;
            w.altezza = cima_ - stacco_z_;
            w.ricaduta = std::max(0.0, -st_.vz);
            w.picco_g = 0.0;
        }
        w.aria = 0.0;
        if (w.voli > 0) w.picco_g = std::max(w.picco_g, carico / (massa_ * GRAVITA));
        return;
    }
    if (w.aria <= 0.0) {
        stacco_z_ = cima_ = st_.z;
        stacco_percorso_ = st_.percorso;
    }
    w.aria += h;
    cima_ = std::max(cima_, st_.z);
}

void Veicolo::sottopasso(const Comandi& c, const Fondo& f, std::span<const Barriera> barriere, double h) {
    const DatiTelaio& t = s_.telaio;
    const DatiGomme& g = s_.gomme;
    const double cosp = std::cos(f.pendenza);

    // Sterzo: il volante non gira più svelto di due giri al secondo
    const double lento = 2.0 * 2.0 * PI / s_.sterzo.rapporto * h;
    const double meta = std::clamp(c.sterzo, -s_.sterzo.angolo_massimo, s_.sterzo.angolo_massimo);
    st_.sterzo += std::clamp(meta - st_.sterzo, -lento, lento);

    // La strada che cambia pendenza accelera in verticale e gira: gli assi dell'auto le vanno dietro, la massa no
    const double solleva = st_.u * st_.u * f.curvatura, giro = st_.u * f.curvatura;   // m/s² e rad/s, negativi su un dosso
    if (posata_) st_.vbeccheggio += giro - giro_strada_;
    giro_strada_ = giro;
    posata_ = true;

    // Carichi verticali: molle, smorzatori, barre e trasferimenti che passano dai bracci
    std::array<double, 4> px{a_, a_, -b_, -b_}, py{t.carreggiata_ant / 2, -t.carreggiata_ant / 2, t.carreggiata_post / 2, -t.carreggiata_post / 2};
    std::array<double, 4> comp{}, spinta{}, appoggio{};      // appoggio: quel che la molla, con l'ammortizzatore, lascia premere a terra
    for (int i = 0; i < 4; ++i) comp[i] = f.quota[i] - (st_.z - px[i] * st_.beccheggio + py[i] * st_.rollio);
    double fx_tot = 0.0, sotto = 0.0;
    std::array<double, 2> fy_asse{};
    for (int i = 0; i < 4; ++i) {
        const double d = davanti(i) ? st_.sterzo : 0.0;
        fx_tot += st_.ruote[i].fx * std::cos(d) - st_.ruote[i].fy * std::sin(d);
        fy_asse[davanti(i) ? 0 : 1] += st_.ruote[i].fy * std::cos(d) + st_.ruote[i].fx * std::sin(d);
    }
    for (int i = 0; i < 4; ++i) {
        const DatiAsse& as = davanti(i) ? s_.ant : s_.post;
        const double k = davanti(i) ? arco_ant_ : arco_post_;
        const double vel = (comp[i] - compressione_prec_[i]) / h;
        const int altra = sinistra(i) ? i + 1 : i - 1;
        double forza = k * comp[i] + as.barra * (comp[i] - comp[altra]);
        const double oltre = std::abs(comp[i]) - as.corsa;
        double tampone = oltre > 0.0 ? segno(comp[i]) * oltre * std::min(k * 8.0, g.rigidezza) : 0.0;   // poi la gomma
        if (vel < 0.0 && comp[i] > as.corsa + SCHIACCIATO) tampone -= (1.0 - RESA_TAMPONE) * (oltre - SCHIACCIATO) * std::min(k * 8.0, g.rigidezza);
        // La quota cambia una volta per passo e l'ammortizzatore ne sente il gradino; per sapere se la ruota si stacca conta la velocità vera
        const double sale = (f.quota[i] - quota_prec_[i]) / PASSO - (st_.vz - px[i] * st_.vbeccheggio + py[i] * st_.vrollio);
        const double a_terra = comp[i] - as.corsa - GOMMA_A_TERRA;
        const double botta = a_terra > 0.0 ? DURO * a_terra * (vel > 0.0 ? 1.0 : RITORNO) : 0.0;
        sotto += botta;
        if (davanti(i)) batti_sotto(i, botta);
        appoggio[i] = forza + tampone + std::min(0.0, sale) * as.smorz_estensione;
        forza += vel * (vel > 0.0 ? as.smorz_compressione : as.smorz_estensione);
        if (oltre > 0.0) forza += tampone + botta;
        spinta[i] = forza;
        st_.ruote[i].compressione = comp[i];
    }
    compressione_prec_ = comp;
    st_.volo.sotto = sotto;
    const double h_asse = (s_.ant.centro_rollio * b_ + s_.post.centro_rollio * a_) / t.passo;
    // Le balestre dietro reggono la coda solo se la spinta passa di lì
    const double spinge = !motrice(PS) ? 0.0 : motrice(AS) ? 0.5 * s_.post.antiaffondamento : s_.post.antiaffondamento;
    const double rigido_long = fx_tot >= 0.0 ? spinge : s_.ant.antiaffondamento;
    const double trasf_x = rigido_long * fx_tot * t.baricentro / t.passo;
    // Su un ponte rigido la coppia dell'albero preme la ruota sinistra e solleva la destra
    const double torsione = s_.post.rigido ? albero_post_ / t.carreggiata_post : 0.0;
    // Semiassi oscillanti: ogni ruota spinge la cassa lungo il suo semiasse. In curva quella esterna, che lavora di più, la solleva;
    // la cassa sale, il semiasse punta in giù e la ruota si corica dalla parte sbagliata
    std::array<double, 2> alza{}, corica{};   // N sulla cassa; rad verso sinistra, ruote dietro
    if (s_.post.semiasse > 0.0)
        for (const int i : {PS, PD}) {
            const double lato = sinistra(i) ? 1.0 : -1.0, giunto = py[i] - lato * s_.post.semiasse;
            const double sale = st_.z - px[i] * st_.beccheggio + giunto * st_.rollio - f.quota[i];
            alza[i - PS] = -lato * (g.raggio + sale) / s_.post.semiasse * st_.ruote[i].fy;
            corica[i - PS] = lato * (s_.post.campanatura + sale / s_.post.semiasse);
        }
    const double q = 0.5 * f.densita_aria * st_.u * std::abs(st_.u);
    std::array<double, 4> carico{};
    double massa_mossa = massa_cassa_;
    for (int i = 0; i < 4; ++i) {
        const double lato = sinistra(i) ? 1.0 : -1.0;
        const double trasf_y = davanti(i) ? fy_asse[0] * s_.ant.centro_rollio / t.carreggiata_ant
                                          : fy_asse[1] * s_.post.centro_rollio / t.carreggiata_post - torsione;
        const double di_lato = !davanti(i) && s_.post.semiasse > 0.0 ? alza[i - PS] : -lato * trasf_y;
        const double fermo = statico_[i] * cosp + appesa_[i] * solleva, trasf = (davanti(i) ? -0.5 : 0.5) * trasf_x;
        carico[i] = std::max(0.0, fermo + spinta[i] + di_lato + trasf);
        if (fermo + appoggio[i] + di_lato + trasf <= 0.0) {   // la strada non tira: la ruota si stacca e resta appesa alla cassa, che la porta con sé
            spinta[i] = -(fermo + di_lato + trasf);
            carico[i] = 0.0;
            massa_mossa += appesa_[i];
            st_.ruote[i].compressione = std::max(comp[i], -(davanti(i) ? s_.ant : s_.post).corsa);
        }
        st_.ruote[i].carico = carico[i];
    }
    segna_volo(h);

    // Gomme
    std::array<double, 4> resistente{}, freno{}, rotola{};
    double fx = 0.0, fy = 0.0, mz = 0.0;
    const double gradino = std::clamp(st_.u * 4.0, -1.0, 1.0);
    for (int i = 0; i < 4; ++i) {
        StatoRuota& r = st_.ruote[i];
        double d = 0.0;
        if (davanti(i) && std::abs(st_.sterzo) > 1e-6) {   // Ackermann: la ruota interna gira di più
            const double raggio = t.passo / std::tan(st_.sterzo);
            d = std::atan(t.passo / (raggio - py[i]));
        }
        // Cinematica e gomme dei bracci: rollio e spinta laterale girano un poco le ruote
        d += davanti(i) ? -s_.ant.sterzata_rollio * st_.rollio - s_.ant.cedevolezza * fy_asse[0]
                        : s_.post.sterzata_rollio * st_.rollio + s_.post.cedevolezza * fy_asse[1];
        if (davanti(i)) d += st_.urto.storta[i];
        const double cd = std::cos(d), sd = std::sin(d);
        const double vx = st_.u - st_.r * py[i], vy = st_.v + st_.r * px[i];
        const double lx = vx * cd + vy * sd, ly = -vx * sd + vy * cd;
        double ly_gomma = ly, fondo = f.aderenza[i];
        if (!davanti(i) && s_.post.semiasse > 0.0) {   // una gomma coricata tira da quella parte, e se la curva è dall'altra tiene meno
            const double cor = corica[i - PS], verso = std::clamp(r.fy / (0.2 * statico_[i]), -1.0, 1.0);
            ly_gomma -= SPINTA_CAMPANATURA * std::abs(lx) * cor;
            fondo *= 1.0 - PERDITA_CAMPANATURA * std::clamp(-cor * verso, 0.0, 0.6);
        }
        const ForzaGomma fg = avanza_gomma(r.gomma, g, r.omega, lx, ly_gomma, carico[i], fondo, h);
        r.fx = fg.fx;
        r.fy = fg.fy;
        r.impegno = fg.impegno;
        const double bx = fg.fx * cd - fg.fy * sd, by = fg.fx * sd + fg.fy * cd;
        fx += bx;
        fy += by;
        mz += px[i] * by - py[i] * bx;
        // Il rotolamento cresce con la velocità, soprattutto sulle tele incrociate
        rotola[i] = g.rotolamento * (1.0 + st_.u * st_.u / 5000.0) * carico[i] * g.raggio * gradino;
        const DatiFreni& fr = s_.freni;
        const double quota = davanti(i) ? fr.ripartizione : 1.0 - fr.ripartizione;
        freno[i] = std::clamp(c.freno, 0.0, 1.0) * fr.decelerazione * massa_ * GRAVITA * quota / 2.0 * g.raggio *
                   resa_freno(davanti(i) ? fr.ant : fr.post, r.freno);
        if (!davanti(i)) freno[i] += std::clamp(c.freno_a_mano, 0.0, 1.0) * 0.30 * massa_ * GRAVITA / 2.0 * g.raggio;
        resistente[i] = fg.fx * g.raggio + rotola[i] + freno[i] * segno(r.omega);
    }

    // Trasmissione e ruote
    const double ponte = coppia_motrice(c, resistente, h);
    std::array<double, 4> spinta_ruota{};
    const auto differenziale = [&](int s, int d, double coppia) {
        const DatiTrasmissione& tr = s_.trasmissione;
        const double massima = tr.autobloccante ? tr.precarico + tr.rampa * std::abs(coppia) : 15.0 + 0.04 * std::abs(coppia);
        const double blocco = coppia_vincolo(st_.ruote[s].omega, st_.ruote[d].omega, -resistente[s] / inerzia_ruota_,
                                             -resistente[d] / inerzia_ruota_, 2.0 / inerzia_ruota_, h, massima);
        spinta_ruota[s] = coppia / 2.0 - blocco;
        spinta_ruota[d] = coppia / 2.0 + blocco;
    };
    if (motrice(AS) && motrice(PS)) {
        // Nel riduttore i due alberi sono imbullonati insieme: gli assi girano uguali per forza, e la coppia va a chi trova presa
        const double iw = 2.0 * inerzia_ruota_;
        const double passa = coppia_vincolo(0.5 * (st_.ruote[AS].omega + st_.ruote[AD].omega), 0.5 * (st_.ruote[PS].omega + st_.ruote[PD].omega),
                                            -(resistente[AS] + resistente[AD]) / iw, -(resistente[PS] + resistente[PD]) / iw, 2.0 / iw, h, 1e6);
        differenziale(AS, AD, ponte / 2.0 - passa);
        differenziale(PS, PD, ponte / 2.0 + passa);
        albero_post_ = (ponte / 2.0 + passa) / s_.trasmissione.ponte;
    } else if (motrice(AS)) differenziale(AS, AD, ponte);
    else differenziale(PS, PD, ponte);
    for (int i = 0; i < 4; ++i) {
        StatoRuota& r = st_.ruote[i];
        const double libera = r.omega + h * (spinta_ruota[i] - r.fx * g.raggio - rotola[i]) / inerzia_ruota_;
        const double ferma = h * freno[i] / inerzia_ruota_;
        r.omega = std::abs(libera) <= ferma ? 0.0 : libera - segno(libera) * ferma;
        r.freno = scalda_freno(davanti(i) ? s_.freni.ant : s_.freni.post, r.freno, freno[i] * std::abs(r.omega),
                               davanti(i) ? s_.freni.massa_ant : s_.freni.massa_post, std::abs(st_.u), f.ambiente, h);
    }

    // Corpo nel piano
    const double fy_gomme = fy;
    const ForzaUrto botta = avanza_urto(st_.urto, sagoma_, barriere, st_.x, st_.y, st_.imbardata, st_.u, st_.v, st_.r, t.baricentro, massa_, h);
    fx += botta.fx;
    fy += botta.fy;
    mz += botta.mz;
    fx -= q * s_.aero.cx * s_.aero.area + massa_ * GRAVITA * std::sin(f.pendenza);
    fy -= massa_ * GRAVITA * std::sin(f.inclinazione);
    const double vento = 0.5 * f.densita_aria * st_.v * std::abs(st_.v) * t.lunghezza * t.altezza * 0.8;
    fy -= vento;
    const double u0 = st_.u, v0 = st_.v;
    st_.ax = fx / massa_;
    st_.ay = fy / massa_;
    st_.u += h * (st_.ax + st_.r * v0);
    st_.v += h * (st_.ay - st_.r * u0);
    st_.r += h * mz / jz_;
    st_.imbardata += h * st_.r;
    st_.x += h * (st_.u * std::cos(st_.imbardata) - st_.v * std::sin(st_.imbardata));
    st_.y += h * (st_.u * std::sin(st_.imbardata) + st_.v * std::cos(st_.imbardata));
    st_.percorso += h * st_.u;

    // Cassa sulle molle
    const double port_ant = q * s_.aero.area * s_.aero.cz_ant, port_post = q * s_.aero.area * s_.aero.cz_post;
    double somma = port_ant + port_post, my = -px[AS] * port_ant - px[PS] * port_post, mx = 0.0;
    for (int i = 0; i < 4; ++i) {
        const double cassa = spinta[i] - (statico_[i] / GRAVITA - appesa_[i]) * solleva;   // con la sua parte di cassa, che non segue la strada
        somma += cassa;
        mx += py[i] * cassa;
        my -= px[i] * cassa;
    }
    const double pesa = st_.volo.aria > 0.0 ? 0.0 : GRAVITA + solleva;   // in volo niente la tiene, e niente la rovescia
    for (const int i : {AS, PS}) {   // muso o coda sull'asfalto, quando l'auto ricade di punta
        const double lungo = sagoma_.x[davanti(i) ? MUSO_S : CODA_S];
        const double entra = 0.5 * (f.quota[i] + f.quota[i + 1]) - st_.z + lungo * st_.beccheggio - LUCE;
        if (entra <= 0.0) continue;
        const double n = 2.0 * DURO * entra * (lungo * st_.vbeccheggio > st_.vz ? 1.0 : RITORNO);
        st_.volo.sotto += n;
        somma += n;
        my -= lungo * n;
    }
    mx += fy_gomme * (t.baricentro - h_asse) + massa_cassa_ * pesa * (t.baricentro - h_asse) * st_.rollio;
    if (s_.post.rigido) mx += albero_post_;
    if (s_.post.semiasse > 0.0) {
        for (const int i : {PS, PD}) {
            somma += alza[i - PS];
            mx += py[i] * alza[i - PS];
            my -= px[i] * alza[i - PS];
        }
        mx += fy_asse[1] * s_.post.centro_rollio;   // la parte ad assetto fermo è già nel braccio di h_asse
    }
    mx += botta.mx;
    my -= fx_tot * t.baricentro * (1.0 - rigido_long);
    my += botta.my;
    st_.vz += h * somma / massa_mossa;
    st_.vrollio += h * mx / jx_;
    st_.vbeccheggio += h * my / jy_;
    st_.z += h * st_.vz;
    st_.rollio += h * st_.vrollio;
    st_.beccheggio += h * st_.vbeccheggio;
    const auto ferma = [](double& angolo, double& gira) {
        if (std::abs(angolo) <= RIBALTATA) return;
        angolo = segno(angolo) * RIBALTATA;
        gira = 0.0;
    };
    ferma(st_.beccheggio, st_.vbeccheggio);
    ferma(st_.rollio, st_.vrollio);
}

}  // namespace octane
