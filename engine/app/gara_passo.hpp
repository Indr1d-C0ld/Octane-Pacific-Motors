#pragma once
// La corsa sul Passo, sulla Collina, all'Acquedotto e sul Passo Alto: dal via all'arrivo, 1.350 metri di tornanti, mezzo miglio con un dosso in mezzo, 1.800 metri con due varchi o 1.550 in cresta fra il ghiaccio, da soli o contro un rivale. Vince chi arriva prima. Chi finisce di sotto
// viene tirato su e riparte da fermo; chi parte prima del via paga due secondi. Il tempo di riferimento è quello della pattuglia della Stradale.

#include <array>
#include <optional>
#include <string>

#include "gara.hpp"
#include "monte.hpp"
#include "grafica/acquedotto.hpp"
#include "grafica/collina.hpp"
#include "grafica/passo.hpp"
#include "grafica/passoalto.hpp"

namespace octane {

// Il foglio di corsa di uno dei due. Tempi in secondi dal via; zero se non ci è arrivato
struct FoglioPasso {
    bool partito = false, falsa = false, pulita = true;       // pulita: non ha toccato niente e nessuno
    double reazione = 0, arrivo = 0;
    std::array<double, 3> intertempi{};                       // a un quarto, a metà, a tre quarti
    double kmh_max = 0, tornante_max = 0;                     // la velocità minima tenuta in un tornante, nel migliore
    double indietro = 0;                                      // m: quanto è stato dietro, al massimo
    int tornanti = 0, voli = 0, soccorsi = 0, barili_presi = 0, barili_schivati = 0;
    // sul dosso della Collina: a quanto ci è passato, e il volo più lungo
    double dosso_kmh = 0, volo_m = 0, volo_s = 0, volo_alto = 0;
    double botta = 0;                                         // la ricaduta: quante volte il suo peso è arrivato sulle ruote
    // ai due varchi dell'Acquedotto: a quanto ci è passato, e i secondi che gli sono costati
    std::array<double, 2> varco_kmh{}, multa{};
    double bagnato_kmh = 0;                                   // la velocità più alta tenuta in mezzo a una pozza, o sul ghiaccio
    // sul Passo Alto: quante volte ha urtato un riparo, la roccia o un barile (non l'altra auto), quante lastre ha preso, quanto battistrada ha lasciato per strada (per cento), e i secondi che gli sono costati
    int urti = 0, lastre = 0;
    double usura = 0, pena_urti = 0, pena_usura = 0;
    double pene() const { return multa[0] + multa[1] + pena_urti + pena_usura; }
    double tempo() const { return arrivo > 0 ? arrivo + (falsa ? PENALE : 0) + pene() : 0; }
    static constexpr double PENALE = 2, PENA_URTO = 2;
    // Chi passa un varco sopra il limite paga tre secondi, e uno ogni dieci km/h di troppo
    // Sul Passo Alto un gommista misura il battistrada alla partenza e all'arrivo. Quanto se ne va dipende da quanto le gomme hanno strisciato (MJ) e da quanto pesa l'auto, in per cento del battistrada nuovo;
    // chi passa il limite del giorno paga tre secondi, e due ogni punto di troppo
    static constexpr double PUNTI_MJ = 13.0;                  // per cento a MJ, per un'auto da 1.500 kg
    static double usura_di(double mj, double massa) { return PUNTI_MJ * mj * 1500 / massa; }
    static double pena_gomme(double usura, int limite) { return limite > 0 && usura > limite ? 3 + 2 * (usura - limite) : 0; }
    static double multa_per(double kmh, int limite) { return kmh > limite ? 3 + 0.1 * (kmh - limite) : 0; }
};

class GaraPasso : public Direttore {
public:
    enum class Fase { in_linea, braccia, corsa, frenata, finita };

    static constexpr int ALTO = 4000;                        // più il codice: la strada è il Passo Alto, e `salita` vuol dire verso est
    static constexpr int ACQUEDOTTO = 2000;                  // più il codice del giorno: la strada è l'Acquedotto
    static constexpr int COLLINA = -1;                        // al posto del codice del giorno: la strada è la Collina, che è una sola
    // sua: chi corre contro, nessuno se si corre contro il tempo. curve e mano: come guida. seme: stessa corsa, stesso seme, stesso risultato
    GaraPasso(const Allestimento& mia, const std::optional<Allestimento>& sua, double curve, const Mano& mano, int codice, bool salita, std::uint32_t seme);

    void avanza(double dt, const ComandiGiocatore& g, bool molla);   // molla: si è appena lasciata la frizione
    void disegna(Tela& t, const std::string& nome_rivale, bool strumenti = true);
    void stradale(const TempoMonte& t) { stradale_ = t; }     // il tempo da battere, quando si sa

    Guida& guida() { return guida_; }
    const Guida& guida() const { return guida_; }
    const Montagna::Giornata& giornata() const { return guida_.versante()->giornata(); }
    bool collina() const { return guida_.collina() != nullptr; }
    bool acquedotto() const { return guida_.acquedotto() != nullptr; }
    bool alto() const { return guida_.passo_alto() != nullptr; }
    std::string verso() const { return collina() || acquedotto() ? "" : alto() ? giornata().salita ? " EST" : " OVEST" : giornata().salita ? " SU" : " GIÙ"; }
    Fase fase() const { return fase_; }
    bool finita() const { return fase_ == Fase::finita; }
    const FoglioPasso& mio() const { return fogli_[0]; }
    const FoglioPasso& suo() const { return fogli_[1]; }
    bool vinta() const;                                       // da soli: arrivato prima della Stradale, se si sa quanto ci mette
    double orologio() const { return std::max(0.0, t_ - via_); }
    double media() const { return mio().arrivo > 0 ? static_cast<double>(giornata().arrivo - giornata().partenza) / mio().arrivo * 3.6 : 0; }
    double volo_di_un_barile() const;                         // m: il più lontano di quelli presi da chi gioca
    int aiuti_usati() const { return aiuto_; }                // il livello più comodo tenuto in corsa: 2 se si è guidato sempre da esperti
    bool dal_posto_di_guida() const { return dentro_; }       // dal via all'arrivo
    void salta() { if (fase_ == Fase::frenata) fase_ = Fase::finita; }
    void soccorso();                                          // chi si è messo male si fa tirare su: costa tempo
    std::string messaggio() const;
    QuadroSonoro suono() const;
    // Per le prove e le foto: anche l'auto di chi gioca la guida uno scalatore
    ComandiGiocatore da_sola(double curve);

private:
    void prima(ComandiGiocatore& miei, ComandiGiocatore& suoi) override;
    void dopo() override;
    void segui(std::size_t k, Mezzo& m);
    void vola(std::size_t k, const Mezzo& m, float da, float a);   // il dosso, il volo e la ricaduta
    void annota(const std::string& s, double quanto = 2.6) { detto_ = s, detto_fino_ = t_ + quanto; }

    Guida guida_;
    Mano mano_;
    std::optional<Scalatore> lui_, io_;
    TempoMonte stradale_;
    Fase fase_ = Fase::in_linea;
    double t_ = 0, braccia_ = 0, via_ = 0, stacco_suo_ = 0, regime_mio_ = 0, regime_suo_ = 0, fine_ = 0, detto_fino_ = 0, fermo_ = 0;
    std::array<FoglioPasso, 2> fogli_{};
    std::array<float, 2> s_{};                                // il muso, m lungo la strada, al passo di prima
    std::array<double, 2> giu_{}, minima_{};                  // da quanto è di sotto, s; la velocità più bassa nel tornante che sta facendo
    std::array<std::size_t, 2> tornante_{}, barile_{};        // il prossimo
    struct Volo { int quanti = 0; double alto = 0, dopo = 9; bool migliore = false; };
    std::array<Volo, 2> voli_{};
    std::array<int, 2> visti_{};                              // gli urti già contati
    std::array<unsigned, 2> gelo_{};                          // le lastre già prese, una per bit
    int gomme_dette_ = 0;                                     // 1 quando si è avvisato che il limite è vicino, 2 quando è passato
    std::array<int, 2> lampade_{};                            // dei due varchi: 0 spente, 1 verdi, 2 rosse
    int cifra_ = -1;                                          // quello che segna il tabellone
    std::string detto_;
    int aiuto_ = 2;
    bool molla_ = false, dentro_ = true, c_e_rivale_;
};

// La strada vista dall'alto, come su una carta topografica: tornanti, barili, partenza e arrivo. s_mio e s_suo negativi: nessuno
void pianta(Tela& t, const Rettangolo& r, const Montagna::Giornata& g, float s_mio, float s_suo, const std::vector<Barile>* barili = nullptr);

// L'Acquedotto dall'alto, sdraiato: la strada, le arcate, i due varchi, le pozze e i barili
void pianta_del_canale(Tela& t, const Rettangolo& r, const Montagna::Giornata& g, float y, float s_mio, float s_suo, const Carattere* scrivi, const std::vector<Barile>* barili = nullptr);

// La Collina di profilo: la salita, il dosso, la discesa
void profilo(Tela& t, const Rettangolo& r, const Montagna::Giornata& g, float dosso, float s_mio, float s_suo);

}  // namespace octane
