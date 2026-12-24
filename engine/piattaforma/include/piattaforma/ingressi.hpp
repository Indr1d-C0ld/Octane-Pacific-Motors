#pragma once
// Quello che le mani stanno facendo, senza SDL: lo riempiono le periferiche, lo leggono i comandi e le prove.
// I tasti hanno il numero che la tastiera manda sul cavo (USB HID, lo stesso di SDL_Scancode): non dipende dalla lingua.

#include <array>
#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

namespace octane {

// I controlli di un pad qualunque, per posizione: `a` è il tasto in basso, `b` quello a destra, anche dove c'è scritta un'altra lettera
enum class Controllo { a, b, x, y, lb, rb, back, start, home, ls, rs, su, giu, sinistra, destra, toccato, extra, p1, p2, p3, p4,
                       lt, rt, lx_meno, lx_piu, ly_meno, ly_piu, rx_meno, rx_piu, ry_meno, ry_piu, N, nessuno = -1 };
inline constexpr std::size_t CONTROLLI = static_cast<std::size_t>(Controllo::N), PULSANTI = static_cast<std::size_t>(Controllo::lt), TASTI = 512;
enum Asse { LX, LY, RX, RY, LT, RT, ASSI };        // levette da -1 a 1 (destra e giù positivi), grilletti da 0 a 1

struct Ingressi {
    std::array<bool, TASTI> tasti{}, tasti_scesi{};               // premuti adesso; premuti in questo quadro, anche se già lasciati
    std::array<bool, PULSANTI> pulsanti{}, pulsanti_scesi{};
    std::array<double, ASSI> assi{};
    bool pad = false;                                             // ce n'è uno collegato
    void quadro_nuovo() { tasti_scesi.fill(false), pulsanti_scesi.fill(false); }
    // Per le prove: come se ci fossero le dita
    void premi(int tasto) { tasti[static_cast<std::size_t>(tasto)] = tasti_scesi[static_cast<std::size_t>(tasto)] = true; }
    void lascia(int tasto) { tasti[static_cast<std::size_t>(tasto)] = false; }
    void premi(Controllo c) { pulsanti[static_cast<std::size_t>(c)] = pulsanti_scesi[static_cast<std::size_t>(c)] = true; }
    void lascia(Controllo c) { pulsanti[static_cast<std::size_t>(c)] = false; }
};

// Un pad collegato, come si presenta
struct Apparecchio {
    std::uint32_t id = 0;
    std::uint16_t vid = 0, pid = 0;
    std::string nome, guida;                                      // guida: il GUID di SDL, per scriverne la mappa
    bool noto = false;                                            // si sa quale tasto è quale
    bool vibra = false, senza_fili = false;
    int batteria = -1;                                            // per cento; -1 non lo dice
    std::string sigla() const { char b[10]; static constexpr char C[] = "0123456789abcdef"; for (int i = 0; i < 4; ++i) b[i] = C[vid >> (12 - 4 * i) & 15], b[5 + i] = C[pid >> (12 - 4 * i) & 15]; b[4] = ':', b[9] = 0; return b; }
};

// Un apparecchio qualunque letto senza sapere che cos'è: serve a insegnarne i tasti
struct Grezzo {
    std::vector<double> assi;                                     // -1..1
    std::vector<bool> pulsanti;
    std::vector<int> croci;                                       // 1 su, 2 destra, 4 giù, 8 sinistra
};

}  // namespace octane
