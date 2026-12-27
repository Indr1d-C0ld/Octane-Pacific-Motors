#include "notifiche.hpp"

#include <algorithm>
#include <cmath>

#include "impostazioni.hpp"
#include "scritte.hpp"

namespace octane {

namespace {
const std::string DATI = OCTANE_DATI;
constexpr const char* TITOLO[] = {"OBIETTIVO DI BRONZO", "OBIETTIVO D'ARGENTO", "OBIETTIVO D'ORO", "OBIETTIVO DI PLATINO", "IMPRESA"};
constexpr std::uint8_t METALLO[] = {TERRA * 16 + 9, CROMO * 16 + 12, LUCI * 16 + 9, CIELO * 16 + 13, LUCI * 16 + 5};
}  // namespace

Notifiche::Notifiche() : piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()), icone_(FoglioCose::carica(DATI + "/sprite/traguardi")) {}

bool Notifiche::aspetta() const { return strada_ && impostazioni().di(V::annunci) == 1 && da_ == 0; }

void Notifiche::avanza(double dt, Partita& p) {
    if ((controllo_ += dt) >= 0.5) {
        controllo_ = 0;
        for (const Obiettivo* o : p.diario.controlla(p.giorno, Obiettivi::del_gioco())) {
            if (impostazioni().si(V::annunci)) coda_.push_back(o);
            p.annota("obiettivo", grande_scritto(o->nome) + ": " + std::string(TITOLO[o->grado]));
        }
    }
    if (coda_.empty() || aspetta()) return;
    if (da_ == 0) ++rintocchi_;
    // se ne arrivano tanti insieme, ognuno si ferma meno
    if ((da_ += dt * (coda_.size() > 3 ? 1.8 : 1.0) / std::max(0.5, impostazioni().cento(V::durata_annunci))) >= DURA) coda_.pop_front(), da_ = 0;
}

void Notifiche::disegna(Tela& t) const {
    if (coda_.empty() || aspetta()) return;
    const Obiettivo& o = *coda_.front();
    const std::string nome = grande_scritto(o.nome);
    constexpr int ALTO = 62;
    const int largo = std::clamp(80 + std::max(doppio_.misura(nome), piccolo_.misura(o.testo)) + 18, 300, 620), x = (LARGHEZZA_TELA - largo) / 2;
    // scende rimbalzando appena, resta, risale
    const double giu = std::min(1.0, da_ / 0.35), su = std::clamp((da_ - (DURA - 0.3)) / 0.3, 0.0, 1.0);
    const double posto = giu < 1 ? 1 - std::pow(1 - giu, 3) : 1 - su * su;
    const int y = -ALTO - 4 + I((ALTO + 4 + 42) * posto) + (giu >= 1 && da_ < 0.5 ? I(3 * std::sin((da_ - 0.35) / 0.15 * PI)) : 0);
    t.togli_ritaglio();
    t.rettangolo_pieno(x + 4, y + 4, largo, ALTO, tinta::NERO), t.rettangolo_pieno(x, y, largo, ALTO, tinta::INCHIOSTRO);
    t.cornice(x, y, largo, ALTO, METALLO[o.grado]), t.cornice(x + 2, y + 2, largo - 4, ALTO - 4, tinta::NOTTE);
    t.rettangolo_pieno(x + 3, y + 3, 64, ALTO - 6, tinta::NOTTE);
    Posa_sprite p;
    p.x = static_cast<float>(x + 35), p.y = static_cast<float>(y + ALTO / 2);
    const std::string icona = o.serie.empty() ? o.id : o.serie + "_" + std::to_string(o.grado);
    icone_.incolla(t, icone_.trova(icone_.ha(icona) ? icona : "ignota"), 1, p, tinte_uguali(), tinte_uguali());
    piccolo_.disegna(t, x + 78, y + 10, TITOLO[o.grado], METALLO[o.grado]);
    doppio_.disegna(t, x + 78, y + 22, nome, tinta::AVORIO), piccolo_.disegna(t, x + 78, y + 44, o.testo, tinta::SABBIA);
    // il riflesso che corre sul metallo, una volta
    const double r = (da_ - 0.5) / 0.55;
    if (r > 0 && r < 1)
        for (int j = 1; j < ALTO - 1; ++j)
            for (int k = 0; k < 9; ++k) {
                const int px = x + I(r * (largo + 60)) - 30 + k - j / 2;
                if (px > x && px < x + largo - 1 && (k > 2 && k < 6 ? true : (px + y + j) % 2 == 0) && t.at(px, std::max(0, y + j)) != tinta::INCHIOSTRO) t.pixel(px, y + j, tinta::BIANCO);
            }
}

}  // namespace octane
