#include "banco.hpp"

#include <chrono>

#include "nucleo/motore.hpp"

namespace octane {

void Banco::raccogli(Prova& p, bool aspetta) {
    if (p.f.empty()) return;
    for (const auto& f : p.f)
        if (!aspetta && f.wait_for(std::chrono::seconds(0)) != std::future_status::ready) return;
    for (auto& f : p.f) {   // ogni prova riempie i suoi campi e lascia gli altri a zero
        const Numeri n = f.get();
        p.n.t100 += n.t100, p.n.t400 += n.t400, p.n.v400 += n.v400, p.n.massima += n.massima, p.n.frenata += n.frenata, p.n.calda += n.calda, p.n.tenuta += n.tenuta;
    }
    p.f.clear(), p.n.pronti = true;
}

const Numeri& Banco::chiedi(const std::string& chiave, const Scheda& s) {
    int in_corso = 0;
    for (auto& [k, p] : prove_) raccogli(p, false), in_corso += !p.f.empty();
    Prova& p = prove_[chiave];
    if (p.n.kg == 0) {
        const Motore m(s.motore);
        p.n.cv = m.potenza_massima() / 735.49875, p.n.giri_cv = m.omega_potenza() * 30 / PI, p.n.kg = s.telaio.massa;
        for (double w = s.motore.omega_minimo; w < s.motore.omega_massimo; w += 1)
            if (const double c = m.coppia_piena(w); c > p.n.nm) p.n.nm = c, p.n.giri_nm = w * 30 / PI;
    }
    if (!p.partita && in_corso < 2) {
        p.partita = true;
        const auto via = [&](auto prova) { p.f.push_back(std::async(std::launch::async, prova)); };
        via([s] { const Accelerazione a = prova_scatto(s); Numeri n; n.t100 = a.t_0_100, n.t400 = a.t_quarto, n.v400 = a.v_quarto * 3.6; return n; });
        via([s] { Numeri n; n.massima = prova_velocita(s) * 3.6; return n; });
        via([s] { Numeri n; n.frenata = prova_frenata(s), n.calda = prova_frenata(s, da_caldi(s) / 3.6, 5); return n; });
        via([s] { Numeri n; double sottosterzo = 0; prova_curva(s, 60.0, n.tenuta, sottosterzo); return n; });   // lo stesso raggio di collauda()
    }
    return p.n;
}

bool Banco::pronti(const std::string& chiave) {
    const auto p = prove_.find(chiave);
    if (p == prove_.end()) return false;
    raccogli(p->second, false);
    return p->second.n.pronti;
}

const Numeri& Banco::attendi(const std::string& chiave, const Scheda& s) {
    while (chiedi(chiave, s), !prove_[chiave].partita)
        for (auto& [k, p] : prove_) raccogli(p, true);
    raccogli(prove_[chiave], true);
    return prove_[chiave].n;
}

}  // namespace octane
