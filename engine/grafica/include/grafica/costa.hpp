#pragma once
// La costa: asfalto, banchine, scogliera, colline, alberi, pali, guardrail, oceano e cielo lungo un Percorso.

#include <memory>
#include <string>
#include <vector>

#include "grafica/luce.hpp"
#include "grafica/modello_auto.hpp"
#include "grafica/percorso.hpp"
#include "grafica/resa.hpp"
#include "grafica/rumore.hpp"

namespace octane {

class Costa {
public:
    Costa(const Percorso& p, std::uint32_t seme);

    // Una volta per quadro, poi disegna() e cielo() per ogni fascia
    void aggiorna_cielo(const Luce& l);   // ridipinge il panorama se il sole si è mosso. Usa tutti i fili: mai dentro in_parallelo
    void prepara(const Camera& c, const Luce& l, float s, double tempo, float vista = 2400.0f);   // vista: m, oltre non si disegna
    void disegna(Quadro& q, Fascia f, const Camera& c, const Luce& l, const std::vector<const ModelloAuto::Vista*>& auto_in_scena) const;
    void sfondo(Quadro& q, Fascia f, const Camera& c, const Luce& l) const;   // cielo e mare, dove non c'è altro

    float quota(float s, float d) const;             // m sul mare, terreno compreso

    // I bordi della strada, per chi prepara gli urti: sono gli stessi che si disegnano
    struct Tratta { float da, a; };                  // m lungo la strada
    static constexpr float FILO_GUARDRAIL = -5.55f;       // scarto laterale della faccia verso la strada
    static constexpr float FILO_SCARPATA = 7.2f;          // dove la parete dello scavo sporge abbastanza da fermare un'auto
    const std::vector<Tratta>& guardrail() const { return guardrail_; }   // in ordine, separate dai varchi
    static float velo(float distanza) { return distanza < 700 ? 0.0f : distanza < 1300 ? 0.16f : 0.32f; }   // l'aria si vede solo sulle quinte lontane, a scalini

private:
    enum Materiale : std::uint8_t { STRADA, GHIAIA, SCARPATA, COLLINA, SCOGLIERA, LEGNO, LAMIERA, CARTELLO };
    struct Tratto { Maglia vicino, lontano; float s0; V3 centro; };
    struct Fiocco { V3 c; float r; std::uint8_t rampa; float base; std::uint32_t seme; };          // un ciuffo di foglie
    struct Asta { V3 a, b; float r0, r1; std::uint8_t rampa; float base; };
    struct Cartello { V3 p; float dir; int tipo; std::string testo; };
    struct FioccoVisto { float sx, sy, iz, r; const Fiocco* f; };
    struct AstaVista { float x0, y0, x1, y1, iz0, iz1, r0, r1; std::uint8_t rampa; float base; };

    void terreno();
    void arredo();
    void dipingi_cielo(const Luce& l);
    void dipingi_nuvole(const Luce& l);
    Esito cartellone(const Cartello& k, float u, float v, float px) const;
    std::pair<std::uint8_t, float> cielo(float az, float el, float daz, float es) const;   // daz: scarto dal sole, es: sua altezza
    Esito suolo(const Frammento& f, const Luce& l, V3 occhio, const std::vector<const ModelloAuto::Vista*>& a) const;

    const Percorso& p_;
    std::uint32_t seme_;
    Rumore fine_, largo_, nuvole_;
    std::vector<Tratto> tratti_;
    std::vector<std::vector<Fiocco>> fiocchi_;       // per tratto
    std::vector<std::vector<Asta>> aste_;
    Maglia cartelli_;
    std::vector<Cartello> elenco_;
    std::vector<Tratta> guardrail_;

    std::vector<std::unique_ptr<MagliaVista>> viste_;
    std::size_t n_viste_ = 0;
    MagliaVista vista_cartelli_;
    std::vector<FioccoVisto> fiocchi_visti_;
    std::vector<AstaVista> aste_viste_;
    double tempo_ = 0;
    static constexpr int N_NUVOLE = 34;
    static constexpr int PANO_L = 5376, PANO_H = 860;   // 360° per 57°
    std::vector<std::uint8_t> pano_rampa_, pano_monte_;
    std::vector<float> pano_tono_;
    V3 sole_cielo_{};
};

}  // namespace octane
