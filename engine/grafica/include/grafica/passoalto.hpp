#pragma once
// Il Passo Alto: 1.550 metri in cresta, di notte, a 2.750 metri. La strada e i ripari sono fatti come sul Passo (grafica/passo.hpp); cambiano la terra, che è
// neve e ghiaia gelata, e la luce. Ogni cosa è disegnata da giorno e si tinge con quello che la illumina: la luna, i fari delle auto, i falò e i lampioni.

#include <memory>
#include <string>
#include <vector>

#include "grafica/passo.hpp"

namespace octane {

class PassoAlto : public Passo {
public:
    // «passoalto_208_est» o «passoalto_208_ovest»: il codice sorteggia barili, ghiaccio e limite di usura; i versi sono due, sulla stessa strada
    static std::string nome_di(int codice, bool est);
    static bool e_il_passo_alto(const std::string& nome) { return nome.starts_with("passoalto_"); }
    static Montagna::Giornata giornata_di(const std::string& nome, const std::string& cartella_luoghi);   // lancia std::runtime_error se il nome o il file non vanno

    explicit PassoAlto(const Montagna::Giornata& g);
    Suolo suolo(float s, float d) const override { return {g_.tiene(s, d), 0.8f}; }
    Aria aria() const override { return {g_.aria, g_.gradi}; }
    void fari(const std::vector<Faro>& f) override;
    int chiaro(const V3& p) const override;
    const Tinte* luce(int quanta) const override;
    float valico() const { return valico_; }                 // m lungo la strada, nel verso in cui si corre

    static constexpr float PORTATA = 88.0f;                  // m: fin dove i fari fanno qualche differenza

private:
    struct Terra;
    std::string foglio_suo() const override { return "passoalto"; }
    Disegni leggi(const std::string& cartella) const override;
    void arreda_quassu(const std::vector<Rilievo::Piazzola>& spazi);
    void accendi(float x, float y, float raggio);            // una lampada ferma: rischiara la terra attorno, una volta per tutte
    int fari_in(float x, float y) const;                     // 0 … 3
    int fermo_in(float x, float y) const;
    void dipingi_terra(Tela& t, const Sguardo& g, Tenda& v) const override;
    std::uint8_t piano_di_fianco(float s, float d, float qs, float qd) const override { return asfalto(s, d, qs, qd, 10); }
    std::uint8_t asfalto(float s, float d, float qs, float qd, float lontano) const;
    std::uint8_t colore_segno(bool strada, float chi) const override;
    const Tinte& tono_a(const V3& p, float lontano, bool accesa = false) const override;

    float valico_ = 0;
    struct Raggio { float x, y, z, c, s, sale; };
    std::vector<Raggio> raggi_;
    std::vector<std::uint8_t> chiaro_;                       // metro per metro, la luce delle lampade ferme
    std::size_t larga_ = 0;
};

}  // namespace octane
