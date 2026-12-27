#pragma once
// La schermata IMPOSTAZIONI: cinque pagine di voci, e di fianco che cosa fa quella dove si è. Vale tutto subito.
// Qui non c'è SDL: dice che cosa è cambiato, e chi la apre lo applica.

#include <functional>
#include <optional>
#include <string>
#include <utility>
#include <vector>

#include "comandi.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/palette.hpp"
#include "grafica/tela.hpp"
#include "impostazioni.hpp"
#include "legenda.hpp"
#include "suono.hpp"

namespace octane {

class SchermataImpostazioni {
public:
    SchermataImpostazioni(Impostazioni& i, const Legenda& l, int schermi = 1);

    void premi(const Lettore& l);
    void avanza(double dt) { tempo_ += dt; }
    void clicca(int x, int y);
    void disegna(Tela& t);
    bool finita() const { return finita_; }
    std::optional<V> apre() { return std::exchange(apre_, std::nullopt); }   // si è scelta una voce che porta altrove
    QuadroSonoro suono() const;                          // l'assaggio del volume appena toccato
    const Palette& palette() const { return palette_; }

    void vai(PaginaImpostazioni p, int riga = 0);
    PaginaImpostazioni pagina() const { return pagina_; }
    int riga() const { return riga_; }
    void sposta(int di);                                 // su e giù
    void cambia(int di);                                 // un passo di quella voce
    void conferma();
    void ripristina();                                   // quella voce torna com'era di fabbrica
    const Voce_impostazione* qui() const { return riga_ < static_cast<int>(righe_.size()) ? righe_[static_cast<std::size_t>(riga_)] : nullptr; }
    void avvisa(const std::string& s, bool male) { avviso_ = s, male_ = male, fino_ = tempo_ + 3; }

private:
    void toccata(V v);
    bool dorme(V v) const;                               // c'è, ma adesso non conta: dice perché di fianco
    void spiegazione(Tela& t);
    void esempio(Tela& t, const Voce_impostazione& v, int y);
    void zona(Rettangolo r, std::function<void()> f) { zone_.emplace_back(r, std::move(f)); }

    Impostazioni& i_;
    const Legenda& legenda_;
    int schermi_;
    Palette palette_;
    Carattere piccolo_, doppio_;
    PaginaImpostazioni pagina_ = PaginaImpostazioni::video;
    std::vector<const Voce_impostazione*> righe_;        // dopo queste, «rimetti la pagina» e «rimetti tutto»
    int riga_ = 0;
    bool finita_ = false, male_ = false, sicuro_ = false;
    std::optional<V> apre_, assaggio_;
    double tempo_ = 0, fino_ = 0, assaggio_da_ = -10;
    int colpi_ = 0, rintocchi_ = 0;
    std::string avviso_;
    std::vector<std::pair<Rettangolo, std::function<void()>>> zone_;
};

}  // namespace octane
