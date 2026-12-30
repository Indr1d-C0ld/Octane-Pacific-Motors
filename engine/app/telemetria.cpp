#include "telemetria.hpp"

#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <numeric>
#include <sstream>
#include <stdexcept>

#include "file_sicuro.hpp"
#include "partita.hpp"

namespace octane {

namespace {
float F(double v) { return static_cast<float>(v); }
constexpr const char* RALLENTATA = ", AL RALLENTATORE";
constexpr const char* TESTA = "t_s;metri;kmh;giri;gas;freno;sterzo_gradi;ax_g;ay_g;slittamento_ms;acqua_c;olio_bar;freni_c;marcia";
}  // namespace

// ---------------------------------------------------------------- le tracce

void Traccia::scrivi(const std::string& percorso) const {
    std::ofstream f(percorso, std::ios::binary);
    std::string t = titolo;                              // il nome di un rivale può venire da una mod: il punto e virgola qui separa le caselle
    for (char& c : t) if (c == ';' || static_cast<unsigned char>(c) < 32) c = ',';
    f << "# OCTANE;" << t << ';' << modello << ';' << giorno << ';' << (gara ? "gara" : "strada") << ';' << tempo << '\n' << TESTA << '\n';
    for (const Campione& c : punti)
        f << c.t << ';' << c.metri << ';' << c.kmh << ';' << c.giri << ';' << c.gas << ';' << c.freno << ';' << c.sterzo << ';' << c.ax << ';' << c.ay << ';' << c.slitta << ';' << c.acqua << ';' << c.olio << ';' << c.freni << ';' << c.marcia << '\n';
    if (!f.flush()) throw std::runtime_error("non riesco a scrivere " + percorso);
}

Traccia Traccia::leggi(const std::string& percorso) {
    std::ifstream f(percorso);
    std::string riga;
    const auto voci = [](const std::string& r) {
        std::vector<std::string> v;
        std::stringstream ss(r);
        for (std::string x; std::getline(ss, x, ';');) v.push_back(x);
        return v;
    };
    Traccia t;
    if (!std::getline(f, riga)) throw std::runtime_error(percorso + ": traccia vuota");
    const auto testa = voci(riga);
    if (testa.size() != 6 || testa[0] != "# OCTANE" || !std::getline(f, riga) || riga != TESTA) throw std::runtime_error(percorso + ": non è una traccia");
    try {
        t.titolo = testa[1], t.modello = testa[2], t.giorno = std::stoi(testa[3]), t.gara = testa[4] == "gara", t.tempo = std::stod(testa[5]);
        while (std::getline(f, riga) && t.punti.size() < 20000) {
            const auto v = voci(riga);
            if (v.size() != 14) throw std::runtime_error("riga incompleta");
            Campione c;
            float* const dove[] = {&c.t, &c.metri, &c.kmh, &c.giri, &c.gas, &c.freno, &c.sterzo, &c.ax, &c.ay, &c.slitta, &c.acqua, &c.olio, &c.freni};
            for (std::size_t i = 0; i < 13; ++i) if (*dove[i] = std::stof(v[i]); !std::isfinite(*dove[i])) throw std::runtime_error("un numero che non è un numero");
            c.marcia = std::stoi(v[13]), t.punti.push_back(c);
        }
    } catch (const std::exception& e) { throw std::runtime_error(percorso + ": " + e.what()); }
    return t;
}

void Archivio::apri(const std::string& cartella) {
    cartella_ = cartella, tracce_.clear(), file_.clear();
    std::error_code male;                                // una cartella che non si apre è come una cartella vuota
    if (cartella.empty() || !std::filesystem::is_directory(cartella, male)) return;
    std::vector<std::string> nomi;
    for (std::filesystem::directory_iterator d(cartella, male), fine; !male && d != fine; d.increment(male))
        if (const std::string n = d->path().filename().string(); n.size() == 14 && n.compare(0, 6, "corsa_") == 0 && n.compare(10, 4, ".csv") == 0 && std::all_of(n.begin() + 6, n.begin() + 10, [](unsigned char c) { return std::isdigit(c); })) nomi.push_back(n);
    std::sort(nomi.rbegin(), nomi.rend());
    for (const std::string& n : nomi) {
        prossima_ = std::max(prossima_, std::stoi(n.substr(6, 4)) + 1);
        try { tracce_.push_back(Traccia::leggi(cartella + "/" + n)), file_.push_back(n); } catch (const std::exception&) {}   // una traccia rovinata non ferma il gioco
    }
}

void Archivio::metti(Traccia t) {
    if (t.punti.size() < 2) return;
    char nome[40];
    std::snprintf(nome, sizeof nome, "corsa_%04d.csv", prossima_ % 10000), ++prossima_;
    if (!cartella_.empty()) {
        try { std::filesystem::create_directories(cartella_), t.scrivi(cartella_ + "/" + nome), guaio_.clear(); }   // la telemetria è un di più: se il disco non vuole, la gara vale lo stesso
        catch (const std::filesystem::filesystem_error& e) { guaio_ = motivo_disco(e.code()); }
        catch (const std::exception& e) { guaio_ = e.what(); }
    }
    tracce_.insert(tracce_.begin(), std::move(t)), file_.insert(file_.begin(), nome);
    const auto migliore = [&](std::size_t i) {
        const Traccia& x = tracce_[i];
        return x.gara && x.tempo > 0 && std::none_of(tracce_.begin(), tracce_.end(), [&](const Traccia& y) { return y.gara && y.modello == x.modello && y.tempo > 0 && y.tempo < x.tempo; });
    };
    for (std::size_t i = tracce_.size(); tracce_.size() > QUANTE && i-- > 1;) {
        if (migliore(i)) continue;
        if (std::error_code e; !cartella_.empty()) std::filesystem::remove(cartella_ + "/" + file_[i], e);
        tracce_.erase(tracce_.begin() + static_cast<std::ptrdiff_t>(i)), file_.erase(file_.begin() + static_cast<std::ptrdiff_t>(i));
    }
}

// ---------------------------------------------------------------- l'osservatore

Osservatore::Osservatore(Partita& p, const Guida& g, std::string titolo, bool gara) : partita_(p), g_(g) {
    traccia_.titolo = std::move(titolo), traccia_.modello = p.attiva().tipo->id, traccia_.giorno = p.giorno, traccia_.gara = gara;
    prima_ = g.tempo(), marcia_ = g.veicolo().stato().marcia, imbardata_ = g.veicolo().stato().imbardata;
    p.conta(gara ? "uscite_pista" : g.passo_alto() ? "uscite_alto" : g.passo() ? "uscite_passo" : g.collina() ? "uscite_collina" : g.acquedotto() ? "uscite_acquedotto" : "uscite_strada");
}

void Osservatore::guarda(bool traccia) {
    const auto& st = g_.veicolo().stato();
    const auto& s = g_.veicolo().scheda();
    const double ora = g_.tempo(), dt = ora - prima_, v = std::hypot(st.u, st.v), kmh = v * 3.6;
    if (dt <= 0) return;
    prima_ = ora;
    const auto piu = [&](const char* k, double q) { conti_[k] += q; };
    const auto massimo = [&](const char* k, double q) { double& x = conti_[k]; x = std::max(x, q); };
    const Comandi& mani = const_cast<Guida&>(g_).mia().ultimi;
    double slitta = 0;
    for (int i = 0; i < 4; ++i)
        if (g_.veicolo().motrice(i)) slitta = std::max(slitta, std::abs(st.ruote[i].omega * s.gomme.raggio - st.u));
    const double freni = std::max({st.ruote[0].freno, st.ruote[1].freno, st.ruote[2].freno, st.ruote[3].freno});

    piu("km", v * dt * 1e-3), piu("secondi", dt);
    const bool alto = g_.passo_alto() != nullptr, passo = g_.passo() && !alto;
    if (!traccia_.gara) piu(alto ? "km_alto" : passo ? "km_passo" : g_.collina() ? "km_collina" : g_.acquedotto() ? "km_acquedotto" : "km_litoranea", v * dt * 1e-3);
    if (passo) massimo("passo_kmh_max", kmh), massimo("passo_freni_max", freni);
    if (alto) massimo("alto_kmh_max", kmh);
    if (g_.collina()) massimo("collina_kmh_max", kmh);
    if (g_.acquedotto()) massimo("acquedotto_kmh_max", kmh);
    if (g_.inquadratura() == Inquadratura::abitacolo) piu("km_abitacolo", v * dt * 1e-3);
    if (g_.aiuti() == 2) piu("km_esperto", v * dt * 1e-3);
    massimo("kmh_max", kmh), massimo("giri_max", g_.veicolo().giri()), massimo("acqua_max", st.liquidi.acqua), massimo("freni_max", freni);
    if (st.urto.libera > 0.5 && !g_.contatto().attivo && !g_.tocca(0)) {
        massimo("g_curva_max", std::abs(st.ay) / GRAVITA), massimo("g_frenata_max", -st.ax / GRAVITA), massimo("g_scatto_max", st.ax / GRAVITA);
    }
    if (st.marcia != marcia_) {
        if (st.marcia > marcia_ && marcia_ > 0 && s.trasmissione.tipo == TipoCambio::manuale) piu("cambiate", 1);
        marcia_ = st.marcia;
    }
    if (slitta > 3 && mani.gas > 0.4 && st.u > 0.3) piu("sgommata_m", v * dt), piu("fumo_s", dt);
    // la derapata: la coda che scorre davvero, a una velocità da strada
    const double deriva = v > 6 ? std::abs(std::atan2(st.v, std::max(1.0, st.u))) * 180 / PI : 0;
    if (deriva > 9) derapata_ += v * dt, piu("derapata_m", v * dt), piu("passo_derapata_m", passo ? v * dt : 0), piu("acquedotto_derapata_m", g_.acquedotto() ? v * dt : 0), piu("alto_derapata_m", alto ? v * dt : 0), dritto_ = 0;
    else if (derapata_ > 0 && (dritto_ += dt) > 0.6) derapata_ = 0;
    massimo("derapata_max", derapata_);
    if (std::abs(std::remainder(st.imbardata - imbardata_, 2 * PI)) > PI / 2) { if (!girata_ && v < 25) piu("testacoda", 1); girata_ = true; }
    if (std::abs(std::remainder(st.imbardata - imbardata_, 2 * PI)) < 0.6 || v < 0.5) { girata_ = false; }
    if (!girata_ && v > 3) imbardata_ += std::remainder(st.imbardata - imbardata_, 2 * PI) * std::min(1.0, dt * 0.8);   // la direzione di marcia, che cambia piano con la strada
    veloce_ = kmh > 160 ? veloce_ + dt : 0, massimo("oltre_160_max", veloce_);
    if (kmh > 160) piu("km_oltre_160", v * dt * 1e-3);
    if (!g_.acquedotto() && std::abs(g_.scarto()) > (g_.collina() ? 6.4f : 5.6f)) piu("sterrato_m", v * dt);
    if (st.acceso != acceso_) { if (!st.acceso && st.liquidi.benzina > 0) piu("spento", 1); acceso_ = st.acceso; }
    if (st.liquidi.benzina <= 0 && !secco_) piu("a_secco", 1), secco_ = true;
    if (st.liquidi.bolle && !caldo_) piu("bollita", 1);
    caldo_ = st.liquidi.bolle;
    if (const bool tocca = st.urto.libera < 0.05; tocca && !strisciata_) piu("urti", 1), strisciata_ = true;
    else if (!tocca && st.urto.libera > 0.5) strisciata_ = false;
    massimo("urto_max", st.urto.picco_g);
    if (g_.rientri() != rientri_) piu("soccorsi", g_.rientri() - rientri_), rientri_ = g_.rientri();
    if (g_.rivale() && !traccia_.gara) {
        const bool davanti = g_.distacco() < -4.0f;
        if (davanti && !davanti_ && v > 5) piu("sorpassi", 1);
        if (davanti || g_.distacco() > 4.0f) davanti_ = davanti;
    }
    if (traccia && ora - campione_ >= (traccia_.gara ? 0.02 : 0.1) - 1e-9 && traccia_.punti.size() < 16000) {
        campione_ = ora;
        traccia_.punti.push_back({F(ora), F(traccia_.gara || g_.versante() ? g_.posizione() : g_.chilometri() * 1000), F(st.u * 3.6), F(g_.veicolo().giri()), F(mani.gas), F(mani.freno), F(st.sterzo * 180 / PI), F(st.ax / GRAVITA), F(st.ay / GRAVITA),
                                  F(slitta), F(st.liquidi.acqua), F(st.liquidi.pressione_olio), F(freni), st.marcia});
    }
    if (ora - versato_ > 0.5) versa(), versato_ = ora;
}

void Osservatore::versa() {
    partita_.diario.a_parte = g_.marca();
    for (const auto& [k, q] : conti_) if (q != 0) partita_.conta(k, q);
    partita_.diario.a_parte.clear();
    conti_.clear();
}

void Osservatore::chiudi(double tempo) {
    versa();
    const auto& f = g_.fatica();
    partita_.conta("gomme_mj", f.gomme), partita_.conta("freni_mj", f.freni);
    const double km = g_.chilometri();
    partita_.diario.primato(traccia_.modello, "uscita_max", km);
    if (!traccia_.gara && !g_.versante() && km > 0.2) {
        char b[80];
        std::snprintf(b, sizeof b, "%.1f KM, PUNTA %.0f KM/H", km, std::accumulate(traccia_.punti.begin(), traccia_.punti.end(), 0.0, [](double m, const Campione& c) { return std::max(m, static_cast<double>(c.kmh)); }));
        std::string testo = b;
        std::replace(testo.begin(), testo.end(), '.', ',');
        partita_.annota("strada", traccia_.titolo + ": " + testo);
    }
    if (g_.marca() == "lento") traccia_.titolo += RALLENTATA;   // il tempo resta scritto, ma si sa come è venuto
    traccia_.tempo = traccia_.gara || g_.versante() || tempo > 0 ? tempo : traccia_.punti.empty() ? 0 : traccia_.punti.back().t - traccia_.punti.front().t;
    partita_.tracce.metti(std::move(traccia_));
}

}  // namespace octane
