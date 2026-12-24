#!/usr/bin/env python3
"""I luoghi dell'usato: dove si va a vedere un'auto, e la pagina degli annunci. Disegnati pixel per pixel nei colori della tavolozza.

  python3 tools/stile/luoghi_usato.py                        rifà data/sprite/usato/
  python3 tools/stile/luoghi_usato.py --prova d [nome ...]   scrive in d solo le tavole chieste, per guardarle

Il gioco posa l'auto con le ruote alla riga 322 e il centro a x 436, a 94 pixel per metro: con l'occhio a 1,15 m l'orizzonte cade alla riga 214, e
tutto quello che sta a terra segue la stessa prospettiva. Il ritratto di chi vende copre x 776-944, y 12-176. Le scene non usano mai le rampe VERNICE.
"""
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from officina import ALTA, LARGA, Tavola, mattoni, vicino
from paesaggio import (ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, RADICE, SISTEMA, TERRA, VERDE, VETRO, Foglio, agave, bordo, c, cespuglio, chioma, cielo, collina,
                       distributore, gradini, lampione, lettere, palma, palo, rumore)

USCITA = RADICE / "data/sprite/usato"
ORIZZONTE, OCCHIO, FOCALE = 214, 1.15, 800
NERO = c(SISTEMA, 6)
yy, xx = np.mgrid[0:ALTA, 0:LARGA]


# ------------------------------------------------------------------------------------------------------------------------- gli attrezzi

def scala(y):
    """Pixel per metro di quello che poggia a terra alla riga y."""
    return (y - ORIZZONTE) / OCCHIO


def a_terra(X, Z):
    s = FOCALE / Z
    return 480 + X * s, ORIZZONTE + OCCHIO * s


def da_terra(x, y):
    s = scala(y)
    return (x - 480) / s, FOCALE / s


def trama(X, Z, passo, seme):
    """Rumore disteso sul terreno, in metri: si infittisce verso l'orizzonte come una superficie vera."""
    g = np.random.default_rng(seme).random((256, 256))
    x, z = np.asarray(X) / passo + 4096, np.asarray(Z) / passo + 4096
    i, j = np.floor(x).astype(int), np.floor(z).astype(int)
    u, v = x - i, z - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    i, j = i & 255, j & 255
    i1, j1 = (i + 1) & 255, (j + 1) & 255
    return (g[j, i] * (1 - u) + g[j, i1] * u) * (1 - v) + (g[j1, i] * (1 - u) + g[j1, i1] * u) * v


S = np.maximum(yy - ORIZZONTE + 0.5, 0.5) / OCCHIO          # pixel per metro, riga per riga
MX, MZ = (xx - 480) / S, FOCALE / S                         # ogni pixel del suolo, in metri


class Scena(Tavola):
    """Una tavola che sa anche di maschere, ombre portate e materiali."""

    def __init__(self, w=LARGA, h=ALTA, fondo=0):
        super().__init__(w, h, fondo)
        self.scure = Image.new("1", (w, h), 0)

    def masc(self, *punti):
        im = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in punti], fill=1)
        return np.array(im)

    def riq(self, x, y, w, h):
        m = np.zeros((self.h, self.w), bool)
        m[max(0, round(y)) : max(0, round(y + h)), max(0, round(x)) : max(0, round(x + w))] = True
        return m

    def stendi(self, m, rampa, tono, passo=1, largo=0.10):
        """Un materiale steso su una maschera, a campiture."""
        q = self.arr()
        q[m] = (rampa * 16 + gradini(np.broadcast_to(np.asarray(tono, float), q.shape), passo, largo))[m]
        self.metti(q)

    def tinta(self, m, col):
        q = self.arr()
        q[m] = col
        self.metti(q)

    # le ombre portate si raccolgono tutte in una maschera e si stendono una volta sola: due ombre una sull'altra non fanno più buio
    def getta(self, x, y, profilo, kx=1.15, kz=0.62):
        """L'ombra di una sagoma dritta in piedi a (x, y): profilo in metri (di lato, in alto). Il sole è dietro a destra."""
        X, Z = da_terra(x, y)
        punti = [a_terra(X + dx - h * kx, max(2.0, Z - h * kz)) for dx, h in profilo]
        ImageDraw.Draw(self.scure).polygon([(round(a), round(b)) for a, b in punti], fill=1)

    def appoggia(self, x, y, rx, ry):
        ImageDraw.Draw(self.scure).ellipse([round(x - rx), round(y - ry), round(x + rx), round(y + ry)], fill=1)

    def stendi_ombre(self, forza=0.4, dove=None):
        m = np.array(self.scure)
        if dove is not None:
            m &= dove
        self.buio(np.where(m, forza, 0))
        self.scure = Image.new("1", (self.w, self.h), 0)

    def filo(self, x0, y0, x1, y1, cade, col, s=1, passi=70):
        """Un cavo che pende: restituisce i punti, per appenderci le cose."""
        punti = [(x0 + (x1 - x0) * i / passi, y0 + (y1 - y0) * i / passi + cade * 4 * i / passi * (1 - i / passi)) for i in range(passi + 1)]
        self.d.line([(round(a), round(b)) for a, b in punti], fill=int(col), width=s)
        return punti


def tramonto(t, sole, f=None):
    f = cielo() if f is None else f
    t.posa(f[300 - ORIZZONTE :, 2560 - sole : 2560 - sole + LARGA], 0, 0)


def prato(t, m, seme, tono=4.6, fitto=1.0, sole=712, secco=0.0):
    """Erba: una stesura a macchie e sopra i fili, uno per uno, dal fondo a chi guarda. Verso il sole le punte si accendono."""
    r = np.random.default_rng(seme)
    n = trama(MX, MZ, 1.1, seme) * 0.55 + trama(MX, MZ, 0.35, seme + 1) * 0.45
    vicino = np.clip(1 - np.abs(xx - sole) / 420, 0, 1)
    t.stendi(m, VERDE, tono + 3.4 * (n - 0.5) + 1.2 * vicino - 1.0, 1, 0.12)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return
    quanti = int(len(ys) * 0.16 * fitto)
    k = np.sort(r.integers(0, len(ys), quanti))
    for i in k:
        x, y = int(xs[i]), int(ys[i])
        s = (y - ORIZZONTE) / OCCHIO
        h = max(1, s * 0.075 * (0.5 + r.random()))
        q = n[y, x]
        lum = tono - 1.7 + 5.4 * q + 1.7 * r.random() + 1.9 * vicino[y, x]
        giallo = r.random() < 0.03 + 0.10 * vicino[y, x] + secco
        col = c(PAGLIA, min(12, lum + 1.5)) if giallo and lum > 6 else c(VERDE, min(11, lum))
        t.d.line([(x, y), (x + round((r.random() - 0.35) * h * 0.6), round(y - h))], fill=col)
        if h >= 4 and lum > 5:
            t.d.point((x, y), fill=c(VERDE, 3))


def tegole(t, m, x0, y0, passo_y, passo_x, toni, seme, rampa=TERRA):
    """Scandole di legno, a corsi sfalsati: ognuna con il suo tono, il filo d'ombra sotto e la fessura."""
    r = np.random.default_rng(seme)
    corso = ((yy - y0) / passo_y).astype(int)
    col = np.floor((xx - x0 + (corso % 2) * passo_x * 0.5 + (corso * 7) % 3) / passo_x).astype(int)
    caso = r.random((512, 512))
    v = caso[corso % 512, col % 512]
    tono = toni[0] + (toni[1] - toni[0]) * v
    tono = np.where((yy - y0) % passo_y < 1, tono - 2.0, np.where((yy - y0) % passo_y >= passo_y - 1, tono + 0.9, tono))
    fessura = np.floor((xx - x0 + (corso % 2) * passo_x * 0.5 + (corso * 7) % 3) % passo_x) == 0
    t.stendi(m, rampa, np.where(fessura, tono - 1.6, tono), 1, 0.0)


def doghe(t, m, y0, passo, rampa, tono, seme, sporco=1.0):
    """Assi orizzontali a sbalzo: filo chiaro sopra, ombra sotto, qualche giunta e la vernice che ha preso acqua."""
    r = np.random.default_rng(seme)
    f = (yy - y0) % passo
    n = rumore(t.w, t.h, 23, seme) * 0.6 + rumore(t.w, t.h, 5, seme + 1) * 0.4
    corso = ((yy - y0) // passo).astype(int)
    giunta = (xx + (r.integers(0, 90, 200))[corso % 200]) % 97 == 0
    v = tono + sporco * 1.6 * (n - 0.5)
    v = np.where(f == 0, v + 1.1, np.where(f == passo - 1, v - 2.2, v))
    t.stendi(m, rampa, np.where(giunta, v - 1.8, v), 1, 0.08)


def cemento(t, m, seme, tono=7.4, rampa=NEUTRO):
    n = trama(MX, MZ, 1.6, seme) * 0.5 + trama(MX, MZ, 0.30, seme + 1) * 0.3 + trama(MX, MZ, 0.06, seme + 2) * 0.2
    t.stendi(m, rampa, tono + 3.0 * (n - 0.5) * 1.3, 1, 0.12)


def crepa(t, r, x, y, passi, col, luce=None, m=None):
    for _ in range(passi):
        s = scala(max(y, ORIZZONTE + 4))
        nx, ny = x + (r.random() - 0.45) * 0.34 * s, y + (r.random() - 0.4) * 0.06 * s
        if m is not None and not (0 <= int(ny) < ALTA and 0 <= int(nx) < LARGA and m[int(ny), int(nx)]):
            return
        if luce is not None:
            t.l(x, y + 1, nx, ny + 1, luce)
        t.l(x, y, nx, ny, col)
        x, y = nx, ny


# ------------------------------------------------------------------------------------------------------------------------- 1. il vialetto

def vialetto():
    t = Scena(fondo=c(VERDE, 4))
    r = np.random.default_rng(11)
    sole = 712
    tramonto(t, sole)
    vicinato(t, r)
    suolo = yy >= ORIZZONTE + 26
    # il terreno: prato, il vialetto di cemento che si apre dalla porta del garage, il marciapiede
    centro, meta = 436, 130
    largo = meta * (yy - ORIZZONTE) / 54
    via = (yy >= 266) & (np.abs(xx - centro) <= largo) & (yy < 347)
    passaggio = yy >= 347
    prato(t, suolo & ~via & ~passaggio, 21, 4.8)
    cemento(t, via, 31, 8.2), cemento(t, passaggio, 41, 7.6)
    giunti(t, r, via, centro, meta)
    casa(t, r)
    staccionata(t, r)
    giardino(t, r)
    return t.arr()


def vicinato(t, r):
    """Oltre lo steccato: colline, le case della strada dietro, le palme alte e i fili."""
    # le palme lontane, in fila, sempre più piccole
    for x, m, seme, alta, st in ((604, 12, 3, 13.0, 0.5), (651, 15, 41, 12.5, -0.5), (676, 7, 9, 13.0, 0.3), (765, 9, 57, 13.5, 0.6), (792, 6, 5, 13.0, -0.3), (846, 12, 23, 12.0, 0.7), (902, 15, 63, 12.5, -0.6)):
        t.cosa(palma(m, seme, alta, st), x, 244)
    # la fila di alberi e tetti contro il sole
    for x in range(580, 960, 11):
        h = 14 + 16 * rumore(960, 1, 40, 4)[0][x]
        t.o(x, 240 - h * 0.4, 12, c(CIPRESSO, 1), h * 0.7)
    for x, w, b, h, finestra in ((596, 62, 246, 34, 1), (690, 54, 243, 26, 0), (838, 128, 250, 52, 2)):
        tetto = h * 0.42
        t.p(c(TERRA, 2), (x - 5, b - h + tetto), (x + w * 0.16, b - h), (x + w * 0.84, b - h), (x + w + 5, b - h + tetto)), t.l(x + w * 0.16, b - h, x + w * 0.84, b - h, c(TERRA, 9)), t.l(x + w * 0.84, b - h, x + w + 5, b - h + tetto, c(TERRA, 11))
        t.r(x, b - h + tetto, w, h - tetto, c(NUVOLE, 3)), t.r(x, b - h + tetto, w, 2, c(CIELO, 1)), t.r(x + w - 2, b - h + tetto, 2, h - tetto, c(NUVOLE, 8))
        for i in range(finestra):
            X = x + 12 + i * 52
            t.r(X, b - h * 0.5, 20, h * 0.24, NERO), t.r(X + 1, b - h * 0.5 + 1, 18, h * 0.24 - 2, c(PAGLIA, 12)), t.r(X + 9, b - h * 0.5, 2, h * 0.24, c(NUVOLE, 3)), t.r(X + 1, b - h * 0.5 + 1, 4, h * 0.24 - 2, c(PAGLIA, 9))
    t.cosa(palo(21, 0), 745, 248)
    for dx, y in ((-30, 65), (-14, 65), (14, 65), (30, 65), (-24, 82), (24, 82)):
        t.filo(745 + dx, y, 1010, y - 34 + dx * 0.1, 16, c(CIELO, 0)), t.filo(745 + dx, y, 560, y + 50 + dx * 0.2, 14, c(CIELO, 0))


def giunti(t, r, via, centro, meta):
    """Le lastre del vialetto: giunti di dilatazione, bordo consumato, olio, crepe con l'erba dentro."""
    f = lambda y: meta * (y - ORIZZONTE) / 54
    for y in (276, 288, 304, 326):
        a = f(y)
        s = 1 if y < 300 else 2
        t.r(centro - a, y, 2 * a, s, c(NEUTRO, 4)), t.r(centro - a, y + s, 2 * a, 1, c(NEUTRO, 10))
    t.l(centro, 266, centro, 346, c(NEUTRO, 4), 2), t.l(centro + 2, 268, centro + 2, 346, c(NEUTRO, 10))
    for v in (-1, 1):
        t.l(centro + v * f(266), 266, centro + v * f(346), 346, c(VERDE, 2), 2), t.l(centro + v * f(266) - v * 2, 266, centro + v * f(346) - v * 3, 346, c(NEUTRO, 11 if v < 0 else 12))
    # il marciapiede, con i suoi tagli e il cordolo in fondo
    t.r(0, 346, LARGA, 1, c(NEUTRO, 3)), t.r(0, 347, LARGA, 2, c(NEUTRO, 11))
    for k in range(-8, 9):
        a, b = (480 + k * 1.5 * scala(y) for y in (349, ALTA))
        t.l(a, 349, b, ALTA, c(NEUTRO, 3), 2), t.l(a + 2, 349, b + 2, ALTA, c(NEUTRO, 10))
    for x, y, n in ((250, 293, 9), (560, 312, 14), (300, 336, 11), (520, 280, 6), (90, 352, 8), (770, 354, 9)):
        crepa(t, r, x, y, n, c(NEUTRO, 3), c(NEUTRO, 9))
    for x, y, rx, ry in ((452, 297, 20, 3), (470, 300, 9, 2), (398, 316, 26, 4), (372, 319, 9, 2), (424, 285, 8, 1)):
        t.o(x, y, rx, c(NEUTRO, 5), ry), t.o(x + 2, y, rx * 0.55, c(NEUTRO, 3), ry * 0.5)
    for _ in range(70):          # fili d'erba nei giunti e lungo i bordi
        y = int(r.integers(270, 346))
        v = r.choice([-1, 1])
        x = centro + v * f(y) + r.normal() * 1.5
        h = scala(y) * 0.05 * (1 + r.random())
        t.l(x, y, x + r.integers(-2, 3), y - h, c(VERDE, 5 + 5 * r.random()))
    for _ in range(26):
        y = int(r.integers(290, 346))
        x = centro + r.normal() * 1.2
        t.l(x, y, x + r.integers(-1, 3), y - scala(y) * 0.035 * (0.6 + r.random()), c(VERDE, 5 + 4 * r.random()))


def finestra_accesa(t, x, y, w, h, ante=2, tenda=True, seme=1):
    """Una finestra con la luce dentro: tende raccolte, il paralume, il riflesso del cielo sul vetro."""
    t.r(x - 4, y - 4, w + 8, h + 8, c(NEUTRO, 5)), t.r(x - 3, y - 3, w + 6, h + 6, c(NEUTRO, 11)), t.r(x + w + 2, y - 3, 1, h + 6, c(NUVOLE, 14)), t.r(x - 1, y - 1, w + 2, h + 2, NERO)
    t.r(x, y, w, h, c(PAGLIA, 11)), t.r(x, y, w, h * 0.3, c(PAGLIA, 12)), t.r(x, y + h * 0.72, w, h * 0.28 + 1, c(PAGLIA, 9))
    if w > 40:          # dentro: un quadro, il lume, lo schienale del divano
        t.r(x + w * 0.56, y + h * 0.16, w * 0.2, h * 0.26, c(TERRA, 6)), t.r(x + w * 0.56 + 2, y + h * 0.16 + 2, w * 0.2 - 4, h * 0.26 - 4, c(CIPRESSO, 9))
        t.p(c(LUCI, 15), (x + w * 0.34, y + h * 0.34), (x + w * 0.46, y + h * 0.34), (x + w * 0.51, y + h * 0.58), (x + w * 0.29, y + h * 0.58)), t.r(x + w * 0.39, y + h * 0.58, 2, h * 0.2, c(TERRA, 4))
        t.r(x + w * 0.20, y + h * 0.76, w * 0.62, h * 0.24, c(TERRA, 5)), t.r(x + w * 0.20, y + h * 0.76, w * 0.62, 2, c(TERRA, 9))
    if tenda:
        for k in range(int(w * 0.2)):
            q = k / (w * 0.2)
            col = c(NUVOLE, 13 if k % 4 == 1 else 10 if k % 4 == 3 else 12)
            t.r(x + k, y, 1, h * (1 - 0.32 * q * q), col), t.r(x + w - 1 - k, y, 1, h * (1 - 0.32 * q * q), col)
        t.r(x, y, w, 4, c(NUVOLE, 9)), t.r(x, y + 3, w, 1, c(NUVOLE, 6))
    for i in range(1, ante):
        t.r(x + i * w / ante - 1, y, 3, h, c(NEUTRO, 11)), t.r(x + i * w / ante + 1, y, 1, h, c(NEUTRO, 7))
    if h > 40:
        t.r(x, y + h * 0.5 - 1, w, 2, c(NEUTRO, 11)), t.r(x, y + h * 0.5 + 1, w, 1, c(NEUTRO, 7))
    t.r(x - 6, y + h + 4, w + 12, 3, c(NEUTRO, 12)), t.r(x - 6, y + h + 7, w + 12, 1, c(NEUTRO, 3))


def persiana(t, x, y, w, h, rampa=CIPRESSO, toni=(3, 5, 8)):
    t.r(x, y, w, h, c(rampa, toni[0])), t.r(x + 1, y + 1, w - 2, h - 2, c(rampa, toni[1]))
    for i in range(3, int(h) - 3, 3):
        t.r(x + 2, y + i, w - 4, 1, c(rampa, toni[0])), t.r(x + 2, y + i + 1, w - 4, 1, c(rampa, toni[2]))
    t.r(x + w - 1, y, 1, h, c(TERRA, 9))


def casa(t, r):
    """La villetta: il corpo lungo con il portico e, davanti, il garage a capanna con la porta basculante e il canestro."""
    # --- il corpo lungo, più indietro
    b, gronda, colmo, dx = 263, 158, 88, 306
    muro = t.riq(-2, gronda, dx + 2, b - gronda)
    doghe(t, muro, gronda, 6, CIPRESSO, 9.2, 5)
    t.r(0, b - 9, dx, 9, c(NUVOLE, 2))          # lo zoccolo di mattoni
    for y in range(b - 9, b, 3):
        for x in range(-4 + (y % 2) * 5, dx, 10):
            t.r(x, y, 9, 2, c(NUVOLE, 3 + int(r.integers(0, 3))))
    # il camino, dietro il colmo
    mattoni(t, 92, 44, 34, 60, 8, 4, (3, 4, 4, 5), NUVOLE, c(NUVOLE, 1), 9)
    t.r(122, 44, 4, 60, c(TERRA, 9)), t.r(88, 40, 42, 5, c(NUVOLE, 6)), t.r(88, 40, 42, 1, c(NUVOLE, 12)), t.r(88, 45, 42, 1, NERO), t.r(98, 33, 9, 7, c(TERRA, 5)), t.r(105, 33, 2, 7, c(TERRA, 10)), t.r(111, 35, 9, 5, c(TERRA, 5)), t.r(118, 35, 2, 5, c(TERRA, 10))
    tetto = t.masc((-4, colmo), (dx + 20, colmo), (dx + 20, gronda + 4), (-4, gronda + 4))
    tegole(t, tetto, 0, colmo, 6, 9, (2.6, 5.4), 12)
    t.r(0, colmo - 2, dx, 3, c(TERRA, 7)), t.r(0, colmo - 3, dx, 1, c(TERRA, 12)), t.r(0, gronda + 3, dx, 5, c(NEUTRO, 10)), t.r(0, gronda + 3, dx, 1, c(NEUTRO, 13)), t.r(0, gronda + 8, dx, 1, NERO)
    # l'antenna della televisione
    t.r(214, 36, 2, 52, c(ASFALTO, 3)), t.l(214, 52, 204, 87, c(ASFALTO, 3)), t.l(215, 52, 226, 87, c(ASFALTO, 3)), t.l(190, 47, 242, 41, c(ASFALTO, 3), 2)
    for i, l in enumerate((16, 14, 12, 10, 8)):
        X, Y = 194 + i * 11, 46.5 - i * 1.25
        t.l(X - 1, Y - l * 0.6, X + 1, Y + l * 0.6, c(ASFALTO, 3)), t.l(X, Y - l * 0.6, X, Y - l * 0.6 + 2, c(NUVOLE, 12))
    t.buio(np.where(t.riq(0, gronda + 9, dx, 10), 0.4, 0) + np.where(t.riq(0, gronda + 19, dx, 5), 0.2, 0))
    # finestra grande con le persiane e la fioriera
    finestra_accesa(t, 104, 182, 74, 48, 3), persiana(t, 86, 178, 14, 57), persiana(t, 182, 178, 14, 57)
    t.r(100, 238, 82, 9, c(TERRA, 3)), t.r(100, 238, 82, 2, c(TERRA, 7)), t.r(180, 238, 2, 9, c(TERRA, 9))
    for i in range(46):
        x, y = 101 + r.random() * 78, 238 - r.random() * 7
        t.r(x, y, 2, 2, c(VERDE, 5 + 4 * r.random())) if i < 26 else t.r(x, y - 2, 2, 2, c(*[(LUCI, 4), (LUCI, 5), (NUVOLE, 14), (PAGLIA, 12)][i % 4]))
    # la porta, il lume, lo zerbino, i due gradini
    t.r(226, 172, 46, b - 172, c(NEUTRO, 5)), t.r(227, 173, 44, b - 173, c(NEUTRO, 11)), t.r(269, 173, 2, b - 173, c(NUVOLE, 14)), t.r(232, 178, 34, b - 178, NERO), t.r(233, 179, 32, b - 179, c(LUCI, 2)), t.r(233, 179, 32, 1, c(LUCI, 4)), t.r(263, 179, 2, b - 179, c(LUCI, 4))
    for y, h in ((205, 22), (232, 24)):
        t.r(237, y, 10, h, c(LUCI, 1)), t.r(251, y, 10, h, c(LUCI, 1)), t.r(238, y + 1, 9, h - 1, c(LUCI, 3)), t.r(252, y + 1, 9, h - 1, c(LUCI, 3)), t.r(239, y + 2, 7, h - 3, c(LUCI, 2)), t.r(253, y + 2, 7, h - 3, c(LUCI, 2))
    for i in range(3):
        t.r(237 + i * 9, 184, 7, 14, NERO), t.r(238 + i * 9, 185, 5, 12, c(PAGLIA, 12))
    t.r(259, 224, 4, 5, c(PAGLIA, 12)), t.r(259, 229, 4, 1, c(PAGLIA, 6))
    t.r(280, 186, 6, 3, NERO), t.r(279, 189, 8, 11, NERO), t.r(280, 190, 6, 9, c(LUCI, 15)), t.r(278, 200, 10, 2, NERO), t.r(202, 206, 14, 9, c(NEUTRO, 12)), t.r(202, 206, 14, 1, c(NEUTRO, 14)), t.r(205, 209, 8, 1, NERO), t.r(205, 211, 6, 1, NERO)
    f = np.clip(1 - np.hypot((xx - 283) / 40, (yy - 197) / 46), 0, 1) ** 1.4 * ((xx > 271) & (xx < 295) | (xx < 226))
    t.luce(f * 0.5, (255, 200, 110), 5)
    t.r(220, b - 5, 60, 6, c(NEUTRO, 9)), t.r(220, b - 5, 60, 1, c(NEUTRO, 13)), t.r(214, b + 1, 74, 7, c(NEUTRO, 7)), t.r(214, b + 1, 74, 1, c(NEUTRO, 12)), t.r(214, b + 8, 74, 1, NERO), t.r(234, b - 6, 32, 2, c(TERRA, 5))
    # --- il garage, davanti
    sx, dx, b, gronda, cx, colmo = 294, 578, 269, 146, 436, 72
    fronte = t.masc((sx, b), (sx, gronda), (cx, colmo + 6), (dx, gronda), (dx, b))
    doghe(t, fronte, colmo, 6, CIPRESSO, 9.6, 15)
    t.r(sx, b - 7, dx - sx, 8, c(NEUTRO, 6)), t.r(sx, b - 7, dx - sx, 1, c(NEUTRO, 10))
    t.r(sx, gronda, 7, b - gronda, c(NEUTRO, 9)), t.r(sx + 6, gronda, 1, b - gronda, c(NEUTRO, 5)), t.r(dx - 7, gronda, 7, b - gronda, c(NEUTRO, 11)), t.r(dx - 2, gronda, 2, b - gronda, c(NUVOLE, 14)), t.r(dx - 8, gronda, 1, b - gronda, c(CIPRESSO, 4))
    # la falda: ombra sotto, tavola bianca, scandole di taglio e il filo di sole
    t.buio(np.where(t.masc((sx, gronda + 14), (cx, colmo + 22), (dx, gronda + 14), (dx, gronda - 6), (cx, colmo - 6), (sx, gronda - 6)) & fronte, 0.4, 0))
    for v in (-1, 1):
        x1, y1 = cx + v * 162, gronda + 10
        t.p(c(NEUTRO, 9 if v < 0 else 11), (cx, colmo), (x1, y1), (x1, y1 + 8), (cx, colmo + 9)), t.l(cx, colmo + 9, x1, y1 + 8, NERO)
        t.p(c(TERRA, 3 if v < 0 else 6), (cx, colmo - 6), (x1 + v * 2, y1 - 6), (x1 + v * 2, y1), (cx, colmo)), t.l(cx, colmo - 6, x1 + v * 2, y1 - 6, c(TERRA, 6) if v < 0 else c(PAGLIA, 12))
        for i in range(4, 160, 9):
            t.r(cx + v * i, colmo - 6 + i * 84 / 162 + 1, 1, 5, c(TERRA, 1))
    # lo sfiato a persiana nel timpano
    t.p(NERO, (cx, 88), (cx + 22, 100), (cx - 22, 100)), t.p(c(NEUTRO, 10), (cx, 90), (cx + 18, 99), (cx - 18, 99))
    for i in range(4):
        t.r(cx - 1 - i * 4.4, 91 + i * 2.2, 2 + i * 8.8, 1, c(NEUTRO, 4))
    porta_basculante(t, 318, 172, 236, b - 172)
    canestro(t, cx, 106)
    # i due lumi di fianco alla porta
    for x in (306, 566):
        t.r(x - 3, 180, 6, 3, NERO), t.r(x - 4, 183, 8, 10, NERO), t.r(x - 3, 184, 6, 8, c(PAGLIA, 12)), t.r(x - 2, 185, 2, 6, c(LUCI, 15))
    # il pluviale, il contatore, il tubo arrotolato
    t.r(586, 158, 4, 106, c(NEUTRO, 8)), t.r(589, 158, 1, 106, c(NUVOLE, 13)), t.p(c(NEUTRO, 8), (586, 264), (590, 264), (600, 270), (596, 270))


def porta_basculante(t, x, y, w, h):
    """Un pannello solo che si alza tutto intero: perline verticali, rombi in rilievo, tre oblò, maniglia al centro."""
    t.r(x - 7, y - 7, w + 14, h + 7, c(NEUTRO, 4)), t.r(x - 6, y - 6, w + 12, h + 6, c(NEUTRO, 11)), t.r(x + w + 4, y - 6, 2, h + 6, c(NUVOLE, 14)), t.r(x - 1, y - 1, w + 2, h + 1, NERO)
    for i in range(int(w)):
        k = i % 8
        t.r(x + i, y + 1, 1, h - 1, c(NEUTRO, 7 if k == 0 else 11 if k == 1 else 10 if k < 6 else 9))
    t.r(x, y + 1, w, 1, c(NEUTRO, 6)), t.r(x, y + 2, w, 6, c(NEUTRO, 10)), t.r(x, y + 8, w, 1, c(NEUTRO, 6)), t.r(x, y + h - 9, w, 1, c(NEUTRO, 12)), t.r(x, y + h - 8, w, 6, c(NEUTRO, 9)), t.r(x, y + h - 2, w, 2, c(ASFALTO, 1))
    for v in (-1, 0, 1):
        cx, cy = x + w / 2 + v * w * 0.32, y + h * 0.52
        for q, col in ((34, c(NEUTRO, 5)), (32, c(NEUTRO, 11)), (28, c(NEUTRO, 6)), (27, c(NEUTRO, 10))):
            t.p(col, (cx - q, cy), (cx, cy - q * 0.86), (cx + q, cy), (cx, cy + q * 0.86))
        t.l(cx, cy - 28, cx + 31, cy, c(NUVOLE, 14)), t.o(cx, cy, 11, c(NEUTRO, 6)), t.o(cx, cy, 10, c(NEUTRO, 12)), t.o(cx, cy, 8, NERO), t.o(cx, cy, 7, c(VETRO, 4)), t.l(cx - 3, cy + 4, cx + 3, cy - 4, c(VETRO, 12), 2), t.r(cx - 7, cy, 15, 1, c(NEUTRO, 11))
    t.r(x + w / 2 - 11, y + h - 22, 22, 4, NERO), t.r(x + w / 2 - 10, y + h - 22, 20, 2, c(CROMO, 13)), t.r(x + w / 2 - 10, y + h - 20, 20, 1, c(CROMO, 6)), t.o(x + w / 2, y + h - 13, 2, c(PAGLIA, 11))
    t.buio(np.where(t.riq(x, y, w, 9), 0.4, 0) + np.where(t.riq(x, y + 9, 5, h - 9), 0.2, 0))


def canestro(t, x, y):
    t.r(x - 27, y - 1, 54, 38, NERO), t.r(x - 26, y, 52, 36, c(NEUTRO, 11)), t.r(x + 24, y, 2, 36, c(NUVOLE, 14)), t.r(x - 26, y, 52, 1, c(NEUTRO, 14)), t.cornice(x - 11, y + 13, 22, 17, c(LUCI, 3)), t.cornice(x - 10, y + 14, 20, 15, c(LUCI, 4))
    t.r(x - 8, y + 31, 16, 3, c(LUCI, 2))
    for i in range(7):          # la retina, strappata da una parte
        a = x - 11 + i * 3.6
        t.l(a, y + 36, x - 6 + i * 2, y + 50 - (4 if i > 4 else 0), c(NEUTRO, 13 if i % 2 else 10)), t.l(x + 11 - i * 3.6, y + 36, x + 6 - i * 2, y + 50 - (6 if i < 2 else 0), c(NEUTRO, 10))
    t.anello(x, y + 35, 13, c(LUCI, 2), 3), t.anello(x, y + 34, 13, c(LUCI, 5), 3)


def staccionata(t, r):
    """Lo steccato bianco, dal garage al bordo: contro sole, con il filo di luce sul fianco destro di ogni stecca."""
    b, h = 262, 45
    for y in (b - 34, b - 14):
        t.r(592, y, 370, 5, c(NEUTRO, 7)), t.r(592, y, 370, 1, c(NUVOLE, 12)), t.r(592, y + 5, 370, 1, NERO)
    for i, x in enumerate(range(593, 962, 9)):
        d = int(r.integers(-1, 2))
        if i == 27:          # una stecca caduta
            continue
        palo_ = i % 10 == 0
        su = b - h + d - (5 if palo_ else 0)
        l = 8 if palo_ else 6
        t.p(NERO, (x - 1, b), (x - 1, su + 3), (x + l / 2 - 1, su - 2), (x + l, su + 3), (x + l, b))
        t.p(c(NEUTRO, 11 if palo_ else 10), (x, b), (x, su + 3), (x + l / 2 - 1, su), (x + l - 1, su + 3), (x + l - 1, b))
        t.r(x + l - 2, su + 3, 2, b - su - 3, c(NUVOLE, 14)), t.r(x, su + 4, 1, b - su - 4, c(NEUTRO, 8)), t.r(x + 2, b - 32, 1, 1, NERO), t.r(x + 2, b - 12, 1, 1, NERO)
        t.r(x, b - 3 - (i * 5) % 4, l - 2, 4, c(NEUTRO, 6))


def cassetta(t, x, y):
    """La cassetta della posta sul suo palo, con la bandierina alzata."""
    s = scala(y)
    t.r(x - 6, y - 0.92 * s, 11, 0.92 * s, NERO), t.r(x - 5, y - 0.92 * s, 9, 0.92 * s, c(TERRA, 4)), t.r(x + 1, y - 0.92 * s, 3, 0.92 * s, c(TERRA, 6)), t.r(x + 3, y - 0.92 * s, 2, 0.92 * s, c(TERRA, 11))
    for i in range(7):
        t.r(x - 4 + (i * 3) % 6, y - 12 - i * 12, 1, 7, c(TERRA, 2))
    t.p(NERO, (x - 5, y - 58), (x - 26, y - 88), (x - 20, y - 88), (x + 2, y - 60)), t.p(c(TERRA, 5), (x - 5, y - 61), (x - 23, y - 87), (x - 20, y - 87), (x, y - 62))
    Y = y - 0.92 * s
    w, h = 62, 27
    X = x - 34
    t.r(X - 2, Y - 2, w + 4, 6, NERO), t.r(X - 1, Y - 1, w + 2, 4, c(TERRA, 6)), t.r(X - 1, Y - 1, w + 2, 1, c(TERRA, 11))
    for j in range(h):          # il tunnel di lamiera
        q = j / (h - 1)
        rientro = round(7 * max(0, 1 - q * 2.2) ** 2)
        tono = 13 if q < 0.10 else 11 if q < 0.24 else 9 if q < 0.42 else 7 if q < 0.8 else 5
        t.r(X + rientro - 1, Y - h + j - 1, w - 2 * rientro + 2, 1, NERO), t.r(X + rientro, Y - h + j - 1, w - 2 * rientro, 1, c(CROMO, tono))
    t.r(X + 6, Y - h - 2, w - 12, 1, NERO), t.r(X + 7, Y - h - 1, w - 15, 1, c(NUVOLE, 14))
    t.r(X + w - 9, Y - h + 3, 9, h - 5, c(CROMO, 8)), t.r(X + w - 9, Y - h + 2, 1, h - 3, c(CROMO, 3)), t.r(X + w - 2, Y - h + 5, 2, h - 6, c(NUVOLE, 14)), t.r(X + w - 6, Y - h - 4, 4, 5, c(CROMO, 5)), t.r(X + w - 6, Y - h - 4, 4, 1, c(CROMO, 13))
    t.r(X + 14, Y - 22, 2, 14, NERO), t.r(X + 14, Y - 38, 3, 17, c(LUCI, 1)), t.r(X + 15, Y - 38, 13, 9, NERO), t.r(X + 15, Y - 37, 12, 7, c(LUCI, 3)), t.r(X + 15, Y - 37, 12, 1, c(LUCI, 5)), t.o(X + 15.5, Y - 21, 2, c(CROMO, 12))
    t.testo("412", X + 25, Y - 15, NERO, 0)


def fenicottero(t, x, y, h, verso=1):
    """Il fenicottero di plastica rosa."""
    k = h / 60
    P = lambda a, b: (x + verso * a * k, y - b * k)
    t.l(*P(-3, 0), *P(-2, 26), c(ASFALTO, 3), 2), t.l(*P(5, 0), *P(3, 26), c(ASFALTO, 5), 2)
    t.p(NERO, P(-20, 31), P(-8, 41), P(8, 42), P(15, 35), P(10, 25), P(-6, 22)), t.p(c(NUVOLE, 9), P(-18, 31), P(-8, 39), P(8, 40), P(13, 34), P(9, 27), P(-6, 24))
    t.p(c(NUVOLE, 6), P(-15, 30), P(-4, 32), P(8, 28), P(-5, 25)), t.p(c(NUVOLE, 12), P(-6, 38), P(7, 39), P(12, 35), P(2, 36))
    pt = [P(11, 34), P(17, 40), P(15, 47), P(9, 51), P(9, 57), P(15, 59)]
    t.d.line([(round(a), round(b)) for a, b in pt], fill=NERO, width=max(3, round(6 * k))), t.d.line([(round(a), round(b)) for a, b in pt], fill=c(NUVOLE, 10), width=max(2, round(3.4 * k)))
    t.o(*P(16, 58), 3.6 * k, c(NUVOLE, 10)), t.p(NERO, P(19, 60), P(26, 53), P(24, 51), P(18, 56)), t.p(c(PAGLIA, 11), P(18, 59), P(22, 57), P(20, 55)), t.r(*P(16, 60), 1, 1, NERO)


def fogliame(f, seme, rampa=VERDE, fitto=0.16, lunga=2):
    """Le foglie una per una sopra una chioma: chiare dove guarda il sole, scure nelle tasche. E via i ciuffi staccati."""
    from scipy import ndimage as nd
    a = f.arr()
    pezzi, n = nd.label(a > 0)
    if n > 1:
        grande = np.bincount(pezzi.ravel())[1:].argmax() + 1
        a[(pezzi != grande)] = 0
    r = np.random.default_rng(seme)
    f.metti(a)
    ys, xs = np.nonzero(a // 16 == rampa)
    for i in r.integers(0, len(ys), int(len(ys) * fitto)):
        x, y = int(xs[i]), int(ys[i])
        t = int(a[y, x]) % 16
        su = t + (2 if r.random() < 0.6 else -2)
        dx = 1 if r.random() < 0.65 else -1
        pt = [(x + k * dx, y + k // 2) for k in range(lunga)]
        if all(0 <= u < f.w and 0 <= v < f.h and a[v, u] for u, v in pt):
            f.d.point(pt, fill=c(rampa, min(11, max(1, su))))
    return f


def agrume(m, seme):
    """Un arancio carico di frutti."""
    r = np.random.default_rng(seme)
    f = Foglio(3.6, 3.5, m)
    f.linea(0, 0, 0.05, 1.3, c(TERRA, 1), 0.17 * m), f.linea(0.05, 0, 0.09, 1.3, c(TERRA, 5), 0.05 * m), f.linea(0.03, 1.0, -0.5, 1.7, c(TERRA, 1), 0.09 * m), f.linea(0.05, 1.0, 0.6, 1.8, c(TERRA, 2), 0.09 * m)
    chioma(f, 0, 2.2, 1.32, 1.02, seme, VERDE, 3.4, 5.4, 0.11)
    f.metti(bordo(f.arr(), c(VERDE, 1)))
    fogliame(f, seme + 1, VERDE, 0.13, 3)
    a = f.arr()
    for _ in range(34):
        an, d = r.random() * 2 * pi, r.random() ** 0.6
        x, y = 1.25 * d * cos(an), 2.15 + 0.95 * d * sin(an)
        X, Y = f.p(x, y)
        if 0 <= int(Y) < f.h and 0 <= int(X) < f.w and a[int(Y), int(X)]:
            f.tondo(x, y, 0.065, c(TERRA, 5)), f.tondo(x + 0.012, y + 0.012, 0.045, c(TERRA, 10)), f.tondo(x + 0.03, y + 0.03, 0.018, c(PAGLIA, 13))
    return f


def fiorito(m, seme, largo, alto, fiori, rampa=VERDE):
    """Un cespuglio in fiore: la chioma e sopra i fiori a gruppi, più fitti dove batte il sole."""
    r = np.random.default_rng(seme)
    f = fogliame(cespuglio(m, seme, largo, alto, rampa), seme, rampa, 0.14)
    a = f.arr()
    ys, xs = np.nonzero(a)
    for _ in range(int(60 * largo)):
        i = int(r.integers(len(ys)))
        if xs[i] < f.w * 0.5 and r.random() < 0.4:
            continue
        ra, to = fiori[int(r.integers(len(fiori)))]
        f.d.point([(int(xs[i]), int(ys[i])), (int(xs[i]) + 1, int(ys[i]))], fill=c(ra, to)), f.d.point((int(xs[i]) + 1, int(ys[i]) - 1), fill=c(ra, to + 2))
    q = f.arr()
    q[a == 0] = 0
    f.metti(q)
    return f


def triciclo(t, x, y, k=1.0):
    P = lambda a, b: (x + a * k, y - b * k)
    ruota = lambda a, b, q: (t.o(*P(a, b), q * k, NERO), t.anello(*P(a, b), (q - 2.4) * k, c(CROMO, 9)), t.anello(*P(a, b), (q - 3.4) * k, c(CROMO, 12)), [t.l(*P(a, b), *P(a + (q - 4) * cos(i * pi / 5), b + (q - 4) * sin(i * pi / 5)), c(CROMO, 7)) for i in range(10)], t.o(*P(a, b), 2.2 * k, c(LUCI, 3)))
    ruota(-33, 12, 11), t.l(*P(-30, 12), *P(-8, 12), c(CROMO, 5), 2)
    t.p(NERO, P(-40, 20), P(-14, 20), P(-14, 25), P(-40, 25)), t.p(c(LUCI, 3), P(-39, 21), P(-15, 21), P(-15, 24), P(-39, 24)), t.r(*P(-39, 24), 25 * k, 1, c(LUCI, 5))
    t.d.line([P(-20, 22), P(-8, 24), P(14, 42)], fill=NERO, width=6), t.d.line([P(-20, 23), P(-8, 25), P(14, 43)], fill=c(LUCI, 3), width=4), t.l(*P(-7, 27), *P(13, 44), c(LUCI, 5))
    t.p(NERO, P(-20, 40), P(2, 41), P(3, 37), P(-6, 34), P(-18, 35)), t.p(c(NEUTRO, 12), P(-19, 39), P(1, 40), P(1, 38), P(-6, 35), P(-17, 36)), t.l(*P(-8, 34), *P(-8, 26), c(CROMO, 11), 2)
    ruota(24, 20, 19)
    t.l(*P(24, 20), *P(12, 50), NERO, 5), t.l(*P(24, 20), *P(12, 50), c(LUCI, 3), 3), t.l(*P(12, 50), *P(9, 60), c(CROMO, 11), 3)
    t.d.line([P(-1, 60), P(6, 62), P(12, 60), P(19, 63)], fill=c(CROMO, 13), width=2), t.r(*P(-5, 62), 6, 4, c(NEUTRO, 12)), t.r(*P(18, 65), 6, 4, c(NEUTRO, 12))
    for i, col in enumerate(((LUCI, 4), (PAGLIA, 12), (SISTEMA, 12))):          # le frange al manubrio
        t.l(*P(-4, 60), *P(-9 + i * 3, 50), c(*col)), t.l(*P(22, 61), *P(20 + i * 3, 51), c(*col))
    t.p(c(LUCI, 2), P(8, 34), P(24, 41), P(40, 34), P(38, 31), P(24, 37), P(10, 31)), t.l(*P(12, 37), *P(24, 41), c(LUCI, 5)), t.l(*P(24, 41), *P(38, 35), c(LUCI, 5))
    t.r(*P(20, 16), 9, 3, c(ASFALTO, 7)), t.r(*P(20, 16), 9, 1, c(ASFALTO, 11))


def girandola(t, x, y, r):
    """L'innaffiatoio: quattro archi d'acqua, gocce accese dal sole."""
    s = scala(y)
    for gx, gz in ((1.0, 0.15), (-0.95, 0.35), (0.55, 0.9), (-0.45, -0.75)):
        for i in range(70):
            q = i / 69
            for _ in range(1 + (q > 0.35) + (q > 0.7)):
                X, Y = x + gx * 1.7 * s * q + r.normal() * 5 * q, y - 6 - (3.0 * q * (1 - q) * 0.95 * s) + gz * 0.20 * s * q + r.normal() * 5 * q
                if r.random() < 0.72 - 0.25 * q:
                    t.r(X, Y, 1, 1 + (r.random() < 0.35), c(*[(PAGLIA, 14), (NUVOLE, 15), (MARE, 12), (CROMO, 11)][int(r.integers(4))]))
    t.r(x - 7, y - 2, 15, 3, NERO), t.r(x - 6, y - 2, 13, 1, c(PAGLIA, 9)), t.r(x - 1, y - 8, 3, 6, c(PAGLIA, 7)), t.r(x + 1, y - 8, 1, 6, c(PAGLIA, 12)), t.l(x - 7, y - 9, x + 7, y - 8, c(CROMO, 12), 2)


def gatto(t, x, y):
    """Il gatto sullo steccato, contro sole."""
    t.o(x, y - 6, 5, c(ASFALTO, 1), 7), t.o(x + 2, y - 15, 4, c(ASFALTO, 1)), t.p(c(ASFALTO, 1), (x - 2, y - 16), (x - 1, y - 22), (x + 2, y - 18)), t.p(c(ASFALTO, 1), (x + 3, y - 18), (x + 5, y - 22), (x + 6, y - 16))
    t.d.line([(x - 3, y - 2), (x - 8, y + 3), (x - 7, y + 12), (x - 10, y + 15)], fill=c(ASFALTO, 1), width=2), t.l(x + 5, y - 9, x + 5, y - 3, c(TERRA, 11)), t.l(x + 6, y - 15, x + 5, y - 12, c(TERRA, 12)), t.r(x + 5, y - 21, 1, 3, c(TERRA, 11))


def giardino(t, r):
    """Davanti: aiuole, l'arancio, cassetta della posta, fenicotteri, triciclo, girandola, il cartello, e tutte le ombre lunghe."""
    suolo = yy >= 262
    # le ombre: casa, steccato, e una per ogni cosa che sta sul prato
    t.getta(436, 270, [(-3.0, 0), (-3.0, 2.6), (0, 4.2), (3.0, 2.6), (3.0, 0)], 0.9, 0.95)
    t.getta(150, 264, [(-4, 0), (-4, 3.4), (4, 3.4), (4, 0)], 0.9, 0.62)
    for i, x in enumerate(range(593, 962, 9)):
        if i != 27:
            t.getta(x + 3, 263, [(-0.05, 0), (-0.05, 1.1), (0.05, 1.1), (0.05, 0)], 0.6, 1.9)
    t.getta(34, 300, [(-0.1, 0), (-0.1, 1.1), (-0.9, 1.7), (-0.9, 2.5), (0, 2.9), (0.9, 2.5), (0.9, 1.7), (0.1, 1.1), (0.1, 0)], 0.9, 0.7)
    t.getta(752, 343, [(-0.05, 0), (-0.05, 0.9), (-0.3, 0.9), (-0.3, 1.15), (0.26, 1.15), (0.26, 0.9), (0.05, 0.9), (0.05, 0)], 1.1, 0.35)
    t.getta(148, 311, [(-0.03, 0), (-0.2, 0.3), (-0.05, 0.45), (0.1, 0.5), (0.1, 0.7), (0.25, 0.7), (0.15, 0.4), (0.03, 0)], 1.2, 0.5)
    t.getta(112, 300, [(-0.03, 0), (-0.2, 0.3), (-0.05, 0.45), (0.1, 0.5), (0.1, 0.7), (0.25, 0.7), (0.15, 0.4), (0.03, 0)], 1.2, 0.5)
    t.getta(884, 338, [(-0.3, 0), (-0.3, 0.75), (0.3, 0.75), (0.3, 0)], 1.1, 0.4)
    t.appoggia(66, 341, 48, 5)
    t.stendi_ombre(0.4, suolo)
    # dove il sole passa: una mano calda sul cemento e sull'erba, più forte verso destra
    calda = np.clip(1 - np.abs(xx - 712 - (yy - 262) * 0.2) / (190 + (yy - 262) * 1.4), 0, 1) * (yy > 284) * (0.16 + 0.10 * trama(MX, MZ, 1.2, 77))
    t.luce(calda, (255, 150, 84), 8, True)
    # aiuole lungo la casa e lungo lo steccato
    for x, seme, l, h, f_ in ((22, 3, 0.8, 0.75, ((NUVOLE, 12), (NUVOLE, 9))), (62, 14, 0.6, 0.6, ((PAGLIA, 12),)), (196, 9, 0.42, 0.62, ((LUCI, 4), (LUCI, 5)))):
        t.cosa(fiorito(44, seme, l, h, f_), x, 270)
    for x, seme, l, h, f_ in ((624, 21, 0.7, 0.55, ((LUCI, 4), (LUCI, 5))), (668, 22, 0.5, 0.42, ((NUVOLE, 13), (NEUTRO, 13))), (716, 23, 0.8, 0.5, ((LUCI, 3), (LUCI, 5))), (778, 24, 0.55, 0.45, ((PAGLIA, 12), (PAGLIA, 10))), (846, 25, 0.8, 0.62, ((NUVOLE, 9), (NUVOLE, 12))), (914, 26, 0.6, 0.45, ((LUCI, 4), (PAGLIA, 12))), (952, 27, 0.6, 0.7, ((NEUTRO, 13), (NUVOLE, 14)))):
        t.cosa(fiorito(43, seme, l, h, f_), x, 268)
    gatto(t, 706, 219)
    t.cosa(agrume(74, 5), 34, 300)
    for x, y, w in ((246, 276, 17), (222, 281, 15), (244, 286, 15), (216, 292, 18)):          # le pietre fino alla porta
        t.o(x, y, w, c(VERDE, 1), 3), t.o(x, y - 1, w - 1, c(NEUTRO, 6), 2.4), t.r(x - w * 0.5, y - 3, w * 1.1, 1, c(NEUTRO, 9))
    fenicottero(t, 112, 300, 50, -1), fenicottero(t, 148, 312, 58)
    girandola(t, 838, 306, r)
    prec = None
    for i in range(80):          # la gomma verde, dal rubinetto alla girandola
        q = i / 79
        p_ = (594 + (834 - 594) * q + 26 * sin(q * 9), 272 + 32 * q ** 1.3 + 5 * sin(q * 14))
        if prec:
            t.l(prec[0], prec[1] + 1, p_[0], p_[1] + 1, c(VERDE, 1), 2), t.l(*prec, *p_, c(CIPRESSO, 11))
        prec = p_
    cassetta(t, 752, 343)
    triciclo(t, 66, 341)
    cartello_vendesi(t, 884, 338)
    # il giornale di oggi, ancora arrotolato, sul marciapiede
    t.appoggia(661, 356, 20, 3), t.stendi_ombre(0.4)
    t.p(NERO, (640, 349), (678, 345), (682, 352), (644, 357)), t.p(c(NEUTRO, 12), (641, 350), (677, 346), (680, 351), (644, 356)), t.l(641, 350, 677, 346, c(NEUTRO, 14)), t.o(679, 349, 2.4, c(NEUTRO, 9), 3), t.o(679, 349, 1.2, c(NEUTRO, 4), 2), t.l(657, 348, 660, 354, c(LUCI, 3), 2)
    for i in range(3):
        t.l(645 + i, 352 + i, 655 + i, 351 + i, c(NEUTRO, 8)), t.l(663 + i, 350 + i, 674, 349 + i, c(NEUTRO, 8))


def cartello_vendesi(t, x, y):
    """Compensato, vernice rossa e mano poco ferma."""
    for dx in (-24, 20):
        t.r(x + dx, y - 78, 6, 80, NERO), t.r(x + dx + 1, y - 78, 4, 79, c(TERRA, 5)), t.r(x + dx + 4, y - 78, 1, 79, c(TERRA, 11))
    t.p(NERO, (x - 39, y - 74), (x + 40, y - 78), (x + 41, y - 31), (x - 38, y - 28)), t.p(c(NEUTRO, 11), (x - 38, y - 73), (x + 39, y - 77), (x + 40, y - 32), (x - 37, y - 29)), t.l(x - 38, y - 73, x + 39, y - 77, c(NUVOLE, 14)), t.l(x + 39, y - 77, x + 40, y - 32, c(NUVOLE, 14), 2)
    for i in range(6):
        t.l(x - 34 + i * 13, y - 62 + (i * 17) % 26, x - 24 + i * 12, y - 62 + (i * 17) % 26, c(NEUTRO, 10))
    t.testo("FOR", x, y - 71, c(LUCI, 2), 1, True), t.testo("SALE", x + 1, y - 51, c(LUCI, 2), 1, True)
    t.l(x - 15, y - 57, x - 15, y - 52, c(LUCI, 2)), t.l(x + 13, y - 37, x + 13, y - 32, c(LUCI, 2))


# ------------------------------------------------------------------------------------------------------------------------- 2. il lotto dell'usato

def citta(t, r, x0, x1, base=ORIZZONTE, alta=44, seme_luci=0.42):
    """I palazzi contro il cielo, con le finestre accese."""
    for x in range(x0, x1):
        if r.random() > 0.085:
            continue
        w, h = int(r.integers(9, 27)), int(8 + alta * r.random() ** 1.6)
        lontano = r.random() < 0.5
        t.r(x, base - h, w, h, c(NUVOLE, 2) if lontano else c(CIELO, 1)), t.r(x + w - 1, base - h, 1, h, c(NUVOLE, 6 if lontano else 4))
        if h > alta * 0.6:
            t.r(x + w // 2, base - h - 9, 1, 9, c(CIELO, 1)), t.r(x + w // 2, base - h - 10, 1, 1, c(LUCI, 5))
        for v in range(base - h + 3, base - 3, 4):
            for u in range(x + 2, x + w - 3, 4):
                if r.random() < seme_luci:
                    t.r(u, v, 2, 2, c(LUCI, 8 if r.random() < 0.6 else 13))


def lucciole(t, punti, colore=(255, 190, 110), raggio=3.2, forza=0.42):
    """L'alone di tante lampadine insieme, steso una volta sola."""
    from scipy import ndimage as nd
    f = np.zeros((t.h, t.w), np.float32)
    for x, y in punti:
        X, Y = round(x), round(y)
        if 0 <= X < t.w and 0 <= Y < t.h:
            f[Y, X] += 1
    f = nd.gaussian_filter(f, raggio) * raggio * raggio * 5.0
    t.luce(np.clip(f, 0, 1) * forza, colore, 5)


def lampadine(t, x0, y0, x1, y1, cade, passo=11):
    """Un filo di lampadine: restituisce dove sono."""
    pt = t.filo(x0, y0, x1, y1, cade, c(ASFALTO, 1))
    lungo = np.cumsum([0] + [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pt, pt[1:])])
    out = []
    for d in np.arange(passo / 2, lungo[-1], passo):
        x, y = np.interp(d, lungo, [p[0] for p in pt]), np.interp(d, lungo, [p[1] for p in pt])
        out.append((x, y + 3))
    return out


def accendi(t, punti):
    for x, y in punti:
        t.r(x - 1, y - 2, 2, 2, c(ASFALTO, 2)), t.r(x - 1, y, 3, 3, c(LUCI, 9)), t.r(x - 1, y, 2, 2, c(LUCI, 15))


BANDIERE = ((LUCI, 3), (NEUTRO, 13), (MARE, 7), (PAGLIA, 11), (CIPRESSO, 9), (LUCI, 5))


def bandierine(t, x0, y0, x1, y1, cade, l0, l1, seme):
    """Il filo di bandierine a triangolo, mosse dal vento; l0 e l1 la misura ai due capi."""
    r = np.random.default_rng(seme)
    pt = t.filo(x0, y0, x1, y1, cade, c(ASFALTO, 1), 1, 160)
    lungo = np.cumsum([0] + [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pt, pt[1:])])
    d, i = 3.0, 0
    while d < lungo[-1] - 3:
        l = l0 + (l1 - l0) * d / lungo[-1]
        a, b = ((np.interp(q, lungo, [p[0] for p in pt]), np.interp(q, lungo, [p[1] for p in pt])) for q in (d, d + l))
        ra, to = BANDIERE[i % len(BANDIERE)]
        vento = l * (0.10 + 0.55 * r.random())
        punta = ((a[0] + b[0]) / 2 - vento, (a[1] + b[1]) / 2 + l * (1.45 - 0.25 * r.random()))
        t.p(c(ra, to), a, b, punta)
        t.p(c(ra, max(0, to - 2)), a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), punta), t.l(*b, *punta, c(ra, min(15, to + 2)) if ra != LUCI else c(LUCI, 5))
        d, i = d + l * 1.28, i + 1


def muso(m, rampa, tono, seme, tipo=0, cartello=True):
    """Un'auto qualunque vista davanti, in controluce: nessun modello vero. 0 bombata, 1 anni Cinquanta, 2 squadrata, 3 furgoncino."""
    r = np.random.default_rng(seme)
    f = Foglio(2.3, 2.0, m, 0.1)
    k = lambda v: c(rampa, tono + v)
    larga, cofano, tetto, spalla = ((0.88, 1.02, 1.60, 0.52), (0.96, 0.92, 1.46, 0.62), (0.94, 0.86, 1.38, 0.66), (0.90, 1.10, 1.78, 0.70))[tipo]
    f.rett(-0.8, 0.20, 0.8, 0.5, NERO)
    for v in (-1, 1):          # le gomme
        a = 0.56 if v > 0 else -0.82
        f.rett(a, 0, a + 0.26, 0.5, NERO), f.rett(a + 0.03, 0.03, a + 0.23, 0.5, c(ASFALTO, 4)), f.rett(a + 0.18, 0.03, a + 0.23, 0.5, c(ASFALTO, 7)), f.rett(a + 0.08, 0.03, a + 0.10, 0.5, c(ASFALTO, 1)), f.rett(a + 0.14, 0.03, a + 0.16, 0.5, c(ASFALTO, 1))
    # l'abitacolo: montanti, vetro, tetto
    q = cofano - 0.04
    f.poli([(-spalla - 0.18, q), (-spalla, tetto - 0.10), (-spalla + 0.12, tetto), (spalla - 0.12, tetto), (spalla, tetto - 0.10), (spalla + 0.18, q)], NERO)
    f.poli([(-spalla - 0.14, q), (-spalla + 0.03, tetto - 0.10), (-spalla + 0.13, tetto - 0.03), (spalla - 0.13, tetto - 0.03), (spalla - 0.03, tetto - 0.10), (spalla + 0.14, q)], k(1))
    f.poli([(-spalla - 0.06, q), (-spalla + 0.09, tetto - 0.13), (spalla - 0.09, tetto - 0.13), (spalla + 0.06, q)], NERO)
    f.poli([(-spalla - 0.02, q), (-spalla + 0.12, tetto - 0.16), (spalla - 0.12, tetto - 0.16), (spalla + 0.02, q)], c(VETRO, 4))
    f.poli([(-spalla + 0.05, q + 0.16), (-spalla + 0.12, tetto - 0.16), (spalla - 0.12, tetto - 0.16), (spalla - 0.08, q + 0.24)], c(VETRO, 6))
    for v in (-1, 1):          # i sedili, dietro il vetro
        f.rett(v * 0.28 - 0.17, q, v * 0.28 + 0.17, q + 0.20, c(TERRA, 2))
    f.linea(-spalla + 0.17, tetto - 0.03, spalla - 0.14, tetto - 0.03, c(NUVOLE, 13), 1), f.linea(spalla - 0.12, tetto - 0.03, spalla + 0.13, q, c(TERRA, 12), max(1, 0.035 * m))
    # la cassa: parafanghi, cofano, muso
    if tipo == 0:
        for v in (-1, 1):
            f.tondo(v * 0.66, 0.70, 0.30, NERO, 0.36), f.tondo(v * 0.66, 0.70, 0.27, k(0), 0.33), f.tondo(v * 0.66 + 0.05, 0.80, 0.17, k(2), 0.18)
        f.poli([(-0.46, 0.34), (-0.50, 0.86), (-0.34, 1.05), (0.34, 1.05), (0.50, 0.86), (0.46, 0.34)], NERO), f.poli([(-0.43, 0.36), (-0.47, 0.85), (-0.32, 1.02), (0.32, 1.02), (0.47, 0.85), (0.43, 0.36)], k(1)), f.poli([(0, 0.4), (0.02, 1.02), (0.32, 1.02), (0.47, 0.85), (0.43, 0.4)], k(2))
        f.poli([(-0.27, 0.46), (-0.30, 0.80), (0, 0.92), (0.30, 0.80), (0.27, 0.46)], NERO)
        for i in range(-4, 5):
            f.linea(i * 0.062, 0.48, i * 0.066, 0.86 - abs(i) * 0.02, c(CROMO, 11 if i > 0 else 8), 1)
        fari = [(v * 0.68, 0.80, 0.105) for v in (-1, 1)]
    else:
        f.poli([(-larga, 0.34), (-larga - 0.02, 0.72), (-larga + 0.07, cofano), (-0.5, cofano + 0.05), (0.5, cofano + 0.05), (larga - 0.07, cofano), (larga + 0.02, 0.72), (larga, 0.34)], NERO)
        f.poli([(-larga + 0.03, 0.36), (-larga + 0.01, 0.72), (-larga + 0.09, cofano - 0.03), (-0.5, cofano + 0.02), (0.5, cofano + 0.02), (larga - 0.09, cofano - 0.03), (larga - 0.01, 0.72), (larga - 0.03, 0.36)], k(0))
        f.poli([(-larga + 0.05, 0.80), (-larga + 0.10, cofano - 0.03), (-0.5, cofano + 0.02), (0.5, cofano + 0.02), (larga - 0.10, cofano - 0.03), (larga - 0.05, 0.80)], k(2))
        f.linea(-0.44, 0.80, -0.36, cofano + 0.02, k(-1), 1), f.linea(0.44, 0.80, 0.36, cofano + 0.02, k(-1), 1), f.linea(-0.5, cofano + 0.02, 0.5, cofano + 0.02, c(NUVOLE, 12), 1)
        a, b = (0.54, 0.76) if tipo < 3 else (0.50, 0.70)
        g = 0.56 if tipo == 1 else larga - 0.08
        f.rett(-g, a, g, b, NERO)
        if tipo == 1:
            for i in range(-6, 7):
                f.rett(i * 0.082 - 0.022, a + 0.02, i * 0.082 + 0.022, b - 0.02, c(CROMO, 11 if i > -1 else 8))
        else:
            for i in range(3 if tipo == 2 else 2):
                f.rett(-g + 0.03, a + 0.03 + i * 0.07, g - 0.03, a + 0.055 + i * 0.07, c(CROMO, 9 + i))
        fari = [(v * 0.75, 0.68, 0.10) for v in (-1, 1)] if tipo in (1, 3) else [(v * u, 0.65, 0.078) for v in (-1, 1) for u in (0.58, 0.76)]
    for x, y, q in fari:
        f.tondo(x, y, q + 0.03, NERO), f.tondo(x, y, q + 0.012, c(CROMO, 12)), f.tondo(x, y, q - 0.015, c(CROMO, 8)), f.tondo(x + 0.02, y + 0.02, q * 0.45, c(NEUTRO, 13))
    f.rett(-larga - 0.03, 0.33, larga + 0.03, 0.49, NERO), f.rett(-larga, 0.35, larga, 0.47, c(CROMO, 7)), f.rett(-larga, 0.41, larga, 0.47, c(CROMO, 11)), f.rett(-larga, 0.45, larga, 0.47, c(NUVOLE, 14))
    for v in (-1, 1):
        f.rett(v * 0.40 - 0.05, 0.31, v * 0.40 + 0.05, 0.52, c(CROMO, 9)), f.rett(v * 0.40, 0.31, v * 0.40 + 0.05, 0.52, c(CROMO, 13))
    f.rett(-0.16, 0.30, 0.16, 0.44, NERO), f.rett(-0.14, 0.32, 0.14, 0.42, c(PAGLIA, 11)), f.rett(-0.10, 0.36, 0.10, 0.385, NERO)
    f.linea(larga - 0.02, 0.50, larga, 0.74, c(TERRA, 12), 1)
    if cartello:          # il prezzo sul parabrezza: segni, non cifre
        x = -0.06 + 0.12 * r.random()
        y = cofano + 0.12
        f.rett(x - 0.36, y, x + 0.36, y + 0.27, NERO), f.rett(x - 0.34, y + 0.02, x + 0.34, y + 0.25, c(PAGLIA, 14) if seme % 3 else c(NEUTRO, 13))
        for i in range(4):
            a = x - 0.26 + i * 0.145
            f.linea(a, y + 0.07, a + 0.05, y + 0.20, c(LUCI, 2), max(1, 0.045 * m)), f.linea(a + 0.05, y + 0.20, a + 0.09, y + (0.08 if i % 2 else 0.14), c(LUCI, 2), max(1, 0.03 * m))
    return f


def ufficio(t, r):
    """L'ufficio prefabbricato: lamiera a coste con la fascia, finestrone con le veneziane, tenda a strisce, tre gradini."""
    x0, x1, b, su = 14, 250, 268, 138
    for x in range(x0 + 6, x1, 44):          # i blocchi su cui poggia
        t.r(x, b - 1, 26, 10, NERO), t.r(x, b - 1, 25, 9, c(NEUTRO, 5)), t.r(x + 23, b - 1, 2, 9, c(NEUTRO, 8)), t.r(x + 8, b + 2, 4, 4, NERO), t.r(x + 15, b + 2, 4, 4, NERO)
    t.r(x0, b - 6, x1 - x0, 5, NERO), t.r(x0 - 2, su - 2, x1 - x0 + 4, b - su - 2, NERO)
    for i in range(x1 - x0):          # la lamiera a coste
        k = i % 6
        t.r(x0 + i, su, 1, b - su - 6, c(CROMO, (6, 8, 9, 9, 8, 7)[k]))
    t.r(x0, su + 74, x1 - x0, 20, c(CIPRESSO, 6)), t.r(x0, su + 74, x1 - x0, 1, c(CIPRESSO, 11)), t.r(x0, su + 93, x1 - x0, 1, c(CIPRESSO, 3))
    for i in range(0, x1 - x0, 6):
        t.r(x0 + i, su + 75, 1, 18, c(CIPRESSO, 4))
    t.r(x1 - 4, su, 4, b - su - 6, c(NUVOLE, 12)), t.r(x1 - 5, su, 1, b - su - 6, c(CROMO, 4)), t.r(x0, b - 9, x1 - x0, 3, c(CROMO, 5))
    for i in range(24):
        x, y = x0 + 4 + r.integers(0, x1 - x0 - 12), b - 14 - r.integers(0, 8)
        t.r(x, y, 1, r.integers(3, 9), c(TERRA, 5 + r.integers(0, 3)))
    # il tetto piatto, con il condizionatore e il bordo di lampadine
    t.r(x0 - 8, su - 12, x1 - x0 + 16, 13, NERO), t.r(x0 - 7, su - 11, x1 - x0 + 14, 10, c(LUCI, 2)), t.r(x0 - 7, su - 11, x1 - x0 + 14, 2, c(LUCI, 5)), t.r(x0 - 7, su - 2, x1 - x0 + 14, 1, c(LUCI, 0)), t.r(x1 + 5, su - 11, 2, 10, c(TERRA, 13))
    t.r(34, su - 34, 44, 23, NERO), t.r(35, su - 33, 42, 21, c(NEUTRO, 8)), t.r(35, su - 33, 42, 2, c(NEUTRO, 12)), t.r(75, su - 33, 2, 21, c(NUVOLE, 13))
    for i in range(6):
        t.r(39, su - 28 + i * 2.6, 22, 1, c(NEUTRO, 4))
    t.o(69, su - 21, 5, NERO), t.o(69, su - 21, 4, c(NEUTRO, 5)), t.l(66, su - 24, 72, su - 18, c(NEUTRO, 9)), t.l(66, su - 18, 72, su - 24, c(NEUTRO, 9))
    t.r(100, su - 26, 3, 15, c(CROMO, 6)), t.r(97, su - 29, 9, 4, c(CROMO, 8)), t.r(97, su - 29, 9, 1, c(NUVOLE, 13))
    # il finestrone: dentro la scrivania, lo schedario, il ventilatore, un uomo col cappello in ombra
    X, Y, W, H = 36, su + 20, 122, 52
    t.r(X - 4, Y - 4, W + 8, H + 8, NERO), t.r(X - 3, Y - 3, W + 6, H + 6, c(CROMO, 10)), t.r(X - 3, Y - 3, W + 6, 1, c(CROMO, 13)), t.r(X, Y, W, H, c(PAGLIA, 11)), t.r(X, Y + H * 0.62, W, H * 0.38, c(PAGLIA, 9)), t.r(X, Y, W, 9, c(PAGLIA, 13))
    t.r(X + 6, Y + 18, 18, 34, c(CIPRESSO, 5)), t.r(X + 22, Y + 18, 2, 34, c(CIPRESSO, 8))
    for i in range(3):
        t.r(X + 8, Y + 21 + i * 11, 13, 8, c(CIPRESSO, 7)), t.r(X + 12, Y + 24 + i * 11, 5, 2, c(CROMO, 12))
    t.r(X + 9, Y + 12, 11, 6, c(TERRA, 6)), t.r(X + 34, Y + 12, 20, 15, c(NEUTRO, 14)), t.r(X + 34, Y + 12, 20, 5, c(LUCI, 3))          # il calendario
    for i in range(3):
        t.r(X + 36, Y + 19 + i * 3, 16, 1, c(NEUTRO, 8))
    t.r(X + 48, Y + 38, 66, 4, c(TERRA, 3)), t.r(X + 48, Y + 38, 66, 1, c(TERRA, 9)), t.r(X + 52, Y + 42, 20, 10, c(TERRA, 4)), t.r(X + 96, Y + 42, 14, 10, c(TERRA, 4))
    t.o(X + 84, Y + 22, 5, c(TERRA, 1), 6), t.r(X + 76, Y + 16, 17, 2, c(TERRA, 1)), t.r(X + 79, Y + 10, 11, 7, c(TERRA, 1)), t.r(X + 79, Y + 14, 11, 1, c(LUCI, 3)), t.p(c(TERRA, 1), (X + 70, Y + 38), (X + 74, Y + 29), (X + 94, Y + 29), (X + 98, Y + 38)), t.p(c(NEUTRO, 12), (X + 81, Y + 29), (X + 87, Y + 29), (X + 84, Y + 37)), t.l(X + 84, Y + 30, X + 84, Y + 37, c(LUCI, 3), 2)
    t.r(X + 56, Y + 32, 9, 6, NERO), t.r(X + 54, Y + 30, 13, 3, NERO), t.r(X + 100, Y + 26, 2, 12, c(CROMO, 6)), t.p(c(CIPRESSO, 7), (X + 94, Y + 27), (X + 98, Y + 22), (X + 104, Y + 22), (X + 108, Y + 27)), t.r(X + 96, Y + 27, 10, 1, c(LUCI, 15))
    for i in range(6):          # la veneziana, tirata su a metà e storta
        t.l(X, Y + 1 + i * 2, X + W - 1, Y + 1 + i * 2.4, c(NEUTRO, 12 if i % 2 else 9))
    for i in range(1, 3):
        t.r(X + i * W / 3 - 1, Y, 3, H, c(CROMO, 10)), t.r(X + i * W / 3 + 1, Y, 1, H, c(CROMO, 5))
    t.l(X + 5, Y + 46, X + 26, Y + 16, c(NUVOLE, 14)), t.l(X + 9, Y + 48, X + 32, Y + 16, c(NUVOLE, 13))
    t.r(X + 44, Y + 43, 36, 9, NERO), t.r(X + 45, Y + 44, 34, 7, c(LUCI, 2)), t.testo("OPEN", X + 62, Y + 44, c(NEUTRO, 15), 0, True)
    for i in range(16):          # la tenda a strisce
        a = X - 8 + i * 8.7
        col = c(NEUTRO, 12) if i % 2 else c(LUCI, 3)
        t.p(col, (a + 6, su + 4), (a + 14, su + 4), (a + 8.7, su + 17), (a, su + 17)), t.o(a + 4.3, su + 17, 4.2, col, 3), t.r(a, su + 16, 8.7, 1, c(NEUTRO, 8) if i % 2 else c(LUCI, 1))
    t.r(X - 2, su + 3, W + 14, 2, NERO), t.buio(np.where(t.riq(X - 3, su + 21, W + 6, 5), 0.4, 0))
    # la porta con i gradini di legno
    D = 184
    t.r(D - 3, su + 14, 44, b - su - 20, NERO), t.r(D - 2, su + 15, 42, b - su - 21, c(CROMO, 10)), t.r(D + 2, su + 19, 34, b - su - 25, NERO), t.r(D + 3, su + 20, 32, b - su - 26, c(CIPRESSO, 7)), t.r(D + 33, su + 20, 2, b - su - 26, c(CIPRESSO, 11))
    t.r(D + 7, su + 26, 24, 34, NERO), t.r(D + 8, su + 27, 22, 32, c(PAGLIA, 12)), t.r(D + 8, su + 45, 22, 14, c(PAGLIA, 10)), t.l(D + 10, su + 56, D + 26, su + 30, c(NEUTRO, 15), 2), t.r(D + 28, su + 72, 4, 6, c(PAGLIA, 12)), t.r(D + 8, su + 98, 22, 16, c(CIPRESSO, 5)), t.r(D + 8, su + 98, 22, 1, c(CIPRESSO, 3))
    t.r(D - 4, su + 1, 46, 11, NERO), t.r(D - 3, su + 2, 44, 9, c(NEUTRO, 13)), t.testo("OFFICE", D + 19, su + 3, c(LUCI, 2), 0, True)
    for i in range(3):
        t.r(D - 6 - i * 3, b - 6 + i * 6, 48 + i * 6, 6, NERO), t.r(D - 5 - i * 3, b - 6 + i * 6, 46 + i * 6, 2, c(PAGLIA, 8)), t.r(D - 5 - i * 3, b - 4 + i * 6, 46 + i * 6, 3, c(TERRA, 4))
    t.l(D + 45, su + 84, D + 56, su + 98, NERO, 5), t.r(D + 43, su + 84, 5, b - su - 88, NERO), t.r(D + 44, su + 84, 3, b - su - 88, c(TERRA, 4)), t.r(D + 54, su + 97, 6, b - su - 85, NERO), t.r(D + 55, su + 98, 4, b - su - 87, c(TERRA, 5)), t.r(D + 58, su + 98, 1, b - su - 87, c(TERRA, 11)), t.l(D + 45, su + 84, D + 57, su + 98, c(TERRA, 6), 3), t.l(D + 45, su + 83, D + 58, su + 97, c(TERRA, 12))
    # il listino sul muro e la cassetta dell'elettricità
    t.r(163, su + 40, 14, 18, NERO), t.r(164, su + 41, 12, 16, c(NEUTRO, 13)), t.r(164, su + 41, 12, 4, c(LUCI, 3))
    for i in range(4):
        t.r(166, su + 47 + i * 2.4, 8 - i % 2 * 2, 1, c(NEUTRO, 6))
    return su


def insegna_stella(t):
    """L'insegna del lotto: due pali, il pannello a freccia bordato di lampadine, la stella in cima."""
    for x in (330, 486):
        t.r(x, 60, 9, 198, NERO), t.r(x + 1, 60, 7, 198, c(CIPRESSO, 5)), t.r(x + 6, 60, 2, 198, c(TERRA, 11)), t.r(x + 2, 60, 1, 198, c(CIPRESSO, 8)), t.r(x - 4, 252, 17, 7, NERO), t.r(x - 3, 253, 15, 5, c(NEUTRO, 8)), t.r(x - 3, 253, 15, 1, c(NEUTRO, 12))
    # il pannello con la freccia che scende verso le auto
    t.p(NERO, (296, 36), (520, 28), (536, 44), (536, 112), (520, 118), (296, 118), (284, 106), (284, 48)), t.p(c(LUCI, 2), (298, 38), (519, 30), (534, 45), (534, 111), (519, 116), (298, 116), (286, 105), (286, 49))
    t.p(NERO, (300, 44), (518, 37), (528, 48), (528, 107), (516, 111), (301, 111), (292, 103), (292, 51)), t.p(c(CIELO, 1), (301, 45), (517, 38), (527, 48), (527, 106), (515, 110), (302, 110), (293, 102), (293, 52))
    t.l(298, 38, 519, 30, c(LUCI, 5), 2), t.l(534, 46, 534, 111, c(TERRA, 13), 2)
    t.neon("LUCKY STAR", 336, 47, c(NEUTRO, 15), c(SISTEMA, 12), (60, 210, 200), 1, 0.2, 0.55)
    t.r(300, 67, 222, 38, c(NEUTRO, 13)), t.r(300, 67, 222, 1, c(NEUTRO, 15)), t.r(300, 104, 222, 1, c(NEUTRO, 8))
    t.testo("USED CARS", 411, 72, c(LUCI, 2), 2, True, 0, c(NUVOLE, 12))
    # la stella: cinque punte sfaccettate, con le lampadine sul bordo
    X, Y, R = 306, 40, 38
    p = [(X + (R if i % 2 == 0 else R * 0.44) * sin(i * pi / 5 - 0.16), Y - (R if i % 2 == 0 else R * 0.44) * cos(i * pi / 5 - 0.16)) for i in range(10)]
    g = [(X + (u - X) * 1.10, Y + (v - Y) * 1.10) for u, v in p]
    t.p(NERO, *g), t.p(c(PAGLIA, 10), *p)
    for i in range(10):
        a, b = p[i], p[(i + 1) % 10]
        nx = (a[0] + b[0]) / 2 - X
        t.p(c(PAGLIA, 13 if nx > 0 and i % 2 else 12 if nx > 0 else 7 if i % 2 else 9), (X, Y), a, b)
    # la freccia di lampadine che gira attorno e punta alle auto
    t.p(NERO, (536, 60), (566, 60), (566, 122), (580, 122), (555, 150), (530, 122), (546, 122), (546, 82), (536, 82)), t.p(c(PAGLIA, 9), (536, 62), (564, 62), (564, 124), (575, 124), (555, 147), (535, 124), (548, 124), (548, 80), (536, 80)), t.l(564, 62, 564, 124, c(PAGLIA, 13), 2)
    l = [(536 + i * 7, 71) for i in range(4)] + [(556, 78 + i * 8) for i in range(7)] + [(556, 136), (546, 130), (565, 130)]
    bordo_ = [(300 + i * 11.2, 41 - i * 0.40) for i in range(3, 20)] + [(300 + i * 11.2, 113) for i in range(20)] + [(531, 52 + i * 9) for i in range(7)] + [(289, 80 + i * 8) for i in range(3)]
    punte = [(X + (u - X) * 0.86, Y + (v - Y) * 0.86) for u, v in p[::2]]
    return l + bordo_ + punte


def lotto():
    t = Scena(fondo=c(ASFALTO, 4))
    r = np.random.default_rng(23)
    sole = 704
    tramonto(t, sole)
    citta(t, r, -10, 660), citta(t, r, 760, 950, alta=26)
    # la strada dietro: marciapiede, palme, lampioni, un muretto
    for x, m, seme, alta, st in ((676, 19, 23, 11.0, -0.7), (770, 12, 57, 11.0, 0.5), (871, 16, 63, 11.0, -0.5), (268, 17, 11, 11.0, 0.5)):
        t.cosa(palma(m, seme, alta, st), x, 240)
    t.r(0, 214, LARGA, 30, c(ASFALTO, 3)), t.r(0, 214, LARGA, 1, c(NUVOLE, 5)), t.r(0, 232, LARGA, 4, c(NEUTRO, 7)), t.r(0, 232, LARGA, 1, c(NUVOLE, 12))
    for x in range(0, LARGA, 26):
        t.r(x, 223, 12, 1, c(PAGLIA, 9))
    # l'asfalto del lotto
    suolo = yy >= 236
    n = trama(MX, MZ, 1.7, 5) * 0.45 + trama(MX, MZ, 0.32, 6) * 0.30 + trama(MX, MZ, 0.05, 7) * 0.25
    t.stendi(suolo, ASFALTO, 7.0 + 4.2 * (n - 0.5) - np.abs(xx - 560) / 420, 1, 0.12)
    for k in range(-5, 8):          # le strisce dei posti, consumate
        a, b = a_terra(k * 2.75 + 1.35, 21), a_terra(k * 2.75 + 1.35, 12.2)
        m = t.masc((a[0] - 2, a[1]), (a[0] + 2, a[1]), (b[0] + 4, b[1]), (b[0] - 4, b[1])) & (trama(MX, MZ, 0.12, 9) > 0.34)
        t.tinta(m, c(NEUTRO, 11)), t.tinta(m & (trama(MX, MZ, 0.3, 19) > 0.6), c(NEUTRO, 9))
    q = a_terra(0, 12.2)[1]
    t.tinta(t.riq(0, q, LARGA, 3) & (trama(MX, MZ, 0.14, 29) > 0.30), c(NEUTRO, 11))
    for x, y, k in ((190, 300, 16), (520, 338, 20), (610, 296, 10), (820, 330, 16), (90, 330, 14), (340, 352, 15)):
        crepa(t, r, x, y, k, c(ASFALTO, 1), c(ASFALTO, 10))
    for x, y, w, h in ((400, 304, 22, 3), (426, 330, 30, 5), (560, 318, 20, 3), (720, 300, 18, 3), (640, 350, 34, 4)):
        t.o(x, y, w, c(ASFALTO, 3), h), t.o(x + 4, y, w * 0.55, c(ASFALTO, 1), h * 0.6), t.r(x + 2, y - 1, w * 0.4, 1, c(NUVOLE, 5)), t.r(x - 3, y + 1, w * 0.3, 1, c(CIPRESSO, 8))
    for (xa, za, xb, zb) in ((-4.6, 13.4, 5.0, 11.6), (1.0, 12.0, 6.6, 7.4), (-6.0, 9.6, -0.5, 7.0)):          # il catrame colato nelle crepe
        prec = None
        for i in range(60):
            q = i / 59
            p_ = a_terra(xa + (xb - xa) * q + 0.10 * sin(q * 23), za + (zb - za) * q + 0.35 * sin(q * 17 + xa) + 0.2 * sin(q * 41))
            if prec:
                t.l(*prec, *p_, c(ASFALTO, 1), 2 if p_[1] < 320 else 3), t.l(prec[0], prec[1] - 1, p_[0], p_[1] - 1, c(ASFALTO, 8))
            prec = p_
    a = [a_terra(*q) for q in ((1.2, 11.4), (3.4, 11.4), (3.4, 9.7), (1.2, 9.7))]          # una toppa più scura
    t.stendi(t.masc(*a), ASFALTO, 5.0 + 3 * (n - 0.5), 1, 0.12), t.l(*a[0], *a[1], c(ASFALTO, 9)), t.l(*a[2], *a[3], c(ASFALTO, 2)), t.l(*a[1], *a[2], c(ASFALTO, 2)), t.l(*a[3], *a[0], c(ASFALTO, 9))
    for k in range(2):          # due strisciate di gomma
        a, b = a_terra(-3.6 + k * 1.45, 11.8), a_terra(-1.2 + k * 1.45, 7.0)
        t.tinta(t.masc((a[0] - 3, a[1]), (a[0] + 4, a[1]), (b[0] + 9, b[1]), (b[0] - 7, b[1])) & (trama(MX * 3, MZ, 0.2, 40 + k) > 0.42), c(ASFALTO, 3))
    # la fila delle auto in vendita
    fila = [(318, CIPRESSO, 7, 2, 1), (431, PAGLIA, 7, 5, 0), (548, NUVOLE, 8, 9, 2), (668, MARE, 6, 12, 1), (788, TERRA, 6, 17, 3), (908, VERDE, 7, 21, 2)]
    for x, *_ in fila:
        t.getta(x, 262, [(-0.95, 0), (-0.95, 0.9), (-0.6, 1.4), (0.6, 1.4), (0.95, 0.9), (0.95, 0)], 0.75, 0.75), t.appoggia(x, 261, 42, 3)
    t.getta(132, 276, [(-2.2, 0), (-2.2, 2.6), (2.2, 2.6), (2.2, 0)], 0.9, 0.72)
    for x in (334, 490):
        t.getta(x, 258, [(-0.09, 0), (-0.09, 3.0), (0.09, 3.0), (0.09, 0)], 1.0, 1.3)
    t.getta(600, 262, [(-0.06, 0), (-0.06, 5), (0.06, 5), (0.06, 0)], 0.75, 1.3)
    t.stendi_ombre(0.4, suolo)
    for x in (600,):          # il palo con i riflettori
        t.r(x - 3, 74, 7, 186, NERO), t.r(x - 2, 74, 5, 186, c(ASFALTO, 5)), t.r(x + 1, 74, 2, 186, c(TERRA, 10)), t.r(x - 6, 255, 13, 7, NERO), t.r(x - 5, 256, 11, 5, c(PAGLIA, 9)), t.r(x - 20, 76, 41, 4, NERO), t.r(x - 19, 77, 39, 1, c(NUVOLE, 11))
        for v in (-1, 1):
            t.p(NERO, (x + v * 24, 66), (x + v * 11, 70), (x + v * 11, 82), (x + v * 24, 88)), t.p(c(ASFALTO, 7), (x + v * 22, 69), (x + v * 12, 72), (x + v * 12, 80), (x + v * 22, 85)), t.p(c(LUCI, 15), (x + v * 25, 67), (x + v * 22, 69), (x + v * 22, 85), (x + v * 25, 87))
    for x, ra, to, seme, tipo in fila:
        t.cosa(muso(44, ra, to, seme, tipo), x, 262)
    luci = insegna_stella(t)
    ufficio(t, r)
    luci += lampadine(t, 0, 92, 296, 62, 15) + lampadine(t, 536, 50, 600, 74, 5) + lampadine(t, 600, 74, 975, 46, 26)
    bandierine(t, -6, 40, 290, 22, 22, 13, 9, 3), bandierine(t, 534, 34, 600, 72, 7, 8, 7, 5), bandierine(t, 603, 72, 990, 92, 40, 7, 13, 7), bandierine(t, 340, 118, 600, 84, 26, 8, 7, 11)
    lucciole(t, luci), accendi(t, luci)
    t.alone(575, 78, 30, 0.42, (255, 214, 150), 26, 4), t.alone(626, 78, 30, 0.42, (255, 214, 150), 26, 4)
    # il sole radente e la luce delle lampadine sull'asfalto
    f = np.clip(1 - np.abs(xx - 704 - (yy - 262) * 0.3) / (150 + (yy - 262) * 1.3), 0, 1) * (yy > 266) * (0.30 * trama(MX * 0.35, MZ, 0.35, 78) + 0.06)
    t.luce(f, (255, 140, 80), 8, True)
    primo_piano_lotto(t, r)
    return t.arr()


def fioriera(t, x, y, seme):
    """La gomma dipinta di bianco con dentro l'agave: il giardinaggio dei venditori d'auto."""
    dx = (xx - x) / 40
    arco = np.sqrt(np.clip(1 - dx * dx, 0, 1))
    alto, basso = y - 21 + 9 * arco, y - 6 + 8 * arco
    fianco = (np.abs(dx) < 1) & (yy >= y - 21) & (yy <= basso)
    sopra = np.hypot(dx, (yy - y + 21) / 9) < 1
    t.tinta((np.abs(dx) < 1.04) & (yy <= basso + 1.5) & (yy >= y - 21) | (np.hypot((xx - x) / 42, (yy - y + 21) / 11) < 1), NERO)
    q = (yy - alto) / np.maximum(basso - alto, 1)
    solchi = np.floor(np.arcsin(np.clip(dx, -1, 1)) * 11) % 2 == 0
    tono = np.where(q < 0.18, 12, np.where(q < 0.55, 10, 8)) - np.where((q > 0.42) & (q < 0.95) & solchi, 3, 0) - 2 * (dx < -0.55)
    t.stendi(fianco, NEUTRO, tono, 1, 0), t.stendi(fianco & (dx > 0.72), NUVOLE, tono + 2, 1, 0)
    t.stendi(sopra, NEUTRO, 11 + 2.4 * dx, 1, 0.06), t.tinta(np.hypot((xx - x) / 28, (yy - y + 21) / 6) < 1, NERO), t.tinta(np.hypot((xx - x) / 27, (yy - y + 20) / 5) < 1, c(TERRA, 3))
    t.cosa(agave(40, seme), x, y - 18)


def cavalletto(t, x, y):
    """Il cartello a cavalletto davanti alla fila: vernice bianca, freccia, una cifra che nessuno riesce a leggere."""
    t.p(NERO, (x - 30, y - 88), (x + 34, y - 88), (x + 44, y + 1), (x - 40, y + 1)), t.p(c(TERRA, 4), (x - 28, y - 86), (x + 32, y - 86), (x + 42, y), (x - 38, y)), t.p(c(TERRA, 11), (x + 30, y - 86), (x + 32, y - 86), (x + 42, y), (x + 39, y))
    t.p(NERO, (x - 25, y - 82), (x + 28, y - 82), (x + 35, y - 12), (x - 32, y - 12)), t.p(c(NEUTRO, 12), (x - 24, y - 81), (x + 27, y - 81), (x + 34, y - 13), (x - 31, y - 13)), t.p(c(LUCI, 2), (x - 24, y - 81), (x + 27, y - 81), (x + 29, y - 66), (x - 26, y - 66))
    t.testo("TODAY", x + 2, y - 78, c(NEUTRO, 14), 0, True)
    for a, b in ((-18, 0), (-6, 5), (6, -2), (18, 3)):          # pennellate, non numeri
        X = x + a
        t.d.line([(X - 3, y - 56 + b), (X + 3, y - 58 + b), (X - 1, y - 46), (X + 4, y - 44 - b), (X - 3, y - 40)], fill=c(LUCI, 2), width=3)
    t.r(x - 24, y - 33, 52, 2, c(LUCI, 2)), t.r(x - 14, y - 26, 34, 1, NERO), t.r(x - 20, y - 22, 44, 1, NERO), t.r(x - 10, y - 18, 25, 1, NERO)
    for q in (x - 40, x + 38):
        t.r(q, y - 1, 7, 3, NERO)


def primo_piano_lotto(t, r):
    t.getta(74, 346, [(-0.4, 0), (-0.4, 0.3), (0, 0.6), (0.4, 0.3), (0.4, 0)], 1.0, 0.2), t.getta(752, 344, [(-0.35, 0), (-0.25, 0.8), (0.27, 0.8), (0.37, 0)], 1.0, 0.35)
    t.appoggia(74, 347, 46, 6), t.appoggia(752, 345, 48, 4), t.stendi_ombre(0.4)
    # i paletti con la catena, a sinistra e a destra
    for xs in ((16, 142), (828, 940)):
        for x in xs:
            t.r(x - 5, 306, 10, 40, NERO), t.r(x - 4, 306, 8, 39, c(NEUTRO, 11)), t.r(x + 2, 306, 2, 39, c(NUVOLE, 14)), t.r(x - 4, 312, 8, 7, c(LUCI, 2)), t.r(x - 4, 328, 8, 7, c(LUCI, 2)), t.r(x + 2, 312, 2, 7, c(LUCI, 4)), t.r(x + 2, 328, 2, 7, c(LUCI, 4)), t.o(x, 305, 5, NERO), t.o(x, 305, 4, c(NEUTRO, 12)), t.o(x + 1, 304, 1.5, c(NEUTRO, 15)), t.o(x, 346, 8, NERO, 3), t.o(x, 345, 7, c(NEUTRO, 6), 2)
        for a, b in ((xs[0], xs[1]), (xs[0] - 120, xs[0]), (xs[1], xs[1] + 120)):
            if a < 100 and b > 143 or a == 142 or b == 828:
                continue
            pt = t.filo(a, 314, b, 314, 9, NERO, 3, 40)
            for i, (u, v) in enumerate(pt):
                t.r(u - 1, v, 2, 1, c(CROMO, 12 if i % 2 else 7))
    fioriera(t, 74, 347, 2)
    cavalletto(t, 752, 344)


# ------------------------------------------------------------------------------------------------------------------------- 3. il fienile

def assi(t, m, u, passo, rampa, tono, seme, vario=1.4, vene=1.0, asse_y=None):
    """Tavole in piedi: u è la coordinata di traverso, in pixel o in metri; ogni tavola ha il suo tono, la fessura, le vene e i chiodi."""
    r = np.random.default_rng(seme)
    i = np.floor(u / passo).astype(int)
    f = u / passo - i
    caso = r.random(512)[i % 512]
    n = rumore(t.w, t.h, 3, seme)[:, xx[0]] * 0.5 + rumore(t.w, t.h, 26, seme + 1) * 0.5
    vena = trama(u / passo * 3.1, yy / 16.0, 1.0, seme + 2)
    v = tono + vario * 2 * (caso - 0.5) + vene * 2.2 * (vena - 0.5) + 1.6 * (n - 0.5)
    v = np.where(f < 0.13, v - 2.6, np.where(f > 0.86, v + 0.8, v))
    t.stendi(m, rampa, v, 1, 0.08)


def balla(t, x, y, w, h, seme, prof=0.0, testa=0.0):
    """Una balla di paglia: fili corti stesi per il lungo, due giri di spago, la faccia di sopra e quella di destra al sole. (x, y) in basso a sinistra."""
    r = np.random.default_rng(seme)
    lato = testa * w
    t.p(NERO, (x - 1, y + 1), (x - 1, y - h - 1), (x + prof * 14, y - h - prof * 12 - 1), (x + w + lato + 1, y - h - prof * 12 - 1), (x + w + lato + 1, y - prof * 10), (x + w, y + 1))
    t.r(x, y - h, w, h, c(PAGLIA, 7)), t.p(c(PAGLIA, 11), (x, y - h), (x + prof * 14, y - h - prof * 12), (x + w + lato, y - h - prof * 12), (x + w - 1, y - h))
    if lato:
        t.p(c(PAGLIA, 10), (x + w, y - 1), (x + w, y - h), (x + w + lato, y - h - prof * 12), (x + w + lato, y - prof * 10 - 1))
    n = int(w * h * 0.20)
    for _ in range(n):
        a, b = x + r.random() * w, y - 1 - r.random() * (h - 1)
        q = (y - b) / h
        l = 2 + r.random() * w * 0.09
        t.d.line([(max(x, a - l / 2), b), (min(x + w - 1, a + l / 2), b + r.integers(-1, 2) * (q < 0.95) * (q > 0.05))], fill=c(PAGLIA, 4.0 + 5.4 * r.random() + 1.8 * q))
    for _ in range(int(w * prof * 1.6)):
        q = r.random()
        a, b = x + 2 + q * prof * 14 + r.random() * (w - 8), y - h - q * prof * 12
        t.d.line([(a, b), (a + 3 + r.random() * 6, b)], fill=c(PAGLIA, 9 + 5 * r.random()))
    if lato:
        for _ in range(int(lato * h * 0.35)):
            q = r.random()
            a, b = x + w + q * lato, y - 2 - q * prof * 10 - r.random() * (h - 3)
            t.d.point([(a, b), (a + 1, b)], fill=c(PAGLIA, 7 + 6 * r.random()))
    for q in (0.28, 0.72):
        X = x + w * q
        t.l(X, y - 1, X, y - h, c(TERRA, 3)), t.l(X + 1, y - 1, X + 1, y - h, c(PAGLIA, 13)), t.l(X, y - h, X + prof * 14 + lato * q, y - h - prof * 12, c(TERRA, 5))
    t.r(x, y - 2, w, 2, c(PAGLIA, 4)), t.l(x, y - h, x + w - 1, y - h, c(PAGLIA, 13))
    for _ in range(int(w * 0.22)):          # i fili che scappano fuori
        a = x + r.random() * (w + lato)
        t.l(a, y + r.integers(-1, 2), a + r.integers(-7, 8), y + r.integers(0, 4), c(PAGLIA, 7 + 5 * r.random()))
        t.l(a, y - h - prof * 12 * r.random(), a + r.integers(-4, 5), y - h - prof * 12 - 1 - 3 * r.random(), c(PAGLIA, 9 + 5 * r.random()))


def mulino(t, x, y):
    """Il mulino a vento della pompa: traliccio, raggiera di pale, banderuola."""
    s = scala(y)
    su, cima = 8.4 * s, y - 8.4 * s
    larg = lambda q: 27 * (1 - q) + 4 * q
    sc, lu = c(ASFALTO, 2), c(TERRA, 10)
    for a in (-1, 1):
        t.l(x + a * larg(0), y, x + a * larg(1), cima, sc, 2), t.l(x + a * larg(0) * 0.45, y - 3, x + a * larg(1) * 0.4, cima, sc)
    t.l(x + larg(0) + 1, y, x + larg(1) + 1, cima, lu)
    livelli = [0, 0.17, 0.33, 0.48, 0.62, 0.75, 0.87, 1]
    for a, b in zip(livelli, livelli[1:]):
        ya, yb = y - su * a, y - su * b
        t.l(x - larg(a), ya, x + larg(a), ya, sc), t.l(x - larg(a), ya, x + larg(b), yb, sc), t.l(x + larg(a), ya, x - larg(b), yb, sc)
    t.r(x - 9, cima + 12, 19, 2, sc), t.r(x - 9, cima + 11, 19, 1, lu)          # il ballatoio
    for i in range(14):
        t.r(x - larg(0.4) * 0.2 - 1, y - 6 - i * 13, 4, 1, c(ASFALTO, 6))
    # la coda e la raggiera, un po' di sbieco
    X, Y = x, cima - 8
    t.l(X, Y, X - 44, Y - 4, sc, 2), t.p(NERO, (X - 40, Y - 13), (X - 62, Y - 17), (X - 58, Y - 4), (X - 62, Y + 8), (X - 40, Y + 5)), t.p(c(NEUTRO, 9), (X - 41, Y - 11), (X - 60, Y - 15), (X - 56, Y - 4), (X - 60, Y + 6), (X - 41, Y + 3)), t.p(c(LUCI, 2), (X - 41, Y - 6), (X - 57, Y - 8), (X - 56, Y - 2), (X - 41, Y - 1))
    R = 35
    for i in range(18):
        a = i * 2 * pi / 18 + 0.1
        co, si = cos(a) * 0.86, sin(a)
        n = (-sin(a) * 0.86, cos(a))
        luce = co * 0.7 - si * 0.5
        t.p(c(CROMO, 8 + 4 * luce) if luce < 0.55 else c(NUVOLE, 13), (X + co * R * 0.36 + n[0] * 1.6, Y + si * R * 0.36 + n[1] * 1.6), (X + co * R + n[0] * 5, Y + si * R + n[1] * 5), (X + co * R - n[0] * 3, Y + si * R - n[1] * 3), (X + co * R * 0.36 - n[0], Y + si * R * 0.36 - n[1]))
        t.l(X, Y, X + co * R, Y + si * R, sc)
    t.anello(X, Y, R * 0.86 * 0.66, sc, R * 0.66), t.anello(X, Y, R * 0.86 * 0.94, sc, R * 0.94), t.o(X, Y, 4, NERO), t.o(X + 1, Y - 1, 2, c(CROMO, 11))


def cisterna(t, x, y):
    """La botte dell'acqua sui trampoli, con i cerchi di ferro."""
    for a in (-22, -8, 8, 22):
        t.r(x + a - 2, y - 44, 4, 44, NERO), t.r(x + a - 1, y - 44, 2, 44, c(TERRA, 3)), t.r(x + a + 1, y - 44, 1, 44, c(TERRA, 9))
    t.l(x - 22, y - 6, x + 8, y - 40, c(TERRA, 2), 2), t.l(x + 22, y - 6, x - 8, y - 40, c(TERRA, 3), 2)
    t.r(x - 30, y - 48, 61, 5, NERO), t.r(x - 29, y - 47, 59, 3, c(TERRA, 6)), t.r(x - 29, y - 47, 59, 1, c(TERRA, 11))
    t.r(x - 27, y - 96, 55, 49, NERO)
    for i in range(53):
        q = i / 52
        k = i % 5
        t.r(x - 26 + i, y - 95, 1, 47, c(TERRA, (2 if q < 0.16 else 3 if q < 0.5 else 5 if q < 0.8 else 9) - (1.4 if k == 0 else 0)))
    for yb in (y - 88, y - 73, y - 56):
        t.r(x - 27, yb, 55, 2, c(ASFALTO, 2)), t.r(x + 8, yb, 19, 1, c(CROMO, 10))
    t.p(NERO, (x - 32, y - 95), (x, y - 114), (x + 32, y - 95)), t.p(c(TERRA, 3), (x - 30, y - 96), (x, y - 112), (x + 2, y - 96)), t.p(c(TERRA, 7), (x, y - 112), (x + 30, y - 96), (x + 2, y - 96)), t.l(x, y - 112, x + 30, y - 96, c(PAGLIA, 12))
    t.r(x + 30, y - 52, 12, 3, c(ASFALTO, 3)), t.r(x + 40, y - 52, 3, 12, c(ASFALTO, 3)), t.r(x + 42, y - 52, 1, 12, c(CROMO, 10))


def quercia(m, seme):
    f = Foglio(8.4, 7.0, m)
    for (a, b), (p, q), s in (((0, 0), (0.15, 1.9), 0.30), ((0.15, 1.7), (-1.5, 3.4), 0.18), ((0.15, 1.8), (1.5, 3.5), 0.18), ((0.1, 1.8), (0.2, 4.0), 0.16)):
        f.linea(a, b, p, q, c(TERRA, 1), max(2, 2 * s * m)), f.linea(a + s * 0.6, b, p + s * 0.5, q, c(TERRA, 5), max(1, 0.5 * s * m))
    for i, (x, y, rx, ry) in enumerate(((-2.3, 3.6, 1.5, 0.9), (2.2, 3.7, 1.6, 0.95), (0, 4.4, 2.2, 1.2), (-1.0, 5.3, 1.6, 0.9), (1.2, 5.3, 1.6, 0.9))):
        chioma(f, x, y, rx, ry, seme + i * 7, CIPRESSO, 2.6, 5.4)
    f.metti(bordo(f.arr(), c(CIPRESSO, 0)))
    return fogliame(f, seme, CIPRESSO, 0.12)


def capannone(t, r):
    """Il fienile: tetto a doppia falda, tavole rosse stinte, il portone scorrevole aperto a metà e, dentro, qualcosa sotto un telo."""
    b, sx, dx, gronda, gin, gy, cx, cima = 262, 70, 352, 134, 44, 66, 211, 22
    Xd, s, Z0 = (dx - 480) / 41.7, 41.7, 800 / 41.7
    P = lambda X, h, Z: (480 + X * 800 / Z, ORIZZONTE + (OCCHIO - h) * 800 / Z)
    alt = lambda y: (b - y) / s
    # la fiancata destra, in fuga: prende il sole
    Z1 = Z0 + 10
    fianco = t.masc((dx, b), (dx, gronda), P(Xd, alt(gronda), Z1), P(Xd, 0, Z1))
    with np.errstate(divide="ignore", invalid="ignore"):
        Zp = np.where(xx < 479, Xd * 800 / np.minimum(xx - 480, -1), 0)
    assi(t, fianco, Zp, 0.42, TERRA, 8.6, 61, 1.4, 1.2)
    a, d = P(Xd, 0.35, Z0), P(Xd, 0.35, Z1)
    t.p(c(NEUTRO, 9), (dx, b), a, d, P(Xd, 0, Z1)), t.l(*a, *d, c(NUVOLE, 14))
    for z in (2.6, 6.2):          # due finestrelle
        q = [P(Xd, h, Z0 + z + w) for h, w in ((1.3, 0), (2.3, 0), (2.3, 1.2), (1.3, 1.2))]
        t.p(c(NUVOLE, 13), *[(u + (1 if i > 1 else -1), v + (1 if i in (0, 3) else -1)) for i, (u, v) in enumerate(q)]), t.p(NERO, *q), t.l((q[0][0] + q[3][0]) / 2, q[0][1], (q[0][0] + q[3][0]) / 2, q[1][1], c(NUVOLE, 11))
    # la falda bassa di destra: scandole piene di sole
    kx, kh = dx - gin, alt(gy)
    e0, k0, e1, k1 = (dx + 5, gronda + 8), (kx, gy - 3), P(Xd + 0.12, alt(gronda) - 0.18, Z1 + 0.4), P((kx - 480) / s, kh, Z1 + 0.4)
    falda = t.masc(e0, k0, k1, e1)
    n = rumore(LARGA, ALTA, 5, 62)
    corsi = (yy + (xx - dx) * 0.55 * -1) % 6
    t.stendi(falda, TERRA, np.where(corsi < 1, 6.0, 9.2) + 3.4 * (n - 0.5) + np.where((xx * 3 + yy) % 11 == 0, -1.6, 0), 1, 0.08)
    t.l(*k0, *k1, c(PAGLIA, 13)), t.l(*e0, *e1, NERO, 2), t.l(e0[0], e0[1] - 2, e1[0], e1[1] - 2, c(PAGLIA, 11))
    # la facciata in ombra
    fronte = t.masc((sx, b), (sx, gronda), (sx + gin, gy), (cx, cima), (dx - gin, gy), (dx, gronda), (dx, b))
    assi(t, fronte, xx - sx, 9, TERRA, 4.1, 63, 1.0, 1.3)
    t.buio(np.where(fronte & (rumore(LARGA, ALTA, 30, 64) + (yy - 200) / 150 > 1.02), 0.2, 0))
    for y in (132, 160):          # i chiodi, in fila sulle traverse
        for x in range(sx + 4, dx, 9):
            if fronte[y, x]:
                t.r(x, y, 1, 1, c(TERRA, 1)), t.r(x, y + 1, 1, 2, c(TERRA, 2))
    # le tavole bianche: angoli, traversa, timpano
    for x, w, k in ((sx, 7, 8), (dx - 7, 7, 10)):
        t.r(x, gronda, w, b - gronda, c(NEUTRO, k)), t.r(x if k > 9 else x + w - 1, gronda, 1, b - gronda, c(NEUTRO, 4))
    t.r(dx - 2, gronda, 2, b - gronda, c(PAGLIA, 13)), t.r(sx, gronda - 3, dx - sx, 7, c(NEUTRO, 9)), t.r(sx, gronda - 3, dx - sx, 1, c(NEUTRO, 11)), t.r(sx, gronda + 4, dx - sx, 2, c(TERRA, 1))
    # la porta del fieno, col paranco
    t.r(184, 74, 54, 48, NERO), t.r(185, 75, 52, 46, c(NEUTRO, 9)), t.r(189, 79, 44, 42, c(TERRA, 0))
    for i in range(260):
        x, y = 189 + r.random() * 44, 121 - r.random() ** 1.5 * 26
        t.l(x, y, x + r.integers(-5, 6), y + r.integers(-1, 3), c(PAGLIA, 5 + 6 * r.random() * (1 - (121 - y) / 40)))
    for i in range(26):
        x = 192 + r.random() * 40
        t.l(x, 119, x + r.integers(-3, 4), 126 + 7 * r.random(), c(PAGLIA, 7 + 5 * r.random()))
    for v in (-1, 1):          # le ante aperte ai lati
        x = 160 if v < 0 else 238
        assi(t, t.riq(x, 78, 25, 44), xx - x, 8, TERRA, 5.2 if v > 0 else 4.4, 65 + v, 0.8), t.cornice(x, 78, 25, 44, NERO), t.cornice(x + 1, 79, 23, 42, c(NEUTRO, 9)), t.l(x + 2, 80 if v > 0 else 120, x + 22, 120 if v > 0 else 80, c(NEUTRO, 9), 2)
    t.p(NERO, (203, 52), (219, 52), (217, 60), (205, 60)), t.r(205, 50, 12, 7, c(TERRA, 6)), t.r(215, 50, 2, 7, c(TERRA, 11)), t.r(210, 57, 1, 8, NERO), t.o(210.5, 67, 4, NERO), t.o(210.5, 67, 3, c(CROMO, 7)), t.o(210.5, 67, 1, NERO), t.l(207, 68, 207, 112, c(PAGLIA, 9)), t.l(214, 68, 214, 134, c(PAGLIA, 9)), t.d.line([(214, 134), (214, 139), (217, 141), (219, 138)], fill=c(CROMO, 9), width=2)
    # il portone: il vano buio, il telo, le lame di luce fra le tavole
    x0, x1, y0 = 150, 274, 164
    t.r(x0 - 4, y0 - 4, x1 - x0 + 8, b - y0 + 4, NERO), t.r(x0, y0, x1 - x0, b - y0, c(TERRA, 0))
    for i in range(14):          # la parete di fondo con il sole che passa
        t.r(x0 + 12 + i * 8, y0 + 12, 7, 58, c(TERRA, 1 + (i * 5) % 2))
        if i % 3 == 1 or i == 8:
            t.r(x0 + 19 + i * 8, y0 + 14 + (i * 7) % 9, 1, 40 + (i * 11) % 14, c(PAGLIA, 12))
    t.r(x0, y0 + 26, x1 - x0, 5, c(TERRA, 0)), t.r(x0, y0 + 26, x1 - x0, 1, c(TERRA, 4))          # la trave del soppalco
    for i in range(200):
        x, y = x0 + 2 + r.random() * 118, y0 + 26 - r.random() ** 1.6 * (13 + 6 * sin(i))
        t.l(x, y, x + r.integers(-4, 5), y + 1, c(PAGLIA, 3 + 5 * r.random()))
    t.l(x0 + 104, y0 + 28, x0 + 112, b - 8, c(TERRA, 5), 2), t.l(x0 + 114, y0 + 28, x0 + 121, b - 8, c(TERRA, 6), 2)          # la scala a pioli
    for i in range(6):
        t.l(x0 + 105 + i * 1.2, y0 + 36 + i * 9, x0 + 115 + i * 1.2, y0 + 36 + i * 9, c(TERRA, 6))
    t.r(x0 + 50, y0 + 31, 1, 6, c(CROMO, 8)), t.r(x0 + 47, y0 + 37, 7, 2, c(CROMO, 7)), t.r(x0 + 47, y0 + 39, 7, 8, c(PAGLIA, 12)), t.r(x0 + 49, y0 + 40, 3, 6, c(LUCI, 15)), t.r(x0 + 47, y0 + 47, 7, 2, c(CROMO, 6))          # la lanterna
    telo = t.masc((x0 + 8, b - 9), (x0 + 11, b - 27), (x0 + 19, b - 33), (x0 + 28, b - 35), (x0 + 36, b - 53), (x0 + 44, b - 57), (x0 + 68, b - 57), (x0 + 76, b - 53), (x0 + 84, b - 35), (x0 + 93, b - 32), (x0 + 99, b - 26), (x0 + 101, b - 9), (x0 + 96, b - 6), (x0 + 88, b - 9), (x0 + 72, b - 6), (x0 + 56, b - 9), (x0 + 38, b - 6), (x0 + 22, b - 9))
    pieghe = np.sin((xx - x0) * 0.55 + (yy - b) * 0.07) * 0.9 + 2.0 * (rumore(LARGA, ALTA, 9, 66) - 0.5)
    t.tinta(np.pad(telo, 1)[2:, 1:-1] | np.pad(telo, 1)[:-2, 1:-1] | np.pad(telo, 1)[1:-1, 2:] | np.pad(telo, 1)[1:-1, :-2], NERO)
    t.stendi(telo, NEUTRO, 5.4 + pieghe + 2.2 * np.clip((b - 30 - yy) / 26, -0.6, 1) + (xx - x0 - 55) / 40, 1, 0.1), t.l(x0 + 44, b - 57, x0 + 68, b - 57, c(PAGLIA, 11)), t.l(x0 + 30, b - 35, x0 + 82, b - 35, c(NEUTRO, 3)), t.l(x0 + 84, b - 34, x0 + 93, b - 31, c(PAGLIA, 10))
    t.o(x0 + 89, b - 21, 7, NERO), t.o(x0 + 89, b - 21, 5.6, c(CROMO, 11)), t.o(x0 + 89, b - 21, 4, c(CROMO, 7)), t.o(x0 + 90, b - 22, 1.6, c(NEUTRO, 15)), t.p(c(NEUTRO, 6), (x0 + 80, b - 30), (x0 + 97, b - 29), (x0 + 93, b - 25), (x0 + 84, b - 24))          # un faro che spunta
    for q in (x0 + 16, x0 + 82):
        t.r(q, b - 9, 13, 9, NERO), t.r(q + 9, b - 9, 2, 9, c(ASFALTO, 4))
    t.alone(x0 + 50, y0 + 44, 58, 0.34, (255, 170, 80), 40, 4)
    # binario e ante, con la croce di Sant'Andrea
    t.r(84, 158, 262, 6, NERO), t.r(85, 159, 260, 3, c(CROMO, 6)), t.r(85, 159, 260, 1, c(CROMO, 11))
    for x, w, seme in ((86, 66, 67), (274, 66, 68)):
        t.r(x - 1, 164, w + 2, b - 166, NERO), assi(t, t.riq(x, 165, w, b - 168), xx - x, 8, TERRA, 4.9, seme, 0.9, 1.3)
        for q in (x + 10, x + w - 14):
            t.r(q, 160, 4, 10, c(ASFALTO, 5)), t.o(q + 2, 161, 3, c(CROMO, 7))
        A, B, C, D = x + 2, x + w - 3, 168, b - 8
        for (p0, p1) in (((A, C), (B, D)), ((A, D), (B, C))):
            t.l(p0[0], p0[1] + 1, p1[0], p1[1] + 1, NERO, 7), t.l(*p0, *p1, c(NEUTRO, 9), 5), t.l(p0[0], p0[1] - 2, p1[0], p1[1] - 2, c(NEUTRO, 11))
        t.r(x, 165, w, 6, c(NEUTRO, 10)), t.r(x, b - 10, w, 6, c(NEUTRO, 8)), t.r(x, 165, 5, b - 169, c(NEUTRO, 9)), t.r(x + w - 5, 165, 5, b - 169, c(NEUTRO, 10)), t.r(x + w - 1, 165, 1, b - 169, c(NUVOLE, 13)), t.r(x, 171, w, 1, c(TERRA, 1)), t.r(x, b - 3, w, 2, NERO)
    t.r(x0 - 9, 212, 3, 14, c(CROMO, 8)), t.r(x1 + 7, 212, 3, 14, c(CROMO, 11))
    # le falde viste di taglio, e il gallo segnavento
    bordi = [(sx - 9, gronda + 9), (sx + gin - 3, gy - 3), (cx, cima - 5), (dx - gin + 3, gy - 3), (dx + 7, gronda + 9)]
    for i, (p0, p1) in enumerate(zip(bordi, bordi[1:])):
        t.l(p0[0], p0[1] + 5, p1[0], p1[1] + 5, NERO, 4), t.l(p0[0], p0[1] + 2, p1[0], p1[1] + 2, c(NEUTRO, 8 if i < 2 else 10), 6), t.l(p0[0], p0[1] - 2, p1[0], p1[1] - 2, c(TERRA, 3), 3), t.l(p0[0], p0[1] - 4, p1[0], p1[1] - 4, c(TERRA, 6 if i < 2 else 9) if i < 2 else c(PAGLIA, 12))
    t.buio(np.where(t.masc((sx, gronda + 22), (sx, gronda + 8), (sx + gin, gy + 6), (cx, cima + 5), (dx - gin, gy + 6), (dx, gronda + 8), (dx, gronda + 14), (dx - gin, gy + 16), (cx, cima + 17), (sx + gin, gy + 17)) & fronte, 0.4, 0))
    t.r(cx - 1, 2, 2, 16, c(ASFALTO, 1)), t.r(cx - 12, 13, 24, 1, c(ASFALTO, 1)), t.p(c(ASFALTO, 1), (cx + 12, 10), (cx + 17, 13), (cx + 12, 16)), t.p(c(ASFALTO, 1), (cx - 9, 1), (cx - 4, 5), (cx + 4, 5), (cx + 6, 0), (cx + 9, 2), (cx + 5, 9), (cx - 3, 10), (cx - 8, 6)), t.r(cx + 7, 0, 2, 2, c(LUCI, 3)), t.l(cx + 8, 3, cx + 5, 9, c(TERRA, 11))
    # la tettoia a sinistra: legna, ruota di carro, finimenti
    t.r(0, 176, sx, b - 176, c(TERRA, 1)), assi(t, t.riq(0, 176, sx, b - 176), xx, 10, TERRA, 2.0, 69, 0.8)
    for j in range(6):
        for i in range(5 - (j > 3)):
            x, y = 4 + i * 9 + (j % 2) * 4, b - 5 - j * 8
            t.o(x, y, 4.4, NERO), t.o(x, y, 3.5, c(TERRA, 6 + (i * 3 + j) % 3)), t.o(x + 0.5, y, 1.6, c(TERRA, 9)), t.o(x, y, 0.4, c(TERRA, 4))
    t.anello(54, b - 21, 20, NERO, None, 4), t.anello(54, b - 21, 19, c(TERRA, 7), None, 2), t.anello(54, b - 21, 20, c(CROMO, 7))
    for i in range(10):
        t.l(54, b - 21, 54 + 17 * cos(i * pi / 5 + 0.2), b - 21 + 17 * sin(i * pi / 5 + 0.2), c(TERRA, 6), 2)
    t.o(54, b - 21, 5, NERO), t.o(54, b - 21, 3.6, c(TERRA, 8)), t.o(55, b - 22, 1.4, c(CROMO, 11))
    t.anello(24, 192, 6, c(TERRA, 6), 9, 2), t.l(23, 178, 24, 184, c(TERRA, 5)), t.r(40, 182, 2, 24, c(PAGLIA, 7)), t.p(c(CROMO, 8), (36, 206), (46, 206), (45, 215), (41, 219), (37, 215))
    t.p(NERO, (-4, 178), (sx + 2, 152), (sx + 2, 162), (-4, 188)), t.p(c(CROMO, 6), (-4, 179), (sx + 1, 153), (sx + 1, 159), (-4, 185)), t.l(-4, 178, sx + 1, 152, c(NUVOLE, 12))
    for i in range(0, sx, 7):
        t.l(i, 177.5 - i * 0.352, i, 183.5 - i * 0.352, c(CROMO, 4))
    t.r(2, 184, 6, b - 184, NERO), t.r(3, 184, 4, b - 184, c(TERRA, 5)), t.r(6, 184, 1, b - 184, c(TERRA, 10))
    t.buio(np.where(t.riq(0, 176, sx, b - 176) & (yy < 206 - xx * 0.352), 0.4, 0))


def trattore(t, x, y):
    """Un vecchio trattore senza marca, di fianco, col muso a sinistra; (x, y) a terra sotto il mozzo di dietro."""
    ruggine = lambda m, soglia, seme: t.stendi(m & (rumore(LARGA, ALTA, 7, seme) * 0.6 + rumore(LARGA, ALTA, 2.5, seme + 1) * 0.4 > soglia), TERRA, 6 + 3 * rumore(LARGA, ALTA, 3, seme + 2), 1)
    # il lato lontano
    t.o(x - 107, y - 21, 20, NERO), t.o(x + 5, y - 43, 40, NERO)
    # telaio, motore, scatola
    t.r(x - 122, y - 44, 128, 10, NERO), t.r(x - 121, y - 43, 126, 7, c(CROMO, 4)), t.r(x - 121, y - 43, 126, 1, c(CROMO, 9))
    t.r(x - 98, y - 62, 58, 26, NERO), t.r(x - 97, y - 61, 56, 24, c(CROMO, 5))
    for i in range(4):
        t.r(x - 94 + i * 14, y - 60, 10, 13, c(CROMO, 7)), t.r(x - 94 + i * 14, y - 60, 10, 2, c(CROMO, 10)), t.r(x - 86 + i * 14, y - 60, 2, 13, c(CROMO, 9)), t.r(x - 91 + i * 14, y - 45, 4, 6, c(TERRA, 5))
    t.o(x - 88, y - 41, 5, c(CROMO, 8)), t.o(x - 88, y - 41, 2, c(CROMO, 12)), t.r(x - 72, y - 46, 22, 9, c(TERRA, 4)), t.r(x - 72, y - 46, 22, 1, c(TERRA, 8)), t.r(x - 44, y - 58, 36, 24, NERO), t.r(x - 43, y - 57, 34, 22, c(CROMO, 5)), t.r(x - 43, y - 57, 34, 2, c(CROMO, 9)), t.o(x - 26, y - 46, 7, c(CROMO, 4)), t.o(x - 26, y - 46, 5, c(CROMO, 7))
    # il cofano, la calandra, il serbatoio
    cof = t.masc((x - 124, y - 60), (x - 124, y - 82), (x - 118, y - 88), (x - 40, y - 91), (x - 22, y - 86), (x - 22, y - 64), (x - 60, y - 62))
    t.p(NERO, (x - 126, y - 58), (x - 126, y - 83), (x - 119, y - 90), (x - 40, y - 93), (x - 20, y - 87), (x - 20, y - 62), (x - 60, y - 60))
    t.stendi(cof, MARE, np.where(yy < y - 84, 10.5, np.where(yy < y - 78, 8.4, np.where(yy < y - 68, 6.6, 5.0))) + 1.4 * (rumore(LARGA, ALTA, 9, 71) - 0.5), 1, 0.08), ruggine(cof, 0.63, 72)
    t.l(x - 118, y - 88, x - 40, y - 91, c(PAGLIA, 13)), t.r(x - 62, y - 90, 1, 28, c(MARE, 2)), t.r(x - 61, y - 90, 1, 28, c(MARE, 10)), t.r(x - 111, y - 77, 42, 3, c(NEUTRO, 12)), t.r(x - 111, y - 74, 42, 1, c(MARE, 3))
    for i in range(5):
        t.r(x - 108 + i * 8, y - 71, 5, 6, c(MARE, 2)), t.r(x - 108 + i * 8, y - 71, 5, 1, c(MARE, 9))
    t.r(x - 131, y - 86, 9, 40, NERO), t.r(x - 130, y - 85, 7, 38, c(CROMO, 5))
    for i in range(12):
        t.r(x - 130, y - 84 + i * 3, 7, 1, c(CROMO, 10))
    t.o(x - 131, y - 72, 5, NERO), t.o(x - 132, y - 72, 3.6, c(CROMO, 11)), t.r(x - 122, y - 95, 7, 6, NERO), t.r(x - 121, y - 94, 5, 5, c(CROMO, 9)), t.r(x - 46, y - 96, 8, 4, c(CROMO, 8)), t.r(x - 46, y - 96, 8, 1, c(CROMO, 13))
    # scarico e filtro
    t.r(x - 84, y - 124, 7, 36, NERO), t.r(x - 83, y - 123, 5, 35, c(TERRA, 4)), t.r(x - 80, y - 123, 2, 35, c(TERRA, 9)), t.p(NERO, (x - 86, y - 124), (x - 79, y - 131), (x - 76, y - 129), (x - 77, y - 123)), t.p(c(CROMO, 8), (x - 84, y - 125), (x - 79, y - 129), (x - 78, y - 124))
    t.r(x - 104, y - 104, 9, 15, NERO), t.r(x - 103, y - 103, 7, 14, c(ASFALTO, 5)), t.r(x - 98, y - 103, 2, 14, c(CROMO, 10)), t.o(x - 99.5, y - 104, 6, NERO, 3), t.o(x - 99.5, y - 105, 5, c(ASFALTO, 7), 2)
    # volante, sedile sulla balestra, leve, parafango
    t.l(x - 24, y - 84, x - 4, y - 102, c(CROMO, 6), 3), t.l(x - 13, y - 112, x + 5, y - 93, NERO, 4), t.l(x - 12, y - 112, x + 5, y - 94, c(ASFALTO, 7), 2)
    t.d.line([(x + 6, y - 58), (x + 34, y - 62), (x + 40, y - 76)], fill=NERO, width=5), t.d.line([(x + 6, y - 58), (x + 34, y - 62), (x + 40, y - 76)], fill=c(CROMO, 8), width=2)
    t.p(NERO, (x + 18, y - 78), (x + 50, y - 78), (x + 56, y - 94), (x + 50, y - 95), (x + 44, y - 85), (x + 20, y - 84)), t.p(c(LUCI, 2), (x + 20, y - 79), (x + 48, y - 80), (x + 54, y - 93), (x + 51, y - 93), (x + 45, y - 83), (x + 21, y - 82)), t.l(x + 51, y - 94, x + 45, y - 84, c(LUCI, 5)), t.l(x + 21, y - 83, x + 44, y - 84, c(LUCI, 4))
    t.l(x - 14, y - 60, x - 8, y - 84, c(CROMO, 9), 2), t.o(x - 8, y - 85, 2.5, c(LUCI, 3))
    # le ruote: dietro i ramponi, i raggi di lamiera color ocra, il fango
    X, Y, R = x, y - 43, 43
    for i in range(26):
        a = i * 2 * pi / 26
        t.p(NERO, *[(X + q * cos(a + d), Y + q * sin(a + d)) for q, d in ((R - 5, -0.07), (R + 2, -0.02), (R + 2, 0.08), (R - 5, 0.10))])
    t.o(X, Y, R - 1, NERO), t.o(X, Y, R - 3, c(ASFALTO, 3))
    for i in range(26):
        a = i * 2 * pi / 26
        t.l(X + (R - 14) * cos(a), Y + (R - 14) * sin(a), X + (R - 3) * cos(a + 0.12), Y + (R - 3) * sin(a + 0.12), c(ASFALTO, 7 if cos(a) > 0 and sin(a) < 0.4 else 5), 2)
    t.o(X, Y, R - 15, NERO), t.o(X, Y, R - 17, c(PAGLIA, 7)), t.anello(X, Y, R - 17, c(PAGLIA, 10), None, 2), t.o(X, Y, R - 22, c(PAGLIA, 5))
    for i in range(6):
        a = i * pi / 3 + 0.3
        t.p(c(PAGLIA, 9 if cos(a) > -0.2 else 7), *[(X + q * cos(a + d), Y + q * sin(a + d)) for q, d in ((6, -0.6), (R - 19, -0.16), (R - 19, 0.16), (6, 0.6))])
        t.o(X + 13 * cos(a + 0.52), Y + 13 * sin(a + 0.52), 2.6, NERO)
    t.o(X, Y, 8, NERO), t.o(X, Y, 6.5, c(PAGLIA, 8)), t.o(X + 1, Y - 1, 3.5, c(PAGLIA, 12))
    for i in range(5):
        t.o(X + 5 * cos(i * 1.257), Y + 5 * sin(i * 1.257), 0.8, c(TERRA, 3))
    t.d.arc([X - R, Y - R, X + R, Y + R], -70, 25, fill=c(TERRA, 11), width=2)
    X, Y, R = x - 104, y - 21, 21
    t.o(X, Y, R + 1, NERO), t.o(X, Y, R - 1, c(ASFALTO, 3)), t.anello(X, Y, R - 4, c(ASFALTO, 5)), t.o(X, Y, R - 7, NERO), t.o(X, Y, R - 8, c(PAGLIA, 8)), t.anello(X, Y, R - 8, c(PAGLIA, 11)), t.o(X, Y, 5, NERO), t.o(X, Y, 4, c(PAGLIA, 7)), t.o(X + 1, Y - 1, 1.6, c(PAGLIA, 13)), t.d.arc([X - R, Y - R, X + R, Y + R], -70, 20, fill=c(TERRA, 10), width=1)
    for i in range(6):
        t.o(X + 9 * cos(i * pi / 3), Y + 9 * sin(i * pi / 3), 1, NERO)
    # il parafango, sopra la ruota
    t.d.arc([x - 48, y - 92, x + 48, y + 6], -132, -62, fill=NERO, width=9), t.d.arc([x - 47, y - 91, x + 47, y + 5], -131, -63, fill=c(MARE, 7), width=6), t.d.arc([x - 47, y - 91, x + 47, y + 5], -131, -63, fill=c(PAGLIA, 12), width=1)
    r = np.random.default_rng(8)
    for q, R, n in ((x, 43, 46), (x - 104, 21, 20)):          # erba e terra attorno alle gomme
        for _ in range(n):
            u = q + r.normal() * R * 0.62
            t.l(u, y + 2, u + r.integers(-3, 4), y - 3 - 9 * r.random(), c(PAGLIA if r.random() < 0.6 else VERDE, 5 + 5 * r.random()))


def gallina(t, x, y, k, rampa=NEUTRO, base=11, becca=False, verso=1):
    P = lambda a, b: (x + verso * a * k, y - b * k)
    t.l(*P(-1, 7), *P(-2, 0), c(PAGLIA, 9), 1), t.l(*P(3, 7), *P(4, 0), c(PAGLIA, 10), 1), t.l(*P(-2, 0), *P(1, 0), c(PAGLIA, 9)), t.l(*P(4, 0), *P(7, 0), c(PAGLIA, 9))
    testa = P(15, 6) if becca else P(11, 21)
    t.p(NERO, P(-15, 21), P(-9, 14), P(-7, 7), P(3, 5), P(11, 9), P(13, 15), P(9, 19), P(-3, 15), P(-9, 22)), t.p(c(rampa, base), P(-14, 20), P(-8, 13), P(-6, 8), P(3, 6), P(10, 10), P(12, 15), P(8, 17), P(-3, 14), P(-9, 20))
    t.p(c(rampa, base - 3), P(-6, 9), P(3, 6), P(9, 9), P(4, 11), P(-4, 12)), t.p(c(rampa, base - 4), P(-14, 20), P(-9, 14), P(-7, 15), P(-11, 21))
    t.l(*P(8, 14), *testa, NERO, max(3, round(7 * k))), t.l(*P(8, 14), *testa, c(rampa, base + 1), max(2, round(5 * k)))
    t.o(*testa, 3.4 * k, NERO), t.o(*testa, 2.6 * k, c(rampa, base + 1))
    X, Y = testa
    t.r(X - 1, Y - 5 * k, 3, 3, c(LUCI, 3)), t.p(c(PAGLIA, 11), (X + verso * 2 * k, Y - 1), (X + verso * 6 * k, Y + (3 if becca else 1)), (X + verso * 2 * k, Y + 2)), t.r(X + verso, Y - 1, 1, 1, NERO), t.r(X + verso * 2 * k, Y + 2 * k, 2, 2, c(LUCI, 2))


def fienile():
    t = Scena(fondo=c(TERRA, 5))
    r = np.random.default_rng(37)
    sole = 706
    tramonto(t, sole)
    # i monti lontani e i colli d'oro, uno davanti all'altro
    onda = lambda passo, seme: rumore(LARGA, 1, passo, seme)[0]
    for alto, passo, seme, col, filo in ((44, 150, 5, c(NUVOLE, 4), c(NUVOLE, 9)), (28, 110, 7, c(NUVOLE, 2), c(NUVOLE, 7))):
        h = 14 + alto * onda(passo, seme) + alto * 0.25 * onda(passo / 5, seme + 1)
        for x in range(LARGA):
            t.r(x, ORIZZONTE - h[x], 1, h[x], col)
            if h[min(LARGA - 1, x + 2)] < h[max(0, x - 2)]:
                t.r(x, ORIZZONTE - h[x], 1, 2, filo)
    for x, m, seme, largo, alto, base in ((520, 6, 17, 60, 9, 222), (880, 6, 27, 64, 11, 224), (690, 5, 7, 60, 6, 226), (420, 5, 47, 60, 8, 226)):
        t.cosa(collina(m, seme, largo, alto), x, base)
    # il campo d'erba secca oltre lo steccato
    campo = (yy >= 218) & (yy < 254)
    n = trama(MX, MZ * 0.4, 2.2, 31)
    t.stendi(campo, PAGLIA, 6.2 + 3.6 * (n - 0.5) + 2.6 * np.clip(1 - np.abs(xx - sole) / 300, 0, 1), 1, 0.14)
    for _ in range(2600):
        x, y = int(r.integers(LARGA)), int(218 + 36 * r.random() ** 0.7)
        s = scala(y + 1)
        t.l(x, y, x + r.integers(-1, 2), y - s * 0.22 * (0.4 + r.random()), c(PAGLIA, 4.5 + 4.5 * r.random() + 3 * max(0, 1 - abs(x - sole) / 260)))
    for x, y, v in ((452, 226, 1), (476, 229, -1), (508, 225, 1), (838, 229, 1), (866, 226, -1)):          # le vacche, controluce
        t.r(x - 6, y - 8, 12, 5, c(TERRA, 1)), t.r(x - 6, y - 4, 2, 5, c(TERRA, 1)), t.r(x + 4, y - 4, 2, 5, c(TERRA, 1)), t.r(x + v * 7 - 1, y - (9 if v > 0 else 4), 4, 3, c(TERRA, 1)), t.r(x - 5, y - 8, 11, 1, c(PAGLIA, 12)), t.r(x - 2, y - 7, 4, 3, c(NEUTRO, 9))
    t.cosa(quercia(20, 5), 466, 240)
    t.cosa(quercia(11, 15), 905, 230)
    mulino(t, 566, 240), cisterna(t, 632, 243)
    # l'aia: terra battuta, carrarecce, ghiaino, paglia
    suolo = yy >= 248
    n = trama(MX, MZ, 1.5, 33) * 0.40 + trama(MX, MZ, 0.34, 34) * 0.35 + trama(MX, MZ, 0.07, 35) * 0.25
    orlo = 250 + 5 * onda(30, 36)[None, :]
    terra = suolo & (yy > orlo)
    t.stendi(terra, TERRA, 5.4 + 4.4 * (n - 0.5) + 1.8 * np.clip(1 - np.abs(xx - 690) / 420, 0, 1), 1, 0.13)
    for lato in (-0.75, 0.75):          # le tracce delle ruote, dal portone verso chi guarda e poi a destra
        for i in range(260):
            q = i / 259
            Z = 19.0 - 13.4 * q
            X = -6.4 + 8.5 * q ** 1.7 + lato * (1 + 0.06 * sin(q * 40))
            x, y = a_terra(X, Z)
            w = scala(y) * 0.13
            t.r(x - w, y, 2 * w, 1, c(TERRA, 3.4 + 1.6 * ((i // 2) % 2))), t.r(x + w, y, max(1, w * 0.3), 1, c(TERRA, 9)), t.r(x - w - 1, y, max(1, w * 0.2), 1, c(TERRA, 7))
    # le ombre
    t.getta(211, 263, [(-3.4, 0), (-3.4, 3.1), (-2.3, 4.7), (0, 5.8), (2.3, 4.7), (3.4, 3.1), (3.4, 0)], 0.85, 0.78)
    t.getta(566, 249, [(-1.1, 0), (-0.2, 6), (0.2, 6), (1.1, 0)], 0.5, 1.7), t.getta(632, 250, [(-1.0, 0), (-1.0, 3.5), (1.0, 3.5), (1.0, 0)], 0.5, 1.4)
    t.getta(808, 285, [(-2.1, 0), (-2.1, 1.35), (-0.6, 1.5), (0.8, 1.5), (0.7, 0)], 0.75, 0.55), t.appoggia(806, 285, 44, 4), t.appoggia(702, 285, 22, 3)
    for x in range(412, 960, 60):
        t.getta(x, 253, [(-0.09, 0), (-0.09, 1.2), (0.09, 1.2), (0.09, 0)], 0.6, 1.9)
    t.stendi_ombre(0.4, terra)
    f = np.clip(1 - np.abs(xx - 706 - (yy - 262) * 0.3) / (240 + np.maximum(yy - 262, 0) * 1.6), 0, 1) * terra * (0.20 * trama(MX * 0.35, MZ, 0.3, 79) + 0.05)
    t.luce(f * (~(np.arange(LARGA)[None, :] < 380) | (yy > 292)), (255, 190, 110), 8, True)
    for _ in range(520):          # sassolini e paglia
        x, y = int(r.integers(LARGA)), int(258 + 106 * r.random())
        s = scala(y)
        if r.random() < 0.45:
            t.r(x, y, max(1, s * 0.03), 1, c(TERRA, 9)), t.r(x, y + 1, max(1, s * 0.03), 1, c(TERRA, 1))
        elif x < 420 or r.random() < 0.35:
            a = r.random() * pi
            t.l(x, y, x + s * 0.09 * cos(a), y + s * 0.03 * sin(a), c(PAGLIA, 8 + 5 * r.random()))
    # lo steccato a traverse, dal fienile in poi
    for i, x in enumerate(range(412, 990, 60)):
        for k, h in enumerate((13, 26)):
            d0, d1 = (i * 7 + k * 3) % 4 - 2, (i * 5 + k) % 4 - 2
            if i == 5 and k == 1:
                d1 = 17
            t.l(x, 252 - h + d0, x + 62, 252 - h + d1, NERO, 5), t.l(x, 252 - h + d0, x + 62, 252 - h + d1, c(TERRA, 4), 3), t.l(x, 251 - h + d0, x + 62, 251 - h + d1, c(PAGLIA, 11))
    for i, x in enumerate(range(412, 990, 60)):
        t.r(x - 4, 214 + i % 3, 9, 40, NERO), t.r(x - 3, 215 + i % 3, 7, 38, c(TERRA, 4)), t.r(x - 1, 217 + i % 3, 1, 34, c(TERRA, 2)), t.r(x + 2, 215 + i % 3, 2, 38, c(PAGLIA, 11)), t.r(x - 3, 214 + i % 3, 6, 1, c(PAGLIA, 12))
    capannone(t, r)
    for i in range(170):          # ciuffi al piede di tutto
        x = int(r.integers(0, LARGA))
        y = 263 + r.integers(0, 3) if x < 352 and not 146 < x < 278 else 254 + r.integers(0, 4) if x > 398 else None
        if y:
            for _ in range(4):
                a = x + r.integers(-4, 5)
                t.l(a, y, a + r.integers(-3, 4), y - 4 - 8 * r.random(), c(PAGLIA if r.random() < 0.7 else VERDE, 5 + 5 * r.random()))
    trattore(t, 808, 285)
    aia(t, r)
    return t.arr()


def aia(t, r):
    """In primo piano: le balle col forcone, le galline, il bidone del latte, l'abbeveratoio."""
    t.getta(84, 340, [(-0.9, 0), (-0.9, 0.9), (0.6, 0.9), (0.6, 0)], 1.0, 0.2), t.appoggia(60, 341, 118, 5)
    t.getta(902, 342, [(-0.16, 0), (-0.16, 0.7), (0.16, 0.7), (0.16, 0)], 1.1, 0.3), t.appoggia(902, 342, 24, 4)
    for x, y in ((744, 332), (786, 346), (842, 322), (196, 288), (232, 283), (306, 280)):
        t.appoggia(x - 5, y, scala(y) * 0.17, max(1, scala(y) * 0.022))
    t.stendi_ombre(0.4)
    balla(t, -46, 336, 98, 45, 3, 0.9, 0.0), balla(t, 54, 340, 92, 45, 4, 0.9, 0.16), balla(t, 2, 294, 94, 44, 5, 0.9, 0.16)
    # il forcone piantato nella balla
    t.l(112, 296, 142, 214, NERO, 5), t.l(112, 296, 142, 214, c(PAGLIA, 7), 3), t.l(114, 296, 144, 214, c(PAGLIA, 12)), t.l(109, 303, 113, 292, c(CROMO, 8), 3)
    t.d.line([(100, 300), (103, 296), (117, 301), (119, 306)], fill=c(CROMO, 9), width=2)
    gallina(t, 40, 238, 1.15, NEUTRO, 12, verso=-1)
    for x, y, ra, to, b_, v in ((744, 332, NEUTRO, 11, True, -1), (786, 346, TERRA, 8, False, -1), (842, 322, NEUTRO, 12, False, 1), (196, 288, TERRA, 8, True, 1), (232, 283, NEUTRO, 11, False, -1), (306, 280, NEUTRO, 11, True, 1)):
        gallina(t, x, y, scala(y) / 78, ra, to, b_, v)
    # il bidone del latte
    x, y = 902, 342
    for j in range(76):
        q = j / 75
        w = 17 if q > 0.42 else 17 - 7 * (1 - (q - 0.20) / 0.22) if q > 0.20 else 10 if q > 0.06 else 13
        t.r(x - w - 1, y - 76 + j, 2 * w + 2, 1, NERO)
        for i in range(int(2 * w)):
            k = i / (2 * w)
            t.r(x - w + i, y - 76 + j, 1, 1, c(CROMO, 5 if k < 0.14 else 7 if k < 0.34 else 9 if k < 0.52 else 8 if k < 0.68 else 12 if k < 0.84 else 10))
    for q in (0.055, 0.42, 0.90):
        t.r(x - 17, y - 76 + 75 * q, 34, 1, c(CROMO, 3)), t.r(x + 4, y - 75 + 75 * q, 10, 1, c(NUVOLE, 14))
    t.r(x - 11, y - 77, 22, 1, NERO), t.r(x - 21, y - 58, 5, 12, NERO), t.r(x - 20, y - 57, 2, 10, c(CROMO, 9)), t.r(x + 16, y - 58, 5, 12, NERO), t.r(x + 18, y - 57, 2, 10, c(CROMO, 13)), t.r(x + 15, y - 40, 2, 38, c(NUVOLE, 14))
    for i in range(10):
        t.r(x - 14 + (i * 7) % 26, y - 6 - (i * 5) % 9, 2, 2, c(TERRA, 6))
    for _ in range(60):
        a, q = r.normal() * 60, r.random() * 8
        t.l(60 + a, 340 + q, 60 + a + r.integers(-9, 10), 340 + q + r.integers(-1, 2), c(PAGLIA, 7 + 6 * r.random()))


# ------------------------------------------------------------------------------------------------------------------------- 4. lo sfasciacarrozze

def pende(a, k):
    """Inclina un disegno a colonne intere: niente bordi impastati."""
    w = a.shape[1]
    giu = np.round((np.arange(w) - w / 2) * k).astype(int)
    alto = int(np.abs(giu).max())
    q = np.zeros((a.shape[0] + 2 * alto, w), a.dtype)
    for x in range(w):
        q[alto + giu[x] : alto + giu[x] + a.shape[0], x] = a[:, x]
    return q


def arrugginisci(f, soglia, seme, rampa):
    """La ruggine mangia la vernice a chiazze, dal basso in su."""
    a = f.arr()
    h, w = a.shape
    n = rumore(w, h, 9, seme) * 0.5 + rumore(w, h, 3.5, seme + 1) * 0.35 + rumore(w, h, 1.6, seme + 2) * 0.15 + np.linspace(-0.10, 0.12, h)[:, None]
    m = (a // 16 == rampa) & (a > 0)
    t = a % 16
    cuore = m & (n > soglia)
    a = np.where(cuore, TERRA * 16 + np.clip(gradini(t * 0.55 + 2.2 + 5 * (n - soglia) * 2, 1, 0.1), 1, 11), a)
    a = np.where(m & ~cuore & (n > soglia - 0.035), TERRA * 16 + 2, a)
    f.metti(a)
    return f


SAGOME = (          # profilo da sinistra a destra, poi il vetro davanti e quello dietro; il fondo è a zero
    (((-2.35, 0.10), (-2.40, 0.42), (-2.24, 0.62), (-1.10, 0.72), (-0.82, 0.75), (-0.42, 1.14), (-0.20, 1.22), (0.62, 1.22), (0.90, 1.12), (1.24, 0.76), (2.10, 0.68), (2.36, 0.52), (2.33, 0.10)),
     ((-0.66, 0.77), (-0.34, 1.12), (0.12, 1.12), (0.12, 0.77)), ((0.24, 0.77), (0.24, 1.12), (0.68, 1.12), (0.98, 0.77))),
    (((-2.42, 0.14), (-2.46, 0.46), (-2.36, 0.60), (-0.86, 0.68), (-0.60, 0.70), (-0.12, 1.06), (0.10, 1.10), (0.72, 1.08), (1.52, 0.74), (2.30, 0.66), (2.44, 0.60), (2.38, 0.14)),
     ((-0.44, 0.72), (-0.06, 1.00), (0.42, 1.01), (0.42, 0.72)), ((0.54, 0.72), (0.54, 1.01), (0.72, 1.00), (1.12, 0.74))),
    (((-2.30, 0.10), (-2.35, 0.44), (-2.20, 0.64), (-1.12, 0.72), (-0.86, 0.75), (-0.50, 1.16), (-0.30, 1.23), (1.94, 1.20), (2.14, 1.08), (2.30, 0.66), (2.30, 0.10)),
     ((-0.70, 0.77), (-0.42, 1.12), (0.02, 1.13), (0.02, 0.77)), ((0.14, 0.77), (0.14, 1.13), (1.86, 1.11), (2.06, 0.77))),
    (((-2.10, 0.12), (-2.20, 0.40), (-2.02, 0.72), (-1.55, 0.88), (-1.02, 0.86), (-0.78, 1.26), (-0.50, 1.40), (0.30, 1.40), (0.86, 1.18), (1.30, 0.86), (1.90, 0.66), (2.12, 0.40), (2.05, 0.10)),
     ((-0.72, 0.90), (-0.56, 1.24), (-0.06, 1.28), (-0.06, 0.90)), ((0.06, 0.90), (0.06, 1.28), (0.34, 1.26), (0.74, 0.90))),
)


def carcassa(m, rampa, tono, seme, tipo=0, verso=1, piatta=1.0, soglia=0.62, porta=False):
    """Una carcassa di fianco, senza ruote e senza nome: lamiera ammaccata, fari cavati, vetri che non ci sono più."""
    r = np.random.default_rng(seme)
    f = Foglio(5.1, 1.6, m, 0.25)
    prof, *vetri = SAGOME[tipo]
    schiaccia = lambda x, y: (verso * x, y if y < 0.7 else 0.7 + (y - 0.7) * piatta * (1 - 0.22 * (1 - piatta) * sin(x * 5 + seme)))
    k = lambda v: c(rampa, tono + v)
    pieno = [schiaccia(*q) for q in prof]
    # il fondo: longheroni, scatola, un semiasse che pende
    f.rett(-1.9, -0.06, 1.9, 0.16, NERO), f.rett(-1.8, -0.02, 1.8, 0.04, c(TERRA, 4)), f.rett(verso * 0.2 - 0.3, -0.14, verso * 0.2 + 0.3, 0.05, NERO), f.rett(verso * 0.2 - 0.26, -0.10, verso * 0.2 + 0.26, 0.0, c(TERRA, 3))
    f.poli(pieno, k(0))
    maschera = f.arr() == k(0)
    h, w = f.h, f.w
    vy, vx = np.mgrid[0:h, 0:w]
    Y, X = (f.ay - vy) / m, (vx - f.ax) / m
    botte = rumore(w, h, 0.30 * m, seme) * 0.6 + rumore(w, h, 0.11 * m, seme + 1) * 0.4 - 0.5
    luce = np.where(Y > 0.80, 1.2 + (Y - 0.8) * 3, np.where(Y > 0.60, 2.6, np.where(Y > 0.40, 0.4, np.where(Y > 0.24, -0.9, -2.0)))) + 4.4 * botte + 0.5 * X
    a = f.arr()
    a[maschera] = (rampa * 16 + np.clip(gradini(tono + luce, 1, 0.12), 1, 13))[maschera]
    f.metti(a)
    arrugginisci(f, soglia, seme + 5, rampa)
    # passaruota vuoti, col mozzo arrugginito
    for x in (-1.46, 1.42):
        f.tondo(verso * x, 0.16, 0.37, NERO), f.rett(verso * x - 0.40, -0.22, verso * x + 0.40, 0.08, 0), f.tondo(verso * x, 0.14, 0.12, c(TERRA, 3)), f.tondo(verso * x + 0.02, 0.16, 0.07, c(TERRA, 6)), f.rett(verso * x - 0.36, 0.04, verso * x + 0.36, 0.08, NERO)
    # i vetri: si vede il cielo dall'altra parte, con il volante e i montanti
    for i, v in enumerate(vetri):
        q = [schiaccia(*u) for u in v]
        cx, cy = sum(u[0] for u in q) / 4, sum(u[1] for u in q) / 4
        f.poli([(cx + (u - cx) * 1.10, cy + (z - cy) * 1.16) for u, z in q], NERO)
        aperto = r.random() < 0.6 and piatta > 0.6
        f.poli(q, 0 if aperto else c(ASFALTO, 1))
        if not aperto:          # vetro a ragnatela
            for j in range(5):
                f.linea(cx, cy, cx + 0.34 * cos(j * 1.3 + seme), cy + 0.13 * sin(j * 1.3 + seme), c(VETRO, 9 if j % 2 else 6), 1)
        elif i == 0:
            f.rett(min(q[2][0], q[2][0] - verso * 0.3), 0.72, max(q[2][0], q[2][0] - verso * 0.3), 0.92, c(TERRA, 1)), f.linea(verso * (vetri[0][0][0] + 0.26), 0.76, verso * (vetri[0][0][0] + 0.40), 0.94, NERO, max(1, 0.03 * m))
    # giunti, maniglie, fregio, paraurti storto, faro cavato
    x0, x1 = vetri[0][0][0] + 0.02, vetri[0][3][0] + 0.06
    if porta:          # la portiera manca: il buio dentro, il sedile, il pianale
        f.poli([schiaccia(x0, 0.74), schiaccia(x1, 0.74), (verso * x1, 0.16), (verso * (x0 + 0.05), 0.16)], NERO), f.rett(min(verso * (x1 - 0.42), verso * (x1 - 0.04)), 0.20, max(verso * (x1 - 0.42), verso * (x1 - 0.04)), 0.62, c(TERRA, 3)), f.rett(min(verso * (x1 - 0.42), verso * (x1 - 0.04)), 0.56, max(verso * (x1 - 0.42), verso * (x1 - 0.04)), 0.62, c(TERRA, 6))
        f.rett(min(verso * x0, verso * x1), 0.14, max(verso * x0, verso * x1), 0.18, c(TERRA, 5))
    else:
        f.linea(verso * x0, 0.74, verso * (x0 + 0.05), 0.16, NERO, 1), f.linea(verso * x1, 0.74, verso * x1, 0.16, NERO, 1), f.linea(verso * x1 + 1.2 / m, 0.72, verso * x1 + 1.2 / m, 0.18, k(3), 1)
        f.rett(verso * (x1 - 0.12) - 0.07, 0.58, verso * (x1 - 0.12) + 0.07, 0.62, c(CROMO, 12))
    f.linea(verso * -2.1, 0.50, verso * x0, 0.50, c(CROMO, 9), 1), f.linea(verso * (x1 + 0.1), 0.50, verso * 2.1, 0.47, c(CROMO, 9 if seme % 2 else 6), 1)
    f.tondo(verso * -2.24, 0.48, 0.10, NERO), f.tondo(verso * -2.22, 0.48, 0.05, c(CROMO, 5)), f.rett(min(verso * 2.28, verso * 2.38), 0.40, max(verso * 2.28, verso * 2.38), 0.54, c(LUCI, 2))
    d = 0.10 * (r.random() - 0.5)
    f.linea(verso * -2.48, 0.26 + d, verso * -1.92, 0.24, NERO, max(3, 0.13 * m)), f.linea(verso * -2.47, 0.27 + d, verso * -1.93, 0.25, c(CROMO, 9), max(1, 0.07 * m)), f.linea(verso * -2.47, 0.30 + d, verso * -1.93, 0.28, c(CROMO, 13), 1)
    if seme % 3:
        f.linea(verso * 1.96, 0.25, verso * 2.46, 0.22 - 0.12 * r.random(), NERO, max(3, 0.13 * m)), f.linea(verso * 1.96, 0.26, verso * 2.45, 0.23 - 0.12 * r.random(), c(CROMO, 8), max(1, 0.07 * m))
    a = f.arr()
    # contorno scuro, e il filo di sole su quello che guarda in alto e a destra
    s = np.pad(a > 0, 1)
    su, giu_, sx, dx = s[:-2, 1:-1], s[2:, 1:-1], s[1:-1, :-2], s[1:-1, 2:]
    q = np.where((a > 0) & (~giu_ | ~sx), NERO, a)
    q = np.where((a > 0) & (a != NERO) & ~su & (Y > 0.4), c(NUVOLE, 12), q)
    q = np.where((a > 0) & (a != NERO) & ~dx & su, c(TERRA, 12), q)
    f.metti(q)
    return f


def pila(t, x, base, m, strati, seme, corsa=0.0):
    """Carcasse una sopra l'altra: quelle sotto sono schiacciate, ognuna sta un po' storta."""
    r = np.random.default_rng(seme)
    y = base
    for i, (ra, to, tipo, verso, porta) in enumerate(strati):
        piatta = 0.42 + 0.58 * i / max(1, len(strati) - 1) if len(strati) > 1 else 1
        f = carcassa(m, ra, to, seme * 10 + i, tipo, verso, piatta, 0.52 + 0.10 * r.random(), porta)
        a = pende(f.arr(), (r.random() - 0.5) * 0.05 * (i > 0))
        X = x + (r.random() - 0.5) * 0.5 * m
        t.posa(a, X - a.shape[1] / 2, y - a.shape[0] + 2 + int(0.10 * m))
        alto = 0.70 + 0.52 * piatta
        if i < len(strati) - 1:          # l'ombra di quella sopra
            suo = np.zeros((ALTA, LARGA), bool)
            X0, Y0 = round(X - a.shape[1] / 2), round(y - a.shape[0] + 2 + int(0.10 * m))
            u, v = np.nonzero(a)
            ok = (u + Y0 >= 0) & (u + Y0 < ALTA) & (v + X0 >= 0) & (v + X0 < LARGA)
            suo[u[ok] + Y0, v[ok] + X0] = True
            t.buio(np.where(suo & (yy < y - (alto - 0.13) * m), 0.4, 0))
        y -= (alto - 0.03) * m


def ciminiere(t, r):
    """In fondo la raffineria, contro il sole: torri, serbatoi, fiaccola e fumo steso dal vento."""
    b = ORIZZONTE + 4
    sc, lu = c(CIELO, 1), c(NUVOLE, 7)
    for x, w, h in ((470, 14, 70), (492, 10, 92), (532, 12, 58), (760, 10, 60), (890, 12, 84), (912, 9, 66)):
        t.p(sc, (x, b), (x + 2, b - h), (x + w - 2, b - h), (x + w, b)), t.l(x + w - 2, b - h, x + w, b, lu), t.r(x + 2, b - h + 5, w - 4, 3, c(LUCI, 2)), t.r(x + w // 2, b - h - 1, 1, 1, c(LUCI, 5))
        X, Y = x + w / 2, b - h - 3
        for i in range(150):          # il fumo, a pennellate, verso sinistra
            q = i / 149
            l = 6 + 40 * q
            t.r(X - 150 * q - l / 2 + r.normal() * 3, Y - 30 * q ** 0.6 + r.normal() * (1 + 7 * q), l, 1, c(NUVOLE, 3 + 3 * r.random() + 2 * (1 - q)))
    for x, w, h in ((505, 40, 22), (552, 30, 16), (586, 46, 26), (738, 34, 18), (776, 44, 24), (836, 46, 20), (926, 40, 26)):
        t.o(x + w / 2, b - h, w / 2, sc, 5), t.r(x, b - h, w, h, sc), t.r(x + w - 2, b - h, 2, h, lu)
        for i in range(3):
            if r.random() < 0.7:
                t.r(x + 5 + i * 9, b - h * 0.6, 2, 2, c(LUCI, 13 if i % 2 else 8))
    for x in range(455, 960, 7):
        h = 4 + 12 * r.random() ** 2
        t.r(x, b - h, 7, h, sc)


def gru(t, x, y):
    """La gru a cingoli: cabina ocra scrostata, braccio a traliccio, tiranti, e la calamita con una carcassa appesa."""
    # tiranti e braccio
    perno, punta = (x - 46, y - 62), (432, 6)
    cav = (x + 26, y - 128)
    for a, b in ((cav, punta), ((cav[0] + 3, cav[1]), (punta[0] + 5, punta[1] + 3))):
        t.l(*a, *b, c(ASFALTO, 1))
    L = np.hypot(punta[0] - perno[0], punta[1] - perno[1])
    u = ((punta[0] - perno[0]) / L, (punta[1] - perno[1]) / L)
    n = (-u[1], u[0])
    G = lambda q, d: (perno[0] + u[0] * L * q + n[0] * d, perno[1] + u[1] * L * q + n[1] * d)
    lar = lambda q: 9 * min(1, q * 8 + 0.2, (1 - q) * 6 + 0.25)
    passi = 26
    for i in range(passi):
        a, b = i / passi, (i + 1) / passi
        t.l(*G(a, -lar(a)), *G(b, lar(b)), c(PAGLIA, 4)), t.l(*G(a, lar(a)), *G(b, -lar(b)), c(PAGLIA, 6))
        for d, col in ((-1, c(PAGLIA, 11)), (1, c(PAGLIA, 5))):
            t.l(*G(a, d * lar(a)), *G(b, d * lar(b)), NERO, 4)
    for i in range(passi):
        a, b = i / passi, (i + 1) / passi
        for d, col in ((1, c(PAGLIA, 11)), (-1, c(PAGLIA, 7))):
            t.l(*G(a, d * lar(a)), *G(b, d * lar(b)), col, 2)
    t.o(*punta, 6, NERO), t.o(*punta, 4, c(CROMO, 8)), t.o(*punta, 1.6, NERO)
    # la calamita e il suo carico
    X, Y = punta[0] - 4, 58
    for d in (-2, 2):
        t.r(X + d, 8, 1, Y - 32, NERO)
    t.r(X - 5, Y - 26, 11, 9, NERO), t.r(X - 4, Y - 25, 9, 7, c(PAGLIA, 9)), t.r(X + 3, Y - 25, 2, 7, c(PAGLIA, 13))
    for d in (-22, 0, 22):
        t.l(X, Y - 18, X + d, Y - 4, c(CROMO, 6), 2)
    f = carcassa(35, CIPRESSO, 7, 904, 0, 1, 1.0, 0.60, True)
    a = pende(f.arr(), 0.07)
    alto = min(int(np.nonzero(a[:, a.shape[1] // 2 + d])[0][0]) for d in (-20, 0, 20))          # il tetto tocca la calamita
    t.posa(a, X - a.shape[1] / 2 + 3, Y + 6 - alto)
    t.r(X - 29, Y - 5, 59, 13, NERO), t.r(X - 28, Y - 4, 57, 11, c(CROMO, 4)), t.r(X - 28, Y - 4, 57, 3, c(CROMO, 8)), t.r(X + 8, Y - 4, 20, 3, c(NUVOLE, 12)), t.r(X - 28, Y + 5, 57, 2, c(CROMO, 2)), t.r(X + 26, Y - 1, 3, 8, c(TERRA, 11))
    for i in range(6):
        t.r(X - 24 + i * 9, Y + 1, 5, 2, c(PAGLIA, 9) if i % 2 else NERO)
    # i cingoli
    t.p(NERO, (x - 72, y - 9), (x - 62, y - 25), (x + 58, y - 25), (x + 68, y - 9), (x + 60, y + 2), (x - 64, y + 2)), t.p(c(ASFALTO, 4), (x - 69, y - 9), (x - 61, y - 22), (x + 57, y - 22), (x + 65, y - 9), (x + 58, y), (x - 62, y))
    for i in range(20):
        t.r(x - 62 + i * 6.2, y - 24, 4, 4, c(ASFALTO, 7 if i > 11 else 5)), t.r(x - 62 + i * 6.2, y - 2, 4, 3, c(ASFALTO, 2))
    for i in range(6):
        t.o(x - 53 + i * 20.5, y - 10, 8, NERO), t.o(x - 53 + i * 20.5, y - 10, 6, c(TERRA, 4)), t.o(x - 53 + i * 20.5, y - 10, 2.5, c(TERRA, 8))
    t.r(x - 18, y - 32, 34, 8, NERO), t.r(x - 16, y - 31, 30, 6, c(ASFALTO, 5))
    # la cabina e il cofano del motore
    corpo = t.masc((x - 50, y - 32), (x - 50, y - 92), (x - 42, y - 100), (x + 2, y - 100), (x + 2, y - 78), (x + 60, y - 78), (x + 66, y - 70), (x + 66, y - 32))
    t.p(NERO, (x - 52, y - 30), (x - 52, y - 93), (x - 43, y - 102), (x + 4, y - 102), (x + 4, y - 80), (x + 61, y - 80), (x + 68, y - 71), (x + 68, y - 30))
    t.stendi(corpo, PAGLIA, np.where(yy < y - 96, 10.5, np.where(yy < y - 60, 8.4, 6.8)) + 1.8 * (rumore(LARGA, ALTA, 14, 81) - 0.5) + (xx - x) / 60, 1, 0.1)
    n_ = rumore(LARGA, ALTA, 8, 82) * 0.6 + rumore(LARGA, ALTA, 2.5, 83) * 0.4
    t.stendi(corpo & (n_ > 0.60), TERRA, 5 + 4 * n_, 1)
    t.r(x + 5, y - 79, 56, 1, c(PAGLIA, 14)), t.r(x + 64, y - 70, 2, 38, c(PAGLIA, 14)), t.r(x - 41, y - 101, 43, 1, c(PAGLIA, 14))
    t.r(x - 44, y - 92, 40, 30, NERO), t.r(x - 42, y - 90, 17, 26, c(VETRO, 6)), t.r(x - 22, y - 90, 16, 26, c(VETRO, 5)), t.l(x - 39, y - 68, x - 28, y - 88, c(VETRO, 13)), t.l(x - 36, y - 67, x - 26, y - 84, c(VETRO, 11))
    t.o(x - 16, y - 76, 4.5, c(TERRA, 1), 5), t.r(x - 21, y - 84, 10, 4, c(LUCI, 2)), t.r(x - 23, y - 81, 13, 1, c(LUCI, 1)), t.p(c(TERRA, 1), (x - 22, y - 64), (x - 20, y - 71), (x - 12, y - 71), (x - 8, y - 64))          # il gruista col berretto
    for i in range(7):
        t.r(x + 14 + i * 6, y - 70, 3, 20, c(TERRA, 1)), t.r(x + 17 + i * 6, y - 70, 1, 20, c(PAGLIA, 11))
    t.r(x + 10, y - 44, 50, 8, NERO), t.testo("20 TON", x + 35, y - 43, c(PAGLIA, 11), 0, True)
    t.r(x + 46, y - 92, 5, 14, NERO), t.r(x + 47, y - 91, 3, 13, c(TERRA, 5)), t.l(x + 26, y - 80, x + 26, y - 128, NERO, 4), t.l(x + 26, y - 80, x + 26, y - 128, c(PAGLIA, 9), 2), t.l(x + 50, y - 80, x + 27, y - 128, c(PAGLIA, 6), 2)
    r = np.random.default_rng(84)
    for i in range(70):          # lo sbuffo del diesel
        q = i / 69
        l = 4 + 18 * q
        t.r(x + 48 - 74 * q - l / 2 + r.normal() * 2, y - 95 - 22 * q ** 0.7 + r.normal() * (1 + 4 * q), l, 1, c(CIELO, 1 + 3 * q + r.random()))


def baracca(t, r):
    """L'ufficio dello sfascio: assi, lamiera ondulata, la parete delle borchie e l'insegna dipinta."""
    x0, x1, b, su = 214, 352, 260, 172
    t.r(x0 - 2, su, x1 - x0 + 4, b - su + 1, NERO), assi(t, t.riq(x0, su, x1 - x0, b - su), xx - x0, 8, TERRA, 4.4, 91, 1.4, 1.5), t.r(x1 - 2, su, 2, b - su, c(TERRA, 12))
    # la porta socchiusa con la lampadina
    t.r(224, 196, 34, b - 196, NERO), t.r(226, 198, 30, b - 198, c(PAGLIA, 9)), t.r(226, 198, 30, 20, c(PAGLIA, 12)), t.p(NERO, (226, 198), (243, 202), (243, b + 3), (226, b)), t.p(c(CIPRESSO, 5), (226, 199), (241, 203), (241, b + 1), (226, b - 1)), t.r(237, 230, 3, 4, c(PAGLIA, 12)), t.r(249, 198, 1, 8, NERO), t.o(249, 208, 2.4, c(LUCI, 15))
    # borchie, targhe, volanti
    for i in range(15):
        x, y = 268 + (i % 5) * 18 + (i // 5 % 2) * 6, 190 + (i // 5) * 20
        t.o(x, y, 7.5, NERO), t.o(x, y, 6.5, c(CROMO, 8)), t.o(x + 1, y - 1, 4.6, c(CROMO, 11 if i % 3 else 5)), t.o(x, y, 2.4, c((LUCI, CROMO, PAGLIA, MARE)[i % 4], (3, 12, 10, 6)[i % 4])), t.d.arc([x - 6, y - 6, x + 6, y + 6], -80, 10, fill=c(NEUTRO, 15))
    # il tetto e l'insegna
    t.p(NERO, (x0 - 10, su + 4), (x0 - 4, su - 14), (x1 + 6, su - 14), (x1 + 12, su + 4)), t.p(c(CROMO, 6), (x0 - 8, su + 2), (x0 - 3, su - 12), (x1 + 5, su - 12), (x1 + 10, su + 2))
    for i in range(24):
        q = i / 23
        t.l(x0 - 3 + (x1 - x0 + 8) * q, su - 12, x0 - 8 + (x1 - x0 + 18) * q, su + 2, c(CROMO, 9 if i % 2 else 4))
        if i % 5 == 2:
            t.l(x0 - 2 + (x1 - x0 + 8) * q, su - 8, x0 - 6 + (x1 - x0 + 18) * q, su + 2, c(TERRA, 6), 3)
    t.r(x0 - 3, su - 13, x1 - x0 + 8, 1, c(NUVOLE, 13)), t.buio(np.where(t.riq(x0, su + 5, x1 - x0, 7), 0.4, 0))
    for x in (228, 338):
        t.r(x, 104, 4, 56, NERO), t.r(x + 1, 104, 2, 56, c(TERRA, 5))
    t.p(NERO, (206, 104), (364, 100), (366, 151), (207, 153)), t.p(c(CIPRESSO, 5), (208, 106), (362, 102), (364, 149), (209, 151)), t.l(208, 106, 362, 102, c(PAGLIA, 12)), t.l(363, 102, 364, 149, c(PAGLIA, 12))
    m = t.masc((208, 107), (361, 103), (363, 149), (209, 151)) & (rumore(LARGA, ALTA, 9, 92) * 0.6 + rumore(LARGA, ALTA, 3, 93) * 0.4 > 0.64)
    t.testo("LAST STOP", 286, 108, c(PAGLIA, 11), 1, True, 0, c(CIPRESSO, 2)), t.testo("AUTO SALVAGE", 287, 129, c(NEUTRO, 12), 1, True, 0, c(CIPRESSO, 2))
    q = t.arr()
    q[m & (rumore(LARGA, ALTA, 2.2, 90) > 0.5)] = c(CIPRESSO, 4)
    q[m & (rumore(LARGA, ALTA, 5, 94) > 0.80)] = c(TERRA, 4)
    t.metti(q)


def rete(t, x0, x1, b, h):
    """La rete a maglie con il filo spinato: verso il sole il ferro si accende."""
    m = (xx >= x0) & (xx < x1) & (yy > b - h) & (yy < b)
    maglia = m & (((xx + yy) % 8 == 0) | ((xx - yy) % 8 == 0))
    q = t.arr()
    vicino = np.clip(1 - np.abs(xx - 720) / 170, 0, 1)
    q[maglia] = np.where(vicino > 0.45, c(TERRA, 11), np.where(vicino > 0.1, c(CROMO, 7), c(CROMO, 6)))[maglia]
    t.metti(q)
    for x in range(x0, x1 + 1, 74):
        t.r(x - 3, b - h - 14, 7, h + 16, NERO), t.r(x - 2, b - h - 13, 5, h + 14, c(CROMO, 6)), t.r(x + 1, b - h - 13, 2, h + 14, c(NUVOLE, 13)), t.l(x, b - h - 13, x + 10, b - h - 24, NERO, 4), t.l(x, b - h - 13, x + 10, b - h - 24, c(CROMO, 9), 2)
    t.r(x0, b - h - 1, x1 - x0, 3, NERO), t.r(x0, b - h - 1, x1 - x0, 1, c(NUVOLE, 12)), t.r(x0, b - 3, x1 - x0, 1, c(CROMO, 7))
    for i in range(3):          # il filo spinato
        y = b - h - 13 - i * 5
        t.r(x0, y, x1 - x0, 1, c(ASFALTO, 1))
        for x in range(x0 + i * 4, x1, 12):
            t.l(x - 1, y - 2, x + 1, y + 2, c(ASFALTO, 1)), t.r(x + 1, y - 2, 1, 1, c(NUVOLE, 12))


def gomme_a_pila(t, x, y, n, w, h, seme):
    """Copertoni lisci uno sull'altro, visti un po' dall'alto."""
    r = np.random.default_rng(seme)
    for i in range(n):
        X, Y = x + r.integers(-4, 5) * (i > 0), y - i * (h - 1)
        t.o(X, Y - h * 0.10, w / 2 + 1, NERO, h * 0.42), t.r(X - w / 2 - 1, Y - h, w + 3, h * 0.9, NERO), t.o(X, Y - h * 0.16, w / 2, c(ASFALTO, 2), h * 0.36)
        for j in range(int(h * 0.82)):
            q = (j + 0.5) / (h * 0.82) * 2 - 1
            rientro = (1 - (1 - q * q) ** 0.5) * h * 0.34
            t.r(X - w / 2 + rientro, Y - h + j + 1, w - 2 * rientro, 1, c(ASFALTO, 7 if q < -0.55 else 4 if q < 0.2 else 2)), t.r(X + w / 2 - rientro - 4, Y - h + j + 1, 3, 1, c(TERRA, 9 if abs(q) < 0.6 else 5))
        for j in range(int(w / 6)):
            t.r(X - w / 2 + 5 + j * 6, Y - h * 0.62, 2, h * 0.34, c(ASFALTO, 1)), t.r(X - w / 2 + 7 + j * 6, Y - h * 0.62, 1, h * 0.34, c(ASFALTO, 6))
    Y -= h
    t.o(X, Y + 1, w / 2, NERO, h * 0.40), t.o(X, Y, w / 2 - 1, c(ASFALTO, 6), h * 0.36), t.o(X, Y, w / 2 - 4, c(ASFALTO, 4), h * 0.30), t.d.arc([X - w / 2 + 2, Y - h * 0.34, X + w / 2 - 2, Y + h * 0.34], -70, 40, fill=c(TERRA, 11), width=1), t.o(X, Y + 1, w * 0.29, NERO, h * 0.20), t.d.arc([X - w * 0.29, Y - h * 0.18, X + w * 0.29, Y + h * 0.22], 10, 170, fill=c(ASFALTO, 7))


def cane(t, x, y):
    """Il cane da guardia, che dorme sul sedile di un'auto che non c'è più."""
    # il sedile: panca di vinile a cannelli, strappata
    t.p(NERO, (x - 78, y - 8), (x - 82, y - 62), (x - 74, y - 72), (x + 74, y - 72), (x + 82, y - 62), (x + 78, y - 8))
    sch = t.masc((x - 75, y - 10), (x - 79, y - 61), (x - 73, y - 69), (x + 73, y - 69), (x + 79, y - 61), (x + 75, y - 10))
    cann = np.floor((xx - x + 80) % 13)
    t.stendi(sch, CIPRESSO, 6.4 + np.where(cann < 1, -3, np.where(cann < 4, 0.6, np.where(cann > 10, -1, 0))) + (y - 40 - yy) / 26 + (xx - x) / 90, 1, 0.08)
    t.r(x - 73, y - 70, 147, 3, c(NEUTRO, 11)), t.r(x - 73, y - 70, 147, 1, c(NUVOLE, 14)), t.l(x + 78, y - 60, x + 75, y - 12, c(TERRA, 12), 2)
    t.p(NERO, (x + 34, y - 62), (x + 52, y - 58), (x + 60, y - 45), (x + 46, y - 50), (x + 38, y - 46)), t.p(c(PAGLIA, 12), (x + 37, y - 60), (x + 50, y - 57), (x + 56, y - 48), (x + 46, y - 52), (x + 39, y - 49)), t.d.arc([x + 42, y - 60, x + 50, y - 52], 0, 300, fill=c(CROMO, 11)), t.d.arc([x + 46, y - 66, x + 53, y - 58], 0, 300, fill=c(CROMO, 8))
    t.p(NERO, (x - 84, y - 4), (x - 86, y - 20), (x - 78, y - 27), (x + 78, y - 27), (x + 86, y - 20), (x + 84, y - 4)), t.p(c(CIPRESSO, 5), (x - 81, y - 6), (x - 83, y - 19), (x - 77, y - 24), (x + 77, y - 24), (x + 83, y - 19), (x + 81, y - 6)), t.p(c(CIPRESSO, 9), (x - 80, y - 20), (x - 76, y - 24), (x + 77, y - 24), (x + 81, y - 20))
    for i in range(12):
        t.l(x - 71 + i * 13, y - 23, x - 73 + i * 13.3, y - 7, c(CIPRESSO, 3))
    t.l(x + 83, y - 19, x + 81, y - 7, c(TERRA, 12), 2), t.r(x - 80, y - 6, 161, 2, c(NEUTRO, 9))
    for i in range(13):
        t.d.arc([x - 76 + i * 12, y - 6, x - 68 + i * 12, y + 3], 0, 360, fill=c(CROMO, 7 if i % 2 else 10))
    # il cane: groppa, coscia, testa sulle zampe, orecchio, coda arrotolata, collare
    B = y - 22
    pelo = lambda m, tono: t.stendi(m, TERRA, tono + 2.4 * (rumore(LARGA, ALTA, 3, 95) - 0.5) + 1.2 * (rumore(LARGA, ALTA, 9, 96) - 0.5), 1, 0.12)
    ell = lambda a, b, rx, ry: ((xx - a) / rx) ** 2 + ((yy - b) / ry) ** 2 < 1
    corpo = ell(x + 8, B - 14, 46, 17) | ell(x + 34, B - 13, 24, 16) | ell(x - 26, B - 13, 22, 14)
    corpo &= yy <= B + 1
    testa = ell(x - 48, B - 10, 15, 10) | t.masc((x - 72, B - 7), (x - 54, B - 14), (x - 50, B - 1), (x - 70, B + 1)) | ell(x - 69, B - 4, 5, 5)
    zampa = t.masc((x - 66, B + 2), (x - 66, B - 3), (x - 20, B - 8), (x - 16, B + 2)) | ell(x - 66, B, 5, 3)
    dietro = ell(x + 30, B - 8, 19, 12) & (yy <= B + 1) | ell(x + 14, B - 1, 13, 3.6)
    coda = ell(x + 46, B - 3, 20, 6) & ~ell(x + 42, B - 9, 17, 7)
    def con(m, tono):
        s = np.pad(m, 1)
        t.tinta((s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]) & ~m, NERO)
        pelo(m, tono)
    con(corpo, 7.0 + np.clip((B - 16 - yy) / 7, -1.6, 1.6) + (xx - x) / 45)
    pelo(corpo & (yy < B - 19 + 3 * np.sin(xx * 0.4)) & (xx > x - 30), 3.6 + (xx - x) / 40)          # la sella scura
    con(dietro, 7.6 + np.clip((B - 9 - yy) / 6, -1.5, 1.6)), con(coda, 5.6), con(zampa, 8.2), con(testa, 8.0 + np.clip((B - 10 - yy) / 5, -1.4, 1.4))
    orec = t.masc((x - 48, B - 19), (x - 38, B - 17), (x - 33, B - 3), (x - 40, B - 1), (x - 47, B - 9))
    con(orec, 4.0), t.l(x - 38, B - 17, x - 33, B - 4, c(TERRA, 9))
    t.o(x - 73, B - 6, 2.6, NERO, 2), t.r(x - 73, B - 7, 2, 1, c(CROMO, 9)), t.d.arc([x - 61, B - 14, x - 53, B - 7], 20, 160, fill=NERO), t.l(x - 71, B - 2, x - 60, B - 1, c(TERRA, 2)), t.r(x - 62, B - 5, 1, 1, c(TERRA, 3)), t.r(x - 65, B - 6, 1, 1, c(TERRA, 3))
    t.d.arc([x - 40, B - 24, x - 22, B + 4], 100, 262, fill=NERO, width=5), t.d.arc([x - 39, B - 23, x - 23, B + 3], 102, 260, fill=c(LUCI, 3), width=3), t.o(x - 38, B - 1, 2.4, c(PAGLIA, 12))
    for q in (-62, -58, 8, 14):
        t.r(x + q, B, 1, 3, c(TERRA, 2))
    t.r(x + 2, B - 31, 26, 1, c(PAGLIA, 11)), t.r(x + 30, B - 29, 16, 1, c(PAGLIA, 12)), t.l(x + 46, B - 28, x + 57, B - 16, c(PAGLIA, 12))
    for i, (dx, dy, d) in enumerate(((-66, -28, 0), (-57, -40, 0), (-62, -68, 1))):
        t.testo("Z", x + dx, B + dy, c(NEUTRO, 14 - i), d, False, 0, c(ASFALTO, 2))


def demolitore():
    t = Scena(fondo=c(TERRA, 3))
    r = np.random.default_rng(43)
    sole = 716
    tramonto(t, sole)
    ciminiere(t, r)
    # il terreno: terra nera d'olio, ruggine, ghiaia, pezzi di ferro
    suolo = yy >= ORIZZONTE + 2
    n = trama(MX, MZ, 1.6, 51) * 0.40 + trama(MX, MZ, 0.36, 52) * 0.35 + trama(MX, MZ, 0.07, 53) * 0.25
    t.stendi(suolo, TERRA, 3.3 + 3.6 * (n - 0.5) + 1.6 * np.clip(1 - np.abs(xx - 700) / 420, 0, 1), 1, 0.13)
    olio = trama(MX, MZ, 1.1, 54) * 0.7 + trama(MX, MZ, 0.25, 55) * 0.3
    t.stendi(suolo & (olio > 0.60), ASFALTO, 3.4 + 5 * (n - 0.5), 1, 0.12)
    # le pile in fondo
    F = [(CIPRESSO, 6), (PAGLIA, 6), (NUVOLE, 6), (MARE, 5), (TERRA, 5), (VERDE, 6), (NEUTRO, 7), (CIELO, 5), (MARE, 7)]
    k = 0
    for x, base, m, quante in ((520, 236, 20, 3), (600, 238, 20, 2), (788, 238, 21, 3), (890, 237, 20, 2), (958, 240, 22, 3)):
        pila(t, x, base, m, [(*F[(k + j * 2) % 9], (k + j) % 4, 1 if (k + j) % 2 else -1, False) for j in range(quante)], 200 + k)
        k += 1
    t.buio(np.where((yy > 150) & (yy < 240) & (xx > 440) & ((xx < 650) | (xx > 740)) & ~np.isin(t.arr() // 16, (LUCI,)) & (non_cielo(t)), 0.2, 0))
    gru(t, 640, 256)
    for x, base, m, strati in ((398, 252, 33, ((TERRA, 5, 1, 1, False), (MARE, 7, 2, -1, True))), (560, 258, 38, ((NEUTRO, 7, 0, -1, False), (LUCI, 2, 3, 1, False)))):
        t.appoggia(x, base + 1, 2.4 * m, 3)
        pila(t, x, base, m, strati, int(x))
    # ombre lunghe di tutto quello che sta dietro
    t.getta(284, 262, [(-1.7, 0), (-1.7, 2.1), (-1.9, 2.9), (-1.9, 3.8), (1.9, 3.8), (1.9, 2.9), (1.7, 2.1), (1.7, 0)], 0.8, 0.75)
    t.getta(90, 284, [(-2.6, 0), (-2.4, 3.0), (2.3, 3.0), (2.4, 0)], 0.8, 0.5)
    t.getta(560, 259, [(-2.2, 0), (-2.0, 1.9), (2.0, 1.9), (2.2, 0)], 0.8, 0.9), t.getta(640, 257, [(-1.9, 0), (-1.6, 2.6), (1.8, 2.2), (1.9, 0)], 0.8, 0.9)
    for x in range(738, 960, 74):
        t.getta(x, 263, [(-0.05, 0), (-0.05, 1.9), (0.05, 1.9), (0.05, 0)], 0.6, 1.6)
    t.stendi_ombre(0.4, suolo & (yy > 254))
    f = np.clip(1 - np.abs(xx - 716 - (yy - 262) * 0.3) / (200 + np.maximum(yy - 262, 0) * 1.5), 0, 1) * (yy > 262) * (0.26 * trama(MX * 0.35, MZ, 0.3, 57) + 0.04)
    t.luce(f, (255, 160, 90), 8, True)
    baracca(t, r)
    rete(t, 738, 965, 262, 62)
    t.r(806, 202, 62, 34, NERO), t.r(807, 203, 60, 32, c(PAGLIA, 11)), t.r(807, 203, 60, 1, c(PAGLIA, 14)), t.cornice(809, 205, 56, 28, NERO), t.testo("BEWARE", 837, 209, c(LUCI, 2), 0, True), t.testo("OF DOG", 837, 220, NERO, 0, True)
    for x, y, q in ((752, 224, 7), (884, 214, 8), (902, 236, 7), (930, 218, 7), (778, 238, 6)):          # borchie appese alla rete
        t.o(x, y, q + 1, NERO), t.o(x, y, q, c(CROMO, 9)), t.o(x + 1, y - 1, q * 0.66, c(CROMO, 6)), t.o(x, y, q * 0.34, c(CROMO, 13)), t.d.arc([x - q, y - q, x + q, y + q], -80, 20, fill=c(NUVOLE, 14))
    pozza(t)
    t.appoggia(84, 285, 130, 4), t.stendi_ombre(0.4)
    pila(t, 84, 284, 53, [(NEUTRO, 7, 2, 1, False), (CIPRESSO, 7, 0, -1, True), (PAGLIA, 7, 1, 1, False)], 77)
    ferraglia(t, r)
    return t.arr()


def non_cielo(t):
    """Le pile lontane si riconoscono dal fatto che non sono cielo."""
    a = t.arr()
    return ~np.isin(a // 16, (CIELO, NUVOLE, PAGLIA)) | (yy > 214)


def pozza(t):
    """Una pozza d'acqua e olio: il cielo capovolto e i colori della benzina."""
    n = rumore(LARGA, ALTA, 34, 9) * 0.7 + rumore(LARGA, ALTA, 9, 10) * 0.3
    q = t.arr()
    r = np.random.default_rng(78)
    for x, y, rx, ry in ((610, 344, 92, 8), (250, 338, 60, 5), (704, 296, 44, 4)):
        d = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 + (n - 0.5) * 1.5
        dentro, orlo = d < 0.82, (d >= 0.82) & (d < 1.0)
        v = np.clip((yy - y) / ry * 0.5 + 0.5, 0, 1)          # il cielo capovolto: chiaro in fondo, viola verso chi guarda
        q[dentro] = (CIELO * 16 + gradini(8.0 - 6.2 * v + 2.4 * np.clip(1 - np.abs(xx - 716) / 200, 0, 1) - 1.0, 1, 0.14))[dentro]
        q[orlo] = c(TERRA, 1)
        velo = np.hypot((xx - x + rx * 0.25) / (rx * 0.42), (yy - y - 1) / (ry * 0.62)) + 0.35 * (n - 0.5)          # la benzina, ad anelli
        for a, b, col in ((0.86, 1.0, c(CIPRESSO, 9)), (0.70, 0.86, c(NUVOLE, 8)), (0.56, 0.70, c(PAGLIA, 10)), (0.42, 0.56, c(CIPRESSO, 8))):
            q[dentro & (velo > a) & (velo <= b) & (yy % 2 == 0)] = col
        for _ in range(int(rx / 9)):
            X, Y = int(x + (r.random() - 0.3) * rx * 1.2), int(y + (r.random() - 0.5) * ry)
            if 0 <= X < LARGA - 14 and 0 <= Y < ALTA and dentro[Y, X]:
                q[Y, X : X + int(r.integers(4, 13))] = c(NUVOLE, 13)
    t.metti(q)


def ferraglia(t, r):
    """In primo piano: gomme, un motore, il bidone, borchie, dadi; a destra il cane."""
    for _ in range(330):
        x, y = int(r.integers(LARGA)), int(270 + 94 * r.random())
        s = scala(y)
        q = r.random()
        if q < 0.86:
            t.r(x, y, max(1, s * 0.03), 1, c(TERRA, 8)), t.r(x, y + 1, max(1, s * 0.03), 1, c(TERRA, 0))
        elif q < 0.93:
            t.l(x, y, x + s * 0.06 * (r.random() - 0.3), y - 1, c(CROMO, 7))
        elif q < 0.96:
            t.r(x, y - 1, 4, 3, NERO), t.r(x, y - 1, 3, 2, c(CROMO, 8)), t.r(x + 1, y - 1, 1, 1, c(CROMO, 12))
        else:
            t.r(x, y, max(2, s * 0.04), 1, c(LUCI, 4) if r.random() < 0.5 else c(CIPRESSO, 9))
    t.appoggia(146, 344, 40, 6), t.appoggia(50, 350, 54, 6), t.appoggia(816, 346, 92, 6), t.appoggia(930, 332, 26, 4), t.appoggia(720, 348, 18, 3), t.stendi_ombre(0.4)
    gomme_a_pila(t, 146, 344, 4, 62, 19, 6)
    # il V8 abbandonato: basamento, teste, un collettore, i fori
    x, y = 54, 350
    t.p(NERO, (x - 46, y), (x - 50, y - 26), (x - 36, y - 50), (x - 12, y - 58), (x + 14, y - 58), (x + 38, y - 50), (x + 50, y - 26), (x + 44, y)), t.p(c(TERRA, 3), (x - 43, y - 2), (x - 46, y - 26), (x - 34, y - 46), (x + 36, y - 46), (x + 46, y - 26), (x + 41, y - 2))
    t.p(c(CROMO, 5), (x - 44, y - 28), (x - 33, y - 47), (x - 10, y - 55), (x - 4, y - 38), (x - 26, y - 26)), t.p(c(CROMO, 8), (x + 10, y - 55), (x + 35, y - 47), (x + 46, y - 28), (x + 26, y - 25), (x + 4, y - 38)), t.l(x + 12, y - 55, x + 35, y - 47, c(NUVOLE, 14)), t.l(x + 35, y - 47, x + 46, y - 28, c(TERRA, 12), 2)
    for i in range(4):
        t.o(x - 34 + i * 8, y - 33 - i * 4.4, 3.4, NERO, 4), t.o(x + 34 - i * 8, y - 33 - i * 4.4, 3.4, NERO, 4), t.d.arc([x + 31 - i * 8, y - 37 - i * 4.4, x + 37 - i * 8, y - 29 - i * 4.4], 100, 260, fill=c(CROMO, 12))
    t.o(x, y - 20, 14, NERO), t.o(x, y - 20, 12, c(CROMO, 6)), t.o(x, y - 20, 8, c(TERRA, 4)), t.o(x, y - 20, 3, c(CROMO, 11)), t.r(x - 38, y - 12, 16, 7, c(TERRA, 5)), t.r(x + 22, y - 14, 16, 8, c(TERRA, 6)), t.r(x + 22, y - 14, 16, 1, c(TERRA, 11))
    for i in range(6):
        t.o(x - 40 + i * 16, y - 3, 1.6, c(CROMO, 9))
    # il bidone con i tubi, a destra
    x, y = 930, 332
    for dx, h, ra, to in ((-9, 104, CROMO, 8), (0, 92, TERRA, 7), (8, 112, CROMO, 10), (-3, 84, LUCI, 3)):
        t.l(x + dx, y - 50, x + dx * 1.7, y - h, NERO, 5), t.l(x + dx, y - 50, x + dx * 1.7, y - h, c(ra, to), 3), t.l(x + dx + 1, y - 50, x + dx * 1.7 + 1, y - h, c(ra, min(15, to + 3)) if ra != LUCI else c(LUCI, 5))
    t.r(x - 23, y - 62, 47, 62, NERO), t.o(x, y, 23, NERO, 4)
    for i in range(45):
        q = i / 44
        t.r(x - 22 + i, y - 61, 1, 61 + 3 * (1 - (2 * q - 1) ** 2) ** 0.5, c(MARE, 3 if q < 0.15 else 5 if q < 0.45 else 7 if q < 0.7 else 9)) if q < 0.86 else t.r(x - 22 + i, y - 61, 1, 61 + 3 * (1 - (2 * q - 1) ** 2) ** 0.5, c(TERRA, 11))
    ru = t.riq(x - 22, y - 60, 45, 62) & (rumore(LARGA, ALTA, 8, 97) * 0.6 + rumore(LARGA, ALTA, 3, 98) * 0.4 > 0.56)
    t.stendi(ru, TERRA, 4 + 5 * rumore(LARGA, ALTA, 4, 99) + (xx - x) / 14, 1)
    for q in (0, 21, 41, 58):
        t.r(x - 22, y - 61 + q, 45, 2, c(MARE, 9)), t.r(x - 22, y - 59 + q, 45, 1, NERO)
    t.o(x, y - 61, 22, NERO, 4)
    # una borchia per terra, un paraurti, una chiave dimenticata
    t.o(720, 346, 15, NERO, 5), t.o(720, 345, 14, c(CROMO, 10), 4), t.o(720, 345, 9, c(CROMO, 6), 2.6), t.o(721, 344, 4, c(CROMO, 13), 1.4), t.d.arc([706, 341, 734, 349], -60, 20, fill=c(NUVOLE, 14))
    cane(t, 822, 345)


# ------------------------------------------------------------------------------------------------------------------------- 5. la vetrina

def mischia(t, sopra, alfa, passi=6):
    """Posa una seconda immagine in trasparenza, a gradini: serve per vetri e riflessi. Dove `sopra` è zero non cambia niente."""
    q = t.arr()
    liv = np.where(sopra > 0, gradini(np.clip(np.broadcast_to(alfa, q.shape), 0, 1) * passi, 1, 0.12), 0)
    chiave = q.astype(np.int64) * 65536 + sopra.astype(np.int64) * 256 + liv
    unici, inv = np.unique(chiave, return_inverse=True)
    a, b, f = unici >> 16, (unici >> 8) & 255, (unici & 255)[:, None] / passi
    col = np.where(unici & 255, vicino(PAL[a] * (1 - f) + PAL[b] * f), a)
    t.metti(col[inv].reshape(q.shape))


def con_riflesso(t, disegna, base, forza=0.42, alta=110):
    """Disegna una cosa su una tavola a parte, ne stende il riflesso sul pavimento lucido e poi la posa."""
    s = Scena(fondo=0)
    disegna(s)
    a = s.arr()
    f = np.zeros_like(a)
    n = min(alta, ALTA - base)
    for j in range(n):
        su = base - 1 - j
        if su >= 0:
            f[base + j] = np.roll(a[su], (0, 0, 1, 0, -1)[j % 5] if j > 4 else 0)
    mischia(t, f, forza * np.clip(1 - (yy - base) / alta, 0, 1))
    t.posa(a, 0, 0)


def foglia(t, x, y, an, l, w, rampa, tono, vena=True):
    """Una foglia carnosa: metà in ombra, metà in luce, la nervatura."""
    d, n = (cos(an), -sin(an)), (sin(an), cos(an))
    P = lambda q, k: (x + d[0] * l * q + n[0] * w * k, y + d[1] * l * q + n[1] * w * k + 0.10 * l * q * q)
    su, giu = [(0, 0), (0.22, 0.42), (0.5, 0.52), (0.8, 0.30), (1, 0)], [(0, 0), (0.22, -0.42), (0.5, -0.52), (0.8, -0.30), (1, 0)]
    chiara = 1 if n[0] - n[1] > 0 else -1
    grande = [P(q * 1.06 - 0.02, k * 1.22) for q, k in su] + [P(q * 1.06 - 0.02, k * 1.22) for q, k in reversed(giu)]
    t.p(NERO, *grande)
    t.p(c(rampa, tono + (2.4 if chiara > 0 else -0.6)), *[P(*u) for u in su]), t.p(c(rampa, tono + (-0.6 if chiara > 0 else 2.4)), *[P(*u) for u in giu])
    if vena:
        t.l(*P(0, 0), *P(0.94, 0), c(rampa, tono + 4))


def vaso(t, x, y, w, h, zampe=True):
    """Il vaso bianco a cilindro sul trespolo di legno."""
    if zampe:
        for a in (-0.42, 0.42):
            t.l(x + a * w, y - h * 0.7, x + a * w * 1.25, y, NERO, 5), t.l(x + a * w, y - h * 0.7, x + a * w * 1.25, y - 1, c(TERRA, 6 if a < 0 else 9), 3)
        t.r(x - w * 0.5, y - h * 0.42, w, 4, NERO), t.r(x - w * 0.5, y - h * 0.42, w, 2, c(TERRA, 7))
    b = y - (h * 0.42 if zampe else 0)
    t.r(x - w / 2 - 1, b - h * 0.62 - 1, w + 2, h * 0.62 + 1, NERO), t.o(x, b, w / 2 + 1, NERO, 3)
    for i in range(int(w)):
        q = i / w
        t.r(x - w / 2 + i, b - h * 0.62, 1, h * 0.62 + 2.4 * (1 - (2 * q - 1) ** 2) ** 0.5, c(NEUTRO, 8 if q < 0.18 else 10 if q < 0.45 else 11 if q < 0.7 else 12) if q < 0.86 else c(NUVOLE, 14))
    t.r(x - w / 2, b - h * 0.62, w, 2, c(NEUTRO, 13)), t.r(x - w / 2 + 2, b - h * 0.62 - 1, w - 4, 2, c(TERRA, 1))
    return b - h * 0.62


def ficus(t, x, y, k, seme):
    r = np.random.default_rng(seme)
    su = vaso(t, x, y, 34 * k, 50 * k)
    for a, h in ((-7, 92), (4, 118), (10, 74)):
        t.l(x + a * 0.3 * k, su, x + a * k, su - h * k, c(TERRA, 3), 3), t.l(x + a * 0.3 * k + 1, su, x + a * k + 1, su - h * k, c(TERRA, 7))
        for i in range(int(h / 9)):
            q = 0.18 + 0.82 * i / (h / 9)
            lato = 1 if i % 2 else -1
            an = pi / 2 - lato * (1.15 - 0.55 * q + 0.3 * r.random())
            foglia(t, x + a * (0.3 + 0.7 * q) * k, su - h * q * k, an, (30 - 8 * q + 6 * r.random()) * k, (13 - 3 * q) * k, CIPRESSO if lato < 0 or i % 3 == 0 else VERDE, 4.4 + 2.0 * r.random() + (1.0 if lato > 0 else 0))
        foglia(t, x + a * k, su - h * k, pi / 2 + 0.1 * a / 7, 20 * k, 6 * k, VERDE, 7)


def mostera(t, x, y, k, seme):
    """La pianta dalle foglie bucate."""
    r = np.random.default_rng(seme)
    su = vaso(t, x, y, 46 * k, 46 * k, False)
    foglie = [(-58, 62, 2.6, 34), (56, 58, 0.5, 34), (-38, 96, 2.2, 38), (40, 100, 0.95, 38), (-66, 26, 3.0, 28), (62, 22, 0.1, 28), (2, 122, 1.62, 40), (-14, 52, 1.95, 34), (20, 56, 1.15, 34)]
    for dx, h, an, l in foglie:
        t.d.line([(round(x + dx * 0.08 * k), round(su)), (round(x + dx * 0.4 * k), round(su - h * 0.75 * k)), (round(x + dx * k * 0.8), round(su - h * k))], fill=c(VERDE, 6), width=2)
    for dx, h, an, l in foglie:
        X, Y = x + dx * 0.8 * k, su - h * k
        L, W = l * k, l * 0.92 * k
        d, n = (cos(an), -sin(an)), (sin(an), cos(an))
        P = lambda q, v: (X + d[0] * L * (q - 0.25) + n[0] * W * v, Y + d[1] * L * (q - 0.25) + n[1] * W * v + 0.12 * L * q * q)
        ra, to = (VERDE, 5.4) if dx > 0 else (CIPRESSO, 4.6)
        to += 1.4 * r.random()
        for lato in (1, -1):
            for j, (q0, q1, largo) in enumerate(((-0.10, 0.22, 0.40), (0.14, 0.40, 0.52), (0.34, 0.60, 0.50), (0.54, 0.78, 0.40), (0.72, 1.06, 0.22))):
                pol = [P(q0 + 0.10, 0), P(q0, lato * largo * 0.8), P((q0 + q1) / 2 - 0.02, lato * largo), P(q1 - 0.02, lato * largo * 0.86), P(q1 + 0.06, 0)]
                cx, cy = sum(u[0] for u in pol) / 5, sum(u[1] for u in pol) / 5
                t.p(NERO, *[(cx + (u - cx) * 1.22, cy + (v - cy) * 1.22) for u, v in pol]), t.p(c(ra, to + (2.4 if lato * n[0] - lato * n[1] > 0 else 0) + (j % 2) * 0.7), *pol)
        t.l(*P(-0.05, 0), *P(1.0, 0), c(ra, to + 5))


def sansevieria(t, x, y, k, seme):
    r = np.random.default_rng(seme)
    su = vaso(t, x, y, 30 * k, 30 * k, False)
    for i in range(11):
        a = (i / 10 - 0.5) * 2
        h, w = (62 - 22 * abs(a) + 12 * r.random()) * k, 4.2 * k
        X0, X1 = x + a * 11 * k, x + a * 25 * k
        t.p(NERO, (X0 - w * 0.7 - 1, su), ((X0 + X1) / 2 - w - 1, su - h * 0.5), (X1, su - h - 2), ((X0 + X1) / 2 + w + 1, su - h * 0.5), (X0 + w * 0.7 + 1, su))
        t.p(c(PAGLIA, 11 if a > 0 else 9), (X0 - w * 0.7, su), ((X0 + X1) / 2 - w, su - h * 0.5), (X1, su - h), ((X0 + X1) / 2 + w, su - h * 0.5), (X0 + w * 0.7, su))
        t.p(c(CIPRESSO, 6 if a < 0.2 else 8), (X0 - w * 0.4, su), ((X0 + X1) / 2 - w * 0.6, su - h * 0.5), (X1, su - h + 4), ((X0 + X1) / 2 + w * 0.6, su - h * 0.5), (X0 + w * 0.4, su))
        for j in range(4):
            q = 0.15 + j * 0.2
            t.r(X0 + (X1 - X0) * q - w * 0.4, su - h * q, w * 0.9, 1, c(CIPRESSO, 3))


def passante(t, x, y, m, rampa, tono, seme, tipo, verso):
    """Un'auto che passa in strada: la stessa sagoma generica dello sfascio, ma sana e con le ruote."""
    f = carcassa(m, rampa, tono, seme, tipo, verso, 1.0, 9.0)
    a = f.arr()
    t.posa(a, x - f.ax, y - f.ay - 0.28 * m)
    for q in (-1.46, 1.42):
        X, Y = x + verso * q * m, y - 0.32 * m
        t.o(X, Y, 0.34 * m, NERO), t.o(X, Y, 0.20 * m, c(CROMO, 9)), t.o(X, Y, 0.09 * m, c(CROMO, 13))


def fuori_strada(t, r, sole):
    """Quello che si vede dalla vetrina: il corso al tramonto, le botteghe di fronte, chi passa."""
    tramonto(t, sole)
    citta(t, r, 180, 640, ORIZZONTE + 2, 70), citta(t, r, 780, 950, ORIZZONTE + 2, 40)
    b = 226
    for x, m, seme, alta, st in ((250, 14, 41, 11, 0.5), (456, 13, 23, 12, -0.6), (672, 14, 57, 11.5, 0.6), (778, 13, 5, 11, -0.4), (905, 15, 63, 11, 0.4)):
        t.cosa(palma(m, seme, alta, st), x, b)
    t.r(0, 218, LARGA, 40, c(ASFALTO, 3))
    # le botteghe: facciate basse, tende, vetrine accese e insegne inventate
    for x, w, h, ra, to, nome, col, tenda in ((204, 62, 40, NUVOLE, 4, "DINER", (LUCI, 5), (LUCI, 3)), (266, 58, 52, CIPRESSO, 5, "SHOES", (PAGLIA, 12), (CIPRESSO, 9)), (344, 70, 36, TERRA, 4, "RECORDS", (SISTEMA, 12), (PAGLIA, 10)), (468, 64, 48, NUVOLE, 3, "HOTEL", (NUVOLE, 11), (NUVOLE, 9)), (534, 52, 40, TERRA, 3, "BANK", (PAGLIA, 12), (NEUTRO, 9)), (588, 68, 36, CIPRESSO, 4, "SURF SHOP", (SISTEMA, 12), (LUCI, 5))):
        t.r(x, b - h, w, h, NERO), t.r(x + 1, b - h + 1, w - 2, h - 1, c(ra, to)), t.r(x + 1, b - h + 1, w - 2, 1, c(NUVOLE, 12)), t.r(x + w - 2, b - h + 1, 1, h - 1, c(TERRA, 11))
        for i in range(int((w - 10) / 14)):
            if h > 44:
                t.r(x + 6 + i * 14, b - h + 20, 8, 8, NERO), t.r(x + 7 + i * 14, b - h + 21, 6, 6, c(PAGLIA, 12) if (i + x) % 3 else c(VETRO, 5))
        t.r(x + 4, b - 18, w - 8, 15, NERO), t.r(x + 5, b - 17, w - 10, 13, c(PAGLIA, 11)), t.r(x + 5, b - 8, w - 10, 4, c(PAGLIA, 9))
        for i in range(4):
            t.r(x + 9 + i * (w - 18) / 4, b - 12 + i % 2 * 2, 4, 8, c(*[(LUCI, 3), (CIPRESSO, 6), (TERRA, 4), (MARE, 5)][i]))
        t.r(x + w * 0.5 - 1, b - 18, 2, 18, NERO)
        for i in range(int(w / 6)):
            t.r(x + 2 + i * 6, b - 22, 6, 5, c(*tenda) if i % 2 else c(NEUTRO, 12))
        t.r(x + 3, b - h + 5, w - 6, 11, NERO), t.testo(nome, x + w / 2, b - h + 7, c(*col), 0, True)
    t.cosa(distributore(9, 0), 838, b)
    t.r(0, b, LARGA, 3, c(NEUTRO, 6)), t.r(0, b, LARGA, 1, c(NUVOLE, 11)), t.r(0, b + 3, LARGA, 1, NERO)
    for x in range(0, LARGA, 30):
        t.r(x, 236, 15, 1, c(PAGLIA, 11))
    for i in range(150):          # il sole sull'asfalto
        y = int(r.integers(b + 4, 252))
        t.r(sole + r.normal() * (22 + (y - b) * 1.6), y, r.integers(3, 14), 1, c(CIELO, 9 + 3 * r.random()))
    passante(t, 560, 238, 20, PAGLIA, 8, 31, 0, 1), passante(t, 300, 243, 24, LUCI, 2, 32, 1, -1)
    t.r(0, 247, LARGA, 16, c(NEUTRO, 6)), t.r(0, 247, LARGA, 1, c(NUVOLE, 12)), t.r(0, 248, LARGA, 2, c(NEUTRO, 4))
    for x in range(-20, LARGA, 58):
        t.l(480 + (x - 480) * 0.86, 250, x, 262, c(NEUTRO, 4))
    t.cosa(lampione(24, 0), 412, 252)
    t.r(664, 226, 7, 26, NERO), t.r(665, 227, 5, 24, c(LUCI, 2)), t.o(667, 226, 4, c(LUCI, 3)), t.r(661, 233, 13, 4, c(LUCI, 2)), t.r(669, 227, 1, 24, c(LUCI, 5))          # l'idrante


def vetrata(t, x0, x1, su, giu):
    """Il telaio di alluminio, le scritte dorate viste da dentro, i riflessi della sala sul vetro."""
    ante = [x0 + (x1 - x0) * i / 6 for i in range(7)]
    luce = np.zeros((ALTA, LARGA))
    for a, b in zip(ante, ante[1:]):          # un velo obliquo su ogni lastra
        for q, w in ((0.16, 15), (0.34, 6)):
            X = a + (b - a) * q
            luce[t.masc((X + 62, su), (X + 62 + w, su), (X - 20 + w, giu), (X - 20, giu)) & t.riq(a, su, b - a, giu - su)] = 0.16
    t.luce(luce, (190, 200, 235), 6)
    Y = 90          # da dentro si legge al contrario, e le due parole si scambiano il posto
    for parola, cx in (("MOTORS", (ante[1] + ante[2]) / 2), ("HARBOR", (ante[2] + ante[3]) / 2)):
        a = lettere(parola, 1)[:, ::-1]
        X = round(cx - a.shape[1] / 2)
        for dx, dy, col in ((-1, 0, NERO), (1, 0, NERO), (0, 1, NERO), (0, -1, NERO), (0, 0, c(PAGLIA, 11))):
            t.posa(np.where(a, col, 0).astype(np.uint8), X + dx, Y + dy)
        t.posa(np.where(a & (np.arange(a.shape[0])[:, None] < 6), c(PAGLIA, 13), 0).astype(np.uint8), X, Y)
        for y, l in ((Y - 7, 50), (Y + 20, 50), (Y + 23, 38)):
            t.r(cx - l, y, 2 * l, 1, c(PAGLIA, 11 if y != Y + 23 else 9))
    for x in ante:
        t.r(x - 4, su, 9, giu - su, NERO), t.r(x - 3, su, 7, giu - su, c(CROMO, 6)), t.r(x - 3, su, 2, giu - su, c(CROMO, 8)), t.r(x + 2, su, 2, giu - su, c(NUVOLE, 13))
    t.r(x0 - 4, 64, x1 - x0 + 8, 5, NERO), t.r(x0 - 4, 65, x1 - x0 + 8, 3, c(CROMO, 7)), t.r(x0 - 4, 65, x1 - x0 + 8, 1, c(NUVOLE, 12))
    # il davanzale di marmo
    t.r(x0 - 4, giu - 1, x1 - x0 + 8, 12, NERO), t.r(x0 - 4, giu, x1 - x0 + 8, 10, c(NEUTRO, 6)), t.r(x0 - 4, giu, x1 - x0 + 8, 2, c(NUVOLE, 14)), t.r(x0 - 4, giu + 2, x1 - x0 + 8, 1, c(NEUTRO, 9))
    r = np.random.default_rng(9)
    for _ in range(60):
        x, y = x0 + r.random() * (x1 - x0 - 20), giu + 3 + r.random() * 6
        t.l(x, y, x + 6 + 9 * r.random(), y + r.integers(-1, 2), c(NEUTRO, 8 if r.random() < 0.6 else 5))


def cielo_sala(t):
    """Il soffitto: pannelli in fuga, faretti a incasso, la gola luminosa lungo la vetrata."""
    t.r(0, 0, LARGA, 40, c(NEUTRO, 6))
    t.stendi(t.riq(0, 0, LARGA, 34), NEUTRO, 6.2 + (34 - yy) / 40 + 1.0 * (rumore(LARGA, ALTA, 40, 15) - 0.5), 1, 0.12)
    for k in range(-16, 17):
        t.l(480 + k * 62, 34, 480 + k * 62 * 214 / 180, 0, c(NEUTRO, 4)), t.l(481 + k * 62, 34, 481 + k * 62 * 214 / 180, 0, c(NEUTRO, 8))
    for y in (9, 22):
        t.r(0, y, LARGA, 1, c(NEUTRO, 4)), t.r(0, y + 1, LARGA, 1, c(NEUTRO, 8))
    f = []
    for j, y in enumerate((5, 16, 28)):
        z = (214 - y) / 180
        for k in range(-8, 9):
            x = 480 + (k + 0.5) * 124 * z
            t.o(x, y, 11 - j * 2, NERO, 2.4), t.o(x, y, 9 - j * 2, c(LUCI, 13), 1.6), t.o(x, y, 6 - j, c(LUCI, 15), 1)
            f.append((x, y))
    lucciole(t, f, (255, 220, 160), 9, 0.24)
    t.r(0, 34, LARGA, 8, NERO), t.r(0, 35, LARGA, 5, c(TERRA, 5)), t.r(0, 35, LARGA, 1, c(TERRA, 10)), t.r(0, 40, LARGA, 2, c(LUCI, 14)), t.r(0, 42, LARGA, 1, c(PAGLIA, 10))


def globi(t):
    """I globi di vetro soffiato, uno per lastra, e il lampadario a raggi sulla scrivania."""
    for x, y, q, ra in ((342, 62, 13, PAGLIA), (466, 54, 13, TERRA), (590, 62, 13, PAGLIA), (714, 54, 13, TERRA)):
        t.r(x, 30, 1, y - q - 32, NERO), t.r(x - 3, y - q - 5, 7, 6, NERO), t.r(x - 2, y - q - 4, 5, 4, c(PAGLIA, 10)), t.r(x + 1, y - q - 4, 1, 4, c(PAGLIA, 14))
        t.o(x, y, q + 1, NERO), t.o(x, y, q, c(ra, 9)), t.o(x + 1, y + 1, q - 3, c(ra, 11)), t.o(x + 1, y + 2, q - 6, c(ra, 13 if ra == PAGLIA else 14)), t.o(x + 1, y + 3, q - 9, c(LUCI, 15)), t.d.arc([x - q + 3, y - q + 3, x + q - 3, y + q - 3], 190, 250, fill=c(NEUTRO, 15))
        t.alone(x, y, 44, 0.30, (255, 190, 110), 44, 3)
    X, Y = 104, 74
    t.r(X, 30, 1, Y - 34, NERO)
    punti = []
    for i in range(18):
        a, l = i * 2 * pi / 18 + 0.1, (24, 34, 29)[i % 3]
        u, v = X + l * cos(a), Y + l * sin(a) * 0.86
        t.l(X, Y, u, v, c(PAGLIA, 8 if cos(a) < 0 else 11)), punti.append((u, v))
    t.o(X, Y, 7, NERO), t.o(X, Y, 6, c(PAGLIA, 9)), t.o(X + 2, Y - 2, 2.4, c(PAGLIA, 14))
    for u, v in punti:
        t.o(u, v, 2.6, NERO), t.o(u, v, 1.8, c(LUCI, 15))
    t.alone(X, Y, 62, 0.42, (255, 204, 130), 54, 4)


def parete_pannelli(t):
    """La parete di noce a sinistra: la cartella dei colori, il manifesto del motore, la mensola dei trofei."""
    x1, b = 206, 262
    assi(t, t.riq(0, 42, x1, b - 42), xx, 17, TERRA, 4.2, 101, 1.1, 1.8)
    t.r(x1 - 5, 42, 7, b - 42, NERO), t.r(x1 - 4, 42, 4, b - 42, c(CROMO, 7)), t.r(x1 - 1, 42, 2, b - 42, c(NUVOLE, 13)), t.r(0, b - 12, x1 - 5, 12, c(TERRA, 1)), t.r(0, b - 12, x1 - 5, 1, c(TERRA, 6))
    f = np.where((xx < x1 - 5) & (yy > 42) & (yy < b), np.clip(1 - np.abs((xx - 104) / 120), 0, 1) * np.clip(1 - (yy - 60) / 170, 0, 1), 0)
    t.luce(f * 0.42, (255, 180, 100), 5)
    # la cartella dei colori: gocce di smalto in file, senza nomi
    x, y, w, h = 14, 112, 78, 92
    t.r(x - 3, y - 3, w + 6, h + 6, NERO), t.r(x - 2, y - 2, w + 4, h + 4, c(CROMO, 9)), t.r(x + w, y - 2, 2, h + 4, c(NUVOLE, 14)), t.r(x, y, w, h, c(NEUTRO, 12)), t.r(x, y, w, 15, c(MARE, 3)), t.testo("COLORS", x + w / 2, y + 4, c(NEUTRO, 14), 0, True)
    tinte = [(LUCI, 2), (LUCI, 4), (PAGLIA, 9), (PAGLIA, 12), (VERDE, 6), (VERDE, 9), (CIPRESSO, 5), (CIPRESSO, 9), (MARE, 4), (MARE, 8), (CIELO, 3), (NUVOLE, 9), (TERRA, 3), (TERRA, 8), (ASFALTO, 2), (NEUTRO, 9)]
    for i, (ra, to) in enumerate(tinte):
        X, Y = x + 6 + (i % 4) * 17, y + 21 + (i // 4) * 17
        t.r(X - 1, Y - 1, 16, 13, NERO), t.r(X, Y, 14, 11, c(ra, to)), t.r(X, Y, 14, 2, c(ra, min(15, to + 2)) if ra != LUCI else c(LUCI, 5)), t.l(X + 8, Y + 9, X + 12, Y + 3, c(NEUTRO, 14)), t.r(X, Y + 10, 14, 1, c(ra, max(0, to - 2)))
    # il manifesto: un V8 in spaccato, disegno tecnico bianco su blu
    x, y, w, h = 108, 118, 80, 78
    t.r(x - 3, y - 3, w + 6, h + 6, NERO), t.r(x - 2, y - 2, w + 4, h + 4, c(TERRA, 7)), t.r(x + w, y - 2, 2, h + 4, c(PAGLIA, 12)), t.r(x, y, w, h, c(MARE, 2)), t.cornice(x + 3, y + 3, w - 6, h - 6, c(MARE, 6))
    for i in range(9, w - 6, 9):
        t.r(x + i, y + 4, 1, h - 8, c(MARE, 3))
    for i in range(9, h - 6, 9):
        t.r(x + 4, y + i, w - 8, 1, c(MARE, 3))
    cx, cy, col = x + w / 2, y + 45, c(MARE, 12)
    t.anello(cx, cy + 6, 9, col), t.anello(cx, cy + 6, 4, col), t.p(c(MARE, 4), (cx - 18, cy + 18), (cx + 18, cy + 18), (cx + 14, cy - 4), (cx - 14, cy - 4)), t.anello(cx, cy + 6, 9, col), t.anello(cx, cy + 6, 3, c(LUCI, 5))
    for v in (-1, 1):
        t.d.line([(cx + v * 6, cy - 4), (cx + v * 22, cy - 24), (cx + v * 32, cy - 14), (cx + v * 15, cy + 6)], fill=col), t.d.line([(cx + v * 24, cy - 27), (cx + v * 35, cy - 16)], fill=col, width=2), t.r(cx + v * 18 - 4, cy - 14, 8, 6, c(LUCI, 5) if v > 0 else c(PAGLIA, 11)), t.l(cx + v * 18, cy - 9, cx + v * 2, cy + 6, col)
    t.r(cx - 12, cy - 32, 24, 5, col), t.r(cx - 4, cy - 27, 8, 10, c(MARE, 9)), t.l(cx - 18, cy + 18, cx + 18, cy + 18, col)
    for i in range(3):
        t.r(x + 8, y + h - 12 + i * 3, 22 - i * 5, 1, c(MARE, 9)), t.r(x + w - 26, y + h - 12 + i * 3, 18 - i * 4, 1, c(MARE, 9))


def scrivania(t):
    """La scrivania di chi vende: noce, gambe a spillo, lampada, telefono, un modellino."""
    y = 302
    # la poltroncina dietro
    t.p(NERO, (38, 214), (76, 212), (82, 258), (34, 258)), t.p(c(LUCI, 2), (40, 216), (74, 214), (79, 256), (37, 256)), t.p(c(LUCI, 1), (40, 216), (50, 215), (48, 256), (37, 256)), t.l(41, 216, 74, 214, c(LUCI, 5)), t.l(75, 216, 80, 256, c(LUCI, 5))
    for i in range(3):
        t.r(50 + i * 9, 226, 2, 2, c(LUCI, 0)), t.r(49 + i * 9, 240, 2, 2, c(LUCI, 0))
    # il piano e i cassetti
    t.p(NERO, (4, 244), (188, 244), (198, 258), (-4, 258), (-4, 252)), t.p(c(TERRA, 8), (4, 246), (187, 246), (195, 256), (-4, 256)), t.r(-4, 256, 200, 5, NERO), t.r(-4, 256, 199, 4, c(TERRA, 5)), t.r(-4, 256, 199, 1, c(PAGLIA, 11))
    for i in range(26):
        q = i / 26
        t.l(4 + 180 * q, 247 + (i * 3) % 8, 24 + 180 * q, 247 + (i * 3) % 8, c(TERRA, 6 if i % 2 else 10))
    for X in (6, 128):
        t.r(X, 260, 58, 27, NERO), t.r(X + 1, 260, 56, 26, c(TERRA, 4)), t.r(X + 55, 260, 2, 26, c(TERRA, 10))
        for i in range(2):
            t.r(X + 3, 262 + i * 12, 50, 10, c(TERRA, 6)), t.r(X + 3, 262 + i * 12, 50, 1, c(TERRA, 9)), t.r(X + 22, 266 + i * 12, 12, 2, c(PAGLIA, 12)), t.r(X + 22, 268 + i * 12, 12, 1, c(TERRA, 1))
    t.r(64, 260, 64, 12, NERO), t.r(64, 261, 64, 10, c(TERRA, 3))
    for a, b in ((12, 8), (56, 60), (134, 130), (180, 186)):
        t.l(a, 286, b, y, NERO, 4), t.l(a, 286, b, y - 1, c(PAGLIA, 7), 2), t.r(b - 2, y - 3, 4, 3, c(PAGLIA, 12))
    # sopra: lampada, telefono, carte, targhetta, modellino
    t.o(24, 247, 10, NERO, 3), t.o(24, 246, 9, c(CROMO, 7), 2), t.l(24, 245, 30, 222, c(CROMO, 9), 2), t.p(NERO, (14, 224), (24, 208), (38, 208), (48, 224)), t.p(c(CIPRESSO, 6), (16, 223), (25, 210), (37, 210), (46, 223)), t.p(c(CIPRESSO, 10), (32, 210), (37, 210), (46, 223), (36, 223)), t.r(16, 223, 31, 2, c(LUCI, 15))
    t.p(NERO, (58, 250), (62, 238), (82, 238), (87, 250)), t.p(c(ASFALTO, 3), (60, 249), (63, 240), (81, 240), (85, 249)), t.o(72, 244, 5, c(NEUTRO, 11), 3), t.o(72, 244, 2, c(ASFALTO, 3), 1), t.d.line([(60, 240), (59, 234), (64, 232), (80, 232), (86, 234), (85, 240)], fill=NERO, width=4), t.l(63, 232, 82, 232, c(ASFALTO, 9))
    t.p(NERO, (94, 252), (98, 246), (124, 246), (122, 253)), t.p(c(NEUTRO, 13), (96, 251), (99, 247), (122, 247), (120, 252)), t.l(102, 248, 118, 248, c(NEUTRO, 8)), t.l(101, 250, 114, 250, c(NEUTRO, 8)), t.l(112, 252, 128, 245, c(LUCI, 3), 2)
    t.r(134, 248, 44, 5, NERO), t.r(135, 249, 42, 3, c(TERRA, 3)), t.p(NERO, (136, 247), (137, 241), (145, 239), (150, 233), (164, 233), (169, 239), (177, 241), (177, 247)), t.p(c(CIPRESSO, 9), (138, 246), (139, 242), (146, 240), (151, 235), (163, 235), (168, 240), (175, 242), (175, 246)), t.p(c(VETRO, 4), (148, 240), (152, 236), (162, 236), (166, 240)), t.l(151, 234, 163, 234, c(NUVOLE, 14)), t.o(145, 247, 3, NERO), t.o(168, 247, 3, NERO), t.o(145, 247, 1, c(CROMO, 12)), t.o(168, 247, 1, c(CROMO, 12)), t.r(139, 243, 37, 1, c(CROMO, 13))


def cavaliere(t, x, y):
    """Il cartello sul treppiede: la sagoma di un'auto senza nome e righe di testo finte."""
    for a, b in ((-24, -32), (24, 32)):
        t.l(x + a, y - 104, x + b, y, NERO, 5), t.l(x + a, y - 104, x + b, y - 1, c(TERRA, 7 if a < 0 else 10), 3)
    t.r(x - 35, y - 100, 70, 74, NERO), t.r(x - 34, y - 99, 68, 72, c(NEUTRO, 12)), t.r(x + 32, y - 99, 2, 72, c(NUVOLE, 14)), t.r(x - 34, y - 99, 68, 13, c(LUCI, 2)), t.testo("SPECIAL", x, y - 96, c(NEUTRO, 14), 0, True)
    for i in range(6):
        t.r(x - 30, y - 82 + i * 4, 60, 4, c(CIELO, 13 - i * 1.6))
    t.o(x + 14, y - 66, 8, c(PAGLIA, 14)), t.r(x - 30, y - 58, 60, 7, c(ASFALTO, 4)), t.r(x - 30, y - 58, 60, 1, c(TERRA, 9))
    t.p(NERO, (x - 25, y - 54), (x - 25, y - 60), (x - 12, y - 63), (x - 5, y - 70), (x + 8, y - 70), (x + 15, y - 63), (x + 25, y - 60), (x + 25, y - 54)), t.p(c(CIPRESSO, 9), (x - 23, y - 56), (x - 23, y - 60), (x - 11, y - 62), (x + 14, y - 62), (x + 23, y - 59), (x + 23, y - 56)), t.p(c(VETRO, 6), (x - 8, y - 64), (x - 4, y - 68), (x + 7, y - 68), (x + 12, y - 64)), t.o(x - 14, y - 54, 4, NERO), t.o(x + 14, y - 54, 4, NERO), t.o(x - 14, y - 54, 1.6, c(CROMO, 12)), t.o(x + 14, y - 54, 1.6, c(CROMO, 12))
    for i, w in enumerate((46, 52, 38)):
        t.r(x - 28, y - 46 + i * 5, w, 2, c(NEUTRO, 7 if i else 4))
    t.r(x - 37, y - 28, 74, 5, NERO), t.r(x - 36, y - 27, 72, 3, c(TERRA, 8)), t.r(x - 36, y - 27, 72, 1, c(PAGLIA, 12))


def cordone(t, xs, y):
    """I paletti d'ottone con il cordone di velluto."""
    for a, b in zip(xs, xs[1:]):
        t.filo(a, y - 40, b, y - 40, 11, NERO, 5, 40), t.filo(a, y - 40, b, y - 40, 11, c(LUCI, 2), 3, 40), t.filo(a, y - 41, b, y - 41, 11, c(LUCI, 4), 1, 40)
    for x in xs:
        t.o(x, y - 1, 10, NERO, 3), t.o(x, y - 2, 9, c(PAGLIA, 8), 2), t.r(x - 2, y - 46, 5, 45, NERO), t.r(x - 1, y - 45, 3, 43, c(PAGLIA, 8)), t.r(x + 1, y - 45, 1, 43, c(PAGLIA, 13)), t.o(x, y - 47, 4, NERO), t.o(x, y - 47, 3, c(PAGLIA, 10)), t.o(x + 1, y - 48, 1, c(PAGLIA, 15)), t.r(x - 9, y - 3, 14, 1, c(PAGLIA, 13))


def vetrina():
    t = Scena(fondo=c(NEUTRO, 5))
    r = np.random.default_rng(61)
    sole = 726
    fuori_strada(t, r, sole)
    vetrata(t, 206, 954, 42, 252)
    cielo_sala(t), parete_pannelli(t), globi(t)
    # il pavimento: graniglia a quadri grandi, e sopra tutto lo specchio della vetrata
    b = 263
    scena = t.arr()
    casella = (np.floor(MX / 1.05 + 0.5) + np.floor(MZ / 1.05)).astype(int) % 2 == 0
    n = trama(MX, MZ, 0.045, 63) * 0.6 + trama(MX, MZ, 0.5, 64) * 0.4
    terra = yy >= b
    t.stendi(terra & casella, NEUTRO, 6.4 + 1.8 * (n - 0.5), 1, 0.06), t.stendi(terra & ~casella, ASFALTO, 3.4 + 2.0 * (n - 0.5), 1, 0.06)
    fx, fz = np.abs(MX / 1.05 + 0.5 - np.round(MX / 1.05 + 0.5)) * 1.05 * S, np.abs(MZ / 1.05 - np.round(MZ / 1.05)) * 1.05 * S * S / 700
    t.tinta(terra & ((fx < 0.6) | (fz < 0.5)), c(ASFALTO, 2))
    piatto(t)
    f = np.zeros_like(scena)
    for y in range(b, ALTA):
        q = y - b
        su = b - 1 - int(q * 1.62)
        if su > 0:
            f[y] = np.roll(scena[su], int(round((q * 0.03) * sin(y * 2.1))))
    mischia(t, f, np.where(terra, 0.62 - 0.30 * (yy - b) / (ALTA - b), 0), 8)
    # il sole che entra: le lastre stese a terra, storte verso sinistra
    ante = [206 + 748 * i / 6 for i in range(7)]
    forma_ = np.zeros((ALTA, LARGA), bool)
    for a, d in zip(ante, ante[1:]):
        (X0, Z0), (X1, Z1) = da_terra(a + 6, b), da_terra(d - 6, b)
        forma_ |= t.masc((a + 6, b), (d - 6, b), a_terra(X1 - 3.4, Z0 - 8.2), a_terra(X0 - 3.4, Z0 - 8.2))
    t.luce(np.where(forma_ & terra, np.clip(0.30 - (yy - b) / 480, 0, 1), 0), (255, 150, 90), 8, True)
    t.r(0, b - 1, 202, 2, NERO)
    # gli arredi, ognuno con il suo riflesso
    con_riflesso(t, lambda s: cordone(s, (244, 338, 432, 526, 620), 279), 279, 0.40, 50)
    con_riflesso(t, lambda s: ficus(s, 226, 288, 1.0, 5), 288, 0.36, 90)
    con_riflesso(t, lambda s: scrivania(s), 302, 0.40, 70)
    con_riflesso(t, lambda s: sansevieria(s, 690, 284, 1.0, 8), 284, 0.36, 80)
    con_riflesso(t, lambda s: cavaliere(s, 768, 312), 312, 0.40, 60)
    con_riflesso(t, lambda s: mostera(s, 892, 334, 1.12, 9), 334, 0.40, 40)
    return t.arr()


def piatto(t):
    """La pedana a filo del pavimento, con l'anello d'ottone: l'auto ci sta sopra, ma è piana."""
    X, Y = 436, 322
    for rx, ry, col in ((306, 36, c(ASFALTO, 1)), (304, 35, c(PAGLIA, 10)), (299, 33, c(ASFALTO, 1))):
        t.o(X, Y, rx, col, ry)
    m = np.hypot((xx - X) / 298, (yy - Y) / 32.4) < 1
    n = trama(MX * 0.18, MZ, 0.10, 66) * 0.7 + trama(MX, MZ, 0.8, 67) * 0.3
    riga = np.floor(MZ / 0.16).astype(int)
    v = np.random.default_rng(4).random(400)[riga % 400]
    t.stendi(m, TERRA, 3.4 + 1.8 * (v - 0.5) + 2.0 * (n - 0.5), 1, 0.1)
    t.anello(X, Y, 262, c(PAGLIA, 7), 27.5)
    t.d.arc([X - 304, Y - 35, X + 304, Y + 35], -60, 12, fill=c(PAGLIA, 14), width=2)


# ------------------------------------------------------------------------------------------------------------------------- 6. il giornale

def testata(parola, alta):
    """Capitali da testata, disegnate qui: aste piene, filetti sottili, grazie raccordate. Restituisce la maschera."""
    k, H = 8, alta * 8
    G, F, Z = 5.2 * k, 1.5 * k, 3.4 * k          # asta grossa, filetto, sporgenza della grazia

    def lettera(l):
        W = int({"I": 0.50, "T": 0.92, "H": 1.06, "E": 0.86, "P": 0.86, "A": 1.02, "C": 0.92, "F": 0.82, "R": 0.98, "L": 0.84, "D": 1.00, " ": 0.42}[l] * H)
        im = Image.new("1", (W, H), 0)
        d = ImageDraw.Draw(im)
        def asta(x, w=G, su=True, giu=True):
            d.rectangle([x, 0, x + w, H], fill=1)
            for si, y, v in ((su, 0, 1), (giu, H, -1)):
                if si:
                    d.rectangle([x - Z, min(y, y + v * F), x + w + Z, max(y, y + v * F)], fill=1)
                    d.polygon([(x - Z * 0.8, y + v * F), (x, y + v * F), (x, y + v * F * 3)], fill=1), d.polygon([(x + w + Z * 0.8, y + v * F), (x + w, y + v * F), (x + w, y + v * F * 3)], fill=1)
        def pancia(x0, x1, y0, y1):
            r = (y1 - y0) / 2
            d.pieslice([x1 - 2 * r * 1.05, y0, x1, y1], -90, 90, fill=1), d.rectangle([x0, y0, x1 - r * 1.05, y1], fill=1)
            d.pieslice([x1 - 2 * r * 1.05 + G * 0.1, y0 + F, x1 - G, y1 - F], -90, 90, fill=0), d.rectangle([x0, y0 + F, x1 - r * 1.05, y1 - F], fill=0)
        def becco(x, y, v, h=H * 0.22):
            d.polygon([(x, y), (x, y + v * h), (x - F * 0.8, y + v * h), (x - Z * 1.5, y + v * F)], fill=1)
        a = Z + 0.5 * k
        if l == "I":
            asta((W - G) / 2)
        elif l == "T":
            asta((W - G) / 2, su=False), d.rectangle([k, 0, W - k, F], fill=1), becco(W - k, 0, 1), d.polygon([(k, 0), (k, H * 0.22), (k + F * 0.8, H * 0.22), (k + Z * 1.5, F)], fill=1)
        elif l == "H":
            asta(a), asta(W - a - G), d.rectangle([a, H * 0.47, W - a, H * 0.47 + F], fill=1)
        elif l in "EFL":
            asta(a, su=True)
            if l != "L":
                d.rectangle([a, 0, W - k, F], fill=1), becco(W - k, 0, 1), d.rectangle([a, H * 0.47, W * 0.72, H * 0.47 + F], fill=1), d.rectangle([W * 0.72 - F, H * 0.36, W * 0.72, H * 0.61], fill=1)
            if l != "F":
                d.rectangle([a, H - F, W - k, H], fill=1), becco(W - k, H, -1, H * 0.27)
        elif l in "PR":
            pancia(a + G * 0.5, W - (k if l == "P" else 2.4 * k), 0, H * 0.54), asta(a)
            if l == "R":
                d.polygon([(W * 0.46, H * 0.50), (W * 0.46 + G * 1.05, H * 0.50), (W - k * 0.6, H), (W - k * 0.6 - G * 1.15, H)], fill=1), d.rectangle([W - G * 1.4 - k, H - F, W, H], fill=1)
        elif l == "D":
            pancia(a + G * 0.5, W - k, 0, H), asta(a)
        elif l == "C":
            d.ellipse([k, -k * 0.4, W + H * 0.10, H + k * 0.4], fill=1), d.ellipse([k + G * 1.05, F, W + H * 0.10 - G * 0.4, H - F], fill=0), d.rectangle([W - k * 1.4, H * 0.30, W, H * 0.70], fill=0), d.rectangle([W - k * 1.4 - F, 0, W - k * 1.4, H * 0.30], fill=1), d.rectangle([W - k * 1.4 + 1, 0, W, H], fill=0)
        elif l == "A":
            m = W / 2
            d.polygon([(m - G * 0.35, 0), (m + G * 0.45, 0), (W - Z * 0.7, H), (W - Z * 0.7 - G * 1.1, H)], fill=1), d.polygon([(m - G * 0.35, 0), (m + G * 0.1, 0), (Z + F, H), (Z, H)], fill=1), d.rectangle([W * 0.24, H * 0.64, W * 0.70, H * 0.64 + F], fill=1), d.rectangle([0, H - F, Z * 2.4, H], fill=1), d.rectangle([W - Z * 2.6 - G * 0.4, H - F, W, H], fill=1)
        q = np.array(im)[: H // k * k, : W // k * k].reshape(alta, k, W // k, k).mean((1, 3))
        return q > 0.46

    pezzi = []
    for l in parola:
        pezzi += [lettera(l), np.zeros((alta, 2), bool)]
    return np.concatenate(pezzi[:-1], 1)


def tavolo(t):
    """Il piano di quercia: assi larghe, la vena che gira attorno ai nodi, il lucido consumato, il sole che striscia da destra."""
    r = np.random.default_rng(71)
    altezza = 61
    asse = (yy + 14) // altezza
    tono = np.zeros((ALTA, LARGA))
    for i in range(asse.max() + 1):
        m = asse == i
        Y = (yy + 14) - i * altezza
        s = 100 + i * 7
        onda = rumore(LARGA, ALTA, 150, s) * 30 + rumore(LARGA, ALTA, 46, s + 1) * 9
        nodi = np.zeros((ALTA, LARGA))
        for _ in range(2):
            nx, ny = r.random() * LARGA, i * altezza - 14 + r.random() * altezza
            d = np.hypot((xx - nx) / 4.2, yy - ny)
            nodi += 26 * np.exp(-(d / 11) ** 2)
        v = (Y * 1.0 + onda + nodi) / 5.2
        vena = np.abs((v % 1) - 0.5) * 2
        poro = trama(xx / 26.0, yy / 1.1, 1.0, s + 3)
        w = 5.9 + 0.9 * ((i * 37) % 5 - 2) * 0.5 + 1.9 * (vena - 0.5) + 1.3 * (poro - 0.5) - np.clip(nodi - 14, 0, 12) * 0.22
        w = np.where(Y < 1, 0.6, np.where(Y < 2, 2.6, np.where(Y == altezza - 1, w + 1.6, w)))
        tono = np.where(m, w, tono)
    tono += 1.9 * np.clip((xx - 700) / 260, 0, 1) - 0.8 * np.clip((yy - 230) / 134, 0, 1)
    t.metti((TERRA * 16 + gradini(tono, 1, 0.14)).astype(np.uint8))
    for _ in range(34):          # graffi e tacche
        x, y, l = 712 + r.random() * 240, r.random() * ALTA, 5 + 26 * r.random()
        k = 0.5 * (r.random() - 0.5)
        t.l(x, y, x + l, y + l * k, c(TERRA, 3)), t.l(x, y + 1, x + l, y + l * k + 1, c(TERRA, 10))
    t.d.arc([757, 212, 807, 260], 95, 300, fill=c(TERRA, 3), width=2), t.d.arc([757, 212, 807, 260], 318, 68, fill=c(TERRA, 3), width=1), t.d.arc([759, 214, 805, 258], 110, 210, fill=c(TERRA, 5), width=2)          # il segno di una tazza di ieri


def giornale():
    t = Scena(fondo=c(TERRA, 5))
    r = np.random.default_rng(83)
    tavolo(t)
    # l'ombra del giornale sul legno e le pagine di sotto, un po' sfalsate
    bordo_d = 706 + np.round(1.6 * (rumore(ALTA, 1, 7, 84)[0] - 0.5) + 1.2 * (rumore(ALTA, 1, 2, 85)[0] - 0.5) + (np.arange(ALTA) - 180) * 0.006).astype(int)[:, None]
    bordo_s = 14 + np.round(2.0 * (rumore(ALTA, 1, 9, 86)[0] - 0.5) - (np.arange(ALTA) - 180) * 0.008).astype(int)[:, None]
    t.buio(np.where(xx < 14, 0.6, 0) + np.where((xx > bordo_d) & (xx < bordo_d + 9), 0.2, 0))
    for k, (ra, to) in enumerate(((LUCI, 12), (NUVOLE, 14), (LUCI, 13))):
        d = 6 - 2 * k
        t.tinta((xx <= bordo_d + d) & (xx >= bordo_s - d - 1), c(TERRA, 4)), t.tinta((xx <= bordo_d + d - 1) & (xx >= bordo_s - d), c(ra, to))
    foglio = (xx <= bordo_d) & (xx >= bordo_s)
    # la carta: quasi liscia, più scura e più gialla verso i bordi
    dx = np.minimum(xx - bordo_s, bordo_d - xx)
    n = rumore(LARGA, ALTA, 60, 87) * 0.6 + rumore(LARGA, ALTA, 17, 88) * 0.4
    t.tinta(foglio, c(LUCI, 14))
    eta = np.clip(1 - dx / 26, 0, 1) + np.clip(1 - (ALTA - yy) / 14, 0, 1) * 0.5 + 0.5 * (n - 0.5)
    zz = (xx + yy) % 2 == 0
    t.tinta(foglio & (eta > 0.42) & zz, c(LUCI, 13)), t.tinta(foglio & (eta > 0.62), c(LUCI, 13)), t.tinta(foglio & (eta > 0.86) & zz, c(NUVOLE, 14)), t.tinta(foglio & (eta > 1.0), c(LUCI, 12))
    t.tinta(foglio & (xx >= bordo_d - 1), c(LUCI, 15)), t.tinta(foglio & (xx <= bordo_s), c(LUCI, 11))
    for _ in range(420):          # le fibre: poche, corte, di un tono solo
        x, y = r.integers(18, 700), r.integers(2, ALTA)
        t.l(x, y, x + r.integers(2, 6), y + r.integers(-1, 2), c(LUCI, 15) if r.random() < 0.7 else c(LUCI, 13))
    # la piega di quando era arrotolato nella cassetta
    for x in (150, 371, 592):
        t.r(x, 0, 1, 52, c(LUCI, 13)), t.r(x + 1, 0, 1, 52, c(LUCI, 15))
    inchiostro, grigio = c(ASFALTO, 1), c(NEUTRO, 6)
    # la testata, con le due orecchie
    m = testata("THE PACIFIC HERALD", 25)
    X = 371 - m.shape[1] // 2
    q = t.arr()
    q[8 : 8 + 25, X : X + m.shape[1]][m] = inchiostro
    t.metti(q)
    for x, w in ((40, 82), (619, 82)):
        t.cornice(x, 7, w, 27, inchiostro), t.cornice(x + 2, 9, w - 4, 23, grigio)
    t.o(56, 20, 5, inchiostro), t.o(56, 20, 3.6, c(LUCI, 14))
    for i in range(8):
        t.l(56 + 7 * cos(i * pi / 4), 20 + 7 * sin(i * pi / 4), 56 + 9 * cos(i * pi / 4), 20 + 9 * sin(i * pi / 4), inchiostro)
    t.testo("FAIR", 80, 13, inchiostro, 0), t.testo("WARM", 80, 22, inchiostro, 0), t.testo("HOME", 660, 12, inchiostro, 0, True), t.testo("EDITION", 660, 22, inchiostro, 0, True)
    t.r(40, 37, 661, 1, inchiostro), t.r(40, 39, 661, 2, inchiostro)
    t.testo("CLASSIFIED", 42, 43, grigio, 0), t.testo("EVERY MORNING ON THE COAST", 371, 43, grigio, 0, True), t.testo("TEN CENTS", 648, 43, grigio, 0)
    # la rubrica: la fascia nera e due fregi
    t.r(40, 52, 661, 20, inchiostro)
    s = lettere("AUTOMOBILES FOR SALE", 1)
    for y in (54, 69):          # due filetti che si fermano prima del titolo
        t.r(42, y, 371 - s.shape[1] / 2 - 52, 1, c(LUCI, 13)), t.r(371 + s.shape[1] / 2 + 10, y, 699 - 381 - s.shape[1] / 2, 1, c(LUCI, 13))
    t.posa(np.where(s, c(LUCI, 15), 0).astype(np.uint8), 371 - s.shape[1] // 2, 55)
    for v in (-1, 1):          # una vecchia vettura per parte, a mo' di vignetta tipografica
        x, y = 371 + v * 190, 66
        t.p(c(LUCI, 14), (x - 17, y - 3), (x - 17, y - 6), (x - 7, y - 7), (x - 4, y - 11), (x + 6, y - 11), (x + 9, y - 7), (x + 17, y - 6), (x + 17, y - 3)), t.p(inchiostro, (x - 4, y - 7), (x - 2, y - 10), (x + 1, y - 10), (x + 1, y - 7)), t.p(inchiostro, (x + 3, y - 7), (x + 3, y - 10), (x + 5, y - 10), (x + 7, y - 7))
        for a in (-10, 10):
            t.o(x + a, y - 3, 3, inchiostro), t.o(x + a, y - 3, 2, c(LUCI, 14)), t.r(x + a, y - 3, 1, 1, inchiostro)
        for a in (0, 1, 2):
            t.r(x + v * 30 + v * a * 14 - 4, y - 5, 9, 1, c(LUCI, 13))
    # i filetti fra le colonne, leggermente mangiati dalla stampa
    for x in (260, 480):
        t.r(x, 76, 1, 276, grigio)
        for _ in range(16):
            t.r(x, 76 + r.integers(0, 270), 1, r.integers(1, 3), c(NEUTRO, 9))
    for x in (39, 701):
        t.r(x, 76, 1, 276, c(NEUTRO, 9))
    t.r(40, 353, 661, 1, inchiostro)
    # la rubrica dopo, tagliata dal bordo del tavolo
    for x, titolo in ((150, "BOATS AND TRAILERS"), (370, "HELP WANTED"), (590, "LOST AND FOUND")):
        t.testo(titolo, x, 356, inchiostro, 0, True)
        for v in (-1, 1):
            l = 62 if len(titolo) < 12 else 38 if len(titolo) < 16 else 24
            t.r(x + v * (100 - l / 2) - l / 2, 359, l, 1, grigio)
    matita(t)
    tazza(t, 862, 288)
    for x, y, q in ((764, 330, 9), (781, 341, 7)):          # gli spiccioli per la telefonata
        t.o(x - 2, y + 2, q, c(TERRA, 1)), t.o(x, y, q, NERO), t.o(x, y, q - 1, c(CROMO, 9)), t.o(x, y, q - 2.4, c(CROMO, 7)), t.d.arc([x - q + 1, y - q + 1, x + q - 1, y + q - 1], -80, 30, fill=c(NEUTRO, 15)), t.r(x - 1, y - 3, 3, 5, c(CROMO, 11)), t.r(x - 2, y + 2, 5, 1, c(CROMO, 11))
    return t.arr()


def matita(t):
    """La matita rossa, mangiucchiata, di chi ha già segnato qualche annuncio."""
    (x0, y0), (x1, y1) = (722, 352), (752, 214)
    L = np.hypot(x1 - x0, y1 - y0)
    u = ((x1 - x0) / L, (y1 - y0) / L)
    n = (-u[1], u[0])          # n punta a destra: il lato al sole
    P = lambda a, b: (x0 + u[0] * a + n[0] * b, y0 + u[1] * a + n[1] * b)
    t.buio(np.where(t.masc(P(6, -10), P(L - 2, -10), P(L, 2), P(4, 2)), 0.5, 0))
    t.p(NERO, P(0, 0), P(17, -5.4), P(L, -5.4), P(L + 1, 5.4), P(17, 5.4))
    t.p(c(PAGLIA, 13), P(1, 0), P(17, -4), P(17, 4)), t.p(c(PAGLIA, 11), P(1, 0), P(17, -4), P(17, -1)), t.p(c(LUCI, 2), P(0, 0), P(6, -1.8), P(6, 1.8))
    for a, b, col in ((-4.2, -1.6, c(LUCI, 1)), (-1.6, 1.6, c(LUCI, 3)), (1.6, 4.2, c(LUCI, 4))):
        t.p(col, P(17, a), P(L - 20, a), P(L - 20, b), P(17, b))
    t.l(*P(18, 1.4), *P(L - 20, 1.4), c(NUVOLE, 14))
    for i in range(3):          # le punte della tempera sul legno
        t.p(c(LUCI, (1, 3, 4)[i]), P(19, -4 + i * 2.8), P(14, -2.6 + i * 2.6), P(19, -1.4 + i * 2.8))
    t.p(c(CROMO, 6), P(L - 20, -4.4), P(L - 11, -4.4), P(L - 11, 4.4), P(L - 20, 4.4)), t.p(c(CROMO, 12), P(L - 20, 0), P(L - 11, 0), P(L - 11, 3), P(L - 20, 3)), t.l(*P(L - 17, -4.4), *P(L - 17, 4.4), c(CROMO, 3)), t.l(*P(L - 14, -4.4), *P(L - 14, 4.4), c(CROMO, 3))
    t.p(c(NUVOLE, 9), P(L - 11, -4.4), P(L - 1, -4), P(L - 1, 4), P(L - 11, 4.4)), t.p(c(NUVOLE, 12), P(L - 11, 0.6), P(L - 1, 0.6), P(L - 1, 4), P(L - 11, 4.4))
    for a, b in ((92, -1), (97, 2), (101, -2), (106, 1)):
        t.r(*P(a, b), 2, 1, c(LUCI, 0))


def tazza(t, x, y):
    """La tazza da tavola calda, vista dall'alto: piattino, cucchiaino, caffè con la luce della finestra dentro."""
    R = 66
    d = np.hypot(xx - x, yy - y)
    an = np.arctan2(yy - y, xx - x)
    sole = np.cos(an + 0.6)          # +1 verso destra in alto
    t.buio(np.where((np.hypot(xx - x + 12, yy - y - 8) < R + 1) & (d >= R), 0.5, 0))
    # il piattino: orlo, fascia verde, conca
    t.tinta(d < R + 1, NERO)
    t.stendi(d < R, NEUTRO, 11.2 + 1.5 * sole, 1, 0.08), t.stendi((d < R) & (d > R - 3), NEUTRO, 12.2 + 1.8 * sole, 1, 0)
    t.stendi((d < R - 5) & (d > R - 9), CIPRESSO, 6.4 + 2.0 * sole, 1, 0.06), t.stendi((d < R - 11) & (d > R - 12.4), CIPRESSO, 6.4 + 2.0 * sole, 1, 0)
    t.stendi((d < R - 18), NEUTRO, 10.6 - 1.6 * sole, 1, 0.08)
    t.buio(np.where((np.hypot(xx - x + 9, yy - y - 6) < 41) & (d < R), 0.4, 0))          # l'ombra della tazza nel piattino
    # il manico, visto di taglio: esce dalla tazza in basso a sinistra
    a, b = (xx - x) * -0.82 + (yy - y) * 0.57, (xx - x) * 0.57 + (yy - y) * 0.82          # lungo il manico, e di traverso
    mezzo = 6.2 + 1.6 * np.clip((a - 48) / 10, 0, 1) - 0.8 * np.sin(np.clip((a - 38) / 20, 0, 1) * pi)
    t.buio(np.where((a > 36) & (a < 66) & (np.abs(b - 5) < 8), 0.4, 0))
    t.tinta((a > 34) & (a < 63 - np.abs(b) * 0.25) & (np.abs(b) < mezzo + 1.2), NERO)
    t.stendi((a > 34) & (a < 61.6 - np.abs(b) * 0.25) & (np.abs(b) < mezzo), NEUTRO, 11.4 - 0.42 * b, 1, 0.05), t.tinta((a > 40) & (a < 59) & (np.abs(b + 3.4) < 0.9), c(NEUTRO, 15))
    # la tazza: labbro, parete interna, caffè
    t.tinta(d < 41, NERO), t.stendi(d < 40, NEUTRO, 12.4 + 1.8 * sole, 1, 0.06), t.stendi((d < 36.5), NEUTRO, 9.8 - 2.4 * sole, 1, 0.08), t.stendi((d < 38.6) & (d > 37.2), CIPRESSO, 6.6 + 2 * sole, 1, 0)
    dc = np.hypot(xx - x - 0.5, yy - y - 0.5)
    t.tinta(dc < 32, c(TERRA, 1))
    t.stendi(dc < 31, TERRA, 2.4 + 1.4 * np.clip((dc - 20) / 11, 0, 1) + 0.9 * (rumore(LARGA, ALTA, 9, 89) - 0.5), 1, 0.1)
    t.tinta((dc < 31) & (dc > 29.4) & (sole < 0.3), c(TERRA, 6))
    luce = t.masc((x - 2, y - 25), (x + 14, y - 25), (x + 25, y - 8), (x + 8, y - 6)) & (dc < 28)          # la finestra riflessa, a riquadri
    croce = (np.abs((xx - x - 11) - (yy - y + 16) * 0.55) < 1.2) | (np.abs(yy - y + 16) < 1)
    t.tinta(luce, c(CIELO, 11)), t.tinta(luce & (yy > y - 15), c(CIELO, 9)), t.tinta(luce & croce, c(TERRA, 2))
    for a, b, q in ((-14, 8, 3), (-9, 13, 2), (-17, 14, 2), (-5, 9, 1.5)):          # le bollicine
        t.anello(x + a, y + b, q, c(TERRA, 6)), t.r(x + a + q * 0.4, y + b - q, 1, 1, c(PAGLIA, 13))
    t.d.arc([x - 40, y - 40, x + 40, y + 40], -75, 5, fill=c(NEUTRO, 15), width=2), t.d.arc([x - R + 1, y - R + 1, x + R - 1, y + R - 1], -70, 0, fill=c(NEUTRO, 15), width=2)
    # il cucchiaino sul piattino
    t.l(x + 2, y + 57, x + 72, y + 34, NERO, 6), t.l(x + 2, y + 57, x + 72, y + 34, c(CROMO, 8), 4), t.l(x + 2, y + 56, x + 72, y + 33, c(CROMO, 13), 1)
    s = ((xx - x + 8) * 0.95 - (yy - y - 58) * 0.31) ** 2 / 169 + ((yy - y - 58) * 0.95 + (xx - x + 8) * 0.31) ** 2 / 49
    t.tinta(s < 1.25, NERO), t.tinta(s < 1, c(CROMO, 10)), t.tinta(s < 0.55, c(CROMO, 6)), t.tinta((s < 0.5) & (yy > y + 59), c(CROMO, 12)), t.o(x + 72, y + 34, 4, NERO), t.o(x + 72, y + 34, 2.8, c(CROMO, 11))
    # una goccia sfuggita
    t.o(x - 30, y - 45, 3, c(TERRA, 5), 2), t.r(x - 30, y - 46, 2, 1, c(TERRA, 10))


# ------------------------------------------------------------------------------------------------------------------------- uscita

TAVOLE = {"vialetto": vialetto, "lotto": lotto, "fienile": fienile, "demolitore": demolitore, "vetrina": vetrina, "giornale": giornale}


def fai(nome, dove):
    from fogli import salva
    q = TAVOLE[nome]()
    assert q.shape == (ALTA, LARGA), f"{nome}: {q.shape}"
    assert not np.isin(q // 16, (12, 13, 14)).any(), f"{nome}: usa una rampa VERNICE"
    assert q.all(), f"{nome}: ha dei buchi trasparenti"
    salva(q, PAL, dove / f"{nome}.png")
    return f"{nome} {q.shape[1]} x {q.shape[0]} {len(np.unique(q))} colori"


def main():
    from concurrent.futures import ProcessPoolExecutor
    prova = sys.argv[1:2] == ["--prova"]
    dove = Path(sys.argv[2]) if prova else USCITA
    nomi = sys.argv[3:] if prova and sys.argv[3:] else list(TAVOLE)
    if ignoti := [n for n in nomi if n not in TAVOLE]:
        sys.exit(f"tavole sconosciute: {', '.join(ignoti)}. Ci sono: {', '.join(TAVOLE)}")
    dove.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(min(2, len(nomi))) as ex:
        for riga in ex.map(fai, nomi, [dove] * len(nomi)):
            print(riga)


if __name__ == "__main__":
    main()
