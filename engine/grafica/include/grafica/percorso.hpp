#pragma once
// L'asse di una strada: posizione, direzione, curvatura, pendenza e inclinazione lungo la distanza. Lo leggono sia il disegno sia chi prepara il
// fondo per la fisica. Assi del mondo: x e y in piano, z in alto; lo scarto laterale è positivo a sinistra.

#include <string>
#include <vector>

#include "grafica/mate3.hpp"

namespace octane {

class Percorso {
public:
    static Percorso carica(const std::string& percorso);   // lancia std::runtime_error

    struct Sezione { V3 p; float dir = 0, curva = 0, pendenza = 0, inclinazione = 0; };   // rad, 1/m, rad, rad (+ lato sinistro più alto)
    Sezione in(float s) const;
    V3 punto_a(float s, float d) const;                     // sul piano della strada
    struct Posto { float s, d; };
    Posto proietta(float x, float y, float s_vicino) const;
    float lunghezza() const { return static_cast<float>(sezioni_.size() - 1) * PASSO_ASSE; }
    float raccolta(float s) const;                          // curvatura media su un tratto lungo: serve a non piegare il terreno su sé stesso

    std::string nome;
    float corsia = 3.45f, banchina = 1.5f;

private:
    static constexpr float PASSO_ASSE = 1.0f;
    std::vector<Sezione> sezioni_;
    std::vector<float> raccolta_;
};

}  // namespace octane
