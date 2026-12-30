#pragma once
// Un calcolo in sottofondo che non fa aspettare chi lo lascia. Chi lo chiede tiene il Lavoro; quando il Lavoro se ne va prima della fine il risultato non serve più:
//   - un calcolo che prende uno std::stop_token lo guarda spesso: gli si dice di smettere e si aspetta quel momento, che arriva subito. Può leggere i file del gioco;
//   - un calcolo che non prende niente non si può fermare a metà: si lascia finire per conto suo. Può durare più di chi l'ha chiesto, e più del main: deve avere con
//     sé, in copia, tutto quello che usa. Niente riferimenti, niente file, niente cose condivise.

#include <chrono>
#include <concepts>
#include <exception>
#include <future>
#include <stop_token>
#include <thread>
#include <utility>

namespace octane {

template <class T> class Lavoro {
public:
    Lavoro() = default;
    template <class F> requires std::invocable<F&, std::stop_token> || std::invocable<F&>
    explicit Lavoro(F calcolo) : si_ferma_(std::invocable<F&, std::stop_token>) {
        std::promise<T> promessa;
        esito_ = promessa.get_future().share();
        std::thread([promessa = std::move(promessa), calcolo = std::move(calcolo), ferma = ferma_.get_token()]() mutable {
            try {
                if constexpr (std::invocable<F&, std::stop_token>) promessa.set_value(calcolo(ferma));
                else promessa.set_value(calcolo());
            } catch (...) { promessa.set_exception(std::current_exception()); }
        }).detach();
    }
    Lavoro(Lavoro&&) noexcept = default;
    Lavoro& operator=(Lavoro&& x) noexcept {
        if (this != &x) lascia(), ferma_ = std::move(x.ferma_), esito_ = std::move(x.esito_), si_ferma_ = x.si_ferma_;
        return *this;
    }
    ~Lavoro() { lascia(); }

    bool pronto() const { return esito_.valid() && esito_.wait_for(std::chrono::seconds(0)) == std::future_status::ready; }
    const T& esito() const { return esito_.get(); }   // aspetta, se non è finito; rilancia l'errore se il calcolo ne ha avuto uno

private:
    void lascia() noexcept {
        ferma_.request_stop();
        if (si_ferma_ && esito_.valid()) esito_.wait();
    }
    std::stop_source ferma_;
    std::shared_future<T> esito_;
    bool si_ferma_ = false;
};

}  // namespace octane
