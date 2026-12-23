// Il fotografo: ritratti delle auto senza finestra, per controllare le carrozzerie.
//   fotografo <modello.toml> <uscita.bmp> [--colore nome] [--az gradi] [--el gradi] [--dist m] [--tavola]
// --tavola: sei viste in un foglio (davanti, dietro, fianco, tre quarti)

#include <cstring>
#include <iostream>
#include <numbers>

#include "grafica/modello_auto.hpp"

using namespace octane;

int main(int argc, char** argv) try {
    if (argc < 3) { std::cerr << "uso: fotografo <modello.toml> <uscita.bmp> [--colore nome] [--az g] [--el g] [--dist m] [--tavola]\n"; return 2; }
    const ModelloAuto m = ModelloAuto::carica(argv[1]);
    float az = 145, el = 12, dist = 6.5f;
    bool tavola = false;
    std::string colore = m.colore;
    for (int i = 3; i < argc; ++i) {
        const std::string a = argv[i];
        const auto prossimo = [&] { return i + 1 < argc ? argv[++i] : throw std::runtime_error(a + ": manca il valore"); };
        if (a == "--colore") colore = prossimo();
        else if (a == "--az") az = std::stof(prossimo());
        else if (a == "--el") el = std::stof(prossimo());
        else if (a == "--dist") dist = std::stof(prossimo());
        else if (a == "--tavola") tavola = true;
        else throw std::runtime_error("opzione sconosciuta " + a);
    }
    Palette p = Palette::carica(std::string(OCTANE_DATI) + "/palette/giorno.pal");
    for (const auto& [n, c] : m.colori) if (n == colore) p.vernicia(VERNICE_A, c);
    p.vernicia(VERNICE_C, m.seconda);
    Foschia fo;
    fo.calcola(p, {236, 214, 186});
    Tela tela;
    struct Scatto { int x, y, w, h; float az, el, dist, focale; };
    std::vector<Scatto> scatti{{0, 0, LARGHEZZA_TELA, ALTEZZA_TELA, az, el, dist, 900}};
    if (tavola) {
        scatti.clear();
        const float viste[6][4] = {{35, 10, 6.6f, 700}, {145, 12, 6.6f, 700}, {90, 3, 14, 900}, {180, 4, 9, 900}, {0, 4, 9, 900}, {180, 14, 5.6f, 560}};
        for (int i = 0; i < 6; ++i) scatti.push_back({(i % 3) * 320, (i / 3) * 270, 320, 270, viste[i][0], viste[i][1], viste[i][2], viste[i][3] * 0.52f});
    }
    const Luce luce;
    for (const Scatto& s : scatti) {
        Quadro q(s.w, s.h);
        Tela t(s.w, s.h);
        constexpr float G = std::numbers::pi_v<float> / 180.0f;
        const V3 mira{-m.passo * 0.5f, 0, 0.55f};
        const V3 da = mira + V3{std::cos(s.az * G) * std::cos(s.el * G), std::sin(s.az * G) * std::cos(s.el * G), std::sin(s.el * G)} * s.dist;
        Camera c = Camera::guarda(da, mira, s.focale);
        c.w = static_cast<float>(s.w), c.h = static_cast<float>(s.h), c.cx = c.w * 0.5f, c.cy = c.h * 0.5f;
        ModelloAuto::Vista v;
        m.prepara(v, m.fermo({}), c, luce);
        a_fasce(s.h, [&](Fascia f) {
            q.pulisci(f);
            for (int y = f.y0; y < f.y1; ++y)
                for (int x = 0; x < s.w; ++x) {
                    const V3 r = c.raggio(static_cast<float>(x) + 0.5f, static_cast<float>(y) + 0.5f);
                    if (r.z < -1e-4f) {
                        const float k = -c.pos.z / r.z;
                        const V3 g = c.pos + r * k;
                        if (k < 60) { q.scrivi(x, y, 1.0f / k, ASFALTO, 8.0f - 5.0f * ModelloAuto::ombra_al_suolo(v, g), 0); continue; }
                    }
                    q.scrivi(x, y, 1e-5f, CIELO, 8.0f, 0);
                }
            m.disegna(q, f, v, c, luce, 1);
        });
        a_fasce(s.h, [&](Fascia f) { q.risolvi(t, f, fo, [](float) { return 0.0f; }); });
        for (int y = 0; y < s.h; ++y)
            for (int x = 0; x < s.w; ++x) tela.pixel(s.x + x, s.y + y, t.at(x, y));
    }
    tela.salva_bmp(argv[2], p);
    std::cout << m.nome << ": " << m.lunghezza << " x " << m.larghezza << " x " << m.altezza << " m, " << m.facce() << " facce\n";
} catch (const std::exception& e) {
    std::cerr << "errore: " << e.what() << '\n';
    return 1;
}
