#pragma once
// Come si dipinge un terreno di quote (grafica/rilievo.hpp): a strisce verticali, una per filo, e dentro ogni striscia una colonna alla volta. Lo usano il
// Passo e la Collina: cambia di che cosa è fatta la terra, non come la si guarda.

#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <vector>

#include "grafica/luogo.hpp"
#include "grafica/palette.hpp"
#include "grafica/resa.hpp"
#include "grafica/rilievo.hpp"
#include "grafica/tracciato.hpp"

namespace octane {

// Una strada con un terreno attorno, su cui si corre da una partenza a un arrivo
class Versante : public Luogo {
public:
    const Montagna::Giornata& giornata() const { return g_; }
    const Rilievo& rilievo() const { return r_; }
    // Un barile dov'è finito: in piedi, o steso e girato di `giro` radianti. `misura` e il punto a terra li sa chi guarda; `dove` sta nel mondo, per la luce. Quelli pieni d'acqua hanno le fasce azzurre
    virtual void incolla_barile(Tela&, float, float, float, bool, double, bool, const Tinte&, int, const V3&) const {}

protected:
    Versante(Ripresa q, Montagna::Giornata g, std::uint32_t seme, float monte, const std::vector<Rilievo::Piazzola>& spazi) : Luogo(q), g_(std::move(g)), r_(g_.strada, seme, monte, spazi) {}
    Versante(Ripresa q, Montagna::Giornata g, float margine, const Rilievo::Forma& forma) : Luogo(q), g_(std::move(g)), r_(g_.strada, margine, forma) {}
    Montagna::Giornata g_;
    Rilievo r_;
};

inline int pavimento(float v) { const int i = static_cast<int>(v); return i - (static_cast<float>(i) > v); }   // std::floor qui costa una chiamata, e le chiamate sono milioni
inline int soffitto(float v) { const int i = static_cast<int>(v); return i + (static_cast<float>(i) < v); }

// Una rampa di luce e di lontananza: ogni colore della tavolozza moltiplicato per `lume`, spostato verso `aria` di `velo`, e riportato al più vicino. Le vernici non si toccano
// `grigio`: quanto si spengono i colori prima, che alla luna quasi non si vedono
Tinte velate(const Palette& pal, const std::array<float, 3>& lume, const std::array<float, 3>& aria, float velo, float grigio = 0);

// Una striscia verticale di schermo. Ogni filo dipinge la sua dal terreno alle auto, su una tela a parte: due fili che scrivono vicini si aspettano
struct Tenda {                                               // quello che si sa di una striscia di quadro mentre la si dipinge
    std::vector<float> z;                                    // le distanze a cui si guarda il terreno
    std::vector<std::int16_t> coperto;                       // per distanza e per colonna: da quale riga in giù è già dipinto quello che sta più vicino
    Tela tela;
    int x0 = 0, larga = 0;

    // Il ritaglio di chi sta a questa distanza: si legge con la x dello schermo
    const std::int16_t* taglia(float lontano) const {
        const auto k = std::max<std::ptrdiff_t>(0, std::upper_bound(z.begin(), z.end(), lontano) - z.begin() - 1);
        return coperto.data() + k * larga - x0;
    }
};

// Una colonna alla volta, da vicino a lontano. `terra` dice di che cosa è fatto il suolo: la chiamano centinaia di migliaia di pixel per quadro, quindi è un modello e non una
// classe con i metodi virtuali
template <class Terra>
void dipingi_colonne(Tela& t, const Sguardo& g, Tenda& v, const Rilievo& r_, const Terra& terra) {
    const std::size_t K = v.z.size(), quante = static_cast<std::size_t>(g.campo.w);
    const float c = std::cos(g.dir), s = std::sin(g.dir), ultimo = terra.ultimo(), per_focale = 1 / g.focale;
    const int su = g.campo.y, giu = g.campo.y + g.campo.h;
    std::uint8_t* pix = t.riga(0);
    const auto W = static_cast<std::size_t>(t.larghezza());
    static thread_local std::vector<std::int16_t> mio;       // una colonna dopo l'altra: alla fine si gira, che chi incolla legge per righe
    mio.resize(quante * K);
    for (int x = g.campo.x; x < g.campo.x + g.campo.w; ++x) {
        const float trav = (static_cast<float>(x) + 0.5f - g.cx) / g.focale, rx = c + s * trav, ry = s - c * trav;
        std::int16_t* coperto = &mio[static_cast<std::size_t>(x - g.campo.x) * K];
        int libero = giu;
        Rilievo::Cella prima;
        float yp = 0;
        bool c_era = false, letta = false;                   // letta: di `prima` si sa tutto, e non solo la quota
        std::size_t k = 0;
        for (; k < K; ++k) {
            const float z = v.z[k], px = g.pos.x + rx * z, py = g.pos.y + ry * z;
            if (!r_.dentro(px, py)) { c_era = false, coperto[k] = static_cast<std::int16_t>(libero); continue; }
            const float quota = r_.altezza(px, py), y = g.orizzonte + (g.pos.z - quota) * g.focale / z;
            const int alto = std::max(su, soffitto(std::max(y, -9e8f) - 0.5f));
            const bool si_vede = alto < libero;
            if (si_vede) {
                const Rilievo::Cella ora = r_.in(px, py);
                if (!c_era) prima = ora, yp = y + 1;
                else if (!letta) prima = r_.in(g.pos.x + rx * v.z[k - 1], g.pos.y + ry * v.z[k - 1]);
                const float zp = c_era ? v.z[k - 1] : z - 0.2f, dz = z - zp, righe = std::max(1.0f, yp - y), per_riga = dz / righe, per_dz = 1 / dz, gr = (ora.z - prima.z) * per_dz;
                const float larga = z * per_focale;          // m per pixel, di traverso
                const int aria = terra.aria(z);
                bool strada = prima.d < Rilievo::LONTANO && ora.d < Rilievo::LONTANO && std::abs(ora.s - prima.s) < 30;
                float qs = 1, qd = 1, limite = 0;
                if (strada) {
                    limite = terra.limite(ora);
                    strada = std::min(std::abs(prima.d), std::abs(ora.d)) < limite || (prima.d > 0) != (ora.d > 0);
                }
                if (strada) {
                    const auto [tx, ty] = terra.verso(std::clamp(ora.s, 0.0f, ultimo - 1));
                    const float ax = std::abs(s * tx - c * ty) * larga, ay = std::abs(rx * tx + ry * ty) * per_riga, bx = std::abs(-s * ty - c * tx) * larga, by = std::abs(-rx * ty + ry * tx) * per_riga;
                    qs = std::max(ax, ay), qd = std::max(bx, by);
                }
                // la cella della tessitura è la potenza di due più vicina a quello che copre un pixel, nei due versi
                const auto celle = [](float m) { return 1.0f / std::bit_cast<float>(std::bit_cast<std::uint32_t>(std::max(m, 0.011f) * 1.57f) & 0x7F800000u); };
                const float cu = celle(std::max(std::abs(s) * larga, std::abs(rx) * per_riga)), cv = celle(std::max(std::abs(c) * larga, std::abs(ry + gr) * per_riga));
                const std::uint8_t* const suolo = terra.suolo(ora);   // 128 × 128. Chi scrive un pixel può aver toccato qualunque cosa: gli indirizzi si tengono da parte
                const std::uint8_t* const tono = [&] {
                    if constexpr (requires { terra.tono(ora, aria, px, py); }) return terra.tono(ora, aria, px, py);   // di notte conta anche dove si è
                    else return terra.tono(ora, aria);
                }();
                const float alla_riga = g.pos.z - prima.z + gr * zp, x0 = g.pos.x, y0 = g.pos.y + prima.z;
                std::uint8_t* pixel = pix + static_cast<std::size_t>(libero - 1) * W + static_cast<std::size_t>(x);
                for (int riga = libero - 1; riga >= alto; --riga, pixel -= W) {
                    const float sotto = (static_cast<float>(riga) + 0.5f - g.orizzonte) * per_focale + gr;
                    const float zz = std::abs(sotto) < 1e-5f ? z : std::clamp(alla_riga / sotto, zp, z);
                    if (strada) {
                        const float q = (zz - zp) * per_dz, d = mescola(prima.d, ora.d, q);
                        if (std::abs(d) < limite) { *pixel = terra.piano(mescola(prima.s, ora.s, q), d, qs, qd, zz); continue; }
                    }
                    const float mx = x0 + rx * zz, my = y0 + ry * zz + gr * (zz - zp);
                    *pixel = tono[suolo[static_cast<std::size_t>((pavimento(my * cv) & 127) * 128 + (pavimento(mx * cu) & 127))]];
                }
                libero = alto, prima = ora;
            }
            coperto[k] = static_cast<std::int16_t>(libero);
            letta = si_vede, yp = y, c_era = true;
            if (libero <= su) { ++k; break; }
        }
        for (; k < K; ++k) coperto[k] = static_cast<std::int16_t>(libero);
    }
    for (std::size_t k = 0; k < K; ++k) {
        std::int16_t* riga = &v.coperto[k * quante];
        for (std::size_t x = 0; x < quante; ++x) riga[x] = mio[x * K + k];
    }
}

// Divide il campo in strisce e le dà ai fili. `f` dipinge su una tela sua, con lo stesso sguardo ma largo solo quanto la striscia
template <class F>
void a_strisce(Tela& t, const Sguardo& g, float vista, F&& f) {
    const bool piccolo = g.campo.w < 300;
    const int fetta = piccolo ? 32 : 48;
    std::uint8_t* const quadro = t.riga(0);
    const auto riga_quadro = static_cast<std::size_t>(t.larghezza());
    in_parallelo((g.campo.w + fetta - 1) / fetta, [&](int i) {
        static thread_local Tenda v;
        Sguardo q = g;                                       // lo stesso sguardo, ma si dipinge solo questa striscia
        q.campo.x = g.campo.x + i * fetta, q.campo.w = std::min(fetta, g.campo.x + g.campo.w - q.campo.x);
        v.z.clear(), v.x0 = q.campo.x, v.larga = q.campo.w;
        for (float z = 1.1f; z < (piccolo ? 300.0f : vista); z += std::max(0.22f, (piccolo ? 0.028f : 0.015f) * z)) v.z.push_back(z);
        v.coperto.resize(static_cast<std::size_t>(v.larga) * v.z.size());
        Tela& mia = v.tela;
        const auto ricopia = [&](bool andata) {
            for (int y = q.campo.y; y < q.campo.y + q.campo.h; ++y) {
                std::uint8_t *qui = mia.riga(y) + q.campo.x, *sua = quadro + static_cast<std::size_t>(y) * riga_quadro + q.campo.x;
                if (andata) std::copy_n(sua, q.campo.w, qui);
                else std::copy_n(qui, q.campo.w, sua);
            }
        };
        ricopia(true), mia.imposta_ritaglio(q.campo);
        f(mia, q, v);
        ricopia(false);
    });
}

}  // namespace octane
