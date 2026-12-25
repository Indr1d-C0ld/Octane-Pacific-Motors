#pragma once
// L'Acquedotto: 1.800 metri nel letto di cemento di un canale, con un acquedotto ad arcate che corre dritto e la strada che ci passa sotto quattro volte.
// Il sole è basso, davanti a destra: le arcate si allungano a terra e la strada attraversa le loro ombre. Il terreno si dipinge come sul Passo e sulla Collina
// (grafica/terreno.hpp). L'acquedotto è un muro vero, bucato: per ogni pixel si cerca dove lo sguardo incontra la pietra, così sotto un arco se ne vede lo spessore.

#include <array>
#include <memory>
#include <string>
#include <vector>

#include "grafica/terreno.hpp"

namespace octane {

class Acquedotto : public Versante {
public:
    // «acquedotto_208»: il codice del giorno sorteggia i limiti dei due varchi, le arcate che gocciolano e i barili
    static std::string nome_di(int codice);
    static bool e_un_acquedotto(const std::string& nome) { return nome.starts_with("acquedotto_"); }
    struct Strada { Montagna::Giornata giornata; float y = 0; std::vector<float> sottopassi; };   // y: dove corre l'acquedotto, nel mondo; sottopassi: m lungo la strada
    static Strada leggi(const std::string& nome, const std::string& cartella_luoghi);             // lancia std::runtime_error se il nome o il file non vanno

    explicit Acquedotto(const Strada& s);
    void carica_sprite(const std::string& cartella) override;
    void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const override;
    void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const override;
    void segnali(const Segnali& q) override { segnali_ = q; }
    Suolo suolo(float s, float d) const override { return {g_.tiene(s, d), 0.5f}; }
    std::vector<Ostacolo> ostacoli() const override { return ostacoli_; }
    void incolla_barile(Tela& t, float x, float y, float misura, bool steso, double giro, bool pieno, const Tinte& ombra, int fondo, const V3& dove) const override;
    const std::vector<float>& sottopassi() const { return sottopassi_; }
    float y() const { return y_; }

    static constexpr float LINEA = 4.35f;                    // m dall'asse: la riga bianca
    static constexpr float SPESSO = 1.5f, ALTO = 17.4f;      // m: metà dello spessore dell'acquedotto, e quanto è alto

private:
    struct Cosa {
        V3 p; float s = 0, d = 0;
        std::string nome; bool specchiata = false;
        float ritmo = 0;                                     // fotogrammi al secondo; il nome finisce con _ e i disegni si chiamano _0, _1…
        int foglio = 0, id = -1, quanti = 1; float mezza = 3;
    };
    struct Pila { float x, mezza, sx, dx; bool bagnata = false; };   // il pilastro: dov'è e metà della larghezza; dove finiscono le sue due mezze arcate, m
    struct Disegni { std::array<FoglioCose, 3> fogli; Immagine cielo; std::array<Immagine, 4> suoli; std::array<std::array<Tinte, 4>, 3> toni; std::array<Tinte, 4> aria; };
    struct Terra;

    void innalza();
    void arreda();
    static bool pieno(const Pila& p, float x, float h);      // c'è pietra, a questo punto della facciata?
    bool in_ombra(float x, float y, float h = 0) const;      // il sole è dietro la pietra?
    const Pila& pila_a(float x) const;
    std::uint8_t piano(float s, float d, float qs, float qd, float lontano) const;
    std::uint8_t facciata(const Pila& p, float x, float h, float grana, int aria, bool al_sole) const;
    std::uint8_t spessore(const Pila& p, float x, float y, float h, float grana, int aria) const;
    void alza(Tela& t, const Sguardo& g, const Tenda& v, const Pila& p) const;
    void dipingi(Tela& t, const Sguardo& g, double tempo, const Tinte& ombra, const std::vector<Comparsa>& scena, float da_vicino) const;
    void incolla_cosa(Tela& t, const Cosa& c, const Sguardo::Punto& q, double tempo, const Tinte& ombra) const;
    int fotogramma(const Cosa& c, double tempo) const;

    float y_ = 0, base_ = 0;
    std::vector<float> sottopassi_;
    std::vector<Pila> pile_;
    std::vector<std::uint16_t> quale_pila_;                  // metro per metro
    std::vector<Cosa> cose_;
    std::vector<Ostacolo> ostacoli_;
    Segnali segnali_;
    std::shared_ptr<const Disegni> d_;
    int barile_ = 0, steso_ = 0, via_[4]{};
};

}  // namespace octane
