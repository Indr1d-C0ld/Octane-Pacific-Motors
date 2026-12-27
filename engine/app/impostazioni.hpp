#pragma once
// Le impostazioni: che cosa si può regolare, fra quali valori, e come si salva. La schermata sta in impostazioni_schermo.
// Una voce nuova si aggiunge a V e a righe(), e si usa dove serve: schermata, file e ripristino la conoscono già.

#include <array>
#include <cstdint>
#include <string>
#include <vector>

#include "nucleo/aiuti.hpp"

namespace octane {

enum class V : std::uint8_t {
    schermo_intero, schermo, finestra, riempimento, pixel, righe, vsync, limite, luminosita, contrasto, saturazione, gamma, occhi, fumo,
    suono, generale, motore, soffio, gomme, vento, urti, rivale, folla, mare, campanello, stereo, sfondo,
    pad, chi_fa_cosa, leve, vibrazione,
    velocita, aiuti, sterzo, trazione, frenata, frizione, cambio, vista, pausa_finestra, pausa_pad, uscita, mod,
    strumenti, luogo, distacco, livelli, pedali, tempo, unita, tasti, annunci, durata_annunci, contaquadri, puntatore,
    N
};
inline constexpr std::size_t QUANTE_VOCI = static_cast<std::size_t>(V::N);

enum class PaginaImpostazioni { video, audio, comandi, gioco, interfaccia, N };
const char* nome_pagina(PaginaImpostazioni p);

struct Voce_impostazione {
    V v;
    PaginaImpostazioni pagina;
    const char *gruppo, *id, *nome, *spiega;
    int da, a, passo, serie;                     // serie: il valore di partenza
    const char* unita;                           // vuota se si sceglie fra parole
    std::vector<const char*> scelte;
    bool apre = false;                           // porta a un'altra schermata
};
const std::vector<Voce_impostazione>& voci_impostazioni();   // in ordine di pagina
const Voce_impostazione& voce(V v);

class Impostazioni {
public:
    Impostazioni();                              // di serie
    static Impostazioni carica(const std::string& file);   // vuoto: di serie, non si salva. Un file rovinato si mette da parte
    static std::string percorso_normale();
    void salva() const;                          // lancia std::runtime_error

    int di(V v) const { return valori_[static_cast<std::size_t>(v)]; }
    bool si(V v) const { return di(v) != 0; }
    double cento(V v) const { return di(v) / 100.0; }
    double volume(V v) const { return cento(v) * cento(v); }   // l'orecchio va a rapporti, non a differenze
    void metti(V v, int n);                      // dentro i limiti
    bool metti(const std::string& id, const std::string& valore);   // come nel file: una parola o un numero; falso se la voce o il valore non esistono
    void di_serie(PaginaImpostazioni p);
    std::string scritto(V v) const;              // come si legge a schermo
    const std::string& avviso() const { return avviso_; }

    // Quello che il resto del gioco chiede
    double ritmo() const { return cento(V::velocita); }
    Aiuti miei_aiuti() const;                    // le mani regolate da chi gioca: il livello MIEI
    bool operator==(const Impostazioni& o) const { return valori_ == o.valori_; }

private:
    std::array<int, QUANTE_VOCI> valori_{};
    std::string file_, avviso_;
};

Impostazioni& impostazioni();                    // quelle in uso: di serie finché il gioco non carica quelle di chi gioca

}  // namespace octane
