#include "grafica/dati.hpp"

#include <atomic>
#include <filesystem>
#include <set>

namespace octane {

namespace {
struct Strati { std::string base; std::map<std::string, std::string> sopra; };
std::mutex serratura;
std::shared_ptr<const Strati> ora = std::make_shared<const Strati>();   // i fili che preparano le prove al banco leggono mentre il gioco va avanti
std::atomic<unsigned> giro{1};

std::shared_ptr<const Strati> strati() {
    const std::lock_guard<std::mutex> chiave(serratura);
    return ora;
}

// Il percorso dentro la cartella dei dati; vuoto se non è lì
std::string dentro(const Strati& s, const std::string& p) {
    return !s.base.empty() && p.size() > s.base.size() + 1 && p.compare(0, s.base.size(), s.base) == 0 && p[s.base.size()] == '/' ? p.substr(s.base.size() + 1) : std::string{};
}
}  // namespace

void strati_dati(const std::string& base, std::map<std::string, std::string> sopra) {
    auto s = std::make_shared<const Strati>(Strati{base, std::move(sopra)});
    const std::lock_guard<std::mutex> chiave(serratura);
    ora = std::move(s), ++giro;
}

std::string dato(const std::string& p) {
    const auto s = strati();
    if (s->sopra.empty()) return p;
    const auto q = s->sopra.find(dentro(*s, p));
    return q == s->sopra.end() ? p : q->second;
}

bool c_e_dato(const std::string& p) { return std::filesystem::exists(dato(p)); }

std::vector<std::string> elenco_dati(const std::string& cartella, const std::string& estensione) {
    std::set<std::string> v;
    std::error_code e;
    for (const auto& f : std::filesystem::directory_iterator(cartella, e))
        if (f.path().extension() == estensione) v.insert(cartella + "/" + f.path().filename().string());
    const auto s = strati();
    if (!s->sopra.empty()) {
        const std::string qui = dentro(*s, cartella + "/x");
        const std::string inizio = qui.empty() ? "" : qui.substr(0, qui.size() - 1);
        if (!qui.empty())
            for (const auto& [k, dove] : s->sopra)
                if (k.size() > inizio.size() + estensione.size() && k.compare(0, inizio.size(), inizio) == 0 && k.find('/', inizio.size()) == std::string::npos && k.compare(k.size() - estensione.size(), estensione.size(), estensione) == 0)
                    v.insert(s->base + "/" + k);
    }
    return {v.begin(), v.end()};
}

bool coperto(const std::string& inizio) {
    const auto s = strati();
    const auto q = s->sopra.lower_bound(inizio);
    return q != s->sopra.end() && q->first.compare(0, inizio.size(), inizio) == 0;
}

unsigned giro_dati() { return giro; }

namespace {
std::mutex serratura_frasi;
std::map<std::string, std::string> frasi;
std::set<std::string>* raccolta = nullptr;
std::set<std::string> spezzoni;
std::atomic<bool> frasi_accese{false};

bool cifra(char c) { return c >= '0' && c <= '9'; }
// I numeri, con virgole, punti e due punti in mezzo («1:12,4»), diventano un cancelletto solo
std::string cancelletti(const std::string& s, std::vector<std::string>* numeri) {
    std::string v;
    for (std::size_t i = 0; i < s.size();) {
        if (!cifra(s[i])) { v += s[i++]; continue; }
        std::size_t f = i;
        while (f < s.size() && (cifra(s[f]) || ((s[f] == ',' || s[f] == '.' || s[f] == ':') && f + 1 < s.size() && cifra(s[f + 1])))) ++f;
        if (numeri) numeri->push_back(s.substr(i, f - i));
        v += '#', i = f;
    }
    return v;
}
}  // namespace

void frasi_dati(std::map<std::string, std::string> f) {
    const std::lock_guard<std::mutex> chiave(serratura_frasi);
    spezzoni.clear(), frasi = std::move(f), frasi_accese = !frasi.empty() || raccolta;
}
void raccogli_frasi(std::set<std::string>* dove) {
    const std::lock_guard<std::mutex> chiave(serratura_frasi);
    raccolta = dove, frasi_accese = !frasi.empty() || raccolta;
}
bool ci_sono_frasi() { return frasi_accese; }
void gia_tradotta(const std::string& riga) {
    if (!frasi_accese) return;
    const std::lock_guard<std::mutex> chiave(serratura_frasi);
    if (spezzoni.size() > 4096) spezzoni.clear();
    spezzoni.insert(riga);
}
std::string con_cancelletti(const std::string& s) { return cancelletti(s, nullptr); }

std::string tradotta(const std::string& intera) {
    if (!frasi_accese) return intera;
    const std::size_t da = intera.find_first_not_of(' '), a = intera.find_last_not_of(' ');
    if (da == std::string::npos) return intera;
    const std::string s = intera.substr(da, a - da + 1);
    std::vector<std::string> numeri;
    const std::string chiave = cancelletti(s, &numeri);
    const std::lock_guard<std::mutex> blocco(serratura_frasi);
    if (spezzoni.contains(intera)) return intera;
    if (raccolta && chiave.size() > 1) raccolta->insert(chiave);
    auto q = frasi.find(s);
    if (q == frasi.end()) q = frasi.find(chiave);
    if (q == frasi.end()) return intera;
    std::string v = intera.substr(0, da);
    std::size_t n = 0;
    for (const char c : q->second) {
        if (c == '#' && n < numeri.size()) v += numeri[n++];
        else v += c;
    }
    return v + intera.substr(a + 1);
}

}  // namespace octane
