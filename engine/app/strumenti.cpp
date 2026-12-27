// Le due fasce delle viste esterne, con la mano di gioco/: fondo notte, turchese, crema e ambra. Ogni numero viene dal nucleo.

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <numbers>

#include "guida.hpp"
#include "impostazioni.hpp"

namespace octane {

void disegna_strumenti(Tela& t, const Veicolo& v, const Comandi& c, const Abitacolo::Lettura& l, const Quadro_corsa& q, const Carattere& piccolo, const Carattere& doppio, const Carattere& grande) {
    constexpr int W = LARGHEZZA_TELA;
    const auto& st = v.stato();
    char s[96];
    const Impostazioni& voglio = impostazioni();
    const bool miglia = voglio.si(V::unita);
    const auto maiuscole = [](std::string x) { for (char& k : x) k = static_cast<char>(std::toupper(static_cast<unsigned char>(k))); return x; };
    // sopra: il luogo, quanta strada è fatta, il rivale
    t.rettangolo_pieno(0, 0, W, FASCIA_ALTA, tinta::INCHIOSTRO), t.linea_orizzontale(0, W - 1, FASCIA_ALTA - 1, tinta::NOTTE);
    if (voglio.si(V::luogo)) doppio.disegna(t, 18, 11, q.luogo, tinta::TURCHESE);
    std::string chi = maiuscole(q.rivale);
    if (chi.size() > 5) chi = chi.substr(0, chi.size() - 5);   // senza l'anno
    const int x0 = 214, x1 = q.c_e_rivale ? std::min(560, W - 96 - doppio.misura(chi) - 22) : 560, px = x0 + static_cast<int>(static_cast<float>(x1 - x0) * std::clamp(q.percorso, 0.0f, 1.0f));
    if (voglio.si(V::luogo)) t.rettangolo_pieno(x0, 16, x1 - x0, 5, tinta::FUMO), t.rettangolo_pieno(x0, 16, px - x0, 5, tinta::TURCHESE);
    if (voglio.si(V::luogo)) for (int i = -5; i <= 5; ++i) t.linea_orizzontale(px - (5 - std::abs(i)), px + (5 - std::abs(i)), 18 + i, tinta::AVORIO);
    if (q.c_e_rivale && voglio.si(V::distacco)) {
        std::snprintf(s, sizeof s, "%+.0f M", static_cast<double>(q.distacco));
        doppio.disegna(t, W - 18, 11, s, q.distacco > 0 ? tinta::ARANCIO : tinta::TURCHESE, Allinea::destra);
        doppio.disegna(t, W - 96, 11, chi, tinta::SABBIA, Allinea::destra);
    }
    // sotto: prima riga, i numeri
    const int y = FASCIA_BASSA;
    t.rettangolo_pieno(0, y, W, ALTEZZA_TELA - y, tinta::INCHIOSTRO), t.rettangolo_pieno(0, y, W, 3, tinta::TURCHESE);
    std::snprintf(s, sizeof s, "%03.0f", l.mph * (miglia ? 1.0 : 1.609344));
    const int dopo = grande.disegna(t, 18, y + 14, s, tinta::AVORIO);
    doppio.disegna(t, dopo + 4, y + 28, miglia ? "MPH" : "KM/H", tinta::GRIGIO);
    std::snprintf(s, sizeof s, "%s%s", l.automatico ? "A" : "M", st.marcia < 0 ? "R" : st.marcia == 0 ? "F" : std::to_string(st.marcia).c_str());
    grande.disegna(t, 206, y + 14, s, tinta::SABBIA);
    std::snprintf(s, sizeof s, "%04.0f GIRI", l.giri);
    doppio.disegna(t, 294, y + 14, s, tinta::AVORIO);
    // il contagiri a tacche: turchese, ambra vicino al limite, rosso oltre
    const double fondo = std::ceil((l.rosso + 900) / 1000) * 1000;
    const int tacche = 58, bx = 294, by = y + 36;
    for (int i = 0; i < tacche; ++i) {
        const double g = (i + 0.5) / tacche * fondo;
        const bool acceso = g <= l.giri;
        const std::uint8_t col = g > l.rosso ? (acceso ? tinta::ROSSO : tinta::VINO) : g > l.rosso - 900 ? (acceso ? tinta::SABBIA : tinta::BOTTIGLIA) : acceso ? tinta::TURCHESE : tinta::BOTTIGLIA;
        t.rettangolo_pieno(bx + i * 7, by, 5, 10, col);
    }
    // livelli: benzina, acqua, olio
    const auto livello = [&](int x, const char* nome, double f, bool male) {
        if (!male && !voglio.si(V::livelli)) return;       // quello che sta finendo si vede comunque
        piccolo.disegna(t, x, y + 14, nome, tinta::GRIGIO);
        t.rettangolo_pieno(x, y + 26, 64, 20, tinta::NOTTE);
        for (int i = 0; i < 10; ++i) t.rettangolo_pieno(x + 2 + i * 6, y + 29, 5, 14, (i + 0.5) / 10 <= f ? (male ? tinta::ROSSO : tinta::TURCHESE) : tinta::BOTTIGLIA);
    };
    livello(722, "BENZINA", l.benzina, l.benzina < 0.12), livello(800, l.ad_aria ? "TESTE" : "ACQUA", l.acqua, l.acqua > 0.80), livello(878, "OLIO", l.olio, l.olio < 0.12);
    // chi ha il riduttore vede dove stanno le leve; chi ha il turbo, quanto spinge e quanta miscela resta
    if (l.riduttore >= 0) piccolo.disegna(t, 206, y + 46, l.riduttore == 2 ? "RIDOTTE" : l.riduttore == 1 ? "4 RUOTE" : "2 RUOTE", l.riduttore ? tinta::ARANCIO : tinta::GRIGIO);
    if (l.turbo) {
        const auto barra = [&](int by2, const char* nome, double f, std::uint8_t col) {
            piccolo.disegna(t, 206, by2, nome, tinta::GRIGIO);
            t.rettangolo_pieno(244, by2 - 1, 36, 8, tinta::NOTTE), t.rettangolo_pieno(244, by2 - 1, static_cast<int>(36 * std::clamp(f, 0.0, 1.0)), 8, col);
        };
        barra(y + 48, "TURBO", (l.soffio - 0.5) / 0.45, tinta::ARANCIO);
        if (l.miscela >= 0) barra(y + 60, "MISC.", l.miscela, l.miscela < 0.15 ? tinta::ROSSO : tinta::TURCHESE);
    }
    // seconda riga: i pedali, il messaggio, il tempo
    const auto pedale = [&](int x, const char* nome, double f, std::uint8_t col) {
        piccolo.disegna(t, x, y + 60, nome, tinta::GRIGIO);
        t.rettangolo_pieno(x + 38, y + 59, 52, 8, tinta::NOTTE), t.rettangolo_pieno(x + 38, y + 59, static_cast<int>(52 * std::clamp(f, 0.0, 1.0)), 8, col);
    };
    if (voglio.si(V::pedali)) pedale(18, "GAS", c.gas, tinta::TURCHESE), pedale(120, "FRENO", c.freno, tinta::ROSSO);
    if (!q.messaggio.empty()) doppio.disegna(t, 294, y + 56, q.messaggio, tinta::ARANCIO);
    const int decimi = static_cast<int>(std::floor(q.tempo * 10 + 1e-6));   // si contano i decimi interi: mai «00:60.0»
    std::snprintf(s, sizeof s, "%02d:%02d.%d", decimi / 600, decimi / 10 % 60, decimi % 10);
    if (voglio.si(V::tempo)) doppio.disegna(t, W - 18, y + 56, s, tinta::AVORIO, Allinea::destra);
    if (voglio.si(V::tasti)) q.legenda->riga(t, W / 2, y + 86, (l.riduttore >= 0 ? "{quattro_ruote} 4 RUOTE   {ridotte} RIDOTTE   " : "{sterzo_sinistra}{sterzo_destra} STERZO   ") + std::string("{gas} GAS   {freno} FRENO   {marcia_giu}{marcia_su} MARCIA   {freno_a_mano} FRENO A MANO   {vista} VISTA   {aiuti} AIUTI: ") + q.aiuti + "   {soccorso} SOCCORSO   {pausa} PAUSA", tinta::GRIGIO);
}

}  // namespace octane
