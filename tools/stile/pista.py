#!/usr/bin/env python3
"""Sprite e fondale della Pacific Dragstrip: tribune con il pubblico, torre dei cronometristi, tralicci, albero di partenza, arrivo.

  python3 tools/stile/pista.py                     rifà data/sprite/pista.png/.fgl e data/sprite/pista_cielo.png
  python3 tools/stile/pista.py --prova file.png    una tavola con tutto, per guardare la mano

Stessa mano di paesaggio.py: ogni oggetto si disegna daccapo a ogni misura, luce del tramonto da destra, ombre viola e blu. Le marche sono inventate.
"""
import sys
from math import pi, sin

import numpy as np

import paesaggio as P
from paesaggio import ALTO, ASFALTO, CIELO, CIPRESSO, CROMO, LARGO, LUCI, MARE, MISURE, NEUTRO, NUVOLE, PAGLIA, SISTEMA, SOLE, TERRA, USCITA, VERDE, VETRO, Foglio, c

PELLE = ((c(LUCI, 11), c(LUCI, 13), c(LUCI, 10)), (c(LUCI, 12), c(LUCI, 14), c(LUCI, 10)), (c(LUCI, 10), c(LUCI, 12), c(LUCI, 6)), (c(LUCI, 6), c(LUCI, 7), c(TERRA, 3)))      # base, luce, ombra
CAPELLI = ((TERRA, 1), (ASFALTO, 1), (PAGLIA, 7), (TERRA, 4), (PAGLIA, 9), (NEUTRO, 8), (ASFALTO, 3))
MAGLIE = ((LUCI, 3), (MARE, 8), (NEUTRO, 13), (PAGLIA, 10), (CIPRESSO, 7), (CIELO, 7), (TERRA, 8), (ASFALTO, 7), (NEUTRO, 11), (MARE, 5), (NUVOLE, 9), (VERDE, 8), (CIELO, 10), (SISTEMA, 12))


def persona(f, x, y, seme, k=1.0, su=False, intera=False, maglia=None, berretto=None):
    """Mezzo busto seduto, o figura intera. x al centro, y ai piedi della parte che si vede; k: quanto è rimpicciolita dalla distanza."""
    r = np.random.default_rng(seme)
    base, luce, buio = PELLE[r.integers(len(PELLE))]
    mr, mt = maglia or MAGLIE[r.integers(len(MAGLIE))]
    hr, ht = CAPELLI[r.integers(len(CAPELLI))]
    donna = r.random() < 0.4 and berretto is None
    fine = f.m * k > 20
    h = 0.0
    if intera:       # gambe
        pr, pt = ((ASFALTO, 5), (MARE, 4), (TERRA, 3), (ASFALTO, 2), (NEUTRO, 7))[r.integers(5)]
        for l in (-1, 1):
            f.rett(x + (0.02 if l > 0 else -0.17) * k, y, x + (0.17 if l > 0 else -0.02) * k, y + 0.84 * k, c(pr, pt + (1 if l > 0 else -1)))
            f.rett(x + (0.02 if l > 0 else -0.20) * k, y, x + (0.20 if l > 0 else -0.02) * k, y + 0.07 * k, c(ASFALTO, 1))
        h = 0.80
    spalla, vita, alto = (0.19 if donna else 0.23), (0.14 if donna else 0.17), 0.52
    yb = y + h * k
    f.poli([(x - vita * k, yb), (x - spalla * k, yb + (alto - 0.10) * k), (x - 0.10 * k, yb + alto * k), (x + 0.10 * k, yb + alto * k), (x + spalla * k, yb + (alto - 0.10) * k), (x + vita * k, yb)], c(mr, mt))
    f.poli([(x + 0.05 * k, yb), (x + 0.09 * k, yb + (alto - 0.02) * k), (x + spalla * k, yb + (alto - 0.10) * k), (x + vita * k, yb)], c(mr, mt + 2))
    f.poli([(x - vita * k, yb), (x - spalla * k, yb + (alto - 0.10) * k), (x - 0.13 * k, yb + (alto - 0.06) * k), (x - 0.09 * k, yb)], c(mr, mt - 2))
    if fine and r.random() < 0.3:          # righe, cravatta o bottoni
        for i in range(3):
            f.rett(x - 0.15 * k, yb + (0.08 + i * 0.13) * k, x + 0.15 * k, yb + (0.12 + i * 0.13) * k, c(NEUTRO, 12 if mr != NEUTRO else 6))
    # braccia: in alto se esulta, altrimenti lungo il corpo
    for l in (-1, 1):
        s = max(1, 0.085 * k * f.m)
        t = mt + (1 if l > 0 else -3)
        if su and r.random() < 0.75:
            gx, gy = x + l * (0.26 + 0.12 * r.random()) * k, yb + (0.72 + 0.10 * r.random()) * k
            f.linea(x + l * 0.19 * k, yb + 0.42 * k, gx, gy, c(mr, t), s), f.linea(gx, gy, gx - l * 0.04 * k, gy + 0.22 * k, base, s), f.tondo(gx - l * 0.05 * k, gy + 0.25 * k, 0.045 * k, luce)
        else:
            f.linea(x + l * 0.20 * k, yb + 0.40 * k, x + l * 0.22 * k, yb + 0.12 * k, c(mr, t), s), f.linea(x + l * 0.22 * k, yb + 0.14 * k, x + l * 0.17 * k, yb + 0.02 * k, base if l > 0 else buio, s)
    # testa
    yh = yb + (alto + 0.13) * k
    f.rett(x - 0.05 * k, yb + (alto - 0.03) * k, x + 0.05 * k, yh, buio)
    if donna:
        f.tondo(x - 0.01 * k, yh - 0.02 * k, 0.155 * k, c(hr, ht), 0.185 * k)
    f.tondo(x, yh, 0.105 * k, base, 0.135 * k)
    if fine:
        f.poli([(x + 0.03 * k, yh - 0.11 * k), (x + 0.03 * k, yh + 0.07 * k), (x + 0.10 * k, yh + 0.05 * k), (x + 0.08 * k, yh - 0.07 * k)], luce)
        occhio = c(ASFALTO, 1)
        if r.random() < 0.25:
            f.rett(x - 0.09 * k, yh - 0.005 * k, x + 0.10 * k, yh + 0.045 * k, occhio)                         # occhiali da sole
        else:
            f.rett(x - 0.055 * k, yh, x - 0.02 * k, yh + 0.035 * k, occhio), f.rett(x + 0.03 * k, yh, x + 0.065 * k, yh + 0.035 * k, occhio)
        f.rett(x - 0.03 * k, yh - 0.075 * k, x + 0.045 * k, yh - 0.05 * k, c(LUCI, 1) if not su else c(SISTEMA, 1))
    # capelli o cappello
    if berretto is not None or r.random() < 0.18:
        br, bt = berretto or ((LUCI, 3), (NEUTRO, 13), (PAGLIA, 10), (MARE, 6))[r.integers(4)]
        f.poli([(x - 0.115 * k, yh + 0.045 * k), (x - 0.10 * k, yh + 0.13 * k), (x, yh + 0.17 * k), (x + 0.10 * k, yh + 0.13 * k), (x + 0.115 * k, yh + 0.045 * k)], c(br, bt))
        f.rett(x - 0.02 * k, yh + 0.045 * k, x + 0.17 * k, yh + 0.075 * k, c(br, bt - 3))
    else:
        f.poli([(x - 0.115 * k, yh - 0.02 * k), (x - 0.12 * k, yh + 0.09 * k), (x - 0.06 * k, yh + 0.16 * k), (x + 0.06 * k, yh + 0.16 * k), (x + 0.115 * k, yh + 0.08 * k), (x + 0.105 * k, yh + 0.03 * k), (x + 0.04 * k, yh + 0.075 * k), (x - 0.07 * k, yh + 0.06 * k)], c(hr, ht))
        if fine:
            f.linea(x + 0.02 * k, yh + 0.145 * k, x + 0.10 * k, yh + 0.10 * k, c(hr, ht + 3), 1)


def bandierina(f, x, y, fase, rampa, tono, alta=1.9):
    f.linea(x, y, x, y + alta, c(CROMO, 9), max(1, 0.05 * f.m))
    n = max(3, int(1.1 * f.m))
    for i in range(n):
        q = i / n
        yy = y + alta - 0.02 + 0.07 * sin(q * 6 + fase)
        f.rett(x + q * 1.1, yy - 0.58, x + (q + 1.4 / n) * 1.1, yy, c(rampa, tono + (1 if sin(q * 6 + fase + 0.8) > 0 else -2)), 1)


FILE, ALZATA, PIEDE = 7, 0.42, 1.05          # la tribuna: file di panche, quanto sale ognuna, da dove comincia


def tribuna(m, seme, posa, striscione):
    """Di fronte, dodici metri: panche di legno su tubi, il pubblico seduto e uno striscione sul davanti."""
    f = Foglio(12.6, 7.6, m)
    r = np.random.default_rng(seme)
    cima = PIEDE + FILE * ALZATA
    f.rett(-6, 0, 6, cima, c(ASFALTO, 2))
    for x in np.arange(-6, 6.01, 1.5):       # i tubi dell'impalcatura
        f.linea(x, 0, x, PIEDE, c(CROMO, 5), max(1, 0.06 * m)), f.linea(x + 0.05, 0, x + 0.05, PIEDE, c(CROMO, 9), 1)
        if x < 5.9:
            f.linea(x, 0, x + 1.5, PIEDE, c(CROMO, 4), 1), f.linea(x, PIEDE, x + 1.5, 0, c(CROMO, 4), 1)
    for i in reversed(range(FILE)):
        y = PIEDE + i * ALZATA
        f.rett(-6, y - 0.02, 6, y + 0.12, c(TERRA, 4)), f.rett(-6, y + 0.07, 6, y + 0.12, c(PAGLIA, 8)), f.rett(-6, y - 0.10, 6, y - 0.02, c(TERRA, 1))
        x = -5.75 + 0.25 * (i % 2)
        while x < 5.8:
            s = int(r.integers(1 << 30))
            if r.random() < 0.93 and not (abs(x + 0.1) < 0.45):          # la scaletta al centro resta libera
                persona(f, x, y + 0.10, s, su=posa and (s % 5 < 3))
            x += 0.50 + 0.05 * r.random()
    for i in range(FILE):                    # la scaletta
        y = PIEDE + i * ALZATA
        f.rett(-0.40, y - 0.02, 0.24, y + 0.13, c(NEUTRO, 8)), f.rett(-0.40, y + 0.09, 0.24, y + 0.13, c(NEUTRO, 12))
    # parapetto e striscione
    f.rett(-6, 0.92, 6, 0.99, c(CROMO, 6)), f.rett(-6, 0.97, 6, 0.99, c(CROMO, 13))
    testo, (fr, ft), col = striscione
    f.rett(-5.6, 0.16, 5.6, 0.90, c(fr, ft)), f.rett(-5.6, 0.16, 5.6, 0.22, c(fr, ft - 2)), f.rett(-5.6, 0.84, 5.6, 0.90, c(fr, ft + 2))
    f.scritta(testo, 0, 0.30, 0.44, col)
    for i, x in enumerate((-5.8, -3.0, 2.2, 5.0)):
        bandierina(f, x, cima + 0.1, i * 1.7 + posa * 2.2, *((LUCI, 3), (PAGLIA, 11), (CIPRESSO, 7), (NEUTRO, 13))[i])
    return f


def scorcio(m, seme, posa):
    """La stessa tribuna vista dalla pista, d'infilata, a sinistra: il fianco dell'impalcatura e il pubblico che fugge verso l'arrivo. Niente scritte: a destra si specchia."""
    f = Foglio(17.0, 7.8, m)
    r = np.random.default_rng(seme)
    z0, occhio, fuori, passo, lungo = 26.0, 2.0, 9.6, 0.72, 12.0
    def q(dd, h, l):       # dd: metri dal parapetto verso fuori; l: metri verso l'arrivo
        k = z0 / (z0 + l)
        return 6.0 + fuori - (fuori + dd) * k - 6.0, occhio + (h - occhio) * k, k
    def quadro(a, b, d, e, col):
        f.poli([q(*a)[:2], q(*b)[:2], q(*d)[:2], q(*e)[:2]], col)
    cima = PIEDE + FILE * ALZATA
    quadro((0, 0, 0), (0, PIEDE, 0), (0, PIEDE, lungo), (0, 0, lungo), c(ASFALTO, 1))
    # il telo a bande sul davanti
    for i in range(12):
        a, b = i, i + 1
        quadro((0, 0.12, a), (0, 0.95, a), (0, 0.95, b), (0, 0.12, b), c(*((LUCI, 3), (NEUTRO, 13))[i % 2]))
    for i in reversed(range(FILE)):          # dalla fila più alta, che sta dietro; in ogni fila dal fondo
        y, d = PIEDE + i * ALZATA, i * passo
        quadro((d, y - 0.05, 0), (d, y + 0.12, 0), (d, y + 0.12, lungo), (d, y - 0.05, lungo), c(TERRA, 4))
        quadro((d, y + 0.08, 0), (d, y + 0.13, 0), (d, y + 0.13, lungo), (d, y + 0.08, lungo), c(PAGLIA, 9))
        for l in np.arange(lungo - 0.3, 0.2, -0.52):
            s = int(r.integers(1 << 30))
            if r.random() < 0.93:
                x, yy, k = q(d + 0.25, y + 0.1, l)
                persona(f, x, yy, s, k, su=posa and (s % 5 < 3))
    # il fianco: tubi e gradoni
    for i in range(FILE):
        y, d = PIEDE + i * ALZATA, i * passo
        f.linea(*q(d, 0, 0)[:2], *q(d, y, 0)[:2], c(CROMO, 6), max(1, 0.07 * m)), f.linea(q(d, 0, 0)[0] + 0.05, 0, q(d, 0, 0)[0] + 0.05, y, c(CROMO, 11), 1)
        if i:
            f.linea(*q(d, 0, 0)[:2], *q(d - passo, y - ALZATA, 0)[:2], c(CROMO, 4), 1)
        f.rett(q(d + passo, 0, 0)[0], y, q(d, 0, 0)[0], y + 0.12, c(PAGLIA, 9))
    a, b = q(0, 0, 0), q((FILE - 1) * passo, 0, 0)
    f.linea(b[0], 0.5, a[0], 0.5, c(CROMO, 5), max(1, 0.06 * m))
    f.linea(*q(0, 1.95, 0)[:2], *q((FILE - 1) * passo, cima + 0.95, 0)[:2], c(CROMO, 10), max(1, 0.06 * m))
    for i, l in enumerate((11.0, 6.0, 0.5)):
        x, y, k = q((FILE - 1) * passo + 0.3, cima + 0.2, l)
        bandierina(f, x, y, i * 1.9 + posa * 2.2, *((PAGLIA, 11), (CIPRESSO, 7), (LUCI, 3))[i], 1.9 * k)
    return f


def torre(m, _=0):
    """La torre dei cronometristi: tre piani di legno bianco e rosso, la cabina di vetro accesa e gli altoparlanti a tromba."""
    f = Foglio(8.4, 12.4, m)
    for x in (-2.6, 0, 2.4):
        f.rett(x - 0.11, 0, x + 0.11, 5.4, c(ASFALTO, 3)), f.rett(x + 0.04, 0, x + 0.11, 5.4, c(CROMO, 10))
    for a, b in ((-2.6, 0), (0, 2.4)):
        for y in (0.2, 2.8):
            f.linea(a, y, b, y + 2.4, c(CROMO, 5), max(1, 0.07 * m)), f.linea(a, y + 2.4, b, y, c(CROMO, 4), max(1, 0.07 * m))
    f.rett(-2.9, 2.5, 2.7, 2.75, c(TERRA, 3)), f.rett(-2.9, 2.68, 2.7, 2.75, c(PAGLIA, 9))
    for i in range(14):                      # la scala a zigzag
        f.rett(2.5 + (i % 7) * 0.17, 0.1 + i * 0.19, 3.1 + (i % 7) * 0.17, 0.16 + i * 0.19, c(CROMO, 9))
    # la cabina
    f.rett(-3.2, 5.2, 3.0, 5.5, c(TERRA, 2)), f.rett(-3.2, 5.42, 3.0, 5.5, c(PAGLIA, 10))
    f.rett(-3.0, 5.5, 2.8, 8.4, c(NEUTRO, 11)), f.rett(-3.0, 5.5, -1.6, 8.4, c(NEUTRO, 8)), f.rett(2.55, 5.5, 2.8, 8.4, c(NEUTRO, 13))
    f.rett(-3.0, 5.5, 2.8, 6.25, c(LUCI, 3)), f.rett(-3.0, 5.5, -1.6, 6.25, c(LUCI, 2)), f.rett(-3.0, 6.18, 2.8, 6.25, c(LUCI, 5))
    f.scritta("PACIFIC", 0.2, 5.66, 0.44, c(NEUTRO, 14))
    f.rett(-2.7, 6.45, 2.5, 7.9, c(SISTEMA, 6))
    for i, x in enumerate((-2.6, -1.3, 0.0, 1.3)):
        f.rett(x, 6.55, x + 1.12, 7.8, c(PAGLIA, 11 if i else 9)), f.rett(x, 6.55, x + 1.12, 6.8, c(PAGLIA, 8)), f.linea(x + 0.2, 6.9, x + 0.7, 7.7, c(PAGLIA, 14), max(1, 0.05 * m))
    persona(f, -0.6, 6.55, 3, 0.95), persona(f, 0.75, 6.55, 8, 0.95), persona(f, 1.85, 6.55, 21, 0.95, berretto=(NEUTRO, 13))
    f.rett(-3.5, 8.4, 3.3, 8.75, c(TERRA, 2)), f.rett(-3.5, 8.62, 3.3, 8.75, c(LUCI, 3)), f.rett(-3.5, 8.70, 3.3, 8.75, c(PAGLIA, 12))
    # l'orologio e la scritta sul tetto
    f.rett(-3.3, 8.95, 3.1, 10.15, c(SISTEMA, 6)), f.rett(-3.2, 9.03, 3.0, 10.07, c(CIPRESSO, 3)), f.scritta("DRAGSTRIP", -0.1, 9.24, 0.62, c(SISTEMA, 12))
    for x in (-2.8, 2.6):
        f.rett(x - 0.05, 8.75, x + 0.05, 8.95, c(CROMO, 8))
    for l, x in ((-1, -3.5), (1, 3.3)):      # gli altoparlanti
        f.poli([(x, 8.0), (x + l * 0.55, 8.35), (x + l * 0.55, 7.55), (x, 7.85)], c(CROMO, 8 if l < 0 else 11)), f.poli([(x + l * 0.55, 8.35), (x + l * 0.68, 8.30), (x + l * 0.68, 7.60), (x + l * 0.55, 7.55)], c(ASFALTO, 2))
    bandierina(f, -0.1, 10.1, 0.4, LUCI, 3, 2.0)
    return f


def traliccio(m, _=0):
    """Una torre faro di sedici metri: quattro file di lampade accese."""
    f = Foglio(5.0, 17.2, m)
    for i in range(12):
        y0, y1 = i * 1.13, (i + 1) * 1.13
        a, b = 0.62 - i * 0.030, 0.62 - (i + 1) * 0.030
        f.linea(-a, y0, b, y1, c(CROMO, 3), max(1, 0.05 * m)), f.linea(a, y0, -b, y1, c(CROMO, 4), max(1, 0.05 * m)), f.linea(-b, y1, b, y1, c(CROMO, 5), max(1, 0.05 * m))
    f.linea(-0.62, 0, -0.26, 13.6, c(ASFALTO, 3), max(1, 0.12 * m)), f.linea(0.62, 0, 0.26, 13.6, c(CROMO, 9), max(1, 0.12 * m))
    f.rett(-2.2, 13.3, 2.2, 16.3, c(ASFALTO, 1))
    for y in range(4):
        f.rett(-2.2, 13.32 + y * 0.75, 2.2, 13.40 + y * 0.75, c(CROMO, 7))
        for x in range(6):
            X, Y = -1.85 + x * 0.74, 13.74 + y * 0.74
            f.tondo(X, Y, 0.33, c(LUCI, 11)), f.tondo(X, Y, 0.26, c(LUCI, 14)), f.tondo(X + 0.02, Y + 0.02, 0.16, c(LUCI, 15))
    f.rett(-2.2, 16.26, 2.2, 16.34, c(CROMO, 11))
    return f


# L'albero di Natale: dove stanno le lampade lo dicono anche i conti in engine/grafica/src/pista.cpp. Da fondo a cima: rossa, verde, cinque gialle, due coppie bianche
LAMPADE = (0.62, 0.90, 1.18, 1.46, 1.74, 2.02, 2.30, 2.56, 2.76)


def albero(m, _=0):
    f = Foglio(1.6, 3.3, m)
    f.rett(-0.42, 0, 0.42, 0.10, c(ASFALTO, 4)), f.rett(-0.42, 0.07, 0.42, 0.10, c(NEUTRO, 10)), f.rett(-0.07, 0, 0.07, 0.5, c(CROMO, 6)), f.rett(0.02, 0, 0.07, 0.5, c(CROMO, 12))
    f.rett(-0.44, 0.44, 0.44, 2.92, c(SISTEMA, 6)), f.rett(-0.40, 0.48, 0.40, 2.88, c(ASFALTO, 3)), f.rett(0.36, 0.48, 0.40, 2.88, c(PAGLIA, 10)), f.rett(-0.40, 2.85, 0.40, 2.88, c(PAGLIA, 11))
    f.rett(-0.02, 0.5, 0.02, 2.86, c(SISTEMA, 6))
    for i, y in enumerate(LAMPADE):
        for l in (-1, 1):
            if i > 6:
                for d in (-0.07, 0.07):
                    f.tondo(l * 0.21 + d, y, 0.055, c(ASFALTO, 1)), f.tondo(l * 0.21 + d, y, 0.042, c(ASFALTO, 7))
            else:
                f.tondo(l * 0.21, y, 0.125, c(ASFALTO, 1)), f.tondo(l * 0.21, y, 0.100, c(*((LUCI, 0), (CIPRESSO, 2))[i]) if i < 2 else c(TERRA, 3))
    f.rett(-0.40, 2.92, 0.40, 3.14, c(LUCI, 3)), f.rett(-0.40, 3.10, 0.40, 3.14, c(LUCI, 5))
    f.scritta("OCTANE", 0, 2.955, 0.14, c(NEUTRO, 14))
    return f


def albero_fianco(m, _=0):
    f = Foglio(1.0, 3.3, m)
    f.rett(-0.30, 0, 0.30, 0.10, c(ASFALTO, 4)), f.rett(-0.30, 0.07, 0.30, 0.10, c(NEUTRO, 10)), f.rett(-0.05, 0, 0.05, 0.5, c(CROMO, 9))
    f.rett(-0.12, 0.44, 0.12, 2.92, c(SISTEMA, 6)), f.rett(-0.09, 0.48, 0.09, 2.88, c(ASFALTO, 3)), f.rett(0.05, 0.48, 0.09, 2.88, c(PAGLIA, 9)), f.rett(-0.10, 2.92, 0.10, 3.14, c(LUCI, 3))
    for y in LAMPADE[:7]:
        f.rett(-0.24, y - 0.02, -0.12, y + 0.10, c(ASFALTO, 1))
    return f


def arrivo(m, _=0):
    """Il portale dell'arrivo, con lo striscione a scacchi sopra le due corsie."""
    f = Foglio(17.4, 8.4, m)
    for l in (-1, 1):
        for d in (0, 0.5):
            f.linea(l * (7.9 + d), 0, l * (7.9 + d * 0.6), 7.4, c(CROMO, 5 if d else 8), max(1, 0.11 * m))
        for i in range(9):
            f.linea(l * 7.9, i * 0.8, l * 8.35, i * 0.8 + 0.8, c(CROMO, 4), 1)
    f.rett(-8.0, 5.2, 8.0, 7.3, c(SISTEMA, 6)), f.rett(-7.9, 5.3, 7.9, 7.2, c(NEUTRO, 13))
    lato = 0.317
    for i in range(50):
        for j in range(6):
            if (i + j) % 2 and not 7 < i < 42:
                f.rett(-7.9 + i * lato, 5.3 + j * lato, -7.9 + (i + 1) * lato, 5.3 + (j + 1) * lato, c(SISTEMA, 6))
    f.rett(-5.6, 5.3, 5.4, 7.2, c(LUCI, 3)), f.rett(-5.6, 7.12, 5.4, 7.2, c(LUCI, 5)), f.rett(-5.6, 5.3, 5.4, 5.42, c(LUCI, 2))
    f.scritta("FINISH", -0.1, 5.68, 1.14, c(NEUTRO, 14))
    for x in np.arange(-7.6, 7.7, 0.8):
        f.tondo(x, 7.45, 0.11, c(LUCI, 13)), f.tondo(x, 7.45, 0.07, c(LUCI, 15))
    return f


def arrivo_palo(m, _=0):
    f = Foglio(1.6, 8.4, m)
    f.linea(-0.25, 0, -0.18, 7.4, c(CROMO, 5), max(1, 0.11 * m)), f.linea(0.25, 0, 0.18, 7.4, c(CROMO, 10), max(1, 0.11 * m))
    for i in range(9):
        f.linea(-0.24, i * 0.8, 0.24, i * 0.8 + 0.8, c(CROMO, 5), 1)
    for j in range(7):
        for i in (0, 1):
            f.rett(-0.3 + i * 0.3, 5.2 + j * 0.3, i * 0.3, 5.5 + j * 0.3, c(NEUTRO, 13) if (i + j) % 2 else c(SISTEMA, 6))
    f.tondo(0, 7.5, 0.13, c(LUCI, 15))
    return f


def cartello(m, testo):
    f = Foglio(2.3, 2.4, m)
    f.rett(-0.05, 0, 0.05, 1.2, c(ASFALTO, 3)), f.rett(0.01, 0, 0.05, 1.2, c(CROMO, 10))
    f.rett(-1.02, 1.1, 1.02, 1.9, c(SISTEMA, 6)), f.rett(-0.96, 1.16, 0.96, 1.84, c(NEUTRO, 13)), f.rett(-0.96, 1.16, 0.96, 1.28, c(LUCI, 3))
    f.scritta(testo, 0, 1.38, 0.34, c(SISTEMA, 6))
    return f


def pubblicita(m, testo, fondo, col, fregio):
    """Un tabellone basso, quattro metri per ottantacinque centimetri, appoggiato al parapetto."""
    f = Foglio(4.4, 1.2, m)
    f.rett(-2, 0, 2, 0.86, c(SISTEMA, 6)), f.rett(-1.96, 0.04, 1.96, 0.82, c(*fondo)), f.rett(-1.96, 0.04, 1.96, 0.10, c(fondo[0], fondo[1] - 2)), f.rett(-1.96, 0.77, 1.96, 0.82, c(fondo[0], fondo[1] + 2))
    if fregio == "righe":
        for i in range(3):
            f.rett(-1.96, 0.16 + i * 0.09, -1.5, 0.21 + i * 0.09, c(*col)), f.rett(1.5, 0.16 + i * 0.09, 1.96, 0.21 + i * 0.09, c(*col))
    elif fregio == "scacchi":
        for i in range(4):
            for j in range(6):
                if (i + j) % 2:
                    for x in (-1.96, 1.48):
                        f.rett(x + i * 0.12, 0.04 + j * 0.13, x + (i + 1) * 0.12, 0.04 + (j + 1) * 0.13, c(*col))
    elif fregio == "stella":
        for x in (-1.68, 1.68):
            f.poli([(x + 0.24 * (1 if i % 2 == 0 else 0.42) * sin(i * pi / 5), 0.43 + 0.24 * (1 if i % 2 == 0 else 0.42) * sin(i * pi / 5 + pi / 2)) for i in range(10)], c(*col))
    f.scritta(testo, 0, 0.26, 0.40, c(*col))
    return f


def gente(m, seme):
    """Quattro metri di curiosi in piedi dietro il parapetto."""
    f = Foglio(4.4, 2.4, m)
    r = np.random.default_rng(seme)
    for x in np.arange(-1.7, 1.8, 0.5):
        if r.random() < 0.8:
            persona(f, x + 0.12 * r.random(), 0, int(r.integers(1 << 30)), 0.95 + 0.1 * r.random(), intera=True, su=r.random() < 0.15)
    return f


def mossiere(m, su):
    """Chi dà il via: camicia bianca, berretto rosso, e il braccio che indica l'albero."""
    f = Foglio(1.8, 2.6, m)
    persona(f, 0, 0, 5, 1.02, intera=True, maglia=(NEUTRO, 13), berretto=(LUCI, 3))
    if su:
        f.linea(0.2, 1.26, 0.52, 1.72, c(NEUTRO, 14), max(1, 0.09 * m)), f.linea(0.52, 1.72, 0.60, 2.12, c(LUCI, 12), max(1, 0.07 * m)), f.linea(0.60, 2.1, 0.62, 2.28, c(LUCI, 13), max(1, 0.05 * m))
    return f


def balle(m, _=0):
    f = Foglio(3.4, 1.3, m)
    r = np.random.default_rng(4)
    for x, y in ((-1.5, 0), (-0.45, 0), (0.6, 0), (-0.95, 0.48), (0.15, 0.48)):
        f.rett(x, y, x + 1.0, y + 0.47, c(PAGLIA, 7)), f.rett(x, y + 0.36, x + 1.0, y + 0.47, c(PAGLIA, 11)), f.rett(x, y, x + 1.0, y + 0.08, c(PAGLIA, 4)), f.rett(x + 0.92, y, x + 1.0, y + 0.47, c(PAGLIA, 10))
        for _ in range(26):
            a, b = x + 0.04 + 0.85 * r.random(), y + 0.05 + 0.32 * r.random()
            f.linea(a, b, a + 0.10, b + 0.03, c(PAGLIA, 9 if r.random() < 0.5 else 5), 1)
        for q in (0.3, 0.7):
            f.linea(x + q, y, x + q, y + 0.46, c(TERRA, 3), 1)
    return f


STRISCIONI = (("PACIFIC DRAGSTRIP", (LUCI, 3), c(NEUTRO, 14)), ("KUSTOM SPEED SHOP", (CIPRESSO, 4), c(PAGLIA, 12)), ("SUNSET CLUB", (PAGLIA, 11), c(SISTEMA, 6)))
VICINE, MEDIE = MISURE[1:], MISURE[2:]
COSE = {f"tribuna_{i + 1}_{p}": (tribuna, (31 + i, p, s), MEDIE) for i, s in enumerate(STRISCIONI) for p in (0, 1)}
COSE |= {f"scorcio_{i + 1}_{p}": (scorcio, (61 + i, p), MEDIE) for i in range(2) for p in (0, 1)}
COSE |= {
    "torre": (torre, (), MEDIE), "traliccio": (traliccio, (), MEDIE), "albero": (albero, (), MISURE), "albero_fianco": (albero_fianco, (), MISURE[1:8]),
    "arrivo": (arrivo, (), MEDIE), "arrivo_palo": (arrivo_palo, (), MISURE[1:8]), "balle": (balle, (), VICINE),
    "mossiere_0": (mossiere, (0,), MISURE), "mossiere_1": (mossiere, (1,), MISURE),
    "gente_1": (gente, (3,), VICINE), "gente_2": (gente, (14,), VICINE), "gente_3": (gente, (25,), VICINE),
    "piedi_60": (cartello, ("60 FT",), VICINE), "piedi_330": (cartello, ("330 FT",), VICINE), "piedi_660": (cartello, ("1/8 MI",), VICINE), "piedi_1000": (cartello, ("1000 FT",), VICINE),
    "pubblicita_1": (pubblicita, ("KUSTOM", (ASFALTO, 2), (PAGLIA, 11), "righe"), VICINE), "pubblicita_2": (pubblicita, ("HI-TORQUE", (PAGLIA, 11), (LUCI, 2), "righe"), VICINE),
    "pubblicita_3": (pubblicita, ("STARLITE", (CIELO, 2), (SISTEMA, 12), "stella"), VICINE), "pubblicita_4": (pubblicita, ("DELMAR", (NEUTRO, 13), (MARE, 4), "scacchi"), VICINE),
    "pubblicita_5": (pubblicita, ("PACIFIC", (LUCI, 3), (NEUTRO, 14), "stella"), VICINE),
}


def cielo():
    """Davanti il sole che scende dietro la città; alle spalle delle tribune la luna che sorge."""
    a, _ = P.aria()
    r = np.random.default_rng(77)
    P.monte(a, SOLE - 2300, SOLE - 260, 26, 60, 180, 171, 3, NUVOLE, 3), P.monte(a, SOLE + 330, SOLE + 2300, 20, 52, 160, 191, 3, NUVOLE, 3)
    X, Y, R = SOLE - 1257 + 210, 118, 46                    # la luna, a destra di chi guarda di fianco
    yy, xx = np.mgrid[0:ALTO, 0:LARGO]
    d2 = (xx - X) ** 2 + (yy - Y) ** 2
    a[d2 < (R + 5) ** 2] = np.where((xx + yy) % 2 == 0, c(NUVOLE, 6), a)[d2 < (R + 5) ** 2]
    a[d2 < R * R] = c(NUVOLE, 14)
    a[(d2 < R * R) & ((xx - X + 9) ** 2 + (yy - Y - 7) ** 2 > (R - 2) ** 2)] = c(NUVOLE, 12)
    for dx, dy, q in ((-14, -12, 11), (9, -17, 7), (15, 9, 9), (-8, 16, 8), (-24, 6, 5), (2, 0, 6), (26, -8, 4)):      # i mari
        m = (xx - X - dx) ** 2 + ((yy - Y - dy) * 1.25) ** 2 < q * q
        a[m] = c(NUVOLE, 12),
        a[m & ((xx + yy) % 2 == 0) & ((xx - X - dx) + (yy - Y - dy) > 0)] = c(NUVOLE, 11)
    for i in range(3):                                      # due strisce di nuvola davanti
        a[Y + 12 + i * 13, X - 60 + i * 9 : X + 44 + i * 11] = c(NUVOLE, 5),
        a[Y + 13 + i * 13, X - 40 + i * 9 : X + 60 + i * 7] = c(NUVOLE, 4)
    # la città: tre file di palazzi, le finestre accese, le antenne. Più fitta e più alta attorno al centro
    def fila(da, per, alto, tono, rampa, luci, seme):
        q = np.random.default_rng(seme)
        x = da
        while x < per:
            w = int(q.integers(13, 40))
            centro = np.exp(-(((x - SOLE + 330) / 260) ** 2)) + 0.9 * np.exp(-(((x - SOLE + 1500) / 330) ** 2))
            h = int(alto * (0.35 + 0.35 * q.random() + 1.25 * centro * (0.55 + 0.45 * q.random())))
            xs = np.arange(x, x + w) % LARGO
            a[ALTO - h :, xs] = c(rampa, tono)
            verso_sole = xs[-2:] if x < SOLE else xs[:2]
            a[ALTO - h :, verso_sole] = c(rampa, tono + 2),
            a[ALTO - h, xs] = c(rampa, tono + 3)
            if h > 40 and q.random() < 0.5:                 # gradone o antenna
                b = xs[w // 4 : w - w // 4]
                a[ALTO - h - 7 : ALTO - h, b] = c(rampa, tono),
                a[ALTO - h - 7, b] = c(rampa, tono + 3)
                if q.random() < 0.6:
                    a[ALTO - h - 24 : ALTO - h - 7, xs[w // 2]] = c(rampa, tono),
                    a[ALTO - h - 24, xs[w // 2]] = c(LUCI, 4)
            for yv in range(ALTO - h + 5, ALTO - 4, 5):
                for xv in range(3, w - 4, 4):
                    if q.random() < luci:
                        a[yv : yv + 2, xs[xv] : xs[xv] + 2] = c(LUCI, 9 if q.random() < 0.7 else 14)
            x += w + (int(q.integers(0, 14)) if q.random() < 0.35 else 0)
    fila(SOLE - 2150, SOLE + 1250, 46, 2, CIELO, 0.10, 5)
    fila(SOLE - 2000, SOLE + 700, 30, 1, CIELO, 0.20, 6)
    fila(SOLE - 2250, SOLE + 1700, 13, 1, NUVOLE, 0.12, 7)
    x = 0
    while x < LARGO:                                        # alberi bassi all'orizzonte, tutto attorno
        w, h = int(r.integers(6, 26)), int(r.integers(3, 9))
        for i in range(w):
            k = int(h * (1 - (2 * i / w - 1) ** 2) ** 0.5 + r.random() * 1.5)
            a[ALTO - k - 1 :, (x + i) % LARGO] = c(CIPRESSO, 1)
        x += w
    return a


def main():
    P.COSE = COSE
    from concurrent.futures import ProcessPoolExecutor

    from fogli import impagina, salva
    elenco = [(n, m) for n, (_, _, misure) in COSE.items() for m in misure]
    with ProcessPoolExecutor(8) as ex:
        attesa = ex.submit(cielo)
        fatti = dict(ex.map(P.lavoro, elenco, chunksize=2))
        fondale = attesa.result()
    foglio, posti = impagina([fatti[q][0] for q in elenco])
    salva(foglio, P.PAL, USCITA / "pista.png"), salva(fondale, P.PAL, USCITA / "pista_cielo.png")
    righe = ["# nome misura(px/m)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for q, (x, y) in zip(elenco, posti):
        d, ax, ay = fatti[q]
        righe.append(f"{q[0]} {q[1]:g} {x} {y} {d.shape[1]} {d.shape[0]} {ax} {ay}")
    (USCITA / "pista.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(COSE)} oggetti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        P.COSE = COSE
        P.prova(*sys.argv[2:])
    elif sys.argv[1:2] == ["--cielo"]:
        from PIL import Image
        Image.fromarray(P.PAL[cielo()]).save(sys.argv[2])
    else:
        main()
