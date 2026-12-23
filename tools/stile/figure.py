#!/usr/bin/env python3
"""Le persone viste da lontano: il pubblico in tribuna, i curiosi al parapetto, chi dà il via.

  python3 tools/stile/figure.py --prova file.png    una tavola di figure a più misure

Misure in metri, come tutto il paesaggio. Ognuno nasce da un numero: corporatura, pelle, capelli, cappello, abiti e gesti. Lo stesso numero dà
sempre la stessa persona, così fra un disegno e l'altro della tribuna chi era seduto si alza e agita le braccia, ma resta lui.
"""
import os
import sys
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, SISTEMA, TERRA, VERDE, c
from pennello import K, Tela, campana, sfuma


def r(*q):
    return [c(*v) for v in q]


PELLI = (r((TERRA, 4), (TERRA, 6), (NUVOLE, 8), (NUVOLE, 11), (NUVOLE, 12), (NUVOLE, 13), (NUVOLE, 14)), r((TERRA, 3), (TERRA, 5), (TERRA, 7), (CIELO, 10), (CIELO, 11), (CIELO, 12), (CIELO, 13)),
         r((TERRA, 2), (TERRA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)), r((TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 5), (LUCI, 6), (LUCI, 7), (LUCI, 8)))
CHIOME = (r((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 4), (ASFALTO, 8), (ASFALTO, 12)), r((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 8)), r((TERRA, 1), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 11)),
          r((TERRA, 3), (PAGLIA, 5), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 13)), r((ASFALTO, 7), (NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 11), (NEUTRO, 13)))


def stoffa(rampa, t):
    return [c(rampa, max(0, t + d)) for d in (-6, -4, -2, 0, 1, 2, 4)]


ABITI = tuple(stoffa(*q) for q in ((LUCI, 3), (MARE, 8), (NEUTRO, 13), (PAGLIA, 10), (CIPRESSO, 8), (CIELO, 7), (TERRA, 8), (ASFALTO, 9), (NEUTRO, 11), (MARE, 6), (NUVOLE, 9), (VERDE, 9), (CIELO, 5), (MARE, 11), (PAGLIA, 7)))
ABITI = (r((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 4), (LUCI, 5)),) + ABITI[1:]          # il rosso ha la sua rampa
PANTALONI = tuple(stoffa(*q) for q in ((MARE, 5), (ASFALTO, 6), (TERRA, 5), (NEUTRO, 7), (PAGLIA, 6), (MARE, 3)))
COPRICAPI = (ABITI[0], ABITI[2], ABITI[3], ABITI[9], ABITI[4])
TESTONE = 1.24          # le teste un po' più grandi del vero: da lontano si legge il viso
CALMI = ("fermo", "fermo", "applaude", "beve", "conserte", "binocolo", "indica", "mento")
ACCESI = ("esulta", "esulta", "pugno", "bandierina", "applaude", "saluta")


class Chi:
    def __init__(self, seme, **k):
        g = np.random.default_rng(seme)
        self.donna = g.random() < 0.45
        self.pelle = PELLI[g.choice(4, p=(0.34, 0.28, 0.2, 0.18))]
        self.capelli = CHIOME[g.choice(5, p=(0.3, 0.28, 0.14, 0.18, 0.10))]
        if self.pelle is PELLI[3]:
            self.capelli = CHIOME[0]
        self.taglio = g.choice(("lungo", "coda", "caschetto", "ricci", "raccolto") if self.donna else ("corto", "ciuffo", "corto", "ricci", "spazzola", "calvo"))
        self.testa = g.choice(("", "", "", "berretto", "paglia", "foulard" if self.donna else "berretto"))
        self.cappello = COPRICAPI[g.integers(len(COPRICAPI))]
        self.occhiali = g.random() < 0.24
        self.barba = not self.donna and g.random() < 0.2
        self.maglia = ABITI[g.integers(len(ABITI))]
        self.sotto = ABITI[g.integers(len(ABITI))]
        self.capo = g.choice(("tinta", "righe", "scollo", "camicia", "giacca", "fascia"))
        self.maniche = self.capo == "giacca" or g.random() < 0.3
        self.pantaloni = PANTALONI[g.integers(len(PANTALONI))]
        self.gonna = self.donna and g.random() < 0.4
        self.robusto = float(np.clip(g.normal(1.0, 0.09), 0.86, 1.22))
        self.alto = float(np.clip(g.normal(0.95 if self.donna else 1.02, 0.045), 0.84, 1.12))
        self.guarda = float(g.choice((-1, 0, 0, 1))) * 0.016
        self.calmo, self.acceso = g.choice(CALMI), g.choice(ACCESI)
        self.__dict__.update(k)


def braccia(posa, l):
    """Gomito e mano, in metri dalla spalla, per il braccio di sinistra (l = -1) o di destra (1)."""
    v = {"fermo": ((0.07, -0.25), (-0.03, -0.43)), "applaude": ((0.08, -0.21), (-0.16, -0.12)), "conserte": ((0.09, -0.24), (-0.26, -0.19)), "esulta": ((0.10, 0.20), (0.05, 0.47)), "tasca": ((0.09, -0.26), (0.0, -0.47)),
         "penzola": ((0.055, -0.28), (0.05, -0.54)), "fianchi": ((0.17, -0.22), (-0.01, -0.36))}
    if posa in v:
        return v[posa]
    uno = {"beve": ((0.10, -0.22), (-0.08, 0.02)), "pugno": ((0.12, 0.16), (0.08, 0.44)), "bandierina": ((0.12, 0.13), (0.16, 0.40)), "saluta": ((0.16, 0.02), (0.20, 0.30)), "indica": ((0.22, 0.02), (0.46, 0.10)), "mento": ((0.06, -0.24), (-0.14, 0.02)), "binocolo": ((0.15, -0.08), (-0.10, 0.20)), "via": ((0.15, 0.15), (0.36, 0.38))}
    if posa == "binocolo" or l > 0:
        return uno[posa]
    return v["fermo"]


def testa(q, P, s, h, x, y, posa):
    """Il centro del viso è (x, y)."""
    a, b = 0.082 * (0.96 if h.donna else 1.02), 0.118
    g = h.guarda
    lunghi = h.taglio in ("lungo", "coda", "caschetto") and h.donna
    if lunghi or h.taglio == "ricci":          # i capelli dietro
        if h.taglio == "ricci":
            for i in range(9):
                t = pi * (-0.12 + 1.24 * i / 8)
                q.posa(q.tondo(*P(x + 0.105 * cos(t), y + 0.03 + 0.115 * sin(t)), 0.05 * s), "capelli", 1.0 + 1.2 * cos(t))
        elif h.taglio == "coda":
            q.posa(q.tondo(*P(x - 0.11, y + 0.02), 0.045 * s, 0.085 * s, 0.5), "capelli", 1.2)
        else:
            giu = 0.23 if h.taglio == "lungo" else 0.12
            m = q.forma(*(P(x + u, y + v) for u, v in ((-0.10, 0.09), (-0.125, -0.02), (-0.13, -giu), (-0.04, -giu - 0.02), (0.05, -giu - 0.02), (0.125, -giu), (0.12, -0.02), (0.10, 0.09), (0, 0.15))))
            q.posa(m, "capelli", 1.0 + 1.6 * np.clip((q.x - P(x, y)[0]) / (0.13 * s), -0.4, 1))
    q.posa(q.tondo(*P(x - a * 0.98, y - 0.005), 0.018 * s, 0.028 * s), "pelle", 1.6) if not lunghi else None
    m = q.forma(*(P(x + u * a, y + v * b) for u, v in ((-0.92, 0.55), (-1.0, 0.0), (-0.82, -0.52), (-0.34, -0.96), (0.30, -0.97), (0.80, -0.54), (0.98, 0.0), (0.92, 0.55), (0.0, 1.0))))
    z = q.gonfia(m, a * s * 0.95, a * s * 0.9, 0.012 * s)
    l, _ = q.luce(z, giro=0.35)
    q.posa(m, "pelle", 1.4 + 4.4 * l), q.ombra_di(m, -0.006 * s, 0.03 * s, 0.012 * s, 2.0, "pelle")
    if s > 13:                                 # i lineamenti
        ox, oy = P(x + g, y)
        if h.barba:
            q.posa(q.forma(*(P(x + u * a, y + v * b) for u, v in ((-0.98, 0.0), (-0.6, -0.36), (0.0, -0.30), (0.6, -0.36), (0.96, 0.0), (0.8, -0.6), (0.3, -1.05), (-0.34, -1.04), (-0.84, -0.58)))), "capelli", 1.4)
        if posa == "binocolo":
            pass
        elif h.occhiali:
            for d in (-1, 1):
                q.posa(q.tondo(ox + d * 0.036 * s, oy - 0.012 * s, 0.031 * s, 0.022 * s), "nero", 0.8), q.posa(q.tondo(ox + (d * 0.036 + 0.010) * s, oy - 0.018 * s, 0.009 * s), "nero", 4.0) if s > 30 else None
            q.posa((np.abs(q.y - oy + 0.018 * s) < max(0.35, 0.006 * s)) & (np.abs(q.x - ox) < 0.07 * s), "nero", 0.8)
        else:
            for d in (-1, 1):
                if s > 42:
                    q.posa(q.tondo(ox + d * 0.034 * s, oy - 0.008 * s, 0.020 * s, 0.012 * s), "bianco", 4.4)
                q.posa(q.tondo(ox + (d * 0.034 + 0.003) * s, oy - 0.008 * s, max(0.46, 0.010 * s), max(0.62, 0.015 * s)), "nero", 0.4)
                q.tratto([(ox + (d * 0.034 - 0.022) * s, oy - 0.032 * s), (ox + (d * 0.034 + 0.022) * s, oy - 0.034 * s)], max(0.7, 0.010 * s), "capelli" if s > 30 else "pelle", 1.0)
        q.tratto([(ox + 0.004 * s, oy + 0.002 * s), (ox + 0.010 * s, oy + 0.032 * s)], max(0.6, 0.012 * s), "pelle", 5.4), q.tratto([(ox - 0.014 * s, oy + 0.038 * s), (ox + 0.014 * s, oy + 0.040 * s)], max(0.6, 0.008 * s), "pelle", 1.2)
        by = oy + 0.064 * s
        if posa in ("esulta", "pugno", "bandierina", "saluta"):          # la bocca aperta di chi urla
            q.posa(q.tondo(ox + 0.002 * s, by, max(0.9, 0.028 * s), max(0.7, 0.020 * s)), "bocca", 0.6)
            q.posa(q.tondo(ox + 0.002 * s, by - 0.008 * s, max(0.7, 0.022 * s), max(0.35, 0.007 * s)), "bianco", 6)
        else:
            q.tratto([(ox - 0.024 * s, by), (ox, by + 0.004 * s), (ox + 0.026 * s, by - 0.004 * s)], max(0.75, 0.012 * s), "bocca", 1.8 if h.donna else 0.8)
    # i capelli davanti, o il cappello
    cx, cy = P(x, y)
    def calotta(giu, su, largo=1.10, mat="capelli", tono=1.2, forte=2.6):
        k = q.forma(*(P(x + u * a * largo, y + v) for u, v in ((-1, giu), (-1.02, 0.05), (-0.72, su * 0.86), (0, su), (0.72, su * 0.86), (1.02, 0.05), (1, giu), (0.86, 0.045), (0.3, 0.066), (-0.35, 0.062), (-0.86, 0.04))))
        z = q.gonfia(k, 0.05 * s, 0.05 * s, 0.01 * s)
        l, n = q.luce(z, giro=0.3)
        q.posa(k, mat, tono + forte * l)
        return k
    if h.testa == "berretto":
        calotta(-0.02, 0.10)
        k = q.forma(*(P(x + u, y + v) for u, v in ((-0.092, 0.045), (-0.090, 0.10), (-0.05, 0.142), (0.01, 0.15), (0.06, 0.137), (0.092, 0.10), (0.094, 0.05), (0, 0.062))))
        l, _ = q.luce(q.gonfia(k, 0.07 * s, 0.07 * s, 0.01 * s), giro=0.3)
        q.posa(k, "cappello", 1.4 + 4.4 * l)
        q.posa(q.forma(*(P(x + u + g * 2, y + v) for u, v in ((-0.075, 0.052), (0.0, 0.066), (0.085, 0.056), (0.11, 0.036), (0.02, 0.040), (-0.085, 0.034)))), "cappello", 1.6)
        q.tocca(-1.4 * campana((q.y - cy + 0.022 * s) / (0.018 * s)), "pelle", np.abs(q.x - cx) < 0.09 * s)
    elif h.testa == "paglia":
        calotta(-0.02, 0.10)
        q.posa(q.tondo(cx, cy - 0.062 * s, 0.175 * s, 0.034 * s), "oro", 1.8 + 1.6 * np.clip((q.x - cx) / (0.16 * s), -0.6, 1))
        k = q.forma(*(P(x + u, y + v) for u, v in ((-0.088, 0.066), (-0.076, 0.15), (0, 0.166), (0.076, 0.15), (0.088, 0.066))))
        q.posa(k, "oro", 2.6 + 1.6 * np.clip((q.x - cx) / (0.08 * s), -1, 1)), q.posa(k & (q.y > cy - 0.088 * s), "cappello", 2.0)
        q.tocca(-1.6 * campana((q.y - cy + 0.012 * s) / (0.022 * s)), "pelle", np.abs(q.x - cx) < 0.09 * s)
    elif h.testa == "foulard":
        k = calotta(-0.03, 0.134, 1.14, "cappello", 1.4, 3.8)
        if s > 30:
            for i in range(7):
                q.posa(k & q.tondo(cx + (-0.07 + 0.024 * i) * s, cy - (0.082 + 0.026 * (i % 2)) * s, 0.0075 * s), "bianco", 5)
    elif h.taglio == "calvo":
        q.tocca(1.4 * campana(np.hypot(q.x - cx - 0.03 * s, q.y - cy + 0.085 * s) / (0.02 * s)), "pelle"), [q.posa(q.tondo(cx + d * a * 0.98 * s, cy - 0.02 * s, 0.014 * s, 0.035 * s), "capelli", 1.6 + d) for d in (-1, 1)]
    elif h.taglio == "ciuffo":
        calotta(-0.015, 0.128), q.ciocca([P(x - 0.075, y + 0.075), P(x - 0.02, y + 0.15), P(x + 0.07, y + 0.145), P(x + 0.105, y + 0.09)], 0.062 * s, "capelli", 2.0, rilievo=2.4)
    elif h.taglio == "spazzola":
        q.posa(q.forma(*(P(x + u, y + v) for u, v in ((-0.086, 0.02), (-0.088, 0.13), (0.086, 0.136), (0.088, 0.03), (0.07, 0.06), (-0.07, 0.056))), dritta=True), "capelli", 1.4 + 2.0 * np.clip((cy - q.y) / (0.13 * s), 0, 1))
    elif h.taglio == "ricci":
        for i in range(8):
            t = pi * (0.02 + 0.96 * i / 7)
            q.posa(q.tondo(*P(x + 0.088 * cos(t), y + 0.055 + 0.085 * sin(t)), 0.042 * s), "capelli", 1.6 + 1.6 * cos(t) + 0.5 * (i % 2))
    elif h.taglio == "raccolto":
        q.posa(q.tondo(*P(x - 0.01, y + 0.165), 0.052 * s, 0.045 * s), "capelli", 2.2 + 1.4 * np.clip((q.x - cx) / (0.05 * s), -1, 1)), calotta(-0.01, 0.132)
    else:
        calotta(-0.03 if h.donna else -0.012, 0.136 if h.donna else 0.130)
    if s > 24 and h.testa in ("", None) and h.taglio not in ("calvo",):          # il lustro
        q.tratto([P(x + 0.0, y + 0.118), P(x + 0.045, y + 0.108), P(x + 0.075, y + 0.080)], max(0.8, 0.014 * s), "capelli", 3.8, su="capelli", sfila=(0.3, 0.3))


def braccio(q, P, s, h, l, sx, sy, posa, mani=True):
    (ex, ey), (hx, hy) = braccia(posa, l)
    A, E, M = (sx * l, sy), (sx * l + ex * l, sy + ey), (sx * l + hx * l, sy + hy)
    w = 0.092 * (0.86 if h.donna else 1.0) * h.robusto ** 0.5
    def pezzo(punti, w0, w1, mat, base):
        fin, k, u, t, (tx, ty) = q.nastro([P(*v) for v in punti], lambda v: (w0 + (w1 - w0) * v) * s / 2, 5)
        d = (-ty * u) * 0.62 - tx * u * 0.5 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.6
        q.m[fin][k], q.t[fin][k] = q.nomi.index(mat), (base + 3.2 * np.clip(d, -0.2, 1) + (0.4 if l > 0 else -0.7))[k]
    nudo = not h.maniche
    def meta(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    pezzo([A, meta(A, E, 0.55), E, meta(E, M, 0.5), M], w, w * 0.66, "pelle" if nudo else "maglia", 1.9)
    pezzo([A, meta(A, E, 0.62 if nudo else 1)], w * 1.12, w * 1.06, "maglia", 2.0)
    if mani:
        q.posa(q.tondo(*P(*M), 0.040 * s, 0.046 * s), "pelle", 3.0 + 1.0 * l)
    return M


def busto(q, P, s, h, y, alto=0.50):
    """Dalla vita alle spalle. y: la vita."""
    v, sp = 0.140 * h.robusto * (0.90 if h.donna else 1.06), 0.186 * (0.90 if h.donna else 1.06) * h.robusto ** 0.6
    pt = [(-v, 0), (-v * (0.92 if h.donna else 1.0), 0.16), (-sp * 0.96, 0.33), (-sp, alto - 0.085), (-sp * 0.72, alto - 0.028), (-0.055, alto), (0.055, alto), (sp * 0.72, alto - 0.028), (sp, alto - 0.085), (sp * 0.96, 0.33), (v * (0.92 if h.donna else 1.0), 0.16), (v, 0)]
    m = q.forma(*(P(a, y + b) for a, b in pt))
    z = q.gonfia(m, 0.13 * s, 0.12 * s, 0.02 * s)
    x0, y0 = P(0, y)
    if h.donna:
        for d in (-1, 1):
            z += 0.030 * s * campana(np.hypot((q.x - x0 - d * 0.068 * s) / (0.050 * s), (q.y - y0 + 0.305 * s) / (0.048 * s)))
    else:
        z += 0.014 * s * campana((q.y - y0 + 0.33 * s) / (0.07 * s))
    z += 0.012 * s * campana(((q.x - x0) * 0.8 + (q.y - y0 + 0.10 * s) * 0.6) / (0.016 * s)) * (s > 28)          # una piega
    l, _ = q.luce(z, giro=0.25)
    luce = 1.0 + 4.6 * l
    q.posa(m, "maglia", luce)
    yy, xx = (y0 - q.y) / s, (q.x - x0) / s
    if h.capo == "righe":
        q.posa(m & ((yy * 1.0) % 0.105 < 0.040) & (yy > 0.03) & (yy < 0.43), "sotto", luce)
    elif h.capo == "fascia":
        q.posa(m & (np.abs(yy - 0.30) < 0.045), "sotto", luce)
    elif h.capo in ("giacca", "camicia"):
        apre = 0.034 + (0.052 if h.capo == "giacca" else 0.012) * np.clip((yy - 0.12) / 0.36, 0, 1)
        q.posa(m & (np.abs(xx) < apre) if h.capo == "giacca" else m & (np.abs(xx) < 0.05 * np.clip((yy - 0.33) / 0.15, 0, 1)), "sotto" if h.capo == "giacca" else "pelle", luce + (0.4 if h.capo == "giacca" else -0.6))
        for d in (-1, 1):
            q.posa(q.forma(*(P(a * d, y + b) for a, b in ((0.040, alto + 0.008), (0.098, alto - 0.040), (0.050, alto - 0.13), (0.026, alto - 0.10))), dritta=True), "maglia", 4.6 if d > 0 else 2.0)
        if s > 40 and h.capo == "camicia":
            q.posa(m & (np.abs(xx) < 0.006) & (yy < 0.36), "maglia", 1.0)
            for i in range(4):
                q.posa(q.tondo(x0 + 0.016 * s, y0 - (0.06 + 0.09 * i) * s, 0.0075 * s), "bianco", 5)
    elif h.capo == "scollo":
        q.posa(m & ((xx / 0.075) ** 2 + ((yy - alto) / 0.115) ** 2 < 1), "pelle", luce - 0.4)
    return m, sp


def gambe(q, P, s, h, y):
    if h.gonna:
        for d in (-1, 1):
            fin, k, u, t, _ = q.nastro([P(0.062 * d, 0.46), P(0.066 * d, 0.27), P(0.058 * d, 0.05)], lambda v: (0.105 - 0.052 * v + 0.020 * campana((v - 0.42) / 0.16)) * s / 2)
            q.m[fin][k], q.t[fin][k] = q.nomi.index("pelle"), (3.0 + 1.5 * u + 0.5 * d)[k]
        m = q.forma(*(P(a, b) for a, b in ((-0.13, y + 0.03), (-0.20, 0.62), (-0.225, 0.44), (0.0, 0.415), (0.225, 0.44), (0.20, 0.62), (0.13, y + 0.03))))
        x0 = P(0, 0)[0]
        q.posa(m, "pantaloni", 3.4 + 2.0 * (q.x - x0) / (0.2 * s) + 0.8 * np.sin((q.x - x0) / (0.022 * s + (0 if s > 1 else 1))) * (s > 24))
    else:
        for d in (-1, 1):
            largo = 0.172 * h.robusto ** 0.5
            fin, k, u, t, _ = q.nastro([P(0.074 * d, y + 0.05), P(0.088 * d, 0.62), P(0.086 * d, 0.40), P(0.094 * d, 0.05)], lambda v: (largo - 0.062 * min(1, v * 1.1) + 0.012 * campana((v - 0.5) / 0.08)) * s / 2)
            tono = 3.0 + 1.7 * -u * -1 + 0.6 * d - 0.7 * campana((t - 0.52) / 0.03) * (s > 28)
            q.m[fin][k], q.t[fin][k] = q.nomi.index("pantaloni"), tono[k]
        q.tocca(-1.6 * campana((q.x - P(0, 0)[0]) / (0.012 * s)), "pantaloni", q.y > P(0, y - 0.05)[1])
        q.tocca(-1.2 * campana((q.y - P(0, y)[1] - 0.03 * s) / (0.03 * s)), "pantaloni")
    for d in (-1, 1):
        q.posa(q.forma(*(P((0.085 + a) * d, b) for a, b in ((-0.045, 0.075), (-0.05, 0.0), (0.075, 0.0), (0.07, 0.04), (0.035, 0.078)))), "nero", 1.2 + 0.9 * (d > 0)), q.posa(q.forma(*(P((0.085 + a) * d, b) for a, b in ((-0.05, 0.014), (-0.05, 0.0), (0.078, 0.0), (0.076, 0.014))), dritta=True), "bianco", 2.0 + (d > 0)) if s > 30 else None


def oggetti(q, P, s, h, posa, M):
    x, y = M
    if posa == "beve":
        k = q.forma(*(P(x + a, y + b) for a, b in ((-0.036, 0.075), (0.036, 0.075), (0.026, -0.045), (-0.026, -0.045))), dritta=True)
        q.posa(k, "bianco", 5.0), q.posa(k & (np.abs(q.y - P(0, y + 0.02)[1]) < 0.022 * s), "cappello", 3.0), q.tratto([P(x + 0.01, y + 0.07), P(x + 0.03, y + 0.15)], max(0.7, 0.012 * s), "cappello", 4)
        q.posa(q.tondo(*P(x + 0.012, y - 0.008), 0.034 * s, 0.028 * s), "pelle", 4.0)
    elif posa == "bandierina":
        q.tratto([P(x - 0.02, y - 0.06), P(x + 0.10, y + 0.34)], max(0.8, 0.018 * s), "oro", 3.0)
        a, b = (x + 0.035, y + 0.13), (x + 0.10, y + 0.34)
        q.posa(q.forma(P(*a), P(*b), P(x + 0.42, y + 0.17), dritta=True), "cappello", 3.4 + 0.02 * (q.x - P(x, 0)[0])), q.posa(q.tondo(*P(x + 0.15, y + 0.215), 0.034 * s), "bianco", 5)
    elif posa == "binocolo":
        for d in (-1, 1):
            q.posa(q.tondo(*P(d * 0.044 + h.guarda, y + 0.0), 0.044 * s, 0.038 * s), "nero", 1.6 + d), q.posa(q.tondo(*P(d * 0.044 + h.guarda, y), 0.024 * s), "nero", 4.6)


@lru_cache(4096)
def figura(s, seme, posa="", intera=False, speciale=""):
    """(disegno, ancora_x, ancora_y): l'ancora è ai piedi, o alla vita di chi è seduto."""
    h = Chi(seme)
    if speciale == "mossiere":
        h = Chi(5, donna=False, pelle=PELLI[1], capelli=CHIOME[1], taglio="corto", testa="berretto", cappello=ABITI[0], occhiali=True, barba=False, maglia=stoffa(NEUTRO, 12), sotto=ABITI[7], capo="tinta", maniche=False, pantaloni=stoffa(ASFALTO, 7), gonna=False, robusto=1.04, alto=1.03, guarda=0.0)
    elif speciale == "cronometrista":
        h = Chi(seme, maglia=stoffa(NEUTRO, 12), sotto=ABITI[0], capo="camicia", testa="berretto", cappello=ABITI[1])
    posa = posa or h.calmo
    u = s * h.alto
    w, hh = int(1.5 * s) + 7, int((2.62 if intera else 1.62) * s) + 7
    q = Tela(w, hh, dict(pelle=h.pelle, capelli=h.capelli, maglia=h.maglia, sotto=h.sotto, pantaloni=h.pantaloni, cappello=h.cappello, nero=r((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 6), (ASFALTO, 11), (CROMO, 11)),
                       bianco=r((ASFALTO, 11), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15)), bocca=r((TERRA, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3)), oro=r((TERRA, 4), (PAGLIA, 6), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13), (PAGLIA, 14))))
    ax, ay = w // 2, hh - 3
    P = lambda a, b: (ax + a * u, ay - b * u)
    y = 0.86 if intera else 0.0
    if intera:
        gambe(q, P, u, h, y)
    if posa in ("esulta", "pugno", "bandierina", "saluta", "indica", "via"):          # le braccia alzate stanno dietro alla testa
        prima = True
    else:
        prima = False
    gx, gy = P(0, y + 0.47)
    m = None
    def braccia_():
        fine = None
        for l in (-1, 1):
            fine = braccio(q, P, u, h, l, 0.172 * (0.90 if h.donna else 1.06) * h.robusto ** 0.6, y + 0.415, posa) if l > 0 else (braccio(q, P, u, h, l, 0.172 * (0.90 if h.donna else 1.06) * h.robusto ** 0.6, y + 0.415, posa), fine)[1]
        return fine
    if prima:
        fine = braccia_()
    m, _ = busto(q, P, u, h, y)
    if speciale == "mossiere":                 # la cravatta, la cintura, la tasca con le penne
        q.posa(q.forma(*(P(a, y + b) for a, b in ((-0.014, 0.47), (0.014, 0.47), (0.024, 0.20), (0.0, 0.15), (-0.024, 0.20))), dritta=True), "nero", 1.6 + 0.10 * (q.x - ax)), q.posa(q.tondo(*P(0, y + 0.468), 0.021 * u), "nero", 2.4)
        q.posa(m & (q.y > P(0, y + 0.035)[1]), "nero", 1.0), q.posa(q.tondo(*P(0, y + 0.018), 0.022 * u, 0.017 * u), "oro", 4)
        q.posa(q.forma(*(P(a, y + b) for a, b in ((0.055, 0.36), (0.125, 0.36), (0.12, 0.27), (0.06, 0.27))), dritta=True), "maglia", 3.0), q.posa(q.forma(*(P(a, y + b) for a, b in ((0.075, 0.385), (0.085, 0.385), (0.085, 0.33), (0.075, 0.33))), dritta=True), "cappello", 3)
    # collo e testa
    q.posa(q.forma(*(P(a, y + b) for a, b in ((-0.052, 0.60), (-0.056, 0.52), (-0.085, 0.488), (0.0, 0.455), (0.085, 0.488), (0.056, 0.52), (0.052, 0.60)))), "pelle", 2.4 + 1.2 * np.clip((q.x - ax) / (0.05 * u), -1, 1)) if speciale != "mossiere" else q.posa(q.forma(*(P(a, y + b) for a, b in ((-0.044, 0.60), (-0.050, 0.49), (0.050, 0.49), (0.044, 0.60)))), "pelle", 1.8)
    g = u * TESTONE
    cx, cy = P(0.0, y + 0.672)
    testa(q, lambda a, b: (cx + a * g, cy - b * g), g, h, 0.0, 0.0, posa)
    if speciale == "mossiere":                 # la cuffia, per sentire la torre
        Q = lambda a, b: (cx + a * g, cy - b * g)
        q.tratto([Q(-0.09, 0.015), Q(-0.075, 0.115), Q(0, 0.163), Q(0.075, 0.115), Q(0.09, 0.015)], max(0.8, 0.022 * u), "nero", 3.0)
        for d in (-1, 1):
            q.posa(q.tondo(*Q(d * 0.092, 0.005), 0.030 * u, 0.046 * u), "nero", 1.6 + 1.4 * (d > 0))
        q.tratto([Q(-0.09, -0.02), Q(-0.07, -0.07), Q(-0.030, -0.067)], max(0.7, 0.012 * u), "nero", 2.4)
    if not prima:
        fine = braccia_()
    oggetti(q, P, u, h, posa, fine)
    if speciale == "mossiere":                 # la tavoletta con l'ordine di partenza
        t = q.forma(*(P(a, y + b) for a, b in ((-0.30, 0.03), (-0.115, 0.075), (-0.065, -0.155), (-0.25, -0.20))), dritta=True)
        q.posa(t, "oro", 1.4), q.posa(q.forma(*(P(a, y + b) for a, b in ((-0.284, 0.015), (-0.13, 0.055), (-0.086, -0.142), (-0.240, -0.18))), dritta=True), "bianco", 4.6)
        for i in range(4):
            q.tratto([P(-0.262 + 0.010 * i, y - 0.018 - 0.042 * i), P(-0.142 + 0.010 * i, y + 0.012 - 0.042 * i)], max(0.6, 0.008 * u), "nero", 3.4)
        q.posa(q.tondo(*P(-0.205, y + 0.048), 0.030 * u, 0.014 * u), "nero", 4), q.posa(q.tondo(*P(-0.275, y - 0.09), 0.030 * u, 0.040 * u), "pelle", 2.6)
    a = q.pixel({"": 0.25, "pelle": 0.3}, lambda nome, rampa, sole: rampa[2 if sole else 0] if nome not in ("bianco",) else rampa[1])
    return a, ax, ay


TAGLIE = [3 * 2 ** (i / 6) for i in range(33)]          # le figure si disegnano a passi di misura del 12%, così tornano utili più volte


@lru_cache(4096)
def _una(*q):
    """Come figura(), ma i processi che lavorano insieme si passano i disegni già fatti nella cartella FIGURE_FATTE."""
    dove = os.environ.get("FIGURE_FATTE")
    if not dove:
        return figura(*q)
    f = Path(dove) / ("_".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in q) + ".npz")
    if f.exists():
        with np.load(f) as d:
            return d["a"], int(d["ax"]), int(d["ay"])
    a, ax, ay = figura(*q)
    prova = f.with_suffix(f".{os.getpid()}.npz")
    np.savez(prova, a=a, ax=ax, ay=ay), prova.rename(f)          # il nome buono compare solo a lavoro finito
    return a, ax, ay


def metti(f, x, y, s, *chi, **come):
    """Incolla una figura su un Foglio: x, y in metri."""
    from PIL import Image
    s = min(TAGLIE, key=lambda v: abs(np.log(v / s)))
    a, ax, ay = _una(s, *chi, **come)
    X, Y = f.p(x, y)
    f.im.paste(Image.fromarray(a), (round(X) - ax, round(Y) - ay), Image.fromarray(((a > 0) * 255).astype(np.uint8)))


if __name__ == "__main__":
    from PIL import Image

    from paesaggio import PAL
    t = np.full((620, 960), c(CIELO, 3), np.uint8)
    BASE = 262
    def posa(z, x, y):
        a, ax, ay = z
        g = t[y - ay : y - ay + a.shape[0], x - ax : x - ax + a.shape[1]]
        a = a[: g.shape[0], : g.shape[1]]
        g[a > 0] = a[a > 0]
    for i, p in enumerate(("penzola", "via")):
        posa(figura(96, 5, p, True, "mossiere"), 90 + i * 140, BASE), posa(figura(48, 5, p, True, "mossiere"), 340 + i * 80, BASE), posa(figura(24, 5, p, True, "mossiere"), 480 + i * 40, BASE), posa(figura(12, 5, p, True, "mossiere"), 560 + i * 24, BASE)
    for i in range(8):
        posa(figura(68, 100 + i, "", True), 620 + (i % 4) * 90, BASE) if i < 4 else posa(figura(68, 100 + i, Chi(100 + i).acceso, True), 620 + (i % 4) * 90, 440)
    for i in range(14):
        posa(figura(48, 200 + i), 30 + i * 40, 330), posa(figura(48, 200 + i, Chi(200 + i).acceso), 30 + i * 40, 430)
    for i in range(30):
        posa(figura(34, 300 + i), 20 + i * 30, 500), posa(figura(24, 300 + i), 20 + i * 22, 545), posa(figura(17, 300 + i), 20 + i * 16, 580), posa(figura(8.5, 300 + i), 560 + i * 9, 580), posa(figura(12, 300 + i), 560 + i * 12, 560)
    Image.fromarray(PAL[t]).resize((1920, 1240), 0).save(sys.argv[2])
