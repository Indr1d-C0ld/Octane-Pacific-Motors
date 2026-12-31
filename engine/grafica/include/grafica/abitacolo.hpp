#pragma once
// Il posto di guida, come in Street Rod: cornice dei vetri, plancia, strumenti, volante, specchietto. Ogni auto ha il suo, in data/abitacoli/<id>.toml.
// La parte ferma si dipinge una volta sola e copre il mondo: i pixel che nasconde non vengono nemmeno calcolati.

#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <vector>

#include "grafica/caratteri.hpp"
#include "grafica/modello_auto.hpp"
#include "grafica/resa.hpp"

namespace octane {

class Abitacolo {
public:
    // `arredo` è quello che chi guida ha cambiato: corona, razze_materia, razze, fori, schiaccia, clacson, plancia, gruppo, pomello, dadi, statuina, capote, tela
    static Abitacolo carica(const std::string& percorso, const Carattere& piccolo, const Carattere& medio, const std::map<std::string, std::string>& arredo = {});   // lancia std::runtime_error
    static bool arredo_noto(const std::string& voce, const std::string& valore);

    struct Lettura {                    // quello che serve al disegno, già in unità da cruscotto
        double mph = 0, giri = 0, rosso = 5000, benzina = 1, acqua = 0.5, olio = 0.5, ampere = 0.5;   // gli ultimi quattro 0..1
        double volante = 0;             // rad, + a sinistra
        int marcia = 1;
        bool automatico = false;
        bool ad_aria = false;           // `acqua` è la temperatura delle teste
        bool turbo = false;             // `soffio` 0..1: a metà del manometro c'è l'aria di fuori, a sinistra il vuoto, a destra la spinta
        double soffio = 0, miscela = -1;   // miscela 0..1, negativa se quel turbo non la vuole
        bool spia_olio = false, spia_dinamo = false;   // accese: manca pressione, la dinamo non carica. Senza chiave sono spente
        int riduttore = -1;             // 0 due ruote motrici, 1 quattro, 2 ridotte; negativo se la leva non c'è
        float oscilla = 0;              // rad: i dadi appesi allo specchietto
        std::string sinistra, centro, destra;   // la riga in basso
    };

    const std::uint8_t* maschera() const { return maschera_.data(); }
    // buio: le tinte della notte, per tutto quello che non è acceso; restano come sono i quadranti, che hanno la loro lampadina, e la riga in basso
    void disegna(Tela& t, const Lettura& l, const Tela& specchio, const Tinte* buio = nullptr) const;
    bool ha_spia(const std::string& che) const { return std::any_of(spie_.begin(), spie_.end(), [&](const Spia& s) { return s.che == che; }); }
    bool ha_porta() const { return porta_; }
    bool verniciato() const { return vernice_; }   // c'è lamiera a vista anche dentro, e vuole il colore della carrozzeria
    bool contagiri() const { return std::any_of(strumenti_.begin(), strumenti_.end(), [](const Strumento& s) { return s.tipo == Tipo::giri; }); }

    float cx = 430, cy = 205, focale = 620;     // dove cade lo sguardo e quanto si vede
    V3 occhio{0, 0, 0};                         // m, spostamento degli occhi rispetto a quelli del modello: avanti, a sinistra, in alto
    Rettangolo specchio{700, 56, 186, 54};      // il vetro dello specchietto

private:
    enum class Tipo : std::uint8_t { velocita, giri, benzina, acqua, olio, ampere, orologio, soffio };
    // `largo` maggiore di zero: non è tondo, è un nastro largo due volte tanto. `fondo`: nero, chiaro, cono (nero con il centro d'argento)
    struct Strumento { Tipo tipo; int x, y, r; double massimo; int largo = 0; std::string fondo = "nero"; bool incassato = false, tamburo = false; };
    struct Spia { int x, y; std::string che; };   // miscela, olio, dinamo
    struct Tastiera { Rettangolo r; std::vector<std::string> tasti; bool cambio; };   // una colonna di pulsanti; quella del cambio accende la marcia
    struct Vetro { std::vector<Punto2> contorno; std::string cornice; float spessore; };

    void disegna_tutto(Tela& t, const Lettura& l, const Tela* specchio, Tela* prima_del_volante = nullptr) const;
    void dipingi(const Carattere& piccolo, const Carattere& medio);
    void quadrante(Tela& t, const Strumento& s, const Carattere& c) const;
    void statuetta(Tela& t, float oscilla) const;
    void nastro(Tela& t, const Strumento& s, const Carattere& c) const;
    void tamburo(Tela& t, const Strumento& s, double mph) const;
    static double angolo(const Strumento& s, double frazione);
    static int margine(const Strumento& s);     // fra il bordo di un nastro e la prima tacca

    std::vector<Vetro> vetri_;
    std::vector<Strumento> strumenti_;
    std::vector<Tastiera> tastiere_;
    std::vector<Spia> spie_;
    std::vector<std::vector<Punto2>> cupole_;   // le gobbe della plancia che sporgono davanti al parabrezza
    Rettangolo gruppo_{}, cassetto_{}, radio_{};
    std::string plancia_ = "nero", gruppo_materia_ = "nero", corona_ = "nero", razze_materia_ = "cromo", stemma_ = "V8", scritta_;
    int sopra_ = 348, sotto_ = 470;             // y del bordo alto della plancia e del bordo basso della fascia
    int volante_x_ = 400, volante_y_ = 500, volante_r_ = 190, volante_s_ = 10, razze_ = 3, fori_ = 0;
    int statuina_x_ = 640;                      // dove sta, sul bordo alto della plancia
    float razze_giro_ = 0;                      // rad
    float volante_schiaccia_ = 0;               // 0 tondo; 0,15 squadrato, più basso che largo del 15%
    Punto2 leva_{0, 0}, riduttore_{0, 0};       // la seconda è quella dei fuoristrada
    Punto2 leva_da_{0, 0};                      // da dove esce, se non viene dal pavimento
    std::array<float, 3> esterno_{0, 0, 0};     // specchietto sulla porta: x, y, raggio
    bool vernice_ = false;
    std::string dadi_, pomello_ = "bianco", statuina_, tela_ = "sabbia";   // appesi, in cima alla leva, sulla plancia; vuoto: niente
    bool clacson_ = false, specchio_in_piedi_ = false, scoperta_ = false, capote_su_ = false, manovella_ = true, porta_ = true;   // lo specchietto appeso al tetto, oppure in piedi sulla plancia
    const Carattere *piccolo_ = nullptr, *medio_ = nullptr;
    Tela strato_;
    mutable std::unique_ptr<std::array<Tela, 2>> scure_;   // di notte si dipinge prima qui: tutto, e tutto meno quello che sta davanti ai quadranti
    std::vector<std::uint8_t> maschera_;
};

}  // namespace octane
