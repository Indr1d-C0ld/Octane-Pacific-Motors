#include "grafica/immagine.hpp"
#include "grafica/dati.hpp"

#include <array>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <stdexcept>

namespace octane {

namespace {

// Decompressione DEFLATE (RFC 1951), quanto basta per un PNG
class Sgonfia {
public:
    Sgonfia(const std::vector<std::uint8_t>& d, std::size_t da) : d_(d), i_(da) {}
    std::vector<std::uint8_t> tutto(std::size_t attesi) {
        std::vector<std::uint8_t> u;
        u.reserve(attesi), attesi_ = attesi;
        for (bool ultimo = false; !ultimo;) {
            ultimo = bit(1) != 0;
            switch (bit(2)) {
                case 0: copia(u); break;
                case 1: {
                    std::array<std::uint8_t, 320> l{};
                    for (std::size_t k = 0; k < 288; ++k) l[k] = static_cast<std::uint8_t>(k < 144 ? 8 : k < 256 ? 9 : k < 280 ? 7 : 8);
                    for (std::size_t k = 288; k < 320; ++k) l[k] = 5;
                    blocco(u, Codice(l.data(), 288), Codice(l.data() + 288, 32));
                    break;
                }
                case 2: dinamico(u); break;
                default: throw std::runtime_error("blocco sconosciuto");
            }
            if (u.size() > attesi) throw std::runtime_error("troppi dati");
        }
        return u;
    }

private:
    struct Codice {   // Huffman canonico: quanti codici per lunghezza, e i simboli in ordine
        std::array<int, 16> conta{};
        std::array<int, 320> simboli{};
        Codice(const std::uint8_t* l, int n) {
            for (int k = 0; k < n; ++k) ++conta[l[k]];
            conta[0] = 0;
            std::array<int, 16> da{};
            for (std::size_t k = 1; k < 15; ++k) da[k + 1] = da[k] + conta[k];
            for (int k = 0; k < n; ++k)
                if (l[k]) simboli[static_cast<std::size_t>(da[l[k]]++)] = k;
        }
    };
    unsigned bit(int n) {
        while (n_ < n) {
            if (i_ >= d_.size()) throw std::runtime_error("dati troncati");
            serbatoio_ |= static_cast<std::uint32_t>(d_[i_++]) << n_, n_ += 8;
        }
        const unsigned v = serbatoio_ & ((1u << n) - 1);
        serbatoio_ >>= n, n_ -= n;
        return v;
    }
    int simbolo(const Codice& c) {
        int codice = 0, primo = 0, indice = 0;
        for (std::size_t l = 1; l < 16; ++l) {
            codice |= static_cast<int>(bit(1));
            const int quanti = c.conta[l];
            if (codice - quanti < primo) return c.simboli[static_cast<std::size_t>(indice + codice - primo)];
            indice += quanti, primo = (primo + quanti) << 1, codice <<= 1;
        }
        throw std::runtime_error("codice impossibile");
    }
    void copia(std::vector<std::uint8_t>& u) {
        serbatoio_ = 0, n_ = 0;
        if (i_ + 4 > d_.size()) throw std::runtime_error("dati troncati");
        const std::size_t n = d_[i_] | static_cast<std::size_t>(d_[i_ + 1]) << 8;
        i_ += 4;
        if (i_ + n > d_.size()) throw std::runtime_error("dati troncati");
        ci_sta(u, n);
        u.insert(u.end(), d_.begin() + static_cast<std::ptrdiff_t>(i_), d_.begin() + static_cast<std::ptrdiff_t>(i_ + n));
        i_ += n;
    }
    void dinamico(std::vector<std::uint8_t>& u) {
        const int nl = static_cast<int>(bit(5)) + 257, nd = static_cast<int>(bit(5)) + 1, nc = static_cast<int>(bit(4)) + 4;
        static constexpr std::uint8_t ORDINE[19] = {16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15};
        std::array<std::uint8_t, 320> l{};
        for (int k = 0; k < nc; ++k) l[ORDINE[k]] = static_cast<std::uint8_t>(bit(3));
        const Codice lunghezze(l.data(), 19);
        l.fill(0);
        for (int k = 0; k < nl + nd;) {
            const int s = simbolo(lunghezze);
            if (s < 16) { l[static_cast<std::size_t>(k++)] = static_cast<std::uint8_t>(s); continue; }
            std::uint8_t v = 0;
            if (s == 16) { if (k == 0) throw std::runtime_error("ripetizione impossibile"); v = l[static_cast<std::size_t>(k - 1)]; }
            int n = s == 16 ? 3 + static_cast<int>(bit(2)) : s == 17 ? 3 + static_cast<int>(bit(3)) : 11 + static_cast<int>(bit(7));
            if (k + n > nl + nd) throw std::runtime_error("ripetizione impossibile");
            while (n--) l[static_cast<std::size_t>(k++)] = v;
        }
        blocco(u, Codice(l.data(), nl), Codice(l.data() + nl, nd));
    }
    void blocco(std::vector<std::uint8_t>& u, const Codice& lettere, const Codice& distanze) {
        static constexpr std::uint16_t LB[29] = {3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258};
        static constexpr std::uint8_t LE[29] = {0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0};
        static constexpr std::uint16_t DB[30] = {1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577};
        static constexpr std::uint8_t DE[30] = {0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13};
        while (true) {
            const int s = simbolo(lettere);
            if (s == 256) return;
            if (s < 256) { ci_sta(u, 1), u.push_back(static_cast<std::uint8_t>(s)); continue; }
            if (s > 285) throw std::runtime_error("lunghezza impossibile");
            const std::size_t n = LB[s - 257] + bit(LE[s - 257]);
            const int q = simbolo(distanze);
            if (q > 29) throw std::runtime_error("distanza impossibile");
            const std::size_t lontano = DB[q] + bit(DE[q]);
            if (lontano > u.size()) throw std::runtime_error("distanza impossibile");
            ci_sta(u, n);
            for (std::size_t k = 0, da = u.size() - lontano; k < n; ++k) u.push_back(u[da + k]);
        }
    }

    // Un file di pochi KB può gonfiarsi a gigabyte: ci si ferma al primo byte di troppo, non alla fine
    void ci_sta(const std::vector<std::uint8_t>& u, std::size_t n) const { if (n > attesi_ - u.size()) throw std::runtime_error("più dati di quanti ne servono alle sue misure"); }

    const std::vector<std::uint8_t>& d_;
    std::size_t i_, attesi_ = 0;
    std::uint32_t serbatoio_ = 0;
    int n_ = 0;
};

}  // namespace

constexpr std::size_t PIXEL_MASSIMI = 64u << 20;   // il foglio più grande del gioco ne ha 32

Immagine Immagine::png(const std::string& percorso) try {
    std::ifstream f(dato(percorso), std::ios::binary);
    if (!f) throw std::runtime_error("non si apre");
    const std::vector<char> c{std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>()};
    const std::vector<std::uint8_t> b(c.begin(), c.end());
    static constexpr std::uint8_t FIRMA[8] = {0x89, 'P', 'N', 'G', '\r', '\n', 0x1a, '\n'};
    if (b.size() < 33 || !std::equal(FIRMA, FIRMA + 8, b.begin())) throw std::runtime_error("non è un PNG");
    const auto numero = [&](std::size_t i) { return static_cast<std::uint32_t>(b[i]) << 24 | static_cast<std::uint32_t>(b[i + 1]) << 16 | static_cast<std::uint32_t>(b[i + 2]) << 8 | b[i + 3]; };
    Immagine im;
    im.w = static_cast<int>(numero(16)), im.h = static_cast<int>(numero(20));
    if (b[24] != 8 || b[25] != 3 || b[28] != 0) throw std::runtime_error("serve un PNG a 8 bit con tavolozza, senza interlacciamento");
    if (im.w <= 0 || im.h <= 0 || im.w > 16384 || im.h > 65536) throw std::runtime_error("misure impossibili");
    if (static_cast<std::size_t>(im.w) * static_cast<std::size_t>(im.h) > PIXEL_MASSIMI) throw std::runtime_error("troppo grande: più di 64 milioni di pixel");
    std::vector<std::uint8_t> z;
    for (std::size_t i = 8; i + 12 <= b.size();) {
        const std::size_t n = numero(i);
        if (i + 12 + n > b.size()) throw std::runtime_error("file troncato");
        if (b[i + 4] == 'I' && b[i + 5] == 'D' && b[i + 6] == 'A' && b[i + 7] == 'T') z.insert(z.end(), b.begin() + static_cast<std::ptrdiff_t>(i + 8), b.begin() + static_cast<std::ptrdiff_t>(i + 8 + n));
        i += 12 + n;
    }
    const auto w = static_cast<std::size_t>(im.w), h = static_cast<std::size_t>(im.h);
    std::vector<std::uint8_t> r = Sgonfia(z, 2).tutto((w + 1) * h);
    if (r.size() != (w + 1) * h) throw std::runtime_error("dati troncati");
    im.px.resize(w * h);
    for (std::size_t y = 0; y < h; ++y) {
        const std::uint8_t *q = &r[y * (w + 1)], *sopra = y ? &im.px[(y - 1) * w] : nullptr;
        std::uint8_t* u = &im.px[y * w];
        for (std::size_t x = 0; x < w; ++x) {
            const int a = x ? u[x - 1] : 0, s = sopra ? sopra[x] : 0, d = x && sopra ? sopra[x - 1] : 0;
            int p = 0;
            switch (q[0]) {
                case 0: break;
                case 1: p = a; break;
                case 2: p = s; break;
                case 3: p = (a + s) / 2; break;
                case 4: {
                    const int e = a + s - d, pa = std::abs(e - a), pb = std::abs(e - s), pc = std::abs(e - d);
                    p = pa <= pb && pa <= pc ? a : pb <= pc ? s : d;
                    break;
                }
                default: throw std::runtime_error("filtro sconosciuto");
            }
            u[x] = static_cast<std::uint8_t>(q[x + 1] + p);
        }
    }
    return im;
} catch (const std::runtime_error& e) {
    throw std::runtime_error(percorso + ": " + e.what());
}

}  // namespace octane
