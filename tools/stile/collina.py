#!/usr/bin/env python3
"""Sprite della Collina, i pozzi sopra la città all'ora blu: pompe a bilanciere, torri, serbatoi, erba secca, il chiosco dei panini e la gente seduta sui cofani.

  python3 tools/stile/collina.py                           rifà data/sprite/collina.png/.fgl
  python3 tools/stile/collina.py --prova file.png          una tavola con tutto su un cielo di prova; poi, se si vuole, la misura e i nomi
  python3 tools/stile/collina.py --tavola file.png         ogni disegno al suo gradino più grande utile

Il sole è appena sceso: tutto è freddo, blu e viola, e da destra arriva un ultimo filo arancio che accende solo gli orli. Le lampade fanno la luce calda.
Ogni pezzo di un oggetto ha il suo numero: smussi, ombre e filo di luce si decidono alla fine, sul confine fra un pezzo e l'altro. Le marche sono inventate.
"""
import sys
from math import acos, atan2, cos, hypot, pi, sin

import numpy as np
from PIL import Image, ImageDraw


import figure as F
import paesaggio as P
import passo as S
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, MISURE, NEUTRO, NUVOLE, PAGLIA, PAL, SISTEMA, TERRA, VERDE, VETRO, Foglio, c
from passo import OMBRA, Bozza, caso, ombra_a_terra, pulisci, righello, rumore, scala

USCITA = P.USCITA
VIETATI = np.zeros(256, bool)                # vernici: cambiano con l'auto
VIETATI[192:240] = True

# ogni materia: la scala dal buio alla luce fredda del cielo, e le tre tinte del filo di sole
FILO = scala((TERRA, 7, 9, 12))
MATERIE = {
    "ferro": (scala((SISTEMA, 6), (ASFALTO, 1, 2, 4, 5, 7, 9, 11, 13, 14)), FILO),
    "petrolio": (scala((CIPRESSO, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9)), FILO),
    "ruggine": (scala((SISTEMA, 6), (TERRA, 0, 1, 2, 3, 4, 5, 6, 7, 8)), scala((TERRA, 8, 10, 12))),
    "rosso": (scala((TERRA, 0), (LUCI, 0), (TERRA, 1), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)), scala((LUCI, 5), (CIELO, 11), (PAGLIA, 11))),
    "giallo": (scala((TERRA, 1, 3, 4), (PAGLIA, 4, 5, 6, 8, 9, 10, 11)), scala((PAGLIA, 9, 11, 13))),
    "legno": (scala((SISTEMA, 6), (NEUTRO, 0, 1), (TERRA, 1), (NEUTRO, 3, 4, 5, 6, 7, 8)), FILO),
    "legno_scuro": (scala((SISTEMA, 6), (ASFALTO, 1), (NEUTRO, 1), (TERRA, 0, 1), (NEUTRO, 3), (TERRA, 3), (NEUTRO, 4, 5, 6)), FILO),
    "cemento": (scala((ASFALTO, 3, 5), (NEUTRO, 4), (ASFALTO, 8), (NEUTRO, 5, 6), (ASFALTO, 12), (NEUTRO, 7, 8, 9)), scala((LUCI, 10, 11, 13))),
    "crema": (scala((NEUTRO, 3, 4, 5, 6), (ASFALTO, 12), (NEUTRO, 7, 8, 9, 10, 11)), scala((LUCI, 11, 12, 14))),
    "cromo": (scala((SISTEMA, 6), (CROMO, 1, 3, 5, 6, 7, 8, 9, 10, 11)), scala((LUCI, 11, 13, 15))),
    "terreno": (scala((ASFALTO, 1), (NEUTRO, 1, 2), (TERRA, 0, 1, 2, 3, 4, 5, 6)), FILO),
    "lontano": (scala((ASFALTO, 1, 2, 3), (CIELO, 0), (ASFALTO, 6), (CIELO, 1, 2, 3, 4, 5)), FILO),
    "erba": (scala((ASFALTO, 2), (NEUTRO, 2), (NUVOLE, 0), (NEUTRO, 4), (NUVOLE, 2), (TERRA, 5), (TERRA, 7), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11)), scala((PAGLIA, 9, 11, 13))),
    "salvia": (scala((CIPRESSO, 0, 1, 2, 4), (MARE, 4), (CIPRESSO, 6), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 11)), scala((TERRA, 9), (PAGLIA, 10, 12))),
    "foglie": (scala((SISTEMA, 6), (CIPRESSO, 1, 2, 3, 4, 5, 6, 7, 8), (VERDE, 9)), scala((TERRA, 8), (PAGLIA, 9, 11))),
    "nero": (scala((SISTEMA, 6), (ASFALTO, 0, 1, 2, 3, 4, 5, 6, 7, 8)), FILO),
}
N_FILO = np.array([v[1] for v in MATERIE.values()], np.uint8)


# ------------------------------------------------------------------------------------------------------------------------- gli attrezzi della mano

class Sera(Bozza):
    """Una bozza dove ogni pezzo ha il suo numero. Alla fine: dorso chiaro in alto, buio sotto e a sinistra, il filo arancio sugli orli che guardano a destra."""

    def __init__(self, larga, alta, m, sotto=0.15):
        super().__init__(larga, alta, m, sotto, **{k: v[0] for k, v in MATERIE.items()})
        self.n = Image.new("I", (self.w, self.h), 0)
        self.dn, self.conto = ImageDraw.Draw(self.n), 0
        self.rng = np.random.default_rng(1)

    def pezzo(self, filo=1):
        """Da qui in poi un pezzo nuovo. `filo`: 0 mai arancio, 1 solo contro il vuoto, 2 anche contro quello che ha dietro, 3 niente smusso."""
        self.conto += 1
        self._id = self.conto * 4 + filo
        return self

    def poli(self, punti, mat, tono, filo=1, stesso=False):
        if not stesso:
            self.pezzo(filo)
        super().poli(punti, mat, tono), self.dn.polygon([self.p(*v) for v in punti], fill=self._id)

    def linea(self, punti, mat, tono, s=0.0, filo=1, stesso=False):
        if not stesso:
            self.pezzo(filo)
        super().linea(punti, mat, tono, s), self.dn.line([self.p(*v) for v in punti], fill=self._id, width=max(1, round(s * self.m)))

    def tondo(self, x, y, r, mat, tono, ry=None, filo=1, stesso=False):
        if not stesso:
            self.pezzo(filo)
        super().tondo(x, y, r, mat, tono, ry)
        (X, Y), a, b_ = self.p(x, y), r * self.m, (ry or r) * self.m
        self.dn.ellipse([X - a, Y - b_, X + a, Y + b_], fill=self._id)

    def rett(self, x0, y0, x1, y1, mat, tono, filo=1, stesso=False):
        """Allineato ai pixel, mai più sottile di uno."""
        if not stesso:
            self.pezzo(filo)
        (a, b_), (d, e) = self.p(x0, y1), self.p(x1, y0)
        X0, Y0 = round(a), round(b_)
        q = [X0, Y0, max(X0, round(d) - 1), max(Y0, round(e) - 1)]
        self.dq.rectangle(q, fill=self.nomi.index(mat)), self.dt.rectangle(q, fill=float(tono)), self.dn.rectangle(q, fill=self._id)

    def trave(self, a, b_, s, mat, tono, filo=1, coda=None):
        """Un'asta da un punto all'altro, larga `s` metri; `coda`: quanto è larga in fondo."""
        coda = s if coda is None else coda
        if max(s, coda) * self.m < 1.7:
            return self.linea([a, b_], mat, tono, 0, filo)
        l = hypot(b_[0] - a[0], b_[1] - a[1]) or 1
        nx, ny = -(b_[1] - a[1]) / l / 2, (b_[0] - a[0]) / l / 2
        self.poli([(a[0] + nx * s, a[1] + ny * s), (b_[0] + nx * coda, b_[1] + ny * coda), (b_[0] - nx * coda, b_[1] - ny * coda), (a[0] - nx * s, a[1] - ny * s)], mat, tono, filo)

    def cavo(self, a, b_, cala, mat="ferro", tono=2, s=0.0, passi=14):
        """Un filo che pende fra due punti."""
        self.linea([(a[0] + (b_[0] - a[0]) * q, a[1] + (b_[1] - a[1]) * q - cala * 4 * q * (1 - q)) for q in (i / passi for i in range(passi + 1))], mat, tono, s, 0)

    def bullone(self, x, y, r=0.035, mat="ferro", tono=6):
        if r * self.m >= 0.9:
            self.tondo(x, y, r, mat, tono, filo=0)

    def sporca(self, mat, quanto, passo, seme, sopra=0.62, stira=1.0):
        """Macchie dentro una materia: solo dove il rumore passa la soglia, così restano campiture."""
        if passo * self.m < 1.5:
            return
        q, t, X, Y = self.campi()
        r = rumore(self.w, int(self.h / stira) + 2, passo * self.m, seme)
        r = r[(np.arange(self.h) / stira).astype(int)]
        t = np.where((q == self.nomi.index(mat)) & (r > sopra), t + quanto, t)
        self.t = Image.fromarray(t.astype(np.float32))
        self.dt = ImageDraw.Draw(self.t)

    def finisci(self, smusso=0.020, dorso=1.6, sotto=1.5, retino=0.0, filo=True, orlo=None):
        """Dai pezzi alle tinte. `orlo`: la tinta della linea scura attorno alla sagoma, se la si vuole."""
        N = np.array(self.n)
        q, t, _, _ = self.campi()
        w = max(1, round(smusso * self.m))
        B = np.pad(N, w + 2)
        def vicino(dx, dy):
            return B[w + 2 + dy : w + 2 + dy + self.h, w + 2 + dx : w + 2 + dx + self.w]
        su, giu, sx, dx = (vicino(0, -w) != N), (vicino(0, w) != N), (vicino(-w, 0) != N), (vicino(w, 0) != N)
        smussa = (N > 0) & (N % 4 != 3)
        largo, alto = vicino(-w - 1, 0) == N, (vicino(0, w + 1) == N) | (vicino(0, -w - 1) == N)
        t = t + dorso * (su & ~giu & alto & smussa) - sotto * (giu & ~su & alto & smussa) - 0.7 * (sx & ~dx & ~su & smussa) + 0.8 * (dx & ~sx & largo & ~giu & smussa)
        self.t = Image.fromarray(t.astype(np.float32))
        a = pulisci(self.tinte(retino))
        if orlo is not None:
            a = P.bordo(a, orlo)
        if filo:
            f1 = N % 4
            vuoto, sopra_vuoto = vicino(w, 0) == 0, vicino(w, -w) == 0
            tocca = (N > 0) & largo & ((vuoto & sopra_vuoto & (f1 > 0) & (f1 < 3)) | (dx & (vicino(w, -w) != N) & (f1 == 2)))
            tocca &= np.roll(tocca, 1, 0) | np.roll(tocca, -1, 0) | (self.m < 9)          # sui bordi in pendenza niente puntini
            tono = np.where(~vuoto, 0, np.where(su, 2, 1))
            a = np.where(tocca, N_FILO[np.maximum(q.astype(int) - 1, 0), tono], a)
        self.f.metti(a)
        return self.f


def spente(quanto=1.0):
    """La tabella che porta una tinta del tramonto nell'ora blu: più buia, più fredda, sempre dentro la tavolozza e mai su una vernice."""
    from pennello import LAB, _lab
    v = (np.asarray(PAL, float) / 255) ** 2.2
    lum = v @ (0.25, 0.60, 0.15)
    calda = np.clip((v[:, 0] - v[:, 2]) / np.maximum(v.max(1), 1e-3) * 1.7, 0, 1)[:, None]          # la pelle, il legno e i rossi restano caldi: solo più bui
    v = v * (0.80 + 0.12 * calda) + lum[:, None] * (0.20 - 0.12 * calda)
    v = v * (np.array((0.40, 0.42, 0.62)) * (1 - calda) + np.array((0.52, 0.40, 0.40)) * calda) + np.array((0.004, 0.005, 0.016)) * (1 - calda)
    v = v * quanto + (np.asarray(PAL, float) / 255) ** 2.2 * (1 - quanto)
    meta = _lab(np.clip(v, 0, 1) ** (1 / 2.2) * 255)
    buoni = np.array([i for i in range(2, 256) if not VIETATI[i] and i not in (10, 12)])
    t = np.array([buoni[(np.square(LAB[buoni] - q) * (1, 2.2, 2.2)).sum(1).argmin()] for q in meta], np.uint8)          # la tinta pesa più della luce: meglio un tono sbagliato che un viso grigio
    t[0], t[1] = 0, 1
    return t


SPENTE, PENOMBRA = spente(), spente(0.50)


def filo_di_sole(a, w=1, tinte=FILO, dove=None):
    """L'ultimo sole su un disegno già fatto: gli orli che guardano a destra, contro il vuoto."""
    p = np.pad(a > 1, w + 2)
    h, l = a.shape
    v = lambda dx, dy: p[w + 2 + dy : w + 2 + dy + h, w + 2 + dx : w + 2 + dx + l]
    orlo = (a > 1) & ~v(w, 0) & ~v(w, -w) & v(-w - 1, 0)
    if dove is not None:
        orlo &= dove
    lum = PAL[a].astype(float) @ (0.3, 0.59, 0.11)
    return np.where(orlo, np.array(tinte)[np.digitize(lum, (34, 86))], a).astype(np.uint8)


def di_sera(a, m, filo=0.018):
    return filo_di_sole(SPENTE[a], max(1, round(filo * m)))


def stella(f, x, y, r, calda=True):
    """Una lampada accesa: il cuore bianco, l'orlo caldo e, da vicino, i quattro raggi corti."""
    m = f.m
    a, b_, d = (c(LUCI, 15), c(PAGLIA, 11), c(TERRA, 10)) if calda else (c(LUCI, 5), c(LUCI, 3), c(LUCI, 1))
    if r * m < 0.9:
        return f.rett(x - r, y - r, x + r, y + r, a if calda else c(SISTEMA, 7), 1)
    if r * m > 2:
        f.linea(x - r * 2.6, y, x + r * 2.6, y, d, 1), f.linea(x, y - r * 2.6, x, y + r * 2.6, d, 1)
    f.tondo(x, y, r * 1.35, b_), f.tondo(x, y, r * 0.85, a)


# ------------------------------------------------------------------------------------------------------------------------- la pompa

PERNO, MANOVELLA = (0.62, 3.62), (-1.48, 1.58)
CODA, BIELLA, RAGGIO, TESTA = 2.10, 2.02, 0.56, 2.34


def bilanciere(k, n=8):
    """Il quadrilatero vero della macchina: dall'angolo della manovella a quello del bilanciere. Restituisce (inclinazione, spinotto, coda)."""
    fi = 2 * pi * k / n + 0.06          # così due disegni cadono sui punti morti e il moto rallenta dove deve
    sx, sy = MANOVELLA[0] + RAGGIO * cos(fi), MANOVELLA[1] + RAGGIO * sin(fi)
    dx, dy = sx - PERNO[0], sy - PERNO[1]
    d = hypot(dx, dy)
    base = atan2(dy, dx) - acos((CODA ** 2 + d * d - BIELLA ** 2) / (2 * CODA * d))
    coda = PERNO[0] + CODA * cos(base), PERNO[1] + CODA * sin(base)
    th = atan2(PERNO[1] - coda[1], PERNO[0] - coda[0])
    return th, fi, (sx, sy), coda


def pompa(m, k, vecchia=False):
    """La pompa a bilanciere, di fianco: il motore gira la manovella con i contrappesi, la biella tira la coda, la testa di cavallo alza e abbassa l'asta nel pozzo."""
    z = 0.62 if vecchia else 1.0             # la pompetta è la stessa macchina più piccola: si disegna alla misura sua
    b = Sera(7.5 * z, 5.5 * z, m, 0.22 * z)
    if vecchia:
        b.m = b.f.m = m * z
    corpo, massa, testa_, lam = ("ruggine", "ruggine", "ruggine", "ferro") if vecchia else ("petrolio", "rosso", "giallo", "ferro")
    th, fi, spin, coda = bilanciere(k)
    co, se = cos(th), sin(th)
    R = lambda u, v: (PERNO[0] + u * co - v * se, PERNO[1] + u * se + v * co)          # le misure del bilanciere girano attorno al perno
    cf, sf = cos(fi), sin(fi)
    M = lambda u, v, ox=0.0, oy=0.0: (MANOVELLA[0] + ox + u * cf - v * sf, MANOVELLA[1] + oy + u * sf + v * cf)
    fx, fy = 0.24, 0.11                      # il fianco lontano, un poco più in là
    # la terra battuta e i blocchi di cemento
    for x in (-3.05, -1.5, 0.2, 1.75):
        b.poli([(x - 0.27, -0.02), (x - 0.24, 0.16), (x + 0.30, 0.16), (x + 0.33, -0.02)], "cemento", 3.2)
    b.trave((-3.30 + fx, 0.27 + fy), (2.15 + fx, 0.27 + fy), 0.16, corpo, 1.2, 0)
    # dietro: gamba lontana, contrappeso lontano, biella lontana
    b.trave((-0.15 + fx, 0.35 + fy), (PERNO[0] + fx * 0.5, PERNO[1] - 0.1), 0.15, corpo, 1.6, 1), b.trave((1.50 + fx, 0.35 + fy), (PERNO[0] + fx * 0.5, PERNO[1] - 0.1), 0.15, corpo, 1.8, 1)
    for y in (1.35, 2.35):
        q = (y - 0.35) / 3.2
        b.trave((-0.15 + fx + 0.7 * q, y + fy), (1.50 + fx - 0.8 * q, y + fy), 0.09, corpo, 1.4, 1)
    peso = [(0.18, 0.12), (0.42, 0.46), (0.78, 0.60), (1.10, 0.52), (1.26, 0.26), (1.28, 0.0), (1.26, -0.26), (1.10, -0.52), (0.78, -0.60), (0.42, -0.46), (0.18, -0.12)]
    b.poli([M(u, v, fx, fy) for u, v in peso], massa, 0.9, 1)
    b.trave((spin[0] + fx, spin[1] + fy), (coda[0] + fx, coda[1] - 0.1), 0.11, corpo, 1.4)
    # il motore, il carter della cinghia, il riduttore
    b.rett(-3.22, 0.35, -2.42, 0.48, "ferro", 2)
    b.poli([(-3.18, 0.48), (-3.24, 0.62), (-3.24, 1.00), (-3.12, 1.14), (-2.62, 1.14), (-2.50, 1.00), (-2.50, 0.62), (-2.56, 0.48)], "ferro", 4.6)
    if b.m > 15:
        for i in range(6):
            b.rett(-3.12 + i * 0.105, 0.58, -3.08 + i * 0.105, 1.05, "ferro", 1.6, 0)
    b.rett(-3.04, 1.14, -2.74, 1.24, "ferro", 3.2)
    b.poli([(-2.86, 0.55), (-3.02, 0.80), (-2.88, 1.06), (-1.62, 2.08), (-1.28, 2.02), (-1.22, 1.62), (-1.40, 1.20)], "ferro", 3.0)
    b.poli([(-2.78, 0.68), (-2.88, 0.82), (-2.80, 0.96), (-1.62, 1.92), (-1.42, 1.86), (-1.38, 1.60), (-1.52, 1.32)], "ferro", 4.4, 0)
    b.poli([(-2.10, 0.35), (-1.96, 1.05), (-1.00, 1.05), (-0.82, 0.35)], corpo, 2.6)
    b.poli([(-2.06, 1.05), (-2.10, 1.75), (-1.92, 2.02), (-1.04, 2.02), (-0.86, 1.75), (-0.90, 1.05)], corpo, 3.8)
    b.rett(-2.14, 1.50, -0.82, 1.60, corpo, 5.2)
    for x in (-1.98, -1.72, -1.24, -0.98):
        b.bullone(x, 1.55, 0.030, corpo, 7)
    # il telaio a terra e il cavalletto
    b.rett(-3.35, 0.16, 2.25, 0.36, corpo, 3.6)
    if b.m > 20:
        b.rett(-3.35, 0.225, 2.25, 0.29, corpo, 2.0, 0)
        for x in np.arange(-3.2, 2.2, 0.36):
            b.bullone(float(x), 0.255, 0.022, corpo, 5)
    b.trave((-0.35, 0.36), (PERNO[0] - 0.08, PERNO[1] - 0.12), 0.21, corpo, 3.6, 2, 0.15), b.trave((1.62, 0.36), (PERNO[0] + 0.08, PERNO[1] - 0.12), 0.21, corpo, 4.0, 2, 0.15)
    for y in (1.30, 2.30):
        q = (y - 0.36) / 3.1
        b.trave((-0.35 + 0.90 * q, y), (1.62 - 0.93 * q, y), 0.13, corpo, 4.0)
    b.trave((-0.05, 1.33), (0.98, 2.28), 0.06, corpo, 3.0)
    if b.m > 9:                              # la scaletta sul montante e la targa col numero
        for i in range(14):
            q = i / 13
            x, y = 1.62 - 0.93 * q * 0.93, 0.5 + 2.9 * q
            b.trave((x + 0.06, y), (x + 0.32, y), 0.028, "ferro", 6)
        b.trave((1.90, 0.40), (0.98, 3.42), 0.035, "ferro", 6, 2)
    # il bilanciere e la testa
    b.poli([R(-2.24, -0.13), R(-2.24, 0.13), R(-0.5, 0.21), R(0.5, 0.21), R(1.78, 0.15), R(1.78, -0.15), R(0.5, -0.21), R(-0.5, -0.21)], corpo, 4.2, 2)
    if b.m > 13:                             # l'anima della trave, più buia fra le due ali
        b.poli([R(-2.14, -0.06), R(-2.14, 0.07), R(-0.5, 0.13), R(0.5, 0.13), R(1.62, 0.08), R(1.62, -0.08), R(0.5, -0.13), R(-0.5, -0.13)], corpo, 2.8, 0)
        for u in (-1.5, -0.85, 0.85, 1.35):
            b.trave(R(u, -0.13), R(u, 0.13), 0.035, corpo, 4.8, 0)
    b.poli([(PERNO[0] - 0.30, PERNO[1] - 0.28), (PERNO[0] - 0.17, PERNO[1] + 0.06), (PERNO[0] + 0.17, PERNO[1] + 0.06), (PERNO[0] + 0.30, PERNO[1] - 0.28)], "ferro", 4.0)
    b.tondo(*PERNO, 0.15, "ferro", 5.4), b.tondo(*PERNO, 0.065, "ferro", 1.0, filo=0)
    arco = [(TESTA * cos(a), TESTA * sin(a)) for a in np.linspace(-0.39, 0.42, 13)]
    b.poli([R(*v) for v in [(1.56, -0.24), (1.72, -0.40), (2.02, -0.88), *arco, (1.96, 0.97), (1.74, 0.90), (1.62, 0.62), (1.54, 0.24)]], testa_, 4.4 if not vecchia else 3.6, 2)
    if b.m > 13:
        b.poli([R(*v) for v in [(1.76, -0.22), (2.05, -0.62), *[(2.20 * cos(a), 2.20 * sin(a)) for a in np.linspace(-0.27, 0.35, 7)], (1.86, 0.76), (1.76, 0.56), (1.70, 0.22)]], testa_, 3.0 if not vecchia else 2.4, 0)
        b.trave(R(1.66, -0.10), R(2.30, -0.10), 0.05, testa_, 4.6, 0)
    b.linea([R((TESTA + 0.02) * cos(a), (TESTA + 0.02) * sin(a)) for a in np.linspace(-th, 0.40, 9)], "ferro", 6, 0.03, 0)
    # le funi, la barra, l'asta lucida, la testa del pozzo
    px, py = PERNO[0] + TESTA + 0.02, 1.88 + TESTA * th
    b.linea([(px - 0.035, PERNO[1]), (px - 0.035, py)], "ferro", 5, 0.022, 0), b.linea([(px + 0.045, PERNO[1] - 0.1), (px + 0.045, py)], "ferro", 7, 0.022, 0)
    b.rett(px - 0.05, 0.9, px + 0.02, py + 0.10, "cromo", 7, 1)
    b.rett(px - 0.17, py - 0.04, px + 0.17, py + 0.06, "ferro", 5)
    b.rett(px - 0.24, 0.02, px + 0.22, 0.16, "cemento", 3.4), b.rett(px - 0.11, 0.12, px + 0.10, 0.94, lam, 3.6), b.rett(px - 0.18, 0.34, px + 0.17, 0.44, lam, 5), b.rett(px - 0.17, 0.62, px + 0.16, 0.70, lam, 5)
    b.rett(px - 0.08, 0.92, px + 0.07, 1.10, "rosso" if not vecchia else "ruggine", 5)
    b.trave((px + 0.05, 0.54), (px + 0.42, 0.54), 0.09, lam, 4), b.trave((px + 0.40, 0.58), (px + 0.40, 0.02), 0.09, lam, 4, 2)
    b.tondo(px - 0.24, 0.54, 0.10, "rosso", 5), b.tondo(px - 0.24, 0.54, 0.04, "rosso", 1.4, filo=0)
    # davanti a tutto: biella, manovella, contrappeso
    b.poli([M(u, v) for u, v in peso], massa, 4.0 if not vecchia else 3.4, 2)
    if b.m > 11:
        b.poli([M(0.50 + (u - 0.50) * 0.66, v * 0.70) for u, v in peso[1:-1]], massa, 2.8 if not vecchia else 2.4, 0)
        for v in (-0.36, 0.36):
            b.bullone(*M(0.80, v), 0.050, massa, 6.4), b.bullone(*M(1.06, v * 0.7), 0.040, massa, 6)
    b.trave(M(-0.26, 0), M(1.24, 0), 0.24, "ferro", 4.2, 2)
    b.trave(spin, (coda[0], coda[1]), 0.13, corpo, 5.0, 2)
    b.tondo(*MANOVELLA, 0.19, "ferro", 5), b.tondo(*MANOVELLA, 0.08, "ferro", 1.4, filo=0)
    b.tondo(*spin, 0.12, "ferro", 6.2), b.tondo(*spin, 0.05, "ferro", 1.6, filo=0)
    b.tondo(*coda, 0.15, "ferro", 5.4), b.tondo(*coda, 0.06, "ferro", 1.4, filo=0)
    # il recinto basso attorno ai contrappesi
    if b.m > 6:
        for x in (-2.72, -1.95, -1.18, -0.42):
            b.trave((x, 0.0), (x, 0.92), 0.045, "giallo" if not vecchia else "ruggine", 3.6, 2)
        for y in (0.52, 0.90):
            b.trave((-2.74, y), (-0.40, y), 0.04, "giallo" if not vecchia else "ruggine", 4.6, 0)
    if vecchia:
        b.sporca("ruggine", -0.9, 0.10, 5, 0.62, 2.2), b.sporca("ruggine", 1.0, 0.07, 9, 0.74, 2.2)
    else:
        b.sporca("petrolio", -0.8, 0.10, 5, 0.68, 2.4), b.sporca("giallo", -1.0, 0.07, 7, 0.74, 3.0), b.sporca("rosso", -1.0, 0.09, 6, 0.70, 2.0)
    f = b.finisci(0.022)
    if not vecchia:                          # il numero del pozzo sulla testa
        x, y = R(1.985, 0.10)
        f.scritta("7", x, y, 0.36, c(NEUTRO, 10))
    if f.m > 8:                              # una lampada da cantiere sul cavalletto
        stella(f, PERNO[0] - 0.36, 2.86, 0.055)
    f.metti(ombra_a_terra(f.arr(), f, f.m, -0.4, 3.0, 0.13, -0.06))
    f.m = m
    return f


# ------------------------------------------------------------------------------------------------------------------------- le torri

def traliccio_qui(b, x0, y0, H, base, cima, piani, mat, tono, gamba, asta, buchi=(), piega=0.0, dietro=True, croce=2, filo=2, fin=None):
    """Quattro gambe che si stringono, le traverse e le croci di ogni piano. `buchi`: (piano, pezzo) che mancano; `fin`: a che quota è spezzata."""
    q_ = [1 - (1 - i / piani) ** 0.88 for i in range(piani + 1)]          # i piani si accorciano salendo
    quote = [H * q for q in q_]
    fin = fin or H
    def X(y, k, z=0.0):
        s = base + (cima - base) * (y / H)
        return x0 + k * s / 2 + piega * (y / H) ** 1.6 + z * (0.10 * s)
    def faccia(z, t_, dietro_):
        g, a = gamba * (0.8 if dietro_ else 1), asta * (0.85 if dietro_ else 1)
        for i, (u, v) in enumerate(zip(quote, quote[1:])):
            if u >= fin:
                break
            t = t_ + 1.3 * u / H             # salendo il cielo si fa scuro: le aste schiariscono un poco, per staccarsi
            v_ = min(v, fin)
            k = (v_ - u) / (v - u)
            if croce and (i, 0) not in buchi:
                b.trave((X(u, -1, z), y0 + u + z * 0.10), (X(u, -1, z) + (X(v, 1, z) - X(u, -1, z)) * k, y0 + v_ + z * 0.1), a, mat, t - 0.4, 1)
            if croce > 1 and (i, 1) not in buchi:
                b.trave((X(u, 1, z), y0 + u + z * 0.10), (X(u, 1, z) + (X(v, -1, z) - X(u, 1, z)) * k, y0 + v_ + z * 0.1), a, mat, t + 0.4, 1)
            if v <= fin and (i, 2) not in buchi:
                b.trave((X(v, -1, z), y0 + v + z * 0.1), (X(v, 1, z), y0 + v + z * 0.1), a * 1.3, mat, t + 0.6, 0)
        for k in (-1, 1):
            n = 6
            alto = fin if k > 0 or fin == H else fin * 0.90
            for j in range(n):
                u, v = alto * j / n, alto * (j + 1) / n
                b.trave((X(u, k, z), y0 + u), (X(v, k, z), y0 + v + 0.02), g * (1 - 0.35 * u / H), mat, t_ + 1.3 * j / n + (0.6 if k > 0 else 0), filo if k > 0 else 1, g * (1 - 0.35 * v / H))
    if dietro:
        faccia(0.9, tono + 2.6, True)
    faccia(0.0, tono, False)
    return X, quote


def scala_a_pioli(b, a, d, largo, mat, tono, passo=0.42):
    """Due montanti e i pioli."""
    l = hypot(d[0] - a[0], d[1] - a[1])
    for s in (-1, 1):
        b.trave((a[0] + s * largo / 2, a[1]), (d[0] + s * largo / 2, d[1]), 0.06, mat, tono + 0.5 * s, 1)
    if largo * b.m > 3.5:
        n = max(1, int(l / max(passo, 2.4 / b.m)))
        for i in range(1, n):
            q = i / n
            x, y = a[0] + (d[0] - a[0]) * q, a[1] + (d[1] - a[1]) * q
            b.trave((x - largo / 2, y), (x + largo / 2, y), 0.04, mat, tono + 1.2, 0)


def tavole(b, x0, y0, x1, y1, mat, tono, seme, passo=0.26, sbieco=(0.0, 0.0), buchi=0.0, dritte=False):
    """Un tavolato: ogni asse il suo tono. `sbieco`: quanto rientrano i lati in cima; `dritte`: assi in piedi."""
    r = caso(seme, 5)
    n = max(1, round((x1 - x0 if dritte else y1 - y0) / max(passo, 2.0 / b.m)))
    for i in range(n):
        g = r.random(4)
        if g[0] < buchi:
            continue
        a, d = i / n, (i + 1) / n
        t = tono + 2.0 * (g[1] - 0.5)
        if dritte:
            xa, xb = x0 + (x1 - x0) * a, x0 + (x1 - x0) * d
            h = y1 - 0.10 * (g[2] < 0.3) * (y1 - y0)
            b.poli([(xa, y0), (xa + sbieco[0] * (1 - a), h), (xb - 0.01, h), (xb - 0.01, y0)], mat, t, 1)
        else:
            ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * d
            b.poli([(x0 + sbieco[0] * a, ya), (x0 + sbieco[0] * d, yb - 0.01), (x1 - sbieco[1] * d, yb - 0.01), (x1 - sbieco[1] * a, ya)], mat, t, 1)


def piede_d_erba(b, x0, x1, seme, alto=0.55, fitta=5.0):
    """L'erba secca che copre il piede delle cose grandi."""
    r = caso(seme, 77)
    n = int((x1 - x0) * min(fitta, 0.5 * b.m))
    for i in range(n):                       # a ciuffi: cinque fili da un piede solo
        g = r.random(4)
        x = x0 + (x1 - x0) * (i + g[0]) / max(1, n)
        for j in range(5 if b.m > 9 else 2):
            z = r.random(3)
            h, va = alto * (0.35 + 0.55 * g[1]) * (0.6 + 0.6 * z[0]), 0.30 * (j - 2) * 0.5 + 0.3 * (z[1] - 0.4)
            t = 1.6 + 2.6 * g[3] + 1.5 * z[2] + 0.5 * j
            b.linea([(x, -0.06), (x + va * h * 0.45, h * 0.6)], "erba", t - 1.6, 0.03, 3), b.linea([(x + va * h * 0.45, h * 0.6), (x + va * h * 1.2, h)], "erba", t, 0.018, 3)


def torre_legno(m, _=0):
    """La torre dei primi pozzi: travi di sequoia, croci a ogni piano, la scala, la baracca dell'argano al piede, la puleggia in cima."""
    b = Sera(11.0, 27.4, m, 0.25)
    mat = "legno_scuro"
    for x in (-3.3, 3.3):
        b.rett(x - 0.45, -0.05, x + 0.45, 0.22, "cemento", 3)
    X, quote = traliccio_qui(b, 0, 0.15, 24.6, 6.6, 1.7, 9, mat, 2.4, 0.34, 0.17)
    b.trave((0.10, 24.0), (0.06, 1.0), 0.05, "ferro", 5, 0), b.trave((-0.25, 24.0), (-0.10, 8.2), 0.04, "ferro", 4, 0)          # le funi e la taglia
    b.rett(-0.32, 7.2, 0.12, 8.3, "ferro", 3.6), b.tondo(-0.10, 8.2, 0.24, "ferro", 5), b.trave((-0.10, 7.2), (-0.10, 6.6), 0.08, "ferro", 5)
    scala_a_pioli(b, (X(0, -0.45), 0.3), (X(24.4, -0.45), 24.4), 0.50, mat, 3.8)
    for i in (3, 6):                         # i ballatoi
        y = 0.15 + quote[i]
        l = X(quote[i], 1) - X(quote[i], 0) + 0.55
        b.rett(-l, y - 0.12, l, y + 0.05, mat, 4.4)
        for x in np.linspace(-l + 0.05, l - 0.05, 5):
            b.trave((float(x), y), (float(x), y + 1.0), 0.07, mat, 3.4, 1)
        b.trave((-l, y + 1.0), (l, y + 1.0), 0.08, mat, 4.6, 0), b.trave((-l, y + 0.55), (l, y + 0.55), 0.06, mat, 4.0, 0)
    # la cima: il castelletto e la puleggia
    b.rett(-1.35, 24.55, 1.35, 24.80, mat, 4.6), b.trave((-1.0, 24.8), (-0.15, 26.6), 0.16, mat, 2.6), b.trave((1.0, 24.8), (0.15, 26.6), 0.16, mat, 3.4, 2), b.rett(-0.45, 26.5, 0.45, 26.72, mat, 4.6)
    b.tondo(0, 25.35, 0.46, "ferro", 3.6), b.tondo(0, 25.35, 0.30, "ferro", 1.0, filo=0), b.tondo(0, 25.35, 0.12, "ferro", 6)
    for x in (-1.25, 1.25):
        b.trave((x, 24.8), (x, 25.7), 0.07, mat, 3.6)
    b.trave((-1.28, 25.7), (1.28, 25.7), 0.07, mat, 4.4, 0)
    # la baracca dell'argano, addossata al piede
    tavole(b, -2.75, 0.1, 1.9, 2.9, mat, 3.8, 4, 0.30, dritte=True, buchi=0.04)
    b.rett(-0.75, 0.1, 0.35, 2.25, "nero", 0.6, 0)
    b.poli([(-3.15, 2.75), (-2.8, 3.45), (2.0, 3.45), (2.35, 2.75)], "ruggine", 3.2)
    if m > 8:
        for i in range(17):
            q = i / 16
            b.linea([(-3.1 + 5.4 * q, 2.78), (-2.78 + 4.75 * q, 3.42)], "ruggine", 2.0 if i % 2 else 4.4, 0.05, 0)
    b.tondo(2.95, 1.25, 1.15, mat, 3.0, filo=2), b.tondo(2.95, 1.25, 0.93, "nero", 1, filo=0)          # il volano di legno
    for i in range(4):
        a = pi * i / 4 + 0.2
        b.trave((2.95 + 1.0 * cos(a), 1.25 + 1.0 * sin(a)), (2.95 - 1.0 * cos(a), 1.25 - 1.0 * sin(a)), 0.13, mat, 4.2, 0)
    b.tondo(2.95, 1.25, 0.18, "ferro", 5)
    b.sporca(mat, -1.0, 0.22, 3, 0.62, 3.0), b.sporca("ruggine", -1.2, 0.2, 8, 0.62)
    piede_d_erba(b, -4.1, 4.3, 12, 0.7)
    f = b.finisci(0.03)
    if m > 5:
        stella(f, -0.20, 2.42, 0.11)
        f.rett(-0.72, 0.12, 0.32, 0.55, c(TERRA, 5)), f.rett(-0.55, 0.12, 0.12, 1.1, c(TERRA, 3)) if m > 11 else None
    return f


def torre_acciaio(m, _=0):
    """La torre d'acciaio, alta trentotto metri: aste sottili, il ballatoio del derrickman, le aste in piedi, i fari da lavoro, la luce rossa."""
    b = Sera(13.5, 39.2, m, 0.25)
    mat = "ferro"
    for x in (-3.9, 3.9):
        b.poli([(x - 0.7, -0.05), (x - 0.5, 0.45), (x + 0.5, 0.45), (x + 0.7, -0.05)], "cemento", 3.2)
    X, quote = traliccio_qui(b, 0, 0.4, 35.4, 8.0, 1.8, 12, mat, 1.8, 0.27, 0.12)
    for i in range(5):                       # le aste di perforazione in piedi, appoggiate al ballatoio
        b.trave((1.3 + 0.17 * i, 3.0), (0.75 + 0.15 * i, 27.3), 0.09, "ruggine", 2.8 + 0.7 * (i % 2), 1)
    b.trave((-0.25, 35.4), (-0.25, 14.8), 0.06, mat, 5, 0), b.trave((0.05, 35.4), (0.05, 14.8), 0.06, mat, 6, 0)
    b.rett(-0.55, 13.4, 0.35, 15.1, "giallo", 4.4), b.tondo(-0.1, 14.9, 0.42, "giallo", 5), b.rett(-0.55, 13.75, 0.35, 14.0, "nero", 1, 0), b.rett(-0.55, 14.25, 0.35, 14.5, "nero", 1, 0)
    b.trave((-0.1, 13.4), (-0.1, 12.5), 0.14, mat, 6)
    scala_a_pioli(b, (X(0, -0.62), 0.5), (X(35.2, -0.62), 35.4), 0.48, mat, 3.4, 0.5)
    y = 26.4                                 # il ballatoio alto
    l = X(26.0, 1) + 0.9
    b.rett(-l, y - 0.12, l, y + 0.08, mat, 4.8)
    for x in np.linspace(-l + 0.05, l - 0.05, 9):
        b.trave((float(x), y), (float(x), y + 1.1), 0.05, mat, 4, 1)
    for d in (0.55, 1.1):
        b.trave((-l, y + d), (l, y + d), 0.06, mat, 5, 0)
    b.trave((-l, y), (X(24.0, -1), y - 1.7), 0.09, mat, 2.4), b.trave((l, y), (X(24.0, 1), y - 1.7), 0.09, mat, 3.2, 2)
    # la cima
    b.rett(-1.5, 35.75, 1.5, 36.0, mat, 4.8)
    for x in (-1.45, -0.5, 0.5, 1.45):
        b.trave((x, 36.0), (x, 36.95), 0.05, mat, 4)
    b.trave((-1.47, 36.95), (1.47, 36.95), 0.06, mat, 5, 0), b.trave((-1.47, 36.5), (1.47, 36.5), 0.05, mat, 4.4, 0)
    b.tondo(-0.1, 36.1, 0.42, mat, 3.4), b.tondo(-0.1, 36.1, 0.18, mat, 6), b.trave((0.7, 36.0), (0.7, 38.2), 0.09, mat, 4)
    # la piattaforma: pavimento, scala, cabina, scivolo dei tubi
    b.rett(-4.3, 2.55, 4.3, 2.95, mat, 4.2)
    for x in (-4.1, -2.0, 2.0, 4.1):
        b.trave((x, 0.0), (x, 2.55), 0.22, mat, 2.4, 2)
    for x0, x1 in ((-4.1, -2.0), (2.0, 4.1)):
        b.trave((x0, 0.1), (x1, 2.5), 0.10, mat, 3), b.trave((x1, 0.1), (x0, 2.5), 0.10, mat, 3.6)
    for x in np.linspace(-4.25, 4.25, 13):
        b.trave((float(x), 2.95), (float(x), 3.95), 0.05, "giallo", 3.6, 1)
    b.trave((-4.27, 3.95), (4.27, 3.95), 0.07, "giallo", 5, 0), b.trave((-4.27, 3.5), (4.27, 3.5), 0.05, "giallo", 4, 0)
    b.rett(-3.7, 2.95, -1.3, 5.2, "crema", 2.2), b.poli([(-3.9, 5.2), (-3.8, 5.42), (-1.2, 5.42), (-1.1, 5.2)], mat, 4)
    b.poli([(3.6, 2.7), (3.6, 3.05), (6.2, 0.25), (6.2, -0.05)], mat, 3.2, 2)
    for i in range(9 if m > 7 else 0):       # la scaletta della piattaforma
        b.trave((-5.95 + 0.20 * i, 0.22 + 0.29 * i), (-5.55 + 0.20 * i, 0.22 + 0.29 * i), 0.07, mat, 5, 0)
    b.trave((-6.05, 0.0), (-4.2, 2.75), 0.09, mat, 3), b.trave((-5.9, 1.0), (-4.2, 3.7), 0.05, "giallo", 4)
    b.sporca("ruggine", -1.0, 0.3, 5, 0.6, 4)
    piede_d_erba(b, -6.3, 6.3, 21, 0.6)
    f = b.finisci(0.03)
    f.rett(-3.45, 3.75, -1.55, 4.85, c(SISTEMA, 6)), f.rett(-3.38, 3.82, -1.62, 4.78, c(PAGLIA, 10)), f.rett(-3.38, 3.82, -1.62, 4.10, c(TERRA, 9)), f.rett(-2.55, 3.82, -2.45, 4.78, c(NEUTRO, 3), 1)
    if m > 11:
        f.tondo(-2.05, 4.28, 0.15, c(TERRA, 1)), f.rett(-2.30, 3.82, -1.80, 4.15, c(TERRA, 1))
    for x, y in ((-1.6, 8.6), (1.35, 11.6), (-1.7, 18.4), (1.05, 23.0), (-1.5, 27.0)):
        stella(f, x, y, 0.13)
    stella(f, 3.2, 4.9, 0.15), f.linea(3.2, 3.95, 3.2, 4.8, c(ASFALTO, 5), 1)
    stella(f, 0.7, 38.45, 0.26, False)
    return f


def torre_mozza(m, _=0):
    """Una torre abbandonata: spezzata a metà, storta, con le croci che mancano e le tavole che pendono."""
    b = Sera(10.0, 15.8, m, 0.25)
    mat = "legno"
    buchi = {(1, 1), (2, 0), (3, 1), (3, 2), (4, 0), (0, 1)}
    X, quote = traliccio_qui(b, -0.2, 0.0, 24.0, 6.4, 1.7, 9, mat, 2.8, 0.34, 0.17, buchi, 2.2, fin=13.4)
    for x, y, dx, dy in ((X(13.0, 1), 13.2, 0.35, 1.3), (X(12.0, -1), 11.9, -0.20, 1.0), (X(13.0, 1) - 0.14, 13.2, -0.05, 0.9)):          # le schegge dove si è rotta
        b.trave((x, y - 0.4), (x + dx, y + dy), 0.22, mat, 4.0, 2, 0.03)
    b.trave((X(9.9, -1), 10.2), (X(8.4, 0.35), 6.4), 0.15, mat, 4.4, 2), b.trave((X(6.9, 1), 7.3), (X(6.9, 1) + 0.7, 3.7), 0.15, mat, 4.2, 2)
    b.trave((-4.4, 0.05), (-0.8, 1.2), 0.20, mat, 3.6, 2), b.trave((0.3, 0.05), (4.4, 0.6), 0.20, mat, 3.2, 2), b.trave((2.2, 0.0), (3.9, 2.4), 0.16, mat, 4.2, 2)
    tavole(b, -2.7, 0.0, 0.2, 2.2, mat, 3.0, 9, 0.30, buchi=0.34, dritte=True)
    b.cavo((X(12.4, 1), 12.6), (X(4.6, -1), 4.7), 1.7, "ferro", 3)
    b.sporca(mat, -1.3, 0.22, 3, 0.58, 3.0)
    piede_d_erba(b, -4.7, 4.7, 31, 0.95, 7)
    f = b.finisci(0.03)
    if m > 6:                                # un gufo, o quel che sembra, su una traversa
        x, y = X(quote[4], 0.45), quote[4] + 0.08
        f.poli([(x - 0.17, y), (x - 0.20, y + 0.34), (x - 0.15, y + 0.56), (x + 0.15, y + 0.56), (x + 0.20, y + 0.34), (x + 0.17, y)], c(SISTEMA, 6))
        f.rett(x - 0.10, y + 0.38, x - 0.04, y + 0.44, c(PAGLIA, 11), 1), f.rett(x + 0.05, y + 0.38, x + 0.11, y + 0.44, c(PAGLIA, 11), 1)
    return f


def torri(m, seme):
    """Un gruppo lontano, quasi solo sagoma: torri di altezze diverse sul filo della collina, una pompa, qualche luce."""
    b = Sera(46.0, 33.0, m, 0.8)
    r = caso(seme, 3)
    posti = {1: ((-16.5, 21, 5.2, 0), (-9.5, 29, 6.6, 1), (-2.5, 17, 4.8, 0), (4, 24, 5.8, 0), (11.5, 31, 7.0, 1), (17.5, 15, 4.4, 0)),
             2: ((-17.5, 14, 4.2, 0), (-11.5, 25, 6.0, 1), (-4.5, 30.5, 7.0, 1), (3.5, 19, 5.0, 0), (9.5, 13, 4.0, 0), (16, 26, 6.2, 0))}[seme]
    xs = np.linspace(-22.5, 22.5, 60)
    prof = lambda x: -0.3 + 2.4 * max(0, 1 - abs(x / 22.8) ** 3) + (0.45 * sin(x * 0.45 + seme * 2) + 0.18 * sin(x * 1.7 + seme)) * max(0, 1 - (x / 22.8) ** 2)
    cime = []
    for i, (x, H, base, acc) in enumerate(sorted(posti, key=lambda q: q[1])[::-1]):
        y = prof(x) - 0.5
        t = 1.0 + 2.6 * (i % 2) + 0.8 * r.random()
        traliccio_qui(b, x, y, H, base, 1.5, 6 if m < 12 else 8, "lontano", t, 0.42, 0.16, dietro=m > 8, filo=1)
        b.rett(x - 1.0, y + H, x + 1.0, y + H + 0.3, "lontano", t + 0.4, 1), b.trave((x - 0.6, y + H), (x, y + H + 1.7), 0.16, "lontano", t), b.trave((x + 0.6, y + H), (x, y + H + 1.7), 0.16, "lontano", t)
        if i % 2 == 0:
            b.poli([(x - base * 0.6, y), (x - base * 0.6, y + 2.6), (x - base * 0.2, y + 3.4), (x + base * 0.25, y + 2.6), (x + base * 0.25, y)], "lontano", 0.6)
        cime.append((x, y, H, acc))
    for x in ((-5.9, 7.6) if seme == 1 else (-8.2, 6.4)):               # le pompe piccole fra una torre e l'altra
        y, g = prof(x), (0.20 if x > 0 else -0.16)
        b.trave((x - 1.0, y), (x, y + 3.0), 0.30, "lontano", 0.8), b.trave((x + 1.0, y), (x, y + 3.0), 0.30, "lontano", 0.8)
        b.trave((x - 2.0, y + 3.1 - 2 * g), (x + 1.9, y + 3.1 + 1.9 * g), 0.36, "lontano", 0.8)
        b.poli([(x + 1.6, y + 2.5 + 1.9 * g), (x + 2.2, y + 2.4 + 1.9 * g), (x + 2.35, y + 3.2 + 1.9 * g), (x + 1.7, y + 4.0 + 1.9 * g)], "lontano", 1), b.trave((x + 2.25, y), (x + 2.25, y + 2.6), 0.10, "lontano", 1)
        b.tondo(x - 1.7, y + 1.0, 0.8, "lontano", 0.8)
    b.poli([(-22.9, -0.8)] + [(float(x), prof(float(x))) for x in xs] + [(22.9, -0.8)], "lontano", 0.4, 3)
    n = int(90 if m > 9 else 34)
    for i in range(n):                       # cespugli ed erba sul filo
        g = r.random(3)
        x = -22 + 44 * g[0]
        b.tondo(x, prof(x) + 0.02, 0.25 + 0.6 * g[1], "lontano", 0.4 + 0.8 * (g[2] > 0.7), 0.16 + 0.26 * g[1], 3)
        for j in range(4):
            b.linea([(x + 0.2 * j, prof(x) - 0.1), (x + 0.2 * j + 0.3 * (g[1] - 0.4), prof(x) + 0.4 + 0.5 * g[2] * (j % 2))], "lontano", 0.5, 0.03, 3)
    f = b.finisci(0.05)
    a = f.arr()
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]      # il piede si sfrangia: il gruppo si appoggia su qualunque terreno
    basso = (f.ay - yy) / m < -0.45 + 0.35 * rumore(f.w, 1, max(2, 0.9 * m), seme + 4)[0][None, :]
    f.metti(np.where(basso, 0, a))
    for x, y, H, acc in cime:
        if acc:
            stella(f, x, y + H + 1.9, 0.24, False)
        stella(f, x + 0.5, y + 3.0, 0.16)
        if H > 20:
            stella(f, x - 0.4, y + H * 0.55, 0.13)
    return f


# ------------------------------------------------------------------------------------------------------------------------- l'erba

def erba(m, seme, largo=1.2, alto=0.95, fili=130, piega=0.28, spighe=0.45):
    """Un ciuffo d'erba secca: i fili nascono viola e finiscono paglia; quelli davanti e a destra prendono il sole in punta."""
    b = Sera(largo * 1.9 + 0.3, alto * 1.28, m, 0.10)
    r = caso(seme, 1)
    quanti = max(9, int(fili * min(1, (m / 60) ** 0.80)))
    dati = r.random((fili, 8))[:quanti]
    for i, g in enumerate(dati):
        q = i / quanti                       # 0 dietro, 1 davanti
        u = (g[0] + g[1] - 1)                # più fitti nel mezzo
        x0 = u * largo * 0.42
        h = alto * (1.0 - 0.42 * q) * (0.62 + 0.45 * g[2]) * (1 - 0.35 * abs(u))
        va = piega * (u * 1.5 + 0.45 * (g[3] - 0.42)) + 0.05
        punti = []
        for j in range(8):
            t = j / 7
            punti.append((x0 + va * h * t + va * h * 1.0 * t ** 3, h * (t - 0.16 * abs(va) * t ** 3)))
        base, punta = 0.4 + 1.2 * q, 3.2 + 3.4 * q + 1.6 * (g[4] - 0.5) + 1.6 * max(0, u)
        n = 7 if m > 20 else 4 if m > 8 else 2
        passo = 7 / n
        self_id = b.pezzo(3)
        for j in range(n):
            a, d = punti[round(j * passo)], punti[round((j + 1) * passo)]
            k = (j + 0.5) / n
            w = 0.020 * (1 - 0.7 * k)
            b.linea([a, d], "erba", base + (punta - base) * k ** 0.8, w, 3, True)
        (x, y), (xa, ya) = punti[-1], punti[-2]
        if g[5] < spighe and m > 11:         # la spiga: chicchi alterni, il lato destro acceso
            dx, dy = (x - xa), (y - ya)
            l = hypot(dx, dy) or 1
            dx, dy = dx / l, dy / l
            lungo = 0.10 + 0.08 * g[6]
            for z in range(5 if m > 30 else 3):
                k = z / 4
                px, py = x + dx * lungo * k, y + dy * lungo * k
                s = 1 if z % 2 else -1
                acceso = u + 0.5 * (g[7] - 0.4) > 0.0
                b.linea([(px, py), (px + s * 0.020 * dy + dx * 0.035, py - s * 0.020 * dx + dy * 0.035)], "erba", punta + (2.6 if acceso and s > 0 else 0.6), 0.017, 3, True)
        elif u + 0.4 * (g[7] - 0.5) > 0.10 and q > 0.25:         # la punta accesa
            b.linea([punti[-3], punti[-1]], "erba", 8.6 + g[6], 0.0, 3, True)
    f = b.finisci(filo=False, retino=0.0)
    a = f.arr()
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    giro = 1 - (X / (largo * 0.46)) ** 2
    terra = (giro > 0) & (Y < (0.03 + 0.06 * rumore(f.w, 1, max(1.5, 0.05 * m), seme)[0][None, :]) * giro) & (Y > -0.05 * (1 - (X / (largo * 0.46)) ** 2))
    a = np.where((a == 0) & terra, c(NEUTRO, 1), a)
    a[f.ay + max(1, int(0.05 * m)) :] = 0
    f.metti(a)
    return f


# ------------------------------------------------------------------------------------------------------------------------- serbatoi, tubi, ferri

def campo(b, dove, mat, tono, filo=1):
    """Posa una materia su una maschera intera, con il tono pixel per pixel."""
    b.pezzo(filo)
    q, t, n = np.array(b.q), np.array(b.t), np.array(b.n)
    q[dove], t[dove], n[dove] = b.nomi.index(mat), np.broadcast_to(tono, q.shape)[dove], b._id
    b.riprendi(q, t)
    b.n = Image.fromarray(n)
    b.dn = ImageDraw.Draw(b.n)


def tondo_di_lamiera(u, buio=1.6, luce=3.6):
    """La luce su un cilindro in piedi: il cielo da sinistra e dal davanti, poi il nero, e solo l'orlo di destra prende il sole."""
    return buio + luce * np.exp(-((u + 0.34) / 0.46) ** 2) + 0.7 * np.exp(-((u - 0.52) / 0.12) ** 2)


def cisterna(b, x0, R, H, mat, y0=0.0, fascia=1.5, lastre=7, seme=1, buio=1.6, luce=3.6):
    """Il mantello di un serbatoio chiodato: corsi di lamiera sfalsati, file di chiodi, colature. Restituisce la maschera e la coordinata di traverso."""
    q, t, X, Y = b.campi()
    u = (X - x0) / R
    m = b.m
    dentro = (np.abs(u) < 1) & (Y >= y0 - 0.10 * np.sqrt(np.clip(1 - u * u, 0, 1))) & (Y < y0 + H)
    phi = np.arcsin(np.clip(u, -1, 1))
    corso = np.floor((Y - y0) / fascia).astype(int)
    v = (Y - y0) - corso * fascia
    T = tondo_di_lamiera(u, buio, luce)
    r = caso(seme, 2).random((32, 64))
    g = (phi / pi + 0.5) * lastre + 0.5 * (corso % 2)
    T = T + 0.9 * (r[corso % 32, np.floor(g).astype(int) % 64] - 0.5)
    if m > 5:
        T = T + 1.2 * (v > fascia - 1.3 / m) - 1.6 * (v < 1.3 / m)          # il labbro fra un corso e l'altro
        giunto = np.abs((g % 1) - 0.5) > 0.5 - 0.6 / (R * m * np.maximum(np.cos(phi), 0.2)) * lastre / pi
        T = np.where(giunto & (np.abs(u) < 0.97), T - 1.4, T)
    if m > 22:                               # i chiodi: un punto chiaro, a passo costante sul giro
        k = (phi * R / 0.15) % 1
        for dv in (0.075, fascia - 0.075):
            fila = (np.abs(v - dv) < 0.021) & (np.abs(k - 0.5) < 0.16 + 0.02 / np.maximum(np.cos(phi), 0.2)) & (np.abs(u) < 0.95)
            T = np.where(fila, T + 1.7, T)
    c_ = rumore(b.w, max(4, b.h // 9), max(1.5, 0.11 * m), seme + 5)          # le colature scendono dai labbri
    c_ = np.repeat(c_, 9, 0)[: b.h] if c_.shape[0] * 9 >= b.h else np.resize(np.repeat(c_, 9, 0), (b.h, b.w))
    T = T - 1.3 * (c_ > 0.70) + 0.0
    campo(b, dentro, mat, T, 3)
    return dentro, u


def orlo_tondo(f, dentro, u, raggio, da=0.966):
    """Il filo di sole su un cilindro grande è una fascia: scura, poi accesa."""
    a = f.arr()
    k = dentro & (a > 1)
    w = 1.2 / raggio
    a = np.where(k & (u > min(da, 1 - 2.4 * w)), c(TERRA, 7), a)
    f.metti(np.where(k & (u > min(1 - (1 - da) * 0.55, 1 - 1.3 * w)), c(TERRA, 10), a))


def serbatoio(m, quale):
    """1: alto, chiaro, con la scala che gli gira attorno e il nome della compagnia. 2: largo e basso, arrugginito, con la scaletta dritta nella gabbia."""
    alto = quale == 1
    R, H = (3.7, 7.6) if alto else (5.4, 5.0)
    b = Sera(2 * R + 1.9, H + 2.5, m, 0.25)
    mat = "crema" if alto else "ruggine"
    b.poli([(-R - 0.35, -0.12), (-R - 0.25, 0.14), (R + 0.25, 0.14), (R + 0.35, -0.12)], "cemento", 2.4)
    b.poli([(-R - 0.05, H), (-0.5, H + (1.15 if alto else 0.95)), (0.5, H + (1.15 if alto else 0.95)), (R + 0.05, H)], mat, 2.2 if alto else 2.6, 2)          # il tetto a cono
    if m > 7:
        for i in range(-4, 5):
            b.linea([(i * R / 4.6, H), (i * 0.11, H + (1.12 if alto else 0.92))], mat, 1.0 if i < 2 else 3.4, 0.03, 0)
    dentro, u = cisterna(b, 0, R, H, mat, 0.08, 1.5 if alto else 1.22, 7 if alto else 9, 4 + quale, 0.8 if alto else 1.4, 3.6 if alto else 3.4)
    mantello = b._id
    b.rett(-R - 0.08, H - 0.02, R + 0.08, H + 0.16, mat, 5.0 if alto else 4.6, 2)
    b.rett(-0.45, H + 0.95, 0.45, H + 1.35, "ferro", 4), b.tondo(0, H + 1.42, 0.30, "ferro", 5, 0.16)
    # il parapetto sul tetto
    q, t, X, Y = b.campi()
    for i in range(11):
        x = -R + 2 * R * (0.5 - 0.5 * cos(pi * i / 10))
        b.trave((x, H + 0.1), (x, H + 1.05), 0.05, "ferro", 3.6, 1)
    for d in (0.58, 1.05):
        b.trave((-R, H + d), (R, H + d), 0.055, "ferro", 4.6, 0)
    if alto:                                 # la scala a chiocciola attorno al mantello
        def su(q_):
            an = -1.25 + 2.35 * q_
            return R * 1.045 * sin(an), 0.2 + (H - 0.1) * q_
        n = max(6, min(38, int(H * m / 3.2)))
        pt = [su(i / n) for i in range(n + 1)]
        for dy, s, t_ in ((-0.10, 0.17, 1.2), (0.06, 0.07, 5.6)):
            b.linea([(x, y + dy) for x, y in pt], "ferro", t_, s, 0)
        if m > 9:
            for x, y in pt:
                b.trave((x, y + 0.04), (x, y + 0.95), 0.03, "ferro", 4, 0)
            b.linea([(x, y + 0.52) for x, y in pt], "ferro", 4.4, 0.03, 0)
        b.linea([(x, y + 0.97) for x, y in pt], "ferro", 6.4, 0.05, 0)
        b.trave((-R * 0.9, 0.10), (-R * 1.12, 0.10), 0.10, "ferro", 5)
    else:
        scala_a_pioli(b, (1.9, 0.15), (1.9, H + 1.0), 0.46, "ferro", 5.2, 0.32)
        if m > 9:                            # la gabbia
            for i in range(6):
                y = 2.0 + i * 0.6
                b.linea([(1.62, y), (1.70, y - 0.10), (1.90, y - 0.14), (2.10, y - 0.10), (2.18, y)], "ferro", 6, 0.035, 0)
            for x in (1.62, 1.90, 2.18):
                b.trave((x, 1.95), (x, H + 0.9), 0.03, "ferro", 5.4, 0)
        b.poli([(-3.1, 0.1), (-3.1, 1.25), (-2.1, 1.25), (-2.1, 0.1)], "ruggine", 2.2), b.tondo(-2.6, 0.72, 0.42, "ruggine", 4.6, filo=2), b.tondo(-2.6, 0.72, 0.12, "ferro", 4)
        for i in range(8):
            b.bullone(-2.6 + 0.34 * cos(i * pi / 4), 0.72 + 0.34 * sin(i * pi / 4), 0.035, "ferro", 6)
    # il tubo che esce, con la saracinesca
    x = R * 0.55 if alto else -0.6
    b.trave((x, 0.42), (x + 0.9, 0.42), 0.24, "petrolio", 4.4), b.rett(x + 0.80, 0.22, x + 0.90, 0.62, "petrolio", 6, 2), b.rett(x + 0.90, 0.24, x + 1.24, 0.60, "petrolio", 4), b.rett(x + 1.24, 0.22, x + 1.34, 0.62, "petrolio", 6, 2)
    b.trave((x + 1.07, 0.6), (x + 1.07, 0.98), 0.06, "ferro", 6), b.tondo(x + 1.07, 1.02, 0.24, "rosso", 5, 0.09)
    b.trave((x + 1.34, 0.42), (x + 1.9, 0.42), 0.22, "petrolio", 4), b.trave((x + 1.86, 0.5), (x + 1.86, -0.1), 0.22, "petrolio", 3.6, 2)
    piede_d_erba(b, -R - 0.5, R + 0.6, 40 + quale, 0.55, 3)
    f = b.finisci(0.02)
    orlo_tondo(f, dentro & (np.array(b.n) == mantello), u, R * m)
    if alto:
        f.scritta("MESA ALTA", -1.15, 6.05, 0.58, c(LUCI, 2)), righello(f, "OIL CO", -1.15, 5.20, 0.46, c(ASFALTO, 3))
        stella(f, R * 0.62, H + 1.30, 0.10)
    else:
        f.scritta("12", -2.6, 3.0, 1.0, c(NEUTRO, 8))
        stella(f, 1.9, H + 1.35, 0.10)
    return f


def tubo(b, x0, x1, y, s, mat, tono, flange=(), filo=1):
    """Un tubo steso: buio sotto, corpo, il dorso che riflette il cielo; le flange con i bulloni."""
    b.trave((x0, y), (x1, y), s, mat, tono - 1.6, filo)
    if s * b.m > 3:
        b.trave((x0, y + s * 0.12), (x1, y + s * 0.12), s * 0.62, mat, tono, 0), b.trave((x0, y + s * 0.26), (x1, y + s * 0.26), s * 0.20, mat, tono + 2.6, 0)
    for x in flange:
        b.rett(x - 0.05, y - s * 0.80, x + 0.05, y + s * 0.80, mat, tono + 0.8, 2)
        b.rett(x + 0.06, y - s * 0.80, x + 0.13, y + s * 0.80, mat, tono - 0.4, 2)


def volantino(b, x, y, r, mat="rosso", tono=5.0, piatto=0.35):
    """Una ruota da saracinesca vista di scorcio."""
    b.tondo(x, y, r, mat, tono, r * piatto, 0)
    if r * b.m > 4:
        b.tondo(x, y, r * 0.70, "nero", 1.0, r * piatto * 0.55, 0), b.trave((x - r * 0.8, y), (x + r * 0.8, y), 0.03, mat, tono - 1, 0), b.trave((x, y - r * piatto * 0.8), (x, y + r * piatto * 0.8), 0.04, mat, tono - 1, 0)
        b.tondo(x, y, r * 0.16, mat, tono + 2, filo=0)


def tubi(m, quale):
    """Fasci bassi che corrono lungo la strada, otto metri a pezzo: 1 tre tubi sulle selle; 2 uno grosso con l'anello di dilatazione e la valvola."""
    b = Sera(8.6, 2.4 if quale == 2 else 1.4, m, 0.2)
    if quale == 1:
        for x in (-3.2, -0.9, 1.5, 3.5):
            b.poli([(x - 0.16, -0.08), (x - 0.10, 0.62), (x + 0.10, 0.62), (x + 0.16, -0.08)], "legno_scuro", 3)
        tubo(b, -4.0, 4.0, 0.86, 0.17, "ferro", 4.6, (-1.9, 2.6), 1), tubo(b, -4.0, 4.0, 0.60, 0.26, "ruggine", 4.2, (0.4,), 1), tubo(b, -4.0, 4.0, 0.27, 0.34, "petrolio", 4.0, (-2.4, 2.2), 1)
        for x in (-3.2, -0.9, 1.5, 3.5):     # le fasce che li tengono
            b.trave((x, 0.05), (x, 0.98), 0.06, "ferro", 5.4, 2)
        b.trave((-0.2, 0.60), (-0.2, 1.10), 0.10, "ruggine", 4, 2), volantino(b, -0.2, 1.14, 0.20)
    else:
        for x in (-3.4, 3.2):
            b.poli([(x - 0.28, -0.08), (x - 0.20, 0.30), (x + 0.20, 0.30), (x + 0.28, -0.08)], "cemento", 3)
        tubo(b, -4.0, -1.55, 0.52, 0.44, "petrolio", 4.2, (-2.7,)), tubo(b, 1.05, 4.0, 0.52, 0.44, "petrolio", 4.2, (1.7,))
        for x, d in ((-1.35, -1), (0.85, 1)):          # i due montanti e le curve
            b.trave((x, 0.62), (x, 1.62), 0.44, "petrolio", 3.8, 2)
            for y, su in ((0.52, 1), (1.72, -1)):
                b.tondo(x, y, 0.235, "petrolio", 4.4, filo=2)
        tubo(b, -1.35, 0.85, 1.74, 0.44, "petrolio", 4.4, (-0.25,))
        b.rett(-1.62, 1.02, -1.08, 1.12, "petrolio", 6, 2), b.rett(0.58, 1.02, 1.12, 1.12, "petrolio", 6, 2)
        b.poli([(2.35, 0.26), (2.25, 0.52), (2.35, 0.82), (2.95, 0.82), (3.05, 0.52), (2.95, 0.26)], "ferro", 4.2, 2), b.rett(2.55, 0.82, 2.75, 1.10, "ferro", 5, 2), b.trave((2.65, 1.1), (2.65, 1.34), 0.06, "cromo", 6)
        volantino(b, 2.65, 1.38, 0.32)
        tubo(b, -4.0, 4.0, 0.14, 0.13, "ruggine", 4.4, (-0.4,))
        b.tondo(-0.25, 2.10, 0.13, "crema", 5), b.trave((-0.25, 1.9), (-0.25, 2.0), 0.05, "cromo", 5)
    b.sporca("petrolio", -1.0, 0.13, 3, 0.66), b.sporca("ruggine", -1.0, 0.12, 6, 0.64)
    piede_d_erba(b, -4.1, 4.1, 50 + quale, 0.38, 3.2)
    f = b.finisci(0.018)
    if quale == 2 and m > 24:
        f.linea(-0.25, 2.10, -0.19, 2.16, c(LUCI, 3), 1)
    return f


def valvola(m, _=0):
    """La testa di un pozzo chiuso: flange una sull'altra, quattro volantini rossi, il manometro, il recinto basso."""
    b = Sera(2.6, 2.4, m, 0.2)
    b.rett(-0.75, -0.06, 0.75, 0.12, "cemento", 3.6)
    b.rett(-0.16, 0.1, 0.16, 1.9, "petrolio", 3.6, 2)
    for y, l in ((0.16, 0.36), (0.44, 0.32), (0.86, 0.30), (1.22, 0.28), (1.60, 0.24)):
        b.rett(-l, y, l, y + 0.08, "petrolio", 5.4, 2)
        for i in range(5):
            b.bullone(-l + 0.05 + i * (2 * l - 0.1) / 4, y + 0.115, 0.024, "ferro", 7)
    b.rett(-0.24, 0.54, 0.24, 0.84, "petrolio", 4.4, 2), b.rett(-0.22, 1.30, 0.22, 1.58, "petrolio", 4.4, 2)
    for d in (-1, 1):
        b.trave((d * 0.2, 1.06), (d * 0.86, 1.06), 0.15, "petrolio", 4.2), b.rett(d * 0.50 - 0.05, 0.94, d * 0.50 + 0.05, 1.18, "petrolio", 5.6, 2)
        b.trave((d * 0.84, 1.10), (d * 0.84, 0.10), 0.13, "petrolio", 4.0, 2) if d > 0 else b.tondo(d * 0.86, 1.06, 0.13, "petrolio", 5)
        b.tondo(d * 0.36, 1.06, 0.15, "rosso", 5.2, filo=2), b.tondo(d * 0.36, 1.06, 0.06, "rosso", 1.5, filo=0)
    b.tondo(0, 0.69, 0.21, "rosso", 5.4, filo=2), b.tondo(0, 0.69, 0.13, "petrolio", 2, filo=0), b.trave((-0.17, 0.69), (0.17, 0.69), 0.04, "rosso", 5, 0), b.trave((0, 0.52), (0, 0.86), 0.04, "rosso", 5, 0)
    b.tondo(0, 1.44, 0.17, "rosso", 5.4, filo=2), b.tondo(0, 1.44, 0.10, "petrolio", 2, filo=0), b.trave((-0.14, 1.44), (0.14, 1.44), 0.04, "rosso", 5, 0)
    b.trave((0, 1.68), (0, 1.90), 0.07, "cromo", 6), b.tondo(0, 2.00, 0.15, "cromo", 6, filo=2), b.tondo(0, 2.00, 0.11, "crema", 8, filo=0)
    piede_d_erba(b, -0.95, 0.95, 61, 0.36, 7)
    f = b.finisci(0.016)
    if m > 20:
        f.linea(0, 2.00, 0.06, 2.06, c(LUCI, 3), max(1, 0.014 * m))
    f.metti(ombra_a_terra(f.arr(), f, m, -0.2, 1.0, 0.08, -0.05))
    return f


def fiamma(f, x, y, alta, larga, k, n=4, vento=-0.45, seme=0):
    """Una fiamma a lingue che si rincorrono: lo stesso giro in `n` disegni, dal rosso di fuori al bianco del cuore."""
    fase = 2 * pi * k / n
    lingue = [(-0.34, 0.60, 0.50, 0.0), (0.34, 0.66, 0.50, 2.1), (-0.10, 1.00, 0.66, 4.0), (0.14, 0.82, 0.58, 5.4)]
    for col, ks, kl in ((c(LUCI, 2), 1.0, 1.0), (c(SISTEMA, 7), 0.90, 0.84), (c(TERRA, 10), 0.74, 0.70), (c(PAGLIA, 11), 0.52, 0.50), (c(LUCI, 15), 0.28, 0.28)):
        for i, (dx, l, w, p) in enumerate(lingue):
            o = sin(fase + p + seme)
            S.lingua(f, x + dx * larga * 0.55 * (0.5 + 0.5 * kl), y, alta * l * ks * (0.88 + 0.24 * o), larga * w * kl * 0.62, (vento * alta * l + 0.17 * alta * cos(fase + p * 1.7 + seme)) * ks ** 1.4, col)
    if f.m > 7:                              # i brandelli che si staccano, uno per disegno più in alto
        for i in range(3):
            q = ((k / n) + i / 3) % 1
            px, py = x + vento * alta * (0.95 + 0.55 * q) + 0.10 * alta * sin(4 * q + i), y + alta * (0.92 + 0.42 * q)
            r = 0.055 * alta * (1 - q)
            f.poli([(px - r, py - r * 0.6), (px + r * 0.6, py - r), (px + r * 0.2, py + r * 1.6)], c(SISTEMA, 7) if q < 0.5 else c(LUCI, 2))


def fiaccola(m, k):
    """La ciminiera sottile dove brucia il gas di scarto: dodici metri, tre tiranti, la fiamma piegata dal vento di mare."""
    b = Sera(9.0, 16.0, m, 0.2)
    b.poli([(-0.7, -0.08), (-0.5, 0.35), (0.5, 0.35), (0.7, -0.08)], "cemento", 3)
    for x, y in ((-4.0, 9.4), (4.0, 9.4), (2.4, 6.4), (-2.4, 6.4)):
        b.linea([(x, 0.0), (0, y)], "ferro", 3.4, 0.03, 0)
    b.trave((0, 0.3), (0, 11.4), 0.34, "ferro", 3.2, 2, 0.26), b.trave((-0.03, 0.4), (-0.03, 11.4), 0.10, "ferro", 5.2, 0)
    for y in (3.2, 6.4, 9.4):
        b.rett(-0.27, y - 0.07, 0.27, y + 0.07, "ferro", 5.2, 2)
    scala_a_pioli(b, (-0.36, 0.4), (-0.34, 10.6), 0.26, "ferro", 3.6, 0.36)
    b.rett(-0.80, 10.55, 0.62, 10.66, "ferro", 5)
    for x in (-0.78, -0.3, 0.3, 0.60):
        b.trave((x, 10.6), (x, 11.35), 0.04, "ferro", 4)
    b.trave((-0.80, 11.35), (0.62, 11.35), 0.045, "ferro", 5, 0)
    b.poli([(-0.17, 11.35), (-0.30, 12.0), (0.30, 12.0), (0.17, 11.35)], "ruggine", 5, 2)
    tubo(b, 0.1, 3.6, 0.30, 0.22, "petrolio", 4, (1.3,)), b.rett(2.0, 0.2, 2.5, 0.95, "petrolio", 4.4, 2), volantino(b, 2.25, 1.08, 0.24)
    piede_d_erba(b, -1.6, 3.8, 71, 0.55, 4)
    f = b.finisci(0.02)
    f.rett(-0.30, 11.90, 0.30, 12.02, c(PAGLIA, 11), 1), f.rett(-0.26, 11.5, -0.12, 11.9, c(TERRA, 8), 1)          # la bocca accesa dalla fiamma
    f.rett(-0.72, 11.32, 0.58, 11.38, c(TERRA, 9), 1)
    fiamma(f, 0.0, 11.96, 3.1, 1.05, k, vento=-0.30)
    return f


def fusto_veste(rampa, fascia):
    """Un barile di petrolio: due cerchi, la fascia di colore, il coperchio buio, la ruggine sui bordi."""
    def veste(x, y, s, phi, raggio, tappo, luce, m):
        sporco = rumore(x.shape[1], x.shape[0], max(1.5, 0.06 * m), 5)
        u = np.clip(x / 0.29, -1, 1) if not tappo.all() else x
        t = 1.0 + 3.4 * np.exp(-((u + 0.30) / 0.42) ** 2) - 0.8 * (sporco > 0.70)
        cerchio = np.abs(np.abs(s) - 0.34) * 0.44 * m
        t = t + 1.4 * ((cerchio < 1.3) & (m > 14))
        a = rampa[np.clip(np.floor(t + 0.5), 0, len(rampa) - 1).astype(int)]
        if fascia is not None:
            a = np.where(np.abs(s) < 0.25, fascia[np.clip(np.floor(t + 0.5), 0, len(fascia) - 1).astype(int)], a)
        a = np.where((s > 1 - 1.5 / (0.44 * m)) & ~tappo, c(ASFALTO, 11), a)
        a = np.where((np.abs(np.abs(s) - 0.92) < 0.07) & (sporco > 0.62) & ~tappo & (m > 20), c(TERRA, 4), a)
        dentro = np.where(raggio > 0.90, c(ASFALTO, 10), np.where(np.hypot(raggio * np.cos(phi) - 0.5, raggio * np.sin(phi)) < 0.17, c(CROMO, 7), c(ASFALTO, 6)))
        return np.where(tappo, dentro, a)
    return veste


BARILI = {"blu": scala((MARE, 0, 1, 2, 4, 5, 7, 8)), "rosso": scala((TERRA, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 2), (LUCI, 3)), "ruggine": scala((TERRA, 0, 1, 2, 3, 4, 5, 6)),
          "crema": scala((NEUTRO, 3, 5, 6, 7, 8, 9, 10)), "verde": scala((CIPRESSO, 1, 2, 4, 5, 6, 7, 8))}


def un_barile(m, colore, fascia=None, steso=0.0):
    asse, y = ((0, cos(S.INCLINA), sin(S.INCLINA)), 0.44 * cos(S.INCLINA)) if not steso else ((cos(steso), -sin(steso) * sin(S.INCLINA), sin(steso) * cos(S.INCLINA)), 0.285)
    f, a, _ = S.fusto(m, asse, 0.29, 0.44, (0, y), fusto_veste(BARILI[colore], BARILI[fascia] if fascia else None), 0.0, (), 1.4, 1.1)
    a = P.bordo(a, c(SISTEMA, 6)) if m > 10 else a
    return filo_di_sole(pulisci(a), max(1, round(0.022 * m))), f.ax, f.ay


def fusti(m, _=0):
    """Sei barili: tre in piedi, uno sopra gli altri, uno rovesciato nella sua pozza nera."""
    f = Foglio(3.6, 2.2, m, 0.25)
    f.tondo(1.05, 0.0, 0.75, c(SISTEMA, 6), 0.075), f.tondo(1.25, 0.012, 0.42, c(CIELO, 1), 0.030), f.tondo(1.40, 0.014, 0.18, c(CIELO, 5), 0.014)
    for x, y, col, fa, st in ((-1.05, 0.07, "verde", None, 0), (-0.42, 0.10, "rosso", "crema", 0), (-0.74, 0.96, "ruggine", None, 0), (-1.28, 0.0, "blu", "crema", 0), (-0.10, 0.0, "ruggine", None, 0), (0.78, 0.02, "blu", None, 0.42)):
        S.incolla(f, un_barile(m, col, fa, st), x, y)
    a = f.arr()
    f.metti(ombra_a_terra(a, f, m, -0.6, 1.25, 0.10, -0.03))
    return f


# ------------------------------------------------------------------------------------------------------------------------- la baracca

def baracca(m, _=0):
    """L'ufficio del pozzo: assi imbiancate, il tetto di lamiera, la finestra accesa con il guardiano, la porta, il telefono, la bombola."""
    b = Sera(8.6, 5.0, m, 0.2)
    b.rett(-3.4, -0.05, 2.9, 0.38, "nero", 0.8, 0)
    for x in (-3.2, -1.4, 0.6, 2.7):
        b.rett(x - 0.2, -0.05, x + 0.2, 0.36, "cemento", 3.2)
    tavole(b, -3.4, 0.36, 2.9, 3.05, "crema", 2.6, 6, 0.185)
    b.rett(2.72, 0.36, 2.92, 3.05, "crema", 4.0, 2), b.rett(-3.42, 0.36, -3.24, 3.05, "crema", 1.6)
    # il comignolo e il tetto
    b.rett(-2.3, 3.2, -2.06, 4.55, "ferro", 3.4, 2), b.poli([(-2.42, 4.55), (-2.18, 4.78), (-1.94, 4.55)], "ferro", 4.4)
    b.poli([(-3.85, 2.92), (-3.55, 3.95), (3.05, 3.95), (3.35, 2.92)], "ruggine", 3.0, 2)
    if m > 9:
        for i in range(27):
            q = i / 26
            b.linea([(-3.80 + 7.1 * q, 2.95), (-3.52 + 6.54 * q, 3.92)], "ruggine", 1.6 if i % 2 else 4.4, 0.045, 0)
    b.rett(-3.88, 2.86, 3.38, 2.98, "ruggine", 5.0, 0)
    # la porta con la tettoia e i gradini
    b.rett(1.05, 0.36, 2.15, 2.62, "legno_scuro", 3.0), b.rett(1.14, 0.38, 2.06, 2.54, "petrolio", 4.6), b.rett(1.26, 0.52, 1.94, 1.30, "petrolio", 3.2, 0)
    b.rett(0.95, 0.24, 2.3, 0.36, "legno", 4.8), b.rett(1.05, 0.06, 2.45, 0.20, "legno", 4.2), b.trave((2.42, 0.1), (2.42, 1.15), 0.06, "legno", 4.6, 2), b.trave((2.42, 1.12), (2.0, 1.32), 0.05, "legno", 5)
    # la finestra
    b.rett(-2.62, 1.10, -0.18, 2.52, "legno_scuro", 2.0), b.rett(-2.72, 0.98, -0.08, 1.12, "legno", 5.6)
    # la bombola, i tubi appoggiati, la bacheca
    b.rett(-3.98, 0.12, -3.52, 1.42, "crema", 4.2, 2), b.tondo(-3.75, 1.42, 0.23, "crema", 4.8, 0.13), b.rett(-3.80, 1.52, -3.70, 1.70, "ferro", 5)
    for i in range(4):
        b.trave((3.55 + 0.12 * i, 0.0), (3.00 + 0.07 * i, 2.75 - 0.2 * (i % 2)), 0.075, "ruggine", 3.6 + 0.6 * (i % 2), 2)
    b.rett(0.10, 1.35, 0.78, 2.25, "legno_scuro", 2.4)
    b.sporca("crema", -0.9, 0.16, 4, 0.66, 2.0), b.sporca("ruggine", -1.0, 0.2, 7, 0.62)
    piede_d_erba(b, -4.1, 0.9, 81, 0.48, 4), piede_d_erba(b, 2.6, 4.1, 82, 0.5, 4)
    f = b.finisci(0.02)
    # dentro la finestra: la parete, la carta dei pozzi, la lampada, il guardiano al tavolo
    x0, y0, x1, y1 = -2.50, 1.20, -0.30, 2.42
    f.rett(x0, y0, x1, y1, c(PAGLIA, 11)), f.rett(x0, y0, x1, y0 + 0.40, c(PAGLIA, 9)), f.rett(x0, y0, x1, y0 + 0.17, c(TERRA, 9)), f.rett(x0, y1 - 0.14, x1, y1, c(PAGLIA, 12))
    f.rett(-0.98, 1.72, -0.42, 2.16, c(NEUTRO, 13)), f.linea(-0.92, 1.80, -0.62, 2.08, c(LUCI, 3), 1), f.linea(-0.80, 2.10, -0.50, 1.78, c(MARE, 6), 1)
    f.linea(-1.72, y1, -1.72, 2.22, c(TERRA, 2), 1), f.poli([(-1.92, 2.10), (-1.52, 2.10), (-1.63, 2.24), (-1.81, 2.24)], c(CIPRESSO, 5)), f.rett(-1.84, 2.05, -1.60, 2.10, c(LUCI, 15), 1)
    if m >= 6:
        F.metti(f, -1.72, y0 + 0.02, m * 0.92, 14, "beve", False, "")
    f.rett(-2.32, y0, -1.10, y0 + 0.10, c(TERRA, 3)), f.rett(-2.22, y0 + 0.10, -2.02, y0 + 0.36, c(SISTEMA, 6)), f.rett(-1.22, y0 + 0.10, -1.02, y0 + 0.20, c(LUCI, 3), 1)          # il tavolo, la radio, il telefono
    for x in (x0, (x0 + x1) / 2, x1):
        f.rett(x - 0.03, y0, x + 0.03, y1, c(TERRA, 3), 1)
    f.rett(x0, 1.78, x1, 1.83, c(TERRA, 3), 1)
    f.rett(-2.70, 1.07, -0.10, 1.11, c(PAGLIA, 10), 1)                   # la luce cade sul davanzale e sulle assi
    f.rett(1.30, 1.55, 1.90, 2.38, c(TERRA, 3)), f.rett(1.34, 1.59, 1.86, 2.34, c(PAGLIA, 10)), f.rett(1.34, 1.59, 1.86, 1.80, c(TERRA, 9)), f.rett(1.58, 1.59, 1.62, 2.34, c(TERRA, 3), 1)
    f.rett(1.17, 1.40, 1.23, 1.48, c(PAGLIA, 11), 1)
    f.rett(0.16, 1.41, 0.72, 2.19, c(NEUTRO, 6)), f.rett(0.22, 1.88, 0.44, 2.12, c(NEUTRO, 10)), f.rett(0.48, 1.80, 0.66, 2.10, c(PAGLIA, 9)), f.rett(0.24, 1.50, 0.62, 1.76, c(NEUTRO, 9))
    f.rett(-1.02, 2.58, 0.96, 2.84, c(SISTEMA, 6)), f.rett(-0.99, 2.61, 0.93, 2.81, c(CIPRESSO, 4)), righello(f, "OFFICE", -0.03, 2.64, 0.145, c(NEUTRO, 11))
    f.linea(1.6, 2.72, 1.6, 2.80, c(ASFALTO, 6), 1), f.poli([(1.42, 2.66), (1.78, 2.66), (1.68, 2.78), (1.52, 2.78)], c(ASFALTO, 7)), stella(f, 1.60, 2.62, 0.055)
    a = f.arr()                              # sotto la lampada le tinte della porta e dei gradini si scaldano
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    cono = (np.abs(X - 1.6) < 0.16 + 0.34 * (2.62 - Y)) & (Y < 2.62) & (Y > 0.0)
    for da, per in ((c(CIPRESSO, 5), c(VERDE, 7)), (c(CIPRESSO, 4), c(VERDE, 6)), (c(CIPRESSO, 3), c(VERDE, 5)), (c(CIPRESSO, 2), c(VERDE, 4)), (c(NEUTRO, 5), c(TERRA, 8)), (c(NEUTRO, 6), c(TERRA, 9)), (c(NEUTRO, 4), c(TERRA, 6)), (c(NEUTRO, 7), c(LUCI, 8)),
                    (c(NEUTRO, 3), c(TERRA, 5)), (c(TERRA, 1), c(TERRA, 4)), (c(ASFALTO, 8), c(TERRA, 7)), (c(ASFALTO, 12), c(LUCI, 8))):
        a = np.where(cono & (f.arr() == da), per, a)
    f.metti(ombra_a_terra(a, f, m, -0.5, 3.9, 0.11, -0.06))
    return f


# ------------------------------------------------------------------------------------------------------------------------- piante e sassi

def cespuglio(m, seme, largo=1.7, alto=1.0):
    """Artemisia: cuscini di rametti fini, grigioazzurri, più chiari in cima, con il legno scuro sotto."""
    b = Sera(largo * 1.5 + 0.3, alto * 1.45, m, 0.12)
    r = caso(seme, 9)
    for i in range(9):
        a = pi * (0.12 + 0.76 * r.random())
        b.trave((0.1 * (r.random() - 0.5), 0.0), (largo * 0.42 * cos(a), alto * 0.62 * sin(a)), 0.05, "legno_scuro", 2.0, 0, 0.02)
    cuscini = []
    for i in range(15):
        a, d = pi * r.random(), r.random() ** 0.6
        cuscini.append((largo * 0.44 * d * cos(a), alto * (0.20 + 0.52 * d * sin(a)), 0.17 + 0.10 * r.random()))
    cuscini.sort(key=lambda q: -q[1])
    for x, y, R in cuscini:
        R *= largo / 1.5
        t = 3.0 + 2.6 * (y / alto) + 1.0 * x / largo
        b.pezzo(1)
        b.tondo(x, y, R * 0.92, "salvia", t - 0.9, R * 0.74, stesso=True)
        n = int(min(46, 9 + R * R * m * m * 0.30))
        for k in range(n):                   # i rametti: dritti in su, a ventaglio
            g = r.random(4)
            a, d = 2 * pi * g[0], g[1] ** 0.5
            px, py = x + R * d * cos(a), y + R * 0.78 * d * sin(a)
            va = 0.55 * (px - x) / R + 0.35 * (g[2] - 0.5)
            l = (0.075 + 0.07 * g[3]) * largo / 1.5
            su = (py - y) / R
            b.linea([(px, py), (px + va * l, py + l)], "salvia", t + 1.6 * su + 1.3 * va + 0.8 * (g[2] - 0.5) + (1.2 if su > 0.45 else 0), 0.016, stesso=True)
    f = b.finisci(0.012, 0.8, 0.8)
    a = filo_di_sole(f.arr(), max(1, round(0.012 * m)), MATERIE["salvia"][1])
    a[f.ay + 1 :] = 0
    f.metti(ombra_a_terra(a, f, m, -0.12, largo * 0.46, 0.06, -0.01))
    return f


def rotolacampo(m, _=0):
    """Una palla di sterpi secchi: archi incrociati, dietro viola e davanti paglia."""
    b = Sera(1.2, 1.15, m, 0.12)
    r = caso(5, 5)
    b.tondo(0, 0.46, 0.34, "erba", 0.6, filo=3)
    n = int(min(120, 14 + 1.6 * m))
    for i in range(n):
        g = r.random(5)
        q = i / n
        a0, l, R = 2 * pi * g[0], 0.9 + 1.7 * g[1], 0.40 + 0.05 * g[2]
        cx, cy, sch = 0.10 * (g[3] - 0.5), 0.46 + 0.10 * (g[4] - 0.5), 0.05 + 0.90 * r.random()
        gira = pi * r.random()
        pt = []
        for j in range(8):
            a = a0 + l * j / 7
            u, v = R * cos(a), R * sch * sin(a)
            pt.append((cx + u * cos(gira) - v * sin(gira), cy + u * sin(gira) + v * cos(gira)))
        mx, my = pt[4][0], pt[4][1] - 0.46
        b.linea(pt, "erba", 2.0 + 3.8 * q + 5.0 * (0.62 * mx + 0.42 * my) + (1.6 if q > 0.8 else 0), 0.013, 3)
    for i in range(18 if m > 20 else 6):     # le punte che scappano
        a = 2 * pi * r.random()
        b.linea([(0.40 * cos(a), 0.46 + 0.40 * sin(a)), (0.49 * cos(a + 0.12), 0.46 + 0.47 * sin(a + 0.12))], "erba", 4.0 + 3.4 * cos(a - 0.5), 0.0, 3)
    f = b.finisci(filo=False)
    a = f.arr()
    a[f.ay + 1 :] = 0
    f.metti(ombra_a_terra(a, f, m, -0.10, 0.42, 0.045, 0.0))
    return f


def sasso(m, seme, alto):
    f = S.masso(m, seme, alto)
    f.metti(di_sera(f.arr(), m, 0.03))
    return f


def eucalipto(m, seme, alto, largo):
    """Alto e spettinato: il tronco chiaro che si spella, i rami nudi, le foglie che pendono a ciocche e lasciano vedere il cielo."""
    b = Sera(largo * 1.45, alto + 2.6, m, 0.2)
    r = caso(seme, 4)
    asse = lambda y: 0.05 * alto * sin(2.3 * y / alto + seme) + 0.012 * alto * sin(7 * y / alto + seme * 2)
    ciocche = []
    def ramo(x, y, an, l, s, liv):
        n = 6
        pt = [(x, y)]
        for i in range(n):
            an += (0.10 if an < pi / 2 else -0.10) * 0.6 + 0.34 * (r.random() - 0.5)
            x, y = x + l / n * cos(an), y + l / n * sin(an)
            pt.append((x, y))
        for i in range(n):
            b.trave(pt[i], pt[i + 1], s * (1 - 0.11 * i), "legno", 4.4 + 1.0 * (liv == 0), 2, s * (1 - 0.11 * (i + 1)))
        if liv < 2:
            for i in ((2, 3, 4, 5, 6) if liv == 0 else (3, 5, 6)):
                d = 1 if (i + liv) % 2 else -1
                ramo(*pt[i], an * 0.35 + (pi / 2) * 0.65 + d * (0.55 + 0.45 * r.random()), l * (0.46 + 0.12 * r.random()), s * 0.48, liv + 1)
        if liv > 0:
            for i in ((3, 5, 6) if liv == 1 else (3, 6)):
                ciocche.append((*pt[i], 0.62 + 0.42 * r.random(), r.random()))
    n = 16
    H = alto * 0.80
    for d, q0 in ((-1, 0.40), (1, 0.47), (-1, 0.56), (1, 0.64), (-1, 0.73), (1, 0.80)):
        y = H * q0 / 0.80 * 0.98
        ramo(asse(y), y, pi / 2 - d * (0.62 + 0.25 * r.random()) * (1.2 - 0.5 * q0), largo * (0.56 - 0.22 * q0), 0.020 * alto * (1.1 - q0), 0)
    ramo(asse(H), H, pi / 2 + 0.1, alto * 0.15, 0.010 * alto, 0)
    centro_x, centro_y = asse(alto * 0.7), alto * 0.72
    ciocche = [q[:3] for q in ciocche if q[3] < 0.56]          # rada: fra una ciocca e l'altra deve passare il cielo
    ciocche.sort(key=lambda q: q[1] + 0.8 * r.random())
    def ciocca(x, y, g, dietro):
        """Foglie a falce che pendono: un ventaglio che cade."""
        z = g * alto / 17
        lato = (x - centro_x) / (largo * 0.5)
        t = (1.0 if dietro else 2.2) + 1.5 * (y - centro_y) / (alto * 0.3) + 1.5 * lato
        b.pezzo(1)
        n = int(max(5, min(34, 1.9 * z * m)))
        b.tondo(x, y - 0.05 * z, 0.36 * z, "foglie", t - 0.7, 0.24 * z, stesso=True)
        for i in range(n):
            q = r.random(4)
            px, py = x + 1.05 * z * (q[0] - 0.5), y + 0.42 * z * (q[1] - 0.35) + 0.12 * z * (1 - abs(2 * q[0] - 1))
            l, va = (0.38 + 0.34 * q[2]) * z, 0.55 * (q[0] - 0.5) + 0.12
            su = (py - y) / z
            tt = t + 2.2 * su + 1.4 * (q[0] - 0.4) + 0.9 * (q[3] - 0.5)
            b.poli([(px, py), (px + va * l * 0.5 + 0.055 * z, py - l * 0.5), (px + va * l * 1.5, py - l * 1.25), (px + va * l * 0.4 - 0.030 * z, py - l * 0.45)], "foglie", tt, stesso=True)
    for i, (x, y, g) in enumerate(ciocche):
        if i % 3 == 0:
            ciocca(x - 0.2, y + 0.1, g * 1.05, True)
    # il tronco: chiaro, con le strisce di corteccia
    for i in range(n):
        ya, yb = H * i / n, H * (i + 1) / n + 0.05
        sa, sb = (0.019 * alto * (1 - 0.62 * y / H) + 0.014 * alto * np.exp(-y * 1.6) for y in (ya, yb))
        b.poli([(asse(ya) - sa, ya), (asse(yb) - sb, yb), (asse(yb) + sb, yb), (asse(ya) + sa, ya)], "legno", 5.2, 2, stesso=i > 0)
    for i in range(int(min(40, 2.2 * m)) if m > 8 else 0):
        g = r.random(4)
        y = H * 0.96 * g[0]
        s = 0.019 * alto * (1 - 0.62 * y / H)
        x = asse(y) + s * 1.5 * (g[1] - 0.55)
        b.linea([(x, y), (asse(y - 0.9) + (x - asse(y)) * 1.05, y - 0.35 - 0.8 * g[2])], "legno", 2.2 if g[3] < 0.6 else 7.6, 0.045, 0)
    for i in range(5):                       # la scorza che pende
        y = alto * (0.12 + 0.09 * i)
        d = -1 if i % 2 else 1
        x = asse(y) + d * 0.018 * alto * (1 - 0.5 * y / H)
        b.linea([(x, y + 0.5), (x + d * 0.16, y), (x + d * 0.10, y - 0.6)], "ruggine", 3.6, 0.06, 1)
    for i, (x, y, g) in enumerate(ciocche):
        if i % 3:
            ciocca(x, y, g, False)
    piede_d_erba(b, -0.10 * alto, 0.10 * alto, seme + 90, 0.45, 5)
    f = b.finisci(0.022, 0.9, 0.9)
    return f


def palma_magra(m, _=0):
    """La palma dei viali: uno stelo altissimo e un ciuffo piccolo, con la gonna di foglie secche."""
    b = Sera(4.6, 14.6, m, 0.15)
    r = caso(17)
    asse = lambda y: 0.55 * (y / 12.6) ** 2.1 - 0.12 * sin(y / 4.0)
    n = 26
    for i in range(n):
        ya, yb = 12.4 * i / n, 12.4 * (i + 1) / n + 0.02
        sa, sb = (0.115 + 0.11 * np.exp(-y * 1.1) + 0.02 * (y > 11) for y in (ya, yb))
        b.poli([(asse(ya) - sa, ya), (asse(yb) - sb, yb), (asse(yb) + sb, yb), (asse(ya) + sa, ya)], "legno", 3.6 + 0.9 * (i % 2) * (m > 12), 2, stesso=i > 0)
    if m > 18:
        for i in range(60):
            y = 12.2 * i / 60
            b.linea([(asse(y) - 0.10, y), (asse(y) + 0.06, y + 0.02)], "legno", 2.0, 0.02, 0)
    x0, y0 = asse(12.5), 12.55
    for i in range(int(30 if m > 12 else 12)):          # la gonna secca
        an = pi * r.random()
        l = 0.75 + 0.75 * r.random()
        b.linea([(x0 + 0.1 * cos(an), y0), (x0 + 0.38 * cos(an), y0 - 0.45 * l), (x0 + 0.30 * cos(an), y0 - l)], "ruggine", 2.0 + 2.6 * r.random() + 1.4 * cos(an), 0.05, 3)
    fronde = sorted(((sin(2 * pi * i * 0.618), 2 * pi * i * 0.618, i % 3) for i in range(20)))[::-1]
    for prof, an, giro in fronde:
        lato = cos(an)
        lunga = (1.55, 1.75, 1.60)[giro] * (0.45 + 0.55 * abs(lato) ** 0.7)
        sale, cade = (0.70, 1.75, 3.00)[giro], (1.35, 1.05, 0.55)[giro]
        d = 1 if lato > 0 else -1
        spina = [(x0 + d * lunga * q, y0 + sale * q - (sale + cade * 0.75) * q * q) for q in (j / 8 for j in range(9))]
        t = (1.6 if prof > 0 else 3.2) + 1.3 * lato + 0.6 * giro
        b.pezzo(1)
        for j in range(1, 9):
            (x, y), q = spina[j], j / 8
            lf = 0.40 * sin(pi * min(1, 0.18 + 0.80 * q)) ** 0.7
            b.poli([spina[j - 1], (x + d * 0.10, y - lf), (x + d * 0.04, y - lf * 0.2)], "foglie", t - 0.9, stesso=True)
            b.linea([(x, y), (x + d * 0.30 * lf, y + 0.52 * lf)], "foglie", t + 1.8, 0.03, stesso=True) if m > 8 else None
        b.linea(spina, "foglie", t + 1.4, 0.04, stesso=True)
    for i in range(7):                       # le foglie nuove, dritte al centro
        va = (i - 3) * 0.16
        b.linea([(x0, y0), (x0 + va * 0.6, y0 + 0.62), (x0 + va * 1.5, y0 + 1.02 - 0.05 * abs(i - 3))], "foglie", 4.0 + 0.6 * i, 0.05, 1)
    piede_d_erba(b, -0.7, 0.7, 95, 0.4, 7)
    return b.finisci(0.02, 0.9, 0.9)


# ------------------------------------------------------------------------------------------------------------------------- staccionata e pali

def staccionata(m, _=0):
    """Quattro metri da ripetere: tre assi consumate, due pali. Ai bordi le assi hanno sempre la stessa quota, così i moduli si attaccano."""
    b = Sera(4.8, 1.75, m, 0.15)
    r = caso(6)
    for i, (y, s) in enumerate(((0.36, 0.145), (0.74, 0.150), (1.13, 0.155))):
        cala = (0.05, -0.02, 0.035)[i]
        pt = [(-2.4, y), (-2.0, y), (-1.0, y - cala), (0.1 * (i - 1), y - cala * 1.8), (1.0, y - cala), (2.0, y), (2.4, y)]
        b.poli([(x, v + s / 2) for x, v in pt] + [(x, v - s / 2) for x, v in pt[::-1]], "legno", 5.0 + 0.5 * i, 0)
        if m > 14:
            for _ in range(16):
                g = r.random(3)
                x = -2.3 + 4.4 * g[0]
                v = float(np.interp(x, [p[0] for p in pt], [p[1] for p in pt])) + s * 0.62 * (g[1] - 0.5)
                b.linea([(x, v), (x + 0.12 + 0.35 * g[2], v)], "legno", 3.2 if g[1] < 0.6 else 6.6, 0.012, 0)
    for x, h, st in ((-1.0, 1.42, 0.03), (1.0, 1.36, -0.04)):
        b.poli([(x - 0.085, -0.08), (x - 0.080 + st, h - 0.05), (x - 0.02 + st, h + 0.02), (x + 0.080 + st, h - 0.03), (x + 0.085, -0.08)], "legno", 3.8, 2)
        for y in (0.36, 0.74, 1.12):
            b.bullone(x - 0.02, y, 0.016, "ferro", 7)
        if m > 24:
            b.linea([(x - 0.02, 0.15), (x + st - 0.03, h - 0.12)], "legno", 2.4, 0.012, 0)
    b.linea([(0.42, 1.20), (0.52, 0.98), (0.47, 0.82)], "ferro", 5, 0.012, 0) if m > 20 else None
    piede_d_erba(b, -2.0, 2.0, 101, 0.34, 4.5)
    f = b.finisci(0.014)
    a = f.arr()                              # il modulo è tagliato netto a quattro metri
    l = round(4 * m)
    x0 = f.ax - l // 2
    a[:, :x0] = 0
    a[:, x0 + l :] = 0
    f.metti(a)
    return f


def palo_grezzo(b, x, H, s, tono=3.4):
    """Un palo di legno con le crepe e il numero di latta."""
    b.trave((x, -0.1), (x, H), s * 2, "legno_scuro", tono, 2, s * 1.55)
    b.trave((x - s * 0.35, 0), (x - s * 0.25, H - 0.05), s * 0.6, "legno_scuro", tono + 1.6, 0) if s * b.m > 2.5 else None
    if b.m > 20:
        r = caso(int(H * 10))
        for _ in range(26):
            g = r.random(3)
            y = (H - 0.8) * g[0]
            b.linea([(x + s * 1.3 * (g[1] - 0.5), y), (x + s * 1.3 * (g[1] - 0.5), y + 0.2 + 0.4 * g[2])], "legno_scuro", tono - 2.2, 0.0, 0)


def palo_luce(m, _=0):
    """Il palo di legno con il lampione: braccio di tubo, piatto smaltato, la lampadina accesa. Il braccio va verso sinistra, come nella Litoranea."""
    b = Sera(4.2, 8.8, m, 0.15)
    palo_grezzo(b, 0.0, 8.3, 0.12)
    pt = [(-0.05, 7.05), (-0.45, 7.55), (-0.95, 7.72), (-1.45, 7.66)]
    b.linea(pt, "ferro", 4.2, 0.07), b.trave((-0.06, 7.75), (-0.62, 7.64), 0.04, "ferro", 5)
    b.poli([(-1.95, 7.38), (-1.70, 7.56), (-1.56, 7.72), (-1.34, 7.72), (-1.20, 7.56), (-0.95, 7.38)], "petrolio", 5.2, 2)
    b.rett(-0.62, 7.96, 0.62, 8.08, "legno_scuro", 4.4)
    for x in (-0.52, 0.52):
        b.rett(x - 0.05, 8.08, x + 0.05, 8.26, "cromo", 6)
    b.rett(0.10, 3.3, 0.30, 3.75, "ferro", 4.6, 2), b.trave((0.12, 3.7), (0.10, 7.0), 0.025, "ferro", 3, 0)
    b.rett(-0.10, 1.75, 0.10, 2.05, "giallo", 5.4, 0)
    piede_d_erba(b, -0.55, 0.55, 111, 0.42, 8)
    f = b.finisci(0.018)
    f.rett(-1.90, 7.33, -1.00, 7.40, c(PAGLIA, 12), 1), f.tondo(-1.45, 7.32, 0.15, c(PAGLIA, 11), 0.13), f.tondo(-1.45, 7.31, 0.10, c(LUCI, 15), 0.09)
    f.linea(-0.95, 7.68, -0.50, 7.52, c(TERRA, 9), 1) if m > 9 else None          # la luce sotto il braccio e sul fianco del palo
    if m > 9:
        f.rett(-0.12, 5.9, -0.07, 7.3, c(TERRA, 7), 1), f.rett(-0.12, 6.6, -0.07, 7.2, c(TERRA, 10), 1)
    return f


def palo_fili(m, _=0):
    """Il palo della linea che porta corrente ai pozzi: due traverse, gli isolatori, il trasformatore, il tirante."""
    b = Sera(4.4, 10.4, m, 0.15)
    b.linea([(0.05, 7.6), (1.95, 0.0)], "ferro", 4, 0.02, 0)
    palo_grezzo(b, 0.0, 9.8, 0.145)
    if m > 12:
        for i in range(10):
            d = 1 if i % 2 else -1
            b.trave((d * 0.12, 2.6 + 0.52 * i), (d * 0.29, 2.6 + 0.52 * i), 0.028, "ferro", 6)
    for y, l in ((9.25, 1.65), (8.35, 1.35)):
        for d in (-1, 1):
            b.trave((d * l * 0.60, y - 0.05), (d * 0.05, y - 0.62), 0.05, "ferro", 3.6)
        b.rett(-l, y - 0.09, l, y + 0.09, "legno_scuro", 4.4, 2)
        for x in (-0.92, -0.45, 0.45, 0.92):
            b.rett(x * l - 0.02, y + 0.09, x * l + 0.02, y + 0.18, "ferro", 5), b.poli([(x * l - 0.075, y + 0.16), (x * l - 0.05, y + 0.32), (x * l + 0.05, y + 0.32), (x * l + 0.075, y + 0.16)], "salvia", 6.4, 2)
    for i, x in enumerate((-0.42, 0.42)):    # i due trasformatori, a barilotto
        b.rett(x - 0.21, 6.55, x + 0.21, 7.35, "ferro", 4.2, 2), b.rett(x - 0.14, 6.58, x - 0.03, 7.32, "ferro", 6.2, 0), b.rett(x - 0.24, 7.32, x + 0.24, 7.42, "ferro", 5.4, 2)
        b.rett(x - 0.10, 7.42, x - 0.04, 7.60, "salvia", 6), b.rett(x + 0.05, 7.42, x + 0.11, 7.60, "salvia", 6)
    b.rett(-0.24, 6.75, 0.24, 6.86, "ferro", 3)
    b.linea([(-0.49, 7.6), (-0.62, 8.35)], "nero", 1, 0.0, 0), b.linea([(0.50, 7.6), (0.61, 8.35)], "nero", 1, 0.0, 0)
    b.rett(-0.12, 1.7, 0.12, 2.05, "giallo", 5.6, 0)
    piede_d_erba(b, -0.6, 0.6, 121, 0.42, 8)
    f = b.finisci(0.018)
    f.scritta("47", 0.0, 1.80, 0.13, c(SISTEMA, 6))
    return f


# ------------------------------------------------------------------------------------------------------------------------- la gente

UOMO, DONNA = S.UOMO, S.DONNA
stoffa, tinte = F.stoffa, F.r
S.RAGAZZI["minigonna"] = S.RAGAZZI["minigonna"] | dict(pantaloni=stoffa(CIPRESSO, 7))
S.RAGAZZI.update({                           # chi viene quassù la sera: operai a fine turno, liceali, chi ha una chitarra a casa
    "operaio": dict(UOMO, pelle=F.PELLI[1], capelli=F.CHIOME[0], taglio="corto", testa="berretto", cappello=stoffa(PAGLIA, 10), occhiali=False, barba=True, maglia=stoffa(MARE, 6), sotto=S.PANNA,
                    capo="camicia", maniche=True, pantaloni=S.JEANS, robusto=1.14, alto=1.02, tasche=True),
    "righe": dict(DONNA, pelle=F.PELLI[0], capelli=F.CHIOME[0], taglio="caschetto", testa="", occhiali=False, maglia=S.PANNA, sotto=stoffa(MARE, 6), capo="righe", maniche=True, pantaloni=stoffa(LUCI, 3),
                  robusto=0.90, alto=0.95, zampa=True),
    "surf": dict(UOMO, pelle=F.PELLI[2], capelli=F.CHIOME[3], taglio="ciuffo", testa="", occhiali=False, barba=False, maglia=stoffa(PAGLIA, 11), sotto=stoffa(CIPRESSO, 9), capo="fascia", maniche=False,
                 pantaloni=S.JEANS_CHIARI, robusto=1.02, alto=1.04),
    "bianca": dict(donna=True, gonna=True, pelle=F.PELLI[2], capelli=F.CHIOME[1], taglio="lungo", testa="", occhiali=False, maglia=S.PANNA, sotto=stoffa(CIELO, 8), capo="scollo", maniche=True,
                   pantaloni=stoffa(LUCI, 3), robusto=0.92, alto=0.95, stivali=S.CUOIO, fascia=stoffa(PAGLIA, 11)),
    "bomber": dict(UOMO, pelle=F.PELLI[3], capelli=F.CHIOME[0], taglio="spazzola", testa="", occhiali=True, barba=False, maglia=stoffa(LUCI, 3), sotto=S.PANNA, capo="giacca", maniche=True,
                   pantaloni=S.JEANS, robusto=1.06, alto=1.03, college=S.PANNA),
    "cuoco": dict(UOMO, pelle=F.PELLI[1], capelli=F.CHIOME[0], taglio="corto", testa="", occhiali=False, barba=False, maglia=S.PANNA, sotto=stoffa(LUCI, 3), capo="camicia", maniche=True, pantaloni=S.PANNA,
                  robusto=1.16, alto=1.0),
    "salopette": dict(DONNA, pelle=F.PELLI[1], capelli=F.CHIOME[2], taglio="coda", testa="foulard", cappello=stoffa(LUCI, 3), occhiali=False, maglia=stoffa(CIPRESSO, 9), sotto=S.PANNA, capo="tinta",
                      maniche=False, pantaloni=S.JEANS_CHIARI, robusto=0.95, alto=0.94, zampa=True),
})
GRUPPI = {                                   # (chi, x, quanto sta avanti, posa calma, posa accesa, dove guarda)
    1: (("bomber", -1.20, 0.0, "tiene", "festa", 0.016), ("righe", -0.62, 0.10, "conserte", "esulta", 0.016), ("surf", 0.0, 0.0, "tiene", "pugno", 0.016), ("frange", 0.60, 0.08, "tasche", "esulta", 0.0),
        ("afro", 1.20, 0.0, "indica", "esulta", -0.016)),
    2: (("operaio", -0.92, 0.06, "conserte", "pugno", 0.016), ("salopette", -0.30, 0.0, "tiene", "esulta", -0.016), ("cuoio", 0.40, 0.10, "tasche", "saluta", 0.016), ("bianca", 0.98, 0.0, "beve", "festa", -0.016)),
    3: (("militare", -1.30, 0.04, "tasche", "saluta", 0.016), ("minigonna", -0.76, 0.12, "tiene", "festa", 0.016), ("gessato", -0.12, 0.0, "beve", "esulta", 0.0), ("coda", 0.46, 0.10, "conserte", "esulta", -0.016),
        ("poncho", 1.18, 0.02, "tasche", "pugno", -0.016)),
}


def folla(m, quale, posa):
    """Un gruppo che aspetta il salto: chi sta indietro per primo. Le stesse figure del Passo, vestite dalla sera."""
    f = Foglio(4.2, 2.5, m, 0.22)
    gente = sorted(GRUPPI[quale], key=lambda g: -g[2])
    for chi, x, z, calma, accesa, occhi in gente:
        a, ax, ay = S.ragazzo(m * (1 - 0.18 * z), chi, accesa if posa else calma, occhi)
        S.incolla(f, (di_sera(a, m), ax, ay), x, z)
    a = f.arr()
    for _, x, z, *_ in gente:
        a = ombra_a_terra(a, f, m, x - 0.14, 0.34, 0.055, z - 0.02)
    f.metti(a)
    return f


# ------------------------------------------------------------------------------------------------------------------------- cartelli

def nel_faro(f, m):
    """I cartelli della strada: i fari li accendono, quindi si spengono solo a metà."""
    f.metti(filo_di_sole(PENOMBRA[f.arr()], max(1, round(0.018 * m)), scala((TERRA, 8, 10), (PAGLIA, 11))))
    return f


def cartello_dosso(m, _=0):
    """Il rombo con la gobba e, sotto, la parola."""
    nero = c(SISTEMA, 6)
    def segno(f, y):
        pt = [(-0.42 + 0.84 * i / 16, y - 0.16 + 0.27 * np.exp(-((i / 16 - 0.5) / 0.19) ** 2)) for i in range(17)]
        f.poli([(-0.42, y - 0.24)] + pt + [(0.42, y - 0.24)], nero)
    f = S.rombo(m, segno, 4, 2.55, 0.66, 3.5)
    f.rett(-0.50, 1.16, 0.50, 1.78, nero), f.rett(-0.465, 1.195, 0.465, 1.745, c(PAGLIA, 11)), f.rett(-0.465, 1.705, 0.465, 1.745, c(PAGLIA, 14))
    righello(f, "BLIND", 0, 1.505, 0.16, nero), righello(f, "HILL", 0, 1.265, 0.16, nero)
    return nel_faro(f, m)


def cartello_scalare(m, _=0):
    """La discesa al dieci per cento: l'auto sul cuneo, e il consiglio di scalare."""
    nero = c(SISTEMA, 6)
    def segno(f, y):
        f.poli([(-0.38, y - 0.01), (0.36, y - 0.25), (0.36, y - 0.28), (-0.38, y - 0.28)], nero)
        g = lambda u, v: (u + 0.31 * v, y - 0.085 - 0.324 * u + v)
        f.poli([g(-0.27, 0.05), g(-0.27, 0.13), g(-0.16, 0.14), g(-0.10, 0.23), g(0.06, 0.23), g(0.13, 0.14), g(0.25, 0.12), g(0.26, 0.05)], nero)
        if m > 20:
            f.poli([g(-0.10, 0.145), g(-0.065, 0.205), g(-0.03, 0.205), g(-0.03, 0.145)], c(PAGLIA, 11)), f.poli([g(0.0, 0.145), g(0.0, 0.205), g(0.045, 0.205), g(0.085, 0.145)], c(PAGLIA, 11))
        for u in (-0.17, 0.16):
            f.tondo(*g(u, 0.04), 0.052, nero), f.tondo(*g(u, 0.04), 0.020, c(PAGLIA, 11)) if m > 20 else None
        f.scritta("10%", 0.0, y + 0.21, 0.14, nero)
    f = S.rombo(m, segno, 0, 2.55, 0.66, 3.5)
    f.rett(-0.56, 1.16, 0.56, 1.78, nero), f.rett(-0.525, 1.195, 0.525, 1.745, c(PAGLIA, 11)), f.rett(-0.525, 1.705, 0.525, 1.745, c(PAGLIA, 14))
    righello(f, "USE LOW", 0, 1.505, 0.16, nero), righello(f, "GEAR", 0, 1.265, 0.16, nero)
    return nel_faro(f, m)


def cartello_curva(m, _=0):
    """La freccia che piega a destra."""
    nero = c(SISTEMA, 6)
    def segno(f, y):
        l = max(1, 0.105 * m)
        pt = [(-0.16, y - 0.34), (-0.16, y - 0.06), (-0.12, y + 0.06), (-0.03, y + 0.15), (0.10, y + 0.20)]
        for a, b_ in zip(pt, pt[1:]):
            f.linea(*a, *b_, nero, l), f.tondo(*b_, 0.050, nero) if m > 12 else None
        f.poli([(0.36, y + 0.23), (0.08, y + 0.38), (0.12, y + 0.04)], nero)
    return nel_faro(S.rombo(m, segno, 25), m)


def freccia(m, _=0):
    """Il pannello a frecce all'esterno della curva, su due pali."""
    f = Foglio(2.3, 1.9, m)
    for x in (-0.66, 0.66):
        S.palo_di_legno(f, x, 0.8, 0.06)
    f.rett(-1.02, 0.60, 1.02, 1.66, c(SISTEMA, 6)), f.rett(-0.98, 0.64, 0.98, 1.62, c(PAGLIA, 11)), f.rett(-0.98, 1.57, 0.98, 1.62, c(PAGLIA, 14)), f.rett(-0.98, 0.64, 0.98, 0.69, c(PAGLIA, 9))
    for x in (-0.62, 0.0, 0.62):
        f.poli([(x - 0.24, 1.55), (x + 0.02, 1.55), (x + 0.28, 1.13), (x + 0.02, 0.71), (x - 0.24, 0.71), (x + 0.02, 1.13)], c(SISTEMA, 6))
    return nel_faro(f, m)


def cartello_pozzo(m, _=0):
    """La tabella della compagnia: proprietà privata, vietato passare. Qualcuno ci ha appoggiato una bottiglia."""
    f = Foglio(3.3, 2.7, m)
    for x in (-1.15, 1.15):
        S.palo_di_legno(f, x, 2.35, 0.07)
    f.rett(-1.46, 0.86, 1.46, 2.26, c(SISTEMA, 6)), f.rett(-1.42, 0.90, 1.42, 2.22, c(NEUTRO, 12)), f.rett(-1.42, 1.84, 1.42, 2.22, c(LUCI, 2)), f.rett(-1.42, 0.90, 1.42, 0.95, c(NEUTRO, 9))
    if m > 24:
        for y in (1.22, 1.50):
            f.linea(-1.42, y, 1.42, y, c(NEUTRO, 10), 1)
    righello(f, "MESA ALTA OIL CO", 0, 1.94, 0.18, c(NEUTRO, 14))
    righello(f, "PRIVATE PROPERTY", 0, 1.56, 0.165, c(SISTEMA, 6)), righello(f, "NO TRESPASSING", 0, 1.28, 0.165, c(LUCI, 2)), righello(f, "WELL NO. 7", 0, 1.01, 0.15, c(ASFALTO, 7))
    S.logorio(f, -1.36, 0.96, 1.36, 1.80, 14, 2)
    if m > 20:
        for x in (-1.36, 1.36):
            for y in (2.15, 0.99):
                f.tondo(x, y, 0.024, c(ASFALTO, 5)), f.tondo(x + 0.006, y + 0.006, 0.011, c(CROMO, 12))
        f.rett(1.30, 0, 1.38, 0.17, c(VERDE, 5)), f.rett(1.325, 0.17, 1.355, 0.27, c(VERDE, 7)), f.rett(1.35, 0.02, 1.38, 0.16, c(VERDE, 10), 1)
    return nel_faro(f, m)


def metri(m, quanti):
    """La distanza dalla partenza: una tavola bianca col bordo a scacchi, alta sul ciglio."""
    f = Foglio(2.3, 2.6, m)
    for x in (-0.62, 0.62):
        S.palo_di_legno(f, x, 2.2, 0.055)
    f.rett(-0.99, 1.20, 0.99, 2.24, c(SISTEMA, 6)), f.rett(-0.95, 1.24, 0.95, 2.20, c(NEUTRO, 13))
    for j in range(2):
        for i in range(16):
            if (i + j) % 2:
                f.rett(-0.95 + i * 0.11875, 1.24 + j * 0.095, -0.95 + (i + 1) * 0.11875, 1.24 + (j + 1) * 0.095, c(SISTEMA, 6))
    if m < 9:
        f.rett(-0.95, 1.24, 0.95, 1.42, c(ASFALTO, 9))
    f.scritta(str(quanti), -0.20, 1.57, 0.46, c(LUCI, 2)), righello(f, "M", 0.70, 1.57, 0.30, c(SISTEMA, 6))
    return nel_faro(f, m)


def dal_basso(f, m, x0, y0, x1, y1, lampade, alto=3.0):
    """Un pannello illuminato dalle lampade ai suoi piedi: dove arriva la luce le tinte restano, sopra si spengono a gradini."""
    from pennello import BAYER
    a = f.arr()
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    forza = np.zeros(a.shape)
    for x in lampade:
        s = 0.55 + 0.52 * np.clip(Y - y0, 0, None)
        forza = np.maximum(forza, np.exp(-0.5 * ((X - x) / s) ** 2) * np.clip(1.25 - (Y - y0) / alto, 0, 1.2))
    forza = forza + 0.10 * BAYER[yy % 4, xx % 4]
    quadro = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    f.metti(np.where(quadro, np.where(forza > 0.62, a, np.where(forza > 0.30, PENOMBRA[a], SPENTE[a])), a))


def cartellone(m, quale):
    """I tabelloni della pubblicità in cima alla collina, dipinti a mano e illuminati da sotto."""
    b = Sera(9.6, 7.6, m, 0.2)
    for x in (-3.7, -1.25, 1.25, 3.7):
        b.trave((x + 0.25, 0.0), (x + 0.10, 5.8), 0.16, "legno_scuro", 2.0), b.rett(x - 0.12, -0.05, x + 0.12, 2.6, "legno_scuro", 3.6, 2)
    for a_, d in ((-3.7, -1.25), (1.25, 3.7)):
        b.trave((a_, 0.3), (d, 2.2), 0.10, "legno_scuro", 3.0), b.trave((d, 0.3), (a_, 2.2), 0.10, "legno_scuro", 3.6)
    b.rett(-4.5, 2.12, 4.5, 2.34, "legno", 4.4)
    piede_d_erba(b, -4.2, 4.2, 130 + quale, 0.6, 4)
    f = b.finisci(0.022)
    f.rett(-4.45, 2.44, 4.45, 6.96, c(SISTEMA, 6)), f.rett(-4.38, 2.51, 4.38, 6.89, c(TERRA, 8)), f.rett(-4.24, 2.65, 4.24, 6.75, c(TERRA, 3))
    x0, y0, x1, y1 = -4.19, 2.70, 4.19, 6.70
    r = caso(quale, 40)
    if quale == 1:                           # la benzina della compagnia: la strada che sale e la pompa nel sole
        f.rett(x0, y0, x1, y1, c(CIPRESSO, 12))
        f.tondo(2.35, 4.25, 1.45, c(PAGLIA, 11)), f.tondo(2.35, 4.25, 1.20, c(PAGLIA, 13))
        f.poli([(x0, y0), (x0, 3.35), (-1.6, 3.55), (0.6, 3.95), (2.2, 4.0), (x1, 3.45), (x1, y0)], c(TERRA, 8)), f.poli([(x0, y0), (x0, 3.05), (0.2, 3.35), (x1, 3.05), (x1, y0)], c(TERRA, 5))
        f.poli([(1.2, y0), (2.05, 3.98), (2.25, 3.98), (3.1, y0)], c(ASFALTO, 7)), f.poli([(2.10, y0), (2.14, 3.4), (2.17, 3.4), (2.22, y0)], c(PAGLIA, 13))
        for d in ((2.65, 3.95), (3.35, 3.72)):          # le due pompe in cima
            x, y = d
            f.poli([(x - 0.18, y), (x - 0.02, y + 0.62), (x + 0.02, y + 0.62), (x + 0.18, y)], c(SISTEMA, 6)), f.linea(x - 0.36, y + 0.50, x + 0.34, y + 0.76, c(SISTEMA, 6), max(1, 0.08 * m))
            f.poli([(x + 0.28, y + 0.58), (x + 0.42, y + 0.58), (x + 0.42, y + 0.86), (x + 0.28, y + 0.92)], c(SISTEMA, 6))
        f.rett(x0, 5.80, x1, y1, c(LUCI, 3)), f.rett(x0, 5.70, x1, 5.80, c(NEUTRO, 14))
        f.scritta("MESA ALTA", -1.25, 5.92, 0.60, c(NEUTRO, 14)), f.scritta("GASOLINE", -1.35, 4.80, 0.72, c(MARE, 3)), f.scritta("TAKES THE HILL", -1.42, 4.26, 0.34, c(LUCI, 2))
        f.scritta("IN HIGH GEAR", -1.55, 3.80, 0.34, c(LUCI, 2)) if m > 5 else None
    else:                                    # la tavola calda: la luna, la tazza che fuma, le stelle
        f.rett(x0, y0, x1, y1, c(CIELO, 1)), f.rett(x0, y0, x1, 3.7, c(CIELO, 3)), f.rett(x0, y0, x1, 3.05, c(CIELO, 5))
        for _ in range(46):
            x, y = x0 + 0.1 + 8.1 * r.random(), 3.9 + 2.7 * r.random()
            f.rett(x, y, x + 0.035, y + 0.035, c(PAGLIA, 13 if r.random() < 0.5 else 10), 1)
        f.tondo(-2.75, 5.10, 1.25, c(PAGLIA, 13)), f.tondo(-2.30, 5.35, 1.08, c(CIELO, 1))
        f.poli([(-2.95, 4.55), (-2.80, 3.35), (-2.55, 3.10), (-1.55, 3.10), (-1.30, 3.35), (-1.15, 4.55)], c(NEUTRO, 14)), f.poli([(-1.62, 4.55), (-1.70, 3.10), (-1.55, 3.10), (-1.30, 3.35), (-1.15, 4.55)], c(NEUTRO, 10))
        f.tondo(-2.05, 4.55, 0.90, c(NEUTRO, 11), 0.15), f.tondo(-2.05, 4.54, 0.78, c(TERRA, 3), 0.10), f.tondo(-0.98, 3.92, 0.34, c(NEUTRO, 12), 0.38), f.tondo(-0.98, 3.92, 0.19, c(CIELO, 1), 0.23)
        f.tondo(-2.05, 3.02, 1.30, c(NEUTRO, 12), 0.13), f.rett(-2.88, 3.72, -1.20, 3.90, c(LUCI, 3))
        for i in range(3):                   # il vapore
            for j in range(10):
                q = j / 9
                x = -2.45 + 0.42 * i + 0.13 * sin(q * 6 + i)
                f.tondo(x, 4.85 + 0.9 * q, 0.060 * (1 - 0.5 * q), c(NUVOLE, 14 if i % 2 else 12))
        f.scritta("MOONBEAM", 1.55, 5.62, 0.72, c(PAGLIA, 13)), f.scritta("DINER", 1.55, 4.55, 0.82, c(CIELO, 10)), f.scritta("OPEN ALL NIGHT", 1.62, 3.84, 0.34, c(NEUTRO, 14))
        f.scritta("COFFEE 10 CENTS", 1.62, 3.12, 0.34, c(PAGLIA, 12)) if m > 5 else None
    if m > 40:                               # le giunte dei fogli incollati
        for x in (-2.1, 0.0, 2.1):
            f.linea(x, y0, x, y1, c(ASFALTO, 11 if quale == 1 else 5), 1)
    lampade = (-3.1, -1.05, 1.05, 3.1)
    dal_basso(f, m, -4.40, 2.50, 4.40, 6.92, lampade, 3.7)
    for x in lampade:                        # i bracci con il riflettore
        f.linea(x, 2.25, x, 2.02, c(ASFALTO, 7), max(1, 0.05 * m)), f.poli([(x - 0.24, 2.34), (x - 0.16, 2.18), (x + 0.16, 2.18), (x + 0.24, 2.34)], c(ASFALTO, 5)), f.linea(x - 0.16, 2.18, x + 0.16, 2.18, c(ASFALTO, 11), 1)
        f.rett(x - 0.22, 2.33, x + 0.22, 2.42, c(LUCI, 15), 1), f.rett(x - 0.30, 2.42, x + 0.30, 2.48, c(PAGLIA, 12), 1) if m > 9 else None
    a = f.arr()
    f.metti(filo_di_sole(a, max(1, round(0.018 * m)), dove=np.arange(f.h)[:, None] < f.ay - 2.5 * m))
    return f


FINESTRA = (-1.50, 1.60, 1.50, 2.44)         # dove il tabellone lascia posto alle cifre e a KM/H, in metri


def tabellone(m, _=0):
    """La velocità sul dosso: pannello nero, la scritta fissa, un orlo di lampadine e la finestra vuota che riempie il gioco."""
    f = Foglio(3.8, 3.4, m)
    for x in (-1.25, 1.25):
        S.palo_di_legno(f, x, 1.6, 0.075), f.rett(x - 0.16, 0, x + 0.16, 0.10, c(ASFALTO, 9))
    f.linea(-1.25, 0.25, 1.25, 1.40, c(TERRA, 2), max(1, 0.06 * m)), f.linea(-1.25, 1.40, 1.25, 0.25, c(TERRA, 3), max(1, 0.06 * m))
    f.metti(di_sera(f.arr(), m))
    f.rett(-1.70, 1.45, 1.70, 2.95, c(SISTEMA, 6)), f.rett(-1.66, 1.49, 1.66, 2.91, c(ASFALTO, 5)), f.rett(-1.61, 1.54, 1.61, 2.86, c(ASFALTO, 2)), f.rett(-1.66, 2.88, 1.66, 2.91, c(ASFALTO, 11), 1)
    a, b_, d, e = FINESTRA
    f.rett(a - 0.03, b_ - 0.03, d + 0.03, e + 0.03, c(ASFALTO, 7), 1), f.rett(a, b_, d, e, c(SISTEMA, 6))
    righello(f, "SUL DOSSO", 0, 2.545, 0.23, c(PAGLIA, 12))
    if m > 16:
        for i in range(6):
            f.tondo((-1.36, 1.36)[i % 2], 2.55 + 0.11 * (i // 2), 0.028, c(PAGLIA, 11) if i // 2 % 2 else c(LUCI, 15))
    f.rett(1.70, 1.47, 1.73, 2.93, c(TERRA, 9), 1), f.rett(1.70, 2.2, 1.73, 2.93, c(PAGLIA, 10), 1)
    return f


def lampadine(f, a, b_, cala, n, m, r=0.055):
    """Un filo di lampadine fra due punti: tre calde e una ambra."""
    pt = [(a[0] + (b_[0] - a[0]) * q, a[1] + (b_[1] - a[1]) * q - cala * 4 * q * (1 - q)) for q in (i / n for i in range(n + 1))]
    for p, q in zip(pt, pt[1:]):
        f.linea(*p, *q, c(SISTEMA, 6), 1)
    salta = max(1, round(3.2 / (m * abs(b_[0] - a[0]) / n)))          # da lontano se ne vedono meno, ma separate
    for i, (x, y) in enumerate(pt[1:-1]):
        if i % salta:
            continue
        if r * m < 1.2:
            f.rett(x - 0.5 / m, y - 0.5 / m - 0.06, x + 0.5 / m, y + 0.5 / m - 0.06, c(LUCI, 9) if i // salta % 4 == 3 else c(LUCI, 15), 1)
        else:
            f.rett(x - 0.018, y - 0.03, x + 0.018, y, c(ASFALTO, 3), 1), f.tondo(x, y - 0.075, r, c(TERRA, 10)), f.tondo(x, y - 0.075, r * 0.72, c(LUCI, 9) if i // salta % 4 == 3 else c(LUCI, 15))


def arrivo(m, dietro=False):
    """Il traguardo in fondo alla discesa: due pali, lo striscione a scacchi, i fili di lampadine. Da dietro la tela è muta e il sole viene dall'altra parte."""
    b = Sera(12.6, 6.8, m, 0.2)
    for d in (-1, 1):
        x = d * 5.2
        b.linea([(d * 6.15, 0.0), (x, 4.6)], "ferro", 3.6, 0.025, 0)
        palo_grezzo(b, x, 6.2, 0.11, 3.6)
        b.rett(x - 0.52, -0.02, x + 0.52, 0.44, "giallo", 3.4, 2), b.rett(x - 0.40, 0.44, x + 0.44, 0.86, "giallo", 4.0, 2)
        if m > 14:
            r = caso(9 + d)
            for _ in range(34):
                g = r.random(4)
                b.linea([(x - 0.46 + 0.8 * g[0], 0.04 + 0.76 * g[1]), (x - 0.36 + 0.8 * g[0], 0.05 + 0.76 * g[1])], "giallo", 2.4 if g[2] < 0.5 else 6.0, 0.0, 0)
            for u in (-0.22, 0.24):
                b.linea([(x + u, 0.0), (x + u, 0.44)], "legno_scuro", 1.5, 0.02, 0)
    f = b.finisci(0.018)
    f.linea(-5.2, 5.75, 5.2, 5.75, c(SISTEMA, 6), 1)
    # la tela: scacchi, e in mezzo la parola
    n, q = 24, 8.4 / 24
    onda = lambda x: 5.60 - 0.16 * (1 - (x / 4.2) ** 2) + 0.03 * sin(x * 2.3)
    f.poli([(-4.25, onda(-4.2) + 0.05)] + [(x, onda(x) + 0.05) for x in np.linspace(-4.2, 4.2, 25)] + [(x, onda(x) - 1.12) for x in np.linspace(4.25, -4.25, 25)], c(SISTEMA, 6))
    luce = c(NEUTRO, 9 if dietro else 11)
    for i in range(n):
        x = -4.2 + i * q
        for j in range(3):
            if (i + j) % 2 == 0:
                ya, yb = onda(x) - j * q, onda(x + q) - j * q
                f.poli([(x, ya), (x + q - 0.5 / m, yb), (x + q - 0.5 / m, yb - q + 0.5 / m), (x, ya - q + 0.5 / m)], luce if j or i % 4 else c(NEUTRO, 10 if dietro else 13))
    if not dietro:
        f.rett(-1.76, onda(0) - 1.09, 1.76, onda(0) + 0.05, c(SISTEMA, 6)), f.rett(-1.71, onda(0) - 1.04, 1.71, onda(0), c(LUCI, 3)), f.rett(-1.71, onda(0) - 0.06, 1.71, onda(0), c(LUCI, 4))
        f.scritta("FINISH", 0, onda(0) - 0.80, 0.56, c(NEUTRO, 14))
    else:
        f.rett(-1.76, onda(0) - 1.09, 1.76, onda(0) + 0.05, c(SISTEMA, 6)), f.rett(-1.71, onda(0) - 1.04, 1.71, onda(0), c(LUCI, 1))
        for x in (-1.2, -0.4, 0.4, 1.2):
            f.linea(x, onda(0) - 1.03, x, onda(0) - 0.02, c(LUCI, 0), 1) if m > 12 else None
    for x in np.linspace(-4.1, 4.1, 12):
        f.linea(float(x), 5.75, float(x), onda(float(x)), c(NEUTRO, 8), 1) if m > 12 else None
    lampadine(f, (-5.2, 6.18), (5.2, 6.18), 0.26, 40, m)
    lampadine(f, (-5.2, 4.30), (5.2, 4.30), 0.10, 34, m)
    if dietro:                               # specchiato: tornando su il sole è a sinistra
        a = f.arr()[:, ::-1]
        f.metti(np.roll(a, 1 - f.w % 2, 1))
    return f


# ------------------------------------------------------------------------------------------------------------------------- il fuoco e il furgone

def falo(m, k):
    """Il fuoco in un fusto: la lamiera nera con i buchi accesi, i ceppi, le fiamme, le faville."""
    ferro, brace = scala((SISTEMA, 6), (ASFALTO, 1), (TERRA, 0, 1, 2, 3, 5)), scala((LUCI, 3), (SISTEMA, 7), (TERRA, 10), (PAGLIA, 11))
    def veste(x, y, s, phi, raggio, tappo, luce, mm):
        sporco = rumore(x.shape[1], x.shape[0], max(1.5, 0.09 * mm), 9)
        t = 1.2 + 2.2 * np.exp(-((x / 0.29 + 0.2) / 0.5) ** 2) + 2.0 * (sporco - 0.5) + 2.4 * np.clip((s - 0.55) / 0.45, 0, 1)
        a = ferro[np.clip(np.floor(t + 0.5), 0, 6).astype(int)]
        cerchio = np.abs(np.abs(s) - 0.34) * 0.44 * mm
        a = np.where((cerchio < 1.2) & (mm > 16), c(TERRA, 4), a)
        u = (phi - pi / 2) * 4.2
        buco = (np.abs(((u + 0.5) % 1) - 0.5) < 0.24) & (np.abs(s + 0.62) < 0.14) | (np.abs((u % 1) - 0.5) < 0.24) & (np.abs(s + 0.12) < 0.11)
        v = np.floor((sporco * 3.1 + 0.25 * k) % 1 * 4).astype(int)
        a = np.where(buco & ~tappo, brace[np.clip(v, 0, 3)], a)
        a = np.where((s > 1 - 1.6 / (0.44 * mm)) & ~tappo, c(TERRA, 10), a)
        return np.where(tappo, brace[np.clip(v, 1, 3)], a)
    f, a, tappo = S.fusto(m, (0, cos(S.INCLINA), sin(S.INCLINA)), 0.29, 0.44, (0, 0.44 * cos(S.INCLINA)), veste, 0.0, (), 2.0, 2.7)
    corpo = pulisci(P.bordo(a, c(SISTEMA, 6))) if m > 9 else a
    g = Foglio(2.0, 2.7, m, 0.2)
    for x, y, s in ((-0.14, 0.92, -0.2), (0.12, 0.94, 0.25), (0.0, 0.96, 0.05)):
        g.linea(x, y - 0.1, x + s, y + 0.22, c(TERRA, 1), max(1, 0.07 * m)), g.linea(x + 0.02, y - 0.1, x + s + 0.02, y + 0.22, c(TERRA, 9), max(1, 0.02 * m))
    fiamma(g, 0.0, 0.84, 0.95, 0.46, k, vento=-0.16, seme=1.0)
    for i in range(14 if m > 8 else 5):      # le faville salgono di un quarto di giro alla volta e tornano da capo
        z = caso(i, 88).random(3)
        q = (z[0] + k / 4) % 1
        x, y = 0.34 * (z[1] - 0.5) - 0.40 * q ** 1.4 + 0.05 * sin(9 * q + i), 1.15 + 1.35 * q
        g.rett(x, y, x + 0.022, y + 0.022, c(LUCI, 9) if q < 0.4 else c(SISTEMA, 7) if q < 0.75 else c(LUCI, 2), 1)
    b_ = g.arr()
    a = np.where((corpo > 0) & ~tappo, corpo, np.where(b_ > 0, b_, corpo))
    f.metti(ombra_a_terra(a, f, m, -0.10, 0.46, 0.085, -0.03))
    return f


def ruota_di_fianco(b, x, r, coppa="cromo"):
    b.tondo(x, r, r, "nero", 1.4, filo=2), b.tondo(x, r, r * 0.66, coppa, 4.0, filo=0), b.tondo(x, r, r * 0.46, coppa, 6.2, filo=0), b.tondo(x, r, r * 0.16, "nero", 1.0, filo=0)


def furgone(m, _=0):
    """Il furgone dei panini: lo sportello alzato con la tenda a righe, il banco, il cuoco, il menu, le lampadine, due clienti."""
    b = Sera(9.2, 4.6, m, 0.25)
    # il corpo: scatola panna con la fascia rossa, il muso a destra
    b.rett(-2.9, 0.42, 2.2, 0.62, "nero", 1.0, 0)
    b.poli([(-3.0, 0.55), (-3.0, 2.82), (-2.86, 2.98), (1.55, 2.98), (1.78, 2.90), (2.10, 1.72), (2.98, 1.52), (3.12, 1.38), (3.12, 0.55)], "crema", 4.0, 1)
    b.poli([(-3.0, 0.55), (-3.0, 1.12), (3.12, 1.12), (3.12, 0.55)], "rosso", 4.4, 1), b.rett(-3.0, 1.12, 3.12, 1.18, "cromo", 7, 0)
    if m > 12:
        for x in (-1.0, 0.98, 1.96):
            b.trave((x, 0.60), (x, 2.90 if x < 1.5 else 1.70), 0.022, "crema", 1.6, 0)
        for i in range(10):
            b.bullone(-2.85 + 0.46 * i, 2.86, 0.018, "crema", 7)
    b.poli([(1.20, 1.76), (1.20, 2.66), (1.66, 2.66), (1.94, 1.76)], "nero", 2.0, 0), b.poli([(1.26, 1.82), (1.26, 2.60), (1.40, 2.60), (1.52, 1.82)], "salvia", 4.6, 0)          # il finestrino
    b.rett(-3.18, 0.44, -2.92, 0.62, "cromo", 7, 2), b.rett(3.02, 0.44, 3.30, 0.64, "cromo", 7, 2)
    for x in (-2.0, 2.18):
        b.poli([(x + 0.50 * cos(a), 0.52 + 0.46 * sin(a)) for a in np.linspace(0, pi, 15)], "nero", 0.6, 0), ruota_di_fianco(b, x, 0.39)
    b.rett(-1.0, 2.98, 0.2, 3.12, "ferro", 4.4, 2), b.rett(-2.45, 2.98, -2.15, 3.35, "ferro", 4.6, 2), b.poli([(-2.55, 3.35), (-2.30, 3.50), (-2.05, 3.35)], "ferro", 5.4)          # il camino della piastra
    b.rett(1.00, 1.34, 1.16, 1.42, "cromo", 7)
    f = b.finisci(0.020)
    # l'apertura accesa: scaffali, piastra, il cuoco
    x0, y0, x1, y1 = -2.55, 1.42, 0.72, 2.56
    f.rett(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, c(SISTEMA, 6)), f.rett(x0, y0, x1, y1, c(PAGLIA, 11)), f.rett(x0, y0, x1, y0 + 0.34, c(PAGLIA, 9)), f.rett(x0, y1 - 0.22, x1, y1, c(PAGLIA, 13))
    f.rett(x0, 2.10, x1, 2.13, c(TERRA, 7), 1)
    for i in range(23):
        x, h = x0 + 0.06 + i * 0.14, 0.10 + 0.07 * ((i * 7) % 4) / 3
        if (i * 5) % 7 and abs(x + 0.85) > 0.34:
            f.rett(x, 2.13, x + 0.085, 2.13 + h, c(*((LUCI, 2), (CIPRESSO, 6), (TERRA, 6), (NEUTRO, 13), (MARE, 6))[(i * 3) % 5]), 1)
    if m >= 6:
        a, ax, ay = S.ragazzo(m * 1.0, "cuoco", "tiene", 0.0)
        vita = ay - round(0.86 * m)
        S.incolla(f, (a[: vita + 1], ax, vita), -0.85, y0)
        f.poli([(-0.945, y0 + 0.76), (-0.985, y0 + 0.90), (-0.93, y0 + 0.97), (-0.77, y0 + 0.97), (-0.715, y0 + 0.90), (-0.755, y0 + 0.76)], c(NEUTRO, 14)), f.rett(-0.95, y0 + 0.755, -0.75, y0 + 0.80, c(NEUTRO, 10), 1)          # il cappello da cuoco
    f.rett(0.10, y0, 0.62, y0 + 0.26, c(CROMO, 7)), f.rett(0.10, y0 + 0.22, 0.62, y0 + 0.26, c(CROMO, 12)), f.rett(0.18, y0 + 0.26, 0.30, y0 + 0.31, c(TERRA, 3)), f.rett(0.38, y0 + 0.26, 0.54, y0 + 0.31, c(TERRA, 4))
    f.rett(-2.40, y0, -2.05, y0 + 0.52, c(CROMO, 8)), f.rett(-2.14, y0, -2.05, y0 + 0.52, c(CROMO, 12)), f.rett(-2.30, y0 + 0.18, -2.24, y0 + 0.24, c(LUCI, 3), 1)          # la macchina del caffè
    f.rett(x0 - 0.16, y0 - 0.14, x1 + 0.16, y0 - 0.02, c(NEUTRO, 12)), f.rett(x0 - 0.16, y0 - 0.14, x1 + 0.16, y0 - 0.10, c(TERRA, 8), 1)          # il banco
    for x, col in ((-1.62, (LUCI, 3)), (-1.50, (PAGLIA, 11)), (0.02, (NEUTRO, 14))):
        f.rett(x, y0 - 0.02, x + 0.08, y0 + 0.17, c(*col), 1), f.rett(x + 0.025, y0 + 0.17, x + 0.055, y0 + 0.21, c(*col), 1)
    # la tenda a righe
    n = 14
    for i in range(n):
        xa, xb = x0 - 0.12 + (x1 - x0 + 0.24) * i / n, x0 - 0.12 + (x1 - x0 + 0.24) * (i + 1) / n
        fa, fb = xa * 1.05 + 0.02, xb * 1.05 + 0.02
        col, orlo = (c(LUCI, 3), c(LUCI, 2)) if i % 2 else (c(NEUTRO, 12), c(NEUTRO, 9))
        f.poli([(xa, 2.92), (xb, 2.92), (fb, 2.52), (fa, 2.52)], col), f.poli([(fa, 2.53), (fb, 2.53), (fb, 2.42), ((fa + fb) / 2, 2.36), (fa, 2.42)], orlo)
    f.linea(x0 * 1.05, 2.51, x1 * 1.05 + 0.1, 2.51, c(PAGLIA, 12), 1)
    lampadine(f, (-3.05, 3.02), (1.62, 3.02), -0.0, 17, m, 0.050)
    # l'insegna sul tetto e il menu
    f.rett(-1.95, 3.12, 0.95, 3.86, c(SISTEMA, 6)), f.rett(-1.90, 3.17, 0.90, 3.81, c(CIELO, 1)), f.rett(-1.84, 3.22, 0.84, 3.25, c(SISTEMA, 7), 1), f.rett(-1.84, 3.73, 0.84, 3.76, c(SISTEMA, 7), 1)
    f.scritta("SANDWICHES", -0.50, 3.33, 0.32, c(PAGLIA, 13))
    f.rett(-3.98, 0.0, -3.92, 1.25, c(TERRA, 2), 1), f.rett(-3.32, 0.0, -3.26, 1.25, c(TERRA, 4), 1), f.rett(-4.02, 0.38, -3.22, 1.36, c(TERRA, 6)), f.rett(-3.96, 0.44, -3.28, 1.30, c(CIPRESSO, 2))          # la lavagna a cavalletto
    if m > 14:
        righello(f, "MENU", -3.62, 1.12, 0.12, c(NEUTRO, 13))
        for i in range(5):
            f.rett(-3.88, 0.98 - 0.105 * i, -3.62 + 0.05 * (i * 3 % 4), 1.01 - 0.105 * i, c(NEUTRO, 9), 1), f.rett(-3.44, 0.98 - 0.105 * i, -3.35, 1.01 - 0.105 * i, c(PAGLIA, 11), 1)
    f.tondo(3.10, 1.12, 0.10, c(ASFALTO, 7)), f.tondo(3.12, 1.12, 0.07, c(TERRA, 9)), f.rett(-3.02, 1.20, -2.96, 1.36, c(LUCI, 3), 1)
    # i clienti, davanti
    for chi, x, y, posa_, occhi in (("salopette", -1.95, -0.10, "beve", 0.016), ("college", 0.62, -0.12, "tasche", -0.016)):
        a, ax, ay = S.ragazzo(m * 0.98, chi, posa_, occhi)
        S.incolla(f, (di_sera(a, m), ax, ay), x, y)
    f.metti(ombra_a_terra(f.arr(), f, m, -0.2, 3.4, 0.14, -0.04))
    return f


# ------------------------------------------------------------------------------------------------------------------------- la gente sui cofani

def seduto(s, chi, posa_, occhi=0.0):
    """Uno dei ragazzi seduto di fronte: dalla vita in su è lui, le cosce vengono avanti e le gambe pendono. L'ancora è dove si siede."""
    from pennello import Tela
    a, ax, ay = S.ragazzo(s, chi, posa_, occhi)
    h = S.RAGAZZI[chi]
    u = s * h["alto"]
    vita = ay - round(0.85 * u)
    q = Tela(int(1.1 * s) + 8, int(0.95 * s) + 8, dict(gamba=h["pantaloni"], pelle=h["pelle"], scarpa=tinte((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 6), (ASFALTO, 11))))
    gx, gy = q.w // 2, 4 + int(0.12 * s)
    P_ = lambda x, y: (gx + x * u, gy - y * u)
    nudo = h.get("gonna")
    for d in (-1, 1):
        q.posa(q.forma(*(P_(d * 0.135 + x, y) for x, y in ((-0.055, -0.55), (-0.058, -0.49), (0, -0.42), (0.058, -0.49), (0.055, -0.55)))), "scarpa", 1.8 + 0.8 * d)
        S.arto(q, P_, u, [(d * 0.135, -0.10), (d * 0.142, -0.28), (d * 0.135, -0.49)], [0.120, 0.110, 0.075 if nudo else 0.15 if h.get("zampa") else 0.105], "pelle" if nudo else "gamba", 0.7 + 0.4 * d)
        S.arto(q, P_, u, [(d * 0.070, 0.05), (d * 0.110, -0.02), (d * 0.138, -0.10)], [0.17, 0.19, 0.17], "gamba", 3.4 + 0.4 * d)          # le cosce, di scorcio: il sopra prende il cielo
        q.tocca(-1.6 * S.campana((q.y - P_(0, -0.185)[1]) / (0.020 * u)), "gamba")          # sotto il ginocchio, l'ombra
    g = q.pixel(0.25, lambda nome, rampa, sole: rampa[2 if sole else 0])
    alto = max(vita, gy)
    w = max(a.shape[1], g.shape[1]) + 4
    t = np.zeros((alto + g.shape[0], w), np.uint8)
    cx = w // 2
    z = t[alto - gy : alto - gy + g.shape[0], cx - gx : cx - gx + g.shape[1]]
    z[g > 0] = g[: z.shape[0], : z.shape[1]][g > 0]
    su = a[: vita + 1].copy()
    y0 = alto - vita
    z = t[y0 : y0 + su.shape[0]]
    x0 = cx - ax
    da = max(0, -x0)
    z = z[:, max(0, x0) : max(0, x0) + su.shape[1] - da]
    su = su[:, da : da + z.shape[1]]
    z[su > 0] = su[su > 0]
    return t, cx, alto


AUTO = {                                     # rampa della carrozzeria (scura, corpo, chiara, chiarissima), tetto, forma
    1: dict(tinte=((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3)), tetto=(NEUTRO, 12), coda=-2.45, giu=0.0, strisce=True),
    2: dict(tinte=((MARE, 3), (MARE, 6), (MARE, 8), (MARE, 10)), tetto=None, coda=-2.60, giu=0.05, strisce=False),
}


def auto_ferma(m, quale, gira):
    """Un'auto ferma di tre quarti, con il muso verso chi arriva: 1 una coupé corta con le strisce, 2 una scoperta lunga con la capote abbassata."""
    d = AUTO[quale]
    s = S.Scocca(m, gira, 6.6, 3.0)
    W, (scuro, corpo, chiaro, vivo) = 0.94, (c(*t) for t in d["tinte"])
    cd = d["coda"]
    s.poli([(2.2, -W, 0.24), (2.2, W, 0.24), (cd, W, 0.24), (cd, -W, 0.24)], c(SISTEMA, 6))
    s.ruota(1.50, -W + 0.16, 0.34, c(NEUTRO, 9), c(CROMO, 7))
    # il fianco, con il passaruota che si alza dietro
    s.fianco(W, [(2.34, 0.32), (2.36, 0.80), (2.26, 0.90), (0.85, 0.94), (-0.90, 0.95), (-1.55, 1.02), (cd + 0.15, 0.98), (cd, 0.82), (cd, 0.36), (cd + 0.12, 0.27), (2.26, 0.27)], corpo)
    s.fianco(W, [(2.36, 0.78), (2.26, 0.90), (0.85, 0.94), (-0.90, 0.95), (-1.55, 1.02), (cd + 0.15, 0.98), (cd + 0.04, 0.88), (-1.55, 0.90), (-0.90, 0.84), (0.85, 0.84)], chiaro)
    s.fianco(W, [(2.34, 0.32), (2.35, 0.46), (cd, 0.48), (cd, 0.36), (cd + 0.12, 0.27), (2.26, 0.27)], scuro)
    s.linea([(2.34, W + 0.012, 0.60), (cd + 0.03, W + 0.012, 0.64)], c(CROMO, 12), 0.022)
    # cofano: due falde e la gobba in mezzo
    s.poli([(2.34, -W * 0.92, 0.88), (2.34, W * 0.92, 0.88), (2.26, W + 0.003, 0.90), (0.85, W + 0.003, 0.94), (0.85, -W, 0.94), (2.26, -W, 0.90)], chiaro)
    s.poli([(2.34, -W * 0.92, 0.88), (2.34, -W * 0.30, 0.90), (0.88, -W * 0.30, 0.99), (0.85, -W, 0.94)], corpo)
    s.poli([(2.34, -W * 0.30, 0.90), (2.34, W * 0.30, 0.90), (0.88, W * 0.30, 0.99), (0.88, -W * 0.30, 0.99)], vivo)
    if d["strisce"]:
        for y in (-0.20, 0.06):
            s.poli([(2.35, y, 0.905), (2.35, y + 0.15, 0.905), (0.88, y + 0.15, 0.998), (0.88, y, 0.998)], c(NEUTRO, 13))
    A, T = W - 0.05, W - 0.22
    if d["tetto"]:                           # la coupé: vetri e tetto che scende dietro
        s.poli([(0.90, W + 0.003, 0.93), (0.90, A, 0.96), (-1.60, A, 1.02), (-1.60, W + 0.003, 1.0)], chiaro)
        s.poli([(0.90, -A, 0.96), (0.90, A, 0.96), (0.28, T, 1.36), (0.28, -T, 1.36)], c(CROMO, 9)), s.poli([(0.87, -A * 0.93, 0.985), (0.87, A * 0.93, 0.985), (0.30, T * 0.93, 1.335), (0.30, -T * 0.93, 1.335)], c(VETRO, 4))
        s.poli([(0.87, -A * 0.8, 0.985), (0.87, -A * 0.2, 0.985), (0.30, -T * 0.05, 1.335), (0.30, -T * 0.55, 1.335)], c(VETRO, 8))
        s.poli([(0.90, A, 0.96), (0.28, T, 1.36), (-0.75, T, 1.36), (-1.70, A, 1.02)], corpo)
        s.poli([(0.70, A + 0.005, 0.99), (0.22, T + 0.02, 1.31), (-0.32, T + 0.02, 1.31), (-0.36, A + 0.005, 0.99)], c(VETRO, 4)), s.poli([(-0.44, A + 0.005, 1.00), (-0.40, T + 0.02, 1.31), (-0.74, T + 0.02, 1.30), (-1.16, A + 0.005, 1.01)], c(VETRO, 3))
        s.poli([(0.40, A + 0.008, 0.99), (0.05, T + 0.024, 1.31), (-0.10, T + 0.024, 1.31), (0.22, A + 0.008, 0.99)], c(VETRO, 9))
        s.poli([(0.30, -T, 1.36), (0.30, T, 1.36), (-0.78, T, 1.37), (-0.78, -T, 1.37)], c(*d["tetto"])), s.linea([(0.30, T, 1.36), (-0.78, T, 1.37)], c(NEUTRO, 14), 0.025)
    else:                                    # la scoperta: parabrezza, sedili chiari, volante, capote ripiegata
        s.poli([(0.80, -A, 0.95), (0.80, A, 0.95), (-1.35, A, 0.97), (-1.35, -A, 0.97)], c(SISTEMA, 6))
        for x, t in ((-1.05, 9), (0.02, 12)):
            s.poli([(x, -A * 0.88, 0.82), (x, A * 0.88, 0.82), (x - 0.14, A * 0.86, 1.20), (x - 0.14, -A * 0.86, 1.20)], c(NEUTRO, t)), s.poli([(x - 0.14, -A * 0.86, 1.20), (x - 0.14, A * 0.86, 1.20), (x - 0.27, A * 0.84, 1.18), (x - 0.27, -A * 0.84, 1.18)], c(NEUTRO, t + 1))
            for y in (-0.5, -0.25, 0.0, 0.25, 0.5):
                s.linea([(x + 0.01, y, 0.86), (x - 0.13, y, 1.18)], c(NEUTRO, t - 3), 0.012) if m > 24 else None
        s.poli([(-1.35, -A, 0.95), (-1.35, A, 0.95), (-1.30, A * 0.98, 1.16), (-1.30, -A * 0.98, 1.16)], c(NEUTRO, 8)), s.poli([(-1.30, -A * 0.98, 1.16), (-1.30, A * 0.98, 1.16), (-1.72, A, 1.06), (-1.72, -A, 1.06)], c(NEUTRO, 11))
        s.poli([(0.80, W + 0.003, 0.94), (0.80, A, 0.98), (-1.70, A, 1.0), (-1.70, W + 0.003, 1.0)], vivo)
        s.poli([(0.84, -A, 0.95), (0.84, A, 0.95), (0.46, T + 0.06, 1.32), (0.46, -T - 0.06, 1.32)], c(CROMO, 12)), s.poli([(0.81, -A * 0.94, 0.98), (0.81, A * 0.94, 0.98), (0.48, T, 1.29), (0.48, -T, 1.29)], c(VETRO, 6))
        s.poli([(0.81, -A * 0.75, 0.98), (0.81, -A * 0.25, 0.98), (0.48, -T * 0.10, 1.29), (0.48, -T * 0.60, 1.29)], c(VETRO, 10)), s.linea([(0.46, -T - 0.06, 1.32), (0.46, T + 0.06, 1.32)], c(CROMO, 14), 0.03)
    if m > 16:
        for x in (0.80, -0.40):
            s.linea([(x, W + 0.012, 0.34), (x, W + 0.012, 0.92)], scuro, 0.012)
        s.linea([(-0.30, W + 0.03, 0.80), (-0.14, W + 0.03, 0.80)], c(CROMO, 14), 0.03)
    # la faccia
    s.fronte(2.34, ((-W, 0.36), (W, 0.36), (W, 0.80), (W * 0.94, 0.89), (-W * 0.94, 0.89), (-W, 0.80)), corpo), s.fronte(2.345, ((-W * 0.94, 0.89), (W * 0.94, 0.89), (W, 0.81), (-W, 0.81)), vivo)
    s.fronte(2.35, ((-W * 0.92, 0.50), (W * 0.92, 0.50), (W * 0.92, 0.77), (-W * 0.92, 0.77)), c(CROMO, 9)), s.fronte(2.355, ((-W * 0.90, 0.52), (W * 0.90, 0.52), (W * 0.90, 0.75), (-W * 0.90, 0.75)), c(SISTEMA, 6))
    if m > 20:
        for i in range(4):
            s.linea([(2.36, -W * 0.50, 0.555 + i * 0.055), (2.36, W * 0.50, 0.555 + i * 0.055)], c(CROMO, 7 if i % 2 else 10), 0.012)
    for x in (1.50, -1.52):
        s.poli([(x + 0.42 * cos(a), W + 0.012, 0.34 + 0.41 * sin(a)) for a in np.linspace(-0.25, pi + 0.25, 20)], c(SISTEMA, 6)), s.ruota(x, W - 0.02, 0.34, c(LUCI, 3) if quale == 1 else c(NEUTRO, 13), c(CROMO, 10))
    S.paraurti(s, 2.34, W, 0.40)
    f = s.chiudi([(2.2, -1.0), (2.55, 1.25), (-2.5, 1.5), (-2.8, 0.2), (-2.5, -1.0)])
    f.metti(di_sera(f.arr(), m))
    for e in (-1, 1):                        # i fari accesi: il vetro bianco, l'alone sulla cromatura
        for k in ((0.62, 0.80) if quale == 1 else (0.72,)):
            x, y = s.q(2.38, e * W * k, 0.635)
            R = 0.095 if quale == 1 else 0.115
            f.tondo(x, y, R * 1.35, c(TERRA, 9)), f.tondo(x, y, R * 1.12, c(PAGLIA, 12)), f.tondo(x, y, R * 0.80, c(LUCI, 15))
            if m > 14:
                f.linea(x - R * 1.9, y, x + R * 1.9, y, c(PAGLIA, 12), 1), f.linea(x, y - R * 1.7, x, y + R * 1.7, c(PAGLIA, 12), 1)
        x, y = s.q(2.46, e * W * 0.86, 0.43)
        f.rett(x - 0.05, y - 0.02, x + 0.05, y + 0.02, c(LUCI, 9), 1)
    return s


def cofano(m, quale):
    """Gente seduta sul cofano a guardare il dosso, con i fari accesi e una bottiglia che gira."""
    s = auto_ferma(m, quale, 0.62 if quale == 1 else -0.66)
    f = s.f
    def in_piedi(chi, x, y, posa_, occhi):
        a, ax, ay = S.ragazzo(m * 0.98, chi, posa_, occhi)
        S.incolla(f, (di_sera(a, m), ax, ay), x, y)
    chi = ((("frange", 1.95, 0.38, "tiene", -0.016), ("bomber", 1.95, -0.40, "conserte", 0.016)) if quale == 1 else (("righe", 1.95, -0.52, "beve", 0.0), ("surf", 1.95, 0.02, "tiene", 0.016), ("coda", 1.95, 0.55, "conserte", -0.016)))
    for nome, x, y, posa_, occhi in sorted(chi, key=lambda q: q[2]):
        X, Y = s.q(x, y, 0.93)
        a, ax, ay = seduto(m * 1.0, nome, posa_, occhi)
        S.incolla(f, (di_sera(a, m), ax, ay), X, Y)
    if quale == 1:
        in_piedi("militare", -2.35, -0.12, "tasche", 0.016)
    else:
        in_piedi("operaio", 2.35, -0.10, "beve", -0.016)
    a = f.arr()
    f.metti(ombra_a_terra(a, f, m, -2.45 if quale == 1 else 2.25, 0.34, 0.055, -0.13))
    return f


# ------------------------------------------------------------------------------------------------------------------------- chi dà il via

def lanterna_ferro(g, x, y, k=1.0, gira=0.0):
    """La lanterna da ferroviere: gabbia di filo, vetro acceso, cupolino. (x, y) è il manico, nella mano."""
    q, s = g.q, g.s
    co, se = cos(gira), sin(gira)
    R = lambda a, b: g.P(x + (a * co - b * se) * k, y + (a * se + b * co) * k)
    def pezzo(punti, mat, tono, dritta=True):
        q.posa(q.forma(*(R(*p) for p in punti), dritta=dritta), mat, tono)
    q.tratto([R(-0.075, -0.13), R(-0.070, -0.03), R(0.0, 0.0), R(0.070, -0.03), R(0.075, -0.13)], max(0.8, 0.012 * s), "nero", 3.6)
    pezzo([(-0.045, -0.095), (-0.06, -0.135), (-0.080, -0.16), (0.080, -0.16), (0.06, -0.135), (0.045, -0.095)], "nero", 3.0)
    pezzo([(-0.066, -0.16), (-0.078, -0.22), (-0.066, -0.30), (0.066, -0.30), (0.078, -0.22), (0.066, -0.16)], "luce", 1.6, False)
    q.posa(q.tondo(*R(0, -0.232), 0.055 * s * k, 0.060 * s * k), "luce", 3.0), q.posa(q.tondo(*R(0, -0.236), max(0.6, 0.032 * s * k), max(0.7, 0.042 * s * k)), "luce", 5.0)
    pezzo([(-0.085, -0.30), (-0.088, -0.365), (0.088, -0.365), (0.085, -0.30)], "nero", 2.2)
    if s > 24:
        for a in (-0.082, 0.082):
            q.tratto([R(a, -0.15), R(a * 1.06, -0.23), R(a, -0.31)], 0.008 * s, "nero", 4)
        q.tratto([R(-0.086, -0.23), R(0.086, -0.23)], 0.007 * s, "nero", 2)


def berretto_a_righe(g, Q, k, dietro=False, giu=0.0):
    """Il berretto dei ferrovieri: tela a righe, la fascia, la visiera corta."""
    q = g.q
    m = q.forma(*(Q(a, b - giu) for a, b in ((-0.100, 0.055), (-0.112, 0.110), (-0.092, 0.160), (-0.03, 0.182), (0.04, 0.182), (0.096, 0.160), (0.114, 0.110), (0.102, 0.055), (0, 0.075))))
    l, _ = q.luce(q.gonfia(m, 0.07 * k, 0.06 * k, 0.01 * k), giro=0.25)
    q.posa(m, "tela", 1.0 + 4.6 * l)
    if g.s > 22:
        q.posa(m & (((q.x - Q(0, 0)[0]) / (0.030 * k)) % 1 < 0.42), "tela", 0.2 + 2.4 * l)
    q.tratto([Q(-0.101, 0.062 - giu), Q(0.0, 0.082 - giu), Q(0.103, 0.062 - giu)], max(0.9, 0.022 * k), "tela", 1.4)
    if not dietro:
        v = q.forma(*(Q(a, b - giu) for a, b in ((-0.090, 0.058), (-0.05, 0.072), (0.05, 0.072), (0.092, 0.058), (0.080, 0.026), (0.0, 0.012), (-0.078, 0.026))))
        q.posa(v, "nero", 1.6 + 1.4 * np.clip((q.x - Q(0, 0)[0]) / (0.09 * k), -1, 1))


def lanternaia(m):
    """La stessa mano della ragazza del Passo con altri abiti: giubbotto di jeans, maglietta a righe, berretto da ferroviere, i capelli neri."""
    g = S.Ragazza(m)
    q = g.q
    nuove = dict(pelle=F.PELLI[1], capelli=F.CHIOME[1], giubbotto=tinte((MARE, 0), (MARE, 2), (MARE, 4), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11)), maglietta=S.STOFFA_BIANCA, jeans=tinte((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 5), (TERRA, 7), (TERRA, 9)),
                 fascia=stoffa(LUCI, 3))
    for nome, rampa in nuove.items():
        q.rampe[q.nomi.index(nome)] = np.array(rampa)
    q.nomi = q.nomi + ["tela", "luce"]
    q.rampe = q.rampe + [np.array(tinte((MARE, 2), (MARE, 5), (MARE, 8), (NEUTRO, 9), (NEUTRO, 11), (NEUTRO, 13))), np.array(scala((TERRA, 8, 10), (PAGLIA, 11, 12), (LUCI, 14, 15)))]
    return g


def chiudi_lanterna(g, m, ombra, lume, scia=()):
    """Porta la figura nella sera, poi riaccende la lanterna e scalda quello che le sta vicino."""
    f = g.foglio(m, ombra)
    a = f.arr()
    luce = np.isin(a, g.q.rampe[g.q.nomi.index("luce")])
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    d = np.hypot(X - lume[0], Y - lume[1])
    vetro = luce & (d < 0.12)
    b = np.where(d < 0.30, a, np.where(d < 0.52, PENOMBRA[a], SPENTE[a]))
    b = filo_di_sole(b, max(1, round(0.018 * m)))
    a = np.where(vetro, a, b)
    f.metti(a)
    if scia:                                 # la luce resta nell'occhio: un arco sottile dietro la lanterna
        vecchio = f.arr()
        for i, (p, q) in enumerate(zip(scia, scia[1:])):
            k = i / len(scia)
            f.linea(*p, *q, c(LUCI, 9) if k > 0.6 else c(TERRA, 10) if k > 0.3 else c(TERRA, 8), max(1, (0.012 + 0.05 * k) * m))
        nuovo = f.arr()
        f.metti(np.where(vecchio > 1, vecchio, nuovo))
    if m <= 12:
        f.rett(lume[0] - 0.05, lume[1] - 0.05, lume[0] + 0.05, lume[1] + 0.05, c(LUCI, 15), 1)
    elif m > 16:                             # i raggi corti
        for dx, dy in ((1, 0), (-1, 0), (0, -1)):
            f.linea(lume[0] + dx * 0.11, lume[1] + dy * 0.16, lume[0] + dx * 0.21, lume[1] + dy * 0.25, c(PAGLIA, 11), 1)
    return f


def lanterna(m, posa_):
    """Chi dà il via, con la lanterna: 0 ferma in basso, 1 alzata sopra la testa, 2 calata di colpo, 3 di spalle."""
    if posa_ == 2:
        return lanterna_giu(m)
    g = lanternaia(m)
    q, s, P_ = g.q, g.s, g.P
    su, dietro = posa_ == 1, posa_ == 3
    v = 0.95
    if not dietro:
        g.capelli_dietro(v, 0.34)
    g.gamba([(-0.126, 0.95), (-0.158, 0.83), (-0.150, 0.64), (-0.126, 0.47), (-0.134, 0.30), (-0.172, 0.12), (-0.192, 0.045)], [(0.0, 0.90), (-0.004, 0.80), (-0.016, 0.64), (-0.036, 0.47), (-0.040, 0.30), (-0.024, 0.12), (-0.014, 0.040)], -1, (-0.108, 0))
    g.gamba([(0.126, 0.95), (0.162, 0.82), (0.166, 0.63), (0.152, 0.46), (0.170, 0.29), (0.216, 0.12), (0.240, 0.050)], [(0.0, 0.90), (0.006, 0.80), (0.032, 0.64), (0.062, 0.46), (0.070, 0.29), (0.066, 0.12), (0.062, 0.036)], 1, (0.158, 0))
    q.tocca(-1.9 * S.campana((q.x - g.ax) / (0.009 * s)), "jeans", (q.y > P_(0, v - 0.03)[1]) & (q.y < P_(0, v - 0.17)[1]))
    for d in (-1, 1):
        if dietro:
            q.posa(q.forma(*(P_(d * a, v + b) for a, b in ((0.030, -0.062), (0.112, -0.055), (0.108, -0.140), (0.072, -0.160), (0.035, -0.140))), dritta=True), "jeans", 3.2 + d * 0.9)
        else:
            g.piega([(d * 0.060, v - 0.045), (d * 0.085, v - 0.085), (d * 0.132, v - 0.095)], "jeans", -1.6, 0.008), g.piega([(d * 0.020, v - 0.155), (d * 0.065, v - 0.130), (d * 0.110, v - 0.135)], "jeans", -1.2, 0.012)
    braccio_su = -1 if dietro else 1         # la lanterna sta nella stessa mano anche vista da dietro
    if su:
        g.manica((0.150, v + 0.405), (0.285, v + 0.640), (0.400, v + 0.900), 1)
    g.busto(v, dietro)
    if not dietro and s > 20:                # le righe della maglietta
        q.tocca(-2.2, "maglietta", ((g.ay - q.y) / s % 0.056) < 0.022)
    if su:
        g.manica((-0.164, v + 0.395), (-0.285, v + 0.195), (-0.150, v + 0.020), -1), g.mano(-0.150, v + 0.020, -0.4, -1, pugno=True)
        x, y = 0.424, v + 0.945
        lanterna_ferro(g, x, y + 0.02, 1.0, 0.10), g.mano(0.408, v + 0.905, pi / 2 - 0.35, 1, pugno=True)
        lume = (x + 0.023, y + 0.02 - 0.232)
    else:
        for d in (-1, 1):
            g.manica((d * 0.164, v + 0.395), (d * 0.214, v + 0.165), (d * 0.222, v - 0.055), d)
        d = braccio_su
        g.mano(-d * 0.222, v - 0.066, -pi / 2 + d * 0.06, -d)
        x, y = d * 0.236, v - 0.110
        lanterna_ferro(g, x, y), g.mano(d * 0.222, v - 0.066, -pi / 2 - d * 0.06, d, pugno=True)
        lume = (x, y - 0.232)
    k = s * 1.14
    if dietro:
        X, Y = P_(0, v + 0.650)
        Q = lambda a_, b: (X + a_ * k, Y - b * k)
        m_ = q.forma(*(Q(a_, b) for a_, b in ((-0.052, 0.122), (-0.098, 0.066), (-0.104, -0.03), (-0.080, -0.10), (0.080, -0.10), (0.106, -0.03), (0.102, 0.066), (0.054, 0.122), (0, 0.138))))
        l, _ = q.luce(q.gonfia(m_, 0.08 * k, 0.08 * k, 0.012 * k), giro=0.25)
        q.posa(m_, "capelli", 0.8 + 3.2 * l)
        for i in range(5):                   # la treccia sulla schiena
            y_ = -0.09 - 0.062 * i
            for e in (-1, 1):
                q.posa(q.tondo(*Q(e * 0.018 + 0.004 * i, y_ - 0.016 * (e > 0)), (0.036 - 0.003 * i) * k, 0.038 * k, 0.5 * e), "capelli", 1.6 + 1.0 * (e > 0) + 0.4 * (i % 2))
        q.posa(q.tondo(*Q(0.022, -0.385), 0.022 * k, 0.018 * k), "fascia", 4)
        berretto_a_righe(g, Q, k, True)
        return chiudi_lanterna(g, m, 0.30, lume)
    q.posa(q.forma(*(P_(a_, v + b) for a_, b in ((-0.040, 0.60), (-0.040, 0.50), (-0.066, 0.462), (0.0, 0.425), (0.066, 0.462), (0.040, 0.50), (0.040, 0.60)))), "pelle", (1.6 if s > 50 else 3.0) + 1.6 * np.clip((q.x - g.ax) / (0.05 * s), -1, 1))
    Q = g.testa(0.0, v + 0.650, k, "aperta" if su else "chiusa")
    for d in (-1, 1):
        g.ciocche(Q, k, d, -0.180, 4)
    berretto_a_righe(g, Q, k)
    return chiudi_lanterna(g, m, 0.30, lume)


def lanterna_giu(m):
    """Calata di colpo: un affondo, il busto che segue il braccio, la lanterna quasi a terra e la sua scia nell'aria."""
    g = lanternaia(m)
    q, s, P_ = g.q, g.s, g.P
    g.gamba([(-0.110, 0.80), (-0.215, 0.72), (-0.318, 0.58), (-0.330, 0.43), (-0.372, 0.28), (-0.455, 0.12), (-0.490, 0.045)], [(0.0, 0.70), (-0.055, 0.64), (-0.165, 0.51), (-0.225, 0.42), (-0.270, 0.28), (-0.300, 0.12), (-0.306, 0.038)], -1, (-0.402, 0))
    g.gamba([(0.110, 0.80), (0.225, 0.74), (0.335, 0.62), (0.330, 0.45), (0.312, 0.30), (0.345, 0.12), (0.366, 0.050)], [(0.0, 0.70), (0.060, 0.64), (0.170, 0.52), (0.218, 0.43), (0.205, 0.30), (0.190, 0.12), (0.186, 0.038)], 1, (0.280, 0))
    v = 0.76
    g.capelli_dietro(v, 0.36, 0.03)
    g.manica((-0.160, v + 0.395), (-0.330, v + 0.330), (-0.470, v + 0.460), -1), g.mano(-0.480, v + 0.470, pi * 0.75, -1, aperta=True)          # l'altro braccio bilancia
    g.busto(v)
    if s > 20:
        q.tocca(-2.2, "maglietta", ((g.ay - q.y) / s % 0.056) < 0.022)
    g.manica((0.164, v + 0.385), (0.330, v + 0.165), (0.445, v - 0.075), 1, 0.118)
    x, y = 0.462, v - 0.115
    lanterna_ferro(g, x, y, 1.0, 0.42), g.mano(0.448, v - 0.085, -pi / 2 + 0.40, 1, pugno=True)
    lume = (x + 0.232 * sin(0.42), y - 0.232 * cos(0.42))
    q.posa(q.forma(*(P_(a_, v + b) for a_, b in ((-0.040, 0.60), (-0.040, 0.50), (-0.066, 0.462), (0.0, 0.425), (0.066, 0.462), (0.040, 0.50), (0.040, 0.60)))), "pelle", (1.6 if s > 50 else 3.0) + 1.6 * np.clip((q.x - g.ax) / (0.05 * s), -1, 1))
    k = s * 1.14
    Q = g.testa(0.020, v + 0.632, k, "aperta", 0.6)
    for d in (-1, 1):
        g.ciocche(Q, k, d, -0.170, 4, vento=0.05 if d < 0 else -0.01)
    berretto_a_righe(g, Q, k, giu=0.006)
    scia = [(0.12 + 0.93 * cos(a), 0.98 + 0.93 * sin(a)) for a in np.linspace(1.15, -0.55, 16)]
    scia = [(x_ + (lume[0] - scia[-1][0]) * (i / 15), y_ + (lume[1] - scia[-1][1]) * (i / 15)) for i, (x_, y_) in enumerate(scia)]
    return chiudi_lanterna(g, m, 0.46, lume, scia)


# I gradini più grandi mancano dove non servono: con la focale di 800 una cosa a d metri di lato entra nel quadro solo da 1,7 d in là,
# quindi pompe (12 m), eucalipti e baracca (15), serbatoi, torri e fiaccola (20 e più) non si vedono mai più da vicino di così. Le file di torri stanno all'orizzonte.
COSE = {
    **{f"pompa_{i}": (pompa, (i,), MISURE[1:]) for i in range(8)}, **{f"pompetta_{i}": (pompa, (i, True), MISURE[1:]) for i in range(8)},
    "torre_legno": (torre_legno, (), MISURE[3:]), "torre_acciaio": (torre_acciaio, (), MISURE[3:]), "torre_mozza": (torre_mozza, (), MISURE[3:]),
    "torri_1": (torri, (1,), MISURE[6:]), "torri_2": (torri, (2,), MISURE[6:]),
    "erba_1": (erba, (3,), MISURE), "erba_2": (erba, (8, 1.7, 0.75, 150, 0.40), MISURE), "erba_3": (erba, (15, 0.9, 1.25, 100, 0.20, 0.7), MISURE), "erba_4": (erba, (22, 2.1, 0.55, 150, 0.50, 0.25), MISURE),
    "serbatoio_1": (serbatoio, (1,), MISURE[2:]), "serbatoio_2": (serbatoio, (2,), MISURE[2:]), "tubi_1": (tubi, (1,), MISURE), "tubi_2": (tubi, (2,), MISURE), "valvola": (valvola, (), MISURE),
    **{f"fiaccola_{i}": (fiaccola, (i,), MISURE[2:]) for i in range(4)}, "baracca": (baracca, (), MISURE[1:]), "fusti": (fusti, (), MISURE),
    "cespuglio_1": (cespuglio, (4,), MISURE), "cespuglio_2": (cespuglio, (11, 2.4, 0.8), MISURE), "rotolacampo": (rotolacampo, (), MISURE), "sasso_1": (sasso, (7, 0.6), MISURE), "sasso_2": (sasso, (12, 1.2), MISURE),
    "eucalipto_1": (eucalipto, (3, 16.0, 9.0), MISURE[2:]), "eucalipto_2": (eucalipto, (8, 20.0, 9.5), MISURE[2:]), "palma_magra": (palma_magra, (), MISURE[1:]),
    "staccionata": (staccionata, (), MISURE), "palo_luce": (palo_luce, (), MISURE), "palo_fili": (palo_fili, (), MISURE),
    "cartello_dosso": (cartello_dosso, (), MISURE), "cartello_scalare": (cartello_scalare, (), MISURE), "cartello_curva_d": (cartello_curva, (), MISURE), "freccia_d": (freccia, (), MISURE),
    "cartello_pozzo": (cartello_pozzo, (), MISURE), **{f"metri_{q}": (metri, (q,), MISURE) for q in (200, 400, 600)}, "cartellone_1": (cartellone, (1,), MISURE[1:]), "cartellone_2": (cartellone, (2,), MISURE[1:]),
    "tabellone": (tabellone, (), MISURE), "arrivo": (arrivo, (), MISURE), "arrivo_giu": (arrivo, (True,), MISURE), "furgone_panini": (furgone, (), MISURE),
    **{f"falo_{i}": (falo, (i,), MISURE) for i in range(4)}, "cofano_1": (cofano, (1,), MISURE), "cofano_2": (cofano, (2,), MISURE),
    **{f"lanterna_{i}": (lanterna, (i,), MISURE) for i in range(3)}, "lanterna_dietro": (lanterna, (3,), MISURE),
    **{f"folla_{g}_{p}": (folla, (g, p), MISURE) for g in GRUPPI for p in (0, 1)},
}


# ------------------------------------------------------------------------------------------------------------------------- impaginazione

def disegna(nome, m):
    f, arg, _ = COSE[nome]
    d = f(m, *arg)
    a = d.arr()
    ys, xs = np.nonzero(a)
    x, y = xs.min(), ys.min()
    return a[y : ys.max() + 1, x : xs.max() + 1], int(d.ax - x), int(d.ay - y)


def disponi(elenco, fatti):
    """Gli scaffali del foglio. I disegni di un'animazione stanno fianco a fianco con l'ancora sulla stessa riga: le parti ferme si ripetono
    a poca distanza e il PNG le scrive quasi una volta sola."""
    from fogli import LARGO
    gruppi = {}
    for q in elenco:
        nome = q[0].rsplit("_", 1)[0] if q[0].startswith(("pompa_", "pompetta_", "fiaccola_", "falo_", "folla_")) else q[0]
        gruppi.setdefault((nome, q[1]), []).append(q)
    file = []                                # ogni pezzo di scaffale: (alto, largo, [(q, dx, dy)])
    for g in gruppi.values():
        su = max(fatti[q][2] for q in g)
        blocco, x = [], 0
        for q in g:
            w = fatti[q][0].shape[1]
            if x + w > LARGO:
                file.append((x, blocco))
                blocco, x = [], 0
            blocco.append((q, x, su - fatti[q][2]))
            x += w
        file.append((x, blocco))
    pezzi = []
    for largo, blocco in file:
        cima = min(dy for _, _, dy in blocco)
        blocco = [(q, dx, dy - cima) for q, dx, dy in blocco]
        pezzi.append((max(dy + fatti[q][0].shape[0] for q, _, dy in blocco), largo, blocco))
    posti, x, y, alto = {}, 0, 0, 0
    for h, w, blocco in sorted(pezzi, key=lambda p: (-p[0], -p[1])):
        if x + w > LARGO:
            x, y, alto = 0, y + alto, 0
        alto = max(alto, h)
        for q, dx, dy in blocco:
            posti[q] = (x + dx, y + dy)
        x += w
    foglio = np.zeros((y + alto, LARGO), np.uint8)
    for q, (a, b) in posti.items():
        d = fatti[q][0]
        foglio[b : b + d.shape[0], a : a + d.shape[1]] = d
    return foglio, posti


def lavoro(q):
    return q, disegna(*q)


def fondo(w, h, orizzonte):
    """Un cielo di prova: blu in alto, viola, rosa e la fascia arancio; sotto, la terra al buio."""
    strisce = scala((ASFALTO, 5, 6), (CIELO, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11))
    yy, xx = np.mgrid[0:h, 0:w]
    q = np.clip(yy / max(1, orizzonte), 0, 0.999) ** 1.5 * len(strisce)
    k = q.astype(int)
    k = np.clip(k + ((q - k > 0.75) & ((xx + yy) % 2 == 0)), 0, len(strisce) - 1)
    return np.where(yy < orizzonte, strisce[k], np.where((yy // 3 + xx // 7) % 5 == 0, c(TERRA, 1), c(NEUTRO, 2))).astype(np.uint8)


def posa(t, d, x, y):
    """Incolla un disegno su una tavola di indici con l'ancora in (x, y); l'indice 1 scurisce."""
    a, ax, ay = d
    X, Y = x - ax, y - ay
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(t.shape[1], X + a.shape[1]), min(t.shape[0], Y + a.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    a, z = a[y0 - Y : y1 - Y, x0 - X : x1 - X], t[y0:y1, x0:x1]
    z[a > 1] = a[a > 1]
    z[a == 1] = c(NEUTRO, 1)


def prova(uscita, m=34, nomi=None, largo=1900):
    """Tutto in fila su scaffali, ognuno con il suo pezzo di cielo."""
    m, x, riga, righe = float(m), 10, [], []
    for n in nomi.split(",") if nomi else COSE:
        misure = COSE[n][2]
        d = disegna(n, max((v for v in misure if v <= m), default=misure[-1]))
        if x + d[0].shape[1] > int(largo) - 10 and riga:
            righe.append(riga)
            x, riga = 10, []
        riga.append((d, x))
        x += d[0].shape[1] + 12
    righe.append(riga)
    pezzi = []
    for riga in righe:
        su, giu = max(d[2] for d, _ in riga) + 10, max(d[0].shape[0] - d[2] for d, _ in riga) + 8
        t = fondo(int(largo), su + giu, su)
        for d, x in riga:
            posa(t, d, x + d[1], su)
        pezzi.append(t)
    Image.fromarray(PAL[np.vstack(pezzi)]).save(uscita)


def main():
    from concurrent.futures import ProcessPoolExecutor

    from fogli import salva
    elenco = [(n, m) for n, (_, _, misure) in COSE.items() for m in misure]
    with ProcessPoolExecutor(4) as ex:
        fatti = dict(ex.map(lavoro, elenco, chunksize=2))
    foglio, posti = disponi(elenco, fatti)
    assert not VIETATI[foglio].any(), "un disegno usa una rampa di vernice"
    salva(foglio, PAL, USCITA / "collina.png")
    righe = ["# nome misura(px/m)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for q in elenco:
        (x, y), (d, ax, ay) = posti[q], fatti[q]
        righe.append(f"{q[0]} {q[1]:g} {x} {y} {d.shape[1]} {d.shape[0]} {ax} {ay}")
    (USCITA / "collina.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(COSE)} oggetti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}, {(USCITA / 'collina.png').stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        prova(*sys.argv[2:])
    elif sys.argv[1:2] == ["--tavola"]:
        prova(sys.argv[2], 1000, None, 2400)
    else:
        main()
