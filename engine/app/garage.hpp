#pragma once
// Il garage: il piazzale con l'auto al tramonto, l'officina con il ponte, il banco prova con il motore in sezione. Compra, monta e ripara attraverso la
// Partita; i numeri sulla lavagna li misura il nucleo.

#include <array>
#include <functional>
#include <future>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "banco.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/foglio.hpp"
#include "grafica/pista.hpp"
#include "legenda.hpp"
#include "gara_passo.hpp"
#include "partita.hpp"
#include "piloti.hpp"
#include "usato.hpp"

namespace octane {

class Garage {
public:
    enum class Stanza { piazzale, officina, banco, pista, diario, usato, passo, collina, acquedotto, alto };
    enum class Tasto { su, giu, sinistra, destra, conferma, indietro, gira_a_sinistra, gira_a_destra };
    enum class Uscita { resta, da_solo, con_rivale, gara, lassu, comandi, opzioni, chiudi };

    explicit Garage(Partita& p);

    void legenda(const Legenda& l) { legenda_ = &l; }   // i tasti di chi gioca, per le righe di aiuto
    void premi(Tasto t);
    void ruota(double gradi);                   // l'auto nel piazzale, finché si tiene premuto
    void clicca(int x, int y);
    void avanza(double dt);
    void disegna(Tela& t);
    Uscita uscita() { return std::exchange(uscita_, Uscita::resta); }
    Allestimento compagno() const;              // con che auto si presenta chi esce oggi sulla strada
    void rientra();                             // l'auto è tornata dalla strada
    const Rivale* sfidante() const { return chi_ < piloti_.size() ? &piloti_[chi_] : nullptr; }   // nullo: si corre contro il cronometro
    int posta() const;                          // dollari sul tavolo; zero se si gioca il libretto
    bool libretto() const { return sfidante() && scelta_posta() == LIBRETTO; }   // ci si gioca l'auto
    bool firma() const { return firma_; }       // il documento è sul tavolo, da firmare
    void risultato(const Gara& g);              // la gara è finita: si pagano i conti e si stampa lo scontrino
    const Palette& palette() const { return palette_; }
    std::unique_ptr<GaraPasso> corsa_lassu();   // sul Passo o sulla Collina, dove si è: quella che si è scelta, pronta alla partenza
    void risultato(const GaraPasso& g);
    void verso(bool salita) { salita_ = salita; }
    QuadroSonoro suono() const;                 // il mare, la folla, il motore al banco

    // Per le foto e le prove: mette in scena senza passare dai tasti e aspetta che tutto sia fermo
    void vai(Stanza s);
    void sfoglia(int pagina, int riga = 0, int colonna = 0) { vai(Stanza::diario), pagina_ = pagina, riga_[static_cast<std::size_t>(pagina)] = riga, colonna_[static_cast<std::size_t>(pagina)] = colonna; }
    void sfida(const std::string& chi);         // un pilota per nome, o «cronometro»
    void punta(int quale) { posta_ = quale; }   // una casella della posta; LIBRETTO è l'ultima
    void apri_usato(int foglio);                // il giornale, le proprie auto, il ferramenta
    static constexpr int LIBRETTO = 5;
    void scegli(const std::string& pezzo, int variante);
    void gira(float gradi) { angolo_ = gradi; }
    void tira(double giri) { giri_ = giri, tirata_ = true, provata_ = giri; }
    void assesta();
    Stanza stanza() const { return stanza_; }
    int voce() const { return voce_; }          // la voce di officina che si sta guardando, in ordine di linguetta
    int variante() const { return variante_; }
    int quante_voci() const { return static_cast<int>(voci_.size()); }
    const std::string& avviso() const { return avviso_; }
    float alzata() const { return alzata_; }

private:
    // Quello che si può fare in officina su quest'auto: i pezzi, le tarature, i ricambi, lo stile e i servizi, raccolti per linguetta
    enum class Genere { pezzo, taratura, punto, ricambio, vernice, stile, ripara, revisione, guasto, benzina };
    enum Linguetta { MOTORE, TRASMISSIONE, TELAIO, CARROZZERIA, TARATURE, RICAMBI, STILE, SERVIZI, LINGUETTE };
    struct Voce_officina { Genere genere; int indice; Linguetta linguetta; std::string nome, id, icona; int alzata = 0; };
    double mio(const std::string& chiave) const;   // il mio primato con quest'auto, fra quelli con cui ci si confronta
    static const char* a_parte(const std::string& marca);   // come si dice a chi ha corso; vuoto se è una corsa come le altre
    std::string marca_adesso() const;           // con quali tempi si confronterebbe una corsa fatta adesso con quest'auto
    const Rivale& compagno_di_oggi() const;
    std::string compagno_nome() const;
    void elenca();                              // rifà voci_ per l'auto attiva
    const Voce_officina& qui() const { return voci_[static_cast<std::size_t>(voce_)]; }
    bool guarda(Genere g) const { return !voci_.empty() && qui().genere == g; }
    const Esemplare& auto_() const { return ospite_ ? *ospite_ : partita_.attiva(); }   // quella che si guarda: di solito la propria
    int varianti() const;
    int montata() const;                        // la variante che l'auto ha già
    Montaggio visto() const;                    // com'è montata più quello che si sta guardando
    std::vector<int> stile_visto() const;
    bool dentro() const;                        // si guarda il posto di guida e non la carrozzeria
    void cambia_voce(int di);
    void cambia_linguetta(int di);
    void cambia_auto(int di);
    void prendi_auto();
    void prendi_motore();
    std::vector<int> registri() const;          // le tarature che si girano dal banco
    bool guarda_in_alto() const;                // da seduti: allo specchietto, dove pendono i dadi
    void icona(Tela& t, const std::string& nome, const Posa_sprite& p) const;
    // Il taccuino: statistiche, la scheda di ogni auto, il registro giorno per giorno, la telemetria, gli obiettivi
    enum Pagina { STATISTICHE, SCHEDA_AUTO, REGISTRO, TELEMETRIA, OBIETTIVI, PAGINE };
    struct Targa { std::vector<const Obiettivo*> gradi; };   // una serie con i suoi quattro gradi, o un'impresa da sola
    static const std::vector<Targa>& targhe();
    void premi_diario(Tasto t);
    void disegna_diario(Tela& t);
    void pagina_statistiche(Tela& t);
    void pagina_auto(Tela& t);
    void pagina_registro(Tela& t);
    void pagina_telemetria(Tela& t);
    void pagina_obiettivi(Tela& t);
    void rivernicia();
    void compra();
    void avvisa(const std::string& s, bool male);
    float quota_ponte() const;
    float da_che_parte() const;                 // come si gira l'auto in officina: di fianco, o dove si vede lo stile che si sceglie

    void fascia(Tela& t, const std::string& titolo);
    void sfondo(Tela& t, const Immagine& i, const Tinte* tinte = nullptr) const;
    void disegna_piazzale(Tela& t);
    void disegna_officina(Tela& t);
    void posto_di_guida(Tela& t, const Immagine& fuori);   // lo stile degli interni si guarda da seduti; fuori: quello che si vede dal parabrezza
    Esemplare riparata() const { return stanza_ == Stanza::officina && !voci_.empty() && qui().genere == Genere::guasto ? auto_().senza(qui().id) : auto_(); }   // senza il difetto che si sta guardando
    void linguetta(Tela& t, int x, int largo, const std::string& nome, bool questa, std::uint8_t segno) const;
    void cursore(Tela& t, const Taratura& x, int scatto, int sinistra, int destra, int y) const;   // la scala graduata di una taratura
    std::string lettura(const Taratura& r, const Montaggio& m, int scatto, std::uint8_t& tono) const;
    void consumo(Tela& t, double usura, int x, int y, int largo) const;
    void disegna_banco(Tela& t);
    // L'usato (garage_usato.cpp)
    enum Foglio { ANNUNCI, MIE_AUTO, FERRAMENTA, FOGLI };
    void sfoglia_giornale();                    // gli annunci di oggi
    void guarda_mia(int quale);
    bool visita(int quale);                     // falso se chi vende non ne vuole più sapere, o se è già stata comprata
    const Immagine& luogo(const std::string& nome);
    std::vector<int> segni_in(int zona) const;
    std::vector<int> ancora_da_dire() const;    // annotati, e non ancora messi sul tavolo
    int credito() const;
    void premi_usato(Tasto t);
    void premi_usato_zona(int z) { zona_ = z, segno_ = 0; if (z < ZONE) partita_.tratta(annunci_[static_cast<std::size_t>(annuncio_)]).viste |= 1 << z; }
    void premi_mie(int oriz, int vert, Tasto t);
    void premi_visita(int lato, int oriz, int vert, Tasto t);
    void premi_tratta(int oriz, int vert, Tasto t);
    void disegna_usato(Tela& t);
    void disegna_giornale(Tela& t);
    void disegna_mie(Tela& t);
    void disegna_ferramenta(Tela& t);
    void disegna_visita(Tela& t);
    void quadro_visita(Tela& t, const Annuncio& a, const Trattativa& q);
    void quadro_tratta(Tela& t, const Annuncio& a, const Trattativa& q);
    void volto(Tela& t, const std::string& chi, const std::string& umore, int x, int y);
    void disegna_pista(Tela& t);
    void premi_pista(Tasto t);
    const Esemplare& sua() const { return auto_di(piloti_[chi_], partita_); }   // l'auto con cui si presenta chi si sfida
    std::string niente_libretto() const;        // perché non ci si può giocare l'auto; vuoto se si può
    bool si_punta(int quale) const;
    int scelta_posta() const;                   // la casella buona più vicina a quella voluta
    void disegna_firma(Tela& t);
    void foglio_rosa(Tela& t, int x, int y, const Esemplare& e, const std::string& proprietario, const Tinte& tinte, bool firmato, double t400);
    void confronto(Tela& t);
    void scontrino(Tela& t);
    void foglietto(Tela& t, const Rettangolo& q);
    void timbro(Tela& t, const Rettangolo& q, const std::string& esito, bool buono);
    void in_posa(Tela& t, const Esemplare& chi, const Tinte& tinte, float gradi, int bordo, float misura, int terra);   // di fianco, ferma. bordo: dove finisce la coda; zero: in mezzo
    void ritratto(Tela& t, const Rivale& r, const Esemplare& lei, const std::string& frase, int esito, const std::string& nota, std::uint8_t tono);
    std::string dove() const { return stanza_ == Stanza::collina ? "collina" : stanza_ == Stanza::passo ? "passo" : stanza_ == Stanza::acquedotto ? "acquedotto" : stanza_ == Stanza::alto ? "alto" : ""; }   // con che nome si tengono i conti
    void fila(Tela& t);
    // Il Passo, la Collina, l'Acquedotto e il Passo Alto (garage_passo.cpp): stessi rivali, stesse regole, quattro strade
    int codice_del_giorno() const;
    Passo& monte();                             // la strada di oggi, nel verso scelto
    const Montagna::Giornata& strada_di_gara();
    const TempoMonte* stima(const std::string& chiave, const Allestimento& a, double curve, bool aspetta);
    const TempoMonte* stima_mia(bool aspetta = false);
    const TempoMonte* stima_sua(bool aspetta = false);
    const TempoMonte* stima_stradale(bool aspetta = false);
    bool accetta_lassu() const;
    int tetto_lassu();
    int posta_lassu();
    std::string su_e_giu() const;
    void premi_lassu(Tasto t);
    void disegna_lassu(Tela& t);
    void carta_del_passo(Tela& t);
    void foglio_dei_tempi(Tela& t);
    Collina& colle();
    void carta_della_collina(Tela& t);
    Acquedotto& canale();                       // con i limiti, le pozze e i barili di oggi
    void carta_dell_acquedotto(Tela& t);
    PassoAlto& valico();                        // di stanotte, nel verso scelto
    Versante& lassu();                          // la strada della stanza in cui si è
    void carta_del_passo_alto(Tela& t);
    bool accetta() const;                       // il rivale scelto ci sta
    int tetto() const;                          // la posta più alta che accetta; -1 se i tempi non si sanno ancora
    void lavagna(Tela& t);
    void motore(Tela& t, int x, int y);
    void curve(Tela& t, Rettangolo r);
    // Incolla l'auto: contatto a terra in (x, y), alzata in pixel, specchio per le pozze (facoltativo)
    int a_terra(int y, int gradino, float gradi, int fondo = 398) const;   // la riga dove posarla: y, o un po' più indietro se la ruota più vicina scenderebbe sotto «fondo»
    void incolla_auto(Tela& t, int x, int y, int gradino, float gradi, int su, const Montaggio& m, const Immagine* acqua = nullptr, int zero_acqua = 0);
    void aiuto(Tela& t, const std::string& s);
    void zona(Rettangolo r, std::function<void()> f) { zone_.emplace_back(r, std::move(f)); }

    Partita& partita_;
    const Legenda* legenda_ = &Legenda::di_serie();
    Palette palette_;
    Tinte tinte_{}, ombra_{}, buio_{}, riflesso_{};
    Carattere piccolo_, doppio_, grande_, medio_;
    Immagine piazzale_, acqua_, interno_;
    FoglioCose cose_, motore_, traguardi_;
    std::string motore_di_;
    std::shared_ptr<const FoglioAuto> sprite_;
    Tela velo_;                                 // l'auto da sola, prima di incollarla e specchiarla
    mutable Banco banco_;                       // raccoglie le prove finite mentre gliele si chiede
    std::vector<std::pair<Rettangolo, std::function<void()>>> zone_;

    std::vector<Rivale> piloti_;
    std::size_t chi_ = 0;                       // dopo l'ultimo pilota c'è il cronometro
    int posta_ = 0;                             // quale delle poste si vorrebbe
    bool firma_ = false, si_ = false;           // il libretto sul tavolo, e se la penna è su «firma»
    double parla_da_ = 0;
    std::optional<Percorso> dritto_;            // si caricano la prima volta che si va in pista
    std::unique_ptr<Pista> pista_;
    FoglioCose volti_;
    std::map<std::string, std::shared_ptr<const FoglioAuto>> fogli_;   // le auto già guardate, con le sole pagine viste: si tengono, se no si rileggono a ogni quadro
    struct Scontrino {
        Biglietto io, lui;
        Incasso soldi;
        bool vinta = false, contro = false, ritirato = false, libretto = false, ripresa = false;   // ripresa: era un'auto di chi gioca
        std::string chi, marca;                 // marca: «lento» o «mod» se il tempo non si confronta con gli altri
        int numero = 0;
        Esemplare mia, sua;                     // le auto che hanno corso: dopo il libretto non sono più quelle di adesso
    };
    std::optional<Scontrino> scontrino_;

    struct Cronaca {                            // com'è andata sul Passo, sulla Collina, sotto l'Acquedotto o sul Passo Alto
        FoglioPasso io, lui;
        Incasso soldi;
        bool vinta = false, contro = false, ritirato = false, salita = true, record = false;
        std::string chi, marca;
        int codice = 0, giorno = 0, barili = 0, limite = 0, lastre = 0;
        double metri = 0, prima = 0;            // prima: il tempo da battere con quest'auto su questa strada
        std::vector<Montagna::Varco> varchi;
        TempoMonte stradale;
        Esemplare mia, sua;
    };
    std::optional<Cronaca> cronaca_;
    std::array<std::unique_ptr<Passo>, 2> monti_;   // discesa e salita
    int monte_codice_ = -1;
    std::unique_ptr<Collina> colle_;
    std::unique_ptr<Acquedotto> canale_;
    std::array<std::unique_ptr<PassoAlto>, 2> valichi_;   // verso ovest e verso est
    bool salita_ = true;
    std::map<std::string, std::shared_future<TempoMonte>> stime_;
    int nuvola_ = -1;                           // nel piazzale: il bottone con la nuvoletta aperta. FUORI chiede dove, STRADA con chi
    int con_chi_ = 0, dove_si_va_ = 0;          // la voce scelta di ognuna

    std::optional<Esemplare> ospite_;           // l'auto che si guarda quando non è quella attiva
    std::vector<Annuncio> annunci_;
    std::uint64_t annunci_seme_ = 0;
    int annunci_giorno_ = 0, foglio_ = 0, annuncio_ = 0, mia_ = 0, voce_mia_ = 0, chiedo_ = 0, attrezzo_ = 0;
    int zona_ = 0, segno_ = 0, voce_tratta_ = 0, offerta_ = 0, permuta_ = -1;   // permuta: quale auto della rimessa si lascia in cambio
    bool visita_ = false, tratta_ = false, dichiaro_ = true, nota_buona_ = false;
    std::string dice_, nota_;                   // l'ultima frase di chi vende, e la spiegazione
    std::map<std::string, Immagine> luoghi_;

    Stanza stanza_ = Stanza::piazzale;
    Uscita uscita_ = Uscita::resta;
    int bottone_ = 0, voce_ = 0, variante_ = 0;
    std::vector<Voce_officina> voci_;
    std::array<int, LINGUETTE> ultima_{};       // dove si era, in ogni linguetta
    int pagina_ = 0;
    std::array<int, PAGINE> riga_{}, colonna_{};   // dove si è in ogni pagina del taccuino
    int registro_ = 0;                          // al banco: quale taratura si ha sotto le dita
    std::unique_ptr<Abitacolo> abitacolo_;      // quello che si sta provando
    std::string abitacolo_di_;
    Tela riflesso_nero_{150, 40};
    float angolo_ = 90, alzata_ = 0, sguardo_ = 1, posa_ = 90;   // sguardo: 0 in alto, 1 sulla plancia; posa: i gradi dell'auto in officina
    double tempo_ = 0, fermo_da_ = 0;           // da quanto si guarda la stessa variante: le prove partono quando la scelta si ferma
    double giri_ = 700, provata_ = 0, fase_ = 0;   // il banco: regime, fin dove è arrivata la tirata, posizione dell'albero
    bool tirata_ = false;
    std::string avviso_;
    bool avviso_male_ = false;
    double avviso_fino_ = 0, esce_fino_ = 0;
};

}  // namespace octane
