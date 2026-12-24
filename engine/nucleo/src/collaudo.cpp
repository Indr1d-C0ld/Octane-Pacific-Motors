#include "nucleo/collaudo.hpp"

#include <algorithm>
#include <cmath>

#include "nucleo/aiuti.hpp"

namespace octane {

namespace {

Accelerazione una_partenza(const Scheda& s, double omega_partenza) {
    Veicolo v(s, s.telaio.carico_prova);
    Pilota p(Aiuti::turismo());
    p.regime_partenza(omega_partenza);
    // Motore su di giri a frizione premuta, freni tirati
    for (int i = 0; i < 360; ++i) {
        Comandi c;
        c.freno = 1.0;
        c.frizione = 1.0;
        if (s.trasmissione.tipo == TipoCambio::manuale) c.gas = std::clamp((omega_partenza - v.stato().omega_motore) * 0.02 + 0.08, 0.0, 1.0);
        v.passo(c);
    }
    Accelerazione a;
    a.tempi.assign(s.prove.tempi.size(), 0.0);
    double scatta = 0.0, arrivo = 0.0;
    const double t0 = v.stato().tempo, x0 = v.stato().percorso;
    ComandiGiocatore g;
    g.gas = 1.0;
    for (double t = 0.0; t < 60.0;) {
        const double u0 = v.stato().u, d0 = v.stato().percorso - x0;
        v.passo(p.traduci(g, v, PASSO));
        t = v.stato().tempo - t0;
        const double u = v.stato().u, d = v.stato().percorso - x0;
        const auto supera = [&](double soglia, double prima, double ora, double& dove) {
            if (dove == 0.0 && ora >= soglia) dove = t - PASSO * (ora - soglia) / std::max(1e-9, ora - prima);
        };
        supera(60.0 * MIGLIA_H, u0, u, a.t_0_60);
        supera(100.0 / 3.6, u0, u, a.t_0_100);
        supera(AVVIO_FOTOCELLULA, d0, d, scatta);
        if (arrivo == 0.0 && d >= QUARTO_MIGLIO + AVVIO_FOTOCELLULA) a.v_quarto = u;
        supera(QUARTO_MIGLIO + AVVIO_FOTOCELLULA, d0, d, arrivo);
        a.t_quarto = arrivo > 0.0 ? arrivo - scatta : 0.0;
        bool finita = a.t_quarto > 0.0 && a.t_0_100 > 0.0;
        for (std::size_t i = 0; i < a.tempi.size(); ++i) {
            supera(s.prove.tempi[i].first, u0, u, a.tempi[i]);
            finita = finita && a.tempi[i] > 0.0;
        }
        if (finita) break;
    }
    return a;
}

}  // namespace

Accelerazione prova_scatto(const Scheda& s) {
    if (s.trasmissione.tipo == TipoCambio::automatico) return una_partenza(s, 0.0);
    // Le riviste provavano più partenze e pubblicavano la migliore
    Accelerazione migliore;
    for (const double q : {0.6, 0.8, 1.0, 1.2}) {
        const double w = std::max(1.6 * s.motore.omega_minimo, q * s.motore.omega_coppia);
        const Accelerazione a = una_partenza(s, std::min(w, 0.95 * s.motore.omega_potenza));
        if (a.t_quarto > 0.0 && (migliore.t_quarto == 0.0 || a.t_quarto < migliore.t_quarto)) migliore = a;
    }
    return migliore;
}

double prova_velocita(const Scheda& s) {
    double massima = 0.0;
    const int ultima = static_cast<int>(s.trasmissione.rapporti.size());
    for (int m = std::max(1, ultima - 1); m <= ultima; ++m) {
        Veicolo v(s, s.telaio.carico_prova);
        v.lancia(25.0, m);
        // Con più coppia di quanta le gomme ne scaricano, a volante fermo e gas a fondo l'auto si gira. Il collaudatore la tiene dritta
        Pilota p(Aiuti::turismo());
        ComandiGiocatore g;
        g.gas = 1.0;
        for (int i = 0; i < 240 * 150; ++i) {
            Comandi c = p.traduci(g, v, PASSO);
            c.marcia = m;
            c.frizione = 0.0;
            v.passo(c);
        }
        massima = std::max(massima, v.stato().u);
    }
    return massima;
}

double prova_frenata(const Scheda& s, double da, int ripetizioni) {
    Veicolo v(s, s.telaio.carico_prova);
    double spazio = 0.0;
    for (int n = 0; n < ripetizioni; ++n) {
        const int ultima = static_cast<int>(s.trasmissione.rapporti.size());
        if (n > 0)   // venti secondi di marcia per tornare in velocità, con l'aria sui freni
            for (int k = 0; k < 20; ++k) {
                v.lancia(da * 0.7, ultima);
                Comandi c;
                c.marcia = ultima;
                c.frizione = 1.0;
                for (int i = 0; i < 240; ++i) v.passo(c);
            }
        v.lancia(da, ultima);
        Pilota p(Aiuti::turismo());
        const double x0 = v.stato().percorso;
        ComandiGiocatore g;
        g.freno = 1.0;
        for (int i = 0; i < 240 * 40 && v.stato().u > 0.05; ++i) {
            Comandi c = p.traduci(g, v, PASSO);
            c.marcia = ultima;
            c.frizione = 1.0;
            v.passo(c);
        }
        spazio = v.stato().percorso - x0;
    }
    return spazio;
}

void prova_curva(const Scheda& s, double raggio, double& tenuta, double& sottosterzo) {
    Veicolo v(s, s.telaio.carico_prova);
    const double passo = s.telaio.passo;
    // In seconda, come sempre; ma se le gomme cedono solo oltre il fuorigiri si misurerebbe il limitatore, e allora si sale di marcia
    const int ultima = static_cast<int>(s.trasmissione.rapporti.size());
    const double al_limite = std::sqrt(s.gomme.aderenza * s.gomme.laterale * GRAVITA * raggio) / s.gomme.raggio;   // rad/s della ruota
    const double u_piano = 8.5 * std::sqrt(raggio / 60.0);   // 0,12 g, sotto gli 0,15 da cui si misura il sottosterzo
    int marcia = std::min(2, ultima);
    if (u_piano * v.rapporto(marcia) < s.motore.omega_minimo * s.gomme.raggio) marcia = 1;
    while (marcia < ultima && al_limite * v.rapporto(marcia) > 0.95 * s.motore.omega_massimo) ++marcia;
    // Si parte piano, ma con il motore sopra il minimo: con un ponte lungo e camme da corsa sotto non tira, e l'auto si fermerebbe da sola
    double u_meta = std::clamp(1.15 * s.motore.omega_minimo * s.gomme.raggio / v.rapporto(marcia), 5.0, std::max(5.0, u_piano));
    v.lancia(u_meta, marcia);
    double integrale = 0.0, ay = 0.0, d_basso = 0.0, d_alto = 0.0, a_basso = 0.0, a_alto = 0.0;
    tenuta = 0.0;
    sottosterzo = 0.0;
    for (int i = 0; i < 240 * 150; ++i) {
        const StatoVeicolo& st = v.stato();
        if (i > 240 * 3) u_meta += 0.20 * PASSO;
        const double errore = st.u / raggio - st.r;
        integrale = std::clamp(integrale + errore * PASSO * 0.6, -0.4, 0.4);
        Comandi c;
        c.marcia = marcia;
        c.sterzo = std::atan(passo / raggio) + integrale + 0.10 * errore;
        c.gas = std::clamp(0.10 + 0.35 * (u_meta - st.u), 0.0, 0.8);
        v.passo(c);
        const double istante = std::abs(v.stato().ay) / GRAVITA;
        ay += (istante - ay) * PASSO / 0.4;
        if (a_basso == 0.0 && ay > 0.15) { a_basso = ay; d_basso = st.sterzo; }
        if (a_alto == 0.0 && ay > 0.40) { a_alto = ay; d_alto = st.sterzo; }
        if (std::abs(errore) < 0.05 && i > 240 * 3) tenuta = std::max(tenuta, ay);
        if (std::abs(errore) > 0.15 && i > 240 * 5) break;   // non tiene più la traiettoria
        if (std::abs(st.v) > 0.5 * st.u) break;              // girata
    }
    if (a_alto > 0.0) sottosterzo = (d_alto - d_basso) / (a_alto - a_basso) * 180.0 / PI;
}

Collaudo collauda(const Scheda& s) {
    Collaudo c;
    c.scatto = prova_scatto(s);
    c.v_massima = prova_velocita(s);
    c.frenata_60 = prova_frenata(s);
    prova_curva(s, 60.0, c.tenuta, c.sottosterzo);
    return c;
}

}  // namespace octane
