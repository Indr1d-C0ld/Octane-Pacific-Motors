#pragma once
// Una strada di montagna sorteggiata: tornanti, curve, pendenze e barili nascono da un numero. Lo stesso numero dà sempre la stessa strada, in salita come
// in discesa. Le misure fra cui sorteggiare stanno in data/luoghi/passo.toml.

#include <array>
#include <cstdint>
#include <string>
#include <vector>

#include "grafica/percorso.hpp"

namespace octane {

class Montagna {
public:
    static Montagna carica(const std::string& file);             // lancia std::runtime_error

    struct Barile { float s, d; };                               // m lungo la strada e scarto dall'asse
    struct Tornante { float s, raggio; };                        // m: il punto di mezzo, e il raggio dell'asse
    struct Varco { float s; int kmh; };                          // m, e la velocità da non superare: sull'Acquedotto
    // m: il punto di mezzo, e quanto è lunga di qua e di là. Con `larga` è una lastra di ghiaccio, che sta tutta a `d` dall'asse e di fianco lascia l'asciutto
    struct Pozza { float s, mezza, d = 0, larga = 0; };
    struct Giornata {
        int codice = 0;
        bool salita = true;
        Percorso strada;
        float partenza = 0, arrivo = 0;                          // m lungo la strada
        std::vector<Barile> barili;                              // in ordine, come i tornanti
        std::vector<Tornante> tornanti;
        std::vector<Varco> varchi;
        std::vector<Pozza> pozze;
        bool fondo = false;                                      // l'aderenza la dice la giornata, con tiene(): c'è acqua, o ghiaccio
        float scivola = 0.34f, fuori = 0.84f;                    // quanta tenuta toglie il bagnato, e quanta ne resta fuori dalla corsia
        float aria = 1, gradi = 20;                              // densità rispetto al mare, °C
        int usura = 0;                                           // per cento di gomma che si può consumare; zero: nessuno la misura
        float bagnato(float s, float d) const;                   // da 0, asciutto, a 1
        float tiene(float s, float d) const;                     // l'aderenza del fondo: 1 asfalto asciutto. Vale se c'è `fondo`
    };
    Giornata traccia(int codice, bool salita) const;             // codice da 0 a 999

    static constexpr float MONTE = 1.5707963f;                   // rad: da che parte sale il monte. Il sole tramonta dall'altra
    static int codice_di(std::uint32_t seme, int giorno) { return static_cast<int>((seme + static_cast<std::uint32_t>(giorno) * 137u) % 1000u); }   // come in gioco/passo.py

    std::string nome;
    float lunga = 1350, coda = 210, quota = 548.64f, dislivello = 91.44f, corsia = 3.35f, banchina = 1.2f;
    std::array<int, 2> tornanti{3, 5}, barili{3, 6};
    std::array<float, 2> raggio{18, 30}, traversa{2, 12}, pendenza{5, 9.5f}, pendenza_tornante{3, 5};   // m, gradi in salita di ogni traversa, per cento
};

}  // namespace octane
