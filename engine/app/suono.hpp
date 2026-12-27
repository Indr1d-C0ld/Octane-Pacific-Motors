#pragma once
// Il suono, calcolato e non registrato. Ogni scoppio parte quando il suo cilindro apre lo scarico, nell'ordine d'accensione vero di quel motore e nel tubo
// della sua bancata: è da lì che viene il borbottio di un V8 americano. Il regime è quello del nucleo, passo per passo.
// Qui non c'è SDL: la sintesi riempie un blocco di campioni e si può provare senza scheda audio.

#include <array>
#include <cstdint>
#include <mutex>
#include <string>
#include <vector>

namespace octane {

// La voce di un motore: quello che la distingue dalle altre
struct Voce {
    std::string scoppi = "DSDDSDSS";            // la bancata di ogni scoppio, nell'ordine d'accensione: D destra, S sinistra
    int scarico = 0;                            // 0 di serie, un tubo con il silenziatore; 1 doppio; 2 aperto
    int camme = 0;                              // più sono spinte, più il minimo zoppica
    bool compressore = false;
    double litri = 4.7;
    bool aria = false;                          // raffreddato ad aria: niente acqua che smorza, e una ventola che ulula con i giri
};

struct SuonoAuto {
    Voce voce;
    double omega = 0, minimo = 60, massimo = 600;   // rad/s
    double carico = 0;                          // 0–1: quanto spinge
    bool acceso = false;
    double gomme = 0;                           // 0–1: quanto stridono
    double turbina = 0;                         // 0–1: quanto spinge il turbo
    double volume = 1, lato = 0, altezza = 1;   // lontananza, da che parte (-1 sinistra, +1 destra), effetto Doppler
    bool dentro = false;                        // si ascolta dal posto di guida
};

struct QuadroSonoro {
    std::array<SuonoAuto, 2> auto_{};           // chi gioca e il rivale
    double vento = 0;                           // m/s
    double folla = 0;                           // 0–1
    double mare = 0;                            // 0–1
    int rintocchi = 0;                          // quanti finora: quando cresce suona il campanello degli obiettivi
    int urti = 0;                               // quanti finora: quando cresce si sente il colpo
    double colpo = 0;                           // m/s dell'ultimo
};

// Quanto si sente ogni famiglia di suoni: 1 è com'è nato
struct Volumi {
    float generale = 1, motore = 1, soffio = 1, gomme = 1, vento = 1, urti = 1, rivale = 1, folla = 1, mare = 1, campanello = 1;
    bool stereo = true;
};

class Sintesi {
public:
    static constexpr int CAMPIONI = 48000;      // al secondo
    void ricevi(const QuadroSonoro& q);         // dal filo del gioco
    void suona(float* stereo, int coppie);      // dal filo audio: sinistra, destra, sinistra…
    void volumi(const Volumi& v);

private:
    struct Tubo {                               // una colonna di gas: l'onda torna indietro capovolta dalla bocca aperta
        std::array<float, 2048> linea{};
        std::size_t i = 0;
        float fondo = 0, p1 = 0, p2 = 0, dc = 0;
        float passa(float x, float lungo, float ritorno, float taglio);
    };
    struct Motore {
        double fase = 0, omega = 0, carico = 0;
        float volume = 0, lato = 0, altezza = 1, gomme = 0, dentro = 0;
        std::array<Tubo, 2> tubi;
        std::array<float, 16> forza{};          // ogni scoppio è un po' diverso dal precedente
        int ultimo = -1;
        float aspira1 = 0, aspira2 = 0, cassa1 = 0, cassa2 = 0, soffio = 0, scoppietto = 0;
        double fischio = 0, vibra = 0, stride = 0, pale = 0, sibilo = 0;
        float turbina = 0;
        float r1 = 0, r2 = 0;
    };
    void motore(Motore& m, const SuonoAuto& a, float scarico, float soffio, float& s, float& d);
    float caso();                               // -1..1

    std::mutex serratura_;
    QuadroSonoro arrivato_, q_;
    static constexpr double VOLUME = 0.64;
    Volumi volumi_, vol_;
    std::array<Motore, 2> motori_;
    std::uint32_t seme_ = 0x9E3779B9u;
    float vento1_ = 0, vento2_ = 0, folla1_ = 0, folla2_ = 0, folla3_ = 0, mare1_ = 0, mare2_ = 0, vento_ = 0, livello_folla_ = 0, livello_mare_ = 0, colpo_ = 0, botto_ = 0, ferro_ = 0, livello_ = 0;
    double onda_ = 0, tonfo_ = 0;
    int urti_ = 0, rintocchi_ = 0;
    double campana_ = 1e9;                      // s dall'ultimo rintocco
    bool primo_ = true;
};

// Un file WAV a 16 bit, stereo
void scrivi_wav(const std::string& percorso, const std::vector<float>& stereo);

}  // namespace octane
