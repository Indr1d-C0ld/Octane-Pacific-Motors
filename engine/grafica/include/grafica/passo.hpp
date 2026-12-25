#pragma once
// Il Passo: la strada di montagna dei tornanti. Il terreno è una griglia di quote dipinta colonna per colonna (grafica/rilievo.hpp), perché qui la strada torna
// su sé stessa e da una traversa si vedono le altre; alberi, rocce, gente e auto sono sprite, dal più lontano al più vicino, tagliati da quello che sta davanti.

#include <array>
#include <memory>
#include <string>
#include <vector>

#include "grafica/terreno.hpp"

namespace octane {

class Passo : public Versante {
public:
    // «passo_208_su» o «passo_208_giu»: il codice del giorno e il verso
    static std::string nome_di(int codice, bool salita);
    static bool e_un_passo(const std::string& nome) { return nome.starts_with("passo_"); }   // il Passo Alto è un'altra strada: grafica/passoalto.hpp
    static Montagna::Giornata giornata_di(const std::string& nome, const std::string& cartella_luoghi);   // lancia std::runtime_error se il nome non va

    explicit Passo(const Montagna::Giornata& g);
    void carica_sprite(const std::string& cartella) override;
    void disegna(Tela& t, const Sguardo& g, float s, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const override;
    void disegna_fianco(Tela& t, const Sguardo& g, float s, float d_occhio, double tempo, const Tinte& ombra, std::vector<Comparsa> scena) const override;
    void segnali(const Segnali& q) override { segnali_ = q; }

    enum class Riparo : std::uint8_t { roccia, massi, guardrail, parapetto, varco };
    Riparo riparo(float s, bool sinistra) const { return ripari_[sinistra][static_cast<std::size_t>(std::clamp(s, 0.0f, static_cast<float>(ripari_[0].size()) - 1.0f))]; }
    void incolla_barile(Tela& t, float x, float y, float misura, bool steso, double giro, bool pieno, const Tinte& ombra, int fondo, const V3& dove) const override;
    static bool pieno(const Montagna::Barile& b) { return static_cast<int>(b.s * 7.0f) % 4 == 0; }   // uno su quattro

    static constexpr float FILO_ROCCIA = 4.85f, FILO_GUARDRAIL = 4.75f, LINEA = 3.12f;

protected:
    Passo(const Montagna::Giornata& g, std::uint32_t seme, const std::vector<Rilievo::Piazzola>& spazi);   // solo il terreno e l'asfalto: ripari e arredo li chiama chi costruisce
    struct Cosa {
        V3 p; float s = 0, d = 0;                            // s e d valgono per chi sta sul bordo della strada
        std::string nome; bool specchiata = false, ciglio = false;
        float ritmo = 0;                                     // fotogrammi al secondo; il nome finisce con _ e i disegni si chiamano _0, _1…
        int foglio = 0, id = -1, quanti = 1; float mezza = 3, alta = 3;   // m
        bool accesa = false;                                 // ha una luce sua: di notte le lampade restano come sono
    };
    struct Disegni { FoglioCose passo, altro; Immagine cielo, valle, parapetto; std::array<Immagine, 4> suoli; std::array<std::array<Tinte, 4>, 3> toni; };   // altro: il foglio che si cerca dopo
    virtual std::string foglio_suo() const { return "passo"; }
    virtual Disegni leggi(const std::string& cartella) const;
    struct Terra;                                            // di che cosa è fatto il suolo, per chi dipinge le colonne

    void ripara(const std::vector<Rilievo::Piazzola>& spazi);                                           // decide che cosa c'è ai lati, e quindi i bordi
    void arreda();
    void fondale(Tela& t, const Sguardo& g) const;
    std::uint8_t piano(float s, float d, float qs, float qd, float lontano) const;   // il colore della strada e delle banchine
    // Quello che il Passo Alto fa a modo suo: di che cosa è fatta la terra, e che luce prende una cosa in un punto del mondo
    virtual void dipingi_terra(Tela& t, const Sguardo& g, Tenda& v) const;
    virtual std::uint8_t piano_di_fianco(float s, float d, float qs, float qd) const { return piano(6.0f * std::floor(s / 12.0f) * 2 + std::fmod(s, 6.0f), d, qs, qd, 10); }   // senza le due tinte alternate, che di fianco sarebbero pali
    virtual std::uint8_t colore_segno(bool strada, float chi) const;                        // i graffi e gli aghi a terra: chi, da 0 a 1, è il sorteggio
    virtual const Tinte& tono_a(const V3& p, float lontano, bool accesa = false) const;
    struct Segno { Sguardo::Punto q; float largo; int alto; std::uint8_t colore; };
    void segni(const Sguardo& g, float s, std::vector<Segno>& v) const;
    void fascia(Tela& t, const Sguardo& g, const std::int16_t* fondi, float s0, float s1, bool sinistra, Riparo r) const;
    void colonna_riparo(Tela& t, int x, float y0, float alto, float misura, float s, Riparo r, int fondo, const Tinte& luce) const;
    void incolla_cosa(Tela& t, const Cosa& c, float x, float y, float misura, float lontano, double tempo, const Tinte& ombra, int fondo) const;
    int fotogramma(const Cosa& c, double tempo) const;

    std::vector<Riparo> ripari_[2];                          // destra, sinistra: metro per metro
    std::vector<Cosa> cose_;
    std::vector<std::array<V3, 2>> fili_;                    // la linea elettrica che scavalca il pendio
    struct Lato { float cx, cy, x, y, derapa = 99, toppa = 99, toppa_a = 99; bool capo = false, crepa = false; };
    std::vector<Lato> lati_;                                 // metro per metro: dove punta la strada, e che segni porta l'asfalto (scarto dall'asse, m)
    Segnali segnali_;
    std::shared_ptr<const Disegni> d_;
    int barile_ = 0, steso_ = 0, via_[4]{};
};

}  // namespace octane
