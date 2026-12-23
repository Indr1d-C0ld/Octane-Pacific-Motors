#pragma once
// La Pacific Dragstrip al tramonto: due corsie dritte, il parapetto bianco e rosso, le tribune, l'albero di partenza e il portale dell'arrivo. Stessa mano
// della Litoranea: fondale, strada a strisce, sprite. Il sole scende in fondo alla pista; di fianco si guardano le tribune e la luna che sorge.

#include <memory>

#include "grafica/luogo.hpp"

namespace octane {

class Pista : public Luogo {
public:
    Pista(const Percorso& p, std::uint32_t seme);
    void carica_sprite(const std::string& cartella) override;
    void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const override;
    void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const override;
    void segnali(const Segnali& s) override { segnali_ = s; }
    void albero_di_fronte(Tela& t, int x, int y, float misura) const;    // per i riquadri: il piede in (x, y)

    static constexpr float PARTENZA = 90.0f, QUARTO = 402.336f;      // m lungo la pista: la fotocellula della linea, e quanto c'è fino all'arrivo
    static constexpr float CORSIA = 2.49f, PARAPETTO = 6.9f;         // scarto delle due corsie e dei due parapetti
    static constexpr float ALBERO = PARTENZA + 9.0f;                 // dove sta il semaforo, fra le corsie
    enum Lampada { rossa, verde, gialla_5, gialla_4, gialla_3, gialla_2, gialla_1, in_posizione, quasi };

private:
    struct Cosa { float s, d, z; std::string nome; int id = -1, altra = -1; bool specchiata = false; };   // altra: il secondo disegno, se si muove

    void arreda();
    void riga(Tela& t, const Sguardo& g, int y, float xc, float verso_k, float s, float passo_s, float misura) const;
    void parapetto(Tela& t, const Sguardo& g, float d) const;
    void metti(Tela& t, const Cosa& c, const Sguardo& g, double tempo, const Tinte& ombra) const;
    void lampade(Tela& t, float x, float y, float misura) const;     // x, y: il piede dell'albero
    int disegno(const Cosa& c, double tempo) const;

    const Percorso& p_;
    std::uint32_t seme_;
    std::vector<Cosa> fuori_, dentro_;                   // oltre i parapetti e in mezzo alla pista, in ordine di s
    struct Disegni { FoglioCose foglio, paesaggio; Immagine fondale; };
    std::shared_ptr<const Disegni> d_;                           // gli stessi per tutte le piste aperte: sono sei milioni di pixel
    int albero_ = 0, albero_fianco_ = 0;
    Segnali segnali_;
    static constexpr float SOLE = -0.25f;                // rad: il fondale è dipinto con il sole nel mezzo, che sta a destra dell'arrivo
};

}  // namespace octane
