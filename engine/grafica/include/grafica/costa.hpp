#pragma once
// La Litoranea come la disegnavano i giochi del 1990: un fondale dipinto che scorre con la direzione, il mare a righe, la strada a strisce una riga alla
// volta, e sopra gli sprite dal più lontano al più vicino. Niente poligoni: la profondità la fanno la prospettiva delle strisce e la misura degli sprite.

#include <string>
#include <vector>

#include "grafica/luogo.hpp"

namespace octane {

class Costa : public Luogo {
public:
    Costa(const Percorso& p, std::uint32_t seme);
    void carica_sprite(const std::string& cartella) override;
    void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const override;
    // Come una gara sui 402 metri. d_occhio: + dal monte, - dal mare
    void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const override;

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
