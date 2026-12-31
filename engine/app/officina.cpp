// L'officina degli sprite: fotografa la maquette di un'auto da tante angolazioni e a tante distanze, per i fogli che il gioco incolla sullo schermo.
//   officina <id> <uscita.grezzo> [--angoli 0,15,90] [--gradini 1,2] [--quote alta|bassa]
//   officina <id> <uscita.grezzo> --cofano 1       una vista sola: quello che si vede oltre il parabrezza dal posto di guida, a tutto schermo
// Scrive campioni grezzi, più fitti dello sprite (GRANA volte per lato): rampa, tono e pezzo. tools/stile/fogli.py li riduce a pixel, li ripulisce e
// li impagina. Il gioco non usa niente di tutto questo: legge solo i fogli finiti.
//   officina --strizza <base> <uscita.fgs>          base.png e base.fgl in un foglio stretto, riletto e confrontato prima di scriverlo
//   officina --distendi <foglio.fgs> <uscita>       il contrario: larghezza, altezza e indici in <uscita>, l'elenco a schermo

#include <cstring>
#include <fstream>
#include <iostream>
#include <numbers>
#include <sstream>

#include "grafica/abitacolo.hpp"
#include "grafica/caratteri.hpp"
#include "grafica/modello_auto.hpp"
#include "grafica/scala_sprite.hpp"
#include "grafica/strizza.hpp"

using namespace octane;

namespace {

constexpr int GRANA = 4;
constexpr float G = std::numbers::pi_v<float> / 180.0f;

std::vector<float> elenco(const std::string& s) {
    std::vector<float> v;
    std::stringstream ss(s);
    for (std::string x; std::getline(ss, x, ',');) v.push_back(std::stof(x));
    return v;
}

template <class T> void scrivi(std::ofstream& f, const T& v) { f.write(reinterpret_cast<const char*>(&v), sizeof v); }

// Dal posto di guida: cofano, parafanghi e ruote davanti, con lo stesso sguardo dell'abitacolo
void cofano(const std::string& id, const ModelloAuto& m, std::ofstream& f) {
    const std::string dati = OCTANE_DATI;
    const Carattere piccolo = Carattere::carica(dati + "/caratteri/fosforo_5x7.fnt"), medio = Carattere::carica(dati + "/caratteri/stampino16.fnt");
    const Abitacolo a = Abitacolo::carica(dati + "/abitacoli/" + id + ".toml", piccolo, medio);
    constexpr int W = LARGHEZZA_TELA * GRANA, H = ALTEZZA_TELA * GRANA;
    Camera c;
    c.pos = m.occhio_guida() + a.occhio, c.r = {{0, -1, 0}, {0, 0, 1}, {1, 0, 0}}, c.focale = a.focale * GRANA, c.cx = a.cx * GRANA, c.cy = a.cy * GRANA;
    c.w = static_cast<float>(W), c.h = static_cast<float>(H);
    Luce luce;
    luce.sole = unita(V3{0.55f, -0.62f, 0.52f});
    Quadro q(W, H);
    ModelloAuto::Vista v;
    v.dall_interno = true;
    m.prepara(v, m.fermo({}), c, luce);
    v.grana = GRANA;
    a_fasce(H, [&](Fascia fa) { q.pulisci(fa), m.disegna_scocca(q, fa, v, c, luce, 1), m.disegna_ruote(q, fa, v, c, luce, 2); });
    std::vector<std::uint8_t> strati[9];
    for (auto& s : strati) s.resize(static_cast<std::size_t>(W) * H);
    scrivi(f, 9);
    for (int y = 0; y < H; ++y)
        for (int x = 0; x < W; ++x) {
            const auto k = static_cast<std::size_t>(y) * W + static_cast<std::size_t>(x);
            const auto p = q.campione(x, y);
            for (std::size_t s = 0; s < 9; s += 3) {
                if (s && p.oggetto != 2) continue;
                strati[s][k] = p.oggetto, strati[s + 1][k] = p.rampa, strati[s + 2][k] = static_cast<std::uint8_t>(std::clamp(p.tono, 0.0f, 15.9f) * 16.0f);
            }
        }
    scrivi(f, 0), scrivi(f, 0), scrivi(f, 0.0f), scrivi(f, int{LARGHEZZA_TELA}), scrivi(f, int{ALTEZZA_TELA}), scrivi(f, 0), scrivi(f, 0);
    for (const auto& s : strati) f.write(reinterpret_cast<const char*>(s.data()), static_cast<std::streamsize>(s.size()));
}

// Due fogli mostrano la stessa cosa se ogni ritaglio ha gli stessi pixel: dove sta sul foglio non conta
bool uguali(const FoglioDisteso& a, const FoglioDisteso& b) {
    if (a.disegni.size() != b.disegni.size()) return false;
    for (std::size_t i = 0; i < a.disegni.size(); ++i) {
        const Disegno &p = a.disegni[i], &q = b.disegni[i];
        if (p.angolo != q.angolo || p.strato != q.strato || p.v.w != q.v.w || p.v.h != q.v.h || p.v.ax != q.v.ax || p.v.ay != q.v.ay) return false;
        for (int y = 0; y < p.v.h; ++y)
            if (std::memcmp(a.im.riga(p.v.y + y) + p.v.x, b.im.riga(q.v.y + y) + q.v.x, static_cast<std::size_t>(p.v.w)) != 0) return false;
    }
    return true;
}

void strizza_foglio(const std::string& base, const std::string& uscita) {
    const FoglioDisteso prima = leggi_disteso(base);
    const std::vector<std::uint8_t> z = strizza(prima);
    FoglioStretto dopo(z);
    leggi_insieme(dopo.blocchi(), [&](int k) { dopo.distendi(k); });
    if (!uguali(prima, dopo.foglio())) throw std::runtime_error(base + ": il foglio stretto non torna uguale");
    std::ofstream f(uscita, std::ios::binary);
    f.write(reinterpret_cast<const char*>(z.data()), static_cast<std::streamsize>(z.size())).flush();
    if (!f) throw std::runtime_error("impossibile scrivere " + uscita);
    std::cout << z.size() << '\n';
}

void distendi_foglio(const std::string& da, const std::string& uscita) {
    const FoglioDisteso d = leggi_stretto(da);
    std::ofstream f(uscita, std::ios::binary);
    scrivi(f, d.im.w), scrivi(f, d.im.h);
    f.write(reinterpret_cast<const char*>(d.im.px.data()), static_cast<std::streamsize>(d.im.px.size())).flush();
    if (!f) throw std::runtime_error("impossibile scrivere " + uscita);
    for (const Disegno& q : d.disegni) std::cout << q.angolo << ' ' << q.strato << ' ' << q.v.x << ' ' << q.v.y << ' ' << q.v.w << ' ' << q.v.h << ' ' << q.v.ax << ' ' << q.v.ay << '\n';
}

}  // namespace

int main(int argc, char** argv) try {
    if (argc < 3) { std::cerr << "uso: officina <id> <uscita.grezzo> [--angoli ...] [--gradini ...] [--quote alta|bassa]\n"; return 2; }
    const std::string id = argv[1];
    if (id == "--strizza" || id == "--distendi") {
        if (argc != 4) { std::cerr << "uso: officina --strizza <base> <uscita.fgs>, officina --distendi <foglio.fgs> <uscita>\n"; return 2; }
        id == "--strizza" ? strizza_foglio(argv[2], argv[3]) : distendi_foglio(argv[2], argv[3]);
        return 0;
    }
    const std::string maquette = std::string(OCTANE_DATI) + "/modelli/" + id + ".toml";
    const ModelloAuto occupata = ModelloAuto::carica(maquette);
    // Di una scoperta la scocca si fotografa vuota; poi due fotografie in più, con chi guida e con la capote su: fogli.py ne tiene solo i pixel diversi
    const ModelloAuto m = occupata.scoperta ? ModelloAuto::carica(maquette, {false, false}) : occupata;
    std::vector<ModelloAuto> scoperte;
    if (occupata.scoperta) scoperte.push_back(occupata), scoperte.push_back(ModelloAuto::carica(maquette, {true, false}));
    if (occupata.tagliata) scoperte.push_back(ModelloAuto::carica(maquette, {true, true}));   // la seconda forma: una scocca intera
    std::vector<float> angoli, gradini;
    std::string quote;
    bool solo_cofano = false;
    for (int i = 3; i + 1 < argc; i += 2) {
        const std::string a = argv[i];
        if (a == "--angoli") angoli = elenco(argv[i + 1]);
        else if (a == "--gradini") gradini = elenco(argv[i + 1]);
        else if (a == "--quote") quote = argv[i + 1];
        else if (a == "--cofano") solo_cofano = true;
        else throw std::runtime_error("opzione sconosciuta " + a);
    }
    if (angoli.empty())
        for (const float a : scala_sprite::angoli()) angoli.push_back(a);
    if (gradini.empty())
        for (int g = 0; g < scala_sprite::GRADINI; ++g) gradini.push_back(static_cast<float>(g));

    std::ofstream f(argv[2], std::ios::binary);
    if (!f) throw std::runtime_error(std::string("impossibile scrivere ") + argv[2]);
    f.write("OGRZ", 4);
    scrivi(f, GRANA);
    if (solo_cofano) { cofano(id, m, f); return 0; }
    std::vector<ModelloAuto> altre;   // la stessa auto con gli altri cerchi che può montare
    for (std::size_t k = 0; k < m.altre_ruote.size(); ++k) altre.push_back(m.con_ruota(k + 1));
    const std::size_t ruote_fin_qui = 9 + 6 * altre.size(), n_strati = ruote_fin_qui + 3 * scoperte.size();
    scrivi(f, static_cast<int>(n_strati));
    const V3 centro{-m.passo * 0.5f, 0, 0};
    const auto ingombro = m.ingombro();
    int fatti = 0;
    for (int alta = 0; alta < 2; ++alta) {
        if ((quote == "alta" && !alta) || (quote == "bassa" && alta)) continue;
        for (const float gr : gradini) {
            const int g = static_cast<int>(gr);
            if (alta && (g < scala_sprite::PRIMO_ALTO || g >= scala_sprite::GRADINI_ALTI)) continue;
            const float misura = scala_sprite::misura(g), dist = scala_sprite::FOCALE / misura, quota = alta ? scala_sprite::QUOTA_ALTA : scala_sprite::QUOTA_BASSA;
            for (const float ang : angoli) {
                // lo sguardo è orizzontale, come nella strada a strisce: l'orizzonte del gioco e quello dello sprite coincidono
                const V3 avanti{std::cos(ang * G), -std::sin(ang * G), 0};
                Camera c;
                c.pos = centro - avanti * dist + V3{0, 0, quota}, c.r = {{avanti.y, -avanti.x, 0}, {0, 0, 1}, avanti}, c.focale = scala_sprite::FOCALE * GRANA;
                // il riquadro: gli spigoli dell'ingombro visti da qui, più il posto per il contorno e per l'ombra
                float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f;
                const float L = ingombro.lungo * 0.5f + 0.4f, W = ingombro.largo * 0.5f + 0.22f, mezzo = ingombro.centro + m.passo * 0.5f;
                for (const float x : {-L, L})
                    for (const float y : {-W, W})
                        for (const float z : {0.0f, m.altezza + 0.12f}) {
                            const V3 p = c.vista(centro + V3{mezzo + x, y, z});
                            const float k = c.focale / std::max(p.z, 0.3f);
                            x0 = std::min(x0, p.x * k), x1 = std::max(x1, p.x * k), y0 = std::min(y0, -p.y * k), y1 = std::max(y1, -p.y * k);
                        }
                // l'ancora è il punto a terra sotto il centro dell'auto; il riquadro è allineato a pixel interi dello sprite
                const float ay = c.focale * quota / dist;
                const auto giu = [](float v) { return static_cast<int>(std::floor(v / GRANA)) - 2; };
                const auto su = [](float v) { return static_cast<int>(std::ceil(v / GRANA)) + 2; };
                const int px0 = giu(x0), px1 = su(x1), py0 = giu(y0 - ay), py1 = su(y1 - ay), w = px1 - px0, h = py1 - py0;
                Quadro intero(w * GRANA, h * GRANA), ruote(w * GRANA, h * GRANA), mosse(w * GRANA, h * GRANA);
                c.w = static_cast<float>(w * GRANA), c.h = static_cast<float>(h * GRANA), c.cx = static_cast<float>(-px0 * GRANA), c.cy = static_cast<float>(-py0 * GRANA) - ay;
                Luce luce;
                luce.sole = unita(avanti * 0.55f + V3{avanti.y, -avanti.x, 0} * 0.62f + V3{0, 0, 0.52f});   // sempre davanti a destra di chi guarda, come il sole sul mare
                ModelloAuto::Vista v;
                AspettoAuto aspetto = m.fermo({});
                aspetto.targa = m.targa;
                m.prepara(v, aspetto, c, luce);
                v.grana = GRANA;
                ModelloAuto::Vista di_corsa = v;   // le stesse ruote mentre girano: i raggi diventano anelli
                di_corsa.aspetto.strisciata.fill(1.6f);
                a_fasce(h * GRANA, [&](Fascia fa) {
                    intero.pulisci(fa), ruote.pulisci(fa), mosse.pulisci(fa);
                    m.disegna_scocca(intero, fa, v, c, luce, 1), m.disegna_ruote(intero, fa, v, c, luce, 2), m.disegna_ruote(ruote, fa, v, c, luce, 2), m.disegna_ruote(mosse, fa, di_corsa, c, luce, 2);
                });
                std::vector<Quadro> cerchi;
                for (const ModelloAuto& a : altre) {
                    ModelloAuto::Vista u;
                    a.prepara(u, aspetto, c, luce);
                    u.grana = GRANA;
                    for (const float strisciata : {0.0f, 1.6f}) {
                        u.aspetto.strisciata.fill(strisciata);
                        Quadro& q = cerchi.emplace_back(w * GRANA, h * GRANA);
                        a_fasce(h * GRANA, [&](Fascia fa) { q.pulisci(fa), a.disegna_ruote(q, fa, u, c, luce, 2); });
                    }
                }
                std::vector<Quadro> casse;
                for (const ModelloAuto& a : scoperte) {
                    ModelloAuto::Vista u;
                    a.prepara(u, aspetto, c, luce);
                    u.grana = GRANA;
                    Quadro& q = casse.emplace_back(w * GRANA, h * GRANA);
                    a_fasce(h * GRANA, [&](Fascia fa) { q.pulisci(fa), a.disegna_scocca(q, fa, u, c, luce, 1), a.disegna_ruote(q, fa, u, c, luce, 2); });
                }
                std::vector<std::vector<std::uint8_t>> strati(n_strati);
                for (auto& s : strati) s.resize(static_cast<std::size_t>(w * GRANA) * static_cast<std::size_t>(h * GRANA));
                a_fasce(h * GRANA, [&](Fascia fa) {
                    for (int y = fa.y0; y < fa.y1; ++y)
                        for (int x = 0; x < w * GRANA; ++x) {
                            const auto k = static_cast<std::size_t>(y) * static_cast<std::size_t>(w * GRANA) + static_cast<std::size_t>(x);
                            const auto metti = [&](std::size_t s, const Quadro::Campione& q) {
                                strati[s][k] = q.oggetto, strati[s + 1][k] = q.rampa, strati[s + 2][k] = static_cast<std::uint8_t>(std::clamp(q.tono, 0.0f, 15.9f) * 16.0f);
                            };
                            metti(0, intero.campione(x, y));
                            Quadro::Campione r = ruote.campione(x, y), r2 = mosse.campione(x, y);
                            const V3 raggio = c.raggio(static_cast<float>(x) + 0.5f, static_cast<float>(y) + 0.5f);
                            if (r.oggetto == 0)   // il fondo dei passaruota è buio, non ci si vede attraverso
                                for (std::size_t i = 0; i < 4 && r.oggetto == 0; ++i) {
                                    const float lato = i % 2 == 0 ? 1.0f : -1.0f, piano = lato * (m.carreggiata[i / 2] * 0.5f - 0.03f);
                                    if (m.arco[i / 2].x <= 0 || raggio.y * lato >= -1e-4f) continue;
                                    const V3 p = c.pos + raggio * ((piano - c.pos.y) / raggio.y);
                                    if (p.z > 0.14f && std::hypot(p.x + (i < 2 ? 0.0f : m.passo), p.z - (i < 2 ? m.ruota : m.ruota.posteriore()).raggio - m.arco[i / 2].y) < m.arco[i / 2].x + 0.03f) r = r2 = {VETRO, 2, 0.0f};
                                }
                            if (r.oggetto == 0) {   // l'ombra per terra
                                if (raggio.z < -1e-4f) {
                                    const V3 p = c.pos + raggio * (-c.pos.z / raggio.z) - centro;
                                    const float dx = std::abs(p.x - ingombro.centro - m.passo * 0.5f) / (ingombro.lungo * 0.515f), dy = std::abs(p.y) / (ingombro.largo * 0.53f);
                                    const float q = std::pow(dx, 5.0f) + std::pow(dy, 5.0f);
                                    if (q < 1.0f) r = {0, 3, 15.9f * (1.0f - q)};   // pezzo 3
                                }
                            }
                            metti(3, r), metti(6, r2);
                            for (std::size_t i = 0; i < casse.size(); ++i) metti(ruote_fin_qui + 3 * i, casse[i].campione(x, y));
                            for (std::size_t i = 0; i < cerchi.size(); ++i) {   // dove non c'è gomma, quello che c'è dietro è lo stesso di prima
                                const Quadro::Campione q = cerchi[i].campione(x, y);
                                metti(9 + 3 * i, q.oggetto == 0 ? (ruote.campione(x, y).oggetto == 0 ? r : Quadro::Campione{}) : q);
                            }
                        }
                });
                scrivi(f, alta), scrivi(f, g), scrivi(f, ang), scrivi(f, w), scrivi(f, h), scrivi(f, -px0), scrivi(f, -py0);
                for (const auto& s : strati) f.write(reinterpret_cast<const char*>(s.data()), static_cast<std::streamsize>(s.size()));
                ++fatti;
            }
        }
    }
    std::cout << id << ": " << fatti << " viste\n";
} catch (const std::exception& e) {
    std::cerr << "errore: " << e.what() << '\n';
    return 1;
}
