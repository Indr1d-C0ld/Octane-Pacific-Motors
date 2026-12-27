#include "grafica/strizza.hpp"
#include "grafica/dati.hpp"

#include <algorithm>
#include <bit>
#include <array>
#include <atomic>
#include <cmath>
#include <cstring>
#include <fstream>
#include <future>
#include <iterator>
#include <map>
#include <sstream>
#include <stdexcept>
#include <thread>

namespace octane {

namespace {

using U8 = std::uint8_t;
using U16 = std::uint16_t;
using U32 = std::uint32_t;
using U64 = std::uint64_t;

constexpr char FIRMA[4] = {'F', 'G', 'S', '1'};
constexpr int LARGO = 2048;                    // del foglio, come in fogli.py
constexpr std::size_t PER_BLOCCO = 3'000'000;  // pixel: più piccoli, il modello non fa in tempo a imparare

// ---- probabilità ----

constexpr int logistica(int d) {   // 4096 / (1 + e^(-d/256)), a tratti
    constexpr int T[33] = {1, 2, 3, 6, 10, 16, 27, 45, 73, 120, 194, 310, 488, 747, 1101, 1546, 2047, 2549, 2994, 3348, 3607, 3785, 3901, 3975, 4022, 4050, 4068, 4079, 4085, 4089, 4092, 4093, 4094};
    if (d > 2047) return 4095;
    if (d < -2047) return 1;
    const int k = (d + 2048) >> 7, r = (d + 2048) & 127;
    return (T[k] * (128 - r) + T[std::min(k + 1, 32)] * r + 64) >> 7;
}
constexpr std::array<std::int16_t, 4096> INVERSA = [] {
    std::array<std::int16_t, 4096> t{};
    int da = 0;
    for (int x = -2047; x <= 2047; ++x)
        for (const int v = logistica(x); da <= v; ++da) t[static_cast<std::size_t>(da)] = static_cast<std::int16_t>(x);
    for (; da < 4096; ++da) t[static_cast<std::size_t>(da)] = 2047;
    return t;
}();
constexpr int LOGISTICA_N = 4096;
constexpr std::array<std::int16_t, LOGISTICA_N> DIRITTA = [] {
    std::array<std::int16_t, LOGISTICA_N> t{};
    for (int i = 0; i < LOGISTICA_N; ++i) t[static_cast<std::size_t>(i)] = static_cast<std::int16_t>(logistica(i - 2048));
    return t;
}();
constexpr std::size_t PAZIENZA = 60;           // quante volte un contatore continua a rallentare
constexpr std::array<U16, PAZIENZA + 1> PASSO = [] {
    std::array<U16, PAZIENZA + 1> t{};
    for (std::size_t i = 0; i <= PAZIENZA; ++i) t[i] = static_cast<U16>(655360 / (static_cast<int>(i) * 10 + 17));
    return t;
}();

constexpr U32 mescola(U32 a, U32 b, U32 c) {
    const U64 h = ((U64{a} << 32 | b) ^ U64{c} * 0x9E3779B97F4A7C15u) * 0xD6E8FEB86659FD93u;
    return static_cast<U32>((h ^ h >> 29) * 0xBF58476D1CE4E5B9u >> 32);
}

constexpr int PARERI = 4, TABELLA = 16;        // quanti contesti si ascoltano, e di quanti bit sono le loro tabelle
using Contesti = std::array<U32, PARERI>;

// Codifica aritmetica di sì e no: quattro contatori danno il loro parere, una media pesata impara di chi fidarsi
template <bool SCRIVE>
class Aritmetica {
public:
    Aritmetica() : tabelle_(static_cast<std::size_t>(PARERI) << TABELLA) {
        for (auto& w : pesi_) w.fill(65536 * 3 / 10);
    }
    void leggi(const U8* da, const U8* fine) {
        da_ = da, fine_ = fine;
        for (int i = 0; i < 4; ++i) x_ = x_ << 8 | prossimo();
    }
    std::vector<U8> chiudi() {
        for (int i = 0; i < 4; ++i) fuori_.push_back(static_cast<U8>(a_ >> 24)), a_ <<= 8;
        return std::move(fuori_);
    }
    bool bit(const Contesti& c, std::size_t peso, bool b) {
        std::array<int, PARERI>& w = pesi_[peso];
        std::array<int, PARERI> s;
        std::array<Contatore*, PARERI> q;
        int somma = 0;
        for (std::size_t i = 0; i < PARERI; ++i) {
            q[i] = &tabelle_[i << TABELLA | c[i] >> (32 - TABELLA)];
            s[i] = INVERSA[q[i]->p >> 4];
            somma += (w[i] * s[i]) >> 8;
        }
        const int p = std::max(1, static_cast<int>(DIRITTA[static_cast<std::size_t>(std::clamp(somma >> 8, -2047, 2047) + 2048)]));
        const U32 meta = a_ + static_cast<U32>((static_cast<U64>(b_ - a_) * static_cast<U32>(p)) >> 12);
        if constexpr (!SCRIVE) b = x_ <= meta;
        if (b) b_ = meta;
        else a_ = meta + 1;
        while (((a_ ^ b_) & 0xff000000u) == 0) {
            if constexpr (SCRIVE) fuori_.push_back(static_cast<U8>(b_ >> 24));
            else x_ = x_ << 8 | prossimo();
            a_ <<= 8, b_ = b_ << 8 | 255;
        }
        const int sbaglio = ((b ? 4096 : 0) - p) * 10, meta_vera = b ? 65535 : 0;
        if (std::abs(sbaglio) > 80)   // chi era già sicuro, e aveva ragione, non ha niente da imparare
            for (std::size_t i = 0; i < PARERI; ++i) w[i] = std::clamp(w[i] + ((s[i] * sbaglio + 0x8000) >> 16), -(1 << 19), 1 << 19);
        for (Contatore* k : q) {
            k->p = static_cast<U16>(k->p + (((meta_vera - k->p) * PASSO[k->n]) >> 16));
            k->n = static_cast<U16>(k->n + (k->n < PAZIENZA));
        }
        return b;
    }
    int cifra(int v, int bit_, U32 dove, U32 a, U32 b, U32 c) {   // un numero di pochi bit, dal più alto
        U32 pre = 1;
        for (int k = bit_ - 1; k >= 0; --k) pre = pre * 2 + bit({mescola(pre, dove, 0), mescola(pre, dove + 1, a), mescola(pre, dove + 2, b), mescola(pre, dove + 3, c)}, 512 + (pre & 255), v >> k & 1);
        return static_cast<int>(pre - (1u << bit_));
    }
    int intero(int v, U32 dove) {   // con il segno: prima quanti bit, poi i bit
        const U32 z = SCRIVE ? static_cast<U32>(v) << 1 ^ static_cast<U32>(v >> 31) : 0;
        const int n = cifra(SCRIVE ? 32 - std::countl_zero(z) : 0, 5, 900 + dove * 8, 0, 0, 0);
        U32 u = 0;
        for (int k = n - 1; k >= 0; --k) u |= static_cast<U32>(cifra(static_cast<int>(z >> k & 1), 1, 5000 + dove * 64 + static_cast<U32>(n), static_cast<U32>(k), 0, 0)) << k;
        return static_cast<int>(u >> 1 ^ (~(u & 1) + 1));
    }

private:
    U32 prossimo() { return da_ < fine_ ? *da_++ : 0u; }
    struct Contatore { U16 p = 1u << 15, n = 0; };   // quanto è probabile il sì, e quante volte si è chiesto
    std::vector<Contatore> tabelle_;
    std::array<std::array<int, PARERI>, 1024> pesi_;
    std::vector<U8> fuori_;
    const U8 *da_ = nullptr, *fine_ = nullptr;
    U32 a_ = 0, b_ = ~0u, x_ = 0;
};

// ---- come sta insieme un foglio ----

struct Pezzo {
    int angolo = 0;                  // decimi di grado
    int strato = 0;
    Vignetta v;
    int uguale = -1;                 // lo stesso ritaglio di un pezzo di prima
};

struct Piano {
    std::vector<std::string> strati;
    std::vector<int> partenza;       // per ogni strato, quello che gli somiglia di più: il cerchio di serie, o lo stesso da fermo
    std::vector<Pezzo> pezzi;
    int w = 0, h = 0;
    std::vector<std::vector<int>> blocchi;

    void ordina() {   // chi somiglia a chi, dove va ogni ritaglio, e in che ordine si leggono i pixel
        partenza.assign(strati.size(), -1);
        for (std::size_t i = 0; i < strati.size(); ++i) {
            if (!strati[i].starts_with("ruote")) continue;
            std::string da = strati[i].ends_with("_mosse") ? strati[i].substr(0, strati[i].size() - 6) : "ruote";
            if (const auto k = std::find(strati.begin(), strati.end(), da); k != strati.end() && da != strati[i]) partenza[i] = static_cast<int>(k - strati.begin());
        }
        std::vector<int> soli;
        for (std::size_t i = 0; i < pezzi.size(); ++i)
            if (pezzi[i].uguale < 0) soli.push_back(static_cast<int>(i));
        const auto pezzo = [&](int i) -> Pezzo& { return pezzi[static_cast<std::size_t>(i)]; };
        std::vector<int> scaffali = soli;
        std::stable_sort(scaffali.begin(), scaffali.end(), [&](int a, int b) { const Vignetta &p = pezzo(a).v, &q = pezzo(b).v; return p.h != q.h ? p.h > q.h : p.w > q.w; });
        int x = 0, y = 0, alto = 0;
        for (const int i : scaffali) {
            Vignetta& v = pezzo(i).v;
            if (x + v.w > LARGO) x = 0, y += alto, alto = 0;
            alto = std::max(alto, v.h), v.x = x, v.y = y, x += v.w;
        }
        w = LARGO, h = y + alto;
        for (Pezzo& p : pezzi)
            if (p.uguale >= 0) p.v.x = pezzo(p.uguale).v.x, p.v.y = pezzo(p.uguale).v.y;
        std::stable_sort(soli.begin(), soli.end(), [&](int a, int b) {
            const Pezzo &p = pezzo(a), &q = pezzo(b);
            return std::tuple(std::abs(p.angolo), p.angolo < 0, p.strato) < std::tuple(std::abs(q.angolo), q.angolo < 0, q.strato);
        });
        std::size_t area = 0, fatta = 0;
        for (const int i : soli) area += static_cast<std::size_t>(pezzo(i).v.w) * static_cast<std::size_t>(pezzo(i).v.h);
        const std::size_t quanti = std::clamp<std::size_t>(area / PER_BLOCCO, 1, 16);
        blocchi.assign(quanti, {});
        for (std::size_t k = 0; k < soli.size(); ++k) {   // due viste gemelle stanno sempre nello stesso blocco
            const std::size_t b = std::min(quanti - 1, fatta * quanti / std::max<std::size_t>(1, area));
            for (const int g = std::abs(pezzo(soli[k]).angolo);; ++k) {
                blocchi[b].push_back(soli[k]);
                fatta += static_cast<std::size_t>(pezzo(soli[k]).v.w) * static_cast<std::size_t>(pezzo(soli[k]).v.h);
                if (k + 1 >= soli.size() || std::abs(pezzo(soli[k + 1]).angolo) != g) break;
            }
        }
    }
};

template <bool SCRIVE>
void elenco(Aritmetica<SCRIVE>& a, Piano& p) {
    const int strati = a.intero(static_cast<int>(p.strati.size()), 0), pezzi = a.intero(static_cast<int>(p.pezzi.size()), 1);
    if (strati < 1 || strati > 64 || pezzi < 1 || pezzi > 100000) throw std::runtime_error("elenco impossibile");
    p.strati.resize(static_cast<std::size_t>(strati)), p.pezzi.resize(static_cast<std::size_t>(pezzi));
    for (std::string& s : p.strati) {
        const int n = a.intero(static_cast<int>(s.size()), 2);
        if (n < 1 || n > 32) throw std::runtime_error("elenco impossibile");
        s.resize(static_cast<std::size_t>(n));
        for (char& c : s) c = static_cast<char>(a.cifra(static_cast<U8>(c), 8, 7000, 0, 0, 0));
    }
    std::map<std::tuple<int, int, int>, const Pezzo*> visti;   // angolo, strato, quante volte
    std::map<std::pair<int, int>, int> volte;
    const Pezzo fermo;
    const Pezzo* prima = &fermo;
    for (std::size_t i = 0; i < p.pezzi.size(); ++i) {
        Pezzo& q = p.pezzi[i];
        q.angolo = prima->angolo + a.intero(q.angolo - prima->angolo, 3);
        q.strato = a.cifra(q.strato, 6, 8000, static_cast<U32>(prima->strato), prima->angolo == q.angolo, 0);
        if (q.strato >= strati) throw std::runtime_error("elenco impossibile");
        const int n = volte[{q.angolo, q.strato}]++;
        const auto gemello = visti.find({-q.angolo, q.strato, n}), vicino = visti.find({1 << 30, q.strato, n});
        const bool specchio = gemello != visti.end();
        const Pezzo& r = specchio ? *gemello->second : vicino != visti.end() ? *vicino->second : fermo;
        const U32 d = specchio ? 10 : 20;
        q.v.w = r.v.w + a.intero(q.v.w - r.v.w, d), q.v.h = r.v.h + a.intero(q.v.h - r.v.h, d + 1);
        if (q.v.w < 1 || q.v.h < 1 || q.v.w > LARGO || q.v.h > 4096) throw std::runtime_error("misure impossibili");
        const int ax = specchio ? q.v.w - r.v.ax : r.v.ax;
        q.v.ax = ax + a.intero(q.v.ax - ax, d + 2), q.v.ay = r.v.ay + a.intero(q.v.ay - r.v.ay, d + 3);
        if (std::abs(q.v.ax) > 8192 || std::abs(q.v.ay) > 8192) throw std::runtime_error("misure impossibili");
        const bool doppio = a.bit({mescola(1, 9000, 0), mescola(1, 9001, static_cast<U32>(q.strato)), 0, 0}, 1000, q.uguale >= 0);
        if (doppio) {
            const int lontano = a.intero(static_cast<int>(i) - q.uguale, 5);
            if (lontano < 1 || lontano > static_cast<int>(i)) throw std::runtime_error("elenco impossibile");
            q.uguale = static_cast<int>(i) - lontano;
            const Pezzo& u = p.pezzi[static_cast<std::size_t>(q.uguale)];
            if (u.uguale >= 0 || u.v.w != q.v.w || u.v.h != q.v.h) throw std::runtime_error("elenco impossibile");
        } else q.uguale = -1;
        visti[{q.angolo, q.strato, n}] = &q, visti[{1 << 30, q.strato, n}] = &q, prima = &q;
    }
}

// Una copia con il bordo vuoto intorno: chi guarda i vicini non deve chiedersi se ci sono
class Tavola {
public:
    void prepara(int w, int h) { passo_ = w + 8, px_.assign(static_cast<std::size_t>(passo_) * static_cast<std::size_t>(h + 4), 0); }
    U8* riga(int y) { return px_.data() + static_cast<std::ptrdiff_t>(y + 2) * passo_ + 4; }
    int passo() const { return passo_; }

private:
    int passo_ = 0;
    std::vector<U8> px_;
};

template <bool SCRIVE>
void pixel(Aritmetica<SCRIVE>& a, const Piano& p, const std::vector<int>& quali, Immagine& im) {
    std::map<std::pair<int, int>, std::vector<int>> pronti;
    Tavola qui, gemella, partenza;
    const auto porta = [&](Tavola& t, const Vignetta& v, int angolo, int strato, bool specchio) {   // il disegno somigliante, spostato perché l'ancora coincida
        const auto f = pronti.find({angolo, strato});
        if (f == pronti.end()) return;
        for (const int j : f->second) {
            const Vignetta& r = p.pezzi[static_cast<std::size_t>(j)].v;
            const int x0 = specchio ? v.ax + r.ax - r.w : v.ax - r.ax, y0 = v.ay - r.ay;
            const int xa = std::max(x0, -2), xb = std::min(x0 + r.w, v.w + 2);
            for (int y = std::max(y0, -1), yb = std::min(y0 + r.h, v.h); y < yb; ++y) {
                const U8* da = im.riga(r.y + y - y0) + r.x;
                U8* u = t.riga(y);
                if (specchio) { for (int x = xa; x < xb; ++x) if (const U8 c = da[r.w - 1 - (x - x0)]) u[x] = c; }
                else for (int x = xa; x < xb; ++x) if (const U8 c = da[x - x0]) u[x] = c;
            }
        }
    };
    for (const int i : quali) {
        const Pezzo& z = p.pezzi[static_cast<std::size_t>(i)];
        const Vignetta& v = z.v;
        const auto strato = static_cast<U32>(z.strato), tipo = std::min(strato, 3u);
        qui.prepara(v.w, v.h), gemella.prepara(v.w, v.h), partenza.prepara(v.w, v.h);
        if (z.angolo < 0) porta(gemella, v, -z.angolo, z.strato, true);
        if (const int q = p.partenza[strato]; q >= 0) porta(partenza, v, z.angolo, q, false);
        const int passo = qui.passo();
        for (int y = 0; y < v.h; ++y) {
            U8* d = qui.riga(y);
            const U8 *m = gemella.riga(y), *q = partenza.riga(y), *su = d - passo, *susu = su - passo, *mu = m - passo, *qu = q - passo;
            U8* foglio = im.px.data() + static_cast<std::size_t>(v.y + y) * static_cast<std::size_t>(im.w) + v.x;
            if constexpr (SCRIVE) std::memcpy(d, foglio, static_cast<std::size_t>(v.w));
            for (int x = 0; x < v.w;) {
                const U32 W = d[x - 1], WW = d[x - 2], N = su[x], NW = su[x - 1], NE = su[x + 1], NN = susu[x], M = m[x], P = q[x];
                if ((W | WW | N | NW | NE | NN | M | P) == 0) {   // nel vuoto si va a grandi passi
                    int l = 1;
                    while (x + l < v.w && (su[x + l + 1] | susu[x + l] | m[x + l] | q[x + l]) == 0) ++l;
                    bool vuoto = true;
                    if constexpr (SCRIVE) vuoto = std::all_of(d + x, d + x + l, [](U8 c) { return c == 0; });
                    const auto lungo = static_cast<U32>(std::bit_width(static_cast<unsigned>(l)));
                    const U32 dopo = (m[x + l] != 0) | (q[x + l] != 0) << 1;
                    if (a.bit({mescola(7, lungo, tipo), mescola(8, x + l >= v.w, tipo), mescola(9, lungo, dopo << 6 | strato), mescola(10, dopo, tipo)}, 1004 + tipo, vuoto)) { x += l; continue; }
                }
                const U32 simili = (W == N) | (W == M) << 1 | (W == P) << 2 | (N == M) << 3 | (N == P) << 4 | (M == P) << 5 | (WW == W) << 6 | (WW == N) << 7 | (NE == N) << 8 | (NW == W) << 9 |
                                   (NW == N) << 10 | (NN == N) << 11 | (NE == W) << 12 | (WW == M) << 13 | (WW == P) << 14 | (NE == M) << 15;
                const U32 segni = (m[x - 1] == W) | (mu[x] == N) << 1 | (q[x - 1] == W) << 2 | (qu[x] == N) << 3 | (m[x + 1] == M) << 4 | (q[x + 1] == P) << 5 | (M == 0) << 6 | (P == 0) << 7;
                const U32 riga_pesi = static_cast<U32>((M != 0) | (P != 0) << 1 | (W == N) << 2 | (tipo == 0) << 3);
                // prima chi ha appena indovinato il pixel di sinistra: di solito basta una domanda
                std::array<U32, 8> candidati{W, N, M, P, WW, NE, NW, NN};
                if (M && m[x - 1] == W) std::swap(candidati[0], candidati[2]);
                else if (P && q[x - 1] == W) std::swap(candidati[0], candidati[3]);
                else if (WW != W) std::swap(candidati[0], candidati[4]);
                const U32 vero = SCRIVE ? d[x] : 0;
                bool trovato = false;
                U32 c = 0;
                for (U32 k = 0; k < 8; ++k) {
                    c = candidati[k];
                    bool gia = false;
                    for (U32 j = 0; j < k; ++j) gia |= candidati[j] == c;
                    if (gia) continue;
                    const U32 chi = (c == M) | (c == P) << 1 | (c == W) << 2 | (c == N) << 3 | (c == WW) << 4 | (c == NW) << 5 | (c == NE) << 6;
                    if (a.bit({mescola(simili, k, segni & 15), mescola(c | W << 8 | N << 16, chi, k), mescola(chi | tipo << 7, segni, c >> 4 << 4 | k), mescola(c | M << 8 | P << 16, segni & 15, k)}, k * 16 + riga_pesi, c == vero)) { trovato = true; break; }
                }
                if (!trovato) c = static_cast<U32>(a.cifra(static_cast<int>(vero), 8, 20, W, N >> 4, M));
                d[x++] = static_cast<U8>(c);
            }
            if constexpr (!SCRIVE) std::memcpy(foglio, d, static_cast<std::size_t>(v.w));
        }
        pronti[{z.angolo, z.strato}].push_back(i);
    }
}

U32 impronta(const Piano& p, const std::vector<int>& quali, const Immagine& im) {
    U64 h = 0xcbf29ce484222325u;
    for (const int i : quali) {
        const Vignetta& v = p.pezzi[static_cast<std::size_t>(i)].v;
        for (int y = 0; y < v.h; ++y) {
            const U8* r = im.riga(v.y + y) + v.x;
            int x = 0;
            for (; x + 8 <= v.w; x += 8) {
                U64 q = 0;
                for (int k = 0; k < 8; ++k) q |= U64{r[x + k]} << (8 * k);   // uguale su ogni macchina
                h = (h ^ q) * 0x9E3779B97F4A7C15u, h ^= h >> 32;
            }
            for (; x < v.w; ++x) h = (h ^ r[x]) * 0x100000001b3u;
        }
    }
    return static_cast<U32>(h ^ h >> 32);
}

void metti(std::vector<U8>& v, std::size_t n) { for (int k = 0; k < 4; ++k) v.push_back(static_cast<U8>(n >> (8 * k))); }

}  // namespace

std::vector<U8> strizza(const FoglioDisteso& f) {
    Piano p;
    std::map<std::string, int> visti;   // due ritagli con gli stessi pixel si salvano una volta sola
    const auto ritaglio = [&](const Vignetta& v) {
        if (v.x < 0 || v.y < 0 || v.w < 1 || v.h < 1 || v.x + v.w > f.im.w || v.y + v.h > f.im.h) throw std::runtime_error("un ritaglio esce dal foglio");
        std::vector<U8> u;
        for (int y = 0; y < v.h; ++y) u.insert(u.end(), f.im.riga(v.y + y) + v.x, f.im.riga(v.y + y) + v.x + v.w);
        return u;
    };
    std::vector<std::vector<U8>> disegni;
    for (const Disegno& d : f.disegni) {
        Pezzo q;
        q.angolo = static_cast<int>(std::lround(d.angolo * 10)), q.v = d.v;
        const auto k = std::find(p.strati.begin(), p.strati.end(), d.strato);
        q.strato = static_cast<int>(k - p.strati.begin());
        if (k == p.strati.end()) p.strati.push_back(d.strato);
        disegni.push_back(ritaglio(d.v));
        std::string chiave = std::to_string(d.v.w) + " ";
        chiave.append(disegni.back().begin(), disegni.back().end());
        const auto [dove, nuovo] = visti.emplace(std::move(chiave), static_cast<int>(p.pezzi.size()));
        if (!nuovo) q.uguale = dove->second;
        p.pezzi.push_back(q);
    }
    p.ordina();
    Immagine im;
    im.w = p.w, im.h = p.h, im.px.assign(static_cast<std::size_t>(p.w) * static_cast<std::size_t>(p.h), 0);
    for (std::size_t i = 0; i < p.pezzi.size(); ++i)
        for (int y = 0; y < p.pezzi[i].v.h; ++y) {
            const Vignetta& v = p.pezzi[i].v;
            std::memcpy(im.px.data() + static_cast<std::size_t>(v.y + y) * static_cast<std::size_t>(im.w) + v.x, disegni[i].data() + static_cast<std::size_t>(y) * static_cast<std::size_t>(v.w), static_cast<std::size_t>(v.w));
        }
    std::vector<std::vector<U8>> parti;
    {
        Aritmetica<true> a;
        elenco(a, p);
        parti.push_back(a.chiudi());
    }
    for (const auto& b : p.blocchi) {
        Aritmetica<true> a;
        pixel(a, p, b, im);
        parti.push_back(a.chiudi());
    }
    std::vector<U8> u(FIRMA, FIRMA + 4);
    metti(u, p.blocchi.size());
    for (std::size_t i = 0; i < parti.size(); ++i) metti(u, parti[i].size()), metti(u, i ? impronta(p, p.blocchi[i - 1], im) : 0);
    for (const auto& q : parti) u.insert(u.end(), q.begin(), q.end());
    return u;
}

struct FoglioStretto::Dentro {
    std::vector<U8> dati;
    std::vector<std::pair<std::size_t, std::size_t>> parti;   // da dove a dove; la prima è l'elenco
    std::vector<U32> impronte;
    Piano piano;
    FoglioDisteso foglio;
};

FoglioStretto::FoglioStretto(std::vector<U8> dati) : d_(std::make_unique<Dentro>()) {
    d_->dati = std::move(dati);
    const auto& b = d_->dati;
    const auto numero = [&](std::size_t i) {
        if (i + 4 > b.size()) throw std::runtime_error("file troncato");
        return static_cast<U32>(b[i]) | static_cast<U32>(b[i + 1]) << 8 | static_cast<U32>(b[i + 2]) << 16 | static_cast<U32>(b[i + 3]) << 24;
    };
    if (b.size() < 8 || std::memcmp(b.data(), FIRMA, 4) != 0) throw std::runtime_error("non è un foglio stretto");
    const std::size_t blocchi = numero(4);
    if (blocchi < 1 || blocchi > 64) throw std::runtime_error("blocchi impossibili");
    std::size_t da = 8 + 8 * (blocchi + 1);
    for (std::size_t i = 0; i <= blocchi; ++i) {
        const std::size_t n = numero(8 + 8 * i);
        d_->impronte.push_back(numero(12 + 8 * i));
        if (n > b.size() || da + n > b.size()) throw std::runtime_error("file troncato");
        d_->parti.emplace_back(da, da + n), da += n;
    }
    if (da != b.size()) throw std::runtime_error("il file è più lungo del dovuto");
    Aritmetica<false> a;
    a.leggi(b.data() + d_->parti[0].first, b.data() + d_->parti[0].second);
    Piano& p = d_->piano;
    elenco(a, p);
    p.ordina();
    if (p.h > 65536) throw std::runtime_error("misure impossibili");
    if (p.blocchi.size() != blocchi) throw std::runtime_error("blocchi impossibili");
    Immagine& im = d_->foglio.im;
    im.w = p.w, im.h = p.h, im.px.assign(static_cast<std::size_t>(p.w) * static_cast<std::size_t>(p.h), 0);
    for (const Pezzo& q : p.pezzi) d_->foglio.disegni.push_back({static_cast<float>(q.angolo) / 10.0f, p.strati[static_cast<std::size_t>(q.strato)], q.v});
}

FoglioStretto::~FoglioStretto() = default;
FoglioStretto::FoglioStretto(FoglioStretto&&) noexcept = default;
int FoglioStretto::blocchi() const { return static_cast<int>(d_->piano.blocchi.size()); }
FoglioDisteso& FoglioStretto::foglio() { return d_->foglio; }

void FoglioStretto::distendi(int blocco) {
    const auto k = static_cast<std::size_t>(blocco);
    const auto& quali = d_->piano.blocchi.at(k);
    const auto [da, a_] = d_->parti[k + 1];
    Aritmetica<false> a;
    a.leggi(d_->dati.data() + da, d_->dati.data() + a_);
    pixel(a, d_->piano, quali, d_->foglio.im);
    if (impronta(d_->piano, quali, d_->foglio.im) != d_->impronte[k + 1]) throw std::runtime_error("i pixel non tornano: il file è rovinato");
}

void leggi_insieme(int quanti, const std::function<void(int)>& f) {
    std::atomic<int> prossimo{0};
    const auto operaio = [&] { for (int k; (k = prossimo++) < quanti;) f(k); };
    std::vector<std::future<void>> altri;
    for (int k = 1; k < std::min(quanti, static_cast<int>(std::clamp(std::thread::hardware_concurrency(), 1u, 16u))); ++k) altri.push_back(std::async(std::launch::async, operaio));
    operaio();
    for (auto& a : altri) a.get();
}

std::vector<U8> leggi_file(const std::string& percorso) {
    std::ifstream f(dato(percorso), std::ios::binary | std::ios::ate);
    if (!f) throw std::runtime_error("impossibile aprire " + percorso);
    std::vector<U8> v(static_cast<std::size_t>(f.tellg()));
    f.seekg(0).read(reinterpret_cast<char*>(v.data()), static_cast<std::streamsize>(v.size()));
    if (!f) throw std::runtime_error("lettura interrotta: " + percorso);
    return v;
}

FoglioDisteso leggi_stretto(const std::string& percorso) try {
    FoglioStretto f(leggi_file(percorso));
    leggi_insieme(f.blocchi(), [&](int k) { f.distendi(k); });
    return std::move(f.foglio());
} catch (const std::runtime_error& e) {
    throw std::runtime_error(percorso + ": " + e.what());
}

FoglioDisteso leggi_disteso(const std::string& base) {
    FoglioDisteso u;
    u.im = Immagine::png(base + ".png");
    std::ifstream f(dato(base + ".fgl"));
    if (!f) throw std::runtime_error("impossibile aprire " + base + ".fgl");
    for (std::string r; std::getline(f, r);) {
        if (r.empty() || r[0] == '#') continue;
        std::istringstream s(r);
        Disegno d;
        Vignetta& v = d.v;
        if (!(s >> d.angolo >> d.strato >> v.x >> v.y >> v.w >> v.h >> v.ax >> v.ay)) throw std::runtime_error(base + ".fgl: riga incompleta");
        if (v.x < 0 || v.y < 0 || v.w < 1 || v.h < 1 || v.x + v.w > u.im.w || v.y + v.h > u.im.h) throw std::runtime_error(base + ".fgl: «" + r + "» esce dal foglio");
        u.disegni.push_back(std::move(d));
    }
    return u;
}

}  // namespace octane
