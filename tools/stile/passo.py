#!/usr/bin/env python3
"""Sprite del Passo, la strada di montagna: abeti e pini, granito tagliato, barili, cartelli, il Summit Cafe e la gente che ci corre di nascosto.

  python3 tools/stile/passo.py                     rifà data/sprite/passo.png/.fgl
  python3 tools/stile/passo.py --prova file.png    una tavola con tutto, per guardare la mano; poi, se si vuole, la misura e i nomi

Stessa mano di paesaggio.py: ogni oggetto si disegna daccapo a ogni misura, luce del tramonto da destra, ombre viola e blu. Le marche sono inventate.
"""
import sys
from math import cos, hypot, pi, sin

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree

import figure as F
import paesaggio as P
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, MISURE, NEUTRO, NUVOLE, PAGLIA, PAL, SISTEMA, TERRA, USCITA, VERDE, VETRO, Foglio, c, gradini
from pennello import Tela, campana

SOLE = np.array([0.66, 0.42, 0.62])          # da destra, dall'alto, verso chi guarda: x a destra, y in su, z verso l'occhio
SOLE /= np.linalg.norm(SOLE)
OMBRA = 1                                    # l'indice che scurisce quello che ha sotto: solo per le ombre a terra


def scala(*q):
    """Una scala di tinte che può passare da una rampa all'altra: (rampa, tono, tono, ...)."""
    return np.array([c(r, t) for r, *toni in q for t in toni], np.uint8)


AGHI = scala((CIPRESSO, 0, 1, 2, 3, 4, 5), (VERDE, 5, 6, 7, 8, 9, 10, 11, 12), (PAGLIA, 12))              # abete: dal blu del buio al verde acceso, fino all'oro
AGHI_BLU = scala((CIPRESSO, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), (VERDE, 11, 12), (PAGLIA, 12))          # douglasia: più fredda
AGHI_PINO = scala((CIPRESSO, 0, 1, 2, 3), (VERDE, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12), (PAGLIA, 12))
AGHI_GIOVANE = scala((CIPRESSO, 0, 1, 2, 3, 4), (VERDE, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13), (PAGLIA, 13))
AGHI_FONDO = scala((CIPRESSO, 0, 1, 2, 3, 4, 5, 6), (VERDE, 6, 7, 8, 10), (TERRA, 10), (PAGLIA, 10, 11))    # i boschi lontani: solo le punte prendono fuoco
CORTECCIA = scala((TERRA, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11), (PAGLIA, 11, 12))
ARGENTO = scala((ASFALTO, 1, 3, 5), (NEUTRO, 5), (ASFALTO, 11, 12), (NEUTRO, 8, 9, 10, 11, 12), (LUCI, 13), (NEUTRO, 13))
PIETRA = scala((SISTEMA, 6), (ASFALTO, 1, 3), (NUVOLE, 0), (ASFALTO, 7), (NEUTRO, 5), (ASFALTO, 10, 11, 12, 13), (NEUTRO, 8, 9))
PIETRA_VIOLA = scala((SISTEMA, 6), (ASFALTO, 1), (NUVOLE, 0, 1), (NEUTRO, 4), (NUVOLE, 2), (NEUTRO, 5, 6), (ASFALTO, 12, 13), (NEUTRO, 8, 9))
PIETRA_SOLE = scala((TERRA, 5, 7), (LUCI, 6, 7, 10, 11, 12, 13), (PAGLIA, 14))
PIETRA_ROSA = scala((TERRA, 6), (PAGLIA, 5), (TERRA, 8), (LUCI, 10), (NUVOLE, 12, 13, 14), (LUCI, 13), (PAGLIA, 14))
MUSCHIO = scala((CIPRESSO, 2, 3), (VERDE, 3, 4, 5, 6, 7, 9, 10, 11), (PAGLIA, 11))
LETTIERA = scala((TERRA, 1, 2, 3, 4, 5, 7, 9), (PAGLIA, 8, 10, 12))
ROSSO = scala((LUCI, 0, 1), (LUCI, 2, 3), (SISTEMA, 7), (LUCI, 5), (CIELO, 11), (PAGLIA, 13))
BIANCO = scala((ASFALTO, 7, 10, 12), (NEUTRO, 8, 9, 10, 11, 12, 13, 14))


# ------------------------------------------------------------------------------------------------------------------------- gli attrezzi della mano

def rumore(w, h, passo, seme):
    """Come in paesaggio.py, ma la trama resta la stessa a ogni misura: avvicinandosi un oggetto non deve cambiare forma."""
    r = np.random.default_rng(seme)
    gx, gy = int(w / passo) + 3, int(h / passo) + 3
    g = r.random((gy, 256 * (1 + gx // 256)))
    x, y = np.arange(w) / passo, np.arange(h) / passo
    i, j = x.astype(int), y.astype(int)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), (fy * fy * (3 - 2 * fy))[:, None]
    a = g[j][:, i] * (1 - fx) + g[j][:, i + 1] * fx
    b = g[j + 1][:, i] * (1 - fx) + g[j + 1][:, i + 1] * fx
    return a * (1 - fy) + b * fy


def caso(*semi):
    """Un caso tutto suo per ogni ramo: quanti segni si fanno a una misura non sposta quelli dopo."""
    return np.random.default_rng(semi)


def pulisci(a, giri=1):
    """Nessun pixel orfano: chi è diverso da tutti e otto i vicini prende la tinta del vicino che gli somiglia di più."""
    lum = PAL.astype(float) @ (0.30, 0.59, 0.11)
    for _ in range(giri):
        b = np.pad(a, 1)
        v = np.stack([b[1 + dy : b.shape[0] - 1 + dy, 1 + dx : b.shape[1] - 1 + dx] for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))])
        solo = (a > 1) & ~(v == a).any(0)
        dist = np.where(v > 1, np.abs(lum[v] - lum[a]), 1e9)
        a = np.where(solo, np.where(dist.min(0) < 1e8, np.take_along_axis(v, dist.argmin(0)[None], 0)[0], 0), a)
    return a.astype(np.uint8)


class Bozza:
    """Come un Foglio, ma ogni segno ha una materia e un tono con la virgola: la luce si decide alla fine, sull'insieme, e solo allora diventa tinta."""

    def __init__(self, larga, alta, m, sotto=0.15, **materie):
        self.f = Foglio(larga, alta, m, sotto)
        self.m, self.w, self.h, self.p = m, self.f.w, self.f.h, self.f.p
        self.nomi, self.rampe = ["", *materie], [None, *materie.values()]
        self.q, self.t = Image.new("L", (self.w, self.h), 0), Image.new("F", (self.w, self.h), 0.0)
        self.dq, self.dt = ImageDraw.Draw(self.q), ImageDraw.Draw(self.t)

    def poli(self, punti, mat, tono):
        q = [self.p(*v) for v in punti]
        self.dq.polygon(q, fill=self.nomi.index(mat)), self.dt.polygon(q, fill=float(tono))

    def linea(self, punti, mat, tono, s=0.0):
        """`s` in metri: mai meno di un pixel."""
        q, s = [self.p(*v) for v in punti], max(1, round(s * self.m))
        self.dq.line(q, fill=self.nomi.index(mat), width=s), self.dt.line(q, fill=float(tono), width=s)

    def tondo(self, x, y, r, mat, tono, ry=None):
        X, Y = self.p(x, y)
        a, b = r * self.m, (ry or r) * self.m
        self.dq.ellipse([X - a, Y - b, X + a, Y + b], fill=self.nomi.index(mat)), self.dt.ellipse([X - a, Y - b, X + a, Y + b], fill=float(tono))

    def campi(self):
        """Materia e tono come matrici, con le coordinate in metri di ogni pixel."""
        yy, xx = np.mgrid[0 : self.h, 0 : self.w]
        return np.array(self.q), np.array(self.t), (xx - self.f.ax) / self.m, (self.f.ay - yy) / self.m

    def riprendi(self, q, t):
        self.q, self.t = Image.fromarray(q.astype(np.uint8)), Image.fromarray(t.astype(np.float32))
        self.dq, self.dt = ImageDraw.Draw(self.q), ImageDraw.Draw(self.t)

    def tinte(self, retino=0.0):
        """Dai toni alle tinte. `retino`: quanto è larga la scacchiera sul confine fra due campiture."""
        q, t, _, _ = self.campi()
        a = np.zeros_like(q)
        b = np.floor(t)
        r = t - b
        yy, xx = np.mgrid[0 : self.h, 0 : self.w]
        g = b + np.where(r < 0.5 - retino, 0, np.where(r >= 0.5 + retino, 1, (xx + yy) & 1))
        for i, s in enumerate(self.rampe):
            if i:
                k = q == i
                a[k] = s[np.clip(g[k], 0, len(s) - 1).astype(int)]
        return a

    def foglio(self, retino=0.0, giri=1):
        self.f.metti(pulisci(self.tinte(retino), giri))
        return self.f


def lama(b, spina, alto, mat, tono, r, dente=0.16, fuori=0.5, salti=(1.7, 1.7), verso=1):
    """Un ramo d'aghi: il dorso segue la spina, la frangia pende a denti. Tre campiture una dentro l'altra: buio sotto, luce sul dorso."""
    n = len(spina)
    dente = max(dente, 2.4 / b.m)
    lunga = sum(hypot(spina[i + 1][0] - spina[i][0], spina[i + 1][1] - spina[i][1]) for i in range(n - 1))
    nd_ = max(2, int(lunga / dente))
    def su(q):
        i = min(n - 2, int(q * (n - 1)))
        f = q * (n - 1) - i
        return spina[i][0] + (spina[i + 1][0] - spina[i][0]) * f, spina[i][1] + (spina[i + 1][1] - spina[i][1]) * f
    def spesso(q):
        return alto * (0.42 + 0.58 * sin(pi * min(1, 0.22 + 0.80 * q)) ** 0.8) * (1 if q < 0.9 else 0.45)
    piani = ((1.0, -salti[0]), (0.60, 0.0), (0.27, salti[1])) if alto * b.m > 5 else ((1.0, -salti[0] * 0.8), (0.45, salti[1] * 0.5)) if alto * b.m > 2.2 else ((1.0, 0.0),)
    for largo, dt in piani:
        sotto = []
        for i in range(nd_ + 1):
            q = i / nd_
            x, y = su(q)
            h = spesso(q) * largo
            sotto.append((x + verso * h * fuori * (0.8 + 0.5 * r.random()), y - h * (0.80 + 0.42 * r.random())))
            if i < nd_:
                x, y = su(min(1, q + 0.55 / nd_))
                sotto.append((x + verso * h * fuori * 0.2, y - h * (0.36 + 0.18 * r.random())))
        dorso = [(x, y + (0.02 + 0.05 * r.random() * (i % 2)) * (alto / 0.4)) for i, (x, y) in enumerate(spina)]
        b.poli(dorso + sotto[::-1], mat, tono + dt)


def abete_qui(b, x0, y0, alto, largo, seme, mat="aghi", base=4.4, luce=3.1, passo=0.62, cade=0.42, vuoti=0.0, piede=0.6, folto=8, ricci=0.12, forma=0.86, storto=0.0, frangia=0.46,
             strano=0.36, spiragli=0.16, cimale=1.0):
    """Un abete dentro una bozza: prima i rami dietro, neri, poi il tronco, poi i palchi dal basso in alto, ognuno sopra l'ombra del precedente."""
    r = np.random.default_rng(seme)
    m = b.m
    asse = lambda y: x0 + storto * sin(2.4 * (y - y0) / alto) * (y - y0) / alto
    palchi, y = [], piede
    while y < alto - 0.35:
        q = y / alto
        R = largo / 2 * (1 - q) ** forma * (1.0 - strano / 2 + strano * r.random()) + 0.10
        palchi.append((y, R, q, len(palchi)))
        y += passo * (0.62 + 0.55 * (1 - q)) * (0.85 + 0.3 * r.random())
    fitti, ultimo = palchi, 1e9
    palchi = []                              # da lontano qualche palco si salta: sotto i tre pixel sarebbero solo righe
    for p in reversed(fitti):
        if ultimo - p[0] >= 2.6 / m or p is fitti[0]:
            palchi.insert(0, p)
            ultimo = p[0]
    def ramo(y, R, q, j, i, an, dietro):
        r = caso(seme, j, i, int(dietro))
        lato, fronte = cos(an), sin(an)
        l = R * (0.82 + 0.34 * r.random())
        x = asse(y0 + y)
        giu = cade * (1.25 - 0.8 * q)
        n = max(4, min(9, int(l * m / 5) + 3))
        spina = []
        for i in range(n + 1):
            k = i / n
            su_ = 0.10 * l * k - giu * l * k ** 1.5 + ricci * l * max(0, k - 0.68) ** 1.3 * 2.2 - (0.34 * l * k * max(0, fronte))
            spina.append((x + lato * l * k, y0 + y + su_))
        h = frangia * (0.55 + 0.62 * (1 - q)) * (0.8 + 0.4 * r.random()) * (1 + 0.35 * max(0, fronte))
        verso = 1 if lato > 0 else -1
        t = base + luce * (0.52 * lato + 0.20 * q + 0.10) + 0.9 * (r.random() - 0.5) - (2.6 if dietro else 0)
        if l * m > 14 and not dietro:            # le dita: due rametti per parte, prima del ramo che li copre
            for k, su_ in ((0.42, 0.30), (0.66, 0.24), (0.30, -0.16)):
                i = int(k * n)
                a, z = spina[i], spina[min(n, i + max(1, n // 3))]
                dx, dy = (z[0] - a[0]) * 1.1, (z[1] - a[1]) * 0.9 + su_ * l * 0.36
                lama(b, [a, (a[0] + dx * 0.5, a[1] + dy * 0.62), (a[0] + dx, a[1] + dy)], h * 0.55, mat, t - 0.5 + (0.8 if su_ > 0 else -0.6), r, 0.13, 0.5, (1.4, 1.2), verso)
        lama(b, spina, h, mat, t, r, 0.17, 0.42, (1.9, 1.7) if not dietro else (0.6, 0.6), verso)
        if m > 40 and not dietro:            # da vicino si contano gli aghi: trattini chiari sul dorso, scuri nella frangia
            for _ in range(int(l * 15)):
                k = 0.12 + 0.86 * r.random()
                i = min(n - 1, int(k * n))
                f = k * n - i
                a, z = spina[i], spina[i + 1]
                px, py = a[0] + (z[0] - a[0]) * f, a[1] + (z[1] - a[1]) * f
                giu_ = r.random() ** 1.4 * 0.75
                ll = 0.07 + 0.07 * r.random()
                b.linea([(px, py - giu_ * h * 0.8), (px + verso * ll * 0.62, py - giu_ * h * 0.8 - ll * 0.85)], mat,
                    t + (3.0 if giu_ < 0.22 else 1.2 if giu_ < 0.45 else -2.6) + 0.8 * (r.random() - 0.5), 0.012)
    def davanti(y, R, q, j):
        """Il ramo che viene verso chi guarda: si vede di punta, una gonna corta che copre il tronco."""
        r = caso(seme, j, 90)
        if r.random() < spiragli:
            return
        w = R * (0.30 + 0.16 * r.random()) + 0.10
        x, z = asse(y0 + y) + 0.10 * w * (r.random() - 0.5), y0 + y - 0.10 * R
        h = frangia * (0.75 + 0.75 * (1 - q)) * (0.85 + 0.35 * r.random())
        for d in (-1, 1) if r.random() < 0.5 else (1, -1):
            spina = [(x + d * w * k, z + 0.03 - 0.42 * w * k ** 1.7) for k in np.linspace(0, 1, 5)]
            lama(b, spina, h, mat, base + luce * (0.26 * d + 0.20 * q) + 0.5 * (r.random() - 0.5), r, 0.15, 0.30, (1.9, 1.5), d)
    for y, R, q, j in palchi:
        for i in range(4):
            ramo(y, R * 0.92, q, j, i, -pi * (0.12 + 0.25 * i + 0.1 * ((j * 7 + i * 3) % 10) / 10), True)
    # il tronco si intravede fra un palco e l'altro
    s = 0.018 * alto
    for i in range(int(24 * piede / alto) if piede > 1 else 0, 24):
        a, z = i / 24, (i + 1) / 24
        for k, t in ((1.0, 0.2), (0.55, 1.1), (0.16, 2.4)):
            d = s * (1 - k) * 0.95
            b.poli([(asse(y0 + a * alto) - s * (1 - a) * k + d * (1 - a), y0 + a * alto), (asse(y0 + z * alto) - s * (1 - z) * k + d * (1 - z), y0 + z * alto),
                    (asse(y0 + z * alto) + s * (1 - z), y0 + z * alto), (asse(y0 + a * alto) + s * (1 - a), y0 + a * alto)], "legno", t)
    for y, R, q, j in palchi:
        rr = caso(seme, j)
        n = max(3, round(folto * (0.55 + 0.45 * (1 - q))))
        giro = [(pi * (0.02 + 0.96 * (i + 0.7 * (rr.random() - 0.5)) / (n - 1)), rr.random(), i) for i in range(n)]
        for an, manca, i in sorted(giro, key=lambda v: abs(sin(v[0]))):          # i fianchi, poi quelli che vengono verso chi guarda
            if abs(cos(an)) > 0.24 and (manca >= vuoti or q > 0.7):
                ramo(y, R, q, j, i, an, False)
        davanti(y, R, q, j)
    # la freccia: il getto di quest'anno, con quattro rametti in su
    x, y = asse(y0 + alto), y0 + alto
    b.poli([(asse(y - 1.0) - 0.07, y - 1.0), (x - 0.012, y), (x + 0.012, y), (asse(y - 1.0) + 0.07, y - 1.0)], mat, base + 0.4)
    for z, l in ((0.86, 0.40), (0.64, 0.31), (0.44, 0.22), (0.27, 0.13)):
        z, l = y - z * cimale, l * cimale
        for d in (-1, 1):
            lama(b, [(asse(z), z), (asse(z) + d * l * 0.55, z + 0.02), (asse(z) + d * l, z + 0.12 * cimale)], 0.15 * cimale, mat, base + 0.7 + (1.5 if d > 0 else -0.4), r, 0.09, 0.3, (1.2, 1.4), d)
    b.linea([(x, y - 0.42), (x, y)], mat, base + 2.8, 0.03)


def filo_di_luce(b, a, mat, tinte, da=-0.2, quota=0.75, seme=0, buio=2.6):
    """Il contorno caldo dove il sole tocca la sagoma: verde acceso sui dorsi, oro sulle punte che guardano a destra, e mai un filo continuo."""
    q, t, X, _ = b.campi()
    s = np.pad(a > 0, 1)
    destra, sopra = ~s[1:-1, 2:], ~s[:-2, 1:-1] & ~s[:-2, 2:]
    n = rumore(b.w, b.h, max(1.5, 0.20 * b.m), seme + 77)
    k = (X > da) & np.isin(q, [b.nomi.index(v) for v in mat.split()]) & (t > buio)          # le frange sotto restano al buio
    a = np.where(k & sopra & ~destra & (n < quota * 0.8), tinte[0], a)
    oro = k & destra & (n < quota)
    if b.m > 60:                             # da vicino il filo è spesso due pixel
        oro |= np.pad(oro, 1)[1:-1, 2:] & k & (n < quota * 0.75)
    fuori = rumore(b.w, b.h, max(2, 0.6 * b.m), seme + 78)
    return np.where(oro, np.where(fuori > 0.42, tinte[1], tinte[0]), a)


def abete(m, seme, alto, largo, scala_=AGHI, come=()):
    come = dict(come)
    monconi = come.pop("monconi", 0)
    b = Bozza(largo * 1.3 + 1.4, alto + 0.3, m, aghi=scala_, legno=CORTECCIA)
    r = np.random.default_rng(seme + 1)
    for i in range(monconi):                 # i rami bassi morti: secchi, in giù, con il lichene
        y, d, l = 0.9 + 2.6 * r.random(), 1 if i % 2 else -1, 0.5 + 1.1 * r.random()
        x = 0.016 * alto * d
        fine = (x + d * l, y - 0.30 * l + 0.1)
        b.linea([(x, y), (x + d * l * 0.5, y - 0.05 * l), fine], "legno", 3.0 if d < 0 else 5.6, 0.05)
        for k in (0.45, 0.7, 0.9):
            b.linea([(x + d * l * k, y - 0.18 * l * k), (x + d * (l * k + 0.12), y - 0.18 * l * k - 0.16 - 0.1 * r.random())], "legno", 2.4 if d < 0 else 4.6, 0.02)
    if come.get("piede", 0) > 1:             # si vede il fusto: gli serve la corteccia
        giro = come.get("storto", 0.0)
        tronco(b, 0, come["piede"] + 1.6, lambda y: giro * sin(2.4 * y / alto) * y / alto, lambda y: 0.0205 * alto * (1 - y / alto) + 0.10 * np.exp(-y * 2.4), "legno", seme, (0.10, 0.36), -0.6)
    abete_qui(b, 0, 0, alto, largo, seme, **come)
    q, t, X, Y = b.campi()
    k = q == b.nomi.index("aghi")
    t[k] += (1.0 * (rumore(b.w, b.h, max(2, 0.8 * m), seme + 5) - 0.5) - 1.3 * np.exp(-(X / (0.16 * largo)) ** 2) * np.clip(1 - Y / alto, 0, 1) + 0.9 * np.clip(Y / alto - 0.35, 0, 1))[k]
    b.riprendi(q, t)
    a = b.tinte()
    a = filo_di_luce(b, a, "aghi", (c(VERDE, 10), c(PAGLIA, 11)), 0.0, 0.62, seme)
    a[b.f.ay + 1 :] = 0                      # niente sotto terra
    b.f.metti(pulisci(a))
    return b.f


# ------------------------------------------------------------------------------------------------------------------------- i pini di Jeffrey

def tronco(b, y0, y1, asse, mezzo, mat, seme, scaglia=(0.13, 0.42), chiaro=0.0):
    """Un fusto tondo con la corteccia a scaglie: solchi scuri, placche piene, il filo del sole a destra."""
    q, t, X, Y = b.campi()
    m = b.m
    righe = Y[:, 0]
    cx, s = np.array([asse(v) for v in righe])[:, None], np.array([max(0.55 / m, mezzo(v)) for v in righe])[:, None]
    u = (X - cx) / s
    k = (np.abs(u) < 1) & (Y >= y0) & (Y <= y1)
    if not k.any():
        return
    n = np.sqrt(np.clip(1 - u * u, 0, 1))
    luce = np.clip(u * 0.70 + n * 0.52 + 0.12, 0, 1.1)
    tono = 1.4 + 6.2 * luce + chiaro
    if scaglia[0] * m > 2.2:
        r = np.random.default_rng(seme)
        gira = np.arcsin(np.clip(u, -1, 1)) * s             # le placche si stringono girando attorno al fusto
        punti = [(x + scaglia[0] * 0.5 * (i % 2) + 0.4 * scaglia[0] * r.random(), y + 0.5 * scaglia[1] * r.random())
                 for i, y in enumerate(np.arange(y0, y1 + 1, scaglia[1] * 0.5)) for x in np.arange(-1.0, 1.0, scaglia[0])]
        albero = cKDTree(np.array(punti) / scaglia)
        d, i = albero.query(np.stack([gira[k] / scaglia[0], Y[k] / scaglia[1]], 1), k=2)
        ton = r.random(len(punti))
        solco = d[:, 1] - d[:, 0] < max(0.20, 0.9 / (scaglia[0] * m))
        dy = Y[k] / scaglia[1] - np.array(punti)[i[:, 0], 1] / scaglia[1]
        dx = gira[k] / scaglia[0] - np.array(punti)[i[:, 0], 0] / scaglia[0]
        tono[k] += np.where(solco, -2.6, 1.9 * (ton[i[:, 0]] - 0.5) + 0.9 * (dx * 0.8 + dy * 0.5))
    tono = np.where(u > 1 - np.maximum(0.16, 1.3 / (s * m)), tono + 2.4, tono)
    q[k], t[k] = b.nomi.index(mat), tono[k]
    b.riprendi(q, t)


def pigna_d_aghi(b, x, y, R, mat, tono, r, schiaccia=0.74):
    """Un ciuffo tondo di aghi lunghi: tre stelle una dentro l'altra, spostate verso il sole."""
    px = R * b.m
    if px < 2.2:
        b.tondo(x, y, max(R, 0.7 / b.m), mat, tono + 0.4, max(R * schiaccia, 0.6 / b.m))
        return
    piani = ((1.0, -2.0, 0, 0), (0.74, 0.0, 0.10, 0.10), (0.46, 2.0, 0.22, 0.24)) if px > 5 else ((1.0, -1.4, 0, 0), (0.62, 1.2, 0.18, 0.18))
    for k, dt, sx, sy in piani:
        n = int(np.clip(2 * pi * R * k * b.m / 4.6, 6, 26))
        punti = []
        for i in range(2 * n):
            an = pi * i / n + 0.12 * r.random()
            l = R * k * ((0.94 + 0.26 * r.random()) if i % 2 else 0.70 + 0.10 * r.random())
            punti.append((x + sx * R + l * cos(an), y + sy * R + l * schiaccia * sin(an) + 0.10 * R * abs(cos(an))))
        b.poli(punti, mat, tono + dt)
    if px > 13:                              # da vicino gli aghi si contano
        for _ in range(int(px * 1.5)):
            an, l0, l1 = r.random() * 2 * pi, 0.25 + 0.45 * r.random(), 0.80 + 0.30 * r.random()
            sole = 0.7 * cos(an) + 0.6 * sin(an)
            b.linea([(x + 0.12 * R + l0 * R * cos(an), y + 0.10 * R + l0 * R * schiaccia * sin(an)), (x + l1 * R * cos(an), y + l1 * R * schiaccia * sin(an))], mat,
                tono + 2.7 * sole + 0.8 * (r.random() - 0.5), 0.010)


def pino_qui(b, x0, y0, alto, largo, seme, chioma=0.42, base=4.6, luce=3.0, mat="aghi", palchi=9, ciuffo=0.52, storto=0.25, punta=0.75):
    """Un pino dentro una bozza: fusto nudo, poi palchi radi con i ciuffi in cima ai rami."""
    m = b.m
    r = np.random.default_rng(seme)
    fase = r.random() * 6
    asse = lambda y: x0 + storto * sin(1.7 * (y - y0) / alto + fase) * (y - y0) / alto
    mezzo = lambda y: alto * 0.0185 * (1.12 - 0.94 * (y - y0) / alto) + 0.10 * np.exp(-(y - y0) * 2.6)
    rami = []
    for i in range(palchi):
        q = (i + 0.35 * r.random()) / palchi
        y = alto * (1 - chioma) + alto * chioma * q * 0.96
        prof = (0.62 + 0.75 * sin(pi * min(1, 0.18 + 0.82 * q)) - punta * q * q) * largo / 2
        for k in range(5 if q < 0.8 else 4):
            an = 2 * pi * ((k + 0.5 * r.random()) / 5 + 0.31 * i)
            rami.append((sin(an), y + 0.3 * (r.random() - 0.5), prof * (0.72 + 0.5 * r.random()), cos(an), q, 10 * i + k))
    def ramo(f, y, l, lato, q, chi):
        r = caso(seme, chi)
        x, Y = asse(y0 + y), y0 + y
        dietro = f < -0.15
        X = x + lato * l
        su = (0.10 + 0.34 * q) * l * (0.6 + 0.8 * r.random()) - 0.16 * l * max(0, f)
        s, prec, passi = 0.055 * (1.25 - 0.6 * q) * (alto / 15), (x, Y), 6 if m > 20 else 2
        for i in range(1, passi + 1):        # il ramo: grosso al fusto, si piega in giù e poi risale, con il dorso in luce
            k = i / passi
            p = (x + (X - x) * k, Y - 0.09 * l * sin(pi * min(1, k * 1.25)) + su * k ** 2.2 + 0.03 * l * sin(k * 9 + y))
            w0, w1 = s * (1.12 - 0.8 * (k - 1 / passi)), s * (1.12 - 0.8 * k)
            t0 = 1.8 if dietro else 2.8 + 1.4 * (lato > 0) if m > 7 else 0.6                # da lontano sarebbero macchie rosse nella chioma
            b.poli([(prec[0], prec[1] - w0), (p[0], p[1] - w1), (p[0], p[1] + w1), (prec[0], prec[1] + w0)], "legno", t0)
            if 2 * w1 * m > 2.5 and not dietro:
                b.poli([(prec[0], prec[1] + w0 * 0.25), (p[0], p[1] + w1 * 0.25), (p[0], p[1] + w1), (prec[0], prec[1] + w0)], "legno", t0 + 2.6)
            prec = p
        t = base + luce * (0.50 * lato + 0.30 * q - 0.05) + 0.9 * (r.random() - 0.5) - (1.9 if dietro else 0)
        cf = ciuffo * (0.75 + 0.45 * r.random()) * (1.08 - 0.30 * q)
        posti = []
        for i in range(5 if l > 1.1 else 3):
            k = 0.50 + 0.55 * i / 4
            a = (x + (X - x) * k, Y + su * k ** 2.0)
            posti.append((a[0] + (r.random() - 0.5) * 0.7 * cf, a[1] + cf * (0.10 + 0.55 * r.random() * (i % 2)), cf * (0.70 + 0.40 * r.random())))
        for j, (px, py, R) in enumerate(sorted(posti, key=lambda v: v[0] + v[1] * 0.4, reverse=lato < 0)):
            pigna_d_aghi(b, px, py, R, mat, t + 0.5 * (px - x) / max(0.5, l), caso(seme, chi, j))
    rami.sort()
    for f, *q in rami:
        if f < -0.15:
            ramo(f, *q)
    tronco(b, y0, y0 + alto * 0.97, asse, mezzo, "legno", seme, (0.15 * alto / 15 + 0.02, 0.50))
    r = caso(seme, 999)
    for i in range(6):                       # i monconi dei rami caduti
        y = alto * (0.28 + (1 - chioma - 0.30) * r.random())
        d = 1 if r.random() < 0.5 else -1
        l = 0.25 + 0.45 * r.random()
        b.linea([(asse(y0 + y) + d * mezzo(y0 + y) * 0.8, y0 + y), (asse(y0 + y) + d * (mezzo(y0 + y) + l), y0 + y + 0.12 * r.random())], "legno", 3.0 if d < 0 else 6.4, 0.05)
    for f, *q in sorted(rami, key=lambda v: v[1]):
        if f >= -0.15:
            ramo(f, *q)
    pigna_d_aghi(b, asse(y0 + alto), y0 + alto - 0.40, ciuffo * 0.72, mat, base + 1.6, r, 1.0)


def pino(m, seme, alto, largo, scala_=AGHI_PINO, come=()):
    b = Bozza(largo * 1.5 + 2.8, alto + 1.2, m, aghi=scala_, legno=CORTECCIA)
    pino_qui(b, 0, 0, alto, largo, seme, **dict(come))
    a = filo_di_luce(b, b.tinte(0.10), "aghi", (c(VERDE, 11), c(PAGLIA, 11)), 0.0, 0.6, seme)
    a[b.f.ay + 1 :] = 0
    b.f.metti(pulisci(a))
    return b.f


def secco(m, seme, alto=8.0):
    """Un tronco morto in piedi: argento, la vena a spirale, i rami spezzati, il buco del picchio."""
    r = np.random.default_rng(seme)
    b = Bozza(6.4, alto + 0.5, m, legno=ARGENTO, buio=scala((SISTEMA, 6), (ASFALTO, 1, 3)))
    asse = lambda y: 0.34 * sin(0.42 * y + 0.4) - 0.12
    mezzo = lambda y: 0.30 * (1.05 - 0.78 * y / alto) + 0.20 * np.exp(-y * 2.2)
    rami = ((2.6, -1, 1.1, 0.35), (3.3, 1, 1.9, 0.55), (4.3, -1, 2.2, 0.9), (5.0, 1, 1.2, 0.75), (5.7, -1, 1.1, 0.6), (6.2, 1, 1.6, 1.1), (6.9, -1, 0.7, 0.5))
    def ramo(y, d, l, su, s):
        x = asse(y)
        prec, n = (x + d * mezzo(y) * 0.4, y), 7
        for i in range(1, n + 1):
            k = i / n
            p = (x + d * l * k, y + su * k ** 1.6 + 0.10 * sin(k * 9 + y))
            w = s * (1 - 0.72 * k)
            b.poli([(prec[0], prec[1] - w * 1.1), (p[0], p[1] - w), (p[0], p[1] + w), (prec[0], prec[1] + w * 1.1)], "legno", 3.4 if d < 0 else 4.8)
            b.linea([(prec[0], prec[1] + w * 0.6), (p[0], p[1] + w * 0.6)], "legno", 6.4 if d < 0 else 10.0, 0.03)
            if i in (3, 5) and l > 1:
                z = (p[0] + d * 0.38 * r.random(), p[1] + 0.5 * (1 if i == 3 else -0.4))
                b.linea([p, ((p[0] + z[0]) / 2 + 0.05, (p[1] + z[1]) / 2), z], "legno", 5 if d < 0 else 8.6, 0.05)
            prec = p
        for i in range(3):                   # la punta scheggiata
            b.linea([prec, (prec[0] + d * (0.10 + 0.13 * r.random()), prec[1] + 0.14 * (i - 1))], "legno", 5 + 2 * i, 0.025)
    for y, d, l, su in rami:
        ramo(y, d, l, su, 0.075 * (1.2 - 0.5 * y / alto))
    tronco(b, 0, alto - 0.5, asse, mezzo, "legno", seme, (0.055, 1.5), 0.5)
    x, s = asse(alto - 0.5), mezzo(alto - 0.5)
    b.poli([(x - s, alto - 0.55), (x - s * 0.9, alto - 0.05), (x - s * 0.4, alto - 0.38), (x + s * 0.1, alto + 0.32), (x + s * 0.4, alto - 0.22), (x + s * 0.9, alto + 0.02), (x + s, alto - 0.55)],
        "legno", 5.4)
    b.linea([(x + s * 0.1, alto + 0.30), (x + s * 0.35, alto - 0.5)], "legno", 10, 0.04)
    b.tondo(asse(4.7) + 0.02, 4.7, 0.085, "buio", 0, 0.12), b.linea([(asse(4.7) + 0.09, 4.62), (asse(4.7) + 0.09, 4.79)], "legno", 11, 0.02)
    for d, l in ((-1, 0.75), (1, 0.62), (-1, 0.42), (1, 0.95)):         # le radici
        b.poli([(d * 0.22, 0.42), (d * l, 0.0), (d * l * 0.5, 0.0), (d * 0.05, 0.05)], "legno", 3.2 if d < 0 else 7.2)
    b.linea([(asse(0.4) - 0.05, 0.3), (asse(1.6) + 0.02, 1.7), (asse(2.4) - 0.03, 2.5)], "buio", 0.6, 0.05)          # la spaccatura
    return b.foglio(0.12)


# ------------------------------------------------------------------------------------------------------------------------- il sottobosco

def manzanita(m, seme, alto=1.6):
    """Rami rossi e lisci che si torcono, foglie grigioverdi a cuscini: la chioma copre quasi tutto, i rami si vedono sotto e nei buchi."""
    r = np.random.default_rng(seme)
    k_ = alto / 1.6
    b = Bozza(alto * 1.9 + 0.8, alto + 0.45, m, foglie=scala((CIPRESSO, 1, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13), (VERDE, 13)), rami=scala((TERRA, 1, 3, 5), (LUCI, 2), (TERRA, 7), (LUCI, 4),
        (TERRA, 10, 12)))
    cime = []
    def ramo(x, y, an, l, s, n):
        prec = (x, y)
        for i in range(4):
            an = float(np.clip(an + (r.random() - 0.5) * 0.85, 0.50, pi - 0.50))      # mai rasoterra: la chioma li deve coprire
            p = (prec[0] + cos(an) * l / 4, max(0.02, prec[1] + sin(an) * l / 4 * 0.90))
            b.linea([prec, p], "rami", 1.6, s), b.linea([(prec[0] + s * 0.28, prec[1]), (p[0] + s * 0.28, p[1])], "rami", 4.4 if cos(an) < 0.3 else 5.6, s * 0.40)
            prec = p
            if n < 2 and i > 1:
                cime.append(p)
        if n:
            for d in (-1, 1):
                ramo(*prec, an + d * (0.34 + 0.36 * r.random()), l * 0.66, s * 0.62, n - 1)
    for i in range(6):
        an = pi / 2 + (i - 2.5) * 0.44 + 0.2 * (r.random() - 0.5)
        ramo((i - 2.5) * 0.06 * alto, 0, an, alto * 0.40, 0.055 * k_, 2)
    q, t, _, _ = b.campi()
    rq, rt = q.copy(), t.copy()
    cuscini = [(x + 0.10 * (r.random() - 0.5), y + 0.07 * k_, 0.20 * k_ * (0.75 + 0.6 * r.random()), i) for i, (x, y) in enumerate(cime) if y > 0.30 * alto]
    for i in range(15):                      # e altri attorno, fin quasi a terra: è un cespuglio, non un alberello
        an = pi * (0.02 + 0.96 * (i + r.random()) / 15)
        d = 0.66 + 0.30 * r.random()
        cuscini.append((0.80 * alto * d * cos(an), (0.20 + 0.66 * d * sin(an)) * alto, 0.23 * k_ * (0.75 + 0.6 * r.random()), 100 + i))
    largo = max(abs(x) for x, *_ in cuscini)
    for x, y, R, i in sorted(cuscini, key=lambda v: v[1] + 0.5 * v[0]):          # dal basso a sinistra, in ombra, verso il sole
        rr, tono = caso(seme, i), 2.8 + 2.4 * x / largo + 2.6 * y / alto
        if R * m < 2.5:
            b.tondo(x, y, max(R, 0.7 / m), "foglie", tono + 0.8, max(R * 0.7, 0.6 / m))
            continue
        b.tondo(x, y - 0.12 * R, R * 0.92, "foglie", tono - 1.8, R * 0.62)
        for _ in range(int(np.clip((R * m) ** 2 / 4.2, 8, 90))):              # foglioline ritte, come le tiene la manzanita per non bruciarsi
            an, d = rr.random() * 2 * pi, rr.random() ** 0.55
            px, py = x + R * d * cos(an), y + R * 0.74 * d * sin(an)
            tt = tono + 2.6 * (0.55 * d * cos(an) + 0.65 * d * sin(an)) + 1.3 * (rr.random() - 0.5)
            lf = 0.026 + 0.010 * rr.random()
            if lf * m > 1.3:
                b.poli([(px - lf * 0.75, py), (px, py - lf * 1.4), (px + lf * 0.75, py), (px + lf * 0.15, py + lf * 1.6)], "foglie", tt)
            else:
                b.tondo(px, py, max(lf, 0.55 / m), "foglie", tt)
    q, t, X, Y = b.campi()                   # i rami tornano a vedersi in basso e in qualche buco della chioma
    k = (rq == 2) & (rumore(b.w, b.h, max(2, 0.20 * m), seme + 3) > 0.36 + 0.52 * Y / alto + 0.42 * np.abs(X) / alto)
    q[k], t[k] = rq[k], rt[k]
    q[Y < -0.02] = 0
    b.riprendi(q, t)
    return b.foglio()


def felce(m, seme):
    r = np.random.default_rng(seme)
    b = Bozza(1.7, 0.85, m, foglia=scala((CIPRESSO, 1, 3), (VERDE, 3, 4, 5, 6, 7, 8, 10, 11, 12)))
    fronde = sorted(((i / 10 * 2 - 1) + 0.14 * (r.random() - 0.5) for i in range(11)), key=lambda v: -abs(v))
    fronde = fronde[::2] + fronde[1::2]
    for j, v in enumerate(fronde):
        l, alza = 0.62 + 0.14 * r.random(), 0.56 * (1 - 0.45 * abs(v)) * (0.85 + 0.25 * r.random())
        spina = [(v * l * k ** 0.9, alza * sin(pi * min(1, 0.70 * k)) * (1 if k < 0.7 else 1) - 0.10 * abs(v) * k * k) for k in np.linspace(0, 1, 13)]
        t = 3.0 + 1.8 * v + 1.6 * (j > 5)
        passi = 12 if m > 40 else 8 if m > 20 else 5
        for i in range(1, passi):            # le foglioline a coppie, più corte verso la punta
            k = i / passi
            q = min(11, int(k * 12))
            (x, y), (x1, y1) = spina[q], spina[q + 1]
            lf = 0.17 * (1 - k) ** 0.7 + 0.02
            dx, dy = x1 - x, y1 - y
            n = hypot(dx, dy) or 1
            for lato in (-1, 1):
                b.linea([(x, y), (x + (dx / n * 0.55 - lato * dy / n) * lf, y + (dy / n * 0.55 + lato * dx / n) * lf - 0.02)], "foglia", t + (1.8 if lato * v > 0 or abs(v) < 0.1 else -0.8), 0.030)
        b.linea(spina, "foglia", t + 2.6, 0.012)
    return b.foglio()


def cime(m, seme, largo=25.0, alto=10.0):
    """Un pezzo di bosco visto da fuori: file di punte una davanti all'altra; in basso il buio, ai lati un albero più basso per volta."""
    r = np.random.default_rng(seme)
    b = Bozza(largo + 3, alto + 0.8, m, 0.3, aghi=AGHI_FONDO, legno=scala((TERRA, 0, 0, 1, 1, 2, 3, 4, 5)))
    file = 4
    for f in range(file):
        q = f / (file - 1)                   # 0 dietro e in alto, 1 davanti e in basso
        n = int(largo / (2.7 - 0.5 * q))
        posti = [(-0.5 + (i + 0.5 + 0.7 * (r.random() - 0.5)) / n) * largo * (0.90 + 0.10 * q) for i in range(n)]
        r.shuffle(posti)
        for x in posti:
            bordo = max(0.0, 1 - abs(2 * x / largo) ** 2.6)
            cima = alto * (0.34 + 0.66 * bordo ** 0.6) * (1 - 0.56 * q) * (0.74 + 0.27 * r.random())
            l = 5.2 + 3.4 * r.random()
            l = min(l, cima + 1.0)
            tono = 3.4 - 0.9 * q + 0.8 * (r.random() - 0.5)
            s = int(r.integers(1 << 30))
            if r.random() < 0.80 or f == file - 1:
                abete_qui(b, x, cima - l, l, l * (0.36 + 0.12 * r.random()), s, base=tono, luce=2.3, passo=0.80, folto=5, piede=0.3, frangia=0.55, forma=0.80 + 0.2 * r.random())
            else:
                pino_qui(b, x, cima - l, l, l * 0.52, s, 0.62, tono + 0.3, 2.4, palchi=6, ciuffo=0.50)
    q, t, X, Y = b.campi()
    k = q > 0
    onda = rumore(b.w, 1, 1.6 * m, seme + 8)[0][None, :]
    t = np.where(k, t - 4.2 * np.clip(1 - (Y + 0.8 - 1.2 * onda) / (alto * 0.40), 0, 1) ** 1.2 + 1.3 * np.clip(Y / alto - 0.5, 0, 1), t)
    # il piede: cespugli neri, frastagliati anche loro
    fondo = 0.22 * alto * (0.4 + 0.8 * onda) * np.clip(1.0 - np.abs(X) / (largo / 2) - 0.10 * rumore(b.w, 1, max(1.5, 0.3 * m), seme + 9)[0][None, :], -0.02, 0.16) / 0.16
    giu = (Y < fondo) & (Y >= 0) & (q == 0)
    q, t = np.where(giu, 1, q), np.where(giu, 0.4, t)
    q = np.where((Y < 0) & (Y < -0.25 * onda), 0, q)
    b.riprendi(q, t)
    a = filo_di_luce(b, b.tinte(), "aghi", (c(TERRA, 9), c(PAGLIA, 10)), -largo * 0.42, 0.5, seme)
    a = np.where((q > 0) & (a > 0) & (t < 1.2), np.where(t < 0.4, c(CIPRESSO, 0), c(CIPRESSO, 1)), a)
    b.f.metti(pulisci(a))
    return b.f



# ------------------------------------------------------------------------------------------------------------------------- il granito

def sfaccetta(X, Y, blocchi, r):
    """Il rilievo della roccia: ogni blocco è un solido convesso, il minimo fra i suoi piani, e davanti resta il più sporgente. Restituisce altezza, blocco, normale."""
    Z, chi = np.full(X.shape, -9.0), np.full(X.shape, -1)
    NX, NY = np.zeros(X.shape), np.zeros(X.shape)
    for i, (x, y, a, b_, gira, su) in enumerate(blocchi):
        k = (np.abs(X - x) < (a + b_) * 1.3) & (np.abs(Y - y) < (a + b_) * 1.3)
        ys, xs = np.nonzero(k)
        if not len(ys):
            continue
        z = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        co, se = cos(gira), sin(gira)
        u, v = (X[z] - x) * co + (Y[z] - y) * se, (Y[z] - y) * co - (X[z] - x) * se
        piani = [(0.34 * (r.random() - 0.5), 0.26 * (r.random() - 0.35), 0.0)]                # la faccia grande, spaccata quasi dritta
        piani += [(0.55 * (r.random() - 0.4), 0.55 * (r.random() - 0.4), 0.05 + 0.10 * r.random()) for _ in range(2)]
        for d in (-1, 1):                    # i fianchi e gli spigoli: ripidi, qualcuno smussato
            piani.append((d * (1.6 + 2.6 * r.random()), 0.5 * (r.random() - 0.5), (1.6 + 1.2 * r.random()) * a))
            piani.append((0.5 * (r.random() - 0.5), d * (1.8 + 2.4 * r.random()), (1.7 + 1.1 * r.random()) * b_))
        for _ in range(2):                   # due angoli saltati via
            an = r.random() * 2 * pi
            piani.append((1.3 * cos(an), 1.3 * sin(an), 1.3 * (abs(a * cos(an)) + abs(b_ * sin(an))) * (0.62 + 0.3 * r.random())))
        alt = np.stack([su + d - gx * u - gy * v for gx, gy, d in piani])
        alt[0] = su - piani[0][0] * u - piani[0][1] * v
        j = alt.argmin(0)
        h = alt.min(0)
        gx, gy = np.array([p[0] for p in piani])[j], np.array([p[1] for p in piani])[j]
        meglio = h > Z[z]
        Z[z][meglio], chi[z][meglio] = h[meglio], i
        NX[z][meglio], NY[z][meglio] = (gx * co - gy * se)[meglio], (gx * se + gy * co)[meglio]
    n = 1 / np.sqrt(1 + NX * NX + NY * NY)
    return Z, chi, (NX * n, NY * n, n)


def illumina(Z, chi, N, m, r, grana=0.8, seme=1):
    """Quanta luce prende ogni punto, e dove batte davvero il sole: le sporgenze fanno ombra sui vicini."""
    luce = N[0] * SOLE[0] + N[1] * SOLE[1] + N[2] * SOLE[2]
    ombra = np.zeros(Z.shape, bool)
    passo = max(1.0, 0.045 * m)
    for i in range(1, 22):                   # si cammina verso il sole: se qualcosa sporge di più, qui è ombra
        dx, dy, dz = round(i * passo * SOLE[0]), round(-i * passo * SOLE[1]), i * passo * SOLE[2] / m
        if abs(dx) >= Z.shape[1] or abs(dy) >= Z.shape[0]:
            break
        s = np.full(Z.shape, -9.0)
        s[: Z.shape[0] + dy, : Z.shape[1] - dx] = Z[-dy:, dx:]
        ombra |= s > Z + dz + 0.03
    fondo = nd.gaussian_filter(np.maximum(Z, -0.6), 0.16 * m)
    rilievo = np.clip((Z - fondo) / 0.12, -1, 1)
    return luce, ombra, rilievo


def tinte_pietra(X, Y, Z, chi, N, m, seme, viola=0.35, sera=0.0):
    """Il granito della Sierra: grigio e viola dove è ombra, rosa e arancio dove batte il sole. Le due famiglie non si mescolano: si toccano sullo spigolo."""
    r = np.random.default_rng(seme)
    luce, ombra, rilievo = illumina(Z, chi, N, m, r)
    h, w = Z.shape
    ton = np.concatenate([r.random(chi.max() + 1), [0.5]])[chi]
    grana = rumore(w, h, max(1.5, 0.05 * m), seme + 21) - 0.5
    macchia = rumore(w, h, max(2, 0.42 * m), seme + 22) - 0.5
    sole = (luce > 0.735 + 0.05 * macchia) & ~ombra
    freddo = 4.4 + 5.0 * np.clip(luce, 0, 1) + 1.6 * (ton - 0.5) + 0.7 * rilievo + 1.0 * grana + 1.6 * macchia - 1.6 * ombra
    caldo = 2.8 - sera + (15.0 - 3.0 * sera) * (luce - 0.735) + 1.8 * (ton - 0.5) + 0.8 * rilievo + 1.3 * grana + 1.4 * macchia
    a = np.where((ton * 7.7 % 1) < viola, PIETRA_VIOLA[np.clip(gradini(freddo, 1), 0, len(PIETRA_VIOLA) - 1)], PIETRA[np.clip(gradini(freddo, 1), 0, len(PIETRA) - 1)])
    a = np.where(sole, np.where((ton * 5.3 % 1) < 0.34, PIETRA_ROSA[np.clip(gradini(caldo, 1), 0, len(PIETRA_ROSA) - 1)], PIETRA_SOLE[np.clip(gradini(caldo, 1), 0, len(PIETRA_SOLE) - 1)]), a)
    # le diaclasi: dove cambia blocco una riga di buio, e dalla parte del sole il filo chiaro dello spigolo
    d, g = np.zeros((h, w), bool), np.zeros((h, w), bool)
    d[:, 1:] |= (chi[:, 1:] != chi[:, :-1]) & (Z[:, 1:] <= Z[:, :-1])
    d[:, :-1] |= (chi[:, 1:] != chi[:, :-1]) & (Z[:, :-1] < Z[:, 1:])
    d[1:] |= (chi[1:] != chi[:-1]) & (Z[1:] <= Z[:-1])
    d[:-1] |= (chi[1:] != chi[:-1]) & (Z[:-1] < Z[1:])
    if m > 40:
        d |= nd.binary_dilation(d) & (rumore(w, h, 0.10 * m, seme + 23) > 0.42)
    if m < 9:                                # da lontano le fessure sarebbero metà del disegno: restano solo quelle coricate e profonde, e in un viola meno cupo
        f_ = np.zeros((h, w), bool)
        f_[1:] = (chi[1:] != chi[:-1]) & (np.abs(Z[1:] - Z[:-1]) > 0.10)
        a = np.where(d & ~f_ & ~sole, PIETRA[2], a)
        d = f_
        a = np.where(d, c(ASFALTO, 3), a)
    a = np.where((d & (m >= 9)) | (Z < -5), np.where(ton > 0.5, c(SISTEMA, 6), c(ASFALTO, 1)), a)
    su = np.pad(d, 1)[2:, 1:-1] | np.pad(d, 1)[1:-1, :-2]
    k = su & ~d & sole & (rumore(w, h, max(2, 0.3 * m), seme + 24) > 0.40)
    a = np.where(k, c(LUCI, 13), a)
    return a, sole, d


def parete(m, seme, alto, largo=6.6, acqua=None):
    """Un pezzo della parete tagliata: blocchi di granito con i fori delle mine, muschio e aghi in cima, detriti al piede. Fianchi e base spezzati come quelli di banco()."""
    f = Foglio(largo, alto + 0.9, m, 0.25)
    r = np.random.default_rng(seme)
    w, h = f.w, f.h
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    # i blocchi: strati storti alti da mezzo metro a uno e mezzo, tagliati da giunti quasi dritti
    pende = (r.random() - 0.5) * 0.24
    blocchi, y = [], -0.3
    while y < alto + 0.6:
        hh = 0.55 + 0.95 * r.random() ** 1.3
        x = -largo / 2 - 0.8 * r.random() - 0.3
        while x < largo / 2 + 0.6:
            ww = 0.65 + 1.55 * r.random() ** 1.2
            blocchi.append((x + ww / 2, y + hh / 2 + pende * (x + ww / 2), ww * 0.52, hh * 0.52, pende + 0.16 * (r.random() - 0.5), 0.55 * r.random() + 0.10 * (alto - y) / alto))
            x += ww
        y += hh
    for _ in range(5):                       # qualche lastrone che ne copre due o tre
        blocchi.append(((r.random() - 0.5) * largo * 0.8, alto * (0.2 + 0.6 * r.random()), 0.7 + 0.5 * r.random(), 0.5 + 0.4 * r.random(), pende + 0.5 * (r.random() - 0.5), 0.45 + 0.35 * r.random()))
    Z, chi, N = sfaccetta(X, Y, blocchi, r)
    a, sole, fessura = tinte_pietra(X, Y, Z, chi, N, m, seme)
    r = caso(seme, 1)
    y0, k = alto * (0.30 + 0.45 * r.random()), (r.random() - 0.5) * 1.1
    if m >= 12:                              # la vena di quarzo: una riga storta che attraversa i blocchi, larga e poi sottile
        riga = y0 + k * X[0] + 0.30 * (rumore(w, 1, 0.8 * m, seme + 31)[0] - 0.5)
        v = (np.abs(Y - riga[None, :]) < np.maximum(0.045 * rumore(w, 1, 0.4 * m, seme + 32)[0][None, :], 0.45 / m)) & ~fessura & (rumore(w, h, 0.6 * m, seme + 33) > 0.42)
        a = np.where(v, np.where(sole, c(LUCI, 14), c(NEUTRO, 8)), a)
    if m >= 17:                              # i mezzi fori delle mine: la strada l'hanno aperta con la dinamite
        for i in range(2):
            r = caso(seme, 2, i)
            x0, y0, l = (i - 0.5) * largo * (0.30 + 0.30 * r.random()), alto * (0.22 + 0.25 * r.random()), 0.8 + 0.7 * r.random()
            x = x0 + 0.10 * (Y - y0)
            k = (np.abs(X - x) < 0.045) & (Y > y0) & (Y < y0 + l)
            a = np.where(k, np.where(X - x < -0.012, c(ASFALTO, 2), np.where(X - x > 0.022, np.where(sole, c(LUCI, 13), c(ASFALTO, 13)), np.where(sole, c(TERRA, 7), c(ASFALTO, 7)))), a)
    # la ruggine e l'umido che colano dalle fessure
    cola = rumore(w, 1, max(1.5, 0.16 * m), seme + 41)[0][None, :] * 0.7 + rumore(w, h, max(2, 0.7 * m), seme + 42) * 0.5
    a = np.where((cola > 0.92) & ~sole & (a // 16 != SISTEMA) & (Y > 0.6), np.where((xx + yy) % 2 == 0, c(ASFALTO, 4), a), a)
    prof = rumore(w, 1, 0.9 * m, seme)[0] * 0.8 + rumore(w, 1, 0.22 * m, seme + 1)[0] * 0.28
    # il profilo segue i blocchi: a gradoni, non a onda
    gradone = np.round((alto * (0.80 + 0.28 * prof)) / 0.34) * 0.34
    gradone = nd.grey_closing(nd.grey_opening(gradone, max(1, int(1.05 * m)), mode="nearest"), max(1, int(0.60 * m)), mode="nearest")          # niente guglie né tacche strette
    gradone = gradone + 0.10 * (rumore(w, 1, max(1.5, 0.14 * m), seme + 2)[0] - 0.5)
    cima = (gradone * (1 - np.clip((np.abs(X[0]) - largo * 0.36) / (largo * 0.16), 0, 1) ** 2 * 0.75))[None, :]
    # in cima: humus, muschio e aghi di pino che traboccano a ciocche, non a tenda
    ciocca = rumore(w, 1, max(2, 0.34 * m), seme + 5)[0] * 0.7 + rumore(w, 1, max(1.5, 0.09 * m), seme + 6)[0] * 0.45
    frangia = (0.07 + 0.62 * np.clip(ciocca - 0.42, 0, 1) ** 1.2 + 0.06 * rumore(w, 1, max(1.2, 0.035 * m), seme + 17)[0])[None, :]
    muschio = (rumore(w, 1, max(3, 1.1 * m), seme + 7)[0] > 0.44)[None, :]
    suolo = Y > cima - frangia
    dentro_f = np.clip((cima - Y) / np.maximum(frangia, 0.05), 0, 1)                    # 0 sul ciglio, 1 sulla punta della ciocca
    te = 7.4 - 5.6 * dentro_f + 3.0 * (rumore(w, h, max(1.5, 0.05 * m), seme + 8) - 0.5) + 2.0 * (rumore(w, 1, max(1.2, 0.04 * m), seme + 18)[0][None, :] - 0.5)
    a = np.where(suolo, np.where(np.broadcast_to(muschio, (h, w)), MUSCHIO[np.clip(gradini(te, 1), 0, len(MUSCHIO) - 1)], LETTIERA[np.clip(gradini(te - 0.6, 1), 0, len(LETTIERA) - 1)]), a)
    # cuscini di muschio sulle mensole all'ombra
    mensola = nd.uniform_filter(((N[1] > 0.55) & ~suolo).astype(np.float32), max(3, int(0.10 * m))) > 0.30
    k = mensola & (rumore(w, h, max(2, 0.35 * m), seme + 12) > 0.60) & ~suolo
    k = nd.binary_opening(k, np.ones((1, max(1, int(0.34 * m))), bool))                 # solo strisce coricate, mai bolli tondi
    a = np.where(k, MUSCHIO[np.clip(gradini(3.6 + 3.0 * rumore(w, h, max(1.5, 0.08 * m), seme + 13) + 1.6 * sole, 1), 0, len(MUSCHIO) - 1)], a)
    f.metti(a)
    # la radice che pende dal ciglio
    r = caso(seme, 3)
    x0, l = (r.random() - 0.5) * largo * 0.5, alto * (0.25 + 0.2 * r.random())
    y0 = float(cima[0, int(np.clip(round(f.p(x0, 0)[0]), 0, w - 1))])
    for i in range(3 if m > 8 else 1):
        prec = (x0 + 0.12 * (i - 1), y0 - 0.05)
        ll = l * (1 - 0.32 * i)
        for k in range(1, 9):
            q = k / 8
            p = (x0 + 0.12 * (i - 1) + 0.26 * sin(q * 4.2 + i * 2) * q + 0.22 * (i - 1) * q, y0 - 0.05 - ll * q)
            f.linea(*prec, *p, c(TERRA, 1), max(1, 0.085 * m * (1 - 0.8 * q)))
            f.linea(prec[0] + 0.02, prec[1], p[0] + 0.02, p[1], c(TERRA, 6 if i % 2 else 8), max(1, 0.03 * m * (1 - 0.6 * q))) if m > 8 else None
            prec = p
    a = f.arr()
    # il piede: ghiaia e massi caduti; i fianchi spezzati a gradini
    base = (0.50 * rumore(w, 1, max(2, 0.7 * m), seme + 14)[0] + 0.24 * rumore(w, 1, max(1.5, 0.15 * m), seme + 15)[0] - 0.02)[None, :]
    fianco = largo / 2 - 0.16 - (0.6 * rumore(1, h, max(2, 0.6 * m), seme + 9) + 0.3 * rumore(1, h, max(1.5, 0.18 * m), seme + 10))
    sassi = rumore(w, h, max(1.5, 0.10 * m), seme + 11)
    a = np.where(Y < base * 0.72, np.where(sassi > 0.78, c(TERRA, 5), np.where(sassi < 0.20, c(ASFALTO, 1), np.where(sassi > 0.60, c(TERRA, 4), c(TERRA, 2)))), a)
    r = caso(seme, 4)
    pietre = sorted(((r.random() - 0.5) * largo * 0.94, (0.02 + 0.44 * r.random() ** 1.5), 0.05 + 0.15 * r.random() ** 2, r.random()) for _ in range(46))
    for px, py, R, q in sorted(pietre, key=lambda v: -v[1]):          # il pietrame franato: prima quello in alto, sotto la parete
        dx, dy = (X - px) / R, (Y - py) / (R * 0.78)
        sasso = np.maximum(np.abs(dx * 0.92 + dy * (0.3 * q)), np.abs(dy)) * 0.72 + 0.42 * np.hypot(dx, dy)
        if R * m < 1.2:
            a = np.where(sasso < 1.0, c(ASFALTO, 9 + 4 * q), a)
            continue
        colore = np.where(dy > 0.30, c(LUCI, 10 + 2 * q) if q > 0.45 else c(NEUTRO, 8), np.where(dx > 0.25, c(TERRA, 8) if q > 0.6 else c(ASFALTO, 12), c(ASFALTO, 9) if q > 0.4 else c(NUVOLE, 2)))
        a = np.where(sasso < 1.0, np.where((dy < -0.45) | (sasso > 1.0 - 0.9 / (R * m)) & (dx + dy < 0), c(ASFALTO, 2), colore), a)
    if acqua is not None:
        a = cascatella(a, X, Y, cima, m, seme, acqua)
    a = np.where((Y > cima) | (Y < -0.12) | (np.abs(X) > fianco), 0, a)
    f.metti(a)
    r, pieno = caso(seme, 5), a > 0
    for i in range(int(largo * 7)):          # aghi e steli che escono dal profilo
        x = (r.random() - 0.5) * largo * 0.92
        k = int(np.clip(round(f.p(x, 0)[0]), 0, w - 1))
        y = float(cima[0, k])
        verde = bool(muschio[0, k])
        if not pieno[int(np.clip(round(f.p(0, y - 0.10)[1]), 0, h - 1)), k]:
            continue
        f.linea(x, y - 0.08, x + 0.16 * (r.random() - 0.4), y + 0.06 + 0.16 * r.random(), c(VERDE, 4 + 6 * r.random()) if verde else c(TERRA, 4 + 6 * r.random()), 1)
    a = f.arr()
    s = np.pad(a > 0, 1)
    a = np.where((a > 0) & ~s[1:-1, :-2], c(ASFALTO, 1), a)
    f.metti(pulisci(a))
    return f


def cascatella(a, X, Y, cima, m, seme, t):
    """Il filo d'acqua: scende, rimbalza su due mensole, si apre in fondo. `t`, da 0 a 2: le righe chiare scorrono in giù."""
    h, w = a.shape
    alto = float(cima[0, w // 2])
    salti = (alto + 0.2, alto * 0.70, alto * 0.36, 0.0)
    xc, largo = np.zeros((h, 1)), np.zeros((h, 1))
    for i, (su, giu) in enumerate(zip(salti, salti[1:])):
        k = (Y[:, 0] <= su) & (Y[:, 0] > giu)
        q = np.clip((su - Y[:, 0]) / (su - giu), 0, 1)
        xc[k, 0], largo[k, 0] = ((0.10, -0.12, 0.16)[i] + (-0.10, 0.12, 0.05)[i] * q)[k], ((0.10, 0.15, 0.20)[i] + (0.07, 0.10, 0.22)[i] * q ** 1.5)[k]
    xc += 0.05 * (rumore(1, h, max(2, 0.3 * m), seme + 51) - 0.5)
    u = (X - xc) / np.maximum(largo, 0.6 / m)
    # la roccia bagnata attorno: più scura e fredda
    umido = (np.abs(X - xc) < largo + 0.16 + 0.34 * rumore(w, h, max(2, 0.3 * m), seme + 52)) & (Y < cima)
    freddo = np.where(PAL[a].astype(int).sum(2) > 330, c(MARE, 6), np.where(PAL[a].astype(int).sum(2) > 220, c(MARE, 3), np.where(PAL[a].astype(int).sum(2) > 110, c(MARE, 1), c(ASFALTO, 1))))
    a = np.where(umido, freddo, a)
    dentro = (np.abs(u) < 1) & (Y < cima + 0.02)
    colonne = rumore(w, 1, max(1.2, 0.045 * m), seme + 53)[0][None, :]
    periodo = 0.84
    fase = ((Y + periodo * t / 3 + 2.2 * colonne) % periodo) / periodo
    tono = 8.0 + 3.4 * u * 0.5 + 3.6 * (fase < 0.34) + 2.0 * (colonne > 0.62) - 2.2 * (fase > 0.80)
    a = np.where(dentro, np.array([c(MARE, v) for v in range(16)], np.uint8)[np.clip(gradini(tono, 2), 5, 15)], a)
    r = np.random.default_rng(seme + 60 + t)
    for i, y in enumerate(salti[1:]):        # la schiuma dove batte
        cx = (0.0, 0.0, 0.21)[i]
        for _ in range(int((10, 14, 34)[i])):
            an, d = r.random() * pi, (0.10, 0.16, 0.42)[i] * (0.4 + r.random())
            px, py, R = cx + d * cos(an) * 1.2, y + 0.03 + d * sin(an) * (0.7 if i < 2 else 0.42), max(0.022 + 0.030 * r.random(), 0.5 / m)
            a[(X - px) ** 2 + (Y - py) ** 2 < R * R] = c(MARE, 13) if r.random() < 0.6 else c(MARE, 10)
    pozza = (np.abs(X - 0.21) < 0.85 + 0.15 * np.sin(Y * 40 + t * 2)) & (Y < 0.09) & (Y > -0.10)
    a = np.where(pozza, np.where((X * 7 + Y * 31 + t * 0.9) % 2.4 < 0.7, c(MARE, 11), np.where((X * 5 - Y * 23 + t) % 2 < 0.8, c(MARE, 7), c(MARE, 3))), a)
    return a


def masso(m, seme, alto, largo=None):
    """Un masso staccato dalla parete: le stesse facce, il muschio in testa, l'ombra a terra."""
    largo = largo or alto * 1.35
    f = Foglio(largo * 1.62 + 0.3, alto + 0.35, m)
    r = np.random.default_rng(seme)
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    for giro, (p, q) in enumerate(((0.42, 0.10), (0.13, 0.045))):       # le facce non sono tagliate da un gioielliere: spigoli storti e scheggiati
        X = X + q * alto * (rumore(f.w, f.h, max(1.5, p * alto * m), seme + 31 + giro) - 0.5)
        Y = Y + q * alto * (rumore(f.w, f.h, max(1.5, p * alto * m), seme + 41 + giro) - 0.5)
    n = 11
    piani = []
    for i in range(n):                       # il contorno: un poligono storto di piani ripidi
        an = 2 * pi * (i + 0.6 * r.random()) / n
        k = 1.0 + 1.4 * r.random()
        giu = 1.0 + 0.45 * max(0.0, -sin(an))                      # sotto è interrato: il piede resta largo
        piani.append((k * cos(an), k * sin(an), k * (0.42 + 0.09 * r.random()) * giu * hypot(largo * cos(an), alto * sin(an))))
    for i in range(13):                      # e il davanti a facce
        an = 2 * pi * r.random()
        k = 0.25 + 0.65 * r.random()
        piani.append((k * cos(an), k * sin(an), (0.24 + 0.10 * r.random()) * alto + k * 0.20 * largo))
    v = Y - alto * 0.47
    alt = np.stack([d - gx * X - gy * v for gx, gy, d in piani])
    j, Z = alt.argmin(0), alt.min(0)
    gx, gy = np.array([p[0] for p in piani])[j], np.array([p[1] for p in piani])[j]
    nz = 1 / np.sqrt(1 + gx * gx + gy * gy)
    dentro = (Z > 0) & (Y > -0.02 - 0.05 * (rumore(f.w, 1, max(2, 0.2 * m), seme + 4)[0][None, :]))
    a, sole, _ = tinte_pietra(X, Y, Z, np.zeros(Z.shape, int), (gx * nz, gy * nz, nz), m, seme, 1.0 if seme % 2 else 0.0, 1.6)
    if m >= 24:
        crepa = np.zeros(X.shape, bool)      # la crepa: una spezzata che scende a scatti, con un ramo
        for x, y, an, passi in ((0.10 * largo, 0.93 * alto, -1.75, 7), (0.13 * largo, 0.62 * alto, -0.75, 3)):
            for _ in range(passi):
                an2, l = an + (r.random() - 0.5) * 1.5, alto * (0.06 + 0.07 * r.random())
                x1, y1 = x + l * cos(an2), y + l * sin(an2)
                t = np.clip(((X - x) * (x1 - x) + (Y - y) * (y1 - y)) / (l * l), 0, 1)
                crepa |= np.hypot(X - x - t * (x1 - x), Y - y - t * (y1 - y)) < 0.55 / m
                x, y = x1, y1
        a = np.where(crepa, c(ASFALTO, 1), a)
    vetta = np.where(dentro, Y, -9).max(0)[None, :]
    k = (Y > vetta - 0.05 * alto - 0.16 * alto * rumore(f.w, 1, max(2, 0.13 * m), seme + 6)[0][None, :]) & (gy > 0.2) & (rumore(f.w, f.h, max(2, 0.3 * alto * m), seme + 7) > 0.42)
    a = np.where(k, MUSCHIO[np.clip(gradini(3.4 + 4.0 * sole + 2.4 * rumore(f.w, f.h, max(1.5, 0.06 * m), seme + 8), 1), 0, len(MUSCHIO) - 1)], a)
    a = np.where(dentro, a, 0)
    if m >= 17:                              # ghiaia e aghi raccolti al piede
        for i in range(12):
            x, R = (r.random() - 0.5) * largo * 0.95, (0.022 + 0.035 * r.random()) * alto + 0.012
            dx, dy = (X - x) / R, (Y - R * 0.35) / (R * 0.75)
            sasso = np.maximum(np.abs(dx * 0.92 + dy * 0.2), np.abs(dy)) * 0.72 + 0.42 * np.hypot(dx, dy)
            colore = np.where(dy > 0.25, c(LUCI, 10) if i % 2 else c(NEUTRO, 8), np.where(dx > 0.25, c(TERRA, 8) if i % 3 == 0 else c(ASFALTO, 12), c(ASFALTO, 8)))
            a = np.where(sasso < 1, np.where((sasso > 1 - 0.9 / max(1.5, R * m)) & (dy < 0.2), c(ASFALTO, 2), colore), a)
            dentro = dentro | (sasso < 1)
    a = pulisci(P.bordo(a, c(ASFALTO, 1)))
    ombra = ((X + 0.12 * largo) / (0.62 * largo)) ** 2 + ((Y + 0.01) / max(0.07 * alto, 1.2 / m)) ** 2 < 1
    a = np.where((a == 0) & ombra, OMBRA, a)
    f.metti(a)
    return f



# ------------------------------------------------------------------------------------------------------------------------- la strada

def fusto(m, asse, R, H, C, veste, giro=0.0, bozzi=(), larga=1.2, alta=1.2, sotto=0.2):
    """Un cilindro visto da qualunque parte: per ogni pixel il punto che si vede, la sua normale, quanto è girato attorno all'asse. `veste` decide materia e tono."""
    f = Foglio(larga, alta, m, sotto)
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    x, y = (xx - f.ax) / m - C[0], (f.ay - yy) / m - C[1]
    a = np.array(asse, float) / np.linalg.norm(asse)
    A = 1 - a[2] ** 2
    p = x * a[0] + y * a[1]
    B, D = -2 * a[2] * p, x * x + y * y - p * p - R * R
    disc = B * B - 4 * A * D
    z = (-B + np.sqrt(np.maximum(disc, 0))) / (2 * A)
    s = p + z * a[2]
    mantello = (disc > 0) & (np.abs(s) <= H)
    zc = (H - p) / a[2] if a[2] > 1e-6 else np.full(p.shape, 9.0)
    r2 = x * x + y * y + zc * zc - H * H
    tappo = (r2 < R * R) & (a[2] > 1e-6)
    z, s = np.where(tappo, zc, z), np.where(tappo, H, s)
    n = np.stack([x - s * a[0], y - s * a[1], z - s * a[2]]) / R
    e1 = np.cross(a, (0.0, 0.0, 1.0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(a, e1)
    phi = np.arctan2(np.tensordot(e2, n, 1), np.tensordot(e1, n, 1)) + giro
    raggio = np.sqrt(np.clip(r2, 0, None)) / R
    nn = np.where(tappo, a[:, None, None], n)
    for fi, si, l, quanto in bozzi:          # le ammaccature piegano la normale
        d = (phi - fi + pi) % (2 * pi) - pi
        g = quanto * np.exp(-((d * R / l) ** 2 + ((s - si) / l) ** 2)) * ~tappo
        tang = np.cos(phi - giro + pi / 2) * e1[:, None, None] + np.sin(phi - giro + pi / 2) * e2[:, None, None]
        nn = nn + g * d * R / l * tang + g * (s - si) / l * a[:, None, None]
    nn = nn / np.linalg.norm(nn, axis=0)
    luce = np.clip(nn[0] * SOLE[0] + nn[1] * SOLE[1] + nn[2] * SOLE[2], -0.2, 1)
    im = veste(x, y, s / H, (phi + pi) % (2 * pi) - pi, raggio, tappo, luce, m)
    im = np.where(mantello | tappo, im, 0)
    return f, im, tappo


BOZZI = ((1.9, 0.10, 0.11, 0.9), (-0.7, -0.22, 0.09, 1.0), (0.6, 0.28, 0.08, 0.8), (2.9, -0.05, 0.12, 0.9), (-2.2, 0.20, 0.10, 0.9))


def veste_barile(x, y, s, phi, raggio, tappo, luce, m):
    """Rosso con due fasce bianche, i cerchi di rinforzo, i bordi arrugginiti, il coperchio con i due tappi."""
    fascia = ((np.abs(s) > 0.16) & (np.abs(s) < 0.52))
    t = 1.0 + 5.2 * luce
    cerchio = np.abs(np.abs(s) - 0.34) * 0.44 * m
    if m > 20:
        t = t + 1.3 * ((cerchio < 1.6) & (np.sign(s) * (np.abs(s) - 0.34) >= 0)) - 1.3 * ((cerchio < 1.6) & (np.sign(s) * (np.abs(s) - 0.34) < 0))
    sporco = rumore(x.shape[1], x.shape[0], max(1.5, 0.05 * m), 5)
    a = np.where(fascia, BIANCO[np.clip(gradini(t * 1.35 - 0.6 - 0.7 * (sporco > 0.72), 1), 0, 9)], ROSSO[np.clip(gradini(t - 0.6 * (sporco > 0.75), 1), 0, 7)])
    orlo = (np.abs(s) > 1 - 1.5 / (0.44 * m)) & ~tappo
    a = np.where(orlo, np.where(luce > 0.62, c(LUCI, 5), np.where(luce > 0.25, c(LUCI, 1), c(TERRA, 0))), a)
    if m > 30:
        a = np.where((np.abs(np.abs(s) - 0.94) < 0.05) & (sporco > 0.60), np.where(luce > 0.5, c(TERRA, 8), c(TERRA, 4)), a)
        graffio = (np.abs(phi - 0.4 - 0.5 * s) < 0.02) & (np.abs(s + 0.05) < 0.10) | (np.abs(phi + 1.4 + 0.8 * s) < 0.02) & (np.abs(s - 0.72) < 0.10)
        a = np.where(graffio, c(CROMO, 9), a)
    if tappo.any():
        X, Y = raggio * np.cos(phi), raggio * np.sin(phi)
        t = 2.6 + 3.0 * luce + 0.6 * (raggio < 0.80) - 1.8 * (np.abs(raggio - 0.84) < 0.05)
        b = ROSSO[np.clip(gradini(t, 1), 0, 7)]
        b = np.where(raggio > 0.93, np.where(luce > 0.4, c(LUCI, 5), c(LUCI, 3)), b)
        for tx, ty, tr in ((0.55, 0.0, 0.16), (-0.58, 0.05, 0.10)):
            d = np.hypot(X - tx, Y - ty)
            b = np.where(d < tr, np.where(d < tr * 0.6, c(ASFALTO, 3), c(CROMO, 9)), b)
        a = np.where(tappo, b, a)
    return a


def contorna(a, dove=None, scura=c(LUCI, 0)):
    return np.where(dove, P.bordo(a, scura), a) if dove is not None else P.bordo(a, scura)


def ombra_a_terra(a, f, m, x, rx, ry, y=0.0):
    """L'ombra dell'indice 1, solo dove non c'è già il disegno: il sole è davanti a destra, quindi cade verso chi guarda e a sinistra."""
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    return np.where((a == 0) & (((X - x) / rx) ** 2 + ((Y - y) / max(ry, 0.9 / m)) ** 2 < 1), OMBRA, a)


INCLINA = 0.16                               # quanto si guarda dall'alto, in radianti


def barile_piccolo(f, m, steso):
    """Sotto i nove pixel al metro il contorno se lo mangerebbe: cinque fasce piene, il lato in ombra e quello al sole."""
    w, h = max(2, round(0.58 * m)), max(3, round(0.88 * m))
    if steso:
        w, h = h, w
    a = f.arr()
    x0 = round(f.ax - w / 2)
    for j in range(h):
        for i in range(w):
            q = (i + 0.5) / w if steso else (j + 0.5) / h
            fascia = 0.28 < q < 0.44 or 0.62 < q < 0.80
            u = 1 - (j + 0.5) / h if steso else (i + 0.5) / w
            t = 0 if u < 0.34 else 2 if u > 0.72 else 1
            a[f.ay - h + 1 + j, x0 + i] = (c(NEUTRO, 8), c(NEUTRO, 12), c(NEUTRO, 14))[t] if fascia else (c(LUCI, 1), c(LUCI, 3), c(SISTEMA, 7))[t]
    if steso:
        a[f.ay - h + 1 : f.ay + 1, x0 + w - 1] = c(LUCI, 6)
    f.metti(ombra_a_terra(a, f, m, -0.18, 0.46 + 0.1 * steso, 0.08, -0.03))
    return f


def barile(m, _=0):
    if m < 9:
        return barile_piccolo(Foglio(1.6, 1.1, m, 0.35), m, False)
    f, a, _ = fusto(m, (0, cos(INCLINA), sin(INCLINA)), 0.29, 0.44, (0, 0.44 * cos(INCLINA)), veste_barile, 0.0, BOZZI, 1.5, 1.05)
    a = pulisci(contorna(a))
    f.metti(ombra_a_terra(a, f, m, -0.20, 0.44, 0.085, -0.03))
    return f


def barile_giu(m, k):
    """Rovesciato, che rotola: quattro quarti di giro. Girano i bozzi, i graffi, la scritta e i tappi del coperchio."""
    if m < 5:
        return barile_piccolo(Foglio(1.8, 0.95, m, 0.35), m, True)
    g = 0.42
    ax = (cos(g), -sin(g) * sin(INCLINA), sin(g) * cos(INCLINA))
    def veste(x, y, s, phi, raggio, tappo, luce, m):
        a = veste_barile(x, y, s, phi, raggio, tappo, luce, m)
        d = (phi - 0.9 + pi) % (2 * pi) - pi      # una pezza di vernice bianca scrostata e la ruggine: si vedono passare
        if m > 5:
            a = np.where(~tappo & (np.abs(d) < 0.34) & (np.abs(s) < 0.13), BIANCO[np.clip(gradini(1.6 + 6 * luce, 1), 0, 9)], a)
            e = (phi + 1.9 + pi) % (2 * pi) - pi
            a = np.where(~tappo & ((e / 0.5) ** 2 + ((s - 0.74) / 0.16) ** 2 < 1), np.where(luce > 0.45, c(TERRA, 7), c(TERRA, 3)), a)
            a = np.where(~tappo & ((e / 0.4) ** 2 + ((s + 0.72) / 0.13) ** 2 < 1), np.where(luce > 0.45, c(TERRA, 8), c(TERRA, 4)), a)
        return a
    f, a, _ = fusto(m, ax, 0.29, 0.44, (0, 0.285), veste, -k * pi / 2, BOZZI, 1.6, 0.85)
    a = pulisci(contorna(a)) if m > 9 else a
    f.metti(ombra_a_terra(a, f, m, -0.12, 0.60, 0.075, -0.01))
    return f


def paletto(m, _=0):
    f = Foglio(0.7, 1.15, m)
    f.rett(-0.055, 0, 0.055, 0.98, c(NEUTRO, 9), 1), f.rett(-0.055, 0, -0.02, 0.98, c(ASFALTO, 12), 1), f.rett(0.025, 0, 0.055, 0.98, c(NEUTRO, 14), 1)
    f.rett(-0.055, 0, 0.055, 0.12, c(ASFALTO, 11)), f.rett(0.025, 0, 0.055, 0.10, c(NEUTRO, 9))          # gli schizzi di fango
    f.poli([(-0.055, 0.78), (-0.055, 0.98), (0.0, 1.02), (0.055, 0.98), (0.055, 0.78)], c(LUCI, 2)), f.rett(0.020, 0.78, 0.055, 0.98, c(LUCI, 4))
    if m > 20:
        f.linea(-0.055, 0.985, 0.0, 1.02, c(LUCI, 3), 1), f.linea(0.0, 1.02, 0.055, 0.985, c(LUCI, 5), 1)
        f.linea(-0.01, 0.16, -0.01, 0.52, c(ASFALTO, 13), 1), f.linea(0.012, 0.40, 0.012, 0.72, c(NEUTRO, 11), 1)
    f.tondo(0, 0.66, 0.042, c(SISTEMA, 6)), f.tondo(0, 0.66, 0.032, c(PAGLIA, 10)), f.tondo(0.008, 0.668, 0.016, c(LUCI, 15))
    if m > 12:
        for i in range(5):                   # l'erba al piede
            f.linea(-0.12 + 0.055 * i, 0, -0.16 + 0.08 * i, 0.10 + 0.05 * (i % 2), c(VERDE if i % 2 else PAGLIA, 5 + i), 1)
    a = f.arr()
    f.metti(P.bordo(a, c(ASFALTO, 4)) if m > 30 else a)
    return f


def palo_di_legno(f, x, y1, s=0.055):
    f.rett(x - s, 0, x + s, y1, c(TERRA, 2), 1), f.rett(x - s * 0.2, 0, x + s, y1, c(TERRA, 4), 1), f.rett(x + s * 0.55, 0, x + s, y1, c(TERRA, 8), 1)
    if f.m > 40:
        for i in range(int(y1 * 3)):
            y = 0.15 + i / 3 + 0.1 * (i % 2)
            f.linea(x - s * 0.5 + 0.02 * (i % 3), y, x - s * 0.5 + 0.02 * (i % 3), y + 0.16, c(TERRA, 1), 1)


def logorio(f, X0, Y0, X1, Y1, seme, colpi=2):
    """Quello che la montagna fa ai cartelli: buchi di pallettoni con l'orlo di ruggine, colature, bulloni."""
    if f.m < 30:
        return
    r = np.random.default_rng(seme)
    for _ in range(60):
        x, y = X0 + (X1 - X0) * r.random(), Y0 + (Y1 - Y0) * r.random()
        u, v = (int(round(t)) for t in f.p(x, y))
        k = int(0.075 * f.m) + 1             # mai sopra una lettera: solo dove la lamiera è tutta di un colore
        if colpi == 0 or len(np.unique(f.arr()[max(0, v - k) : v + k + 1, max(0, u - k) : u + k + 1])) > 1:
            continue
        colpi -= 1
        f.tondo(x, y, 0.034, c(TERRA, 6)), f.tondo(x, y, 0.020, c(SISTEMA, 6)), f.linea(x, y - 0.04, x, y - 0.10 - 0.08 * r.random(), c(TERRA, 7), 1)


def righello(f, testo, x, y, alta, col):
    """Come `scritta`, ma da lontano, quando le lettere non ci stanno più, restano i segni delle parole."""
    k = 5.4 / (alta * f.m)
    if k <= 1:
        return f.scritta(testo, x, y, alta, col)
    if f.m < 11:
        return
    larga, u = alta * 0.80 * len(testo), -alta * 0.40 * len(testo)
    for parola in testo.split():
        l = alta * 0.80 * len(parola)
        f.rett(x + u, y + alta * 0.25, x + u + l - alta * 0.15, y + alta * 0.80, col, 1)
        u += l + alta * 0.80


def rombo(m, disegna, seme=1, y=2.35, q=0.66, alto=3.3):
    """Un rombo giallo su palo di legno: l'orlo nero, il filo del sole in alto a destra."""
    f = Foglio(1.7, alto, m)
    palo_di_legno(f, 0, y - 0.2)
    f.poli([(0, y - q), (q, y), (0, y + q), (-q, y)], c(SISTEMA, 6))
    q -= 0.045
    f.poli([(0, y - q), (q, y), (0, y + q), (-q, y)], c(PAGLIA, 11))
    f.poli([(0, y - q), (-q, y), (-q + 0.10, y), (0, y - q + 0.10)], c(PAGLIA, 9)), f.poli([(0, y + q), (q, y), (q - 0.07, y), (0, y + q - 0.07)], c(PAGLIA, 14))
    if m > 24:
        q -= 0.075
        for a, b_ in (((0, y - q), (q, y)), ((q, y), (0, y + q)), ((0, y + q), (-q, y)), ((-q, y), (0, y - q))):
            f.linea(*a, *b_, c(SISTEMA, 6), max(1, 0.022 * m))
    disegna(f, y)
    if m > 30:
        for d in (-1, 1):
            f.tondo(0, y + d * 0.47, 0.022, c(CROMO, 5)), f.tondo(0.006, y + d * 0.47 + 0.006, 0.010, c(CROMO, 13))
    logorio(f, -0.42, y - 0.36, 0.42, y + 0.36, seme, 2)
    return f


def tornante(m, verso):
    """La freccia a forcina: sale, gira e torna indietro."""
    nero = c(SISTEMA, 6)
    def segno(f, y):
        s, l = verso, max(1, 0.105 * m)
        f.linea(-0.17 * s, y - 0.32, -0.17 * s, y + 0.08, nero, l)
        prec = (-0.17 * s, y + 0.06)
        for i in range(1, 11):
            an = pi - pi * i / 10
            p = (0.17 * cos(an) * s, y + 0.06 + 0.17 * sin(an))
            f.linea(*prec, *p, nero, l)
            if m > 12:
                f.tondo(*p, 0.050, nero)
            prec = p
        f.linea(0.17 * s, y + 0.08, 0.17 * s, y - 0.06, nero, l)
        f.poli([(0.17 * s, y - 0.27), (0.17 * s - 0.15, y - 0.04), (0.17 * s + 0.15, y - 0.04)], nero)
    return rombo(m, segno, 4 + verso)


def pendenza(m, _=0):
    """La sagoma del camion in discesa, la percentuale, e sotto il consiglio."""
    nero = c(SISTEMA, 6)
    def segno(f, y):
        f.poli([(-0.36, y - 0.02), (0.36, y - 0.20), (0.36, y - 0.24), (-0.36, y - 0.24)], nero)
        def g(u, v):                         # il camion segue la discesa
            return u, y - 0.075 - 0.25 * u + v
        f.poli([g(-0.27, 0.05), g(-0.27, 0.25), g(0.08, 0.25), g(0.08, 0.05)], nero), f.poli([g(0.10, 0.05), g(0.10, 0.20), g(0.16, 0.20), g(0.21, 0.12), g(0.27, 0.11), g(0.27, 0.05)], nero)
        for u in (-0.20, -0.09, 0.20):
            f.tondo(*g(u, 0.035), 0.045, nero), f.tondo(*g(u, 0.035), 0.016, c(PAGLIA, 11)) if m > 20 else None
        if m > 20:
            f.poli([g(0.125, 0.12), g(0.125, 0.175), g(0.155, 0.175), g(0.185, 0.12)], c(PAGLIA, 11))
        f.scritta("7%", 0.0, y + 0.22, 0.17, nero)
    f = rombo(m, segno, 9, 2.55, 0.66, 3.5)
    f.rett(-0.56, 1.16, 0.56, 1.78, nero), f.rett(-0.525, 1.195, 0.525, 1.745, c(PAGLIA, 11)), f.rett(-0.525, 1.705, 0.525, 1.745, c(PAGLIA, 14))
    righello(f, "USE LOW", 0, 1.505, 0.16, nero), righello(f, "GEAR", 0, 1.265, 0.16, nero)
    return f


def frana(m, _=0):
    def segno(f, y):
        righello(f, "SLIDE", 0, y + 0.035, 0.165, c(SISTEMA, 6)), righello(f, "AREA", 0, y - 0.20, 0.165, c(SISTEMA, 6))
    return rombo(m, segno, 15)


def quota(m, piedi):
    """Il cartello verde della quota, con l'orlo bianco; in alto, gli adesivi di chi è passato."""
    f = Foglio(2.7, 2.6, m)
    for x in (-0.78, 0.78):
        palo_di_legno(f, x, 2.2)
    f.rett(-1.15, 1.16, 1.15, 2.28, c(SISTEMA, 6)), f.rett(-1.12, 1.19, 1.12, 2.25, c(CIPRESSO, 5)), f.rett(-1.12, 2.02, 1.12, 2.25, c(CIPRESSO, 6)), f.rett(-1.12, 1.19, 1.12, 1.27, c(CIPRESSO, 4))
    if m > 10:
        for a, b_, d, e in ((-1.07, 1.24, 1.07, 1.265), (-1.07, 2.175, 1.07, 2.20), (-1.07, 1.24, -1.045, 2.20), (1.045, 1.24, 1.07, 2.20)):
            f.rett(a, b_, d, e, c(NEUTRO, 12))
    righello(f, "ELEVATION", 0, 1.80, 0.25, c(NEUTRO, 13)), righello(f, f"{piedi} FT", 0, 1.36, 0.32, c(NEUTRO, 14))
    f.linea(-1.12, 2.265, 1.13, 2.265, c(PAGLIA, 12), 1), f.linea(1.135, 1.2, 1.135, 2.26, c(PAGLIA, 11), 1)
    if m > 40:
        f.tondo(-0.985, 1.33, 0.055, c(LUCI, 3)), f.tondo(-0.985, 1.33, 0.030, c(PAGLIA, 12)), f.rett(0.90, 2.045, 1.03, 2.135, c(MARE, 9)), f.rett(0.915, 2.07, 1.015, 2.095, c(LUCI, 3))
    logorio(f, -1.0, 1.3, 1.0, 2.1, piedi, 2)
    return f


def assi(f, x0, y0, x1, y1, n, seme, tono=5):
    """Un tavolato: ogni asse ha il suo tono, il giunto scuro sotto, il filo chiaro sopra, le venature."""
    r = np.random.default_rng(seme)
    a = (y1 - y0) / n
    for i in range(n):
        y, t = y0 + i * a, tono + 1.6 * (r.random() - 0.5)
        f.rett(x0, y, x1, y + a, c(TERRA, t)), f.rett(x0, y, x1, y + a * 0.12, c(TERRA, 1)), f.rett(x0, y + a * 0.86, x1, y + a, c(TERRA, t + 2))
        if f.m > 30:
            for _ in range(int((x1 - x0) * 5)):
                x, l, v = x0 + (x1 - x0) * r.random(), 0.12 + 0.3 * r.random(), y + a * (0.2 + 0.6 * r.random())
                f.linea(x, v, min(x1 - 0.02, x + l), v, c(TERRA, t - 1.6), 1)


def tronco_dritto(f, x0, y0, x1, y1, s, t=0):
    """Un tronco scortecciato, dritto o steso: buio, corpo, luce, e le teste tagliate."""
    if abs(x1 - x0) < abs(y1 - y0):
        f.rett(x0 - s, y0, x0 + s, y1, c(TERRA, 1 + t), 1), f.rett(x0 - s * 0.45, y0, x0 + s, y1, c(TERRA, 3 + t), 1), f.rett(x0 + s * 0.15, y0, x0 + s * 0.9, y1, c(TERRA, 5 + t), 1)
        f.rett(x0 + s * 0.62, y0, x0 + s, y1, c(TERRA, 9 + t), 1)
    else:
        f.rett(x0, y0 - s, x1, y0 + s, c(TERRA, 1 + t), 1), f.rett(x0, y0 - s * 0.45, x1, y0 + s, c(TERRA, 3 + t), 1), f.rett(x0, y0 + s * 0.10, x1, y0 + s * 0.9, c(TERRA, 6 + t), 1)
        f.rett(x0, y0 + s * 0.62, x1, y0 + s, c(TERRA, 9 + t), 1)


def belvedere(m, _=0):
    """Il cartello dei parchi: tavole di sequoia, la scritta gialla incisa, la freccia."""
    f = Foglio(3.5, 2.3, m)
    for x in (-1.15, 1.15):
        tronco_dritto(f, x, 0, x, 1.95, 0.11)
        f.poli([(x - 0.11, 1.95), (x, 2.05), (x + 0.11, 1.95)], c(TERRA, 6))
    f.rett(-1.46, 0.74, 1.46, 1.76, c(TERRA, 0)), assi(f, -1.42, 0.78, 1.42, 1.72, 3, 3, 4)
    f.linea(-1.42, 1.74, 1.45, 1.74, c(PAGLIA, 11), 1), f.linea(1.44, 0.78, 1.44, 1.74, c(TERRA, 10), 1)
    for dx, dy, col in ((0.018, -0.018, c(TERRA, 1)), (0, 0, c(PAGLIA, 11))):       # l'incisione: il bordo buio sotto la lettera
        f.scritta("VISTA", -0.22 + dx, 1.30 + dy, 0.30, col), f.scritta("POINT", -0.22 + dx, 0.88 + dy, 0.30, col)
        f.rett(0.76 + dx, 1.18 + dy, 1.10 + dx, 1.28 + dy, col), f.poli([(1.06 + dx, 1.05 + dy), (1.32 + dx, 1.23 + dy), (1.06 + dx, 1.41 + dy)], col)
    if m > 30:
        for x in (-1.15, 1.15):
            for y in (0.92, 1.58):
                f.tondo(x, y, 0.030, c(ASFALTO, 2)), f.tondo(x + 0.008, y + 0.008, 0.014, c(CROMO, 10))
    return f


def valico(m, piedi=2100):
    """L'insegna del valico: due tronchi interi, il trave, le tavole appese alle catene, i sassi al piede."""
    f = Foglio(5.6, 5.4, m)
    for x in (-2.2, 2.2):
        tronco_dritto(f, x, 0, x, 4.86, 0.17), f.tondo(x, 4.86, 0.17, c(TERRA, 9), 0.05), f.tondo(x, 4.86, 0.09, c(PAGLIA, 9), 0.025)
        if m > 24:
            for i in range(6):
                f.linea(x - 0.12, 0.7 + i * 0.7, x - 0.02, 0.76 + i * 0.7, c(TERRA, 1), 1), f.linea(x + 0.04, 1.0 + i * 0.6, x + 0.12, 1.03 + i * 0.6, c(TERRA, 3), 1)
    for x, d in ((-2.2, 1), (2.2, -1)):      # le saette
        for k, t in ((0.0, 1), (0.05, 5), (0.09, 8)):
            f.linea(x + d * 0.12, 3.45 + k, x + d * 0.80, 4.25 + k, c(TERRA, t), max(1, 0.10 * m * (1 - k * 8)))
    tronco_dritto(f, -2.62, 4.42, 2.62, 4.42, 0.19)
    f.tondo(-2.62, 4.42, 0.19, c(TERRA, 3)), f.tondo(2.62, 4.42, 0.19, c(PAGLIA, 8)), f.tondo(2.62, 4.42, 0.12, c(PAGLIA, 10)), f.tondo(2.62, 4.42, 0.05, c(TERRA, 6))
    if m > 16:                               # le legature di corda
        for x in (-2.2, 2.2):
            for i in range(4):
                f.linea(x - 0.21, 4.26 + i * 0.09, x + 0.21, 4.32 + i * 0.09, c(PAGLIA, 7 + i % 2 * 2), max(1, 0.035 * m))
    for x in (-1.55, 1.55):                  # le catene
        for i in range(5):
            f.tondo(x, 4.20 - i * 0.075, 0.032, c(CROMO, 8 if i % 2 else 11)) if m > 20 else f.linea(x, 3.9, x, 4.25, c(CROMO, 9), 1)
    f.rett(-1.98, 2.02, 1.98, 3.92, c(TERRA, 0)), assi(f, -1.93, 2.07, 1.93, 3.87, 5, 8, 4)
    f.linea(-1.93, 3.89, 1.96, 3.89, c(PAGLIA, 11), max(1, 0.03 * m)), f.linea(1.95, 2.05, 1.95, 3.89, c(TERRA, 10), max(1, 0.03 * m))
    for dx, dy, col in ((0.03, -0.03, c(TERRA, 1)), (0, 0, c(PAGLIA, 12))):
        f.scritta("SUMMIT", dx, 3.00 + dy, 0.66, col), f.scritta(f"{piedi} FT", dx, 2.26 + dy, 0.46, col)
    r = np.random.default_rng(5)
    for x in (-2.2, 2.2):                    # il mucchio di sassi al piede
        for i in range(11):
            a, b_ = x + (r.random() - 0.5) * 0.9, 0.05 + 0.30 * r.random() * (1 - i / 14)
            R = 0.10 + 0.09 * r.random()
            f.tondo(a, b_, R, c(ASFALTO, 3), R * 0.8), f.tondo(a + 0.01, b_ + 0.02, R * 0.85, c(ASFALTO, 9 + i % 4), R * 0.62)
            f.tondo(a + 0.04, b_ + 0.04, R * 0.5, c(LUCI, 11) if i % 3 == 0 else c(NEUTRO, 8), R * 0.34)
    a = f.arr()
    a[f.ay + 1 :] = 0
    f.metti(a)
    return f


def lingua(f, x, y, alta, larga, storta, col):
    """Una lingua di fuoco: goccia che si torce verso la punta."""
    punti = []
    for i in range(9):
        q = i / 8
        punti.append((x - larga * sin(pi * (0.18 + 0.82 * q) ** 0.8) * (1 - q * 0.35) + storta * q * q, y + alta * q))
    for i in range(8, -1, -1):
        q = i / 8
        punti.append((x + larga * sin(pi * (0.18 + 0.82 * q) ** 0.8) * (1 - q * 0.35) + storta * q * q, y + alta * q))
    f.poli(punti, col)


def fumo(f, sbuffi, toni, seme=1, sfila=0.0):
    """Una colonna di fumo: riccioli bitorzoluti uniti in un corpo solo, il lembo al sole a destra; in cima si disfa. `sbuffi`: (x, y, raggio), dal fuoco in su."""
    m, a = f.m, f.arr()
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    def corpo(dx=0.0, dy=0.0):
        tutto = np.full(X.shape, 9.0)
        for i, (x, y, r) in enumerate(sbuffi):
            an = np.arctan2(Y - y - dy, X - x - dx)
            orlo = 1 + 0.13 * np.sin(an * 5 + i * 2.1 + seme) + 0.07 * np.sin(an * 9 + i * 1.3 + seme * 2)
            tutto = np.minimum(tutto, np.hypot(X - x - dx, (Y - y - dy) * 1.12) / (r * orlo))
        return tutto
    R = sbuffi[-1][2]
    d, d1, d2 = corpo(), corpo(-0.30 * R, -0.30 * R), corpo(-0.62 * R, -0.66 * R)
    pieno, scacco = d < 1, (xx + yy) % 2 == 0
    if sfila:                                # la cima: buchi grossi, poi più niente
        alto = np.clip((Y - sbuffi[0][1]) / max(1e-6, sbuffi[-1][1] - sbuffi[0][1]), 0, 1.4)
        pieno &= rumore(f.w, f.h, max(1.5, 0.45 * R * m), seme + 3) > sfila * alto ** 2
    buio, mezzo, luce = (c(NUVOLE, t) for t in toni)
    a = np.where(pieno, np.where(d2 > 1.0, luce, np.where((d1 > 1.0) | ((d1 > 0.90) & scacco), mezzo, buio)), a)
    f.metti(a)


def torcia(m, k):
    """Un bengala: la stecca rossa a terra, la fiamma bianca e rosa, il fumo che scappa a sinistra."""
    f = Foglio(1.7, 1.25, m)
    fumo(f, [(0.10 - 0.60 * q ** 1.2 + 0.03 * sin(9 * q), 0.40 + 0.66 * q, 0.045 + 0.095 * q) for q in ((i + k / 3) / 6 for i in range(6))], (3, 6, 9), 3 + k, 0.62)
    a = f.arr()
    a = ombra_a_terra(a, f, m, -0.12, 0.42, 0.05)
    f.metti(a)
    f.linea(-0.34, 0.045, 0.06, 0.055, c(LUCI, 1), max(1, 0.055 * m)), f.linea(-0.34, 0.058, 0.06, 0.068, c(LUCI, 4), max(1, 0.020 * m))
    f.linea(-0.36, 0.045, -0.29, 0.047, c(ASFALTO, 3), max(1, 0.055 * m))
    d = (0.05, -0.04, 0.09)[k]
    lingua(f, 0.10, 0.03, (0.50, 0.58, 0.46)[k], 0.150, d - 0.05, c(LUCI, 3)), lingua(f, 0.10, 0.035, (0.36, 0.40, 0.34)[k], 0.108, d * 0.8 - 0.02, c(SISTEMA, 7))
    lingua(f, 0.10, 0.04, (0.25, 0.28, 0.24)[k], 0.075, d * 0.6, c(LUCI, 5)), lingua(f, 0.10, 0.045, 0.16, 0.048, d * 0.3, c(LUCI, 15))
    r = np.random.default_rng(70 + k)
    if m > 12:
        for i in range(9):                   # le scintille
            an, l = pi * (0.1 + 0.8 * r.random()), 0.20 + 0.32 * r.random()
            x, y = 0.10 + l * cos(an), 0.10 + l * sin(an) * 0.9
            f.linea(x, y, x + 0.03 * cos(an), y + 0.03 * sin(an), c(LUCI, 9 if i % 2 else 5), max(1, m / 60))
    return f


def fuoco(m, k):
    """Il braciere: un fusto senza coperchio, bucato in basso, con la legna che arde dentro."""
    def veste(x, y, s, phi, raggio, tappo, luce, m):
        sporco = rumore(x.shape[1], x.shape[0], max(1.5, 0.09 * m), 9)
        ferro = scala((ASFALTO, 1, 2, 4), (TERRA, 2, 3, 5, 7, 8, 10))
        t = 0.8 + 5.0 * luce + 2.6 * (sporco - 0.5) - 1.6 * (s > 0.55) * (sporco > 0.4)
        a = ferro[np.clip(gradini(t, 1), 0, len(ferro) - 1)]
        cerchio = np.abs(np.abs(s) - 0.34) * 0.44 * m
        a = np.where((cerchio < 1.4) & (m > 16), np.where(luce > 0.5, c(TERRA, 10), c(ASFALTO, 1)), a)
        u = (phi - pi / 2) * 4.2
        buco = (np.abs(((u + 0.5) % 1) - 0.5) < 0.24) & (np.abs(s + 0.62) < 0.13) | (np.abs((u % 1) - 0.5) < 0.24) & (np.abs(s + 0.12) < 0.10)
        a = np.where(buco & ~tappo, np.where((sporco + 0.13 * k) % 0.4 < 0.2, c(LUCI, 9), c(LUCI, 5)), a)
        a = np.where((s > 1 - 1.6 / (0.44 * m)) & ~tappo, np.where(luce > 0.4, c(LUCI, 9), c(TERRA, 8)), a)
        dentro = np.where(raggio > 0.90, c(TERRA, 9), np.where((sporco + 0.17 * k) % 0.5 < 0.25, c(LUCI, 5), c(LUCI, 9)))
        return np.where(tappo, dentro, a)
    f, a, tappo = fusto(m, (0, cos(INCLINA), sin(INCLINA)), 0.29, 0.44, (0, 0.44 * cos(INCLINA)), veste, 0.0, BOZZI, 1.7, 2.3)
    corpo = pulisci(contorna(a, None, c(SISTEMA, 6)))
    g = Foglio(1.7, 2.3, m, 0.2)
    r = np.random.default_rng(90 + k)
    fumo(g, [(0.05 - 0.36 * q + 0.04 * sin(8 * q), 1.38 + 0.72 * q, 0.07 + 0.10 * q) for q in ((i + k / 3) / 6 for i in range(6))], (1, 3, 6), 5 + k, 0.62)
    for x, y, s in ((-0.14, 0.92, -0.2), (0.12, 0.94, 0.25), (0.0, 0.96, 0.05)):       # i ceppi che spuntano
        g.linea(x, y - 0.1, x + s, y + 0.20, c(TERRA, 1), max(1, 0.07 * m)), g.linea(x + 0.02, y - 0.1, x + s + 0.02, y + 0.20, c(TERRA, 8), max(1, 0.02 * m))
    fiamme = [(-0.17, 0.42, 0.075), (0.16, 0.46, 0.080), (-0.05, 0.66, 0.110), (0.07, 0.55, 0.095)]
    for col, ks, kl in ((c(LUCI, 3), 1.0, 1.0), (c(TERRA, 10), 0.78, 0.80), (c(PAGLIA, 11), 0.55, 0.58), (c(PAGLIA, 14), 0.30, 0.36)):
        for i, (x, l, w) in enumerate(fiamme):
            alt = l * (0.80 + 0.36 * ((i * 2 + k * 5) % 3) / 2)
            lingua(g, x, 0.84, alt * ks, w * kl, (0.10, -0.06, 0.03)[(i + k) % 3] * ks, col)
    for i in range(12):                      # le faville
        x, y = (r.random() - 0.55) * 0.6, 1.2 + 0.85 * r.random()
        g.rett(x, y, x + 0.02, y + 0.02, c(LUCI, 9 if i % 3 else 5), 1)
    b = g.arr()
    davanti = (corpo > 0) & ~tappo
    a = np.where(davanti, corpo, np.where(b > 0, b, corpo))
    f.metti(ombra_a_terra(a, f, m, -0.18, 0.46, 0.085, -0.03))
    return f


def traliccio(m, _=0):
    """Il palo della linea di montagna: due traverse, sei isolatori di vetro, il trasformatore, i pioli, il tirante."""
    f = Foglio(4.2, 9.5, m)
    f.linea(0.05, 7.2, 1.85, 0.0, c(ASFALTO, 7), 1)
    tronco_dritto(f, 0, 0, 0, 9.0, 0.14)
    if m > 24:
        r = np.random.default_rng(2)
        for i in range(34):
            x, y = (r.random() - 0.5) * 0.20, 8.8 * r.random()
            f.linea(x, y, x, y + 0.2 + 0.3 * r.random(), c(TERRA, 1 if x < 0.04 else 6), 1)
    for i in range(9 if m > 12 else 0):      # i pioli
        y = 2.6 + i * 0.55
        d = 1 if i % 2 else -1
        f.linea(d * 0.12, y, d * 0.27, y, c(CROMO, 9 if d > 0 else 5), max(1, 0.025 * m))
    for y, l in ((8.55, 1.50), (7.65, 1.25)):
        for d, t in ((-1, 2), (1, 4)):
            f.linea(d * l * 0.62, y - 0.06, d * 0.06, y - 0.68, c(TERRA, t), max(1, 0.05 * m))
        f.rett(-l, y - 0.10, l, y + 0.08, c(TERRA, 1)), f.rett(-l, y - 0.03, l, y + 0.08, c(TERRA, 4)), f.rett(-l, y + 0.045, l, y + 0.08, c(TERRA, 9))
        for x in (-0.92, -0.46, 0.92):
            f.rett(x * l - 0.02, y + 0.08, x * l + 0.02, y + 0.16, c(CROMO, 6), 1)
            f.poli([(x * l - 0.075, y + 0.15), (x * l - 0.055, y + 0.30), (x * l + 0.055, y + 0.30), (x * l + 0.075, y + 0.15)], c(MARE, 7))
            f.rett(x * l + 0.02, y + 0.17, x * l + 0.055, y + 0.29, c(MARE, 13))
    f.rett(-0.54, 6.0, -0.14, 6.92, c(ASFALTO, 3)), f.rett(-0.44, 6.0, -0.16, 6.92, c(ASFALTO, 7)), f.rett(-0.27, 6.04, -0.20, 6.88, c(ASFALTO, 12)), f.rett(-0.56, 6.88, -0.12, 6.97, c(ASFALTO, 9))
    f.rett(-0.20, 6.5, 0.14, 6.58, c(CROMO, 5))
    for x in (-0.44, -0.26):
        f.rett(x - 0.025, 6.97, x + 0.025, 7.14, c(MARE, 9), 1)
    f.linea(-0.26, 7.14, -0.46 * 1.25, 7.66, c(ASFALTO, 2), 1)
    f.rett(-0.17, 1.55, 0.13, 1.95, c(PAGLIA, 11)) if m > 16 else None
    f.scritta("482", -0.02, 1.68, 0.12, c(SISTEMA, 6))
    return f



# ------------------------------------------------------------------------------------------------------------------------- la gente

ALTRE_POSE = {                               # gomito e mano, in metri dalla spalla, come in figure.braccia
    "scalda": ((0.07, -0.24), (-0.05, -0.20)), "tiene": ((0.10, -0.23), (-0.07, -0.18)), "tasche": ((0.10, -0.25), (-0.01, -0.42)), "festa": ((0.14, 0.18), (0.20, 0.47)), "appoggia": ((0.13, -0.22),
    (0.02, -0.40)),
}
_braccia = F.braccia
F.braccia = lambda posa, l: ALTRE_POSE[posa] if posa in ALTRE_POSE else _braccia(posa, l)
stoffa, tinte = F.stoffa, F.r
CUOIO = tinte((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 2), (ASFALTO, 4), (ASFALTO, 7), (ASFALTO, 10), (CROMO, 9))
CAMOSCIO = tinte((TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9), (TERRA, 11), (PAGLIA, 12))
PANNA = stoffa(NEUTRO, 12)
JEANS = tinte((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 8))
JEANS_CHIARI = tinte((MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 7), (MARE, 9), (MARE, 11))
VELLUTO = tinte((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 5), (TERRA, 7), (TERRA, 9))
UOMO, DONNA = dict(donna=False, gonna=False), dict(donna=True, gonna=False)
RAGAZZI = {                                  # chi c'è al passo la sera: abiti dell'estate 1969, ognuno i suoi
    "cuoio": dict(UOMO, pelle=F.PELLI[0], capelli=F.CHIOME[0], taglio="ciuffo", testa="", occhiali=False, barba=False, maglia=CUOIO, sotto=PANNA, capo="giacca", maniche=True, pantaloni=JEANS,
    robusto=1.0, alto=1.03),
    "frange": dict(DONNA, pelle=F.PELLI[1], capelli=F.CHIOME[1], taglio="lungo", testa="", occhiali=False, maglia=CAMOSCIO, sotto=stoffa(CIPRESSO, 9), capo="giacca", maniche=True,
    pantaloni=JEANS_CHIARI, robusto=0.92, alto=0.96, fascia=stoffa(LUCI, 3), frange=True, zampa=True),
    "college": dict(UOMO, pelle=F.PELLI[2], capelli=F.CHIOME[1], taglio="corto", testa="", occhiali=False, barba=False, maglia=stoffa(MARE, 5), sotto=PANNA, capo="giacca", maniche=True,
    pantaloni=stoffa(PAGLIA, 6), robusto=1.08, alto=1.05, college=PANNA),
    "boscaiolo": dict(UOMO, pelle=F.PELLI[0], capelli=F.CHIOME[2], taglio="ricci", testa="", occhiali=False, barba=True, maglia=stoffa(LUCI, 3), sotto=CUOIO, capo="tinta", maniche=True,
    pantaloni=JEANS, robusto=1.10, alto=1.02, quadri=True),
    "minigonna": dict(donna=True, gonna=True, pelle=F.PELLI[0], capelli=F.CHIOME[3], taglio="caschetto", testa="", occhiali=False, maglia=stoffa(PAGLIA, 11), sotto=stoffa(LUCI, 3), capo="righe",
    maniche=True, pantaloni=stoffa(CIELO, 6), robusto=0.90, alto=0.94, stivali=PANNA),
    "poncho": dict(UOMO, pelle=F.PELLI[1], capelli=F.CHIOME[1], taglio="ricci", testa="paglia", occhiali=True, barba=True, maglia=stoffa(TERRA, 8), sotto=stoffa(MARE, 9), capo="tinta", maniche=True,
    pantaloni=VELLUTO, robusto=1.0, alto=1.04, poncho=True, zampa=True),
    "militare": dict(UOMO, pelle=F.PELLI[1], capelli=F.CHIOME[2], taglio="lungo", testa="", occhiali=True, barba=False, maglia=stoffa(VERDE, 6), sotto=PANNA, capo="camicia", maniche=True,
    pantaloni=JEANS_CHIARI, robusto=0.95, alto=1.04, zampa=True, capelloni=True, tasche=True),
    "afro": dict(UOMO, pelle=F.PELLI[3], capelli=F.CHIOME[0], taglio="ricci", testa="", occhiali=False, barba=False, maglia=stoffa(CIPRESSO, 8), sotto=stoffa(PAGLIA, 11), capo="righe", maniche=True,
    pantaloni=stoffa(TERRA, 6), robusto=1.0, alto=1.05, afro=True, zampa=True),
    "maglione": dict(DONNA, pelle=F.PELLI[3], capelli=F.CHIOME[0], taglio="ricci", testa="foulard", cappello=stoffa(PAGLIA, 11), occhiali=False, maglia=stoffa(CIELO, 6), sotto=PANNA, capo="tinta",
    maniche=True, pantaloni=stoffa(NEUTRO, 12), robusto=0.94, alto=0.97, zampa=True),
    "benzinaio": dict(UOMO, pelle=F.PELLI[0], capelli=F.CHIOME[1], taglio="corto", testa="berretto", cappello=stoffa(LUCI, 3), occhiali=False, barba=False, maglia=stoffa(MARE, 7), sotto=PANNA,
    capo="camicia", maniche=True, pantaloni=stoffa(MARE, 4), robusto=1.06, alto=1.0, tasche=True),
    "coda": dict(DONNA, pelle=F.PELLI[0], capelli=F.CHIOME[2], taglio="coda", testa="", occhiali=False, maglia=PANNA, sotto=stoffa(LUCI, 3), capo="fascia", maniche=True, pantaloni=stoffa(LUCI, 2),
    robusto=0.92, alto=0.95),
    "gessato": dict(UOMO, pelle=F.PELLI[2], capelli=F.CHIOME[0], taglio="spazzola", testa="", occhiali=False, barba=False, maglia=stoffa(ASFALTO, 11), sotto=stoffa(TERRA, 8), capo="scollo",
    maniche=True, pantaloni=CUOIO, robusto=1.14, alto=1.0),
}


def arto(q, P_, s, punti, larghi, mat, base, forza=3.2, passi=6):
    """Un braccio, una gamba, una manica: una strada di punti con la larghezza che cambia, tonda di traverso, in luce a destra e in alto."""
    n = len(larghi) - 1
    fin, k, u, t, (tx, ty) = q.nastro([P_(*v) for v in punti],
        lambda v: (larghi[min(n - 1, int(v * n))] + (larghi[min(n, int(v * n) + 1)] - larghi[min(n - 1, int(v * n))]) * (v * n - min(n - 1, int(v * n)))) * s / 2, passi)
    d = (-ty * u) * 0.70 - tx * u * 0.45 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.52
    q.m[fin][k], q.t[fin][k] = q.nomi.index(mat), (base + forza * np.clip(d, -0.25, 1))[k]
    return fin, k, u, t


def pantaloni_a_zampa(q, P_, s, h, y):
    """Dritti fino al ginocchio e poi larghi: l'orlo è tagliato e sotto spunta la scarpa."""
    k = h.robusto ** 0.5
    for d in (-1, 1):
        q.posa(q.forma(*(P_(0.108 * d + a, b) for a, b in ((-0.062, 0.0), (-0.060, 0.045), (0.0, 0.08), (0.060, 0.045), (0.062, 0.0)))), "nero", 1.4 + 0.9 * d)
        punti = [(0.150 * k, y + 0.02), (0.166 * k, 0.70), (0.150 * k, 0.48), (0.158 * k, 0.30), (0.200, 0.10), (0.212, 0.036), (0.108, 0.018), (0.006, 0.030), (0.014, 0.10), (0.028, 0.30), (0.030,
            0.48), (0.008, 0.70), (0.0, y - 0.06), (0.0, y + 0.02)]
        m = q.forma(*(P_(d * a, b) for a, b in punti))
        l, _ = q.luce(q.gonfia(m, 0.065 * s, 0.060 * s, 0.012 * s), giro=0.25)
        q.posa(m, "pantaloni", 0.8 + 0.35 * d + 4.6 * l)
        if s > 26:
            q.tocca(-1.0 * campana((q.y - P_(0, 0.47)[1] + 0.2 * (q.x - P_(0.09 * d, 0)[0])) / (0.010 * s)), "pantaloni", m)
    q.tocca(-1.2 * campana((q.y - P_(0, y)[1] - 0.03 * s) / (0.03 * s)), "pantaloni")


@F.lru_cache(4096)
def ragazzo(s, chi, posa, guarda=0.0):
    """Uno dei ragazzi del passo, in piedi: le parti sono quelle di figure.py, gli abiti sono suoi. (disegno, ancora_x, ancora_y)."""
    h = F.Chi(7, **{"zampa": False, "fascia": None, "frange": False, "college": None, "quadri": False, "stivali": None, "poncho": False, "capelloni": False, "tasche": False, "afro": False,
        "cappello": F.ABITI[0], "barba": False, **RAGAZZI[chi], "guarda": guarda})
    u = s * h.alto
    w, hh = int(1.7 * s) + 7, int(2.62 * s) + 7
    q = Tela(w, hh, dict(pelle=h.pelle, capelli=h.capelli, maglia=h.maglia, sotto=h.sotto, pantaloni=h.pantaloni, cappello=h.cappello, nero=tinte((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3),
        (ASFALTO, 6), (ASFALTO, 11), (CROMO, 11)), vetro=tinte((CIPRESSO, 2), (CIPRESSO, 5), (VERDE, 7), (VERDE, 9), (VERDE, 12)),
                         bianco=tinte((ASFALTO, 11), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15)), bocca=tinte((TERRA, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3)),
                         oro=tinte((TERRA, 4), (PAGLIA, 6), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13), (PAGLIA, 14)),
                         fascia=h.fascia or h.sotto, maniche=h.college or h.maglia, stivali=h.stivali or h.sotto))
    ax, ay = w // 2, hh - 3
    P_ = lambda a, b: (ax + a * u, ay - b * u)
    y = 0.86
    (pantaloni_a_zampa if h.zampa and not h.gonna else F.gambe)(q, P_, u, h, y)
    if h.stivali:
        for d in (-1, 1):
            arto(q, P_, u, [(0.064 * d, 0.36), (0.060 * d, 0.05)], [0.105, 0.085], "stivali", 1.6 + d, 3.6)
    lunghi = h.capelloni or (h.donna and h.taglio == "lungo")
    if lunghi:                               # la chioma sta dietro alle spalle: prima lei, poi il busto
        h.taglio = "liscio"
        q.posa(q.forma(*(P_(a, y + b) for a, b in ((-0.10, 0.80), (-0.155, 0.66), (-0.160, 0.50), (-0.150, 0.36), (-0.06, 0.32), (0.06, 0.32), (0.150, 0.36), (0.160, 0.50), (0.155, 0.66), (0.10,
            0.80)))), "capelli", 0.5)
    su = posa in ("esulta", "pugno", "saluta", "indica", "festa")
    spalla = 0.172 * (0.90 if h.donna else 1.06) * h.robusto ** 0.6
    fine = {}
    def braccia_():
        for l in (-1, 1):
            fine[l] = F.braccio(q, P_, u, h, l, spalla, y + 0.415, posa)
            if h.college:                    # le maniche chiare del giubbotto della scuola
                k = (q.m == q.nomi.index("maglia")) & (np.abs(q.x - ax) > (spalla + 0.02) * u)
                q.m[k] = q.nomi.index("maniche")
    if h.poncho:                             # il poncho: un triangolo morbido a strisce, le mani sotto
        m = q.forma(*(P_(a, y + b) for a, b in ((-0.06, 0.52), (-0.20, 0.40), (-0.33, 0.02), (-0.12, -0.12), (0.0, -0.20), (0.12, -0.12), (0.33, 0.02), (0.20, 0.40), (0.06, 0.52))))
        l, _ = q.luce(q.gonfia(m, 0.16 * u, 0.12 * u, 0.02 * u), giro=0.25)
        if su:
            braccia_()
        q.posa(m, "maglia", 0.8 + 4.8 * l)
        v = (P_(0, y + 0.52)[1] - q.y) / u + 0.35 * np.abs(q.x - ax) / u
        q.posa(m & ((v % 0.17) < 0.045) & (v < -0.10), "sotto", 0.8 + 4.8 * l), q.posa(m & (((v + 0.06) % 0.17) < 0.020) & (v < -0.10), "oro", 1 + 3 * l)
    else:
        if su:
            braccia_()
        m, _ = F.busto(q, P_, u, h, y)
        xx, yy = (q.x - ax) / u, (ay - q.y) / u - y
        if h.quadri and u > 9:               # la flanella a quadri
            k = (q.m == q.nomi.index("maglia")) & m
            q.tocca(-1.9, "maglia", k & ((xx % 0.085) < 0.034)), q.tocca(-1.9, "maglia", k & ((yy % 0.085) < 0.034))
        if h.frange and u > 20:              # le frange del camoscio, una fila sul petto
            for i in range(-6, 7):
                if abs(i) > 1:
                    q.tratto([P_(i * 0.026, y + 0.31), P_(i * 0.027 + 0.004, y + 0.21)], max(0.6, 0.011 * u), "maglia", 1.4 if i % 2 else 5.0)
        if h.tasche and u > 24:
            for d in (-1, 1):
                q.posa(q.forma(*(P_(d * a, y + b) for a, b in ((0.05, 0.35), (0.125, 0.35), (0.125, 0.25), (0.05, 0.25))), dritta=True), "maglia", 3.4 + d * 0.8)
                q.tratto([P_(d * 0.05, y + 0.32), P_(d * 0.125, y + 0.32)], max(0.6, 0.010 * u), "maglia", 1.0)
    q.posa(q.forma(*(P_(a, y + b) for a, b in ((-0.052, 0.60), (-0.056, 0.52), (-0.085, 0.488), (0.0, 0.455), (0.085, 0.488), (0.056, 0.52), (0.052, 0.60)))), "pelle",
        2.4 + 1.2 * np.clip((q.x - ax) / (0.05 * u), -1, 1))
    g = u * F.TESTONE
    cx, cy = P_(0.0, y + 0.672)
    Q = lambda a, b: (cx + a * g, cy - b * g)
    if h.afro:                               # la chioma tonda, dietro
        k = q.tondo(*Q(0, 0.055), 0.158 * g, 0.150 * g)
        l, _ = q.luce(q.gonfia(k, 0.12 * g, 0.12 * g, 0.01 * g), giro=0.3)
        q.posa(k, "capelli", 0.6 + 3.2 * l)
    F.testa(q, Q, g, h, 0.0, 0.0, posa if posa != "festa" else "esulta")
    if lunghi:                               # due ciocche per parte scendono davanti
        for d in (-1, 1):
            for i in range(2):
                q.ciocca([Q(d * 0.050, 0.110), Q(d * (0.096 - 0.012 * i), 0.030), Q(d * (0.106 - 0.012 * i), -0.08), Q(d * (0.112 - 0.018 * i), -0.215 + 0.03 * i)], 0.044 * g, "capelli",
                    1.6 + 0.8 * (d > 0) + 0.3 * i, rilievo=2.0)
    if h.fascia and s > 7:                   # la fascia sulla fronte
        q.tratto([Q(-0.088, 0.062), Q(-0.04, 0.076), Q(0.04, 0.078), Q(0.090, 0.062)], max(1.0, 0.026 * g), "fascia", 4.0)
    if not su and not h.poncho:
        braccia_()
    if posa == "beve":
        F.oggetti(q, P_, u, h, posa, fine.get(1, (0.1, y + 0.4)))
    if posa in ("tiene", "festa"):           # la bottiglia nella mano che si vede meglio
        x, z = fine.get(1, (0.18, y + 0.24))
        q.posa(q.forma(*(P_(x + a, z + b) for a, b in ((-0.036, -0.085), (-0.036, 0.055), (-0.015, 0.105), (-0.015, 0.165), (0.015, 0.165), (0.015, 0.105), (0.036, 0.055), (0.036, -0.085))),
            dritta=True), "vetro", 1.4)
        q.posa(q.forma(*(P_(x + a, z + b) for a, b in ((0.008, -0.075), (0.008, 0.050), (0.026, 0.048), (0.026, -0.075))), dritta=True), "vetro", 3.6)
        q.posa(q.forma(*(P_(x + a, z + b) for a, b in ((-0.018, 0.160), (-0.018, 0.182), (0.018, 0.182), (0.018, 0.160))), dritta=True), "bianco", 4)
        q.posa(q.forma(*(P_(x + a, z + b) for a, b in ((-0.036, 0.045), (-0.036, 0.010), (0.036, 0.010), (0.036, 0.045))), dritta=True), "bianco", 5.0)
        q.posa(q.tondo(*P_(x, z), 0.036 * u, 0.034 * u), "pelle", 3.6)
    a = q.pixel({"": 0.25, "pelle": 0.3}, lambda nome, rampa, sole: rampa[2 if sole else 0] if nome != "bianco" else rampa[1])
    return a, ax, ay


def incolla(f, d, x, y=0.0, specchia=False):
    a, ax, ay = d
    if specchia:
        a, ax = a[:, ::-1], a.shape[1] - 1 - ax
    X, Y = f.p(x, y)
    f.im.paste(Image.fromarray(a), (round(X) - ax, round(Y) - ay), Image.fromarray(((a > 0) * 255).astype(np.uint8)))


GRUPPI = {                                   # (chi, x, quanto sta avanti, posa calma, posa accesa, dove guarda)
    1: (("militare", -0.62, 0.12, "tasche", "saluta", 0.016), ("frange", 0.02, 0.0, "tiene", "festa", -0.016), ("cuoio", -1.18, 0.0, "conserte", "pugno", 0.016), ("afro", 0.68, 0.10, "indica",
    "esulta", 0.0), ("minigonna", 1.20, 0.0, "beve", "esulta", -0.016)),
    2: (("boscaiolo", -1.05, 0.08, "scalda", "pugno", 0.016), ("maglione", -0.42, 0.0, "scalda", "esulta", 0.016), ("benzinaio", 0.95, 0.06, "scalda", "saluta", -0.016)),
    3: (("college", -1.10, 0.10, "tiene", "festa", 0.016), ("coda", -0.52, 0.0, "conserte", "esulta", -0.016), ("poncho", 0.30, 0.08, "tasche", "pugno", 0.0), ("gessato", 1.05, 0.0, "beve", "saluta",
    -0.016)),
    4: (("minigonna", -1.12, 0.06, "indica", "esulta", 0.016), ("gessato", -0.30, 0.12, "conserte", "pugno", 0.016), ("afro", 0.22, 0.0, "beve", "festa", -0.016), ("frange", 0.78, 0.08, "scalda",
    "esulta", -0.016), ("college", 1.32, 0.10, "tasche", "saluta", -0.016)),
}


def folla(m, quale, posa):
    """Un gruppo di ragazzi che aspetta: chi sta indietro per primo, un'ombra sola a terra."""
    f = Foglio(4.0, 2.4, m, 0.22)
    gente = sorted(GRUPPI[quale], key=lambda g: -g[2])
    a = f.arr()
    for _, x, z, *_ in gente:
        a = ombra_a_terra(np.where(a == OMBRA, 0, a), f, m, x - 0.14, 0.34, 0.055, z - 0.02) | np.where(a == OMBRA, OMBRA, 0)
    f.metti(a)
    for chi, x, z, calma, accesa, occhi in gente:
        incolla(f, ragazzo(m * (1 - 0.18 * z), chi, accesa if posa else calma, occhi), x, z)
    return f


ROSSO_VIVO = tinte((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 5), (CIELO, 12))
STOFFA_BIANCA = tinte((ASFALTO, 11), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15))


class Ragazza:
    """Chi dà il via, dipinta con la mano dei ritratti: ogni parte è una sagoma gonfiata e messa in luce, con le pieghe e le cuciture segnate sopra."""

    def __init__(self, m):
        s = self.s = float(m)
        self.q = q = Tela(int(2.3 * s) + 9, int(2.75 * s) + 9, dict(
            pelle=F.PELLI[0], capelli=F.CHIOME[3], giubbotto=ROSSO_VIVO, maglietta=STOFFA_BIANCA, jeans=JEANS_CHIARI, nero=tinte((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 6), (ASFALTO, 11),
            (CROMO, 11)),
            bianco=STOFFA_BIANCA, bocca=tinte((TERRA, 1), (LUCI, 1), (LUCI, 2), (LUCI, 4)), fascia=stoffa(MARE, 10), cuoio=tinte((TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 9)),
            foulard=tinte((NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 14)), orlo=ROSSO_VIVO, oro=tinte((TERRA, 4), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 14))))
        self.ax, self.ay = q.w // 2, q.h - 4

    def P(self, a, b):
        return self.ax + a * self.s, self.ay - b * self.s

    def pezza(self, punti, mat, base=0.8, forza=4.6, raggio=0.07, alto=0.06, dritta=False):
        """Una sagoma piena, gonfia come un cuscino."""
        q, s = self.q, self.s
        m = q.forma(*(self.P(*p) for p in punti), dritta=dritta)
        l, _ = q.luce(q.gonfia(m, raggio * s, alto * s, 0.012 * s), giro=0.25)
        q.posa(m, mat, base + forza * l)
        return m

    def piega(self, punti, mat, quanto=-1.4, largo=0.014, dove=None):
        """Un solco nella stoffa, con il dorso chiaro accanto."""
        q, s = self.q, self.s
        if s < 22:
            return
        fin, k, u, t, _ = q.nastro([self.P(*p) for p in punti], lambda v: max(0.45, largo * s * (0.35 + 0.65 * sin(pi * min(1, 0.15 + 0.85 * v)))), 6)
        k = k & (q.m[fin] == q.nomi.index(mat))
        if dove is not None:
            k &= dove[fin]
        q.t[fin][k] += np.where(u < 0.25, quanto, -quanto * 0.55)[k]

    def riga(self, punti, largo, mat, tono, su=None):
        self.q.tratto([self.P(*p) for p in punti], max(0.75, largo * self.s), mat, tono, su=su)

    # ------------------------------------------------------------------ le parti
    def gamba(self, fuori, dentro, d, punta):
        """`fuori` e `dentro` scendono dall'anca all'orlo; l'orlo è tagliato, sotto spunta lo stivaletto."""
        q, s = self.q, self.s
        (xf, yf), (xd, yd) = fuori[-1], dentro[-1]
        self.pezza([(punta[0] - 0.062, 0.0), (punta[0] - 0.066, 0.04), (punta[0] - 0.03, 0.11), (punta[0] + 0.03, 0.11), (punta[0] + 0.066, 0.04), (punta[0] + 0.062, 0.0)], "cuoio", 0.9, 3.4, 0.05,
            0.05)
        self.pezza([(punta[0] - 0.068, 0.012), (punta[0] - 0.066, -0.006), (punta[0] + 0.066, -0.006), (punta[0] + 0.068, 0.012)], "nero", 0.6, 1.6, dritta=True)
        m = self.pezza([*fuori, (xf + 0.004 * -d, yf - 0.012), ((xf + xd) / 2, (yf + yd) / 2 - 0.020), (xd + 0.004 * d, yd - 0.010), *dentro[::-1]], "jeans", 0.7 + 0.25 * d, 4.4, 0.065, 0.062)
        if s > 26:
            # l'orlo cucito
            q.tocca(1.2 * campana((q.y - self.P(0, min(yf, yd) + 0.016)[1]) / (0.007 * s)) - 1.3 * campana((q.y - self.P(0, min(yf, yd) + 0.036)[1]) / (0.006 * s)), "jeans", m)
            a, b = fuori[2:-1], dentro[2:-1]
            self.piega([(x - 0.020 * d, y) for x, y in a], "jeans", -0.8, 0.007, m)          # la cucitura lungo la gamba
            for (x0, y0), (x1, y1) in (((a[1][0] * 0.96, a[1][1] + 0.05), (b[1][0] * 0.75 + a[1][0] * 0.25, b[1][1] + 0.015)), ((b[1][0], b[1][1] - 0.02),
                (a[1][0] * 0.7 + b[1][0] * 0.3, a[1][1] - 0.045)), ((a[1][0] * 0.94, a[1][1] - 0.06), (b[1][0] * 0.5 + a[1][0] * 0.5, b[1][1] - 0.09))):
                self.piega([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.010), (x1, y1)], "jeans", -1.3, 0.013, m)

    def manica(self, spalla, gomito, polso, d, w=0.112):
        q, s = self.q, self.s
        def meta(a, b, t, su=0.0):
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + su
        fin, k, u, t = arto(q, self.P, s, [spalla, meta(spalla, gomito, 0.5), gomito, meta(gomito, polso, 0.5), polso], (w, w * 1.02, w * 0.93, w * 0.86, w * 0.72, w * 0.74), "giubbotto",
            1.0 + 0.45 * d, 4.0, 7)
        if s > 26:                           # il gomito che tira e il polsino a coste
            solchi = ((-1.5, 0.47, 0.05, 0.016), (0.9, 0.505, 0.05, 0.014), (-1.1, 0.56, -0.05, 0.014), (-0.9, 0.16, 0.07, 0.018))
            q.t[fin][k] += sum(p * campana((t - v - z * u) / l) for p, v, z, l in solchi)[k]
            q.t[fin][k & (t > 0.90)] -= 1.3
            q.t[fin][k & (np.abs(t - 0.895) < 0.010)] += 2.4

    def mano(self, x, y, verso, d, aperta=False, pugno=False):
        """`verso`: dove puntano le dita, in radianti (0 a destra, pi/2 in su)."""
        q, s = self.q, self.s
        co, se = cos(verso), sin(verso)
        P_ = lambda a, b: self.P(x + a * co - b * se, y + a * se + b * co)
        tono = 2.7 + 0.9 * d
        q.posa(q.forma(*(P_(a, b) for a, b in ((-0.02, 0.026), (0.03, 0.036), (0.066, 0.032), (0.070, -0.030), (0.03, -0.036), (-0.02, -0.026)))), "pelle", tono)
        if pugno or s < 26:
            q.posa(q.tondo(*P_(0.045, 0), 0.040 * s, 0.038 * s), "pelle", tono + 0.5) if pugno else q.posa(q.tondo(*P_(0.085, 0), 0.032 * s, 0.032 * s), "pelle", tono)
            if s > 40:
                for i in range(3):
                    q.tratto([P_(0.030, -0.016 + 0.017 * i), P_(0.078, -0.016 + 0.017 * i)], max(0.6, 0.006 * s), "pelle", tono - 1.7)
            return
        for i, l in enumerate((0.058, 0.070, 0.066, 0.048)):
            b = -0.027 + 0.018 * i
            apri = (i - 1.5) * (0.020 if aperta else 0.002)
            q.tratto([P_(0.052, b), P_(0.066 + l * 0.6, b + apri * 0.6), P_(0.066 + l, b + apri)], max(0.9, 0.0165 * s), "pelle", tono + 0.5 * (i % 2) * (1 if d > 0 else -1), sfila=(0, 0.25))
        pollice = 1 if d * co * -1 + (0.01 if d > 0 else -0.01) > 0 else -1
        q.tratto([P_(0.005, 0.028 * pollice), P_(0.045, 0.052 * pollice), P_(0.074, (0.062 if aperta else 0.046) * pollice)], max(0.9, 0.018 * s), "pelle", tono + 0.8, sfila=(0, 0.2))

    def fazzoletto(self, punti, pieghe, orlo):
        """Cotone bianco con l'orlo rosso e i pallini: campiture, e le pieghe come solchi veri."""
        q, s = self.q, self.s
        m = q.forma(*(self.P(*p) for p in punti))
        l, _ = q.luce(q.gonfia(m, 0.05 * s, 0.03 * s, 0.01 * s), giro=0.3)
        q.posa(m, "foulard", 1.6 + 3.2 * l)
        for a in pieghe:
            fin, k, u, t, _ = q.nastro([self.P(*p) for p in a], lambda v: 0.026 * s * (0.4 + 0.6 * sin(pi * min(1, 0.2 + 0.8 * v))), 6)
            k = k & m[fin]
            q.t[fin][k] += np.where(u < 0, -1.9, 0.9)[k]
        if s > 20:
            q.tratto([self.P(*p) for p in orlo], max(0.8, 0.013 * s), "orlo", 3.4, su="foulard")
        if s > 44:
            r = np.random.default_rng(4)
            xs, ys = [p[0] for p in punti], [p[1] for p in punti]
            for i in range(14):
                x, y = min(xs) + (max(xs) - min(xs)) * ((i * 0.618) % 1), min(ys) + (max(ys) - min(ys)) * (i + r.random()) / 14
                q.posa(q.tondo(*self.P(x, y), 0.0095 * s) & (q.m == q.nomi.index("foulard")), "orlo", 3.0)

    def capelli_dietro(self, v, giu=0.36, apre=0.0):
        self.pezza([(-0.075, v + 0.80), (-0.128, v + 0.70), (-0.140, v + 0.55), (-0.150 - apre, v + 0.40), (-0.120 - apre, v + giu - 0.05), (0, v + giu), (0.120 + apre, v + giu - 0.05), (0.150 + apre,
            v + 0.40), (0.140, v + 0.55), (0.128, v + 0.70), (0.075, v + 0.80)], "capelli", 0.2, 1.7, 0.10, 0.08)

    def testa(self, cx, cy, g, bocca="chiusa", giu=0.0):
        """Il viso, gli occhi bistrati del 1969, la bocca. `giu`: quanto guarda in basso."""
        q, s = self.q, self.s
        X, Y = self.P(cx, cy)
        Q = lambda a, b: (X + a * g, Y - b * g)
        m = q.forma(*(Q(a, b - giu * 0.02) for a, b in ((-0.074, 0.06), (-0.079, 0.0), (-0.068, -0.055), (-0.034, -0.103), (0.0, -0.115), (0.034, -0.103), (0.070, -0.055), (0.081, 0.0), (0.076, 0.06),
            (0, 0.11))))
        l, _ = q.luce(q.gonfia(m, 0.065 * g, 0.06 * g, 0.012 * g), giro=0.35)
        q.posa(m, "pelle", 1.7 + 4.2 * l)
        o = -0.004 - 0.022 * giu
        if g > 13:
            for d in (-1, 1):
                x = d * 0.036
                if g > 44:
                    q.posa(q.tondo(*Q(x, o - 0.002), 0.0215 * g, 0.0135 * g), "bianco", 4.6)
                q.posa(q.tondo(*Q(x + 0.002, o - (0.006 if giu else 0.001)), max(0.5, 0.0105 * g), max(0.65, 0.0135 * g)), "nero", 0.6)
                if g > 60:                   # la riga del trucco, che si allunga in fuori, e le sopracciglia fini
                    q.tratto([Q(x - d * 0.017, o + 0.006), Q(x, o + 0.0145), Q(x + d * 0.027, o + 0.006)], 0.010 * g, "nero", 0.4)
                if g > 44:
                    q.tratto([Q(x - d * 0.016, o + 0.033), Q(x + d * 0.004, o + 0.040), Q(x + d * 0.026, o + 0.032)], max(0.6, 0.008 * g), "capelli", 1.2)
            q.tratto([Q(-0.007, o - 0.018), Q(-0.010, o - 0.040)], max(0.6, 0.010 * g), "pelle", 2.0)
            q.tratto([Q(-0.010, o - 0.048), Q(0.009, o - 0.049)], max(0.6, 0.008 * g), "pelle", 1.4)
            q.posa(q.tondo(*Q(0.005, o - 0.036), max(0.45, 0.008 * g)), "pelle", 6.0) if g > 44 else None
            b = o - 0.072
            if g < 44:                       # da lontano la bocca è un segno rosso, non un buco
                q.posa(q.tondo(*Q(0.002, b), max(0.8, 0.020 * g), max(0.5, (0.014 if bocca == "aperta" else 0.007) * g)), "bocca", 2.2)
            elif bocca == "aperta":
                q.posa(q.tondo(*Q(0.002, b - 0.004), max(0.9, 0.027 * g), max(0.8, 0.019 * g)), "bocca", 1.4)
                q.posa(q.tondo(*Q(0.002, b - 0.005), max(0.6, 0.021 * g), max(0.5, 0.013 * g)), "bocca", 0.2)
                q.posa(q.tondo(*Q(0.002, b + 0.004), max(0.7, 0.019 * g), max(0.4, 0.006 * g)), "bianco", 6)
            else:
                q.tratto([Q(-0.024, b + 0.003), Q(-0.006, b - 0.001), Q(0.008, b - 0.001), Q(0.026, b + 0.005)], max(0.8, 0.012 * g), "bocca", 1.6)
                q.tratto([Q(-0.012, b - 0.010), Q(0.014, b - 0.009)], max(0.6, 0.009 * g), "bocca", 3.0) if g > 44 else None
        return Q

    def fascia(self, Q, g, y=0.052, dietro=False):
        q = self.q
        if g < 11:                           # da lontano coprirebbe i capelli
            return
        q.tratto([Q(-0.092, y - 0.010), Q(-0.048, y + 0.012), Q(0.048, y + 0.013), Q(0.094, y - 0.010)] if not dietro else [Q(-0.104, y + 0.004), Q(-0.045, y - 0.012), Q(0.045, y - 0.012), Q(0.106,
            y + 0.006)], max(1.0, 0.026 * g), "fascia", 4.0)
        if g > 44 and not dietro:            # il disegno a triangoli
            for i in range(-3, 4):
                q.posa(q.tondo(*Q(i * 0.024, y + 0.012 - 0.0018 * i * i), 0.006 * g), "orlo", 4)

    def ciocche(self, Q, g, d, giu, quante=5, vento=0.0):
        """Mezza chioma: dalla riga in mezzo, attorno al viso, poi giù sulla spalla."""
        q = self.q
        cap = q.forma(*(Q(d * a, b) for a, b in ((0.0, 0.140), (0.052, 0.124), (0.090, 0.078), (0.108, 0.0), (0.074, 0.0), (0.058, 0.060), (0.0, 0.092))))
        q.posa(cap, "capelli", (1.8 if d < 0 else 2.9))
        for i in range(quante):
            k = i / (quante - 1)             # 0 la ciocca più esterna, 1 quella accanto al viso
            x = 0.128 - 0.044 * k
            fine = giu - 0.035 * ((i * 2) % 3)
            q.ciocca([Q(d * 0.002, 0.118 - 0.006 * k), Q(d * (0.056 - 0.012 * k), 0.098 - 0.012 * k), Q(d * (x - 0.020), 0.030), Q(d * x, -0.075), Q(d * (x + 0.012 + vento * 0.5),
                -0.075 + fine * 0.5), Q(d * (x - 0.004 + vento), -0.075 + fine)],
                     (0.050 - 0.008 * k) * g, "capelli", (1.7 if d < 0 else 2.6) - 0.5 * (1 - k), rilievo=2.2, bordo=1.2, radice=0.15, punta=0.35, riga=0.35 if g > 60 else 0.0, seme=i)

    def lustro(self, Q, g, y=0.092):
        """La fascia di luce sui capelli in cima alla testa."""
        q = self.q
        if g > 24:
            for d, t in ((-1, 0.9), (1, 1.6)):
                q.tocca(t * campana(np.hypot((q.x - Q(d * 0.045, 0)[0]) / (0.030 * g), (q.y - Q(0, y)[1]) / (0.012 * g))), "capelli")

    def busto(self, v, dietro=False, scopre=False):
        """Maglietta, cintura e giubbotto corto: le due falde davanti, o il dorso con lo stemma."""
        q, s, P = self.q, self.s, self.P
        if not dietro:
            m = q.forma(*(P(a, v + b) for a, b in ((-0.112, 0), (-0.112, 0.13), (-0.150, 0.33), (-0.12, 0.44), (-0.05, 0.478), (0.05, 0.478), (0.12, 0.44), (0.150, 0.33), (0.112, 0.13), (0.112, 0))))
            z = q.gonfia(m, 0.11 * s, 0.10 * s, 0.02 * s)
            for d in (-1, 1):
                z += 0.034 * s * campana(np.hypot((q.x - self.ax - d * 0.060 * s) / (0.046 * s), (q.y - P(0, v + 0.285)[1]) / (0.044 * s)))
            l, _ = q.luce(z, giro=0.25)
            q.posa(m, "maglietta", 0.7 + 5.0 * l)
            q.posa(m & (((q.x - self.ax) / (0.064 * s)) ** 2 + ((q.y - P(0, v + 0.480)[1]) / (0.066 * s)) ** 2 < 1), "pelle", 2.8)
            self.piega([(-0.05, v + 0.20), (0.0, v + 0.15), (0.06, v + 0.17)], "maglietta", -1.1, 0.012), self.piega([(0.05, v + 0.09), (0.0, v + 0.06), (-0.06, v + 0.08)], "maglietta", -1.0, 0.012)
            if scopre:
                q.posa(m & (q.y > P(0, v + 0.030)[1]), "pelle", 1.6 + 3.2 * l)
                q.posa(q.tondo(*P(0.0, v + 0.014), max(0.4, 0.007 * s)), "pelle", 1.0) if s > 44 else None
        self.pezza([(-0.122, v + 0.008), (0.122, v + 0.008), (0.128, v - 0.036), (-0.128, v - 0.036)], "cuoio", 0.6, 3.4, 0.05, 0.03, dritta=True)
        if not dietro:
            q.posa(q.tondo(*P(0, v - 0.014), 0.031 * s, 0.025 * s), "oro", 2.4), q.posa(q.tondo(*P(0.003, v - 0.014), 0.015 * s, 0.011 * s), "cuoio", 0.8)
        orlo = 0.050 if scopre else -0.012
        if dietro:
            g = [self.pezza([(-0.142, v + orlo), (-0.146, v + 0.13), (-0.182, v + 0.32), (-0.186, v + 0.40), (-0.130, v + 0.462), (-0.05, v + 0.490), (0.05, v + 0.490), (0.130, v + 0.462), (0.186,
                v + 0.40), (0.182, v + 0.32), (0.146, v + 0.13), (0.142, v + orlo)], "giubbotto", 0.6, 4.6, 0.11, 0.09)]
            q.posa(q.tondo(*P(0, v + 0.185), 0.078 * s), "maglietta", 4.4), q.posa(q.tondo(*P(0, v + 0.185), 0.063 * s), "giubbotto", 1.2)
            q.posa(q.forma(*(P(a, v + 0.185 + b) for a, b in ((0.022, 0.058), (-0.036, -0.008), (-0.004, -0.004), (-0.020, -0.058), (0.036, 0.014), (0.004, 0.010))), dritta=True), "oro", 2.6)
            self.piega([(-0.17, v + 0.36), (-0.12, v + 0.30), (-0.10, v + 0.20)], "giubbotto"), self.piega([(0.17, v + 0.36), (0.13, v + 0.30), (0.11, v + 0.20)], "giubbotto")
        else:
            g = []
            for d in (-1, 1):
                k = self.pezza([(d * a, v + b) for a, b in ((0.146, orlo), (0.150, 0.13), (0.184, 0.32), (0.188, 0.40), (0.130, 0.462), (0.060, 0.488), (0.044, 0.41), (0.062, 0.24), (0.082,
                    orlo + 0.004))], "giubbotto", 0.7 + 0.3 * d, 4.4, 0.055, 0.05)
                q.ombra_di(k, -0.012 * d * s, 0.010 * s, 0.009 * s, 1.8, "maglietta")
                g.append(k)
                self.piega([(d * 0.17, v + 0.34), (d * 0.125, v + 0.27), (d * 0.090, v + 0.25)], "giubbotto")
                self.piega([(d * 0.146, v + 0.10), (d * 0.115, v + 0.075), (d * 0.085, v + 0.09)], "giubbotto", -1.1)
                if s > 26:                   # la cerniera, il taschino, il colletto rialzato
                    self.riga([(d * 0.050, v + 0.40), (d * 0.064, v + 0.24), (d * 0.083, v + orlo + 0.01)], 0.010, "bianco", 4.6 if d > 0 else 2.2)
                    self.riga([(d * 0.096, v + 0.175), (d * 0.134, v + 0.200)], 0.012, "giubbotto", 0.6), self.riga([(d * 0.096, v + 0.166), (d * 0.134, v + 0.191)], 0.007, "giubbotto", 4.8)
                q.posa(q.forma(*(P(d * a, v + b) for a, b in ((0.040, 0.505), (0.106, 0.476), (0.098, 0.400), (0.050, 0.425))), dritta=True), "giubbotto", 4.6 if d > 0 else 1.6)
        for k in g:                          # l'elastico in vita, a coste
            basso = k & (q.y > P(0, v + orlo + 0.036)[1])
            q.tocca(-1.3, "giubbotto", basso)
            if s > 60:
                q.tocca(1.0 * np.sign(np.sin((q.x - self.ax) / (0.0070 * s))), "giubbotto", basso)

    def foglio(self, m, ombra):
        q = self.q
        a = q.pixel({"": 0.25, "pelle": 0.3, "capelli": 0.15}, lambda nome, rampa, sole: rampa[2 if sole else 0] if nome not in ("bianco", "maglietta", "foulard") else rampa[1])
        f = Foglio(2.3, 2.75, m, 0.12)
        g = np.zeros((f.h, f.w), np.uint8)
        dx, dy = f.ax - self.ax, f.ay - self.ay
        y0, x0 = max(0, dy), max(0, dx)
        z = a[max(0, -dy) :, max(0, -dx) :]
        H, W = min(z.shape[0], f.h - y0), min(z.shape[1], f.w - x0)
        g[y0 : y0 + H, x0 : x0 + W] = z[:H, :W]
        f.metti(ombra_a_terra(g, f, m, -0.10, ombra + 0.10, 0.06, -0.015))
        return f


def via(m, posa):
    """Chi dà il via: capelli lunghi, fascia, giubbotto rosso aperto sulla maglietta bianca, jeans a zampa. 0 aspetta, 1 braccia al cielo, 2 giù di colpo, 3 di spalle."""
    if posa == 2:
        return via_giu(m)
    g = Ragazza(m)
    q, s, P = g.q, g.s, g.P
    su, dietro = posa == 1, posa == 3
    v = 0.975 if su else 0.95                # la vita; con le braccia al cielo è sulle punte
    if not dietro:
        g.capelli_dietro(v, 0.30)
    a = 0.025 if su else 0.0
    g.gamba([(-0.126, 0.95 + a), (-0.158, 0.83 + a), (-0.150, 0.64 + a), (-0.126, 0.47 + a), (-0.134, 0.30 + a), (-0.172, 0.12), (-0.192, 0.045 + a)], [(0.0, 0.90 + a), (-0.004, 0.80 + a),
        (-0.016, 0.64 + a), (-0.036, 0.47 + a), (-0.040, 0.30 + a), (-0.024, 0.12), (-0.014, 0.040 + a)], -1, (-0.108, 0))
    g.gamba([(0.126, 0.95 + a), (0.162, 0.82 + a), (0.166, 0.63 + a), (0.152, 0.46 + a), (0.170, 0.29 + a), (0.216, 0.12), (0.240, 0.050 + a)], [(0.0, 0.90 + a), (0.006, 0.80 + a), (0.032, 0.64 + a),
        (0.062, 0.46 + a), (0.070, 0.29 + a), (0.066, 0.12), (0.062, 0.036 + a)], 1, (0.158, 0))
    q.tocca(-1.9 * campana((q.x - g.ax) / (0.009 * s)), "jeans", (q.y > P(0, v - 0.03)[1]) & (q.y < P(0, v - 0.17)[1]))
    if dietro:
        for d in (-1, 1):                    # le tasche, con la cucitura d'oro
            q.posa(q.forma(*(P(d * a_, v + b) for a_, b in ((0.030, -0.062), (0.112, -0.055), (0.108, -0.140), (0.072, -0.160), (0.035, -0.140))), dritta=True), "jeans", 3.2 + d * 0.9)
            if s > 40:
                g.riga([(d * 0.034, v - 0.095), (d * 0.072, v - 0.118), (d * 0.109, v - 0.093)], 0.009, "oro", 1.0)
    else:
        for d in (-1, 1):                    # le tasche davanti e le pieghe dell'inguine
            g.piega([(d * 0.060, v - 0.045), (d * 0.085, v - 0.085), (d * 0.132, v - 0.095)], "jeans", -1.6, 0.008)
            g.piega([(d * 0.020, v - 0.155), (d * 0.065, v - 0.130), (d * 0.110, v - 0.135)], "jeans", -1.2, 0.012)
    if su:
        for d in (-1, 1):
            g.manica((d * 0.150, v + 0.405), (d * 0.236, v + 0.640), (d * 0.300, v + 0.870), d)
            g.mano(d * 0.304, v + 0.885, pi / 2 - d * 0.22, d, aperta=d < 0, pugno=d > 0)
        x, y = 0.316, v + 0.930
        g.fazzoletto([(x - 0.02, y + 0.03), (x + 0.07, y + 0.085), (x + 0.17, y + 0.040), (x + 0.28, y + 0.095), (x + 0.40, y + 0.050), (x + 0.37, y - 0.03), (x + 0.39, y - 0.12), (x + 0.27,
            y - 0.085), (x + 0.16, y - 0.135), (x + 0.07, y - 0.075), (x, y - 0.03)],
                     [((x, y), (x + 0.10, y + 0.02), (x + 0.21, y - 0.03), (x + 0.34, y + 0.01)), ((x + 0.03, y - 0.02), (x + 0.12, y - 0.06), (x + 0.24, y - 0.04), (x + 0.35, y - 0.08))],
                     ((x + 0.40, y + 0.050), (x + 0.37, y - 0.03), (x + 0.39, y - 0.12), (x + 0.27, y - 0.085), (x + 0.16, y - 0.135), (x + 0.07, y - 0.075)))
        q.posa(q.tondo(*P(x - 0.002, y - 0.006), 0.036 * s, 0.032 * s), "pelle", 4.0)
    g.busto(v, dietro, su)
    if not su:
        for d in (-1, 1):
            g.manica((d * 0.164, v + 0.395), (d * 0.214, v + 0.165), (d * 0.212, v - 0.055), d)
            g.mano(d * 0.212, v - 0.066, -pi / 2 - d * 0.06, d, pugno=d > 0)
        x, y = 0.216, v - 0.120
        g.fazzoletto([(x - 0.030, y + 0.015), (x + 0.030, y + 0.015), (x + 0.052, y - 0.09), (x + 0.048, y - 0.20), (x + 0.085, y - 0.33), (x + 0.020, y - 0.295), (x - 0.035, y - 0.355), (x - 0.034,
            y - 0.20), (x - 0.050, y - 0.09)],
                     [((x, y), (x + 0.012, y - 0.12), (x + 0.004, y - 0.28)), ((x + 0.022, y), (x + 0.036, y - 0.14), (x + 0.050, y - 0.28))],
                     ((x + 0.048, y - 0.20), (x + 0.085, y - 0.33), (x + 0.020, y - 0.295), (x - 0.035, y - 0.355), (x - 0.034, y - 0.20)))
        q.posa(q.tondo(*P(x - 0.003, y + 0.012), 0.036 * s, 0.026 * s), "pelle", 3.8)
    k = s * 1.14
    if dietro:
        X, Y = P(0, v + 0.650)
        Q = lambda a_, b: (X + a_ * k, Y - b * k)
        m_ = q.forma(*(Q(a_, b) for a_, b in ((-0.052, 0.122), (-0.098, 0.066), (-0.108, -0.03), (-0.124, -0.14), (-0.112, -0.235), (-0.05, -0.272), (0.02, -0.252), (0.080, -0.276), (0.120, -0.225),
            (0.126, -0.13), (0.110, -0.03), (0.102, 0.066), (0.054, 0.122), (0, 0.138))))
        l, _ = q.luce(q.gonfia(m_, 0.08 * k, 0.08 * k, 0.012 * k), giro=0.25)
        q.ombra_di(m_, -0.010 * s, 0.016 * s, 0.012 * s, 1.6, "giubbotto"), q.posa(m_, "capelli", 0.8 + 3.2 * l)
        for i in range(9 if s > 26 else 0):
            x = -0.088 + 0.022 * i
            q.ciocca([Q(x * 0.55, 0.118), Q(x, 0.02), Q(x * 1.15, -0.12), Q(x * 1.12 + 0.006 * (i % 3 - 1), -0.235 - 0.025 * (i % 2))], 0.030 * k, "capelli", 1.3 + 0.22 * i, rilievo=2.0)
        g.lustro(Q, k, 0.085), g.fascia(Q, k, 0.040, True)
        q.tratto([Q(0.0, 0.026), Q(0.014, -0.03), Q(0.030, -0.09)], max(0.9, 0.018 * k), "fascia", 4.4)
        q.tratto([Q(0.0, 0.026), Q(-0.010, -0.04), Q(-0.004, -0.10)], max(0.9, 0.018 * k), "fascia", 2.6)
        return g.foglio(m, 0.30)
    q.posa(q.forma(*(P(a_, v + b) for a_, b in ((-0.040, 0.60), (-0.040, 0.50), (-0.066, 0.462), (0.0, 0.425), (0.066, 0.462), (0.040, 0.50), (0.040, 0.60)))), "pelle",
        (1.6 if s > 50 else 3.0) + 1.6 * np.clip((q.x - g.ax) / (0.05 * s), -1, 1))
    Q = g.testa(0.0, v + 0.650, k, "aperta" if su else "chiusa")
    for d in (-1, 1):
        g.ciocche(Q, k, d, -0.185 if not su else -0.160, vento=0.012 if su else 0.0)
    g.lustro(Q, k), g.fascia(Q, k)
    return g.foglio(m, 0.30)


def via_giu(m):
    """Giù di colpo: ginocchia piegate, il busto di scorcio, la testa bassa davanti al petto, i capelli lanciati in avanti, il fazzoletto che è già partito."""
    g = Ragazza(m)
    q, s, P = g.q, g.s, g.P
    g.gamba([(-0.110, 0.86), (-0.195, 0.77), (-0.268, 0.60), (-0.262, 0.44), (-0.270, 0.29), (-0.330, 0.12), (-0.356, 0.045)], [(0.0, 0.77), (-0.040, 0.70), (-0.115, 0.55), (-0.160, 0.43),
        (-0.172, 0.29), (-0.176, 0.12), (-0.174, 0.038)], -1, (-0.270, 0))
    g.gamba([(0.110, 0.86), (0.198, 0.78), (0.285, 0.63), (0.272, 0.46), (0.262, 0.30), (0.300, 0.12), (0.322, 0.050)], [(0.0, 0.77), (0.045, 0.70), (0.130, 0.56), (0.170, 0.45), (0.160, 0.30),
        (0.146, 0.12), (0.142, 0.038)], 1, (0.236, 0))
    # il dorso del giubbotto, tondo sopra le spalle, e la maglietta che pende
    g.pezza([(-0.120, 0.80), (-0.150, 0.93), (-0.205, 1.08), (-0.185, 1.20), (-0.09, 1.262), (0.0, 1.275), (0.09, 1.262), (0.185, 1.20), (0.205, 1.08), (0.150, 0.93), (0.120, 0.80)], "giubbotto", 0.5,
        4.8, 0.12, 0.11)
    g.pezza([(-0.075, 0.79), (-0.090, 0.95), (-0.07, 1.10), (0.07, 1.10), (0.090, 0.95), (0.075, 0.79)], "maglietta", 0.5, 4.0, 0.07, 0.06)
    for d in (-1, 1):
        k = g.pezza([(d * a, b) for a, b in ((0.055, 1.13), (0.078, 0.96), (0.095, 0.77), (0.175, 0.80), (0.180, 0.97), (0.160, 1.13))], "giubbotto", 0.8 + 0.4 * d, 4.0, 0.05, 0.05)
        q.ombra_di(k, -0.012 * d * s, 0.010 * s, 0.010 * s, 1.6, "maglietta")
        if s > 26:
            g.riga([(d * 0.060, 1.08), (d * 0.080, 0.95), (d * 0.096, 0.785)], 0.010, "bianco", 4.6 if d > 0 else 2.2)
        g.piega([(d * 0.175, 0.95), (d * 0.135, 0.90), (d * 0.100, 0.91)], "giubbotto")
        g.manica((d * 0.180, 1.150), (d * 0.300, 0.910), (d * 0.372, 0.660), d, 0.122)
        g.mano(d * 0.376, 0.646, -pi / 2 + d * 0.20, d, aperta=True)
    k = s * 1.18
    X, Y = P(0.0, 1.170)
    Q = lambda a, b: (X + a * k, Y - b * k)
    for i, (x, y, t) in enumerate(((-0.385, 0.060, 0.9), (-0.365, -0.045, 1.5), (-0.300, -0.135, 1.1), (-0.235, -0.205, 1.7))):          # i capelli presi dallo slancio: tutti da una parte
        q.ciocca([Q(-0.02, 0.118 - 0.012 * i), Q(-0.105, 0.128 - 0.030 * i), Q(-0.200 + 0.012 * i, 0.105 - 0.058 * i), Q(x, y)], (0.074 - 0.006 * i) * k, "capelli", t, rilievo=2.4, bordo=1.2,
            punta=0.75)
    for i, (x, y) in enumerate(((0.196, -0.165), (0.158, -0.240))):
        q.ciocca([Q(0.03, 0.115), Q(0.104, 0.075), Q(0.150 - 0.015 * i, -0.03), Q(x, y)], 0.062 * k, "capelli", 2.2 - 0.4 * i, rilievo=2.4, bordo=1.2, punta=0.7)
    g.testa(0.0, 1.158, k, "aperta", 1.0)
    cap = q.forma(*(Q(a, b) for a, b in ((-0.090, 0.010), (-0.100, 0.070), (-0.066, 0.134), (0.0, 0.156), (0.066, 0.134), (0.100, 0.070), (0.090, 0.010), (0.050, 0.030), (0.0, 0.036), (-0.050,
        0.030))))
    l, _ = q.luce(q.gonfia(cap, 0.06 * k, 0.06 * k, 0.01 * k), giro=0.3)
    q.posa(cap, "capelli", 1.2 + 3.2 * l)
    for d in (-1, 1):
        for i in range(4):
            vola = 0.030 * (3 - i) * (1.9 if d < 0 else 0.8)
            q.ciocca([Q(d * 0.004, 0.146), Q(d * (0.046 + 0.006 * i), 0.120 - 0.010 * i), Q(d * (0.092 - 0.004 * i), 0.030), Q(d * (0.100 + vola * 0.5), -0.075), Q(d * (0.098 + vola),
                -0.205 + 0.020 * (3 - i))], 0.044 * k, "capelli", (1.6 if d < 0 else 2.5) - 0.2 * i, rilievo=2.2, bordo=1.2, punta=0.6)
    q.tratto([Q(0.0, 0.150), Q(0.001, 0.040)], max(0.7, 0.010 * k), "capelli", 0.5)
    g.lustro(Q, k, 0.110), g.fascia(Q, k, 0.018)
    x, y = 0.60, 0.92                        # il fazzoletto in volo
    g.fazzoletto([(x - 0.13, y - 0.09), (x - 0.06, y + 0.03), (x + 0.04, y + 0.01), (x + 0.14, y + 0.12), (x + 0.27, y + 0.11), (x + 0.21, y + 0.01), (x + 0.24, y - 0.10), (x + 0.12, y - 0.085),
        (x + 0.03, y - 0.18), (x - 0.05, y - 0.12)],
                 [((x - 0.10, y - 0.06), (x + 0.02, y - 0.06), (x + 0.12, y + 0.02), (x + 0.23, y + 0.08)), ((x - 0.02, y - 0.12), (x + 0.07, y - 0.10), (x + 0.20, y - 0.05))],
                 ((x + 0.14, y + 0.12), (x + 0.27, y + 0.11), (x + 0.21, y + 0.01), (x + 0.24, y - 0.10), (x + 0.12, y - 0.085), (x + 0.03, y - 0.18)))
    return g.foglio(m, 0.42)


# ------------------------------------------------------------------------------------------------------------------------- le case

DENTRO = {1: (((LUCI, 1), 8, (TERRA, 1), "corti"), ((MARE, 5), 9, (PAGLIA, 8), "lunghi"), ((CIPRESSO, 4), 6, (SISTEMA, 6), "corti")),
          2: (((TERRA, 3), 8, (TERRA, 2), "cappello"), None, ((NUVOLE, 5), 9, (TERRA, 4), "lunghi"))}


def bar(m, _=0):
    """Il Summit Cafe: tronchi, portico, vetri accesi, il monte di neon sul tetto, la catasta di legna, la ghiacciaia delle bibite."""
    f = Foglio(15.0, 7.9, m)
    r = np.random.default_rng(12)
    # il camino di pietra, a sinistra, dietro al tetto
    f.rett(-5.5, 0, -4.2, 6.5, c(ASFALTO, 3))
    for y in np.arange(0, 6.5, 0.24):
        x = -5.5 + 0.1 * r.random()
        while x < -4.25:
            w = 0.22 + 0.26 * r.random()
            t = r.random()
            f.rett(x, y, min(-4.2, x + w), y + 0.22, c(ASFALTO, 7 + 4 * t) if x < -4.75 else c(LUCI, 10 + 1.5 * t) if t > 0.55 else c(ASFALTO, 12))
            f.rett(x, y, min(-4.2, x + w), y + 0.05, c(ASFALTO, 3)), f.rett(x, y, x + 0.03, y + 0.22, c(ASFALTO, 3), 1)
            x += w
    f.rett(-5.62, 6.4, -4.08, 6.62, c(ASFALTO, 5)), f.rett(-5.62, 6.55, -4.08, 6.62, c(LUCI, 11))
    fumo(f, [(-4.86 - 0.17 * i - 0.05 * (i % 2), 6.72 + 0.16 * i, 0.13 + 0.030 * i) for i in range(6)], (1, 3, 5), 2, 0.5)
    # la parete di tronchi
    f.rett(-5.8, 0, 5.2, 3.3, c(TERRA, 1))
    for i in range(11):
        y = 0.05 + i * 0.30
        f.rett(-5.8, y, 5.2, y + 0.27, c(TERRA, 3)), f.rett(-5.8, y + 0.08, 5.2, y + 0.25, c(TERRA, 4)), f.rett(-5.8, y + 0.19, 5.2, y + 0.25, c(TERRA, 6))
        for d, x in ((-1, -5.8), (1, 5.2)):  # le teste incrociate
            f.tondo(x + 0.02 * d, y + 0.13, 0.17, c(TERRA, 2 if d < 0 else 4)), f.tondo(x + 0.03 * d, y + 0.13, 0.13, c(TERRA, 5) if d < 0 else c(PAGLIA, 8))
            f.tondo(x + 0.03 * d, y + 0.13, 0.06, c(TERRA, 4 if d < 0 else 7))
    # finestre accese, con dentro la gente, le lampade e le tendine a quadri
    def finestra(x0, x1, y0=1.05, y1=2.45, dentro=0):
        f.rett(x0 - 0.10, y0 - 0.12, x1 + 0.10, y1 + 0.10, c(TERRA, 1)), f.rett(x0 - 0.07, y0 - 0.09, x1 + 0.07, y1 + 0.07, c(TERRA, 8)), f.rett(x0, y0, x1, y1, c(PAGLIA, 11))
        f.rett(x0, y0, x1, y0 + 0.42, c(TERRA, 9)), f.rett(x0, y0 + 0.42, x1, y0 + 0.70, c(PAGLIA, 9)), f.rett(x0, y1 - 0.28, x1, y1, c(PAGLIA, 12))
        n = max(1, round((x1 - x0) / 0.85))
        vano = (x1 - x0) / n
        f.rett(x0, y0 + 0.78, x1, y0 + 0.82, c(TERRA, 7), 1)           # lo scaffale in fondo, con le bottiglie
        for i in range(int((x1 - x0) / 0.095)):
            x, h = x0 + 0.05 + i * 0.095, 0.07 + 0.07 * ((i * 7 + dentro) % 4) / 3
            f.rett(x, y0 + 0.82, x + 0.045, y0 + 0.82 + h, c((CIPRESSO, TERRA, LUCI, MARE)[(i * 5 + dentro) % 4], (6, 6, 2, 6)[(i * 5 + dentro) % 4])) if (i * 3 + dentro) % 5 else None
        for i in range(n):
            x = x0 + vano * (i + 0.5)
            f.linea(x, y1, x, y1 - 0.24, c(TERRA, 3), 1), f.poli([(x - 0.13, y1 - 0.34), (x + 0.13, y1 - 0.34), (x + 0.05, y1 - 0.21), (x - 0.05, y1 - 0.21)], c(LUCI, 3))
            f.rett(x - 0.09, y1 - 0.38, x + 0.09, y1 - 0.34, c(LUCI, 15))
        for i, chi in enumerate(DENTRO[dentro]):                       # chi mangia al banco: spalle, testa, capelli o cappello, ognuno nel suo vetro
            if chi is None:
                continue
            maglia, pelle, capelli, testa = chi
            x, z = x0 + vano * (i + 0.5) + 0.05 * (i % 2 * 2 - 1), y0 + 0.40
            f.poli([(x - 0.24, y0), (x - 0.23, z - 0.10), (x - 0.13, z), (x + 0.13, z), (x + 0.23, z - 0.10), (x + 0.24, y0)], c(maglia[0], maglia[1]))
            f.poli([(x + 0.10, y0), (x + 0.10, z), (x + 0.13, z), (x + 0.23, z - 0.10), (x + 0.24, y0)], c(maglia[0], maglia[1] + 2))
            f.rett(x - 0.045, z - 0.02, x + 0.045, z + 0.08, c(TERRA, pelle - 2))
            if testa == "lunghi":
                f.tondo(x, z + 0.17, 0.155, c(*capelli)), f.rett(x - 0.155, z - 0.06, x + 0.155, z + 0.17, c(*capelli))
            f.tondo(x, z + 0.17, 0.105, c(TERRA, pelle), 0.13), f.poli([(x + 0.03, z + 0.07), (x + 0.03, z + 0.27), (x + 0.09, z + 0.22), (x + 0.095, z + 0.12)], c(TERRA, pelle + 2))
            f.poli([(x - 0.12, z + 0.17), (x - 0.12, z + 0.27), (x - 0.06, z + 0.33), (x + 0.06, z + 0.33), (x + 0.12, z + 0.27), (x + 0.12, z + 0.19), (x + 0.07, z + 0.24), (x - 0.06, z + 0.25)],
                c(*capelli))
            if testa == "cappello":
                f.rett(x - 0.20, z + 0.235, x + 0.20, z + 0.275, c(PAGLIA, 5)), f.poli([(x - 0.11, z + 0.27), (x - 0.09, z + 0.39), (x + 0.09, z + 0.39), (x + 0.11, z + 0.27)], c(PAGLIA, 7))
            if m > 30:
                for d in (-0.035, 0.040):
                    f.rett(x + d, z + 0.165, x + d + 0.012, z + 0.190, c(TERRA, 0), 1)
                f.rett(x - 0.02, z + 0.095, x + 0.03, z + 0.105, c(TERRA, 2), 1)
        k = max(1, int((x1 - x0) / 0.12))
        for i in range(k):                   # la mantovana
            f.rett(x0 + i * (x1 - x0) / k, y1 - 0.15, x0 + (i + 1) * (x1 - x0) / k, y1, c(LUCI, 3) if i % 2 else c(NEUTRO, 13))
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            f.rett(x - 0.035, y0, x + 0.035, y1, c(TERRA, 5), 1)
        f.rett(x0, (y0 + y1) / 2 - 0.025, x1, (y0 + y1) / 2 + 0.025, c(TERRA, 5), 1)
        f.linea(x1 - 0.32, y0 + 0.75, x1 - 0.10, y0 + 1.10, c(PAGLIA, 15), max(1, 0.04 * m))
    finestra(-4.0, -1.35, dentro=1), finestra(1.35, 3.95, dentro=2)
    # la porta a zanzariera, socchiusa sulla luce
    f.rett(-0.72, 0.30, 0.72, 2.62, c(TERRA, 1)), f.rett(-0.64, 0.30, 0.64, 2.54, c(TERRA, 8)), f.rett(-0.54, 0.34, 0.54, 2.44, c(PAGLIA, 11)), f.rett(-0.54, 0.34, 0.54, 1.0, c(PAGLIA, 9))
    f.rett(-0.54, 0.34, 0.54, 0.55, c(TERRA, 9))
    f.linea(-0.54, 0.9, 0.54, 1.5, c(TERRA, 6), max(1, 0.05 * m)), f.linea(-0.54, 1.5, 0.54, 0.9, c(TERRA, 6), max(1, 0.05 * m)), f.rett(-0.54, 1.46, 0.54, 1.56, c(TERRA, 6))
    f.rett(0.40, 1.24, 0.48, 1.34, c(CROMO, 12))
    f.rett(-0.30, 1.86, 0.30, 2.14, c(SISTEMA, 6)), f.scritta("OPEN", 0, 1.93, 0.15, c(SISTEMA, 12))
    # il tetto grande: scandole, muschio sul filo basso, aghi di pino
    f.poli([(-6.5, 3.15), (-5.4, 5.35), (4.8, 5.35), (5.9, 3.15)], c(TERRA, 1))
    for i in range(9):
        y0, y1 = 3.18 + i * 0.24, 3.18 + (i + 1) * 0.24
        q = i * 0.24 / 2.2
        a, b_ = -6.45 + 1.1 * q, 5.85 - 1.1 * q
        x = a
        while x < b_:
            w = 0.20 + 0.20 * r.random()
            t = 2 + 2.4 * r.random() + (1.0 if x > 2 else 0) + 0.10 * i
            col = c(CIPRESSO, 3 + 2 * r.random()) if r.random() < 0.10 + 0.25 * (i < 2) else c(TERRA, t)
            f.rett(x, y0, min(b_, x + w - 0.02), y1 - 0.02, col)
            f.rett(x, y0, min(b_, x + w - 0.02), y0 + 0.05, c(TERRA, max(0, t - 2))) if m > 20 else None
            x += w
    f.linea(-5.4, 5.37, 4.8, 5.37, c(TERRA, 9), max(1, 0.07 * m)), f.linea(4.8, 5.37, 5.9, 3.15, c(PAGLIA, 9), max(1, 0.05 * m))
    # l'insegna sul tetto: il monte e la scritta di neon
    for x in (-2.9, -1.0, 1.0, 2.9):
        f.linea(x, 4.0, x, 5.5, c(ASFALTO, 3), max(1, 0.07 * m)), f.linea(x + 0.3, 4.0, x, 5.4, c(ASFALTO, 5), 1)
    f.poli([(-3.7, 4.75), (-3.7, 6.25), (-1.35, 6.25), (0.0, 7.55), (1.35, 6.25), (3.7, 6.25), (3.7, 4.75)], c(SISTEMA, 6))
    f.poli([(-3.6, 4.85), (-3.6, 6.15), (-1.31, 6.15), (0.0, 7.41), (1.31, 6.15), (3.6, 6.15), (3.6, 4.85)], c(CIELO, 1)), f.poli([(-3.6, 4.85), (-3.6, 5.05), (3.6, 5.05), (3.6, 4.85)], c(CIELO, 0))
    l = max(1, 0.055 * m)
    for a, b_ in (((-0.98, 6.32), (0.0, 7.22)), ((0.0, 7.22), (0.98, 6.32))):
        f.linea(*a, *b_, c(SISTEMA, 12), l)
    for a, b_ in (((-0.36, 6.88), (-0.17, 6.72)), ((-0.17, 6.72), (0.02, 6.86)), ((0.02, 6.86), (0.19, 6.70)), ((0.19, 6.70), (0.38, 6.86))):      # la neve in cima
        f.linea(*a, *b_, c(NEUTRO, 14), l)
    f.linea(-3.45, 4.98, 3.45, 4.98, c(SISTEMA, 7), l), f.linea(-3.45, 4.98, -3.45, 6.03, c(SISTEMA, 7), l), f.linea(3.45, 4.98, 3.45, 6.03, c(SISTEMA, 7), l)
    f.linea(-3.45, 6.03, -1.25, 6.03, c(SISTEMA, 7), l), f.linea(1.25, 6.03, 3.45, 6.03, c(SISTEMA, 7), l)
    f.scritta("SUMMIT CAFE", 0, 5.24, 0.62, c(SISTEMA, 8))
    # il portico: assito, gradini, pilastri, travi, la fila di lampadine
    f.rett(-5.4, 0.16, 4.8, 0.32, c(TERRA, 5)), f.rett(-5.4, 0.27, 4.8, 0.32, c(PAGLIA, 9)), f.rett(-5.4, 0, 4.8, 0.16, c(TERRA, 0)), f.rett(-0.9, 0, 0.9, 0.17, c(TERRA, 6))
    f.rett(-0.9, 0.12, 0.9, 0.17, c(PAGLIA, 9))
    tronco_dritto(f, -5.9, 3.02, 5.3, 3.02, 0.13)
    for x in (-5.2, -1.02, 1.02, 4.6):
        tronco_dritto(f, x, 0.30, x, 2.95, 0.10), f.linea(x + 0.08, 2.35, x + 0.55, 2.90, c(TERRA, 5), max(1, 0.08 * m)), f.linea(x - 0.08, 2.35, x - 0.55, 2.90, c(TERRA, 2), max(1, 0.08 * m))
    for a, b_ in ((-5.1, -1.12), (1.12, 4.5)):       # la ringhiera
        tronco_dritto(f, a, 0.98, b_, 0.98, 0.05), tronco_dritto(f, a, 0.55, b_, 0.55, 0.035)
        for x in np.arange(a + 0.3, b_, 0.42):
            f.linea(x, 0.5, x, 0.96, c(TERRA, 6), max(1, 0.045 * m))
    for i in range(27):
        x = -5.75 + i * 0.42
        y = 2.80 - 0.10 * sin(pi * ((i % 9) / 8))
        f.tondo(x, y, 0.055, c(LUCI, 15 if i % 3 else 9)), f.linea(x, y + 0.05, x + 0.42, 2.80 - 0.10 * sin(pi * (((i + 1) % 9) / 8)) + 0.05, c(ASFALTO, 2), 1) if i < 26 and m > 20 else None
    # il tappo gigante della bibita sulla parete, la ruota di carro, la ghiacciaia
    f.tondo(-4.72, 1.95, 0.40, c(SISTEMA, 6)), f.tondo(-4.72, 1.95, 0.37, c(LUCI, 3)), f.tondo(-4.66, 2.01, 0.30, c(SISTEMA, 7)), f.rett(-5.08, 1.82, -4.36, 2.08, c(NEUTRO, 14))
    f.scritta("DELMAR", -4.72, 1.87, 0.15, c(MARE, 3)), f.scritta("SODA", -4.72, 1.66, 0.10, c(NEUTRO, 14))
    f.rett(4.02, 0.30, 4.50, 1.60, c(SISTEMA, 6)), f.rett(4.05, 0.32, 4.47, 1.57, c(LUCI, 3)), f.rett(4.38, 0.32, 4.47, 1.57, c(LUCI, 5)), f.rett(4.09, 1.18, 4.40, 1.48, c(NEUTRO, 14))
    f.rett(4.09, 0.62, 4.40, 1.08, c(LUCI, 1)), f.scritta("COLD", 4.25, 1.28, 0.10, c(LUCI, 2))
    # la catasta di legna, a destra, sotto la sua tettoia
    f.poli([(5.25, 2.10), (5.25, 2.24), (7.1, 1.86), (7.1, 1.72)], c(TERRA, 4)), f.linea(5.25, 2.24, 7.1, 1.86, c(PAGLIA, 9), max(1, 0.04 * m)), f.rett(6.90, 0, 7.0, 1.78, c(TERRA, 6), 1)
    f.rett(5.3, 0, 6.9, 1.55, c(TERRA, 0))
    for j in range(6):
        for i in range(7 - j // 3):
            x, y, R = 5.44 + i * 0.23 + 0.11 * (j % 2), 0.13 + j * 0.225, 0.095 + 0.028 * r.random()
            f.tondo(x, y, R + 0.02, c(TERRA, 2)), f.tondo(x, y, R, c(PAGLIA, 7 + 2 * r.random())), f.tondo(x + 0.01, y + 0.01, R * 0.55, c(PAGLIA, 9 + 2 * r.random()))
            f.tondo(x, y, R * 0.18, c(TERRA, 6))
    f.linea(5.16, 0.0, 5.40, 1.0, c(TERRA, 9), max(1, 0.04 * m)), f.poli([(5.28, 0.92), (5.30, 1.12), (5.56, 1.12), (5.58, 0.90)], c(CROMO, 9))
    # il telefono a gettoni e un barile di fiori
    f.rett(-3.0 - 2.85, 1.2, -5.50, 1.9, c(CROMO, 5)), f.rett(-5.82, 1.23, -5.53, 1.87, c(MARE, 5)), f.rett(-5.78, 1.5, -5.60, 1.80, c(ASFALTO, 2)), f.rett(-5.58, 1.40, -5.54, 1.80, c(CROMO, 12))
    f.rett(1.30, 0.32, 1.84, 0.78, c(TERRA, 5)), f.rett(1.30, 0.40, 1.84, 0.45, c(ASFALTO, 4)), f.rett(1.30, 0.66, 1.84, 0.71, c(ASFALTO, 4)), f.rett(1.72, 0.32, 1.84, 0.78, c(TERRA, 9))
    P.chioma(f, 1.57, 0.90, 0.30, 0.18, 8, VERDE, 4.0, 5.0)
    for i in range(9):
        f.tondo(1.34 + 0.055 * i, 0.86 + 0.10 * ((i * 5) % 3) * 0.8, 0.035, c((LUCI, CIELO, PAGLIA)[i % 3], (4, 9, 12)[i % 3]))
    a = f.arr()
    a[f.ay + 1 :] = 0
    f.metti(pulisci(a) if m < 20 else a)
    return f


GUARDABOSCHI = 14                       # camicia blu e berretto chiaro: si stacca dai vetri accesi


def torre(m, _=0):
    """La torre degli incendi: quattro gambe di ferro, la scala a rampe, la cabina di vetro accesa con il guardaboschi, il tetto a punta."""
    f = Foglio(6.4, 14.4, m)
    base, cima = 2.25, 1.30
    def x_(y, k):
        return k * (base + (cima - base) * y / 10.2)
    ferro = max(1, 0.055 * m)
    piani = (0, 2.7, 5.2, 7.5, 10.2)
    for k0, k1, t in ((-0.52, 0.52, 3),):    # le due gambe dietro
        for k in (k0, k1):
            f.linea(x_(0, k), 0.35, x_(10.2, k * 1.35), 10.2, c(ASFALTO, 4), max(1, 0.09 * m))
    for y0, y1 in zip(piani, piani[1:]):
        f.linea(x_(y0, -1), y0, x_(y1, 1), y1, c(ASFALTO, 7), ferro), f.linea(x_(y0, 1), y0, x_(y1, -1), y1, c(CROMO, 5), ferro)
        f.linea(x_(y1, -1), y1, x_(y1, 1), y1, c(ASFALTO, 6), max(1, 0.08 * m)), f.linea(x_(y1, -1), y1 + 0.04, x_(y1, 1), y1 + 0.04, c(CROMO, 9), 1)
    for i, (y0, y1) in enumerate(zip(piani, piani[1:])):     # la scala: una rampa per piano, il corrimano, i gradini
        d = 1 if i % 2 else -1
        a, b_ = (x_(y0, -0.62 * d), y0), (x_(y1, 0.62 * d), y1)
        f.linea(*a, *b_, c(TERRA, 5), max(1, 0.10 * m)), f.linea(a[0], a[1] + 0.06, b_[0], b_[1] + 0.06, c(TERRA, 9), 1), f.linea(a[0], a[1] + 0.85, b_[0], b_[1] + 0.85, c(CROMO, 7), 1)
        if m > 12:
            for j in range(1, 9):
                q = j / 9
                x, y = a[0] + (b_[0] - a[0]) * q, a[1] + (b_[1] - a[1]) * q
                f.linea(x, y, x, y + 0.85, c(CROMO, 5), 1) if j % 2 else None
        f.rett(b_[0] - 0.42, y1 - 0.03, b_[0] + 0.42, y1 + 0.05, c(TERRA, 7), 1) if i < 3 else None
    f.linea(x_(0, -1), 0, x_(10.2, -1), 10.2, c(ASFALTO, 3), max(1, 0.15 * m)), f.linea(x_(0, 1), 0, x_(10.2, 1), 10.2, c(ASFALTO, 5), max(1, 0.15 * m))
    f.linea(x_(0, 1) + 0.05, 0, x_(10.2, 1) + 0.05, 10.2, c(LUCI, 11), max(1, 0.045 * m)), f.linea(x_(0, -1) + 0.05, 0, x_(10.2, -1) + 0.05, 10.2, c(CROMO, 8), 1)
    for k in (-1, 1):                        # i plinti
        f.poli([(k * base - 0.32, 0), (k * base - 0.22, 0.36), (k * base + 0.22, 0.36), (k * base + 0.32, 0)], c(ASFALTO, 9))
        f.poli([(k * base + 0.05, 0), (k * base + 0.05, 0.36), (k * base + 0.22, 0.36), (k * base + 0.32, 0)], c(LUCI, 11))
    # il ballatoio
    f.rett(-2.35, 10.12, 2.35, 10.32, c(TERRA, 2)), f.rett(-2.35, 10.26, 2.35, 10.32, c(PAGLIA, 9))
    for x in (-1.9, -0.7, 0.7, 1.9):
        f.linea(x * 0.68, 9.55, x, 10.12, c(TERRA, 3), max(1, 0.07 * m))
    # la cabina: zoccolo di legno, vetri tutt'attorno, il guardaboschi al binocolo e la tavola con la mappa
    f.rett(-1.62, 10.32, 1.62, 12.52, c(TERRA, 1)), f.rett(-1.56, 10.32, 1.56, 11.10, c(NEUTRO, 9)), f.rett(-1.56, 10.32, -0.3, 11.10, c(ASFALTO, 13)), f.rett(1.30, 10.32, 1.56, 11.10, c(LUCI, 13))
    for i in range(12 if m > 12 else 0):
        f.rett(-1.56 + i * 0.26, 10.32, -1.56 + i * 0.26 + 0.02, 11.10, c(ASFALTO, 9), 1)
    f.rett(-1.52, 11.14, 1.52, 12.42, c(PAGLIA, 11)), f.rett(-1.52, 11.14, 1.52, 11.46, c(TERRA, 10)), f.rett(-1.52, 12.12, 1.52, 12.42, c(PAGLIA, 13))
    f.linea(0.10, 12.42, 0.10, 12.16, c(TERRA, 2), 1), f.poli([(-0.10, 12.02), (0.30, 12.02), (0.18, 12.18), (0.02, 12.18)], c(CIPRESSO, 4)), f.rett(0.0, 11.96, 0.20, 12.02, c(LUCI, 15))
    if m >= 6:
        F.metti(f, 0.62, 11.14, m * 0.95, GUARDABOSCHI, "binocolo", False, ""), f.rett(-0.95, 11.14, -0.25, 11.36, c(TERRA, 4)), f.rett(-0.90, 11.36, -0.30, 11.41, c(NEUTRO, 13))
    for x in np.linspace(-1.56, 1.56, 6):
        f.rett(x - 0.03, 11.10, x + 0.03, 12.46, c(TERRA, 2), 1)
    f.rett(-1.56, 11.76, 1.56, 11.80, c(TERRA, 3), 1)
    # le imposte alzate a tettoia
    for i in range(5):
        x = -1.55 + i * 0.63
        f.poli([(x, 12.50), (x + 0.58, 12.50), (x + 0.66 + 0.02 * i, 12.32), (x - 0.06 + 0.02 * i, 12.32)], c(CIPRESSO, 5 if i < 3 else 7))
    f.poli([(-2.10, 12.50), (0.0, 13.75), (2.10, 12.50)], c(TERRA, 2)), f.poli([(0.0, 13.75), (2.10, 12.50), (0.35, 12.50)], c(TERRA, 6))
    if m > 16:
        for i in range(1, 6):
            q = i / 6
            f.linea(-2.10 * (1 - q), 12.50 + 1.25 * q, 0.35 * (1 - q), 12.50 + 1.25 * q, c(TERRA, 1), 1), f.linea(0.35 * (1 - q), 12.50 + 1.25 * q, 2.10 * (1 - q), 12.50 + 1.25 * q, c(TERRA, 4), 1)
    f.linea(0.0, 13.75, 2.10, 12.50, c(PAGLIA, 11), max(1, 0.05 * m)), f.linea(-2.10, 12.49, 2.10, 12.49, c(TERRA, 1), max(1, 0.05 * m)), f.linea(0, 13.7, 0, 14.35, c(CROMO, 9), 1)
    f.tondo(0, 14.05, 0.05, c(PAGLIA, 12))
    for x in np.arange(-2.3, 2.31, 0.46):    # la ringhiera del ballatoio, davanti
        f.linea(x, 10.3, x, 11.12, c(CROMO, 6 if x < 0.6 else 10), 1)
    for y in (10.72, 11.12):
        f.linea(-2.33, y, 2.33, y, c(CROMO, 10), max(1, 0.04 * m))
    f.metti(pulisci(f.arr()))
    return f


# ------------------------------------------------------------------------------------------------------------------------- le auto ferme

class Scocca:
    """Un'auto parcheggiata vista di tre quarti: punti in metri (x verso il muso, y verso il fianco che si vede, z in su), prospettiva vera da undici metri."""

    def __init__(self, m, gira, larga=6.4, alta=2.5, occhio=1.55, lontano=11.0):
        self.f, self.m = Foglio(larga, alta, m, 0.42), m
        self.v, self.l = (sin(gira), cos(gira)), (-cos(gira) * (1 if gira > 0 else -1), abs(sin(gira)))
        self.occhio, self.lontano = occhio, lontano

    def q(self, x, y, z):
        px, pz = x * self.v[0] + y * self.l[0], x * self.v[1] + y * self.l[1]
        k = self.lontano / (self.lontano - pz)
        return px * k, self.occhio + (z - self.occhio) * k

    def poli(self, punti, col):
        self.f.poli([self.q(*p) for p in punti], col)

    def linea(self, punti, col, s=0.0):
        self.f.d.line([self.f.p(*self.q(*p)) for p in punti], fill=col, width=max(1, round(s * self.m)))

    def fianco(self, y, punti, col):
        self.poli([(x, y, z) for x, z in punti], col)

    def fronte(self, x, punti, col):
        self.poli([(x, y, z) for y, z in punti], col)

    def ruota(self, x, y, r, fascia, coppa, fuori=1):
        """Gomma, fascia bianca, coppa cromata: cerchi veri messi in prospettiva."""
        def giro(k, dy=0.0):
            return [(x + r * k * cos(a), y + dy, r + r * k * sin(a)) for a in np.linspace(0, 2 * pi, 28, endpoint=False)]
        self.poli(giro(1.0, -0.20), c(SISTEMA, 6)), self.poli(giro(1.0), c(ASFALTO, 1)), self.poli(giro(0.94), c(ASFALTO, 3))
        self.poli(giro(0.74), fascia), self.poli(giro(0.64), c(ASFALTO, 1)), self.poli(giro(0.58), c(CROMO, 5)), self.poli([p for p in giro(0.52, 0.02)], coppa)
        self.poli([(x + r * (0.10 + 0.22 * cos(a)), y + 0.03, r + r * (0.12 + 0.22 * sin(a))) for a in np.linspace(0, 2 * pi, 14, endpoint=False)], c(CROMO, 13))
        self.poli(giro(0.13, 0.04), c(CROMO, 7))

    def chiudi(self, ombra):
        a = pulisci(P.bordo(self.f.arr(), c(SISTEMA, 6)))
        g = Image.new("L", (self.f.w, self.f.h), 0)
        ImageDraw.Draw(g).polygon([self.f.p(*self.q(x, y, 0)) for x, y in ombra], fill=1)
        self.f.metti(np.where((a == 0) & (np.array(g) > 0), OMBRA, a))
        return self.f


def muso(s, x, W, col, fari=0.66):
    """La faccia dell'auto: mascherina, fari doppi spenti, paraurti, targa."""
    base, chiaro, scuro = col
    s.fronte(x, ((-W, 0.38), (W, 0.38), (W, 0.86), (W * 0.94, 0.94), (-W * 0.94, 0.94), (-W, 0.86)), base)
    s.fronte(x, ((-W * 0.94, 0.94), (W * 0.94, 0.94), (W * 0.98, 0.88), (-W * 0.98, 0.88)), chiaro)
    s.fronte(x + 0.01, ((-W * 0.90, 0.52), (W * 0.90, 0.52), (W * 0.90, 0.80), (-W * 0.90, 0.80)), c(CROMO, 9))
    s.fronte(x + 0.01, ((-W * 0.52, 0.545), (W * 0.52, 0.545), (W * 0.52, 0.775), (-W * 0.52, 0.775)), c(SISTEMA, 6))
    if s.m > 20:
        for i in range(5):
            z = 0.565 + i * 0.045
            s.linea([(x + 0.02, -W * 0.51, z), (x + 0.02, W * 0.51, z)], c(CROMO, 7 if i % 2 else 11), 0.012)
        for i in range(-4, 5):
            s.linea([(x + 0.02, W * 0.11 * i, 0.55), (x + 0.02, W * 0.11 * i, 0.77)], c(CROMO, 4), 0.010)
    for d in (-1, 1):
        for k in (0.62, 0.81):
            giro = lambda r: [(x + 0.03, d * W * k + r * cos(a), fari + r * sin(a)) for a in np.linspace(0, 2 * pi, 18, endpoint=False)]
            s.poli(giro(0.098), c(CROMO, 5)), s.poli(giro(0.084), c(VETRO, 11)), s.poli([(px, py + 0.012, pz + 0.018) for px, py, pz in giro(0.048)], c(CROMO, 12))
        s.fronte(x + 0.02, ((d * W * 0.80, 0.41), (d * W * 0.95, 0.41), (d * W * 0.95, 0.46), (d * W * 0.80, 0.46)), c(TERRA, 9))


def paraurti(s, x, W, z=0.36):
    for d0, d1, col in ((-0.07, 0.00, c(CROMO, 3)), (-0.01, 0.045, c(CROMO, 8)), (0.035, 0.085, c(CROMO, 13))):
        s.poli([(x + 0.10, -W, z + d0), (x + 0.10, W, z + d0), (x + 0.10, W, z + d1), (x + 0.10, -W, z + d1)], col)
        s.poli([(x + 0.10, W, z + d0), (x - 0.40, W + 0.03, z + d0), (x - 0.40, W + 0.03, z + d1), (x + 0.10, W, z + d1)], col)
    s.fronte(x + 0.115, ((-0.20, z - 0.11), (0.20, z - 0.11), (0.20, z + 0.05), (-0.20, z + 0.05)), c(SISTEMA, 6))
    s.fronte(x + 0.12, ((-0.18, z - 0.095), (0.18, z - 0.095), (0.18, z + 0.035), (-0.18, z + 0.035)), c(PAGLIA, 11))
    if s.m > 30:
        for i in range(6):
            s.linea([(x + 0.13, -0.14 + i * 0.056, z - 0.07), (x + 0.13, -0.14 + i * 0.056, z + 0.01)], c(SISTEMA, 6), 0.02) if i != 2 else None


def familiare(m, _=0):
    """La Delmar Ranch Wagon di qualcuno, con i fianchi di legno: muso a sinistra, il fianco in pieno sole, i bagagli sul tetto."""
    s = Scocca(m, -0.93)
    W, chiaro, base, scuro = 0.96, c(MARE, 12), c(MARE, 9), c(MARE, 5)
    s.poli([(2.4, -W, 0.24), (2.4, W, 0.24), (-2.5, W, 0.24), (-2.5, -W, 0.24)], c(SISTEMA, 6))
    s.ruota(1.62, -W + 0.16, 0.35, c(NEUTRO, 9), c(CROMO, 7))
    muso(s, 2.50, W, (c(MARE, 6), c(MARE, 9), c(MARE, 4)))
    # il fianco
    sagoma = [(2.50, 0.30), (2.50, 0.86), (2.40, 0.93), (0.95, 0.98), (-2.50, 0.98), (-2.58, 0.80), (-2.58, 0.34), (-2.45, 0.26), (2.40, 0.26)]
    s.fianco(W, sagoma, base), s.fianco(W, [(2.48, 0.84), (2.40, 0.93), (0.95, 0.98), (-2.50, 0.98), (-2.55, 0.89), (0.95, 0.89)], chiaro)
    s.fianco(W, [(2.50, 0.30), (2.50, 0.44), (-2.58, 0.44), (-2.58, 0.34), (-2.45, 0.26), (2.40, 0.26)], scuro)
    # le tavole di legno con la cornice chiara
    s.fianco(W + 0.005, [(2.28, 0.46), (2.28, 0.80), (0.95, 0.86), (-2.50, 0.86), (-2.52, 0.46)], c(PAGLIA, 11))
    s.fianco(W + 0.006, [(2.22, 0.50), (2.22, 0.765), (0.95, 0.82), (-2.45, 0.82), (-2.47, 0.50)], c(TERRA, 6))
    r = np.random.default_rng(6)
    if m > 12:
        for i in range(4):
            z = 0.56 + i * 0.066
            s.linea([(2.20, W + 0.01, z - 0.012 * (i > 2)), (0.9, W + 0.01, z), (-2.46, W + 0.01, z)], c(TERRA, 4), 0.010)
        for _ in range(int(m * 0.7)):
            x, z = -2.4 + 4.3 * r.random(), 0.52 + 0.22 * r.random()
            s.linea([(x, W + 0.01, z), (x + 0.10 + 0.2 * r.random(), W + 0.01, z)], c(TERRA, 8 if r.random() < 0.6 else 5), 0.008)
        for x in (1.02, -0.02, -1.02, -1.98):
            s.linea([(x, W + 0.012, 0.47), (x, W + 0.012, 0.86)], c(PAGLIA, 11), 0.04), s.linea([(x + 0.028, W + 0.012, 0.47), (x + 0.028, W + 0.012, 0.86)], c(TERRA, 3), 0.01)
    # cofano, montanti, tetto, vetri
    s.poli([(2.50, -W * 0.94, 0.94), (2.50, W * 0.94, 0.94), (2.50, W, 0.86), (2.40, W + 0.003, 0.925), (0.95, W + 0.003, 0.975), (0.95, -W, 0.98), (2.40, -W, 0.93)], c(MARE, 10))
    s.poli([(2.50, -W * 0.94, 0.94), (2.50, -W * 0.2, 0.945), (0.95, -W * 0.2, 1.01), (0.95, -W * 0.95, 1.00)], c(MARE, 7)), s.linea([(2.44, 0, 0.95), (0.98, 0, 1.02)], chiaro, 0.03)
    A, T = W - 0.05, W - 0.20
    s.poli([(0.98, W + 0.003, 0.965), (0.98, A, 1.0), (-2.50, A, 1.0), (-2.52, W + 0.003, 0.965)], chiaro)          # la spalla fra il fianco e i vetri
    s.poli([(0.98, -A, 0.99), (0.98, A, 0.99), (0.32, T, 1.44), (0.32, -T, 1.44)], c(CROMO, 10))
    s.poli([(0.95, -A * 0.93, 1.02), (0.95, A * 0.93, 1.02), (0.34, T * 0.93, 1.41), (0.34, -T * 0.93, 1.41)], c(VETRO, 4))
    s.poli([(0.95, -A * 0.93, 1.02), (0.95, -A * 0.35, 1.02), (0.34, -T * 0.05, 1.41), (0.34, -T * 0.60, 1.41)], c(VETRO, 7))
    s.poli([(0.98, A, 0.99), (0.32, T, 1.44), (-2.22, T, 1.44), (-2.50, A, 0.98)], base)
    for x0, x1, t0, t1 in ((0.78, 0.06, 0.26, 0.02), (-0.04, -0.94, -0.06, -0.94), (-1.04, -2.30, -1.04, -2.12)):
        s.poli([(x0, A, 1.03), (t0, T + 0.02, 1.38), (t1, T + 0.02, 1.38), (x1, A, 1.03)], c(VETRO, 5))
        s.poli([(x0 + (x1 - x0) * 0.25, A + 0.005, 1.03), (t0 + (t1 - t0) * 0.42, T + 0.025, 1.38), (t0 + (t1 - t0) * 0.62, T + 0.025, 1.38), (x0 + (x1 - x0) * 0.50, A + 0.005, 1.03)], c(VETRO, 10))
    s.linea([(0.98, A + 0.01, 1.00), (-2.48, A + 0.01, 0.995)], c(CROMO, 13), 0.03)
    s.poli([(0.36, -T, 1.44), (0.36, T, 1.44), (-2.24, T, 1.45), (-2.24, -T, 1.45)], c(NEUTRO, 11)), s.linea([(0.36, T, 1.44), (-2.24, T, 1.45)], c(NEUTRO, 14), 0.03)
    # il portapacchi: valigia, sacco a pelo, tenda arrotolata
    def cassa(x0, x1, y0, y1, z0, z1, col, su, lato):
        s.poli([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], col), s.poli([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], lato)
        s.poli([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], su)
    cassa(-1.95, -1.15, -0.45, 0.45, 1.52, 1.76, c(CIPRESSO, 5), c(CIPRESSO, 9), c(CIPRESSO, 7)), cassa(-1.05, -0.35, -0.50, 0.30, 1.52, 1.72, c(TERRA, 5), c(TERRA, 10), c(TERRA, 8))
    if m > 16:
        for x in (-1.75, -1.35):
            s.linea([(x, 0.455, 1.52), (x, 0.455, 1.76), (x, -0.4, 1.765)], c(PAGLIA, 11), 0.03)
        s.linea([(-0.70, 0.305, 1.66), (-0.62, 0.305, 1.68), (-0.54, 0.305, 1.66)], c(TERRA, 2), 0.03)
    for z in (1.50, 1.58):
        s.linea([(0.0, T - 0.08, z), (-2.1, T - 0.08, z)], c(CROMO, 12), 0.02), s.linea([(0.0, T - 0.08, z), (0.0, -T + 0.08, z)], c(CROMO, 8), 0.02)
    # porte, maniglie, specchio, ruote
    if m > 16:
        for x in (0.88, -0.10, -1.02):
            s.linea([(x, W + 0.012, 0.34), (x, W + 0.012, 0.96)], c(MARE, 2), 0.012)
        for x in (0.08, -0.88):
            s.linea([(x, W + 0.03, 0.915), (x + 0.16, W + 0.03, 0.915)], c(CROMO, 14), 0.03)
        s.poli([(0.72, A + 0.10, 1.04), (0.72, A + 0.22, 1.04), (0.72, A + 0.22, 1.13), (0.72, A + 0.10, 1.13)], c(CROMO, 9))
        s.linea([(2.42, W + 0.012, 0.88), (0.95, W + 0.012, 0.935)], c(CROMO, 13), 0.02)
    for x in (1.62, -1.55):
        s.poli([(x + 0.43 * cos(a), W + 0.012, 0.35 + 0.42 * sin(a)) for a in np.linspace(-0.25, pi + 0.25, 20)], c(SISTEMA, 6)), s.ruota(x, W - 0.02, 0.35, c(NEUTRO, 13), c(CROMO, 10))
    paraurti(s, 2.50, W)
    return s.chiudi([(2.3, -1.0), (2.65, 1.25), (-2.6, 1.55), (-2.9, 0.2), (-2.6, -1.0)])


def pickup(m, _=0):
    """Un pickup da lavoro col fieno: muso a destra in pieno sole, il fianco in ombra, tre balle nel cassone."""
    s = Scocca(m, 0.90, 6.4, 2.6)
    W = 0.94
    lato, lato_su, lato_giu, faccia, cofano = c(CIPRESSO, 5), c(CIPRESSO, 8), c(CIPRESSO, 3), c(VERDE, 8), c(VERDE, 7)
    s.poli([(2.3, -W, 0.30), (2.3, W, 0.30), (-2.4, W, 0.30), (-2.4, -W, 0.30)], c(SISTEMA, 6))
    s.ruota(1.55, -W + 0.16, 0.38, c(ASFALTO, 5), c(CROMO, 7))
    # il cassone: la sponda lontana, le balle, poi la sponda vicina
    s.poli([(-0.45, -W, 0.70), (-2.35, -W, 0.70), (-2.35, -W, 1.12), (-0.45, -W, 1.12)], c(CIPRESSO, 2))
    def balla(x0, y0, z0, lx=0.95, ly=0.50, lz=0.44):
        x1, y1, z1 = x0 + lx, y0 + ly, z0 + lz
        s.poli([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], c(PAGLIA, 10)), s.poli([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], c(PAGLIA, 6))
        s.poli([(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)], c(PAGLIA, 11))
        r = np.random.default_rng(int(x0 * 100) & 255)
        for _ in range(int(m * 0.55)):
            a, b_ = x0 + lx * r.random(), z0 + 0.03 + (lz - 0.06) * r.random()
            s.linea([(a, y1 + 0.005, b_), (a + 0.09, y1 + 0.005, b_ + 0.03 * (r.random() - 0.5))], c(PAGLIA, 8 if r.random() < 0.5 else 4), 0.008)
            a, b_ = y0 + ly * r.random(), z0 + 0.03 + (lz - 0.06) * r.random()
            s.linea([(x1 + 0.005, a, b_), (x1 + 0.005, a + 0.07, b_ + 0.03 * (r.random() - 0.5))], c(PAGLIA, 12 if r.random() < 0.5 else 8), 0.008)
        if m > 14:
            for k in (0.28, 0.72):
                s.linea([(x0 + lx * k, y1 + 0.01, z0), (x0 + lx * k, y1 + 0.01, z1), (x0 + lx * k, y0, z1 + 0.005)], c(TERRA, 4), 0.014)
    balla(-2.25, -0.80, 0.72), balla(-1.40, -0.80, 0.72), balla(-2.25, -0.25, 0.72), balla(-1.40, -0.25, 0.72), balla(-2.25, 0.30, 0.72), balla(-1.40, 0.30, 0.72), balla(-1.95, -0.30, 1.16)
    balla(-1.98, 0.22, 1.16)
    muso(s, 2.36, W, (faccia, c(VERDE, 10), c(VERDE, 5)), 0.68)
    # il fianco: parafango, porta, cassone
    s.fianco(W, [(2.36, 0.36), (2.36, 0.88), (2.24, 0.97), (0.80, 1.04), (-0.42, 1.04), (-0.42, 0.36)], lato)
    s.fianco(W, [(2.36, 0.80), (2.24, 0.97), (0.80, 1.04), (-0.42, 1.04), (-0.42, 0.95), (0.80, 0.95), (2.30, 0.86)], lato_su)
    s.fianco(W, [(2.36, 0.36), (2.36, 0.52), (-0.42, 0.52), (-0.42, 0.36)], lato_giu)
    s.fianco(W - 0.04, [(-0.40, 0.40), (-0.40, 1.03), (-0.54, 1.10), (-0.54, 0.40)], c(CIPRESSO, 1))          # il vuoto fra cabina e cassone
    s.fianco(W + 0.02, [(-0.50, 0.40), (-0.50, 1.14), (-2.42, 1.14), (-2.42, 0.40)], lato), s.fianco(W + 0.02, [(-0.50, 1.07), (-0.50, 1.14), (-2.42, 1.14), (-2.42, 1.07)], lato_su)
    s.fianco(W + 0.02, [(-0.50, 0.40), (-0.50, 0.54), (-2.42, 0.54), (-2.42, 0.40)], lato_giu), s.linea([(-0.50, W + 0.02, 1.15), (-2.42, W + 0.02, 1.15)], c(VERDE, 10), 0.025)
    # cofano e cabina, con il tetto crema
    s.poli([(2.36, -W * 0.94, 0.94), (2.36, W * 0.94, 0.94), (2.36, W, 0.86), (2.24, W + 0.003, 0.965), (0.80, W + 0.003, 1.035), (0.80, -W * 0.95, 1.06)], cofano)
    s.poli([(2.36, 0.10, 0.95), (2.36, -W * 0.94, 0.94), (0.80, -W * 0.95, 1.06), (0.80, 0.10, 1.07)], c(VERDE, 9)), s.linea([(2.28, 0.10, 0.98), (0.84, 0.10, 1.08)], c(VERDE, 11), 0.03)
    A, T = W - 0.05, W - 0.17
    s.poli([(0.90, W + 0.003, 1.02), (0.90, A, 1.06), (-0.44, A, 1.06), (-0.44, W + 0.003, 1.02)], lato_su)
    s.poli([(0.84, -A, 1.05), (0.84, A, 1.05), (0.38, T, 1.66), (0.38, -T, 1.66)], c(NEUTRO, 12))
    s.poli([(0.82, -A * 0.92, 1.09), (0.82, A * 0.92, 1.09), (0.42, T * 0.93, 1.61), (0.42, -T * 0.93, 1.61)], c(VETRO, 5))
    s.poli([(0.82, -A * 0.75, 1.09), (0.82, -A * 0.15, 1.09), (0.42, -T * 0.45, 1.61), (0.42, -T * 0.88, 1.61)], c(LUCI, 11))
    s.poli([(0.82, A * 0.10, 1.09), (0.82, A * 0.24, 1.09), (0.42, -T * 0.05, 1.61), (0.42, -T * 0.16, 1.61)], c(VETRO, 10))
    s.poli([(0.84, A, 1.04), (0.38, T, 1.66), (-0.36, T, 1.66), (-0.44, A, 1.04)], c(ASFALTO, 12))
    s.poli([(0.66, A + 0.005, 1.09), (0.32, T + 0.02, 1.60), (-0.22, T + 0.02, 1.60), (-0.27, A + 0.005, 1.09)], c(VETRO, 3))
    s.poli([(0.44, A + 0.008, 1.09), (0.10, T + 0.024, 1.60), (-0.04, T + 0.024, 1.60), (0.26, A + 0.008, 1.09)], c(VETRO, 7))
    s.poli([(0.42, -T, 1.66), (0.42, T, 1.66), (-0.38, T, 1.68), (-0.38, -T, 1.68)], c(NEUTRO, 13)), s.linea([(0.42, T, 1.66), (-0.38, T, 1.68)], c(NEUTRO, 9), 0.025)
    if m > 16:
        for x in (0.74, -0.38):
            s.linea([(x, W + 0.012, 0.42), (x, W + 0.012, 1.02)], c(CIPRESSO, 1), 0.012)
        s.linea([(-0.28, W + 0.03, 0.93), (-0.12, W + 0.03, 0.93)], c(CROMO, 11), 0.03), s.linea([(2.30, W + 0.012, 0.76), (-0.40, W + 0.012, 0.80)], c(CROMO, 9), 0.02)
        s.linea([(-0.52, W + 0.03, 0.80), (-2.40, W + 0.03, 0.80)], c(CROMO, 8), 0.02)
        s.poli([(0.70, A + 0.12, 1.16), (0.70, A + 0.24, 1.16), (0.70, A + 0.24, 1.36), (0.70, A + 0.12, 1.36)], c(CROMO, 10)), s.linea([(0.72, A, 1.10), (0.70, A + 0.18, 1.18)], c(CROMO, 6), 0.02)
    f = s.f
    if m > 30:                               # la scritta sulla porta, un poco sbiadita
        x, y = s.q(0.18, W + 0.02, 0.66)
        f.scritta("RANCH", x, y, 0.09, c(CIPRESSO, 10))
    r = np.random.default_rng(3)
    for x0, x1 in ((-2.42, -0.50), (-0.42, 2.30)):                     # il fango secco in basso: una fascia sfrangiata, due toni
        for t, alto in ((2, 0.13), (4, 0.07)):
            xs = np.linspace(x0, x1, int((x1 - x0) * 14))
            s.fianco(W + 0.025, [(x0, 0.38)] + [(x, 0.40 + alto * (0.25 + r.random() * (0.6 + 0.6 * campana((x - 1.0) / 0.35) + 0.6 * campana((x + 2.05) / 0.35)))) for x in xs] + [(x1, 0.38)],
                c(TERRA, t))
    for x in (1.55, -1.50):
        s.poli([(x + 0.48 * cos(a), W + 0.028, 0.38 + 0.46 * sin(a)) for a in np.linspace(-0.1, pi + 0.1, 20)], c(SISTEMA, 6)), s.ruota(x, W - 0.02, 0.38, c(ASFALTO, 4), c(CROMO, 8))
    paraurti(s, 2.36, W, 0.42)
    return s.chiudi([(2.4, -0.95), (2.5, 1.2), (-2.6, 1.7), (-2.8, 0.3), (-2.4, -0.95)])


COSE = {
    # il pieno e regolare; la douglasia magra, rada, con le punte in su; il vecchio che ha perso i rami bassi; il giovane, tondo fino a terra
    "abete_1": (abete, (11, 11.0, 5.4), MISURE),
    "abete_2": (abete, (29, 14.0, 5.2, AGHI_BLU, dict(cade=0.24, ricci=0.42, passo=0.78, vuoti=0.10, folto=7, strano=0.62, spiragli=0.34, piede=1.7, forma=0.72, frangia=0.42, storto=0.18)), MISURE),
    "abete_3": (abete, (47, 17.0, 6.8, AGHI, dict(cade=0.62, ricci=0.20, passo=0.84, vuoti=0.14, strano=0.80, spiragli=0.24, piede=3.1, forma=0.62, frangia=0.62, storto=-0.30, monconi=9)), MISURE),
    "abete_4": (abete, (83, 9.0, 5.2, AGHI_GIOVANE, dict(cade=0.16, ricci=0.30, passo=0.52, strano=0.22, spiragli=0.05, piede=0.25, forma=1.02, frangia=0.40, base=4.9, luce=2.9)), MISURE),
    "pino_1": (pino, (5, 15.0, 6.4), MISURE), "pino_2": (pino, (17, 18.0, 6.4, AGHI_PINO, dict(chioma=0.56, palchi=12, punta=0.98, storto=0.12, ciuffo=0.50)), MISURE),
    "pino_3": (pino, (31, 12.0, 6.6, AGHI_PINO, dict(chioma=0.38, palchi=6, punta=0.30, storto=0.75, ciuffo=0.56, base=5.0)), MISURE),
    "secco_1": (secco, (3,), MISURE), "manzanita_1": (manzanita, (4,), MISURE), "manzanita_2": (manzanita, (9, 2.2), MISURE),
    "felce_1": (felce, (2,), MISURE[:7]), "felce_2": (felce, (6,), MISURE[:7]),
    **{f"roccia_{i + 1}": (parete, (s, alto), MISURE) for i, (s, alto) in enumerate(((101, 3.2), (207, 4.0), (311, 4.8), (419, 3.6), (523, 5.4)))},
    **{f"masso_{i + 1}": (masso, (s, alto), MISURE) for i, (s, alto) in enumerate(((7, 0.9), (12, 1.5), (21, 2.4)))},
    **{f"cascata_{i}": (parete, (523, 5.4, 6.6, i), MISURE) for i in range(3)},
    "barile": (barile, (), MISURE), **{f"barile_giu_{i}": (barile_giu, (i,), MISURE) for i in range(4)}, "paletto": (paletto, (), MISURE),
    "tornante_s": (tornante, (-1,), MISURE), "tornante_d": (tornante, (1,), MISURE), "pendenza": (pendenza, (), MISURE), "frana": (frana, (), MISURE),
    "quota_1": (quota, (1800,), MISURE), "quota_2": (quota, (1950,), MISURE), "quota_3": (quota, (2100,), MISURE),
    "belvedere": (belvedere, (), MISURE), "valico": (valico, (), MISURE), **{f"torcia_{i}": (torcia, (i,), MISURE) for i in range(3)},
    **{f"fuoco_{i}": (fuoco, (i,), MISURE) for i in range(3)}, "traliccio": (traliccio, (), MISURE),
    **{f"via_{i}": (via, (i,), MISURE) for i in range(3)}, "via_dietro": (via, (3,), MISURE),
    **{f"folla_{g}_{p}": (folla, (g, p), MISURE) for g in GRUPPI for p in (0, 1)},
    "bar": (bar, (), MISURE), "torre": (torre, (), MISURE), "pickup": (pickup, (), MISURE), "familiare": (familiare, (), MISURE),
    "cime_1": (cime, (3,), MISURE[3:]), "cime_2": (cime, (13, 28.0, 12.0), MISURE[3:]), "cime_3": (cime, (23, 22.0, 8.0), MISURE[3:]),
}


# ------------------------------------------------------------------------------------------------------------------------- impaginazione

def lavoro(q):
    P.COSE = COSE
    return q, P.disegna(*q)


def main():
    from concurrent.futures import ProcessPoolExecutor

    from fogli import impagina, salva
    elenco = [(n, m) for n, (_, _, misure) in COSE.items() for m in misure]
    with ProcessPoolExecutor(6) as ex:
        fatti = dict(ex.map(lavoro, elenco, chunksize=2))
    foglio, posti = impagina([fatti[q][0] for q in elenco])
    salva(foglio, PAL, USCITA / "passo.png")
    righe = ["# nome misura(px/m)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for q, (x, y) in zip(elenco, posti):
        d, ax, ay = fatti[q]
        righe.append(f"{q[0]} {q[1]:g} {x} {y} {d.shape[1]} {d.shape[0]} {ax} {ay}")
    (USCITA / "passo.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(COSE)} oggetti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        P.COSE = COSE
        P.prova(*sys.argv[2:])
    else:
        main()
