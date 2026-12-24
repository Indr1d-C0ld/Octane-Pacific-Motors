#pragma once
// Il garage: il piazzale con l'auto al tramonto, l'officina con il ponte, il banco prova con il motore in sezione. Compra, monta e ripara attraverso la
// Partita; i numeri sulla lavagna li misura il nucleo.

#include <array>
#include <functional>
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
#include "partita.hpp"
#include "piloti.hpp"

namespace octane {

class Garage {
public:
    enum class Stanza { piazzale, officina, banco, pista, diario };
    enum class Tasto { su, giu, sinistra, destra, conferma, indietro, gira_a_sinistra, gira_a_destra };
    enum class Uscita { resta, da_solo, con_rivale, gara, comandi, chiudi };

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
    QuadroSonoro suono() const;                 // il mare, la folla, il motore al banco

    // Per le foto e le prove: mette in scena senza passare dai tasti e aspetta che tutto sia fermo
    void vai(Stanza s);
    void sfoglia(int pagina, int riga = 0, int colonna = 0) { vai(Stanza::diario), pagina_ = pagina, riga_[static_cast<std::size_t>(pagina)] = riga, colonna_[static_cast<std::size_t>(pagina)] = colonna; }
    void sfida(const std::string& chi);         // un pilota per nome, o «cronometro»
    void punta(int quale) { posta_ = quale; }   // una casella della posta; LIBRETTO è l'ultima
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
    enum class Genere { pezzo, taratura, punto, ricambio, vernice, stile, ripara, benzina };
    enum Linguetta { MOTORE, TRASMISSIONE, TELAIO, CARROZZERIA, TARATURE, RICAMBI, STILE, SERVIZI, LINGUETTE };
    struct Voce_officina { Genere genere; int indice; Linguetta linguetta; std::string nome, id, icona; int alzata = 0; };
    void elenca();                              // rifà voci_ per l'auto attiva
    const Voce_officina& qui() const { return voci_[static_cast<std::size_t>(voce_)]; }
    bool guarda(Genere g) const { return !voci_.empty() && qui().genere == g; }
    const Esemplare& auto_() const { return partita_.attiva(); }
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
    void posto_di_guida(Tela& t);               // lo stile degli interni si guarda da seduti
    void cursore(Tela& t, const Taratura& x, int scatto, int sinistra, int destra, int y) const;   // la scala graduata di una taratura
    std::string lettura(const Taratura& r, const Montaggio& m, int scatto, std::uint8_t& tono) const;
    void consumo(Tela& t, double usura, int x, int y, int largo) const;
    void disegna_banco(Tela& t);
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
    bool accetta() const;                       // il rivale scelto ci sta
    int tetto() const;                          // la posta più alta che accetta; -1 se i tempi non si sanno ancora
    void lavagna(Tela& t);
    void motore(Tela& t, int x, int y);
    void curve(Tela& t, Rettangolo r);
    // Incolla l'auto: contatto a terra in (x, y), alzata in pixel, specchio per le pozze (facoltativo)
    void incolla_auto(Tela& t, int x, int y, int gradino, float gradi, int su, const Montaggio& m, const Immagine* acqua, int zero_acqua, bool dall_alto = false);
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
        std::string chi;
        int numero = 0;
        Esemplare mia, sua;                     // le auto che hanno corso: dopo il libretto non sono più quelle di adesso
    };
    std::optional<Scontrino> scontrino_;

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
