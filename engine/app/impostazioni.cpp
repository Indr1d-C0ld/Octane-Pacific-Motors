#include "impostazioni.hpp"

#include "toml.hpp"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <stdexcept>

#include "cartelle.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
using P = PaginaImpostazioni;
const std::vector<const char*> SINO{"NO", "SÌ"};
}  // namespace

const char* nome_pagina(P p) {
    static constexpr const char* NOMI[] = {"VIDEO", "AUDIO", "COMANDI", "GIOCO", "INTERFACCIA"};
    return NOMI[static_cast<std::size_t>(p)];
}

const std::vector<Voce_impostazione>& voci_impostazioni() {
    static const std::vector<Voce_impostazione> R{
        // ---- video
        {V::schermo_intero, P::video, "SCHERMO", "schermo_intero", "SCHERMO INTERO", "Il gioco occupa tutto lo schermo, senza bordi né barre. Si cambia anche giocando, con il suo tasto.", 0, 1, 1, 0, "", SINO},
        {V::schermo, P::video, "SCHERMO", "schermo", "SU QUALE SCHERMO", "Su quale schermo sta il gioco, se ce n'è più d'uno.", 0, 7, 1, 0, "", {"PRINCIPALE", "SECONDO", "TERZO", "QUARTO", "QUINTO", "SESTO", "SETTIMO", "OTTAVO"}},
        {V::finestra, P::video, "SCHERMO", "finestra", "MISURA DELLA FINESTRA", "Quanto è grande quando il gioco non è a schermo intero. Automatica: la più grande a multipli interi che ci sta. Si può sempre tirare per un angolo.", 0, 4, 1, 0, "", {"AUTOMATICA", "960 X 540", "1440 X 810", "1920 X 1080", "INGRANDITA"}},
        {V::riempimento, P::video, "SCHERMO", "riempimento", "RIEMPIMENTO", "In proporzione: l'immagine riempie quanto può restando larga 16 e alta 9. Stirata: riempie tutto, anche a costo di deformarsi. A multipli interi: ogni pixel è grande uguale agli altri, con una cornice nera attorno.", 0, 2, 1, 0, "", {"IN PROPORZIONE", "STIRATA", "A MULTIPLI INTERI"}},
        {V::pixel, P::video, "SCHERMO", "pixel", "PIXEL", "Puliti: bordi netti e tutti uguali a qualunque misura. Netti: nessuna sfumatura, ma fuori dai multipli interi qualche riga viene più grossa. Morbidi: tutto sfumato, come su un vecchio televisore.", 0, 2, 1, 0, "", {"PULITI", "NETTI", "MORBIDI"}},
        {V::righe, P::video, "SCHERMO", "righe", "RIGHE DEL MONITOR", "Le righe scure fra una riga e l'altra di un monitor a tubo. Servono almeno due pixel dello schermo per ogni pixel del gioco: in una finestra più piccola non si vedono.", 0, 2, 1, 0, "", {"NO", "LEGGERE", "MARCATE"}},
        {V::vsync, P::video, "FLUIDITÀ", "sincronia", "SINCRONIA VERTICALE", "I quadri aspettano lo schermo: niente strappi nell'immagine. Senza, i comandi rispondono un soffio prima.", 0, 1, 1, 1, "", SINO},
        {V::limite, P::video, "FLUIDITÀ", "limite_quadri", "QUADRI AL SECONDO", "Un limite tiene il computer più fresco e silenzioso. La fisica fa sempre gli stessi passi, quanti che siano i quadri.", 0, 5, 1, 0, "", {"SENZA LIMITE", "30", "60", "75", "120", "144"}},
        {V::fumo, P::video, "FLUIDITÀ", "fumo", "FUMO DELLE GOMME", "Quante nuvole lasciano le ruote che slittano. Meno fumo: si vede meglio la strada e il computer lavora meno.", 0, 3, 1, 2, "", {"NIENTE", "POCO", "NORMALE", "TANTO"}},
        {V::luminosita, P::video, "COLORI", "luminosita", "LUMINOSITÀ", "Quanto è chiara l'immagine. Aiuta sul Passo Alto, di notte, con uno schermo scuro.", 50, 150, 5, 100, "%", {}},
        {V::contrasto, P::video, "COLORI", "contrasto", "CONTRASTO", "La distanza fra i chiari e gli scuri.", 50, 150, 5, 100, "%", {}},
        {V::saturazione, P::video, "COLORI", "saturazione", "SATURAZIONE", "Quanto sono accesi i colori. A zero il gioco è in bianco e nero, come la televisione di quegli anni.", 0, 200, 5, 100, "%", {}},
        {V::gamma, P::video, "COLORI", "gamma", "GAMMA", "Schiarisce o scurisce i toni di mezzo, lasciando fermi il bianco e il nero.", 50, 200, 5, 100, "%", {}},
        {V::occhi, P::video, "COLORI", "occhi", "COLORI PIÙ DISTINGUIBILI", "Per chi confonde certi colori: sposta le differenze dove si vedono. Aiuta con le spie, il contagiri e le luci dell'albero.", 0, 3, 1, 0, "", {"NO", "ROSSO DEBOLE", "VERDE DEBOLE", "BLU DEBOLE"}},
        // ---- audio
        {V::suono, P::audio, "TUTTO", "suono", "SUONO", "Acceso o spento. Si cambia anche giocando, con il suo tasto.", 0, 1, 1, 1, "", SINO},
        {V::generale, P::audio, "TUTTO", "generale", "VOLUME GENERALE", "Tutti i suoni insieme. Cambiando una voce di questa pagina si sente un assaggio del suo suono.", 0, 100, 5, 100, "%", {}},
        {V::motore, P::audio, "LA TUA AUTO", "motore", "MOTORE E SCARICO", "Gli scoppi, il tubo di scarico, la distribuzione. Dice quando cambiare marcia senza guardare il contagiri.", 0, 150, 5, 100, "%", {}},
        {V::soffio, P::audio, "LA TUA AUTO", "soffio", "ASPIRAZIONE E COMPRESSORE", "L'aria che entra, il fischio del compressore, il sibilo del turbo, l'ululato della ventola delle auto raffreddate ad aria.", 0, 150, 5, 100, "%", {}},
        {V::gomme, P::audio, "LA TUA AUTO", "gomme", "GOMME", "Lo stridio quando si è al limite, di tutte e due le auto. Dice quanta presa resta: conviene sentirlo bene.", 0, 150, 5, 100, "%", {}},
        {V::vento, P::audio, "LA TUA AUTO", "vento", "VENTO", "L'aria contro la carrozzeria, sempre più forte con la velocità, e quella che soffia in cresta al Passo Alto.", 0, 150, 5, 100, "%", {}},
        {V::urti, P::audio, "LA TUA AUTO", "urti", "URTI", "Il tonfo e la lamiera che si piega.", 0, 150, 5, 100, "%", {}},
        {V::rivale, P::audio, "ATTORNO", "rivale", "L'ALTRA AUTO", "Il motore di chi corre contro: dice dov'è anche quando non si vede.", 0, 150, 5, 100, "%", {}},
        {V::folla, P::audio, "ATTORNO", "folla", "PUBBLICO", "La gente sulle tribune del Drag.", 0, 150, 5, 100, "%", {}},
        {V::mare, P::audio, "ATTORNO", "mare", "MARE", "Le onde sotto il piazzale del garage.", 0, 150, 5, 100, "%", {}},
        {V::campanello, P::audio, "ATTORNO", "campanello", "CAMPANELLO", "Le quattro note del juke-box quando si raggiunge un obiettivo.", 0, 150, 5, 100, "%", {}},
        {V::stereo, P::audio, "USCITA", "stereo", "STEREO", "L'altra auto si sente dalla sua parte. Senza, tutto esce uguale da destra e da sinistra: per chi sente da un orecchio solo, o ha un altoparlante solo.", 0, 1, 1, 1, "", SINO},
        {V::sfondo, P::audio, "USCITA", "in_secondo_piano", "ANCHE IN SECONDO PIANO", "Il suono continua quando si passa a un'altra finestra.", 0, 1, 1, 0, "", SINO},
        // ---- comandi
        {V::pad, P::comandi, "LE SCHERMATE DEI COMANDI", "", "IL PAD", "Il pad disegnato che si muove con quello vero: quattordici profili pronti, taratura delle leve, insegnamento di pad e volanti sconosciuti, esportazione.", 0, 0, 1, 0, "", {}, true},
        {V::chi_fa_cosa, P::comandi, "LE SCHERMATE DEI COMANDI", "", "CHI FA COSA", "Ogni azione del gioco con i suoi due tasti e i suoi due comandi del pad. Si cambiano tutti.", 0, 0, 1, 0, "", {}, true},
        {V::leve, P::comandi, "LE SCHERMATE DEI COMANDI", "", "REGOLAZIONI", "Sterzo, zone morte, curve dei pedali, vibrazione motore per motore, prontezza della tastiera.", 0, 0, 1, 0, "", {}, true},
        {V::vibrazione, P::comandi, "PER TUTTI I PAD", "vibrazione", "VIBRAZIONE", "Spegne la vibrazione di ogni pad in un colpo solo. Quanto forte vibra ciascuno si sceglie nelle REGOLAZIONI.", 0, 1, 1, 1, "", SINO},
        {V::pausa_pad, P::comandi, "PER TUTTI I PAD", "pausa_se_si_stacca", "PAUSA SE IL PAD SI STACCA", "Se il pad si scollega o finisce la batteria mentre si guida, il gioco si ferma.", 0, 1, 1, 1, "", SINO},
        // ---- gioco
        {V::velocita, P::gioco, "RITMO", "velocita", "VELOCITÀ DI GIOCO", "Quanto corre il tempo. La fisica è sempre la stessa, passo per passo: cambia solo quanto se ne ha per pensare. Sotto il 100% soldi, vittorie e chilometri valgono, ma tempi e primati si segnano a parte. Dal 100% in su è una corsa vera.", 30, 200, 10, 100, "%", {}},
        {V::vista, P::gioco, "ALLA GUIDA", "vista", "DA DOVE SI GUARDA", "L'inquadratura con cui si parte, su ogni strada. In pista si comincia sempre di fianco. Giocando si cambia con il suo tasto.", 0, 2, 1, 0, "", {"DA DIETRO", "POSTO DI GUIDA", "DI FIANCO"}},
        {V::aiuti, P::gioco, "ALLA GUIDA", "aiuti", "AIUTI", "Con quali mani si parte. Turismo: tutto assistito. Sportivo: aiuti a metà e cambio a mano. Esperto: niente. Miei: le cinque voci qui sotto. Giocando si cambiano con il loro tasto.", 0, 3, 1, 0, "", {"TURISMO", "SPORTIVO", "ESPERTO", "MIEI"}},
        {V::sterzo, P::gioco, "GLI AIUTI «MIEI»", "aiuto_sterzo", "STERZO", "A 0% le ruote vanno dove si gira il volante. A 100% restano entro l'angolo utile e l'auto si raddrizza da sola.", 0, 100, 10, 60, "%", {}},
        {V::trazione, P::gioco, "GLI AIUTI «MIEI»", "aiuto_trazione", "TRAZIONE", "A 100% il gas dà solo la coppia che le ruote motrici scaricano. A 0% si fuma.", 0, 100, 10, 50, "%", {}},
        {V::frenata, P::gioco, "GLI AIUTI «MIEI»", "aiuto_frenata", "FRENATA", "A 100% le ruote restano appena sotto il bloccaggio. A 0% si bloccano, come nel 1965.", 0, 100, 10, 50, "%", {}},
        {V::frizione, P::gioco, "GLI AIUTI «MIEI»", "frizione_automatica", "FRIZIONE AUTOMATICA", "La frizione la lascia il gioco. Senza, il pedale è tuo e il motore si può spegnere.", 0, 1, 1, 1, "", SINO},
        {V::cambio, P::gioco, "GLI AIUTI «MIEI»", "cambio_automatico", "CAMBIO AUTOMATICO", "Le marce salgono e scendono da sole.", 0, 1, 1, 0, "", SINO},
        {V::pausa_finestra, P::gioco, "PAUSE E USCITA", "pausa_da_sola", "PAUSA DA SOLA", "Se si passa a un'altra finestra mentre si guida, il gioco si ferma.", 0, 1, 1, 1, "", SINO},
        {V::uscita, P::gioco, "PAUSE E USCITA", "conferma_uscita", "CONFERMA PER USCIRE", "Se dal piazzale basta un tasto per chiudere il gioco, o se va premuto due volte. La partita si salva in ogni caso.", 0, 2, 1, 1, "", {"MAI", "SOLO CON IL PAD", "SEMPRE"}},
        {V::mod, P::gioco, "MOD", "", "MOD", "Auto, pezzi, rivali, obiettivi, strade, colori, disegni e parole fatti da altri o da te. Si accendono, si ordinano e si creano da qui.", 0, 0, 1, 0, "", {}, true},
        // ---- interfaccia
        {V::strumenti, P::interfaccia, "STRUMENTI DI STRADA", "strumenti", "STRUMENTI ALLA PARTENZA", "Se le due fasce delle viste esterne ci sono già quando si parte. Giocando si accendono e si spengono con il loro tasto.", 0, 1, 1, 1, "", SINO},
        {V::luogo, P::interfaccia, "STRUMENTI DI STRADA", "luogo", "LUOGO E PERCORSO", "In alto, dove si è e quanta strada è fatta.", 0, 1, 1, 1, "", SINO},
        {V::distacco, P::interfaccia, "STRUMENTI DI STRADA", "distacco", "DISTACCO", "In alto a destra, l'auto del rivale e a quanti metri sta.", 0, 1, 1, 1, "", SINO},
        {V::livelli, P::interfaccia, "STRUMENTI DI STRADA", "livelli", "BENZINA, ACQUA E OLIO", "Le tre barre in basso a destra. Se una sta finendo si vede comunque.", 0, 1, 1, 1, "", SINO},
        {V::pedali, P::interfaccia, "STRUMENTI DI STRADA", "pedali", "PEDALI", "Quanto gas e quanto freno arrivano davvero alle ruote.", 0, 1, 1, 1, "", SINO},
        {V::tempo, P::interfaccia, "STRUMENTI DI STRADA", "tempo", "CRONOMETRO", "Il tempo in basso a destra.", 0, 1, 1, 1, "", SINO},
        {V::unita, P::interfaccia, "STRUMENTI DI STRADA", "unita", "VELOCITÀ IN", "Come si legge la velocità negli strumenti delle viste esterne. I cruscotti restano quelli veri, in miglia.", 0, 1, 1, 0, "", {"KM/H", "MIGLIA ALL'ORA"}},
        {V::tasti, P::interfaccia, "AIUTI A SCHERMO", "righe_dei_tasti", "RIGHE DEI TASTI", "In fondo a ogni schermata, che cosa fa ogni tasto.", 0, 1, 1, 1, "", SINO},
        {V::puntatore, P::interfaccia, "AIUTI A SCHERMO", "puntatore", "PUNTATORE DEL MOUSE", "Nasconde da solo: sparisce dopo tre secondi che non lo si muove.", 0, 2, 1, 1, "", {"MAI", "SI NASCONDE DA SOLO", "SEMPRE"}},
        {V::annunci, P::interfaccia, "OBIETTIVI", "annunci", "CARTELLINI", "La notizia che scende dall'alto. Senza, gli obiettivi si raggiungono lo stesso e si leggono nel taccuino. Quelli non mostrati per strada aspettano il garage.", 0, 2, 1, 2, "", {"NO", "SOLO IN GARAGE", "SEMPRE"}},
        {V::durata_annunci, P::interfaccia, "OBIETTIVI", "durata_annunci", "QUANTO RESTANO", "Per quanto tempo un cartellino resta a schermo.", 50, 200, 10, 100, "%", {}},
        {V::contaquadri, P::interfaccia, "ALTRO", "contaquadri", "CONTA DEI QUADRI", "In un angolo, quanti quadri al secondo si disegnano e in quanto tempo.", 0, 1, 1, 0, "", SINO},
    };
    return R;
}

const Voce_impostazione& voce(V v) {
    static const std::array<std::size_t, QUANTE_VOCI> DOVE = [] {
        std::array<std::size_t, QUANTE_VOCI> d{};
        for (std::size_t i = 0; i < voci_impostazioni().size(); ++i) d[static_cast<std::size_t>(voci_impostazioni()[i].v)] = i;
        return d;
    }();
    return voci_impostazioni()[DOVE[static_cast<std::size_t>(v)]];
}

Impostazioni::Impostazioni() { for (const auto& r : voci_impostazioni()) valori_[static_cast<std::size_t>(r.v)] = r.serie; }

std::string Impostazioni::percorso_normale() { return (cartella_personale() / "impostazioni.toml").string(); }

void Impostazioni::metti(V v, int n) {
    const auto& r = voce(v);
    n = std::clamp(n, r.da, r.a);
    valori_[static_cast<std::size_t>(v)] = r.da + static_cast<int>(std::lround(static_cast<double>(n - r.da) / r.passo)) * r.passo;
}

bool Impostazioni::metti(const std::string& id, const std::string& valore) {
    for (const auto& r : voci_impostazioni()) {
        if (id.empty() || id != r.id) continue;
        for (std::size_t i = 0; i < r.scelte.size(); ++i) if (grande_scritto(valore) == r.scelte[i]) return metti(r.v, r.da + static_cast<int>(i)), true;
        if (valore.empty() || valore.size() > 6 || !std::all_of(valore.begin(), valore.end(), [](unsigned char c) { return std::isdigit(c); })) return false;
        return metti(r.v, std::stoi(valore)), true;
    }
    return false;
}

void Impostazioni::di_serie(P p) { for (const auto& r : voci_impostazioni()) if (r.pagina == p) valori_[static_cast<std::size_t>(r.v)] = r.serie; }

std::string Impostazioni::scritto(V v) const {
    const auto& r = voce(v);
    if (r.apre) return "APRI";
    if (*r.unita) return std::to_string(di(v)) + r.unita;
    return r.scelte[static_cast<std::size_t>(di(v) - r.da)];
}

Aiuti Impostazioni::miei_aiuti() const { return {cento(V::sterzo), cento(V::trazione), cento(V::frenata), si(V::frizione), si(V::cambio)}; }

namespace {
std::string sezione(P p) {                       // il nome della pagina, in minuscolo
    std::string s = nome_pagina(p);
    std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c) { return static_cast<char>(std::tolower(c)); });
    return s;
}
}  // namespace

Impostazioni Impostazioni::carica(const std::string& file) {
    Impostazioni u;
    u.file_ = file;
    if (file.empty() || !std::filesystem::exists(file)) return u;
    try {
        const toml::table t = toml::parse_file(file);
        for (const auto& r : voci_impostazioni()) {
            if (!*r.id) continue;
            const auto n = t[sezione(r.pagina)][r.id];
            if (const auto x = n.value<double>(); x && n.is_number() && std::isfinite(*x)) u.metti(r.v, static_cast<int>(std::lround(std::clamp(*x, -1e6, 1e6))));
            else if (const auto s = n.value<std::string>()) u.metti(std::string(r.id), *s);   // le scelte si scrivono a parole, in maiuscolo o no
        }
    } catch (const std::exception&) {            // si riparte di serie, ma quello di prima resta lì accanto
        std::error_code e;
        std::filesystem::rename(file, file + ".rovinato", e);
        u = Impostazioni{}, u.file_ = file, u.avviso_ = "IMPOSTAZIONI ILLEGGIBILI: RIPARTO DA QUELLE DI SERIE";
    }
    return u;
}

void Impostazioni::salva() const {
    if (file_.empty()) return;
    std::ostringstream o;
    o << "# OCTANE, le impostazioni. Si scrive da solo dalla schermata IMPOSTAZIONI; si può anche cambiare a mano, a gioco chiuso\n";
    P ora = P::N;
    for (const auto& r : voci_impostazioni()) {
        if (!*r.id) continue;
        if (r.pagina != ora) ora = r.pagina, o << "\n[" << sezione(ora) << "]\n";
        if (*r.unita) { o << r.id << " = " << di(r.v) << "   # da " << r.da << " a " << r.a << ", di serie " << r.serie << '\n'; continue; }
        o << r.id << " = \"" << scritto(r.v) << "\"   # ";
        for (std::size_t i = 0; i < r.scelte.size(); ++i) o << (i ? ", " : "") << r.scelte[i];
        o << '\n';
    }
    std::filesystem::create_directories(std::filesystem::path(file_).parent_path());
    const std::string nuovo = file_ + ".nuovo";
    {
        std::ofstream f(nuovo, std::ios::binary);
        f << o.str();
        if (!f.flush()) throw std::runtime_error("non riesco a scrivere " + nuovo);
    }
    std::filesystem::rename(nuovo, file_);
}

Impostazioni& impostazioni() {
    static Impostazioni I;
    return I;
}

}  // namespace octane
