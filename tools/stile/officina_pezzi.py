#!/usr/bin/env python3
"""Gli sprite dell'officina che si muovono o cambiano: icone dei pezzi, ponte sollevatore, logo e i motori in sezione.

  python3 tools/stile/officina_pezzi.py                rifà data/sprite/officina/cose.* e motore_*.*
  python3 tools/stile/officina_pezzi.py --prova cartella

Un motore è un disegno fermo (blocco, teste, coppa) più 48 disegni delle parti in moto: due giri di manovella, un ciclo intero. Alesaggio, corsa,
lunghezza della biella e altezza del blocco sono quelli veri, tutti alla stessa scala: il 440 è davvero più grande del 289.
"""
import sys
from math import atan2, cos, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from officina import USCITA, Tavola
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, SISTEMA, TERRA, VERDE, VETRO, c, lettere

NERO = c(SISTEMA, 6)


def contorno(a, col=NERO):
    """Un filo scuro attorno alla sagoma, fuori."""
    s = np.pad(a > 0, 1)
    fuori = (s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]) & (a == 0)
    return np.where(fuori, col, a).astype(np.uint8)


# ------------------------------------------------------------------------------------------------------------------------- le icone, 44 × 44

def dentata(t, x, y, r, n, denti, chiaro, medio, scuro, foro=0.3):
    for i in range(n):
        a = 2 * pi * i / n
        t.p(medio, *[(x + q * cos(a + d), y + q * sin(a + d)) for q, d in ((r - denti, -0.42 * pi / n * 1.6), (r, -0.42 * pi / n), (r, 0.42 * pi / n), (r - denti, 0.42 * pi / n * 1.6))])
    t.o(x, y, r - denti + 0.5, medio), t.anello(x, y, r - denti - 1.5, chiaro), t.o(x, y, (r - denti) * 0.62, scuro), t.o(x, y, r * foro, chiaro), t.o(x, y, r * foro * 0.55, NERO)


def aspirazione(t):
    t.tubo(6, 5, 32, 9, CROMO, (14, 12, 10, 7, 5), True), t.r(18, 2, 8, 3, c(CROMO, 13)), t.r(9, 14, 26, 2, c(CROMO, 4))
    t.r(10, 16, 24, 11, c(PAGLIA, 7)), t.r(10, 16, 24, 2, c(PAGLIA, 11)), t.r(12, 20, 8, 6, c(PAGLIA, 9)), t.r(24, 20, 8, 6, c(PAGLIA, 9)), t.r(33, 19, 4, 2, c(CROMO, 11)), t.r(7, 21, 4, 2, c(CROMO, 11))
    t.p(c(CROMO, 7), (6, 30), (38, 30), (42, 40), (2, 40)), t.r(6, 28, 32, 3, c(CROMO, 11)), t.p(c(CROMO, 4), (8, 33), (14, 33), (11, 40), (4, 40)), t.p(c(CROMO, 4), (19, 33), (25, 33), (25, 40), (19, 40)), t.p(c(CROMO, 4), (30, 33), (36, 33), (40, 40), (33, 40))


def testate(t):
    t.p(c(LUCI, 2), (3, 14), (35, 6), (41, 13), (9, 22)), t.p(c(LUCI, 4), (3, 14), (35, 6), (36, 7), (5, 16)), t.p(c(CROMO, 8), (9, 22), (41, 13), (41, 26), (9, 36)), t.p(c(CROMO, 5), (3, 14), (9, 22), (9, 36), (3, 28)), t.l(9, 22, 41, 13, c(CROMO, 13))
    for i in range(4):
        x, y = 14 + i * 7.4, 28.5 - i * 2.2
        t.o(x, y, 3, NERO, 3.6), t.o(x + 0.5, y, 1.4, c(TERRA, 6), 2)
    for i in range(3):
        t.o(13 + i * 10, 14.5 - i * 2.4, 1.6, c(CROMO, 13))
    for i in range(4):
        x = 12 + i * 8
        t.l(x, 34 - i * 2, x, 40 - i * 2, c(NEUTRO, 13), 2), t.r(x - 1, 40 - i * 2, 3, 2, c(CROMO, 8))


def camme(t):
    for i in range(44 * 2):
        x = i / 2
        y = 30 - x * 0.45
        t.r(x, y - 2, 1, 5, c(CROMO, 7)), t.r(x, y - 2, 1, 1, c(CROMO, 13)), t.r(x, y + 2, 1, 1, c(CROMO, 4))
    for k, (x, a) in enumerate(((6, 0.3), (14, 2.2), (22, 4.4), (30, 1.2), (38, 3.2))):
        y = 30 - x * 0.45
        t.o(x, y, 4, NERO, 7), t.o(x, y, 3, c(CROMO, 9), 6)
        px, py = x + 1.2 * cos(a), y - 5.5 * sin(a)
        t.o(px, py, 2.6, c(CROMO, 11), 4.6), t.o(px + 0.6, py - 1, 1.2, c(CROMO, 14), 2)
    dentata(t, 6, 30, 9, 11, 2, c(PAGLIA, 12), c(PAGLIA, 9), c(PAGLIA, 6))


def scarico(t):
    for i in range(4):
        x, y = 5 + i * 8, 8 + i * 1.5
        for d, k in ((-2, 5), (-1, 9), (0, 13), (1, 10), (2, 7), (3, 4)):
            for j in range(30):
                q = j / 29
                X = x + (34 - x) * q ** 1.6 + d * (1 - 0.3 * q)
                Y = y + (27 + i - y * 0.75) * q ** 0.8
                t.r(X, Y, 2, 2, c(TERRA, k - 1) if q < 0.34 else c(CROMO, k))
        t.r(x - 4, y - 3, 9, 4, c(CROMO, 6)), t.r(x - 4, y - 3, 9, 1, c(CROMO, 12))
    t.tubo(28, 34, 15, 8, CROMO, (12, 14, 10, 7, 4), True), t.o(42, 38, 2, NERO, 4)


def radiatore(t):
    t.r(4, 5, 36, 6, c(PAGLIA, 7)), t.r(4, 5, 36, 2, c(PAGLIA, 12)), t.r(18, 1, 8, 4, c(CROMO, 10)), t.r(17, 1, 10, 1, c(CROMO, 14)), t.r(4, 35, 36, 6, c(PAGLIA, 6)), t.r(4, 35, 36, 1, c(PAGLIA, 11))
    t.r(5, 11, 34, 24, c(ASFALTO, 1))
    for x in range(6, 38, 4):
        t.r(x, 11, 2, 24, c(PAGLIA, 8)), t.r(x + 1, 11, 1, 24, c(PAGLIA, 11))
    for y in range(13, 35, 3):
        t.r(5, y, 34, 1, c(TERRA, 5))
    t.r(38, 7, 5, 4, c(CROMO, 8)), t.r(1, 36, 4, 4, c(CROMO, 8))


def frizione(t):
    t.o(22, 22, 20, NERO), t.o(22, 22, 19, c(CROMO, 6)), t.o(22, 22, 17, c(TERRA, 4)), t.anello(22, 22, 17, c(CROMO, 11)), t.anello(22, 22, 14, c(TERRA, 7), None, 2)
    for i in range(12):
        a = i * pi / 6
        t.l(22 + 10 * cos(a), 22 + 10 * sin(a), 22 + 17 * cos(a), 22 + 17 * sin(a), NERO), t.o(22 + 13.5 * cos(a + 0.26), 22 + 13.5 * sin(a + 0.26), 1, c(PAGLIA, 11))
    t.o(22, 22, 9, c(CROMO, 5)), t.anello(22, 22, 9, c(CROMO, 12))
    for i in range(6):
        a = i * pi / 3 + 0.3
        t.o(22 + 6 * cos(a), 22 + 6 * sin(a), 2, c(LUCI, 3)), t.r(22 + 6 * cos(a), 21 + 6 * sin(a), 1, 1, c(LUCI, 5))
    t.o(22, 22, 3, NERO)


def cambio(t):
    t.p(c(CROMO, 6), (4, 24), (14, 18), (32, 18), (42, 23), (42, 33), (32, 38), (14, 38), (4, 34)), t.p(c(CROMO, 10), (14, 18), (32, 18), (42, 23), (4, 24)), t.r(14, 24, 18, 11, c(CROMO, 8)), t.cornice(14, 24, 18, 11, c(CROMO, 4))
    for x, y in ((15, 25), (29, 25), (15, 32), (29, 32)):
        t.r(x, y, 2, 2, c(CROMO, 13))
    t.l(23, 20, 28, 6, c(CROMO, 5), 3), t.l(24, 20, 29, 6, c(CROMO, 13)), t.o(29, 5, 4.4, NERO), t.o(29, 5, 3.4, c(NEUTRO, 13)), t.r(27, 4, 1, 3, NERO), t.r(29, 4, 1, 3, NERO), t.r(31, 4, 1, 3, NERO), t.r(27, 5, 5, 1, NERO), t.r(20, 17, 8, 3, c(CROMO, 4)), t.o(3, 29, 3, c(CROMO, 11), 4)


def ponte(t):
    t.r(1, 18, 42, 7, c(CROMO, 5)), t.r(1, 18, 42, 2, c(CROMO, 10)), t.o(22, 22, 14, NERO), t.o(22, 22, 13, c(CROMO, 7))
    dentata(t, 20, 22, 12, 18, 2, c(CROMO, 13), c(CROMO, 10), c(CROMO, 5), 0.24), dentata(t, 32, 30, 6.5, 9, 2, c(PAGLIA, 13), c(PAGLIA, 10), c(PAGLIA, 7), 0.3)
    for x in (1, 39):
        t.r(x, 14, 4, 15, c(CROMO, 8)), t.r(x, 14, 4, 1, c(CROMO, 13))


def differenziale(t):
    dentata(t, 22, 22, 19, 24, 2.4, c(CROMO, 12), c(CROMO, 8), c(ASFALTO, 3), 0.12)
    for a in (0, pi):
        x, y = 22 + 6.5 * cos(a), 22 + 6.5 * sin(a)
        t.p(c(PAGLIA, 9), (x - 4 * cos(a), y - 7), (x + 3 * cos(a), y - 4), (x + 3 * cos(a), y + 4), (x - 4 * cos(a), y + 7)), t.l(x - 4 * cos(a), y - 7, x - 4 * cos(a), y + 7, c(PAGLIA, 13))
    for a in (pi / 2, 3 * pi / 2):
        x, y = 22, 22 + 8 * sin(a)
        t.p(c(CROMO, 10), (x - 6, y - 2.5 * sin(a)), (x + 6, y - 2.5 * sin(a)), (x + 3, y + 3 * sin(a)), (x - 3, y + 3 * sin(a)))
    t.r(20, 8, 4, 28, c(CROMO, 13)), t.r(23, 8, 1, 28, c(CROMO, 6))


def gomme(t):
    t.o(22, 22, 20.5, NERO), t.o(22, 22, 19.5, c(ASFALTO, 4)), t.anello(22, 22, 19, c(ASFALTO, 7)), t.anello(22, 22, 15.5, c(NEUTRO, 14), None, 2), t.o(22, 22, 12, c(ASFALTO, 1)), t.o(22, 22, 11, c(CROMO, 6))
    for i in range(5):
        a = -pi / 2 + i * 2 * pi / 5
        t.p(c(CROMO, 11), (22 + 3 * cos(a + 1.3), 22 + 3 * sin(a + 1.3)), (22 + 10.5 * cos(a + 0.2), 22 + 10.5 * sin(a + 0.2)), (22 + 10.5 * cos(a - 0.2), 22 + 10.5 * sin(a - 0.2)), (22 + 3 * cos(a - 1.3), 22 + 3 * sin(a - 1.3))), t.l(22, 22, 22 + 10 * cos(a - 0.15), 22 + 10 * sin(a - 0.15), c(CROMO, 14))
    t.o(22, 22, 3, c(CROMO, 13)), t.o(22, 22, 1.4, c(LUCI, 3))
    for i in range(20):
        a = i * pi / 10
        t.r(22 + 19 * cos(a), 22 + 19 * sin(a), 1, 1, NERO)


def freni(t):
    t.o(20, 22, 19, NERO), t.o(20, 22, 18, c(CROMO, 9)), t.anello(20, 22, 18, c(CROMO, 13)), t.anello(20, 22, 13, c(CROMO, 6)), t.o(20, 22, 8, c(CROMO, 5)), t.anello(20, 22, 8, c(CROMO, 12)), t.o(20, 22, 3, NERO)
    for i in range(16):
        a = i * pi / 8
        for q in (11, 15.5):
            t.o(20 + q * cos(a + q), 22 + q * sin(a + q), 0.9, c(ASFALTO, 2))
    for i in range(5):
        a = i * 2 * pi / 5
        t.r(20 + 5.6 * cos(a), 22 + 5.6 * sin(a), 2, 2, c(CROMO, 13))
    t.p(NERO, (27, 7), (39, 6), (44, 16), (44, 30), (38, 39), (27, 37), (32, 28), (32, 16)), t.p(c(LUCI, 2), (29, 9), (38, 8), (42, 17), (42, 29), (37, 37), (30, 35), (34, 28), (34, 16)), t.p(c(LUCI, 5), (30, 9), (38, 8), (40, 13), (33, 13)), t.r(38, 19, 3, 7, c(LUCI, 0))


def assetto(t):
    t.tubo(19, 2, 7, 18, CROMO, (6, 11, 14, 11, 7, 4)), t.tubo(16, 20, 13, 18, LUCI, (1, 2, 3, 4, 3, 1)), t.r(20, 38, 5, 5, c(CROMO, 9)), t.o(22, 42, 2.6, c(CROMO, 6)), t.o(22, 2, 2.6, c(CROMO, 9))
    for i in range(6):
        y = 6 + i * 5.6
        t.l(7, y + 5, 37, y, c(PAGLIA, 6), 4), t.l(7, y + 4, 37, y - 1, c(PAGLIA, 11), 2), t.l(9, y + 3, 24, y + 1, c(PAGLIA, 14))
    t.r(6, 2, 33, 3, c(CROMO, 7)), t.r(6, 2, 33, 1, c(CROMO, 13)), t.r(6, 40, 33, 3, c(CROMO, 6))


def peso(t):
    t.r(21, 3, 3, 36, c(PAGLIA, 9)), t.r(23, 3, 1, 36, c(PAGLIA, 13)), t.r(11, 38, 23, 4, c(PAGLIA, 7)), t.r(11, 38, 23, 1, c(PAGLIA, 12)), t.l(5, 13, 39, 7, c(PAGLIA, 11), 2), t.o(22, 4, 2.6, c(PAGLIA, 13))
    for x, y in ((6, 13), (38, 7)):
        t.l(x, y, x - 5, y + 15, c(CROMO, 10)), t.l(x, y, x + 5, y + 15, c(CROMO, 10)), t.p(c(CROMO, 8), (x - 7, y + 15), (x + 7, y + 15), (x + 4, y + 19), (x - 4, y + 19)), t.r(x - 7, y + 15, 14, 1, c(CROMO, 13))
    t.r(1, 19, 9, 9, c(LUCI, 2)), t.r(1, 19, 9, 2, c(LUCI, 5)), t.p(c(CIPRESSO, 9), (33, 20), (40, 12), (43, 13), (41, 22))


def vernice(t):
    t.r(12, 18, 18, 24, NERO), t.tubo(13, 20, 16, 21, CROMO, (5, 8, 12, 14, 11, 8, 6)), t.r(13, 26, 16, 9, c(LUCI, 3)), t.r(24, 26, 2, 9, c(LUCI, 5)), t.r(14, 17, 14, 3, c(CROMO, 9)), t.r(18, 11, 6, 6, c(PAGLIA, 9)), t.r(22, 11, 2, 6, c(PAGLIA, 13)), t.r(16, 13, 3, 2, NERO)
    r = np.random.default_rng(6)
    for ra, to, dy in ((LUCI, 4, -4), (CIPRESSO, 10, 2), (PAGLIA, 11, 8)):
        for _ in range(26):
            q = r.random()
            t.r(15 - 14 * q, 13 + dy * q + (r.random() - 0.5) * 9 * q, 2, 1, c(ra, to))


def ripara(t):
    t.l(8, 36, 30, 14, NERO, 9), t.l(8, 36, 30, 14, c(CROMO, 8), 7), t.l(7, 34, 29, 12, c(CROMO, 13), 2), t.o(32, 12, 9, NERO), t.o(32, 12, 8, c(CROMO, 9)), t.p(0, (31, 13), (36, 1), (46, 8), (40, 15)), t.o(8, 36, 6, NERO), t.o(8, 36, 5, c(CROMO, 9)), t.o(8, 36, 2, NERO)
    t.l(36, 38, 17, 19, NERO, 7), t.l(36, 38, 18, 20, c(LUCI, 3), 5), t.l(37, 36, 24, 23, c(LUCI, 5), 1), t.l(17, 19, 7, 9, c(CROMO, 11), 3), t.l(8, 8, 5, 5, c(CROMO, 14), 3)


def benzina(t):
    t.p(NERO, (7, 11), (28, 11), (37, 18), (37, 43), (7, 43)), t.p(c(LUCI, 3), (9, 13), (27, 13), (35, 19), (35, 41), (9, 41)), t.r(9, 13, 18, 2, c(LUCI, 5)), t.r(32, 19, 3, 22, c(LUCI, 1)), t.l(13, 18, 31, 38, c(LUCI, 1), 2), t.l(31, 21, 13, 38, c(LUCI, 1), 2), t.l(12, 18, 30, 38, c(LUCI, 5)), t.r(10, 6, 16, 3, NERO), t.r(11, 5, 14, 2, c(LUCI, 4)), t.r(10, 5, 3, 7, c(LUCI, 2)), t.r(23, 5, 3, 7, c(LUCI, 2)), t.l(29, 12, 40, 3, c(PAGLIA, 9), 4), t.l(29, 11, 40, 2, c(PAGLIA, 13)), t.r(16, 25, 12, 9, c(NEUTRO, 14)), t.r(18, 28, 8, 3, c(LUCI, 2))


ICONE = [aspirazione, testate, camme, scarico, radiatore, frizione, cambio, ponte, differenziale, gomme, freni, assetto, peso, vernice, ripara, benzina]


# ------------------------------------------------------------------------------------------------------------------------- ponte e logo

def ponte_testa():
    t = Tavola(300, 30)
    for x in (0, 236):
        t.r(x + 8, 0, 48, 7, c(ASFALTO, 3)), t.r(x + 8, 0, 48, 1, c(ASFALTO, 8)), t.r(x, 7, 64, 9, c(PAGLIA, 8)), t.r(x, 7, 64, 2, c(PAGLIA, 12)), t.r(x, 14, 64, 2, c(PAGLIA, 5))
        for i in range(4):
            t.r(x + 7 + i * 16, 10, 2, 2, c(PAGLIA, 4))
    t.r(20, 16, 260, 9, c(PAGLIA, 7)), t.r(20, 16, 260, 2, c(PAGLIA, 11)), t.r(20, 23, 260, 2, c(PAGLIA, 4))
    for i in range(14):
        t.p(NERO if i % 2 else c(PAGLIA, 10), (106 + i * 6, 18), (112 + i * 6, 18), (109 + i * 6, 23), (103 + i * 6, 23))
    t.r(128, 25, 44, 5, c(CROMO, 5)), t.r(128, 25, 44, 1, c(CROMO, 11))
    return contorno(np.pad(t.arr(), 1)), 151, 1


def pistone():
    t = Tavola(30, 180)
    t.tubo(0, 0, 30, 180, CROMO, (3, 5, 7, 9, 12, 15, 14, 11, 9, 8, 6, 5, 4, 6, 3))
    for y in range(0, 180, 22):
        t.r(0, y, 30, 1, c(CROMO, 4))
    return t.arr(), 15, 0


def logo():
    t = Tavola(176, 30)
    for i, col in enumerate((c(LUCI, 3), c(LUCI, 4), c(PAGLIA, 11))):
        t.p(col, (6 + i * 8, 25), (12 + i * 8, 25), (20 + i * 8, 2), (14 + i * 8, 2))
    t.testo("OCTANE", 32, -1, c(SISTEMA, 2), 2, False, 0.24)
    a = t.arr()
    a[14:18][a[14:18] == c(SISTEMA, 2)] = c(PAGLIA, 12)
    a[18:][a[18:] == c(SISTEMA, 2)] = c(PAGLIA, 10)
    return a, 0, 0


# ------------------------------------------------------------------------------------------------------------------------- i motori in sezione

K = 0.56                                        # pixel per millimetro
QL, QA, CX, CY = 452, 350, 226, 244             # la tavola di un motore e il centro dell'albero
GIRI = 48                                       # disegni per ciclo di 720 gradi
MOTORI = {
    # alesaggio, corsa, biella (tra i centri), blocco (dall'albero al piano della testa): mm. Colori: blocco, coperchi
    "ford_221": dict(B=77.8, S=95.3, L=177.8, D=268, laterali=True, blocco=(VERDE, 5), coperchio=(CROMO, 9)),
    "ford_289": dict(B=101.6, S=72.9, L=130.9, D=208, laterali=False, blocco=(MARE, 6), coperchio=(PAGLIA, 10)),
    "mopar_440": dict(B=109.7, S=95.3, L=171.9, D=272, laterali=False, blocco=(LUCI, 4), coperchio=(CROMO, 9)),
    "chevrolet_327": dict(B=101.6, S=82.6, L=144.8, D=229, laterali=False, blocco=(LUCI, 6), coperchio=(CROMO, 11)),
    "mopar_413": dict(B=106.4, S=95.3, L=171.9, D=272, laterali=False, blocco=(NEUTRO, 8), coperchio=(VETRO, 9)),
    # il sei in linea Chrysler: una fila sola, coricata di 30 gradi, con aspirazione e scarico dalla stessa parte, quella che guarda in su
    "slant_170": dict(B=86.4, S=79.4, L=145.0, D=229, laterali=False, blocco=(LUCI, 4), coperchio=(VETRO, 9), gradi=30),
}


def in_linea(m):
    return "gradi" in m


def bancate(m):
    return (-1,) if in_linea(m) else (-1, 1)


def sezione(m):
    return Sezione(QL, QA, radians(m.get("gradi", 45)))


class Sezione(Tavola):
    """Coordinate di bancata: u lungo il cilindro dall'albero in su, v di traverso, positivo verso la valle. In millimetri."""

    def __init__(self, w, h, corica=pi / 4):
        super().__init__(w, h)
        self.corica = corica          # quanto la bancata si scosta dalla verticale

    def b(self, s, u, v):
        if self.corica == pi / 4:
            q = sqrt(0.5) * K
            return CX + q * s * (u - v), CY - q * (u + v)
        a, b = K * sin(self.corica), K * cos(self.corica)
        return CX + s * (a * u - b * v), CY - (b * u + a * v)

    def bp(self, s, col, *punti):
        self.p(col, *[self.b(s, u, v) for u, v in punti])

    def bl(self, s, u0, v0, u1, v1, col, w=1):
        self.l(*self.b(s, u0, v0), *self.b(s, u1, v1), col, w)

    def fascia(self, s, u0, u1, v0, v1, rampa, toni):
        """Un cilindro lungo la bancata: toni di traverso, in ordine di schermo da sinistra a destra."""
        n = len(toni)
        for i in range(n):
            a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n
            self.bp(s, c(rampa, toni[i] if s > 0 else toni[n - 1 - i]), (u0, a), (u1, a), (u1, b), (u0, b))


def alzata(fi, apre, dura):
    q = ((fi - apre) % 720) / dura
    return sin(pi * q) ** 2 if q < 1 else 0.0


def fermo(m):
    """Blocco, teste, coppa: quello che non si muove."""
    t = sezione(m)
    B, S, D = m["B"], m["S"], m["D"]
    ra, to = m["blocco"]
    pieno, luce, ombra = c(ra, to), c(ra, to + 3), c(ra, max(0, to - 2))
    taglio = c(CROMO, 9)
    acqua = c(CIPRESSO, 8)
    R = B / 2
    # coppa dell'olio
    base = CY + 44 * K
    larga = (S * 0.5 + 62) * K
    t.p(ombra, (CX - larga - 8, base), (CX + larga + 8, base), (CX + larga - 2, base + 96 * K), (CX - larga + 2, base + 96 * K)), t.p(c(ASFALTO, 1), (CX - larga, base), (CX + larga, base), (CX + larga - 8, base + 90 * K), (CX - larga + 8, base + 90 * K))
    t.r(CX - larga + 7, base + 58 * K, 2 * larga - 14, 31 * K, c(PAGLIA, 6)), t.r(CX - larga + 6, base + 58 * K, 2 * larga - 12, 2, c(PAGLIA, 10)), t.r(CX - 5, base + 92 * K, 10, 6, c(CROMO, 11)), t.r(CX - larga - 12, base - 3, 2 * larga + 24, 5, luce)
    # basamento
    if in_linea(m):
        t.p(pieno, (CX - larga - 10, base), (CX + larga + 10, base), (CX + larga + 6, CY - 34 * K), (CX + larga * 0.4, CY - 86 * K), (CX - larga * 0.8, CY - 96 * K), (CX - larga - 10, CY - 34 * K))
    else:
        t.p(pieno, (CX - larga - 10, base), (CX + larga + 10, base), (CX + larga + 12, CY - 30 * K), (CX, CY - 1.30 * D * K), (CX - larga - 12, CY - 30 * K))
    for s in bancate(m):
        t.bp(s, pieno, (30, -R - 26), (D, -R - 26), (D, R + 26), (40, R + 34)), t.bl(s, 34, -R - 26, D, -R - 26, luce if s > 0 else ombra, 2)
        for v0, v1 in ((-R - 20, -R - 7), (R + 7, R + 20)):          # le camicie d'acqua
            t.bp(s, acqua, (D * 0.52, v0), (D - 9, v0), (D - 9, v1), (D * 0.52, v1)), t.bl(s, D * 0.55, (v0 + v1) / 2, D - 14, (v0 + v1) / 2, c(CIPRESSO, 11))
    t.o(CX, CY, (S * 0.5 + 56) * K, c(ASFALTO, 1)), t.p(c(ASFALTO, 1), (CX - larga, base + 1), (CX + larga, base + 1), (CX + larga * 0.92, CY), (CX - larga * 0.92, CY))
    for s in bancate(m):
        t.bp(s, taglio, (D * 0.42, -R - 3), (D, -R - 3), (D, R + 3), (D * 0.42, R + 3)), t.bp(s, c(ASFALTO, 1), (0, -R), (D, -R), (D, R), (0, R))
    camma = t.b(-1, D * 0.40, B / 2 + 44) if in_linea(m) else (CX, CY - 0.62 * D * K * (0.72 if not m["laterali"] else 0.78))
    if in_linea(m):          # l'albero a camme sta di fianco: il blocco si allarga per fargli posto
        t.bp(-1, pieno, (D * 0.10, B / 2 + 20), (D * 0.98, B / 2 + 20), (D * 0.80, B / 2 + 62), (D * 0.52, B / 2 + 84), (D * 0.22, B / 2 + 84))
    t.o(*camma, 25 * K, c(ASFALTO, 1)), t.anello(*camma, 25 * K, taglio)
    for s in bancate(m):
        testa(t, s, m)
    ghisa(t, m)
    collettore(t, m)
    for s in (-1, 1):          # i bulloni delle teste e della coppa
        for v in () if s not in bancate(m) else (-R - 13, R + 13):
            if not m["laterali"] and v > 0:
                continue
            x, y = t.b(s, D * 0.44, v)
            t.o(x, y, 3, c(CROMO, 4)), t.r(x - 1, y - 1, 2, 2, c(CROMO, 13))
        for q in (0.72, 0.97):
            t.r(CX + s * larga * q - 3, base - 7, 6, 4, c(CROMO, 8)), t.r(CX + s * larga * q - 3, base - 7, 6, 1, c(CROMO, 13))
    return contorno(t.arr()), camma


def ghisa(t, m):
    """La grana della fusione e uno spigolo chiaro dove il metallo dipinto prende la luce."""
    ra, to = m["blocco"]
    q = t.arr()
    n = np.random.default_rng(3).random(q.shape)
    dipinto = (q == c(ra, to))
    yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]]
    q[dipinto & (yy > CY - 60) & ((xx + yy) % 2 == 0)] = c(ra, to - 1)
    q[dipinto & (yy > CY + 4)] = c(ra, to - 1)
    q[dipinto & (n > 0.965)] = c(ra, to + 1)
    q[dipinto & (n < 0.03)] = c(ra, max(0, to - 2))
    s = np.pad(dipinto, 1)
    su = dipinto & ~s[:-2, 1:-1]
    destra = dipinto & ~s[1:-1, 2:]
    q[su | destra] = c(ra, to + 3)
    t.metti(q)


def testa(t, s, m):
    B, D = m["B"], m["D"]
    R = B / 2
    ra, to = m["blocco"]
    pieno, luce, ombra = c(ra, to), c(ra, to + 3), c(ra, max(0, to - 2))
    if m["laterali"]:          # testa piatta: solo la camera di scoppio, sopra il cilindro e di fianco sopra la valvola
        t.bp(s, c(CROMO, 8), (D, -R - 24), (D + 44, -R - 24), (D + 44, R + 62), (D, R + 62)), t.bl(s, D + 44, -R - 24, D + 44, R + 62, c(CROMO, 14), 2), t.bp(s, c(CIPRESSO, 8), (D + 22, -R - 14), (D + 36, -R - 14), (D + 36, R + 52), (D + 22, R + 52))
        t.bp(s, c(ASFALTO, 1), (D, -R * 0.4), (D + 12, -R * 0.2), (D + 15, R + 44), (D, R + 48)), t.bl(s, D + 1, -R - 24, D + 1, R + 62, c(TERRA, 8), 2)
        for v in (-R - 12, R + 50):
            t.bl(s, D + 44, v, D + 56, v, c(CROMO, 12), 4)
        t.bl(s, D + 14, -4, D + 58, -4, c(NEUTRO, 13), 5), t.bl(s, D + 44, -4, D + 54, -4, c(CROMO, 7), 7)
        t.bp(s, c(ASFALTO, 1), (D - 14, R + 10), (D, R + 8), (D, R + 46), (D - 14, R + 46), (D - 60, R + 66), (D - 60, R + 40)), t.bp(s, c(ASFALTO, 1), (D - 26, R + 22), (D - 26, R + 88), (D - 46, R + 88), (D - 48, R + 30))          # la valvola nel blocco, con il condotto verso la valle
        return
    t.bp(s, pieno, (D, -R - 26), (D + 88, -R - 20), (D + 92, R + 30), (D, R + 34)), t.bl(s, D + 1, -R - 26, D + 1, R + 34, c(TERRA, 8), 2), t.bl(s, D + 2, -R - 26, D + 88, -R - 20, luce if s > 0 else ombra, 2)
    t.bp(s, c(CIPRESSO, 8), (D + 12, -R - 14), (D + 30, -R - 14), (D + 26, -R + 2), (D + 14, -R + 2)), t.bp(s, c(CIPRESSO, 8), (D + 14, R + 6), (D + 24, R + 6), (D + 22, R + 24), (D + 14, R + 24))
    t.bp(s, c(ASFALTO, 1), (D, -R), (D + 20, -R * 0.55), (D + 24, R * 0.62), (D, R))          # la camera a cuneo
    if in_linea(m):          # i due condotti escono dalla stessa parte: sopra l'aria, sotto i gas
        t.bp(s, c(TERRA, 1), (D + 18, -R * 0.1), (D + 20, R * 0.62), (D + 10, R + 36), (D + 32, R + 36), (D + 38, R * 0.6), (D + 34, 0))
        t.bp(s, c(ASFALTO, 1), (D + 26, -R * 0.1), (D + 36, R * 0.62), (D + 44, R + 36), (D + 70, R + 36), (D + 60, R * 0.6), (D + 48, 0))
    else:
        t.bp(s, c(ASFALTO, 1), (D + 18, -R * 0.1), (D + 22, R * 0.62), (D + 40, R + 36), (D + 68, R + 36), (D + 58, R * 0.6), (D + 46, 0))          # il condotto di aspirazione, dalla valle
    if not in_linea(m):
        t.bp(s, c(TERRA, 1), (D + 20, -R * 0.55), (D + 18, -R * 0.05), (D + 44, -R * 0.2), (D + 56, -R - 25), (D + 36, -R - 25), (D + 30, -R * 0.7))          # quello di scarico, verso fuori
    t.bl(s, D + 13, -R * 0.62, D + 34, -R - 20, c(NEUTRO, 13), 4), t.bl(s, D + 28, -R - 10, D + 36, -R - 26, c(CROMO, 8), 6)          # la candela
    rc, tc = m["coperchio"]
    t.bp(s, c(rc, tc), (D + 90, -24), (D + 142, -12), (D + 156, 14), (D + 156, 66), (D + 142, 88), (D + 90, 94)), t.bp(s, c(ASFALTO, 1), (D + 90, -16), (D + 137, -6), (D + 149, 17), (D + 149, 62), (D + 137, 81), (D + 90, 86))
    t.bl(s, D + 157, 14, D + 157, 66, c(rc, min(15, tc + 4)), 2), t.bl(s, D + 90, -28, D + 90, 98, c(CROMO, 11), 2)


def collettore(t, m):
    """I condotti fra le teste e la flangia del carburatore: sopra ci va la presa d'aria scelta."""
    D, R = m["D"], m["B"] / 2
    xf, yf = flangia_aria(m)
    if in_linea(m):
        # sei condotti lunghi che si allargano sopra il collettore di scarico: qui se ne vede uno, tagliato, e quelli dietro
        x0, y0 = t.b(-1, D + 57, R + 36)
        for tinta, w in ((c(CROMO, 5), 21), (c(CROMO, 9), 17), (c(MARE, 4), 10)):
            for (xa, ya), (xb, yb) in zip(((x0, y0), (x0 + 34, y0 + 5), (xf - 30, yf + 21), (xf - 6, yf + 13)), ((x0 + 34, y0 + 5), (xf - 30, yf + 21), (xf - 6, yf + 13), (xf, yf + 4))):
                t.l(xa, ya, xb, yb, tinta, w), t.o(xb, yb, w / 2, tinta)
        xs, ys = flangia(m, 1)
        xa, ya = t.b(-1, D + 21, R + 36)
        for tinta, w in ((c(TERRA, 3), 19), (c(TERRA, 6), 15), (c(TERRA, 1), 8)):
            t.l(xa, ya, xa + 24, ya + 7, tinta, w), t.o(xa + 24, ya + 7, w / 2, tinta), t.l(xa + 24, ya + 7, xs, ys, tinta, w)
        t.r(xf - 30, yf, 60, 6, c(CROMO, 6)), t.r(xf - 30, yf, 60, 2, c(CROMO, 13))
        return
    if m["laterali"]:
        for s in (-1, 1):
            x, y = t.b(s, D - 36, R + 90)
            t.p(c(CROMO, 7), (x - s * 2, y - 12), (x - s * 2, y + 9), (CX, yf + 34), (CX, yf + 4), (CX + s * 24, yf + 4)), t.p(c(MARE, 4), (x, y - 6), (x, y + 4), (CX, yf + 26), (CX, yf + 4), (CX + s * 15, yf + 6))
    else:
        for s in (-1, 1):
            x0, y0 = t.b(s, D + 38, R + 34)
            x1, y1 = t.b(s, D + 70, R + 34)
            t.p(c(CROMO, 8), (x0, y0 + 5), (x1, y1 - 5), (CX + s * 34, yf + 4), (CX, yf + 4), (CX, yf + 44)), t.p(c(MARE, 4), (x0, y0), (x1, y1), (CX + s * 25, yf + 6), (CX + s * 3, yf + 6), (CX + s * 3, yf + 30)), t.l(x1, y1 - 5, CX + s * 34, yf + 4, c(CROMO, 14))
    t.r(xf - 36, yf, 72, 6, c(CROMO, 6)), t.r(xf - 36, yf, 72, 2, c(CROMO, 13))


def flangia_aria(m):
    """Dove si appoggia il carburatore."""
    return (CX + 92, CY - 158) if in_linea(m) else (CX, presa(m))


def presa(m):
    """La quota della flangia del carburatore, nei motori a V."""
    return round(CY - (1.42 * m["D"] + (70 if not m["laterali"] else 20)) * sqrt(0.5) * K - 10)


def moto(m, i, camma):
    """Le parti in moto al disegno i: albero, bielle, pistoni, gas, valvole."""
    t = sezione(m)
    corica = t.corica
    B, S, L, D = m["B"], m["S"], m["L"], m["D"]
    R, r = B / 2, S / 2
    fi0 = 720 * i / GIRI
    teta = radians(315 + fi0) if corica == pi / 4 else radians(fi0) - corica
    px, py = CX + K * r * sin(teta), CY - K * r * cos(teta)
    # il contrappeso
    a = teta + pi
    punti = [(CX + K * q * sin(a + d), CY - K * q * cos(a + d)) for q, d in [(r + 34, x) for x in np.linspace(-1.02, 1.02, 15)] + [(24, 1.9), (24, -1.9)]]
    t.p(c(CROMO, 5), *punti)
    for d in np.linspace(-1.0, 0.98, 16):
        t.l(*[(CX + K * (r + 33) * sin(a + d)), (CY - K * (r + 33) * cos(a + d))], CX + K * (r + 33) * sin(a + d + 0.12), CY - K * (r + 33) * cos(a + d + 0.12), c(CROMO, 11 if cos(a + d) > 0 else 7), 2)
    t.p(c(CROMO, 7), *[(x + K * 21 * sin(teta + e), y - K * 21 * cos(teta + e)) for x, y, e in ((CX, CY, -pi / 2), (px, py, -pi / 2), (px, py, 0), (px, py, pi / 2), (CX, CY, pi / 2))])
    t.o(CX, CY, 33 * K, c(CROMO, 4)), t.o(CX, CY, 30 * K, c(CROMO, 10)), t.o(CX, CY, 9 * K, c(ASFALTO, 2))
    for s in reversed(bancate(m)):
        fi = (fi0 - (90 if s > 0 else 0)) % 720          # la bancata di sinistra di chi guarda precede l'altra di 90 gradi, come nell'ordine di accensione
        d = teta - s * corica
        u = r * cos(d) + sqrt(L * L - (r * sin(d)) ** 2)          # lo spinotto
        cielo_, corto = u + 0.34 * B + 6, 0.36 * B
        # i gas fra il cielo del pistone e la testa
        cima = D + (10 if m["laterali"] else 16)
        if fi < 180:
            q = fi / 180
            gas = [c(PAGLIA, 15), c(PAGLIA, 13), c(PAGLIA, 11), c(TERRA, 11), c(TERRA, 9), c(TERRA, 7), c(TERRA, 6)][min(6, int(q * 7))]
            altro = [c(NEUTRO, 15), c(PAGLIA, 15), c(TERRA, 10), c(TERRA, 9), c(TERRA, 7), c(TERRA, 6), c(TERRA, 5)][min(6, int(q * 7))]
        elif fi < 360:
            gas, altro = c(CROMO, 5), c(TERRA, 6)
        elif fi < 540:
            gas, altro = c(MARE, 8), c(MARE, 11)
        else:
            q = (fi - 540) / 180
            gas, altro = c(MARE, 8 + 3 * q), c(CIELO, 7 + 4 * q) if q > 0.5 else c(MARE, 11)
        t.bp(s, gas, (cielo_, -R + 1), (D, -R + 1), (cima, -R * 0.5), (cima, R * 0.55), (D, R - 1), (cielo_, R - 1))
        if m["laterali"]:
            t.bp(s, gas, (D + 1, 0), (D + 11, 0), (D + 13, R + 42), (D + 1, R + 45))
        g = np.random.default_rng(i * 2 + (s > 0))
        for _ in range(int(3 + (D - cielo_) * 0.22)):
            uu, vv = cielo_ + g.random() * (D - cielo_ + 6), (g.random() - 0.5) * (B - 10)
            x, y = t.b(s, uu, vv)
            t.r(x, y, 3 if fi < 180 else 2, 2 if fi < 180 else 1, altro)
        if fi < 30 or fi > 705:          # la scintilla
            x, y = t.b(s, D + (12 if not m["laterali"] else 8), -R * 0.55 if not m["laterali"] else -4)
            for k in range(8):
                t.l(x, y, x + 9 * cos(k * pi / 4), y + 9 * sin(k * pi / 4), c(NEUTRO, 15))
        # biella
        sx, sy = t.b(s, u, 0)
        an = atan2(py - sy, px - sx)
        n = (-sin(an), cos(an))
        for w, col in ((9 * K, c(CROMO, 4)), (7 * K, c(CROMO, 8)), (3 * K, c(CROMO, 5))):
            t.p(col, (sx + n[0] * w, sy + n[1] * w), (px + n[0] * w * 1.5, py + n[1] * w * 1.5), (px - n[0] * w * 1.5, py - n[1] * w * 1.5), (sx - n[0] * w, sy - n[1] * w))
        t.l(sx + n[0] * 7 * K, sy + n[1] * 7 * K, px + n[0] * 10 * K, py + n[1] * 10 * K, c(CROMO, 13))
        # pistone
        t.fascia(s, u - corto, cielo_, -R + 1.5, R - 1.5, CROMO, (6, 8, 10, 13, 14, 12, 10, 9, 8, 7, 6, 5)), t.bp(s, c(CROMO, 5), (u - corto, -R * 0.52), (u - 6, -R * 0.40), (u - 6, R * 0.40), (u - corto, R * 0.52))
        for k in range(3):
            t.bl(s, cielo_ - 6 - k * 8, -R + 2, cielo_ - 6 - k * 8, R - 2, c(ASFALTO, 1), 2)
        t.bl(s, cielo_, -R + 2, cielo_, R - 2, c(CROMO, 14)), t.o(sx, sy, 12 * K, c(CROMO, 4)), t.o(sx, sy, 10 * K, c(CROMO, 13)), t.o(sx, sy, 5 * K, c(CROMO, 6))
        valvole(t, s, m, fi, camma)
    t.o(px, py, 27 * K, c(CROMO, 4)), t.o(px, py, 24 * K, c(CROMO, 9)), t.o(px, py, 15 * K, c(CROMO, 13)), t.o(px, py, 5 * K, c(CROMO, 5))
    # l'albero a camme, a metà velocità
    ca = teta / 2
    t.o(*camma, 13 * K, c(CROMO, 10))
    for e in (0.0, pi * 0.55, pi, pi * 1.55):
        t.o(camma[0] + 8 * K * sin(ca + e), camma[1] - 8 * K * cos(ca + e), 9 * K, c(CROMO, 8 + int(e) % 3 * 2))
    t.o(*camma, 5 * K, c(CROMO, 14))
    a = t.arr()
    ys, xs = np.nonzero(a)
    x, y = xs.min(), ys.min()
    return a[y : ys.max() + 1, x : xs.max() + 1], int(-x), int(-y)


def valvole(t, s, m, fi, camma):
    B, D = m["B"], m["D"]
    R = B / 2
    asp, sca = alzata(fi, 345, 250), alzata(fi, 128, 250)
    al, scarica = max(asp, sca) * 11, sca > asp
    ferro = c(TERRA, 9) if scarica else c(CROMO, 12)
    if m["laterali"]:
        v, u = R + 27, D + al
        t.bl(s, u - 8, v, D - 92, v + 6, c(CROMO, 9), 3), t.bp(s, ferro, (u - 1, v - 17), (u + 3, v - 17), (u + 3, v + 17), (u - 1, v + 17), (u - 10, v + 4), (u - 10, v - 4))
        base = D - 96 + al
        for k in range(6):
            q = base + (D - 52 - base) * k / 5
            t.bl(s, q, v - 10, q + 4, v + 14, c(PAGLIA, 9 if k % 2 else 12), 2)
        t.bp(s, c(CROMO, 7), (base - 22, v - 8), (base, v - 8), (base, v + 13), (base - 22, v + 13)), t.bl(s, base, v - 9, base, v + 14, c(CROMO, 13), 2)
        return
    # la valvola è inclinata verso la valle: la testa sul cilindro, la coda sotto il bilanciere
    u0, v0, inc = D + 19 - al, R * 0.05, 0.36
    pt = lambda q, e=0: (u0 + q * cos(inc) - e * sin(inc), v0 + q * sin(inc) + e * cos(inc))
    t.bp(s, ferro, pt(-2, -20), pt(1, -20), pt(10, -4), pt(10, 4), pt(1, 20), pt(-2, 20)), t.bl(s, *pt(8), *pt(98), c(CROMO, 11), 3)
    sotto, sopra = 52 + al, 92
    for k in range(7):
        q = sotto + (sopra - sotto) * k / 6
        t.bl(s, *pt(q, -13), *pt(q + 3, 13), c(PAGLIA, 9 if k % 2 else 12), 2)
    t.bl(s, *pt(94, -12), *pt(94, 12), c(CROMO, 13), 3)
    coda, perno = pt(100), (D + 124, 58)
    asta = (D + 104 + al * 0.8, 84)
    t.bp(s, c(CROMO, 10), (coda[0] + 2, coda[1] - 6), (perno[0] + 9, perno[1]), (asta[0] + 7, asta[1] + 5), (asta[0] - 1, asta[1] + 5), (perno[0] - 8, perno[1]), (coda[0] - 2, coda[1] + 4))
    x, y = t.b(s, *perno)
    t.o(x, y, 4, c(CROMO, 5)), t.o(x, y, 2, c(CROMO, 14))
    ax, ay = t.b(s, *asta)
    bx, by = camma[0] + (0 if in_linea(m) else s * 16 * K), camma[1] - 20 * K - al * K * 0.7
    t.l(ax, ay, bx, by, c(CROMO, 5), 4), t.l(ax, ay, bx, by, c(CROMO, 13), 2), t.l(bx, by, bx - s * 3, by + 11, c(CROMO, 7), 7), t.l(bx, by, bx - s * 1, by + 4, c(CROMO, 12), 7)


# --- quello che si monta: tre prese d'aria e tre scarichi. L'ancora è la flangia

def presa_aria(quale):
    t = Tavola(210, 120)
    x, y = 105, 119
    def corpo(X, w=44, h=26):
        t.r(X - w / 2, y - h, w, h, c(PAGLIA, 7)), t.r(X - w / 2, y - h, w, 2, c(PAGLIA, 12)), t.r(X - w / 2 + 5, y - h + 6, w / 2 - 8, h - 9, c(PAGLIA, 9)), t.r(X + 3, y - h + 6, w / 2 - 8, h - 9, c(PAGLIA, 9)), t.r(X + w / 2 - 3, y - h, 3, h, c(PAGLIA, 10)), t.r(X - w / 2 - 6, y - 12, 7, 3, c(CROMO, 11)), t.r(X - 7, y - h - 4, 14, 4, c(CROMO, 7))
    if quale == 0:          # un carburatore e il filtro a padella
        corpo(x), t.tubo(x - 58, y - 46, 116, 17, CROMO, (14, 12, 10, 8, 7, 5, 4), True), t.r(x - 62, y - 48, 124, 3, c(CROMO, 13)), t.r(x - 62, y - 30, 124, 2, c(CROMO, 5)), t.r(x - 5, y - 53, 10, 5, c(CROMO, 12))
        for i in range(24):
            t.r(x - 54 + i * 4.6, y - 43, 2, 11, c(TERRA, 6))
    elif quale == 1:          # due carburatori con i cornetti
        for X in (x - 33, x + 33):
            corpo(X, 42, 24)
            for d in (-10, 10):
                t.p(c(CROMO, 9), (X + d - 10, y - 52), (X + d + 10, y - 52), (X + d + 6, y - 44), (X + d + 6, y - 26), (X + d - 6, y - 26), (X + d - 6, y - 44)), t.r(X + d + 2, y - 48, 2, 22, c(CROMO, 14)), t.o(X + d, y - 53, 10, c(CROMO, 12), 3), t.o(X + d, y - 53, 7, c(ASFALTO, 1), 2)
        t.r(x - 56, y - 4, 112, 4, c(CROMO, 8)), t.r(x - 56, y - 4, 112, 1, c(CROMO, 14)), t.r(x - 12, y - 18, 24, 2, c(CROMO, 12))
    elif quale == 3:          # l'iniezione Rochester: il cassone alettato, il corpo farfallato davanti, il distributore di benzina di lato
        t.r(x - 50, y - 12, 100, 12, c(CROMO, 7)), t.r(x - 50, y - 12, 100, 2, c(CROMO, 14))
        for k in range(4):          # i condotti che entrano nelle teste
            t.p(c(CROMO, 9), (x - 44 + k * 24, y - 30), (x - 30 + k * 24, y - 30), (x - 32 + k * 24, y - 10), (x - 42 + k * 24, y - 10)), t.r(x - 42 + k * 24, y - 30, 3, 20, c(CROMO, 14))
        t.p(NERO, (x - 58, y - 28), (x + 58, y - 28), (x + 52, y - 60), (x - 52, y - 60)), t.p(c(CROMO, 10), (x - 57, y - 29), (x + 57, y - 29), (x + 51, y - 59), (x - 51, y - 59))
        t.r(x - 51, y - 59, 102, 3, c(CROMO, 15)), t.r(x - 56, y - 32, 112, 3, c(CROMO, 5))
        for k in range(12):
            t.r(x - 46 + k * 8, y - 55, 3, 21, c(CROMO, 14)), t.r(x - 43 + k * 8, y - 55, 2, 21, c(CROMO, 4))
        t.o(x, y - 44, 13, NERO), t.o(x, y - 44, 11.5, c(CROMO, 6)), t.o(x, y - 44, 9, c(ASFALTO, 1)), t.l(x - 7, y - 47, x + 7, y - 41, c(PAGLIA, 12), 2)
        t.r(x + 58, y - 46, 22, 30, NERO), t.r(x + 59, y - 45, 20, 28, c(CROMO, 8)), t.r(x + 59, y - 45, 20, 2, c(CROMO, 14)), t.o(x + 69, y - 31, 6, c(CROMO, 12)), t.o(x + 69, y - 31, 3, c(CROMO, 5))
        t.l(x + 60, y - 20, x + 40, y - 14, c(PAGLIA, 10), 2), t.l(x + 62, y - 48, x + 50, y - 56, c(PAGLIA, 10), 2)
    else:          # il compressore: carcassa alettata, puleggia, cinghia, due carburatori sopra
        t.r(x - 50, y - 52, 100, 52, NERO), t.tubo(x - 49, y - 51, 98, 50, CROMO, (12, 14, 11, 10, 9, 8, 8, 7, 6, 5, 4), True)
        for i in range(9):
            t.r(x - 45 + i * 10.6, y - 48, 3, 44, c(CROMO, 5)), t.r(x - 42 + i * 10.6, y - 48, 1, 44, c(CROMO, 13))
        t.o(x, y - 25, 24, NERO), t.o(x, y - 25, 22, c(CROMO, 8))
        for i in range(24):
            a = i * pi / 12
            t.l(x + 18 * cos(a), y - 25 + 18 * sin(a), x + 22 * cos(a), y - 25 + 22 * sin(a), c(CROMO, 13 if i % 2 else 4))
        t.o(x, y - 25, 12, c(CROMO, 5)), t.o(x, y - 25, 6, c(CROMO, 13)), t.o(x, y - 25, 2.5, NERO)
        for X in (x - 24, x + 24):
            t.r(X - 18, y - 70, 36, 18, c(PAGLIA, 7)), t.r(X - 18, y - 70, 36, 2, c(PAGLIA, 12)), t.r(X - 12, y - 66, 10, 11, c(PAGLIA, 9)), t.r(X + 3, y - 66, 10, 11, c(PAGLIA, 9))
        t.p(c(LUCI, 2), (x - 50, y - 71), (x + 50, y - 71), (x + 44, y - 86), (x - 44, y - 86)), t.p(c(LUCI, 4), (x - 44, y - 86), (x + 44, y - 86), (x + 45, y - 83), (x - 45, y - 83)), t.r(x - 38, y - 81, 76, 8, c(ASFALTO, 1))
        for i in range(3):
            t.p(c(CROMO, 9), (x - 34 + i * 26, y - 80), (x - 14 + i * 26, y - 80), (x - 16 + i * 26, y - 76), (x - 32 + i * 26, y - 76))
    return contorno(np.pad(t.arr(), 1)), x + 1, y + 2


def scarichi(quale, s):
    """s = 1: la bancata a destra di chi guarda. L'ancora è l'uscita dalla testa."""
    t = Tavola(120, 150)
    x, y = 12, 20
    def tubo(punti, largo, rampa, toni):
        # il tubo è una fila fitta di dischi: ogni tono è un disco più piccolo, spostato verso la luce
        fitti = []
        for (xa, ya), (xb, yb) in zip(punti, punti[1:]):
            passi = max(2, int(max(abs(xb - xa), abs(yb - ya))))
            fitti += [(xa + (xb - xa) * i / passi, ya + (yb - ya) * i / passi) for i in range(passi)]
        for q, tono in zip((1.0, 0.80, 0.58, 0.34, 0.14), toni):
            for X, Y in fitti:
                t.o(X + largo * (1 - q) * 0.20 * s, Y - largo * (1 - q) * 0.10, largo * q / 2, c(rampa, tono))
    if quale == 0:
        tubo([(x, y), (x + 14, y + 8), (x + 20, y + 30), (x + 17, y + 70), (x + 14, y + 118)], 17, TERRA, (2, 3, 5, 6, 8)), t.r(x + 8, y + 60, 18, 5, c(TERRA, 7)), t.r(x + 8, y + 60, 18, 1, c(TERRA, 10))
    elif quale == 1:
        tubo([(x, y), (x + 16, y + 6), (x + 24, y + 26), (x + 22, y + 70), (x + 18, y + 126)], 20, CROMO, (4, 6, 9, 12, 14)), t.r(x + 11, y + 52, 24, 6, c(CROMO, 7)), t.r(x + 11, y + 52, 24, 1, c(CROMO, 14))
    else:          # quattro tubi che scendono e si riuniscono
        for k in range(4):
            tubo([(x, y - 2 + k), (x + 20 + k * 8, y - 8 + k * 7), (x + 42 + k * 6, y + 14 + k * 9), (x + 44 + k * 3, y + 60 + k * 4), (x + 38, y + 104)], 10, CROMO, (3, 6, 9, 12, 15))
            for q in range(5):
                t.r(x + 4 + q * 3, y - 5 + k * 2 + q % 2, 2, 4, c(TERRA, 9 - q))
        t.p(c(CROMO, 7), (x + 26, y + 98), (x + 54, y + 98), (x + 47, y + 128), (x + 33, y + 128)), t.p(c(CROMO, 12), (x + 38, y + 98), (x + 44, y + 98), (x + 41, y + 128), (x + 37, y + 128))
    t.r(x - 6, y - 11, 7, 22, c(CROMO, 6)), t.r(x - 6, y - 11, 7, 2, c(CROMO, 13))
    a = contorno(np.pad(t.arr(), 1))
    return (a, x + 1, y + 1) if s > 0 else (a[:, ::-1], a.shape[1] - 1 - (x + 1), y + 1)


def flangia(m, s):
    """Dove si attacca lo scarico sulla testa: fuori dalla bancata s, in pixel della tavola."""
    t = Sezione(8, 8, radians(m.get("gradi", 45)))
    if in_linea(m):
        x, y = t.b(-1, m["D"] + 21, m["B"] / 2 + 36)
        return x + 62, y + 16
    return t.b(s, m["D"] + 46, -m["B"] / 2 - 26) if not m["laterali"] else t.b(s, m["D"] - 60, -m["B"] / 2 - 28)


def un_motore(nome):
    m = MOTORI[nome]
    base, camma = fermo(m)
    return nome, base, [moto(m, i, camma) for i in range(GIRI)]


# ------------------------------------------------------------------------------------------------------------------------- uscita

def stringi(a, ax, ay):
    ys, xs = np.nonzero(a)
    x, y = xs.min(), ys.min()
    return a[y : ys.max() + 1, x : xs.max() + 1], int(ax - x), int(ay - y)


def scrivi(dove, nome, pezzi):
    from fogli import impagina, salva
    foglio, posti = impagina([a for _, a, _, _ in pezzi])
    assert not np.isin(foglio // 16, (12, 13, 14)).any(), f"{nome}: usa una rampa VERNICE"
    larga = max(x + a.shape[1] for (_, a, _, _), (x, _) in zip(pezzi, posti))
    salva(foglio[:, :larga], PAL, dove / f"{nome}.png")
    righe = ["# nome misura(1 = a grandezza naturale)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    righe += [f"{n} 1 {x} {y} {a.shape[1]} {a.shape[0]} {ax} {ay}" for (n, a, ax, ay), (x, y) in zip(pezzi, posti)]
    (dove / f"{nome}.fgl").write_text("\n".join(righe) + "\n")
    print(nome, len(pezzi), "disegni,", (dove / f"{nome}.png").stat().st_size // 1024, "KB")


def main():
    from concurrent.futures import ProcessPoolExecutor
    prova = sys.argv[1:2] == ["--prova"]
    dove = Path(sys.argv[2]) if prova else USCITA
    dove.mkdir(parents=True, exist_ok=True)
    pezzi = []
    for f in ICONE:
        t = Tavola(48, 48)
        i = Tavola(46, 46)
        f(i)
        t.posa(i.arr(), 2, 2)
        pezzi.append((f"icona_{f.__name__}", *stringi(contorno(t.arr()), 24, 24)))
    for n, f in (("ponte_testa", ponte_testa), ("pistone", pistone), ("logo", logo)):
        pezzi.append((n, *f()))
    for k in range(4):
        pezzi.append((f"presa_{k}", *stringi(*presa_aria(k))))
    for k in range(3):
        pezzi += [(f"scarico_{k}_{'d' if s > 0 else 's'}", *stringi(*scarichi(k, s))) for s in (-1, 1)]
    scrivi(dove, "cose", pezzi)
    with ProcessPoolExecutor(3) as ex:
        for nome, base, giro in ex.map(un_motore, MOTORI):
            m = MOTORI[nome]
            a, ax, ay = stringi(base, 0, 0)
            lati = [("d", 1)] if in_linea(m) else [("s", -1), ("d", 1)]
            punti = [("presa", *flangia_aria(m))] + [(f"scarico_{n}", *flangia(m, s)) for n, s in lati]
            scrivi(dove, f"motore_{nome}", [("fermo", a, ax, ay)] + [(f"moto_{i}", *q) for i, q in enumerate(giro)] + [(f"punto_{n}", np.full((1, 1), 2, np.uint8), round(-x), round(-y)) for n, x, y in punti])
            if prova:
                t = Tavola(QL, 420, c(SISTEMA, 14))
                cose = {n: (a, ax, ay) for n, a, ax, ay in pezzi}
                k = list(MOTORI).index(nome) % 3
                for n, X, Y in [(n, *flangia(m, s)) for n, s in lati]:
                    q, ax, ay = cose[f"scarico_{k}_{n}"]
                    t.posa(q, X - ax, Y - ay + 40)
                t.posa(base, 0, 40), t.posa(giro[4 + 9 * k][0], -giro[4 + 9 * k][1], -giro[4 + 9 * k][2] + 40)
                xf, yf = flangia_aria(m)
                q, ax, ay = cose["presa_3" if nome == "chevrolet_327" else f"presa_{k}"]
                t.posa(q, round(xf - ax), round(yf - ay) + 40)
                Image.fromarray(PAL[t.arr()]).save(dove / f"vista_{nome}.png")
    if prova:
        t = Tavola(16 * 52, 56, c(SISTEMA, 14))
        for i, (n, a, ax, ay) in enumerate(pezzi[:16]):
            t.posa(a, 26 + i * 52 - ax, 28 - ay)
        Image.fromarray(PAL[t.arr()]).resize((16 * 104, 112), 0).save(dove / "icone.png")


if __name__ == "__main__":
    main()
