#pragma once
// I soldi del gioco, da data/regole.toml: una mod può renderli più facili o più duri

#include <string>
#include <vector>

namespace octane {

struct Economia {
    int cassa = 950, paga = 50, presenza = 10, verniciatura = 35, revisione = 15, inserzione = 5, amico = 10;
    double al_lotto = 0.55, al_gallone = 0.299, al_litro_miscela = 0.55;
    double borse = 1, officina = 1;                  // moltiplicatori
    std::vector<std::string> rimessa;                // le auto di una partita nuova

    int in_officina(int prezzo) const;               // il prezzo di listino dopo il moltiplicatore: mai gratis se non lo era
    int borsa(int b) const;
    static Economia carica(const std::string& percorso);   // lancia std::runtime_error e dice quale voce
};
const Economia& economia();

}  // namespace octane
