#pragma once
// La carrozzeria di un'auto. Nasce da poche linee longitudinali (sottoporta, spigolo, cintura, gronda, colmo) lette da data/modelli/<id>.toml:
// fra una linea e l'altra si stende la lamiera. Porte, vetri, fanali e modanature sono segni in metri sulla lamiera, nitidi a ogni distanza.
// Formato in data/modelli/FORMATO.md.

#include <array>
#include <optional>
#include <string>
#include <vector>

#include "grafica/luce.hpp"
#include "grafica/resa.hpp"

namespace octane {

struct Punto2 { float x = 0, y = 0; };

// Livrea e fianchi sono carrozzeria come la vernice, ma si possono ritingere da sole: strisce, fiamme, fasce
enum class Materia : std::uint8_t { vernice, vernice2, cromo, vetro, nero, griglia, faro, rosso, ambra, retromarcia, targa, piega, fuga, tela, pelle, legno, stoffa, incarnato, livrea, fianchi, aperto };   // aperto: lì la lamiera non c'è, e si vede dentro

// Le rampe che nei fogli delle auto segnano una zona ritingibile: in gioco `tinte_auto` le rimanda al materiale di fabbrica o alla tinta scelta
namespace zona { constexpr Rampa TETTO = VERDE, LIVREA = CIPRESSO, FIANCHI = NUVOLE, VETRI = VERNICE_B, CERCHI = MARE, BORCHIE = CIELO, FASCIA = PAGLIA, SEDILI = ASFALTO; }

struct Segno {
    enum Vista : std::uint8_t { lato, sopra, fronte, retro } vista = lato;
    enum Forma : std::uint8_t { poligono, linea, cerchio } forma = poligono;
    Materia materia = Materia::vernice;
    std::vector<Punto2> punti;
    float misura = 0.0f;        // spessore della linea o raggio del cerchio, m
    float bordo = 0.0f;         // cornice cromata, m
    float tono = 0.0f;          // piega: quanto schiarisce (+) o scurisce (-)
    float passo = 0.0f;         // griglia: distanza fra le barre, m
    bool verticale = false;     // griglia: barre verticali
    std::string testo;          // se c'è, la materia riempie solo le lettere
    float parola = 0.0f;        // scritta a mano: la somma dei suoi due estremi. Sul fianco destro si ribalta lì dentro, e si legge dritta
    float x0 = 0, y0 = 0, x1 = 0, y1 = 0;   // ingombro
    float distanza(Punto2 p) const;         // negativa dentro
};

struct Stile_ruota {
    float raggio = 0.33f, larghezza = 0.17f, cerchio = 0.18f;
    float bianco0 = 0.0f, bianco1 = 0.0f;   // fascia bianca, raggi in m
    int fessure = 0;                        // della coppa
    float fessura0 = 0.0f, fessura1 = 0.0f, fessura_larga = 0.4f;
    float coppa = 0.0f;                     // raggio della borchia centrale
    int dadi = 0;                           // colonnette in vista, sul raggio dadi_r
    float dadi_r = 0.0f;
    bool verniciata = false;                // cerchio color carrozzeria fuori dalla borchia
    bool anello = false;                    // l'anello lucido attorno al cerchio resta cromato, di qualunque tinta sia il resto
    float raggio_dietro = 0.0f, larghezza_dietro = 0.0f;   // se dietro la gomma è un'altra: 0 vuol dire uguale a quella davanti
    Stile_ruota posteriore() const { Stile_ruota s = *this; if (raggio_dietro > 0) s.raggio = raggio_dietro; if (larghezza_dietro > 0) s.larghezza = larghezza_dietro; return s; }
};

struct AspettoAuto {                        // quello che cambia da un quadro all'altro
    Posa cassa;                             // origine: a terra sotto l'asse anteriore, x avanti, y a sinistra
    std::array<Posa, 4> ruote;              // centro ruota: AS AD PS PD
    std::array<float, 4> giro{};            // rad
    std::array<float, 4> strisciata{};      // rad percorsi durante il quadro
    Rampa vernice = VERNICE_A, vernice2 = VERNICE_C;
    bool freno = false, luci = false;
    std::string targa = "OCTANE";
    float ombra_propria = 1.0f;             // 0: l'auto è in ombra
};

class ModelloAuto {
public:
    // Di una scoperta la maquette si legge in più modi: a capote giù o su, con qualcuno al volante o vuota. Di chi ha una seconda forma, `capote` chiede quella
    struct Come { bool capote = false, guida = true; };
    static ModelloAuto carica(const std::string& percorso) { return carica(percorso, Come{}); }   // lancia std::runtime_error con file e campo
    static ModelloAuto carica(const std::string& percorso, Come come);

    std::string nome;
    float passo = 2.7f, lunghezza = 4.6f, larghezza = 1.75f, altezza = 1.35f;
    std::array<float, 2> carreggiata{1.42f, 1.42f};
    std::array<Punto2, 2> arco{};           // x = raggio, y = altezza del centro sopra il mozzo
    Stile_ruota ruota;
    std::vector<Stile_ruota> altre_ruote;   // altri cerchi che quest'auto può montare, disegnati negli stessi fogli
    std::string fascia = "bianca";          // il fianco della gomma di fabbrica: bianca, nera o rossa
    std::vector<std::pair<std::string, Rgb>> colori;
    std::string colore;                     // quello di listino con cui si presenta
    std::string targa = "OCT 965";
    Rgb seconda{26, 26, 30};                // fasce, tetto o parafanghi
    bool scoperta = false;                  // ha una capote: i fogli hanno due strati in più, chi guida e la capote alzata
    Rgb capote{200, 184, 150};              // la tela di fabbrica
    bool tagliata = false;                  // ha una seconda forma, con il tetto abbassato: i fogli hanno una scocca intera in più
    std::optional<Rgb> sedili;              // la selleria di fabbrica, se non è scura
    std::optional<Rgb> livrea, fianchi;     // le decorazioni che l'auto porta di fabbrica; senza, le due zone hanno il colore della carrozzeria
    std::optional<Rgb> cerchi;              // la vernice delle ruote di serie, se non è quella della carrozzeria: vale con `verniciata`
    struct Cassone { float da, a, largo, fondo; };   // x di testa e di coda, mezza larghezza, altezza del pianale: m
    std::optional<Cassone> cassone;         // un pick-up: dietro la cabina la lamiera è aperta, e si vede il pianale di assi

    std::optional<std::vector<float>> panche;   // x dei divani dietro ai sedili davanti; se manca, uno solo dove il tetto è ancora alto
    std::optional<float> seduta;            // altezza da terra del piano dei sedili, se non la dice la sagoma

    // Pose predefinite: ferma, dritta, all'assetto di progetto
    AspettoAuto fermo(const Posa& a_terra) const;

    struct Vista {                          // una per auto in scena; si riusa di quadro in quadro
        AspettoAuto aspetto;
        MagliaVista scocca, interni;
        std::array<MagliaVista, 4> ruote;
        std::vector<std::uint8_t> ombra;    // proiezione al suolo, LATO_OMBRA²
        Posa inversa_ombra;
        V3 occhio;                          // la camera nel riferimento della cassa
        V3 sole, su;
        float grana = 1.0f;                 // pixel del quadro per ogni pixel dello sprite: le linee sottili si allargano di conseguenza
        bool dall_interno = false;          // dal posto di guida: solo cofano, parafanghi e ruote davanti
    };
    static constexpr int LATO_OMBRA = 160;
    static constexpr float CAMPO_OMBRA = 9.0f;   // m

    ModelloAuto con_ruota(std::size_t disegno) const;   // 0 quella di fabbrica, poi le altre

    void prepara(Vista& v, const AspettoAuto& a, const Camera& c, const Luce& l) const;
    void disegna_scocca(Quadro& q, Fascia f, const Vista& v, const Camera& c, const Luce& l, std::uint8_t oggetto) const;
    void disegna_ruote(Quadro& q, Fascia f, const Vista& v, const Camera& c, const Luce& l, std::uint8_t oggetto) const;
    // Quanto è in ombra il punto del suolo p (mondo), 0..1
    static float ombra_al_suolo(const Vista& v, V3 p);

    // Scocca, paraurti e ruote: da dove a dove, m. A destra non ci sono retrovisori, quindi la larghezza si misura di là
    struct Ingombro { float lungo, largo, centro; };   // centro: x a metà della lunghezza
    Ingombro ingombro() const;

    V3 occhio_guida() const { return occhio_; }     // gli occhi di chi guida, nel riferimento della cassa

    std::size_t facce() const { return scocca_.facce.size() + interni_.facce.size() + 2 * (ruote_[0].facce.size() + ruote_[1].facce.size()); }

private:
    struct Linea { std::string nome; bool spigolo = true; std::vector<V3> punti; std::vector<bool> angolo; V3 in(float x) const; };
    void tessi();
    void maglia_ruote();
    void arreda(bool guida);
    void tubo(Maglia& m, const std::vector<V3>& asse, float alto, float largo, Materia mat, bool chiuso, bool uovo = false) const;
    void scatola(Maglia& m, V3 centro, V3 mezzi, float smusso, Materia mat) const;
    Esito lamiera(const Frammento& f, const Vista& v, const Luce& l) const;
    Esito gomma(const Frammento& f, const Vista& v, const Luce& l, int i, V3 occhio, V3 sole, V3 su) const;
    static Esito materiale(Materia m, V3 n, V3 vista, const Vista& v, const Luce& l, float luce_diretta);

    std::vector<Linea> linee_;
    std::vector<Segno> segni_;
    Segno tetto_;                           // di fianco: dove la lamiera è tetto, e si può ritingere da sola
    float muso_ = 0.04f, coda_ = 0.03f;     // bombatura in pianta di frontale e coda
    Maglia scocca_, interni_;
    std::array<Maglia, 2> ruote_;           // davanti e dietro
    float base_parabrezza_ = 0.8f;          // m dietro l'asse anteriore
    V3 occhio_{-1.7f, 0.36f, 1.1f};
    int segni_vista_[5]{};                  // i segni sono ordinati per vista
};

}  // namespace octane
