#!/usr/bin/env python3
"""Sprite del Passo Alto: gli alberi e i massi con la neve, le paline, i cumuli, il rifugio, il gommista con la sua lampada, lo spazzaneve, i cartelli.

  python3 tools/stile/passoalto.py                           rifà data/sprite/passoalto.png/.fgl
  python3 tools/stile/passoalto.py --prova file.png          una tavola con tutto su un cielo di prova; poi, se si vuole, la misura e i nomi

I disegni sono da giorno, con la luce da destra: a fare notte pensa il gioco, che tinge ogni cosa secondo la luna, i fari e i falò. Quello che è acceso
(finestre, lampade) usa la rampa LUCI e la paglia chiara, e il gioco lo lascia com'è. La gente, i bracieri, i barili e le auto ferme vengono dal foglio del Passo.
"""
import sys
from math import cos, pi, sin

import numpy as np

import collina as C
import paesaggio as P
import passo as S
from collina import Sera, caso
from paesaggio import ASFALTO, CIELO, CROMO, LUCI, MARE, MISURE, NEUTRO, PAGLIA, SISTEMA, TERRA, VETRO, Foglio, c
from passo import ombra_a_terra, righello, scala

NERO = c(SISTEMA, 6)
FREDDO = scala((CROMO, 9, 11, 13))                            # il filo di luce, quassù, è quello della luna
C.MATERIE.update({
    "neve": (scala((VETRO, 6, 7, 8), (CROMO, 8, 9, 10, 11, 12, 13), (NEUTRO, 14)), scala((CROMO, 12, 13, 14))),
    "pietra": (scala((SISTEMA, 6), (ASFALTO, 2, 4, 6), (NEUTRO, 4, 5, 6, 7, 8), (ASFALTO, 13), (NEUTRO, 10)), FREDDO),
    "asse": (scala((TERRA, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9)), scala((TERRA, 10), (PAGLIA, 9, 11))),
    "ferro": (scala((SISTEMA, 6), (ASFALTO, 1, 3, 5, 7, 9, 11, 12, 13, 14)), FREDDO),
    "arancio": (scala((TERRA, 0, 1), (LUCI, 1, 6, 6, 7, 7, 8, 8, 9)), scala((LUCI, 9, 10, 11))),
    "tela": (scala((CIELO, 0), (MARE, 1, 2, 3, 4, 5, 6, 7, 8, 9)), scala((MARE, 10, 11, 12))),
    "gomma": (scala((SISTEMA, 6), (ASFALTO, 0, 1, 2, 3, 4, 5, 6, 7, 8)), FREDDO),
    "acceso": (scala((TERRA, 8), (LUCI, 7, 8, 9), (PAGLIA, 11, 12, 13, 14, 15), (LUCI, 15)), scala((PAGLIA, 13, 14, 15))),
})
C.N_FILO = np.array([v[1] for v in C.MATERIE.values()], np.uint8)
NEVE = np.array([c(CROMO, 9), c(CROMO, 10), c(CROMO, 12), c(NEUTRO, 14)], np.uint8)


def a_terra(f, m, x, rx, ry=0.07, y=-0.02):
    f.metti(ombra_a_terra(f.arr(), f, m, x, rx, ry, y))
    return f


def innevato(f, m, seme, quanta=0.55, spessa=0.16, fin=1e9):
    """Posa la neve su un disegno già fatto: su ogni orlo che guarda il cielo, dove il vento non l'ha portata via. Più chiara a destra."""
    a = f.arr()
    pieno = a > 1
    su = np.zeros(a.shape, int) + 99                          # quanti pixel sotto il cielo più vicino, colonna per colonna
    conta = np.full(a.shape[1], 99)
    for y in range(a.shape[0]):
        conta = np.where(pieno[y], conta + 1, 0)
        su[y] = conta
    r = S.rumore(a.shape[1], a.shape[0], max(2, 0.34 * m), seme)
    fine = S.rumore(a.shape[1], a.shape[0], max(1.5, 0.12 * m), seme + 1)
    alto = max(1.0, spessa * m) * (0.35 + 1.3 * r)
    quota = (f.ay - np.arange(a.shape[0])[:, None]) / m
    neve = pieno & (su <= alto) & (r > 1 - quanta - 0.25 * (quota > 0.6 * quota.max())) & (quota < fin)
    luce = np.clip((fine * 2.2 + 1.3 * (su <= 1) + 0.6 * (~np.roll(neve, -1, 1)) - 0.4), 0, 3).astype(int)
    a = np.where(neve, NEVE[luce], a)
    f.metti(a.astype(np.uint8))
    return f


def albero(m, chi, seme, quanta):
    fun, arg, _ = S.COSE[chi]
    return innevato(fun(m, *arg), m, seme, quanta, 0.20)


def sasso(m, chi, seme):
    fun, arg, _ = S.COSE[chi]
    return innevato(fun(m, *arg), m, seme, 0.85, 0.26)


def contorto(m, seme):
    """Il pino dei crinali: basso, piegato dal vento, mezzo secco; la chioma sta tutta da una parte."""
    f = S.secco(m, seme, 4.6 + 1.2 * (seme % 2))
    g = S.manzanita(m, seme + 4, 1.5)
    a, b = f.arr(), g.arr()
    r = caso(seme, 7)
    for dx, dy in ((-1.0, 1.4 + r.random()), (-1.7, 2.3 + 0.8 * r.random()), (0.5, 0.0)):       # ciuffi d'aghi appesi ai rami di sottovento
        x0, y0 = int(f.ax + dx * m - g.ax), int(f.ay - dy * m - g.ay)
        for y in range(max(0, -y0), min(b.shape[0], a.shape[0] - y0)):
            xs = np.arange(max(0, -x0), min(b.shape[1], a.shape[1] - x0))
            q = b[y, xs] > 1
            a[y0 + y, x0 + xs[q]] = b[y, xs[q]]
    f.metti(a)
    return innevato(f, m, seme + 9, 0.6, 0.14)


def cumulo(m, quale):
    """La neve buttata di lato dallo spazzaneve: blocchi, solchi della lama, sporco di ghiaia in basso."""
    largo, alto = ((3.4, 0.62), (4.6, 0.95), (2.6, 0.40))[quale - 1]
    b = Sera(largo + 0.6, alto + 0.6, m, 0.2)
    r = caso(quale, 31)
    n = 16
    cima = [alto * sin(pi * (i / n)) ** 0.55 * (0.72 + 0.34 * r.random()) for i in range(n + 1)]
    xs = [-largo / 2 + largo * i / n for i in range(n + 1)]
    b.poli([(-largo / 2, -0.05)] + list(zip(xs, cima)) + [(largo / 2, -0.05)], "neve", 5.2, 2)
    for i in range(int(largo * 4)):                           # i blocchi
        x, q = (r.random() - 0.5) * largo * 0.86, r.random()
        h = np.interp(x, xs, cima) * q * 0.86
        w, k = 0.12 + 0.16 * r.random(), 0.7 + 0.5 * r.random()
        b.poli([(x - w, h - w * 0.5 * k), (x - w * 0.8, h + w * 0.5 * k), (x + w * 0.5, h + w * 0.62 * k), (x + w, h), (x + w * 0.6, h - w * 0.5 * k)], "neve", 4.2 + 3.2 * q + r.random(), 0)
    b.sporca("neve", -2.6, 0.16, 3 + quale, 0.70)
    f = b.finisci(0.03, 1.2, 1.4)
    if m > 12:
        for _ in range(int(largo * 14)):                      # la ghiaia rimasta dentro
            x, y = (r.random() - 0.5) * largo * 0.9, 0.24 * r.random() ** 1.5
            f.rett(x, y, x + 0.035, y + 0.03, c(NEUTRO, 4 + 3 * r.random()), 1)
    return f


def palina(m, _=0):
    """L'asta da neve: due metri e mezzo a fasce arancio e nere, con il catarifrangente. Sta sul ciglio, dice dov'è la strada quando la strada non c'è più."""
    b = Sera(0.7, 2.9, m, 0.15)
    b.rett(-0.045, -0.05, 0.045, 2.55, "arancio", 6, 2)
    for i in range(4):
        b.rett(-0.045, 0.30 + 0.62 * i, 0.045, 0.60 + 0.62 * i, "gomma", 3, 0)
    b.poli([(-0.22, -0.03), (-0.12, 0.16), (0.10, 0.19), (0.24, -0.03)], "neve", 7, 2)
    f = b.finisci(0.012)
    f.rett(-0.05, 2.18, 0.05, 2.36, c(LUCI, 10)), f.rett(-0.03, 2.22, 0.03, 2.32, c(LUCI, 9), 1)
    return a_terra(f, m, -0.10, 0.22, 0.04)


def lampione(m, _=0):
    """Un palo di abete con il braccio di ferro e il piatto smaltato; sotto, la lampada accesa."""
    b = Sera(2.9, 5.9, m, 0.2)
    b.trave((0, -0.05), (0.02, 5.45), 0.17, "asse", 4, 2, 0.13)
    b.trave((0.02, 5.05), (-1.05, 5.30), 0.055, "ferro", 5, 2), b.trave((0.02, 4.55), (-0.62, 5.20), 0.035, "ferro", 4, 0)
    b.poli([(-1.42, 5.10), (-1.20, 5.32), (-0.90, 5.32), (-0.68, 5.10)], "tela", 6, 2)
    b.poli([(-0.30, -0.04), (-0.16, 0.20), (0.18, 0.22), (0.36, -0.04)], "neve", 7, 2), b.poli([(-1.24, 5.30), (-1.16, 5.38), (-0.92, 5.38), (-0.86, 5.30)], "neve", 8, 0)
    f = b.finisci(0.015)
    f.tondo(-1.05, 5.05, 0.15, c(LUCI, 13)), f.tondo(-1.05, 5.04, 0.09, c(LUCI, 15))
    if m > 20:
        f.rett(-0.07, 1.45, 0.09, 1.75, c(NEUTRO, 12)), f.rett(-0.05, 1.56, 0.07, 1.59, c(LUCI, 3), 1), f.rett(-0.05, 1.65, 0.05, 1.67, NERO, 1)
    return a_terra(f, m, -0.2, 0.5, 0.05)


def rifugio(m, _=0):
    """Il rifugio del valico: pietra fino alle finestre, tronchi sopra, un metro di neve sul tetto, il camino che fuma, le finestre accese."""
    b = Sera(16.0, 9.6, m, 0.3)
    r = caso(5, 5)
    fumo_ = [(3.72 - 0.22 * i - 0.06 * (i % 2), 7.65 + 0.20 * i, 0.16 + 0.045 * i) for i in range(7)]
    b.rett(3.2, 3.0, 4.2, 7.35, "pietra", 5, 2)
    for y in np.arange(4.6, 7.2, 0.34):                       # il camino, sasso per sasso
        for i in range(3):
            b.rett(3.24 + 0.32 * i + 0.1 * r.random(), y, 3.50 + 0.32 * i, y + 0.27, "pietra", 4 + 3.5 * r.random(), 0)
    b.rett(3.05, 7.25, 4.35, 7.48, "pietra", 7, 2), b.rett(3.10, 7.48, 4.30, 7.66, "neve", 8, 2)
    b.rett(-6.2, -0.1, 6.2, 1.55, "pietra", 3.6, 2)
    y = 0.0
    while y < 1.5:                                            # lo zoccolo di pietre
        h, x = 0.26 + 0.12 * r.random(), -6.15
        while x < 6.1:
            w = 0.34 + 0.5 * r.random()
            b.rett(x, y, min(6.15, x + w - 0.04), min(1.52, y + h - 0.04), "pietra", 4 + 3.4 * r.random(), 0)
            x += w
        y += h
    for i in range(7):                                        # i tronchi
        b.rett(-6.1, 1.55 + 0.30 * i, 6.1, 1.83 + 0.30 * i, "asse", 4.6, 2)
        for x in (-6.15, 6.15):
            b.tondo(x, 1.69 + 0.30 * i, 0.16, "asse", 6.4 if x > 0 else 3.4, filo=0), b.tondo(x, 1.69 + 0.30 * i, 0.07, "asse", 3.5, filo=0)
    b.sporca("asse", -1.0, 0.3, 4, 0.62, 0.5)
    for x0, x1 in ((-5.3, -3.7), (-3.1, -1.5), (1.9, 3.5), (4.1, 5.5)):          # le finestre, con gli scuri
        b.rett(x0 - 0.12, 1.45, x1 + 0.12, 3.05, "asse", 2.2, 2), b.rett(x0, 1.58, x1, 2.94, "acceso", 5.2, 0), b.rett(x0, 1.58, x1, 1.98, "acceso", 2.6, 0)
        b.rett(x0, 2.62, x1, 2.94, "acceso", 7.4, 0), b.rett((x0 + x1) / 2 - 0.04, 1.58, (x0 + x1) / 2 + 0.04, 2.94, "asse", 3, 0), b.rett(x0, 2.24, x1, 2.32, "asse", 3, 0)
        for d, x in ((-1, x0 - 0.14), (1, x1 + 0.14)):
            b.rett(min(x, x + 0.42 * d), 1.52, max(x, x + 0.42 * d), 2.98, "rosso", 4, 2), b.trave((min(x, x + 0.42 * d) + 0.04, 1.6), (max(x, x + 0.42 * d) - 0.04, 2.9), 0.05, "bianco" if "bianco" in C.MATERIE else "crema", 6, 0)
        b.rett(x0 - 0.16, 1.40, x1 + 0.16, 1.52, "neve", 8, 2)
    b.rett(-0.75, -0.05, 0.85, 2.62, "asse", 1.6, 2), b.rett(-0.62, 0.0, 0.72, 2.50, "asse", 5.6, 2)          # la porta
    for i in range(4):
        b.rett(-0.62 + 0.335 * i, 0.0, -0.59 + 0.335 * i, 2.5, "asse", 2.6, 0)
    b.rett(-0.22, 1.55, 0.32, 2.15, "acceso", 5.6, 2), b.tondo(0.55, 1.15, 0.05, "cromo", 8, filo=0)
    b.poli([(-7.1, 3.45), (-5.6, 6.05), (5.6, 6.05), (7.1, 3.45), (6.7, 3.35), (-6.7, 3.35)], "asse", 2.4, 2)  # il tetto, e la neve che deborda
    xs = np.linspace(-7.15, 7.15, 30)
    orlo = [(x, 3.55 - 0.22 * r.random() * (i % 2) - (0.12 if i % 5 == 2 else 0)) for i, x in enumerate(xs)]
    b.poli([(-5.75, 6.22), (-5.4, 6.42), (-1.0, 6.36), (2.4, 6.44), (5.45, 6.40), (5.78, 6.2)] + orlo[::-1], "neve", 6.4, 2)
    for i in range(9):                                        # le onde del vento
        x, h = -5.6 + 1.3 * i + 0.5 * r.random(), 4.0 + 1.9 * r.random()
        b.poli([(x, h), (x + 1.1, h + 0.16), (x + 2.0, h + 0.05), (x + 1.0, h - 0.06)], "neve", 4.6, 0)
    b.poli([(2.9, 6.0), (3.0, 6.7), (3.25, 6.55), (3.25, 5.9)], "neve", 4, 0)
    for i in range(24):                                       # i ghiaccioli
        x = -6.6 + 13.2 * (i + 0.6 * r.random()) / 24
        b.poli([(x - 0.045, 3.44), (x + 0.045, 3.44), (x, 3.44 - 0.14 - 0.34 * r.random())], "neve", 7, 0)
    for k in range(3):                                        # la catasta di legna
        for i in range(8 - k):
            b.tondo(-5.9 + 0.30 * i + 0.15 * k, 0.16 + 0.27 * k, 0.145, "asse", 6.2 + r.random(), filo=0), b.tondo(-5.9 + 0.30 * i + 0.15 * k, 0.16 + 0.27 * k, 0.06, "asse", 3.4, filo=0)
    b.poli([(-6.2, 0.86), (-5.4, 1.02), (-4.2, 0.98), (-3.7, 0.84)], "neve", 7.4, 2)
    b.trave((1.35, 0.0), (1.55, 2.0), 0.055, "asse", 6, 2), b.trave((1.62, 0.0), (1.48, 2.0), 0.055, "asse", 7, 2)  # gli sci appoggiati
    b.poli([(-7.3, -0.1), (-6.6, 0.55), (-5.9, 0.12), (-1.2, 0.10), (-0.9, -0.1)], "neve", 5.6, 2), b.poli([(1.0, -0.1), (1.5, 0.16), (5.2, 0.22), (6.4, 0.75), (7.4, -0.1)], "neve", 5.8, 2)
    f = b.finisci(0.03)
    S.fumo(f, fumo_, (3, 5, 8), 4, 0.6)
    f.rett(-1.45, 2.80, 1.55, 3.32, NERO), f.rett(-1.40, 2.85, 1.50, 3.27, c(TERRA, 3)), righello(f, "HIGH PASS LODGE", 0.05, 2.96, 0.22, c(PAGLIA, 13))
    f.tondo(0.05, 2.70, 0.09, c(LUCI, 15))
    for x0, x1 in ((-5.3, -3.7), (1.9, 3.5)):                 # chi sta dentro al caldo
        x = (x0 + x1) / 2 + (0.36 if x0 < 0 else -0.38)
        f.poli([(x - 0.24, 1.58), (x - 0.20, 2.02), (x + 0.20, 2.02), (x + 0.24, 1.58)], c(LUCI, 1) if x0 < 0 else c(MARE, 3)), f.tondo(x, 2.17, 0.13, c(TERRA, 7), 0.15)
        f.poli([(x - 0.14, 2.18), (x - 0.11, 2.34), (x + 0.11, 2.34), (x + 0.14, 2.18)], c(TERRA, 1) if x0 < 0 else c(PAGLIA, 7))
    return a_terra(f, m, -1.0, 7.4, 0.12)


def gommista(m, _=0):
    """Chi misura le gomme all'arrivo: la tenda, la lampada appesa, le ruote impilate, lui in ginocchio con il calibro."""
    b = Sera(6.4, 3.9, m, 0.25)
    for x in (-2.6, 2.6):
        b.trave((x, -0.05), (x, 2.45), 0.07, "ferro", 6, 2)
    b.poli([(-2.45, 0.0), (-2.45, 2.35), (2.45, 2.35), (2.45, 0.0)], "tela", 3.0, 0)
    for i in range(7):
        b.poli([(-2.2 + 0.72 * i, 0.0), (-2.05 + 0.72 * i, 2.3), (-1.95 + 0.72 * i, 2.3), (-1.98 + 0.72 * i, 0.0)], "tela", 1.8, 0)
    b.poli([(-3.0, 2.20), (-2.3, 3.15), (2.3, 3.15), (3.0, 2.20)], "tela", 6.4, 2)
    for i in range(12):                                       # la frangia
        b.poli([(-3.0 + 0.5 * i, 2.22), (-2.5 + 0.5 * i, 2.22), (-2.75 + 0.5 * i, 2.02)], "crema" if i % 2 else "tela", 7, 0)
    b.poli([(-2.4, 3.10), (-1.9, 3.34), (0.2, 3.26), (1.7, 3.36), (2.4, 3.10)], "neve", 7.4, 2)
    for x, n in ((-1.9, 4), (-1.2, 2)):                       # le pile di gomme, viste di tre quarti
        for k in range(n):
            b.tondo(x, 0.16 + 0.24 * k, 0.36, "gomma", 3.4, 0.15, 2), b.tondo(x, 0.24 + 0.24 * k, 0.17, "gomma", 0.6, 0.06, 0)
    b.rett(1.25, 0.0, 2.3, 0.75, "rosso", 5, 2), b.rett(1.25, 0.36, 2.3, 0.40, "rosso", 2, 0), b.rett(1.30, 0.75, 2.25, 0.82, "ferro", 7, 2)
    b.trave((1.5, 0.84), (2.05, 1.04), 0.05, "cromo", 8, 0), b.tondo(2.05, 0.93, 0.09, "ferro", 5, filo=0)
    # lui: berretto di lana, giaccone a quadri, un ginocchio a terra davanti a una ruota in piedi
    b.tondo(0.75, 0.37, 0.37, "gomma", 3.6, filo=2), b.tondo(0.75, 0.37, 0.20, "cromo", 7, filo=0), b.tondo(0.75, 0.37, 0.07, "ferro", 3, filo=0)
    b.poli([(-0.55, 0.0), (-0.45, 0.30), (-0.05, 0.62), (0.18, 0.55), (0.10, 0.0), (-0.05, 0.0), (-0.08, 0.36), (-0.30, 0.14), (-0.25, 0.0)], "petrolio", 4, 2)
    b.poli([(-0.42, 0.52), (-0.46, 1.10), (-0.25, 1.30), (0.05, 1.28), (0.16, 0.95), (0.08, 0.50)], "rosso", 5, 2)
    b.trave((0.0, 1.12), (0.42, 0.78), 0.13, "rosso", 6.4, 2, 0.10), b.tondo(0.46, 0.75, 0.06, "crema", 6, filo=0)
    if m > 20:
        for i in range(3):
            b.rett(-0.42 + 0.17 * i, 0.55, -0.39 + 0.17 * i, 1.24, "nero", 3, 0), b.rett(-0.42, 0.64 + 0.18 * i, 0.10, 0.67 + 0.18 * i, "nero", 3, 0)
    b.tondo(-0.12, 1.45, 0.125, "crema", 5.4, 0.145, 2), b.poli([(-0.27, 1.47), (-0.24, 1.64), (-0.10, 1.70), (0.03, 1.62), (0.04, 1.49)], "arancio", 5, 2)
    f = b.finisci(0.018)
    f.linea(0.45, 0.76, 0.66, 0.72, c(CROMO, 13), max(1, 0.03 * m))
    f.linea(0.1, 2.25, 0.1, 2.02, NERO, 1), f.poli([(-0.10, 1.96), (0.30, 1.96), (0.18, 2.08), (0.02, 2.08)], c(CROMO, 5)), f.tondo(0.10, 1.93, 0.10, c(LUCI, 15)), f.tondo(0.10, 1.93, 0.05, c(PAGLIA, 15))
    f.rett(-1.05, 2.42, 1.05, 2.98, NERO), f.rett(-1.0, 2.47, 1.0, 2.93, c(NEUTRO, 13)), righello(f, "TREAD CHECK", 0, 2.60, 0.21, c(LUCI, 2))
    return a_terra(f, m, -0.4, 2.9, 0.09)


def spazzaneve(m, _=0):
    """Lo spazzaneve della contea, fermo di fianco: cabina arancio, lama curva, cassone della sabbia, il lampeggiante."""
    b = Sera(8.6, 3.9, m, 0.25)
    b.rett(-3.4, 0.62, 2.9, 0.86, "ferro", 2.6, 2)
    b.poli([(-3.5, 0.95), (-3.7, 2.25), (0.15, 2.25), (0.05, 0.95)], "arancio", 5, 2)          # il cassone
    for i in range(5):
        b.rett(-3.3 + 0.72 * i, 1.0, -3.2 + 0.72 * i, 2.2, "arancio", 3.4, 0)
    b.poli([(-3.6, 2.22), (-2.8, 2.62), (-1.6, 2.50), (-0.6, 2.66), (0.1, 2.22)], "neve", 6.4, 2)
    b.poli([(0.25, 0.80), (0.25, 2.72), (1.55, 2.72), (1.80, 1.80), (1.80, 0.80)], "arancio", 6, 2), b.poli([(0.55, 1.82), (0.55, 2.52), (1.42, 2.52), (1.60, 1.82)], "nero", 4, 2)
    b.poli([(0.62, 1.86), (0.95, 2.48), (1.15, 2.48), (0.82, 1.86)], "ferro", 7, 0)
    b.poli([(1.80, 0.80), (1.80, 1.76), (2.95, 1.62), (3.05, 0.80)], "arancio", 5.4, 2), b.rett(2.90, 0.86, 3.08, 1.52, "cromo", 6, 2)
    for i in range(4):
        b.rett(2.05 + 0.2 * i, 1.12, 2.12 + 0.2 * i, 1.42, "nero", 2, 0)
    b.poli([(1.75, 1.76), (2.95, 1.62), (2.9, 1.74), (1.85, 1.90)], "neve", 7.4, 2), b.rett(0.28, 2.72, 1.55, 2.84, "neve", 8, 2)
    for x in (-2.75, -1.75, 2.15):
        b.tondo(x, 0.48, 0.50, "gomma", 3, filo=2), b.tondo(x, 0.48, 0.25, "arancio", 4, filo=0), b.tondo(x, 0.48, 0.09, "ferro", 6, filo=0)
        if m > 24:
            for k in range(14):                               # le catene
                an = 2 * pi * k / 14
                b.trave((x + 0.43 * cos(an), 0.48 + 0.43 * sin(an)), (x + 0.51 * cos(an + 0.12), 0.48 + 0.51 * sin(an + 0.12)), 0.03, "cromo", 6, 0)
    b.trave((3.0, 0.70), (3.7, 0.55), 0.12, "ferro", 4, 2), b.trave((3.0, 1.1), (3.62, 0.95), 0.07, "cromo", 7, 2)
    b.poli([(3.55, 0.02), (3.50, 0.70), (3.72, 1.38), (4.10, 1.52), (3.95, 1.0), (3.92, 0.45), (4.10, 0.02)], "giallo", 5, 2)
    b.poli([(3.98, 0.0), (3.90, 0.5), (4.02, 1.1), (4.10, 1.1), (4.02, 0.5), (4.15, 0.0)], "cromo", 7, 0)
    f = b.finisci(0.025)
    f.rett(-2.85, 1.42, -0.55, 1.86, c(NEUTRO, 13)), righello(f, "STATE HIGHWAYS", -1.70, 1.55, 0.19, NERO)
    f.rett(0.78, 2.84, 1.02, 3.10, c(LUCI, 8)), f.rett(0.86, 2.88, 0.98, 3.05, c(LUCI, 9)), f.tondo(2.98, 1.30, 0.11, c(CROMO, 13)), f.rett(-3.62, 1.05, -3.52, 1.22, c(LUCI, 3))
    return a_terra(f, m, -0.4, 3.9, 0.10)


def ghiaccio(m, _=0):
    """Il rombo giallo: ghiaccio sulla strada, l'auto che sbanda."""
    def segno(f, y):
        f.poli([(-0.20, y - 0.02), (-0.17, y + 0.13), (-0.10, y + 0.24), (0.10, y + 0.24), (0.17, y + 0.13), (0.20, y - 0.02)], NERO), f.poli([(-0.11, y + 0.13), (-0.07, y + 0.20), (0.07, y + 0.20), (0.11, y + 0.13)], c(PAGLIA, 11))
        for d in (-0.15, 0.15):
            f.linea(d, y - 0.05, d + 0.07, y - 0.14, NERO, max(1, 0.035 * m)), f.linea(d + 0.07, y - 0.14, d - 0.05, y - 0.23, NERO, max(1, 0.035 * m)), f.linea(d - 0.05, y - 0.23, d + 0.05, y - 0.32, NERO, max(1, 0.035 * m))
    f = S.rombo(m, segno, 4)
    return innevato(f, m, 3, 0.9, 0.07)


def senza_catene(m, _=0):
    """Il cartello della strada chiusa agli altri: catene obbligatorie, e qualcuno ci ha scritto sopra."""
    f = Foglio(2.4, 2.7, m)
    for x in (-0.72, 0.72):
        S.palo_di_legno(f, x, 2.3)
    f.rett(-1.05, 1.05, 1.05, 2.40, NERO), f.rett(-1.01, 1.09, 1.01, 2.36, c(NEUTRO, 13)), f.rett(-1.01, 1.09, 1.01, 1.15, c(NEUTRO, 10)), f.rett(-1.01, 1.98, 1.01, 2.36, c(LUCI, 3))
    righello(f, "ROAD CLOSED", 0, 2.09, 0.19, c(NEUTRO, 14)), righello(f, "CHAINS", 0, 1.66, 0.24, NERO), righello(f, "REQUIRED", 0, 1.26, 0.24, NERO)
    if m > 24:
        f.linea(-0.86, 1.30, 0.80, 1.86, c(LUCI, 2), max(1, 0.05 * m)), f.linea(-0.80, 1.88, 0.86, 1.28, c(LUCI, 2), max(1, 0.05 * m))
    return a_terra(innevato(f, m, 8, 0.9, 0.09), m, -0.1, 0.9, 0.05)


def traguardo(m, _=0):
    """Lo striscione fra due abeti pelati, con le lampadine a pigna: le tiene accese un generatore."""
    b = Sera(13.2, 6.6, m, 0.25)
    for d in (-1, 1):
        b.trave((d * 5.9, -0.1), (d * 5.8, 6.0), 0.24, "asse", 5, 2, 0.17), b.trave((d * 5.85, 4.4), (d * 6.45, 0.0), 0.04, "ferro", 4, 0)
        b.poli([(d * 5.9 - 0.5, -0.08), (d * 5.9 - 0.2, 0.30), (d * 5.9 + 0.3, 0.26), (d * 5.9 + 0.55, -0.08)], "neve", 7, 2)
    b.cavo((-5.8, 5.7), (5.8, 5.7), 0.22, "ferro", 3, 0.03), b.cavo((-5.8, 4.5), (5.8, 4.5), 0.10, "ferro", 3, 0.03)
    n = 24
    su = [(-5.2 + 10.4 * i / n, 5.58 - 0.16 * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    b.poli(su + [(5.2, 4.52), (0, 4.42), (-5.2, 4.52)], "neve", 6.6, 2)
    b.sporca("neve", -1.6, 0.7, 5, 0.60, 0.3)
    f = b.finisci(0.02)
    f.scritta("HIGH PASS RUN", 0, 4.72, 0.56, c(LUCI, 2))
    for x in (-4.9, 4.9):                                     # gli scacchi alle due estremità
        for i in range(3):
            for j in range(4):
                if (i + j) % 2 == 0:
                    f.rett(x - 0.27 + 0.18 * i, 4.60 + 0.20 * j, x - 0.09 + 0.18 * i, 4.80 + 0.20 * j, NERO)
    C.lampadine(f, (-5.8, 5.95), (5.8, 5.95), 0.30, 19, m, 0.075)
    return f


COSE = {
    **{f"abete_neve_{i}": (albero, (f"abete_{i}", 40 + i, 0.52), MISURE) for i in (1, 2, 3, 4)}, **{f"pino_neve_{i}": (albero, (f"pino_{i}", 50 + i, 0.45), MISURE) for i in (1, 2, 3)},
    **{f"cime_neve_{i}": (albero, (f"cime_{i}", 60 + i, 0.50), MISURE[3:]) for i in (1, 2, 3)}, **{f"masso_neve_{i}": (sasso, (f"masso_{i}", 70 + i), MISURE) for i in (1, 2, 3)},
    **{f"roccia_neve_{i}": (sasso, (f"roccia_{i}", 80 + i), MISURE) for i in (1, 2, 3, 4, 5)}, "contorto_1": (contorto, (3,), MISURE), "contorto_2": (contorto, (4,), MISURE),
    **{f"cumulo_{i}": (cumulo, (i,), MISURE) for i in (1, 2, 3)}, "palina": (palina, (), MISURE), "lampione": (lampione, (), MISURE), "rifugio": (rifugio, (), MISURE), "gommista": (gommista, (), MISURE),
    "spazzaneve": (spazzaneve, (), MISURE), "ghiaccio": (ghiaccio, (), MISURE), "catene": (senza_catene, (), MISURE), "traguardo": (traguardo, (), MISURE[1:]), "cima": (S.valico, (9180,), MISURE),
    "freccia_s": (P.freccia, (-1,), MISURE), "freccia_d": (P.freccia, (1,), MISURE), "quota_o": (S.quota, (9050,), MISURE), "quota_e": (S.quota, (9090,), MISURE),
}
C.COSE = COSE                                # l'impaginazione è quella della Collina


def main():
    from concurrent.futures import ProcessPoolExecutor

    from fogli import salva
    elenco = [(n, m) for n, (_, _, misure) in COSE.items() for m in misure]
    with ProcessPoolExecutor(4) as ex:
        fatti = dict(ex.map(C.lavoro, elenco, chunksize=2))
    foglio, posti = C.disponi(elenco, fatti)
    assert not C.VIETATI[foglio].any(), "un disegno usa una rampa di vernice"
    salva(foglio, P.PAL, P.USCITA / "passoalto.png")
    righe = ["# nome misura(px/m)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for q in elenco:
        (x, y), (d, ax, ay) = posti[q], fatti[q]
        righe.append(f"{q[0]} {q[1]:g} {x} {y} {d.shape[1]} {d.shape[0]} {ax} {ay}")
    (P.USCITA / "passoalto.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(COSE)} oggetti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}, {(P.USCITA / 'passoalto.png').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        C.prova(*sys.argv[2:])
    else:
        main()
