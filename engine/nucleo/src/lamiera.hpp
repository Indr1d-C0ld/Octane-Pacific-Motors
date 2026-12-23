#pragma once
// Come si schiaccia la carrozzeria: le regole comuni agli urti contro le barriere e fra due auto. Tutto di grado C.

#include <algorithm>

#include "nucleo/urto.hpp"

namespace octane {

constexpr double ELASTICO = 0.09;      // m di lamiera e paraurti che tornano a posto: circa 8 km/h contro un muro
constexpr double INGRESSO = 0.35;      // m: chi comincia più dentro di così ci è stato messo, non ci è arrivato
constexpr double SCARICA = 500.0;      // N: sotto, l'auto sfiora e basta
constexpr double PAUSA = 0.3;          // s senza spinte dopo i quali il contatto seguente è un altro urto

constexpr double STORTA_MASSIMA = 3.0 * PI / 180.0;   // rad, quanto può storcersi una ruota

inline double restituzione(double affondamento) {   // 0,45 nei contatti leggeri, 0,12 quando la lamiera si accartoccia
    return 0.45 - 0.33 * std::clamp((affondamento / ELASTICO - 1.0) / 2.0, 0.0, 1.0);
}

// Quanto è rigido ogni spigolo rispetto a uno del muso
inline double quota(int i) { return i <= MUSO_D ? 1.0 : i <= FIANCO_PD ? 0.75 : 0.9; }

// Quanto può rientrare ogni spigolo, m
inline double limite(int i) { return i <= MUSO_D || i >= CODA_S ? 0.80 : 0.40; }

inline double accartocciata(double lamiera) { return std::max(0.0, lamiera - ELASTICO); }
inline double colpo_ruota(double picco) { return 0.5 * PI / 180.0 * std::clamp(picco / 60e3 - 1.0, 0.0, 4.0); }

// I danni crescono mentre il colpo cresce, senza aspettare che l'auto si stacchi
inline void segna(StatoUrto& st, PuntoUrto& p, int i, double lamiera, double forza) {
    if (lamiera > p.lamiera) {
        st.ammaccatura[i] = std::max(st.ammaccatura[i], std::min(limite(i), st.ammaccatura[i] + accartocciata(lamiera) - accartocciata(p.lamiera)));
        p.lamiera = lamiera;
    }
    if (forza > p.picco) {
        if (i <= FIANCO_AD) {   // un colpo forte vicino alla ruota la storce, e l'auto tira
            const bool sinistra = i % 2 == 0;
            double& a = st.storta[sinistra ? 0 : 1];
            a = std::clamp(a + (sinistra ? 1.0 : -1.0) * (colpo_ruota(forza) - colpo_ruota(p.picco)), -STORTA_MASSIMA, STORTA_MASSIMA);
        }
        p.picco = forza;
    }
}

// Una spinta vera apre un urto nuovo, se l'auto era libera da un po'
inline void conta(StatoUrto& st, double forza, double verso) {
    if (forza <= SCARICA) return;
    if (st.libera > PAUSA) {
        ++st.urti;
        st.velocita = std::max(0.0, verso);
        st.energia = st.piega = st.picco_g = 0.0;
    }
    st.libera = 0.0;
}

}  // namespace octane
