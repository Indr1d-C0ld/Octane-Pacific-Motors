#pragma once
// Frizione, convertitore di coppia e differenziale. La frizione chiusa è un vincolo esatto, limitato dalla coppia che
// il disco può passare: non serve un passo di calcolo più fine e non slitta quando non deve.

#include "nucleo/scheda.hpp"

namespace octane {

struct ConvertitoreIstante {
    double coppia_pompa = 0.0, coppia_turbina = 0.0;
    // Di quanto cambiano le due coppie per ogni rad/s in più della pompa e della turbina
    double pompa_per_pompa = 0.0, pompa_per_turbina = 0.0, turbina_per_pompa = 0.0, turbina_per_turbina = 0.0;
};

class Convertitore {
public:
    Convertitore(double omega_stallo, double coppia_stallo, double moltiplicazione);
    ConvertitoreIstante istante(double omega_pompa, double omega_turbina) const;
    // Le coppie alla fine di un passo h, risolte insieme ai due regimi. Vicino alla parità di giri il giunto è rigidissimo:
    // con le coppie dell'inizio del passo, un motore forte e rapporti corti farebbero rimbalzare motore e ruote all'infinito.
    // acc: accelerazioni senza il convertitore; cedevolezza: rad/s² per Nm
    ConvertitoreIstante passo(double omega_pompa, double omega_turbina, double acc_pompa, double acc_turbina,
                              double cedevolezza_pompa, double cedevolezza_turbina, double h) const;

private:
    double capacita_, moltiplicazione_;
};

// Coppia che porta alla stessa velocità due masse rotanti in un passo h, limitata a ±massima
double coppia_vincolo(double omega_a, double omega_b, double acc_a, double acc_b, double cedevolezza, double h, double massima);

}  // namespace octane
