#!/usr/bin/env python3
"""Sprite dell'Acquedotto: i varchi, il guardiano, i cartelli, quello che la piena lascia nel letto di cemento, la rete e i capannoni sugli argini.

  python3 tools/stile/acquedotto.py                           rifà data/sprite/acquedotto.png/.fgl
  python3 tools/stile/acquedotto.py --prova file.png          una tavola con tutto su un cielo di prova; poi, se si vuole, la misura e i nomi

Gli attrezzi sono quelli della Collina, le tinte quelle del tramonto: ombre viola, luce arancio da destra. La gente, i bracieri, i barili e le auto ferme
vengono dal foglio del Passo, le palme e i lampioni da quello della Litoranea. Le marche sono inventate.
"""
import sys
from math import cos, pi, sin

import numpy as np

import collina as C
import paesaggio as P
import passo as S
from collina import Sera, caso
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, MISURE, NEUTRO, PAGLIA, SISTEMA, TERRA, VERDE, Foglio, c
from passo import ombra_a_terra, righello, scala

NERO = c(SISTEMA, 6)
# le stesse materie della Collina, un'ora prima: più luce in alto nella scala e il filo di sole più acceso
ORO = scala((TERRA, 9), (LUCI, 10, 13))
SOLE = {
    "cemento": (scala((ASFALTO, 3), (NEUTRO, 3, 4, 5, 6, 7, 8, 9, 10, 11)), scala((LUCI, 10, 11, 14))),
    "ferro": (scala((SISTEMA, 6), (ASFALTO, 1, 3, 5, 7), (CIELO, 2), (ASFALTO, 11, 12), (NEUTRO, 8, 10)), ORO),
    "bianco": (scala((ASFALTO, 5, 8), (NEUTRO, 6, 7, 8, 9, 10, 11, 12, 13)), scala((LUCI, 11, 13, 15))),
    "lamiera": (scala((ASFALTO, 1, 3), (CIELO, 0), (ASFALTO, 7), (CIELO, 1), (NEUTRO, 5, 6), (TERRA, 8), (LUCI, 10, 11)), ORO),
    "mattone": (scala((TERRA, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9)), ORO),
    "canna": (scala((CIPRESSO, 0, 1, 2, 3), (VERDE, 4, 5, 7, 8, 10), (PAGLIA, 11)), scala((VERDE, 10), (PAGLIA, 11, 13))),
}
C.MATERIE.update(SOLE)
C.N_FILO = np.array([v[1] for v in C.MATERIE.values()], np.uint8)


def a_terra(f, m, x, rx, ry=0.07, y=-0.02):
    f.metti(ombra_a_terra(f.arr(), f, m, x, rx, ry, y))
    return f


# ------------------------------------------------------------------------------------------------------------------------- i varchi

def varco(m, limite):
    """Il portale di tubo: una trave a traliccio, il cartello con il limite, la cellula sul montante, le due lampade (le accende il gioco)."""
    b = Sera(13.4, 6.6, m, 0.2)
    for d in (-1, 1):
        x = d * 5.7
        b.rett(x - 0.42, -0.05, x + 0.42, 0.34, "cemento", 5), b.trave((x + 0.55 * d, 0.3), (x, 3.6), 0.07, "ferro", 3)
        b.trave((x - 0.17, 0.3), (x - 0.17, 5.35), 0.10, "bianco", 5.4, 2), b.trave((x + 0.17, 0.3), (x + 0.17, 5.35), 0.10, "bianco", 6.0, 2)
        for i in range(9):
            y = 0.55 + 0.55 * i
            b.trave((x - 0.16, y), (x + 0.16, y + 0.42 * (1 if i % 2 else -1) * 0.5), 0.045, "bianco", 4, 0)
        b.rett(x - 0.30, 1.05, x + 0.30, 1.72, "rosso", 5, 2), b.rett(x - 0.20, 1.18, x + 0.20, 1.58, "ferro", 1.4, 0)
        b.tondo(x, 1.38, 0.12, "cromo", 7, filo=0)                           # l'occhio della cellula
    b.trave((-5.9, 4.80), (5.9, 4.80), 0.11, "bianco", 5.2, 2), b.trave((-5.9, 5.34), (5.9, 5.34), 0.11, "bianco", 6.4, 2)
    n = 22
    for i in range(n):
        x = -5.6 + 11.2 * i / n
        b.trave((x, 4.82 if i % 2 else 5.32), (x + 11.2 / n, 5.32 if i % 2 else 4.82), 0.05, "bianco", 4.2, 0)
    for d in (-1, 1):                                                        # le scatole delle lampade
        b.rett(d * 1.72 - 0.30, 5.40, d * 1.72 + 0.30, 6.04, "ferro", 2.4, 2), b.rett(d * 1.72 - 0.34, 5.98, d * 1.72 + 0.34, 6.08, "ferro", 4, 2)
    f = b.finisci(0.02)
    for d in (-1, 1):
        f.tondo(d * 1.72, 5.72, 0.20, c(SISTEMA, 6)), f.tondo(d * 1.72, 5.72, 0.15, c(LUCI, 1)), f.rett(d * 1.72 + 0.03, 5.77, d * 1.72 + 0.08, 5.82, c(LUCI, 5), 1)
    f.rett(-1.38, 4.42, 1.38, 5.98, NERO), f.rett(-1.32, 4.48, 1.32, 5.92, c(NEUTRO, 13)), f.rett(-1.32, 4.48, 1.32, 4.54, c(NEUTRO, 10)), f.rett(-1.32, 5.60, 1.32, 5.92, c(LUCI, 3)), f.rett(-1.32, 5.88, 1.32, 5.92, c(LUCI, 6))
    righello(f, "SPEED CHECK", 0, 5.66, 0.19, c(NEUTRO, 14)), f.scritta(str(limite), 0, 4.68, 0.76, NERO)
    if m > 24:
        for x in (-1.24, 1.24):
            for y in (4.56, 5.52):
                f.tondo(x, y, 0.028, c(ASFALTO, 6)), f.tondo(x + 0.008, y + 0.008, 0.012, c(CROMO, 13))
    for d in (-1, 1):
        a_terra(f, m, d * 5.7 - 0.25, 0.75)
    return f


def guardiano(m, _=0):
    """Il guardiano dell'acquedotto: sta in piedi vicino alla sedia pieghevole, con la lanterna e il registro."""
    f = Foglio(2.9, 2.4, m, 0.2)
    s = max(1, 0.035 * m)
    for x0, y0, x1, y1 in ((0.52, 0.0, 0.98, 0.86), (0.98, 0.0, 0.52, 0.48), (0.66, 0.0, 1.12, 0.90), (1.12, 0.0, 0.66, 0.48)):
        f.linea(x0, y0, x1, y1, c(CROMO, 7), s)
    f.poli([(0.48, 0.46), (0.98, 0.46), (1.10, 0.52), (0.60, 0.52)], c(CIPRESSO, 7)), f.poli([(0.94, 0.62), (1.08, 0.66), (1.12, 0.92), (0.98, 0.88)], c(CIPRESSO, 8))
    S.incolla(f, S.ragazzo(m, "operaio", "conserte", 0.016), -0.25)
    f.rett(-1.18, 0.0, -0.84, 0.05, c(ASFALTO, 3)), f.rett(-1.12, 0.05, -0.90, 0.30, c(PAGLIA, 12)), f.rett(-1.05, 0.08, -0.97, 0.26, c(LUCI, 15)), f.rett(-1.16, 0.30, -0.86, 0.36, c(LUCI, 2))
    f.linea(-1.14, 0.36, -1.01, 0.52, c(ASFALTO, 5), 1), f.linea(-1.01, 0.52, -0.88, 0.36, c(ASFALTO, 5), 1)
    a_terra(f, m, -0.4, 0.42), a_terra(f, m, 0.72, 0.5)
    return f


def limite(m, quanto):
    """Il preavviso: controllo di velocità, massimo tanto."""
    f = Foglio(1.9, 3.2, m)
    S.palo_di_legno(f, -0.42, 2.0), S.palo_di_legno(f, 0.42, 2.0)
    f.rett(-0.74, 1.10, 0.74, 2.92, NERO), f.rett(-0.70, 1.14, 0.70, 2.88, c(NEUTRO, 13)), f.rett(-0.70, 1.14, 0.70, 1.19, c(NEUTRO, 10)), f.rett(0.66, 1.14, 0.70, 2.88, c(LUCI, 15), 1)
    f.rett(-0.70, 2.36, 0.70, 2.88, c(LUCI, 3)), f.rett(-0.70, 2.84, 0.70, 2.88, c(LUCI, 6), 1)
    righello(f, "SPEED", 0, 2.64, 0.17, c(NEUTRO, 14)), righello(f, "CHECK", 0, 2.42, 0.17, c(NEUTRO, 14)), righello(f, "MAX", 0, 2.08, 0.18, NERO)
    f.scritta(str(quanto), 0, 1.40, 0.60 if quanto < 100 else 0.46, NERO)
    S.logorio(f, -0.64, 1.18, 0.64, 2.3, quanto, 1)
    return f


def metri(m, quanti):
    """La distanza dipinta su un pezzo di guardrail raddrizzato."""
    f = Foglio(2.6, 1.9, m)
    for x in (-0.72, 0.72):
        S.palo_di_legno(f, x, 1.5, 0.055)
    f.rett(-1.14, 0.78, 1.14, 1.52, NERO), f.rett(-1.10, 0.82, 1.10, 1.48, c(MARE, 4)), f.rett(-1.10, 1.43, 1.10, 1.48, c(MARE, 8), 1), f.rett(-1.10, 0.82, 1.10, 0.87, c(MARE, 2), 1), f.rett(1.06, 0.82, 1.10, 1.48, c(LUCI, 11), 1)
    f.scritta(str(quanti), -0.18, 0.96, 0.40, c(NEUTRO, 14)), righello(f, "M", 0.86, 0.96, 0.24, c(PAGLIA, 12))
    return f


def cartello_archi(m, _=0):
    """Il rombo con l'arcata, e sotto: curva stretta."""
    def segno(f, y):
        f.rett(-0.36, y + 0.12, 0.36, y + 0.21, NERO)
        for x in (-0.36, -0.045, 0.27):
            f.rett(x, y - 0.24, x + 0.09, y + 0.14, NERO)
        for x in (-0.155, 0.155):
            f.tondo(x, y - 0.0, 0.17, NERO), f.tondo(x, y - 0.03, 0.115, c(PAGLIA, 11)), f.rett(x - 0.115, y - 0.24, x + 0.115, y - 0.03, c(PAGLIA, 11))
        f.rett(-0.36, y + 0.12, 0.36, y + 0.21, NERO)
    f = S.rombo(m, segno, 5, 2.55, 0.66, 3.5)
    f.rett(-0.52, 1.16, 0.52, 1.78, NERO), f.rett(-0.485, 1.195, 0.485, 1.745, c(PAGLIA, 11)), f.rett(-0.485, 1.705, 0.485, 1.745, c(PAGLIA, 14))
    righello(f, "SHARP", 0, 1.505, 0.16, NERO), righello(f, "TURN", 0, 1.265, 0.16, NERO)
    return f


def cartello_acqua(m, _=0):
    """Il rombo con le gocce che cadono sulla strada."""
    def segno(f, y):
        for x, h in ((-0.22, 0.10), (0.0, 0.20), (0.22, 0.10)):
            f.poli([(x, y + h + 0.17), (x - 0.075, y + h), (x + 0.075, y + h)], NERO), f.tondo(x, y + h - 0.01, 0.078, NERO)
        for j in (0, 1):
            pt = [(-0.36 + 0.09 * i + 0.05 * j, y - 0.15 - 0.13 * j + 0.035 * (1 if i % 2 else -1)) for i in range(8 - j)]
            for a, b in zip(pt, pt[1:]):
                f.linea(*a, *b, NERO, max(1, 0.055 * m))
    f = S.rombo(m, segno, 8, 2.55, 0.66, 3.5)
    f.rett(-0.56, 1.16, 0.56, 1.78, NERO), f.rett(-0.525, 1.195, 0.525, 1.745, c(PAGLIA, 11)), f.rett(-0.525, 1.705, 0.525, 1.745, c(PAGLIA, 14))
    righello(f, "WET", 0, 1.505, 0.16, NERO), righello(f, "PAVEMENT", 0, 1.265, 0.135, NERO)
    return f


def arrivo(m, _=0):
    """Il traguardo: due pali di legno piantati nei copertoni, la tela a scacchi, le bandierine."""
    b = Sera(12.8, 6.6, m, 0.2)
    for d in (-1, 1):
        x = d * 5.6
        C.palo_grezzo(b, x, 5.9, 0.10, 4.2)
        for i in range(3):
            b.rett(x - 0.44 + 0.03 * i, 0.24 * i, x + 0.44 - 0.02 * i, 0.24 * i + 0.22, "nero", 3.2 + 0.5 * i, 2)
            if m > 16:
                for j in range(9):
                    b.linea([(x - 0.38 + 0.095 * j, 0.24 * i + 0.03), (x - 0.38 + 0.095 * j, 0.24 * i + 0.17)], "nero", 1, 0.02, 0)
    f = b.finisci(0.018)
    f.linea(-5.6, 5.55, 5.6, 5.55, NERO, 1)
    onda = lambda x: 5.42 - 0.14 * (1 - (x / 4.4) ** 2) + 0.03 * sin(x * 2.1 + 1)
    n, q = 26, 8.8 / 26
    f.poli([(x, onda(x) + 0.05) for x in np.linspace(-4.45, 4.45, 25)] + [(x, onda(x) - 3 * q - 0.05) for x in np.linspace(4.45, -4.45, 25)], NERO)
    for i in range(n):
        x = -4.4 + i * q
        for j in range(3):
            if (i + j) % 2 == 0:
                ya, yb = onda(x) - j * q, onda(x + q) - j * q
                f.poli([(x, ya), (x + q - 0.5 / m, yb), (x + q - 0.5 / m, yb - q + 0.5 / m), (x, ya - q + 0.5 / m)], c(NEUTRO, 14 if x > 0 else 12))
    f.rett(-1.74, onda(0) - 1.06, 1.74, onda(0) + 0.05, NERO), f.rett(-1.69, onda(0) - 1.01, 1.69, onda(0), c(LUCI, 3)), f.rett(-1.69, onda(0) - 0.06, 1.69, onda(0), c(LUCI, 5))
    f.scritta("FINISH", 0, onda(0) - 0.78, 0.56, c(NEUTRO, 14))
    if m > 6:                                # le bandierine sul filo di sopra
        for i in range(28):
            x = -5.3 + 10.6 * i / 27
            y = 5.95 - 0.30 * (1 - (x / 5.4) ** 2) + 0.25
            f.poli([(x - 0.13, y), (x + 0.13, y), (x + 0.03, y - 0.30)], (c(LUCI, 3), c(PAGLIA, 12), c(MARE, 9), c(NEUTRO, 13))[i % 4])
    for d in (-1, 1):
        a_terra(f, m, d * 5.6 - 0.2, 0.7)
    return f


# ------------------------------------------------------------------------------------------------------------------------- quello che la piena lascia

def crepa(m, quale):
    """L'erba che cresce nei giunti del cemento."""
    b = Sera(1.5, 0.8, m, 0.12)
    r = caso(quale, 61)
    for i in range(int((16, 26, 34)[quale - 1] * min(1, (m / 50) ** 0.6)) + 4):
        g = r.random(5)
        x = (g[0] + g[1] - 1) * (0.35, 0.50, 0.62)[quale - 1]
        h, va = (0.16 + 0.42 * g[2]) * (1, 0.8, 1.15)[quale - 1] * (1 - 0.6 * abs(x)), 0.35 * (g[3] - 0.45) + 0.4 * x
        pt = [(x + va * h * t * t * 2, h * (t - 0.12 * t * t)) for t in (0, 0.35, 0.7, 1)]
        mat = "canna" if g[4] < 0.55 else "erba"
        for j in range(3):
            b.linea(pt[j : j + 2], mat, 1.6 + 2.4 * j + 1.4 * g[4], 0.018 * (1 - 0.25 * j), 3)
    return a_terra(b.finisci(filo=False), m, -0.1, 0.45, 0.05)


def calcinaccio(m, quale):
    """Pezzi di cemento con i ferri che spuntano."""
    b = Sera(1.7, 0.8, m, 0.15)
    r = caso(quale, 71)
    for x, h, w in ((-0.42, 0.22, 0.24), (0.38, 0.18, 0.20), (0.02, 0.44, 0.40)) if quale == 1 else ((0.36, 0.30, 0.30), (-0.30, 0.20, 0.34), (-0.02, 0.12, 0.16)):
        k = r.random(6) * 0.10
        cima = [(x - w * 0.55, h * (0.86 + k[0])), (x + w * 0.30, h * (1.0 + k[1])), (x + w * 0.62, h * 0.74)]
        b.poli([(x - w, -0.02), (x - w * 0.9, h * (0.5 + k[2])), *cima, (x + w, 0.10), (x + w * 0.9, -0.02)], "cemento", 3.4, 2)
        b.poli([(x - w * 0.55, h * (0.86 + k[0])), (x + w * 0.30, h * (1.0 + k[1])), (x + w * 0.62, h * 0.74), (x - w * 0.2, h * 0.62)], "cemento", 6.6, 2)
    if quale == 1:
        b.linea([(0.10, 0.42), (0.22, 0.64), (0.40, 0.70)], "ruggine", 7, 0.022), b.linea([(-0.02, 0.42), (-0.06, 0.62)], "ruggine", 6, 0.022)
    return a_terra(b.finisci(0.02), m, -0.15, 0.75)


def copertone(m, _=0):
    b = Sera(1.1, 0.5, m, 0.15)
    b.tondo(0, 0.10, 0.40, "nero", 2.2, 0.15), b.rett(-0.40, 0.10, 0.40, 0.22, "nero", 3.0, stesso=True), b.tondo(0, 0.22, 0.40, "nero", 5.0, 0.15, 2), b.tondo(0, 0.225, 0.22, "nero", 0.6, 0.075, 0)
    if m > 16:
        for i in range(13):
            x = -0.37 + 0.0617 * i
            b.linea([(x, 0.18 - 0.13 * (1 - (x / 0.4) ** 2) ** 0.5), (x, 0.09 - 0.13 * (1 - (x / 0.4) ** 2) ** 0.5)], "nero", 0.8, 0.02, 0)
    return a_terra(b.finisci(0.016), m, -0.12, 0.46, 0.09)


def carrello(m, _=0):
    """Un carrello della spesa rovesciato su un fianco."""
    b = Sera(1.6, 1.0, m, 0.15)
    A, B, D, E = (-0.55, 0.06), (0.42, 0.02), (0.55, 0.58), (-0.40, 0.44)
    b.poli([A, B, D, E], "ferro", 1.0, 0)
    n = 8 if m > 16 else 4
    for i in range(n + 1):
        q = i / n
        b.linea([(A[0] + (B[0] - A[0]) * q, A[1] + (B[1] - A[1]) * q), (E[0] + (D[0] - E[0]) * q, E[1] + (D[1] - E[1]) * q)], "cromo", 5 + 3 * q, 0.012, 0)
        if i % 2 == 0:
            b.linea([(A[0] + (E[0] - A[0]) * q, A[1] + (E[1] - A[1]) * q), (B[0] + (D[0] - B[0]) * q, B[1] + (D[1] - B[1]) * q)], "cromo", 6, 0.012, 0)
    b.linea([A, B, D, E, A], "cromo", 8, 0.03), b.linea([D, (0.72, 0.74)], "cromo", 7, 0.03), b.linea([(0.66, 0.80), (0.78, 0.66)], "rosso", 6, 0.05)
    for x, y in ((-0.46, 0.58), (0.36, 0.72)):
        b.linea([(x, y - 0.14), (x, y)], "cromo", 5, 0.025), b.tondo(x, y, 0.065, "nero", 4), b.tondo(x, y, 0.02, "cromo", 9, filo=0)
    return a_terra(b.finisci(0.012), m, -0.1, 0.7)


def rami(m, _=0):
    """Rami e canne portati dall'acqua, con uno straccio impigliato."""
    b = Sera(2.4, 0.8, m, 0.15)
    r = caso(5, 81)
    for i in range(22 if m > 12 else 10):
        g = r.random(5)
        x, l, an = -0.6 + 1.0 * g[0], 0.5 + 0.7 * g[1], (g[2] - 0.45) * 1.0
        y = 0.03 + 0.26 * g[3] * (1 - abs(x))
        b.linea([(x - l / 2 * cos(an), max(0.0, y - l / 2 * sin(an))), (x, y + 0.03), (x + l / 2 * cos(an), max(0.01, y + l / 2 * sin(an)))], "legno", 3 + 4 * g[4], 0.022 + 0.03 * g[2], 1)
    b.poli([(0.20, 0.18), (0.44, 0.24), (0.50, 0.06), (0.36, 0.10), (0.28, 0.02)], "rosso", 5)
    return a_terra(b.finisci(0.012), m, -0.1, 0.95)


def canne(m, _=0):
    """Il canneto lungo il filo d'acqua: steli dritti, foglie a lama, le mazze scure in cima."""
    b = Sera(3.0, 2.7, m, 0.12)
    r = caso(9, 91)
    for i in range(int(46 * min(1, (m / 34) ** 0.6)) + 6):
        g = r.random(7)
        x, h, va = (g[0] + g[1] - 1) * 1.25, 1.1 + 1.2 * g[2], 0.22 * (g[3] - 0.4)
        t = 1.4 + 3.2 * g[4]
        b.linea([(x, 0), (x + va * h * 0.4, h * 0.55), (x + va * h, h)], "canna", t, 0.022, 3)
        d = 1 if g[5] < 0.6 else -1
        b.poli([(x, h * 0.15), (x + d * 0.10, h * 0.62), (x + d * (0.22 + 0.2 * g[6]), h * 0.80), (x + d * 0.06, h * 0.52)], "canna", t + 1.6 * (d > 0), 3)
        if g[6] < 0.42 and m > 6:
            b.linea([(x + va * h, h), (x + va * h * 1.04, h + 0.20)], "legno_scuro", 4 + 3 * (g[0] > 0.5), 0.055, 1)
    return a_terra(b.finisci(0.012, filo=m > 9), m, -0.1, 1.2, 0.07)


# ------------------------------------------------------------------------------------------------------------------------- gli argini

def rete(m, _=0):
    """Sei metri di rete da ripetere: tre pali, il tubo in alto, le maglie a rombo, il filo spinato."""
    b = Sera(6.8, 2.7, m, 0.12)
    if m > 7:
        p = max(0.16, 2.6 / m)
        for i in range(int(6.4 / p) + 14):
            x = -3.2 - 2.0 + i * p
            for d in (-1, 1):
                b.linea([(x if d > 0 else x + 2.0, 0.08), (x + 2.0 if d > 0 else x, 2.08)], "ferro", 5.0, 0.0, 0)
    for x in (-3.0, -1.0, 1.0, 3.0):
        b.trave((x, -0.05), (x, 2.12), 0.07, "ferro", 5.6, 2), b.trave((x, 2.10), (x + 0.26, 2.42), 0.045, "ferro", 5)
    b.trave((-3.4, 2.10), (3.4, 2.10), 0.05, "ferro", 6.6, 2), b.trave((-3.4, 0.10), (3.4, 0.10), 0.02, "ferro", 3.6, 0)
    for i in range(3):
        b.linea([(-3.4, 2.20 + 0.1 * i), (3.4, 2.20 + 0.1 * i)], "ferro", 4, 0.0, 0) if m > 9 else None
    f = b.finisci(0.012)
    a, l = f.arr(), round(6 * m)
    x0 = f.ax - l // 2
    a[:, :max(0, x0)], a[:, x0 + l :] = 0, 0
    f.metti(a)
    return f


def finestrella(b, x, y, w, h, acceso, n=3):
    b.rett(x - 0.08, y - 0.08, x + w + 0.08, y + h + 0.08, "ferro", 2, 0), b.rett(x, y, x + w, y + h, "giallo" if acceso else "nero", 8 if acceso else 4, 0)
    for i in range(1, n):
        b.rett(x + w * i / n - 0.02, y, x + w * i / n + 0.02, y + h, "ferro", 2, 0)
    b.rett(x, y + h * 0.5 - 0.02, x + w, y + h * 0.5 + 0.02, "ferro", 2, 0)


def capannone(m, quale):
    """Il retro delle fabbriche: 1 il tetto a denti di sega, 2 il magazzino di mattoni con il serbatoio, 3 la rimessa di lamiera."""
    b = Sera(21, 13 if quale == 2 else 9.5, m, 0.3)
    r = caso(quale, 101)
    if quale == 1:
        b.rett(-9, -0.2, 9, 5.0, "mattone", 4.2, 2)
        for i in range(5):
            x = -9 + 3.6 * i
            b.poli([(x, 5.0), (x, 5.2), (x + 2.9, 7.0), (x + 3.6, 5.2), (x + 3.6, 5.0)], "lamiera", 3.4, 2), b.poli([(x + 2.9, 7.0), (x + 3.6, 5.2), (x + 3.45, 5.2), (x + 2.8, 6.8)], "giallo", 7, 2)
        for i in range(6):
            finestrella(b, -8.3 + 2.9 * i, 2.5, 1.9, 1.5, i in (1, 4), 4)
        b.rett(-0.8, -0.2, 1.2, 2.1, "lamiera", 2.6, 2)
    elif quale == 2:
        b.rett(-8, -0.2, 8, 7.4, "mattone", 4.6, 2), b.rett(-8.2, 7.3, 8.2, 7.7, "cemento", 6, 2)
        for j in range(2):
            for i in range(6):
                finestrella(b, -7.2 + 2.5 * i, 1.0 + 3.0 * j, 1.5, 1.6, r.random() < 0.3)
        for x in (3.2, 4.4, 5.6):
            b.trave((x, 7.6), (4.4 + (x - 4.4) * 0.8, 9.6), 0.12, "ferro", 3)
        b.trave((3.2, 7.8), (5.4, 9.5), 0.06, "ferro", 3), b.trave((5.6, 7.8), (3.4, 9.5), 0.06, "ferro", 3)
        b.rett(3.1, 9.6, 5.7, 11.6, "legno", 5, 2), b.rett(3.1, 9.6, 3.9, 11.6, "legno", 3.4, 0), b.poli([(2.9, 11.6), (4.4, 12.6), (5.9, 11.6)], "lamiera", 4.6, 2)
        for y in (10.1, 10.9):
            b.rett(3.1, y, 5.7, y + 0.07, "ferro", 2, 0)
        b.rett(-6.0, 7.7, -5.2, 10.4, "mattone", 3.6, 2), b.rett(-6.1, 10.3, -5.1, 10.6, "cemento", 5, 2)
    else:
        b.rett(-9.5, -0.2, 9.5, 4.4, "lamiera", 4.4, 2), b.poli([(-9.9, 4.3), (-9.5, 4.9), (0, 6.6), (9.5, 4.9), (9.9, 4.3)], "lamiera", 6, 2)
        if m > 6:
            for i in range(47):
                b.rett(-9.4 + 0.4 * i, 0, -9.3 + 0.4 * i, 4.2, "lamiera", 3.0, 0)
        for x in (-7.5, 1.2):
            b.rett(x, -0.2, x + 4.4, 3.5, "ruggine", 5, 2)
            for i in range(9):
                b.rett(x, 0.35 * i + 0.2, x + 4.4, 0.35 * i + 0.26, "ruggine", 3.4, 0)
        for x in (-6, 0, 6):
            b.tondo(x, 6.4 - 0.14 * abs(x), 0.42, "lamiera", 6.6, 0.5)
    b.sporca("mattone", -1.0, 0.6, 3, 0.66, 2.5), b.sporca("lamiera", -1.0, 0.4, 5, 0.66, 3.0), b.sporca("mattone", 0.8, 0.35, 8, 0.74)
    f = b.finisci(0.05)
    if quale == 1:
        f.scritta("PALOMA BOX", -3.4, 4.2, 0.62, c(NEUTRO, 10))
    elif quale == 2:
        f.rett(-3.8, 3.55, 4.4, 3.95, c(TERRA, 2)), f.scritta("VEGA COLD STORAGE", 0.3, 3.55, 0.44, c(NEUTRO, 11)), f.scritta("VEGA", 4.4, 10.3, 0.5, c(NEUTRO, 12))
    else:
        f.scritta("TRANSIT", 7.4, 2.4, 0.5, c(NEUTRO, 11))
    return f


def casotto(m, _=0):
    """Il casotto delle acque: cemento, porta di ferro, l'asta che misura la piena."""
    b = Sera(4.6, 4.0, m, 0.2)
    b.rett(-1.3, -0.05, 1.3, 2.5, "cemento", 5, 2), b.rett(-1.3, -0.05, -0.75, 2.5, "cemento", 3.6, 0), b.rett(-1.55, 2.5, 1.55, 2.74, "cemento", 7, 2)
    b.rett(-0.30, 0.0, 0.62, 1.95, "petrolio", 4, 2), b.rett(-0.22, 0.95, 0.54, 1.02, "petrolio", 6, 0), b.bullone(0.46, 0.92, 0.05, "cromo", 9)
    b.rett(0.80, 1.35, 1.10, 1.85, "nero", 4, 0), b.rett(-1.9, -0.05, -1.62, 3.7, "bianco", 6, 2)
    b.trave((0.95, 2.74), (0.95, 3.35), 0.06, "ferro", 5), b.poli([(0.70, 3.28), (0.95, 3.45), (1.20, 3.28)], "ferro", 5, 2)
    b.sporca("cemento", -1.2, 0.22, 4, 0.62, 3.0)
    f = b.finisci(0.03)
    for i in range(37):
        f.rett(-1.90, i * 0.1, -1.90 + (0.20 if i % 5 == 0 else 0.11), i * 0.1 + 0.03, NERO if i < 26 else c(LUCI, 3), 1)
    f.tondo(0.95, 3.24, 0.10, c(LUCI, 15)), f.rett(-0.98, 2.08, 0.98, 2.36, c(MARE, 4)), righello(f, "WATER DISTRICT", 0, 2.14, 0.15, c(NEUTRO, 14))
    return a_terra(f, m, -0.3, 1.9, 0.10)


def scolo(m, _=0):
    """La bocca di un collettore nella sponda: anello di cemento, la grata, la colata di ruggine e alghe."""
    b = Sera(3.6, 3.0, m, 0.35)
    b.poli([(-1.5, 0.0), (-1.3, 2.4), (-0.9, 2.7), (0.9, 2.7), (1.3, 2.4), (1.5, 0.0)], "cemento", 5.2, 2)
    b.tondo(0, 1.35, 1.02, "cemento", 7, filo=2), b.tondo(0, 1.35, 0.84, "nero", 1, filo=0)
    for i in range(-3, 4):
        x = i * 0.22
        h = max(0.0, 0.84 ** 2 - x * x) ** 0.5
        b.rett(x - 0.025, 1.35 - h, x + 0.025, 1.35 + h, "ruggine", 6, 0)
    b.poli([(-0.35, 0.56), (0.30, 0.56), (0.52, -0.3), (-0.62, -0.3)], "canna", 2.2, 0), b.poli([(-0.12, 0.52), (0.12, 0.52), (0.20, -0.3), (-0.22, -0.3)], "foglie", 4.4, 0)
    b.sporca("cemento", -1.2, 0.2, 4, 0.62, 3.0)
    return b.finisci(0.03)


COSE = {
    **{f"varco_{q}": (varco, (q,), MISURE[1:]) for q in (80, 90, 100, 110)}, "guardiano": (guardiano, (), MISURE), **{f"limite_{q}": (limite, (q,), MISURE) for q in (80, 90, 100, 110)},
    **{f"metri_{q}": (metri, (q,), MISURE) for q in (200, 400, 800, 1000, 1400, 1600)}, "cartello_archi": (cartello_archi, (), MISURE), "cartello_acqua": (cartello_acqua, (), MISURE), "arrivo": (arrivo, (), MISURE[1:]),
    **{f"crepa_{i}": (crepa, (i,), MISURE) for i in (1, 2, 3)}, "calcinaccio_1": (calcinaccio, (1,), MISURE), "calcinaccio_2": (calcinaccio, (2,), MISURE), "copertone": (copertone, (), MISURE), "carrello": (carrello, (), MISURE),
    "rami": (rami, (), MISURE), "canne": (canne, (), MISURE[1:]), "rete": (rete, (), MISURE[2:]), **{f"capannone_{i}": (capannone, (i,), MISURE[4:]) for i in (1, 2, 3)}, "casotto": (casotto, (), MISURE[1:]), "scolo": (scolo, (), MISURE[2:]),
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
    salva(foglio, P.PAL, P.USCITA / "acquedotto.png")
    righe = ["# nome misura(px/m)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for q in elenco:
        (x, y), (d, ax, ay) = posti[q], fatti[q]
        righe.append(f"{q[0]} {q[1]:g} {x} {y} {d.shape[1]} {d.shape[0]} {ax} {ay}")
    (P.USCITA / "acquedotto.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(COSE)} oggetti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}, {(P.USCITA / 'acquedotto.png').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        C.prova(*sys.argv[2:])
    else:
        main()
