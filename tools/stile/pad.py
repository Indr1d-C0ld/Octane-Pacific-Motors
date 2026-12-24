#!/usr/bin/env python3
"""I pad della schermata COMANDI e i tasti che compaiono nelle righe di aiuto, in pixel art nei colori fissi della tavolozza.

  OMP_NUM_THREADS=1 python3 tools/stile/pad.py                      rifà data/sprite/comandi/<foggia>.png e .fgl, e glifi.png e .fgl
  OMP_NUM_THREADS=1 python3 tools/stile/pad.py --prova cartella [foggia ...]     le tavole da guardare, ingrandite

Sono disegni nostri: la forma e la posizione dei comandi vengono dalle fotografie dei produttori, senza marchi né scritte. Ogni pad è una sagoma, un elenco di
comandi con il loro posto e pochi materiali. Lo stesso pad si dipinge due volte, a riposo e tutto acceso: dalla seconda si ritaglia ogni tasto premuto.
Le levette e i grilletti sono pezzi a parte, perché in gioco si muovono.
"""
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from officina import Tavola
from officina_pezzi import scrivi, stringi
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, PAGLIA, PAL, RADICE, SISTEMA, TERRA, VERDE, VETRO, c
from pennello import SOLE, K, Tela, sfuma

W, H, CX = 400, 300, 200


def di(rampa, *toni):
    return [c(rampa, t) for t in toni]


NERO = di(ASFALTO, *range(16))
BIANCO = di(CROMO, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
MATERIE = {
    "nero": NERO, "gomma": di(ASFALTO, *range(12)), "bianco": BIANCO, "grigio": di(NEUTRO, *range(2, 15)), "cromo": di(CROMO, *range(1, 16)), "azzurro": di(VETRO, *range(16)),
    "acceso": di(PAGLIA, *range(4, 16)), "turchese": [c(CIPRESSO, 5), c(CIPRESSO, 7), c(CIPRESSO, 9), c(SISTEMA, 12), c(MARE, 14)], "legno": di(PAGLIA, *range(1, 12)), "luce": di(MARE, *range(4, 16)),
    "rosso": di(LUCI, 0, 1, 2, 3, 4), "pelle": di(TERRA, *range(1, 13)),
}
LETTERE = {"verde": c(VERDE, 10), "rosso": c(LUCI, 3), "blu": c(MARE, 11), "giallo": c(PAGLIA, 11), "bianco": c(NEUTRO, 13), "grigio": c(ASFALTO, 14), "rosa": c(CIELO, 7), "scuro": c(ASFALTO, 3), "acqua": c(CIPRESSO, 11)}
SEGNI = {
    "croce": ["#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#"],
    "cerchio": ["..###..", ".#...#.", "#.....#", "#.....#", "#.....#", ".#...#.", "..###.."],
    "quadro": ["#######", "#.....#", "#.....#", "#.....#", "#.....#", "#.....#", "#######"],
    "triangolo": ["...#...", "..#.#..", "..#.#..", ".#...#.", ".#...#.", "#.....#", "#######"],
}
XBOX = dict(a=("A", "verde"), b=("B", "rosso"), x=("X", "blu"), y=("Y", "giallo"))
SONY = dict(a=("croce", "blu"), b=("cerchio", "rosso"), x=("quadro", "rosa"), y=("triangolo", "acqua"))
SONY5 = {k: (v[0], "scuro") for k, v in SONY.items()}
NINTENDO = dict(a=("B", "bianco"), b=("A", "bianco"), x=("Y", "bianco"), y=("X", "bianco"))
STADIA = {k: (k.upper(), "scuro") for k in "abxy"}
NUMERI = dict(a=("3", "grigio"), b=("2", "grigio"), x=("4", "grigio"), y=("1", "grigio"))
MUTA = dict(a=("A", "grigio"), b=("B", "grigio"), x=("X", "grigio"), y=("Y", "grigio"))

GRILLETTO = [(262, 58), (266, 30), (284, 14), (314, 15), (333, 32), (342, 62)]
DORSALE = [(238, 56), (254, 40), (300, 36), (332, 46), (350, 68), (330, 74), (246, 66)]
PAD = {
    "muta": dict(sagoma=[(200, 48), (261, 47), (302, 48), (328, 57), (349, 80), (362, 116), (371, 164), (377, 212), (375, 254), (362, 276), (341, 281), (319, 269), (304, 246), (291, 217), (279, 200), (259, 194), (200, 194)],
                 corpo=("nero", 2.2, 9.2), presa=("gomma", 1.2, 6.6), presa_da=[(338, 58), (300, 160), (292, 218), (320, 300), (400, 300), (400, 60)], trama="punti", croce=(94, 102, 32, "disco"), tasti=(312, 108, 23.5, 11.5), segni=MUTA, faccia=("nero", 1.2, 6),
                 levette=[(132, 161), (268, 161)], anello="cromo", back=(149, 87, 7, 7), start=(251, 87, 7, 7), home=(200, 136, 10.5, 10.5), finti=[(173, 109, 7), (227, 109, 7)], spie=(200, 166), scritte=dict(back="-", start="+", home="casa")),
    "xbox360": dict(sagoma=[(200, 50), (240, 50), (264, 44), (310, 46), (338, 62), (356, 98), (370, 146), (381, 196), (381, 240), (367, 266), (345, 271), (322, 253), (298, 222), (276, 203), (250, 195), (200, 193)],
                    corpo=("bianco", 2.4, 9.6), croce=(150, 158, 27, "disco"), tasti=(296, 98, 23, 11), segni=XBOX, faccia=("nero", 1.5, 7), levette=[(116, 98), (250, 158)], anello="grigio", back=(166, 98, 8, 6), start=(234, 98, 8, 6), home=(200, 96, 15, 15), scritte=dict(home="ics")),
    "xboxone": dict(sagoma=[(200, 48), (236, 48), (268, 44), (312, 48), (338, 66), (354, 100), (367, 146), (379, 198), (381, 238), (368, 264), (348, 268), (326, 250), (302, 220), (282, 204), (250, 196), (200, 194)],
                    corpo=("nero", 2.4, 9.6), croce=(152, 158, 26, "croce"), tasti=(290, 100, 22.5, 11), segni=XBOX, faccia=("nero", 1, 6.5), levette=[(120, 100), (248, 158)], anello="nero", back=(179, 101, 7, 7), start=(221, 101, 7, 7), home=(200, 68, 11, 11), scritte=dict(home="ics", back="fogli", start="righe")),
    "dualshock3": dict(sagoma=[(200, 60), (244, 60), (256, 50), (318, 48), (342, 62), (353, 92), (365, 138), (379, 198), (380, 238), (366, 258), (346, 254), (330, 228), (314, 196), (302, 184), (280, 190), (250, 192), (226, 180), (200, 178)],
                       corpo=("nero", 2.0, 9.0), croce=(98, 106, 29, "ps"), tasti=(302, 106, 24, 11.5), segni=SONY, faccia=("nero", 1, 6), levette=[(152, 156), (248, 156)], anello="nero", back=(174, 106, 9, 5), start=(226, 106, 9, 5), home=(200, 130, 9, 9), spie=(200, 84), scritte=dict(home="punto")),
    "dualshock4": dict(sagoma=[(200, 46), (252, 46), (278, 44), (322, 48), (344, 66), (354, 98), (366, 144), (380, 204), (380, 244), (364, 264), (344, 258), (328, 230), (312, 200), (300, 190), (276, 194), (250, 194), (228, 184), (200, 182)],
                       corpo=("nero", 2.2, 9.2), croce=(96, 106, 28, "ps"), tasti=(304, 106, 23, 11), segni=SONY, faccia=("nero", 1, 6), levette=[(150, 158), (250, 158)], anello="nero", tappeto=(148, 52, 252, 104), back=(134, 66, 4, 8), start=(266, 66, 4, 8), home=(200, 156, 8.5, 8.5), luce=True, scritte=dict(home="punto")),
    "dualsense": dict(sagoma=[(200, 44), (252, 44), (284, 42), (326, 50), (350, 74), (362, 112), (373, 160), (384, 214), (382, 252), (366, 272), (344, 266), (326, 238), (310, 210), (292, 196), (268, 192), (240, 190), (200, 190)],
                      corpo=("bianco", 3.0, 10.0), centro=("nero", 1.0, 5.6), croce=(94, 108, 28, "ps"), tasti=(306, 108, 23.5, 11), segni=SONY5, faccia=("bianco", 5, 10), levette=[(150, 158), (250, 158)], anello="nero", tappeto=(142, 48, 258, 106), tappeto_di="bianco", back=(130, 62, 4, 8), start=(270, 62, 4, 8), home=(200, 158, 11, 7), luce=True, scritte=dict(home="punto")),
    "switchpro": dict(sagoma=[(200, 48), (250, 48), (300, 46), (330, 56), (350, 82), (362, 120), (372, 166), (379, 214), (375, 252), (359, 270), (338, 266), (320, 242), (304, 212), (288, 198), (250, 194), (200, 194)],
                      corpo=("grigio", 1.4, 7.0), presa=("nero", 1.4, 6.6), presa_da=[(400, 90), (352, 96), (326, 150), (300, 206), (320, 300), (400, 300)], croce=(150, 158, 26, "croce"), tasti=(294, 102, 23.5, 12), segni=NINTENDO, faccia=("nero", 1, 6), levette=[(112, 102), (250, 158)], anello="nero", back=(164, 78, 7, 7), start=(236, 78, 7, 7), home=(222, 104, 8.5, 8.5), extra=(178, 104, 7, 7, "quadro"), scritte=dict(back="-", start="+", home="casa")),
    "generico": dict(sagoma=[(200, 54), (244, 54), (264, 46), (316, 48), (342, 64), (355, 96), (368, 142), (380, 198), (380, 240), (366, 262), (344, 260), (324, 236), (306, 206), (288, 194), (258, 194), (228, 186), (200, 184)],
                     corpo=("azzurro", 2.6, 9.8), croce=(98, 106, 28, "croce"), tasti=(302, 106, 23.5, 11.5), segni=XBOX, faccia=("nero", 1, 6.5), levette=[(150, 156), (250, 156)], anello="grigio", back=(175, 100, 9, 5), start=(225, 100, 9, 5), home=(200, 130, 9, 9), scritte=dict(home="punto")),
}
# Quelli che nella mano sono parenti di uno qui sopra e cambiano plastica e scritte
PAD["logitech"] = {**PAD["dualshock3"], "corpo": ("azzurro", 2.2, 8.6), "segni": XBOX, "croce": (98, 106, 28, "croce"), "anello": "grigio"}
PAD["numerato"] = {**PAD["dualshock3"], "segni": NUMERI, "corpo": ("grigio", 0.8, 5.4)}
PAD["stadia"] = {**PAD["generico"], "corpo": ("bianco", 3.0, 10.0), "segni": STADIA, "faccia": ("bianco", 5, 10), "anello": "nero"}
PAD["ottobitdo"] = {**PAD["generico"], "corpo": ("grigio", 1.8, 7.6), "segni": NINTENDO, "anello": "nero", "extra": (178, 130, 6, 6, "quadro"), "home": (222, 130, 7.5, 7.5)}


def specchia(destra):
    return destra + [(2 * CX - x, y) for x, y in reversed(destra) if x != CX]


class Pittura:
    def __init__(self, w=W, h=H):
        self.t = Tela(w, h, MATERIE)
        self.scritte = []

    def volume(self, m, materia, da, a, raggio, alto, lustro=0.0, liscio=1.2, ombra=0.0, quanto=24):
        """Una forma con il suo spessore: i toni vanno da `da` all'ombra ad `a` in piena luce."""
        if ombra:
            self.t.ombra_di(m, -1.6 * ombra, 2.4 * ombra, 1.4 * ombra, 1.7)
        ys, xs = np.nonzero(m)
        if not len(ys):
            return
        o = int((raggio + 6 * liscio + 2) * K)
        f = (slice(max(0, ys.min() - o), ys.max() + o), slice(max(0, xs.min() - o), xs.max() + o))
        z = Tela.gonfia(m[f], raggio, alto, liscio)
        l, n = Tela.luce(z)
        tono = da + (a - da) * l + lustro * Tela.lucido(n, quanto)
        i = self.t.nomi.index(materia)
        self.t.m[f][m[f]] = i
        self.t.t[f][m[f]] = tono[m[f]]

    def tondo(self, x, y, r, materia, da, a, ry=None, **q):
        self.volume(self.t.tondo(x, y, r, ry), materia, da, a, q.pop("raggio", min(r, ry or r) * 0.75), q.pop("alto", min(r, ry or r) * 0.35), **q)

    def rett(self, x0, y0, x1, y1, r):
        t = self.t
        dx, dy = np.maximum(np.maximum(x0 + r - t.x, t.x - x1 + r), 0), np.maximum(np.maximum(y0 + r - t.y, t.y - y1 + r), 0)
        return np.hypot(dx, dy) < r

    def scrivi(self, x, y, cosa, colore):
        self.scritte.append((x, y, cosa, colore))

    def pixel(self, trama=0.35):
        def bordo(nome, rampa, al_sole):
            return rampa[0] if not al_sole else rampa[min(2, len(rampa) - 1)]
        a = self.t.pixel(trama, bordo)
        for x, y, cosa, col in self.scritte:
            segno(a, round(x), round(y), cosa, col)
        return a


PICCOLI = {"-": ["#####"], "+": ["..#..", "..#..", "#####", "..#..", "..#.."], "casa": ["...#...", "..###..", ".#####.", "#######", ".##.##.", ".##.##."], "ics": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"], "punto": [".##.", "####", "####", ".##."],
           "fogli": ["####.", "#..#.", "#.###", "###.#", "..###"], "righe": ["#####", ".....", "#####", ".....", "#####"], "quadro": ["####", "#..#", "#..#", "####"], "S": ["###", "#..", "###", "..#", "###"], **SEGNI}


def segno(a, x, y, cosa, col, grande=True):
    if cosa in PICCOLI:
        b = np.array([[k == "#" for k in r] for r in PICCOLI[cosa]])
    else:
        from paesaggio import lettere
        b = lettere(cosa, 1 if grande else 0).astype(bool)
        ys, xs = np.nonzero(b)
        b = b[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    h, w = b.shape
    y0, x0 = y - h // 2, x - w // 2
    a[y0 : y0 + h, x0 : x0 + w][b] = col


def freccia_dir(t, x, y, r, verso, apre=0.62):
    """Il braccio della croce verso su (0), destra (1), giù (2), sinistra (3)."""
    dx, dy = t.x - x, t.y - y
    for _ in range(verso):
        dx, dy = dy, -dx
    return (np.abs(dx) < r * 0.34) & (dy < 0) & (-dy < r)


def croce(p, q, spec, acceso):
    x, y, r, tipo = q
    t = p.t
    m_c = "acceso" if acceso else spec["faccia"][0] if spec["faccia"][0] != "bianco" else "bianco"
    da, a = (4, 11) if acceso else (1.6, 9.5) if m_c == "nero" else spec["faccia"][1:]   # la croce è grande e scura: più luce, se no sparisce nel guscio
    if tipo == "disco":
        p.tondo(x, y, r, spec["corpo"][0], spec["corpo"][1] - 0.8, spec["corpo"][2] - 0.6, raggio=5, alto=3, ombra=0.6)
        t.tocca(-1.6 * sfuma(t.tondo(x, y, r * 0.86), 1.0))
    bracci = [freccia_dir(t, x, y, r * (0.80 if tipo == "disco" else 1.0), v) for v in range(4)]
    if tipo == "ps":                                              # quattro tasti a punta, staccati
        for v, b in enumerate(bracci):
            dx, dy = t.x - x, t.y - y
            for _ in range(v):
                dx, dy = dy, -dx
            p.volume((np.abs(dx) < r * 0.33) & (dy < -r * 0.18) & (-dy < r) & (np.abs(dx) < (-dy - r * 0.10)), m_c, da, a, 5, 3, ombra=0.6)
    else:
        m = bracci[0] | bracci[1] | bracci[2] | bracci[3] | t.tondo(x, y, r * 0.3)
        m = nd.binary_opening(m, iterations=5) if tipo == "croce" else m
        p.volume(m, m_c, da, a, 4, 2.6, ombra=0.8)
        t.tocca(-1.3 * np.exp(-((t.x - x) ** 2 + (t.y - y) ** 2) / 14))
    s = r * (0.55 if tipo == "disco" else 0.70)
    for v, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):   # le quattro tacche
        t.tocca(-1.6, dove=freccia_dir(t, x + dx * s, y + dy * s + 1.5, 0.1, v) | (np.abs(t.x - x - dx * s) + np.abs(t.y - y - dy * s) < 2.3))


def tasto(p, q, cosa, materia, da, a, acceso, colore):
    x, y, rx, ry = q[:4]
    if acceso:
        p.tondo(x, y, rx + 2, "turchese", 1, 4, ry=ry + 2, raggio=2, alto=1)
        p.tondo(x, y, rx, "acceso", 4, 11, ry=ry, ombra=0)
    else:
        p.tondo(x, y, rx + 1.3, "nero", 0, 1.4, ry=ry + 1.3, raggio=2, alto=0.3)
        p.tondo(x, y, rx, materia, da, a, ry=ry, lustro=3.0 if materia == "nero" else 1.0, ombra=0)
    if cosa:
        p.scrivi(x, y, cosa, c(TERRA, 2) if acceso else colore)


def dipingi(nome, acceso=False):
    s = PAD[nome]
    p = Pittura()
    t = p.t
    corpo = t.forma(*specchia(s["sagoma"]))
    p.volume(corpo, *s["corpo"], 34, 24, lustro=1.6, liscio=3.0, quanto=30)
    lato = np.minimum(1, np.abs(t.x - CX) / 170)
    t.tocca(-1.1 * sfuma((t.y > 236) & corpo, 14) - 0.5 * lato, dove=corpo)
    if "centro" in s:                                             # la fascia scura della DualSense, che scende fra le maniglie
        m = t.forma(*specchia([(200, 100), (236, 104), (262, 108), (282, 122), (290, 150), (288, 178), (276, 200), (200, 200)])) & corpo
        p.volume(m, *s["centro"], 10, 5, lustro=1.0)
    if "presa" in s:
        m = t.forma(*s["presa_da"], dritta=True)
        m = (m | m[:, ::-1]) & corpo
        f = sfuma(np.where(m, 1.0, 0.0), 0.4)
        z = Tela.gonfia(corpo, 34, 24, 3.0)
        l, n = Tela.luce(z)
        nm, da, a = s["presa"]
        t.posa(m, nm, da + (a - da) * l + 1.0 * Tela.lucido(n, 18) - 0.5 * lato)
        t.tocca(-1.8 * (sfuma(m, 0.7) * (1 - f) * 2), dove=corpo & ~m)
        if s.get("trama") == "punti":                             # la gomma a rilievo, un punto ogni quattro pixel, sfalsati
            gx, gy = (t.x + 2 * (np.floor(t.y / 3) % 2)) % 4 - 2, t.y % 3 - 1.5
            dentro = nd.binary_erosion(m, iterations=14)
            t.tocca(1.5 * np.exp(-(gx ** 2 + gy ** 2) / 0.7) - 0.35, dove=dentro)
    # la fessura fra i due gusci, lungo il bordo
    bordo = nd.distance_transform_edt(corpo) / K
    t.tocca(-0.9 * np.exp(-((bordo - 5.5) / 0.6) ** 2), dove=corpo & (t.y > 60))
    if "tappeto" in s:
        x0, y0, x1, y1 = s["tappeto"]
        m = p.rett(x0, y0, x1, y1, 7)
        if s.get("luce"):
            p.volume(p.rett(x0 - 3, y0 - 3, x1 + 3, y1 + 3, 9), "acceso" if acceso else "luce", 3 if not acceso else 6, 9, 3, 1)
        nm = s.get("tappeto_di", "nero")
        p.volume(m, "acceso" if acceso else nm, *((4, 10) if acceso else (3, 8.6) if nm == "bianco" else (1, 5.0)), 5, 2)
        t.tocca(0.35 * ((np.floor(t.x) + np.floor(t.y)) % 4 < 1), dove=m)
    for x, y in s["levette"]:                                     # il pozzetto, poi la levetta è un pezzo suo
        p.tondo(x, y, 29, s["corpo"][0], s["corpo"][1] - 0.6, s["corpo"][2] - 1.2, raggio=6, alto=-3)
        an = s["anello"]
        p.tondo(x, y, 24.5, an, *((3, 13) if an == "cromo" else (1, 7) if an == "grigio" else (0.5, 5)), raggio=3, alto=2.5, lustro=2)
        p.tondo(x, y, 21.5, "nero", 0, 1.2, raggio=8, alto=-4)
    croce(p, s["croce"], s, acceso)
    x, y, d, r = s["tasti"]
    for k, (dx, dy) in dict(a=(0, 1), b=(1, 0), x=(-1, 0), y=(0, -1)).items():
        tasto(p, (x + d * dx, y + d * dy, r, r), s["segni"][k][0], *s["faccia"], acceso, LETTERE[s["segni"][k][1]])
    for k in ("back", "start", "home", "extra"):
        if k in s:
            q = s[k]
            col = c(ASFALTO, 12) if s["faccia"][0] == "nero" and s["corpo"][0] != "bianco" else c(ASFALTO, 11)
            if k == "home" and nome in ("xbox360",):
                tasto(p, q, s["scritte"].get(k), "cromo", 4, 13, acceso, c(VERDE, 9))
            else:
                tasto(p, q, s["scritte"].get(k) if k != "extra" else q[4], "nero", 1.5, 7, acceso, col)
    for x, y, r in s.get("finti", []):                            # tasti che il computer non vede: turbo e simili
        tasto(p, (x, y, r, r), None, "nero", 1, 5.5, False, 0)
    if "spie" in s:
        x, y = s["spie"]
        for i in range(4):
            m = p.rett(x - 23 + i * 12, y - 1.6, x - 23 + i * 12 + 9, y + 1.6, 1.4)
            p.volume(m, "rosso" if i == 2 else "cromo", *((2, 4) if i == 2 else (4, 9)), 1.5, 0.5)
    return p


def dorsali(nome, quale, acceso):
    s = PAD[nome]
    p = Pittura()
    pts = GRILLETTO if quale == "t" else DORSALE
    nm = s["corpo"][0] if s["corpo"][0] != "bianco" or quale == "b" else "grigio"
    if nome == "dualsense":
        nm = "nero"
    da, a = dict(nero=(1.4, 8.0), bianco=(2, 9), grigio=(1, 8), azzurro=(2, 9)).get(nm, (1, 7))
    if acceso:
        nm, da, a = "acceso", 3, 11
    p.volume(p.t.forma(*pts), nm, da, a, 9, 6, lustro=1.5 if not acceso else 0)
    if quale == "t":                                              # la conca dove appoggia il dito
        p.t.tocca(-0.8 * np.exp(-((p.t.y - 36) / 5) ** 2))
    return p.pixel()


def levetta(nome, acceso):
    s = PAD[nome]
    p = Pittura(56, 56)
    nm, da, a = ("acceso", 3, 11) if acceso else ("grigio", 1, 8) if s["anello"] == "grigio" and s["corpo"][0] == "bianco" else ("gomma", 0.8, 8)
    p.tondo(28, 28, 18.5, nm, da, a, raggio=4, alto=4, lustro=0.6)
    p.tondo(28, 28, 13.5, nm, da - 0.4, a - 1.6, raggio=9, alto=-4.5, lustro=0)
    t = p.t
    an = np.arctan2(t.y - 28, t.x - 28)
    r = np.hypot(t.x - 28, t.y - 28)
    t.tocca(-1.2 * (np.cos(an * 26) > 0.35), dove=(r > 15.5) & (r < 18.5))   # la zigrinatura
    return p.pixel(0.3)


def volante(acceso=False):
    p = Pittura()
    t = p.t
    x, y = 200, 146
    r = np.hypot(t.x - x, t.y - y)
    for l in (-1, 1):                                             # le leve del cambio, dietro la corona
        m = t.forma((x + l * 64, y - 34), (x + l * 82, y - 62), (x + l * 100, y - 58), (x + l * 98, y - 20), (x + l * 74, y - 12))
        p.volume(m, "acceso" if acceso else "cromo", 3, 11, 5, 3, lustro=1)
    for a, largo in ((0.10, 15), (pi - 0.10, 15), (pi / 2, 17)):   # tre razze
        dx, dy = cos(a), sin(a)
        u, v = (t.x - x) * dx + (t.y - y) * dy, -(t.x - x) * dy + (t.y - y) * dx
        m = (u > 10) & (r < 112) & (np.abs(v) < largo * (1.25 - 0.35 * u / 110))
        p.volume(m, "cromo", 3, 10, 5, 3, lustro=2)
        for k in (52, 70):
            if a > 1.5 and a < 1.7:
                b = np.hypot(u - k - 8, v) < 4.5
                t.posa(b, "nero", 0.6)
    m = (r < 124) & (r > 101)
    z = np.sqrt(np.maximum(0, 1 - ((r - 112.5) / 11.5) ** 2)) * 11.5
    l, n = Tela.luce(z)
    t.ombra_di(m, -3, 5, 3, 1.6)
    t.posa(m, "gomma", (1 + 8 * l + 2 * Tela.lucido(n, 16)))
    an = np.arctan2(t.y - y, t.x - x)
    t.tocca(-1.0 * (np.abs(np.sin(an * 44)) > 0.93), dove=m & (np.abs(np.sin(an)) < 0.75))   # le cuciture
    t.posa(m & (np.abs(an + pi / 2) < 0.045), "rosso", 3)
    p.tondo(x, y, 40, "nero", 1.2, 7, raggio=9, alto=5, lustro=2, ombra=1.4)
    p.tondo(x, y, 30, "nero", 1, 5, raggio=4, alto=-2)
    posti = dict(a=(262, 160), b=(280, 146), x=(244, 146), y=(262, 132))
    for k, q in posti.items():
        tasto(p, (*q, 8, 8), None, "nero", 1, 7, acceso, 0)
    for i, (k, q) in enumerate(posti.items()):
        p.scrivi(*q, "1234"[i], c(TERRA, 2) if acceso else c(ASFALTO, 13))
    tasto(p, (128, 140, 8, 6), None, "nero", 1, 7, acceso, 0), tasto(p, (148, 152, 8, 6), None, "nero", 1, 7, acceso, 0)
    tasto(p, (200, 146, 11, 11), "punto", "nero", 2, 8, acceso, c(PAGLIA, 11))
    return p


def pedale(acceso, x, largo):
    p = Pittura()
    m = p.rett(x - largo / 2, 238, x + largo / 2, 282, 4)
    p.volume(m, "acceso" if acceso else "cromo", 3, 11, 4, 2.4, lustro=1)
    for j in range(5):
        p.t.tocca(-2.6, dove=m & (np.abs(p.t.y - 244 - j * 8) < 1.3) & (np.abs(p.t.x - x) < largo / 2 - 4))
    return p.pixel()


def ritaglia(a, x, y, rx, ry):
    yy, xx = np.mgrid[0 : a.shape[0], 0 : a.shape[1]] + 0.5
    return np.where(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1, a, 0)


def pezzi(nome):
    """Tutto quello che serve alla schermata, con l'ancora nel centro della tela: (nome, disegno, ancora x, ancora y)."""
    def metti(n, a):
        q, ax, ay = stringi(a, CX, H // 2)
        return n, q, ax, ay
    if nome == "volante":
        base, giu = volante().pixel(), volante(True).pixel()
        out = [metti("base", base)]
        for k, (x, y, r) in dict(a=(262, 160, 11), b=(280, 146, 11), x=(244, 146, 11), y=(262, 132, 11), back=(128, 140, 11), start=(148, 152, 11), home=(200, 146, 14)).items():
            out.append(metti(k, ritaglia(giu, x, y, r, r)))
        for k, x in (("lb", 114), ("rb", 286)):
            z = np.zeros_like(giu)
            z[84:136, x - 26 : x + 26] = np.where(giu != base, giu, 0)[84:136, x - 26 : x + 26]
            out.append(metti(k, z))
        for k, x, l in (("lt", 336, 26), ("rt", 374, 20)):
            out += [metti(k + "_su", pedale(False, x, l)), metti(k, pedale(True, x, l))]
        return out
    s = PAD[nome]
    base, giu = dipingi(nome).pixel(), dipingi(nome, True).pixel()
    out = [metti("base", base)]
    x, y, d, r = s["tasti"]
    for k, (dx, dy) in dict(a=(0, 1), b=(1, 0), x=(-1, 0), y=(0, -1)).items():
        out.append(metti(k, ritaglia(giu, x + d * dx, y + d * dy, r + 2.6, r + 2.6)))
    for k in ("back", "start", "home", "extra"):
        if k in s:
            q = s[k]
            out.append(metti(k, ritaglia(giu, q[0], q[1], q[2] + 2.6, q[3] + 2.6)))
    if "tappeto" in s:
        x0, y0, x1, y1 = s["tappeto"]
        z = np.zeros_like(giu)
        z[y0 - 3 : y1 + 3, x0 - 3 : x1 + 3] = giu[y0 - 3 : y1 + 3, x0 - 3 : x1 + 3]
        out.append(metti("toccato", z))
    x, y, r = s["croce"][:3]
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    for k, (dx, dy) in dict(su=(0, -1), destra=(1, 0), giu=(0, 1), sinistra=(-1, 0)).items():
        lungo, largo = (xx - x) * dx + (yy - y) * dy, np.abs((xx - x) * dy) + np.abs((yy - y) * dx)
        out.append(metti(k, np.where((lungo > r * 0.27) & (lungo < r + 2) & (largo < r * 0.36) & (giu != base), giu, 0)))
    for quale in "tb":
        for k, acc in (("_su", False), ("", True)):
            a = dorsali(nome, quale, acc)
            out += [metti("r" + quale + k, a), metti("l" + quale + k, a[:, ::-1])]
    for k, acc in (("levetta", False), ("levetta_giu", True)):
        q, ax, ay = stringi(levetta(nome, acc), 28, 28)
        out.append((k, q, ax, ay))
    for k, (x, y) in zip(("centro_s", "centro_d"), s["levette"]):   # due punti che si leggono e non si disegnano
        out.append((k, np.full((1, 1), 2, np.uint8), CX - x, H // 2 - y))
    return out


# ---------------------------------------------------------------------------------------------------- i tasti nelle righe di aiuto
def glifi():
    out = []
    for foggia in [*PAD, "volante"]:
        s = PAD.get(foggia, dict(segni=dict(a=("1", "bianco"), b=("2", "bianco"), x=("3", "bianco"), y=("4", "bianco")), faccia=("nero", 0, 0)))
        chiaro = s["faccia"][0] == "bianco"
        for k in "abxy":
            t = Tavola(15, 15)
            t.o(7, 7, 7, c(CROMO, 3) if not chiaro else c(CROMO, 7)), t.o(7, 7, 6, c(ASFALTO, 5) if not chiaro else c(CROMO, 13))
            t.anello(7, 7, 6, c(ASFALTO, 8) if not chiaro else c(CROMO, 15))
            a = t.arr()
            segno(a, 7, 7, s["segni"][k][0], LETTERE[s["segni"][k][1]] if chiaro or s["segni"][k][1] != "grigio" else c(NEUTRO, 13), False)
            out.append((f"{foggia}_{k}", a, 7, 7))
    for v, k in enumerate(("su", "destra", "giu", "sinistra")):   # la croce, con il braccio acceso
        t = Tavola(15, 15)
        t.r(5, 0, 5, 15, c(CROMO, 5)), t.r(0, 5, 15, 5, c(CROMO, 5)), t.r(6, 1, 3, 13, c(ASFALTO, 6)), t.r(1, 6, 13, 3, c(ASFALTO, 6))
        a = np.rot90(t.arr(), v)
        t.metti(a)
        q = Tavola(15, 15)
        q.r(5, 0, 5, 6, c(PAGLIA, 13)), q.r(6, 1, 3, 5, c(PAGLIA, 11))
        b = np.rot90(q.arr(), -v)
        out.append((f"croce_{k}", np.where(b > 0, b, a), 7, 7))
    for l in "lr":
        for v, k in enumerate(("y_meno", "x_piu", "y_piu", "x_meno")):
            t = Tavola(19, 19)
            t.o(9, 9, 6, c(CROMO, 5)), t.o(9, 9, 5, c(ASFALTO, 5)), t.anello(9, 9, 5, c(ASFALTO, 8))
            a = t.arr()
            segno(a, 9, 9, "L" if l == "l" else "R", c(NEUTRO, 13), False)
            q = Tavola(19, 19)
            q.p(c(PAGLIA, 12), (9, 0), (12, 3), (6, 3))
            out.append((f"levetta_{l}{k}", np.where(np.rot90(q.arr(), -v) > 0, np.rot90(q.arr(), -v), a), 9, 9))
    out.append(("icona", *icona()))
    return out


def icona():
    """Il pad piccolo del bottone COMANDI, alla misura delle altre icone del garage."""
    p = Pittura(48, 40)
    t = p.t
    x = 24
    for s in (-1, 1):
        p.volume(t.forma((x + s * 6, 9), (x + s * 9, 4), (x + s * 17, 4), (x + s * 20, 10), (x + s * 13, 13)), "nero", 2, 10, 3, 2)
    corpo = t.forma(*[(q if s > 0 else 48 - q, y) for s, punti in ((1, [(24, 9), (34, 8), (42, 12), (45, 23), (46, 33), (41, 36), (36, 30), (32, 26), (24, 26)]),) for q, y in punti] + [(48 - q, y) for q, y in reversed([(34, 8), (42, 12), (45, 23), (46, 33), (41, 36), (36, 30), (32, 26)])])
    p.volume(corpo, "grigio", 2, 11, 8, 6, lustro=1.5, liscio=1.4)
    p.volume((np.abs(t.x - 12) < 1.6) & (np.abs(t.y - 16) < 5) | (np.abs(t.y - 16) < 1.6) & (np.abs(t.x - 12) < 5), "nero", 0, 4, 1.5, 0.6)
    for dx, dy, m, da, a in ((0, 4, "acceso", 4, 10), (4, 0, "rosso", 1, 4), (-4, 0, "luce", 3, 9), (0, -4, "turchese", 1, 4)):
        p.tondo(36 + dx, 16 + dy, 2.2, m, da, a)
    for q in (18, 30):
        p.tondo(q, 23, 3.8, "nero", 0, 6)
    return stringi(p.pixel(0.2), 24, 20)


def monta(pz, premuti=(), leve=((0, 0), (0, 0)), grilletti=(0, 0)):
    """Come lo monterà il gioco: serve a guardarlo."""
    t = Tavola(W, H + 20, c(SISTEMA, 14))
    P = {n: (a, ax, ay) for n, a, ax, ay in pz}
    def m(n, dx=0, dy=0):
        a, ax, ay = P[n]
        t.posa(a, CX - ax + dx, H // 2 + 10 - ay + dy)
    volante_ = "centro_s" not in P
    if not volante_:
        for i, k in enumerate(("lt", "rt")):
            m(k if grilletti[i] > 0.05 else k + "_su", 0, round(10 * grilletti[i]))
        for k in ("lb", "rb"):
            m(k if k in premuti else k + "_su", 0, 2 * (k in premuti))
    m("base")
    if volante_:
        for i, k in enumerate(("lt", "rt")):
            m(k if grilletti[i] > 0.05 else k + "_su", 0, round(6 * grilletti[i]))
    for k in premuti:
        if k in P and (volante_ or k not in ("lb", "rb", "ls", "rs")):
            m(k)
    if not volante_:
        for i, k in enumerate("sd"):
            cx, cy = CX - P["centro_" + k][1], H // 2 + 10 - P["centro_" + k][2]
            a, ax, ay = P["levetta_giu" if ("ls", "rs")[i] in premuti else "levetta"]
            t.posa(a, cx - ax + round(8 * leve[i][0]), cy - ay + round(8 * leve[i][1]))
    return t.arr()


def main():
    from concurrent.futures import ProcessPoolExecutor
    prova = sys.argv[1:2] == ["--prova"]
    dove = Path(sys.argv[2]) if prova else RADICE / "data/sprite/comandi"
    dove.mkdir(parents=True, exist_ok=True)
    nomi = sys.argv[3:] if prova and sys.argv[3:] else [*PAD, "volante"]
    with ProcessPoolExecutor(4) as ex:
        tutti = list(ex.map(pezzi, nomi))
    for nome, pz in zip(nomi, tutti):
        scrivi(dove, nome, pz)
        if prova:
            r, g = monta(pz), monta(pz, ("a", "y", "su", "start", "lb", "ls"), ((-1, 0), (0.6, 0.6)), (0.3, 1.0))
            Image.fromarray(PAL[np.hstack([r, g])]).resize((W * 4, (H + 20) * 2), 0).save(dove / f"vista_{nome}.png")
    gl = glifi()
    scrivi(dove, "glifi", gl)
    if prova:
        t = Tavola(24 * 12, -(-len(gl) // 12) * 24, c(SISTEMA, 6))
        for i, (n, a, ax, ay) in enumerate(gl):
            t.posa(a, i % 12 * 24 + 12 - ax, i // 12 * 24 + 12 - ay)
        Image.fromarray(PAL[t.arr()]).resize((t.w * 4, t.h * 4), 0).save(dove / "vista_glifi.png")


if __name__ == "__main__":
    main()
