#pragma once
// Curve a tratti con derivate continue (Hermite cubico). Fuori dagli estremi vale il valore dell'estremo.

#include <vector>

namespace octane {

struct NodoCurva {
    double x = 0.0, y = 0.0, pendenza = 0.0;
};

class Curva {
public:
    Curva() = default;
    explicit Curva(std::vector<NodoCurva> nodi);

    double operator()(double x) const;
    bool vuota() const { return nodi_.empty(); }
    const std::vector<NodoCurva>& nodi() const { return nodi_; }

private:
    std::vector<NodoCurva> nodi_;
};

}  // namespace octane
