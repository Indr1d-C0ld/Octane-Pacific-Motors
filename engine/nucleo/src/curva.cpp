#include "nucleo/curva.hpp"

#include <algorithm>
#include <stdexcept>

namespace octane {

Curva::Curva(std::vector<NodoCurva> nodi) : nodi_(std::move(nodi)) {
    if (nodi_.size() < 2) throw std::invalid_argument("curva: servono almeno due nodi");
    for (std::size_t i = 1; i < nodi_.size(); ++i)
        if (!(nodi_[i].x > nodi_[i - 1].x)) throw std::invalid_argument("curva: nodi non in ordine");
}

double Curva::operator()(double x) const {
    if (x <= nodi_.front().x) return nodi_.front().y;
    if (x >= nodi_.back().x) return nodi_.back().y;
    const auto dopo = std::upper_bound(nodi_.begin(), nodi_.end(), x, [](double v, const NodoCurva& n) { return v < n.x; });
    const NodoCurva &b = *dopo, &a = *(dopo - 1);
    const double l = b.x - a.x, t = (x - a.x) / l, t2 = t * t, t3 = t2 * t;
    return a.y * (2 * t3 - 3 * t2 + 1) + a.pendenza * l * (t3 - 2 * t2 + t) + b.y * (3 * t2 - 2 * t3) + b.pendenza * l * (t3 - t2);
}

}  // namespace octane
