#pragma once
// Le righe di aiuto a schermo: dicono il tasto vero, quello che chi gioca ha sotto le dita adesso, con il suo disegno.
// Nei testi un'azione si scrive fra graffe: «{conferma} ENTRA   {su}{giu} CAMBIA AUTO». Tre spazi separano una voce dall'altra: con il pad, le voci
// che lì non hanno un tasto spariscono.

#include <string>
#include <vector>

#include "comandi.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/foglio.hpp"

namespace octane {

class Legenda {
public:
    explicit Legenda(const LibroComandi& l);
    static const Legenda& di_serie();                                    // la tastiera com'è di fabbrica: per le foto e le prove
    void mostra(const Profilo* p, bool dal_pad);                         // i tasti di quel pad, o quelli della tastiera
    bool dal_pad() const { return profilo_ != nullptr; }
    void rileggi();                                                      // caratteri e disegni dei tasti: una mod può averli cambiati

    int riga(Tela& t, int x, int y, const std::string& testo, std::uint8_t colore, Allinea a = Allinea::centro) const;   // y è la sommità delle lettere; restituisce la x dopo
    int misura(const std::string& testo) const;
    std::string testo(const std::string& s) const;                       // a parole, per i caratteri grandi: «SPAZIO», «TASTO A»
    std::string nome(Azione a) const;                                    // vuoto se non ha un tasto

    // Un controllo o un tasto disegnati da soli, con il centro all'altezza y
    int controllo(Tela& t, int x, int y, Controllo c, const Preset& p, bool acceso = false) const;
    int largo(Controllo c, const Preset& p) const;
    int tasto(Tela& t, int x, int y, int k, bool acceso = false) const;
    int largo(int k) const;
    void icona(Tela& t, int x, int y) const;                             // il pad del bottone COMANDI, centrato
    static std::string scritta(Controllo c, const Preset& p);            // come si chiama a parole su quel pad
    void annuncio(Tela& t, const std::string& s, double vita) const;     // una fascetta in alto: «MUTA COLLEGATO»

private:
    struct Pezzo { std::string testo; std::optional<Azione> azione; };
    std::vector<Pezzo> dividi(const std::string& s) const;
    int largo(Azione a) const;
    const LibroComandi& libro_;
    const Profilo* profilo_ = nullptr;
    Carattere piccolo_, doppio_;
    FoglioCose glifi_;
};

}  // namespace octane
