#include "economia.hpp"

#include <algorithm>
#include <cmath>
#include <stdexcept>

#include "grafica/dati.hpp"
#include "toml.hpp"

namespace octane {

Economia Economia::carica(const std::string& percorso) {
    const toml::table t = toml::parse_file(dato(percorso));
    const auto numero = [&](const char* sezione, const char* voce, double da, double a) {
        const auto v = t[sezione][voce].value<double>();
        if (!v || !(*v >= da && *v <= a)) throw std::runtime_error(percorso + ": [" + sezione + "] " + voce + " deve essere un numero fra " + std::to_string(static_cast<int>(da)) + " e " + std::to_string(static_cast<int>(a)));
        return *v;
    };
    const auto intero = [&](const char* s, const char* v, int a) { return static_cast<int>(std::lround(numero(s, v, 0, a))); };
    Economia e;
    e.cassa = intero("partenza", "cassa", 1000000), e.paga = intero("paga", "giorno_di_lavoro", 100000), e.presenza = intero("paga", "presenza", 100000), e.borse = numero("paga", "borse", 0, 100);
    e.officina = numero("prezzi", "officina", 0, 100), e.verniciatura = intero("prezzi", "verniciatura", 100000), e.revisione = intero("prezzi", "revisione", 100000), e.inserzione = intero("prezzi", "inserzione", 100000);
    e.amico = intero("prezzi", "amico", 100000), e.al_lotto = numero("prezzi", "al_lotto", 0, 2), e.al_gallone = numero("prezzi", "gallone", 0, 100), e.al_litro_miscela = numero("prezzi", "litro_di_miscela", 0, 100);
    if (const auto* a = t["partenza"]["rimessa"].as_array()) for (const auto& x : *a) e.rimessa.push_back(x.value_or(std::string{}));
    if (e.rimessa.empty()) throw std::runtime_error(percorso + ": [partenza] rimessa vuole almeno un'auto");
    return e;
}

int Economia::in_officina(int p) const { return p <= 0 || officina == 1 ? p : officina <= 0 ? 0 : std::max(1, static_cast<int>(std::lround(p * officina))); }
int Economia::borsa(int b) const { return borse == 1 ? b : static_cast<int>(std::lround(b * borse)); }

const Economia& economia() { return letto<Economia>([] { return Economia::carica(std::string(OCTANE_DATI) + "/regole.toml"); }); }

}  // namespace octane
