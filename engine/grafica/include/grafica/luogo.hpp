#pragma once
// Un posto dove si guida, visto dall'esterno e dal posto di guida. La Litoranea e la pista sono due luoghi: chi guida non sa quale dei due sta disegnando.

#include <array>
#include <functional>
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

class Luogo {
public:
    virtual ~Luogo() = default;
    virtual void carica_sprite(const std::string& cartella) = 0;     // data/sprite: serve solo a chi disegna

    // Un'auto da incollare al suo posto fra gli altri sprite. `fondo`: la riga da cui un dosso la nasconde
    struct Comparsa {
        float s; std::function<void(Tela&, int fondo)> incolla;
        bool oltre = false;                                          // di fianco, dall'altra parte della mezzeria
        float d = 0, mezza = 3.2f;                                   // scarto dall'asse e quanto è profonda, m: serve dove la strada torna su sé stessa
    };
    // s: dov'è chi guarda, lungo la strada
    virtual void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const = 0;
    // Di fianco: la strada è una striscia orizzontale e il mondo scorre dietro. d_occhio: lo scarto di chi guarda, + da sinistra, - da destra
    virtual void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> auto_in_scena) const = 0;

    // Quello che ferma le auto, per chi prepara gli urti: è quello che si disegna
    struct Bordo { int id; float d; bool guardrail; float da, a; bool pietra = false; };  // scarto della faccia verso la strada, m; altrimenti è una scarpata o un parapetto di pietra; tratto lungo la strada
    const std::vector<Bordo>& bordi() const { return bordi_; }

    // Di che cosa è fatto il fondo, dove non è una strada con le banchine di terra. tiene: 1 asfalto asciutto; negativo: decide chi guida. mosso: quanto è irregolare
    struct Suolo { float tiene = -1, mosso = 1; };
    virtual Suolo suolo(float, float) const { return {}; }
    // Pilastri e altra roba piantata in terra che ferma l'auto: un cerchio
    struct Ostacolo { float s, d, raggio; };
    virtual std::vector<Ostacolo> ostacoli() const { return {}; }

    // Come ci si guida e da dove si guarda
    struct Ripresa {
        float corsia_mia, corsia_sua;                                // scarto dall'asse, m
        float fianco;                                                // m fra chi guarda di fianco e la corsia di chi gioca
        float insegue;                                               // chi sta dietro: quanta parte dello scarto dell'auto segue. 1 le sta in coda, 0 resta in mezzo alla strada
        float fuori_destra, fuori_sinistra;                          // oltre, l'auto è persa
        bool sempre_da_destra = false;                               // di fianco si guarda da destra anche quando si è soli
    };
    const Ripresa& ripresa() const { return ripresa_; }

    // Quello che cambia durante una gara. Lampade per corsia (destra, sinistra), un bit ciascuna, dal basso: rossa, verde, cinque gialle, in posizione, quasi in posizione
    // `via`: chi dà la partenza a braccia, sul Passo: negativo non c'è, 0 aspetta, 1 braccia alzate, 2 via
    // `cifra`: i km/h del tabellone dopo il dosso, sulla Collina; negativa se è spento
    // `varchi`: le lampade dei varchi, sull'Acquedotto: 0 spente, 1 verdi, 2 rosse
    struct Segnali { std::array<unsigned, 2> lampade{}; float folla = 0; int via = -1, cifra = -1; std::array<int, 2> varchi{}; };
    virtual void segnali(const Segnali&) {}

    // Di notte: i fari delle auto, da impostare prima di disegnare, e quanta luce c'è in un punto. -1 è giorno; 0 solo la luna, poi 1, 2 e 3 sempre più in piena luce
    struct Faro { V3 p; float dir = 0, pende = 0; };                 // fra i due fanali, nel mondo; rad: dove puntano, e quanto in su
    virtual void fari(const std::vector<Faro>&) {}
    virtual int chiaro(const V3&) const { return -1; }
    virtual const Tinte* luce(int) const { return nullptr; }         // le tinte di quella luce, per chi incolla le sue cose; di giorno niente
    // L'aria di quassù: densità rispetto al mare, e gradi
    struct Aria { float densa = 1, gradi = 20; };
    virtual Aria aria() const { return {}; }

    // Di fianco, dove la strada è curva come un dosso: di quanto sta più su, a `s`, della tangente in `centro`, m, e quanto pende rispetto a quella
    struct Gobba { float su = 0, pende = 0; };
    virtual Gobba gobba(float, float) const { return {}; }

protected:
    explicit Luogo(Ripresa r) : ripresa_(r) {}
    std::vector<Bordo> bordi_;                                       // in ordine lungo la strada
    Ripresa ripresa_;
};

// Un tratto orizzontale fra due x qualunque, tagliato sul campo
void striscia(std::uint8_t* r, const Rettangolo& c, float a, float b, std::uint8_t col);
// Il cielo dipinto, largo un giro intero, con il sole nel mezzo: un radiante vale una focale di pixel, e i pixel non si stirano mai
void stendi_fondale(Tela& t, const Immagine& fondale, const Sguardo& g, float sole, bool sotto = false);   // sotto: quello che si vede dall'orizzonte in giù; l'ultima riga si ripete

}  // namespace octane
