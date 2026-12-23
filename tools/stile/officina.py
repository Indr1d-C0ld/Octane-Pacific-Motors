#!/usr/bin/env python3
"""Le scene dell'officina di Pacific Motors: il piazzale al tramonto e l'interno, disegnati pixel per pixel nei colori della tavolozza.

  python3 tools/stile/officina.py            rifà data/sprite/officina/
  python3 tools/stile/officina.py --prova d  scrive in d le stesse tavole, per guardarle

La composizione è quella di gioco/arte.py (garage) e gioco/rimessa.py (room), ridisegnata a 960 pixel. Le scene non usano mai le rampe VERNICE:
in gioco quelle diventano il colore delle auto. Icone, ponte e motori stanno in officina_pezzi.py.
"""
import sys
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, RADICE, SISTEMA, TERRA, VERDE, VETRO, c, cielo, gradini, lettere, palma, palo, rumore

USCITA = RADICE / "data/sprite/officina"
LARGA, ALTA = 960, 364                 # la scena fra la fascia in alto e il quadro dei comandi
LIBERI = np.array([i for i in range(256) if i // 16 not in (SISTEMA, 12, 13, 14)] + list(range(2, 16)))
LAB = None


def vicino(rgb):
    """L'indice della tavolozza più vicino a ogni colore, fra quelli che il gioco non ridipinge."""
    global LAB
    from palette import oklab
    if LAB is None:
        LAB = oklab(PAL[LIBERI])
    v = oklab(np.clip(rgb, 0, 255).reshape(-1, 3))
    return LIBERI[((v[:, None] - LAB[None]) ** 2).sum(2).argmin(1)].astype(np.uint8).reshape(rgb.shape[:-1])


class Tavola:
    """Una tavola in pixel, con l'origine in alto a sinistra."""

    def __init__(self, w, h, fondo=0):
        self.w, self.h = w, h
        self.im = Image.new("L", (w, h), int(fondo))
        self.d = ImageDraw.Draw(self.im)

    def arr(self):
        return np.array(self.im)

    def metti(self, a):
        self.im = Image.fromarray(a.astype(np.uint8))
        self.d = ImageDraw.Draw(self.im)

    def r(self, x, y, w, h, col):
        if w > 0 and h > 0:
            X, Y = round(x), round(y)
            self.d.rectangle([X, Y, max(X, round(x + w) - 1), max(Y, round(y + h) - 1)], fill=int(col))

    def l(self, x0, y0, x1, y1, col, s=1):
        self.d.line([(round(x0), round(y0)), (round(x1), round(y1))], fill=int(col), width=s)

    def p(self, col, *punti):
        self.d.polygon([(round(x), round(y)) for x, y in punti], fill=int(col))

    def o(self, x, y, rx, col, ry=None):
        ry = rx if ry is None else ry
        self.d.ellipse([round(x - rx), round(y - ry), round(x + rx), round(y + ry)], fill=int(col))

    def anello(self, x, y, rx, col, ry=None, s=1):
        ry = rx if ry is None else ry
        self.d.ellipse([round(x - rx), round(y - ry), round(x + rx), round(y + ry)], outline=int(col), width=s)

    def cornice(self, x, y, w, h, col):
        self.d.rectangle([round(x), round(y), round(x + w) - 1, round(y + h) - 1], outline=int(col))

    def tubo(self, x, y, w, h, rampa, toni, coricato=False):
        """Un cilindro: toni dall'alto in basso, o da sinistra a destra se sta in piedi."""
        n = h if coricato else w
        for i in range(int(n)):
            t = toni[min(len(toni) - 1, int(i * len(toni) / n))]
            self.r(x, y + i, w, 1, c(rampa, t)) if coricato else self.r(x + i, y, 1, h, c(rampa, t))

    def testo(self, t, x, y, col, doppio=1, centro=False, corsivo=0.0, ombra=None):
        a = lettere(t, doppio)
        h, w = a.shape
        x = round(x - (w + corsivo * h) / 2) if centro else round(x)
        q = self.arr()
        for j in range(h):
            dx = round((h - 1 - j) * corsivo)
            for i in np.nonzero(a[j])[0]:
                X, Y = x + dx + i, round(y) + j
                if ombra is not None and 0 <= X + 1 < self.w and 0 <= Y + 1 < self.h:
                    q[Y + 1, X + 1] = ombra
        for j in range(h):
            dx = round((h - 1 - j) * corsivo)
            for i in np.nonzero(a[j])[0]:
                X, Y = x + dx + i, round(y) + j
                if 0 <= X < self.w and 0 <= Y < self.h:
                    q[Y, X] = col
        self.metti(q)

    def posa(self, a, x, y, specchia=False):
        """Incolla un disegno con lo zero trasparente."""
        a = a[:, ::-1] if specchia else a
        q = self.arr()
        x, y = round(x), round(y)
        X0, Y0, X1, Y1 = max(0, x), max(0, y), min(self.w, x + a.shape[1]), min(self.h, y + a.shape[0])
        if X1 <= X0 or Y1 <= Y0:
            return
        z, f = q[Y0:Y1, X0:X1], a[Y0 - y : Y1 - y, X0 - x : X1 - x]
        z[f > 0] = f[f > 0]
        self.metti(q)

    def cosa(self, foglio, x, y, specchia=False):
        """Un oggetto di paesaggio.py, con la base in (x, y)."""
        a = foglio.arr()
        self.posa(a, x - (foglio.w - foglio.ax if specchia else foglio.ax), y - foglio.ay, specchia)

    def luce(self, forza, colore, passi=6, tinge=False):
        """Aggiunge una luce colorata: forza 0..1 per pixel, a gradini con la scacchiera sul confine, mai sfumata. `tinge`: vira anche il colore di sotto."""
        q = self.arr()
        liv = gradini(np.clip(forza, 0, 1) * passi, 1, 0.14)
        usati = np.unique(q)
        for k in range(1, passi + 1):
            sua = liv == k
            if not sua.any():
                continue
            lut = np.arange(256, dtype=np.uint8)
            f = k / passi
            lut[usati] = vicino(PAL[usati].astype(float) * (1 - f if tinge else 1) + np.array(colore, float) * f)
            q[sua] = lut[q[sua]]
        self.metti(q)

    def buio(self, forza, passi=5):
        """Il contrario: ombra a gradini, verso il blu notte."""
        q = self.arr()
        liv = gradini(np.clip(forza, 0, 1) * passi, 1, 0.14)
        usati = np.unique(q)
        for k in range(1, passi + 1):
            sua = liv == k
            if sua.any():
                lut = np.arange(256, dtype=np.uint8)
                f = k / passi
                lut[usati] = vicino(PAL[usati] * (1 - f) + np.array([10, 9, 28.0]) * f)
                q[sua] = lut[q[sua]]
        self.metti(q)

    def alone(self, x, y, raggio, forza, colore, ry=None, passi=6):
        yy, xx = np.mgrid[0 : self.h, 0 : self.w]
        d = np.hypot((xx - x) / raggio, (yy - y) / (ry or raggio))
        self.luce(forza * np.clip(1 - d, 0, 1) ** 1.6, colore, passi)

    def neon(self, t, x, y, cuore, tubo, colore, doppio=2, corsivo=0.22, forza=0.55):
        """Una scritta al neon: tubo colorato con il filo chiaro dentro, e la luce che lascia sulla parete."""
        a = lettere(t, doppio)
        h, w = a.shape
        L = w + int(corsivo * h) + 2
        m = np.zeros((h, L), bool)
        for j in range(h):
            dx = round((h - 1 - j) * corsivo)
            m[j, dx : dx + w] = a[j]
        campo = np.zeros((self.h, self.w))
        campo[y : y + h, x : x + L] = m[: self.h - y, : self.w - x]
        k = np.exp(-0.5 * (np.arange(-24, 25) / 8.0) ** 2)
        k /= k.sum()
        for asse in (0, 1):
            campo = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), asse, campo)
        self.luce(campo * forza * 2.2, colore)
        s = np.pad(m, 1)
        dentro = s[:-2, 1:-1] & s[2:, 1:-1] & s[1:-1, :-2] & s[1:-1, 2:]
        z = np.where(m, np.where(dentro, cuore, tubo), 0).astype(np.uint8)
        self.posa(z, x, y)
        return L


# ------------------------------------------------------------------------------------------------------------------------- oggetti d'officina

def mattoni(t, x, y, w, h, bw, bh, toni, rampa, malta, seme):
    r = np.random.default_rng(seme)
    t.r(x, y, w, h, malta)
    for j, yy in enumerate(range(int(y), int(y + h), bh)):
        for xx in range(int(x) - (bw // 2 if j % 2 else 0), int(x + w), bw):
            a, b = max(x, xx), min(x + w, xx + bw - 1)
            k = toni[int(r.integers(len(toni)))]
            t.r(a, yy, b - a, min(bh - 1, y + h - yy), c(rampa, k))
            if b - a > 5 and bh > 4:
                t.r(a, yy, b - a, 1, c(rampa, k + 1.4))
                if r.random() < 0.22:
                    t.r(a + r.integers(1, 4), yy + 2, r.integers(2, 5), 1, c(rampa, k - 1.4))


def gomma(t, x, y, w, h, banda=True):
    """Una gomma coricata, vista di taglio."""
    for i in range(int(h)):
        q = (i + 0.5) / h * 2 - 1
        rientro = round((1 - (1 - q * q) ** 0.5) * h * 0.45)
        t.r(x + rientro, y + i, w - 2 * rientro, 1, c(ASFALTO, 5 if i < h * 0.28 else 3 if i < h * 0.72 else 1))
    for i in range(0, int(w) - 8, 5):
        t.r(x + 4 + i, y + h * 0.36, 3, max(1, h * 0.12), c(ASFALTO, 1)), t.r(x + 6 + i, y + h * 0.58, 3, max(1, h * 0.12), c(ASFALTO, 1))
    if banda:
        t.r(x + h * 0.5, y + 1, w - h, 1, c(NEUTRO, 12))


def cassettiera(t, x, y, w, h, file, rampa=LUCI, toni=(1, 2, 3)):
    """Il carrello rosso dei ferri."""
    b, m, s = toni
    t.r(x - 1, y - 1, w + 2, h + 2, c(SISTEMA, 6)), t.r(x, y, w, h, c(rampa, m)), t.r(x, y, w, 3, c(rampa, s + 1)), t.r(x + w - 3, y, 3, h, c(rampa, s)), t.r(x, y, 2, h, c(rampa, b))
    hh = (h - 8) / file
    for i in range(file):
        yy = y + 6 + i * hh
        t.r(x + 4, yy, w - 9, hh - 2, c(rampa, b)), t.r(x + 5, yy, w - 11, hh - 3, c(rampa, m)), t.r(x + 5, yy, w - 11, 1, c(rampa, s))
        t.r(x + 9, yy + hh * 0.35, w - 19, 2, c(CROMO, 12)), t.r(x + 9, yy + hh * 0.35 + 2, w - 19, 1, c(rampa, b))
    for q in (x + 5, x + w - 11):
        t.o(q + 3, y + h + 4, 4, c(SISTEMA, 6)), t.o(q + 3, y + h + 4, 2, c(CROMO, 7))


def barattolo(t, x, y, w, h, rampa, tono, etichetta=None):
    for i in range(int(w)):
        k = i / max(1, w - 1)
        t.r(x + i, y, 1, h, c(rampa, tono + (3 if 0.55 < k < 0.8 else 0 if k > 0.2 else -2)))
    t.r(x, y, w, 1, c(CROMO, 12)), t.r(x, y + h - 1, w, 1, c(CROMO, 5))
    if etichetta:
        t.r(x + 1, y + h * 0.35, w - 2, h * 0.32, etichetta)


def chiave(t, x, y, l, col, luce, verso=1):
    """Una chiave appesa al pannello."""
    t.r(x, y + 5, 3, l - 8, col), t.r(x + 2, y + 5, 1, l - 8, luce)
    for yy, s in ((y + 2, -1), (y + l - 3, 1)):
        t.o(x + 1, yy, 3.4, col), t.r(x, yy - 3 if s < 0 else yy + 1, 3, 3, c(TERRA, 3)), t.r(x - 2, yy, 1, 2, luce)


def lampada(t, x, y, w=22):
    """Il piatto smaltato, con la luce sotto."""
    t.p(c(CIPRESSO, 4), (x - w / 2, y + 9), (x - 5, y + 1), (x + 5, y + 1), (x + w / 2, y + 9)), t.p(c(CIPRESSO, 9), (x + 2, y + 2), (x + 5, y + 2), (x + w / 2 - 2, y + 8), (x + w / 2 - 6, y + 8))
    t.r(x - 2, y - 3, 4, 5, c(CROMO, 6)), t.r(x - w / 2, y + 9, w, 2, c(CIPRESSO, 2)), t.r(x - w / 2 + 3, y + 10, w - 6, 2, c(LUCI, 15))


def cono(t, x, y, h, largo0, largo1, forza, colore):
    """Il fascio di una lampada sulla parete dietro."""
    yy, xx = np.mgrid[0 : t.h, 0 : t.w]
    q = (yy - y) / h
    meta = (largo0 + (largo1 - largo0) * np.clip(q, 0, 1)) / 2
    f = np.where((q > 0) & (q < 1), np.clip(1 - np.abs(xx - x) / meta, 0, 1) ** 0.6 * np.clip(1 - q, 0, 1) ** 0.8, 0)
    t.luce(f * forza, colore)


def pompa_benzina(t, x, y, m=1.0):
    """La pompa con il globo acceso; (x, y) in basso al centro."""
    t.r(x - 19, y - 6, 38, 6, c(NEUTRO, 8)), t.r(x - 19, y - 6, 38, 1, c(NEUTRO, 13))
    t.r(x - 16, y - 108, 32, 102, c(SISTEMA, 6)), t.r(x - 15, y - 107, 30, 100, c(LUCI, 2)), t.r(x + 9, y - 107, 6, 100, c(LUCI, 4)), t.r(x - 15, y - 107, 4, 100, c(LUCI, 1))
    t.r(x - 11, y - 100, 22, 30, c(SISTEMA, 6)), t.r(x - 10, y - 99, 20, 28, c(NEUTRO, 13)), t.r(x - 8, y - 95, 16, 6, c(SISTEMA, 6)), t.r(x - 6, y - 93, 3, 3, c(PAGLIA, 12)), t.r(x - 1, y - 93, 3, 3, c(PAGLIA, 12)), t.r(x + 4, y - 93, 3, 3, c(PAGLIA, 12))
    t.r(x - 8, y - 86, 16, 1, c(LUCI, 3)), t.r(x - 8, y - 82, 16, 7, c(CIPRESSO, 7)), t.r(x - 12, y - 64, 24, 2, c(CROMO, 13)), t.r(x - 12, y - 14, 24, 2, c(CROMO, 13))
    t.r(x + 16, y - 72, 5, 22, c(CROMO, 5)), t.r(x + 18, y - 72, 2, 22, c(CROMO, 12))
    for i in range(26):
        q = i / 25
        t.r(x + 19 + 7 * sin(q * pi), y - 52 + 40 * q, 2, 3, c(ASFALTO, 1))
    t.r(x - 5, y - 114, 10, 7, c(CROMO, 8))
    t.o(x, y - 127, 15, c(SISTEMA, 6)), t.o(x, y - 127, 13.5, c(LUCI, 14)), t.o(x + 2, y - 129, 9, c(LUCI, 15)), t.r(x - 12, y - 131, 25, 8, c(LUCI, 3)), t.testo("GAS", x + 1, y - 130, c(NEUTRO, 15), 0, True)


def ruota_panoramica(t, x, y, r):
    """La ruota del molo, in controluce con le lampadine accese."""
    sc = c(CIELO, 1)
    for a, b in ((-0.45, 1), (0.45, 1)):
        t.l(x, y, x + a * r, y + r + 8, sc, 2)
    for q in (r, r - 4):
        t.anello(x, y, q, sc)
    for i in range(16):
        a = i * pi / 8
        t.l(x, y, x + r * cos(a), y + r * sin(a), sc)
        t.r(x + r * cos(a) - 2, y + r * sin(a), 5, 5, c(NUVOLE, 1)), t.r(x + r * cos(a) - 1, y + r * sin(a) - 1, 2, 2, c(LUCI, 15 if i % 2 else 9))
    t.o(x, y, 3, c(LUCI, 9))


# ------------------------------------------------------------------------------------------------------------------------- il piazzale

ORIZZONTE = 190          # la quota dell'occhio a 1,15 m: le auto sono disegnate con questo orizzonte, con le ruote 153 pixel più in basso


def piazzale():
    t = Tavola(LARGA, ALTA, c(ASFALTO, 3))
    r = np.random.default_rng(28)
    sole = 716
    f = cielo()
    t.posa(f[300 - ORIZZONTE :, 2560 - sole : 2560 - sole + LARGA], 0, 0)
    # la città in fondo alla baia, con le finestre accese
    for x in range(352, 646, 1):
        if r.random() > 0.09:
            continue
        w, h = int(r.integers(9, 25)), int(8 + 36 * r.random() ** 1.7 * (1.3 - abs(x - 500) / 230))
        lontano = r.random() < 0.5
        t.r(x, ORIZZONTE - h, w, h, c(NUVOLE, 2) if lontano else c(CIELO, 1))
        t.r(x + w - 1, ORIZZONTE - h, 1, h, c(NUVOLE, 5 if lontano else 3))
        if h > 28:
            t.r(x + w // 2, ORIZZONTE - h - 9, 1, 9, c(CIELO, 1)), t.r(x + w // 2, ORIZZONTE - h - 10, 1, 1, c(LUCI, 5))
        for yy in range(ORIZZONTE - h + 3, ORIZZONTE - 3, 4):
            for xx in range(x + 2, x + w - 3, 4):
                if r.random() < 0.45:
                    t.r(xx, yy, 2, 2, c(LUCI, 8 if r.random() < 0.6 else 13))
    # il molo con la ruota panoramica
    t.r(790, ORIZZONTE - 9, 170, 4, c(CIELO, 1)), t.r(790, ORIZZONTE - 10, 170, 1, c(NUVOLE, 9))
    for x in range(794, 960, 9):
        t.r(x, ORIZZONTE - 6, 2, 13, c(CIELO, 1))
    for x, w, h in ((836, 30, 14), (930, 30, 18), (806, 18, 9)):
        t.r(x, ORIZZONTE - 9 - h, w, h, c(CIELO, 1)), t.p(c(CIELO, 1), (x - 3, ORIZZONTE - 9 - h), (x + w / 2, ORIZZONTE - 18 - h), (x + w + 2, ORIZZONTE - 9 - h))
        for i in range(3, w - 3, 5):
            t.r(x + i, ORIZZONTE - 6 - h, 2, 2, c(LUCI, 14 if i % 2 else 9))
    ruota_panoramica(t, 893, ORIZZONTE - 50, 34)
    # il mare, a righe, con la scia del sole
    for y in range(ORIZZONTE, 242):
        q = (y - ORIZZONTE) / 52
        t.r(0, y, LARGA, 1, c(MARE, 9 - 5.5 * q))
        for _ in range(26):
            x, w = r.integers(LARGA), r.integers(6, 16 + int(44 * q))
            t.r(x, y, w, 1, c(MARE, 9 - 5.5 * q + r.choice([-2, 2, 3])) if r.random() < 0.75 else c(CIELO, 6 + 3 * r.random()))
        for _ in range(int(9 + 10 * q)):
            x = sole + r.normal() * (20 + 46 * q)
            t.r(x - r.integers(3, 13), y, r.integers(6, 26), 1, c(PAGLIA, r.choice([9, 11, 12, 13])) if r.random() < 0.7 else c(CIELO, 10))
    # la passeggiata: muretto, ringhiera, palme e fili
    t.cosa(palo(30, 0), 806, 262), t.cosa(palma(25, 41, 8.2, 0.9), 852, 262), t.cosa(palma(31, 57, 9.6, -0.7), 921, 266), t.cosa(palma(30, 23, 8.9, 1.0), 436, 262)
    t.cosa(palma(22, 63, 7.4, -0.6), 560, 258)
    for x0, y0, x1, y1, cade in ((806 - 40, 1, 330, 30, 18), (806 + 40, 1, 960, 6, 5), (806 - 32, 25, 352, 52, 20)):
        prec = None
        for i in range(61):
            q = i / 60
            p_ = (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q + cade * 4 * q * (1 - q))
            if prec:
                t.l(*prec, *p_, c(CIELO, 0))
            prec = p_
    t.r(340, 240, 620, 10, c(TERRA, 2)), t.r(340, 240, 620, 2, c(TERRA, 7)), t.r(340, 249, 620, 1, c(SISTEMA, 6))
    for x in range(354, 960, 44):
        t.r(x, 212, 4, 30, c(ASFALTO, 2)), t.r(x + 3, 212, 1, 30, c(TERRA, 9)), t.o(x + 1.5, 211, 3, c(ASFALTO, 3)), t.r(x + 2, 209, 2, 2, c(PAGLIA, 10))
    for y in (216, 228):
        t.r(340, y, 620, 2, c(ASFALTO, 2)), t.r(340, y, 620, 1, c(TERRA, 8))
    pavimento(t, r, sole)
    edificio(t, r)
    # l'insegna del distributore e la pompa, a fianco dell'edificio
    t.r(384, 46, 5, 214, c(ASFALTO, 2)), t.r(388, 46, 2, 214, c(TERRA, 8))
    t.r(362, 34, 62, 62, c(SISTEMA, 6)), t.r(364, 36, 58, 36, c(LUCI, 2)), t.r(364, 36, 58, 2, c(LUCI, 5)), t.r(364, 74, 58, 20, c(NEUTRO, 13))
    t.testo("GAS", 393, 47, c(NEUTRO, 15), 1, True, 0, c(LUCI, 0)), t.testo("29.9", 393, 77, c(SISTEMA, 6), 1, True)
    t.alone(393, 62, 70, 0.30, (255, 90, 60))
    pompa_benzina(t, 424, 282), t.alone(424, 155, 24, 0.30, (255, 214, 140), passi=3)
    t.cosa(palma(38, 91, 9.0, 0.8), 966, 300)
    acqua = bagnato(t)
    return t.arr(), acqua


def pavimento(t, r, sole):
    """Lastre di cemento bagnate: ci si specchiano il cielo, il sole e le insegne."""
    y0 = 250
    yy, xx = np.mgrid[y0:ALTA, 0:LARGA]
    d = yy - ORIZZONTE + 0.5
    lungo = rumore(LARGA, ALTA - y0, 26, 3) * 0.6 + rumore(LARGA, ALTA - y0, 7, 4) * 0.4
    righe = np.random.default_rng(5).random((ALTA - y0, LARGA // 12 + 2))
    righe = np.repeat(righe, 12, 1)[:, :LARGA]
    tono = 5.6 + 1.6 * (lungo - 0.5) * 2 + (righe - 0.5) * 1.8 - (yy - y0) / (ALTA - y0) * 1.8
    q = t.arr()
    q[y0:] = ASFALTO * 16 + gradini(tono, 1, 0.10)
    t.metti(q)
    # fughe: ogni 1,5 m in profondità e ogni 2 di traverso, in fuga verso l'orizzonte
    for k in range(3, 16):
        y = ORIZZONTE + 1.15 * 800 / (k * 1.35 + 0.6)
        if y0 < y < ALTA:
            t.r(0, y, LARGA, 2 if y > 310 else 1, c(ASFALTO, 1)), t.r(0, y + (2 if y > 310 else 1), LARGA, 1, c(ASFALTO, 9))
    for k in range(-14, 15):
        a, b = (480 + k * 2.0 / 1.15 * (y - ORIZZONTE) for y in (y0, ALTA))
        t.l(a, y0, b, ALTA, c(ASFALTO, 1), 2), t.l(a + 2, y0, b + 2, ALTA, c(ASFALTO, 9))
    for _ in range(26):          # crepe e macchie
        x, y = r.integers(LARGA), r.integers(y0 + 6, ALTA)
        for _ in range(int(r.integers(5, 16))):
            nx, ny = x + r.integers(-9, 10), y + r.integers(-2, 3)
            t.l(x, y, nx, ny, c(ASFALTO, 1))
            x, y = nx, ny
    # riflessi: strisce orizzontali più fitte sotto la loro luce
    for _ in range(620):
        y = int(r.integers(y0, ALTA))
        q = (y - y0) / (ALTA - y0)
        x = sole + r.normal() * (34 + 74 * q)
        t.r(x, y, r.integers(3, 8 + int(20 * q)), 1, c(CIELO, r.choice([6, 7, 9, 10])) if r.random() < 0.72 else c(PAGLIA, r.choice([9, 11, 12])))
    for cx, largo, toni, n in ((92, 60, (6, 7, 8, 10), 170), (262, 56, (0,), 170)):
        for _ in range(n):
            y = int(r.integers(264, ALTA))
            x = cx + r.normal() * largo
            t.r(x, y, r.integers(3, 18), 1, c(CIPRESSO, r.choice(toni) + 3) if len(toni) > 1 else c(TERRA, r.choice([7, 8, 9, 10])))
    for _ in range(330):
        y = int(r.integers(y0, ALTA))
        t.r(r.integers(LARGA), y, r.integers(2, 14), 1, c(NUVOLE, r.choice([2, 3, 4])))


POZZE = ((250, 334, 178, 11), (640, 344, 210, 12), (842, 318, 92, 7), (60, 350, 96, 9), (470, 316, 80, 5), (500, 357, 150, 6))


def bagnato(t):
    """Dove l'acqua fa da specchio: 255 nelle pozze, 128 sul cemento bagnato sotto l'auto, 0 all'asciutto. Le pozze si dipingono anche nella scena."""
    m = np.zeros((ALTA, LARGA), np.uint8)
    yy, xx = np.mgrid[0:ALTA, 0:LARGA]
    n = rumore(LARGA, ALTA, 34, 9) * 0.7 + rumore(LARGA, ALTA, 9, 10) * 0.3
    m[(yy > 300) & ((xx * 7 + yy * 13) % 5 < 3) & (n > 0.36)] = 128
    q = t.arr()
    r = np.random.default_rng(77)
    for x, y, rx, ry in POZZE:
        d = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 + (n - 0.5) * 1.5
        dentro = (d < 0.82) & (yy > 262)
        m[dentro] = 255
        su = np.clip(ORIZZONTE - (yy - y) * 3 - 26, 6, ORIZZONTE - 1)          # il cielo capovolto
        riflesso = q[su[dentro], np.clip(xx[dentro] + ((yy[dentro] * 5) % 3) - 1, 0, LARGA - 1)]
        chiaro = np.where(riflesso // 16 == CIELO, CIELO * 16 + np.clip(riflesso % 16 - 1, 0, 15), np.where(riflesso // 16 == NUVOLE, NUVOLE * 16 + np.clip(riflesso % 16 - 1, 0, 15), c(CIELO, 3)))
        q[dentro] = np.where(((yy + xx // 9) % 7 == 0)[dentro], c(CIELO, 9), chiaro)
        orlo = (d >= 0.82) & (d < 0.95) & (yy > 262)
        q[orlo] = c(ASFALTO, 1)
        for _ in range(int(rx / 9)):
            X, Y = int(x + (r.random() - 0.5) * rx * 1.3), int(y + (r.random() - 0.5) * ry)
            if 0 <= X < LARGA - 14 and 0 <= Y < ALTA and dentro[Y, X]:
                q[Y, X : X + int(r.integers(4, 13))] = c(NUVOLE, 13)
    t.metti(q)
    return m


def edificio(t, r):
    """Pacific Motors: mattoni, insegne al neon, la serranda alzata e la luce calda dentro."""
    X, B = 352, 262
    t.r(X, 10, 20, B - 10, c(NUVOLE, 0)), t.p(c(NUVOLE, 0), (X, 4), (X + 20, 12), (X + 20, 20), (X, 20))
    for y in range(18, B, 6):
        t.r(X, y, 20, 1, c(ASFALTO, 1))
    mattoni(t, 0, 14, X, B - 14, 13, 5, (3, 3, 4, 4, 5, 2), NUVOLE, c(ASFALTO, 1), 71)
    q = t.arr()          # i mattoni tirano al blu nella metà in ombra
    z = q[14:B, 0:X]
    n = rumore(X, B - 14, 40, 6) + np.linspace(0.35, -0.25, X)[None]
    xq = np.add.outer(np.arange(B - 14), np.arange(X)) % 2
    z[((n > 0.86) | ((n > 0.72) & (xq == 0))) & (z // 16 == NUVOLE)] = c(ASFALTO, 5)
    t.metti(q)
    t.r(0, 2, X + 6, 12, c(ASFALTO, 4)), t.r(0, 2, X + 6, 2, c(NEUTRO, 9)), t.r(0, 12, X + 6, 3, c(SISTEMA, 6)), t.r(X + 4, 2, 2, 12, c(TERRA, 10))
    for x in range(10, X, 58):
        t.r(x, 5, 1, 6, c(ASFALTO, 2))
    # l'interno: parete di fondo, scaffali, banco, paranco. Prospettiva verso il centro della scena
    x0, y0, x1 = 44, 92, 306
    t.r(x0 - 7, y0 - 6, x1 - x0 + 14, B - y0 + 6, c(SISTEMA, 6)), t.r(x0 - 6, y0 - 5, x1 - x0 + 12, B - y0 + 5, c(ASFALTO, 5)), t.r(x1 + 4, y0 - 5, 2, B - y0 + 5, c(TERRA, 9))
    t.r(x0, y0, x1 - x0, B - y0, c(TERRA, 2))
    for y in range(y0 + 16, 226, 5):
        for x in range(x0 + 14 - (y // 5 % 2) * 6, x1 - 8, 12):
            t.r(x, y, 11, 4, c(TERRA, 3 + int(r.integers(0, 2))))
    t.p(c(TERRA, 1), (x0, y0), (x0 + 14, y0 + 16), (x0 + 14, 226), (x0, B)), t.p(c(TERRA, 1), (x0, B), (x0 + 14, 226), (x1 - 6, 226), (x1, B))
    for i in range(1, 6):
        t.r(x0 + 14 - i * 2.4, 226 + i * 6, x1 - x0 - 16 + i * 3, 1, c(TERRA, 3))
    for y, n in ((132, 11), (156, 10), (180, 9)):          # scaffali pieni
        t.r(66, y, 118, 3, c(TERRA, 1)), t.r(66, y, 118, 1, c(PAGLIA, 8))
        x = 68
        for i in range(n):
            w, h = int(r.integers(6, 13)), int(r.integers(9, 19))
            ra, to = [(LUCI, 3), (CIPRESSO, 7), (PAGLIA, 9), (NEUTRO, 10), (MARE, 6), (LUCI, 8)][int(r.integers(6))]
            barattolo(t, x, y - h, w, h, ra, to, c(NEUTRO, 14) if r.random() < 0.4 else None)
            x += w + 2
    t.r(58, 206, 78, 5, c(PAGLIA, 7)), t.r(58, 206, 78, 1, c(PAGLIA, 11)), t.r(62, 211, 4, 28, c(TERRA, 0)), t.r(126, 211, 4, 28, c(TERRA, 0)), t.r(74, 214, 40, 18, c(TERRA, 4)), t.r(74, 221, 40, 1, c(TERRA, 1))
    for i, h in enumerate((9, 14, 11, 7, 12)):
        t.r(196 + i * 13, 122, 2, 3, c(CROMO, 5)), chiave(t, 196 + i * 13, 122, 15 + h, c(CROMO, 7), c(CROMO, 13))
    t.r(188, 116, 74, 50, c(TERRA, 1)), t.cornice(188, 116, 74, 50, c(PAGLIA, 7))
    for i, h in enumerate((22, 30, 26, 18, 34)):
        chiave(t, 197 + i * 13, 121, h, c(CROMO, 7), c(CROMO, 13))
    t.r(270, 112, 24, 32, c(NEUTRO, 13)), t.r(270, 112, 24, 13, c(CIELO, 9)), t.o(284, 120, 4, c(PAGLIA, 13)), t.r(270, 122, 24, 3, c(MARE, 5))          # il calendario
    for i in range(3):
        for j in range(5):
            t.r(272 + j * 4, 128 + i * 5, 3, 3, c(LUCI, 3) if (i, j) == (1, 3) else c(NEUTRO, 8))
    # serranda arrotolata e lampadine
    t.r(x0, y0, x1 - x0, 19, c(ASFALTO, 3))
    for i in range(4):
        t.r(x0, y0 + i * 5, x1 - x0, 1, c(ASFALTO, 8)), t.r(x0, y0 + 3 + i * 5, x1 - x0, 1, c(ASFALTO, 1))
    t.r(x0, y0 + 18, x1 - x0, 4, c(ASFALTO, 6)), t.r(x0, y0 + 18, x1 - x0, 1, c(CROMO, 11)), t.r(166, y0 + 20, 20, 4, c(SISTEMA, 6))
    for x in (116, 236):
        t.r(x, y0 + 22, 1, 10, c(SISTEMA, 6)), lampada(t, x, y0 + 32, 26)
        t.alone(x, y0 + 46, 88, 0.62, (255, 190, 96), 74)
    # insegna
    t.r(8, 26, 334, 44, c(SISTEMA, 6)), t.r(10, 28, 330, 40, c(ASFALTO, 1)), t.cornice(10, 28, 330, 40, c(ASFALTO, 5))
    for x in range(16, 338, 12):
        t.r(x, 30, 2, 2, c(LUCI, 9)), t.r(x, 64, 2, 2, c(LUCI, 9))
    t.neon("PACIFIC", 20, 34, c(SISTEMA, 1), c(SISTEMA, 12), (60, 210, 200), 2, 0.20, 0.5)
    t.neon("MOTORS", 196, 34, c(NEUTRO, 15), c(LUCI, 5), (255, 96, 50), 2, 0.20, 0.5)
    t.r(0, 20, X, 3, c(SISTEMA, 12)), t.r(0, 21, X, 1, c(NEUTRO, 14))
    f = np.zeros((ALTA, LARGA))
    f[8:62, 0 : X + 8] = (np.clip(1 - np.abs(np.arange(8, 62) - 21) / 26, 0, 1) ** 1.8)[:, None]
    t.luce(f * 0.34, (60, 200, 190))
    # lampade a collo d'oca sulla facciata
    for x in (24, 326):
        t.l(x, 74, x, 80, c(CROMO, 6), 2), lampada(t, x, 82, 22)
        cono(t, x, 92, 120, 20, 78, 0.55, (255, 186, 104))
    t.r(310, 132, 36, 26, c(SISTEMA, 6)), t.r(311, 133, 34, 24, c(ASFALTO, 2)), t.neon("OPEN", 316, 141, c(NEUTRO, 15), c(NUVOLE, 11), (255, 90, 120), 0, 0, 0.7)
    t.r(318, 172, 20, 26, c(NEUTRO, 12)), t.r(319, 173, 18, 11, c(LUCI, 3)), t.testo("NO", 328, 175, c(NEUTRO, 15), 0, True), t.r(321, 187, 14, 1, c(SISTEMA, 6)), t.r(321, 190, 11, 1, c(SISTEMA, 6)), t.r(321, 193, 13, 1, c(SISTEMA, 6))
    t.r(6, 78, 5, B - 78, c(ASFALTO, 3)), t.r(9, 78, 1, B - 78, c(ASFALTO, 8))
    for y in (96, 150, 204):
        t.r(4, y, 9, 4, c(ASFALTO, 5))
    # la luce che esce dalla porta sul piazzale
    yy, xx = np.mgrid[0:ALTA, 0:LARGA]
    q = (yy - B) / 74
    dentro = (yy >= B) & (xx > 44 - 60 * q) & (xx < 306 + 12 * q)
    t.luce(np.where(dentro, np.clip(0.44 * (1 - q), 0, 1), 0), (236, 120, 40), 6, True)
    # davanti: cassettiera, gomme, latte
    t.buio(np.where((yy > 270) & (yy < 300) & (xx > 10) & (xx < 156), 0.55 * np.clip(1 - np.abs(yy - 285) / 15, 0, 1), 0))
    cassettiera(t, 16, 204, 78, 76, 5)
    t.r(22, 188, 30, 15, c(SISTEMA, 6)), t.r(23, 189, 28, 13, c(CIPRESSO, 5)), t.r(25, 191, 12, 8, c(PAGLIA, 11)), t.o(44, 195, 3.5, c(CROMO, 11)), t.l(48, 189, 56, 176, c(CROMO, 11))          # la radio
    t.r(60, 190, 9, 13, c(LUCI, 3)), t.p(c(CROMO, 9), (62, 190), (67, 190), (74, 180), (72, 180)), t.r(76, 196, 13, 7, c(PAGLIA, 9)), t.r(76, 196, 13, 1, c(PAGLIA, 13))
    for i in range(5):
        gomma(t, 100 + (i % 2) * 2, 272 - i * 15, 56, 15, i in (1, 4))
    t.o(128, 212, 26, c(ASFALTO, 5), 5), t.o(128, 212, 15, c(SISTEMA, 6), 3)


# ------------------------------------------------------------------------------------------------------------------------- l'interno

PARETE = 296             # dove la parete di fondo incontra il pavimento


def interno():
    t = Tavola(LARGA, ALTA, c(ASFALTO, 2))
    r = np.random.default_rng(72)
    # la parete: mattoni dipinti a due colori, con la fascia
    mattoni(t, 0, 20, LARGA, 176, 15, 6, (4, 4, 5, 5, 6), NUVOLE, c(NUVOLE, 1), 5)
    q = t.arr()
    z = q[20:196]
    z[z // 16 == NUVOLE] = np.where(z[z // 16 == NUVOLE] % 16 >= 6, c(ASFALTO, 9), np.where(z[z // 16 == NUVOLE] % 16 >= 4, c(ASFALTO, 7), np.where(z[z // 16 == NUVOLE] % 16 >= 3, c(ASFALTO, 6), c(ASFALTO, 4))))
    t.metti(q)
    mattoni(t, 0, 200, LARGA, PARETE - 200, 15, 6, (3, 3, 4, 4, 5), CIPRESSO, c(CIPRESSO, 1), 6)
    t.r(0, 195, LARGA, 7, c(SISTEMA, 6)), t.r(0, 196, LARGA, 5, c(PAGLIA, 9)), t.r(0, 196, LARGA, 1, c(PAGLIA, 13)), t.r(0, PARETE - 8, LARGA, 8, c(ASFALTO, 2)), t.r(0, PARETE - 8, LARGA, 1, c(ASFALTO, 7))
    finestra(t, 14, 48, 184, 138)
    scaffale(t, r, 218, 52, 86, 140)
    pannello(t, 324, 74, 176, 112)
    # insegna al neon, orologio, cinghie, targhe
    t.r(520, 62, 176, 58, c(SISTEMA, 6)), t.r(522, 64, 172, 54, c(ASFALTO, 1)), t.cornice(522, 64, 172, 54, c(ASFALTO, 5))
    t.neon("KUSTOM", 536, 70, c(NEUTRO, 15), c(NUVOLE, 11), (255, 80, 130), 2, 0.18, 0.5), t.neon("SPEED SHOP", 550, 102, c(SISTEMA, 1), c(SISTEMA, 12), (60, 210, 200), 1, 0.0, 0.5)
    for i, (x, l) in enumerate(((530, 44), (546, 56), (562, 38), (578, 52), (594, 34))):
        t.r(x + 4, 126, 2, 4, c(CROMO, 12)), t.anello(x + 5, 128 + l / 2, 6, c(SISTEMA, 6), l / 2, 3), t.anello(x + 5, 128 + l / 2, 5, c(ASFALTO, 4), l / 2 - 1, 1)
    for x, y, s, a, b in ((618, 130, "PCH 545", (PAGLIA, 11), (SISTEMA, 6)), (622, 150, "ROD 32", (SISTEMA, 6), (PAGLIA, 12)), (616, 170, "KNG 440", (MARE, 4), (NEUTRO, 14))):
        t.r(x - 1, y - 1, 54, 17, c(SISTEMA, 6)), t.r(x, y, 52, 15, c(*a)), t.testo(s, x + 26, y + 4, c(*b), 0, True), t.r(x + 3, y + 2, 2, 1, c(CROMO, 12)), t.r(x + 47, y + 2, 2, 1, c(CROMO, 12))
    lavagna(t, 716, 44, 232, 146)
    banco_da_lavoro(t, r)
    bombole(t, 236, PARETE + 2)
    gomme_alla_parete(t)
    motore_sul_cavalletto(t, 772, PARETE + 8)
    cassettiera(t, 868, 208, 76, 84, 6)
    t.r(876, 190, 58, 17, c(SISTEMA, 6)), t.r(877, 191, 56, 16, c(LUCI, 2)), t.r(877, 191, 56, 2, c(LUCI, 5)), t.r(897, 186, 18, 4, c(CROMO, 9)), t.r(877, 200, 56, 1, c(LUCI, 0)), t.r(902, 198, 8, 5, c(CROMO, 12))
    soffitto(t)
    officina_a_terra(t, r)
    # le luci: due tubi, la lampada sul banco, il tramonto dalla finestra
    for x in (316, 604):
        cono(t, x, 40, 150, 150, 330, 0.40, (120, 176, 190))
    cono(t, 120, 214, 48, 30, 110, 0.7, (255, 190, 100))
    yy, xx = np.mgrid[0:ALTA, 0:LARGA]
    u = (xx - 20 - (yy - PARETE) * 1.6) / np.maximum(1, 170 + (yy - PARETE)) * 6          # i sei riquadri della vetrata, stesi a terra
    v = (yy - PARETE) / 17
    f = np.where((yy > PARETE) & (u > 0) & (u < 6) & (u % 1 > 0.10) & (v % 1 > 0.12), 0.34, 0)
    t.luce(f, (240, 104, 60), 6, True)
    for x in (316, 604):          # i tubi riflessi sul cemento lucido
        for y in range(PARETE + 8, ALTA, 3):
            w = 70 + 50 * sin(y * 1.7) * r.random()
            if 312 < y < 356:
                continue
            t.r(x + (x - 480) * (y - 222) / 260 - w / 2, y, w, 1, c(ASFALTO, 10 if y % 2 else 12))
    t.buio(np.where(yy < PARETE, np.clip((np.abs(xx - 480) - 380) / 260, 0, 0.35), 0))
    return t.arr()


def finestra(t, x, y, w, h):
    """La vetrata a riquadri di ferro, con il tramonto fuori."""
    f = cielo()
    fuori = Tavola(w, h)
    fuori.posa(f[300 - 104 :, 2560 - 110 : 2560 - 110 + w], 0, 0)
    for yy in range(104, h):
        fuori.r(0, yy, w, 1, c(MARE, 9 - (yy - 104) / 7))
        for k in range(6):
            fuori.r(110 - 26 + (yy * 37 + k * 23) % 52, yy, 5 + (yy + k) % 9, 1, c(PAGLIA, 10 + (yy + k) % 4))
    fuori.cosa(palma(15, 41, 7.0, 0.8), 40, h + 4), fuori.cosa(palma(19, 57, 7.4, -0.7), 156, h + 8)
    t.r(x - 6, y - 6, w + 12, h + 14, c(SISTEMA, 6)), t.r(x - 5, y - 5, w + 10, h + 10, c(ASFALTO, 4))
    t.posa(np.where(fuori.arr() == 0, c(CIELO, 1), fuori.arr()), x, y)
    for i in range(1, 6):
        t.r(x + i * w / 6 - 1, y, 3, h, c(ASFALTO, 1)), t.r(x + i * w / 6 + 1, y, 1, h, c(TERRA, 8))
    for i in range(1, 4):
        t.r(x, y + i * h / 4 - 1, w, 3, c(ASFALTO, 1)), t.r(x, y + i * h / 4 - 1, w, 1, c(TERRA, 8))
    for i, j in ((1, 0), (3, 2), (4, 1)):          # riflessi sui vetri
        a, b = x + i * w / 6 + 6, y + j * h / 4 + 6
        t.l(a, b + 16, a + 12, b, c(NUVOLE, 14)), t.l(a + 4, b + 18, a + 16, b + 2, c(NUVOLE, 12))
    t.r(x + 3 * w / 6 + 2, y + 2, w / 6 - 4, h / 4 - 4, c(TERRA, 6)), t.l(x + 3 * w / 6 + 4, y + 6, x + 4 * w / 6 - 5, y + h / 4 - 6, c(TERRA, 3))          # un vetro rotto, tappato con il cartone
    t.r(x - 8, y + h + 5, w + 16, 5, c(ASFALTO, 7)), t.r(x - 8, y + h + 5, w + 16, 1, c(TERRA, 10))


def scaffale(t, r, x, y, w, h):
    t.r(x - 2, y, w + 4, h, c(SISTEMA, 6)), t.r(x, y + 2, w, h - 2, c(TERRA, 1))
    for i in range(4):
        yy = y + 36 + i * 34
        k = x + 3
        while k < x + w - 9:
            q = r.random()
            if q < 0.55:
                bw, bh = int(r.integers(8, 13)), int(r.integers(12, 21))
                ra, to = [(LUCI, 3), (CIPRESSO, 7), (PAGLIA, 9), (NEUTRO, 11), (MARE, 6), (LUCI, 8), (VERDE, 7)][int(r.integers(7))]
                barattolo(t, k, yy - bh, bw, bh, ra, to, c(NEUTRO, 14) if r.random() < 0.5 else None)
            elif q < 0.85:
                bw, bh = int(r.integers(14, 24)), int(r.integers(9, 23))
                to = int(r.integers(5, 9))
                t.r(k, yy - bh, bw, bh, c(TERRA, to)), t.r(k, yy - bh, bw, 1, c(PAGLIA, 11)), t.r(k + bw * 0.4, yy - bh, 3, bh, c(PAGLIA, 7)), t.r(k + 2, yy - bh * 0.5, 6, 3, c(NEUTRO, 13))
            else:
                bw = 18
                t.anello(k + 8, yy - 9, 8, c(CROMO, 5), None, 3), t.anello(k + 8, yy - 9, 7, c(CROMO, 11)), t.o(k + 8, yy - 9, 2, c(CROMO, 13))
            k += bw + 2
        if yy < y + h:
            t.r(x, yy, w, 4, c(TERRA, 3)), t.r(x, yy, w, 1, c(PAGLIA, 9))
    t.r(x - 2, y, 3, h, c(TERRA, 5)), t.r(x + w - 1, y, 3, h, c(TERRA, 5)), t.r(x + w + 1, y, 1, h, c(PAGLIA, 9)), t.r(x - 4, y - 3, w + 8, 4, c(TERRA, 5)), t.r(x - 4, y - 3, w + 8, 1, c(PAGLIA, 11))


def pannello(t, x, y, w, h):
    """I ferri appesi, ognuno con la sua sagoma dipinta."""
    t.r(x - 3, y - 3, w + 6, h + 6, c(SISTEMA, 6)), t.r(x - 2, y - 2, w + 4, h + 4, c(TERRA, 5)), t.r(x, y, w, h, c(TERRA, 3))
    for yy in range(int(y) + 5, int(y + h), 8):
        for xx in range(int(x) + 5, int(x + w), 8):
            t.r(xx, yy, 1, 1, c(TERRA, 1))
    for i in range(8):          # chiavi in scala
        chiave(t, x + 9 + i * 9, y + 7, 46 - i * 3.6, c(CROMO, 7), c(CROMO, 13))
    # martelli, pinze, cacciaviti, seghetto, squadra
    for k, xx in enumerate((x + 88, x + 104)):
        t.r(xx + 3, y + 12, 3, 38, c(PAGLIA, 7)), t.r(xx + 5, y + 12, 1, 38, c(PAGLIA, 11)), t.r(xx - 2, y + 7, 14, 6 + k * 2, c(CROMO, 5)), t.r(xx - 2, y + 7, 14, 2, c(CROMO, 12))
    for k, xx in enumerate((x + 126, x + 142, x + 158)):
        t.l(xx, y + 7, xx + 3, y + 18, c(CROMO, 9), 2), t.l(xx + 8, y + 7, xx + 5, y + 18, c(CROMO, 12), 2), t.o(xx + 4, y + 19, 2.5, c(CROMO, 7))
        ra, to = ((LUCI, 3), (PAGLIA, 10), (CIPRESSO, 8))[k]
        t.l(xx + 2, y + 21, xx - 1, y + 42, c(ra, to), 3), t.l(xx + 6, y + 21, xx + 9, y + 42, c(ra, to + 1), 3)
    for i in range(7):
        ra, to = ((LUCI, 3), (PAGLIA, 11), (CIPRESSO, 9), (LUCI, 8))[i % 4]
        t.r(x + 10 + i * 9, y + 60, 4, 13, c(ra, to)), t.r(x + 13 + i * 9, y + 60, 1, 13, c(ra, to + 2)), t.r(x + 11 + i * 9, y + 73, 2, 16 + (i * 5) % 9, c(CROMO, 11))
    t.r(x + 82, y + 62, 62, 3, c(CROMO, 8)), t.r(x + 82, y + 62, 3, 14, c(CROMO, 8)), t.r(x + 130, y + 76, 3, 1, c(CROMO, 8)), t.r(x + 82, y + 76, 52, 2, c(CROMO, 12)), t.r(x + 134, y + 60, 9, 22, c(LUCI, 3)), t.r(x + 136, y + 65, 5, 11, c(TERRA, 3))          # il seghetto
    t.anello(x + 160, y + 78, 11, c(LUCI, 8), None, 3), t.anello(x + 160, y + 78, 8, c(LUCI, 6), None, 2), t.r(x + 158, y + 64, 4, 4, c(CROMO, 12))          # il cavo
    for i in range(9):          # le bussole
        q = 5 + i * 0.7
        t.o(x + 84 + i * 8 * (1 + i * 0.03), y + 98, q * 0.62, c(CROMO, 5)), t.o(x + 84 + i * 8 * (1 + i * 0.03), y + 97, q * 0.40, c(CROMO, 13)), t.r(x + 83 + i * 8 * (1 + i * 0.03), y + 96, 2, 2, c(SISTEMA, 6))


def lavagna(t, x, y, w, h):
    """La lavagna delle prove: i numeri ce li scrive il gioco."""
    t.r(x - 6, y - 6, w + 12, h + 12, c(SISTEMA, 6)), t.r(x - 5, y - 5, w + 10, h + 10, c(PAGLIA, 6)), t.r(x - 5, y - 5, w + 10, 2, c(PAGLIA, 10)), t.r(x - 2, y - 2, w + 4, h + 4, c(TERRA, 2)), t.r(x, y, w, h, c(CIPRESSO, 2))
    n = rumore(w, h, 30, 3) * 0.6 + rumore(w, h, 5, 4) * 0.4
    q = t.arr()
    z = q[y : y + h, x : x + w]
    yy, xx = np.mgrid[0:h, 0:w]
    z[(n > 0.62) & ((xx + yy) % 2 == 0)] = c(CIPRESSO, 3)          # gesso mal cancellato
    t.metti(q)
    t.r(x - 6, y + h + 5, w + 12, 5, c(PAGLIA, 7)), t.r(x - 6, y + h + 5, w + 12, 1, c(PAGLIA, 11))
    for i, (ra, to) in enumerate(((NEUTRO, 14), (PAGLIA, 12), (NUVOLE, 11))):
        t.r(x + 14 + i * 14, y + h + 3, 9, 2, c(ra, to))
    t.r(x + w - 34, y + h, 24, 5, c(TERRA, 6)), t.r(x + w - 34, y + h + 3, 24, 2, c(NEUTRO, 10))


def banco_da_lavoro(t, r):
    y = 232
    t.r(0, y, 206, 8, c(SISTEMA, 6)), t.r(0, y, 206, 6, c(PAGLIA, 6)), t.r(0, y, 206, 2, c(PAGLIA, 11))
    for x in range(8, 200, 17):
        t.r(x, y + 3, int(r.integers(5, 14)), 1, c(PAGLIA, 4))
    t.r(4, y + 8, 200, PARETE - y - 8 + 4, c(TERRA, 1))
    for x in (6, 72):
        t.r(x, y + 10, 62, 52, c(TERRA, 3)), t.r(x, y + 10, 62, 1, c(TERRA, 7))
        for i in range(3):
            t.r(x + 3, y + 13 + i * 16, 56, 14, c(TERRA, 5)), t.r(x + 3, y + 13 + i * 16, 56, 1, c(PAGLIA, 9)), t.r(x + 24, y + 18 + i * 16, 14, 3, c(CROMO, 11)), t.r(x + 24, y + 21 + i * 16, 14, 1, c(TERRA, 1))
    t.r(140, y + 40, 60, 4, c(TERRA, 5)), t.r(140, y + 40, 60, 1, c(PAGLIA, 9)), t.r(146, y + 20, 22, 20, c(LUCI, 2)), t.r(146, y + 20, 22, 2, c(LUCI, 4)), t.r(172, y + 26, 24, 14, c(CIPRESSO, 6)), t.r(172, y + 26, 24, 2, c(CIPRESSO, 10)), t.r(144, y + 47, 48, 13, c(ASFALTO, 5)), t.r(144, y + 47, 48, 2, c(ASFALTO, 9)), t.r(198, y + 8, 6, 60, c(PAGLIA, 6)), t.r(203, y + 8, 1, 60, c(PAGLIA, 10))
    # sopra: trapano a colonna, morsa, lampada, barattolo di matite, carburatore smontato, caffè
    t.r(18, 196, 6, 34, c(CROMO, 6)), t.r(22, 192, 2, 38, c(CROMO, 12)), t.r(8, 228, 32, 5, c(CIPRESSO, 5)), t.r(10, 188, 34, 13, c(CIPRESSO, 6)), t.r(10, 188, 34, 2, c(CIPRESSO, 11)), t.r(36, 201, 5, 8, c(CROMO, 8)), t.r(38, 209, 2, 8, c(CROMO, 13)), t.l(42, 194, 54, 200, c(CROMO, 11)), t.o(55, 201, 2.4, c(LUCI, 4)), t.r(26, 219, 20, 3, c(CIPRESSO, 7))
    t.r(176, 222, 20, 10, c(MARE, 4)), t.r(170, 212, 32, 11, c(MARE, 6)), t.r(170, 212, 32, 2, c(MARE, 10)), t.r(184, 210, 3, 13, c(SISTEMA, 6)), t.r(202, 216, 10, 3, c(CROMO, 9)), t.r(211, 210, 2, 14, c(CROMO, 13))
    t.l(120, 232, 112, 214, c(CROMO, 6), 2), t.l(112, 214, 122, 204, c(CROMO, 9), 2), lampada(t, 122, 204, 26), t.r(114, 229, 14, 3, c(ASFALTO, 5))
    t.r(66, 218, 10, 14, c(CROMO, 9)), t.r(66, 218, 10, 1, c(CROMO, 13)), t.l(68, 218, 66, 208, c(PAGLIA, 11)), t.l(71, 218, 72, 206, c(LUCI, 4)), t.l(74, 218, 78, 209, c(CIPRESSO, 9))
    t.r(84, 222, 20, 10, c(PAGLIA, 7)), t.r(84, 218, 20, 5, c(PAGLIA, 9)), t.r(86, 214, 7, 5, c(CROMO, 7)), t.r(95, 214, 7, 5, c(CROMO, 7)), t.r(84, 218, 20, 1, c(PAGLIA, 13)), t.r(136, 222, 9, 10, c(NEUTRO, 13)), t.anello(146, 227, 3, c(NEUTRO, 12)), t.r(136, 225, 9, 2, c(LUCI, 3))
    t.r(150, 226, 16, 6, c(TERRA, 6)), t.r(151, 224, 14, 3, c(CROMO, 9))


def bombole(t, x, y):
    for k, (ra, to, h) in enumerate(((VERDE, 5, 104), (LUCI, 2, 92))):
        X = x + k * 24
        for i in range(20):
            q = i / 19
            su = round((1 - (1 - (2 * q - 1) ** 2) ** 0.5) * 9)
            t.r(X + i, y - h + su, 1, h - su, c(ra, to + (3 if 0.55 < q < 0.78 else 0 if q > 0.2 else -2)))
        t.r(X + 6, y - h - 8, 8, 10, c(PAGLIA, 8)), t.r(X + 11, y - h - 8, 2, 10, c(PAGLIA, 12)), t.o(X + 3, y - h - 6, 4.5, c(CROMO, 5)), t.o(X + 3, y - h - 6, 3.2, c(NEUTRO, 14)), t.l(X + 3, y - h - 6, X + 5, y - h - 8, c(LUCI, 3))
        t.r(X, y - h * 0.55, 20, 3, c(CROMO, 8)), t.r(X + 3, y - h * 0.8, 14, 8, c(NEUTRO, 13))
    for k, col in enumerate((c(VERDE, 7), c(LUCI, 3))):
        prec = None
        for i in range(31):
            q = i / 30
            p_ = (x + 6 + k * 24 + 34 * q - k * 24 * q, y - 98 + k * 12 + 66 * q + 16 * sin(q * 9 + k))
            if prec:
                t.l(*prec, *p_, col, 2)
            prec = p_
    t.r(x - 3, y - 4, 52, 5, c(ASFALTO, 5)), t.r(x - 3, y - 4, 52, 1, c(ASFALTO, 10))


def gomme_alla_parete(t):
    """Due file di gomme nuove, dietro l'auto: si vedono quando è sul ponte."""
    t.r(322, 286, 374, 4, c(CROMO, 5)), t.r(322, 286, 374, 1, c(CROMO, 11))
    for x in (324, 508, 692):
        t.r(x, 212, 4, 84, c(CROMO, 4)), t.r(x + 3, 212, 1, 84, c(CROMO, 11))
    for i in range(16):
        x = 334 + i * 22.6
        if 11 > i > 5:
            continue
        for k in range(18):
            q = (k + 0.5) / 18 * 2 - 1
            su = round((1 - (1 - q * q) ** 0.5) * 9)
            t.r(x + k, 222 + su, 1, 64 - 2 * su, c(ASFALTO, 1 if k in (4, 9, 13) else 5 if k > 11 else 3))
        if i % 3 != 1:
            t.r(x + 16, 236, 1, 36, c(NEUTRO, 12))
        t.r(x + 5, 226, 8, 5, c(PAGLIA, 11))
    t.r(464, 216, 34, 70, c(SISTEMA, 6)), t.r(465, 217, 32, 69, c(CIPRESSO, 6))          # l'armadietto
    for i in range(3):
        t.r(469, 222 + i * 4, 24, 2, c(CIPRESSO, 3))
    t.r(490, 246, 3, 9, c(CROMO, 12)), t.testo("LUBE", 481, 262, c(NEUTRO, 14), 0, True)
    t.r(512, 236, 60, 50, c(LUCI, 2)), t.r(512, 236, 60, 2, c(LUCI, 5)), t.r(515, 252, 54, 14, c(NEUTRO, 13)), t.testo("OIL 30W", 542, 256, c(LUCI, 2), 0, True)
    for i in range(6):
        t.r(516 + i * 9, 240, 6, 8, c(LUCI, 0))


def motore_sul_cavalletto(t, x, y):
    """Un V8 in attesa, appeso al cavalletto: coperchi, filtro, collettori."""
    t.l(x - 34, y, x + 34, y, c(LUCI, 3), 4), t.l(x - 28, y - 2, x - 4, y - 46, c(LUCI, 2), 4), t.r(x - 3, y - 56, 8, 56, c(LUCI, 3)), t.r(x + 3, y - 56, 2, 56, c(LUCI, 5))
    for q in (-32, 32):
        t.o(x + q, y + 1, 4, c(SISTEMA, 6)), t.o(x + q, y + 1, 2, c(CROMO, 9))
    t.p(c(MARE, 4), (x - 24, y - 36), (x + 22, y - 36), (x + 17, y - 22), (x - 19, y - 22)), t.p(c(CROMO, 4), (x - 26, y - 58), (x + 24, y - 58), (x + 22, y - 36), (x - 24, y - 36))
    for s in (-1, 1):
        t.p(c(MARE, 5), (x + s * 8, y - 64), (x + s * 26, y - 82), (x + s * 42, y - 66), (x + s * 26, y - 46)), t.p(c(CROMO, 10), (x + s * 22, y - 86), (x + s * 30, y - 90), (x + s * 48, y - 72), (x + s * 42, y - 65))
        t.l(x + s * 30, y - 89, x + s * 47, y - 72, c(CROMO, 14))
        for i in range(3):
            t.l(x + s * (40 - i * 5), y - 60 + i * 5, x + s * (46 - i * 3), y - 48 + i * 5, c(TERRA, 5 + i), 3)
    t.r(x - 8, y - 88, 16, 14, c(CROMO, 7)), t.r(x - 8, y - 88, 16, 1, c(CROMO, 13)), t.r(x - 22, y - 100, 44, 12, c(SISTEMA, 6)), t.tubo(x - 21, y - 99, 42, 10, CROMO, (14, 11, 8, 5), True), t.r(x - 4, y - 103, 8, 3, c(CROMO, 12))
    t.o(x, y - 46, 11, c(SISTEMA, 6)), t.o(x, y - 46, 9.5, c(CROMO, 7)), t.o(x, y - 46, 5, c(CROMO, 4)), t.o(x + 2, y - 48, 2, c(CROMO, 13))


def soffitto(t):
    t.r(0, 0, LARGA, 22, c(ASFALTO, 1)), t.r(0, 18, LARGA, 5, c(ASFALTO, 4)), t.r(0, 18, LARGA, 1, c(ASFALTO, 8)), t.r(0, 22, LARGA, 1, c(SISTEMA, 6))
    for x in range(-10, LARGA, 44):
        t.l(x, 18, x + 22, 2, c(ASFALTO, 3), 3), t.l(x + 22, 2, x + 44, 18, c(ASFALTO, 3), 3), t.l(x, 17, x + 22, 1, c(ASFALTO, 7)), t.r(x + 20, 0, 5, 4, c(ASFALTO, 6))
    t.r(0, 0, LARGA, 2, c(ASFALTO, 5))
    for x in (316, 604):
        for q in (-62, 62):
            t.r(x + q, 22, 1, 10, c(CROMO, 7))
        t.r(x - 82, 30, 164, 6, c(SISTEMA, 6)), t.r(x - 80, 30, 160, 4, c(CROMO, 7)), t.r(x - 80, 30, 160, 1, c(CROMO, 12)), t.r(x - 76, 36, 152, 4, c(CIPRESSO, 13)), t.r(x - 74, 37, 148, 2, c(NEUTRO, 15))
    t.alone(316, 38, 120, 0.4, (140, 200, 200), 26), t.alone(604, 38, 120, 0.4, (140, 200, 200), 26)


BOTOLA = 436


def officina_a_terra(t, r):
    """Cemento lucido, la botola del ponte con le strisce, macchie d'olio, il carrello e il cric."""
    y0 = PARETE
    yy, xx = np.mgrid[y0:ALTA, 0:LARGA]
    n = rumore(LARGA, ALTA - y0, 44, 13) * 0.6 + rumore(LARGA, ALTA - y0, 9, 14) * 0.4
    righe = np.repeat(np.random.default_rng(8).random((ALTA - y0, LARGA // 16 + 1)), 16, 1)[:, :LARGA]
    q = t.arr()
    q[y0:] = ASFALTO * 16 + gradini(6.4 + 2.6 * (n - 0.5) * 2 + (righe - 0.5) * 1.4 - np.abs(xx - 480) / 300, 1, 0.12)
    t.metti(q)
    t.r(0, y0, LARGA, 3, c(ASFALTO, 2))
    for k in range(-9, 10):
        a, b = 480 + k * 74, 480 + k * 74 * (ALTA - 222) / (y0 - 222)
        t.l(a, y0, b, ALTA, c(ASFALTO, 3)), t.l(a + 1, y0, b + 1, ALTA, c(ASFALTO, 9))
    for y in (310, 336):
        t.r(0, y, LARGA, 1, c(ASFALTO, 3)), t.r(0, y + 1, LARGA, 1, c(ASFALTO, 9))
    # la botola del ponte, centrata su BOTOLA: il gioco mette il pistone lì (PONTE_X in engine/app/garage.cpp)
    m = BOTOLA
    a = [(m - 150, 316), (m + 150, 316), (m + 196, 354), (m - 196, 354)]
    t.p(c(ASFALTO, 3), *a)
    for i in range(24):
        u, v = i / 24, (i + 0.5) / 24
        for (xa, ya), (xb, yb), s in ((a[0], a[1], 5), (a[3], a[2], 7)):
            t.p(c(PAGLIA, 10) if i % 2 == 0 else c(SISTEMA, 6), (xa + (xb - xa) * u, ya), (xa + (xb - xa) * (u + 1 / 24), ya), (xa + (xb - xa) * (u + 1 / 24) - 4, ya + s), (xa + (xb - xa) * u - 4, ya + s))
    t.p(c(ASFALTO, 5), (m - 138, 324), (m + 138, 324), (m + 174, 350), (m - 174, 350)), t.l(m - 138, 324, m + 138, 324, c(ASFALTO, 9)), t.o(m, 334, 34, c(ASFALTO, 2), 7), t.anello(m, 334, 34, c(CROMO, 9), 7)
    for i in range(12):
        t.o(m - 120 + i * 22 + (i > 5) * 8, 330, 1.4, c(CROMO, 10), 1), t.o(m - 150 + i * 26 + (i > 5) * 8, 346, 1.4, c(CROMO, 10), 1)
    for x, y, w, h in ((176, 330, 44, 7), (742, 346, 58, 8), (690, 322, 26, 4), (258, 352, 30, 5)):
        t.o(x, y, w, c(ASFALTO, 3), h), t.o(x + 5, y + 1, w * 0.62, c(ASFALTO, 1), h * 0.6), t.r(x - w * 0.2, y - 1, w * 0.5, 1, c(NUVOLE, 5)), t.r(x + 2, y + 1, w * 0.3, 1, c(CIPRESSO, 8))
    # il cric a carrello, davanti a sinistra
    x, y = 60, 352
    t.p(c(LUCI, 1), (x, y - 4), (x + 78, y - 4), (x + 70, y - 18), (x + 14, y - 20)), t.p(c(LUCI, 3), (x + 4, y - 7), (x + 76, y - 7), (x + 68, y - 17), (x + 14, y - 19)), t.r(x + 14, y - 19, 54, 2, c(LUCI, 5))
    t.p(c(LUCI, 2), (x + 34, y - 14), (x + 44, y - 14), (x + 66, y - 30), (x + 60, y - 32)), t.r(x + 54, y - 35, 18, 4, c(CROMO, 9)), t.r(x + 54, y - 35, 18, 1, c(CROMO, 13))
    t.l(x + 12, y - 14, x - 34, y - 62, c(CROMO, 6), 4), t.l(x + 11, y - 15, x - 35, y - 63, c(CROMO, 12)), t.l(x - 26, y - 52, x - 38, y - 66, c(ASFALTO, 1), 6)
    for q, s in ((10, 6), (72, 7)):
        t.o(x + q, y - 3, s, c(SISTEMA, 6)), t.o(x + q, y - 3, s - 2, c(CROMO, 7)), t.o(x + q, y - 3, 1.5, c(CROMO, 13))
    # la cassetta aperta, davanti a destra
    x, y = 836, 354
    t.r(x, y - 20, 80, 20, c(SISTEMA, 6)), t.r(x + 1, y - 19, 78, 18, c(CIPRESSO, 5)), t.r(x + 1, y - 19, 78, 2, c(CIPRESSO, 9)), t.r(x + 34, y - 12, 12, 6, c(CROMO, 10))
    t.p(c(CIPRESSO, 4), (x, y - 20), (x + 80, y - 20), (x + 86, y - 40), (x + 6, y - 40)), t.p(c(CIPRESSO, 2), (x + 4, y - 22), (x + 77, y - 22), (x + 82, y - 38), (x + 9, y - 38))
    for i in range(6):
        t.l(x + 10 + i * 11, y - 20, x + 16 + i * 11, y - 28 - (i * 7) % 6, c(CROMO, 9 + i % 4), 2)
    t.l(x - 40, y + 2, x - 8, y - 4, c(CROMO, 9), 3), t.l(x - 40, y + 1, x - 8, y - 5, c(CROMO, 13)), t.o(x - 42, y + 2, 4, c(CROMO, 8)), t.r(x - 45, y + 1, 4, 2, c(ASFALTO, 5))


# ------------------------------------------------------------------------------------------------------------------------- uscita

def main():
    from concurrent.futures import ProcessPoolExecutor

    from fogli import salva
    dove = Path(sys.argv[2]) if sys.argv[1:2] == ["--prova"] else USCITA
    dove.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        a, b = ex.submit(piazzale), ex.submit(interno)
        (scena, specchio), dentro = a.result(), b.result()
    for nome, q in (("piazzale", scena), ("interno", dentro)):
        assert not np.isin(q // 16, (12, 13, 14)).any(), f"{nome}: usa una rampa VERNICE"
        salva(q, PAL, dove / f"{nome}.png")
        print(nome, q.shape[1], "x", q.shape[0], len(np.unique(q)), "colori")
    salva(specchio, PAL, dove / "piazzale_acqua.png")


if __name__ == "__main__":
    main()
