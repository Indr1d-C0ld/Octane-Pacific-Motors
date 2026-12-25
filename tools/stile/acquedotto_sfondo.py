#!/usr/bin/env python3
"""Fondale e suoli dell'Acquedotto: il tramonto sopra la città, visto dal letto del canale, e le quattro tessiture del terreno.

  python3 tools/stile/acquedotto_sfondo.py                                  rifà data/sprite/acquedotto_{cielo,suoli}.png
  python3 tools/stile/acquedotto_sfondo.py --prova file.png [gradi] [riga]  una veduta di 960 × 400: gradi dal sole verso destra, riga dell'orizzonte

Da quaggiù sotto l'orizzonte non si vede niente: ci sono solo gli argini. Sopra: i monti nella foschia, i palazzi del centro davanti a chi parte, le ciminiere alle spalle.
I suoli stanno in fila, 128 × 128 l'uno, nell'ordine del motore: l'argine, il letto di cemento, l'acqua, la sponda. Si ripetono in tutte e due le direzioni.
"""
import sys

import numpy as np

import passo_sfondo as S
from paesaggio import ALTO, ASFALTO, CIELO, CIPRESSO, CROMO, LARGO, LUCI, NEUTRO, NUVOLE, PAGLIA, PAL, SOLE, TERRA, USCITA, VERDE, c
from passo_sfondo import COL, G, GRADO, TUTTO, YY, citta, filo, foschia, gx, macchie, monte, punto, segna, valore, volta

LG = np.abs(G)
LONTANA = [(-180, 58), (-160, 66), (-140, 50), (-120, 62), (-100, 74), (-84, 88), (-70, 70), (-56, 52), (-40, 34), (-26, 22), (-12, 10), (0, 6), (14, 12), (30, 26), (48, 44), (66, 58), (86, 72), (104, 86), (122, 70), (140, 60), (160, 70)]
SECONDA = [(-180, 34), (-162, 28), (-146, 40), (-126, 30), (-108, 42), (-90, 48), (-74, 34), (-58, 22), (-36, 10), (-10, 2), (12, 4), (34, 14), (56, 28), (78, 34), (98, 46), (118, 36), (142, 28), (162, 40)]


def ciminiera(a, x, y, h, r):
    """Una ciminiera a fasce, con la luce rossa e il fumo che va a sinistra."""
    for i in range(h):
        l = 2 + (h - i) // 26
        col = c(CIELO, 3) if i < h - 14 or (i // 4) % 2 else c(NUVOLE, 8)
        segna(a, x - l, y - i, col, 2 * l), segna(a, x + (l - 1 if x < SOLE else -l), y - i, c(NUVOLE, 9), 1)
    segna(a, x - 1, y - h - 1, c(LUCI, 4), 2, 2)
    for k in range(46):
        q = k / 46
        w = int(5 + 34 * q)
        segna(a, x - 3 - 74 * q ** 0.8 - w * 0.5 + 3 * np.sin(k), y - h - 5 - 30 * q ** 0.7 + 2 * np.sin(k * 1.7), c(NUVOLE, 6 + int(3 * q)) if k % 3 else c(NUVOLE, 9), w, 2 if q < 0.8 else 1)


def serbatoio(a, x, y, h):
    """Il serbatoio dell'acqua su quattro gambe: una sagoma contro il cielo."""
    col = c(CIELO, 1)
    for d in (-5, -2, 2, 5):
        S.tratto(a, x + d, y, x + d * 0.8, y - h * 0.6, col)
    S.tratto(a, x - 5, y - h * 0.1, x + 4, y - h * 0.5, col), S.tratto(a, x + 5, y - h * 0.1, x - 4, y - h * 0.5, col)
    for i in range(int(h * 0.42)):
        q = i / (h * 0.42)
        l = int(7 * min(1, 2.2 * (1 - q) + 0.12, 0.55 + 2.2 * q))
        segna(a, x - l, y - h * 0.58 - i, col, 2 * l + 1), segna(a, x + (l - 1 if x < SOLE else -l), y - h * 0.58 - i, c(NUVOLE, 7), 2)


def palma(a, x, y, h, col, r):
    piega = r.normal(0, 3)
    S.tratto(a, x, y, x + piega, y - h, col)
    for k in range(9):
        an = np.pi * k / 8
        for j in range(1, int(3 + h * 0.17)):
            segna(a, x + piega + j * np.cos(an), y - h - 1.3 * np.sin(an) * j * 0.6 + 0.11 * j * j, col)


def cielo():
    a = np.zeros((TUTTO, LARGO), np.uint8)
    a[:ALTO] = volta()
    a[ALTO:] = c(CIELO, 3)
    monte(a, filo(LONTANA, 13, 1200, 120), [(CIELO, 7), (CIELO, 8), (CIELO, 9), (CIELO, 10)], 15, 1210, 1.0, 2.0)
    monte(a, filo(SECONDA, 11, 1220, 100), [(NUVOLE, 5), (NUVOLE, 6), (NUVOLE, 7), (NUVOLE, 8)], 14, 1230, 1.0, 1.9)
    foschia(a, ALTO - 10.0 + 4 * (valore(COL, 0, 210, 1, 262) - 0.5), 13, 0.36, [(NUVOLE, 8), (CIELO, 9)], 1260, 320, 3.2)
    r = np.random.default_rng(1290)
    for g, h in ((-168, 66), (-161, 78), (-154, 58), (132, 62), (139, 72)):
        ciminiera(a, int(gx(g)), ALTO, h, r)
    # il centro sta davanti a chi parte: 38 gradi a sinistra del sole. Un altro mucchio di palazzi a destra
    citta(a, -40, 250, 74, 1263, ((-0.42, 78, 4), (-0.18, 104, 2), (0.0, 88, 0), (0.16, 96, 3), (0.34, 60, 1), (0.62, 48, 3), (-0.70, 44, 0)))
    citta(a, 44, 120, 26, 1264, ((-0.3, 44, 3), (0.1, 52, 0), (0.5, 34, 1)))
    # la periferia tutto attorno: tetti bassi, serbatoi, palme, pali
    x = 0
    while x < LARGO:
        w, h = int(r.integers(8, 34)), int(3 + 9 * r.random() ** 2)
        segna(a, x, ALTO - h, c(CIELO, 1 + (r.random() < 0.4)), w, h), segna(a, x, ALTO - h, c(NUVOLE, 5), w, 1)
        for i in range(2, w - 2, 5):
            if r.random() < 0.20 and h > 5:
                segna(a, x + i, ALTO - h + 3, c(LUCI, 9 if r.random() < 0.7 else 14), 2, 1)
        x += w + int(r.integers(0, 7))
    for _ in range(26):
        serbatoio(a, int(r.integers(LARGO)), ALTO, int(20 + 14 * r.random()))
    for _ in range(150):
        palma(a, int(r.integers(LARGO)), ALTO, 14 + 24 * r.random(), c(CIELO, 0 if r.random() < 0.6 else 1), r)
    return a[:ALTO]


# ------------------------------------------------------------------------------------------------------------------------- i suoli

def argine():
    a = S.sottobosco()
    r, t = np.random.default_rng(31), macchie(128, 128, 21, 16, 1301)
    k = a // 16
    a = np.where(k == TERRA, c(TERRA, 3) + a % 16, np.where(k == CIPRESSO, c(PAGLIA, 5), a)).astype(np.uint8)
    a = np.where((t > 0.62) & (k == TERRA), a + 1, a).astype(np.uint8)
    for _ in range(420):                     # erba bruciata dall'estate
        x, y, l = r.random() * 128, r.random() * 128, int(r.integers(2, 6))
        for i in range(l):
            punto(a, x + i * 0.35, y - i, c(PAGLIA, 4 + i + (r.random() < 0.3)))
    return a


def fessura(a, r, x, y, an, lungo, col, luce=None):
    for _ in range(lungo):
        x, y, an = x + np.cos(an), y + np.sin(an), an + r.normal(0, 0.34)
        if luce is not None:
            punto(a, x, y + 1, luce)
        punto(a, x, y, col)


def letto():
    r = np.random.default_rng(41)
    t = 0.6 * macchie(128, 128, 32, 26, 1311) + 0.4 * macchie(128, 128, 11, 9, 1312)
    a = np.where(t < 0.36, c(NEUTRO, 6), np.where(t < 0.64, c(NEUTRO, 7), c(NEUTRO, 8))).astype(np.uint8)
    for _ in range(300):                     # la grana del getto: trattini, mai punti a caso
        x, y = r.random() * 128, r.random() * 128
        u = int(t[int(y), int(x)] * 3 - 0.4 + r.random())
        for i in range(int(r.integers(2, 6))):
            punto(a, x + i, y, c(NEUTRO, 6 + max(0, min(3, u + (r.random() < 0.5)))))
    for _ in range(3):
        fessura(a, r, r.random() * 128, r.random() * 128, r.random() * 6, 46, c(NEUTRO, 4), c(NEUTRO, 9))
    for _ in range(26):                      # sassolini e sabbia
        x, y = r.random() * 128, r.random() * 128
        punto(a, x, y, c(LUCI, 11)), punto(a, x - 1, y, c(NEUTRO, 5)), punto(a, x - 1, y + 1, c(NEUTRO, 5))
    return a


def acqua():
    t = 0.7 * macchie(128, 128, 64, 5, 1321) + 0.3 * macchie(128, 128, 26, 3, 1322)
    return np.select([t < 0.34, t < 0.48, t < 0.60, t < 0.70], [c(CIELO, 4), c(CIELO, 6), c(CIELO, 8), c(CIELO, 10)], c(LUCI, 13)).astype(np.uint8)


def sponda():
    r = np.random.default_rng(51)
    t = 0.55 * macchie(128, 128, 9, 42, 1331) + 0.45 * macchie(128, 128, 30, 24, 1332)
    a = np.where(t < 0.34, c(NEUTRO, 5), np.where(t < 0.52, c(NEUTRO, 6), np.where(t < 0.70, c(NEUTRO, 7), c(NEUTRO, 8)))).astype(np.uint8)
    for _ in range(14):                      # colature
        x, y = r.random() * 128, r.random() * 128
        for i in range(int(r.integers(14, 46))):
            punto(a, x + (r.random() < 0.15), y + i, c(NEUTRO, 5) if r.random() < 0.8 else c(TERRA, 5))
    a[::64], a[1::64] = c(NEUTRO, 4), c(NEUTRO, 9)
    a[:, ::64], a[:, 1::64] = c(NEUTRO, 4), c(NEUTRO, 8)
    for _ in range(9):                       # ciuffi nei giunti
        x, y = (int(r.integers(2)) * 64, r.random() * 128) if r.random() < 0.5 else (r.random() * 128, int(r.integers(2)) * 64)
        for i in range(12):
            punto(a, x + r.normal(0, 2.2), y - abs(r.normal(0, 2)), c(VERDE, 4 + 3 * r.random()) if r.random() < 0.6 else c(PAGLIA, 7))
    return a


def main():
    from fogli import salva
    for nome, a in (("acquedotto_cielo", cielo()), ("acquedotto_suoli", np.hstack([argine(), letto(), acqua(), sponda()]))):
        vietati = np.isin(a, np.r_[0:16, 192:240])
        assert not vietati.any(), f"{nome}: {np.unique(a[vietati])}"
        salva(a, PAL, USCITA / f"{nome}.png")
        print(f"{nome}.png {a.shape[1]} × {a.shape[0]}")


def prova(uscita, gradi=-38, riga=230, w=960, h=300, focale=800):
    from PIL import Image
    su = np.array(Image.open(USCITA / "acquedotto_cielo.png"))
    xs = (LARGO // 2 + round(np.radians(float(gradi)) * focale) + np.arange(w) - w // 2) % LARGO
    Image.fromarray(PAL[np.stack([su[max(0, ALTO - (int(riga) - y))][xs] if y < int(riga) else np.full(w, c(NEUTRO, 7)) for y in range(h)])]).save(uscita)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        prova(*sys.argv[2:])
    else:
        main()
