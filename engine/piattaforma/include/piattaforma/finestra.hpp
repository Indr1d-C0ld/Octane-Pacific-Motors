#pragma once
// Finestra SDL3: porta la tela 960x540 sullo schermo, grande quanto si vuole. Ripresa da Prizrak.

#include <array>
#include <cstdint>
#include <string>
#include <vector>

struct SDL_Window;
struct SDL_Renderer;
struct SDL_Texture;
union SDL_Event;

namespace octane {

class Tela;
class Palette;

// Come si vede: tutto si cambia mentre il gioco va
struct Aspetto {
    enum Riempimento { in_proporzione, stirata, multipli_interi };
    enum Pixel { puliti, netti, morbidi };
    bool intero = false, vsync = true;
    int schermo = 0;                                // quale, se ce n'è più d'uno; quelli che non ci sono valgono il principale
    int misura = 0;                                 // della finestra: automatica, 960, 1440, 1920, ingrandita
    int riempimento = in_proporzione, pixel = puliti, righe = 0;
    double luminosita = 1, contrasto = 1, saturazione = 1, gamma = 1;
    int occhi = 0;                                  // 0 come sono; 1 rosso, 2 verde, 3 blu debole
    bool operator==(const Aspetto&) const = default;
};

// Dove finisce l'immagine in una finestra di quella misura
struct Riquadro { float x = 0, y = 0, w = 0, h = 0; };
Riquadro riquadro(int largo, int alto, int riempimento);
std::uint32_t corretto(std::uint32_t argb, const Aspetto& a);   // un colore della tavolozza dopo luminosità, contrasto e il resto

class Finestra {
public:
    explicit Finestra(const std::string& titolo, const Aspetto& a = {});   // lancia std::runtime_error
    ~Finestra();
    Finestra(const Finestra&) = delete;
    Finestra& operator=(const Finestra&) = delete;

    void aspetto(const Aspetto& a);                 // cambia solo quello che è diverso
    const Aspetto& aspetto() const { return a_; }
    static int schermi();                           // quanti ce ne sono
    void limite(int quadri) { limite_ = quadri; }   // al secondo; zero: nessuno
    void presenta(const Tela& t, const Palette& p);
    void sulla_tela(SDL_Event& e) const;            // porta le coordinate del mouse ai pixel della tela
    void puntatore(bool si);
    struct Copia { int w = 0, h = 0; std::vector<std::uint32_t> argb; };
    void copia(Copia* dove) { copia_ = dove; }      // per le prove: a ogni quadro ci finisce quello che va sullo schermo, pixel per pixel
    static double secondi();                        // orologio monotono

private:
    void metti_finestra();
    void rifai_ingrandita(int k);                   // la tela a multipli interi, da cui si scende sfumando appena
    SDL_Window* finestra_ = nullptr;
    SDL_Renderer* renderer_ = nullptr;
    SDL_Texture *trama_ = nullptr, *ingrandita_ = nullptr;
    int volte_ = 0, limite_ = 0;
    double ultimo_ = 0;
    bool puntatore_ = true;
    Copia* copia_ = nullptr;
    Aspetto a_;
    std::vector<std::uint32_t> argb_;
};

}  // namespace octane
