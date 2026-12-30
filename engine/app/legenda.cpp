#include "legenda.hpp"

#include <algorithm>

#include "scritte.hpp"

namespace octane {

namespace {

const std::string DATI = OCTANE_DATI;
constexpr std::uint8_t GUSCIO = CROMO * 16 + 6, FACCIA = ASFALTO * 16 + 5, LUME = CROMO * 16 + 9, ORO = PAGLIA * 16 + 11, BUIO = TERRA * 16 + 1;

// Una targhetta con una scritta dentro: i tasti della tastiera hanno gli spigoli, quelli del pad no
void cartellino(Tela& t, int x, int y, int w, bool tondo, bool acceso) {
    const std::uint8_t fuori = acceso ? ORO : GUSCIO, dentro = acceso ? static_cast<std::uint8_t>(PAGLIA * 16 + 13) : FACCIA;
    const int k = tondo ? 1 : 0;
    t.rettangolo_pieno(x + k, y - 6, w - 2 * k, 13, fuori);
    if (tondo) t.rettangolo_pieno(x, y - 5, w, 11, fuori);
    t.rettangolo_pieno(x + 1, y - 5, w - 2, tondo ? 11 : 10, dentro);
    if (!acceso) t.linea_orizzontale(x + 2, x + w - 3, y - 6, LUME);
}

int freccia(Tela& t, int x, int y, int verso, std::uint8_t c) {   // 0 su, 1 destra, 2 giù, 3 sinistra
    for (int i = 0; i < 4; ++i)
        for (int j = -i; j <= i; ++j) {
            const int dx = verso == 0 || verso == 2 ? j : verso == 1 ? 2 - i : i - 2, dy = verso == 1 || verso == 3 ? j : verso == 0 ? i - 2 : 2 - i;
            t.pixel(x + dx, y + dy, c);
        }
    return x;
}

int verso_freccia(int k) { return k == 82 ? 0 : k == 79 ? 1 : k == 81 ? 2 : k == 80 ? 3 : -1; }

std::string glifo(Controllo c, const Preset& p) {   // il disegno, se ne ha uno; gli altri sono targhette con il nome
    switch (c) {
        case Controllo::a: case Controllo::b: case Controllo::x: case Controllo::y: return p.foggia + "_" + id_controllo(c);
        case Controllo::su: case Controllo::giu: case Controllo::sinistra: case Controllo::destra: return std::string("croce_") + id_controllo(c);
        default: return idx(c) >= idx(Controllo::lx_meno) && c != Controllo::nessuno && c != Controllo::N ? std::string("levetta_") + id_controllo(c) : "";
    }
}

}  // namespace

Legenda::Legenda(const LibroComandi& l) : libro_(l), piccolo_(Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt")), doppio_(piccolo_.doppio()), glifi_(FoglioCose::carica(DATI + "/sprite/comandi/glifi")) {}

void Legenda::rileggi() { piccolo_ = Carattere::carica(DATI + "/caratteri/fosforo_5x7.fnt"), doppio_ = piccolo_.doppio(), glifi_ = FoglioCose::carica(DATI + "/sprite/comandi/glifi"); }

const Legenda& Legenda::di_serie() {
    static const LibroComandi LIBRO = LibroComandi::carica("");
    static const Legenda L(LIBRO);
    return L;
}

void Legenda::mostra(const Profilo* p, bool dal_pad) { profilo_ = dal_pad ? p : nullptr; }

std::string Legenda::scritta(Controllo c, const Preset& p) {
    if (c == Controllo::nessuno) return "";
    if (const std::string& e = p.etichette[idx(c)]; !e.empty()) return e;
    static const std::array<const char*, CONTROLLI> COMUNI{"A", "B", "X", "Y", "LB", "RB", "BACK", "START", "HOME", "LS", "RS", "CROCE SU", "CROCE GIÙ", "CROCE SINISTRA", "CROCE DESTRA", "TAPPETINO", "EXTRA", "P1", "P2", "P3", "P4", "LT", "RT",
                                                           "LEVETTA SX A SINISTRA", "LEVETTA SX A DESTRA", "LEVETTA SX SU", "LEVETTA SX GIÙ", "LEVETTA DX A SINISTRA", "LEVETTA DX A DESTRA", "LEVETTA DX SU", "LEVETTA DX GIÙ"};
    return COMUNI[idx(c)];
}

int Legenda::largo(Controllo c, const Preset& p) const {
    if (c == Controllo::nessuno) return 0;
    if (const std::string g = glifo(c, p); !g.empty() && glifi_.ha(g)) return idx(c) >= idx(Controllo::lx_meno) ? 19 : 15;
    return std::max(15, piccolo_.misura(scritta(c, p)) + 8);
}

int Legenda::controllo(Tela& t, int x, int y, Controllo c, const Preset& p, bool acceso) const {
    const int w = largo(c, p);
    if (!w) return x;
    if (const std::string g = glifo(c, p); !g.empty() && glifi_.ha(g)) {
        Posa_sprite q;
        q.x = static_cast<float>(x + w / 2), q.y = static_cast<float>(y);
        glifi_.incolla(t, glifi_.trova(g), 1, q, tinte_uguali(), tinte_uguali());
        if (acceso) t.cornice(x - 2, y - w / 2 - 2, w + 4, w + 4, ORO);
        return x + w;
    }
    cartellino(t, x, y, w, true, acceso);
    piccolo_.disegna(t, x + w / 2, y - 3, scritta(c, p), acceso ? BUIO : tinta::AVORIO, Allinea::centro);
    return x + w;
}

void Legenda::icona(Tela& t, int x, int y) const {
    Posa_sprite q;
    q.x = static_cast<float>(x), q.y = static_cast<float>(y);
    glifi_.incolla(t, glifi_.trova("icona"), 1, q, tinte_uguali(), tinte_uguali());
}

int Legenda::largo(int k) const { return !k ? 0 : verso_freccia(k) >= 0 ? 13 : std::max(13, piccolo_.misura(nome_tasto(k)) + 8); }

int Legenda::tasto(Tela& t, int x, int y, int k, bool acceso) const {
    const int w = largo(k);
    if (!w) return x;
    cartellino(t, x, y, w, false, acceso);
    if (const int v = verso_freccia(k); v >= 0) freccia(t, x + w / 2, y, v, acceso ? BUIO : tinta::AVORIO);
    else piccolo_.disegna(t, x + w / 2, y - 3, nome_tasto(k), acceso ? BUIO : tinta::AVORIO, Allinea::centro);
    return x + w;
}

std::string Legenda::nome(Azione a) const {
    if (!profilo_) return nome_tasto(libro_.tasti[idx(a)][0]);
    return scritta(profilo_->pad[idx(a)][0], libro_.preset(profilo_->preset));
}

int Legenda::largo(Azione a) const { return profilo_ ? largo(profilo_->pad[idx(a)][0], libro_.preset(profilo_->preset)) : largo(libro_.tasti[idx(a)][0]); }

std::vector<Legenda::Pezzo> Legenda::dividi(const std::string& s) const {
    std::vector<Pezzo> tutti;
    for (std::size_t i = 0; i < s.size();) {      // una voce alla volta
        const std::size_t f = std::min(s.find("   ", i), s.size());
        std::vector<Pezzo> voce;
        bool resta = true;
        for (std::size_t j = i; j < f;) {
            if (s[j] == '{') {
                const std::size_t g = std::min(s.find('}', j), f);
                const auto a = azione(s.substr(j + 1, g - j - 1));
                if (a) voce.push_back({"", a}), resta = resta && largo(*a) > 0;
                j = g + 1;
            } else {
                const std::size_t g = std::min(s.find('{', j), f);
                voce.push_back({s.substr(j, g - j), std::nullopt}), j = g;
            }
        }
        if (resta) {
            if (!tutti.empty()) tutti.push_back({"   ", std::nullopt});
            tutti.insert(tutti.end(), voce.begin(), voce.end());
        }
        i = f + 3;
    }
    return tutti;
}

int Legenda::misura(const std::string& s) const {
    int w = 0;
    for (const Pezzo& p : dividi(s)) w += p.azione ? largo(*p.azione) + 2 : piccolo_.misura(p.testo) + 1;
    return w;
}

int Legenda::riga(Tela& t, int x, int y, const std::string& s, std::uint8_t colore, Allinea a) const {
    if (a != Allinea::sinistra) x -= misura(s) / (a == Allinea::centro ? 2 : 1);
    for (const Pezzo& p : dividi(s)) {
        if (!p.azione) { piccolo_.disegna(t, x, y, p.testo, colore), x += piccolo_.misura(p.testo) + 1; continue; }
        x = (profilo_ ? controllo(t, x, y + 3, profilo_->pad[idx(*p.azione)][0], libro_.preset(profilo_->preset)) : tasto(t, x, y + 3, libro_.tasti[idx(*p.azione)][0])) + 2;
    }
    return x;
}

std::string Legenda::testo(const std::string& s) const {
    std::string v;
    for (std::size_t i = 0; i < s.size();) {
        if (s[i] != '{') { v += s[i++]; continue; }
        const std::size_t f = std::min(s.find('}', i), s.size());
        if (const auto a = azione(s.substr(i + 1, f - i - 1))) {
            const std::string x = nome(*a);
            v += x.empty() ? nome_tasto(libro_.tasti[idx(*a)][0]) : x;
        }
        i = f + 1;
    }
    return v;
}

void Legenda::annuncio(Tela& t, const std::string& s, double vita) const {   // scende, resta, risale
    const bool lunga = doppio_.misura(s) > LARGHEZZA_TELA - 60;       // una frase che non ci sta si scrive in piccolo
    const Carattere& c = lunga ? piccolo_ : doppio_;
    const int w = c.misura(s) + 40, x = (LARGHEZZA_TELA - w) / 2, y = 44 - static_cast<int>(46 * std::clamp(1 - vita * 5, 0.0, 1.0));
    t.rettangolo_pieno(x, y, w, 26, tinta::INCHIOSTRO), t.cornice(x, y, w, 26, tinta::TURCHESE), t.cornice(x - 1, y - 1, w + 2, 28, tinta::NERO);
    c.disegna(t, LARGHEZZA_TELA / 2, y + (lunga ? 10 : 6), s, tinta::AVORIO, Allinea::centro);
}

}  // namespace octane
