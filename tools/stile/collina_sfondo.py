#!/usr/bin/env python3
"""Fondali della Collina: il cielo dell'ora blu e la città illuminata che si apre a chi scollina.

  python3 tools/stile/collina_sfondo.py                                  rifà data/sprite/collina_{cielo,valle}.png
  python3 tools/stile/collina_sfondo.py --prova file.png [gradi] [riga]  una veduta di 960 × 400: gradi dal sole verso destra, riga dell'orizzonte
  python3 tools/stile/collina_sfondo.py --giro cartella [riga]           dodici vedute, una ogni 30 gradi
  python3 tools/stile/collina_sfondo.py --vedute file.png                la tavola con le vedute principali

Cielo e valle sono un quadro solo, tagliato all'orizzonte. La città è una pianta in metri vista da QUOTA metri: isolati, viali e lampioni si proiettano da lì,
perciò le file di luci corrono da sole verso l'orizzonte e si infittiscono lontano. Gli attrezzi del disegno sono quelli del Passo.
La prima riga del cielo e l'ultima della valle sono di un colore solo, perché il motore le ripete.
"""
import sys
from functools import lru_cache
from math import cos, pi, radians, sin

import numpy as np

from paesaggio import ALTO, ASFALTO, CIELO, CIPRESSO, CROMO, LARGO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, SOLE, TERRA, USCITA, VERDE, VETRO, c
from passo_sfondo import (COL, FUOCO, G, GIU, SCACCO, TUTTO, XX, YY, cespo, costoni, filo, gx, lontano, monte, morbido, netta, sfrangia, spezzata, tinte, valore)

LG = np.abs(G)
SU = (ALTO - YY[:ALTO]) - 0.5             # righe sopra l'orizzonte
GI = np.maximum(YY - ALTO, 0) + 0.5       # righe sotto l'orizzonte


def tav(*q):
    return np.array([c(*t) for t in q], np.uint8)


cespo = lru_cache(None)(cespo)


def segna(a, x, y, col, w=1, h=1):
    """Come quello del Passo, ma svelto: qui i segni sono centinaia di migliaia. Fuori dall'anello si richiude."""
    x, y, w = round(float(x)), round(float(y)), int(w)
    if 0 <= y < TUTTO and w > 0:
        x %= LARGO
        a[y : y + h, x : x + w] = col
        if x + w > LARGO:
            a[y : y + h, : x + w - LARGO] = col


def tratto(a, x0, y0, x1, y1, col, s=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    for i in range(n + 1):
        segna(a, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, col, s)


@lru_cache(None)
def griglia(seme):
    return np.random.default_rng(seme).random((256, 256))


def scala(t):
    """Da un campo ai gradini interi: campiture piene, con un velo di punti e una riga di scacchiera solo sul confine."""
    b = np.floor(t)
    r, yy, xx = t - b, *np.mgrid[0 : t.shape[0], 0 : t.shape[1]]
    return (b + np.where(r > 0.86, (xx + yy) % 2 == 0, np.where(r > 0.72, xx % 4 == (yy % 2) * 2, 0))).astype(int)


def pianta(x, y, seme):
    """Rumore liscio su un piano senza bordi, con passo 1."""
    g = griglia(seme)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fu, fv = morbido(x - i), morbido(y - j)
    i0, i1, j0, j1 = i % 256, (i + 1) % 256, j % 256, (j + 1) % 256
    return (g[j0, i0] * (1 - fu) + g[j0, i1] * fu) * (1 - fv) + (g[j1, i0] * (1 - fu) + g[j1, i1] * fu) * fv


# ------------------------------------------------------------------------------------------------------------------------- il cielo

ARIA = tav((VETRO, 1), (VETRO, 1), (VETRO, 2), (VETRO, 3), (VETRO, 4), (ASFALTO, 6), *[(CIELO, i) for i in range(15)])
NUBI = tav((VETRO, 4), (ASFALTO, 6), (CIELO, 0), (CIELO, 1), (CIELO, 2), (NUVOLE, 3), (NUVOLE, 5), (NUVOLE, 7), (NUVOLE, 8), (NUVOLE, 9), (NUVOLE, 10), (NUVOLE, 11), (NUVOLE, 12), (CIELO, 12), (CIELO, 13))


def aria_blu():
    """Le fasce dell'ora blu: dall'arancio al blu notte sopra il sole sceso, e alle spalle l'ombra della terra con sopra la cintura viola."""
    sole = np.interp(SU, [0, 13, 29, 47, 64, 80, 96, 114, 134, 156, 180, 206, 232, 254, 274, 290, 300], [18.6, 17.9, 16.9, 15.8, 14.8, 13.8, 12.8, 11.8, 10.7, 9.7, 8.7, 7.7, 6.6, 5.6, 4.5, 3.4, 3.0])
    notte = np.interp(SU, [0, 18, 46, 74, 104, 140, 190, 245, 300], [5.6, 6.3, 7.9, 7.3, 6.2, 5.2, 4.2, 3.4, 3.0])
    f = (0.30 * morbido(LG / 60) + 0.70 * lontano(22, 118))[None, :]
    return sole * (1 - f) + notte * f


def corse(z, minima):
    """Allunga le pennellate: ogni tratto orizzontale più corto di `minima` prende il colore di quello che ha a sinistra. La misura è riga per riga."""
    q = z.ravel()
    inizio = np.flatnonzero(np.r_[True, (q[1:] != q[:-1]) | (np.arange(1, q.size) % z.shape[1] == 0)])
    lungo = np.diff(np.r_[inizio, q.size])
    buono = (lungo >= minima[inizio // z.shape[1]]) | (inizio % z.shape[1] == 0)
    chi = np.maximum.accumulate(np.where(buono, np.arange(len(inizio)), 0))
    return np.repeat(q[inizio][chi], lungo).reshape(z.shape)


def nubi(a):
    """Veli alti sfilacciati, su un piano che corre verso l'orizzonte: le strisce si aprono a ventaglio dal punto dov'è sceso il sole e si accendono dalla parte sua."""
    d = 1 / ((SU + 20) / FUOCO)
    az = np.radians(G)[None, :]
    def fitto(dx):
        X, Y = d * np.sin(az), d * np.cos(az) + dx
        t = radians(16)
        lungo, trav = X * sin(t) + Y * cos(t), X * cos(t) - Y * sin(t)
        piega = pianta(lungo / 1.9, trav / 1.3, 11) - 0.5
        trav = trav + piega * 0.75
        n = 0.36 * pianta(lungo / 3.4, trav / 0.55, 12) + 0.28 * pianta(lungo / 2.0, trav / 0.20, 13) + 0.21 * pianta(lungo / 1.1, trav / 0.080, 14) + 0.15 * pianta(lungo / 0.55, trav / 0.036, 15)
        return n + 0.42 * (pianta(lungo / 5.5, trav / 2.3, 16) - 0.5)
    n = fitto(0)
    luce = (n - fitto(0.16)) * 13                             # la faccia verso il sole
    soglia = 0.535 + 0.10 * np.clip((46 - SU) / 30, 0, 1) + 0.16 * np.clip((SU - 262) / 26, 0, 1) + 0.035 * lontano(60, 130)[None, :]
    soglia = soglia + 0.75 * np.maximum(np.exp(-(((G - 15) / 17) ** 2)), np.exp(-(((np.abs(G - 15) - 180) / 20) ** 2)))[None, :] * np.clip((SU - 84) / 60, 0, 1)      # dove le strisce salirebbero dritte resta il sereno
    corpo = n - soglia
    vicino = np.exp(-((G / 62) ** 2))[None, :]
    quota = np.interp(SU, [0, 40, 80, 130, 190, 250, 300], [7.2, 8.0, 9.2, 9.0, 7.6, 5.8, 4.0])
    base = quota * (0.36 + 0.64 * vicino) - 0.4
    t = base + np.clip(luce, -1.6, 2.4) * (0.45 + 0.75 * vicino) - np.clip((corpo - 0.055) * 26, 0, 2.6)
    z = NUBI[np.clip(np.round(t), 0, len(NUBI) - 1).astype(int)]
    for _ in range(2):
        z = netta(z)
    m = corpo > 0
    m = (np.roll(m, 1, 1) & m) | (np.roll(m, -1, 1) & m)
    z = corse(np.where(m, z, 0), np.interp(SU[:, 0], [0, 30, 60, 110], [9, 7, 4, 2]))
    m = z > 0
    orlo = (corpo > -0.016) & ~m & SCACCO[:ALTO] & (SU > 30)
    a[m] = z[m]
    orlo &= np.roll(m, 1, 0)
    a[orlo] = np.roll(z, 1, 0)[orlo]


def banchi(a):
    """Le nuvole basse davanti alla fascia arancio: fusi sfrangiati, scuri in pancia, accesi di sotto dove il sole li prende ancora."""
    r = np.random.default_rng(30)
    vicino = np.exp(-((G / 55) ** 2))
    corpi = tav((CIELO, 0), (CIELO, 1), (CIELO, 2), (NUVOLE, 3), (NUVOLE, 5), (NUVOLE, 6), (NUVOLE, 7))
    fuochi = tav((CIELO, 1), (CIELO, 2), (NUVOLE, 5), (NUVOLE, 7), (NUVOLE, 9), (NUVOLE, 11), (CIELO, 12))
    for n in range(74):
        g = (n * 137.5 + 20 * r.random()) % 360 - 180
        quota = 15 + 82 * r.random() ** 1.2
        lungo, alto = int((70 + 260 * r.random()) * (0.55 + quota / 90)), (2.2 + 7 * r.random()) * (0.4 + quota / 75)
        x0, seme = int(gx(g)), 300 + 5 * n
        xs = np.arange(lungo)
        q = xs / lungo
        punta = np.clip(np.minimum(q / 0.30, (1 - q) / 0.45), 0, 1) ** 0.8
        su = alto * punta * (0.30 + 0.95 * valore(xs + x0, 0, 34, 1, seme) + 0.35 * (valore(xs + x0, 0, 9, 1, seme + 1) - 0.5))
        giu = alto * 0.42 * punta * (0.35 + 0.9 * valore(xs + x0, 0, 46, 1, seme + 2))
        acceso = valore(xs + x0, 0, 26, 1, seme + 4) > 0.36
        asse = ALTO - quota + 5 * (valore(xs + x0, 0, 210, 1, seme + 3) - 0.5)
        for i in range(lungo):
            y0, y1 = int(round(asse[i] - su[i])), int(round(asse[i] + giu[i]))
            if y1 - y0 < 1:
                if (i // 3) % 3:
                    continue
                y1 = y0 + 1
            X = (x0 + i) % LARGO
            for y in range(y0, min(y1, ALTO - 4)):
                p, v = (y - y0 + 0.5) / (y1 - y0), vicino[(X + (y * 53) % 97 - 48 + 14 * ((X + y) % 2)) % LARGO]      # i toni cambiano a pennellate, mai su una colonna sola
                t = 0.8 + 3.2 * float(v) + (1.0 if p < 0.22 else 0) + (0.8 if p > 0.62 and (i + y) % 2 else 0)
                a[y, X] = corpi[int(min(6, round(t)))]
            if y1 - y0 > 2 and acceso[i]:
                a[min(y1, ALTO - 4) - 1, X] = fuochi[int(round(5.6 * vicino[X]))]


def stelle(a, t):
    r = np.random.default_rng(5)
    libero = np.isin(a, ARIA)
    for _ in range(2300):
        x, y = int(r.integers(LARGO)), int(4 + 262 * r.random() ** 1.15)
        if t[y, x] > 7.4 * r.random() ** 0.35 or not libero[y, x]:
            continue
        s = r.random()
        a[y, x] = c(VETRO, 8 + 3 * r.random()) if s < 0.55 else c(CROMO, 9 + 3 * r.random()) if s < 0.9 else c(NUVOLE, 13)
        if s > 0.975:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a[y + dy, (x + dx) % LARGO] = c(VETRO, 7)
            a[y, x] = c(CROMO, 15)
    x, y = int(gx(5)), 168                                  # la stella della sera
    for d in range(1, 6):
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            if d < 4 or dy == 0:
                a[y + dy, x + dx] = c(NUVOLE, (13, 11, 9, 7, 6)[d - 1])
    a[y - 1 : y + 2, x - 1 : x + 2] = c(NUVOLE, 14)
    a[y, x - 1 : x + 2], a[y - 1 : y + 2, x] = c(CROMO, 15), c(CROMO, 15)


def luna(a, X, Y, R):
    """La luna crescente: la falce verso il sole, a destra, e il resto del disco appena rischiarato dalla terra."""
    dx, dy = XX[:ALTO] - X, YY[:ALTO] - Y
    d2 = dx * dx + dy * dy
    for q, t in ((13, (VETRO, 5)), (6, (VETRO, 6))):          # l'alone, a scacchiera
        a[(d2 < (R + q) ** 2) & SCACCO[:ALTO]] = c(*t)
    disco = d2 < R * R
    onda = pianta(dx / 7.0 + 40, dy / 6.0 + 40, 71)
    a[disco] = np.where(onda > 0.56, c(VETRO, 6), c(VETRO, 5))[disco]
    ux, uy = cos(radians(24)), sin(radians(24))               # la falce guarda in basso a destra
    s, t = dx * ux + dy * uy, -dx * uy + dy * ux
    bordo = np.sqrt(np.clip(R * R - t * t, 0, None))
    q = s - 0.34 * bordo                                      # quanto si è dentro la parte in luce
    falce = disco & (q > 0)
    a[falce] = np.where(q < 2 + 2.2 * onda, c(NUVOLE, 12), np.where((onda > 0.60) & (q < R * 0.5), c(NUVOLE, 13), np.where(onda < 0.25, c(NUVOLE, 14), c(PAGLIA, 14))))[falce]
    a[falce & (d2 > (R - 1.6) ** 2)] = c(PAGLIA, 15)
    a[disco & (q <= 0) & (q > -1.2) & SCACCO[:ALTO]] = c(NUVOLE, 8)
    for s0, t0, r0 in ((0.62, -0.42, 2.6), (0.74, 0.20, 2.2), (0.50, 0.58, 2.4), (0.58, -0.08, 1.7)):
        k = np.hypot(s - s0 * R, t - t0 * R)
        a[falce & (k < r0)], a[falce & (k < r0) & (s - s0 * R < -0.3)] = c(NUVOLE, 14), c(NUVOLE, 11)


def scia_aereo(a):
    """La scia di un aereo che prende ancora il sole: un filo rosa che si allarga e si sfalda in coda."""
    x0, y0, x1, y1 = gx(27), 62, gx(-3), 118
    n = int(x0 - x1)
    r, onda = np.random.default_rng(3), valore(np.arange(n), 0, 40, 1, 81)
    for i in range(n):
        q = i / n
        x, y = int(x0 - i), y0 + (y1 - y0) * q + 1.6 * (onda[i] - 0.5) * 3 * q
        if r.random() < 1.05 - 0.75 * q ** 2:
            segna(a, x, y, c(*((NUVOLE, 13) if q < 0.25 else (NUVOLE, 11) if q < 0.55 else (NUVOLE, 9))), 1, 1 if q < 0.35 else 2)
    segna(a, x0 + 3, y0 - 1, c(CROMO, 15), 2)


def cielo():
    t = aria_blu()
    a = np.zeros((TUTTO, LARGO), np.uint8)
    b = a[:ALTO]
    b[:] = ARIA[np.clip(scala(t), 0, len(ARIA) - 1)]
    puro = b.copy()
    stelle(b, t)
    luna(b, gx(-116), ALTO - 176, 25)
    scia_aereo(a)
    nubi(b)
    banchi(b)
    vicino = (XX[:ALTO] - gx(-116)) ** 2 + (YY[:ALTO] - ALTO + 176) ** 2 < 44 ** 2                        # davanti alla luna passa solo una lama di nuvola
    pulito = puro.copy()
    luna(pulito, gx(-116), ALTO - 176, 25)
    b[vicino] = pulito[vicino]
    for dx, dy, l in ((-52, 12, 66), (-30, 14, 78), (-66, 17, 52), (6, 19, 40)):
        segna(a, gx(-116) + dx, ALTO - 176 + dy, c(CIELO, 1), l), segna(a, gx(-116) + dx + 8, ALTO - 175 + dy, c(CIELO, 0), l - 10)
    b[:4] = ARIA[3]
    return a


# ------------------------------------------------------------------------------------------------------------------------- la pianta della città, in metri

QUOTA = 185.0                            # metri sopra la piana


def schermo(X, Y, z=0.0):
    d = np.hypot(X, Y)
    return SOLE + FUOCO * np.arctan2(X, Y), ALTO + FUOCO * (QUOTA - z) / d


def polare(gradi, d):
    return d * sin(radians(gradi)), d * cos(radians(gradi))


D = FUOCO * QUOTA / GI                    # quanto è lontano il terreno, riga per riga
PX, PY = D * np.sin(np.radians(G))[None, :], D * np.cos(np.radians(G))[None, :]
RIONI = (-10.0, 27.0, -47.0)              # verso dove corrono i viali: il centro, il lungomare, i quartieri a sinistra
CONFINI = ((polare(52, 640), polare(12, 5200)), (polare(-60, 700), polare(-26, 6200)))                   # i due vialoni di sbieco che li dividono
VIALE, LATO_V, LATO_U = 3, 112.0, 176.0  # un viale ogni tre strade; gli isolati, larghi e profondi


def rione(X, Y):
    def lato(k):
        (x0, y0), (x1, y1) = CONFINI[k]
        return (X - x0) * (y1 - y0) - (Y - y0) * (x1 - x0)
    return np.where(lato(0) > 0, 1, np.where(lato(1) < 0, 2, 0))


def in_rione(X, Y, i):
    t = radians(RIONI[i])
    return X * sin(t) + Y * cos(t), X * cos(t) - Y * sin(t)


def dal_rione(u, v, i):
    t = radians(RIONI[i])
    return u * sin(t) + v * cos(t), u * cos(t) - v * sin(t)


COSTA = [(-180, 0), (-33, 0), (-28, 4), (-23, 14), (-19, 26), (-15.5, 40), (-12, 47), (-7, 50), (2, 54), (9, 50), (14, 42), (18, 36), (24, 38), (31, 45), (38, 49), (46, 44), (52, 33), (57, 20), (62, 9),
         (68, 0), (180, 0)]


def riva():
    """Fino a che riga sotto l'orizzonte c'è acqua, colonna per colonna."""
    k = np.interp(G, *zip(*COSTA))
    return k + np.where(k > 2, 2.4 * (valore(COL, 0, 60, 1, 101) - 0.5) + 1.2 * (valore(COL, 0, 16, 1, 102) - 0.5), 0)


def densita(X, Y):
    g, d = np.degrees(np.arctan2(X, Y)), np.hypot(X, Y)
    n = pianta(X / 850 + 60, Y / 850 + 60, 110)
    citta = morbido((84 - np.abs(g)) / 26) * (0.78 + 0.40 * n) * np.where(n < 0.17, 0.25, 1)
    fuori = 0.55 * morbido((pianta(X / 1500 + 60, Y / 1500 + 60, 111) - 0.52) / 0.2)
    cuore = 0.5 * np.exp(-(((g + 35) / 9) ** 2) - ((d - 5200) / 1500) ** 2)
    return np.clip(np.maximum(citta, fuori) + cuore, 0, 1.3)


TRAV = 4                                 # e una traversa grande ogni quattro
SUOLO = tav((ASFALTO, 1), (ASFALTO, 2), (ASFALTO, 3), (ASFALTO, 4), (ASFALTO, 5), (ASFALTO, 6), (CIELO, 0), (CIELO, 1), (CIELO, 2), (NUVOLE, 3), (NUVOLE, 4), (CIELO, 5), (NUVOLE, 6))


def tono_suolo(k, g):
    """Più lontano, più viola e più chiaro: la foschia della sera, più calda verso il sole."""
    return 3.0 + (7.6 - 3.8 * morbido(np.abs(g) / 95)) * np.exp(-k / 38)


def mare(a, acqua):
    """L'oceano che rende il cielo: arancio sotto il sole sceso, poi rosa e viola, a strisce sempre più larghe venendo avanti."""
    t = np.interp(GI, [0, 2, 5, 10, 18, 30, 46, 60], [12.2, 12.8, 14.6, 15.6, 14.8, 12.9, 11.2, 9.6]) - 6.4 * morbido(LG / 66)[None, :]
    riga = np.random.default_rng(120).random(TUTTO)[:, None]
    onda = np.where(GI < 9, valore(XX, YY, 210, 1.1, 121), np.where(GI < 20, valore(XX, YY, 120, 1.2, 122), valore(XX, YY, 74, 1.3, 123)))
    t = t + 3.4 * (onda - 0.5) + 0.7 * (riga - 0.5)
    m = ARIA[np.clip(np.round(t), 0, len(ARIA) - 1).astype(int)]
    a[acqua] = m[acqua]
    r = np.random.default_rng(124)
    for y in range(ALTO + 2, ALTO + 56):                      # la scia: trattini chiari, radi ai lati
        k = y - ALTO
        for _ in range(9):
            l = int(r.integers(3, 9 + k // 2))
            x = int(SOLE + r.normal() * (30 + 2.6 * k))
            xs = np.arange(x, x + l) % LARGO
            ok = acqua[y, xs]
            a[y, xs[ok]] = c(CIELO, 14 if abs(x - SOLE) < 40 + 1.5 * k and r.random() < 0.6 else 12)
    a[ALTO] = np.where(acqua[ALTO], ARIA[np.clip(np.round(11.0 - 5.2 * morbido(LG / 66)), 0, 20).astype(int)], a[ALTO])


def suolo(a, terra):
    """Isolati, strade e il chiarore dei viali. Le traverse, lontano più sottili di una riga, valgono almeno mezza riga."""
    rio, den = rione(PX, PY), densita(PX, PY)
    t = tono_suolo(GI, G[None, :]) + 0.9 * (den - 0.5) * np.exp(-GI / 60)
    caso = np.random.default_rng(130).random((512, 512))
    calda, strada, luce_via = np.zeros(a.shape), np.zeros(a.shape, bool), np.zeros(a.shape)
    for i in range(3):
        u, v = in_rione(PX, PY, i)
        iu, iv = np.floor(u / LATO_U).astype(int), np.floor(v / LATO_V).astype(int)
        q = rio == i
        t = np.where(q & (GI > 26), t + 1.5 * (caso[iu % 512, iv % 512] - 0.5) * np.clip((GI - 26) / 20, 0, 1), t)
        mezza_riga = 0.5 * D / GI                             # metà di quanto terreno sta in una riga
        dv, du = np.abs(v - np.round(v / LATO_V) * LATO_V), np.abs(u - np.round(u / LATO_U) * LATO_U)
        grande_v, grande_u = np.round(v / LATO_V).astype(int) % VIALE == 0, np.round(u / LATO_U).astype(int) % TRAV == 0
        via = (dv < np.where(grande_v, 15, 6)) | ((du < np.maximum(np.where(grande_u, 13, 6), mezza_riga)) & (np.where(grande_u, 4, 1) * LATO_U > 2.6 * mezza_riga * 2))
        gr = ((dv < 15) & grande_v) | ((du < np.maximum(13, mezza_riga)) & grande_u & (4 * LATO_U > 5 * mezza_riga))
        lampi = np.where(dv < np.where(grande_v, 15, 6), u, v)          # sotto ogni lampione la strada è più chiara
        lum = np.abs(lampi / 46 % 1 - 0.5) * 2
        strada |= q & via
        luce_via = np.where(q, lum, luce_via)
        calda = np.where(q & gr, np.where(den > 0.3, 1 + (lum > 0.45) + (lum > 0.8), 0.6), calda)
    z = SUOLO[np.clip(np.round(t + np.where(strada & (GI > 10), 2.2, 0)), 0, len(SUOLO) - 1).astype(int)]
    via = tav((CIELO, 0), (TERRA, 3), (TERRA, 4), (TERRA, 5))[np.clip(calda, 0, 3).astype(int)]
    m = (calda > 0) & (GI > 20)
    piccola = strada & (GI > 34) & (den > 0.3)                # anche le vie minori prendono luce, ma meno
    z = np.where(m, via, np.where(piccola, np.where(luce_via > 0.5, c(TERRA, 3), c(TERRA, 2)), z))
    a[terra] = z[terra]
    return den


def punti(a, x, y, col, w, h, dove):
    """Tante luci in una volta sola: posizioni, colori e misure in colonna; solo dove il terreno c'è."""
    x, y = np.round(x).astype(int), np.round(y).astype(int)
    for j in range(int(np.max(h, initial=1))):
        for i in range(int(np.max(w, initial=1))):
            m = (i < w) & (j < h) & (y + j < TUTTO) & (y + j >= ALTO)
            X, Y = (x[m] + i) % LARGO, y[m] + j
            ok = dove[Y, X]
            a[Y[ok], X[ok]] = col[m][ok]


def lampioni(a, terra):
    """Le file di luci: ogni strada ha il suo passo, i viali sono doppi e più chiari. Lontano, dove i lampioni si toccano, se ne accende uno ogni tanto."""
    r = np.random.default_rng(140)
    for i in range(3):
        for per_lungo in (True, False):
            lato, ogni = (LATO_V, VIALE) if per_lungo else (LATO_U, TRAV)
            for grande in (False, True):
                passo = 30.0 if grande else 34.0 if per_lungo else 25.0
                linee = np.arange(-140, 141)
                linee = linee[(linee % ogni == 0) == grande]
                L, S = np.meshgrid(linee * lato, np.arange(-15000, 15000, passo))
                L, S = L.ravel(), S.ravel()
                for sponda in ((-13, 13) if grande else (-5, 5)):
                    u, v = (S, L + sponda) if per_lungo else (L + sponda, S)
                    X, Y = dal_rione(u, v, i)
                    d = np.hypot(X, Y)
                    k = FUOCO * QUOTA / d
                    ok = (k > np.where(np.abs(np.degrees(np.arctan2(X, Y))) > 84, 10, 5)) & (k < 215) & (rione(X, Y) == i)
                    X, Y, k, d, LL = X[ok], Y[ok], k[ok], d[ok], L[ok]
                    if not per_lungo:                         # le traverse troppo fitte non si leggono: restano i viali
                        righe = k * k / (FUOCO * QUOTA) * lato * (ogni if grande else 1)
                        ok = righe > (1.4 if grande else 2.4)
                        X, Y, k, d, LL = X[ok], Y[ok], k[ok], d[ok], LL[ok]
                    den = densita(X, Y) * np.where(np.abs(np.degrees(np.arctan2(X, Y))) > 84, 0.45, 1)
                    x, y = schermo(X, Y, 8.0)
                    # quanto distano sullo schermo due lampioni vicini: sotto i tre pixel se ne salta qualcuno
                    X2, Y2 = X + passo * (sin(radians(RIONI[i])) if per_lungo else cos(radians(RIONI[i]))), Y + passo * (cos(radians(RIONI[i])) if per_lungo else -sin(radians(RIONI[i])))
                    x2, y2 = schermo(X2, Y2, 8.0)
                    stacco = np.hypot(x2 - x, y2 - y)
                    p = np.clip(stacco / (2.4 if grande else 5.0), 0.03, 1) * np.clip(den * (1.5 if grande else 1.15), 0, 0.98) * np.clip(k / 24, 0.10, 1)
                    ok = r.random(len(p)) < p
                    x, y, k, LL = x[ok], y[ok], k[ok], LL[ok]
                    s = r.random(len(x))
                    fredda = (np.round(LL / lato).astype(int) * 7 + i) % 11 < 3                          # certe strade hanno ancora le lampade a mercurio
                    if grande:
                        col = np.where(k < 15, np.where(s < 0.6, c(LUCI, 9), c(LUCI, 8)), np.where(s < 0.68, c(LUCI, 9), np.where(s < 0.86, c(LUCI, 15), c(PAGLIA, 13))))
                    else:
                        col = np.where(k < 18, np.where(s < 0.5, c(LUCI, 8), c(NUVOLE, 11)), np.where(fredda, np.where(s < 0.6, c(MARE, 11), c(MARE, 13)), np.where(s < 0.55, c(LUCI, 9), np.where(s < 0.9, c(LUCI, 8), c(PAGLIA, 13)))))
                    if grande:                                # la pozza di luce sotto la lampada
                        m = k > 44
                        punti(a, x[m] - 1, y[m] + np.maximum(1, k[m] / 50), np.full(m.sum(), c(TERRA, 6), np.uint8), np.full(m.sum(), 4), np.ones(m.sum(), int), terra)
                    else:
                        m = k > 52
                        punti(a, x[m], y[m] + 1, np.where(fredda[m], c(CIELO, 3), c(TERRA, 5)).astype(np.uint8), np.full(m.sum(), 3), np.ones(m.sum(), int), terra)
                    w = np.where((k > 40) if grande else (k > 72), 2, 1)
                    punti(a, x, y, col.astype(np.uint8), w, np.where(grande & (k > 95), 2, 1), terra)


# ------------------------------------------------------------------------------------------------------------------------- quello che sta in piedi sulla pianta

FACCE = tav((ASFALTO, 0), (ASFALTO, 1), (ASFALTO, 2), (ASFALTO, 3), (ASFALTO, 4), (ASFALTO, 5), (CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3))
TETTI = tav((ASFALTO, 4), (ASFALTO, 6), (CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (NUVOLE, 3), (NUVOLE, 4), (NUVOLE, 5), (NUVOLE, 6))


def finestra(r):
    s = r.random()
    return c(TERRA, 8) if s < 0.42 else c(LUCI, 7) if s < 0.74 else c(LUCI, 9) if s < 0.94 else c(MARE, 9)


def casa(a, x, y, w, h, tono, r, alto=False):
    """Una casa o un palazzetto visto un poco dall'alto: il tetto prende il viola del cielo, la facciata è in ombra, qualche finestra è accesa."""
    x, y, w, h = int(round(x)), int(round(y)), max(2, int(round(w))), max(1, int(round(h)))
    f, t = FACCE[int(np.clip(tono, 0, 9))], TETTI[int(np.clip(tono + r.choice((-2, -1, 0, 0, 1, 1)), 0, 9))]
    segna(a, x, y - h, f, w, h)
    if alto or w < 6:                                         # tetto piano, col cornicione
        s = 1 if w < 9 else 2
        segna(a, x, y - h - s, t, w, s)
        if alto and w > 8:
            segna(a, x + int(w * r.random() * 0.6), y - h - s - 2, f, 3, 2)
    else:                                                     # due falde
        s = max(2, round(w * 0.26))
        for j in range(s):
            segna(a, x - 1 + j, y - h - j, t if j < s - 1 else TETTI[min(9, int(np.clip(tono, 0, 9)) + 2)], max(1, w + 2 - 2 * j))
    if h < 2:
        if r.random() < 0.16:
            segna(a, x + int(r.integers(0, w)), y - 1, finestra(r))
        return
    passo = 3 if h < 9 else 4
    for j in range(1, h - (0 if h < 4 else 1), 3):
        for i in range(1, w - 1, passo):
            if r.random() < (0.32 if alto else 0.17):
                segna(a, x + i, y - h + j, finestra(r), 1 if w < 6 else 2, 1 if h < 6 else 2 if not alto else 1)


CHIOMA = {}


def albero(a, x, y, h, tono, seme):
    h = max(2, int(round(h)))
    if h < 4:
        segna(a, x - 1, y - h, FACCE[tono], h, h)
        return
    q = CHIOMA.setdefault((h, seme % 6), cespo(h, 500 + seme % 6))
    colori = (0, c(ASFALTO, 0), FACCE[max(0, tono - 1)], c(CIPRESSO, 4 if tono < 4 else 5))
    for j, i in zip(*np.nonzero(q)):
        segna(a, x + i - q.shape[1] // 2, y - q.shape[0] + j + 1, colori[q[j, i]])


def palma(a, x, y, h, col, r):
    """Una palma minuscola: il fusto, storto di un pixel, e la stella delle fronde."""
    h = max(4, int(h))
    storta = int(r.integers(-1, 2))
    for i in range(h):
        segna(a, x + (storta if i > h * 0.55 else 0), y - i, col)
    x, y = x + storta, y - h
    l = 2 if h < 9 else 3
    for s in (-1, 1):
        for i in range(1, l + 1):
            segna(a, x + s * i, y + (i - 1) ** 2 // (2 if l > 2 else 1), col), segna(a, x + s * i, y - 1 + (i == l), col)
    segna(a, x, y - 1, col), segna(a, x, y, col)


def insegna(a, x, y, r, g):
    """Un'insegna al neon: il palo, la cornice accesa, i segni dentro, che non si leggono, e l'alone per terra."""
    col, cuore = ((c(LUCI, 4), c(LUCI, 5)), (c(NUVOLE, 10), c(NUVOLE, 14)), (c(CIPRESSO, 11), c(MARE, 13)), (c(LUCI, 9), c(LUCI, 15)))[int(r.integers(4))]
    w, h = (5, 4) if g < 1 else (9, 6) if r.random() < 0.6 else (5, 11)
    segna(a, x + w // 2, y - 4, c(ASFALTO, 0), 1, 5)
    segna(a, x, y - 4 - h, col, w, h), segna(a, x + 1, y - 3 - h, c(ASFALTO, 0), w - 2, h - 2)
    for i in range(1, w - 1, 2):
        segna(a, x + i, y - 3 - h + (i // 2) % max(1, h - 3), cuore, 1, max(1, h - 3))


def auto(a, x, y, viene, g, lungo):
    """Due fari che vengono o due code che vanno: di fianco un trattino."""
    q = c(LUCI, 15) if viene else c(LUCI, 3)
    if lungo:
        segna(a, x, y, q), segna(a, x + (2 if g < 1 else 4), y, q)
        if g >= 1:
            segna(a, x, y - 1, c(ASFALTO, 0), 5), segna(a, x, y + 1, c(LUCI, 11) if viene else c(TERRA, 4), 5)
    else:
        segna(a, x, y, c(ASFALTO, 0), 3 if g < 1 else 6), segna(a, x + (3 if g < 1 else 6), y, c(LUCI, 15)), segna(a, x - 1, y, c(LUCI, 3))
        if g >= 1:
            segna(a, x + 7, y, c(LUCI, 12), 2)


STADIO = polare(-24.5, 1850)


def case(a, terra):
    """Gli isolati costruiti, dal più lontano al più vicino, con gli alberi, le palme dei viali, le insegne e chi passa."""
    r = np.random.default_rng(150)
    cose = []
    for i in range(3):
        for iu in range(-40, 40):
            for iv in range(-60, 60):
                u0, v0 = iu * LATO_U, iv * LATO_V
                X, Y = dal_rione(u0 + LATO_U / 2, v0 + LATO_V / 2, i)
                d = np.hypot(X, Y)
                if not 640 < d < 4300 or rione(X, Y) != i or abs(np.degrees(np.arctan2(X, Y))) > 104 or np.hypot(X - STADIO[0], Y - STADIO[1]) < 170:
                    continue
                den = float(densita(X, Y))
                verde = den < 0.32
                for ju in range(5):
                    if d > 2900 and ju % 2:
                        continue
                    for jv in range(5):
                        u, v = u0 + 16 + 36 * ju, v0 + 14 + 17.5 * jv
                        X, Y = dal_rione(u, v, i)
                        sul_viale = (jv == 0 and iv % VIALE == 0) or (jv == 4 and (iv + 1) % VIALE == 0) or (ju == 4 and (iu + 1) % TRAV == 0) or (ju == 0 and iu % TRAV == 0)
                        if verde or r.random() < 0.20:
                            if r.random() < 0.75:
                                cose.append((np.hypot(X, Y), 1, X, Y, 6 + 6 * r.random(), 0))
                        elif sul_viale and r.random() < 0.72:
                            cose.append((np.hypot(X, Y), 2, X, Y, 14 + 5 * r.random(), 6 + 11 * r.random() ** 2.4))
                        else:
                            cose.append((np.hypot(X, Y), 0, X, Y, 11 + 5 * r.random(), 3.4 + 2.2 * (r.random() < 0.25)))
                if iv % VIALE == 0 and d < 3300:              # lungo i viali che scendono: palme, insegne, auto
                    for q in range(6):
                        u = u0 + LATO_U * (q + r.random() * 0.4) / 6
                        if not verde:
                            for s in (-17, 17):
                                if r.random() < 0.55:
                                    cose.append((0, 3, *dal_rione(u, v0 + s, i), 13 + 5 * r.random(), 0))
                        for s in (-5, 5):
                            if r.random() < 0.50:
                                cose.append((0, 4, *dal_rione(u, v0 + s, i), s < 0, 1))
                    if r.random() < 0.50 and not verde:
                        cose.append((0, 5, *dal_rione(u0 + 60 * r.random(), v0 + 21, i), 0, 0))
                if iu % TRAV == 0 and d < 2600:
                    for q in range(4):
                        if r.random() < 0.55:
                            cose.append((0, 4, *dal_rione(u0 + 4 * (r.random() < 0.5), v0 + LATO_V * (q + r.random()) / 4, i), 0, 0))
    cose = sorted(((np.hypot(q[2], q[3]), *q[1:]) for q in cose), key=lambda q: -q[0])
    for d, tipo, X, Y, p, h in cose:
        x, y = schermo(X, Y)
        k, m, g = y - ALTO, FUOCO / d, np.degrees(np.arctan2(X, Y))
        if not 0 < k < GIU or not terra[int(y), int(x) % LARGO]:
            continue
        tono = int(np.clip(round(tono_suolo(k, g) - 1.4), 0, 9))
        if tipo in (0, 2):
            casa(a, x - p * m / 2, y, p * m, h * m, tono, r, tipo == 2)
        elif tipo == 1:
            albero(a, x, y, p * m, tono, int(r.integers(6)))
        elif tipo == 3 and k > 52:
            palma(a, x, y, p * m, c(ASFALTO, 0 if k > 80 else 1), r)
        elif tipo == 4 and k > 40:
            auto(a, x, y, p, k / 100, h)
        elif tipo == 5 and k > 48:
            insegna(a, x, y, r, k / 90)


def stadio(a):
    """Il campo da baseball acceso nel mezzo delle case: il diamante, l'erba, le gradinate e le torri dei fari."""
    x, y = schermo(*STADIO)
    x, y = int(x), int(y)
    e = lambda rx, ry, dy=0: ((XX - x) / rx) ** 2 + ((YY - y - dy) / ry) ** 2 < 1
    a[e(56, 13)], a[e(53, 11.5)], a[e(53, 11.5) & (YY < y)] = c(ASFALTO, 1), c(CIELO, 1), c(CIELO, 0)
    r = np.random.default_rng(8)
    folla = e(53, 11.5) & (np.random.default_rng(9).random(a.shape) < 0.30)
    a[folla] = r.choice(tav((NUVOLE, 8), (NUVOLE, 11), (NEUTRO, 8), (TERRA, 8), (MARE, 9)), a.shape)[folla]
    campo = e(40, 8.2, 0.6)
    a[campo] = np.where((XX + 3 * YY) // 7 % 2, c(VERDE, 9), c(VERDE, 10))[campo]
    a[campo & ~e(37, 7.2, 0.6)] = c(TERRA, 9)
    rombo = np.abs(XX - x) / 15 + np.abs(YY - y - 3.6) / 4.2 < 1
    a[rombo], a[np.abs(XX - x) / 9 + np.abs(YY - y - 3.6) / 2.4 < 1] = c(TERRA, 10), c(VERDE, 11)
    for dx, dy in ((0, 7), (14, 4), (-14, 4), (0, 0)):
        segna(a, x + dx, y + dy, c(CROMO, 15), 2)
    for dx, dy, h in ((-52, 2, 25), (-30, -8, 23), (30, -8, 23), (52, 2, 25), (-37, 11, 27), (37, 11, 27)):
        segna(a, x + dx, y + dy - h, c(ASFALTO, 0), 1, h)
        segna(a, x + dx - 4, y + dy - h - 4, c(ASFALTO, 1), 9, 5)
        for i in range(-3, 4, 2):
            segna(a, x + dx + i, y + dy - h - 3, c(CROMO, 15)), segna(a, x + dx + i, y + dy - h - 1, c(CROMO, 14))
        segna(a, x + dx - 6, y + dy - h - 2, c(PAGLIA, 12), 2), segna(a, x + dx + 5, y + dy - h - 2, c(PAGLIA, 12), 2)


def autostrada(a, pianta_, seme):
    """La superstrada: un nastro scuro in curva, un fiume di fari da una parte e di code rosse dall'altra. I punti sono (gradi, righe sotto l'orizzonte)."""
    p = spezzata([(gx(g), ALTO + k) for g, k in pianta_], 260)
    r = np.random.default_rng(seme)
    for col, dy, piu in ((c(ASFALTO, 0), 1, 2), (c(ASFALTO, 6), 0, 0)):                                      # la spalla in ombra, poi l'asfalto
        for x, y in p:
            k = (y - ALTO) / 40
            segna(a, x - 2.4 * k - piu / 2, y + dy, col, max(3, int(4.8 * k) + piu), max(1, round(1.5 * k)))
    lungo, folto = 0.0, morbido((valore(COL, 0, 46, 1, seme) - 0.25) * 2)                                   # chi viaggia va a gruppi
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        k = (y1 - ALTO) / 40
        tx, ty = x1 - x0, (y1 - y0) * 2.4
        n = np.hypot(tx, ty) + 1e-6
        lungo += n / (3.0 * max(0.5, k) ** 0.8)
        if lungo < 1:
            continue
        lungo -= 1
        nx, ny = -ty / n, tx / n / 2.4                        # di traverso alla strada, schiacciato dalla prospettiva
        if nx < 0:
            nx, ny = -nx, -ny
        for s, tinte_ in ((-1, ((LUCI, 15), (LUCI, 14), (PAGLIA, 13))), (1, ((LUCI, 3), (LUCI, 4), (LUCI, 3)))):
            if r.random() < (0.30 + 0.65 * folto[int(x1) % LARGO] if s < 0 else 0.95 - 0.65 * folto[int(x1) % LARGO]):
                segna(a, x1 + s * nx * 1.5 * k + (s > 0), y1 + s * ny * 1.5 * k + 0.4 * k, c(*tinte_[int(r.integers(3))]), 1 + (k > 1.2), 1 + (k > 2.2))


def centro(a):
    """Il cuore della città, piccolo e lontano: blocchi alti e lisci, nessuno che somigli a qualcosa, a tre file."""
    r = np.random.default_rng(160)
    for fila, (piede, alta, tono) in enumerate(((21, 36, 8), (26, 46, 7), (31, 30, 5))):
        x = gx(-43 + fila * 0.7)
        while x < gx(-28 - fila):
            g = (x - SOLE) / (LARGO / 360)
            q = np.exp(-(((g + 35.5) / 4.0) ** 2)) + 0.40 * np.exp(-(((g + 42) / 1.8) ** 2)) + 0.35 * np.exp(-(((g + 29) / 1.5) ** 2))
            w, h = int(r.integers(6, 12)), int(2 + 5 * r.random() + alta * q * (0.30 + 0.70 * r.random()))
            y0, X = ALTO + piede, int(x)
            corpo, lume = FACCE[tono], TETTI[min(9, tono + 1)]
            segna(a, X, y0 - h, corpo, w, h)
            segna(a, X + w - 2, y0 - h, lume, 2, h)           # il fianco verso il sole, a destra
            segna(a, X, y0 - h, lume, w, 1)
            if h > 12:
                foggia = int(r.integers(4))
                if foggia == 0:
                    segna(a, X + 2, y0 - h - 3, corpo, w - 4, 3), segna(a, X + 2, y0 - h - 3, lume, w - 4, 1)
                elif foggia == 1:
                    segna(a, X + w // 2, y0 - h - 7, corpo, 1, 7), segna(a, X + w // 2, y0 - h - 8, c(LUCI, 4), 1, 1)
                elif foggia == 2:
                    segna(a, X + 1, y0 - h - 2, corpo, 4, 2)
            for j in range(2, h - 1, 2):
                piano = r.random() < 0.10
                for i in range(1, w - 2, 2):
                    if piano or r.random() < 0.24:
                        segna(a, X + i, y0 - h + j, c(LUCI, 9) if r.random() < 0.6 else c(LUCI, 14) if r.random() < 0.6 else c(LUCI, 8))
            x += w + (int(r.integers(0, 4)) if r.random() < 0.4 else 0)
    for g, dy, w, col, cuore in ((-37.2, 46, 12, (LUCI, 4), (LUCI, 5)), (-33.6, 38, 10, (CIPRESSO, 11), (MARE, 13))):     # due insegne sui tetti
        x, y = gx(g), ALTO + 26 - dy
        segna(a, x, y, c(*col), w, 5), segna(a, x + 1, y + 1, c(ASFALTO, 0), w - 2, 3)
        for i in range(2, w - 2, 2):
            segna(a, x + i, y + 1 + (i // 2) % 2, c(*cuore), 1, 2)
        for i in (2, w - 3):
            segna(a, x + i, y + 5, c(ASFALTO, 0), 1, 3)


# ------------------------------------------------------------------------------------------------------------------------- il porto e la costa

def riflesso(a, acqua, x, y, col, lungo, r):
    """Una luce che si allunga nell'acqua, a trattini."""
    for j in range(lungo):
        X, Y = int(x + r.integers(-1, 2) * (j > 2)) % LARGO, int(y) + j
        if Y < TUTTO and acqua[Y, X] and r.random() < 0.85 - 0.5 * j / lungo:
            segna(a, X, Y, col, 1 + (r.random() < 0.4))


def gru(a, x, y, h, verso):
    """Una gru da banchina: il portale, la torretta con la cabina accesa, il braccio inclinato e i cavi."""
    col = c(ASFALTO, 1)
    p = h * 0.34
    for s in (-3, 3):
        segna(a, x + s, y - p, col, 1, int(p) + 1)
    segna(a, x - 4, y - p, col, 9, 2), tratto(a, x - 3, y, x + 3, y - p, col)
    segna(a, x - 2, y - p - 5, col, 5, 5), segna(a, x + (1 if verso > 0 else -2), y - p - 4, c(LUCI, 9), 2, 2)
    segna(a, x - 4 * verso - 1, y - p - 4, col, 3, 3)
    X, Y = x + verso * h * 0.62, y - h
    tratto(a, x, y - p - 4, X, Y, col), tratto(a, x + verso, y - p - 5, X, Y, col), tratto(a, x, y - p - 5, x - verso, y - p - h * 0.36, col)
    tratto(a, x - verso, y - p - h * 0.36, X, Y, col)
    for i in range(int(h * 0.5)):
        segna(a, X, Y + i, c(ASFALTO, 3))
    segna(a, X, Y - 1, c(LUCI, 4), 1, 2), segna(a, x - verso, y - p - h * 0.36 - 1, c(LUCI, 4))


def nave(a, acqua, x, y, l, verso, genere, r):
    """Una nave di profilo. 0 mercantile coi bighi, 1 petroliera bassa, 2 piroscafo bianco tutto acceso."""
    col, h = c(ASFALTO, 0), 5 if genere != 1 else 4
    x = int(x)
    for j in range(h):                                        # lo scafo, con la prua slanciata
        tagl = (h - 1 - j) if j < h else 0
        x0, x1 = (x + j // 2, x + l + tagl) if verso > 0 else (x - tagl, x + l - j // 2)
        segna(a, x0, y - h + j, col if j else c(CIELO, 2), x1 - x0)
    segna(a, x + 1, y - 1, c(TERRA, 4), l - 2)
    def largo(q, w):
        return x + int(l * q) if verso > 0 else x + l - int(l * q) - w
    if genere == 2:
        for i, (q, k) in enumerate(((0.10, 0.76), (0.15, 0.62), (0.22, 0.44))):
            w = int(l * k)
            segna(a, largo(q, w), y - h - 3 * (i + 1), c(NEUTRO, 9), w, 3), segna(a, largo(q, w), y - h - 3 * (i + 1), c(NUVOLE, 13), w, 1)
            for j in range(1, w - 1, 2):
                if r.random() < 0.85:
                    segna(a, largo(q, w) + j, y - h - 3 * i - 2, c(LUCI, 9))
        for q in (0.34, 0.50):
            segna(a, largo(q, 5), y - h - 17, c(LUCI, 3), 5, 8), segna(a, largo(q, 5), y - h - 17, c(ASFALTO, 0), 5, 2)
        for i in range(0, l, 3):                              # il pavese di lampadine
            segna(a, x + i, y - h - 21 + 14 * abs(i / l * 2 - 1) ** 1.5, c(PAGLIA, 13))
    else:
        w = int(l * 0.17)
        segna(a, largo(0.05, w), y - h - 8, c(NEUTRO, 7), w, 8), segna(a, largo(0.05, w), y - h - 8, c(NUVOLE, 10), w, 1)
        for j in (6, 3):
            for i in range(1, w - 1, 2):
                segna(a, largo(0.05, w) + i, y - h - j, c(LUCI, 9))
        segna(a, largo(0.09, 4), y - h - 13, c(ASFALTO, 1), 4, 5), segna(a, largo(0.09, 4), y - h - 12, c(LUCI, 3), 4, 1)
        for q in ((0.40, 0.62, 0.82) if genere == 0 else (0.52, 0.9)):
            X = largo(q, 1)
            segna(a, X, y - h - 13, col, 1, 13), segna(a, X, y - h - 14, c(LUCI, 15))
            if genere == 0:
                tratto(a, X, y - h - 4, X - 5, y - h - 11, col), tratto(a, X, y - h - 4, X + 5, y - h - 11, col)
        if genere == 1:
            segna(a, x + 2, y - h - 2, col, l - 4)
    for i in range(3, l - 2, max(4, l // 9)):
        riflesso(a, acqua, x + i, y + 1, c(LUCI, 9) if i % 2 else c(PAGLIA, 13), int(5 + 6 * r.random()), r)


def porto(a, acqua):
    """Diga, moli, capannoni, gru e navi, dal largo alla banchina."""
    r = np.random.default_rng(170)
    # un'isola bassa al largo e le navi alla fonda
    colline_, rocce = 15 * (0.35 + 0.9 * valore(COL, 0, 60, 1, 171)), 2 * valore(COL, 0, 9, 1, 172)
    for i in range(int(gx(11)), int(gx(27))):
        q = np.clip((i - gx(11)) / (gx(27) - gx(11)), 0, 1)
        h = int(np.sin(pi * q) ** 0.8 * colline_[i] + rocce[i])
        if h > 0:
            segna(a, i, ALTO - h, c(NUVOLE, 6), 1, h + 1), segna(a, i, ALTO - h, c(NUVOLE, 9))
            segna(a, i, ALTO - h // 3, c(NUVOLE, 5), 1, h // 3 + 1)
    for g, k, l, verso, gen in ((-9.5, 9, 30, 1, 1), (9.0, 8, 26, -1, 0), (30, 14, 36, -1, 1), (47, 11, 28, 1, 0)):
        nave(a, acqua, gx(g), ALTO + k, l, verso, gen, r)
    # la diga foranea, con il faro in testa e il varco
    for g0, g1 in ((-19, -5.0), (-2.6, 10.5)):
        for x in range(int(gx(g0)), int(gx(g1))):
            y = ALTO + 20 + round(1.4 * sin((x - SOLE) / 60))
            segna(a, x, y, c(CIELO, 1 if (x * 7) % 5 else 2), 1, 2), segna(a, x, y - (x * 13 % 7 < 3), c(NUVOLE, 5))
            if x % 23 == 0:
                segna(a, x, y - 3, c(LUCI, 9), 1, 1), segna(a, x, y - 2, c(CIELO, 0), 1, 2)
    for g, luce in ((-5.0, (LUCI, 4)), (-2.6, (MARE, 13))):
        x, y = gx(g), ALTO + 20
        segna(a, x - 2, y - 11, c(NEUTRO, 9), 4, 12), segna(a, x + 1, y - 11, c(NUVOLE, 12), 1, 12), segna(a, x - 2, y - 7, c(LUCI, 3), 4, 2), segna(a, x - 3, y - 12, c(ASFALTO, 0), 6)
        segna(a, x - 1, y - 15, c(*luce), 3, 3), segna(a, x - 2, y - 16, c(ASFALTO, 0), 5)
        riflesso(a, acqua, x, y + 3, c(*luce), 8, r)
    # i moli: lingue di terra con i capannoni e le gru, e una nave su ogni lato
    navi = ((-13.4, 35, 48, 1, 0), (-3.4, 42, 84, 1, 2), (8.2, 37, 56, -1, 0))
    for g, k, l, verso, gen in navi:
        nave(a, acqua, gx(g), ALTO + k, l, verso, gen, r)
    for g0, g1, k in ((-15.2, -9.4, 40), (-7.8, -4.4, 45), (3.9, 7.4, 46), (11.6, 16.6, 37)):
        x0, x1, y = int(gx(g0)), int(gx(g1)), ALTO + k
        segna(a, x0, y, c(CIELO, 1), x1 - x0, 7), segna(a, x0, y, c(NUVOLE, 4), x1 - x0, 1), segna(a, x0, y + 5, c(ASFALTO, 1), x1 - x0, 2)
        x = x0 + 3
        while x < x1 - 12:
            w = int(r.integers(12, 20))
            segna(a, x, y - 5, c(ASFALTO, 3), w, 7), segna(a, x, y - 6, c(NUVOLE, 4), w, 1)
            for i in range(2, w - 2, 4):
                segna(a, x + i, y - 2, c(LUCI, 9 if r.random() < 0.6 else 8), 2, 2)
            x += w + int(r.integers(2, 9))
        for i in range(x0 + 2, x1, 7):
            segna(a, i, y + 3, c(LUCI, 15 if r.random() < 0.3 else 9)), riflesso(a, acqua, i, y + 7, c(LUCI, 9), 5, r)
    for g, k, h, verso in ((-14.6, 41, 27, -1), (-10.2, 41, 31, 1), (-7.0, 46, 33, -1), (-4.8, 46, 28, 1), (4.5, 47, 32, -1), (7.0, 47, 27, 1), (12.2, 38, 28, -1), (15.8, 38, 25, 1)):
        gru(a, gx(g), ALTO + k, h, verso)
    for _ in range(26):                                       # le barche del porticciolo
        x, y = gx(18.2 + 7.0 * r.random()), ALTO + 26 + 9 * r.random()
        if acqua[int(y), int(x)]:
            h = int(r.integers(5, 10))
            segna(a, x - 2, y, c(NEUTRO, 8), 5), segna(a, x - 1, y + 1, c(CIELO, 1), 3), segna(a, x, y - h, c(CIELO, 1), 1, h)
            if r.random() < 0.4:
                segna(a, x, y - h - 1, c(LUCI, 15))


def lungomare(a, acqua, k):
    """La spiaggia, con la schiuma, la passeggiata illuminata e il pontile delle giostre con la ruota."""
    r = np.random.default_rng(180)
    schiuma = valore(COL, 0, 18, 1, 181) > 0.4
    for x in range(int(gx(17)), int(gx(60))):
        y = ALTO + k[x]
        s = np.clip((k[x] - 4) / 24, 0.3, 1.3)
        segna(a, x, y, c(NUVOLE, 12 if schiuma[x] else 9)), segna(a, x, y + 1, c(NUVOLE, 5), 1, max(1, round(2 * s))), segna(a, x, y + 1 + round(2 * s), c(CIELO, 3), 1, max(1, round(1.4 * s)))
        if x % 6 == 0:
            segna(a, x, y + 2 + round(3 * s), c(LUCI, 9 if r.random() < 0.7 else 15), 1 + (s > 0.8))
    x0, y0 = int(gx(37)), ALTO + 48
    n = 92
    for i in range(n):                                        # il pontile va al largo di sbieco
        x, y = x0 + i * 1.15, y0 - i * 0.17
        segna(a, x, y, c(ASFALTO, 1), 2, 2)
        if i % 5 == 0:
            segna(a, x, y + 2, c(ASFALTO, 0), 1, 4)
        if i % 4 == 0:
            segna(a, x, y - 3, c(LUCI, 9 if i % 8 else 15)), riflesso(a, acqua, x, y + 5, c(LUCI, 9), 8, r)
    for q, w, h, col in ((20, 11, 6, (LUCI, 4)), (34, 9, 7, (NUVOLE, 11)), (74, 13, 6, (MARE, 12))):         # i padiglioni, col tetto a tenda
        x, y = x0 + q * 1.15, int(y0 - q * 0.17)
        segna(a, x, y - h, c(CIELO, 1), w, h), segna(a, x + 1, y - 3, c(LUCI, 9), w - 2, 2)
        for j in range(4):
            segna(a, x + j, y - h - j, c(*col) if j % 2 == 0 else c(NUVOLE, 14), max(1, w - 2 * j))
    X, Y, R = x0 + 66, y0 - 26, 15                            # la ruota
    tratto(a, X, Y, X - 6, Y + 17, c(ASFALTO, 0)), tratto(a, X, Y, X + 6, Y + 16, c(ASFALTO, 0))
    for i in range(12):
        an = i * pi / 6 + 0.13
        tratto(a, X, Y, X + (R - 1) * cos(an), Y + (R - 1) * sin(an), c(NUVOLE, 5 if i % 2 else 8))
    for i in range(96):
        an = i * 2 * pi / 96
        segna(a, X + R * cos(an), Y + R * sin(an), c(LUCI, 9 if i // 4 % 2 else 4))
    for i in range(12):
        an = i * pi / 6 + 0.13
        segna(a, X + (R + 1) * cos(an) - 0.5, Y + (R + 1) * sin(an), c(LUCI, 15), 2, 2)
    segna(a, X - 1, Y - 1, c(LUCI, 15), 3, 3)
    for i in range(-13, 14, 3):
        riflesso(a, acqua, X + i, y0 - 3, c(LUCI, 9 if i % 2 else 4), 13, r)


# ------------------------------------------------------------------------------------------------------------------------- le colline dei pozzi

def torre(a, x, y, h, col, luce=None, rossa=False):
    """Una torre di pozzo in controluce: quattro gambe che si stringono, i traversi, le croci, la piattaforma e la capra in cima."""
    x, y, h = int(round(x)), int(round(y)), int(h)
    b = max(1.6, h * 0.17)
    for i in range(h):
        l = b * (1 - 0.80 * i / h)
        segna(a, x - l, y - i, col), segna(a, x + l, y - i, luce or col)
        if h > 26:
            segna(a, x - l * 0.45, y - i, col)
    n = max(2, h // 6)
    for i in range(n):
        q0, q1 = i / n, (i + 1) / n
        l0, l1 = b * (1 - 0.8 * q0), b * (1 - 0.8 * q1)
        tratto(a, x - l0, y - q0 * h, x + l0, y - q0 * h, col)
        if h > 13:
            tratto(a, x - l0, y - q0 * h, x + l1, y - q1 * h, col)
            if h > 20:
                tratto(a, x + l0, y - q0 * h, x - l1, y - q1 * h, col)
    w = 3 if h < 20 else 5
    segna(a, x - w // 2, y - h, col, w, 1), segna(a, x, y - h - max(2, h // 9), col, 1, max(2, h // 9)), segna(a, x - b, y - 2, col, int(2 * b) + 1, 3)
    if h > 20:
        segna(a, x + b, y - 5, col, int(h * 0.22), 6), segna(a, x + b + 2, y - 3, c(LUCI, 9), 2, 2)
    if rossa:
        segna(a, x, y - h - max(2, h // 9) - 1, c(LUCI, 4), 1 + (h > 20), 1 + (h > 20))


def pompa(a, x, y, s, col, verso=1):
    """Una pompa a bilanciere, in controluce."""
    tratto(a, x - 3 * s, y, x, y - 6 * s, col), tratto(a, x + 3 * s, y, x, y - 6 * s, col), segna(a, x - 6 * s, y, col, int(13 * s), 1)
    for j in range(max(1, int(s))):
        tratto(a, x - verso * 6 * s, y - 5 * s + j, x + verso * 6 * s, y - 8 * s + j, col)
    X = x + verso * 6 * s
    segna(a, X - s, y - 9.5 * s, col, int(2 * s) + 1, int(4.5 * s)), segna(a, X + (s if verso > 0 else -s), y - 5 * s, col, 1, int(5 * s))
    segna(a, x - verso * 6 * s - s, y - 5 * s, col, int(2.4 * s), int(3 * s)), segna(a, x - verso * 6 * s, y - 3 * s, col, 1, int(3 * s))


def serbatoi(a, x, y, quanti, r):
    for i in range(quanti):
        w, h = int(r.integers(9, 15)), int(r.integers(6, 9))
        segna(a, x, y - h, c(CIELO, 1), w, h), segna(a, x + w - 3, y - h, c(NUVOLE, 5), 3, h), segna(a, x + w - 1, y - h, c(NUVOLE, 8), 1, h), segna(a, x, y - h, c(NUVOLE, 5), w)
        if i % 2 == 0:
            segna(a, x + w // 2, y - h - 2, c(LUCI, 9), 1, 2)
        x += w + 3


def raffineria(a, x, y):
    """Colonne, sfere, tubi e cento lampadine, con la fiaccola accesa."""
    r = np.random.default_rng(190)
    col = c(ASFALTO, 1)
    serbatoi(a, x - 78, y + 1, 4, r)
    for i, (dx, w, h) in enumerate(((0, 5, 34), (9, 4, 26), (17, 7, 20), (28, 4, 42), (36, 5, 30), (46, 3, 24), (53, 8, 16), (66, 4, 36))):
        segna(a, x + dx, y - h, col, w, h), segna(a, x + dx + w - 1, y - h, c(NUVOLE, 6), 1, h)
        for j in range(4, h, 6):
            segna(a, x + dx - 1, y - j, c(ASFALTO, 4), w + 2)
            if r.random() < 0.9:
                segna(a, x + dx + int(r.integers(-1, w + 1)), y - j - 1, c(LUCI, 9 if r.random() < 0.6 else 15))
        segna(a, x + dx + w // 2, y - h - 2, c(LUCI, 4) if i % 3 == 0 else c(LUCI, 15), 1, 2)
    for j in (7, 12, 17):
        segna(a, x - 4, y - j, c(ASFALTO, 3), 72)
    for _ in range(46):
        segna(a, x - 6 + 84 * r.random(), y - 1 - 14 * r.random(), c(LUCI, 9 if r.random() < 0.65 else 15))
    X, h = x + 88, 52                                         # la fiaccola
    segna(a, X, y - h, col, 2, h), tratto(a, X - 9, y, X, y - h * 0.7, col), tratto(a, X + 10, y, X + 1, y - h * 0.7, col)
    for i, (l, t) in enumerate(((3, 13), (4, 13), (5, 11), (5, 11), (4, 9), (4, 9), (3, 7), (2, 7), (2, 5), (1, 5))):
        segna(a, X - 1 + i * 0.7, y - h - 1 - i, c(PAGLIA, t), l)
    for i in range(6):
        segna(a, X + i * 0.7, y - h - 1 - i, c(PAGLIA, 15), max(1, 3 - i // 2))


def colle(a, f, fondo, serie, orlo, seme, dove, scala_, ciuffi=1200, querce=0.0):
    """Una collina d'erba secca nell'ora blu: campiture larghe, il filo acceso dalla parte del sole, sentieri e ciuffi a trattini, querce a gruppi."""
    r = np.random.default_rng(seme)
    d = YY - f[None, :]
    l = costoni(f, scala_, seme + 1, fondo + 1)
    z = tinte(serie, 1.6 + 1.5 * np.clip(l, -0.9, 0.9) * np.clip(1.15 - d / 90, 0.25, 1) - 0.012 * d + 0.7 * (valore(XX, YY, 60, 5, seme + 2) - 0.5))
    m = (d >= 0) & (YY <= fondo) & dove[None, :]
    a[m] = z[m]
    acceso = valore(COL, 0, 26, 1, seme + 4)
    q = np.exp(-((G / 80) ** 2))
    toni = tav((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (NUVOLE, 5), (NUVOLE, 7), (NUVOLE, 9))         # il filo si spegne allontanandosi dal sole
    filo_ = toni[np.clip(np.round(orlo * q + 0.8 + 2.6 * (acceso - 0.62)), 0, 6).astype(int)]
    a[m & (d < 1)] = np.broadcast_to(filo_, a.shape)[m & (d < 1)]
    colori = [c(*t) for t in serie]
    su_, giu_ = ({q: colori[min(len(colori) - 1, max(0, colori.index(q) + v))] for q in colori} for v in (1, -1))
    for _ in range(ciuffi):
        x, y0, lun, su = int(r.integers(LARGO)), 3 + 120 * r.random() ** 1.3, int(r.integers(4, 15)), r.random() < 0.55
        if not dove[x]:
            continue
        for i in range(lun):
            X = (x + i) % LARGO
            y = int(f[X] + y0)
            if y < fondo:
                q = int(a[y, X])
                a[y, X] = (su_ if su else giu_).get(q, q)
    if querce:
        gruppi, piante = valore(XX, d, 75, 26, seme + 3), []
        for _ in range(int(5200 * querce)):
            x, y0 = int(r.integers(LARGO)), 2 + 110 * r.random()
            y = f[x] + y0
            if dove[x] and y < fondo and (gruppi[int(y), x] > 0.62 or r.random() < 0.03):
                piante.append((y, x, 4 + 0.05 * y0 + 3 * r.random(), int(r.integers(8))))
        for y, x, h, v in sorted(piante):
            q = cespo(int(h), 300 + v)
            for j, i in zip(*np.nonzero(q)):
                segna(a, x + i - q.shape[1] // 2, y - q.shape[0] + j + 1, c(*((ASFALTO, 0), (ASFALTO, 2), (CIELO, 2 + (LG[x % LARGO] < 90)))[q[j, i] - 1]))


def ciuffi(a, f, dove, seme, alto, col):
    """L'erba alta sul filo di una collina vicina, un filo alla volta."""
    r = np.random.default_rng(seme)
    for _ in range(int(LARGO * 0.9)):
        x = int(r.integers(LARGO))
        if dove[x]:
            h, piega = int(alto * (0.3 + r.random() ** 2)), (r.random() - 0.4) * 0.7
            for i in range(h + 2):
                segna(a, x + piega * i * i / max(3, h), f[x] - i + 2, col)


MONTI = [(-180, 74), (-170, 96), (-160, 70), (-150, 88), (-140, 112), (-130, 84), (-118, 62), (-106, 78), (-95, 58), (-84, 34), (-74, 16), (-62, 7), (-50, 3), (-40, 0), (-30, -6), (0, -300), (62, -300), (66, 0), (74, 16),
         (84, 40), (94, 52), (104, 82), (116, 64), (128, 92), (138, 118), (148, 92), (158, 108), (168, 84)]
PIEDI = [(-180, 40), (-168, 34), (-156, 48), (-142, 36), (-128, 50), (-114, 32), (-100, 40), (-88, 18), (-78, 6), (-66, -4), (0, -300), (68, -300), (72, -2), (82, 14), (94, 36), (108, 30), (122, 52), (136, 34), (150, 50), (166, 30)]
COLLI = [(-180, -34), (-168, -18), (-154, 6), (-142, -14), (-130, -36), (-118, -22), (-106, 8), (-95, 27), (-84, 40), (-75, 30), (-66, 14), (-59, -4), (-53, -34), (-48, -300), (0, -400), (54, -300), (58, -26), (63, -2), (69, 19), (77, 35), (86, 46),
         (97, 28), (108, 4), (120, -20), (132, -6), (145, 14), (158, -8), (170, -30)]
BASSI = [(-180, -92), (-165, -72), (-150, -88), (-136, -104), (-122, -84), (-108, -62), (-94, -44), (-82, -40), (-70, -56), (-60, -80), (-50, -104), (-42, -122), (-34, -140), (-24, -160), (-10, -172), (4, -176), (20, -166), (34, -148), (44, -124),
         (54, -96), (64, -68), (76, -46), (88, -36), (102, -58), (116, -86), (130, -76), (144, -60), (158, -78), (170, -98)]
VICINI = [(-180, -150), (-160, -140), (-140, -156), (-120, -146), (-100, -122), (-84, -112), (-68, -128), (-52, -158), (-36, -184), (-14, -200), (8, -203), (28, -192), (46, -170), (62, -138), (78, -114), (94, -120), (112, -146), (134, -138), (156, -150)]


def valle(a):
    k = riva()
    acqua = (YY >= ALTO) & (GI < k[None, :])
    terra = (YY >= ALTO) & ~acqua
    mare(a, acqua)
    suolo(a, terra)
    bordo = acqua & ~np.roll(acqua, -1, 0)
    a[np.roll(bordo, 1, 0) & terra] = c(CIELO, 2)
    case(a, terra & (YY > ALTO + 40))
    lampioni(a, terra)
    centro(a)
    porto(a, acqua)
    lungomare(a, acqua, k)
    autostrada(a, [(-70, 62), (-60, 55), (-49, 50), (-38, 49), (-27, 54), (-18.5, 66), (-12, 88), (-5, 110), (4, 119), (12, 110), (19, 91), (27, 76), (37, 69), (48, 69), (60, 72), (72, 78)], 185)
    stadio(a)


def colline(a):
    r = np.random.default_rng(200)
    f = filo(COLLI, 7, 230, 150)
    lati = (LG > 50)
    colle(a, f, ALTO + 150, [(NEUTRO, 2), (NEUTRO, 3), (CIELO, 0), (CIELO, 1), (NUVOLE, 2)], 5.4, 231, lati, 60, 1500, 0.5)
    raffineria(a, gx(-67.5), int(f[int(gx(-67.5))]) + 22)
    for _ in range(150):                                      # la foresta di torri sui crinali
        g = r.choice((-1, 1)) * (56 + 122 * r.random() ** 1.5)
        x = int(gx(g)) % LARGO
        giu = 3 + 46 * r.random() ** 2.0
        if -70 < g < -61:
            continue
        torre(a, x, f[x] + giu, 13 + 10 * r.random() + giu * 0.28, c(ASFALTO, 0 if giu > 12 else 1), c(*((NUVOLE, 6) if abs(g) < 100 else (CIELO, 2))), r.random() < 0.25)
    for _ in range(90):                                       # finestre e lampade fra i pozzi
        g = r.choice((-1, 1)) * (56 + 122 * r.random())
        x = int(gx(g)) % LARGO
        y = f[x] + 8 + 50 * r.random()
        casa(a, x, y, 6 + 4 * r.random(), 3 + r.random(), 2, r)
        segna(a, x + 12, y - 7, c(ASFALTO, 0), 1, 7), segna(a, x + 11, y - 8, c(LUCI, 9 if r.random() < 0.7 else 15), 2, 1)
    f = filo(BASSI, 8, 240, 140)
    colle(a, f, ALTO + 205, [(ASFALTO, 1), (NEUTRO, 1), (NEUTRO, 2), (NEUTRO, 3), (TERRA, 2)], 2.4, 241, LG < 181, 74, 2600, 0.7)
    for _ in range(170):                                      # le ultime case, arrampicate sul fianco della collina
        g = -170 + 340 * r.random()
        x = int(gx(g))
        y = f[x] + 5 + 34 * r.random() ** 1.4
        if y < TUTTO - 30:
            casa(a, x, y, 11 + 5 * r.random(), 5 + 2 * r.random(), 1, r), albero(a, x + 19, y + 1, 8 + 4 * r.random(), 2, int(r.integers(6)))
    for _ in range(46):
        g = r.choice((-1, 1)) * (30 + 148 * r.random())
        x = int(gx(g)) % LARGO
        y = f[x] + 6 + 30 * r.random()
        if r.random() < 0.6:
            torre(a, x, y, 30 + 16 * r.random(), c(ASFALTO, 0), c(CIELO, 2 if abs(g) > 90 else 4), r.random() < 0.4)
        else:
            pompa(a, x, y, 1.6, c(ASFALTO, 0), 1 if r.random() < 0.5 else -1)
    f = filo(VICINI, 7, 250, 130)
    colle(a, f, TUTTO - 1, [(ASFALTO, 0), (ASFALTO, 0), (ASFALTO, 1), (NEUTRO, 1)], 0.4, 251, LG < 181, 90, 1800)
    ciuffi(a, f, LG < 181, 252, 9, c(ASFALTO, 0))
    for g, h in ((-62, 74), (-75, 58), (-99, 66), (-132, 72), (-158, 60), (60, 66), (71, 78), (90, 60), (121, 74), (149, 66)):
        x = int(gx(g))
        torre(a, x, f[x] + 8, h, c(ASFALTO, 0), c(CIELO, 1), h > 70)
    for g, v in ((-54, 1), (-88, -1), (-116, 1), (52, -1), (80, 1), (106, -1), (136, 1), (172, -1)):
        pompa(a, gx(g), f[int(gx(g))] + 7, 2.8, c(ASFALTO, 0), v)
    a[-1] = c(ASFALTO, 0)
    a[-4:-1] = np.where(SCACCO[-4:-1], c(ASFALTO, 0), a[-4:-1])


def monti(a):
    """Le due catene lontane: vanno prima della piana, così la città ci sta davanti."""
    dietro = LG > 28
    monte(a, filo(MONTI, 34, 210, 170), [(CIELO, 0), (CIELO, 1), (CIELO, 2), (NUVOLE, 3), (NUVOLE, 4)], 24, 214, 1.4, 2.2, dietro)
    monte(a, filo(PIEDI, 24, 220, 130), [(ASFALTO, 5), (ASFALTO, 6), (CIELO, 0), (CIELO, 1)], 18, 224, 1.2, 2.0, LG > 60)


def quadro():
    a = cielo()
    monti(a)
    valle(a)
    colline(a)
    return a


# ------------------------------------------------------------------------------------------------------------------------- uscita e prove

FILE = ("collina_cielo", "collina_valle")


def main():
    from fogli import salva
    q = quadro()
    vietati = np.isin(q, np.r_[0:16, 192:240])                # il trasparente, l'ombra, l'interfaccia e le vernici
    assert not vietati.any(), f"{vietati.sum()} pixel con indici vietati: {np.unique(q[vietati])}"
    for n, a in zip(FILE, (q[:ALTO], q[ALTO:])):
        salva(a, PAL, USCITA / f"{n}.png")
        print(f"{n}.png {a.shape[1]} × {a.shape[0]}")


def leggi(nome):
    from PIL import Image
    return np.array(Image.open(USCITA / f"{nome}.png"))


def veduta(gradi, riga=150, w=960, h=400, focale=800):
    """Cielo e valle montati come fa stendi_fondale: l'ultima riga del cielo sta sopra l'orizzonte, la prima della valle sotto."""
    su, giu = leggi(FILE[0]), leggi(FILE[1])
    xs = (LARGO // 2 + round(np.radians(gradi) * focale) + np.arange(w) - w // 2) % LARGO
    return np.stack([su[max(0, ALTO - (riga - y))][xs] if y < riga else giu[min(GIU - 1, y - riga)][xs] for y in range(h)])


def prova(uscita, gradi=0, riga=150):
    from PIL import Image
    Image.fromarray(PAL[veduta(float(gradi), int(riga))]).save(uscita)


def giro(cartella, riga=150):
    for g in range(-180, 180, 30):
        prova(f"{cartella}/veduta_{g:+04d}.png", g, riga)


def vedute(uscita):
    """La tavola: in salita, sul dosso, in discesa, nella curva; poi i lati e le spalle."""
    from PIL import Image
    righe = [np.hstack([veduta(*q), np.full((400, 8), c(ASFALTO, 0), np.uint8), veduta(*p)]) for q, p in
             (((-14, 370), (-14, 150)), ((-14, 60), (20, 110)), ((40, 150), (75, 200)), ((-60, 200), (-116, 250)), ((180, 200), (120, 200)))]
    Image.fromarray(PAL[np.vstack([np.vstack([q, np.full((8, q.shape[1]), c(ASFALTO, 0), np.uint8)]) for q in righe])]).save(uscita)


if __name__ == "__main__":
    voci = {"--prova": prova, "--giro": giro, "--vedute": vedute}
    if sys.argv[1:2] and sys.argv[1] in voci:
        voci[sys.argv[1]](*sys.argv[2:])
    else:
        main()
