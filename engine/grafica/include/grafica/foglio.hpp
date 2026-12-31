#pragma once
// I fogli di sprite: PNG a 256 colori con accanto un elenco di testo (.fgl) che dice dove sta ogni disegno e dov'è la sua ancora, il punto che tocca terra.
// Quelli delle auto sono tanti e grandi: stanno in fogli stretti (.fgs, grafica/strizza.hpp). Se accanto c'è il PNG, vale il PNG: così si ritoccano a mano.
// Ogni oggetto è disegnato a molte misure, e le auto anche da molte angolazioni: in gioco si sceglie la più vicina e si incolla.

#include <optional>
#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <vector>

#include "grafica/immagine.hpp"
#include "grafica/palette.hpp"
#include "grafica/scala_sprite.hpp"
#include "grafica/tela.hpp"

namespace octane {

Tinte tinte_uguali();

struct Vignetta { int x = 0, y = 0, w = 0, h = 0, ax = 0, ay = 0; };
// Le misure vengono da un file che può scrivere chiunque: si sottrae invece di sommare, così un numero enorme non fa il giro
inline bool sta_nel_foglio(const Vignetta& v, const Immagine& f) {
    return v.x >= 0 && v.y >= 0 && v.w >= 1 && v.h >= 1 && v.w <= f.w && v.h <= f.h && v.x <= f.w - v.w && v.y <= f.h - v.h && v.ax >= -16384 && v.ax <= 16384 && v.ay >= -16384 && v.ay <= 16384;
}

struct Posa_sprite {
    float x = 0, y = 0;            // dove cade l'ancora, pixel dello schermo
    float scala = 1;
    float pende = 0;               // px in giù per ogni px verso destra: il rollio, a gradini
    int fondo = 1 << 20;           // da questa riga in giù non si disegna: ci sta davanti un dosso
    bool specchiata = false;
};

// Indice 0 = trasparente, indice 1 = ombra: scurisce quello che c'è sotto. Il resto passa da `tinte`
void incolla(Tela& t, const Immagine& foglio, const Vignetta& v, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra);
void incolla(Tela& t, const Immagine& foglio, const std::vector<Vignetta>& strati, const Posa_sprite& p, const Tinte& tinte, const Tinte& ombra);   // uno sull'altro

void incolla_ombra(Tela& t, const Immagine& foglio, const std::vector<Vignetta>& strati, const Posa_sprite& p, const Tinte& ombra);   // solo i pixel d'ombra: quello che resta a terra di un'auto in volo

class FoglioAuto {
public:
    // Un'auto intera sono 120 MB. Chi la guida la vuole tutta subito; chi la guarda da fermo legge solo le pagine che gli servono
    static FoglioAuto carica(const std::string& cartella);   // alta_1 … bassa_10, ognuna .fgs, oppure .png e .fgl: tutte, più di una alla volta
    static FoglioAuto apri(const std::string& cartella);     // ogni pagina quando la si chiede; se ne manca una lo dice adesso
    struct Vista {
        Vignetta scocca;
        std::vector<Vignetta> guida, capote;                         // solo le scoperte: chi sta al volante, e la capote alzata che lo copre
        std::optional<Vignetta> tagliata;                            // la seconda forma di chi si può far tagliare il tetto: una scocca intera al posto dell'altra
        std::vector<Vignetta> cassa(bool qualcuno, bool su) const {   // quello che va sopra le ruote, uno sull'altro
            std::vector<Vignetta> v{su && tagliata ? *tagliata : scocca};
            const auto& p = su && !capote.empty() ? capote : guida;
            if (su ? !capote.empty() : qualcuno) v.insert(v.end(), p.begin(), p.end());
            return v;
        }
        std::vector<std::array<std::vector<Vignetta>, 2>> cerchi;   // per ogni disegno di cerchio, ferme e in corsa: ombra, gomme, e sopra quello che è solo suo
        const std::vector<Vignetta>& ruote(int disegno = 0, bool in_corsa = false) const { return cerchi[static_cast<std::size_t>(disegno) < cerchi.size() ? static_cast<std::size_t>(disegno) : 0][in_corsa]; }
    };
    struct Scelta { const Immagine* foglio; const Vista* vista; float misura; };
    // La vista disegnata più vicina a quella chiesta: gradi fra il muso e lo sguardo (+ a sinistra), pixel per metro
    Scelta scegli(bool alta, float gradi, float misura) const;
    std::size_t viste() const;                               // quelle già in memoria

private:
    struct Pagina;
    const Pagina& pagina(bool alta, int gradino) const;
    std::array<std::array<std::shared_ptr<Pagina>, scala_sprite::GRADINI>, 2> pagine_;     // bassa, alta
};

// Alberi, pali, cartelli, rocce: ogni nome a più misure
class FoglioCose {
public:
    static FoglioCose carica(const std::string& base);
    struct Cosa { std::string nome; std::vector<std::pair<float, Vignetta>> misure; };   // pixel per metro, dalla più grande
    int trova(const std::string& nome) const;            // lancia std::runtime_error se manca
    bool ha(const std::string& nome) const { return std::any_of(cose_.begin(), cose_.end(), [&](const Cosa& c) { return c.nome == nome; }); }
    const Cosa& cosa(int i) const { return cose_[static_cast<std::size_t>(i)]; }
    int quante() const { return static_cast<int>(cose_.size()); }
    const Immagine& foglio() const { return foglio_; }
    // Incolla la cosa `i` alla misura voluta (px/m), scegliendo il disegno più vicino
    void incolla(Tela& t, int i, float misura, Posa_sprite p, const Tinte& tinte, const Tinte& ombra) const;

private:
    void accosta();
    Immagine foglio_;
    std::vector<Cosa> cose_;
};

}  // namespace octane
