#!/usr/bin/env python3
"""Gli sprite dell'officina che si muovono o cambiano: icone dei pezzi, ponte sollevatore, logo e i motori in sezione.

  python3 tools/stile/officina_pezzi.py                rifà data/sprite/officina/cose.* e motore_*.*
  python3 tools/stile/officina_pezzi.py --prova cartella [motore ...]    scrive lì, con icone.png, prese.png e vista_*.png per guardarle

Un motore è un disegno fermo (blocco, teste, coppa) più 48 disegni delle parti in moto: due giri di manovella, un ciclo intero. Alesaggio, corsa,
lunghezza della biella e altezza del blocco sono quelli veri, tutti alla stessa scala: il 440 è davvero più grande del 289.
"""
import sys
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt, tan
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


# --- gli attrezzi delle icone nuove

def giro(x, y, gradi):
    """Un foglietto inclinato: dà il punto (u, v) girato di tanti gradi (in senso orario) attorno a (x, y)."""
    a, b = cos(radians(gradi)), sin(radians(gradi))
    return lambda u, v: (x + u * a - v * b, y + u * b + v * a)


def curva(punti, liscia=True):
    """Una fila fitta di punti che passa per quelli dati."""
    P = np.array(punti, float)
    fuori = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        q = np.linspace(0, 1, max(3, int(np.hypot(*(p2 - p1)) * 2)), endpoint=False)[:, None]
        fuori.append(0.5 * (2 * p1 + (p2 - p0) * q + (2 * p0 - 5 * p1 + 4 * p2 - p3) * q ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * q ** 3) if liscia else p1 + (p2 - p1) * q)
    return np.vstack(fuori + [P[-1:]])


def condotto(t, punti, largo, rampa, toni, bordo=NERO, liscia=True, tondo=False):
    """Un tubo, un cavo, un'asta: segue la curva a bande nette, dal lato che prende la luce a quello in ombra. `bordo`: il filo scuro che lo stacca da ciò che ha dietro."""
    P = curva(punti, liscia)
    T = np.gradient(P, axis=0)
    T /= np.maximum(1e-9, np.hypot(T[:, 0], T[:, 1]))[:, None]
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    if (N @ np.array([-0.45, -0.9])).mean() < 0:
        N = -N
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    dx, dy = xx[..., None] - P[:, 0], yy[..., None] - P[:, 1]
    k = (dx * dx + dy * dy).argmin(2)
    dx, dy = np.take_along_axis(dx, k[..., None], 2)[..., 0], np.take_along_axis(dy, k[..., None], 2)[..., 0]
    d, lato, avanti = np.hypot(dx, dy), dx * N[k][..., 0] + dy * N[k][..., 1], dx * T[k][..., 0] + dy * T[k][..., 1]
    dentro = np.ones_like(d, bool) if tondo else ~(((k == 0) & (avanti < -0.6)) | ((k == len(P) - 1) & (avanti > 0.6)))
    q = t.arr()
    if bordo is not None:
        q[(d <= largo / 2 + 1) & dentro] = bordo
    m = (d < largo / 2 + 0.01) & dentro
    banda = np.clip((1 - lato / (largo / 2)) / 2 * len(toni), 0, len(toni) - 1).astype(int)
    q[m] = np.array([c(rampa, k) for k in toni], np.uint8)[banda[m]]
    t.metti(q)


def molla(t, x0, y0, x1, y1, largo, spire, chiaro=12, scuro=7, rampa=PAGLIA):
    """Una molla vista di fianco, dall'alto (x0, y0) al basso (x1, y1)."""
    for k in range(spire):
        a, b = k / spire, (k + 0.55) / spire
        xa, ya, xb, yb = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b
        t.l(xa - largo / 2, yb + 1, xb + largo / 2, ya + 1, c(rampa, scuro), 2), t.l(xa - largo / 2, yb, xb + largo / 2, ya, c(rampa, chiaro), 1)


def senza_orfani(a):
    """Un punto solo, diverso da tutti gli otto vicini, prende il colore che ha più attorno."""
    p = np.pad(a, 1)
    vicini = np.stack([p[1 + y : p.shape[0] - 1 + y, 1 + x : p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1) if x or y])
    b = a.copy()
    for y, x in np.argwhere((a > 0) & (vicini != a).all(0)):
        valori, quanti = np.unique(vicini[:, y, x][vicini[:, y, x] > 0], return_counts=True)
        b[y, x] = valori[quanti.argmax()] if len(valori) else 0
    return b


def freccia(t, x, y, verso, col, lunga=6, larga=4):
    """La punta di una freccia: `verso` è su, giù, sinistra o destra."""
    dx, dy = {"su": (0, -1), "giu": (0, 1), "sinistra": (-1, 0), "destra": (1, 0)}[verso]
    t.p(col, (x, y), (x - dx * lunga + dy * larga, y - dy * lunga + dx * larga), (x - dx * lunga - dy * larga, y - dy * lunga - dx * larga))


def stella(t, x, y, r, col=c(NEUTRO, 15)):
    """Il luccichio del cromo: una croce sottile con il cuore pieno."""
    t.l(x - r, y, x + r, y, col), t.l(x, y - r, x, y + r, col), t.r(x - 1, y - 1, 3, 3, col)


# --- le icone delle officine di marca: pezzi, regolazioni, ricambi e stile di ogni modello

def accensione(t):
    for punti in (((11, 18), (10, 10), (5, 9), (2, 17)), ((33, 18), (34, 10), (39, 9), (42, 17)), ((16, 13), (14, 5), (8, 3), (2, 6)), ((28, 13), (30, 5), (36, 3), (42, 6)), ((22, 11), (22, 1))):
        condotto(t, punti, 3, LUCI, (5, 3, 2))
    for x, y, w, h in ((0, 15, 5, 7), (40, 15, 5, 7), (0, 4, 4, 5), (41, 4, 4, 5)):          # i cappucci delle candele
        t.r(x, y, w, h, c(CROMO, 7)), t.r(x, y, 2, h, c(CROMO, 12)), t.r(x, y, w, 1, NERO)
    t.p(c(TERRA, 5), (8, 28), (8, 20), (12, 16), (32, 16), (36, 20), (36, 28)), t.p(c(TERRA, 8), (10, 27), (10, 21), (13, 17), (18, 17), (15, 27)), t.p(c(TERRA, 3), (31, 17), (32, 16), (36, 20), (36, 27), (32, 27))
    for x, y in ((11, 15), (33, 15), (16, 12), (28, 12), (22, 9)):
        t.r(x - 3, y, 6, 20 - y, NERO), t.r(x - 2, y, 5, 20 - y, c(TERRA, 5)), t.r(x - 2, y, 2, 20 - y, c(TERRA, 9)), t.r(x + 2, y, 1, 20 - y, c(TERRA, 3)), t.r(x - 2, y, 5, 1, c(TERRA, 11))
    t.r(8, 27, 29, 2, NERO), t.tubo(10, 29, 25, 8, CROMO, (5, 9, 12, 14, 11, 9, 7, 5)), t.r(10, 29, 25, 1, c(CROMO, 13))
    t.r(6, 23, 3, 9, c(CROMO, 13)), t.r(36, 23, 3, 9, c(CROMO, 9)), t.r(34, 32, 4, 3, c(CROMO, 7)), t.o(40, 33, 4, NERO, 5), t.o(40, 33, 3, c(PAGLIA, 9), 4), t.r(38, 30, 2, 6, c(PAGLIA, 12))
    t.tubo(15, 37, 15, 2, CROMO, (4, 7, 10, 8, 5)), t.tubo(19, 39, 7, 2, CROMO, (6, 12, 8)), t.tubo(16, 41, 13, 4, PAGLIA, (7, 10, 13, 11, 9, 7))
    for x in (18, 21, 24, 27):
        t.r(x, 41, 1, 4, c(PAGLIA, 5))


def ala(t):
    t.p(c(LUCI, 1), (0, 36), (30, 29), (45, 33), (45, 40), (14, 46), (0, 42)), t.p(c(LUCI, 3), (0, 36), (30, 29), (45, 33), (14, 41)), t.l(0, 36, 30, 29, c(LUCI, 5)), t.l(14, 41, 45, 33, c(LUCI, 4))
    t.p(c(NEUTRO, 13), (1, 35), (30, 28), (45, 32), (45, 35), (30, 32), (6, 37)), t.r(1, 39, 9, 2, c(LUCI, 5)), t.r(22, 41, 7, 2, c(CROMO, 11)), t.r(38, 37, 7, 2, c(LUCI, 5))
    t.p(NERO, (32, 8), (38, 7), (44, 33), (29, 35)), t.p(c(CROMO, 8), (33, 9), (37, 8), (43, 32), (30, 34)), t.p(c(NEUTRO, 14), (33, 9), (35, 8), (36, 33), (30, 34)), t.l(35, 10, 36, 33, c(CROMO, 11))
    t.p(NERO, (8, 14), (14, 13), (19, 39), (3, 41)), t.p(c(CROMO, 8), (9, 15), (13, 14), (18, 38), (4, 40)), t.p(c(NEUTRO, 14), (9, 15), (11, 15), (11, 39), (4, 40)), t.l(11, 16, 11, 39, c(CROMO, 11))
    t.p(NERO, (0, 8), (33, 0), (45, 4), (45, 10), (13, 19), (0, 15)), t.p(c(NEUTRO, 14), (1, 9), (33, 1), (44, 5), (13, 13)), t.p(c(CROMO, 7), (1, 10), (13, 13), (44, 5), (44, 9), (13, 18), (1, 14)), t.p(c(CROMO, 11), (1, 10), (13, 14), (44, 6), (44, 7), (13, 16), (1, 12)), t.l(1, 9, 13, 13, c(NEUTRO, 14)), t.l(13, 13, 44, 5, c(NEUTRO, 14)), t.l(6, 10, 33, 3, c(NEUTRO, 11))


def altezza(t):
    t.r(9, 41, 36, 2, c(CROMO, 5)), t.r(9, 41, 36, 1, c(CROMO, 9))
    t.p(c(CIPRESSO, 8), (10, 31), (11, 27), (18, 25), (24, 18), (32, 18), (38, 25), (44, 27), (45, 32), (45, 36), (10, 36)), t.p(c(CIPRESSO, 5), (10, 32), (45, 32), (45, 36), (10, 36)), t.l(11, 27, 44, 27, c(CIPRESSO, 12)), t.l(24, 18, 32, 18, c(CIPRESSO, 13), 2), t.r(10, 31, 36, 1, c(CROMO, 12))
    t.p(c(VETRO, 3), (20, 25), (25, 20), (27, 20), (27, 25)), t.p(c(VETRO, 3), (29, 20), (32, 20), (36, 25), (29, 25)), t.l(22, 24, 25, 21, c(NEUTRO, 14)), t.l(31, 24, 33, 22, c(NEUTRO, 14)), t.r(43, 28, 2, 3, c(PAGLIA, 14)), t.r(10, 28, 2, 2, c(LUCI, 4)), t.r(24, 28, 3, 1, c(CROMO, 13))
    for x in (17, 38):
        t.o(x, 36, 5.5, NERO), t.o(x, 36, 4.5, c(ASFALTO, 6)), t.o(x, 36, 2.4, c(CROMO, 13)), t.r(x, 36, 2, 2, c(CROMO, 7))
    t.r(3, 9, 3, 28, c(PAGLIA, 10)), t.r(3, 9, 1, 28, c(PAGLIA, 13)), freccia(t, 4, 2, "su", c(PAGLIA, 11), 8, 4), freccia(t, 4, 43, "giu", c(PAGLIA, 9), 8, 4)
    for y, col in ((9, c(PAGLIA, 11)), (14, c(PAGLIA, 7))):          # dove arriva il tetto, alta e bassa
        for x in range(10, 42, 5):
            t.r(x, y, 3, 1, col)


def ammortizzatori(t):
    for x in (15, 36):
        g = giro(x, 22, 12)
        condotto(t, (g(0, -20), g(0, -13)), 3, CROMO, (13, 9, 6), liscia=False), condotto(t, (g(0, -1), g(0, 5)), 3, CROMO, (15, 12, 7), liscia=False)
        condotto(t, (g(0, 3), g(0, 17)), 8, CIPRESSO, (10, 13, 9, 7, 5, 4), liscia=False), condotto(t, (g(0, 8), g(0, 10.4)), 8, PAGLIA, (12, 13, 11, 9, 7, 6), None, False), condotto(t, (g(0, -14), g(0, 1)), 11, CROMO, (9, 13, 15, 12, 9, 7, 5, 4), liscia=False)
        condotto(t, (g(0, -14), g(0, -12.4)), 11, CROMO, (14, 15, 13, 10, 8), None, False), condotto(t, (g(0, -1), g(0, 0.5)), 11, CROMO, (6, 8, 7, 5, 3), None, False)
        for v in (-19, 19):
            X, Y = g(0, v)
            t.o(X, Y, 4.4, NERO), t.o(X, Y, 3.4, c(CROMO, 11)), t.o(X, Y, 2, c(LUCI, 2))


def anticipo(t):
    t.o(15, 30, 14.4, c(CROMO, 9)), t.anello(15, 30, 14.4, c(CROMO, 12)), t.o(15, 30, 9.5, c(CROMO, 4)), t.o(15, 30, 8.5, c(CROMO, 6)), t.anello(15, 30, 8.5, c(CROMO, 8))
    for i in range(3):
        a = i * 2 * pi / 3 + 0.5
        t.o(15 + 5.6 * cos(a), 30 + 5.6 * sin(a), 1.6, c(ASFALTO, 1))
    t.o(15, 30, 2.6, c(CROMO, 13))
    for i, g in enumerate(range(-170, 5, 12)):
        a = radians(g)
        t.l(15 + 11 * cos(a), 30 + 11 * sin(a), 15 + 14 * cos(a), 30 + 14 * sin(a), c(CROMO, 4))
    t.p(c(PAGLIA, 13), (26, 11), (31, 16), (28, 27), (13, 16)), t.p(c(NEUTRO, 15), (26, 11), (30, 15), (26, 24), (17, 16)), t.l(22, 24, 25, 20, c(LUCI, 3), 3)          # il lampo ferma la tacca
    g = giro(34, 9, 135)
    condotto(t, ((35, 12), (40, 22), (41, 28)), 7, ASFALTO, (12, 10, 8, 6, 4)), condotto(t, ((41, 30), (43, 37), (38, 43), (31, 44)), 3, LUCI, (5, 3, 2))
    t.p(NERO, g(11, -7), g(11, 7), g(-10, 7), g(-10, -7)), t.p(c(LUCI, 3), g(5, -5), g(5, 5), g(-9, 5), g(-9, -5)), t.p(c(LUCI, 5), g(5, 5), g(5, 2), g(-9, 2), g(-9, 5)), t.p(c(LUCI, 2), g(5, -5), g(5, -2), g(-9, -2), g(-9, -5))
    t.p(c(CROMO, 9), g(9, -6), g(9, 6), g(5, 6), g(5, -6)), t.p(c(CROMO, 14), g(9, 6), g(9, 0), g(5, 0), g(5, 6)), t.l(*g(-3, -4), *g(-3, 4), NERO), t.l(*g(-6, -4), *g(-6, 4), NERO), t.r(35, 17, 3, 3, c(PAGLIA, 12))


def balestre(t):
    def foglia(k):
        largo, y0 = (19, 18, 15, 11.5, 8)[k], 24 + k * 4
        return [(22 + largo * q, y0 - 6 * abs(largo * q / 19) ** 1.6) for q in np.linspace(-1, 1, 41)]
    t.r(0, 1, 46, 7, NERO), t.r(0, 2, 46, 5, c(LUCI, 2)), t.r(0, 2, 46, 1, c(LUCI, 5)), t.r(0, 3, 46, 1, c(LUCI, 3)), t.r(0, 6, 46, 1, c(LUCI, 1))          # il longherone
    for x in (12, 22, 32):
        t.r(x, 4, 2, 2, c(CROMO, 11))
    t.p(NERO, (-1, 7), (12, 7), (8, 20), (0, 20)), t.p(c(CROMO, 7), (0, 8), (10, 8), (7, 19), (1, 19)), t.l(0, 8, 1, 19, c(CROMO, 13)), t.r(36, 6, 9, 14, NERO), t.r(37, 7, 7, 12, c(CROMO, 8)), t.r(37, 7, 2, 12, c(CROMO, 13)), t.r(39, 8, 3, 3, c(PAGLIA, 11))          # il supporto fisso e il biscottino che dondola
    for k in range(4, -1, -1):          # il pacco: le foglie si toccano, e le separa solo la loro ombra
        condotto(t, foglia(k), 4.2, CROMO, ((15, 13, 10, 4), (13, 11, 8, 3))[k % 2], None, False)
    for x in (4, 40):
        t.o(x, 18, 5, NERO), t.o(x, 18, 4, c(CROMO, 9)), t.anello(x, 18, 4, c(CROMO, 13)), t.o(x, 18, 2.2, c(PAGLIA, 10))
    t.r(17, 17, 11, 6, NERO), t.r(18, 18, 9, 4, c(PAGLIA, 9)), t.r(18, 18, 9, 1, c(PAGLIA, 13)), t.r(18, 18, 2, 4, c(PAGLIA, 12)), t.r(20, 21, 5, 22, NERO), t.r(21, 22, 3, 21, c(PAGLIA, 9)), t.r(21, 22, 1, 21, c(PAGLIA, 13)), t.r(18, 41, 9, 5, NERO), t.r(19, 42, 7, 3, c(PAGLIA, 9)), t.r(19, 42, 7, 1, c(PAGLIA, 13))          # il perno che le attraversa


def barra(t):
    condotto(t, ((17, 40), (8, 34), (5, 29), (9, 24), (30, 8), (35, 7), (38, 11), (41, 22)), 5.4, CIPRESSO, (13, 11, 9, 7, 5))
    for x, y in ((14, 20), (26, 11)):          # i supporti sul telaio
        g = giro(x, y, -37)
        t.p(NERO, g(-4, -6), g(5, -6), g(5, 6), g(-4, 6)), t.p(c(LUCI, 3), g(-3, -5), g(4, -5), g(4, 5), g(-3, 5)), t.p(c(LUCI, 5), g(-3, -5), g(4, -5), g(4, -3), g(-3, -3)), t.p(c(LUCI, 2), g(-3, 3), g(4, 3), g(4, 5), g(-3, 5))
        t.p(c(CROMO, 9), g(-6, -9), g(7, -9), g(7, -6), g(-6, -6)), t.l(*g(-6, -9), *g(7, -9), c(CROMO, 14))
    for x, a, lunga in ((18, 22, 22), (41, 17, 26)):          # le biellette, con i gommini
        t.r(x - 2, a, 5, lunga, NERO), t.tubo(x - 1, a, 3, lunga, CROMO, (12, 14, 7))
        for d in (1, 6, lunga - 4):
            t.r(x - 4, a + d - 1, 9, 5, NERO), t.r(x - 3, a + d, 7, 3, c(LUCI, 2)), t.r(x - 3, a + d, 7, 2, c(LUCI, 3)), t.r(x - 3, a + d, 7, 1, c(LUCI, 5))


def batteria(t):
    t.p(c(ASFALTO, 9), (3, 16), (10, 10), (44, 10), (38, 16)), t.p(c(ASFALTO, 4), (38, 16), (44, 10), (44, 36), (38, 43)), t.r(3, 16, 35, 27, c(ASFALTO, 6)), t.r(3, 16, 35, 1, c(ASFALTO, 12)), t.r(3, 39, 35, 1, c(ASFALTO, 3)), t.r(37, 16, 1, 27, c(ASFALTO, 9)), t.l(38, 40, 44, 34, c(ASFALTO, 2))
    for i in range(3):
        x = 14 + i * 7
        t.r(x, 9, 6, 5, NERO), t.r(x + 1, 9, 4, 4, c(PAGLIA, 9)), t.r(x + 1, 9, 4, 1, c(PAGLIA, 13))
    t.r(6, 5, 7, 9, NERO), t.r(7, 6, 5, 7, c(LUCI, 3)), t.r(7, 6, 5, 2, c(LUCI, 5)), t.r(35, 5, 7, 9, NERO), t.r(36, 6, 5, 7, c(CROMO, 8)), t.r(36, 6, 5, 2, c(CROMO, 13))
    condotto(t, ((9, 6), (7, 1), (0, 3)), 3, LUCI, (5, 3, 2))
    t.r(6, 20, 29, 16, NERO), t.r(7, 21, 27, 14, c(PAGLIA, 10)), t.r(7, 21, 27, 2, c(PAGLIA, 13)), t.r(7, 33, 27, 2, c(PAGLIA, 7)), t.p(c(LUCI, 2), (23, 21), (15, 29), (20, 29), (17, 36), (27, 27), (21, 27), (26, 21))
    t.r(9, 27, 5, 1, NERO), t.r(11, 25, 1, 5, NERO), t.r(28, 27, 4, 1, NERO)


def boccole(t):
    t.tubo(3, 3, 12, 40, CROMO, (6, 9, 12, 14, 13, 11, 9, 7, 6, 5, 4)), t.o(8.5, 3, 6, c(CROMO, 13), 2), t.o(8.5, 3, 4, c(CROMO, 9), 1), t.r(3, 19, 12, 5, c(CROMO, 5)), t.r(4, 19, 6, 5, c(CROMO, 3)), t.r(3, 24, 12, 1, c(CROMO, 14)), t.r(4, 42, 10, 2, c(CROMO, 6)), t.r(3, 36, 12, 1, c(CROMO, 5))
    t.tubo(21, 7, 21, 13, PAGLIA, (7, 9, 11, 13, 14, 12, 10, 9, 8, 7, 6, 5)), t.o(31, 20, 10, c(PAGLIA, 8), 3), t.tubo(21, 15, 21, 5, PAGLIA, (7, 9, 11, 13, 14, 12, 10, 9, 8, 7, 6, 5)), t.o(31, 7, 10, c(PAGLIA, 13), 4), t.o(31, 7, 7, c(PAGLIA, 5), 2.6), t.o(31, 8, 6, NERO, 1.6), t.l(23, 17, 39, 12, c(PAGLIA, 5))
    t.tubo(25, 26, 17, 18, TERRA, (11, 13, 14, 12, 11, 10, 9, 8, 7, 6), True), t.o(42, 34.5, 3, c(TERRA, 7), 8.6), t.o(25, 34.5, 5, c(TERRA, 12), 8.6), t.o(25, 34.5, 3.4, c(TERRA, 5), 6), t.o(26, 35, 2.4, NERO, 5), t.l(31, 27, 38, 42, c(TERRA, 5))


def borchie(t):
    t.o(22, 25, 14, c(CROMO, 4)), t.anello(22, 25, 14, c(CROMO, 8)), t.anello(22, 25, 11, c(CROMO, 6))
    for k in range(3):
        a = -pi / 2 + k * 2 * pi / 3
        q = lambda r, v: (22 + r * cos(a) - v * sin(a), 25 + r * sin(a) + v * cos(a))
        chiaro = -1 if k != 1 else 1
        t.p(NERO, q(3, -9), q(9, -6), q(18, -5), q(23, -3), q(24, 0), q(23, 3), q(18, 5), q(9, 6), q(3, 9)), t.p(c(CROMO, 7), q(3, -8), q(9, -5), q(18, -4), q(22, -2), q(22.6, 0), q(22, 2), q(18, 4), q(9, 5), q(3, 8))
        t.p(c(CROMO, 12), q(3, 8 * chiaro), q(9, 5 * chiaro), q(18, 4 * chiaro), q(22, 2 * chiaro), q(22.6, 0), q(3, 0)), t.l(*q(9, 0), *q(22, 0), c(CROMO, 15))
    t.o(22, 25, 8.4, NERO), t.o(22, 25, 7.4, c(CROMO, 9)), t.anello(22, 25, 7.4, c(CROMO, 14)), t.o(22, 25, 5, c(LUCI, 3)), t.anello(22, 25, 5, c(PAGLIA, 11)), t.r(20, 24, 6, 2, c(NEUTRO, 14)), t.r(22, 22, 2, 6, c(NEUTRO, 14))


def campanatura(t):
    t.d.arc([-22, 4, 58, 84], 240, 300, fill=c(PAGLIA, 11), width=2)
    for k in range(-5, 6):
        a, q = radians(-90 + k * 6), 34 if k % 5 == 0 else 36
        t.l(18 + 39 * cos(a), 44 + 39 * sin(a), 18 + q * cos(a), 44 + q * sin(a), c(PAGLIA, 13 if k % 5 == 0 else 9))
    t.r(18, 34, 27, 5, c(CROMO, 5)), t.r(18, 34, 27, 2, c(CROMO, 11)), t.r(37, 29, 5, 15, c(CROMO, 7)), t.r(37, 29, 5, 1, c(CROMO, 13)), t.r(37, 29, 2, 15, c(CROMO, 10))
    g = giro(20, 27, 13)
    corpo = lambda e: (g(-6 - e, -15 - e), g(6 + e, -15 - e), g(9 + e, -11), g(9 + e, 11), g(6 + e, 15 + e), g(-6 - e, 15 + e), g(-9 - e, 11), g(-9 - e, -11))
    t.p(NERO, *corpo(1)), t.p(c(ASFALTO, 8), *corpo(0)), t.p(c(ASFALTO, 12), g(-6, -15), g(-9, -11), g(-9, 11), g(-6, 15), g(-6, 0)), t.p(c(ASFALTO, 5), g(6, -15), g(9, -11), g(9, 11), g(6, 15), g(6, 0))
    for v in range(-13, 15, 4):
        t.l(*g(-5, v + 1), *g(0, v - 1), c(ASFALTO, 2)), t.l(*g(0, v - 1), *g(5, v + 1), c(ASFALTO, 2))
    for y in range(4, 44, 5):
        t.r(17, y, 2, 3, c(NEUTRO, 14))
    t.l(*g(0, -16), *g(0, -22), c(LUCI, 4), 2)


def candele(t):
    t.r(19, 0, 6, 5, c(CROMO, 8)), t.r(20, 0, 2, 5, c(CROMO, 14)), t.r(18, 2, 8, 1, c(CROMO, 5))
    t.tubo(17, 5, 11, 13, NEUTRO, (12, 14, 14, 13, 12, 11, 9, 7))
    for y in (6, 9, 12):
        t.tubo(16, y, 13, 2, NEUTRO, (13, 14, 14, 14, 13, 12, 10, 8)), t.r(16, y + 2, 13, 1, c(NEUTRO, 7))
    t.r(17, 15, 11, 2, c(LUCI, 3)), t.r(18, 15, 4, 2, c(LUCI, 4))
    t.tubo(15, 17, 15, 2, CROMO, (9, 13, 14, 11, 8, 6)), t.r(12, 19, 6, 8, c(CROMO, 10)), t.r(18, 19, 9, 8, c(CROMO, 13)), t.r(27, 19, 6, 8, c(CROMO, 6)), t.r(12, 19, 21, 1, c(CROMO, 14)), t.r(12, 26, 21, 1, c(CROMO, 5)), t.r(17, 20, 1, 6, c(CROMO, 7)), t.r(27, 20, 1, 6, c(CROMO, 4))
    t.tubo(15, 27, 15, 2, PAGLIA, (8, 12, 13, 11, 9, 7)), t.tubo(17, 29, 11, 8, CROMO, (9, 13, 14, 11, 9, 7, 5))
    for y in range(30, 37, 2):
        t.r(17, y, 11, 1, c(CROMO, 4))
    t.r(20, 37, 5, 2, c(NEUTRO, 13)), t.r(21, 39, 3, 1, c(CROMO, 11)), t.r(26, 36, 2, 8, c(CROMO, 8)), t.r(19, 43, 9, 2, c(CROMO, 12)), t.r(20, 40, 5, 3, c(NEUTRO, 15)), t.r(21, 41, 3, 1, c(PAGLIA, 13))
    for s in (-1, 1):          # la scintilla
        x = 22 + s * (7 if s < 0 else 10)
        t.l(x, 41, x + s * 7, 41, c(PAGLIA, 14), 2), t.l(x, 38, x + s * 5, 34, c(PAGLIA, 12), 2), t.l(x, 44, x + s * 4, 46, c(PAGLIA, 12), 2)


def carena(t):
    t.p(c(TERRA, 10), (4, 29), (9, 25), (22, 20), (34, 16), (45, 14), (45, 34), (31, 36), (10, 35), (5, 32)), t.p(c(TERRA, 7), (4, 30), (45, 28), (45, 34), (31, 36), (10, 35), (5, 32)), t.p(c(TERRA, 13), (4, 29), (9, 25), (22, 20), (34, 16), (45, 14), (45, 16), (34, 18), (22, 22), (10, 27)), t.l(6, 30, 45, 27, c(NEUTRO, 13))
    t.p(c(ASFALTO, 3), (16, 24), (23, 21), (25, 24), (18, 26)), t.l(17, 24, 22, 22, c(CROMO, 11)), t.l(31, 18, 30, 35, c(TERRA, 5))
    t.p(c(CROMO, 9), (10, 36), (31, 37), (33, 40), (14, 40)), t.l(10, 36, 31, 37, c(CROMO, 14)), t.r(18, 37, 2, 4, c(CROMO, 5)), t.r(26, 37, 2, 4, c(CROMO, 5))
    t.o(43, 37, 8.6, NERO), t.o(43, 37, 7, c(ASFALTO, 6)), t.o(43, 37, 4, c(CROMO, 11)), t.o(43, 37, 2, c(CROMO, 5))
    for punti, k in ((((0, 21), (8, 18), (22, 12), (38, 7)), 13), (((0, 15), (10, 12), (22, 6), (36, 2)), 11), (((0, 26), (6, 22), (18, 17), (28, 13)), 11), (((0, 34), (8, 41), (22, 44), (32, 43)), 12)):
        condotto(t, punti, 1.6, MARE, (k, k), None), freccia(t, punti[-1][0] + 5, punti[-1][1] - (2 if punti[-1][1] < 20 else 0), "destra", c(MARE, k), 5, 2)


def cerchi(t):
    t.o(22, 22, 21.4, c(CROMO, 9)), t.anello(22, 22, 21.4, c(CROMO, 6)), t.anello(22, 22, 20.2, c(CROMO, 14)), t.anello(22, 22, 18.8, c(CROMO, 11)), t.anello(22, 22, 17.6, c(CROMO, 5)), t.o(22, 22, 16.4, c(ASFALTO, 1))
    for i in range(18):
        a = i * pi / 9
        for d, k in ((-0.42, 7), (0.42, 12)):
            t.l(22 + 5 * cos(a), 22 + 5 * sin(a), 22 + 16.5 * cos(a + d), 22 + 16.5 * sin(a + d), c(CROMO, k))
    t.d.arc([1, 1, 43, 43], 200, 290, fill=c(NEUTRO, 15), width=2)
    t.o(22, 22, 7.4, NERO), t.o(22, 22, 6.4, c(CROMO, 7)), t.anello(22, 22, 6.4, c(CROMO, 13)), t.p(c(PAGLIA, 11), (12, 20), (20, 19), (24, 19), (32, 20), (32, 24), (24, 25), (20, 25), (12, 24)), t.p(c(PAGLIA, 7), (12, 23), (32, 23), (32, 24), (24, 25), (20, 25), (12, 24)), t.o(22, 22, 3, c(PAGLIA, 13)), t.o(22, 22, 1.4, c(LUCI, 3))


def cinghia(t):
    a, s = atan2(18, 19), np.arccos(5 / np.hypot(18, 19))
    via = [(30 + 12.4 * cos(q), 29 + 12.4 * sin(q)) for q in np.linspace(a - pi + s, a + pi - s, 60)] + [(11 + 7.4 * cos(q), 11 + 7.4 * sin(q)) for q in np.linspace(a + pi - s, a + pi + s, 40)]
    condotto(t, via + via[:1], 5, ASFALTO, (13, 9, 6), liscia=False)
    for x, y in curva(via + via[:1], False)[::9]:
        t.r(x, y, 2, 2, c(ASFALTO, 2))
    t.o(30, 29, 10, NERO), t.o(30, 29, 9, c(CROMO, 9)), t.anello(30, 29, 9, c(CROMO, 13)), t.anello(30, 29, 6.4, c(CROMO, 5))
    for i in range(5):
        b = i * 2 * pi / 5 - 0.4
        t.o(30 + 6 * cos(b), 29 + 6 * sin(b), 1.8, c(ASFALTO, 1))
    t.o(30, 29, 3, c(CROMO, 13)), t.o(30, 29, 1.4, c(LUCI, 3))
    t.o(11, 11, 5, NERO), t.o(11, 11, 4, c(PAGLIA, 9)), t.anello(11, 11, 4, c(PAGLIA, 12)), t.o(11, 11, 1.4, NERO)
    condotto(t, ((2, 27), (8, 28), (11, 33), (11, 43)), 7, LUCI, (5, 3, 3, 2, 1)), t.r(6, 38, 11, 3, c(CROMO, 8)), t.r(6, 38, 11, 1, c(CROMO, 14)), t.r(3, 23, 3, 9, c(CROMO, 11)), t.r(5, 23, 1, 9, c(CROMO, 6))


def convergenza(t):
    t.r(8, 21, 28, 5, c(CROMO, 7)), t.r(8, 21, 28, 2, c(CROMO, 12)), t.r(16, 18, 12, 11, NERO), t.r(17, 19, 10, 9, c(CIPRESSO, 7)), t.r(17, 19, 10, 2, c(CIPRESSO, 11)), t.r(17, 26, 10, 2, c(CIPRESSO, 5))
    for s in (-1, 1):
        g = giro(22 + s * 14, 24, -s * 10)
        corpo = lambda e: (g(-4 - e, -14 - e), g(4 + e, -14 - e), g(6 + e, -11), g(6 + e, 11), g(4 + e, 14 + e), g(-4 - e, 14 + e), g(-6 - e, 11), g(-6 - e, -11))
        t.p(NERO, *corpo(1)), t.p(c(ASFALTO, 8), *corpo(0)), t.p(c(ASFALTO, 12), g(-4, -14), g(-6, -11), g(-6, 11), g(-4, 14), g(-4, 0)), t.p(c(ASFALTO, 5), g(4, -14), g(6, -11), g(6, 11), g(4, 14), g(4, 0))
        for v in range(-12, 14, 4):
            t.l(*g(-3, v + 1), *g(0, v - 1), c(ASFALTO, 2)), t.l(*g(0, v - 1), *g(3, v + 1), c(ASFALTO, 2))
        freccia(t, 22 + s * 2, 5, "sinistra" if s > 0 else "destra", c(LUCI, 5), 6, 4), t.r(22 + s * 9 - (3 if s < 0 else 0), 4, 4, 3, c(LUCI, 3))
        freccia(t, 22 + s * 14, 42, "destra" if s > 0 else "sinistra", c(PAGLIA, 11), 6, 3), t.r(22 + (0 if s > 0 else -9), 41, 10, 2, c(PAGLIA, 9))
    for y in (11, 15, 31, 35):
        t.r(21, y, 2, 3, c(NEUTRO, 13))


def crociere(t):
    t.p(c(CROMO, 5), (1, 12), (11, 12), (11, 29), (16, 34), (28, 34), (33, 29), (33, 12), (43, 12), (43, 30), (32, 42), (32, 46), (12, 46), (12, 42), (1, 30)), t.p(c(CROMO, 9), (1, 12), (4, 12), (4, 29), (15, 41), (15, 46), (12, 46), (12, 42), (1, 30)), t.l(11, 29, 16, 34, c(CROMO, 11)), t.l(16, 34, 28, 34, c(CROMO, 10)), t.r(12, 42, 20, 1, c(CROMO, 11))
    t.r(8, 17, 28, 9, NERO), t.tubo(8, 18, 28, 7, CROMO, (12, 14, 11, 9, 7, 5), True), t.r(17, 8, 10, 28, NERO), t.tubo(18, 8, 8, 28, CROMO, (10, 14, 13, 11, 9, 7, 6, 5))
    t.o(22, 21, 8, NERO), t.o(22, 21, 7, c(CROMO, 8)), t.o(21, 20, 5, c(CROMO, 11)), t.o(22, 21, 2.6, c(PAGLIA, 11)), t.o(22, 21, 1, NERO)
    for x in (1, 33):          # i bicchierini con gli aghi
        t.r(x - 1, 13, 12, 17, NERO), t.tubo(x, 14, 10, 15, CROMO, (12, 14, 15, 13, 11, 9, 8, 6, 5), True), t.r(x + (8 if x < 9 else 0), 14, 2, 15, c(PAGLIA, 9)), t.r(x + (8 if x < 9 else 0), 14, 2, 4, c(PAGLIA, 13))
    for y in (0, 31):
        t.r(14, y - 1, 17, 12, NERO), t.tubo(15, y, 15, 10, CROMO, (9, 13, 15, 14, 12, 10, 8, 7, 5)), t.r(15, y + (8 if y < 9 else 0), 15, 2, c(PAGLIA, 9)), t.r(17, y + (8 if y < 9 else 0), 5, 2, c(PAGLIA, 13)), t.r(15, y + (0 if y < 9 else 9), 15, 1, c(CROMO, 6))


def cromature(t):
    t.r(4, 6, 37, 14, c(ASFALTO, 2)), t.r(12, 6, 21, 13, c(ASFALTO, 1))
    for y in (8, 11, 14, 17):
        t.r(12, y, 21, 1, c(CROMO, 13)), t.r(12, y + 1, 21, 1, c(CROMO, 7))
    for x in (7, 37):          # i fari
        t.o(x, 12, 7, NERO), t.o(x, 12, 6, c(CROMO, 12)), t.o(x, 12, 4.4, c(MARE, 9)), t.o(x, 12, 3, c(MARE, 12)), t.l(x - 2, 13, x + 1, 10, c(NEUTRO, 15), 2)
    t.p(NERO, (0, 24), (5, 19), (40, 19), (45, 24), (45, 35), (38, 41), (7, 41), (0, 35))
    for y, k in zip(range(20, 41), (13, 15, 15, 14, 12, 11, 10, 9, 3, 4, 5, 7, 9, 12, 13, 11, 9, 7, 6, 5, 4)):          # il cielo, l'orizzonte scuro, la strada: tre bande nette
        x = max(1, 5 - (y - 20)) if y < 26 else max(1, y - 34)
        t.r(x, y, 45 - 2 * x, 1, c(CROMO, k))
    for x in (9, 36):          # i rostri
        t.o(x, 28, 7, NERO), t.o(x, 28, 6, c(CROMO, 5)), t.o(x, 27, 5, c(CROMO, 9)), t.o(x - 1, 26, 3.4, c(CROMO, 13)), t.o(x - 1, 25, 1.4, c(NEUTRO, 15)), t.d.arc([x - 5, 24, x + 5, 34], 30, 150, fill=c(PAGLIA, 9), width=1)
    t.r(16, 25, 14, 10, NERO), t.r(17, 26, 12, 8, c(PAGLIA, 11)), t.r(17, 26, 12, 1, c(PAGLIA, 14)), t.r(19, 28, 2, 4, c(MARE, 4)), t.r(22, 28, 2, 4, c(MARE, 4)), t.r(25, 28, 2, 4, c(MARE, 4))
    stella(t, 40, 4, 3), stella(t, 22, 21, 2)


def dadi(t):
    t.l(22, 2, 13, 14, c(NEUTRO, 12)), t.l(23, 2, 33, 22, c(NEUTRO, 12)), t.r(17, 0, 11, 3, c(CROMO, 8)), t.r(17, 0, 11, 1, c(CROMO, 14))
    r = np.random.default_rng(5)
    def dado(x, y, gradi, ra, chiaro, medio, scuro, pallino, facce):
        g = giro(x, y, gradi)
        for u, v in [(q, s * 9) for q in range(-8, 9, 3) for s in (-1, 1)] + [(s * 9, q) for q in range(-8, 9, 3) for s in (-1, 1)]:          # il pelo
            X, Y = g(u + r.random(), v + r.random())
            t.r(X - 1, Y - 1, 3, 3, c(ra, medio if v > -8 else chiaro))
        t.p(c(ra, medio), g(-9, -9), g(9, -9), g(9, 9), g(-9, 9)), t.p(c(ra, chiaro), g(-9, -9), g(9, -9), g(6, -5), g(-9, -5)), t.p(c(ra, scuro), g(9, -9), g(9, 9), g(5, 9), g(5, -5))
        for u, v in facce:
            X, Y = g(u, v)
            t.o(X, Y, 1.4, pallino)
        X, Y = g(7, 2)
        t.o(X, Y, 1, pallino, 1.6)
    dado(12, 22, -12, NEUTRO, 15, 13, 10, NERO, ((-6, -2), (-2, 2), (2, 6), (2, -2), (-6, 6)))
    dado(33, 32, 14, LUCI, 5, 3, 2, c(NEUTRO, 15), ((-6, -2), (2, 6), (-2, 2)))


def disco(t):
    t.p(c(CROMO, 6), (29, 3), (37, 12), (45, 15), (45, 29), (37, 32), (29, 41)), t.p(c(CROMO, 10), (29, 3), (37, 12), (45, 15), (45, 19), (37, 17), (29, 10)), t.l(30, 22, 45, 22, c(CROMO, 4)), t.l(31, 32, 44, 26, c(CROMO, 4)), t.o(29, 22, 6, NERO, 20), t.o(29, 22, 5, c(CROMO, 11), 19), t.o(29, 22, 3.6, c(ASFALTO, 1), 16)          # la campana
    t.r(20, 20, 14, 4, c(CROMO, 5)), t.r(20, 20, 14, 1, c(CROMO, 13))
    t.o(21, 22, 6, NERO, 17), t.o(21, 22, 5, c(LUCI, 2), 16), t.o(20, 22, 5, c(LUCI, 3), 16), t.d.arc([15, 6, 25, 38], 150, 260, fill=c(LUCI, 5), width=1), t.o(20, 22, 3, c(CROMO, 8), 9), t.o(20, 22, 1.6, NERO, 5)          # lo spingidisco
    t.o(9, 22, 8.4, NERO, 19), t.o(10, 22, 7, c(CROMO, 5), 18), t.o(8, 22, 7, c(TERRA, 6), 18), t.d.arc([1, 4, 15, 40], 0, 360, fill=c(CROMO, 13), width=1), t.anello(8, 22, 5.4, c(TERRA, 10), 14.5, 1)
    for i in range(10):
        a = i * pi / 5 + 0.3
        t.l(8 + 4.4 * cos(a), 22 + 11.5 * sin(a), 8 + 6.6 * cos(a), 22 + 17 * sin(a), NERO)
    t.o(8, 22, 4, NERO, 10), t.o(8, 22, 3.4, c(CROMO, 9), 9)
    for i in range(6):
        a = i * pi / 3
        t.r(7 + 2.4 * cos(a), 21 + 6 * sin(a), 2, 3, c(PAGLIA, 12))
    t.o(8, 22, 1.4, NERO, 3)


def fasce(t):
    t.o(25, 21, 19, c(CROMO, 7)), t.d.arc([6, 2, 44, 40], 320, 60, fill=c(CROMO, 11), width=2)
    t.o(20, 25, 20, NERO), t.o(20, 25, 19, c(CROMO, 9)), t.anello(20, 25, 19, c(CROMO, 14)), t.o(20, 25, 16, c(TERRA, 5)), t.anello(20, 25, 16, c(TERRA, 10), None, 2), t.o(25, 21, 14, 0)
    for a in np.linspace(1.9, 3.7, 9):          # il materiale d'attrito, solcato
        t.l(20 + 13.6 * cos(a), 25 + 13.6 * sin(a), 24 + 14 * cos(a), 22 + 14 * sin(a), c(TERRA, 3))
    t.p(0, (14, 0), (28, 0), (26, 16), (17, 16))
    t.p(NERO, (6, 1), (16, 0), (19, 14), (9, 17)), t.p(c(CROMO, 9), (7, 2), (15, 1), (18, 13), (10, 16)), t.p(c(CROMO, 14), (7, 2), (15, 1), (15, 3), (8, 4)), t.p(NERO, (26, 0), (36, 2), (34, 17), (24, 14)), t.p(c(CROMO, 7), (27, 1), (35, 3), (33, 16), (25, 13)), t.p(c(CROMO, 12), (27, 1), (35, 3), (35, 5), (27, 3))
    t.r(3, 6, 38, 6, NERO), t.tubo(4, 7, 36, 4, PAGLIA, (13, 11, 9, 7), True)
    for x in range(17, 27, 2):
        t.r(x, 7, 1, 4, c(PAGLIA, 5))
    t.r(0, 4, 6, 10, NERO), t.r(1, 5, 4, 8, c(PAGLIA, 10)), t.r(1, 5, 4, 2, c(PAGLIA, 13)), t.r(37, 4, 7, 10, NERO), t.r(38, 5, 5, 8, c(PAGLIA, 9)), t.r(38, 5, 5, 2, c(PAGLIA, 13))


def fascia(t):
    for d in range(12, 0, -1):
        t.o(16 + d, 22, 14, c(ASFALTO, 7 if d % 3 else 2), 21.5)
    t.d.arc([14, 0, 42, 43], 290, 70, fill=c(ASFALTO, 10), width=1)
    t.o(16, 22, 15, NERO, 22), t.o(16, 22, 14.4, c(ASFALTO, 6), 21.4), t.d.arc([2, 1, 30, 43], 170, 300, fill=c(ASFALTO, 11), width=1)
    t.o(16, 22, 12, c(NEUTRO, 14), 18), t.d.arc([4, 4, 28, 40], 20, 100, fill=c(NEUTRO, 11), width=2), t.o(16, 22, 8.4, c(ASFALTO, 3), 12.6), t.o(16, 22, 7.4, c(LUCI, 3), 11.4), t.d.arc([9, 11, 23, 33], 170, 290, fill=c(LUCI, 5), width=1), t.o(16, 22, 5.4, c(LUCI, 2), 8)
    t.o(16, 22, 4.4, c(CROMO, 8), 6.6), t.o(15, 21, 3.4, c(CROMO, 12), 5), t.o(15, 20, 1.4, c(NEUTRO, 15), 2)


def fianchi(t):
    t.p(c(VETRO, 3), (9, 12), (22, 4), (45, 3), (45, 12)), t.p(c(PAGLIA, 12), (4, 12), (20, 2), (45, 1), (45, 3), (22, 4), (9, 12)), t.l(18, 11, 23, 6, c(NEUTRO, 14)), t.l(21, 11, 26, 6, c(NEUTRO, 14)), t.r(32, 3, 2, 9, c(PAGLIA, 10))
    t.p(c(PAGLIA, 10), (0, 14), (4, 12), (45, 12), (45, 40), (0, 40)), t.p(c(PAGLIA, 13), (0, 14), (4, 12), (45, 12), (45, 13), (4, 14), (0, 16)), t.r(0, 34, 46, 6, c(PAGLIA, 7)), t.r(0, 18, 46, 1, c(PAGLIA, 7))
    t.r(32, 14, 1, 24, c(PAGLIA, 5)), t.r(13, 14, 1, 24, c(PAGLIA, 5)), t.r(26, 15, 5, 2, c(CROMO, 13)), t.r(26, 17, 5, 1, c(CROMO, 5))
    t.p(c(ASFALTO, 2), (0, 21), (45, 21), (45, 23), (0, 23)), t.p(c(ASFALTO, 2), (0, 25), (45, 25), (45, 34), (0, 34)), t.r(0, 25, 46, 1, c(ASFALTO, 7))
    for k in range(3):          # tre tacche nella striscia
        t.p(c(PAGLIA, 11), (17 + k * 4, 28), (19 + k * 4, 28), (17 + k * 4, 32), (15 + k * 4, 32))
    for x in (2, 43):
        t.o(x, 38, 10.4, NERO), t.o(x, 38, 8.4, c(ASFALTO, 7)), t.anello(x, 38, 8.4, c(ASFALTO, 10)), t.o(x, 38, 5, c(CROMO, 8)), t.anello(x, 38, 5, c(CROMO, 13)), t.o(x, 38, 2, c(LUCI, 3))
    t.r(12, 40, 21, 2, c(CROMO, 5)), t.r(12, 40, 21, 1, c(CROMO, 11))


def filtro(t):
    t.o(22, 35, 21, c(TERRA, 8), 7.4), t.r(1, 32, 43, 4, c(TERRA, 8)), t.o(22, 32, 21, c(TERRA, 11), 7)
    for i in range(43):          # le pieghe della carta, più fitte verso i bordi
        x = 1 + i
        q = asin(max(-1, min(1, (x - 22) / 20.6))) * 9.5
        k = q % 1
        y = sqrt(max(0, 1 - ((x - 22) / 21) ** 2)) * 7
        t.r(x, 11 + y, 1, 21, c(NEUTRO, 14 if k < 0.34 else 11 if k < 0.67 else 7) if x < 32 else c(NEUTRO, 12 if k < 0.34 else 9 if k < 0.67 else 5))
    for y in (17, 24):
        t.d.arc([1, y - 7 + 1, 43, y + 7 + 1], 5, 175, fill=c(CROMO, 5), width=1)
    t.o(22, 11, 22, NERO, 8), t.o(22, 12, 21, c(TERRA, 8), 7.4), t.o(22, 10, 21, c(TERRA, 11), 7.4), t.d.arc([1, 3, 43, 17], 180, 320, fill=c(TERRA, 14), width=1), t.o(22, 10, 13, c(TERRA, 7), 4.4), t.o(22, 11, 12, NERO, 3.6)
    for x in range(12, 33, 3):
        t.r(x, 8, 1, 3, c(NEUTRO, 9))


def galleggiante(t):
    t.r(2, 13, 41, 31, NERO), t.p(c(PAGLIA, 8), (3, 14), (42, 14), (42, 40), (39, 43), (6, 43), (3, 40)), t.r(3, 14, 2, 26, c(PAGLIA, 12)), t.r(6, 17, 33, 23, c(ASFALTO, 1)), t.r(6, 28, 33, 12, c(MARE, 7)), t.r(6, 28, 33, 2, c(MARE, 12)), t.r(6, 36, 33, 4, c(MARE, 5)), t.r(3, 41, 39, 2, c(PAGLIA, 6))
    t.r(0, 10, 45, 6, NERO), t.r(1, 11, 43, 4, c(PAGLIA, 10)), t.r(1, 11, 43, 1, c(PAGLIA, 14)), t.r(5, 7, 5, 4, c(CROMO, 9)), t.r(5, 7, 5, 1, c(CROMO, 14)), t.r(36, 7, 5, 4, c(CROMO, 9)), t.r(36, 7, 5, 1, c(CROMO, 14))
    t.r(13, 0, 9, 12, NERO), t.tubo(14, 1, 7, 13, CROMO, (9, 13, 14, 11, 9, 7, 5)), t.r(13, 4, 9, 3, c(PAGLIA, 9)), t.r(13, 4, 9, 1, c(PAGLIA, 13)), t.p(c(CROMO, 13), (15, 15), (20, 15), (18, 20), (17, 20))          # l'ago che chiude la benzina
    t.l(10, 20, 26, 22, NERO, 4), t.l(10, 20, 26, 22, c(PAGLIA, 12), 2), t.o(10, 20, 2.4, c(CROMO, 13)), t.o(10, 20, 1, NERO)
    t.o(27, 28, 10, NERO, 8), t.o(27, 28, 9, c(PAGLIA, 9), 7), t.o(26, 27, 7.4, c(PAGLIA, 11), 5), t.o(24, 25, 3.4, c(PAGLIA, 14), 1.6), t.d.arc([18, 21, 36, 35], 20, 150, fill=c(PAGLIA, 6), width=1), t.r(18, 28, 19, 1, c(PAGLIA, 7))
    for x in range(7, 17, 3):
        t.r(x, 33, 2, 1, c(MARE, 10))


def getti(t):
    def getto(x, y, m, numero):
        r = 8 * m
        t.tubo(x - 5 * m, y, 10 * m, 21 * m, PAGLIA, (7, 10, 13, 12, 10, 8, 6))
        for k in range(int(8.5 * m)):          # il filetto
            t.l(x - 5 * m, y + 3 * m + k * 2 + 1, x + 5 * m, y + 3 * m + k * 2, c(PAGLIA, 5))
        t.r(x - r - 1, y - 13 * m, 2 * r + 2, 13 * m + 2, NERO), t.tubo(x - r, y - 12 * m, 2 * r, 12 * m, PAGLIA, (8, 10, 13, 14, 12, 10, 9, 8, 7, 6)), t.o(x, y - 12 * m, r, c(PAGLIA, 13), 3.4 * m), t.o(x, y - 12 * m, r * 0.5, c(PAGLIA, 6), 1.8 * m), t.o(x, y - 12 * m, r * 0.3, NERO, 1)
        t.testo(numero, x + 0.5, y - 7.4 * m, c(PAGLIA, 3), 0, True)
    getto(33, 14, 0.9, "64")
    getto(13, 22, 1.05, "72")
    t.o(33, 38, 7, NERO), t.o(33, 38, 6, c(PAGLIA, 10)), t.anello(33, 38, 6, c(PAGLIA, 14)), t.r(27, 37, 13, 2, c(PAGLIA, 5)), t.o(33, 38, 2.4, NERO)


def gommini(t):
    for x, y, r in ((13, 10, 11), (13, 31, 11)):
        t.o(x + 4, y + 4, r + 1, NERO, r * 0.72 + 1)
        for d in range(7, -1, -1):
            t.o(x + d * 0.55, y + d, r, c(LUCI, 1 if d > 2 else 2), r * 0.72)
        t.o(x, y, r, c(LUCI, 3), r * 0.72), t.d.arc([x - r, y - r * 0.72, x + r, y + r * 0.72], 170, 320, fill=c(LUCI, 5), width=1), t.o(x, y, r * 0.55, c(CROMO, 12), r * 0.4), t.o(x + 0.6, y + 0.6, r * 0.36, NERO, r * 0.25)
    t.r(32, 0, 7, 12, NERO), t.tubo(33, 0, 5, 12, CROMO, (9, 14, 11, 8, 5))          # la testina: perno, cuffia, gambo
    for y in (2, 4, 6):
        t.r(33, y, 5, 1, c(CROMO, 5))
    t.p(NERO, (31, 11), (40, 11), (45, 21), (26, 21)), t.p(c(ASFALTO, 7), (32, 12), (39, 12), (44, 20), (27, 20)), t.p(c(ASFALTO, 11), (32, 12), (35, 12), (33, 20), (28, 20)), t.r(29, 16, 14, 1, c(ASFALTO, 3))
    t.r(25, 20, 21, 10, NERO), t.tubo(26, 21, 19, 8, CROMO, (7, 11, 14, 13, 10, 8, 6, 5)), t.r(26, 27, 19, 2, c(CROMO, 5)), t.r(30, 28, 11, 17, NERO), t.tubo(31, 29, 9, 15, CROMO, (8, 13, 14, 11, 9, 7, 5))
    for y in range(34, 44, 2):
        t.r(31, y, 9, 1, c(CROMO, 4))


def guarnizione(t):
    g = giro(22, 22, -34)
    t.p(c(TERRA, 6), g(-24, -8), g(24, -8), g(24, 12), g(-24, 12)), t.p(c(TERRA, 10), g(-24, -11), g(24, -11), g(24, 9), g(-24, 9)), t.l(*g(-24, -11), *g(24, -11), c(TERRA, 13), 2)
    for k in range(4):
        X, Y = g(-17.4 + k * 11.6, -1)
        t.o(X, Y, 5.6, c(CROMO, 13)), t.o(X, Y, 4.4, 0), t.d.arc([X - 5.6, Y - 5.6, X + 5.6, Y + 5.6], 20, 160, fill=c(CROMO, 7), width=1)
    for u in (-22.4, -11.6, 0, 11.6, 22.4):
        for v in (-8.4, 6.4):
            X, Y = g(u, v)
            t.r(X - 1, Y - 1, 2, 2, NERO)
    for u in (-6, 6, -17, 17):
        X, Y = g(u, 6.6)
        t.r(X - 1, Y, 3, 1, c(TERRA, 5))


def iniettori(t):
    t.r(0, 1, 45, 7, NERO), t.tubo(0, 2, 45, 5, CROMO, (11, 14, 11, 8, 5), True)
    for x in (11, 33):
        t.r(x - 5, 0, 11, 10, NERO), t.r(x - 4, 1, 9, 8, c(PAGLIA, 9)), t.r(x - 4, 1, 3, 8, c(PAGLIA, 12)), t.r(x + 3, 1, 2, 8, c(PAGLIA, 7))
        t.r(x - 3, 9, 7, 3, NERO), t.tubo(x - 2, 9, 5, 4, CROMO, (9, 14, 10, 7, 5)), t.r(x - 8, 12, 17, 8, NERO), t.r(x - 7, 13, 4, 6, c(PAGLIA, 11)), t.r(x - 3, 13, 7, 6, c(PAGLIA, 13)), t.r(x + 4, 13, 4, 6, c(PAGLIA, 7)), t.r(x - 7, 18, 15, 1, c(PAGLIA, 6))
        t.r(x - 6, 19, 13, 8, NERO), t.tubo(x - 5, 20, 11, 7, CROMO, (7, 11, 14, 13, 11, 9, 7, 5)), t.r(x - 5, 22, 11, 1, c(LUCI, 3)), t.p(NERO, (x - 6, 26), (x + 6, 26), (x + 3, 33), (x - 3, 33)), t.p(c(CROMO, 8), (x - 5, 27), (x + 5, 27), (x + 2, 32), (x - 2, 32)), t.p(c(CROMO, 13), (x - 5, 27), (x - 1, 27), (x, 32), (x - 2, 32))
        for y, passi, k in ((34, (0,), 14), (37, (-2, 2), 12), (40, (-4, 0, 4), 11), (43, (-7, -2, 3, 7), 9)):
            for d in passi:
                t.r(x + d - 1, y, 2, 2, c(MARE, k))


def leva(t):
    for k, (y, w) in enumerate(((41, 19), (37, 16), (33, 13), (29, 9))):          # la cuffia di pelle, a soffietto
        t.o(20, y, w + 1, NERO, 4), t.o(20, y, w, c(ASFALTO, 7), 3), t.d.arc([20 - w, y - 3, 20 + w, y + 3], 180, 310, fill=c(ASFALTO, 13), width=1), t.r(20 + w * 0.4, y, w * 0.5, 2, c(ASFALTO, 4))
    t.p(NERO, (0, 40), (6, 40), (6, 43), (35, 43), (35, 40), (41, 40), (43, 46), (-2, 46)), t.r(1, 43, 40, 3, c(CROMO, 8)), t.r(1, 43, 40, 1, c(CROMO, 14)), t.r(4, 44, 2, 1, c(CROMO, 4)), t.r(36, 44, 2, 1, c(CROMO, 4))
    condotto(t, ((20, 27), (21, 21), (27, 16), (29, 8)), 7, CROMO, (12, 14, 15, 13, 10, 8, 5))
    for x, y in ((21, 23), (26, 17)):
        t.o(x, y, 1.4, c(ASFALTO, 2))
    t.r(24, 7, 11, 5, NERO), t.r(25, 7, 9, 4, c(CROMO, 7)), t.r(25, 7, 3, 4, c(CROMO, 12)), t.o(16, 5, 5, NERO), t.o(42, 5, 5, NERO), t.r(16, 0, 26, 11, NERO)
    t.tubo(14, 1, 30, 8, CROMO, (12, 15, 14, 12, 10, 8, 6, 4), True), t.o(15, 5, 3, c(CROMO, 9), 4), t.o(15, 4, 1.6, c(CROMO, 13), 2), t.r(24, 1, 2, 8, c(CROMO, 4)), t.r(34, 1, 2, 8, c(CROMO, 4)), t.r(28, 3, 4, 4, c(LUCI, 3)), t.r(28, 3, 4, 1, c(LUCI, 5))


def livrea(t):
    for y in (9, 32):
        t.r(7, y, 31, 8, NERO), t.r(8, y + 1, 29, 6, c(ASFALTO, 7))
    corpo = ((13, 1), (32, 1), (35, 5), (36, 14), (34, 20), (34, 27), (36, 32), (35, 41), (32, 45), (13, 45), (10, 41), (9, 32), (11, 27), (11, 20), (9, 14), (10, 5))
    t.p(c(MARE, 6), *corpo), t.p(c(VETRO, 7), (13, 1), (10, 5), (9, 14), (11, 20), (11, 27), (9, 32), (10, 41), (13, 45), (13, 30), (13, 14)), t.p(c(MARE, 4), (32, 1), (35, 5), (36, 14), (34, 20), (34, 27), (36, 32), (35, 41), (32, 45), (32, 30), (32, 14))
    t.p(NERO, (12, 14), (33, 14), (31, 20), (14, 20)), t.p(c(VETRO, 6), (13, 15), (32, 15), (30, 19), (15, 19)), t.p(NERO, (14, 30), (31, 30), (33, 35), (12, 35)), t.p(c(VETRO, 4), (15, 31), (30, 31), (32, 34), (13, 34)), t.l(16, 18, 19, 15, c(NEUTRO, 14)), t.l(12, 21, 12, 29, NERO), t.l(33, 21, 33, 29, NERO)
    for x in (17, 24):
        for y, h in ((1, 13), (20, 10), (36, 10)):
            t.r(x, y, 4, h, c(NEUTRO, 14)), t.r(x + 3, y, 1, h, c(NEUTRO, 11))
    t.r(11, 1, 4, 3, c(PAGLIA, 14)), t.r(30, 1, 4, 3, c(PAGLIA, 14)), t.r(11, 44, 5, 2, c(LUCI, 3)), t.r(29, 44, 5, 2, c(LUCI, 3)), t.r(5, 17, 6, 3, c(MARE, 8)), t.r(35, 17, 6, 3, c(MARE, 5)), t.l(9, 6, 9, 13, c(VETRO, 12))


def monoblocco(t):
    P = lambda x, y, q: (x + 22 * q, y - 13 * q)          # la profondità
    ch, me, sc, bu = c(TERRA, 13), c(TERRA, 10), c(TERRA, 7), c(TERRA, 5)
    t.p(bu, (22, 28), (19, 36), (19, 45), P(19, 45, 1), P(19, 36, 1), P(22, 28, 1)), t.p(sc, (22, 28), (19, 36), P(19, 36, 1), P(22, 28, 1))
    t.p(c(ASFALTO, 1), (7, 20), (11, 26), (15, 20), P(15, 20, 1), P(7, 20, 1)), t.p(sc, (7, 20), (11, 26), P(11, 26, 1), P(7, 20, 1))
    t.p(me, (0, 28), (7, 20), (11, 26), (15, 20), (22, 28), (19, 36), (19, 45), (3, 45), (3, 36))
    for a, b in (((0, 28), (7, 20)), ((15, 20), (22, 28))):
        t.p(c(CROMO, 11), a, b, P(*b, 1), P(*a, 1)), t.l(*a, *P(*a, 1), c(CROMO, 14)), t.l(*a, *b, c(CROMO, 14)), t.l(*b, *P(*b, 1), c(CROMO, 7))
        for k in range(4):
            x, y = P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.13 + k * 0.245)
            t.o(x, y, 2, c(CROMO, 5), 2), t.r(x - 1, y - 1, 3, 3, NERO)
    t.o(11, 31, 2.6, NERO), t.o(11, 31, 1.4, c(CROMO, 10)), t.o(11, 40, 5.4, NERO), t.o(11, 40, 4.4, c(CROMO, 7)), t.d.arc([7, 36, 15, 44], 180, 330, fill=c(CROMO, 13), width=1), t.o(11, 40, 1.6, NERO), t.l(3, 36, 3, 45, ch), t.l(0, 28, 3, 36, ch)
    for k in range(3):
        x, y = P(21, 38, 0.2 + k * 0.29)
        t.o(x, y, 2, c(PAGLIA, 8)), t.o(x, y - 0.4, 1, c(PAGLIA, 13))


def olio(t):
    t.tubo(4, 10, 27, 34, PAGLIA, (8, 10, 12, 13, 12, 11, 10, 9, 8, 7, 6)), t.tubo(4, 19, 27, 15, LUCI, (2, 3, 4, 5, 4, 3, 3, 3, 2, 2, 1)), t.o(17.5, 26, 7, NERO), t.o(17.5, 26, 6, c(NEUTRO, 14)), t.p(c(TERRA, 5), (17, 20), (18, 20), (21, 26), (21, 28), (19, 30), (16, 30), (14, 28), (14, 26)), t.r(16, 26, 1, 3, c(TERRA, 11))
    t.o(17.5, 44, 13, c(CROMO, 6), 2), t.o(17.5, 10, 13.4, c(CROMO, 7), 3.6), t.o(17.5, 9, 13.4, c(CROMO, 13), 3.6), t.o(17.5, 9, 11, c(CROMO, 9), 2.4), t.r(4, 18, 27, 1, NERO), t.r(4, 34, 27, 1, NERO)
    condotto(t, ((18, 9), (24, 5), (31, 3), (36, 6)), 6, CROMO, (13, 15, 12, 9, 6)), t.p(NERO, (12, 4), (22, 2), (23, 10), (13, 11)), t.p(c(CROMO, 10), (13, 5), (21, 3), (22, 9), (14, 10)), t.p(c(CROMO, 14), (13, 5), (21, 3), (21, 5), (13, 7))
    t.p(NERO, (38, 11), (45, 24), (45, 30), (41, 34), (36, 34), (32, 30), (32, 24)), t.p(c(PAGLIA, 9), (38, 13), (44, 25), (44, 29), (41, 33), (36, 33), (33, 29), (33, 25)), t.p(c(PAGLIA, 12), (38, 13), (36, 25), (36, 30), (34, 29), (34, 25)), t.r(35, 26, 2, 4, c(NEUTRO, 15))
    t.r(37, 38, 3, 4, c(PAGLIA, 10)), t.r(37, 38, 1, 4, c(PAGLIA, 13))


def pomello(t):
    t.tubo(17, 36, 11, 9, CROMO, (6, 11, 14, 12, 9, 7, 5))
    for y in range(38, 45, 2):
        t.r(17, y, 11, 1, c(CROMO, 4))
    t.r(14, 34, 17, 4, NERO), t.tubo(15, 34, 15, 3, CROMO, (8, 13, 15, 12, 9, 6))
    t.o(22, 18, 18.4, c(NEUTRO, 13)), t.d.pieslice([4, 0, 40, 36], 0, 80, fill=c(NEUTRO, 10)), t.o(20.5, 16.5, 16, c(NEUTRO, 14)), t.d.arc([4, 0, 40, 36], 20, 90, fill=c(NEUTRO, 8), width=2), t.o(12, 7, 3, c(NEUTRO, 15), 2)
    for x in (14, 22, 30):
        t.r(x - 1, 11, 2, 14 if x < 30 else 8, c(LUCI, 2))
    t.r(13, 17, 18, 2, c(LUCI, 2))
    for s, x, y in (("1", 14, 3), ("3", 22, 3), ("2", 14, 26), ("4", 22, 26), ("R", 30, 3)):
        t.testo(s, x, y, c(ASFALTO, 3), 0, True)


def pressione(t):
    condotto(t, ((24, 34), (25, 41), (33, 44), (40, 40), (40, 30)), 4, ASFALTO, (13, 9, 6, 4))
    t.r(35, 14, 10, 17, NERO), t.tubo(36, 21, 8, 9, PAGLIA, (8, 13, 12, 9, 6)), t.p(c(CROMO, 11), (34, 14), (44, 14), (44, 20), (36, 20)), t.p(c(CROMO, 14), (34, 14), (44, 14), (44, 16), (35, 16)), t.r(33, 13, 3, 6, c(CROMO, 7)), t.r(36, 24, 8, 1, c(PAGLIA, 5))
    t.r(20, 32, 6, 5, NERO), t.r(21, 32, 5, 4, c(PAGLIA, 9)), t.o(17, 17, 17.4, NERO), t.o(17, 17, 16.4, c(PAGLIA, 9)), t.anello(17, 17, 16.4, c(PAGLIA, 13)), t.anello(17, 17, 14.4, c(PAGLIA, 6)), t.o(17, 17, 13.4, c(NEUTRO, 14)), t.d.arc([5, 5, 29, 29], 135, 200, fill=c(LUCI, 3), width=3), t.d.arc([5, 5, 29, 29], 200, 330, fill=c(CIPRESSO, 8), width=3), t.d.arc([5, 5, 29, 29], 330, 45, fill=c(LUCI, 3), width=3)
    for i in range(10):
        a = radians(135 + i * 30)
        t.l(17 + 9 * cos(a), 17 + 9 * sin(a), 17 + 12.4 * cos(a), 17 + 12.4 * sin(a), NERO)
    t.l(14, 21, 24, 9, NERO, 2), t.l(17, 17, 24, 9, c(LUCI, 3), 1), t.o(17, 17, 2.6, NERO), t.r(16, 16, 2, 2, c(PAGLIA, 12)), t.r(13, 24, 9, 2, c(ASFALTO, 5))


def punterie(t):
    for i, a in enumerate((-100, -78, -56, -34, -12)):          # le lamelle, ognuna con il suo spessore
        g = giro(10, 33, a)
        t.p(NERO, g(0, -4), g(31, -5), g(34, -2), g(34, 2), g(31, 5), g(0, 4)), t.p(c(CROMO, (13, 10, 14, 9, 12)[i]), g(0, -3), g(31, -4), g(33, -2), g(33, 2), g(31, 4), g(0, 3)), t.l(*g(4, -3), *g(31, -4), c(CROMO, 15)), t.l(*g(4, 3), *g(31, 4), c(CROMO, 6))
        X, Y = g(27, 0)
        t.r(X - 1, Y - 1, 3, 3, c(LUCI, 3))
    g = giro(10, 33, 135)
    t.p(NERO, g(16, -5), g(16, 5), g(-6, 6), g(-6, -6)), t.p(c(LUCI, 3), g(15, -4), g(15, 4), g(-5, 5), g(-5, -5)), t.p(c(LUCI, 5), g(15, 4), g(15, 2), g(-5, 3), g(-5, 5)), t.o(10, 33, 4, NERO), t.o(10, 33, 3, c(PAGLIA, 11)), t.r(9, 32, 2, 2, c(PAGLIA, 5))
    t.r(33, 36, 6, 9, NERO), t.tubo(34, 37, 4, 8, CROMO, (13, 15, 9, 6)), t.p(NERO, (21, 34), (31, 31), (42, 33), (45, 39), (33, 38), (20, 42)), t.p(c(TERRA, 9), (22, 35), (31, 32), (41, 34), (43, 38), (33, 37), (21, 40)), t.l(22, 35, 31, 32, c(TERRA, 13)), t.l(31, 32, 41, 34, c(TERRA, 13)), t.o(30, 35, 1.6, c(CROMO, 13))


def ridotta(t):
    t.o(22, 22, 21.4, c(CROMO, 7)), t.anello(22, 22, 21.4, c(CROMO, 12), None, 1), t.o(22, 22, 17.6, NERO)
    for i in range(30):          # la corona, con i denti all'interno
        a = i * pi / 15
        t.p(c(CROMO, 9), *[(22 + q * cos(a + d), 22 + q * sin(a + d)) for q, d in ((18.6, -0.075), (15.6, -0.03), (15.6, 0.03), (18.6, 0.075))])
    t.anello(22, 22, 19, c(CROMO, 5)), t.d.arc([1, 1, 43, 43], 190, 300, fill=c(CROMO, 14), width=2)
    t.p(c(LUCI, 2), *[(22 + 13 * cos(-pi / 2 + k * 2 * pi / 3 + d), 22 + 13 * sin(-pi / 2 + k * 2 * pi / 3 + d)) for k in range(3) for d in (-0.32, 0.32)])
    for k in range(3):
        a = -pi / 2 + k * 2 * pi / 3
        x, y = 22 + 10.4 * cos(a), 22 + 10.4 * sin(a)
        t.o(x, y, 6.4, NERO), dentata(t, x, y, 5.8, 11, 1.6, c(CROMO, 14), c(CROMO, 11), c(CROMO, 8), 0.36)
    t.o(22, 22, 6.4, NERO), dentata(t, 22, 22, 5.8, 11, 1.6, c(PAGLIA, 13), c(PAGLIA, 10), c(PAGLIA, 7), 0.34)


def ruote(t):
    for d in range(9, 0, -1):
        t.o(18 + d, 22, 17, c(CROMO, 5 if d < 8 else 9), 21.4)
    t.o(18, 22, 18, NERO, 22), t.o(18, 22, 17.4, c(CROMO, 11), 21.4), t.d.arc([1, 1, 35, 43], 150, 300, fill=c(CROMO, 15), width=2), t.d.arc([1, 1, 35, 43], 330, 110, fill=c(CROMO, 7), width=2), t.o(18, 22, 14, c(CROMO, 6), 18), t.o(18, 22, 13, NERO, 17)
    P = lambda q, a: (18 + 14 * q * cos(a), 22 + 18 * q * sin(a))
    for i in range(5):
        a = -pi / 2 + i * 2 * pi / 5
        t.p(NERO, P(0.2, a - 1.3), P(0.98, a - 0.33), P(0.98, a + 0.33), P(0.2, a + 1.3)), t.p(c(ASFALTO, 10), P(0.2, a - 1.2), P(0.95, a - 0.24), P(0.95, a + 0.24), P(0.2, a + 1.2)), t.p(c(ASFALTO, 13), P(0.2, a - 1.2), P(0.95, a - 0.24), P(0.95, a - 0.08), P(0.1, a)), t.l(*P(0.4, a), *P(0.95, a), c(ASFALTO, 7))
    t.o(18, 22, 6.4, NERO, 8.4), t.o(18, 22, 5.6, c(ASFALTO, 11), 7.6)
    for i in range(5):
        x, y = P(0.29, -pi / 2 + (i + 0.5) * 2 * pi / 5)
        t.r(x - 1, y - 1, 3, 3, c(PAGLIA, 10)), t.r(x - 1, y - 1, 2, 1, c(PAGLIA, 14))
    t.o(18, 22, 2, c(CROMO, 14), 2.6), t.o(18, 22, 1, c(LUCI, 3), 1)


def seconda(t):
    t.p(NERO, (17, 0), (46, 0), (46, 32), (30, 32), (17, 20)), t.p(c(CIPRESSO, 8), (18, 1), (45, 1), (45, 31), (31, 31), (18, 19)), t.r(18, 1, 28, 2, c(CIPRESSO, 12)), t.r(18, 1, 2, 18, c(CROMO, 13)), t.r(20, 1, 1, 18, c(CROMO, 7))
    for x in range(25, 43, 4):          # le feritoie del cofano
        t.p(c(CIPRESSO, 4), (x, 7), (x + 2, 7), (x + 1, 19), (x - 1, 19)), t.l(x + 2, 7, x + 1, 19, c(CIPRESSO, 12))
    t.o(17, 35, 10.4, NERO), t.o(17, 35, 9.4, c(ASFALTO, 7)), t.anello(17, 35, 9.4, c(ASFALTO, 10)), t.anello(17, 35, 6.4, c(NEUTRO, 14)), t.o(17, 35, 5.4, c(LUCI, 3))
    for i in range(6):
        t.l(17, 35, 17 + 5 * cos(i * pi / 3), 35 + 5 * sin(i * pi / 3), c(LUCI, 1))
    t.o(17, 35, 2, c(CROMO, 13))
    fuori, dentro = ((0, 37), (1, 28), (6, 20), (14, 16), (23, 17), (30, 23), (36, 33), (45, 37)), ((45, 42), (34, 39), (28, 30), (22, 25), (15, 24), (9, 27), (6, 32), (5, 38))
    t.p(NERO, *[(x, y - 1) for x, y in fuori], *[(x - 0, y + 1) for x, y in dentro]), t.p(c(PAGLIA, 13), *fuori, *dentro), t.p(c(PAGLIA, 9), (2, 38), (4, 30), (8, 24), (15, 21), (22, 22), (29, 28), (35, 37), (45, 41), *dentro)
    condotto(t, fuori, 1.6, NEUTRO, (15, 15), None), condotto(t, ((3, 37), (4, 30), (8, 23), (15, 20), (23, 21), (30, 27), (36, 36), (45, 40)), 1.4, LUCI, (3, 3), None)
    t.o(8, 10, 7.4, NERO), t.o(8, 10, 6.4, c(CROMO, 9)), t.anello(8, 10, 6.4, c(CROMO, 14)), t.o(7, 10, 4, c(PAGLIA, 14)), t.l(5, 11, 8, 8, c(NEUTRO, 15), 2), t.r(10, 16, 3, 4, c(CROMO, 7))


def sedili(t):
    for x in (9, 32):
        t.r(x, 38, 4, 7, c(CROMO, 7)), t.r(x, 38, 1, 7, c(CROMO, 13))
    t.r(5, 43, 35, 2, c(CROMO, 5)), t.r(5, 43, 35, 1, c(CROMO, 10))
    t.p(NERO, (13, 0), (32, 0), (37, 4), (39, 26), (6, 26), (8, 4)), t.p(c(LUCI, 1), (14, 1), (31, 1), (36, 5), (38, 26), (7, 26), (9, 5)), t.p(c(NEUTRO, 13), (14, 1), (31, 1), (36, 5), (37, 16), (35, 16), (34, 6), (30, 3), (15, 3), (11, 6), (10, 16), (8, 16), (9, 5))
    for k in range(6):          # i cannelloni
        x = 11 + k * 4
        t.r(x, 5 if 0 < k < 5 else 7, 4, 20, c(LUCI, 3)), t.r(x, 5 if 0 < k < 5 else 7, 1, 20, c(LUCI, 5)), t.r(x + 3, 5 if 0 < k < 5 else 7, 1, 20, c(LUCI, 2))
    t.r(11, 11, 24, 1, c(LUCI, 1))
    t.p(NERO, (6, 23), (39, 23), (44, 33), (44, 39), (40, 42), (5, 42), (1, 39), (1, 33)), t.p(c(NEUTRO, 13), (7, 24), (38, 24), (43, 33), (2, 33)), t.p(c(LUCI, 1), (2, 34), (43, 34), (43, 38), (39, 41), (6, 41), (2, 38))
    for k in range(7):
        xa, xb = 9 + k * 4, 5 + k * 5
        t.p(c(LUCI, 3), (xa, 25), (xa + 3, 25), (xb + 4, 32), (xb, 32)), t.l(xa, 25, xb, 32, c(LUCI, 5)), t.r(xb, 34, 4, 6, c(LUCI, 2)), t.r(xb, 34, 1, 6, c(LUCI, 4))
    t.r(2, 33, 42, 1, c(NEUTRO, 14))


def serbatoio(t):
    for x in (9, 31):
        t.p(c(CROMO, 5), (x - 1, 34), (x + 6, 34), (x + 8, 44), (x - 3, 44)), t.r(x - 3, 42, 12, 2, c(CROMO, 10))
    t.o(6, 25, 6, c(CROMO, 7), 13), t.o(39, 25, 6, c(CROMO, 5), 13), t.tubo(6, 12, 33, 27, CROMO, (7, 10, 13, 15, 15, 13, 12, 11, 10, 9, 8, 7, 5, 4, 5, 7), True), t.d.arc([0, 12, 12, 38], 100, 260, fill=c(CROMO, 13), width=1), t.o(5, 22, 2.4, c(CROMO, 12), 6)
    for x in (12, 31):
        t.r(x - 1, 11, 5, 29, NERO), t.tubo(x, 11, 3, 29, PAGLIA, (12, 9, 7)), t.r(x - 1, 36, 5, 3, c(CROMO, 9)), t.r(x - 1, 36, 5, 1, c(CROMO, 14))
    t.r(16, 5, 14, 8, NERO), t.tubo(17, 8, 12, 5, CROMO, (6, 12, 14, 10, 7, 5)), t.o(23, 7, 8, NERO, 3.6), t.o(23, 6, 7, c(LUCI, 2), 3), t.o(23, 5, 7, c(LUCI, 3), 2.6), t.r(20, 1, 7, 4, NERO), t.r(21, 2, 5, 3, c(LUCI, 5)), t.l(17, 5, 22, 3, c(LUCI, 5))
    t.p(NERO, (23, 17), (29, 26), (29, 29), (26, 32), (21, 32), (18, 29), (18, 26)), t.p(c(LUCI, 3), (23, 19), (28, 27), (28, 29), (25, 31), (21, 31), (19, 29), (19, 27)), t.p(c(LUCI, 5), (23, 19), (21, 27), (21, 30), (19, 29), (19, 27))
    condotto(t, ((44, 31), (45, 37), (40, 41), (40, 46)), 3, LUCI, (5, 3, 2))


def servizi(t):
    t.r(1, 1, 43, 43, NERO), t.r(2, 2, 41, 41, c(TERRA, 5)), t.r(2, 2, 41, 2, c(TERRA, 9)), t.r(2, 2, 2, 41, c(TERRA, 7)), t.r(2, 41, 41, 2, c(TERRA, 3)), t.r(41, 4, 2, 37, c(TERRA, 3))
    for x in (5, 24):          # le bocchette, con l'aria fredda che esce
        t.r(x, 6, 16, 11, NERO), t.cornice(x, 6, 16, 11, c(CROMO, 13)), t.r(x, 16, 16, 1, c(CROMO, 7))
        for k in range(3):
            t.r(x + 2, 8 + k * 3, 12, 2, c(CROMO, 9)), t.r(x + 2, 8 + k * 3, 12, 1, c(CROMO, 13))
        t.r(x + 7, 7, 2, 9, c(CROMO, 5))
        for k in range(3):
            t.r(x + 2 + k * 5, 18, 2, 3, c(MARE, 12)), t.r(x + 3 + k * 5, 20, 2, 3, c(MARE, 12))
    t.r(5, 24, 35, 10, NERO), t.r(6, 25, 33, 8, c(CROMO, 10)), t.r(6, 25, 33, 1, c(CROMO, 14)), t.r(8, 27, 29, 4, c(PAGLIA, 12)), t.r(8, 27, 29, 1, c(PAGLIA, 14))
    for x in range(10, 36, 3):
        t.r(x, 29, 1, 2, c(TERRA, 3))
    t.r(26, 26, 2, 6, c(LUCI, 3))
    for x in (9, 36):
        t.o(x, 37, 4.4, NERO), t.o(x, 37, 3.4, c(CROMO, 9)), t.o(x - 0.6, 36, 1.6, c(CROMO, 14))
    for k in range(5):          # i cinque tasti
        t.r(14 + k * 4, 35, 3, 5, NERO), t.r(14 + k * 4, 35, 3, 4, c(NEUTRO, 13 if k != 2 else 9)), t.r(14 + k * 4, 38, 3, 1, c(NEUTRO, 8))


def servosterzo(t):
    condotto(t, ((30, 10), (36, 5), (42, 9), (42, 20)), 4, ASFALTO, (13, 9, 6, 4)), condotto(t, ((34, 30), (41, 32), (41, 45)), 5, ASFALTO, (13, 10, 7, 5)), t.r(38, 36, 7, 3, c(CROMO, 9)), t.r(38, 36, 7, 1, c(CROMO, 14)), t.r(39, 17, 7, 4, c(PAGLIA, 9)), t.r(39, 17, 7, 1, c(PAGLIA, 13))
    t.p(NERO, (14, 8), (32, 6), (38, 12), (38, 34), (31, 41), (14, 40)), t.p(c(MARE, 7), (15, 9), (31, 7), (37, 13), (37, 33), (30, 40), (15, 39)), t.p(c(MARE, 11), (15, 9), (31, 7), (37, 13), (34, 13), (30, 10), (15, 12)), t.p(c(MARE, 4), (37, 26), (37, 33), (30, 40), (15, 39), (15, 36), (29, 36), (34, 31)), t.r(29, 15, 6, 9, c(PAGLIA, 11)), t.r(29, 15, 6, 2, c(PAGLIA, 13)), t.r(30, 19, 4, 1, c(PAGLIA, 5)), t.r(30, 21, 4, 1, c(PAGLIA, 5))
    t.r(20, 1, 9, 9, NERO), t.r(21, 3, 7, 6, c(CROMO, 8)), t.r(21, 3, 2, 6, c(CROMO, 13)), t.r(19, 1, 11, 3, c(CROMO, 11)), t.r(19, 1, 11, 1, c(CROMO, 15))
    for d, k in ((6, 6), (5, 9), (4, 4), (3, 2), (2, 4), (1, 10)):          # la gola della puleggia
        t.o(11 + d, 25, 9.4, c(CROMO, k), 14.6)
    t.o(11, 25, 10.4, NERO, 15.6), t.o(11, 25, 9.4, c(CROMO, 9), 14.6), t.d.arc([2, 10, 20, 40], 150, 310, fill=c(CROMO, 14), width=2), t.o(11, 25, 6, c(CROMO, 6), 10)
    for i in range(4):
        a = i * pi / 2 + 0.6
        t.o(11 + 4 * cos(a), 25 + 6.8 * sin(a), 1.4, NERO, 2)
    t.o(11, 25, 2.4, c(CROMO, 13), 3.4), t.o(11, 25, 1, c(LUCI, 3), 1.4)


def statuina(t):
    t.r(5, 40, 35, 5, NERO), t.r(6, 41, 33, 3, c(PAGLIA, 9)), t.r(6, 41, 33, 1, c(PAGLIA, 13)), condotto(t, ((34, 38), (41, 34), (40, 26)), 4, TERRA, (12, 9, 7))
    t.p(NERO, (15, 21), (30, 21), (37, 32), (37, 41), (8, 41), (9, 32)), t.p(c(TERRA, 9), (16, 22), (29, 22), (36, 32), (36, 40), (9, 40), (10, 32)), t.p(c(TERRA, 7), (27, 22), (29, 22), (36, 32), (36, 40), (27, 40), (30, 33)), t.p(c(NEUTRO, 13), (17, 25), (26, 25), (27, 36), (16, 36)), t.p(c(TERRA, 12), (12, 30), (16, 24), (15, 38), (11, 38))
    for x in (9, 23):
        t.r(x, 35, 11, 6, NERO), t.r(x + 1, 36, 9, 4, c(TERRA, 11)), t.r(x + 1, 38, 9, 2, c(NEUTRO, 13)), t.r(x + 4, 38, 1, 2, c(TERRA, 4)), t.r(x + 7, 38, 1, 2, c(TERRA, 4))
    t.r(15, 20, 14, 4, NERO), t.r(15, 20, 14, 3, c(LUCI, 3)), t.r(15, 20, 14, 1, c(LUCI, 5)), t.o(22, 25, 2.4, c(PAGLIA, 12))
    t.o(21, 11, 13.4, NERO, 11), t.o(21, 11, 12.4, c(TERRA, 9), 10), t.o(17, 6, 6, c(TERRA, 12), 3.4)          # la testa, che fa sì
    t.p(NERO, (6, 3), (12, 2), (13, 14), (10, 21), (5, 18)), t.p(c(TERRA, 5), (7, 4), (11, 3), (12, 14), (10, 20), (6, 17)), t.l(7, 5, 6, 16, c(TERRA, 8)), t.p(NERO, (30, 2), (36, 3), (37, 18), (33, 21), (29, 14)), t.p(c(TERRA, 5), (31, 3), (35, 4), (36, 17), (33, 20), (30, 14))
    t.o(21, 16, 7.4, c(NEUTRO, 13), 5), t.p(NERO, (17, 12), (25, 12), (23, 15), (19, 15)), t.r(18, 12, 3, 1, c(NEUTRO, 12)), t.r(21, 15, 1, 3, NERO), t.l(17, 19, 21, 18, NERO), t.l(21, 18, 25, 19, NERO), t.r(20, 19, 4, 3, c(LUCI, 4))
    for x in (15, 25):
        t.o(x, 8, 2.6, c(NEUTRO, 15), 3), t.r(x, 7, 2, 4, NERO)
    for s, x in ((-1, 2), (1, 40)):          # il dondolio
        t.p(c(CROMO, 13), (x, 4), (x + s * 2, 8), (x + s * 2, 12), (x, 16), (x + s, 12), (x + s, 8))


def sterzo(t):
    condotto(t, ((24, 18), (33, 9), (44, -2)), 5, CROMO, (12, 14, 10, 7, 5), liscia=False)
    g = giro(34, 8, -45)
    t.p(NERO, g(-4, -7), g(4, -7), g(4, 7), g(-4, 7)), t.p(c(LUCI, 3), g(-3, -6), g(3, -6), g(3, 6), g(-3, 6)), t.p(c(LUCI, 5), g(-3, -6), g(3, -6), g(3, -3), g(-3, -3)), t.l(*g(0, -6), *g(0, 6), c(LUCI, 1), 2)
    t.p(NERO, (6, 13), (21, 10), (31, 16), (32, 29), (24, 35), (7, 34), (2, 26)), t.p(c(CROMO, 8), (7, 14), (21, 11), (30, 17), (31, 28), (23, 34), (8, 33), (3, 26)), t.p(c(CROMO, 12), (7, 14), (21, 11), (30, 17), (27, 18), (20, 14), (8, 17)), t.p(c(CROMO, 5), (31, 24), (31, 28), (23, 34), (8, 33), (6, 30), (22, 30))
    t.o(16, 23, 8, NERO, 7), t.o(16, 23, 7, c(CROMO, 10), 6), t.d.arc([9, 17, 23, 29], 170, 320, fill=c(CROMO, 14), width=1), t.o(16, 23, 2.4, c(PAGLIA, 11)), t.r(15, 22, 3, 1, c(PAGLIA, 5))
    for x, y in ((10, 22), (21, 22), (13, 27), (19, 27), (13, 18), (19, 18)):
        t.r(x, y, 2, 2, c(CROMO, 4))
    t.r(9, 32, 10, 5, NERO), t.r(10, 32, 8, 4, c(CROMO, 6)), t.p(NERO, (8, 35), (19, 35), (22, 40), (17, 46), (6, 44)), t.p(c(TERRA, 9), (9, 36), (18, 36), (21, 40), (17, 45), (7, 43)), t.l(9, 36, 18, 36, c(TERRA, 13))
    condotto(t, ((15, 41), (30, 41), (45, 41)), 4, CROMO, (13, 11, 8, 5), liscia=False), t.r(27, 37, 10, 9, NERO), t.tubo(28, 38, 8, 7, PAGLIA, (12, 13, 11, 9, 8, 7, 5), True), t.r(31, 38, 2, 7, c(PAGLIA, 5)), t.o(14, 41, 4.4, NERO), t.o(14, 41, 3.4, c(CROMO, 12)), t.o(14, 41, 1.4, c(LUCI, 3))


def tetto(t):
    t.p(c(CROMO, 8), (0, 33), (45, 33), (45, 45), (0, 45)), t.r(0, 33, 46, 2, c(CROMO, 13)), t.r(0, 35, 46, 1, c(CROMO, 11)), t.r(0, 42, 46, 4, c(CROMO, 6)), t.r(24, 35, 1, 11, c(CROMO, 4)), t.r(12, 38, 6, 2, c(CROMO, 14)), t.r(12, 40, 6, 1, c(CROMO, 4))
    t.p(c(CROMO, 9), (1, 33), (10, 21), (36, 21), (45, 33)), t.p(c(CROMO, 13), (1, 33), (10, 21), (12, 21), (4, 33)), t.p(NERO, (5, 32), (12, 22), (23, 22), (23, 32)), t.p(NERO, (26, 32), (26, 22), (33, 22), (41, 32)), t.p(c(VETRO, 3), (7, 31), (13, 23), (22, 23), (22, 31)), t.p(c(VETRO, 3), (27, 31), (27, 23), (32, 23), (38, 31)), t.l(11, 30, 16, 25, c(NEUTRO, 14)), t.l(15, 30, 20, 25, c(NEUTRO, 14)), t.l(29, 30, 32, 26, c(NEUTRO, 14))
    t.p(NERO, (5, 23), (7, 17), (13, 12), (33, 12), (39, 17), (41, 23)), t.p(c(LUCI, 3), (6, 22), (8, 17), (13, 13), (33, 13), (38, 17), (40, 22)), t.p(c(LUCI, 5), (9, 16), (13, 13), (30, 13), (30, 15), (14, 15), (10, 18)), t.r(7, 20, 33, 2, c(LUCI, 2)), t.r(14, 17, 8, 1, c(NEUTRO, 15)), t.r(24, 17, 2, 1, c(NEUTRO, 15))
    for x, h in ((9, 4), (17, 7), (28, 5)):          # la vernice ancora bagnata cola sul vetro
        t.r(x - 1, 22, 5, h, NERO), t.r(x, 21, 3, h, c(LUCI, 3)), t.r(x, 21, 1, h, c(LUCI, 5)), t.r(x, 21 + h, 2, 1, c(LUCI, 2))
    g = giro(36, 8, -48)          # il pennello
    t.p(NERO, g(-12, -1), g(-9, -6), g(-1, -6), g(3, -3), g(14, -3), g(14, 3), g(3, 3), g(-1, 6), g(-9, 6)), t.p(c(PAGLIA, 9), g(3, -2), g(13, -2), g(13, 2), g(3, 2)), t.l(*g(3, -2), *g(13, -2), c(PAGLIA, 13)), t.p(c(CROMO, 9), g(-2, -5), g(2, -3), g(2, 3), g(-2, 5)), t.l(*g(-2, -5), *g(2, -3), c(CROMO, 14)), t.p(c(PAGLIA, 11), g(-3, -5), g(-6, -5), g(-6, 5), g(-3, 5)), t.p(c(LUCI, 3), g(-6, -5), g(-9, -5), g(-11, 0), g(-9, 5), g(-6, 5)), t.p(c(LUCI, 5), g(-6, -5), g(-9, -5), g(-10, -2), g(-6, -2))


def tiranti(t):
    g = giro(22, 22, -45)
    condotto(t, (g(-17, 0), g(9, 0)), 5, CROMO, (13, 11, 8, 5), liscia=False)
    for u in range(-15, 9, 2):          # il filetto
        t.l(*g(u - 1, -2), *g(u, 2), c(CROMO, 4))
    condotto(t, (g(-8, 0), g(5, 0)), 11, PAGLIA, (12, 14, 12, 10, 9, 8, 6), liscia=False), condotto(t, (g(-5, 0), g(2, 0)), 4, ASFALTO, (1, 1), None, False), condotto(t, (g(-5, 0), g(2, 0)), 2, CROMO, (13, 8), None, False)          # il registro, con la finestra
    condotto(t, (g(-11.4, 0), g(-9.6, 0)), 10, CROMO, (14, 12, 9, 7, 5), liscia=False)
    t.p(NERO, g(6, -4), g(9, -9), g(25, -9), g(25, -2), g(13, -2), g(13, 2), g(25, 2), g(25, 9), g(9, 9), g(6, 4))          # la forcella aperta, con il perno
    t.p(c(CROMO, 10), g(7, -3), g(10, -8), g(24, -8), g(24, -4), g(12, -4), g(11, 0), g(7, 0)), t.p(c(CROMO, 6), g(7, 0), g(11, 0), g(12, 4), g(24, 4), g(24, 8), g(10, 8), g(7, 3)), t.l(*g(10, -8), *g(24, -8), c(CROMO, 14), 2), t.l(*g(13, 5), *g(24, 5), c(CROMO, 11))
    condotto(t, (g(19, -11), g(19, 11)), 4, LUCI, (5, 3, 2), liscia=False)
    X, Y = g(-21, 0)
    t.o(X, Y, 7.4, NERO), t.o(X, Y, 6.4, c(CROMO, 9)), t.d.arc([X - 6, Y - 6, X + 6, Y + 6], 170, 320, fill=c(CROMO, 14), width=2), t.o(X, Y, 3.4, c(CROMO, 5)), t.o(X, Y, 2, NERO)


def valvole(t):
    t.r(9, 6, 7, 32, NERO), t.tubo(10, 1, 5, 38, CROMO, (9, 14, 12, 8, 5)), t.r(10, 4, 5, 1, c(CROMO, 4))
    t.p(NERO, (9, 30), (16, 30), (18, 36), (25, 40), (25, 45), (0, 45), (0, 40), (7, 36)), t.p(c(CROMO, 9), (10, 30), (15, 30), (17, 37), (24, 41), (1, 41), (8, 37)), t.p(c(CROMO, 14), (10, 30), (12, 30), (11, 38), (4, 41), (1, 41), (8, 37)), t.r(1, 41, 24, 3, c(CROMO, 10)), t.r(1, 41, 24, 1, c(CROMO, 14)), t.r(1, 43, 24, 1, c(CROMO, 6))
    for k in range(5):          # la molla
        y = 7 + k * 4.4
        t.l(4, y + 4, 21, y + 1, NERO, 5), t.l(4, y + 4, 21, y + 1, c(PAGLIA, 7), 3), t.l(4, y + 3, 21, y, c(PAGLIA, 12), 1)
    t.r(3, 3, 19, 5, NERO), t.r(4, 4, 17, 3, c(LUCI, 3)), t.r(4, 4, 17, 1, c(LUCI, 5)), t.r(10, 0, 5, 4, c(CROMO, 12)), t.r(3, 28, 19, 3, NERO), t.r(4, 28, 17, 2, c(CROMO, 8))
    t.tubo(33, 8, 4, 37, CROMO, (9, 14, 10, 6)), t.r(33, 40, 4, 1, c(CROMO, 3)), t.r(33, 8, 4, 16, c(TERRA, 9)), t.r(34, 8, 1, 16, c(TERRA, 13)), t.r(36, 8, 1, 16, c(TERRA, 6)), t.r(33, 24, 4, 2, c(CIELO, 4)), t.r(33, 26, 4, 2, c(MARE, 7))          # quella di scarico, brunita dal calore
    t.p(c(TERRA, 9), (25, 4), (44, 4), (39, 6), (37, 9), (36, 15), (33, 15), (32, 9), (30, 6)), t.p(c(TERRA, 13), (25, 4), (32, 4), (34, 9), (34, 15), (33, 15), (32, 9), (30, 6)), t.p(c(TERRA, 6), (44, 4), (39, 6), (37, 9), (36, 15), (36, 9), (38, 4)), t.r(25, 1, 20, 3, c(TERRA, 7)), t.r(25, 1, 20, 1, c(TERRA, 12)), t.r(28, 1, 8, 1, c(NEUTRO, 14))


def vetri(t):
    v = Tavola(t.w, t.h)
    v.p(1, (13, 9), (18, 7), (27, 7), (32, 9), (41, 33), (34, 36), (22, 37), (11, 36), (4, 33))
    m = v.arr() > 0
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    q = t.arr()
    cornice = allarga(m, 4)
    q[cornice] = c(CROMO, 8)
    q[cornice & (xx + yy * 0.42 < 25.5)], q[cornice & (yy < 5)], q[cornice & (xx - yy * 0.42 > 27.5)] = c(CROMO, 13), c(CROMO, 14), c(CROMO, 5)
    q[allarga(m, 1)] = NERO
    q[m] = c(MARE, 9)
    curva_ = yy + ((xx - 22.5) / 9.0) ** 2          # la fascia scura in alto segue la curva del vetro, con la scacchiera sul confine
    q[m & (curva_ < 18)], q[m & (curva_ < 13)] = c(MARE, 6), c(MARE, 4)
    q[m & (curva_ >= 17) & (curva_ < 19) & ((xx + yy) % 2 == 0)] = c(MARE, 6)
    t.metti(q)
    for x0, y0, x1, y1, w in ((11, 30, 20, 18, 2), (16, 31, 25, 19, 1), (29, 32, 35, 23, 2)):
        t.l(x0, y0, x1, y1, c(NEUTRO, 15), w)
    t.r(18, 9, 9, 5, NERO), t.r(19, 10, 7, 3, c(CROMO, 10)), t.r(19, 10, 7, 1, c(CROMO, 14))
    t.p(NERO, (0, 38), (11, 40), (34, 40), (45, 38), (45, 45), (0, 45)), t.p(c(LUCI, 2), (0, 39), (11, 41), (34, 41), (45, 39), (45, 45), (0, 45)), t.l(0, 39, 11, 41, c(LUCI, 5)), t.l(11, 41, 34, 41, c(LUCI, 5)), t.l(34, 41, 45, 39, c(LUCI, 4))
    for x0, x1 in ((12, 25), (28, 39)):          # i tergicristalli
        t.l(x0, 40, x1, 33, NERO, 4), t.l(x0, 40, x1, 33, c(CROMO, 12), 2), t.o(x0, 40, 2.4, NERO), t.o(x0, 40, 1.4, c(CROMO, 10))


def vite(t):
    t.r(1, 37, 31, 8, NERO), t.r(2, 38, 29, 6, c(CROMO, 7)), t.r(2, 38, 29, 1, c(CROMO, 13)), t.r(2, 43, 29, 1, c(CROMO, 4))          # il corpo in cui entra la vite
    t.r(10, 25, 12, 13, NERO), t.tubo(11, 25, 10, 13, CROMO, (7, 11, 14, 12, 9, 6))
    for k in range(5):          # la molla che la tiene ferma
        t.l(10, 28 + k * 2.4, 21, 27 + k * 2.4, c(PAGLIA, 12 if k % 2 else 9))
    t.r(6, 19, 20, 7, NERO), t.tubo(7, 20, 18, 5, PAGLIA, (8, 11, 14, 13, 11, 9, 7, 6)), t.o(16, 20, 9, c(PAGLIA, 12), 2.4), t.o(16, 20, 6, c(PAGLIA, 13), 1.4), t.l(12, 21, 20, 18, NERO, 2)
    condotto(t, ((17, 19), (27, 10)), 4, CROMO, (14, 11, 8, 5), liscia=False)
    g = giro(33, 5, 138)
    t.p(NERO, g(9, -4), g(9, 4), g(5, 6), g(-8, 7), g(-11, 4), g(-11, -4), g(-8, -7), g(5, -6)), t.p(c(LUCI, 3), g(8, -3), g(8, 3), g(5, 5), g(-8, 6), g(-10, 3), g(-10, -3), g(-8, -6), g(5, -5)), t.p(c(LUCI, 5), g(8, 3), g(5, 5), g(-8, 6), g(-10, 3), g(-8, 3), g(5, 2)), t.p(c(LUCI, 1), g(8, -3), g(5, -5), g(-8, -6), g(-10, -3), g(-8, -3), g(5, -2)), t.l(*g(5, 0), *g(-8, 0), c(LUCI, 1))
    t.d.arc([22, 17, 44, 39], 290, 110, fill=NERO, width=6), t.d.arc([23, 18, 43, 38], 295, 100, fill=c(CIPRESSO, 12), width=3), t.p(NERO, (34, 29), (34, 45), (24, 37)), t.p(c(CIPRESSO, 12), (33, 32), (33, 42), (26, 37))          # da che parte si gira


def volante(t):
    t.anello(22, 22, 21.4, c(TERRA, 8), None, 5), t.anello(22, 22, 21.4, c(TERRA, 5), None, 1), t.anello(22, 22, 17.4, c(TERRA, 5), None, 1), t.d.arc([2, 2, 42, 42], 185, 330, fill=c(TERRA, 12), width=2)
    for i in range(16):          # le giunte e i rivetti della corona di legno
        a = i * pi / 8 + 0.2
        t.o(22 + 19 * cos(a), 22 + 19 * sin(a), 0.6, c(PAGLIA, 14)) if i % 2 == 0 else t.l(22 + 17.4 * cos(a), 22 + 17.4 * sin(a), 22 + 20.6 * cos(a), 22 + 20.6 * sin(a), c(TERRA, 4))
    for a in (pi, 0, pi / 2):
        q = lambda r, v: (22 + r * cos(a) - v * sin(a), 23 + r * sin(a) + v * cos(a))
        t.p(NERO, q(4, -5), q(17, -4), q(17, 4), q(4, 5)), t.p(c(CROMO, 10), q(4, -4), q(17, -3), q(17, 3), q(4, 4)), t.l(*q(5, -4 if a != pi else 4), *q(17, -3 if a != pi else 3), c(CROMO, 14))
        for r in (9, 13):
            X, Y = q(r, 0)
            t.o(X, Y, 1.4, NERO)
    t.o(22, 23, 7.4, NERO), t.o(22, 23, 6.4, c(CROMO, 8)), t.anello(22, 23, 6.4, c(CROMO, 14)), t.o(22, 23, 4.4, c(LUCI, 2)), t.d.arc([18, 19, 26, 27], 180, 300, fill=c(LUCI, 5), width=1), t.r(20, 22, 5, 2, c(PAGLIA, 13)), t.r(20, 24, 2, 2, c(PAGLIA, 13)), t.r(23, 24, 2, 2, c(PAGLIA, 13))


def punto(t):
    t.r(1, 1, 43, 38, NERO), t.r(2, 2, 41, 36, c(CIPRESSO, 6)), t.r(2, 2, 41, 2, c(CIPRESSO, 11)), t.r(2, 2, 2, 36, c(CIPRESSO, 9)), t.r(41, 4, 2, 34, c(CIPRESSO, 4)), t.r(2, 36, 41, 2, c(CIPRESSO, 4))
    t.r(5, 6, 26, 24, NERO), t.r(6, 7, 24, 22, c(CROMO, 9)), t.r(6, 7, 24, 1, c(CROMO, 14)), t.o(17.5, 17.5, 10.6, NERO, 9.6), t.o(17.5, 17.5, 9.6, c(VERDE, 2), 8.6)
    for k in (12, 17, 22):
        t.r(9, k, 18, 1, c(VERDE, 4))
    onda = [(9, 20), (11, 20), (12, 10), (13, 23), (14, 17), (15, 20), (18, 20), (19, 11), (20, 23), (21, 17), (22, 20), (26, 20)]          # il secondario delle candele
    for a, b in zip(onda, onda[1:]):
        t.l(*a, *b, c(VERDE, 13))
    for y in (10, 18, 26):
        t.o(36, y, 3.4, NERO), t.o(36, y, 2.6, c(CROMO, 10)), t.r(36, y - 2, 1, 3, c(LUCI, 3))
    for k in range(4):
        t.r(6 + k * 6, 31, 5, 4, NERO), t.r(6 + k * 6, 31, 4, 3, c((LUCI, PAGLIA, NEUTRO, LUCI)[k], (3, 11, 13, 5)[k]))
    t.r(31, 31, 10, 4, c(PAGLIA, 11)), t.r(33, 32, 6, 1, c(TERRA, 4)), condotto(t, ((3, 34), (0, 40), (7, 44), (15, 43)), 2.6, LUCI, (5, 3), None), t.r(14, 41, 7, 5, NERO), t.r(15, 42, 6, 3, c(LUCI, 3)), t.r(20, 42, 3, 3, c(CROMO, 12))
    for x in (28, 38):
        t.o(x, 42, 3.4, NERO), t.o(x, 42, 2.4, c(ASFALTO, 9)), t.r(x, 42, 1, 1, c(CROMO, 14))


def diario(t):
    g = giro(20, 23, -7)
    t.p(NERO, g(-17, -20), g(18, -20), g(18, 21), g(-17, 21)), t.p(c(LUCI, 1), g(-15, -17), g(17, -17), g(17, 20), g(-15, 20)), t.p(c(NEUTRO, 10), g(-14, -18), g(16, -18), g(16, 18), g(-14, 18)), t.p(c(NEUTRO, 14), g(-14, -19), g(14, -19), g(14, 16), g(-14, 16))
    for k, fine in enumerate((11, 8, 10, 5)):          # le righe scritte e, sotto, il grafico
        t.l(*g(-8, -13 + k * 3), *g(fine, -13 + k * 3), c(ASFALTO, 7))
    t.l(*g(-8, 0), *g(-8, 12), c(MARE, 5)), t.l(*g(-8, 12), *g(12, 12), c(MARE, 5))
    punti = (g(-6, 10), g(-2, 6), g(2, 8), g(6, 3), g(11, 0))
    for a, b in zip(punti, punti[1:]):
        t.l(*a, *b, c(LUCI, 3), 2)
    for k in range(8):          # la spirale
        X, Y = g(-14, -17 + k * 4.8)
        t.o(X + 1, Y, 1.4, NERO), t.r(X - 4, Y - 1, 6, 2, c(CROMO, 8)), t.r(X - 4, Y - 1, 6, 1, c(CROMO, 14))
    p = giro(33, 30, -58)          # la matita
    t.p(NERO, p(-17, 0), p(-9, -4), p(19, -4), p(19, 4), p(-9, 4)), t.p(c(PAGLIA, 9), p(-9, -3), p(12, -3), p(12, 3), p(-9, 3)), t.p(c(PAGLIA, 13), p(-9, -3), p(12, -3), p(12, -1), p(-9, -1)), t.p(c(PAGLIA, 7), p(-9, 2), p(12, 2), p(12, 3), p(-9, 3)), t.p(c(LUCI, 14), p(-16, 0), p(-9, -3), p(-9, 3)), t.p(NERO, p(-17, 0), p(-13, -2), p(-13, 2)), t.p(c(CROMO, 11), p(12, -3), p(15, -3), p(15, 3), p(12, 3)), t.p(c(LUCI, 4), p(15, -3), p(18, -3), p(18, 3), p(15, 3))


def passo(t):
    """Il pulsante del Passo: la cima presa dal tramonto e la strada che scende a tornanti verso chi guarda, sempre più larga."""
    t.p(c(NUVOLE, 2), (1, 27), (9, 12), (13, 15), (21, 27)), t.p(c(NUVOLE, 5), (9, 12), (13, 15), (18, 24), (12, 20))          # la spalla dietro, in ombra
    t.p(c(NUVOLE, 3), (4, 31), (15, 15), (19, 11), (26, 1), (29, 5), (35, 12), (38, 18), (45, 29), (45, 32)), t.p(c(NUVOLE, 1), (4, 31), (15, 15), (17, 19), (14, 25), (18, 31))
    t.p(c(TERRA, 8), (26, 1), (29, 5), (35, 12), (38, 18), (45, 29), (45, 32), (30, 32), (27, 24), (30, 18), (25, 12))
    t.p(c(LUCI, 9), (29, 5), (35, 12), (38, 18), (45, 29), (39, 28), (34, 19), (30, 13))
    t.p(c(LUCI, 13), (26, 1), (29, 5), (35, 12), (33, 14), (30, 11), (28, 15), (25, 11)), t.p(c(PAGLIA, 15), (26, 1), (29, 5), (33, 10), (29, 9), (27, 11))
    t.p(c(NUVOLE, 9), (26, 1), (25, 11), (22, 9), (20, 13), (18, 12), (21, 8))          # la neve: calda al sole, viola in ombra
    t.p(c(CIPRESSO, 6), (0, 34), (8, 27), (20, 25), (33, 25), (45, 29), (45, 45), (2, 45), (0, 42)), t.p(c(VERDE, 7), (33, 25), (45, 29), (45, 36), (38, 33), (26, 29))
    t.p(c(CIPRESSO, 4), (0, 36), (9, 34), (15, 39), (10, 45), (2, 45), (0, 42))
    curva = [(27, 23.5, 0.9), (31, 25, 1.1), (30, 27, 1.4), (20, 28.4, 1.7), (12, 30.4, 2.1), (13, 33, 2.7), (25, 34.6, 3.2), (35, 36.8, 3.9), (34, 40.6, 4.8), (25, 43.2, 5.8), (19, 47, 7.2)]
    fila = []
    for i in range(len(curva) - 1):          # la curva passa per i punti senza spigoli (Catmull-Rom)
        a, b, d, e = (curva[min(len(curva) - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        for k in range(24):
            q = k / 24
            fila.append([0.5 * (2 * b[j] + (d[j] - a[j]) * q + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * q * q + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * q ** 3) for j in range(3)])
    for piu, giu, col in ((1.2, 1.1, c(CIPRESSO, 0)), (0.8, 0.0, c(NEUTRO, 14)), (-0.2, 0.0, c(ASFALTO, 7))):       # il ciglio scuro sotto, la riga bianca, l'asfalto
        for x, y, r in fila:
            t.o(x, y + giu * min(1, r / 3), max(0.6, r + piu), col, max(0.5, r * 0.52 + piu * 0.95))
    for i in range(96, len(fila), 1):        # la mezzeria gialla, a tratti, dove la strada è abbastanza larga
        x, y, r = fila[i]
        if i % 16 < 9:
            t.r(x, y, max(1, r * 0.34), 1, c(PAGLIA, 11))
    for x, y, h in ((5, 44, 17), (42, 45, 14)):          # due abeti a far da quinta: neri contro il prato, con il filo di sole a destra
        t.r(x, y - 1, 2, 2, c(TERRA, 5))
        for k in range(3):
            w, z = 2.4 + 1.3 * k, y - h + h * 0.30 * (k + 1)
            t.p(c(CIPRESSO, 1), (x - w, z), (x, z - h * 0.34), (x + w, z)), t.l(x + 1, z - h * 0.26, x + w, z, c(VERDE, 11))


# --- l'usato: il giornale, la revisione, i difetti e gli attrezzi del ferramenta

def giornale(t):
    g = giro(22, 24, -9)
    t.p(NERO, g(-19, -19), g(17, -19), g(17, 20), g(-19, 20)), t.p(c(NEUTRO, 8), g(-17, -16), g(16, -16), g(16, 18), g(-17, 18)), t.p(c(LUCI, 14), g(-18, -18), g(14, -18), g(14, 16), g(-18, 16))
    t.p(c(ASFALTO, 1), g(-15, -15), g(11, -15), g(11, -9), g(-15, -9))
    for k in range(6):          # la testata, bianca sul nero
        t.l(*g(-13 + k * 4, -13), *g(-13 + k * 4, -11), c(LUCI, 14), 2)
    t.p(c(LUCI, 4), g(-15, -6), g(-3, -6), g(-3, 3), g(-15, 3)), t.p(c(LUCI, 11), g(-15, -6), g(-3, -6), g(-3, -2), g(-15, -2))
    t.p(c(ASFALTO, 1), g(-14, 1), g(-13, -1), g(-11, -3), g(-7, -3), g(-5, -1), g(-4, 1)), t.o(*g(-12, 1), 1.4, c(CROMO, 12)), t.o(*g(-6, 1), 1.4, c(CROMO, 12))   # la foto: un'auto
    for k, fine in enumerate((11, 9, 11, 7)):
        t.l(*g(0, -5 + k * 3), *g(fine, -5 + k * 3), c(ASFALTO, 6))
    for k, fine in enumerate((-2, 11, 9)):
        t.l(*g(-15, 7 + k * 3), *g(fine, 7 + k * 3), c(ASFALTO, 6))
    X, Y = g(5, 9)
    for k in range(48):         # il giro di matita rossa attorno all'annuncio buono
        w = 2 * 3.14159 * k / 48
        t.o(X + 10 * cos(w), Y + 5.4 * sin(w) + 1.2 * cos(w), 1.1, c(LUCI, 3))


def revisione(t):
    t.p(NERO, (8, 6), (34, 6), (34, 43), (8, 43)), t.p(c(TERRA, 5), (9, 7), (33, 7), (33, 42), (9, 42)), t.r(9, 7, 24, 1, c(TERRA, 8)), t.r(9, 7, 1, 35, c(TERRA, 7))
    t.r(12, 11, 18, 29, c(NEUTRO, 14)), t.r(28, 11, 2, 29, c(NEUTRO, 11)), t.r(12, 38, 18, 2, c(NEUTRO, 11))
    t.p(NERO, (14, 3), (28, 3), (30, 11), (12, 11)), t.p(c(CROMO, 9), (15, 5), (27, 5), (28, 10), (14, 10)), t.r(15, 5, 12, 1, c(CROMO, 14)), t.o(21, 5, 2.6, NERO), t.o(21, 5, 1.4, c(CROMO, 12))
    for k, col in enumerate((c(CIPRESSO, 8), c(CIPRESSO, 8), c(LUCI, 3), c(CIPRESSO, 8))):
        y = 15 + k * 6
        t.l(21, y + 1, 27 - k % 2 * 2, y + 1, c(ASFALTO, 7))
        if k == 2:
            t.l(14, y - 1, 18, y + 3, col, 2), t.l(18, y - 1, 14, y + 3, col, 2)
        else:
            t.l(14, y + 1, 15, y + 3, col, 2), t.l(15, y + 3, 19, y - 1, col, 2)
    t.l(31, 34, 42, 45, NERO, 7), t.l(32, 35, 41, 44, c(TERRA, 4), 4), t.l(32, 34, 41, 43, c(TERRA, 8), 1)          # la lente
    t.o(27, 30, 10, NERO), t.o(27, 30, 9, c(CROMO, 9)), t.o(27, 30, 9 - 2, c(MARE, 9)), t.o(26, 29, 5.5, c(MARE, 11)), t.l(21, 28, 24, 25, c(MARE, 14), 2), t.o(31, 34, 1.5, c(MARE, 13))


def guasto(t):
    for k in range(9):          # un ingranaggio a cui manca un pezzo
        w = radians(40 * k + 8)
        if k in (8,):
            continue
        x, y = 22 + 17 * cos(w), 25 + 17 * sin(w)
        t.p(NERO, *[(x + 5.5 * cos(w + q), y + 5.5 * sin(w + q)) for q in (0.8, 2.4, 3.9, 5.5)])
    t.o(22, 25, 16.5, NERO)
    for k in range(8):
        w = radians(40 * k + 8)
        x, y = 22 + 17 * cos(w), 25 + 17 * sin(w)
        t.p(c(CROMO, 10 if w > 3 else 7), *[(x + 4 * cos(w + q), y + 4 * sin(w + q)) for q in (0.8, 2.4, 3.9, 5.5)])
    t.o(22, 25, 15, c(CROMO, 8)), t.o(20.5, 23, 12, c(CROMO, 10)), t.o(22, 25, 9.5, c(CROMO, 7)), t.o(22, 25, 6, NERO), t.o(22, 25, 4.5, c(ASFALTO, 2)), t.l(11, 16, 15, 12, c(CROMO, 14), 2)
    for a, b in (((24, 19), (28, 15)), ((28, 15), (27, 11)), ((27, 11), (33, 5)), ((28, 15), (33, 14))):   # la crepa
        t.l(*a, *b, NERO, 2)
    t.p(NERO, (33, 20), (46, 43), (20, 43)), t.p(c(PAGLIA, 10), (33, 23), (43, 41), (23, 41)), t.p(c(PAGLIA, 13), (33, 23), (34, 25), (25, 41), (23, 41)), t.p(NERO, (31, 28), (35, 28), (34, 35), (32, 35)), t.r(32, 37, 3, 3, NERO)


def torcia(t):
    t.p(c(PAGLIA, 13), (26, 14), (46, 0), (46, 26), (33, 23)), t.p(c(PAGLIA, 15), (27, 15), (46, 6), (46, 18), (32, 22))
    t.l(6, 41, 24, 23, NERO, 13), t.l(6, 41, 24, 23, c(LUCI, 2), 10), t.l(5, 38, 21, 22, c(LUCI, 5), 2), t.l(4, 36, 20, 20, c(LUCI, 3), 1)
    t.p(NERO, (19, 18), (26, 9), (38, 21), (29, 29)), t.p(c(CROMO, 9), (21, 18), (26, 11), (36, 21), (29, 27)), t.p(c(CROMO, 13), (21, 18), (26, 11), (28, 13), (23, 20)), t.p(c(PAGLIA, 14), (27, 12), (30, 11), (37, 18), (36, 21))
    for k in range(3):          # le zigrinature dell'impugnatura e il pulsante
        t.l(7 + k * 3, 35 - k * 3, 12 + k * 3, 40 - k * 3, c(LUCI, 1), 1)
    t.o(20, 27, 2.6, NERO), t.o(20, 27, 1.6, c(CROMO, 12)), t.l(2, 40, 7, 45, c(CROMO, 8), 2)


def calamita(t):
    def arco(r, col, largo):
        for k in range(61):
            w = radians(180 + 3 * k)
            t.o(23 + r * cos(w), 22 + r * sin(w), largo, col)
        for y in range(22, 37):
            t.o(23 - r, y, largo, col), t.o(23 + r, y, largo, col)
    arco(13, NERO, 6.4), arco(13, c(LUCI, 2), 5), arco(14.5, c(LUCI, 3), 3), arco(15.5, c(LUCI, 5), 0.9)
    for x in (10, 36):
        t.r(x - 6, 31, 13, 11, NERO), t.r(x - 5, 32, 11, 9, c(CROMO, 10)), t.r(x - 5, 32, 3, 9, c(CROMO, 14)), t.r(x + 3, 32, 3, 9, c(CROMO, 6))
    for x, y, s in ((3, 45, 1), (17, 45, -1), (29, 45, 1), (43, 45, -1)):   # le scintille dell'attrazione
        t.l(x, y - 2, x + s * 2, y, c(PAGLIA, 13)), t.l(x + s * 2, y, x, y + 1, c(PAGLIA, 13))
    t.p(NERO, (18, 38), (28, 38), (31, 42), (28, 46), (18, 46), (15, 42)), t.p(c(CROMO, 9), (19, 39), (27, 39), (29, 42), (27, 45), (19, 45), (17, 42)), t.o(23, 42, 2.2, NERO), t.r(19, 39, 8, 1, c(CROMO, 14))   # un dado, preso


def compressimetro(t):
    t.l(25, 32, 25, 38, NERO, 7), t.l(25, 32, 25, 38, c(PAGLIA, 8), 5), t.l(24, 32, 24, 38, c(PAGLIA, 13), 1)
    tubo = [(25, 38), (24, 43), (17, 45), (10, 42), (8, 35), (7, 28)]
    for largo, col in ((6, NERO), (4, c(ASFALTO, 4)), (1, c(ASFALTO, 9))):
        for a, b in zip(tubo, tubo[1:]):
            t.l(*a, *b, col, largo)
    t.r(3, 15, 9, 14, NERO), t.r(4, 16, 7, 12, c(CROMO, 10)), t.r(4, 16, 2, 12, c(CROMO, 14)), t.r(4, 20, 7, 1, c(CROMO, 5)), t.r(4, 23, 7, 1, c(CROMO, 5)), t.p(NERO, (4, 15), (11, 15), (9, 9), (6, 9)), t.p(c(ASFALTO, 5), (5, 15), (10, 15), (8, 10), (7, 10))
    t.o(27, 18, 16.5, NERO), t.o(27, 18, 15, c(LUCI, 3)), t.o(26, 17, 14, c(LUCI, 5)), t.o(27, 18, 12.5, c(NEUTRO, 14)), t.o(28, 19, 11.5, c(NEUTRO, 15))
    for k in range(11):
        w = radians(140 + 26 * k)
        t.l(27 + 10.5 * cos(w), 18 + 10.5 * sin(w), 27 + (7 if k % 5 == 0 else 8.5) * cos(w), 18 + (7 if k % 5 == 0 else 8.5) * sin(w), c(LUCI, 3) if k > 8 else c(ASFALTO, 3))
    t.l(27, 18, 27 + 9 * cos(radians(305)), 18 + 9 * sin(radians(305)), c(LUCI, 2), 2), t.o(27, 18, 2.4, NERO), t.o(26.5, 17.5, 1, c(CROMO, 13)), t.l(19, 9, 22, 7, c(NEUTRO, 15), 2)


def allarga(m, n=1):
    """La sagoma cresciuta di n pixel, spigoli compresi."""
    for _ in range(n):
        s = np.pad(m, 1)
        m = np.any([s[1 + a : s.shape[0] - 1 + a, 1 + b : s.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    return m

ICONE = [aspirazione, testate, camme, scarico, radiatore, frizione, cambio, ponte, differenziale, gomme, freni, assetto, peso, vernice, ripara, benzina, giornale, revisione, guasto, torcia, calamita, compressimetro]
# quelle nate con le officine di marca: passano anche da `senza_orfani`
MARCHE = [accensione, ala, altezza, ammortizzatori, anticipo, balestre, barra, batteria, boccole, borchie, campanatura, candele, carena, cerchi,
          cinghia, convergenza, crociere, cromature, dadi, disco, fasce, fascia, fianchi, filtro, galleggiante, getti, gommini, guarnizione,
          iniettori, leva, livrea, monoblocco, olio, pomello, pressione, punterie, ridotta, ruote, seconda, sedili, serbatoio, servizi, servosterzo,
          statuina, sterzo, tetto, tiranti, valvole, vetri, vite, volante, punto, diario, passo]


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
    # lo stesso sei con la corsa lunga: il blocco è più alto di quattro centimetri, e il manovellismo si vede tutto
    "slant_225": dict(B=86.4, S=104.8, L=170.2, D=271.3, laterali=False, blocco=(LUCI, 4), coperchio=(CROMO, 9), gradi=30),
    # il 426 Hemi: il basamento alto del 440, ma teste sue, con le valvole contrapposte sulla cupola e i coperchi larghi e neri
    "mopar_426": dict(B=107.95, S=95.25, L=174.3, D=272.3, laterali=False, blocco=(TERRA, 10), coperchio=(ASFALTO, 5), emisferica=True),
    # il primo small-block Chevrolet: arancio dappertutto, coperchi di lamiera compresi
    "chevrolet_265": dict(B=95.25, S=76.2, L=144.8, D=229.2, laterali=False, blocco=(LUCI, 6), coperchio=(LUCI, 5)),
    # il 348 e il 409, serie W: il blocco è tagliato a 16 gradi, la testa è piatta e lo scoppio avviene nel cilindro, sopra un pistone a due falde
    "chevrolet_348": dict(B=104.8, S=82.55, L=155.7, D=243.8, laterali=False, blocco=(LUCI, 6), coperchio=(NEUTRO, 9), inclinato=16),
    "mopar_350": dict(B=103.2, S=85.7, L=161.5, D=253.5, laterali=False, blocco=(PAGLIA, 7), coperchio=(PAGLIA, 9)),
    "pontiac_389": dict(B=103.2, S=95.25, L=168.3, D=260.1, laterali=False, blocco=(MARE, 9), coperchio=(CROMO, 12)),
    # lo Stovebolt: un sei in linea diritto, alto e stretto, tutto grigio, con i collettori uno sopra l'altro dalla stessa parte
    "chevrolet_216": dict(B=88.9, S=95.25, L=173.0, D=262, laterali=False, blocco=(NEUTRO, 7), coperchio=(NEUTRO, 9), gradi=0, flangia=(104, -184)),
    # il sei piccolo della Falcon: corto e quadro, con il collettore d'aspirazione fuso insieme alla testa, un ceppo lungo tutto il motore
    "ford_170": dict(B=88.9, S=74.7, L=120.1, D=198, laterali=False, blocco=(ASFALTO, 7), coperchio=(LUCI, 3), gradi=0, ceppo=True, flangia=(82, -168)),
    # il Rocket: coperchi larghi e piatti tenuti da due galletti, bilancieri su un alberino
    "oldsmobile_303": dict(B=95.25, S=87.3, L=168.3, D=246, laterali=False, blocco=(VERDE, 6), coperchio=(VERDE, 7), piatto=True),
    # il big block Chevrolet: le valvole «a porcospino», ognuna inclinata per conto suo verso il suo condotto
    "chevrolet_396": dict(B=104.0, S=95.5, L=155.8, D=248.9, laterali=False, blocco=(LUCI, 6), coperchio=(CROMO, 12), porcospino=True),
    # la famiglia FE: il collettore d'aspirazione è così largo che i coperchi gli si appoggiano sopra, e le aste ci passano attraverso
    # l'Y-block Ford: il basamento scende ben sotto l'albero, ed è la gamba della Y; i condotti d'aspirazione entrano nella testa uno sopra l'altro
    "ford_312": dict(B=96.5, S=87.4, L=158.9, D=247.6, laterali=False, blocco=(LUCI, 4), coperchio=(CROMO, 11), gonna=38, impilati=True, alette=True, dadi=True),
    # il suo primo anno, sulla Mercury: corsa più corta, due verdi, coperchi di lamiera
    "mercury_256": dict(B=92.1, S=78.7, L=160.6, D=247.6, laterali=False, blocco=(VERDE, 5), coperchio=(VERDE, 11), gonna=38, impilati=True, dadi=True),
    "ford_428": dict(B=104.9, S=101.1, L=164.8, D=258.4, laterali=False, blocco=(MARE, 7), coperchio=(CROMO, 10), largo=True, alette=True),
    # il Red Ram: l'Hemi piccolo della Dodge, con le stesse valvole contrapposte del 426 in un basamento da utilitaria, rosso come dice il nome
    "dodge_270": dict(B=92.1, S=82.6, L=160.0, D=244.0, laterali=False, blocco=(LUCI, 3), coperchio=(NEUTRO, 9), emisferica=True),
    # l'Oldsmobile nuovo del 1965: corsa lunga quanto l'alesaggio, basamento alto, bronzo dappertutto
    "oldsmobile_400": dict(B=101.6, S=101.0, L=177.8, D=269.9, laterali=False, blocco=(TERRA, 10), coperchio=(TERRA, 11)),
    # l'otto in linea Pontiac: valvole nel basamento, tutte da una parte, con i due collettori imbullonati sul fianco e una testa che è solo un coperchio di ghisa
    "pontiac_268": dict(B=85.7, S=95.25, L=190.5, D=274, laterali=True, blocco=(VERDE, 6), coperchio=(VERDE, 8), gradi=0, flangia=(120, -196)),
    # la serie MEL di Mercury, Edsel e Lincoln: blocco tagliato di sbieco e testa piatta come nel 348, ma coperchi lisci
    "mercury_383": dict(B=109.2, S=83.8, L=167.6, D=262, laterali=False, blocco=(MARE, 7), coperchio=(LUCI, 4), inclinato=10, liscio=True),
    # la serie A della Chrysler prima del 1967: camere «poly», due cupole per cilindro con le valvole che guardano da parti opposte, e il coperchio smerlato attorno alle candele
    "mopar_318": dict(B=99.3, S=84.1, L=155.6, D=243.8, laterali=False, blocco=(LUCI, 4), coperchio=(ASFALTO, 7), porcospino=True, smerlato=True),
    # il sei da camion della GMC: il cugino grosso dello Stovebolt, quello che finiva nelle roadster dei laghi salati
    "gmc_270": dict(B=96.0, S=101.6, L=177.8, D=277, laterali=False, blocco=(CIPRESSO, 6), coperchio=(CROMO, 11), gradi=0, flangia=(108, -194), alette=True, dadi=True),
    # il quattro contrapposto Volkswagen: i due cilindri si fronteggiano, tutti alette, e l'aria la soffia la ventola nella scatola di lamiera dietro
    "vw_1200": dict(B=77.0, S=64.0, L=130.0, D=196, laterali=False, blocco=(NEUTRO, 8), coperchio=(ASFALTO, 7), boxer=(ASFALTO, 5), su=58, alta=92),
    # il 616 della Porsche 356: stessa architettura, più alesaggio e più corsa, un carburatore sopra ogni testa e il filtro dell'olio attaccato alla ventola
    "porsche_616": dict(B=82.5, S=74.0, L=137.0, D=210, laterali=False, blocco=(NEUTRO, 10), coperchio=(CROMO, 9), boxer=(CROMO, 4), su=58, alta=92, due=True),
    # la serie A di traverso nella Mini: il cambio e il differenziale girano nella coppa, nello stesso olio del motore
    "bmc_1275": dict(B=70.6, S=81.3, L=146.0, D=219, laterali=False, blocco=(VERDE, 6), coperchio=(VERDE, 9), gradi=0, flangia=(88, -156), nella_coppa=True, dadi=True),
    # il 215: tutto d'alluminio, quasi in miniatura accanto al 303
    "oldsmobile_215": dict(B=88.9, S=71.1, L=143.8, D=217.5, laterali=False, blocco=(CROMO, 10), coperchio=(CROMO, 13), alette=True),
    # il Go-Devil Willys, quello della jeep: valvole nel blocco come il Pontiac, ma quattro cilindri soli e una corsa da trattore
    "willys_134": dict(B=79.4, S=111.1, L=233.4, D=328, laterali=True, blocco=(ASFALTO, 8), coperchio=(CROMO, 8), gradi=0, flangia=(116, -222)),
    # il V8 Cadillac del 1949, arrivato a 390 pollici: basamento corto, coperchi stretti tenuti da due pomelli
    "cadillac_390": dict(B=101.6, S=98.4, L=165.1, D=259, laterali=False, blocco=(MARE, 5), coperchio=(PAGLIA, 9), dadi=True),
    # l'XK della Jaguar: due alberi a camme in testa sotto due coperchi lucidati, valvole contrapposte e niente aste
    "jaguar_xk": dict(B=87.0, S=106.0, L=196.9, D=291, laterali=False, blocco=(ASFALTO, 7), coperchio=(CROMO, 12), gradi=0, flangia=(-116, -214), bialbero=True, sale=64),
    # il sei contrapposto della Corvair: la ventola gira coricata sopra il motore, e la cinghia fa due angoli per raggiungerla
    "corvair_164": dict(B=87.3, S=74.6, L=119.6, D=194, laterali=False, blocco=(CROMO, 8), coperchio=(CROMO, 11), boxer=(ASFALTO, 5), su=58, alta=92, due=True, coricata=True),
    # il quattro della Model A: due litri e mezzo di ghisa in più della Willys, corsa lunga, testata piatta con la candela in mezzo e verde Ford
    "ford_a_201": dict(B=98.4, S=108.0, L=190.5, D=291, laterali=True, blocco=(VERDE, 5), coperchio=(VERDE, 7), gradi=0, flangia=(126, -196)),
    # il dodici della Lincoln-Zephyr: la V è stretta, 75 gradi, e i cilindri sono poco più di tazzine
    "lincoln_292": dict(B=73.0, S=95.25, L=177.8, D=262, laterali=True, blocco=(ASFALTO, 7), coperchio=(CROMO, 11), bancata=37.5),
    # il V8 Studebaker: basamento da autocarro, punterie meccaniche, e sull'Avanti nero con i coperchi cromati
    "studebaker_289": dict(B=90.5, S=92.1, L=168.3, D=256, laterali=False, blocco=(ASFALTO, 5), coperchio=(CROMO, 13), dadi=True),
    # il 390 dell'AMC: alesaggio largo, bielle fucinate corte, blu metallizzato e coperchi di lamiera dello stesso colore
    "amc_390": dict(B=105.8, S=90.7, L=148.8, D=234, laterali=False, blocco=(MARE, 8), coperchio=(MARE, 10)),
    # il sei della Hudson Hornet: cinque litri a valvole laterali, la corsa di un trattore e una testa d'alluminio grossa come una panca
    "hudson_308": dict(B=96.8, S=114.3, L=206.4, D=308, laterali=True, blocco=(PAGLIA, 6), coperchio=(CROMO, 11), gradi=0, flangia=(120, -172)),
    # la serie B della Austin, dentro la Metropolitan: il fratello maggiore di quello della Mini, col suo cambio al posto giusto e la coppa di lamiera
    "austin_1500": dict(B=73.0, S=88.9, L=165.1, D=250, laterali=False, blocco=(CIPRESSO, 5), coperchio=(CIPRESSO, 8), gradi=0, flangia=(94, -174), dadi=True),
    # il primo e ultimo V8 della Packard: basamento alto e largo, avorio con i coperchi neri, fatto per crescere fino a otto litri che non arrivarono mai
    "packard_352": dict(B=101.6, S=88.9, L=171.5, D=262, laterali=False, blocco=(PAGLIA, 14), coperchio=(ASFALTO, 5), dadi=True),
    # la serie C della BMC, dentro la grossa Healey: un sei di ghisa lungo e pesante, con carburatori e scarico dalla stessa parte
    "austin_2912": dict(B=83.4, S=88.9, L=168.0, D=262, laterali=False, blocco=(CIPRESSO, 11), coperchio=(CROMO, 11), gradi=0, flangia=(98, -184), dadi=True),
    # la serie LA della Chrysler: il «poly» dimagrito, camere a cuneo, valvole in fila e coperchi stretti
    "mopar_273": dict(B=92.2, S=84.1, L=155.6, D=243.8, laterali=False, blocco=(LUCI, 3), coperchio=(LUCI, 4)),
}


def in_linea(m):
    return "gradi" in m


def bancate(m):
    return (-1,) if in_linea(m) else (-1, 1)


def sulla_testa(m, n, e):
    """Un punto della testa: n in su dal piano d'appoggio, e di traverso, verso la valle. Se il blocco è tagliato di sbieco la testa si corica con lui."""
    a = radians(m.get("inclinato", 0))
    return m["D"] + n * cos(a) - e * sin(a), n * sin(a) + e * cos(a)


def sezione(m):
    return Sezione(QL, QA, pi / 2 if m.get("boxer") else radians(m.get("gradi", m.get("bancata", 45))))


class Sezione(Tavola):
    """Coordinate di bancata: u lungo il cilindro dall'albero in su, v di traverso, positivo verso la valle. In millimetri."""

    def __init__(self, w, h, corica=pi / 4):
        super().__init__(w, h)
        self.corica = corica          # quanto la bancata si scosta dalla verticale
        self.verso = 1                # -1 capovolge il traverso: nel contrapposto le aste passano sotto i cilindri

    def b(self, s, u, v):
        v *= self.verso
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
    if m.get("boxer"):
        return fermo_boxer(m)
    t = sezione(m)
    B, S, D = m["B"], m["S"], m["D"]
    ra, to = m["blocco"]
    pieno, luce, ombra = c(ra, to), c(ra, to + 3), c(ra, max(0, to - 2))
    taglio = c(CROMO, 9)
    acqua = c(CIPRESSO, 8)
    R = B / 2
    # coppa dell'olio
    base = CY + (44 + m.get("gonna", 0)) * K
    larga = (S * 0.5 + 62) * K
    fondo = (96 - 0.35 * m.get("gonna", 0)) * K
    t.p(ombra, (CX - larga - 8, base), (CX + larga + 8, base), (CX + larga - 2, base + fondo), (CX - larga + 2, base + fondo)), t.p(c(ASFALTO, 1), (CX - larga, base), (CX + larga, base), (CX + larga - 8, base + fondo - 6 * K), (CX - larga + 8, base + fondo - 6 * K))
    t.r(CX - larga + 7, base + fondo - 38 * K, 2 * larga - 14, 31 * K, c(PAGLIA, 6)), t.r(CX - larga + 6, base + fondo - 38 * K, 2 * larga - 12, 2, c(PAGLIA, 10)), t.r(CX - 5, base + fondo - 4 * K, 10, 6, c(CROMO, 11)), t.r(CX - larga - 12, base - 3, 2 * larga + 24, 5, luce)
    if m.get("nella_coppa"):          # la Mini: niente coppa di lamiera, ma la scatola del cambio con il differenziale che sporge dietro
        fuso, fondo = c(CROMO, 7), 116 * K
        t.o(CX + larga + 4, base + 31, 27, fuso), t.p(fuso, (CX - larga - 8, base), (CX + larga + 20, base), (CX + larga + 12, base + fondo - 8), (CX + larga - 8, base + fondo), (CX - larga + 4, base + fondo), (CX - larga - 8, base + fondo - 12))
        t.o(CX + larga + 4, base + 31, 23, c(ASFALTO, 1)), t.p(c(ASFALTO, 1), (CX - larga - 3, base), (CX + larga + 8, base), (CX + larga + 4, base + fondo - 10), (CX + larga - 10, base + fondo - 5), (CX - larga + 6, base + fondo - 5), (CX - larga - 3, base + fondo - 15))
        t.p(c(PAGLIA, 6), (CX - larga - 3, base + 41), (CX + larga + 24, base + 41), (CX + larga + 14, base + 53), (CX + larga - 10, base + fondo - 5), (CX - larga + 6, base + fondo - 5), (CX - larga - 3, base + fondo - 15)), t.r(CX - larga - 3, base + 41, 2 * larga + 26, 2, c(PAGLIA, 10))
        for X, Y, r, n in ((CX - 36, base + 25, 19, 18), (CX + 3, base + 36, 21, 20), (CX + larga + 4, base + 31, 21, 22)):          # rinvio, albero secondario, corona del differenziale
            dentata(t, X, Y, r, n, 3, c(CROMO, 13), c(CROMO, 9), c(CROMO, 6))
        for k in range(6):
            t.r(CX - larga + 10 + k * 17, base + fondo, 8, 3, c(CROMO, 5))
        t.r(CX - 5, base + fondo - 4, 10, 6, c(CROMO, 12)), t.r(CX - larga - 12, base - 1, 2 * larga + 34, 4, c(CROMO, 10))
    # basamento
    if in_linea(m):
        t.p(pieno, (CX - larga - 10, base), (CX + larga + 10, base), (CX + larga + 6, CY - 34 * K), (CX + larga * 0.4, CY - 86 * K), (CX - larga * 0.8, CY - 96 * K), (CX - larga - 10, CY - 34 * K))
    else:
        t.p(pieno, (CX - larga - 10, base), (CX + larga + 10, base), (CX + larga + 12, CY - 30 * K), (CX, CY - (1.18 if m.get("emisferica") else 1.30) * D * K), (CX - larga - 12, CY - 30 * K))
    for s in bancate(m):
        piano = lambda v: D - v * tan(radians(m.get("inclinato", 0)))
        t.bp(s, pieno, (30, -R - 26), (piano(-R - 26), -R - 26), (piano(R + 26), R + 26), (40, R + 34)), t.bl(s, 34, -R - 26, piano(-R - 26), -R - 26, luce if s > 0 else ombra, 2)
        for v0, v1 in ((-R - 20, -R - 7), (R + 7, R + 20)):          # le camicie d'acqua
            t.bp(s, acqua, (D * 0.52, v0), (piano(v0) - 9, v0), (piano(v1) - 9, v1), (D * 0.52, v1)), t.bl(s, D * 0.55, (v0 + v1) / 2, piano((v0 + v1) / 2) - 14, (v0 + v1) / 2, c(CIPRESSO, 11))
    t.o(CX, CY, (S * 0.5 + 56) * K, c(ASFALTO, 1)), t.p(c(ASFALTO, 1), (CX - larga, base + 1), (CX + larga, base + 1), (CX + larga * 0.92, CY), (CX - larga * 0.92, CY))
    for s in bancate(m):
        piano = lambda v: D - v * tan(radians(m.get("inclinato", 0)))
        t.bp(s, taglio, (D * 0.42, -R - 3), (piano(-R - 3), -R - 3), (piano(R + 3), R + 3), (D * 0.42, R + 3)), t.bp(s, c(ASFALTO, 1), (0, -R), (piano(-R), -R), (piano(R), R), (0, R))
    camma = t.b(-1, D * 0.42, B / 2 + 34) if in_linea(m) and m["laterali"] else t.b(-1, D * 0.40, B / 2 + 44) if in_linea(m) else (CX, CY - 0.62 * D * K * (0.72 if not m["laterali"] else 0.78))
    if in_linea(m) and not m.get("bialbero"):          # l'albero a camme sta di fianco: il blocco si allarga per fargli posto
        t.bp(-1, pieno, (D * 0.10, B / 2 + 20), (D * 0.98, B / 2 + 20), (D * 0.80, B / 2 + 62), (D * 0.52, B / 2 + 84), (D * 0.22, B / 2 + 84))
    if not m.get("bialbero"):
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


def ventola_coricata(t, m):
    """La Corvair: un coperchio di lamiera nera steso sopra i cilindri, la girante di magnesio che ci affonda dentro vista di taglio, e la cinghia che gira su due rinvii."""
    R, lato = m["B"] / 2, (m["D"] + 60) * K
    su, cima = CY - (R + 26) * K, CY - (R + 26) * K - 30
    t.p(c(ASFALTO, 5), (CX - lato, su + 8), (CX - lato, su - 8), (CX - lato + 26, cima + 4), (CX - 66, cima), (CX + 66, cima), (CX + lato - 26, cima + 4), (CX + lato, su - 8), (CX + lato, su + 8))
    t.l(CX - lato + 1, su - 8, CX - lato + 26, cima + 4, c(ASFALTO, 12), 2), t.l(CX - lato + 26, cima + 4, CX - 66, cima, c(ASFALTO, 14), 2), t.l(CX + 66, cima, CX + lato - 26, cima + 4, c(ASFALTO, 12), 2), t.l(CX + lato - 26, cima + 4, CX + lato, su - 8, c(ASFALTO, 9), 2), t.r(CX - lato, su + 5, 2 * lato, 3, c(ASFALTO, 3))
    for k in range(9):          # le nervature stampate nella lamiera
        for s in (-1, 1):
            t.l(CX + s * (74 + k * 7), cima + 8, CX + s * (78 + k * 7), su, c(ASFALTO, 8 if k % 2 else 3), 1)
    # la bocca e la girante, di taglio: un'ellisse schiacciata con le pale che spuntano
    t.p(NERO, *[(CX + 63 * cos(a), cima + 13 * sin(a)) for a in np.linspace(0, 2 * pi, 40)]), t.p(c(ASFALTO, 2), *[(CX + 60 * cos(a), cima + 11 * sin(a)) for a in np.linspace(0, 2 * pi, 40)])
    for i in range(24):
        a = 2 * pi * i / 24
        chiaro = 13 if sin(a) > 0.2 else 9 if sin(a) > -0.4 else 6
        t.l(CX + 24 * cos(a), cima - 6 + 4 * sin(a), CX + 56 * cos(a + 0.16), cima - 2 + 9 * sin(a + 0.16), c(CROMO, chiaro), 3)
    t.p(c(CROMO, 5), *[(CX + 57 * cos(a), cima - 2 + 9.5 * sin(a)) for a in np.linspace(0, pi, 24)], *[(CX + 53 * cos(a), cima - 2 + 7.5 * sin(a)) for a in np.linspace(pi, 0, 24)])
    t.p(NERO, *[(CX + 26 * cos(a), cima - 9 + 6 * sin(a)) for a in np.linspace(0, 2 * pi, 24)]), t.p(c(CROMO, 8), *[(CX + 24 * cos(a), cima - 9 + 5 * sin(a)) for a in np.linspace(0, 2 * pi, 24)]), t.r(CX - 24, cima - 15, 48, 6, c(CROMO, 7)), t.p(c(CROMO, 12), *[(CX + 24 * cos(a), cima - 15 + 5 * sin(a)) for a in np.linspace(0, 2 * pi, 24)])
    t.r(CX - 24, cima - 13, 48, 2, c(ASFALTO, 1)), t.r(CX - 5, cima - 21, 10, 5, c(CROMO, 9)), t.r(CX - 5, cima - 21, 10, 1, c(CROMO, 15))          # la gola della puleggia e il dado
    for v, tono in ((-1, 6), (1, 9)):          # i due rinvii: qui la cinghia smette di correre in piano e scende verso l'albero
        X = CX + v * 34
        t.l(CX + v * 24, cima - 12, X, cima - 11, c(ASFALTO, tono), 4), t.l(X, cima - 10, CX + v * 21, CY - 74 * K, c(ASFALTO, tono), 4), t.o(X, cima - 7, 8, NERO), t.o(X, cima - 7, 7, c(CROMO, 8)), t.o(X, cima - 7, 4, c(CROMO, 13)), t.o(X, cima - 7, 2, NERO)


def fermo_boxer(m):
    """Un quattro contrapposto ad aria, visto di fronte: due cilindri coricati, le aste sotto, l'aspirazione sopra. Senza acqua: al posto delle camicie ci sono le alette."""
    t = sezione(m)
    B, S, D = m["B"], m["S"], m["D"]
    R = B / 2
    ra, to = m["blocco"]
    rs, ts = m["boxer"]
    pieno, luce, ombra, buio, taglio = c(ra, to), c(ra, to + 3), c(ra, max(0, to - 2)), c(ASFALTO, 1), c(CROMO, 9)
    if m.get("coricata"):
        ventola_coricata(t, m)
    else:
        # dietro a tutto: la scatola della ventola, che scende ai lati e abbraccia i cilindri
        vx, vy, vr = CX, CY - 122, 57
        lato = (D + 34) * K
        su = CY - (R + 24) * K
        lamiera = [(vx - vr, vy)] + [(vx + vr * cos(a), vy - vr * sin(a)) for a in np.linspace(pi, 0, 25)] + [(vx + vr, vy), (vx + vr + 16, vy + 48), (vx + lato, su - 13), (vx + lato, su + 6), (vx - lato, su + 6), (vx - lato, su - 13), (vx - vr - 16, vy + 48)]
        t.p(c(rs, ts), *lamiera)
        for a in range(1, 13):          # la luce sulla curva
            q0, q1 = pi * (0.93 - a * 0.045), pi * (0.93 - (a + 1) * 0.045)
            t.l(vx + (vr - 3) * cos(q0), vy - (vr - 3) * sin(q0), vx + (vr - 3) * cos(q1), vy - (vr - 3) * sin(q1), c(rs, min(15, ts + (6 if 4 < a < 10 else 3))), 3)
        t.l(vx - vr - 14, vy + 50, vx - lato, su - 11, c(rs, ts + 4), 2), t.l(vx + vr + 14, vy + 50, vx + lato, su - 11, c(rs, ts + 2), 2), t.r(vx - lato, su + 3, 2 * lato, 3, c(rs, max(0, ts - 2)))
        t.o(vx, vy, 41, NERO), t.o(vx, vy, 39, c(ASFALTO, 2))          # la bocca, e le pale dentro
        for i in range(22):
            a = 2 * pi * i / 22
            t.l(vx + 20 * cos(a), vy + 20 * sin(a), vx + 37 * cos(a + 0.20), vy + 37 * sin(a + 0.20), c(CROMO, 10 if sin(a) < 0 else 6), 3)
        t.anello(vx, vy, 39, c(CROMO, 5)), t.o(vx, vy, 20, NERO), t.o(vx, vy, 18, c(CROMO, 6)), t.anello(vx, vy, 17, c(CROMO, 11)), t.o(vx, vy, 7, c(CROMO, 12)), t.o(vx, vy, 3, NERO)
        if m.get("due"):          # il filtro dell'olio della 356, un barattolo verde con la sua fascetta
            t.r(vx + 60, vy + 1, 27, 45, NERO), t.tubo(vx + 61, vy + 2, 25, 43, CIPRESSO, (5, 7, 10, 13, 11, 9, 7, 6, 5)), t.r(vx + 59, vy + 14, 29, 4, c(CROMO, 10)), t.r(vx + 59, vy + 14, 29, 1, c(CROMO, 14)), t.r(vx + 64, vy + 23, 18, 11, c(PAGLIA, 13)), t.r(vx + 66, vy + 26, 14, 1, c(LUCI, 3)), t.r(vx + 66, vy + 29, 10, 1, c(SISTEMA, 6)), t.r(vx + 69, vy - 3, 9, 4, c(CROMO, 12))
        else:          # la bobina, avvitata sulla lamiera
            t.r(vx + 58, vy + 14, 15, 29, NERO), t.tubo(vx + 59, vy + 15, 13, 27, ASFALTO, (6, 9, 13, 11, 8, 6)), t.r(vx + 57, vy + 26, 17, 4, c(CROMO, 9)), t.r(vx + 62, vy + 9, 7, 6, c(LUCI, 3)), t.l(vx + 65, vy + 9, vx + 40, vy + 2, c(ASFALTO, 10), 2)
    # i cilindri: canna di ghisa e alette
    for s in (-1, 1):
        for k in range(int((D - 84) / 7)):
            u = 84 + k * 7
            t.bl(s, u, -R - 21, u, R + 21, c(CROMO, 8 if k % 2 else 6), 2)
            for v in (-R - 21, R + 21):
                t.bl(s, u, v - 1, u, v + 1, c(CROMO, 13), 2)
        t.bp(s, c(CROMO, 5), (76, -R - 9), (D, -R - 9), (D, R + 9), (76, R + 9)), t.bp(s, taglio, (70, -R - 4), (D, -R - 4), (D, R + 4), (70, R + 4))
    # il basamento di magnesio, tagliato in due sulla mezzeria
    giu = CY + 122 * K
    t.p(pieno, (CX - 82 * K, CY - 62 * K), (CX - 48 * K, CY - 90 * K), (CX + 48 * K, CY - 90 * K), (CX + 82 * K, CY - 62 * K), (CX + 86 * K, CY + 62 * K), (CX + 106 * K, giu - 8), (CX + 100 * K, giu), (CX - 100 * K, giu), (CX - 106 * K, giu - 8), (CX - 86 * K, CY + 62 * K))
    t.l(CX - 48 * K, CY - 90 * K, CX + 48 * K, CY - 90 * K, luce, 2)
    camma = (CX, CY + 80 * K)
    t.o(CX, CY, (S / 2 + 40) * K, buio), t.o(*camma, 27 * K, buio), t.r(CX - 84 * K, camma[1] + 5, 168 * K, giu - camma[1] - 9, buio), t.r(CX - 26, CY + 20, 52, 24, buio)
    t.r(CX - 84 * K, giu - 13, 168 * K, 9, c(PAGLIA, 6)), t.r(CX - 84 * K, giu - 13, 168 * K, 2, c(PAGLIA, 10)), t.r(CX - 18, giu - 1, 36, 5, c(CROMO, 7)), t.r(CX - 18, giu - 1, 36, 1, c(CROMO, 13)), t.r(CX - 4, giu + 3, 8, 4, c(CROMO, 11))
    for k in range(9):          # le alette della coppa
        if abs(k - 4) > 1:
            t.r(CX - 51 + k * 12, giu - 1, 5, 5, ombra)
    for s in (-1, 1):
        t.bp(s, buio, (0, -R), (D, -R), (D, R), (0, R))
        t.bp(s, taglio, (66, -R - 5), (D, -R - 5), (D, -R), (66, -R)), t.bp(s, taglio, (66, R), (D, R), (D, R + 5), (66, R + 5))
        t.bl(s, 80, -R - 24, 80, -R - 5, luce, 3), t.bl(s, 80, R + 5, 80, R + 24, luce, 3)
        # il tubo che protegge l'asta: attraversa l'aria sotto i cilindri, con i soffietti alle due punte
        t.bp(s, c(CROMO, 7), (74, -76), (D + 6, -76), (D + 6, -92), (74, -92)), t.bl(s, 74, -77, D + 6, -77, c(CROMO, 13)), t.bp(s, buio, (70, -80), (D + 92, -80), (D + 92, -88), (70, -88))
        for u in (80, 86, 92, D - 14, D - 8, D - 2):
            t.bl(s, u, -73, u, -78, c(CROMO, 11), 2), t.bl(s, u, -90, u, -95, c(CROMO, 5), 2)
        # la testa d'alluminio, alettata anche lei
        for k in range(8):
            t.bl(s, D + 4 + k * 8, -R - 20, D + 4 + k * 8, R + 22, c(CROMO, 7), 2), t.bl(s, D + 4 + k * 8, R + 20, D + 4 + k * 8, R + 22, c(CROMO, 14), 2)
        t.bp(s, c(CROMO, 9), (D, -R - 11), (D + 92, -92), (D + 92, 34), (D + 74, R + 8), (D, R + 11)), t.bl(s, D + 1, -R - 11, D + 1, R + 11, c(CROMO, 13), 2)
        t.bp(s, buio, (D + 92, -80), (D + 60, -80), (D + 60, -88), (D + 92, -88)), t.bp(s, buio, (D, -R), (D + 18, -R * 0.62), (D + 22, R * 0.55), (D, R))
        t.bp(s, buio, (D + 16, -R * 0.35), (D + 20, R * 0.30), (D + 24, R + 24), (D + 52, R + 24), (D + 52, R * 0.55), (D + 42, -4))          # aspirazione, verso l'alto
        t.bp(s, c(TERRA, 1), (D + 19, -R * 0.60), (D + 26, -R * 0.10), (D + 44, -R * 0.42), (D + 58, -R - 24), (D + 34, -R - 24), (D + 27, -R * 0.8))          # scarico, verso il basso
        t.bl(s, D + 20, R + 24, D + 56, R + 24, c(CROMO, 13), 3), t.bl(s, D + 30, -R - 24, D + 62, -R - 24, c(CROMO, 11), 3)
        t.bl(s, D + 12, R * 0.62, D + 36, R + 26, c(NEUTRO, 14), 4), t.bl(s, D + 28, R + 14, D + 33, R + 22, c(CROMO, 8), 6), t.bl(s, D + 36, R + 26, D + 42, R + 36, c(ASFALTO, 6), 7)          # la candela
        # il coperchio delle punterie, tenuto dalla molla di filo
        rc, tc = m["coperchio"]
        fuori = ((D + 92, 26), (D + 138, 20), (D + 152, 4), (D + 152, -72), (D + 140, -92), (D + 92, -98))
        t.bp(s, c(rc, tc), *fuori), t.bp(s, buio, (D + 92, 18), (D + 134, 13), (D + 145, 0), (D + 145, -69), (D + 135, -84), (D + 92, -90))
        for a, b in zip(fuori, fuori[1:3]):
            t.bl(s, *a, *b, c(rc, min(15, tc + 5)), 2)
        t.bl(s, D + 92, 32, D + 92, -102, c(CROMO, 12), 2), t.bl(s, D + 92, 34, D + 156, -30, c(CROMO, 14)), t.bl(s, D + 156, -30, D + 156, -46, c(CROMO, 14), 2), t.bl(s, D + 156, -46, D + 92, -106, c(CROMO, 8))
    t.anello(*camma, 27 * K, taglio), t.l(CX, CY - 90 * K, CX, CY - (S / 2 + 40) * K, ombra)
    for x in (-60, 60):          # le colonnette che chiudono i due mezzi basamenti
        t.o(CX + x * K, CY - 76 * K, 3, c(CROMO, 4)), t.r(CX + x * K - 1, CY - 76 * K - 1, 2, 2, c(CROMO, 13))
    ghisa(t, m)
    xf, yf = CX, CY - m["alta"]
    if not m.get("due"):          # un carburatore solo in mezzo, e due bracci lunghi che vanno alle teste: d'inverno ci gela dentro l'aria
        for s in (-1, 1):
            xa, ya = t.b(s, D + 38, R + 24)
            for tinta, w in ((c(CROMO, 5), 15), (c(CROMO, 9), 12), (c(CROMO, 13), 4)):
                for (x0, y0), (x1, y1) in zip(((xf, yf + 15), (xf + s * 52, yf + 13), (xa - s * 14, ya - 19), (xa, ya - 8)), ((xf + s * 52, yf + 13), (xa - s * 14, ya - 19), (xa, ya - 8), (xa, ya))):
                    d = -2 if w == 4 else 0
                    t.l(x0, y0 + d, x1, y1 + d, tinta, w), t.o(x1, y1 + d, w / 2, tinta)
            t.r(xa - 12, ya - 3, 24, 5, c(CROMO, 8)), t.r(xa - 12, ya - 3, 24, 1, c(CROMO, 14))
        t.r(xf - 9, yf + 3, 18, 16, c(CROMO, 9)), t.r(xf - 9, yf + 3, 4, 16, c(CROMO, 13))
        t.r(xf - 20, yf, 40, 5, c(CROMO, 6)), t.r(xf - 20, yf, 40, 2, c(CROMO, 13))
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


# --- la testa emisferica. Tutto in millimetri di bancata, dal piano della testa (D) in su

CUPOLA, VALVOLA, STELO = 38, 31, 104          # altezza della camera, inclinazione delle valvole (gradi per parte), lunghezza della valvola


def cupola(m, gradi, stringe=0.0):
    """Un punto della camera emisferica: 0 è il centro, dove sta la candela; i gradi positivi vanno verso la valle."""
    R = m["B"] / 2
    r = (R * R + CUPOLA * CUPOLA) / (2 * CUPOLA)
    a = radians(gradi)
    return m["D"] + CUPOLA - r + (r - stringe) * cos(a), (r - stringe) * sin(a)


def camera(m, stringe=0.0):
    largo = 70 if stringe == 0 else 69
    return [cupola(m, g, stringe) for g in range(-largo, largo + 1, 5)]


def asse_valvola(m, lato, alza=0.0):
    """Le coordinate lungo una valvola: q dal fungo verso la coda, e di traverso. lato 1: aspirazione, verso la valle; -1: scarico, verso fuori."""
    a = radians(VALVOLA) * lato
    u0, v0 = cupola(m, VALVOLA * lato, alza)
    return lambda q, e=0.0: (u0 + q * cos(a) - e * sin(a), v0 + q * sin(a) + e * cos(a))


def testa_emisferica(t, s, m):
    D, R = m["D"], m["B"] / 2
    ra, to = m["blocco"]
    pieno, luce, ombra, buio, acqua, viva = c(ra, to), c(ra, to + 3), c(ra, max(0, to - 2)), c(ASFALTO, 1), c(CIPRESSO, 8), c(CIPRESSO, 11)
    asp, sca = asse_valvola(m, 1), asse_valvola(m, -1)
    # la fusione: larga il doppio di una testa a cuneo, con le sedi delle molle inclinate come le valvole
    t.bp(s, pieno, (D, -R - 26), (D + 80, -R - 26), (D + 84, -106), (D + 97, -106), (D + 97, -97), (D + 82, -93), sca(54, -17), sca(54, 16), (D + 98, -13), (D + 98, 13), asp(54, -16), asp(54, 17), (D + 82, 93), (D + 97, 97), (D + 97, 106), (D + 84, 106), (D + 80, R + 34), (D, R + 34))
    t.bl(s, D + 1, -R - 26, D + 1, R + 34, c(CROMO, 11), 2), t.bl(s, D + 3, -R - 26, D + 80, -R - 26, luce if s > 0 else ombra, 2)
    for pozza in (((D + 8, 62), (D + 8, 82), (D + 28, 82), (D + 17, 64)), ((D + 8, -60), (D + 8, -74), (D + 27, -74), (D + 17, -60)), ((D + 60, 13), (D + 82, 13), (D + 74, 30), (D + 60, 25)), ((D + 60, -13), (D + 82, -13), (D + 74, -30), (D + 60, -25))):          # l'acqua attorno alla camera e alla candela
        t.bp(s, acqua, *pozza), t.bl(s, *pozza[1], *pozza[2], viva)
    t.bp(s, buio, cupola(m, 58), cupola(m, 6), (D + 50, 21), (D + 54, 44), (D + 60, 66), (D + 68, R + 35), (D + 40, R + 35), (D + 26, 68))          # aspirazione, dalla valle
    t.bp(s, c(TERRA, 1), cupola(m, -55), cupola(m, -6), (D + 48, -21), (D + 51, -42), (D + 54, -60), (D + 57, -R - 27), (D + 35, -R - 27), (D + 25, -60))          # scarico, verso fuori
    t.bp(s, buio, (D, -R), *camera(m), (D, R))
    for lato in (1, -1):          # la guida e l'anello della sede
        g = asse_valvola(m, lato)
        t.bp(s, c(PAGLIA, 7), g(30, -5), g(53, -5), g(53, 5), g(30, 5)), t.bl(s, *g(54, -15), *g(54, 15), c(CROMO, 8), 2)
        for e in (-27, 27):
            t.bl(s, *g(-1, e), *g(6, e * 0.92), c(CROMO, 13), 2)
    # il coperchio largo, nero raggrinzito, e in mezzo il pozzetto della candela
    rc, tc = m["coperchio"]
    fuori = ((D + 98, -110), (D + 130, -112), (D + 162, -98), (D + 176, -66), (D + 176, 66), (D + 162, 98), (D + 130, 112), (D + 98, 110))
    dentro = ((D + 98, -99), (D + 128, -101), (D + 154, -90), (D + 166, -62), (D + 166, 62), (D + 154, 90), (D + 128, 101), (D + 98, 99))
    t.bp(s, c(rc, tc), *fuori), t.bp(s, buio, *dentro)
    q = t.arr()
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    q[(q == c(rc, tc)) & ((xx + 2 * yy) % 5 == 0)] = c(rc, tc + 4)
    t.metti(q)
    for a, b in zip(fuori, fuori[1:]):
        (xa, ya), (xb, yb) = t.b(s, *a), t.b(s, *b)
        t.l(xa, ya, xb, yb, c(rc, 12 if max(ya, yb) < CY - 100 and abs(yb - ya) < abs(xb - xa) * 1.6 else 8), 2)
    for v in (-103, 103):
        t.bl(s, D + 96, v - 9, D + 96, v + 9, c(CROMO, 12), 2), t.bl(s, D + 99, v, D + 106, v, c(CROMO, 14), 4)
    t.bp(s, c(CROMO, 7), (D + 54, -11), (D + 178, -11), (D + 178, 11), (D + 54, 11)), t.bp(s, buio, (D + 56, -8), (D + 180, -8), (D + 180, 8), (D + 56, 8)), t.bl(s, D + 100, -11 if s > 0 else 11, D + 178, -11 if s > 0 else 11, c(CROMO, 13))
    t.bp(s, c(CROMO, 9), (D + 36, -5), (D + 54, -5), (D + 54, 5), (D + 36, 5)), t.bp(s, c(CROMO, 13), (D + 54, -8), (D + 66, -8), (D + 66, 8), (D + 54, 8)), t.bp(s, c(NEUTRO, 14), (D + 66, -4), (D + 106, -4), (D + 106, 4), (D + 66, 4)), t.bl(s, D + 74, -4, D + 74, 4, c(NEUTRO, 9)), t.bl(s, D + 82, -4, D + 82, 4, c(NEUTRO, 9))
    t.bp(s, c(LUCI, 2), (D + 100, -7), (D + 192, -7), (D + 192, 7), (D + 100, 7)), t.bl(s, D + 100, 3 if s < 0 else -3, D + 190, 3 if s < 0 else -3, c(LUCI, 5), 2)          # il cappuccio
    condotto(t, [t.b(s, u, v) for u, v in ((D + 190, 0), (D + 203, 14), (D + 201, 46), (D + 186, 84), (D + 158, 114), (D + 118, 130), (D + 70, 132), (D + 24, 136))], 3, ASFALTO, (12, 8, 5))          # e il suo cavo, che gira attorno al coperchio
    t.bp(s, c(CROMO, 11), (D + 178, 80), (D + 190, 88), (D + 184, 96), (D + 172, 88))
    # il castelletto con i due alberini
    t.bp(s, c(CROMO, 6), (D + 92, 20), (D + 92, 40), (D + 126, 66), (D + 142, 62), (D + 160, -6), (D + 154, -26), (D + 138, -26), (D + 96, -14)), t.bp(s, buio, (D + 104, 12), (D + 118, 26), (D + 128, 44), (D + 136, 36), (D + 144, 4), (D + 130, -10), (D + 108, -8))


ALBERO = 128          # l'asse dell'albero a camme, lungo la valvola, dal fungo in su


def testa_bialbero(t, s, m):
    """La testa della Jaguar: alluminio nudo, camera emisferica, e in cima a ogni valvola il suo bicchierino e il suo albero. Aspirazione a sinistra di chi guarda, scarico a destra."""
    D, R = m["D"], m["B"] / 2
    pieno, luce, ombra, buio, acqua, viva = c(CROMO, 8), c(CROMO, 13), c(CROMO, 5), c(ASFALTO, 1), c(CIPRESSO, 8), c(CIPRESSO, 11)
    asp, sca = asse_valvola(m, -1), asse_valvola(m, 1)
    t.bp(s, pieno, (D, -R - 30), (D + 66, -R - 34), asp(ALBERO - 4, -34), asp(ALBERO - 4, 34), (D + 82, -10), (D + 82, 10), sca(ALBERO - 4, -34), sca(ALBERO - 4, 34), (D + 66, R + 34), (D, R + 30))
    t.bl(s, D + 1, -R - 30, D + 1, R + 30, c(TERRA, 8), 2), t.bl(s, D + 3, -R - 30, D + 66, -R - 34, luce, 2), t.bl(s, D + 3, R + 30, D + 66, R + 34, ombra, 2)
    for v in (-1, 1):          # l'acqua sotto i condotti e sopra la camera
        for pozza in (((D + 8, v * 52), (D + 8, v * 68), (D + 22, v * 70), (D + 20, v * 56)), ((D + 54, v * 10), (D + 72, v * 10), (D + 66, v * 26), (D + 54, v * 20))):
            t.bp(s, acqua, *pozza), t.bl(s, *pozza[1], *pozza[2], viva)
    t.bp(s, buio, cupola(m, -57), cupola(m, -6), (D + 50, -22), (D + 58, -46), (D + 68, -R - 36), (D + 38, -R - 36), (D + 27, -62))
    t.bp(s, c(TERRA, 1), cupola(m, 55), cupola(m, 6), (D + 48, 22), (D + 50, 46), (D + 50, R + 36), (D + 24, R + 36), (D + 22, 60))
    t.bp(s, buio, (D, -R), *camera(m), (D, R))
    for g in (asp, sca):
        t.bp(s, c(PAGLIA, 7), g(28, -5), g(58, -5), g(58, 5), g(28, 5))
        t.bp(s, buio, g(58, -20), g(ALBERO + 6, -20), g(ALBERO + 6, 20), g(58, 20)), t.bl(s, *g(60, -20), *g(ALBERO - 8, -20), c(CROMO, 13), 2), t.bl(s, *g(60, 20), *g(ALBERO - 8, 20), c(CROMO, 13), 2)
        for e in (-26, 26):
            t.bl(s, *g(-1, e), *g(6, e * 0.92), c(CROMO, 14), 2)
        # il coperchio, lucidato a specchio: tondo sopra l'albero, con i dadi ciechi cromati in fila
        giro = [g(ALBERO + 40 * cos(a), 40 * sin(a)) for a in np.linspace(-pi / 2, pi / 2, 15)]
        t.bp(s, c(CROMO, 10), g(ALBERO - 4, -40), *giro, g(ALBERO - 4, 40)), t.bp(s, buio, g(ALBERO - 4, -31), *[g(ALBERO + 31 * cos(a), 31 * sin(a)) for a in np.linspace(-pi / 2, pi / 2, 15)], g(ALBERO - 4, 31))
        for a, b in zip(giro, giro[1:]):
            (xa, ya), (xb, yb) = t.b(s, *a), t.b(s, *b)
            t.l(xa, ya, xb, yb, c(CROMO, 15 if ya < CY - (D + 128) * K else 7 if xb > CX + 40 else 13), 2)
        t.bl(s, *g(ALBERO - 5, -43), *g(ALBERO - 5, 43), c(ASFALTO, 3), 2), t.bl(s, *g(ALBERO + 40, 0), *g(ALBERO + 50, 0), c(CROMO, 6), 7), t.bl(s, *g(ALBERO + 46, 0), *g(ALBERO + 51, 0), c(CROMO, 15), 5)
    # la candela, in fondo alla valle fra i due coperchi, con il suo cavo
    t.bp(s, c(CROMO, 9), (D + 36, -5), (D + 58, -5), (D + 58, 5), (D + 36, 5)), t.bp(s, c(CROMO, 13), (D + 78, -8), (D + 90, -8), (D + 90, 8), (D + 78, 8)), t.bp(s, buio, (D + 58, -7), (D + 78, -7), (D + 78, 7), (D + 58, 7)), t.bp(s, c(NEUTRO, 14), (D + 88, -4), (D + 112, -4), (D + 112, 4), (D + 88, 4)), t.bl(s, D + 97, -4, D + 97, 4, c(NEUTRO, 9))
    t.bp(s, c(ASFALTO, 6), (D + 108, -7), (D + 128, -7), (D + 128, 7), (D + 108, 7)), t.bl(s, D + 108, -4, D + 128, -4, c(ASFALTO, 12), 2)
    condotto(t, [t.b(s, u, v) for u, v in ((D + 126, 0), (D + 158, 2), (D + 190, 6))], 3, ASFALTO, (12, 8, 5))


def distribuzione_bialbero(t, s, m, fi, teta):
    """Le due valvole, i bicchierini, e i due alberi che girano a metà velocità: la camma tocca il bicchierino proprio quando la valvola è aperta."""
    for lato, (apre, dura) in ((-1, (345, 250)), (1, (128, 250))):
        al = alzata(fi, apre, dura) * 13
        g = asse_valvola(m, lato, al)          # la valvola scende, l'albero no
        fermo_ = asse_valvola(m, lato)
        largo = 26 if lato < 0 else 23
        chiaro, medio = (c(CROMO, 14), c(CROMO, 11)) if lato < 0 else (c(LUCI, 5), c(LUCI, 3)) if al > 1.5 else (c(LUCI, 4), c(CROMO, 6))
        t.bp(s, medio, g(-3, -largo), g(1, -largo), g(12, -5), g(20, -3), g(20, 3), g(12, 5), g(1, largo), g(-3, largo)), t.bl(s, *g(-3, -largo), *g(-3, largo), chiaro, 2), t.bl(s, *g(8), *g(94), c(CROMO, 12), 3)
        for k in range(6):
            q = 60 + al + (88 - 60 - al) * k / 5
            t.bl(s, *g(q, -12), *g(q + 3, 12), c(PAGLIA, 9 if k % 2 else 12), 2)
        t.bp(s, c(CROMO, 8), g(86, -18), g(106, -18), g(106, 18), g(86, 18)), t.bl(s, *g(106, -18), *g(106, 18), c(CROMO, 14), 2), t.bl(s, *g(86, -17), *g(105, -17), c(CROMO, 12), 2)
        # l'eccentrico: la punta guarda il bicchierino a metà dell'alzata
        x, y = t.b(s, *fermo_(ALBERO))
        xb, yb = t.b(s, *fermo_(ALBERO - 40))
        verso = atan2(yb - y, xb - x) + (radians(((fi - apre) % 720) - dura / 2)) / 2
        t.p(c(CROMO, 6), *[(x + K * r * cos(verso + d), y + K * r * sin(verso + d)) for r, d in [(34.5, 0), (30, 0.42), (22, 0.95)] + [(21.5, a) for a in np.linspace(1.2, 2 * pi - 1.2, 16)] + [(22, -0.95), (30, -0.42)]])
        t.o(x, y, 17 * K, c(CROMO, 10)), t.o(x, y, 9 * K, c(CROMO, 13)), t.o(x, y, 4 * K, c(ASFALTO, 2)), t.o(x + 7 * K * cos(verso + 1.2), y + 7 * K * sin(verso + 1.2), 1.5, c(ASFALTO, 3))


def testa_piatta(t, s, m):
    """La testa del 348: una lastra bassa e larga senza camere, coricata sul blocco tagliato di sbieco, con le valvole dritte e il coperchio smerlato."""
    R = m["B"] / 2
    ra, to = m["blocco"]
    pieno, luce, ombra, buio, acqua, viva = c(ra, to), c(ra, to + 3), c(ra, max(0, to - 2)), c(ASFALTO, 1), c(CIPRESSO, 8), c(CIPRESSO, 11)
    q = lambda *punti: [sulla_testa(m, n, e) for n, e in punti]
    linea = lambda a, b, col, w=1: t.bl(s, *sulla_testa(m, *a), *sulla_testa(m, *b), col, w)
    t.bp(s, pieno, *q((0, -R - 28), (62, -R - 24), (68, -58), (68, R + 34), (0, R + 36))), linea((1, -R - 28), (1, R + 36), c(CROMO, 11), 2), linea((2, -R - 28), (62, -R - 24), luce if s > 0 else ombra, 2)
    for pozza in (((8, -R - 16), (8, -R + 2), (20, -R + 4), (24, -R - 14)), ((10, 34), (10, 62), (22, 60), (22, 36)), ((44, -30), (44, 26), (54, 24), (54, -28))):          # l'acqua: sotto le sedi e sopra i condotti
        t.bp(s, acqua, *q(*pozza)), linea(pozza[1], pozza[2], viva)
    t.bp(s, buio, *q((0, -17), (12, -13), (18, 20), (26, R + 36), (56, R + 36), (48, 40), (40, 6), (26, -8), (12, 13), (0, 17)))          # aspirazione: larga, verso la valle
    t.bp(s, c(TERRA, 1), *q((22, -24), (40, -22), (50, -R - 25), (28, -R - 26)))          # scarico, dietro nel disegno: l'altra valvola sta più in là lungo il motore
    t.bp(s, c(PAGLIA, 7), *q((30, -5), (62, -5), (62, 5), (30, 5)))          # la guida della valvola
    linea((-4, -30), (24, -58), c(NEUTRO, 13), 5), linea((20, -54), (44, -78), c(NEUTRO, 14), 5), linea((40, -74), (56, -90), c(LUCI, 2), 7), linea((8, -42), (14, -48), c(CROMO, 12), 9)          # la candela, dalla parte larga del cuneo
    rc, tc = m["coperchio"]
    if m.get("liscio"):          # il MEL: una scatola liscia e larga, con la nervatura in cima e due viti
        t.bp(s, c(rc, tc), *q((68, -54), (112, -48), (126, -32), (128, 72), (114, 92), (68, 98))), t.bp(s, buio, *q((68, -46), (107, -41), (119, -28), (120, 67), (109, 84), (68, 90)))
        linea((112, -48), (127, -32), c(rc, min(15, tc + 5)), 2), linea((127, -32), (129, 72), c(rc, min(15, tc + 5)), 2), linea((129, 72), (115, 92), c(rc, max(0, tc - 2)), 2), linea((68, -60), (68, 104), c(CROMO, 11), 2)
        for e in (-10, 50):
            linea((128, e), (140, e), c(CROMO, 9), 4), linea((137, e - 7), (137, e + 7), c(CROMO, 13), 3)
        return
    t.bp(s, c(rc, tc), *q((68, -52), (108, -44), (122, -22), (114, 10), (126, 42), (124, 78), (108, 96), (68, 100))), t.bp(s, buio, *q((68, -44), (103, -37), (114, -20), (106, 10), (118, 44), (116, 73), (103, 88), (68, 92)))
    for a, b in (((109, -44), (123, -22)), ((123, -22), (115, 10)), ((115, 10), (127, 42)), ((127, 42), (125, 78))):          # la gobba, l'avvallamento e l'altra gobba: la W che dà il nome alla serie
        linea(a, b, c(rc, min(15, tc + 5)), 2)
    linea((68, -58), (68, 104), c(CROMO, 11), 2)


def testa(t, s, m):
    if m.get("emisferica"):
        return testa_emisferica(t, s, m)
    if m.get("bialbero"):
        return testa_bialbero(t, s, m)
    if m.get("inclinato"):
        return testa_piatta(t, s, m)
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
    elif m.get("impilati"):          # due condotti uno sopra l'altro: quello di sotto va in questo cilindro, quello di sopra al vicino
        t.bp(s, c(ASFALTO, 1), (D + 16, -R * 0.1), (D + 19, R * 0.62), (D + 30, R + 36), (D + 49, R + 36), (D + 42, R * 0.62), (D + 36, 0)), t.bp(s, c(MARE, 2), (D + 50, R * 0.34), (D + 55, R + 36), (D + 76, R + 36), (D + 76, R * 0.62), (D + 66, R * 0.26))
        t.bl(s, D + 52, R * 0.40, D + 53, R + 34, luce, 2), t.bl(s, D + 77, R * 0.60, D + 77, R + 34, ombra, 2)
    else:
        t.bp(s, c(ASFALTO, 1), (D + 18, -R * 0.1), (D + 22, R * 0.62), (D + 40, R + 36), (D + 68, R + 36), (D + 58, R * 0.6), (D + 46, 0))          # il condotto di aspirazione, dalla valle
    if not in_linea(m):
        t.bp(s, c(TERRA, 1), (D + 20, -R * 0.55), (D + 18, -R * 0.05), (D + 44, -R * 0.2), (D + 56, -R - 25), (D + 36, -R - 25), (D + 30, -R * 0.7))          # quello di scarico, verso fuori
    if m.get("porcospino"):          # il condotto alto e largo che sale quasi dritto verso la valle
        t.bp(s, c(ASFALTO, 1), (D + 16, -R * 0.05), (D + 26, R * 0.74), (D + 36, R + 36), (D + 82, R + 34), (D + 74, R * 0.72), (D + 52, 0)), t.bp(s, c(CIPRESSO, 8), (D + 66, -R - 10), (D + 80, -R - 6), (D + 80, -14), (D + 68, -18))
    if m.get("smerlato"):          # le due cupole, una per valvola, e la costola di ghisa in mezzo
        t.bp(s, c(ASFALTO, 1), (D, -R), (D + 14, -R * 0.82), (D + 27, -R * 0.45), (D + 26, -R * 0.12), (D + 15, 0), (D + 26, R * 0.12), (D + 28, R * 0.50), (D + 15, R * 0.86), (D, R))
    if m.get("largo"):          # la valle della testa è il collettore: alluminio, con il taglio che corre sotto il coperchio
        t.bp(s, c(CROMO, 7), (D + 30, R + 38), (D + 34, R + 8), (D + 72, R + 2), (D + 72, R - 14), (D + 91, R - 14), (D + 92, R + 38)), t.bp(s, c(MARE, 3), (D + 40, R + 38), (D + 38, R + 9), (D + 62, R + 4), (D + 68, R + 38)), t.bl(s, D + 30, R + 6, D + 74, R, c(CROMO, 13), 2), t.bl(s, D + 74, R - 14, D + 91, R - 14, c(CROMO, 13), 2)
    t.bl(s, D + 13, -R * 0.62, D + 34, -R - 20, c(NEUTRO, 13), 4), t.bl(s, D + 28, -R - 10, D + 36, -R - 26, c(CROMO, 8), 6)          # la candela
    rc, tc = m["coperchio"]
    if m.get("piatto"):          # largo quanto la testa, basso, con i galletti in mezzo
        t.bp(s, c(rc, tc), (D + 90, -34), (D + 136, -30), (D + 146, -16), (D + 146, 80), (D + 136, 96), (D + 90, 100)), t.bp(s, c(ASFALTO, 1), (D + 90, -27), (D + 132, -23), (D + 139, -13), (D + 139, 76), (D + 132, 89), (D + 90, 93))
        t.bl(s, D + 147, -16, D + 147, 80, c(rc, min(15, tc + 4)), 2), t.bl(s, D + 90, -38, D + 90, 104, c(CROMO, 11), 2)
        t.bl(s, D + 147, 32, D + 162, 32, c(CROMO, 10), 4), t.bl(s, D + 158, 20, D + 158, 44, c(CROMO, 13), 3)
        return
    q = 26 if m.get("porcospino") else 0          # le valvole che guardano fuori vogliono un coperchio più largo
    if m.get("smerlato"):          # lamiera nera, spalla bassa fuori con lo smerlo che gira attorno al tubo della candela, gobba alta verso la valle
        t.bp(s, c(rc, tc), (D + 90, -52), (D + 116, -50), (D + 124, -40), (D + 126, -14), (D + 144, 0), (D + 157, 16), (D + 157, 68), (D + 143, 90), (D + 90, 96)), t.bp(s, c(ASFALTO, 1), (D + 90, -44), (D + 112, -42), (D + 117, -35), (D + 119, -9), (D + 140, 8), (D + 150, 20), (D + 150, 64), (D + 138, 82), (D + 90, 88))
        for a, b in (((D + 125, -40), (D + 127, -14)), ((D + 127, -14), (D + 145, 0)), ((D + 158, 16), (D + 158, 68))):
            t.bl(s, *a, *b, c(rc, min(15, tc + 5)), 2)
        t.bl(s, D + 90, -56, D + 90, 100, c(CROMO, 11), 2), t.bl(s, D + 157, 42, D + 168, 42, c(CROMO, 9), 4), t.bl(s, D + 165, 34, D + 165, 50, c(CROMO, 13), 3)
        t.bl(s, D + 60, -R - 24, D + 98, -R - 36, c(NEUTRO, 13), 4)          # il cappuccio della candela, nel suo smerlo
        return
    t.bp(s, c(rc, tc), (D + 90, -24 - q), (D + 142, -12 - q), (D + 156, 14), (D + 156, 66), (D + 142, 88), (D + 90, 94)), t.bp(s, c(ASFALTO, 1), (D + 90, -16 - q), (D + 137, -6 - q), (D + 149, 17), (D + 149, 62), (D + 137, 81), (D + 90, 86))
    t.bl(s, D + 157, 14, D + 157, 66, c(rc, min(15, tc + 4)), 2), t.bl(s, D + 90, -28, D + 90, 98, c(CROMO, 11), 2)
    if m.get("alette"):          # pressofuso, con le alette che corrono lungo il motore: in sezione sono denti
        for v in range(16, 68, 9):
            t.bl(s, D + 156, v, D + 165, v, c(rc, 13), 3)
    if m.get("dadi"):          # il coperchio Y-block si tiene con due dadi in cima, sulle colonnette dell'alberino
        t.bl(s, D + 128, 40, D + 172, 40, c(CROMO, 8), 3), t.bl(s, D + 160, 30, D + 160, 50, c(CROMO, 6), 4), t.bl(s, D + 170, 33, D + 170, 47, c(CROMO, 14), 5)


def collettore(t, m):
    """I condotti fra le teste e la flangia del carburatore: sopra ci va la presa d'aria scelta."""
    D, R = m["D"], m["B"] / 2
    xf, yf = flangia_aria(m)
    if m.get("ceppo"):          # un tubo quadro fuso con la testa, e il carburatore imbullonato sopra
        ra, to = m["blocco"]
        x0, y0 = t.b(-1, D + 72, R + 32)
        x1, y1 = t.b(-1, D + 34, R + 32)
        t.p(c(ra, to), (x0, y0), (xf + 30, y0), (xf + 34, y0 + 5), (xf + 34, y1 + 4), (xf + 28, y1 + 9), (x1, y1 + 9)), t.p(c(MARE, 4), (x0 - 2, y0 + 6), (xf + 26, y0 + 6), (xf + 26, y1 + 1), (x1 - 2, y1 + 1)), t.l(x0, y0, xf + 30, y0, c(ra, to + 4), 2)
        t.r(xf - 17, yf + 4, 34, max(3, y0 - yf - 4), c(ra, to + 2)), t.r(xf - 9, yf + 4, 18, y0 - yf + 4, c(MARE, 4)), t.r(xf - 22, yf, 44, 5, c(CROMO, 6)), t.r(xf - 22, yf, 44, 2, c(CROMO, 13))
        xs, ys = flangia(m, 1)
        xa, ya = t.b(-1, D + 21, R + 36)
        for tinta, w in ((c(TERRA, 3), 19), (c(TERRA, 6), 15), (c(TERRA, 1), 8)):
            t.l(xa, ya, xa + 20, ya + 8, tinta, w), t.o(xa + 20, ya + 8, w / 2, tinta), t.l(xa + 20, ya + 8, xs, ys, tinta, w)
        return
    if m.get("bialbero"):          # l'aria entra da una parte e i gas escono dall'altra
        x0, y0 = t.b(-1, D + 53, -R - 36)
        for tinta, w in ((c(CROMO, 5), 23), (c(CROMO, 9), 19), (c(MARE, 4), 12)):
            for (xa, ya), (xb, yb) in zip(((x0, y0), (x0 - 16, y0 + 1)), ((x0 - 16, y0 + 1), (xf + 5, yf))):
                t.l(xa, ya, xb, yb, tinta, w), t.o(xb, yb, w / 2, tinta)
        t.r(x0 - 3, y0 - 15, 5, 30, c(CROMO, 7)), t.r(x0 - 3, y0 - 15, 2, 30, c(CROMO, 13)), t.r(xf, yf - 17, 6, 34, c(CROMO, 7)), t.r(xf, yf - 17, 2, 34, c(CROMO, 13))
        xs, ys = flangia(m, 1)
        xa, ya = t.b(-1, D + 37, R + 36)
        for tinta, w in ((c(ASFALTO, 3), 19), (c(ASFALTO, 7), 15), (c(TERRA, 1), 8)):          # smaltato di nero, come lo faceva la fabbrica
            t.l(xa, ya, xa + 24, ya + 6, tinta, w), t.o(xa + 24, ya + 6, w / 2, tinta), t.l(xa + 24, ya + 6, xs, ys, tinta, w)
        return
    if in_linea(m) and m["laterali"]:          # la luce è una sola, sul fianco del blocco: davanti si vede il collettore d'aspirazione tagliato, dietro scende quello di scarico
        x0, y0 = t.b(-1, D - 37, R + 88)
        for tinta, w in ((c(CROMO, 5), 23), (c(CROMO, 9), 19), (c(MARE, 4), 11)):
            for (xa, ya), (xb, yb) in zip(((x0, y0), (x0 + 18, y0), (xf - 6, y0 - 10), (xf, y0 - 26)), ((x0 + 18, y0), (xf - 6, y0 - 10), (xf, y0 - 26), (xf, yf + 5))):
                t.l(xa, ya, xb, yb, tinta, w), t.o(xb, yb, w / 2, tinta)
        t.r(x0 - 2, y0 - 16, 6, 34, c(CROMO, 7)), t.r(x0 - 2, y0 - 16, 2, 34, c(CROMO, 13))
        for dy in (-13, 11):
            t.r(x0 + 4, y0 + dy, 5, 4, c(PAGLIA, 10)), t.r(x0 + 4, y0 + dy, 5, 1, c(PAGLIA, 14))
        xs, ys = flangia(m, 1)
        xa, ya = t.b(-1, D - 72, R + 84)
        for tinta, w in ((c(TERRA, 3), 19), (c(TERRA, 6), 15), (c(TERRA, 1), 8)):
            t.l(xa, ya, xa + 20, ya + 8, tinta, w), t.o(xa + 20, ya + 8, w / 2, tinta), t.l(xa + 20, ya + 8, xs, ys, tinta, w)
        t.r(xf - 30, yf, 60, 6, c(CROMO, 6)), t.r(xf - 30, yf, 60, 2, c(CROMO, 13))
        return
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
            x0, y0 = t.b(s, *(sulla_testa(m, 24, R + 36) if m.get("inclinato") else (D + 38, R + 34)))
            x1, y1 = t.b(s, *(sulla_testa(m, 60, R + 36) if m.get("inclinato") else (D + 70, R + 34)))
            t.p(c(CROMO, 8), (x0, y0 + 5), (x1, y1 - 5), (CX + s * 34, yf + 4), (CX, yf + 4), (CX, yf + 44)), t.p(c(MARE, 4), (x0, y0), (x1, y1), (CX + s * 25, yf + 6), (CX + s * 3, yf + 6), (CX + s * 3, yf + 30)), t.l(x1, y1 - 5, CX + s * 34, yf + 4, c(CROMO, 14))
            if m.get("impilati"):
                t.l((x0 + x1) / 2, (y0 + y1) / 2, CX + s * 14, yf + 20, c(CROMO, 9), 3), t.l((x0 + x1) / 2, (y0 + y1) / 2 - 1, CX + s * 14, yf + 19, c(CROMO, 13), 1)
    t.r(xf - 36, yf, 72, 6, c(CROMO, 6)), t.r(xf - 36, yf, 72, 2, c(CROMO, 13))


def flangia_aria(m):
    """Dove si appoggia il carburatore."""
    if m.get("boxer"):
        return CX, CY - m["alta"] - m["su"]
    x, y = m.get("flangia", (92, -158))
    return (CX + x, CY + y) if in_linea(m) else (CX, presa(m))


def presa(m):
    """La quota della flangia del carburatore, nei motori a V."""
    return round(CY - (1.42 * m["D"] + (70 if not m["laterali"] else 20)) * cos(radians(m.get("bancata", 45))) * K - 10)


def moto(m, i, camma):
    """Le parti in moto al disegno i: albero, bielle, pistoni, gas, valvole."""
    t = sezione(m)
    corica = t.corica
    B, S, L, D = m["B"], m["S"], m["L"], m["D"]
    R, r = B / 2, S / 2
    fi0 = 720 * i / GIRI
    teta = radians(315 + fi0) if corica == pi / 4 else radians(fi0) - corica
    px, py = CX + K * r * sin(teta), CY - K * r * cos(teta)
    if m.get("boxer"):
        t.o(CX, CY, 34 * K, c(CROMO, 5))
        for g in (0, pi):          # due manovelle opposte: i pistoni vanno e vengono insieme, e si bilanciano da soli
            t.p(c(CROMO, 7 if g else 6), *[(x + K * 20 * sin(teta + g + e), y - K * 20 * cos(teta + g + e)) for x, y, e in ((CX, CY, -pi / 2), (CX + K * r * sin(teta + g), CY - K * r * cos(teta + g), -pi / 2), (CX + K * r * sin(teta + g), CY - K * r * cos(teta + g), 0), (CX + K * r * sin(teta + g), CY - K * r * cos(teta + g), pi / 2), (CX, CY, pi / 2))])
        t.o(CX, CY, 22 * K, c(CROMO, 10)), t.o(CX, CY, 8 * K, c(ASFALTO, 2))
    # il contrappeso
    a = teta + pi
    punti = [(CX + K * q * sin(a + d), CY - K * q * cos(a + d)) for q, d in [(r + 34, x) for x in np.linspace(-1.02, 1.02, 15)] + [(24, 1.9), (24, -1.9)]]
    if not m.get("boxer"):
        t.p(c(CROMO, 5), *punti)
    for d in () if m.get("boxer") else np.linspace(-1.0, 0.98, 16):
        t.l(*[(CX + K * (r + 33) * sin(a + d)), (CY - K * (r + 33) * cos(a + d))], CX + K * (r + 33) * sin(a + d + 0.12), CY - K * (r + 33) * cos(a + d + 0.12), c(CROMO, 11 if cos(a + d) > 0 else 7), 2)
    if not m.get("boxer"):
        t.p(c(CROMO, 7), *[(x + K * 21 * sin(teta + e), y - K * 21 * cos(teta + e)) for x, y, e in ((CX, CY, -pi / 2), (px, py, -pi / 2), (px, py, 0), (px, py, pi / 2), (CX, CY, pi / 2))])
        t.o(CX, CY, 33 * K, c(CROMO, 4)), t.o(CX, CY, 30 * K, c(CROMO, 10)), t.o(CX, CY, 9 * K, c(ASFALTO, 2))
    for s in reversed(bancate(m)):
        fi = (fi0 - (degrees(2 * corica) if s > 0 else 0)) % 720          # la bancata di sinistra di chi guarda precede l'altra di 90 gradi, come nell'ordine di accensione
        if m.get("boxer"):          # la manovella di sinistra sta dalla parte opposta, e il suo cilindro scoppia un giro dopo
            fi = (fi0 + (360 if s < 0 else 0)) % 720
            px, py = CX + s * K * r * sin(teta), CY - s * K * r * cos(teta)
        d = teta - s * corica + (pi if m.get("boxer") and s < 0 else 0)
        u = r * cos(d) + sqrt(L * L - (r * sin(d)) ** 2)          # lo spinotto
        cielo_, corto = u + 0.34 * B + (-6 if m.get("inclinato") else 6), 0.36 * B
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
        if m.get("emisferica") or m.get("bialbero"):
            t.bp(s, gas, (cielo_, -R + 1), (D, -R + 1), *camera(m, 1.5), (D, R - 1), (cielo_, R - 1))
        elif m.get("inclinato"):          # il gas sta tutto nel cilindro, a cuneo sotto il piano sbieco
            t.bp(s, gas, (cielo_, -R + 1), sulla_testa(m, -1, -R - 3), sulla_testa(m, -1, R - 2), (cielo_, R - 1))
        else:
            t.bp(s, gas, (cielo_, -R + 1), (D, -R + 1), (cima, -R * 0.5), (cima, R * 0.55), (D, R - 1), (cielo_, R - 1))
        if m["laterali"]:
            t.bp(s, gas, (D + 1, 0), (D + 11, 0), (D + 13, R + 42), (D + 1, R + 45))
        g = np.random.default_rng(i * 2 + (s > 0))
        for _ in range(int(3 + (D - cielo_) * 0.22)):
            uu, vv = cielo_ + g.random() * (D - cielo_ + 6), (g.random() - 0.5) * (B - 10)
            x, y = t.b(s, uu, vv)
            t.r(x, y, 3 if fi < 180 else 2, 2 if fi < 180 else 1, altro)
        if fi < 30 or fi > 705:          # la scintilla
            x, y = t.b(s, *sulla_testa(m, -5, -30)) if m.get("inclinato") else t.b(s, D + (12 if not m["laterali"] else 8), -R * 0.55 if not m["laterali"] else -4) if not (m.get("emisferica") or m.get("bialbero")) else t.b(s, D + 29, 0)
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
        if m.get("emisferica"):
            t.bl(s, cielo_, -R + 3, cielo_, R - 3, c(CROMO, 5)), pistone_bombato(t, s, m, cielo_), distribuzione_emisferica(t, s, m, fi, camma)
        elif m.get("bialbero"):
            t.bl(s, cielo_, -R + 3, cielo_, R - 3, c(CROMO, 5)), pistone_bombato(t, s, m, cielo_), distribuzione_bialbero(t, s, m, fi, teta)
        elif m.get("inclinato"):
            pistone_a_falde(t, s, m, cielo_), distribuzione_piatta(t, s, m, fi, camma)
        elif m.get("boxer"):
            t.verso = -1
            distribuzione(t, s, m, fi, camma)
            t.verso = 1
            t.o(px, py, 21 * K, c(CROMO, 4)), t.o(px, py, 18 * K, c(CROMO, 9)), t.o(px, py, 11 * K, c(CROMO, 13)), t.o(px, py, 4 * K, c(CROMO, 5))
            continue
        else:
            distribuzione(t, s, m, fi, camma)
    if not m.get("boxer"):
        t.o(px, py, 27 * K, c(CROMO, 4)), t.o(px, py, 24 * K, c(CROMO, 9)), t.o(px, py, 15 * K, c(CROMO, 13)), t.o(px, py, 5 * K, c(CROMO, 5))
    if not m.get("bialbero"):          # l'albero a camme, a metà velocità
        ca = teta / 2
        t.o(*camma, 13 * K, c(CROMO, 10))
        for e in (0.0, pi * 0.55, pi, pi * 1.55):
            t.o(camma[0] + 8 * K * sin(ca + e), camma[1] - 8 * K * cos(ca + e), 9 * K, c(CROMO, 8 + int(e) % 3 * 2))
        t.o(*camma, 5 * K, c(CROMO, 14))
    a = t.arr()
    ys, xs = np.nonzero(a)
    x, y = xs.min(), ys.min()
    return a[y : ys.max() + 1, x : xs.max() + 1], int(-x), int(-y)


def distribuzione(t, s, m, fi, camma):
    B, D = m["B"], m["D"]
    R = B / 2
    asp, sca = alzata(fi, 345, 250), alzata(fi, 128, 250)
    al, scarica = max(asp, sca) * 11, sca > asp
    ferro = c(TERRA, 9) if scarica and not m.get("porcospino") else c(CROMO, 12)
    if m["laterali"]:
        v, u = R + 27, D + al
        t.bl(s, u - 8, v, D - 92, v + 6, c(CROMO, 9), 3), t.bp(s, ferro, (u - 1, v - 17), (u + 3, v - 17), (u + 3, v + 17), (u - 1, v + 17), (u - 10, v + 4), (u - 10, v - 4))
        base = D - 96 + al
        for k in range(6):
            q = base + (D - 52 - base) * k / 5
            t.bl(s, q, v - 10, q + 4, v + 14, c(PAGLIA, 9 if k % 2 else 12), 2)
        t.bp(s, c(CROMO, 7), (base - 22, v - 8), (base, v - 8), (base, v + 13), (base - 22, v + 13)), t.bl(s, base, v - 9, base, v + 14, c(CROMO, 13), 2)
        if in_linea(m):          # la punteria lunga dell'otto, che arriva fino all'albero a camme
            x, y = t.b(s, base - 22, v + 2)
            t.l(x, y, x, camma[1] - 17 * K, c(CROMO, 5), 7), t.l(x, y, x, camma[1] - 17 * K, c(CROMO, 9), 5), t.l(x - 1, y, x - 1, camma[1] - 17 * K, c(CROMO, 13))
        return
    if m.get("porcospino"):          # dietro, l'altra valvola: lo scarico, che guarda fuori
        q = lambda a, e=0: (D + 20 - sca * 11 + a * cos(0.24) + e * sin(0.24), -R * 0.16 - a * sin(0.24) + e * cos(0.24))
        t.bp(s, c(TERRA, 8), q(-2, -17), q(1, -17), q(10, -4), q(10, 4), q(1, 17), q(-2, 17)), t.bl(s, *q(8), *q(96), c(CROMO, 8), 3)
        for k in range(7):
            w = 54 + sca * 11 + (92 - 54 - sca * 11) * k / 6
            t.bl(s, *q(w, -12), *q(w + 3, 12), c(PAGLIA, 7 if k % 2 else 10), 2)
        t.bl(s, *q(94, -11), *q(94, 11), c(CROMO, 10), 3), t.bl(s, *q(99), D + 126, 8, c(CROMO, 7), 5)
        al = asp * 11
    # la valvola è inclinata verso la valle: la testa sul cilindro, la coda sotto il bilanciere
    u0, v0, inc = D + 19 - al, R * 0.05, 0.45 if m.get("porcospino") else 0.36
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
    if m.get("boxer"):          # l'asta corre coricata, e la punteria spinge di lato
        bx, by = camma[0] + s * (34 + al * 0.7) * K, camma[1]
        t.l(ax, ay, bx, by, c(CROMO, 5), 4), t.l(ax, ay, bx, by, c(CROMO, 13), 2), t.l(bx, by, bx - s * 10, by, c(CROMO, 7), 7), t.l(bx, by, bx - s * 4, by, c(CROMO, 12), 7)
        return
    bx, by = camma[0] + (0 if in_linea(m) else s * 16 * K), camma[1] - 20 * K - al * K * 0.7
    t.l(ax, ay, bx, by, c(CROMO, 5), 4), t.l(ax, ay, bx, by, c(CROMO, 13), 2), t.l(bx, by, bx - s * 3, by + 11, c(CROMO, 7), 7), t.l(bx, by, bx - s * 1, by + 4, c(CROMO, 12), 7)


def pistone_bombato(t, s, m, cielo_):
    """La cupola del pistone, che riempie quella della testa: gli stessi toni del mantello, spicchio per spicchio."""
    largo, toni = m["B"] / 2 - 5, (7, 9, 12, 14, 15, 13, 11, 10, 9, 8, 7, 6)
    alto = lambda v: 21 * sqrt(max(0, 1 - (v / largo) ** 2)) ** 0.8
    n = len(toni)
    for i in range(n):
        a, b = -largo + 2 * largo * i / n, -largo + 2 * largo * (i + 1) / n
        t.bp(s, c(CROMO, toni[i] if s > 0 else toni[n - 1 - i]), (cielo_, a), (cielo_ + alto(a), a), (cielo_ + alto(b), b), (cielo_, b))
    orlo = [(cielo_ + alto(v), v) for v in np.linspace(-largo, largo, 13)]
    for a, b in zip(orlo, orlo[1:]):
        t.bl(s, *a, *b, c(CROMO, 14))


def pistone_a_falde(t, s, m, cielo_):
    """Il colmo del pistone del 348: due falde a 16 gradi, una parallela alla testa e l'altra che apre il cuneo dove scocca la scintilla."""
    largo, toni = m["B"] / 2 - 2, (7, 8, 10, 11, 13, 15, 13, 11, 9, 8, 7, 6)
    alto = lambda v: (largo - abs(v)) * tan(radians(m["inclinato"]))
    n = len(toni)
    for i in range(n):
        a, b = -largo + 2 * largo * i / n, -largo + 2 * largo * (i + 1) / n
        t.bp(s, c(CROMO, toni[i] if s > 0 else toni[n - 1 - i]), (cielo_, a), (cielo_ + alto(a), a), (cielo_ + alto(b), b), (cielo_, b))
    t.bl(s, cielo_, -largo, cielo_ + alto(0), 0, c(CROMO, 14)), t.bl(s, cielo_ + alto(0), 0, cielo_, largo, c(CROMO, 14))


def distribuzione_piatta(t, s, m, fi, camma):
    """Le valvole del 348, dritte sul piano della testa, con il bilanciere di lamiera sul suo perno a sfera."""
    asp, sca = alzata(fi, 345, 250), alzata(fi, 128, 250)
    al, scarica = max(asp, sca) * 11, sca > asp
    ferro = c(TERRA, 9) if scarica else c(CROMO, 12)
    q = lambda n, e: sulla_testa(m, n, e)
    linea = lambda a, b, col, w=1: t.bl(s, *q(*a), *q(*b), col, w)
    n0 = 3 - al
    t.bp(s, ferro, q(n0 - 3, -21), q(n0, -21), q(n0 + 9, -4), q(n0 + 9, 4), q(n0, 21), q(n0 - 3, 21)), linea((n0 + 7, 0), (n0 + 92, 0), c(CROMO, 11), 3)
    for k in range(7):
        h = 63 + (25 - al) * k / 6          # la molla si schiaccia contro la testa
        linea((h, -12), (h + 3, 12), c(PAGLIA, 9 if k % 2 else 12), 2)
    linea((90 - al, -12), (90 - al, 12), c(CROMO, 13), 3)
    coda, perno, asta = (95 - al, 0), (100, 34), (90 + al * 0.7, 66)
    t.bp(s, c(CROMO, 10), q(coda[0] + 3, -6), q(perno[0] + 8, perno[1]), q(asta[0] + 7, asta[1] + 5), q(asta[0] - 1, asta[1] + 5), q(perno[0] - 7, perno[1]), q(coda[0] - 2, 5))
    linea((perno[0] - 34, perno[1]), (perno[0] + 9, perno[1]), c(CROMO, 7), 3)
    x, y = t.b(s, *q(*perno))
    t.o(x, y, 4, c(CROMO, 5)), t.o(x, y, 2, c(CROMO, 14))
    ax, ay = t.b(s, *q(*asta))
    bx, by = camma[0] + s * 16 * K, camma[1] - 20 * K - al * K * 0.7
    t.l(ax, ay, bx, by, c(CROMO, 5), 4), t.l(ax, ay, bx, by, c(CROMO, 13), 2), t.l(bx, by, bx - s * 3, by + 11, c(CROMO, 7), 7), t.l(bx, by, bx - s * 1, by + 4, c(CROMO, 12), 7)


def distribuzione_emisferica(t, s, m, fi, camma):
    """Due valvole contrapposte, ognuna con il suo bilanciere sul suo alberino: corto quello dell'aspirazione, lungo quello dello scarico."""
    D = m["D"]
    alzate = {1: alzata(fi, 345, 250) * 13, -1: alzata(fi, 128, 250) * 13}
    # alberino, punta dell'asta, e quanto si scosta la punteria dal centro dell'albero a camme
    leve = {1: ((D + 134, 56), (D + 122, 31), 15), -1: ((D + 150, -15), (D + 141, 39), 5)}
    for lato in (-1, 1):
        al, (_, (ua, va), scosta) = alzate[lato], leve[lato]
        ax, ay = t.b(s, ua + al * 0.75, va)
        bx, by = camma[0] + s * scosta, camma[1] - 21 * K - al * K * 0.7
        t.l(ax, ay, bx, by, c(CROMO, 4), 4), t.l(ax, ay, bx, by, c(CROMO, 13), 2), t.l(bx, by, bx, by + 9, c(CROMO, 7), 7), t.l(bx, by, bx, by + 3, c(CROMO, 12), 7)
    for lato in (-1, 1):
        al = alzate[lato]
        g = asse_valvola(m, lato, al)          # la valvola scende lungo il suo asse
        largo = 26 if lato > 0 else 23
        chiaro, medio = (c(CROMO, 14), c(CROMO, 11)) if lato > 0 else (c(LUCI, 5), c(LUCI, 3)) if al > 1.5 else (c(LUCI, 4), c(CROMO, 6))
        t.bp(s, medio, g(-3, -largo), g(1, -largo), g(12, -5), g(20, -3), g(20, 3), g(12, 5), g(1, largo), g(-3, largo)), t.bl(s, *g(-3, -largo), *g(-3, largo), chiaro, 2), t.bl(s, *g(8), *g(STELO - 2), c(CROMO, 12), 3)
        sotto, sopra = 57 + al, 95          # la molla, che si schiaccia contro la testa ferma
        for k in range(7):
            q = sotto + (sopra - sotto) * k / 6
            t.bl(s, *g(q, -13), *g(q + 3, 13), c(PAGLIA, 9 if k % 2 else 12), 2)
        t.bl(s, *g(97, -13), *g(97, 13), c(CROMO, 13), 3)
    for lato in (1, -1):
        al, ((up, vp), (ua, va), _) = alzate[lato], leve[lato]
        ut, vt = asse_valvola(m, lato, al)(STELO)
        ua += al * 0.75
        t.bp(s, NERO, (ut - 4, vt + 7 * lato), (ut + 9, vt + 8 * lato), (up + 14, vp + 3 * lato), (ua + 10, va - 8 * lato), (ua - 4, va - 8 * lato), (up - 12, vp - 2 * lato), (ut - 3, vt - 8 * lato))
        t.bp(s, c(CROMO, 10), (ut - 1, vt + 5 * lato), (ut + 6, vt + 6 * lato), (up + 11, vp + 2 * lato), (ua + 7, va - 6 * lato), (ua - 1, va - 6 * lato), (up - 9, vp - 2 * lato), (ut, vt - 5 * lato)), t.bl(s, ut + 6, vt + 6 * lato, up + 11, vp + 2 * lato, c(CROMO, 14)), t.bl(s, up + 11, vp + 2 * lato, ua + 7, va - 6 * lato, c(CROMO, 14))
        x, y = t.b(s, up, vp)
        t.o(x, y, 5, NERO), t.o(x, y, 4, c(CROMO, 7)), t.o(x, y, 2, c(CROMO, 14))


# --- quello che si monta: le prese d'aria e gli scarichi. L'ancora è la flangia

def stromberg(t, x, y, numero="97"):
    """Uno Stromberg 97 visto di fronte, 27 pixel d'altezza: la base, la vaschetta con il numero, la bocca svasata."""
    t.r(x - 13, y - 28, 28, 28, NERO), t.r(x - 12, y - 4, 24, 4, c(CROMO, 6)), t.r(x - 12, y - 4, 24, 1, c(CROMO, 13)), t.tubo(x - 10, y - 16, 20, 12, PAGLIA, (7, 9, 11, 12, 10, 8, 7, 6))
    t.p(c(PAGLIA, 9), (x - 9, y - 17), (x + 9, y - 17), (x + 12, y - 25), (x - 12, y - 25)), t.p(c(PAGLIA, 11), (x - 9, y - 17), (x - 4, y - 17), (x - 6, y - 25), (x - 12, y - 25)), t.r(x - 13, y - 27, 27, 3, c(PAGLIA, 10)), t.r(x - 13, y - 27, 27, 1, c(PAGLIA, 14))
    t.r(x - 8, y - 16, 17, 11, c(PAGLIA, 5)), t.r(x - 7, y - 15, 15, 9, c(PAGLIA, 10)), t.r(x - 7, y - 15, 15, 1, c(PAGLIA, 13)), t.testo(numero, x + 0.5, y - 14, c(TERRA, 3), 0, True)
    for q in (-11, 9):
        t.r(x + q, y - 3, 2, 2, c(CROMO, 13))
    t.r(x + 10, y - 12, 5, 2, c(CROMO, 12)), t.r(x + 13, y - 12, 2, 8, c(CROMO, 9))


def rochester(t, x, y):
    """Un doppio corpo Rochester 2G in 22 pixel: vaschetta quadrata di zinco dorato, base nera, vite del minimo."""
    t.r(x - 14, y - 23, 28, 23, NERO), t.r(x - 13, y - 4, 26, 4, c(CROMO, 5)), t.r(x - 13, y - 4, 26, 1, c(CROMO, 12)), t.r(x - 13, y - 18, 26, 13, c(PAGLIA, 7)), t.r(x - 13, y - 18, 26, 1, c(PAGLIA, 12)), t.r(x - 13, y - 17, 5, 12, c(PAGLIA, 10)), t.r(x + 9, y - 17, 4, 12, c(PAGLIA, 5))
    t.r(x - 5, y - 15, 11, 8, c(PAGLIA, 9)), t.r(x - 5, y - 15, 11, 1, c(PAGLIA, 13)), t.r(x - 3, y - 11, 7, 1, c(PAGLIA, 5)), t.r(x - 10, y - 22, 20, 4, c(PAGLIA, 8)), t.r(x - 10, y - 22, 20, 1, c(PAGLIA, 13))
    for q in (-11, 9):
        t.r(x + q, y - 20, 2, 2, c(CROMO, 13))
    t.r(x + 13, y - 9, 4, 3, c(CROMO, 11)), t.r(x + 13, y - 9, 4, 1, c(CROMO, 14))


def filtrino(t, x, y):
    """Il cappellotto cromato con le feritoie."""
    t.r(x - 17, y - 16, 34, 16, NERO), t.r(x - 14, y - 3, 28, 3, c(CROMO, 5)), t.tubo(x - 16, y - 12, 32, 10, CROMO, (14, 15, 13, 11, 9, 8, 7, 6, 5), True), t.r(x - 13, y - 14, 26, 2, c(CROMO, 13)), t.r(x - 9, y - 15, 18, 1, c(CROMO, 11))
    for i in range(5):
        t.r(x - 13 + i * 5.6, y - 8, 4, 3, c(ASFALTO, 2)), t.r(x - 13 + i * 5.6, y - 9, 4, 1, c(NEUTRO, 15))
    t.r(x - 3, y - 19, 6, 5, NERO), t.r(x - 2, y - 18, 4, 4, c(PAGLIA, 10)), t.r(x - 2, y - 18, 4, 1, c(PAGLIA, 14)), t.r(x - 5, y - 17, 10, 2, c(PAGLIA, 11))


def presa_di_marca(t, x, y, quale, corpo):
    """Le alimentazioni che ha avuto una macchina sola, o quasi."""
    def collettore_alettato(largo, alto):
        t.p(c(CROMO, 7), (x - largo, y), (x + largo, y), (x + largo - 8, y - alto), (x - largo + 8, y - alto)), t.r(x - largo, y - 3, 2 * largo, 3, c(CROMO, 5)), t.r(x - largo + 8, y - alto, 2 * largo - 16, 2, c(CROMO, 14))
        for i in range(int((2 * largo - 24) / 6)):
            t.r(x - largo + 13 + i * 6, y - alto + 3, 2, alto - 7, c(CROMO, 13)), t.r(x - largo + 15 + i * 6, y - alto + 3, 2, alto - 7, c(CROMO, 4))
    if quale == 4:          # due Stromberg 97 su un collettore alettato, con i filtrini
        collettore_alettato(56, 15)
        for X in (x - 28, x + 28):
            stromberg(t, X, y - 15), filtrino(t, X, y - 41)
        t.r(x - 6, y - 32, 13, 9, NERO), t.r(x - 5, y - 31, 11, 7, c(PAGLIA, 9)), t.r(x - 5, y - 31, 11, 2, c(PAGLIA, 13)), t.r(x - 2, y - 36, 5, 5, c(CROMO, 11))          # il blocchetto che divide la benzina
        for s in (-1, 1):
            t.l(x + s * 6, y - 28, x + s * 13, y - 28, c(TERRA, 11), 2)
        t.r(x - 14, y - 21, 29, 2, c(CROMO, 13)), t.r(x - 14, y - 19, 29, 1, c(CROMO, 5))
    elif quale == 5:          # tre in fila, a bocca aperta
        collettore_alettato(62, 13)
        for X in (x - 40, x, x + 40):
            stromberg(t, X, y - 13), t.o(X, y - 41, 14, NERO, 4.4), t.o(X, y - 41, 13, c(PAGLIA, 12), 3.4), t.o(X, y - 41, 11, c(PAGLIA, 5), 2.4)
            for d in (-5, 5):
                t.o(X + d, y - 41, 4, NERO, 1.6), t.r(X + d - 2, y - 41, 5, 1, c(CROMO, 12))
        t.r(x - 26, y - 21, 12, 2, c(CROMO, 13)), t.r(x + 14, y - 21, 12, 2, c(CROMO, 13))
        condotto(t, ((x - 54, y - 23), (x - 58, y - 14), (x - 50, y - 5), (x, y - 4), (x + 50, y - 5), (x + 57, y - 10)), 3, TERRA, (13, 10, 7)), t.r(x - 4, y - 8, 9, 7, NERO), t.r(x - 3, y - 7, 7, 5, c(PAGLIA, 10)), t.r(x - 3, y - 7, 7, 1, c(PAGLIA, 14))
    elif quale in (15, 16):          # i tre Rochester di fabbrica: con tre filtrini cromati (Pontiac) o sotto un solo filtro ovale (Chevrolet)
        t.p(c(ASFALTO if quale == 16 else MARE, 5 if quale == 16 else 8), (x - 66, y), (x + 66, y), (x + 58, y - 9), (x - 58, y - 9)), t.r(x - 58, y - 9, 116, 1, c(CROMO, 12)), t.r(x - 66, y - 2, 132, 2, c(CROMO, 4))
        for X in (x - 40, x, x + 40):
            rochester(t, X, y - 9)
        t.r(x - 27, y - 15, 14, 2, c(CROMO, 13)), t.r(x + 13, y - 15, 14, 2, c(CROMO, 13)), t.r(x - 27, y - 13, 14, 1, c(CROMO, 5)), t.r(x + 13, y - 13, 14, 1, c(CROMO, 5))          # la tiranteria
        condotto(t, ((x - 57, y - 18), (x - 60, y - 9), (x - 52, y - 5), (x, y - 5), (x + 52, y - 5), (x + 58, y - 12)), 3, TERRA, (13, 10, 7))
        if quale == 15:
            for X in (x - 40, x, x + 40):
                filtrino(t, X, y - 31)
        else:
            t.r(x - 66, y - 47, 132, 15, NERO), t.tubo(x - 65, y - 46, 130, 13, CROMO, (14, 13, 11, 9, 7, 6, 5, 4), True), t.r(x - 62, y - 49, 124, 3, c(CROMO, 13)), t.r(x - 62, y - 49, 124, 1, c(CROMO, 15)), t.r(x - 62, y - 35, 124, 2, c(CROMO, 4))
            for i in range(26):
                t.r(x - 59 + i * 4.6, y - 43, 2, 6, c(TERRA, 6))
            for X in (x - 40, x, x + 40):
                t.r(X - 4, y - 53, 9, 5, NERO), t.r(X - 3, y - 52, 7, 3, c(CROMO, 12)), t.r(X - 3, y - 52, 7, 1, c(CROMO, 15))
    elif quale == 6:          # quattro doppi corpi Weber, otto cornetti lucidi
        t.r(x - 62, y - 5, 124, 5, c(CROMO, 6)), t.r(x - 62, y - 5, 124, 1, c(CROMO, 13))
        for k in range(4):
            X = x - 46.5 + k * 31
            for d in (-7, 7):
                t.p(NERO, (X + d - 6, y - 16), (X + d + 6, y - 16), (X + d * 0.6 + 6, y - 5), (X + d * 0.6 - 6, y - 5)), t.p(c(CROMO, 9), (X + d - 5, y - 16), (X + d + 5, y - 16), (X + d * 0.6 + 5, y - 5), (X + d * 0.6 - 5, y - 5)), t.l(X + d - 3, y - 16, X + d * 0.6 - 3, y - 6, c(CROMO, 14), 2)
            t.r(X - 15, y - 37, 30, 22, NERO), t.r(X - 14, y - 36, 28, 20, c(CROMO, 7)), t.r(X - 14, y - 36, 28, 2, c(CROMO, 13)), t.r(X - 14, y - 36, 2, 20, c(CROMO, 11)), t.r(X - 14, y - 18, 28, 2, c(CROMO, 5))
            t.r(X - 9, y - 32, 18, 9, c(PAGLIA, 9)), t.r(X - 9, y - 32, 18, 2, c(PAGLIA, 13)), t.r(X - 9, y - 24, 18, 1, c(PAGLIA, 6)), t.r(X - 1, y - 30, 2, 5, c(PAGLIA, 6))
            for d in (-9, 7):
                t.r(X + d, y - 21, 2, 2, c(CROMO, 13))
            for d in (-7, 7):
                Z = X + d
                t.p(NERO, (Z - 9, y - 63), (Z + 9, y - 63), (Z + 6, y - 54), (Z + 6, y - 36), (Z - 6, y - 36), (Z - 6, y - 54))
                for a, b, tono in ((-1, -0.55, 9), (-0.55, -0.1, 14), (-0.1, 0.35, 11), (0.35, 0.7, 8), (0.7, 1, 5)):
                    t.p(c(CROMO, tono), (Z + 7 * a, y - 62), (Z + 7 * b, y - 62), (Z + 5 * b, y - 54), (Z + 5 * b, y - 37), (Z + 5 * a, y - 37), (Z + 5 * a, y - 54))
                t.o(Z, y - 63, 7.4, NERO, 3.4), t.o(Z, y - 63, 6.6, c(CROMO, 14), 2.6), t.o(Z, y - 63, 5, c(ASFALTO, 1), 1.6)
        t.r(x - 62, y - 13, 124, 3, NERO), t.r(x - 62, y - 12, 124, 1, c(CROMO, 13))
    elif quale == 7:          # il Paxton centrifugo: la chiocciola di lato, il tubo, il cappello d'alluminio sul quadricorpo
        corpo(x, 44, 24)
        t.p(NERO, (x - 33, y - 24), (x + 32, y - 24), (x + 37, y - 34), (x + 28, y - 50), (x - 26, y - 50), (x - 36, y - 40)), t.p(c(CROMO, 9), (x - 32, y - 25), (x + 31, y - 25), (x + 36, y - 34), (x + 27, y - 49), (x - 26, y - 49), (x - 35, y - 39)), t.p(c(CROMO, 13), (x - 35, y - 39), (x - 26, y - 49), (x + 27, y - 49), (x + 30, y - 44), (x - 24, y - 44), (x - 31, y - 37)), t.r(x - 32, y - 28, 64, 3, c(CROMO, 6))
        for i in range(6):
            t.r(x - 12 + i * 7, y - 42, 2, 13, c(CROMO, 13)), t.r(x - 10 + i * 7, y - 42, 2, 13, c(CROMO, 5))
        X, Y = x - 86, y - 34
        t.p(NERO, (X + 6, y - 16), (x - 22, y - 9), (x - 22, y), (X, y), (X - 8, y - 8)), t.p(c(CROMO, 6), (X + 6, y - 15), (x - 22, y - 8), (x - 22, y - 1), (X, y - 1), (X - 7, y - 8)), t.r(X, y - 2, x - 22 - X, 2, c(CROMO, 4)), t.l(X + 20, y - 13, x - 22, y - 8, c(CROMO, 13)), t.o(X + 36, y - 6, 2, NERO), t.o(X + 48, y - 5, 2, NERO)          # la staffa che la regge al motore
        giri = [(X + (15 + 8 * q) * cos(a), Y + (15 + 8 * q) * sin(a)) for q, a in zip(np.linspace(0, 1, 14), np.linspace(radians(-50), radians(270), 14))]
        condotto(t, giri + [(X + 16, Y - 25), (X + 34, Y - 20), (x - 34, y - 38)], 17, CROMO, (11, 14, 13, 11, 10, 9, 8, 6, 5), tondo=True)          # la chiocciola che si allarga e soffia nel tubo
        g = giro(X + 33, Y - 20, 25)
        for u in (-6, 5):
            t.p(NERO, g(u - 3, -11), g(u + 3, -11), g(u + 3, 11), g(u - 3, 11)), t.p(c(LUCI, 3), g(u - 2, -10), g(u + 2, -10), g(u + 2, 10), g(u - 2, 10)), t.p(c(LUCI, 5), g(u - 2, -10), g(u + 2, -10), g(u + 2, -5), g(u - 2, -5))
        t.o(X, Y, 18, NERO), t.o(X, Y, 17, c(CROMO, 6)), t.anello(X, Y, 17, c(CROMO, 12)), t.anello(X, Y, 14.4, c(CROMO, 3), None, 2), t.o(X, Y, 11.4, c(CROMO, 9)), t.anello(X, Y, 11.4, c(CROMO, 13))          # la puleggia, con la sua gola
        for i in range(5):
            a = i * 2 * pi / 5 - 0.3
            t.o(X + 7.4 * cos(a), Y + 7.4 * sin(a), 2, NERO)
        t.o(X, Y, 3.4, c(CROMO, 14)), t.o(X, Y, 1.4, c(LUCI, 3))
        for i in range(7):          # le viti della carcassa
            a = radians(110 + i * 26)
            t.r(X + 27 * cos(a) - 1, Y + 27 * sin(a) - 1, 2, 2, c(CROMO, 4))
    elif quale == 8:          # i condotti da trenta pollici: ogni bancata respira dal quadricorpo dell'altra
        t.r(x - 50, y - 6, 100, 6, c(CROMO, 6)), t.r(x - 50, y - 6, 100, 1, c(CROMO, 13))
        for s in (1, -1):
            condotto(t, ((x + s * 42, y - 9), (x + s * 24, y - 15), (x - s * 30, y - 38), (x - s * 74, y - 44), (x - s * 118, y - 38)), 25, CROMO, (11, 14, 11, 7, 4, 10, 14, 10, 7, 4, 9, 13, 9, 6, 4), liscia=True)
        for s in (-1, 1):          # gli attacchi alle teste
            t.p(NERO, (x + s * 32, y - 28), (x + s * 56, y - 16), (x + s * 56, y), (x + s * 38, y)), t.p(c(CROMO, 8), (x + s * 35, y - 25), (x + s * 54, y - 15), (x + s * 54, y - 1), (x + s * 40, y - 1)), t.p(c(CROMO, 13), (x + s * 35, y - 25), (x + s * 54, y - 15), (x + s * 54, y - 12), (x + s * 36, y - 21))
            for X, Y in ((44, 14), (49, 6)):
                t.r(x + s * X - 1, y - Y, 3, 3, c(CROMO, 4)), t.r(x + s * X - 1, y - Y, 2, 1, c(CROMO, 13))
        for s in (-1, 1):
            X = x + s * 122
            t.r(X - 25, y - 52, 50, 28, NERO), t.r(X - 24, y - 51, 48, 26, c(CROMO, 8)), t.r(X - 24, y - 51, 48, 2, c(CROMO, 14)), t.r(X - 24, y - 28, 48, 3, c(CROMO, 5))
            for k in range(4):
                t.r(X - 19 + k * 10, y - 45, 7, 14, c(CROMO, 5)), t.r(X - 19 + k * 10, y - 45, 7, 1, c(CROMO, 3)), t.r(X - 13 + k * 10, y - 45, 1, 14, c(CROMO, 12))
            quadricorpo_basso(t, X, y - 52), t.tubo(X - 32, y - 82, 64, 10, CROMO, (15, 13, 11, 9, 7, 5), True), t.r(X - 30, y - 79, 60, 5, c(PAGLIA, 12)), t.r(X - 34, y - 84, 68, 3, c(CROMO, 13)), t.r(X - 34, y - 73, 68, 2, c(CROMO, 5)), t.r(X - 4, y - 88, 8, 4, c(CROMO, 12))
            for i in range(14):
                t.r(X - 28 + i * 4.2, y - 79, 1, 5, c(TERRA, 7))
    elif quale == 9:          # l'Hyper Pak: sei condotti lunghissimi che girano verso il parafango, e il quadricorpo laggiù
        t.r(x - 34, y - 5, 68, 5, c(CROMO, 6)), t.r(x - 34, y - 5, 68, 1, c(CROMO, 13))
        X = x + 90
        t.r(X - 27, y - 62, 52, 50, NERO), t.r(X - 26, y - 61, 50, 48, c(CROMO, 8)), t.r(X - 26, y - 61, 50, 2, c(CROMO, 14)), t.r(X + 20, y - 59, 4, 46, c(CROMO, 5)), t.r(X - 26, y - 16, 50, 3, c(CROMO, 5))
        for i in range(3):
            t.r(X - 14 + i * 12, y - 54, 2, 36, c(CROMO, 13)), t.r(X - 12 + i * 12, y - 54, 2, 36, c(CROMO, 4))
        for k in range(6):          # dal più lungo al più corto
            a, b = x - 29 + k * 11.4, y - 57 + k * 8
            condotto(t, ((a, y - 3), (a - 2 + k * 0.4, (y + b) / 2 - 2), (a + 12 - k, b + 1), (a + 34 - k * 4, b), (X - 30, b + 1), (X - 22, b + 1)), 9, CROMO, (12, 14, 12, 9, 7, 5, 4))
            t.r(X - 26, b - 5, 5, 12, NERO), t.r(X - 25, b - 4, 3, 10, c(CROMO, 10)), t.r(X - 25, b - 4, 3, 2, c(CROMO, 14)), t.r(a - 6, y - 6, 12, 4, NERO), t.r(a - 5, y - 5, 10, 3, c(CROMO, 10)), t.r(a - 5, y - 5, 10, 1, c(CROMO, 14))
        quadricorpo_basso(t, X, y - 62), t.r(X - 30, y - 100, 60, 17, NERO), t.tubo(X - 26, y - 95, 52, 10, LUCI, (4, 3, 3, 2, 2, 1), True), t.r(X - 30, y - 99, 60, 4, c(CROMO, 9)), t.r(X - 30, y - 99, 60, 1, c(CROMO, 15)), t.r(X - 30, y - 86, 60, 3, c(CROMO, 6)), t.r(X - 4, y - 103, 8, 4, c(CROMO, 13))
        for i in range(12):
            t.r(X - 23 + i * 4, y - 94, 1, 7, c(LUCI, 5))
    elif quale == 10:          # il Latham assiale: il cilindro a costole con gli undici stadi, quattro carburatori orizzontali sul fianco
        t.p(NERO, (x - 46, y), (x + 46, y), (x + 40, y - 20), (x - 40, y - 20)), t.p(c(CROMO, 7), (x - 44, y), (x + 44, y), (x + 39, y - 20), (x - 39, y - 20)), t.r(x - 44, y - 3, 88, 3, c(CROMO, 5))
        t.tubo(x - 72, y - 62, 144, 42, CROMO, (12, 15, 14, 12, 11, 10, 9, 8, 7, 6, 5, 4), True), t.p(NERO, (x + 72, y - 62), (x + 86, y - 54), (x + 90, y - 41), (x + 86, y - 28), (x + 72, y - 20)), t.p(c(CROMO, 7), (x + 72, y - 60), (x + 84, y - 53), (x + 88, y - 41), (x + 84, y - 29), (x + 72, y - 22)), t.p(c(CROMO, 13), (x + 72, y - 60), (x + 84, y - 53), (x + 86, y - 47), (x + 72, y - 52))
        for i in range(12):          # le costole della carcassa: una per stadio
            X = x - 71 + i * 12.6
            t.r(X, y - 65, 5, 48, NERO), t.tubo(X + 1, y - 64, 3, 46, CROMO, (14, 15, 14, 13, 12, 11, 9, 8, 7, 6, 5), True)
        t.r(x - 98, y - 58, 22, 34, NERO), t.r(x - 78, y - 47, 8, 12, NERO), t.r(x - 77, y - 46, 6, 10, c(CROMO, 9)), t.r(x - 77, y - 46, 6, 2, c(CROMO, 14))          # la puleggia, di taglio, con le sue tre gole
        for i in range(3):
            t.tubo(x - 97 + i * 7, y - 57, 3, 32, CROMO, (12, 15, 13, 11, 9, 7, 5), True), t.tubo(x - 94 + i * 7, y - 54, 4, 26, ASFALTO, (9, 6, 4, 2), True)
        for i, X in enumerate((x - 48, x - 16, x + 16, x + 48)):
            t.r(X - 12, y - 24, 24, 20, NERO), t.tubo(X - 11, y - 23, 22, 18, PAGLIA, (7, 9, 11, 12, 10, 8, 7, 6)), t.r(X - 11, y - 8, 22, 3, c(PAGLIA, 6)), t.r(X - 7, y - 16, 14, 1, c(PAGLIA, 6)), t.r(X - 2, y - 13, 4, 4, c(CROMO, 12))
            t.o(X, y - 35, 14, NERO), t.o(X, y - 35, 13, c(PAGLIA, 9)), t.d.arc([X - 13, y - 48, X + 13, y - 22], 180, 320, fill=c(PAGLIA, 13), width=2), t.o(X, y - 35, 9.4, c(PAGLIA, 6)), t.o(X, y - 35, 8.4, c(ASFALTO, 1)), t.p(c(CROMO, 11), (X - 7, y - 33), (X + 6, y - 39), (X + 7, y - 37), (X - 6, y - 31)), t.r(X - 1, y - 36, 3, 3, c(PAGLIA, 13))
            for a in (0.8, 2.35, 3.95, 5.5):
                t.r(X + 11 * cos(a) - 1, y - 35 + 11 * sin(a) - 1, 2, 2, c(PAGLIA, 5))
        t.r(x - 60, y - 4, 120, 2, c(CROMO, 13)), t.r(x - 60, y - 2, 120, 1, c(CROMO, 5))
    elif quale == 11:          # il Six Pack: tre Holley doppi corpi sotto un filtro ovale basso
        t.p(c(CROMO, 7), (x - 62, y), (x + 62, y), (x + 58, y - 8), (x - 58, y - 8)), t.r(x - 58, y - 8, 116, 2, c(CROMO, 14)), t.r(x - 62, y - 2, 124, 2, c(CROMO, 5))
        for X in (x - 42, x, x + 42):
            t.r(X - 17, y - 32, 34, 25, NERO), t.r(X - 16, y - 31, 32, 23, c(PAGLIA, 7)), t.r(X - 16, y - 31, 32, 2, c(PAGLIA, 12)), t.r(X - 12, y - 26, 24, 14, c(PAGLIA, 5)), t.r(X - 11, y - 25, 22, 12, c(PAGLIA, 10)), t.r(X - 11, y - 25, 22, 2, c(PAGLIA, 13)), t.r(X - 11, y - 15, 22, 2, c(PAGLIA, 8))
            for d in (-9, 7):
                t.r(X + d, y - 23, 2, 2, c(CROMO, 5)), t.r(X + d, y - 17, 2, 2, c(CROMO, 5))
            t.o(X, y - 19, 2.4, c(CROMO, 6)), t.r(X - 1, y - 20, 2, 2, c(CROMO, 14)), t.r(X - 16, y - 10, 32, 2, c(CROMO, 9))
        for X in (x - 21, x + 21):          # il tirante che apre i due di fuori
            t.r(X - 5, y - 15, 10, 4, NERO), t.r(X - 5, y - 14, 10, 2, c(CROMO, 13))
        t.p(NERO, (x - 82, y - 37), (x - 76, y - 32), (x + 76, y - 32), (x + 82, y - 37), (x + 82, y - 50), (x + 74, y - 56), (x - 74, y - 56), (x - 82, y - 50))
        t.p(c(CROMO, 5), (x - 81, y - 37), (x - 75, y - 33), (x + 75, y - 33), (x + 81, y - 37)), t.r(x - 81, y - 38, 163, 2, c(CROMO, 10)), t.r(x - 77, y - 48, 155, 10, c(PAGLIA, 13)), t.r(x - 77, y - 40, 155, 2, c(PAGLIA, 10))
        for i in range(38):          # la carta pieghettata
            t.r(x - 75 + i * 4, y - 48, 1, 9, c(TERRA, 8))
        t.p(c(TERRA, 10), (x - 81, y - 48), (x + 81, y - 48), (x + 81, y - 50), (x + 73, y - 55), (x - 73, y - 55), (x - 81, y - 50)), t.p(c(TERRA, 13), (x - 78, y - 52), (x - 73, y - 55), (x + 73, y - 55), (x + 77, y - 53)), t.r(x - 81, y - 49, 163, 1, c(TERRA, 7))
        for X in (x - 42, x, x + 42):
            t.r(X - 5, y - 59, 10, 5, NERO), t.r(X - 4, y - 58, 8, 3, c(CROMO, 10)), t.r(X - 4, y - 58, 8, 1, c(CROMO, 15))
    elif quale == 12:          # due quadricorpi in linea sotto il filtro ovale lungo, tutto cromato
        t.r(x - 58, y - 5, 116, 5, c(CROMO, 6)), t.r(x - 58, y - 5, 116, 1, c(CROMO, 13))
        for X in (x - 32, x + 32):
            quadricorpo_basso(t, X, y - 4)
        t.r(x - 12, y - 16, 24, 2, c(CROMO, 13)), t.r(x - 12, y - 14, 24, 1, c(CROMO, 5)), t.r(x - 4, y - 12, 9, 7, c(PAGLIA, 9)), t.r(x - 4, y - 12, 9, 2, c(PAGLIA, 13))
        t.p(NERO, (x - 72, y - 32), (x - 66, y - 26), (x + 66, y - 26), (x + 72, y - 32), (x + 72, y - 44), (x + 58, y - 57), (x - 58, y - 57), (x - 72, y - 44))
        for k, (y0, y1, a, b, tono) in enumerate(((56, 53, 58, 62, 13), (53, 49, 62, 66, 15), (49, 46, 66, 69, 12), (46, 43, 69, 71, 9), (43, 40, 71, 71, 5), (40, 37, 71, 71, 4), (37, 34, 71, 71, 8), (34, 31, 71, 70, 11), (31, 27, 70, 66, 7))):          # la cupola: cielo, orizzonte, terra
            t.p(c(CROMO, tono), (x - a, y - y0), (x + a, y - y0), (x + b, y - y1), (x - b, y - y1))
        t.r(x - 71, y - 42, 143, 1, c(CROMO, 14)), t.r(x - 71, y - 41, 143, 3, c(LUCI, 2))
        for i in range(9):          # le nervature stampate nel coperchio
            t.r(x - 46 + i * 11.4, y - 54, 2, 8, c(CROMO, 7))
        for X in (x - 32, x + 32):
            t.r(X - 7, y - 62, 14, 7, NERO), t.r(X - 6, y - 61, 12, 2, c(CROMO, 14)), t.r(X - 3, y - 61, 6, 5, c(CROMO, 9)), t.r(X - 3, y - 61, 2, 5, c(CROMO, 13))
    elif quale in (13, 17, 20):          # un corpo solo, piccolo, con il filtro a bagno d'olio: verde Chrysler, nero Chevrolet, verde Oldsmobile
        F, su = {13: (CIPRESSO, 0), 17: (ASFALTO, 1), 20: (VERDE, 0)}[quale]
        t.r(x - 16, y - 4, 32, 4, c(CROMO, 6)), t.r(x - 16, y - 4, 32, 1, c(CROMO, 13)), t.r(x - 13, y - 28, 26, 25, NERO), t.tubo(x - 8, y - 14, 16, 10, PAGLIA, (7, 9, 12, 11, 9, 7)), t.r(x - 12, y - 26, 24, 13, c(PAGLIA, 8)), t.r(x - 12, y - 26, 24, 2, c(PAGLIA, 12)), t.r(x - 11, y - 22, 13, 8, c(PAGLIA, 10)), t.r(x - 11, y - 22, 13, 1, c(PAGLIA, 13)), t.r(x + 5, y - 21, 4, 4, c(CROMO, 11)), t.r(x + 11, y - 12, 9, 2, c(CROMO, 12)), t.r(x + 18, y - 12, 2, 7, c(CROMO, 9)), t.r(x - 21, y - 21, 9, 3, c(TERRA, 11)), t.r(x - 21, y - 21, 3, 9, c(TERRA, 10))
        t.r(x - 10, y - 33, 20, 6, NERO), t.tubo(x - 9, y - 33, 18, 6, CROMO, (6, 10, 13, 9, 6, 4)), t.r(x - 11, y - 30, 22, 2, c(CROMO, 11))
        t.p(NERO, (x - 33, y - 48), (x + 33, y - 48), (x + 33, y - 36), (x + 27, y - 32), (x - 27, y - 32), (x - 33, y - 36)), t.tubo(x - 32, y - 47, 64, 11, F, (3, 4, 6, 8, 10, 9, 7, 6, 5, 4, 3)), t.p(c(F, su + 3), (x - 32, y - 36), (x + 32, y - 36), (x + 27, y - 33), (x - 27, y - 33)), t.r(x - 32, y - 40, 64, 1, c(F, su + 2))          # la vasca dell'olio
        t.r(x - 40, y - 52, 80, 5, NERO), t.r(x - 39, y - 51, 78, 3, c(F, su + 7)), t.r(x - 39, y - 51, 78, 1, c(F, su + 13)), t.p(NERO, (x - 37, y - 52), (x - 32, y - 64), (x + 32, y - 64), (x + 37, y - 52)), t.p(c(F, su + 6), (x - 36, y - 52), (x - 31, y - 63), (x + 31, y - 63), (x + 36, y - 52)), t.p(c(F, su + 9), (x - 22, y - 52), (x - 20, y - 63), (x + 6, y - 63), (x + 8, y - 52)), t.p(c(F, su + 12), (x - 14, y - 52), (x - 13, y - 63), (x - 6, y - 63), (x - 6, y - 52)), t.r(x - 31, y - 63, 62, 1, c(F, su + 13))
        t.r(x + 12, y - 60, 16, 7, c(PAGLIA, 12)), t.r(x + 14, y - 58, 12, 1, c(TERRA, 4)), t.r(x + 14, y - 56, 8, 1, c(TERRA, 4)), t.r(x - 6, y - 68, 12, 5, NERO), t.r(x - 5, y - 67, 10, 2, c(CROMO, 14)), t.r(x - 2, y - 67, 4, 4, c(CROMO, 9))
    elif quale == 18:          # il monocorpo Ford, schiacciato sotto un padellino nero col becco: il cofano della Falcon è basso
        t.r(x - 14, y - 4, 28, 4, c(CROMO, 6)), t.r(x - 14, y - 4, 28, 1, c(CROMO, 13)), t.r(x - 12, y - 25, 24, 22, NERO), t.tubo(x - 7, y - 13, 14, 9, PAGLIA, (7, 9, 12, 11, 9, 7)), t.r(x - 11, y - 24, 22, 12, c(PAGLIA, 7)), t.r(x - 11, y - 24, 22, 1, c(PAGLIA, 13)), t.r(x + 2, y - 21, 7, 7, c(PAGLIA, 11)), t.r(x + 3, y - 18, 5, 1, c(PAGLIA, 5)), t.r(x - 18, y - 18, 8, 2, c(CROMO, 11)), t.r(x - 18, y - 18, 2, 8, c(CROMO, 8))
        t.p(NERO, (x - 74, y - 38), (x - 40, y - 42), (x + 42, y - 42), (x + 42, y - 27), (x + 36, y - 24), (x - 36, y - 24), (x - 44, y - 28), (x - 74, y - 27)), t.p(c(ASFALTO, 6), (x - 73, y - 37), (x - 40, y - 41), (x - 40, y - 29), (x - 73, y - 28)), t.p(c(ASFALTO, 10), (x - 73, y - 37), (x - 40, y - 41), (x - 40, y - 39), (x - 73, y - 35)), t.r(x - 73, y - 36, 3, 8, c(ASFALTO, 1))
        t.tubo(x - 41, y - 37, 82, 10, ASFALTO, (3, 5, 8, 11, 9, 7, 6, 5, 4, 3)), t.p(c(ASFALTO, 3), (x - 40, y - 28), (x + 40, y - 28), (x + 35, y - 25), (x - 35, y - 25)), t.r(x - 43, y - 41, 86, 4, c(LUCI, 3)), t.r(x - 43, y - 41, 86, 1, c(LUCI, 6)), t.r(x - 43, y - 38, 86, 1, c(LUCI, 1)), t.r(x + 8, y - 36, 24, 6, c(CIELO, 12)), t.r(x + 11, y - 34, 18, 1, c(MARE, 4)), t.r(x + 11, y - 32, 12, 1, c(MARE, 4))
        t.r(x - 7, y - 46, 14, 4, NERO), t.r(x - 6, y - 45, 12, 2, c(CROMO, 14)), t.r(x - 2, y - 45, 4, 4, c(CROMO, 9))
    elif quale == 19:          # Ram Air: l'Holley, la vasca blu e sopra la guarnizione di spugna che si schiaccia contro il cofano, con la farfalla a depressione
        corpo(x)
        t.p(NERO, (x - 70, y - 48), (x + 70, y - 48), (x + 64, y - 31), (x - 64, y - 31)), t.p(c(MARE, 6), (x - 69, y - 47), (x + 69, y - 47), (x + 63, y - 32), (x - 63, y - 32)), t.p(c(MARE, 9), (x - 69, y - 47), (x + 69, y - 47), (x + 68, y - 44), (x - 68, y - 44)), t.r(x - 62, y - 34, 124, 2, c(MARE, 3))
        t.p(NERO, (x - 74, y - 48), (x - 70, y - 60), (x + 70, y - 60), (x + 74, y - 48)), t.p(c(ASFALTO, 4), (x - 73, y - 49), (x - 69, y - 59), (x + 69, y - 59), (x + 73, y - 49)), t.r(x - 69, y - 59, 138, 1, c(ASFALTO, 10))
        for k in range(23):          # i pori della spugna
            t.r(x - 66 + k * 6, y - 56 + k % 3 * 2, 2, 1, c(ASFALTO, 7 if k % 2 else 2))
        t.r(x - 17, y - 67, 34, 8, NERO), t.r(x - 16, y - 66, 32, 6, c(CROMO, 7)), t.r(x - 16, y - 66, 32, 1, c(CROMO, 14)), t.r(x + 22, y - 66, 13, 7, NERO), t.r(x + 23, y - 65, 11, 5, c(PAGLIA, 10)), t.r(x + 23, y - 65, 11, 1, c(PAGLIA, 14)), t.r(x + 15, y - 63, 9, 2, c(CROMO, 11))
        t.r(x - 36, y - 43, 40, 8, c(NEUTRO, 15)), t.testo("428 CJ", x - 16, y - 43, c(MARE, 4), 0, True)
    elif quale == 21:          # la Mercury del '54: l'Holley 2140 a teiera sotto un filtro a bagno d'olio largo come un vassoio, verde chiaro come i coperchi
        teiera(t, x, y)
        t.p(NERO, (x - 52, y - 43), (x + 52, y - 43), (x + 50, y - 31), (x + 42, y - 27), (x - 42, y - 27), (x - 50, y - 31)), t.tubo(x - 50, y - 42, 100, 11, ASFALTO, (3, 4, 6, 9, 12, 10, 8, 6, 5, 4, 3)), t.p(c(ASFALTO, 3), (x - 49, y - 31), (x + 49, y - 31), (x + 42, y - 28), (x - 42, y - 28))
        t.r(x - 60, y - 47, 120, 5, NERO), t.r(x - 59, y - 46, 118, 3, c(VERDE, 7)), t.r(x - 59, y - 46, 118, 1, c(VERDE, 13)), t.p(NERO, (x - 56, y - 47), (x - 44, y - 57), (x + 44, y - 57), (x + 56, y - 47)), t.p(c(VERDE, 9), (x - 54, y - 47), (x - 43, y - 56), (x + 43, y - 56), (x + 54, y - 47)), t.p(c(VERDE, 12), (x - 40, y - 47), (x - 33, y - 56), (x - 6, y - 56), (x - 10, y - 47)), t.p(c(VERDE, 14), (x - 30, y - 47), (x - 25, y - 56), (x - 16, y - 56), (x - 19, y - 47)), t.r(x - 43, y - 56, 86, 1, c(VERDE, 14))
        t.r(x + 6, y - 55, 34, 7, c(PAGLIA, 13)), t.r(x + 9, y - 53, 28, 1, c(TERRA, 4)), t.r(x + 9, y - 51, 18, 1, c(TERRA, 4)), t.r(x - 7, y - 61, 14, 5, NERO), t.r(x - 6, y - 60, 12, 2, c(CROMO, 14)), t.r(x - 2, y - 60, 4, 4, c(CROMO, 9))
    elif quale == 22:          # il quadricorpo del 312 da famiglia: padella d'oro con il filtro di carta, che nel '57 era una novità, e il becco verso il radiatore
        teiera(t, x, y)
        t.p(NERO, (x - 84, y - 47), (x - 46, y - 50), (x - 46, y - 28), (x - 84, y - 33)), t.p(c(PAGLIA, 6), (x - 83, y - 46), (x - 46, y - 49), (x - 46, y - 29), (x - 83, y - 34)), t.p(c(PAGLIA, 11), (x - 83, y - 46), (x - 46, y - 49), (x - 46, y - 46), (x - 83, y - 43)), t.r(x - 83, y - 44, 4, 9, c(ASFALTO, 1))
        t.r(x - 52, y - 46, 104, 19, NERO), t.r(x - 50, y - 44, 100, 12, c(NEUTRO, 12))
        for i in range(25):          # la carta
            t.r(x - 49 + i * 4, y - 44, 1, 11, c(TERRA, 9))
        t.p(c(PAGLIA, 7), (x - 51, y - 33), (x + 51, y - 33), (x + 44, y - 28), (x - 44, y - 28)), t.r(x - 51, y - 34, 102, 2, c(PAGLIA, 12)), t.r(x - 55, y - 51, 110, 7, NERO), t.r(x - 54, y - 50, 108, 5, c(PAGLIA, 9)), t.r(x - 54, y - 50, 108, 2, c(PAGLIA, 14)), t.p(NERO, (x - 48, y - 51), (x - 38, y - 57), (x + 38, y - 57), (x + 48, y - 51)), t.p(c(PAGLIA, 11), (x - 46, y - 51), (x - 37, y - 56), (x + 37, y - 56), (x + 46, y - 51)), t.r(x - 37, y - 56, 74, 1, c(PAGLIA, 15))
        t.r(x - 6, y - 61, 13, 5, NERO), t.r(x - 5, y - 60, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 60, 5, 4, c(CROMO, 9))
    elif quale == 23:          # il codice E: due teiere Holley in fila sotto un filtro d'alluminio basso, fuso, tutto a costole
        t.r(x - 60, y - 5, 120, 5, c(CROMO, 6)), t.r(x - 60, y - 5, 120, 1, c(CROMO, 13))
        for X in (x - 34, x + 34):
            teiera(t, X, y - 4, 0.8)
        t.r(x - 14, y - 13, 28, 2, c(CROMO, 13)), t.r(x - 14, y - 11, 28, 1, c(CROMO, 5))
        t.p(NERO, (x - 78, y - 32), (x - 70, y - 25), (x + 70, y - 25), (x + 78, y - 32), (x + 78, y - 40), (x + 68, y - 48), (x - 68, y - 48), (x - 78, y - 40)), t.p(c(CROMO, 6), (x - 77, y - 32), (x - 69, y - 26), (x + 69, y - 26), (x + 77, y - 32)), t.p(c(CROMO, 10), (x - 77, y - 32), (x + 77, y - 32), (x + 77, y - 40), (x + 67, y - 47), (x - 67, y - 47), (x - 77, y - 40))
        for i in range(21):          # le costole, e fra una e l'altra l'ombra
            X = x - 70 + i * 7
            t.r(X, y - 46 if abs(X - x) < 64 else y - 41, 3, 14 if abs(X - x) < 64 else 9, c(CROMO, 14)), t.r(X + 3, y - 46 if abs(X - x) < 64 else y - 41, 1, 14 if abs(X - x) < 64 else 9, c(CROMO, 5))
        t.r(x - 77, y - 33, 154, 2, c(CROMO, 13)), t.r(x - 67, y - 48, 134, 1, c(CROMO, 15)), t.r(x - 30, y - 45, 60, 10, NERO), t.r(x - 29, y - 44, 58, 8, c(LUCI, 3)), t.r(x - 29, y - 44, 58, 1, c(LUCI, 6)), t.testo("T-BIRD", x, y - 43, c(NEUTRO, 15), 0, True)
        for X in (x - 48, x + 48):
            t.r(X - 5, y - 53, 11, 6, NERO), t.r(X - 4, y - 52, 9, 2, c(CROMO, 14)), t.r(X - 1, y - 52, 3, 4, c(CROMO, 9))
    elif quale == 24:          # il McCulloch VR57 del codice F: la chiocciola davanti, la puleggia a diametro variabile, il cofanetto stagno sul carburatore
        corpo(x + 24)
        t.p(NERO, (x - 6, y - 50), (x + 48, y - 50), (x + 60, y - 42), (x + 60, y - 26), (x - 12, y - 26), (x - 12, y - 44)), t.p(c(CROMO, 8), (x - 5, y - 49), (x + 47, y - 49), (x + 59, y - 41), (x + 59, y - 27), (x - 11, y - 27), (x - 11, y - 43)), t.p(c(CROMO, 13), (x - 5, y - 49), (x + 47, y - 49), (x + 52, y - 46), (x - 8, y - 46)), t.r(x - 11, y - 29, 70, 2, c(CROMO, 4))
        for i in range(4):          # le viti della tenuta: con la pressione dentro, il coperchio va avvitato
            t.r(x - 6 + i * 19, y - 31, 3, 3, c(CROMO, 14))
        t.r(x + 4, y - 43, 42, 11, NERO), t.r(x + 5, y - 42, 40, 9, c(LUCI, 3)), t.r(x + 5, y - 42, 40, 1, c(LUCI, 6)), t.testo("VR57", x + 25, y - 41, c(NEUTRO, 15), 0, True)
        X, Y = x - 62, y - 36
        condotto(t, [(X + 2, Y - 27), (X + 22, Y - 26), (x - 26, y - 52), (x - 10, y - 38)], 16, CROMO, (11, 14, 13, 11, 10, 9, 8, 6, 5), tondo=True)
        t.o(X, Y, 34, NERO), t.o(X, Y, 33, c(CROMO, 7)), t.o(X - 1, Y - 1, 31, c(CROMO, 10)), t.o(X, Y + 1, 27, c(CROMO, 8))
        for i in range(18):          # le nervature della chiocciola
            a = i * pi / 9 + 0.1
            t.l(X + 20 * cos(a), Y + 20 * sin(a), X + 30 * cos(a), Y + 30 * sin(a), c(CROMO, 13 if sin(a) < 0.2 else 5))
        t.anello(X, Y, 32.5, c(CROMO, 14)), t.o(X, Y, 19.5, NERO), t.o(X, Y, 18, c(ASFALTO, 6)), t.anello(X, Y, 18, c(ASFALTO, 11)), t.o(X, Y, 14, c(CROMO, 9)), t.anello(X, Y, 14, c(CROMO, 14)), t.o(X, Y, 8, c(CROMO, 5)), t.o(X, Y, 5.5, c(CROMO, 12)), t.o(X, Y, 2, NERO)
        for i in range(6):          # le molle delle semipulegge
            a = i * pi / 3 + 0.3
            t.o(X + 11 * cos(a), Y + 11 * sin(a), 1.8, NERO)
        for d, tono in ((-17, 6), (14, 9)):          # la cinghia che scende all'albero
            t.r(X + d, Y, 4, y - Y, NERO), t.r(X + d + 1, Y, 2, y - Y, c(ASFALTO, tono))
    elif quale == 25:          # il Max Wedge: due Carter uno di qua e uno di là, i condotti corti che si incrociano sotto, due padelle nere aperte
        t.p(NERO, (x - 92, y - 1), (x - 84, y - 27), (x + 84, y - 27), (x + 92, y - 1)), t.p(c(CROMO, 8), (x - 90, y - 2), (x - 83, y - 26), (x + 83, y - 26), (x + 90, y - 2)), t.r(x - 83, y - 26, 166, 2, c(CROMO, 14)), t.r(x - 89, y - 4, 178, 2, c(CROMO, 4))
        for k in range(8):          # i condotti sotto la pelle d'alluminio: vanno dritti dalla parte opposta
            a = x - 72 + k * 20
            t.p(c(CROMO, 10), (a, y - 24), (a + 11, y - 24), (a + (9 if k % 2 else 5), y - 5), (a - (3 if k % 2 else -1) , y - 5)), t.l(a, y - 24, a - (3 if k % 2 else -1), y - 5, c(CROMO, 14)), t.l(a + 12, y - 24, a + (10 if k % 2 else 6), y - 5, c(CROMO, 5))
        for X in (x - 56, x + 56):
            quadricorpo_basso(t, X, y - 26)
            t.r(X - 36, y - 63, 72, 17, NERO), t.r(X - 32, y - 59, 64, 9, c(LUCI, 3))
            for i in range(16):
                t.r(X - 31 + i * 4, y - 59, 2, 9, c(LUCI, 5))
            t.r(X - 35, y - 62, 70, 4, c(ASFALTO, 6)), t.r(X - 35, y - 62, 70, 1, c(ASFALTO, 12)), t.r(X - 34, y - 50, 68, 3, c(ASFALTO, 4)), t.r(X - 34, y - 50, 68, 1, c(ASFALTO, 9)), t.r(X - 5, y - 67, 11, 5, NERO), t.r(X - 4, y - 66, 9, 2, c(CROMO, 14)), t.r(X - 1, y - 66, 3, 4, c(CROMO, 9))
        t.l(x - 32, y - 34, x + 30, y - 38, c(CROMO, 13), 2), t.l(x - 32, y - 32, x + 30, y - 36, c(CROMO, 5)), t.o(x, y - 35, 4, NERO), t.o(x, y - 35, 3, c(PAGLIA, 11))
    elif quale == 26:          # la SS 350: il coperchio cromato, l'elemento aperto tutt'intorno e la targhetta
        corpo(x), t.r(x - 14, y - 32, 28, 6, NERO), t.r(x - 13, y - 31, 26, 5, c(CROMO, 7))
        t.r(x - 62, y - 50, 124, 20, NERO), t.r(x - 58, y - 46, 116, 12, c(PAGLIA, 13))
        for i in range(29):
            t.r(x - 57 + i * 4, y - 46, 1, 12, c(TERRA, 9))
        t.r(x - 58, y - 46, 116, 1, c(TERRA, 6)), t.r(x - 61, y - 34, 122, 3, c(CROMO, 9)), t.r(x - 61, y - 34, 122, 1, c(CROMO, 14)), t.r(x - 61, y - 50, 122, 4, c(CROMO, 11)), t.r(x - 61, y - 50, 122, 1, c(CROMO, 15)), t.r(x - 61, y - 47, 122, 1, c(CROMO, 5))
        t.p(NERO, (x - 54, y - 50), (x - 46, y - 58), (x + 46, y - 58), (x + 54, y - 50))
        for k, (y0, y1, a, b, tono) in enumerate(((57, 55, 45, 48, 14), (55, 53, 48, 50, 11), (53, 50, 50, 53, 7))):
            t.p(c(CROMO, tono), (x - a, y - y0), (x + a, y - y0), (x + b, y - y1), (x - b, y - y1))
        t.r(x - 8, y - 63, 17, 6, NERO), t.r(x - 7, y - 62, 15, 2, c(CROMO, 14)), t.r(x - 2, y - 62, 5, 5, c(CROMO, 9)), t.r(x + 9, y - 45, 45, 10, NERO), t.r(x + 10, y - 44, 43, 8, c(NEUTRO, 15)), t.testo("SS 350", x + 31.5, y - 43, c(LUCI, 3), 0, True)
    elif quale == 27:          # il Marauder 390 GT: padella blu Ford con due prese a coda di pesce, coperchio cromato
        corpo(x), t.r(x - 14, y - 31, 28, 5, NERO), t.r(x - 13, y - 30, 26, 4, c(CROMO, 7))
        for v in (-1, 1):          # i due becchi
            t.p(NERO, (x + v * 46, y - 50), (x + v * 86, y - 47), (x + v * 86, y - 33), (x + v * 46, y - 30)), t.p(c(MARE, 6), (x + v * 47, y - 49), (x + v * 85, y - 46), (x + v * 85, y - 34), (x + v * 47, y - 31)), t.p(c(MARE, 10), (x + v * 47, y - 49), (x + v * 85, y - 46), (x + v * 85, y - 43), (x + v * 47, y - 46)), t.r(x + v * 84 - 2, y - 44, 4, 9, c(ASFALTO, 1))
        t.r(x - 57, y - 50, 114, 21, NERO), t.tubo(x - 56, y - 48, 112, 14, MARE, (4, 6, 8, 11, 9, 8, 7, 6, 5, 4)), t.p(c(MARE, 4), (x - 55, y - 34), (x + 55, y - 34), (x + 48, y - 30), (x - 48, y - 30))
        t.r(x - 60, y - 54, 120, 6, NERO), t.r(x - 59, y - 53, 118, 4, c(CROMO, 10)), t.r(x - 59, y - 53, 118, 1, c(CROMO, 15)), t.r(x - 59, y - 50, 118, 1, c(CROMO, 5)), t.p(NERO, (x - 50, y - 53), (x - 42, y - 59), (x + 42, y - 59), (x + 50, y - 53)), t.p(c(CROMO, 13), (x - 48, y - 53), (x - 41, y - 58), (x + 41, y - 58), (x + 48, y - 53)), t.p(c(CROMO, 9), (x - 48, y - 53), (x - 46, y - 55), (x + 46, y - 55), (x + 48, y - 53))
        t.r(x - 7, y - 64, 15, 6, NERO), t.r(x - 6, y - 63, 13, 2, c(CROMO, 14)), t.r(x - 2, y - 63, 5, 5, c(CROMO, 9)), t.r(x - 22, y - 46, 45, 10, NERO), t.r(x - 21, y - 45, 43, 8, c(NEUTRO, 15)), t.testo("390 GT", x + 0.5, y - 44, c(MARE, 4), 0, True)
    elif quale == 28:          # il 390 Thunderbird Special: padella d'oro bassa e larghissima, targhetta sul coperchio
        corpo(x), t.r(x - 14, y - 31, 28, 5, NERO), t.r(x - 13, y - 30, 26, 4, c(CROMO, 7))
        t.p(NERO, (x + 50, y - 49), (x + 90, y - 44), (x + 90, y - 32), (x + 50, y - 29)), t.p(c(PAGLIA, 6), (x + 50, y - 48), (x + 89, y - 43), (x + 89, y - 33), (x + 50, y - 30)), t.p(c(PAGLIA, 11), (x + 50, y - 48), (x + 89, y - 43), (x + 89, y - 40), (x + 50, y - 44)), t.r(x + 86, y - 41, 3, 7, c(ASFALTO, 1))
        t.p(NERO, (x - 68, y - 48), (x + 68, y - 48), (x + 68, y - 36), (x + 56, y - 28), (x - 56, y - 28), (x - 68, y - 36)), t.tubo(x - 67, y - 47, 134, 11, PAGLIA, (5, 6, 8, 10, 13, 11, 10, 9, 7, 6, 5)), t.p(c(PAGLIA, 5), (x - 67, y - 36), (x + 67, y - 36), (x + 55, y - 29), (x - 55, y - 29)), t.r(x - 67, y - 37, 134, 1, c(PAGLIA, 4))
        t.r(x - 73, y - 52, 146, 5, NERO), t.r(x - 72, y - 51, 144, 3, c(PAGLIA, 9)), t.r(x - 72, y - 51, 144, 1, c(PAGLIA, 14))
        t.p(NERO, (x - 64, y - 51), (x - 50, y - 58), (x + 50, y - 58), (x + 64, y - 51)), t.p(c(PAGLIA, 10), (x - 62, y - 51), (x - 49, y - 57), (x + 49, y - 57), (x + 62, y - 51)), t.p(c(PAGLIA, 13), (x - 56, y - 54), (x - 49, y - 57), (x + 49, y - 57), (x + 56, y - 54))
        t.r(x - 7, y - 63, 15, 6, NERO), t.r(x - 6, y - 62, 13, 2, c(CROMO, 14)), t.r(x - 2, y - 62, 5, 5, c(CROMO, 9)), t.r(x - 47, y - 47, 95, 10, NERO), t.r(x - 46, y - 46, 93, 8, c(LUCI, 3)), t.r(x - 46, y - 46, 93, 1, c(LUCI, 6)), t.testo("THUNDERBIRD", x + 0.5, y - 45, c(NEUTRO, 15), 0, True)
    elif quale == 29:          # la L69: tre Rochester, ognuno con il suo filtro tondo di spugna (il coperchio unico è del kit W-30)
        t.p(c(TERRA, 8), (x - 66, y), (x + 66, y), (x + 58, y - 9), (x - 58, y - 9)), t.r(x - 58, y - 9, 116, 1, c(TERRA, 13)), t.r(x - 66, y - 2, 132, 2, c(TERRA, 4))
        for X in (x - 40, x, x + 40):
            rochester(t, X, y - 9)
        for X in (x - 27, x + 13):
            t.r(X, y - 15, 14, 2, c(CROMO, 13)), t.r(X, y - 13, 14, 1, c(CROMO, 5))
        for X in (x - 40, x, x + 40):          # tre pentolini separati: coperchio nero bombato, la spugna, il piattello, la farfalla
            t.r(X - 18, y - 46, 37, 16, NERO), t.r(X - 17, y - 45, 35, 13, c(ASFALTO, 7)), t.r(X - 17, y - 45, 5, 13, c(ASFALTO, 5)), t.r(X + 13, y - 45, 5, 13, c(ASFALTO, 4)), t.r(X - 9, y - 45, 8, 13, c(ASFALTO, 9))
            for k in range(3):          # la spugna: puntini sfalsati, non carta a pieghe
                for i in range(9):
                    t.r(X - 16 + i * 4 + 2 * (k % 2), y - 43 + k * 4, 2, 2, c(ASFALTO, 4 if (i + k) % 3 else 12))
            t.r(X - 19, y - 33, 39, 4, NERO), t.r(X - 18, y - 33, 37, 2, c(ASFALTO, 5)), t.r(X - 18, y - 33, 37, 1, c(ASFALTO, 11))
            t.p(NERO, (X - 20, y - 45), (X - 14, y - 52), (X + 14, y - 52), (X + 20, y - 45)), t.p(c(ASFALTO, 5), (X - 18, y - 46), (X - 13, y - 51), (X + 13, y - 51), (X + 18, y - 46)), t.r(X - 12, y - 51, 20, 1, c(ASFALTO, 14)), t.r(X - 15, y - 49, 14, 1, c(ASFALTO, 10)), t.r(X - 17, y - 46, 35, 1, c(ASFALTO, 2))
            t.r(X - 6, y - 58, 13, 7, NERO), t.r(X - 5, y - 57, 11, 2, c(CROMO, 14)), t.r(X - 2, y - 57, 5, 6, c(CROMO, 9))
    elif quale == 30:          # la L71: tre Holley in fila sotto il coperchio a triangolo, cromato, con la punta verso chi guarda
        t.p(c(CROMO, 7), (x - 62, y), (x + 62, y), (x + 54, y - 8), (x - 54, y - 8)), t.r(x - 54, y - 8, 108, 1, c(CROMO, 14)), t.r(x - 62, y - 2, 124, 2, c(CROMO, 4))
        for X in (x - 38, x, x + 38):
            t.r(X - 15, y - 28, 30, 20, NERO), t.r(X - 14, y - 27, 28, 18, c(PAGLIA, 7)), t.r(X - 14, y - 27, 28, 2, c(PAGLIA, 12)), t.r(X - 9, y - 23, 18, 11, c(PAGLIA, 10)), t.r(X - 9, y - 23, 18, 1, c(PAGLIA, 14)), t.o(X, y - 17, 3, c(PAGLIA, 5)), t.o(X, y - 17, 2, c(CROMO, 12)), t.r(X + 11, y - 25, 3, 16, c(PAGLIA, 5))
        t.r(x - 23, y - 14, 8, 2, c(CROMO, 13)), t.r(x + 15, y - 14, 8, 2, c(CROMO, 13))
        t.r(x - 68, y - 46, 136, 19, NERO), t.r(x - 64, y - 42, 128, 11, c(LUCI, 3))
        for i in range(32):
            t.r(x - 63 + i * 4, y - 42, 2, 11, c(LUCI, 5))
        t.r(x - 67, y - 31, 134, 3, c(CROMO, 7)), t.r(x - 67, y - 31, 134, 1, c(CROMO, 13))
        t.p(NERO, (x - 70, y - 41), (x - 56, y - 61), (x + 56, y - 61), (x + 70, y - 41), (x + 10, y - 34), (x - 10, y - 34)), t.p(c(CROMO, 11), (x - 68, y - 42), (x - 55, y - 60), (x + 55, y - 60), (x + 68, y - 42), (x + 9, y - 35), (x - 9, y - 35))
        t.p(c(CROMO, 14), (x - 62, y - 50), (x - 55, y - 60), (x + 55, y - 60), (x + 62, y - 50)), t.p(c(CROMO, 7), (x - 68, y - 42), (x + 68, y - 42), (x + 9, y - 36), (x - 9, y - 36)), t.r(x - 54, y - 60, 108, 1, c(CROMO, 15)), t.r(x - 64, y - 47, 128, 1, c(CROMO, 5))
        t.r(x - 31, y - 57, 63, 10, NERO), t.r(x - 30, y - 56, 61, 8, c(LUCI, 3)), t.testo("427-435", x + 0.5, y - 55, c(NEUTRO, 15), 0, True)
        for X in (x - 42, x + 42):
            t.r(X - 5, y - 65, 11, 6, NERO), t.r(X - 4, y - 64, 9, 2, c(CROMO, 14)), t.r(X - 1, y - 64, 3, 4, c(CROMO, 9))
    elif quale == 31:          # la Dodge del '55: lo Stromberg a due bocche sotto un pentolone nero pieno d'olio
        corpo(x), t.r(x - 14, y - 31, 28, 5, NERO), t.r(x - 13, y - 30, 26, 4, c(CROMO, 7))
        t.p(NERO, (x - 46, y - 50), (x + 46, y - 50), (x + 46, y - 36), (x + 36, y - 28), (x - 36, y - 28), (x - 46, y - 36)), t.tubo(x - 45, y - 49, 90, 13, ASFALTO, (2, 4, 6, 9, 13, 10, 8, 6, 5, 4, 3)), t.p(c(ASFALTO, 3), (x - 45, y - 36), (x + 45, y - 36), (x + 35, y - 29), (x - 35, y - 29)), t.r(x - 45, y - 41, 90, 1, c(ASFALTO, 2)), t.r(x - 45, y - 40, 90, 1, c(ASFALTO, 9))
        t.r(x - 55, y - 54, 110, 5, NERO), t.r(x - 54, y - 53, 108, 3, c(ASFALTO, 6)), t.r(x - 54, y - 53, 108, 1, c(ASFALTO, 13)), t.p(NERO, (x - 50, y - 53), (x - 38, y - 65), (x + 38, y - 65), (x + 50, y - 53)), t.p(c(ASFALTO, 6), (x - 48, y - 53), (x - 37, y - 64), (x + 37, y - 64), (x + 48, y - 53)), t.p(c(ASFALTO, 11), (x - 41, y - 60), (x - 37, y - 64), (x - 12, y - 64), (x - 16, y - 60))
        t.r(x - 7, y - 70, 14, 6, NERO), t.r(x - 6, y - 69, 12, 2, c(CROMO, 14)), t.r(x - 2, y - 69, 4, 5, c(CROMO, 9)), t.r(x - 24, y - 62, 49, 9, NERO), t.r(x - 23, y - 61, 47, 7, c(LUCI, 3)), t.testo("RED RAM", x + 0.5, y - 60, c(NEUTRO, 15), 0, True)
    elif quale == 32:          # la Ford del '40: il doppio corpo piccolo e, sopra, il filtro a bagno d'olio alto come una caffettiera
        t.r(x - 14, y - 6, 28, 6, NERO), t.r(x - 13, y - 5, 26, 5, c(CROMO, 6)), t.r(x - 13, y - 5, 26, 1, c(CROMO, 13)), t.r(x - 12, y - 20, 24, 15, NERO), t.tubo(x - 11, y - 19, 22, 13, PAGLIA, (6, 8, 11, 13, 10, 9, 7, 6)), t.r(x + 10, y - 16, 9, 9, NERO), t.r(x + 11, y - 15, 7, 7, c(PAGLIA, 9)), t.r(x + 11, y - 15, 7, 1, c(PAGLIA, 13)), t.r(x - 19, y - 13, 8, 3, c(CROMO, 11))
        t.r(x - 9, y - 25, 18, 5, NERO), t.r(x - 8, y - 24, 16, 4, c(CROMO, 8))
        t.r(x - 29, y - 44, 58, 20, NERO), t.tubo(x - 28, y - 43, 56, 18, ASFALTO, (2, 4, 6, 9, 13, 10, 8, 6, 4, 3)), t.r(x - 28, y - 33, 56, 1, c(ASFALTO, 2)), t.r(x - 28, y - 32, 56, 1, c(ASFALTO, 9))
        t.r(x - 34, y - 49, 68, 6, NERO), t.r(x - 33, y - 48, 66, 4, c(ASFALTO, 6)), t.r(x - 33, y - 48, 66, 1, c(ASFALTO, 13)), t.r(x - 23, y - 62, 46, 14, NERO), t.tubo(x - 22, y - 61, 44, 13, ASFALTO, (2, 4, 7, 11, 13, 10, 8, 6, 4, 3))
        t.r(x - 19, y - 66, 38, 5, NERO), t.r(x - 18, y - 65, 36, 4, c(ASFALTO, 7)), t.r(x - 18, y - 65, 36, 1, c(ASFALTO, 13)), t.r(x - 6, y - 71, 13, 6, NERO), t.r(x - 5, y - 70, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 70, 5, 5, c(CROMO, 9)), t.r(x - 14, y - 58, 28, 7, c(PAGLIA, 13)), t.r(x - 11, y - 56, 22, 1, c(TERRA, 4)), t.r(x - 11, y - 54, 15, 1, c(TERRA, 4))
    elif quale == 33:          # la Pontiac del '50: il Carter a due bocche e un pentolino a bagno d'olio verde come il motore
        t.r(x - 15, y - 6, 30, 6, NERO), t.r(x - 14, y - 5, 28, 5, c(CROMO, 6)), t.r(x - 14, y - 5, 28, 1, c(CROMO, 13)), t.r(x - 14, y - 22, 28, 17, NERO), t.r(x - 13, y - 21, 26, 15, c(PAGLIA, 7)), t.r(x - 13, y - 21, 26, 2, c(PAGLIA, 12)), t.r(x - 10, y - 16, 9, 9, c(PAGLIA, 9)), t.r(x + 2, y - 16, 9, 9, c(PAGLIA, 9))
        t.r(x - 20, y - 14, 7, 3, c(CROMO, 11)), t.r(x + 13, y - 18, 9, 9, NERO), t.r(x + 14, y - 17, 7, 7, c(ASFALTO, 7)), t.r(x + 14, y - 17, 7, 1, c(ASFALTO, 12)), t.r(x - 9, y - 27, 18, 5, NERO), t.r(x - 8, y - 26, 16, 4, c(CROMO, 8))
        t.p(NERO, (x - 34, y - 42), (x + 34, y - 42), (x + 34, y - 32), (x + 27, y - 25), (x - 27, y - 25), (x - 34, y - 32)), t.tubo(x - 33, y - 42, 66, 11, VERDE, (3, 4, 6, 9, 12, 9, 7, 6, 5, 4, 3)), t.p(c(VERDE, 3), (x - 33, y - 32), (x + 33, y - 32), (x + 26, y - 26), (x - 26, y - 26))
        t.r(x - 40, y - 47, 80, 6, NERO), t.r(x - 39, y - 46, 78, 4, c(VERDE, 6)), t.r(x - 39, y - 46, 78, 1, c(VERDE, 13)), t.p(NERO, (x - 33, y - 46), (x - 26, y - 60), (x + 26, y - 60), (x + 33, y - 46)), t.tubo(x - 27, y - 59, 54, 13, VERDE, (4, 5, 8, 12, 10, 8, 6, 5, 4, 3))
        for k in range(5):          # le cinque strisce d'argento, anche qui
            t.r(x - 17, y - 57 + k * 2, 34, 1, c(CROMO, 13 if k % 2 == 0 else 9))
        t.r(x - 6, y - 65, 13, 6, NERO), t.r(x - 5, y - 64, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 64, 5, 5, c(CROMO, 9))
    elif quale == 34:          # la Fairlane del '55: teiera, padella piatta azzurra e la targhetta del Power Pack
        teiera(t, x, y, 1.1), t.r(x - 10, y - 33, 20, 5, c(CROMO, 7))
        t.p(NERO, (x - 53, y - 49), (x + 53, y - 49), (x + 53, y - 38), (x + 43, y - 31), (x - 43, y - 31), (x - 53, y - 38)), t.tubo(x - 52, y - 48, 104, 11, MARE, (5, 6, 8, 11, 13, 11, 9, 8, 7, 6, 5)), t.p(c(MARE, 4), (x - 52, y - 38), (x + 52, y - 38), (x + 42, y - 32), (x - 42, y - 32))
        t.r(x - 58, y - 53, 116, 5, NERO), t.r(x - 57, y - 52, 114, 3, c(CROMO, 9)), t.r(x - 57, y - 52, 114, 1, c(CROMO, 14)), t.p(NERO, (x - 48, y - 52), (x - 36, y - 60), (x + 36, y - 60), (x + 48, y - 52)), t.p(c(MARE, 8), (x - 46, y - 52), (x - 35, y - 59), (x + 35, y - 59), (x + 46, y - 52)), t.p(c(MARE, 12), (x - 38, y - 56), (x - 35, y - 59), (x - 8, y - 59), (x - 11, y - 56))
        t.r(x - 6, y - 65, 13, 6, NERO), t.r(x - 5, y - 64, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 64, 5, 5, c(CROMO, 9)), t.r(x - 29, y - 47, 59, 9, NERO), t.r(x - 28, y - 46, 57, 7, c(NEUTRO, 14)), t.testo("POWER PACK", x + 0.5, y - 45, c(MARE, 4), 0, True)
    elif quale == 35:          # la Monterey del '60: doppio corpo piccolo e una padella rossa più larga di lui, col becco a sinistra
        t.r(x - 18, y - 26, 36, 26, NERO), t.r(x - 17, y - 4, 34, 4, c(CROMO, 6)), t.r(x - 17, y - 4, 34, 1, c(CROMO, 13)), t.r(x - 17, y - 24, 34, 19, c(PAGLIA, 7)), t.r(x - 17, y - 24, 34, 2, c(PAGLIA, 12)), t.r(x - 13, y - 19, 11, 11, c(PAGLIA, 9)), t.r(x + 3, y - 19, 11, 11, c(PAGLIA, 9)), t.o(x - 7, y - 14, 3, NERO), t.o(x - 7, y - 14, 2, c(CIELO, 12)), t.r(x + 17, y - 12, 7, 3, c(CROMO, 11)), t.r(x - 8, y - 30, 16, 5, c(CROMO, 7))
        t.p(NERO, (x - 56, y - 44), (x - 92, y - 41), (x - 92, y - 30), (x - 56, y - 32)), t.p(c(LUCI, 3), (x - 56, y - 43), (x - 90, y - 40), (x - 90, y - 31), (x - 56, y - 33)), t.p(c(LUCI, 6), (x - 56, y - 43), (x - 90, y - 40), (x - 90, y - 38), (x - 56, y - 41)), t.r(x - 92, y - 41, 3, 11, c(ASFALTO, 1))
        t.p(NERO, (x - 60, y - 46), (x + 60, y - 46), (x + 60, y - 36), (x + 50, y - 29), (x - 50, y - 29), (x - 60, y - 36)), t.tubo(x - 59, y - 46, 118, 10, LUCI, (2, 3, 4, 6, 7, 5, 4, 4, 3, 3, 2)), t.p(c(LUCI, 2), (x - 59, y - 36), (x + 59, y - 36), (x + 49, y - 30), (x - 49, y - 30))
        t.r(x - 63, y - 50, 126, 5, NERO), t.r(x - 62, y - 49, 124, 3, c(LUCI, 4)), t.r(x - 62, y - 49, 124, 1, c(LUCI, 7)), t.p(NERO, (x - 54, y - 49), (x - 44, y - 56), (x + 44, y - 56), (x + 54, y - 49)), t.p(c(LUCI, 4), (x - 52, y - 49), (x - 43, y - 55), (x + 43, y - 55), (x + 52, y - 49)), t.p(c(LUCI, 7), (x - 45, y - 52), (x - 42, y - 55), (x - 14, y - 55), (x - 17, y - 52))
        t.r(x - 6, y - 61, 13, 6, NERO), t.r(x - 5, y - 60, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 60, 5, 5, c(CROMO, 9)), t.r(x - 29, y - 45, 59, 9, NERO), t.r(x - 28, y - 44, 57, 7, c(PAGLIA, 13)), t.testo("MARAUDER", x + 0.5, y - 43, c(TERRA, 3), 0, True)
    elif quale == 36:          # il Ram Air Pontiac: il Quadrajet, la vasca di lamiera nera e la guarnizione che la chiude contro le due prese del cofano
        corpo(x), t.r(x - 16, y - 21, 14, 12, c(PAGLIA, 11)), t.r(x + 12, y - 32, 8, 7, NERO), t.r(x + 13, y - 31, 6, 5, c(ASFALTO, 8))          # la capsula dell'aria automatica
        t.p(NERO, (x - 76, y - 51), (x + 76, y - 51), (x + 62, y - 30), (x - 62, y - 30)), t.p(c(ASFALTO, 5), (x - 74, y - 50), (x + 74, y - 50), (x + 61, y - 31), (x - 61, y - 31)), t.p(c(ASFALTO, 9), (x - 74, y - 50), (x + 74, y - 50), (x + 71, y - 47), (x - 71, y - 47)), t.p(c(ASFALTO, 3), (x - 64, y - 35), (x + 64, y - 35), (x + 61, y - 31), (x - 61, y - 31))
        t.r(x - 80, y - 60, 160, 11, NERO)
        for k in range(26):          # la spugna
            t.r(x - 78 + k * 6, y - 59, 5, 8, c(NEUTRO, 5 if k % 2 else 4)), t.r(x - 78 + k * 6, y - 59, 5, 1, c(NEUTRO, 8))
        for s in (-1, 1):          # il filtro bianco si vede attraverso le due bocche
            t.p(NERO, (x + s * 14, y - 60), (x + s * 50, y - 60), (x + s * 46, y - 70), (x + s * 18, y - 70)), t.p(c(CROMO, 8), (x + s * 16, y - 60), (x + s * 48, y - 60), (x + s * 45, y - 69), (x + s * 19, y - 69)), t.r(x + s * 32 - 11, y - 67, 22, 5, c(ASFALTO, 1)), t.r(x + s * 32 - 13, y - 69, 26, 1, c(CROMO, 14))
        t.r(x - 29, y - 46, 59, 9, NERO), t.r(x - 28, y - 45, 57, 7, c(LUCI, 3)), t.testo("RAM AIR", x + 0.5, y - 44, c(NEUTRO, 15), 0, True)
    elif quale == 37:          # la Master del '38: il Carter W-1, una bocca sola, e un barattolo nero alto e stretto pieno d'olio
        t.r(x - 13, y - 5, 26, 5, NERO), t.r(x - 12, y - 4, 24, 4, c(CROMO, 6)), t.r(x - 12, y - 4, 24, 1, c(CROMO, 13)), t.r(x - 9, y - 24, 18, 20, NERO), t.tubo(x - 8, y - 23, 16, 18, PAGLIA, (12, 11, 10, 9, 9, 8, 8, 7, 7)), t.r(x - 8, y - 14, 16, 1, c(PAGLIA, 5))
        t.r(x + 8, y - 19, 14, 13, NERO), t.r(x + 9, y - 18, 12, 11, c(PAGLIA, 8)), t.r(x + 9, y - 18, 12, 2, c(PAGLIA, 12)), t.r(x + 12, y - 22, 6, 4, c(PAGLIA, 10)), t.r(x - 16, y - 11, 8, 3, c(CROMO, 11)), t.r(x - 16, y - 11, 2, 8, c(CROMO, 8))
        t.r(x - 8, y - 28, 16, 5, NERO), t.r(x - 7, y - 27, 14, 3, c(CROMO, 9))
        t.p(NERO, (x - 25, y - 48), (x + 25, y - 48), (x + 25, y - 34), (x + 19, y - 27), (x - 19, y - 27), (x - 25, y - 34)), t.tubo(x - 24, y - 48, 48, 14, ASFALTO, (3, 5, 8, 12, 14, 10, 8, 6, 5, 4, 3)), t.p(c(ASFALTO, 3), (x - 24, y - 34), (x + 24, y - 34), (x + 18, y - 28), (x - 18, y - 28))
        t.r(x - 29, y - 53, 58, 6, NERO), t.r(x - 28, y - 52, 56, 4, c(ASFALTO, 7)), t.r(x - 28, y - 52, 56, 1, c(ASFALTO, 13)), t.r(x - 20, y - 68, 40, 16, NERO), t.tubo(x - 19, y - 67, 38, 15, ASFALTO, (3, 5, 9, 13, 11, 8, 7, 5, 4, 3))
        t.r(x - 14, y - 63, 28, 8, c(LUCI, 4)), t.r(x - 11, y - 61, 22, 1, c(NEUTRO, 15)), t.r(x - 11, y - 58, 16, 1, c(NEUTRO, 15)), t.r(x - 5, y - 74, 11, 7, NERO), t.r(x - 4, y - 73, 9, 2, c(CROMO, 14)), t.r(x - 1, y - 73, 3, 6, c(CROMO, 9))
    elif quale == 38:          # l'8BA: l'Holley a due bocche con la vaschetta di vetro, e il filtro a bagno d'olio tondo e largo, bronzo
        t.r(x - 16, y - 5, 32, 5, NERO), t.r(x - 15, y - 4, 30, 4, c(CROMO, 6)), t.r(x - 15, y - 4, 30, 1, c(CROMO, 13)), t.r(x - 13, y - 21, 26, 17, NERO), t.r(x - 12, y - 20, 24, 15, c(PAGLIA, 7)), t.r(x - 12, y - 20, 24, 2, c(PAGLIA, 12)), t.r(x - 9, y - 15, 8, 9, c(PAGLIA, 9)), t.r(x + 1, y - 15, 8, 9, c(PAGLIA, 9))
        t.r(x + 13, y - 18, 11, 13, NERO), t.r(x + 14, y - 17, 9, 11, c(VETRO, 9)), t.r(x + 14, y - 11, 9, 5, c(PAGLIA, 9)), t.r(x + 15, y - 16, 2, 8, c(CROMO, 14)), t.r(x - 20, y - 12, 8, 3, c(CROMO, 11)), t.r(x - 9, y - 26, 18, 6, NERO), t.r(x - 8, y - 25, 16, 4, c(CROMO, 8))
        t.p(NERO, (x - 42, y - 41), (x + 42, y - 41), (x + 42, y - 33), (x + 33, y - 25), (x - 33, y - 25), (x - 42, y - 33)), t.tubo(x - 41, y - 41, 82, 9, TERRA, (4, 6, 8, 11, 13, 11, 9, 8, 6, 5, 4)), t.p(c(TERRA, 4), (x - 41, y - 33), (x + 41, y - 33), (x + 32, y - 26), (x - 32, y - 26))
        t.r(x - 47, y - 46, 94, 6, NERO), t.r(x - 46, y - 45, 92, 4, c(TERRA, 8)), t.r(x - 46, y - 45, 92, 1, c(TERRA, 14)), t.p(NERO, (x - 40, y - 45), (x - 28, y - 55), (x + 28, y - 55), (x + 40, y - 45)), t.p(c(TERRA, 9), (x - 38, y - 45), (x - 27, y - 54), (x + 27, y - 54), (x + 38, y - 45)), t.p(c(TERRA, 13), (x - 30, y - 50), (x - 26, y - 54), (x - 8, y - 54), (x - 12, y - 50))
        t.r(x - 6, y - 60, 13, 6, NERO), t.r(x - 5, y - 59, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 59, 5, 5, c(CROMO, 9)), t.r(x + 6, y - 52, 19, 6, c(NEUTRO, 14)), t.r(x + 8, y - 50, 15, 1, c(MARE, 4)), t.r(x + 8, y - 48, 9, 1, c(MARE, 4))
    elif quale == 39:          # la Mercury del '56: teiera a quattro bocche, padella nera con il becco a destra e il coperchio giallo del Safety-Surge
        teiera(t, x, y, 1.15), t.r(x - 11, y - 34, 22, 5, c(CROMO, 7))
        t.p(NERO, (x + 50, y - 50), (x + 84, y - 47), (x + 84, y - 34), (x + 50, y - 37)), t.p(c(ASFALTO, 5), (x + 50, y - 49), (x + 82, y - 46), (x + 82, y - 35), (x + 50, y - 38)), t.p(c(ASFALTO, 10), (x + 50, y - 49), (x + 82, y - 46), (x + 82, y - 44), (x + 50, y - 47)), t.r(x + 80, y - 46, 3, 11, c(ASFALTO, 1))
        t.p(NERO, (x - 55, y - 51), (x + 55, y - 51), (x + 55, y - 40), (x + 45, y - 32), (x - 45, y - 32), (x - 55, y - 40)), t.tubo(x - 54, y - 50, 108, 11, ASFALTO, (3, 5, 7, 11, 13, 10, 8, 7, 6, 4, 3)), t.p(c(ASFALTO, 3), (x - 54, y - 40), (x + 54, y - 40), (x + 44, y - 33), (x - 44, y - 33))
        t.r(x - 60, y - 55, 120, 5, NERO), t.r(x - 59, y - 54, 118, 3, c(PAGLIA, 10)), t.r(x - 59, y - 54, 118, 1, c(PAGLIA, 15)), t.p(NERO, (x - 50, y - 54), (x - 34, y - 64), (x + 34, y - 64), (x + 50, y - 54)), t.p(c(PAGLIA, 11), (x - 48, y - 54), (x - 33, y - 63), (x + 33, y - 63), (x + 48, y - 54)), t.p(c(PAGLIA, 14), (x - 40, y - 58), (x - 33, y - 63), (x - 10, y - 63), (x - 15, y - 58))
        t.r(x - 6, y - 69, 13, 6, NERO), t.r(x - 5, y - 68, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 68, 5, 5, c(CROMO, 9)), t.r(x - 22, y - 50, 45, 11, NERO), t.r(x - 21, y - 49, 43, 9, c(LUCI, 3)), t.testo("SURGE", x + 0.5, y - 47, c(NEUTRO, 15), 0, True)
    elif quale == 40:          # il 318 «poly»: il Carter BBD, piccolo, sotto una padella nera piatta con il becco corto e la targhetta della cilindrata
        t.r(x - 16, y - 5, 32, 5, NERO), t.r(x - 15, y - 4, 30, 4, c(CROMO, 6)), t.r(x - 15, y - 4, 30, 1, c(CROMO, 13)), t.r(x - 15, y - 24, 30, 20, NERO), t.r(x - 14, y - 23, 28, 18, c(PAGLIA, 7)), t.r(x - 14, y - 23, 28, 2, c(PAGLIA, 12)), t.r(x - 11, y - 18, 10, 11, c(PAGLIA, 9)), t.r(x + 2, y - 18, 10, 11, c(PAGLIA, 9)), t.r(x + 14, y - 10, 8, 3, c(CROMO, 11)), t.r(x + 20, y - 10, 2, 8, c(CROMO, 8)), t.r(x - 8, y - 29, 16, 5, c(CROMO, 7))
        t.p(NERO, (x - 48, y - 42), (x - 68, y - 42), (x - 72, y - 31), (x - 48, y - 31)), t.p(c(ASFALTO, 6), (x - 48, y - 41), (x - 67, y - 41), (x - 70, y - 32), (x - 48, y - 32)), t.r(x - 67, y - 41, 19, 1, c(ASFALTO, 12)), t.p(c(ASFALTO, 1), (x - 65, y - 39), (x - 68, y - 39), (x - 70, y - 33), (x - 67, y - 33))
        t.r(x - 51, y - 45, 102, 17, NERO), t.tubo(x - 50, y - 44, 100, 15, ASFALTO, (4, 5, 8, 12, 14, 11, 9, 8, 7, 5, 4)), t.r(x - 50, y - 31, 100, 2, c(ASFALTO, 3)), t.r(x - 55, y - 49, 110, 5, NERO), t.r(x - 54, y - 48, 108, 3, c(ASFALTO, 8)), t.r(x - 54, y - 48, 108, 1, c(ASFALTO, 14))
        t.p(NERO, (x - 34, y - 48), (x - 28, y - 53), (x + 28, y - 53), (x + 34, y - 48)), t.p(c(ASFALTO, 9), (x - 32, y - 48), (x - 27, y - 52), (x + 27, y - 52), (x + 32, y - 48)), t.r(x - 6, y - 58, 13, 6, NERO), t.r(x - 5, y - 57, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 57, 5, 5, c(CROMO, 9)), t.r(x - 14, y - 43, 29, 11, NERO), t.r(x - 13, y - 42, 27, 9, c(LUCI, 3)), t.testo("318", x + 0.5, y - 40, c(NEUTRO, 15), 0, True)
    elif quale == 41:          # l'Hi-Po: il filtro aperto tutt'attorno, carta gialla fra due piatti cromati, e l'aquila sul coperchio
        corpo(x, 44, 24), t.o(x + 10, y - 8, 4, NERO), t.o(x + 10, y - 8, 3, c(CROMO, 11)), t.r(x - 46, y - 31, 92, 4, NERO), t.r(x - 45, y - 30, 90, 2, c(CROMO, 8)), t.r(x - 41, y - 46, 82, 16, NERO)
        for k in range(27):
            t.r(x - 40 + k * 3, y - 45, 2, 14, c(PAGLIA, 13 if 7 < k < 13 else 11 if k < 20 else 8)), t.r(x - 38 + k * 3, y - 45, 1, 14, c(TERRA, 6))
        t.r(x - 40, y - 39, 80, 1, c(TERRA, 5)), t.p(NERO, (x - 48, y - 45), (x - 45, y - 50), (x - 30, y - 56), (x + 30, y - 56), (x + 45, y - 50), (x + 48, y - 45)), t.p(c(CROMO, 9), (x - 46, y - 46), (x - 44, y - 49), (x - 29, y - 55), (x + 29, y - 55), (x + 44, y - 49), (x + 46, y - 46)), t.p(c(CROMO, 15), (x - 40, y - 50), (x - 29, y - 55), (x - 6, y - 55), (x - 12, y - 50)), t.p(c(CROMO, 5), (x + 20, y - 47), (x + 24, y - 50), (x + 43, y - 49), (x + 45, y - 47)), t.r(x - 45, y - 47, 90, 1, c(CROMO, 13))
        t.r(x - 6, y - 62, 13, 7, NERO), t.r(x - 5, y - 61, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 61, 5, 6, c(CROMO, 9)), t.p(c(LUCI, 5), (x + 6, y - 53), (x + 14, y - 51), (x + 22, y - 53), (x + 16, y - 49), (x + 12, y - 49))
    elif quale == 42:          # la 7-Litre: una padella blu grande come un volante, due becchi non pari, e il numero che contava
        corpo(x), t.r(x - 16, y - 21, 14, 12, c(PAGLIA, 11))
        t.p(NERO, (x - 60, y - 46), (x - 98, y - 40), (x - 96, y - 29), (x - 60, y - 34)), t.p(c(MARE, 6), (x - 60, y - 45), (x - 96, y - 39), (x - 95, y - 30), (x - 60, y - 35)), t.p(c(MARE, 11), (x - 60, y - 45), (x - 96, y - 39), (x - 96, y - 37), (x - 60, y - 43)), t.p(c(ASFALTO, 1), (x - 97, y - 39), (x - 94, y - 39), (x - 93, y - 30), (x - 96, y - 30))
        t.p(NERO, (x - 66, y - 49), (x + 66, y - 49), (x + 66, y - 40), (x + 56, y - 31), (x - 56, y - 31), (x - 66, y - 40)), t.tubo(x - 65, y - 48, 130, 10, MARE, (4, 5, 7, 10, 13, 11, 9, 8, 7, 6, 4)), t.p(c(MARE, 3), (x - 65, y - 39), (x + 65, y - 39), (x + 55, y - 32), (x - 55, y - 32))
        t.r(x - 71, y - 54, 142, 6, NERO), t.r(x - 70, y - 53, 140, 4, c(CROMO, 9)), t.r(x - 70, y - 53, 140, 1, c(CROMO, 15)), t.p(NERO, (x - 60, y - 53), (x - 46, y - 61), (x + 46, y - 61), (x + 60, y - 53)), t.p(c(CROMO, 10), (x - 58, y - 53), (x - 45, y - 60), (x + 45, y - 60), (x + 58, y - 53)), t.p(c(CROMO, 14), (x - 50, y - 56), (x - 44, y - 60), (x - 16, y - 60), (x - 22, y - 56)), t.p(c(CROMO, 6), (x + 22, y - 54), (x + 28, y - 57), (x + 52, y - 57), (x + 56, y - 54))
        t.r(x - 6, y - 67, 13, 7, NERO), t.r(x - 5, y - 66, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 66, 5, 6, c(CROMO, 9)), t.r(x - 26, y - 48, 53, 11, NERO), t.r(x - 25, y - 47, 51, 9, c(NEUTRO, 14)), t.testo("7-LITRE", x + 0.5, y - 45, c(MARE, 3), 0, True)
    elif quale == 43:          # la Master 85 del '40: lo stesso Carter a una bocca, ma il filtro è un tegame basso e nero, senza targhetta: l'allestimento povero
        carter_w1(t, x, y)
        t.p(NERO, (x - 31, y - 41), (x + 31, y - 41), (x + 31, y - 33), (x + 24, y - 27), (x - 24, y - 27), (x - 31, y - 33)), t.tubo(x - 30, y - 41, 60, 9, ASFALTO, (3, 5, 8, 12, 14, 10, 8, 6, 5, 4, 3)), t.p(c(ASFALTO, 3), (x - 30, y - 33), (x + 30, y - 33), (x + 23, y - 28), (x - 23, y - 28))
        t.r(x - 36, y - 46, 72, 6, NERO), t.r(x - 35, y - 45, 70, 4, c(ASFALTO, 7)), t.r(x - 35, y - 45, 70, 1, c(ASFALTO, 13)), t.p(NERO, (x - 28, y - 45), (x - 20, y - 52), (x + 20, y - 52), (x + 28, y - 45)), t.p(c(ASFALTO, 8), (x - 26, y - 45), (x - 19, y - 51), (x + 19, y - 51), (x + 26, y - 45)), t.r(x - 18, y - 51, 22, 1, c(ASFALTO, 13))
        t.r(x - 5, y - 58, 11, 7, NERO), t.r(x - 4, y - 57, 9, 2, c(CROMO, 12)), t.r(x - 1, y - 57, 3, 6, c(CROMO, 8)), t.r(x + 13, y - 38, 8, 5, c(TERRA, 6)), t.r(x + 13, y - 38, 8, 1, c(TERRA, 9))      # una macchia di ruggine
    elif quale == 44:          # la Special De Luxe: il filtro è anche silenziatore, un cilindro coricato grigio-verde con le fascette cromate e la decalcomania
        carter_w1(t, x, y)
        t.r(x - 11, y - 34, 22, 7, NERO), t.r(x - 10, y - 33, 20, 6, c(CROMO, 6)), t.p(NERO, (x - 38, y - 58), (x + 58, y - 58), (x + 63, y - 53), (x + 63, y - 38), (x + 58, y - 33), (x - 38, y - 33), (x - 43, y - 38), (x - 43, y - 53))
        toni = (6, 9, 13, 14, 12, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 4, 5, 4, 3, 2)
        for k, tono in enumerate(toni):
            rientra = max(0, 4 - k, k - len(toni) + 5)
            t.r(x - 42 + rientra, y - 57 + k, 104 - 2 * rientra, 1, c(CIPRESSO, tono))
        for X in (x - 26, x + 42):
            t.r(X - 1, y - 58, 7, 25, NERO)
            for k, tono in enumerate(toni):
                t.r(X, y - 57 + k, 5, 1, c(CROMO, min(15, tono + 2)))
        t.r(x - 13, y - 51, 46, 11, NERO), t.r(x - 12, y - 50, 44, 9, c(PAGLIA, 13)), t.r(x - 9, y - 48, 38, 1, c(LUCI, 3)), t.r(x - 9, y - 45, 26, 1, c(SISTEMA, 6)), t.r(x - 9, y - 43, 31, 1, c(SISTEMA, 6)), t.o(x + 58, y - 45, 5, NERO), t.o(x + 58, y - 45, 4, c(ASFALTO, 3))
        t.r(x - 4, y - 63, 9, 6, NERO), t.r(x - 3, y - 62, 7, 2, c(CROMO, 14)), t.r(x - 1, y - 62, 3, 5, c(CROMO, 9))
    elif quale == 45:          # la Super 88 del '52: quattro bocche, la novità dell'anno, sotto un filtro a bagno d'olio grande come una torta, verde con il razzo
        corpo(x, 48, 24), t.r(x - 12, y - 30, 24, 7, NERO), t.r(x - 11, y - 29, 22, 5, c(CROMO, 7)), t.r(x - 11, y - 29, 22, 1, c(CROMO, 12))
        t.p(NERO, (x - 53, y - 52), (x + 53, y - 52), (x + 53, y - 39), (x + 43, y - 28), (x - 43, y - 28), (x - 53, y - 39)), t.tubo(x - 52, y - 52, 104, 14, VERDE, (3, 4, 6, 9, 12, 10, 8, 7, 6, 5, 4)), t.p(c(VERDE, 3), (x - 52, y - 39), (x + 52, y - 39), (x + 42, y - 29), (x - 42, y - 29)), t.p(c(VERDE, 5), (x - 26, y - 39), (x - 4, y - 39), (x - 4, y - 29), (x - 20, y - 29))
        t.r(x - 58, y - 57, 116, 6, NERO), t.r(x - 57, y - 56, 114, 4, c(VERDE, 9)), t.r(x - 57, y - 56, 114, 1, c(VERDE, 14)), t.p(NERO, (x - 46, y - 56), (x - 36, y - 68), (x + 36, y - 68), (x + 46, y - 56)), t.p(c(VERDE, 8), (x - 44, y - 56), (x - 35, y - 67), (x + 35, y - 67), (x + 44, y - 56)), t.p(c(VERDE, 12), (x - 40, y - 57), (x - 34, y - 66), (x - 14, y - 66), (x - 19, y - 57))
        t.r(x - 6, y - 74, 13, 7, NERO), t.r(x - 5, y - 73, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 73, 5, 6, c(CROMO, 9)), t.r(x - 29, y - 50, 59, 11, NERO), t.r(x - 28, y - 49, 57, 9, c(LUCI, 3)), t.testo("ROCKET", x + 7.5, y - 47, c(NEUTRO, 15), 0, True)
        t.p(c(PAGLIA, 13), (x - 25, y - 45), (x - 18, y - 47), (x - 14, y - 45), (x - 18, y - 43)), t.p(c(LUCI, 7), (x - 25, y - 45), (x - 22, y - 47), (x - 22, y - 43))
    elif quale == 46:          # il 225: l'Holley a una bocca su un collettore lungo; il filtro di carta è tondo, piatto e spostato di lato per lasciar chiudere il cofano
        t.r(x - 14, y - 5, 28, 5, NERO), t.r(x - 13, y - 4, 26, 4, c(CROMO, 6)), t.r(x - 13, y - 4, 26, 1, c(CROMO, 13)), t.r(x - 10, y - 23, 20, 19, NERO), t.tubo(x - 9, y - 22, 18, 17, PAGLIA, (12, 11, 10, 9, 9, 8, 8, 7, 7)), t.r(x - 9, y - 13, 18, 1, c(PAGLIA, 4))
        t.o(x - 14, y - 14, 7, NERO), t.o(x - 14, y - 14, 6, c(PAGLIA, 10)), t.o(x - 15, y - 15, 3, c(PAGLIA, 14)), t.r(x + 10, y - 10, 9, 3, c(CROMO, 11)), t.r(x + 17, y - 10, 2, 8, c(CROMO, 8)), t.r(x - 9, y - 28, 18, 6, NERO), t.r(x - 8, y - 27, 16, 5, c(CROMO, 8))
        t.r(x - 26, y - 45, 94, 18, NERO), t.tubo(x - 25, y - 44, 92, 16, ASFALTO, (4, 5, 7, 11, 14, 12, 9, 8, 7, 5, 4)), t.r(x - 25, y - 30, 92, 2, c(ASFALTO, 3)), t.r(x - 29, y - 49, 100, 5, NERO), t.r(x - 28, y - 48, 98, 3, c(ASFALTO, 9)), t.r(x - 28, y - 48, 98, 1, c(ASFALTO, 14))
        t.p(NERO, (x - 6, y - 48), (x - 1, y - 53), (x + 43, y - 53), (x + 48, y - 48)), t.p(c(ASFALTO, 10), (x - 4, y - 48), (x, y - 52), (x + 42, y - 52), (x + 46, y - 48)), t.r(x + 15, y - 58, 13, 6, NERO), t.r(x + 16, y - 57, 11, 2, c(CROMO, 14)), t.r(x + 19, y - 57, 5, 5, c(CROMO, 9))
        t.p(NERO, (x + 66, y - 42), (x + 86, y - 39), (x + 86, y - 29), (x + 66, y - 31)), t.p(c(ASFALTO, 6), (x + 66, y - 41), (x + 84, y - 38), (x + 84, y - 30), (x + 66, y - 32)), t.p(c(ASFALTO, 11), (x + 66, y - 41), (x + 84, y - 38), (x + 84, y - 36), (x + 66, y - 39))
        t.r(x + 4, y - 42, 35, 11, NERO), t.r(x + 5, y - 41, 33, 9, c(LUCI, 4)), t.testo("225", x + 21.5, y - 39, c(NEUTRO, 15), 0, True)
    elif quale == 47:          # il Maggiolino: un Solex piccolo e il filtro a bagno d'olio, un pentolino nero con il becco di lato
        t.r(x - 11, y - 5, 22, 5, NERO), t.r(x - 10, y - 4, 20, 4, c(CROMO, 7)), t.r(x - 10, y - 4, 20, 1, c(CROMO, 13)), t.r(x - 9, y - 22, 18, 18, NERO), t.tubo(x - 8, y - 21, 16, 16, CROMO, (14, 12, 11, 10, 9, 8, 7, 6)), t.r(x - 8, y - 14, 16, 1, c(CROMO, 4))
        t.r(x + 8, y - 18, 11, 12, NERO), t.r(x + 9, y - 17, 9, 10, c(CROMO, 8)), t.r(x + 9, y - 17, 9, 2, c(CROMO, 13)), t.r(x - 14, y - 10, 6, 3, c(PAGLIA, 11)), t.r(x - 14, y - 10, 2, 8, c(CROMO, 9)), t.r(x - 7, y - 26, 14, 5, NERO), t.r(x - 6, y - 25, 12, 4, c(CROMO, 9))
        t.p(NERO, (x + 18, y - 46), (x + 45, y - 40), (x + 45, y - 29), (x + 18, y - 34)), t.p(c(ASFALTO, 6), (x + 18, y - 45), (x + 43, y - 39), (x + 43, y - 30), (x + 18, y - 35)), t.p(c(ASFALTO, 11), (x + 18, y - 45), (x + 43, y - 39), (x + 43, y - 37), (x + 18, y - 43)), t.r(x + 42, y - 40, 3, 11, c(ASFALTO, 1))
        t.p(NERO, (x - 26, y - 44), (x + 26, y - 44), (x + 26, y - 32), (x + 19, y - 26), (x - 19, y - 26), (x - 26, y - 32)), t.tubo(x - 25, y - 44, 50, 13, ASFALTO, (4, 6, 9, 13, 14, 11, 9, 7, 6, 5, 4)), t.p(c(ASFALTO, 4), (x - 25, y - 32), (x + 25, y - 32), (x + 18, y - 27), (x - 18, y - 27))
        t.r(x - 28, y - 47, 56, 4, NERO), t.r(x - 27, y - 46, 54, 2, c(ASFALTO, 11)), t.p(NERO, (x - 24, y - 46), (x - 17, y - 55), (x + 17, y - 55), (x + 24, y - 46)), t.p(c(ASFALTO, 8), (x - 22, y - 47), (x - 16, y - 54), (x + 16, y - 54), (x + 22, y - 47)), t.p(c(ASFALTO, 14), (x - 18, y - 48), (x - 14, y - 53), (x - 5, y - 53), (x - 8, y - 48))
        for X in (x - 26, x + 23):          # le due mollette che tengono il coperchio
            t.r(X, y - 48, 3, 10, c(CROMO, 13))
        t.r(x - 9, y - 41, 19, 7, c(PAGLIA, 13)), t.r(x - 7, y - 39, 15, 1, c(SISTEMA, 6)), t.r(x - 7, y - 37, 11, 1, c(LUCI, 3))
    elif quale == 48:          # la 356: uno Zenith a due bocche sopra ogni testa, i filtri bassi di rete, e l'asta del gas che li fa aprire insieme
        for X, v in ((x - 139, -1), (x + 139, 1)):
            t.p(c(CROMO, 8), (X - 9, y + 53), (X + 9, y + 53), (X + 13, y + 14), (X - 13, y + 14)), t.p(c(CROMO, 13), (X - 9, y + 53), (X - 5, y + 53), (X - 8, y + 14), (X - 13, y + 14)), t.r(X - 13, y + 51, 26, 5, c(CROMO, 6)), t.r(X - 13, y + 51, 26, 1, c(CROMO, 13))
            t.r(X - 18, y + 9, 36, 6, NERO), t.r(X - 17, y + 10, 34, 4, c(CROMO, 7)), t.r(X - 17, y + 10, 34, 1, c(CROMO, 14)), t.r(X - 17, y - 14, 34, 24, NERO), t.r(X - 16, y - 13, 32, 22, c(CROMO, 9)), t.r(X - 16, y - 13, 32, 2, c(CROMO, 15)), t.r(X + 13, y - 13, 3, 22, c(CROMO, 5)), t.r(X - 13, y - 7, 11, 13, c(CROMO, 7)), t.r(X + 1, y - 7, 11, 13, c(CROMO, 7)), t.r(X - 13, y - 7, 11, 1, c(CROMO, 12)), t.r(X + 1, y - 7, 11, 1, c(CROMO, 12))
            t.o(X - 7, y, 2, c(PAGLIA, 11)), t.o(X + 7, y, 2, c(PAGLIA, 11)), t.r(X - 24, y - 33, 48, 20, NERO)
            for k in range(23):          # la rete
                t.r(X - 23 + k * 2, y - 28, 1, 13, c(CROMO, 12 if 5 < k < 10 else 9 if k < 17 else 6)), t.r(X - 22 + k * 2, y - 28, 1, 13, c(CROMO, 4))
            t.r(X - 25, y - 34, 50, 6, NERO), t.r(X - 24, y - 33, 48, 4, c(ASFALTO, 9)), t.r(X - 24, y - 33, 48, 1, c(ASFALTO, 15)), t.r(X - 25, y - 17, 50, 4, NERO), t.r(X - 24, y - 16, 48, 2, c(ASFALTO, 8)), t.r(X - 2, y - 38, 5, 5, c(CROMO, 12))
            t.l(X - v * 18, y + 4, x + v * 62, y + 12, c(CROMO, 12), 2), t.l(x + v * 62, y + 12, x + v * 44, y + 2, c(CROMO, 9), 2), t.o(X - v * 19, y + 4, 3, c(PAGLIA, 11))
        t.l(x - 44, y + 2, x + 44, y + 2, c(CROMO, 5), 4), t.l(x - 44, y + 1, x + 44, y + 1, c(CROMO, 13), 1)
    elif quale == 49:          # la Cooper S: due SU coricati uno dietro l'altro; davanti si vede la campana lucida con il tappo nero, e in fondo la scatola del filtro
        t.r(x - 14, y - 4, 28, 4, c(CROMO, 7)), t.p(c(CROMO, 8), (x - 12, y - 4), (x + 8, y - 4), (x + 16, y - 9), (x + 16, y - 25), (x + 2, y - 25), (x - 12, y - 14)), t.p(c(CROMO, 12), (x - 12, y - 14), (x + 2, y - 25), (x + 8, y - 25), (x - 9, y - 10))
        for X, Y, w in ((x + 25, y - 25, -2), (x + 19, y - 20, 0)):          # prima quello dietro, poi quello davanti
            t.r(X - 5, Y - 10, 40, 22, NERO), t.tubo(X - 4, Y - 9, 38, 20, CROMO, (13, 12, 11, 10, 9, 8, 7, 6), True), t.r(X - 5, Y - 12, 5, 26, c(CROMO, 7 + w)), t.r(X + 31, Y - 12, 5, 26, c(CROMO, 9 + w))
            t.p(NERO, (X + 1, Y - 9), (X + 1, Y - 25), (X + 9, Y - 33), (X + 21, Y - 33), (X + 29, Y - 25), (X + 29, Y - 9)), t.p(c(CROMO, 10 + w), (X + 2, Y - 10), (X + 2, Y - 25), (X + 9, Y - 32), (X + 20, Y - 32), (X + 28, Y - 25), (X + 28, Y - 10)), t.p(c(CROMO, 15 + w), (X + 5, Y - 11), (X + 5, Y - 24), (X + 10, Y - 30), (X + 13, Y - 30), (X + 11, Y - 11)), t.p(c(CROMO, 6 + w), (X + 23, Y - 11), (X + 23, Y - 28), (X + 28, Y - 24), (X + 28, Y - 11))
            t.r(X + 1, Y - 12, 28, 3, c(CROMO, 13 + w)), t.r(X + 10, Y - 45, 10, 13, NERO), t.r(X + 11, Y - 40, 8, 8, c(CROMO, 11 + w)), t.r(X + 11, Y - 40, 2, 8, c(CROMO, 15 + w)), t.r(X + 9, Y - 46, 12, 7, NERO), t.r(X + 10, Y - 45, 10, 4, c(ASFALTO, 8)), t.r(X + 10, Y - 45, 10, 1, c(ASFALTO, 13))
        X, Y = x + 19, y - 20
        t.r(X + 6, Y + 10, 19, 17, NERO), t.tubo(X + 7, Y + 11, 17, 15, CROMO, (12, 11, 9, 8, 7, 5)), t.r(X + 5, Y + 10, 21, 3, c(CROMO, 14)), t.r(X + 13, Y + 26, 5, 4, c(PAGLIA, 11)), t.l(X + 24, Y + 16, X + 34, Y + 20, c(TERRA, 9), 3)
        t.p(NERO, (x + 54, y - 53), (x + 92, y - 53), (x + 97, y - 47), (x + 97, y - 7), (x + 92, y - 1), (x + 54, y - 1)), t.p(c(ASFALTO, 7), (x + 55, y - 52), (x + 91, y - 52), (x + 96, y - 47), (x + 96, y - 8), (x + 91, y - 2), (x + 55, y - 2)), t.r(x + 55, y - 52, 37, 3, c(ASFALTO, 14)), t.r(x + 55, y - 49, 6, 47, c(ASFALTO, 11)), t.r(x + 86, y - 48, 9, 41, c(ASFALTO, 4))
        t.o(x + 75, y - 27, 6, NERO), t.o(x + 75, y - 27, 5, c(CROMO, 11)), t.o(x + 74, y - 28, 2, c(CROMO, 15)), t.r(x + 63, y - 44, 22, 9, c(LUCI, 3)), t.r(x + 65, y - 42, 18, 1, c(NEUTRO, 15)), t.r(x + 65, y - 39, 12, 1, c(NEUTRO, 15))
    elif quale == 50:          # la Jetfire: il Garrett a cavallo del collettore. A destra la chiocciola rovente della turbina, a sinistra quella d'alluminio che comprime, e il carburatore che soffia dentro
        t.p(c(CROMO, 7), (x - 34, y), (x + 34, y), (x + 24, y - 13), (x - 24, y - 13)), t.r(x - 34, y - 2, 68, 2, c(CROMO, 5)), t.l(x - 24, y - 13, x + 24, y - 13, c(CROMO, 14), 2)
        t.r(x - 12, y - 42, 26, 24, NERO), t.tubo(x - 12, y - 41, 26, 22, CROMO, (12, 14, 11, 9, 8, 7, 5), True), t.r(x - 2, y - 45, 7, 6, NERO), t.r(x - 1, y - 44, 5, 5, c(PAGLIA, 11)), t.l(x + 1, y - 45, x + 1, y - 58, c(TERRA, 10), 2), t.l(x + 1, y - 58, x + 20, y - 62, c(TERRA, 10), 2)          # il corpo centrale e il tubo dell'olio
        for X, r, rampa, base in ((x + 34, 27, TERRA, 0), (x - 32, 28, CROMO, 4)):          # le due chiocciole
            Y = y - 30
            t.o(X, Y, r + 1, NERO)
            for q, d in ((1.0, 4), (0.86, 6), (0.70, 8)):
                t.o(X - r * (1 - q) * 0.4, Y - r * (1 - q) * 0.4, r * q, c(rampa, base + d))
            t.d.arc([X - r * 0.80, Y - r * 0.80, X + r * 0.66, Y + r * 0.66], 185, 290, fill=c(rampa, min(15, base + 11)), width=3)
            t.o(X, Y, r * 0.48, NERO), t.o(X, Y, r * 0.42, c(rampa, base + 3)), t.o(X, Y, r * 0.34, c(ASFALTO, 1))
            for k in range(9):
                a = 2 * pi * k / 9
                t.l(X + 2 * cos(a), Y + 2 * sin(a), X + r * 0.32 * cos(a + 0.5), Y + r * 0.32 * sin(a + 0.5), c(CROMO, 13 if rampa == CROMO else 10), 2)
            t.o(X, Y, 3, c(CROMO, 14))
        t.p(NERO, (x + 46, y - 12), (x + 66, y - 12), (x + 66, y + 1), (x + 40, y + 1)), t.p(c(TERRA, 6), (x + 46, y - 11), (x + 65, y - 11), (x + 65, y), (x + 41, y)), t.l(x + 47, y - 11, x + 64, y - 11, c(TERRA, 10), 2)
        t.p(NERO, (x - 60, y - 40), (x - 60, y - 20), (x - 76, y - 16), (x - 76, y - 44)), t.p(c(CROMO, 8), (x - 60, y - 39), (x - 60, y - 21), (x - 75, y - 17), (x - 75, y - 43)), t.p(c(CROMO, 13), (x - 60, y - 39), (x - 75, y - 43), (x - 75, y - 38), (x - 60, y - 35))          # verso il carburatore
        t.r(x - 104, y - 48, 30, 36, NERO), t.r(x - 103, y - 47, 28, 34, c(PAGLIA, 7)), t.r(x - 103, y - 47, 28, 2, c(PAGLIA, 12)), t.r(x - 99, y - 41, 14, 13, c(PAGLIA, 9)), t.r(x - 99, y - 41, 14, 1, c(PAGLIA, 13)), t.r(x - 98, y - 24, 19, 1, c(PAGLIA, 4)), t.o(x - 81, y - 18, 3, c(CROMO, 12)), t.r(x - 97, y - 53, 16, 6, NERO), t.r(x - 96, y - 52, 14, 5, c(CROMO, 8))
        t.r(x - 128, y - 70, 74, 18, NERO), t.tubo(x - 127, y - 69, 72, 16, CROMO, (6, 8, 11, 14, 15, 12, 10, 9, 8, 6)), t.r(x - 131, y - 74, 80, 5, NERO), t.r(x - 130, y - 73, 78, 3, c(CROMO, 10)), t.r(x - 130, y - 73, 78, 1, c(CROMO, 15)), t.r(x - 94, y - 79, 9, 5, NERO), t.r(x - 93, y - 78, 7, 4, c(CROMO, 12))
        t.r(x - 121, y - 67, 60, 11, NERO), t.r(x - 120, y - 66, 58, 9, c(LUCI, 3)), t.testo("TURBO", x - 90.5, y - 64, c(NEUTRO, 15), 0, True)
        t.o(x + 72, y - 47, 12, NERO), t.o(x + 72, y - 47, 11, c(PAGLIA, 9)), t.anello(x + 72, y - 47, 9, c(PAGLIA, 13)), t.o(x + 72, y - 47, 4, c(CROMO, 11)), t.l(x + 63, y - 40, x + 56, y - 18, c(CROMO, 12), 2), t.l(x + 72, y - 59, x + 72, y - 66, c(ASFALTO, 9), 3), t.l(x + 72, y - 66, x + 20, y - 62, c(ASFALTO, 9), 3)          # il polmoncino della valvola di sicurezza
    elif quale == 51:          # la Toronado: un quadricorpo sotto una padella nera larghissima e bassa, perché il cofano è basso, con due becchi
        t.r(x - 24, y - 20, 48, 20, NERO), t.r(x - 23, y - 19, 46, 19, c(PAGLIA, 7)), t.r(x - 23, y - 19, 46, 2, c(PAGLIA, 12)), t.r(x - 18, y - 14, 15, 11, c(PAGLIA, 9)), t.r(x + 2, y - 14, 15, 11, c(PAGLIA, 9)), t.r(x + 20, y - 19, 3, 19, c(PAGLIA, 10)), t.r(x - 30, y - 10, 7, 3, c(CROMO, 11)), t.r(x - 10, y - 24, 20, 5, c(CROMO, 7))
        for v in (-1, 1):
            t.p(NERO, (x + v * 74, y - 38), (x + v * 104, y - 36), (x + v * 108, y - 24), (x + v * 74, y - 26)), t.p(c(ASFALTO, 6), (x + v * 74, y - 37), (x + v * 103, y - 35), (x + v * 106, y - 25), (x + v * 74, y - 27)), t.p(c(ASFALTO, 12), (x + v * 74, y - 37), (x + v * 103, y - 35), (x + v * 103, y - 33), (x + v * 74, y - 35)), t.p(c(ASFALTO, 1), (x + v * 100, y - 34), (x + v * 103, y - 34), (x + v * 105, y - 26), (x + v * 102, y - 26))
        t.p(NERO, (x - 82, y - 40), (x + 82, y - 40), (x + 82, y - 28), (x + 72, y - 23), (x - 72, y - 23), (x - 82, y - 28)), t.tubo(x - 81, y - 40, 162, 13, ASFALTO, (4, 5, 7, 11, 14, 12, 9, 8, 7, 5, 4)), t.p(c(ASFALTO, 3), (x - 81, y - 28), (x + 81, y - 28), (x + 71, y - 24), (x - 71, y - 24))
        t.r(x - 87, y - 44, 174, 5, NERO), t.r(x - 86, y - 43, 172, 3, c(PAGLIA, 9)), t.r(x - 86, y - 43, 172, 1, c(PAGLIA, 14)), t.p(NERO, (x - 74, y - 43), (x - 60, y - 50), (x + 60, y - 50), (x + 74, y - 43)), t.p(c(PAGLIA, 8), (x - 72, y - 43), (x - 59, y - 49), (x + 59, y - 49), (x + 72, y - 43)), t.p(c(PAGLIA, 13), (x - 64, y - 45), (x - 57, y - 49), (x - 26, y - 49), (x - 33, y - 45))
        t.r(x - 6, y - 56, 13, 7, NERO), t.r(x - 5, y - 55, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 55, 5, 6, c(CROMO, 9)), t.r(x - 40, y - 38, 81, 11, NERO), t.r(x - 39, y - 37, 79, 9, c(LUCI, 3)), t.testo("ROCKET 425", x + 0.5, y - 35, c(NEUTRO, 15), 0, True)
    elif quale == 52:          # la Bronco: l'Autolite a due bocche e la padella blu dei motori Ford di tutti i giorni, con un becco solo e la polvere sopra
        t.r(x - 17, y - 5, 34, 5, NERO), t.r(x - 16, y - 4, 32, 4, c(CROMO, 6)), t.r(x - 16, y - 4, 32, 1, c(CROMO, 13)), t.r(x - 16, y - 24, 32, 20, NERO), t.r(x - 15, y - 23, 30, 18, c(PAGLIA, 7)), t.r(x - 15, y - 23, 30, 2, c(PAGLIA, 12)), t.o(x - 7, y - 13, 5, c(PAGLIA, 10)), t.o(x + 7, y - 13, 5, c(PAGLIA, 10)), t.o(x - 8, y - 14, 2, c(PAGLIA, 14)), t.o(x + 6, y - 14, 2, c(PAGLIA, 14)), t.r(x - 23, y - 10, 8, 3, c(CROMO, 11)), t.r(x - 23, y - 10, 2, 8, c(CROMO, 8)), t.r(x - 9, y - 28, 18, 5, c(CROMO, 7))
        t.p(NERO, (x + 46, y - 43), (x + 82, y - 39), (x + 84, y - 27), (x + 46, y - 32)), t.p(c(MARE, 6), (x + 46, y - 42), (x + 81, y - 38), (x + 82, y - 28), (x + 46, y - 33)), t.p(c(MARE, 11), (x + 46, y - 42), (x + 81, y - 38), (x + 81, y - 36), (x + 46, y - 40)), t.p(c(ASFALTO, 1), (x + 78, y - 37), (x + 81, y - 37), (x + 82, y - 29), (x + 79, y - 29))
        t.p(NERO, (x - 50, y - 46), (x + 50, y - 46), (x + 50, y - 35), (x + 41, y - 27), (x - 41, y - 27), (x - 50, y - 35)), t.tubo(x - 49, y - 46, 98, 12, MARE, (4, 5, 7, 10, 13, 11, 9, 8, 7, 6, 4)), t.p(c(MARE, 3), (x - 49, y - 35), (x + 49, y - 35), (x + 40, y - 28), (x - 40, y - 28))
        t.r(x - 55, y - 50, 110, 5, NERO), t.r(x - 54, y - 49, 108, 3, c(MARE, 9)), t.r(x - 54, y - 49, 108, 1, c(MARE, 14)), t.p(NERO, (x - 44, y - 49), (x - 34, y - 56), (x + 34, y - 56), (x + 44, y - 49)), t.p(c(MARE, 8), (x - 42, y - 49), (x - 33, y - 55), (x + 33, y - 55), (x + 42, y - 49)), t.p(c(MARE, 13), (x - 38, y - 51), (x - 32, y - 55), (x - 12, y - 55), (x - 17, y - 51))
        for d in (-29, -21, -3, 9, 17, 27, 31):
            t.r(x + d, y - 55 + abs(d) % 3, 3, 1, c(PAGLIA, 10))
        t.r(x - 6, y - 62, 13, 7, NERO), t.r(x - 5, y - 61, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 61, 5, 6, c(CROMO, 9)), t.r(x - 15, y - 45, 31, 11, NERO), t.r(x - 14, y - 44, 29, 9, c(NEUTRO, 14)), t.testo("289", x + 0.5, y - 42, c(MARE, 3), 0, True)
    elif quale == 53:          # la 3100: il monocorpo degli autocarri sotto un filtro a bagno d'olio alto come un secchio, grigio come il motore
        carter_w1(t, x, y)
        t.p(NERO, (x - 27, y - 66), (x + 27, y - 66), (x + 27, y - 36), (x + 20, y - 27), (x - 20, y - 27), (x - 27, y - 36)), t.tubo(x - 26, y - 65, 52, 30, NEUTRO, (4, 5, 6, 8, 10, 12, 10, 9, 8, 7, 6, 5)), t.p(c(NEUTRO, 4), (x - 26, y - 36), (x + 26, y - 36), (x + 19, y - 28), (x - 19, y - 28)), t.p(c(NEUTRO, 7), (x - 16, y - 36), (x - 2, y - 36), (x - 2, y - 28), (x - 12, y - 28))
        t.r(x - 31, y - 50, 62, 5, NERO), t.r(x - 30, y - 49, 60, 3, c(NEUTRO, 9)), t.r(x - 30, y - 49, 60, 1, c(NEUTRO, 13)), t.r(x - 30, y - 70, 60, 5, NERO), t.r(x - 29, y - 69, 58, 3, c(NEUTRO, 8)), t.r(x - 29, y - 69, 58, 1, c(NEUTRO, 14)), t.p(NERO, (x - 24, y - 69), (x - 15, y - 76), (x + 15, y - 76), (x + 24, y - 69)), t.p(c(NEUTRO, 9), (x - 22, y - 70), (x - 14, y - 75), (x + 14, y - 75), (x + 22, y - 70)), t.p(c(NEUTRO, 13), (x - 17, y - 71), (x - 13, y - 75), (x - 3, y - 75), (x - 6, y - 71))
        t.r(x - 5, y - 81, 11, 6, NERO), t.r(x - 4, y - 80, 9, 2, c(CROMO, 14)), t.r(x - 2, y - 79, 5, 4, c(CROMO, 9)), t.r(x - 14, y - 63, 29, 11, NERO), t.r(x - 13, y - 62, 27, 9, c(PAGLIA, 13)), t.r(x - 11, y - 60, 23, 1, c(SISTEMA, 6)), t.r(x - 11, y - 58, 17, 1, c(LUCI, 3)), t.r(x - 11, y - 56, 20, 1, c(SISTEMA, 6))
    elif quale == 54:          # il 59A del '48: il doppio corpo 94 e un filtro a fungo, largo in testa e stretto di collo, con la fascetta
        collettore_basso = ((x - 40, y), (x + 40, y), (x + 26, y - 9), (x - 26, y - 9))
        t.p(NERO, (x - 42, y + 1), (x + 42, y + 1), (x + 27, y - 10), (x - 27, y - 10)), t.p(c(CROMO, 7), *collettore_basso), t.l(x - 26, y - 9, x + 26, y - 9, c(CROMO, 13), 2)
        stromberg(t, x, y - 9, "94"), t.r(x - 11, y - 42, 22, 9, NERO), t.r(x - 10, y - 41, 20, 7, c(ASFALTO, 7)), t.r(x - 10, y - 41, 5, 7, c(ASFALTO, 12)), t.r(x - 13, y - 39, 26, 3, c(CROMO, 9)), t.r(x - 13, y - 39, 26, 1, c(CROMO, 14)), t.r(x + 12, y - 41, 5, 5, c(CROMO, 12))
        t.p(NERO, (x - 38, y - 58), (x + 38, y - 58), (x + 36, y - 48), (x + 24, y - 41), (x - 24, y - 41), (x - 36, y - 48)), t.tubo(x - 36, y - 57, 72, 8, ASFALTO, (3, 5, 8, 12, 14, 11, 9, 7, 6, 5, 4)), t.p(c(ASFALTO, 4), (x - 35, y - 49), (x + 35, y - 49), (x + 23, y - 42), (x - 23, y - 42)), t.p(c(ASFALTO, 7), (x - 20, y - 49), (x - 4, y - 49), (x - 4, y - 42), (x - 14, y - 42))
        t.p(NERO, (x - 42, y - 58), (x - 33, y - 68), (x - 14, y - 74), (x + 14, y - 74), (x + 33, y - 68), (x + 42, y - 58)), t.p(c(ASFALTO, 7), (x - 40, y - 59), (x - 32, y - 67), (x - 13, y - 73), (x + 13, y - 73), (x + 32, y - 67), (x + 40, y - 59)), t.p(c(ASFALTO, 12), (x - 34, y - 61), (x - 29, y - 67), (x - 12, y - 72), (x - 3, y - 72), (x - 12, y - 61)), t.p(c(ASFALTO, 15), (x - 25, y - 64), (x - 21, y - 68), (x - 13, y - 70), (x - 17, y - 64)), t.p(c(ASFALTO, 4), (x + 22, y - 61), (x + 28, y - 66), (x + 38, y - 60))
        t.r(x - 6, y - 80, 13, 7, NERO), t.r(x - 5, y - 79, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 79, 5, 6, c(CROMO, 9)), t.r(x - 11, y - 56, 23, 7, c(PAGLIA, 12)), t.r(x - 9, y - 54, 19, 1, c(SISTEMA, 6)), t.r(x - 9, y - 52, 13, 1, c(LUCI, 3))
    elif quale == 55:          # la Willys: un Carter minuscolo, il gomito di ghisa e il filtro a bagno d'olio appeso di lato, come sulla jeep
        t.r(x - 12, y - 5, 24, 5, NERO), t.r(x - 11, y - 4, 22, 4, c(CROMO, 6)), t.r(x - 11, y - 4, 22, 1, c(CROMO, 13)), t.r(x - 9, y - 27, 18, 23, NERO), t.tubo(x - 8, y - 26, 16, 21, PAGLIA, (12, 11, 10, 9, 9, 8, 7, 6)), t.r(x - 8, y - 17, 16, 1, c(PAGLIA, 4)), t.r(x - 20, y - 22, 13, 14, NERO), t.r(x - 19, y - 21, 11, 12, c(PAGLIA, 8)), t.r(x - 19, y - 21, 11, 2, c(PAGLIA, 13)), t.o(x - 14, y - 14, 2, c(CROMO, 12)), t.r(x + 8, y - 11, 8, 3, c(CROMO, 11)), t.r(x + 14, y - 11, 2, 9, c(CROMO, 8))
        condotto(t, [(x, y - 27), (x + 1, y - 38), (x + 11, y - 44), (x + 34, y - 44)], 17, ASFALTO, (13, 10, 8, 6, 4)), t.r(x - 11, y - 31, 22, 5, c(CROMO, 9)), t.r(x - 11, y - 31, 22, 1, c(CROMO, 14)), t.r(x + 24, y - 54, 4, 21, c(CROMO, 9)), t.r(x + 24, y - 54, 1, 21, c(CROMO, 14))
        t.r(x + 33, y - 56, 40, 54, NERO), t.tubo(x + 34, y - 55, 38, 52, ASFALTO, (4, 6, 9, 13, 11, 9, 8, 7, 6, 5, 4)), t.r(x + 30, y - 27, 46, 5, NERO), t.r(x + 31, y - 26, 44, 3, c(ASFALTO, 9)), t.r(x + 31, y - 26, 44, 1, c(ASFALTO, 14)), t.p(NERO, (x + 34, y - 55), (x + 42, y - 63), (x + 64, y - 63), (x + 72, y - 55)), t.p(c(ASFALTO, 9), (x + 36, y - 56), (x + 43, y - 62), (x + 63, y - 62), (x + 70, y - 56)), t.p(c(ASFALTO, 14), (x + 40, y - 57), (x + 44, y - 61), (x + 52, y - 61), (x + 50, y - 57))
        t.r(x + 49, y - 68, 9, 6, NERO), t.r(x + 50, y - 67, 7, 2, c(CROMO, 14)), t.r(x + 52, y - 66, 3, 4, c(CROMO, 9)), t.r(x + 29, y - 22, 5, 17, c(CROMO, 7)), t.r(x + 72, y - 22, 5, 17, c(CROMO, 5)), t.r(x + 43, y - 47, 21, 11, c(PAGLIA, 13)), t.r(x + 45, y - 45, 17, 1, c(LUCI, 3)), t.r(x + 45, y - 43, 17, 1, c(SISTEMA, 6)), t.r(x + 45, y - 41, 11, 1, c(SISTEMA, 6)), t.r(x + 45, y - 39, 14, 1, c(SISTEMA, 6))
    elif quale == 56:          # la Eldorado: tre doppio corpo in fila sotto un filtro solo, lungo e dorato, con le due calotte che salgono alle punte
        t.p(NERO, (x - 62, y + 1), (x + 62, y + 1), (x + 52, y - 11), (x - 52, y - 11)), t.p(c(MARE, 6), (x - 60, y), (x + 60, y), (x + 51, y - 10), (x - 51, y - 10)), t.l(x - 51, y - 10, x + 51, y - 10, c(MARE, 13), 2)
        for X in (x - 37, x, x + 37):
            t.r(X - 15, y - 30, 30, 20, NERO), t.r(X - 14, y - 29, 28, 18, c(PAGLIA, 7)), t.r(X - 14, y - 29, 28, 2, c(PAGLIA, 13)), t.r(X - 11, y - 24, 9, 11, c(PAGLIA, 9)), t.r(X + 2, y - 24, 9, 11, c(PAGLIA, 9)), t.r(X - 11, y - 24, 9, 1, c(PAGLIA, 13)), t.r(X + 2, y - 24, 9, 1, c(PAGLIA, 13)), t.r(X + 12, y - 29, 2, 18, c(PAGLIA, 4)), t.o(X, y - 14, 2, c(CROMO, 13))
        t.r(x - 55, y - 16, 110, 3, NERO), t.r(x - 54, y - 15, 108, 1, c(CROMO, 13))          # il tirante che apre i due di lato quando il centrale non basta
        t.p(NERO, (x - 76, y - 48), (x + 76, y - 48), (x + 72, y - 35), (x + 60, y - 30), (x - 60, y - 30), (x - 72, y - 35)), t.tubo(x - 74, y - 48, 148, 12, PAGLIA, (4, 5, 7, 9, 12, 14, 11, 9, 8, 7, 6, 5, 4)), t.p(c(PAGLIA, 4), (x - 71, y - 36), (x + 71, y - 36), (x + 59, y - 31), (x - 59, y - 31))
        for k in range(34):          # la rete dorata fra le due lamiere
            t.r(x - 67 + k * 4, y - 46, 2, 8, c(TERRA, 4))
        t.r(x - 80, y - 53, 160, 6, NERO), t.r(x - 79, y - 52, 158, 4, c(PAGLIA, 9)), t.r(x - 79, y - 52, 158, 1, c(PAGLIA, 15))
        for v in (-1, 1):          # le ali: il coperchio si alza verso i galletti di lato
            X = x + v * 40
            t.p(NERO, (X - 31, y - 52), (X - 20, y - 63), (X + 20, y - 63), (X + 31, y - 52)), t.p(c(PAGLIA, 9), (X - 29, y - 52), (X - 19, y - 62), (X + 19, y - 62), (X + 29, y - 52)), t.p(c(PAGLIA, 14), (X - 23, y - 54), (X - 17, y - 61), (X - 5, y - 61), (X - 9, y - 54)), t.p(c(PAGLIA, 6), (X + 12, y - 54), (X + 17, y - 60), (X + 26, y - 53)), t.r(X - 6, y - 69, 13, 6, NERO), t.r(X - 5, y - 68, 11, 2, c(CROMO, 15)), t.r(X - 2, y - 67, 5, 4, c(CROMO, 9))
        t.r(x - 8, y - 60, 17, 8, NERO), t.r(x - 7, y - 59, 15, 7, c(LUCI, 3)), t.p(c(PAGLIA, 14), (x - 5, y - 57), (x + 6, y - 57), (x + 0.5, y - 52))          # lo scudetto
    elif quale == 57:          # la Jaguar: tre SU grossi coricati contro la testa. Davanti si vede la campana del primo, dietro spuntano gli altri; a sinistra la cassa d'aria con i cornetti
        for k, (dx, dy, w) in enumerate(((-18, -6, -4), (-9, -3, -2), (0, 0, 0))):
            X, Y = x - 34 + dx, y + dy
            t.r(X - 9, Y - 13, 44, 26, NERO), t.tubo(X - 8, Y - 12, 42, 24, CROMO, tuple(max(1, q + w) for q in (13, 12, 11, 10, 9, 8, 7, 6)), True), t.r(X + 31, Y - 15, 5, 30, c(CROMO, 8 + w)), t.r(X - 10, Y - 15, 5, 30, c(CROMO, 9 + w)), t.r(X - 10, Y - 15, 1, 30, c(CROMO, 14 + w))
            t.p(NERO, (X - 4, Y - 11), (X - 4, Y - 32), (X + 5, Y - 42), (X + 21, Y - 42), (X + 30, Y - 32), (X + 30, Y - 11)), t.p(c(CROMO, 10 + w), (X - 3, Y - 12), (X - 3, Y - 32), (X + 5, Y - 41), (X + 20, Y - 41), (X + 29, Y - 32), (X + 29, Y - 12)), t.p(c(CROMO, 15 + w), (X + 1, Y - 13), (X + 1, Y - 31), (X + 7, Y - 39), (X + 11, Y - 39), (X + 9, Y - 13)), t.p(c(CROMO, 6 + w), (X + 23, Y - 13), (X + 23, Y - 36), (X + 28, Y - 31), (X + 28, Y - 13))
            t.r(X - 4, Y - 14, 34, 3, c(CROMO, 13 + w)), t.r(X + 7, Y - 56, 12, 15, NERO), t.r(X + 8, Y - 52, 10, 11, c(PAGLIA, 10 + w)), t.r(X + 8, Y - 52, 3, 11, c(PAGLIA, 14 + w)), t.r(X + 6, Y - 57, 14, 7, NERO), t.r(X + 7, Y - 56, 12, 4, c(PAGLIA, 9 + w)), t.r(X + 7, Y - 56, 12, 1, c(PAGLIA, 15 + w))          # il tappo d'ottone del pozzetto dell'olio
        X, Y = x - 34, y
        t.r(X + 3, Y + 12, 22, 21, NERO), t.tubo(X + 4, Y + 13, 20, 19, CROMO, (12, 11, 9, 8, 7, 5)), t.r(X + 2, Y + 12, 24, 3, c(CROMO, 14)), t.r(X + 11, Y + 32, 6, 5, c(PAGLIA, 11)), condotto(t, [(X + 14, Y + 34), (X + 24, Y + 40), (X + 40, Y + 34)], 3, TERRA, (12, 9, 6))
        t.p(NERO, (X - 8, Y - 15), (X - 22, Y - 21), (X - 22, Y + 21), (X - 8, Y + 15)), t.p(c(CROMO, 9), (X - 9, Y - 14), (X - 21, Y - 19), (X - 21, Y + 19), (X - 9, Y + 14)), t.p(c(CROMO, 14), (X - 9, Y - 13), (X - 21, Y - 18), (X - 21, Y - 10), (X - 9, Y - 7))          # il cornetto
        t.p(NERO, (X - 22, Y - 45), (X - 62, Y - 40), (X - 70, Y - 26), (X - 70, Y + 20), (X - 62, Y + 30), (X - 22, Y + 30)), t.p(c(NEUTRO, 10), (X - 23, Y - 44), (X - 61, Y - 39), (X - 69, Y - 26), (X - 69, Y + 19), (X - 61, Y + 29), (X - 23, Y + 29)), t.p(c(NEUTRO, 14), (X - 23, Y - 44), (X - 61, Y - 39), (X - 65, Y - 31), (X - 23, Y - 36)), t.p(c(NEUTRO, 6), (X - 69, Y + 12), (X - 23, Y + 18), (X - 23, Y + 29), (X - 61, Y + 29), (X - 69, Y + 19)), t.r(X - 28, Y - 43, 5, 72, c(NEUTRO, 8)), t.r(X - 28, Y - 43, 1, 72, c(NEUTRO, 13))
        for dy in (-30, -6, 18):
            t.o(X - 33, Y + dy, 2.5, c(CROMO, 14)), t.r(X - 34, Y + dy, 3, 1, c(CROMO, 5))
        t.r(X - 60, Y - 14, 22, 12, c(CIPRESSO, 5)), t.r(X - 58, Y - 12, 18, 1, c(PAGLIA, 13)), t.r(X - 58, Y - 9, 18, 1, c(PAGLIA, 13)), t.r(X - 58, Y - 6, 11, 1, c(PAGLIA, 13))
    elif quale == 58:          # la Corsa turbo: a sinistra il Carter coricato con il suo filtro, a destra la turbina, e in mezzo il tubo cromato che passa sopra la ventola
        yt = y + 6
        for X, v in ((x - 139, -1), (x + 139, 1)):          # i due bracci che scendono alle teste
            t.p(NERO, (X - 11, y + 54), (X + 11, y + 54), (X + 12, y + 18), (X - 12, y + 18)), t.p(c(CROMO, 8), (X - 9, y + 53), (X + 9, y + 53), (X + 10, y + 18), (X - 10, y + 18)), t.p(c(CROMO, 13), (X - 9, y + 53), (X - 5, y + 53), (X - 6, y + 18), (X - 10, y + 18)), t.r(X - 13, y + 51, 26, 5, c(CROMO, 6)), t.r(X - 13, y + 51, 26, 1, c(CROMO, 13))
        condotto(t, [(x - 139, y + 22), (x - 132, y - 14), (x - 100, y - 34), (x, y - 40), (x + 66, y - 34), (x + 96, y - 12)], 15, CROMO, (15, 13, 10, 7, 5, 3))
        condotto(t, [(x + 139, y + 24), (x + 128, y + 4), (x + 112, y - 4)], 13, CROMO, (14, 12, 9, 6, 4))
        # la chiocciola del compressore davanti, quella rovente della turbina dietro
        t.o(x + 118, yt - 24, 27, NERO), t.o(x + 118, yt - 24, 26, c(TERRA, 5)), t.o(x + 117, yt - 26, 21, c(TERRA, 8)), t.o(x + 115, yt - 29, 13, c(TERRA, 11))
        t.o(x + 98, yt - 18, 29, NERO), t.o(x + 98, yt - 18, 28, c(CROMO, 6)), t.o(x + 97, yt - 20, 24, c(CROMO, 9)), t.o(x + 95, yt - 22, 19, c(CROMO, 12)), t.o(x + 98, yt - 18, 14, NERO), t.o(x + 98, yt - 18, 12, c(ASFALTO, 2))
        for k in range(12):
            a = k * pi / 6
            t.l(x + 98 + 3 * cos(a), yt - 18 + 3 * sin(a), x + 98 + 11 * cos(a + 0.5), yt - 18 + 11 * sin(a + 0.5), c(CROMO, 14 if k % 2 else 8), 2)
        t.o(x + 98, yt - 18, 3.5, c(CROMO, 15)), t.r(x + 72, yt + 9, 52, 4, c(CROMO, 5)), t.r(x + 72, yt + 9, 52, 1, c(CROMO, 12))
        t.r(x + 76, yt - 52, 44, 9, NERO), t.r(x + 77, yt - 51, 42, 7, c(LUCI, 4)), t.testo("TURBO", x + 98.5, yt - 50, c(NEUTRO, 15), 0, True)
        # il Carter YH e il filtro tondo cromato
        t.r(x - 112, yt - 20, 40, 26, NERO), t.r(x - 111, yt - 19, 38, 24, c(PAGLIA, 8)), t.r(x - 111, yt - 19, 38, 2, c(PAGLIA, 13)), t.r(x - 107, yt - 13, 15, 14, c(PAGLIA, 10)), t.r(x - 107, yt - 13, 15, 1, c(PAGLIA, 14)), t.o(x - 82, yt - 6, 6, c(PAGLIA, 11)), t.o(x - 82, yt - 6, 3, c(PAGLIA, 5)), t.l(x - 73, yt - 2, x + 70, yt - 2, c(CROMO, 5), 4), t.l(x - 73, yt - 3, x + 70, yt - 3, c(CROMO, 13), 1)
        t.r(x - 126, yt - 45, 68, 26, NERO), t.tubo(x - 125, yt - 44, 66, 24, CROMO, (4, 6, 9, 13, 15, 12, 10, 8, 7, 6, 4))
        for k in range(16):
            t.r(x - 121 + k * 4, yt - 38, 2, 12, c(ASFALTO, 3))
        t.r(x - 130, yt - 49, 76, 6, NERO), t.r(x - 129, yt - 48, 74, 4, c(CROMO, 11)), t.r(x - 129, yt - 48, 74, 1, c(CROMO, 15)), t.r(x - 96, yt - 55, 9, 6, NERO), t.r(x - 95, yt - 54, 7, 2, c(CROMO, 15)), t.r(x - 93, yt - 53, 3, 4, c(CROMO, 9))
    elif quale == 59:          # tre doppi corpi coricati su un sei in linea: sei cornetti in fuga, il coperchio dei getti con il galletto, il collettore corto
        for k in range(5, -1, -1):          # dal cornetto più lontano al più vicino: due per carburatore
            X, Y, w = x - 34 - 5 * k, y + 2 - 4 * k, -(k // 2) * 2
            t.p(NERO, (X - 14, Y - 11), (X - 38, Y - 12), (X - 47, Y - 20), (X - 52, Y - 20), (X - 52, Y + 20), (X - 47, Y + 20), (X - 38, Y + 12), (X - 14, Y + 11))
            t.p(c(CROMO, 10 + w), (X - 14, Y - 10), (X - 38, Y - 11), (X - 47, Y - 19), (X - 47, Y + 19), (X - 38, Y + 11), (X - 14, Y + 10)), t.p(c(CROMO, 15 + w), (X - 14, Y - 9), (X - 38, Y - 9), (X - 47, Y - 17), (X - 47, Y - 9), (X - 38, Y - 4), (X - 14, Y - 4)), t.p(c(CROMO, 6 + w), (X - 14, Y + 5), (X - 38, Y + 5), (X - 47, Y + 12), (X - 47, Y + 18), (X - 38, Y + 10), (X - 14, Y + 9))
            t.r(X - 51, Y - 19, 4, 38, c(CROMO, 12 + w)), t.r(X - 51, Y - 19, 1, 38, c(CROMO, 15 + w)), t.r(X - 51, Y + 12, 4, 7, c(CROMO, 7 + w))          # l'orlo arrotondato
            if k % 2:          # il corpo sta fra i suoi due cornetti
                continue
            t.r(X - 17, Y - 21, 50, 43, NERO), t.tubo(X - 16, Y - 20, 48, 41, CROMO, tuple(max(1, q + w) for q in (13, 12, 11, 10, 9, 8, 8, 7, 6, 5)), True), t.r(X - 16, Y - 20, 1, 41, c(CROMO, 14 + w)), t.r(X - 16, Y + 6, 48, 1, c(CROMO, 5 + w)), t.r(X + 27, Y - 23, 7, 46, NERO), t.r(X + 28, Y - 22, 5, 44, c(CROMO, 9 + w)), t.r(X + 28, Y - 22, 1, 44, c(CROMO, 14 + w))
            t.r(X - 10, Y - 30, 34, 10, NERO), t.r(X - 9, Y - 29, 32, 8, c(CROMO, 9 + w)), t.r(X - 9, Y - 29, 32, 2, c(CROMO, 14 + w)), t.r(X - 9, Y - 23, 32, 2, c(CROMO, 6 + w)), t.r(X - 1, Y - 37, 15, 8, NERO), t.r(X, Y - 36, 13, 6, c(PAGLIA, 9 + w)), t.r(X, Y - 36, 13, 1, c(PAGLIA, 14 + w)), t.r(X - 4, Y - 42, 21, 6, NERO), t.r(X - 3, Y - 41, 19, 4, c(PAGLIA, 11 + w)), t.r(X - 3, Y - 41, 19, 1, c(PAGLIA, 15 + w)), t.r(X + 4, Y - 41, 5, 4, c(PAGLIA, 6 + w))
        X, Y = x - 34, y + 2
        t.r(X - 10, Y - 13, 22, 10, c(CROMO, 5)), t.r(X - 9, Y - 12, 20, 8, c(LUCI, 3)), t.r(X - 9, Y - 12, 20, 1, c(LUCI, 5)), t.r(X - 6, Y - 9, 14, 2, c(PAGLIA, 13)), t.o(X + 20, Y - 8, 4, c(CROMO, 5)), t.o(X + 19.5, Y - 8.5, 2.5, c(CROMO, 14))
        for d in (-9, 3, 15):
            t.o(X + d, Y + 13, 3.5, NERO), t.o(X + d, Y + 13, 2.5, c(PAGLIA, 10)), t.r(X + d - 2, Y + 13, 4, 1, c(PAGLIA, 4))
        t.r(X + 2, Y + 21, 14, 8, NERO), t.r(X + 3, Y + 21, 12, 7, c(PAGLIA, 9)), t.r(X + 3, Y + 21, 3, 7, c(PAGLIA, 13)), condotto(t, [(X + 9, Y + 28), (X + 14, Y + 38), (X + 34, Y + 36)], 3, TERRA, (12, 9, 6))          # il tubo della benzina
    elif quale == 60:          # la Model A: lo Zenith appeso sotto il collettore, senza filtro, con la benzina che scende da sola dal serbatoio dentro la plancia
        t.p(NERO, (x - 34, y - 6), (x + 34, y - 6), (x + 34, y + 3), (x - 34, y + 3)), t.p(c(ASFALTO, 7), (x - 33, y - 5), (x + 33, y - 5), (x + 33, y + 2), (x - 33, y + 2)), t.r(x - 33, y - 5, 66, 1, c(ASFALTO, 13))
        for X in (x - 24, x + 24):
            t.o(X, y - 1, 3.5, NERO), t.o(X, y - 1, 2.5, c(PAGLIA, 10))
        condotto(t, [(x - 2, y - 3), (x - 2, y - 17), (x + 8, y - 27), (x + 28, y - 27)], 17, ASFALTO, (13, 10, 8, 6, 4))          # il gomito di ghisa: qui si gira verso chi guarda
        X, Y = x + 44, y - 27
        t.r(X - 18, Y - 14, 6, 29, NERO), t.r(X - 17, Y - 13, 4, 27, c(CROMO, 8)), t.r(X - 17, Y - 13, 1, 27, c(CROMO, 14)), t.r(X - 13, Y - 13, 34, 26, NERO), t.tubo(X - 12, Y - 12, 32, 24, ASFALTO, (14, 12, 10, 8, 7, 6, 5, 4), True)
        t.p(NERO, (X - 11, Y + 11), (X + 20, Y + 11), (X + 18, Y + 34), (X + 12, Y + 39), (X - 3, Y + 39), (X - 9, Y + 34)), t.p(c(ASFALTO, 8), (X - 10, Y + 12), (X + 19, Y + 12), (X + 17, Y + 33), (X + 11, Y + 38), (X - 2, Y + 38), (X - 8, Y + 33)), t.p(c(ASFALTO, 13), (X - 7, Y + 13), (X - 2, Y + 13), (X - 1, Y + 35), (X - 5, Y + 32)), t.r(X - 11, Y + 15, 31, 2, c(ASFALTO, 3)), t.r(X + 1, Y + 38, 7, 5, NERO), t.r(X + 2, Y + 38, 5, 4, c(PAGLIA, 11))
        t.p(NERO, (X + 19, Y - 11), (X + 30, Y - 16), (X + 30, Y + 15), (X + 19, Y + 10)), t.p(c(CROMO, 9), (X + 20, Y - 10), (X + 28, Y - 14), (X + 28, Y + 13), (X + 20, Y + 9)), t.r(X + 27, Y - 14, 2, 27, c(CROMO, 14)), t.o(X + 4, Y, 5, c(PAGLIA, 9)), t.o(X + 4, Y, 3, c(PAGLIA, 13)), t.l(X + 1, Y, X + 7, Y, c(PAGLIA, 4), 1)
        t.l(X + 2, Y - 13, X + 2, Y - 34, c(CROMO, 9), 2), t.l(X + 1, Y - 13, X + 1, Y - 34, c(CROMO, 14), 1), t.r(X - 4, Y - 39, 13, 6, NERO), t.r(X - 3, Y - 38, 11, 4, c(PAGLIA, 10)), t.r(X - 3, Y - 38, 11, 1, c(PAGLIA, 14))          # l'asta che arriva fino al cruscotto: arricchisce e chiude l'aria
        condotto(t, [(X + 8, Y + 30), (X + 28, Y + 34), (X + 40, Y + 14), (X + 40, Y - 34)], 3, TERRA, (13, 10, 7)), t.r(X + 35, Y - 14, 11, 17, NERO), t.r(X + 36, Y - 13, 9, 15, c(CIELO, 10)), t.r(X + 37, Y - 12, 2, 13, c(CIELO, 14)), t.r(X + 35, Y - 17, 11, 4, c(CROMO, 8)), t.r(X + 36, Y - 3, 9, 4, c(TERRA, 7))          # il bicchierino di vetro
    elif quale == 61:          # la Lincoln: un Holley a due bocche piccolissimo per dodici cilindri, e sopra il filtro a bagno d'olio lungo quanto la V
        t.p(NERO, (x - 50, y + 1), (x + 50, y + 1), (x + 40, y - 9), (x - 40, y - 9)), t.p(c(CROMO, 7), (x - 48, y), (x + 48, y), (x + 39, y - 8), (x - 39, y - 8)), t.l(x - 39, y - 8, x + 39, y - 8, c(CROMO, 13), 2)
        for k in range(6):          # i condotti che partono a pettine
            t.r(x - 42 + k * 16, y - 7, 5, 8, c(CROMO, 10)), t.r(x - 42 + k * 16, y - 7, 1, 8, c(CROMO, 14))
        stromberg(t, x, y - 8, "2V"), t.r(x - 12, y - 41, 24, 8, NERO), t.r(x - 11, y - 40, 22, 6, c(ASFALTO, 8)), t.r(x - 11, y - 40, 5, 6, c(ASFALTO, 13))
        t.p(NERO, (x - 68, y - 56), (x + 68, y - 56), (x + 68, y - 46), (x + 58, y - 39), (x - 58, y - 39), (x - 68, y - 46)), t.tubo(x - 67, y - 55, 134, 9, ASFALTO, (3, 4, 6, 8, 11, 14, 12, 10, 8, 7, 6, 5, 4)), t.p(c(ASFALTO, 4), (x - 66, y - 46), (x + 66, y - 46), (x + 57, y - 40), (x - 57, y - 40)), t.r(x - 40, y - 46, 26, 5, c(ASFALTO, 7))
        t.r(x - 72, y - 60, 144, 5, NERO), t.r(x - 71, y - 59, 142, 3, c(CROMO, 9)), t.r(x - 71, y - 59, 142, 1, c(CROMO, 14)), t.p(NERO, (x - 64, y - 59), (x - 52, y - 70), (x + 52, y - 70), (x + 64, y - 59)), t.p(c(ASFALTO, 7), (x - 62, y - 60), (x - 51, y - 69), (x + 51, y - 69), (x + 62, y - 60)), t.p(c(ASFALTO, 12), (x - 56, y - 62), (x - 49, y - 68), (x - 8, y - 68), (x - 14, y - 62)), t.p(c(ASFALTO, 15), (x - 47, y - 65), (x - 44, y - 67), (x - 24, y - 67), (x - 28, y - 65))
        for v in (-1, 1):
            t.r(x + v * 38 - 5, y - 76, 11, 7, NERO), t.r(x + v * 38 - 4, y - 75, 9, 2, c(CROMO, 15)), t.r(x + v * 38 - 1, y - 74, 4, 5, c(CROMO, 9))
        t.r(x - 17, y - 67, 35, 7, NERO), t.r(x - 16, y - 66, 33, 5, c(CROMO, 11)), t.r(x - 16, y - 66, 33, 1, c(CROMO, 15))
        for k in range(12):          # dodici tacche, una per cilindro
            t.r(x - 13 + k * 2.4, y - 64, 1, 2, c(LUCI, 3))
    elif quale == 62:          # l'Avanti R2: a sinistra il Paxton SN-60 con la puleggia, il tubo che scavalca, e il Carter chiuso in un cofanetto stagno d'alluminio
        t.p(NERO, (x - 42, y + 1), (x + 42, y + 1), (x + 34, y - 8), (x - 34, y - 8)), t.p(c(ASFALTO, 6), (x - 40, y), (x + 40, y), (x + 33, y - 7), (x - 33, y - 7)), t.l(x - 33, y - 7, x + 33, y - 7, c(ASFALTO, 13), 2)
        t.r(x - 31, y - 48, 72, 42, NERO), t.tubo(x - 30, y - 47, 70, 40, CROMO, (7, 9, 12, 14, 12, 11, 10, 9, 8, 7, 6)), t.r(x - 30, y - 47, 70, 2, c(CROMO, 15)), t.r(x - 34, y - 15, 78, 6, NERO), t.r(x - 33, y - 14, 76, 4, c(CROMO, 9)), t.r(x - 33, y - 14, 76, 1, c(CROMO, 14)), t.r(x - 34, y - 53, 78, 7, NERO), t.r(x - 33, y - 52, 76, 5, c(CROMO, 10)), t.r(x - 33, y - 52, 76, 1, c(CROMO, 15))
        for k in range(7):          # le viti del coperchio: se una sfiata, la pressione se ne va di lì
            t.r(x - 30 + k * 11.5, y - 56, 5, 4, NERO), t.r(x - 29 + k * 11.5, y - 55, 3, 3, c(CROMO, 13))
        t.r(x - 20, y - 39, 50, 17, NERO), t.r(x - 19, y - 38, 48, 15, c(LUCI, 3)), t.testo("AVANTI", x + 5.5, y - 34, c(NEUTRO, 15), 0, True)
        condotto(t, [(x - 86, y - 50), (x - 84, y - 66), (x - 66, y - 72), (x - 24, y - 72), (x - 2, y - 64), (x + 2, y - 52)], 15, ASFALTO, (14, 11, 8, 6, 4)), t.r(x - 9, y - 60, 24, 5, c(CROMO, 9)), t.r(x - 9, y - 60, 24, 1, c(CROMO, 15)), t.r(x - 96, y - 55, 21, 5, c(CROMO, 9)), t.r(x - 96, y - 55, 21, 1, c(CROMO, 15))
        X, Y = x - 86, y - 24
        t.o(X, Y, 30, NERO), t.o(X, Y, 29, c(CROMO, 6)), t.o(X - 1, Y - 2, 25, c(CROMO, 9)), t.o(X - 3, Y - 4, 20, c(CROMO, 12)), t.o(X, Y, 19, NERO), t.o(X, Y, 18, c(ASFALTO, 5))
        for k in range(8):          # le razze della puleggia, e la cinghia che le gira attorno
            a = k * pi / 4 + 0.2
            t.l(X + 5 * cos(a), Y + 5 * sin(a), X + 15 * cos(a), Y + 15 * sin(a), c(CROMO, 12 if k in (4, 5, 6) else 8), 3)
        t.anello(X, Y, 17, c(CROMO, 13)), t.o(X, Y, 6, c(CROMO, 7)), t.o(X, Y, 4, c(CROMO, 14)), t.o(X, Y, 1.6, NERO)
        for d, tono in ((-18, 9), (17, 6)):
            t.l(X + d, Y + 2, X + d + 26, Y + 52, c(ASFALTO, tono), 4), t.l(X + d - 1, Y + 2, X + d + 25, Y + 52, c(ASFALTO, tono + 4), 1)
        t.r(X - 22, Y - 27, 26, 9, NERO), t.r(X - 21, Y - 26, 24, 7, c(PAGLIA, 12)), t.r(X - 19, Y - 24, 19, 1, c(SISTEMA, 6)), t.r(X - 19, Y - 22, 13, 1, c(LUCI, 3))
    elif quale == 63:          # il 1500 del Tipo 2: il Solex piccolo, e il filtro a bagno d'olio lontano, appeso alla parete e collegato da un tubo grosso di gomma
        solex(t, x, y)
        condotto(t, [(x, y - 27), (x + 2, y - 40), (x + 14, y - 46), (x + 40, y - 45), (x + 58, y - 40)], 13, ASFALTO, (11, 9, 7, 5, 3))
        for q in range(6):          # le pieghe del tubo
            t.l(x + 16 + q * 6, y - 52, x + 16 + q * 6, y - 39, c(ASFALTO, 3), 1)
        t.r(x - 9, y - 31, 18, 4, c(CROMO, 10)), t.r(x - 9, y - 31, 18, 1, c(CROMO, 15)), t.r(x + 52, y - 48, 4, 17, c(CROMO, 10)), t.r(x + 52, y - 48, 1, 17, c(CROMO, 15))
        X = x + 82
        t.p(NERO, (X - 27, y - 58), (X + 27, y - 58), (X + 27, y - 24), (X + 19, y - 15), (X - 19, y - 15), (X - 27, y - 24)), t.tubo(X - 26, y - 57, 52, 33, ASFALTO, (4, 6, 9, 14, 11, 9, 8, 7, 6, 5, 4)), t.p(c(ASFALTO, 4), (X - 26, y - 24), (X + 26, y - 24), (X + 18, y - 16), (X - 18, y - 16)), t.r(X - 31, y - 39, 62, 5, NERO), t.r(X - 30, y - 38, 60, 3, c(ASFALTO, 9)), t.r(X - 30, y - 38, 60, 1, c(ASFALTO, 14))
        t.p(NERO, (X - 27, y - 57), (X - 18, y - 66), (X + 18, y - 66), (X + 27, y - 57)), t.p(c(ASFALTO, 8), (X - 25, y - 58), (X - 17, y - 65), (X + 17, y - 65), (X + 25, y - 58)), t.p(c(ASFALTO, 14), (X - 20, y - 60), (X - 15, y - 64), (X - 3, y - 64), (X - 7, y - 60))
        for v in (-25, 24):          # le mollette
            t.r(X + v - 2, y - 47, 5, 16, NERO), t.r(X + v - 1, y - 46, 3, 14, c(CROMO, 11)), t.r(X + v - 1, y - 46, 1, 14, c(CROMO, 15))
        t.r(X - 13, y - 54, 27, 13, NERO), t.r(X - 12, y - 53, 25, 11, c(PAGLIA, 13)), t.r(X - 10, y - 51, 21, 1, c(LUCI, 3)), t.r(X - 10, y - 49, 15, 1, c(SISTEMA, 6)), t.r(X - 10, y - 47, 19, 1, c(SISTEMA, 6)), t.r(X - 10, y - 45, 11, 1, c(SISTEMA, 6))
    elif quale == 64:          # la Manx: lo stesso Solex, all'aperto, con un filtro di spugna da motocicletta stretto da una fascetta. La sabbia entra lo stesso
        solex(t, x, y)
        t.r(x - 10, y - 32, 20, 5, NERO), t.r(x - 9, y - 31, 18, 3, c(CROMO, 10)), t.r(x - 9, y - 31, 18, 1, c(CROMO, 15)), t.r(x + 8, y - 33, 6, 6, c(CROMO, 7)), t.r(x + 8, y - 33, 6, 1, c(CROMO, 14))
        t.p(NERO, (x - 19, y - 32), (x + 19, y - 32), (x + 25, y - 42), (x + 23, y - 62), (x + 14, y - 69), (x - 14, y - 69), (x - 23, y - 62), (x - 25, y - 42)), t.p(c(LUCI, 4), (x - 18, y - 33), (x + 18, y - 33), (x + 23, y - 42), (x + 21, y - 61), (x + 13, y - 67), (x - 13, y - 67), (x - 21, y - 61), (x - 23, y - 42))
        t.p(c(LUCI, 5), (x - 14, y - 36), (x - 3, y - 36), (x - 3, y - 64), (x - 12, y - 64), (x - 18, y - 59), (x - 19, y - 43)), t.p(c(LUCI, 2), (x + 11, y - 34), (x + 18, y - 34), (x + 22, y - 42), (x + 20, y - 60), (x + 13, y - 66))
        for k in range(46):          # i pori della spugna
            a, b = (k * 37) % 39 - 19, (k * 23) % 31
            t.r(x + a, y - 65 + b, 1, 1, c(LUCI, 1 if k % 3 else 7))
        t.r(x - 21, y - 40, 43, 3, NERO), t.r(x - 20, y - 39, 41, 1, c(CROMO, 13)), t.o(x + 31, y - 5, 2, c(PAGLIA, 12)), t.o(x + 37, y - 3, 1.5, c(PAGLIA, 10))
    elif quale == 65:          # la SC/Rambler: il Carter, la padella blu aperta sopra e la guarnizione che si chiude contro la scatola sul cofano, con la farfalla a depressione
        t.r(x - 40, y - 5, 80, 5, c(MARE, 6)), t.r(x - 40, y - 5, 80, 1, c(MARE, 13)), quadricorpo_basso(t, x, y - 5)
        t.p(NERO, (x - 70, y - 40), (x + 70, y - 40), (x + 60, y - 26), (x - 60, y - 26)), t.p(c(MARE, 7), (x - 68, y - 39), (x + 68, y - 39), (x + 59, y - 27), (x - 59, y - 27)), t.p(c(MARE, 12), (x - 52, y - 38), (x - 30, y - 38), (x - 33, y - 28), (x - 48, y - 28)), t.r(x - 58, y - 28, 116, 1, c(MARE, 4))
        t.r(x - 62, y - 53, 124, 14, NERO), t.r(x - 60, y - 51, 120, 11, c(PAGLIA, 13))
        for k in range(30):          # le pieghe della carta
            t.r(x - 59 + k * 4, y - 51, 1, 11, c(PAGLIA, 8))
        t.r(x - 60, y - 51, 120, 1, c(TERRA, 6)), t.r(x - 74, y - 43, 148, 5, NERO), t.r(x - 73, y - 42, 146, 3, c(MARE, 9)), t.r(x - 73, y - 42, 146, 1, c(MARE, 14))
        t.p(NERO, (x - 72, y - 66), (x + 72, y - 66), (x + 66, y - 53), (x - 66, y - 53)), t.p(c(ASFALTO, 5), (x - 70, y - 65), (x + 70, y - 65), (x + 65, y - 54), (x - 65, y - 54))
        for k in range(23):          # la gomma spugnosa
            t.r(x - 64 + k * 5.7, y - 63 + (k % 3) * 2, 3, 2, c(ASFALTO, 9 if k % 2 else 2))
        t.r(x - 70, y - 65, 140, 1, c(ASFALTO, 12)), t.r(x - 30, y - 71, 60, 6, NERO), t.r(x - 29, y - 70, 58, 4, c(MARE, 8)), t.r(x - 29, y - 70, 58, 1, c(MARE, 14)), t.r(x - 5, y - 77, 11, 7, NERO), t.r(x - 4, y - 76, 9, 2, c(CROMO, 15)), t.r(x - 2, y - 75, 5, 5, c(CROMO, 9))
        t.o(x + 58, y - 74, 9, NERO), t.o(x + 58, y - 74, 8, c(CROMO, 9)), t.o(x + 57, y - 76, 5, c(CROMO, 13)), t.r(x + 57, y - 67, 3, 5, c(CROMO, 10)), t.r(x - 22, y - 36, 45, 8, NERO), t.r(x - 21, y - 35, 43, 6, c(NEUTRO, 15)), t.r(x - 21, y - 35, 14, 6, c(LUCI, 3)), t.r(x + 8, y - 35, 14, 6, c(MARE, 5)), t.r(x - 4, y - 33, 9, 2, c(ASFALTO, 2))          # la decalcomania coi tre colori
    elif quale == 66:          # la Hornet: due Carter a una bocca, uno davanti e uno dietro, ognuno con il suo filtro rosso. TWIN H-POWER, dice il coperchio
        t.p(NERO, (x - 44, y + 1), (x + 62, y + 1), (x + 60, y - 7), (x - 40, y - 7)), t.p(c(CROMO, 7), (x - 43, y), (x + 61, y), (x + 59, y - 6), (x - 39, y - 6)), t.l(x - 39, y - 6, x + 59, y - 6, c(CROMO, 13), 2)
        for X, Y, giu in ((x + 40, y - 9, 1), (x - 14, y - 4, 0)):
            carter_w1(t, X, Y)
            t.r(X - 12, Y - 34, 24, 7, NERO), t.r(X - 11, Y - 33, 22, 5, c(CROMO, 10 - giu)), t.r(X - 11, Y - 33, 22, 1, c(CROMO, 15 - giu))
            t.p(NERO, (X - 37, Y - 50), (X + 37, Y - 50), (X + 35, Y - 39), (X + 24, Y - 33), (X - 24, Y - 33), (X - 35, Y - 39)), t.tubo(X - 35, Y - 49, 70, 10, LUCI, tuple(v - giu for v in (2, 3, 4, 6, 7, 5, 4, 4, 3, 3, 2))), t.p(c(LUCI, 2), (X - 34, Y - 39), (X + 34, Y - 39), (X + 23, Y - 34), (X - 23, Y - 34))
            for k in range(11):          # le feritoie tutt'intorno
                t.r(X - 31 + k * 6, Y - 47, 3, 6, c(LUCI, 1))
            t.r(X - 40, Y - 54, 80, 5, NERO), t.r(X - 39, Y - 53, 78, 3, c(LUCI, 5 - giu)), t.r(X - 39, Y - 53, 78, 1, c(LUCI, 7 - giu))
            t.p(NERO, (X - 34, Y - 53), (X - 25, Y - 62), (X + 25, Y - 62), (X + 34, Y - 53)), t.p(c(LUCI, 4 - giu), (X - 32, Y - 54), (X - 24, Y - 61), (X + 24, Y - 61), (X + 32, Y - 54)), t.p(c(LUCI, 7 - giu), (X - 26, Y - 56), (X - 22, Y - 60), (X - 4, Y - 60), (X - 8, Y - 56))
            t.r(X - 5, Y - 68, 11, 7, NERO), t.r(X - 4, Y - 67, 9, 2, c(CROMO, 15)), t.r(X - 2, Y - 66, 5, 5, c(CROMO, 9))
        t.r(x - 33, y - 53, 39, 12, NERO), t.r(x - 32, y - 52, 37, 10, c(PAGLIA, 14)), t.testo("TWIN H", x - 13.5, y - 50, c(LUCI, 2), 0, True)
    elif quale == 67:          # la Mercury del '49: l'Holley a due bocche e il filtro a bagno d'olio largo e basso, con il manicotto che lo stringe
        t.p(NERO, (x - 42, y + 1), (x + 42, y + 1), (x + 28, y - 10), (x - 28, y - 10)), t.p(c(CROMO, 7), (x - 40, y), (x + 40, y), (x + 27, y - 9), (x - 27, y - 9)), t.l(x - 27, y - 9, x + 27, y - 9, c(CROMO, 13), 2)
        stromberg(t, x, y - 9, "885"), t.r(x - 14, y - 43, 28, 8, NERO), t.r(x - 13, y - 42, 26, 6, c(ASFALTO, 7)), t.r(x - 13, y - 42, 6, 6, c(ASFALTO, 13)), t.r(x - 16, y - 40, 32, 2, c(CROMO, 13))
        t.p(NERO, (x - 58, y - 57), (x + 58, y - 57), (x + 58, y - 49), (x + 44, y - 41), (x - 44, y - 41), (x - 58, y - 49)), t.tubo(x - 57, y - 56, 114, 8, ASFALTO, (3, 5, 8, 12, 14, 11, 9, 7, 6, 5, 4)), t.p(c(ASFALTO, 4), (x - 56, y - 49), (x + 56, y - 49), (x + 43, y - 42), (x - 43, y - 42)), t.p(c(ASFALTO, 7), (x - 36, y - 48), (x - 12, y - 48), (x - 13, y - 42), (x - 30, y - 42))
        t.r(x - 63, y - 61, 126, 5, NERO), t.r(x - 62, y - 60, 124, 3, c(ASFALTO, 9)), t.r(x - 62, y - 60, 124, 1, c(ASFALTO, 15)), t.p(NERO, (x - 50, y - 60), (x - 36, y - 73), (x + 36, y - 73), (x + 50, y - 60)), t.p(c(ASFALTO, 7), (x - 48, y - 61), (x - 35, y - 72), (x + 35, y - 72), (x + 48, y - 61)), t.p(c(ASFALTO, 12), (x - 42, y - 63), (x - 33, y - 71), (x - 5, y - 71), (x - 14, y - 63)), t.p(c(ASFALTO, 15), (x - 32, y - 66), (x - 28, y - 70), (x - 16, y - 70), (x - 20, y - 66))
        t.r(x - 6, y - 79, 13, 7, NERO), t.r(x - 5, y - 78, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 78, 5, 6, c(CROMO, 9)), t.r(x + 4, y - 69, 27, 7, NERO), t.r(x + 5, y - 68, 25, 5, c(LUCI, 4)), t.r(x + 7, y - 66, 21, 1, c(PAGLIA, 14))
    elif quale == 68:          # la Metropolitan: lo Zenith a una bocca e il filtro a barilotto di traverso, che finisce con un beccuccio come quello di un annaffiatoio
        t.r(x - 14, y - 5, 28, 5, NERO), t.r(x - 13, y - 4, 26, 4, c(CROMO, 6)), t.r(x - 13, y - 4, 26, 1, c(CROMO, 13)), t.r(x - 10, y - 29, 20, 25, NERO), t.tubo(x - 9, y - 28, 18, 23, CROMO, (13, 12, 10, 9, 8, 7, 6, 5)), t.r(x - 9, y - 18, 18, 1, c(CROMO, 4))
        t.r(x + 9, y - 25, 16, 20, NERO), t.r(x + 10, y - 24, 14, 18, c(CROMO, 9)), t.r(x + 10, y - 24, 14, 2, c(CROMO, 14)), t.r(x + 10, y - 12, 14, 1, c(CROMO, 5)), t.o(x + 17, y - 17, 2.5, c(PAGLIA, 11)), t.r(x - 20, y - 14, 10, 3, c(PAGLIA, 10)), t.r(x - 20, y - 14, 3, 13, c(PAGLIA, 8)), t.l(x + 24, y - 10, x + 48, y + 2, c(PAGLIA, 9), 2)
        t.r(x - 12, y - 35, 24, 7, NERO), t.r(x - 11, y - 34, 22, 5, c(CROMO, 9)), t.r(x - 11, y - 34, 22, 1, c(CROMO, 14)), t.r(x + 11, y - 34, 6, 5, c(CROMO, 12))
        t.p(NERO, (x + 34, y - 55), (x + 58, y - 51), (x + 71, y - 38), (x + 63, y - 32), (x + 52, y - 41), (x + 34, y - 42)), t.p(c(CIPRESSO, 5), (x + 34, y - 54), (x + 57, y - 50), (x + 69, y - 38), (x + 63, y - 34), (x + 53, y - 42), (x + 34, y - 43)), t.l(x + 35, y - 52, x + 56, y - 48, c(CIPRESSO, 11), 2), t.l(x + 63, y - 33, x + 70, y - 38, c(ASFALTO, 1), 3)
        t.r(x - 35, y - 63, 71, 29, NERO), t.tubo(x - 34, y - 62, 69, 27, CIPRESSO, (6, 8, 11, 14, 11, 9, 8, 7, 6, 5, 4, 3), True)
        for k in (-34, -20, 17, 31):          # le nervature del barilotto
            t.r(x + k, y - 62, 3, 27, c(CIPRESSO, 4)), t.r(x + k, y - 62, 1, 27, c(CIPRESSO, 12))
        t.r(x - 15, y - 56, 31, 14, NERO), t.r(x - 14, y - 55, 29, 12, c(PAGLIA, 13)), t.r(x - 11, y - 53, 23, 2, c(LUCI, 3)), t.r(x - 11, y - 49, 23, 1, c(SISTEMA, 6)), t.r(x - 11, y - 47, 17, 1, c(SISTEMA, 6)), t.r(x - 11, y - 45, 20, 1, c(SISTEMA, 6)), t.r(x - 4, y - 68, 9, 6, NERO), t.r(x - 3, y - 67, 7, 2, c(CROMO, 14)), t.r(x - 1, y - 66, 3, 4, c(CROMO, 9))
    elif quale == 69:          # la Continental: due bocche sole per sette litri, e una padella celeste larga come un vassoio con i due becchi in avanti
        t.p(NERO, (x - 46, y + 1), (x + 46, y + 1), (x + 34, y - 7), (x - 34, y - 7)), t.p(c(MARE, 6), (x - 44, y), (x + 44, y), (x + 33, y - 6), (x - 33, y - 6)), t.l(x - 33, y - 6, x + 33, y - 6, c(MARE, 12), 2), rochester(t, x, y - 6), t.r(x - 12, y - 34, 24, 6, c(CROMO, 7)), t.r(x - 12, y - 34, 24, 1, c(CROMO, 13))
        for v in (-1, 1):
            t.p(NERO, (x + v * 52, y - 47), (x + v * 98, y - 41), (x + v * 98, y - 27), (x + v * 52, y - 34)), t.p(c(VETRO, 7), (x + v * 52, y - 46), (x + v * 96, y - 40), (x + v * 96, y - 28), (x + v * 52, y - 35)), t.p(c(VETRO, 12), (x + v * 52, y - 46), (x + v * 96, y - 40), (x + v * 96, y - 37), (x + v * 52, y - 43)), t.r(x + (94 if v > 0 else -98), y - 41, 5, 14, NERO), t.r(x + (95 if v > 0 else -97), y - 39, 3, 10, c(ASFALTO, 2))
        t.p(NERO, (x - 72, y - 50), (x + 72, y - 50), (x + 72, y - 40), (x + 60, y - 32), (x - 60, y - 32), (x - 72, y - 40)), t.tubo(x - 71, y - 50, 142, 10, VETRO, (5, 7, 9, 12, 14, 11, 9, 8, 7, 6, 5)), t.p(c(VETRO, 5), (x - 70, y - 40), (x + 70, y - 40), (x + 59, y - 33), (x - 59, y - 33))
        t.r(x - 76, y - 54, 152, 5, NERO), t.r(x - 75, y - 53, 150, 3, c(VETRO, 9)), t.r(x - 75, y - 53, 150, 1, c(VETRO, 14)), t.p(NERO, (x - 66, y - 53), (x - 52, y - 62), (x + 52, y - 62), (x + 66, y - 53)), t.p(c(VETRO, 8), (x - 64, y - 54), (x - 51, y - 61), (x + 51, y - 61), (x + 64, y - 54)), t.p(c(VETRO, 13), (x - 56, y - 56), (x - 49, y - 60), (x - 8, y - 60), (x - 14, y - 56))
        t.r(x - 6, y - 68, 13, 7, NERO), t.r(x - 5, y - 67, 11, 2, c(CROMO, 15)), t.r(x - 2, y - 66, 5, 5, c(CROMO, 9)), t.r(x - 38, y - 49, 77, 12, NERO), t.r(x - 37, y - 48, 75, 10, c(CROMO, 13)), t.testo("CONTINENTAL", x + 0.5, y - 46, c(ASFALTO, 2), 0, True)
    elif quale == 70:          # la Cobra: un Holley grosso, la carta pieghettata senza guscio e sopra il coperchio ovale d'alluminio con le alette
        t.p(NERO, (x - 48, y + 1), (x + 48, y + 1), (x + 34, y - 9), (x - 34, y - 9)), t.p(c(CROMO, 9), (x - 46, y), (x + 46, y), (x + 33, y - 8), (x - 33, y - 8)), t.l(x - 33, y - 8, x + 33, y - 8, c(CROMO, 15), 2)
        t.r(x - 25, y - 33, 50, 26, NERO), t.r(x - 24, y - 32, 48, 24, c(PAGLIA, 8)), t.r(x - 24, y - 32, 48, 2, c(PAGLIA, 14)), t.r(x - 24, y - 10, 48, 3, c(CROMO, 8))
        for X in (x - 20, x + 3):          # le due vaschette con le spie
            t.r(X, y - 28, 17, 16, NERO), t.r(X + 1, y - 27, 15, 14, c(PAGLIA, 11)), t.r(X + 1, y - 27, 15, 1, c(PAGLIA, 15)), t.o(X + 8, y - 19, 2.5, c(PAGLIA, 5))
        t.l(x - 38, y - 4, x - 38, y - 24, c(CROMO, 13), 2), t.l(x - 38, y - 24, x - 24, y - 24, c(CROMO, 13), 2), t.r(x + 24, y - 19, 9, 3, c(CROMO, 12)), t.r(x + 30, y - 19, 3, 12, c(CROMO, 9))
        t.r(x - 62, y - 38, 124, 5, NERO), t.r(x - 61, y - 37, 122, 3, c(CROMO, 9)), t.r(x - 61, y - 37, 122, 1, c(CROMO, 14)), t.r(x - 57, y - 53, 114, 16, NERO), t.r(x - 56, y - 52, 112, 14, c(PAGLIA, 14))
        for k in range(28):
            t.r(x - 55 + k * 4, y - 52, 1, 14, c(PAGLIA, 9))
        t.p(NERO, (x - 66, y - 53), (x + 66, y - 53), (x + 60, y - 66), (x - 60, y - 66)), t.p(c(CROMO, 8), (x - 64, y - 54), (x + 64, y - 54), (x + 59, y - 65), (x - 59, y - 65)), t.r(x - 58, y - 65, 117, 1, c(CROMO, 15))
        for k in range(17):          # le alette
            if not 4 < k < 12:
                t.r(x - 57 + k * 7, y - 64, 3, 9, c(CROMO, 14)), t.r(x - 54 + k * 7, y - 64, 1, 9, c(CROMO, 4))
        t.r(x - 22, y - 65, 45, 12, NERO), t.r(x - 21, y - 64, 43, 10, c(MARE, 5)), t.testo("COBRA", x + 0.5, y - 62, c(NEUTRO, 15), 0, True)
        for v in (-1, 1):
            t.r(x + v * 34 - 4, y - 72, 9, 7, NERO), t.r(x + v * 34 - 3, y - 71, 7, 2, c(CROMO, 15)), t.r(x + v * 34 - 1, y - 70, 3, 5, c(CROMO, 9))
    elif quale == 71:          # la Road Runner: il Carter AVS e la padella arancio come il blocco, aperta sotto, con la decalcomania bianca dei cavalli
        t.r(x - 42, y - 5, 84, 5, c(LUCI, 5)), t.r(x - 42, y - 5, 84, 1, c(LUCI, 7)), quadricorpo_basso(t, x, y - 5), t.r(x - 30, y - 24, 8, 8, NERO), t.o(x - 26, y - 20, 3.5, c(CROMO, 10)), t.l(x - 26, y - 17, x - 26, y - 8, c(CROMO, 12), 1)
        t.r(x - 58, y - 31, 116, 5, NERO), t.r(x - 57, y - 30, 114, 3, c(ASFALTO, 7)), t.r(x - 57, y - 30, 114, 1, c(ASFALTO, 13)), t.r(x - 54, y - 45, 108, 15, NERO), t.r(x - 53, y - 44, 106, 13, c(PAGLIA, 13))
        for k in range(27):
            t.r(x - 52 + k * 4, y - 44, 1, 13, c(PAGLIA, 8))
        t.p(NERO, (x - 68, y - 46), (x + 68, y - 46), (x + 68, y - 38), (x + 63, y - 36), (x + 63, y - 44), (x - 63, y - 44), (x - 63, y - 36), (x - 68, y - 38)), t.r(x - 67, y - 45, 4, 7, c(LUCI, 4)), t.r(x + 63, y - 45, 4, 7, c(LUCI, 3))
        t.p(NERO, (x - 68, y - 45), (x - 62, y - 58), (x + 62, y - 58), (x + 68, y - 45)), t.p(c(LUCI, 5), (x - 66, y - 46), (x - 61, y - 57), (x + 61, y - 57), (x + 66, y - 46)), t.p(c(LUCI, 7), (x - 60, y - 53), (x - 58, y - 57), (x - 12, y - 57), (x - 15, y - 53)), t.r(x - 66, y - 47, 132, 1, c(LUCI, 3))
        t.r(x + 10, y - 57, 45, 12, NERO), t.r(x + 11, y - 56, 43, 10, c(NEUTRO, 15)), t.testo("335 HP", x + 32.5, y - 54, c(ASFALTO, 1), 0, True), t.r(x - 6, y - 64, 13, 7, NERO), t.r(x - 5, y - 63, 11, 2, c(CROMO, 15)), t.r(x - 2, y - 62, 5, 5, c(CROMO, 9))
    elif quale == 72:          # la Hornet com'esce di fabbrica: un Carter a due bocche solo, e il barattolo nero del bagno d'olio con la fascetta
        t.r(x - 19, y - 5, 38, 5, NERO), t.r(x - 18, y - 4, 36, 4, c(CROMO, 6)), t.r(x - 18, y - 4, 36, 1, c(CROMO, 13)), t.r(x - 16, y - 27, 32, 23, NERO), t.tubo(x - 15, y - 26, 30, 21, PAGLIA, (12, 11, 10, 9, 9, 8, 7, 6)), t.r(x - 15, y - 15, 30, 1, c(PAGLIA, 4))
        t.r(x - 11, y - 23, 9, 7, c(PAGLIA, 6)), t.r(x + 2, y - 23, 9, 7, c(PAGLIA, 6)), t.r(x - 11, y - 23, 9, 1, c(PAGLIA, 13)), t.r(x + 2, y - 23, 9, 1, c(PAGLIA, 13)), t.o(x, y - 10, 2.5, c(CROMO, 12)), t.r(x + 15, y - 12, 9, 3, c(CROMO, 11)), t.r(x + 21, y - 12, 3, 9, c(CROMO, 8)), t.r(x - 22, y - 20, 7, 4, c(TERRA, 10))
        t.r(x - 13, y - 33, 26, 7, NERO), t.r(x - 12, y - 32, 24, 5, c(ASFALTO, 7)), t.r(x - 12, y - 32, 7, 5, c(ASFALTO, 13)), t.r(x - 15, y - 31, 30, 2, c(CROMO, 13)), t.r(x + 13, y - 33, 5, 5, c(CROMO, 11))
        t.r(x - 32, y - 60, 64, 28, NERO), t.tubo(x - 31, y - 59, 62, 26, ASFALTO, (5, 7, 10, 14, 11, 9, 8, 7, 6, 5, 4, 3)), t.r(x - 36, y - 48, 72, 5, NERO), t.r(x - 35, y - 47, 70, 3, c(ASFALTO, 9)), t.r(x - 35, y - 47, 70, 1, c(ASFALTO, 15))
        t.p(NERO, (x - 32, y - 59), (x - 22, y - 69), (x + 22, y - 69), (x + 32, y - 59)), t.p(c(ASFALTO, 8), (x - 30, y - 60), (x - 21, y - 68), (x + 21, y - 68), (x + 30, y - 60)), t.p(c(ASFALTO, 14), (x - 24, y - 62), (x - 19, y - 67), (x - 4, y - 67), (x - 9, y - 62))
        t.r(x - 5, y - 75, 11, 7, NERO), t.r(x - 4, y - 74, 9, 2, c(CROMO, 14)), t.r(x - 2, y - 73, 5, 5, c(CROMO, 9)), t.r(x - 13, y - 42, 27, 8, c(PAGLIA, 13)), t.r(x - 11, y - 40, 23, 1, c(LUCI, 3)), t.r(x - 11, y - 38, 23, 1, c(SISTEMA, 6)), t.r(x - 11, y - 36, 15, 1, c(SISTEMA, 6))
    elif quale == 73:          # la T-Bucket: un solo Holley 94 in piedi sul collettore del '48, il cappellotto cromato a feritoie e il tubo di rame della benzina. Tutto qui, e tutto in vista
        t.p(NERO, (x - 46, y + 1), (x + 46, y + 1), (x + 26, y - 12), (x - 26, y - 12)), t.p(c(CROMO, 8), (x - 44, y), (x + 44, y), (x + 25, y - 11), (x - 25, y - 11)), t.p(c(CROMO, 12), (x - 40, y - 2), (x - 22, y - 11), (x - 6, y - 11), (x - 14, y - 2)), t.l(x - 25, y - 11, x + 25, y - 11, c(CROMO, 15), 2)
        stromberg(t, x, y - 11, "94"), filtrino(t, x, y - 38)
        t.l(x - 42, y - 4, x - 42, y - 34, c(TERRA, 10), 2), t.l(x - 42, y - 34, x - 14, y - 34, c(TERRA, 10), 2), t.l(x - 42, y - 34, x - 14, y - 34, c(TERRA, 13), 1), t.r(x - 48, y - 24, 13, 15, NERO), t.r(x - 47, y - 23, 11, 13, c(VETRO, 10)), t.r(x - 47, y - 23, 3, 13, c(VETRO, 14)), t.r(x - 48, y - 26, 13, 4, c(CROMO, 13)), t.r(x - 47, y - 15, 11, 5, c(LUCI, 6))          # il bicchierino di vetro
    elif quale == 74:          # la Packard: il Rochester a quattro bocche e il filtro a bagno d'olio largo e nero lucido, con la presa rettangolare che guarda avanti
        t.p(NERO, (x - 46, y + 1), (x + 46, y + 1), (x + 34, y - 7), (x - 34, y - 7)), t.p(c(PAGLIA, 11), (x - 44, y), (x + 44, y), (x + 33, y - 6), (x - 33, y - 6)), t.l(x - 33, y - 6, x + 33, y - 6, c(PAGLIA, 15), 2), quadricorpo_basso(t, x, y - 6), t.r(x - 14, y - 34, 28, 8, NERO), t.r(x - 13, y - 33, 26, 6, c(ASFALTO, 6)), t.r(x - 13, y - 33, 6, 6, c(ASFALTO, 12)), t.r(x - 17, y - 31, 34, 2, c(CROMO, 14))
        t.p(NERO, (x - 60, y - 54), (x + 60, y - 54), (x + 60, y - 42), (x + 46, y - 33), (x - 46, y - 33), (x - 60, y - 42)), t.tubo(x - 59, y - 53, 118, 12, ASFALTO, (3, 5, 8, 12, 15, 11, 9, 7, 6, 5, 4)), t.p(c(ASFALTO, 4), (x - 58, y - 42), (x + 58, y - 42), (x + 45, y - 34), (x - 45, y - 34)), t.p(c(ASFALTO, 8), (x - 38, y - 41), (x - 30, y - 41), (x - 30, y - 35), (x - 33, y - 35))
        t.r(x - 64, y - 59, 128, 6, NERO), t.r(x - 63, y - 58, 126, 4, c(ASFALTO, 8)), t.r(x - 63, y - 58, 126, 1, c(ASFALTO, 15)), t.p(NERO, (x - 52, y - 58), (x - 40, y - 69), (x + 40, y - 69), (x + 52, y - 58)), t.p(c(ASFALTO, 7), (x - 50, y - 59), (x - 39, y - 68), (x + 39, y - 68), (x + 50, y - 59)), t.p(c(ASFALTO, 14), (x - 43, y - 61), (x - 37, y - 67), (x - 6, y - 67), (x - 12, y - 61))
        t.r(x - 6, y - 76, 13, 8, NERO), t.r(x - 5, y - 75, 11, 2, c(CROMO, 15)), t.r(x - 2, y - 74, 5, 6, c(CROMO, 9))
        t.r(x - 28, y - 53, 57, 20, NERO), t.r(x - 27, y - 52, 55, 18, c(ASFALTO, 9)), t.r(x - 27, y - 52, 55, 1, c(ASFALTO, 15)), t.r(x - 27, y - 35, 55, 1, c(ASFALTO, 5)), t.r(x - 24, y - 49, 49, 12, NERO)          # la bocca della presa
        for k in range(6):
            t.r(x - 20 + k * 8, y - 48, 1, 10, c(ASFALTO, 6))
        t.r(x - 24, y - 43, 49, 1, c(ASFALTO, 6))
    elif quale == 75:          # la Healey: tre SU HS4 in fila contro la testa, ognuno con il suo filtro tondo a fisarmonica. Accordarli è un mestiere, tenerli accordati una fede
        t.r(x - 14, y - 6, 26, 6, NERO), t.r(x - 13, y - 5, 24, 5, c(CROMO, 6)), t.r(x - 13, y - 5, 24, 1, c(CROMO, 12))
        for k, (dx, dy, w) in enumerate(((16, -16, -4), (8, -8, -2), (0, 0, 0))):          # dal fondo in avanti
            X, Y = x + 14 + dx, y - 11 + dy
            t.r(X - 16, Y - 9, 46, 20, NERO), t.tubo(X - 15, Y - 8, 44, 18, CROMO, tuple(max(1, q + w) for q in (13, 12, 11, 10, 9, 8, 7, 6)), True), t.r(X - 6, Y - 12, 5, 26, c(CROMO, 8 + w)), t.r(X - 6, Y - 12, 1, 26, c(CROMO, 14 + w))
            t.p(NERO, (X, Y - 8), (X, Y - 24), (X + 7, Y - 32), (X + 19, Y - 32), (X + 26, Y - 24), (X + 26, Y - 8)), t.p(c(CROMO, 10 + w), (X + 1, Y - 9), (X + 1, Y - 24), (X + 7, Y - 31), (X + 18, Y - 31), (X + 25, Y - 24), (X + 25, Y - 9)), t.p(c(CROMO, 15 + w), (X + 4, Y - 10), (X + 4, Y - 23), (X + 9, Y - 29), (X + 12, Y - 29), (X + 10, Y - 10)), t.p(c(CROMO, 6 + w), (X + 20, Y - 10), (X + 20, Y - 27), (X + 25, Y - 23), (X + 25, Y - 10))
            t.r(X, Y - 11, 26, 3, c(CROMO, 13 + w)), t.r(X + 8, Y - 43, 11, 12, NERO), t.r(X + 9, Y - 39, 9, 8, c(CROMO, 11 + w)), t.r(X + 9, Y - 39, 2, 8, c(CROMO, 15 + w)), t.r(X + 7, Y - 44, 13, 7, NERO), t.r(X + 8, Y - 43, 11, 4, c(ASFALTO, 8 + w)), t.r(X + 8, Y - 43, 11, 1, c(ASFALTO, 13 + w))
            t.r(X + 28, Y - 24, 26, 50, NERO), t.r(X + 29, Y - 23, 4, 48, c(CROMO, 9 + w)), t.r(X + 29, Y - 23, 1, 48, c(CROMO, 15 + w)), t.r(X + 49, Y - 23, 4, 48, c(CROMO, 11 + w)), t.r(X + 52, Y - 23, 1, 48, c(CROMO, 6 + w))
            for q in range(4):          # la rete a fisarmonica fra i due piatti
                t.r(X + 33 + q * 4, Y - 21, 2, 44, c(ASFALTO, 9 + w)), t.r(X + 35 + q * 4, Y - 21, 2, 44, c(ASFALTO, 5 + w))
        X, Y = x + 14, y - 11
        t.r(X + 4, Y + 10, 18, 17, NERO), t.tubo(X + 5, Y + 11, 16, 15, CROMO, (12, 11, 9, 8, 7, 5)), t.r(X + 3, Y + 10, 20, 3, c(CROMO, 14)), t.r(X + 11, Y + 26, 5, 4, c(PAGLIA, 11)), t.o(X + 51, Y + 1, 3, c(CROMO, 15)), t.o(X + 51, Y + 1, 1.5, c(CROMO, 5))
    elif quale == 76:          # il 273 nel cassone fra i sedili: due bocche Carter e un filtro nero basso con il becco lungo, perché sopra c'è subito il coperchio con il tappetino
        t.p(NERO, (x - 42, y + 1), (x + 42, y + 1), (x + 30, y - 8), (x - 30, y - 8)), t.p(c(LUCI, 3), (x - 40, y), (x + 40, y), (x + 29, y - 7), (x - 29, y - 7)), t.l(x - 29, y - 7, x + 29, y - 7, c(LUCI, 6), 2), rochester(t, x, y - 7), t.r(x + 18, y - 22, 9, 9, NERO), t.o(x + 22, y - 18, 3.5, c(CROMO, 11)), t.l(x + 22, y - 14, x + 26, y - 5, c(CROMO, 9), 1)
        t.p(NERO, (x - 44, y - 45), (x - 104, y - 42), (x - 110, y - 38), (x - 110, y - 29), (x - 44, y - 32)), t.p(c(ASFALTO, 6), (x - 44, y - 44), (x - 103, y - 41), (x - 109, y - 37), (x - 109, y - 30), (x - 44, y - 33)), t.p(c(ASFALTO, 12), (x - 44, y - 44), (x - 103, y - 41), (x - 106, y - 39), (x - 44, y - 41)), t.r(x - 110, y - 38, 4, 9, NERO), t.r(x - 109, y - 37, 2, 7, c(ASFALTO, 1))
        t.r(x - 50, y - 47, 100, 16, NERO), t.tubo(x - 49, y - 46, 98, 14, ASFALTO, (4, 6, 9, 13, 15, 11, 9, 8, 7, 5, 4)), t.r(x - 54, y - 50, 108, 5, NERO), t.r(x - 53, y - 49, 106, 3, c(ASFALTO, 8)), t.r(x - 53, y - 49, 106, 1, c(ASFALTO, 14)), t.r(x - 6, y - 56, 13, 7, NERO), t.r(x - 5, y - 55, 11, 2, c(CROMO, 14)), t.r(x - 2, y - 54, 5, 5, c(CROMO, 9))
        t.r(x - 15, y - 45, 31, 11, NERO), t.r(x - 14, y - 44, 29, 9, c(NEUTRO, 14)), t.testo("273", x + 0.5, y - 43, c(LUCI, 3), 0, True), t.o(x - 34, y - 38, 3, c(LUCI, 4)), t.o(x + 35, y - 38, 3, c(LUCI, 4))
    else:          # l'S.Co.T.: due rotori in una carcassa piccola tutta alette, due cinghie, due Stromberg sopra
        t.r(x - 44, y - 6, 88, 6, c(CROMO, 6)), t.r(x - 44, y - 6, 88, 1, c(CROMO, 13))
        t.p(NERO, (x - 48, y - 12), (x - 48, y - 38), (x - 40, y - 47), (x + 40, y - 47), (x + 48, y - 38), (x + 48, y - 12), (x + 40, y - 5), (x - 40, y - 5))
        for k in range(10):          # le alette, coricate: il volumetrico americano le ha in piedi
            y0, a = y - 45 + k * 4, (39, 43, 46, 47, 47, 47, 47, 46, 43, 39)[k]
            t.r(x - a, y0, 2 * a, 3, c(CROMO, (13, 12, 11, 10, 9, 9, 8, 7, 6, 5)[k])), t.r(x - a, y0, 2 * a, 1, c(CROMO, (15, 15, 14, 14, 13, 13, 12, 11, 10, 9)[k])), t.r(x - a + 1, y0 + 3, 2 * a - 2, 1, c(CROMO, 3))
        t.o(x, y - 30, 15.4, NERO), t.r(x - 15, y - 30, 31, 25, NERO), t.o(x, y - 30, 14.4, c(CROMO, 8)), t.p(c(CROMO, 8), (x - 14, y - 30), (x + 14, y - 30), (x + 14, y - 6), (x - 14, y - 6)), t.d.arc([x - 14, y - 44, x + 14, y - 16], 180, 330, fill=c(CROMO, 14), width=2)
        for s in (-1, 1):          # le due cinghie che scendono all'albero
            for d, tono in ((0, 9), (4, 6)):
                t.r(x + s * (9 - d) - 2, y - 30, 4, 30, NERO), t.r(x + s * (9 - d) - 1, y - 30, 3, 30, c(ASFALTO, tono)), t.r(x + s * (9 - d) - 1, y - 30, 1, 30, c(ASFALTO, tono + 4))
        t.o(x, y - 30, 12, NERO), t.o(x, y - 30, 11, c(ASFALTO, 7)), t.anello(x, y - 30, 11, c(ASFALTO, 11)), t.o(x, y - 30, 8.4, c(CROMO, 9)), t.anello(x, y - 30, 8.4, c(CROMO, 14)), t.o(x, y - 30, 3, c(CROMO, 5)), t.o(x, y - 30, 1.4, c(PAGLIA, 12))
        for a in (0.5, 2.6, 4.7):
            t.o(x + 5.6 * cos(a), y - 30 + 5.6 * sin(a), 1.4, NERO)
        for X in (x - 24, x + 24):
            stromberg(t, X, y - 45), t.o(X, y - 73, 14, NERO, 4), t.o(X, y - 73, 13, c(PAGLIA, 12), 3), t.o(X, y - 73, 11, c(PAGLIA, 5), 2), t.o(X - 5, y - 73, 4, NERO, 1.4), t.o(X + 5, y - 73, 4, NERO, 1.4)
        t.r(x - 9, y - 56, 19, 2, c(CROMO, 13)), t.r(x - 3, y - 64, 7, 6, NERO), t.r(x - 2, y - 63, 5, 4, c(PAGLIA, 11)), t.l(x - 9, y - 61, x - 3, y - 61, c(TERRA, 11), 2), t.l(x + 4, y - 61, x + 10, y - 61, c(TERRA, 11), 2)


def solex(t, x, y):
    """Il Solex da 28 dei quattro contrapposti: una bocca, la vaschetta di zama e la leva del gas."""
    t.r(x - 14, y - 5, 28, 5, NERO), t.r(x - 13, y - 4, 26, 4, c(CROMO, 6)), t.r(x - 13, y - 4, 26, 1, c(CROMO, 13)), t.r(x - 10, y - 28, 20, 24, NERO), t.tubo(x - 9, y - 27, 18, 22, CROMO, (13, 12, 10, 9, 8, 7, 6, 5)), t.r(x - 9, y - 17, 18, 1, c(CROMO, 4))
    t.r(x - 25, y - 25, 16, 18, NERO), t.r(x - 24, y - 24, 14, 16, c(CROMO, 9)), t.r(x - 24, y - 24, 14, 2, c(CROMO, 14)), t.r(x - 24, y - 13, 14, 1, c(CROMO, 5)), t.o(x - 17, y - 16, 2.5, c(PAGLIA, 11)), t.r(x + 9, y - 13, 9, 3, c(PAGLIA, 10)), t.r(x + 15, y - 13, 3, 12, c(PAGLIA, 8)), t.r(x - 30, y - 22, 6, 3, c(TERRA, 10))


def carter_w1(t, x, y):
    """Il Carter W-1 dei sei Chevrolet: una bocca sola e la vaschetta di fianco."""
    t.r(x - 13, y - 5, 26, 5, NERO), t.r(x - 12, y - 4, 24, 4, c(CROMO, 6)), t.r(x - 12, y - 4, 24, 1, c(CROMO, 13)), t.r(x - 9, y - 24, 18, 20, NERO), t.tubo(x - 8, y - 23, 16, 18, PAGLIA, (12, 11, 10, 9, 9, 8, 8, 7, 7)), t.r(x - 8, y - 14, 16, 1, c(PAGLIA, 4))
    t.r(x + 8, y - 19, 14, 13, NERO), t.r(x + 9, y - 18, 12, 11, c(PAGLIA, 8)), t.r(x + 9, y - 18, 12, 2, c(PAGLIA, 12)), t.r(x - 16, y - 11, 8, 3, c(CROMO, 11)), t.r(x - 16, y - 11, 2, 8, c(CROMO, 8)), t.r(x - 8, y - 28, 16, 5, NERO), t.r(x - 7, y - 27, 14, 3, c(CROMO, 9))


def teiera(t, x, y, q=1.0):
    """L'Holley degli anni Cinquanta, detto teiera: la vaschetta è una cupola che sporge in alto, con il vetrino della spia."""
    a = round(26 * q)
    t.r(x - 19 * q, y - 5, 38 * q, 5, c(CROMO, 6)), t.r(x - 19 * q, y - 5, 38 * q, 1, c(CROMO, 13)), t.r(x - 18 * q, y - 14, 36 * q, 10, NERO), t.tubo(x - 17 * q, y - 13, 34 * q, 8, PAGLIA, (6, 8, 10, 12, 10, 9, 7, 6))
    t.p(NERO, (x - 17 * q, y - 13), (x - 15 * q, y - a + 3), (x - 9 * q, y - a), (x + 9 * q, y - a), (x + 15 * q, y - a + 3), (x + 17 * q, y - 13)), t.p(c(PAGLIA, 8), (x - 16 * q, y - 13), (x - 14 * q, y - a + 4), (x - 8 * q, y - a + 1), (x + 8 * q, y - a + 1), (x + 14 * q, y - a + 4), (x + 16 * q, y - 13)), t.p(c(PAGLIA, 12), (x - 11 * q, y - 13), (x - 10 * q, y - a + 3), (x - 6 * q, y - a + 1), (x - 1 * q, y - a + 1), (x - 2 * q, y - 13))
    t.o(x + 7 * q, y - a / 2 - 5, 3, NERO), t.o(x + 7 * q, y - a / 2 - 5, 2, c(CIELO, 12)), t.r(x - 25 * q, y - 10, 8 * q, 3, c(CROMO, 11)), t.r(x - 25 * q, y - 10, 2, 9, c(CROMO, 8))


def quadricorpo_basso(t, x, y):
    """Un quadricorpo in 21 pixel, per quando lo spazio sotto il cofano è poco."""
    t.r(x - 20, y - 21, 40, 21, NERO), t.r(x - 19, y - 20, 38, 20, c(PAGLIA, 7)), t.r(x - 19, y - 20, 38, 2, c(PAGLIA, 12)), t.r(x + 16, y - 20, 3, 20, c(PAGLIA, 10)), t.r(x - 15, y - 15, 12, 11, c(PAGLIA, 9)), t.r(x + 1, y - 15, 12, 11, c(PAGLIA, 9)), t.r(x - 15, y - 15, 12, 1, c(PAGLIA, 13)), t.r(x + 1, y - 15, 12, 1, c(PAGLIA, 13)), t.r(x - 19, y - 3, 38, 3, c(CROMO, 7)), t.r(x - 24, y - 10, 6, 3, c(CROMO, 11))


PRESE = 77          # quante sono: le prime quattro vanno bene a tutti, le altre stanno in `presa_di_marca`


def presa_aria(quale):
    t = Tavola(403, 170)          # larga abbastanza per i collettori che scavalcano i coperchi, e sotto per quelli che scendono alle teste: il vuoto attorno lo toglie `stringi`
    x, y = 201, 119               # dispari: con un centro pari i mezzi pixel si arrotondano dall'altra parte
    def corpo(X, w=44, h=26):
        t.r(X - w / 2, y - h, w, h, c(PAGLIA, 7)), t.r(X - w / 2, y - h, w, 2, c(PAGLIA, 12)), t.r(X - w / 2 + 5, y - h + 6, w / 2 - 8, h - 9, c(PAGLIA, 9)), t.r(X + 3, y - h + 6, w / 2 - 8, h - 9, c(PAGLIA, 9)), t.r(X + w / 2 - 3, y - h, 3, h, c(PAGLIA, 10)), t.r(X - w / 2 - 6, y - 12, 7, 3, c(CROMO, 11)), t.r(X - 7, y - h - 4, 14, 4, c(CROMO, 7))
    if quale > 3:
        presa_di_marca(t, x, y, quale, corpo)
    elif quale == 0:          # un carburatore e il filtro a padella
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
    a = t.arr()
    if quale < 47:          # quelle appoggiate sulla flangia finiscono lì: solo i collettori dei contrapposti scendono più giù
        a[120:] = 0
    return contorno(np.pad(a, 1)), x + 1, y + 2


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
    t = Sezione(8, 8, radians(m.get("gradi", m.get("bancata", 45))))
    if m.get("boxer"):
        x, y = sezione(m).b(s, m["D"] + 46, -m["B"] / 2 - 26)
        return x, y - m["su"]
    if in_linea(m) and m["laterali"]:
        x, y = t.b(-1, m["D"] - 72, m["B"] / 2 + 84)
        return x + 44, y + 22
    if in_linea(m):
        x, y = t.b(-1, m["D"] + (37 if m.get("bialbero") else 21), m["B"] / 2 + 36)
        return x + 62, y + 16
    if m.get("inclinato"):
        return t.b(s, *sulla_testa(m, 38, -m["B"] / 2 - 26))
    return t.b(s, m["D"] + 46, -m["B"] / 2 - 26) if not m["laterali"] else t.b(s, m["D"] - 60, -m["B"] / 2 - 28)


def un_motore(nome):
    global CY, QA
    m = MOTORI[nome]
    sale = m.get("sale", 0)          # chi è più alto della tavola si disegna più in basso su una tavola più alta: le ancore restano quelle di tutti
    prima, CY, QA = (CY, QA), CY + sale, QA + sale
    try:
        base, camma = fermo(m)
        giro = [moto(m, i, camma) for i in range(GIRI)]
    finally:
        CY, QA = prima
    su = m.get("su", 0)          # i contrapposti sono bassi: si disegnano più in alto, e sotto resta il posto per lo scarico
    assert not base[:su].any(), nome
    return nome, base[su:], [(a, ax, ay + su + sale) for a, ax, ay in giro]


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
    quali = sys.argv[3:] or list(MOTORI)
    dove.mkdir(parents=True, exist_ok=True)
    pezzi = []
    for f in ICONE + MARCHE:
        t = Tavola(48, 48)
        i = Tavola(46, 46)
        f(i)
        t.posa(senza_orfani(i.arr()) if f in MARCHE else i.arr(), 2, 2)
        pezzi.append((f"icona_{f.__name__}", *stringi(contorno(t.arr()), 24, 24)))
    for n, f in (("ponte_testa", ponte_testa), ("pistone", pistone), ("logo", logo)):
        pezzi.append((n, *f()))
    for k in range(PRESE):
        pezzi.append((f"presa_{k}", *stringi(*presa_aria(k))))
    for k in range(3):
        pezzi += [(f"scarico_{k}_{'d' if s > 0 else 's'}", *stringi(*scarichi(k, s))) for s in (-1, 1)]
    scrivi(dove, "cose", pezzi)
    with ProcessPoolExecutor(3) as ex:
        for nome, base, giro in ex.map(un_motore, quali):
            m = MOTORI[nome]
            a, ax, ay = stringi(base, 0, m.get("sale", 0))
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
                t.posa(base, 0, 40 - m.get("sale", 0)), t.posa(giro[4 + 9 * k][0], -giro[4 + 9 * k][1], -giro[4 + 9 * k][2] + 40)
                xf, yf = flangia_aria(m)
                q, ax, ay = cose[{"chevrolet_327": "presa_3", "mopar_426": "presa_12", "mopar_350": "presa_12", "pontiac_389": "presa_15", "chevrolet_348": "presa_16", "chevrolet_216": "presa_17", "ford_170": "presa_18", "vw_1200": "presa_47", "porsche_616": "presa_48", "bmc_1275": "presa_49", "oldsmobile_215": "presa_50", "willys_134": "presa_55", "cadillac_390": "presa_56", "jaguar_xk": "presa_57", "corvair_164": "presa_58", "oldsmobile_400": "presa_51", "ford_289": "presa_52", "oldsmobile_303": "presa_20", "chevrolet_396": "presa_0", "ford_428": "presa_19", "ford_312": "presa_23", "mercury_256": "presa_21", "dodge_270": "presa_31", "oldsmobile_400": "presa_29", "pontiac_268": "presa_33", "mercury_383": "presa_35", "hudson_308": "presa_72", "austin_1500": "presa_68", "packard_352": "presa_74", "austin_2912": "presa_75", "mopar_273": "presa_76", "mopar_318": "presa_40", "gmc_270": "presa_37", "slant_225": "presa_46"}.get(nome, f"presa_{k}")]
                t.posa(q, round(xf - ax), round(yf - ay) + 40)
                Image.fromarray(PAL[t.arr()]).save(dove / f"vista_{nome}.png")
    if prova:
        icone, prese = [q for q in pezzi if q[0].startswith("icona_")], [q for q in pezzi if q[0].startswith("presa_")]
        t = Tavola(10 * 52, -(-len(icone) // 10) * 52, c(SISTEMA, 14))
        for i, (n, a, ax, ay) in enumerate(icone):
            t.posa(a, i % 10 * 52 + 26 - ax, i // 10 * 52 + 26 - ay)
        Image.fromarray(PAL[t.arr()]).resize((t.w * 3, t.h * 3), 0).save(dove / "icone.png")
        t = Tavola(3 * 330, -(-len(prese) // 3) * 124, c(SISTEMA, 14))
        for i, (n, a, ax, ay) in enumerate(prese):
            x, y = i % 3 * 330 + 165, i // 3 * 124 + 116
            t.r(x - 36, y, 72, 5, c(CROMO, 5)), t.r(x - 36, y, 72, 1, c(CROMO, 9)), t.posa(a, x - ax, y - ay), t.testo(n[6:], i % 3 * 330 + 4, i // 3 * 124 + 4, c(CROMO, 10), 0)
        Image.fromarray(PAL[t.arr()]).resize((t.w * 2, t.h * 2), 0).save(dove / "prese.png")


if __name__ == "__main__":
    main()
