#pragma once
// Il posto di guida, come in Street Rod: cornice dei vetri, plancia, strumenti, volante, specchietto. Ogni auto ha il suo, in data/abitacoli/<id>.toml.
// La parte ferma si dipinge una volta sola e copre il mondo: i pixel che nasconde non vengono nemmeno calcolati.

#include <cstdint>
#include <string>
#include <vector>

#include "grafica/caratteri.hpp"
#include "grafica/modello_auto.hpp"
#include "grafica/resa.hpp"

namespace octane {

class Abitacolo {
public:
    static Abitacolo carica(const std::string& percorso, const Carattere& piccolo, const Carattere& medio);   // lancia std::runtime_error

    struct Lettura {                    // quello che serve al disegno, già in unità da cruscotto
        double mph = 0, giri = 0, rosso = 5000, benzina = 1, acqua = 0.5, olio = 0.5, ampere = 0.5;   // gli ultimi quattro 0..1
        double volante = 0;             // rad, + a sinistra
        int marcia = 1;
        bool automatico = false;
        float oscilla = 0;              // rad: i dadi appesi allo specchietto
        std::string sinistra, centro, destra;   // la riga in basso
    };

    const std::uint8_t* maschera() const { return maschera_.data(); }
    void disegna(Tela& t, const Lettura& l, const Tela& specchio) const;

    float cx = 430, cy = 205, focale = 620;     // dove cade lo sguardo e quanto si vede
    V3 occhio{0, 0, 0};                         // m, spostamento degli occhi rispetto a quelli del modello: avanti, a sinistra, in alto
    Rettangolo specchio{700, 56, 186, 54};      // il vetro dello specchietto

private:
    enum class Tipo : std::uint8_t { velocita, giri, benzina, acqua, olio, ampere, orologio };
    struct Strumento { Tipo tipo; int x, y, r; double massimo; };
    struct Vetro { std::vector<Punto2> contorno; std::string cornice; float spessore; };

    void dipingi(const Carattere& piccolo, const Carattere& medio);
    void quadrante(Tela& t, const Strumento& s, const Carattere& c) const;
    static double angolo(const Strumento& s, double frazione);

    std::vector<Vetro> vetri_;
    std::vector<Strumento> strumenti_;
    Rettangolo gruppo_{}, cassetto_{}, radio_{};
    std::string plancia_ = "nero", gruppo_materia_ = "nero", corona_ = "nero", razze_materia_ = "cromo", stemma_ = "V8", scritta_;
    int sopra_ = 348, sotto_ = 470;             // y del bordo alto della plancia e del bordo basso della fascia
    int volante_x_ = 400, volante_y_ = 500, volante_r_ = 190, volante_s_ = 10, razze_ = 3, fori_ = 0;
    float razze_giro_ = 0;                      // rad
    Punto2 leva_{0, 0};
    std::array<float, 3> esterno_{0, 0, 0};     // specchietto sulla porta: x, y, raggio
    bool dadi_ = false, clacson_ = false;
    const Carattere *piccolo_ = nullptr, *medio_ = nullptr;
    Tela strato_;
    std::vector<std::uint8_t> maschera_;
};

}  // namespace octane
