#pragma once
// La Collina: mezzo miglio fra i pozzi di petrolio, con un dosso vero a 500 metri. È l'ora blu: chi sale vede solo asfalto e cielo, e in cima gli si apre
// davanti la città accesa. Il terreno si dipinge come quello del Passo (grafica/terreno.hpp); pozzi, torri, gente e auto sono sprite.

#include <array>
#include <memory>
#include <string>
#include <vector>

#include "grafica/terreno.hpp"

namespace octane {

class Collina : public Versante {
public:
    static constexpr const char* NOME = "collina";
    // La strada, la partenza e l'arrivo, senza tornanti né barili. Lancia std::runtime_error se il file non va
    struct Strada { Montagna::Giornata giornata; float dosso = 0; };   // dosso: m lungo la strada
    static Strada leggi(const std::string& cartella_luoghi);

    explicit Collina(const Strada& s);
    void carica_sprite(const std::string& cartella) override;
    void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const override;
    void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const override;
    void segnali(const Segnali& q) override { segnali_ = q; }
    Gobba gobba(float s, float centro) const override;
    float dosso() const { return dosso_; }

    static constexpr float FILO_GUARDRAIL = 5.75f, LINEA = 3.95f;

private:
    struct Cosa {
        V3 p; float s = 0, d = 0;
        std::string nome; bool specchiata = false;
        float ritmo = 0;                                     // fotogrammi al secondo; il nome finisce con _ e i disegni si chiamano _0, _1…
        int id = -1, quanti = 1; float mezza = 3;            // m
    };
    struct Disegni { FoglioCose cose; Immagine cielo, valle; std::array<Immagine, 4> suoli; std::array<std::array<Tinte, 4>, 3> toni; std::array<Tinte, 4> aria; };
    struct Terra;

    void arreda();
    static void modella(const Percorso& p, float dosso, Rilievo::Cella& c, float x, float y, float s, float d);
    std::uint8_t piano(float s, float d, float qs, float qd, float lontano, bool tinte = true) const;   // il colore della strada, della banchina e della spianata
    bool guardrail(float s, bool sinistra) const;
    void fascia(Tela& t, const Sguardo& g, const std::int16_t* fondi, float s0, bool sinistra) const;
    void incolla_cosa(Tela& t, const Cosa& c, const Sguardo::Punto& q, double tempo, const Tinte& ombra) const;
    void cifre(Tela& t, float x, float y, float misura) const;
    int fotogramma(const Cosa& c, double tempo) const;

    float dosso_;
    std::vector<Cosa> cose_;
    std::vector<std::array<float, 2>> lampioni_;             // s, d: sotto c'è una pozza di luce
    Segnali segnali_;
    std::shared_ptr<const Disegni> d_;
    int via_[4]{};
};

}  // namespace octane
