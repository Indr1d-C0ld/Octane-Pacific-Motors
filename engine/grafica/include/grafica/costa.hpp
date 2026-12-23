#pragma once
// La Litoranea come la disegnavano i giochi del 1990: un fondale dipinto che scorre con la direzione, il mare a righe, la strada a strisce una riga alla
// volta, e sopra gli sprite dal più lontano al più vicino. Niente poligoni: la profondità la fanno la prospettiva delle strisce e la misura degli sprite.

#include <functional>
#include <span>
#include <string>
#include <vector>

#include "grafica/foglio.hpp"
#include "grafica/percorso.hpp"
#include "grafica/tela.hpp"

namespace octane {

// Da dove si guarda. Lo sguardo è sempre orizzontale; se la strada sale, a spostarsi è la riga dell'orizzonte
struct Sguardo {
    V3 pos;                      // nel mondo
    float dir = 0;               // rad
    float focale = 800, cx = 480, orizzonte = 156;
    Rettangolo campo{0, 0, LARGHEZZA_TELA, ALTEZZA_TELA};

    struct Punto { float x, y, misura, lontano; };   // schermo, px per metro, m
    Punto proietta(V3 p) const {
        const float c = std::cos(dir), s = std::sin(dir), dx = p.x - pos.x, dy = p.y - pos.y, z = dx * c + dy * s, m = focale / std::max(z, 0.05f);
        return {cx + (dx * s - dy * c) * m, orizzonte + (pos.z - p.z) * m, m, z};
    }
};

class Costa {
public:
    Costa(const Percorso& p, std::uint32_t seme);
    void carica_sprite(const std::string& cartella);     // data/sprite: serve solo a chi disegna

    // Un'auto da incollare al suo posto fra gli altri sprite. `fondo`: la riga da cui un dosso la nasconde
    struct Comparsa { float s; std::function<void(Tela&, int fondo)> incolla; };
    // s: dov'è chi guarda, lungo la strada
    void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const;
    // Di fianco, come una gara sui 402 metri: la strada è una striscia orizzontale e il mondo scorre dietro. d_occhio: lo scarto di chi guarda, + dal monte, - dal mare
    void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const;

    // I bordi della strada, per chi prepara gli urti: sono gli stessi che si disegnano
    struct Tratta { float da, a; };                      // m lungo la strada
    static constexpr float FILO_GUARDRAIL = -5.55f;      // scarto laterale della faccia verso la strada
    static constexpr float FILO_SCARPATA = 7.2f;         // dove la parete dello scavo sporge abbastanza da fermare un'auto
    const std::vector<Tratta>& guardrail() const { return guardrail_; }   // in ordine, separate dai varchi

private:
    struct Cosa { float s, d, z; std::string nome; int id = -1; bool specchiata = false; };
    struct Stazione { float s, x, y, misura, k; int fondo; };   // una sezione della strada vista da qui; k: px per metro lungo la riga, negativo se si guarda all'indietro

    void arreda();
    void cielo(Tela& t, const Sguardo& g, double tempo, const Tinte& ombra) const;
    void mare(Tela& t, const Sguardo& g, double tempo) const;
    void riga(Tela& t, const Sguardo& g, int y, float xc, float verso_k, float s, float misura) const;
    void segni(Tela& t, const Sguardo& g, float s, const std::vector<Stazione>& st) const;
    void fascia(Tela& t, const Sguardo& g, float s0, float s1, int fondo) const;
    void fili(Tela& t, const Sguardo& g, float s, float verso) const;
    void metti(Tela& t, const Cosa& c, const Sguardo& g, int fondo, const Tinte& ombra) const;

    const Percorso& p_;
    std::uint32_t seme_;
    std::vector<Tratta> guardrail_;
    std::vector<Cosa> cose_;                             // in ordine di s
    std::vector<float> pali_;                            // s dei pali del telefono
    FoglioCose foglio_;
    Immagine fondale_;
    int faro_ = 0, barche_[2]{}, gabbiani_[2]{};
    static constexpr float SOLE = -0.25f;                // rad: dove tramonta
};

}  // namespace octane
