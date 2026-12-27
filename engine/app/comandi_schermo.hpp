#pragma once
// La schermata COMANDI: il pad disegnato che si muove con quello vero, la tabella di chi fa che cosa, le regolazioni con i loro grafici.
// Si apre dal garage, dalla strada e dalla pista. E il menu di pausa, che ci porta.

#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "comandi.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/foglio.hpp"
#include "legenda.hpp"

namespace octane {

class SchermataComandi {
public:
    enum class Pagina { pad, azioni, regolazioni };
    SchermataComandi(LibroComandi& libro, const Lettore& lettore, const Legenda& legenda);

    void avanza(double dt, const Ingressi& i, const Apparecchio* a, const Grezzo& g);   // dopo che il lettore ha letto lo stesso quadro
    void clicca(int x, int y);
    void disegna(Tela& t);
    bool finita() const { return finita_; }
    struct Mappa { std::string sigla, tasti; };
    std::optional<Mappa> mappa_nuova() { return std::exchange(mappa_nuova_, std::nullopt); }   // da dare alle periferiche: un pad appena insegnato
    bool altro_pad() { return std::exchange(altro_pad_, false); }        // si vuole passare al prossimo collegato
    void quanti_pad(std::size_t n) { quanti_ = n; }
    Scossa scossa() const;                                               // quello che si sta provando
    const Palette& palette() const { return palette_; }

    // Per le foto e le prove
    void vai(Pagina p, int riga = 0, int colonna = 0) { pagina_ = p, riga_ = riga, colonna_ = colonna; }
    Pagina pagina() const { return pagina_; }
    int riga() const { return riga_; }
    bool cattura() const { return cattura_; }
    bool tara() const { return taratore_.has_value(); }
    bool insegna() const { return insegnante_.has_value(); }
    void scegli(const std::string& preset);                              // senza pad: il preset da guardare
    const std::string& avviso() const { return avviso_; }

private:
    enum Bottone { PROFILO, TARATURA, INSEGNA, VIBRA, DI_SERIE, ESPORTA, ALTRO, BOTTONI };
    struct Posto { double x = 0, y = 0; bool c_e = false; };
    bool ha(Bottone b) const;
    void premi_pad();
    void premi_azioni();
    void premi_regolazioni();
    void fai(Bottone b);
    void cambia_preset(int di);
    void prendi(const Ingressi& i, double dt);                           // il prossimo tasto che si preme diventa quello dell'azione
    void salva();
    void avvisa(const std::string& s, bool male) { avviso_ = s, avviso_male_ = male, avviso_fino_ = tempo_ + 3.5; }
    Profilo* mio() const { return attivo_ && attivo_->noto ? &libro_.profilo(*attivo_) : nullptr; }
    const Preset& preset() const;
    const Disposizione& disposizione() const;
    double quanto(Controllo c) const;                                    // premuto adesso, 0–1
    const FoglioCose& foglio(const std::string& foggia);
    Posto posto(const FoglioCose& f, Controllo c) const;                 // dal centro del disegno
    std::pair<std::string, std::string> mestiere(std::initializer_list<Controllo> c) const;   // in strada, nei menu

    void testata(Tela& t);
    void piede(Tela& t, const std::string& s);
    void pagina_pad(Tela& t);
    void disegna_pad(Tela& t, int cx, int cy);
    void pagina_azioni(Tela& t);
    void pagina_regolazioni(Tela& t);
    void grafico(Tela& t, Rettangolo r, const std::string& titolo, const std::function<double(double)>& f, bool due_versi, double qui) const;
    void levetta(Tela& t, int cx, int cy, int r, Asse x, Asse y, double zona, double fondo) const;
    void foglio_taratura(Tela& t);
    void foglio_insegna(Tela& t);
    void zona(Rettangolo r, std::function<void()> f) { zone_.emplace_back(r, std::move(f)); }
    int righe_regole() const { return (mio() ? static_cast<int>(regole().size()) : 0) + static_cast<int>(regole_tasti().size()); }

    LibroComandi& libro_;
    const Lettore& lettore_;
    const Legenda& legenda_;
    Palette palette_;
    Tinte ombra_{}, buio_{};
    Carattere piccolo_, doppio_, medio_;
    std::map<std::string, FoglioCose> fogli_;
    std::vector<std::pair<Rettangolo, std::function<void()>>> zone_;

    Pagina pagina_ = Pagina::pad;
    int riga_ = 0, colonna_ = 0, bottone_ = PROFILO;
    std::size_t vetrina_ = 0, quanti_ = 0;
    Ingressi ora_;
    std::optional<Apparecchio> attivo_;
    Grezzo grezzo_;
    std::optional<Taratore> taratore_;
    std::optional<Insegnante> insegnante_;
    bool cattura_ = false, pronta_ = false, rilascio_ = true, finita_ = false, altro_pad_ = false;
    double scade_ = 0, tempo_ = 0, prova_da_ = -10;
    Scossa saggio_;
    std::optional<Mappa> mappa_nuova_;
    std::string avviso_;
    bool avviso_male_ = false;
    double avviso_fino_ = 0;
};

class Pausa {
public:
    enum class Voce { riprendi, vista, aiuti, strumenti, soccorso, suono, comandi, impostazioni, esci };
    explicit Pausa(bool pista);
    std::optional<Voce> premi(const Lettore& l);                         // la voce scelta in questo quadro
    std::optional<Voce> clicca(int x, int y);
    void disegna(Tela& t, const Legenda& l, const std::string& vista, const std::string& aiuti, bool muto);

private:
    std::vector<Voce> voci_;
    std::size_t qui_ = 0;
    Carattere piccolo_, doppio_;
    bool pista_;
};

}  // namespace octane
