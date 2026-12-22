// Prove su strada di tutte le auto del catalogo, a confronto con quelle pubblicate all'epoca.
//   collaudo                 tabella di tutte le auto
//   collaudo <id>            una sola auto, con la ripresa e la frenata ripetuta
//   collaudo --dati <dir>    altra cartella delle schede

#include <cstdio>
#include <cstring>
#include <exception>
#include <future>
#include <string>
#include <vector>

#include "nucleo/collaudo.hpp"

using namespace octane;

namespace {

void riga(const char* nome, double valore, const Intervallo& epoca, double unita, const char* sigla) {
    std::printf("  %-22s %7.1f %-5s", nome, valore / unita, sigla);
    if (!epoca.c_e()) std::printf("   —\n");
    else {
        const double s = epoca.scarto(valore) * 100.0;
        if (epoca.minimo == epoca.massimo) std::printf("   epoca %.1f", epoca.minimo / unita);
        else std::printf("   epoca %.1f–%.1f", epoca.minimo / unita, epoca.massimo / unita);
        if (s == 0.0) std::printf("   dentro\n");
        else std::printf("   %+.1f%%\n", s);
    }
}

void stampa(const Scheda& s, const Collaudo& c, bool dettaglio) {
    const Motore m(s.motore);
    std::printf("%s %s %d · %s\n", s.marca.c_str(), s.nome.c_str(), s.anno, s.allestimento.c_str());
    riga("0–60 miglia/h", c.scatto.t_0_60, s.prove.t_0_60, 1.0, "s");
    riga("quarto di miglio", c.scatto.t_quarto, s.prove.t_quarto, 1.0, "s");
    riga("  velocità d'uscita", c.scatto.v_quarto, s.prove.v_quarto, MIGLIA_H, "mph");
    riga("velocità massima", c.v_massima, s.prove.v_massima, MIGLIA_H, "mph");
    riga("60–0 miglia/h", c.frenata_60, s.prove.frenata_60, 0.3048, "piedi");
    std::printf("  %-22s %7.2f g\n  %-22s %7.1f gradi/g\n", "tenuta in curva", c.tenuta, "sottosterzo", c.sottosterzo);
    if (!s.prove.tempi.empty()) {
        std::printf("  da fermo a  (mph)     ");
        for (const auto& [v, t] : s.prove.tempi) std::printf(" %5.0f", v / MIGLIA_H);
        std::printf("\n  epoca       (s)       ");
        for (const auto& [v, t] : s.prove.tempi) std::printf(" %5.1f", t);
        std::printf("\n  simulazione (s)       ");
        for (const double t : c.scatto.tempi) std::printf(" %5.1f", t);
        std::printf("\n");
    }
    if (dettaglio) {
        std::printf("  %-22s %7.1f s\n", "0–100 km/h", c.scatto.t_0_100);
        std::printf("  %-22s %7.0f CV netti a %.0f giri\n", "potenza", m.potenza_massima() / 735.5, m.omega_potenza() * 30.0 / PI);
        for (int n : {1, 3, 6, 10})
            std::printf("  60–0, frenata n. %-5d %7.1f piedi\n", n, prova_frenata(s, 60.0 * MIGLIA_H, n) / 0.3048);
    }
}

}  // namespace

int main(int argc, char** argv) {
    std::string dati = OCTANE_DATI_PREDEFINITI "/auto", scelta;
    for (int i = 1; i < argc; ++i) {
        if (!std::strcmp(argv[i], "--dati") && i + 1 < argc) dati = argv[++i];
        else scelta = argv[i];
    }
    try {
        bool trovata = false;
        const std::vector<Scheda> catalogo = carica_catalogo(dati);
        std::vector<std::pair<const Scheda*, std::future<Collaudo>>> prove;   // un filo per auto: non condividono nulla
        for (const Scheda& s : catalogo)
            if (scelta.empty() || s.id == scelta) prove.emplace_back(&s, std::async(std::launch::async, collauda, std::cref(s)));
        for (auto& [s, c] : prove) {
            stampa(*s, c.get(), !scelta.empty());
            trovata = true;
        }
        if (!trovata) {
            std::fprintf(stderr, "nessuna auto «%s» in %s\n", scelta.c_str(), dati.c_str());
            return 1;
        }
    } catch (const std::exception& e) {
        std::fprintf(stderr, "%s\n", e.what());
        return 1;
    }
    return 0;
}
