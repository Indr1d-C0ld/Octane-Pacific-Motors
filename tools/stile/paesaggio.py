#!/usr/bin/env python3
"""Sprite del paesaggio e fondali della Litoranea, disegnati pixel per pixel nei colori della tavolozza.

  python3 tools/stile/paesaggio.py                     rifà data/sprite/paesaggio.png/.fgl e data/sprite/litoranea_cielo.png
  python3 tools/stile/paesaggio.py --prova file.png    una tavola con tutto, per guardare la mano

Ogni oggetto si disegna daccapo a ogni misura (px per metro): da lontano non è una riduzione impastata, è un disegno più piccolo.
Il sole è basso, davanti e a destra: luce sul lato destro e in alto, ombre viola e blu.
"""
import sys
from math import cos, exp, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RADICE = Path(__file__).resolve().parents[2]
USCITA = RADICE / "data/sprite"
RAMPE = "SISTEMA ASFALTO NEUTRO TERRA PAGLIA VERDE CIPRESSO MARE CIELO NUVOLE CROMO VETRO VERNICE_A VERNICE_B VERNICE_C LUCI".split()
SISTEMA, ASFALTO, NEUTRO, TERRA, PAGLIA, VERDE, CIPRESSO, MARE, CIELO, NUVOLE, CROMO, VETRO, VERN_A, VERN_B, VERN_C, LUCI = range(16)
MISURE = (96, 68, 48, 34, 24, 17, 12, 8.5, 6, 4.2, 3)
PAL = np.frombuffer((RADICE / "data/palette/tramonto.pal").read_bytes(), np.uint8).reshape(256, 3)

ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%<>#/.-+!?"
FORME = """7e0909097e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e41415132 7f0808087f 417f41 204040403f 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e 7f09090906 3e4151215e 7f09192946 2649494932 01017f0101 3f4040403f 1f2040201f 7f2018207f 6314081463 0304780403 6151494543
3e4549513e 42417f4040 6251494946 2241494936 1814127f10 2745454539 3e49494932 0101710d03 3649494936 264949493e
244a7f4a12 2313086462 08142241 41221408 147f147f14 40201008040201 6060 08080808 08083e0808 5f 0201510906"""
LETTERE = dict(zip(ABC, map(bytes.fromhex, FORME.split())))      # le lettere di gioco/lettere.py


def c(rampa, tono):
    return rampa * 16 + int(max(0, min(15, round(tono))))


def lettere(testo, doppio=0):
    """Una scritta come maschera; `doppio`: quante volte si raddoppia con gli spigoli smussati (Scale2x)."""
    col = []
    for k in testo:
        col += [[b >> j & 1 for j in range(7)] for b in LETTERE.get(k, bytes(3))] + [[0] * 7]
    a = np.array(col[:-1], bool).T
    for _ in range(doppio):
        p = np.pad(a, 1)
        B, D, F, H, E = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1], a
        u = np.zeros((a.shape[0] * 2, a.shape[1] * 2), bool)
        d = (B != H) & (D != F)
        u[::2, ::2], u[::2, 1::2] = np.where(d & (D == B), D, E), np.where(d & (B == F), F, E)
        u[1::2, ::2], u[1::2, 1::2] = np.where(d & (D == H), D, E), np.where(d & (H == F), F, E)
        a = u
    return a


class Foglio:
    """Un disegno in metri, con l'ancora in basso al centro: x verso destra, y verso l'alto."""

    def __init__(self, larga, alta, m, sotto=0.15):
        self.m, self.w, self.h = m, int(larga * m) + 4, int((alta + sotto) * m) + 4
        self.ax, self.ay = self.w // 2, self.h - 2 - int(sotto * m)
        self.im = Image.new("L", (self.w, self.h), 0)
        self.d = ImageDraw.Draw(self.im)

    def p(self, x, y):
        return self.ax + x * self.m, self.ay - y * self.m

    def rett(self, x0, y0, x1, y1, col, minimo=1):
        a, b = self.p(x0, y1), self.p(x1, y0)
        X0, Y0 = round(a[0]), round(a[1])
        self.d.rectangle([X0, Y0, max(X0 + minimo - 1, round(b[0]) - 1), max(Y0 + minimo - 1, round(b[1]) - 1)], fill=col)

    def linea(self, x0, y0, x1, y1, col, s=1):
        self.d.line([self.p(x0, y0), self.p(x1, y1)], fill=col, width=max(1, int(s)))

    def poli(self, punti, col):
        self.d.polygon([self.p(*q) for q in punti], fill=col)

    def tondo(self, x, y, r, col, ry=None):
        X, Y = self.p(x, y)
        a, b = r * self.m, (ry or r) * self.m
        self.d.ellipse([X - a, Y - b, X + a, Y + b], fill=col)

    def arr(self):
        return np.array(self.im)

    def metti(self, a):
        self.im = Image.fromarray(a.astype(np.uint8))
        self.d = ImageDraw.Draw(self.im)

    def scritta(self, testo, x, y, alta, col):
        """Alta `alta` metri, centrata in x, con la base a y: scelta fra le misure intere, mai sfumata."""
        n = 0
        while 7 * 2 ** (n + 1) <= alta * self.m * 1.15 and n < 4:
            n += 1
        a = lettere(testo, n)
        k = alta * self.m / a.shape[0]
        if k < 0.75:
            return
        if k > 1.25 or k < 0.9:
            a = np.array(Image.fromarray(a.astype(np.uint8) * 255).resize((max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), Image.BOX)) > 110
        X, Y = self.p(x, y)
        q = self.arr()
        X, Y = round(X - a.shape[1] / 2), round(Y - a.shape[0])
        H, W = min(a.shape[0], self.h - Y), min(a.shape[1], self.w - X)
        if X < 0 or Y < 0 or H < 1 or W < 1:
            return
        z = q[Y : Y + H, X : X + W]
        z[a[:H, :W]] = col
        self.metti(q)


# ------------------------------------------------------------------------------------------------------------------------- gli attrezzi della mano

def rumore(w, h, passo, seme):
    r = np.random.default_rng(seme)
    gx, gy = int(w / passo) + 3, int(h / passo) + 3
    g = r.random((gy, gx))
    x, y = np.arange(w) / passo, np.arange(h) / passo
    i, j = x.astype(int), y.astype(int)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), (fy * fy * (3 - 2 * fy))[:, None]
    a = g[j][:, i] * (1 - fx) + g[j][:, i + 1] * fx
    b = g[j + 1][:, i] * (1 - fx) + g[j + 1][:, i + 1] * fx
    return a * (1 - fy) + b * fy


def gradini(t, passo=2, largo=0.16):
    """Toni a campiture con la scacchiera sul confine."""
    q = t / passo
    b = np.floor(q)
    r = q - b
    yy, xx = np.mgrid[0 : t.shape[0], 0 : t.shape[1]]
    return np.clip((b + np.where(r < 0.5 - largo, 0, np.where(r > 0.5 + largo, 1, (xx + yy) & 1))) * passo, 0, 15).astype(int)


def bordo(a, col, tono_minimo=0):
    """Il contorno scuro attorno alla sagoma, dentro la sagoma."""
    s = np.pad(a > 0, 1)
    dentro = s[:-2, 1:-1] & s[2:, 1:-1] & s[1:-1, :-2] & s[1:-1, 2:]
    return np.where((a > 0) & ~dentro, col, a)


def chioma(f, x, y, rx, ry, seme, rampa=CIPRESSO, base=3.0, luce=5.5, grana=0.13):
    """Una massa di foglie: ciuffi tondi sovrapposti, ognuno chiaro in alto a destra e scuro in basso a sinistra."""
    r = np.random.default_rng(seme)
    m = f.m
    a = f.arr()
    n = max(5, int(26 * (rx * ry) ** 0.5))
    ciuffi = []
    for _ in range(n):
        an, d = r.random() * 2 * pi, r.random() ** 0.6
        ciuffi.append((x + rx * d * cos(an), y + ry * d * sin(an), (0.34 + 0.30 * r.random()) * (rx * ry) ** 0.5 * (1.15 - 0.5 * d)))
    ciuffi.sort(key=lambda q: -(q[1] + 0.35 * q[0]) + r.random() * 0.3 * ry)       # dietro quelli in luce, davanti quelli in ombra
    ciuffi.reverse()
    yy, xx = np.mgrid[0 : f.h, 0 : f.w]
    grano = rumore(f.w, f.h, max(1.6, grana * m), seme + 1)
    for cx, cy, cr in ciuffi:
        X, Y = f.p(cx, cy)
        R = max(1.2, cr * m)
        x0, x1, y0, y1 = max(0, int(X - R - 2)), min(f.w, int(X + R + 3)), max(0, int(Y - R - 2)), min(f.h, int(Y + R + 3))
        if x0 >= x1 or y0 >= y1:
            continue
        dx, dy = (xx[y0:y1, x0:x1] - X) / R, (yy[y0:y1, x0:x1] - Y) / R
        g = grano[y0:y1, x0:x1]
        dentro = dx * dx + dy * dy < 0.72 + 0.62 * g
        su = (cy - y) / ry * 0.5 + (cx - x) / rx * 0.35
        t = base + luce * (0.5 * (dx * 0.62 - dy * 0.78) + 0.5 * su + 0.9 * (g - 0.5))
        z = a[y0:y1, x0:x1]
        z[dentro] = (rampa * 16 + gradini(t))[dentro]
    a[a == 0] = 0
    f.metti(a)


# ------------------------------------------------------------------------------------------------------------------------- gli oggetti

def palma(m, seme, alta=8.6, storta=0.9):
    r = np.random.default_rng(seme)
    f = Foglio(7.6 + abs(storta), alta + 2.4, m)
    # tronco: anelli, ombra a sinistra, filo d'arancio a destra
    n = int(alta * m)
    cima = (0, 0)
    for i in range(n):
        q = i / max(1, n - 1)
        x, largo = storta * (q ** 1.7) - storta * 0.35, 0.21 * (1 - 0.42 * q) + 0.12 * exp(-q * 22)
        X, Y = f.p(x, q * alta)
        a, b = round(X - largo * m), max(round(X - largo * m) + 1, round(X + largo * m))
        anello = int(q * alta / 0.24 + 0.3 * sin(i)) % 2 if m >= 17 else 0
        L = b - a
        for x_ in range(a, b):
            k = (x_ - a + 0.5) / L
            t = 1 if k < 0.30 else 3 if k < 0.62 else 5
            if k > 0.84 and L > 2:
                t = 9
            if anello and (q * alta / 0.24) % 1 < 0.35:
                t = max(0, t - 2)
            if 0 <= round(Y) < f.h:
                f.d.point((x_, round(Y)), fill=c(TERRA, t))
        cima = (x, q * alta)
    x0, y0 = cima
    # foglie secche appese, poi le fronde: prima quelle dietro, più scure, poi quelle davanti
    for _ in range(int(16 if m > 20 else 7)):
        an = r.random() * pi
        f.linea(x0 + 0.1 * cos(an), y0 - 0.05, x0 + 0.5 * cos(an), y0 - 0.55 - 0.7 * r.random(), c(TERRA, 3 + 3 * r.random()), max(1, m / 40))
    fronde = []
    N = 26
    for i in range(N):
        an = 2 * pi * (i * 0.618 + 0.12 * r.random())
        fronde.append((sin(an) + 0.5 * (i % 3 - 1), an, (2.5 + 0.9 * r.random()) * (1 - 0.18 * (i % 3 == 2)), i % 3))
    fronde.sort()
    for _, an, lunga, giro in reversed(fronde):      # prima quelle dietro e in alto, poi quelle davanti; giro 0 basse, 1 a mezz'aria, 2 dritte in su
        lato, prof = cos(an), sin(an)
        sale = (0.55, 1.45, 2.45)[giro] + 0.45 * r.random()
        cade = (1.95, 1.75, 1.35)[giro] + 0.45 * abs(lato)
        fuori = (0.40 + 0.60 * abs(lato) ** 0.6) * (1.0, 1.0, 0.72)[giro]
        scura = prof > 0.05 or giro == 0
        passi = max(7, int(lunga * m * 0.8))
        prec = None
        spina = []
        for k in range(passi + 1):
            q = k / passi
            spina.append((x0 + lato * lunga * (q - 0.12 * q * q) * fuori, y0 + sale * q - (sale + cade) * q * q, q))
        verso = 1 if lato >= 0 else -1
        for lt in (-1, 1):            # le foglioline: prima quelle sotto, scure, poi quelle sopra, che prendono la luce
            for k, (x, y, q) in enumerate(spina):
                if q < 0.07 or (m >= 40 and k % 2):
                    continue
                lf = 0.84 * sin(pi * min(1, 0.16 + 0.84 * q)) ** 0.62 * (0.85 + 0.3 * r.random())
                dx, dy = (verso * 0.34 * lf, -0.92 * lf) if lt < 0 else (verso * (0.42 + 0.2 * q) * lf, (0.36 - 1.05 * q) * lf)
                t_ = (1.6 if scura else 3.0) + (3.2 if lt > 0 else 0) + (1.6 if lato > 0.2 else 0) + 1.6 * r.random()
                f.linea(x, y, x + dx, y + dy, c(CIPRESSO if scura or lt < 0 else VERDE, t_ + (1.5 if lt > 0 and not scura else 0)), max(1, m / 44))
        for (xa, ya, _), (xb, yb, q) in zip(spina, spina[1:]):
            f.linea(xa, ya, xb, yb, c(CIPRESSO, 7) if scura else c(PAGLIA, 9 if lato > 0 else 6), max(1, m / 40))
    for i in range(5):
        f.tondo(x0 + 0.13 * (i - 2) * 0.7, y0 - 0.12 - 0.08 * (i % 2), 0.10, c(TERRA, 4 + i))
    return f


def cipresso(m, seme):
    """Il cipresso di Monterey: tronco storto, chiome piatte pettinate dal vento di mare."""
    r = np.random.default_rng(seme)
    f = Foglio(9.5, 8.6, m)
    rami = [((0, 0), (0.25, 2.2), 0.34), ((0.25, 2.2), (-0.7, 4.3), 0.24), ((0.25, 2.2), (1.3, 4.6), 0.22), ((-0.7, 4.3), (-2.1, 5.4), 0.14), ((-0.7, 4.3), (0.0, 6.4), 0.14), ((1.3, 4.6), (2.7, 5.5), 0.13)]
    for (a, b), (p, q), s in rami:
        f.linea(a, b, p, q, c(TERRA, 1), max(2, 2 * s * m))
        f.linea(a + s * 0.5, b, p + s * 0.4, q, c(TERRA, 5), max(1, 0.55 * s * m))
    for x, y, rx, ry in ((-2.3, 5.7, 1.7, 0.62), (2.7, 5.9, 1.6, 0.6), (0.1, 6.3, 2.1, 0.8), (-0.9, 7.3, 1.7, 0.62), (1.4, 7.2, 1.5, 0.6), (0.5, 7.9, 1.1, 0.42)):
        chioma(f, x + 0.3 * (r.random() - 0.5), y, rx, ry, int(r.integers(1e9)), CIPRESSO, 3.4, 6.2)
    f.metti(bordo(f.arr(), c(CIPRESSO, 0)))
    return f


def cespuglio(m, seme, largo=1.5, alto=1.1, rampa=VERDE):
    f = Foglio(2 * largo + 0.6, alto * 1.7 + 0.4, m)
    chioma(f, 0, alto * 0.62, largo * 0.8, alto * 0.62, seme, rampa, 3.6, 6.0, 0.10)
    a = f.arr()
    a[f.ay + 1 :] = 0
    f.metti(bordo(a, c(rampa, 1)))
    return f


def agave(m, seme):
    r = np.random.default_rng(seme)
    f = Foglio(2.8, 4.6 if seme % 2 else 1.5, m)
    if seme % 2:       # fiorita: lo stelo alto con i mazzetti gialli, in luce solo sopra
        f.linea(0, 0.4, 0.12, 4.3, c(TERRA, 3), max(1, m * 0.09))
        f.linea(0.03, 0.4, 0.15, 4.3, c(TERRA, 7), max(1, m * 0.03))
        for i in range(9):
            y, l = 2.2 + i * 0.25, 0.72 * (1 - (i / 9.5) ** 1.6) + 0.06
            for s in (-1, 1):
                x = 0.1 + s * l * (0.85 + 0.3 * r.random())
                f.linea(0.1, y, x, y + 0.16, c(TERRA, 4), max(1, m / 60))
                for k in range(9):
                    px, py = x + (r.random() - 0.5) * 0.34, y + 0.20 + (r.random() - 0.3) * 0.15
                    f.tondo(px, py, 0.05 + 0.04 * r.random(), c(TERRA, 6) if k < 3 else c(PAGLIA, (7 if s < 0 else 9) + (3 if py > y + 0.24 else 0)), 0.045)
    foglie = sorted(((i / 21 * 2 - 1) + (r.random() - 0.5) * 0.12 for i in range(22)), key=lambda q: -abs(q))
    for q in foglie:       # lame carnose: scure sotto, col filo di luce sul dorso
        an = pi / 2 - q * 1.42
        l = 1.30 - 0.22 * abs(q) + 0.18 * r.random()
        x, y = l * cos(an), 0.05 + l * sin(an) * 0.88
        s, cur = 0.085, 0.12 * q
        mx, my = x * 0.5 - cur * 0.4, y * 0.56
        lx, ly = -(y - 0.05) / l * s, x / l * s
        f.poli([(-s * 0.6, 0.0), (mx + lx, my + ly), (x, y), (mx - lx, my - ly), (s * 0.6, 0.0)], c(CIPRESSO, 3 if q < 0 else 5))
        f.poli([(0, 0.02), (mx, my), (x, y), (mx - lx, my - ly)] if q > 0 else [(0, 0.02), (mx + lx, my + ly), (x, y), (mx, my)], c(CIPRESSO, 5 if q < 0 else 8))
        f.linea(mx, my, x, y, c(VERDE, 11 if q > -0.1 else 7), max(1, m / 60))
    return f


def banco(m, seme, largo=6.6, alto=3.3):
    """Un pezzo della scarpata: roccia a scaglie, terra che frana, erba secca in cima."""
    f = Foglio(largo, alto + 0.9, m, 0.25)
    r = np.random.default_rng(seme)
    w, h = f.w, f.h
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    # il profilo: alto al centro, scende ai lati per sovrapporsi al vicino
    prof = rumore(w, 1, 0.9 * m, seme)[0] * 0.8 + rumore(w, 1, 0.22 * m, seme + 1)[0] * 0.28
    cima = (alto * (0.80 + 0.28 * prof) * (1 - np.clip((np.abs(X[0]) - largo * 0.36) / (largo * 0.16), 0, 1) ** 2 * 0.75))[None, :]
    # scaglie: ogni pixel appartiene al seme più vicino; ogni scaglia è un piano con la sua luce
    passo = 0.62
    px, py, ton = [], [], []
    for gy in np.arange(-0.4, alto + 0.8, passo * 0.72):
        for gx in np.arange(-largo / 2 - 0.4, largo / 2 + 0.5, passo * (1.0 + 0.9 * r.random())):
            px.append(gx + passo * 1.7 * (r.random() - 0.5)), py.append(gy + 0.22 * gx + passo * 0.9 * (r.random() - 0.5)), ton.append(r.random())
    px, py, ton = map(np.array, (px, py, ton))
    d1, d2, id1 = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int)
    for i in range(len(px)):
        dx, dy = X - px[i], Y - py[i] - 0.22 * (X - px[i])
        d = np.hypot(dx * (0.52 + 0.3 * ton[i]), dy * 1.25)
        meglio = d < d1
        d2 = np.where(meglio, d1, np.minimum(d2, d))
        id1 = np.where(meglio, i, id1)
        d1 = np.where(meglio, d, d1)
    t = 2.6 + 3.6 * ton[id1] + 1.5 * np.clip(Y / alto, 0, 1)
    # dentro la scaglia: spigolo chiaro in alto a destra, fessura scura in basso a sinistra
    lato = (X - px[id1]) * 0.7 + (Y - py[id1])
    crepa = d2 - d1 < max(0.035, 0.62 / m)
    t = np.where(crepa, np.where(lato > 0.1, t + 2.2, 0.6), t)
    t += 1.4 * (rumore(w, h, max(2, 0.12 * m), seme + 3) - 0.5)
    t -= 2.4 * np.clip(1 - Y / 0.5, 0, 1)
    a = TERRA * 16 + gradini(t)
    # terra ed erba: la frangia pende sulla roccia
    frangia = 0.22 + 0.42 * rumore(w, 1, max(2, 0.10 * m), seme + 5)[0][None, :] * rumore(w, 1, max(3, 0.5 * m), seme + 6)[0][None, :] * 2
    erba = (Y > cima - frangia)
    ste = r.random(w)[None, :]
    te = 3.0 + 3.6 * ste + 3.4 * np.clip(1 - (cima - Y) * 3.2, -0.6, 1)
    a = np.where(erba, PAGLIA * 16 + gradini(np.broadcast_to(te, (h, w)), 2), a)
    # la base si perde nella frana e i fianchi sono spezzati: mai un taglio dritto
    base = (0.55 * rumore(w, 1, max(2, 0.7 * m), seme + 7)[0] + 0.22 * rumore(w, 1, max(1.5, 0.15 * m), seme + 8)[0] - 0.02)[None, :]
    fianco = largo / 2 - 0.25 - (0.6 * rumore(1, h, max(2, 0.6 * m), seme + 9) + 0.3 * rumore(1, h, max(1.5, 0.18 * m), seme + 10))
    sassi = rumore(w, h, max(1.5, 0.10 * m), seme + 11)
    a = np.where(Y < base, TERRA * 16 + np.where(sassi > 0.80, 6, np.where((sassi < 0.16) | (Y > base - 1.2 / m), 1, 3)), a)      # il piede: terra dello stesso colore del bordo strada
    a = np.where((Y > cima) | (Y < -0.12) | (np.abs(X) > fianco), 0, a)
    # fili d'erba che escono dal profilo
    f.metti(a)
    for i in range(int(largo * 9)):
        x = (r.random() - 0.5) * largo * 0.92
        k = int(np.clip(round(f.p(x, 0)[0]), 0, w - 1))
        y = float(cima[0, k])
        f.linea(x, y - 0.12, x + 0.10 * (r.random() - 0.3), y + 0.14 + 0.24 * r.random(), c(PAGLIA, 4 + 6 * r.random()), 1)
    a = f.arr()
    s = np.pad(a > 0, 1)
    a = np.where((a > 0) & ~s[1:-1, :-2], c(TERRA, 1), a)
    f.metti(a)
    return f


def collina(m, seme, largo=52, alto=15):
    """Il fianco della montagna più indietro: tante gobbe d'erba dorata una davanti all'altra, in luce a destra e viola a sinistra, con macchie di arbusti."""
    f = Foglio(largo, alto + 2, m, 0.3)
    r = np.random.default_rng(seme)
    w, h = f.w, f.h
    a = np.zeros((h, w), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = (xx - f.ax) / m, (f.ay - yy) / m
    sfrangia = rumore(w, h, max(2, 0.9 * m), seme + 2) * 0.7 + rumore(w, h, max(1.5, 0.28 * m), seme + 3) * 0.3 - 0.5
    gobbe = []
    for i in range(15):
        q = i / 14                                   # 0 in cima e dietro, 1 in basso e davanti
        cx = (r.random() - 0.5) * largo * (0.34 + 0.52 * q)
        mezza = largo * (0.20 + 0.10 * r.random()) * (1.15 - 0.35 * q)
        mezza = min(mezza, largo / 2 - abs(cx) - 0.2)
        gobbe.append((cx, mezza, alto * (1.0 - 0.80 * q) * (0.86 + 0.14 * r.random())))
    arbusti = []
    for i, (cx, mezza, cima) in enumerate(gobbe):
        onda = rumore(w, 1, 2.6 * m, seme + 10 + i)[0] * 0.10 + rumore(w, 1, 0.7 * m, seme + 40 + i)[0] * 0.03
        u = (X[0] - cx) / mezza
        prof = np.where(np.abs(u) < 1, cima * (np.clip(1 - np.abs(u) ** 2.1, 0, 1) ** 0.85 - onda), -1)[None, :]
        dentro = (Y <= prof) & (Y >= 0)
        giu = prof - Y                               # quanto sotto il filo della gobba
        luce = 7.4 + 3.4 * u[None, :] + 5.0 * sfrangia - 0.34 * giu + 1.2 * np.clip(1 - giu * 1.6, 0, 1)
        tinta = np.where(luce < 5.0, TERRA * 16 + gradini(np.clip(luce, 1.2, 15)), PAGLIA * 16 + gradini(np.clip(luce - 0.6, 4, 12)))
        a = np.where(dentro, tinta, a)
        a = np.where(dentro & (giu < 1.1 / m) & (u[None, :] > -0.35), c(PAGLIA, 12), a)      # il filo di luce sulla cresta
        for _ in range(4):
            v = (r.random() - 0.5) * 1.5
            k = int(np.clip(round(f.p(cx + v * mezza, 0)[0]), 0, w - 1))
            y = float(prof[0, k]) * (0.45 + 0.5 * r.random())
            if y > 0.4:
                arbusti.append((i, cx + v * mezza, y, 0.7 + 1.0 * r.random()))
    f.metti(a)
    for i, x, y, d in sorted(arbusti, key=lambda z: -z[2]):
        if m >= 6:
            chioma(f, x, y, d, d * 0.62, seme * 100 + int(x * 7) + 500, CIPRESSO if i % 3 else VERDE, 2.6, 5.0, 0.2)
        else:
            f.tondo(x, y, d, c(CIPRESSO, 3), d * 0.55)
    a = f.arr()
    a[f.ay + 1 :] = 0
    f.metti(a)
    return f


def lampione(m, _=0):
    f = Foglio(4.4, 8.0, m)
    s = max(1, round(0.13 * m))
    f.rett(-0.16, 0, 0.16, 0.5, c(ASFALTO, 5)), f.rett(-0.065, 0, 0.065, 7.3, c(ASFALTO, 2), 1)
    f.linea(0.045, 0.5, 0.045, 7.2, c(CROMO, 9), max(1, round(0.035 * m)))
    prec = (0, 7.25)
    for i in range(1, 11):       # il braccio a collo di cigno, verso la strada
        q = i / 10
        p = (-1.55 * q, 7.25 + 0.55 * sin(q * pi * 0.62))
        f.linea(*prec, *p, c(ASFALTO, 2), s)
        f.linea(prec[0], prec[1] + 0.05, p[0], p[1] + 0.05, c(CROMO, 9), 1)
        prec = p
    x, y = prec
    f.poli([(x + 0.12, y + 0.10), (x - 0.62, y + 0.02), (x - 0.72, y - 0.12), (x + 0.10, y - 0.12)], c(ASFALTO, 3))
    f.linea(x + 0.08, y + 0.10, x - 0.60, y + 0.02, c(CROMO, 11), 1)
    f.rett(x - 0.62, y - 0.22, x + 0.02, y - 0.11, c(LUCI, 13)), f.rett(x - 0.50, y - 0.22, x - 0.10, y - 0.16, c(LUCI, 15))
    return f


def palo(m, _=0):
    f = Foglio(3.4, 9.6, m)
    f.rett(-0.13, 0, 0.13, 9.2, c(TERRA, 1), 1), f.rett(0.02, 0, 0.10, 9.2, c(TERRA, 4), 1), f.rett(0.09, 0, 0.13, 9.2, c(TERRA, 8), 1)
    for y, l in ((8.7, 1.45), (7.9, 1.2)):
        f.rett(-l, y - 0.09, l, y + 0.07, c(TERRA, 2)), f.rett(-l, y + 0.02, l, y + 0.07, c(TERRA, 7))
        f.linea(-l * 0.55, y - 0.05, 0, y - 0.62, c(TERRA, 2), max(1, m * 0.05)), f.linea(l * 0.55, y - 0.05, 0, y - 0.62, c(TERRA, 3), max(1, m * 0.05))
        for x in (-0.94, -0.5, 0.5, 0.94):
            f.rett(x * l - 0.05, y + 0.07, x * l + 0.05, y + 0.26, c(CIPRESSO, 9)), f.rett(x * l + 0.01, y + 0.12, x * l + 0.05, y + 0.26, c(CROMO, 12))
    f.rett(-0.34, 6.1, -0.13, 7.0, c(ASFALTO, 5)), f.rett(-0.20, 6.1, -0.15, 7.0, c(ASFALTO, 9))
    return f


def curva(m, verso):
    """Il rombo giallo che avverte della curva."""
    f = Foglio(1.6, 3.2, m)
    f.rett(-0.05, 0, 0.05, 2.0, c(ASFALTO, 3), 1), f.rett(0.02, 0, 0.05, 2.0, c(CROMO, 9), 1)
    q = 0.66
    f.poli([(0, 2.45 - q), (q, 2.45), (0, 2.45 + q), (-q, 2.45)], c(SISTEMA, 6))
    q = 0.60
    f.poli([(0, 2.45 - q), (q, 2.45), (0, 2.45 + q), (-q, 2.45)], c(PAGLIA, 11))
    f.poli([(0, 2.45 + q), (q, 2.45), (q - 0.09, 2.45), (0, 2.45 + q - 0.09)], c(PAGLIA, 14))
    s = 1 if verso > 0 else -1       # +1 a destra
    f.linea(-0.16 * s, 2.10, -0.16 * s, 2.40, c(SISTEMA, 6), max(1, 0.12 * m)), f.linea(-0.16 * s, 2.38, 0.14 * s, 2.58, c(SISTEMA, 6), max(1, 0.12 * m))
    f.poli([(0.36 * s, 2.66), (0.04 * s, 2.74), (0.20 * s, 2.42)], c(SISTEMA, 6))
    return f


def freccia(m, verso):
    """I pannelli a freccia all'esterno della curva."""
    f = Foglio(1.9, 1.9, m)
    for x in (-0.6, 0.6):
        f.rett(x - 0.05, 0, x + 0.05, 0.7, c(ASFALTO, 3), 1)
    f.rett(-0.86, 0.62, 0.86, 1.62, c(SISTEMA, 6)), f.rett(-0.82, 0.66, 0.82, 1.58, c(PAGLIA, 11))
    s = 1 if verso > 0 else -1
    for x in (-0.52, 0.0, 0.52):
        f.poli([(x - 0.18 * s, 1.54), (x + 0.04 * s, 1.54), (x + 0.24 * s, 1.12), (x + 0.04 * s, 0.70), (x - 0.18 * s, 0.70), (x + 0.02 * s, 1.12)], c(SISTEMA, 6))
    return f


def stradale(m, righe):
    """Il cartello azzurro delle distanze."""
    f = Foglio(4.4, 4.6, m)
    for x in (-1.3, 1.3):
        f.rett(x - 0.07, 0, x + 0.07, 2.6, c(ASFALTO, 2), 1), f.rett(x + 0.02, 0, x + 0.07, 2.6, c(CROMO, 9), 1)
    f.rett(-2.05, 2.3, 2.05, 4.3, c(SISTEMA, 6)), f.rett(-1.99, 2.36, 1.99, 4.24, c(NEUTRO, 13)), f.rett(-1.92, 2.43, 1.92, 4.17, c(CIPRESSO, 7))
    f.rett(-1.92, 3.98, 1.92, 4.17, c(CIPRESSO, 9))
    for i, t in enumerate(righe):
        f.scritta(t, 0, 3.40 - i * 0.76, 0.42, c(NEUTRO, 13))
    return f


def cartellone(m, quale):
    f = Foglio(9.4, 7.0, m)
    for x in (-3.6, -1.2, 1.2, 3.6):
        f.rett(x - 0.10, 0, x + 0.10, 2.4, c(TERRA, 1), 1), f.rett(x + 0.04, 0, x + 0.10, 2.4, c(TERRA, 6), 1)
    for a, b in ((-3.6, -1.2), (1.2, 3.6)):
        f.linea(a, 0.4, b, 2.1, c(TERRA, 2), max(1, 0.08 * m))
    f.rett(-4.45, 2.0, 4.45, 2.16, c(TERRA, 3)), f.rett(-4.45, 2.12, 4.45, 2.16, c(TERRA, 9))
    f.rett(-4.4, 2.2, 4.4, 6.5, c(SISTEMA, 6)), f.rett(-4.3, 2.3, 4.3, 6.4, c(NEUTRO, 12))
    x0, y0, x1, y1 = -4.16, 2.44, 4.16, 6.26
    if quale == "starlite":
        f.rett(x0, y0, x1, y1, c(CIELO, 1)), f.rett(x0, y0, x1, y0 + 0.9, c(CIELO, 3)), f.rett(x0, y0, x1, y0 + 0.35, c(CIELO, 5))
        r = np.random.default_rng(4)
        for _ in range(60):
            x, y = x0 + 0.1 + r.random() * 8.1, y0 + 1.0 + r.random() * 2.7
            f.rett(x, y, x + 0.03, y + 0.03, c(CIELO, 14 if r.random() < 0.4 else 8))
        f.tondo(-3.35, 5.50, 0.48, c(NUVOLE, 14)), f.tondo(-3.56, 5.60, 0.44, c(CIELO, 1))
        f.poli([(-4.0, y0 + 0.05), (-3.7, y0 + 1.9), (-1.9, y0 + 1.75), (-1.7, y0 + 0.05)], c(ASFALTO, 2)), f.poli([(-3.62, y0 + 0.5), (-3.55, y0 + 1.72), (-2.05, y0 + 1.6), (-1.98, y0 + 0.55)], c(NEUTRO, 13))
        f.scritta("STARLITE", 0.55, 4.55, 0.98, c(SISTEMA, 12)), f.scritta("DRIVE-IN", 0.9, 3.42, 0.80, c(CIELO, 10)), f.scritta("2 MILES AHEAD", 1.0, 2.72, 0.38, c(NUVOLE, 14))
    elif quale == "sunset":
        for i in range(10):
            f.rett(x0, y0 + i * 0.382, x1, y0 + (i + 1) * 0.382, c(CIELO, 14 - i * 1.2))
        f.tondo(-1.9, 3.7, 1.25, c(PAGLIA, 13))
        for i in range(5):
            f.rett(-3.3, 2.9 + i * 0.22, -0.5, 2.9 + i * 0.22 + 0.09 - i * 0.01, c(CIELO, 12 - i))
        f.rett(x0, y0, x1, y0 + 0.55, c(MARE, 3)), f.rett(-2.6, y0 + 0.18, -1.2, y0 + 0.26, c(PAGLIA, 11)), f.rett(-2.3, y0 + 0.36, -1.5, y0 + 0.43, c(PAGLIA, 12))
        f.scritta("SUNSET", 1.72, 4.66, 0.90, c(SISTEMA, 2)), f.scritta("CLUB", 1.75, 3.45, 0.90, c(TERRA, 1)), f.scritta("RACE NIGHTLY", 1.75, 2.66, 0.36, c(SISTEMA, 2))
    elif quale == "pacific":
        f.rett(x0, y0, x1, y1, c(NUVOLE, 14))
        for i, t in enumerate((5, 7, 9)):
            f.rett(x0, 2.44 + i * 0.27, x1, 2.44 + i * 0.27 + 0.18, c(TERRA, t + 1))
        f.rett(x0, y1 - 0.30, x1, y1, c(LUCI, 3))
        f.scritta("PACIFIC", -0.85, 4.65, 0.98, c(LUCI, 3)), f.scritta("SERVICE", -0.85, 3.42, 0.90, c(CIPRESSO, 5))
        f.tondo(3.0, 4.55, 0.98, c(LUCI, 3)), f.tondo(3.0, 4.55, 0.84, c(NEUTRO, 14)), f.scritta("GAS", 3.0, 4.42, 0.55, c(SISTEMA, 6)), f.scritta("29.9", 3.0, 3.88, 0.36, c(LUCI, 3))
    else:       # kustom: le fiamme
        f.rett(x0, y0, x1, y1, c(ASFALTO, 1))
        for i in range(7):
            y = 2.7 + i * 0.52
            l = 3.0 + 1.6 * sin(i * 2.1 + 0.6)
            f.poli([(x0, y - 0.30), (x0 + l * 0.5, y - 0.22), (x0 + l, y + 0.12), (x0 + l * 0.42, y + 0.10), (x0 + l * 0.30, y + 0.30), (x0, y + 0.30)], c(TERRA, 9))
            f.poli([(x0, y - 0.18), (x0 + l * 0.42, y - 0.12), (x0 + l * 0.72, y + 0.06), (x0 + l * 0.30, y + 0.06), (x0, y + 0.18)], c(PAGLIA, 11))
        f.scritta("KUSTOM", 1.35, 4.62, 1.02, c(SISTEMA, 2)), f.scritta("GARAGE", 1.35, 3.40, 0.95, c(TERRA, 10)), f.scritta("CHOP + CHANNEL", 1.35, 2.70, 0.34, c(CROMO, 10))
    f.linea(4.36, 2.3, 4.36, 6.4, c(PAGLIA, 12), 1), f.linea(-4.3, 6.46, 4.36, 6.46, c(PAGLIA, 12), 1)
    for x in (-2.8, 0, 2.8):      # i faretti
        f.linea(x, 6.5, x + 0.1, 6.85, c(ASFALTO, 3), max(1, 0.05 * m)), f.rett(x - 0.12, 6.68, x + 0.18, 6.86, c(ASFALTO, 5))
    return f


def distributore(m, _=0):
    """Pacific Service: pensilina a strisce, due pompe, vetrina accesa e insegna."""
    f = Foglio(17.0, 8.2, m)
    f.rett(-6.8, 0, 4.4, 3.9, c(NUVOLE, 11)), f.rett(-6.8, 0, -2.4, 3.9, c(NUVOLE, 9)), f.rett(-6.8, 0, 4.4, 0.35, c(TERRA, 3))
    for x in (-6.4, -4.4):       # le serrande dell'officina
        f.rett(x, 0, x + 1.75, 3.0, c(ASFALTO, 3))
        for i in range(9):
            f.rett(x, 0.10 + i * 0.32, x + 1.75, 0.10 + i * 0.32 + 0.10, c(ASFALTO, 7))
    f.rett(-1.9, 0.5, 2.2, 2.9, c(SISTEMA, 6)), f.rett(-1.8, 0.6, 2.1, 2.8, c(PAGLIA, 12)), f.rett(-1.8, 0.6, 2.1, 1.3, c(PAGLIA, 9))
    for x in (-0.55, 0.75):
        f.rett(x, 0.5, x + 0.1, 2.9, c(CROMO, 8))
    for i, x in enumerate((-1.5, -1.15, -0.2, 0.15, 1.05, 1.5)):
        f.rett(x, 0.6, x + 0.26, 1.2 + 0.15 * (i % 3), c((LUCI, VERDE, CIPRESSO)[i % 3], (3, 7, 8)[i % 3]))
    f.rett(2.7, 0, 3.8, 2.7, c(SISTEMA, 6)), f.rett(2.8, 0, 3.7, 2.6, c(VETRO, 7)), f.linea(2.9, 1.2, 3.5, 2.3, c(VETRO, 12), max(1, 0.06 * m))
    f.rett(-7.2, 3.9, 4.9, 4.5, c(LUCI, 3)), f.rett(-7.2, 4.05, 4.9, 4.16, c(NEUTRO, 13)), f.rett(-7.2, 4.42, 4.9, 4.5, c(LUCI, 5))
    f.rett(-2.6, 4.5, 3.4, 5.5, c(SISTEMA, 6)), f.rett(-2.5, 4.6, 3.3, 5.4, c(CIPRESSO, 4)), f.scritta("PACIFIC SERVICE", 0.4, 4.78, 0.46, c(SISTEMA, 12))
    # pensilina e pompe, davanti
    f.rett(-3.2, 0, -2.95, 3.6, c(CROMO, 5)), f.rett(-3.03, 0, -2.95, 3.6, c(CROMO, 13)), f.rett(3.95, 0, 4.2, 3.6, c(CROMO, 5)), f.rett(4.12, 0, 4.2, 3.6, c(CROMO, 13))
    f.rett(-4.2, 3.5, 5.2, 3.95, c(NEUTRO, 13)), f.rett(-4.2, 3.5, 5.2, 3.62, c(LUCI, 3)), f.rett(-4.2, 3.44, 5.2, 3.5, c(ASFALTO, 2))
    f.rett(-1.6, 0, 2.6, 0.18, c(NEUTRO, 9)), f.rett(-1.6, 0.13, 2.6, 0.18, c(NEUTRO, 13))
    for x in (-0.9, 1.1):
        f.rett(x, 0.18, x + 0.72, 1.75, c(SISTEMA, 6)), f.rett(x + 0.05, 0.18, x + 0.67, 1.70, c(LUCI, 3)), f.rett(x + 0.54, 0.18, x + 0.67, 1.70, c(LUCI, 5))
        f.rett(x + 0.12, 1.12, x + 0.60, 1.55, c(NEUTRO, 14)), f.rett(x + 0.18, 1.28, x + 0.54, 1.40, c(SISTEMA, 6)), f.tondo(x + 0.36, 2.02, 0.27, c(SISTEMA, 6)), f.tondo(x + 0.36, 2.02, 0.22, c(LUCI, 14))
    # l'insegna sul palo
    f.rett(6.35, 0, 6.6, 5.6, c(ASFALTO, 2)), f.rett(6.52, 0, 6.6, 5.6, c(CROMO, 10))
    f.tondo(6.48, 6.6, 1.35, c(SISTEMA, 6)), f.tondo(6.48, 6.6, 1.25, c(LUCI, 3)), f.tondo(6.48, 6.6, 1.02, c(NEUTRO, 14)), f.scritta("GAS", 6.5, 6.26, 0.72, c(SISTEMA, 13))
    return f


def motel(m, _=0):
    f = Foglio(19.0, 8.4, m)
    f.rett(-8.6, 0, 5.2, 3.0, c(NUVOLE, 7)), f.rett(-8.6, 0, 5.2, 0.3, c(NUVOLE, 3))
    for i in range(5):
        x = -8.1 + i * 2.7
        f.rett(x, 0, x + 0.92, 2.15, c(SISTEMA, 6)), f.rett(x + 0.06, 0, x + 0.86, 2.08, c(CIPRESSO, 6 if i != 2 else 8)), f.rett(x + 0.68, 0.98, x + 0.76, 1.08, c(PAGLIA, 12))
        acceso = i in (1, 3)
        f.rett(x + 1.15, 0.8, x + 2.3, 2.1, c(SISTEMA, 6)), f.rett(x + 1.21, 0.86, x + 2.24, 2.04, c(PAGLIA, 12) if acceso else c(VETRO, 5)), f.rett(x + 1.70, 0.8, x + 1.76, 2.1, c(NEUTRO, 13))
        if not acceso:
            f.linea(x + 1.3, 1.0, x + 1.6, 1.9, c(VETRO, 11), 1)
    f.poli([(-9.2, 2.9), (-8.6, 3.8), (5.4, 3.8), (6.0, 2.9)], c(TERRA, 5)), f.poli([(-9.2, 2.9), (-9.1, 3.05), (5.9, 3.05), (6.0, 2.9)], c(TERRA, 2)), f.linea(-8.6, 3.8, 5.4, 3.8, c(TERRA, 11), max(1, 0.06 * m))
    for i in range(6):
        x = -8.9 + i * 2.86
        f.rett(x, 0, x + 0.12, 2.9, c(NEUTRO, 9)), f.rett(x + 0.07, 0, x + 0.12, 2.9, c(NEUTRO, 13))
    # l'insegna: pannello, freccia di lampadine, stella
    f.rett(6.9, 0, 7.15, 7.6, c(ASFALTO, 2)), f.rett(7.07, 0, 7.15, 7.6, c(CROMO, 10))
    f.rett(5.6, 5.0, 9.2, 6.7, c(SISTEMA, 6)), f.rett(5.68, 5.08, 9.12, 6.62, c(CIELO, 2)), f.scritta("MOTEL", 7.4, 5.46, 0.80, c(SISTEMA, 8))
    f.rett(5.9, 4.2, 8.3, 4.85, c(SISTEMA, 6)), f.rett(5.96, 4.26, 8.24, 4.79, c(CIPRESSO, 4)), f.scritta("VACANCY", 7.1, 4.36, 0.34, c(SISTEMA, 12))
    for i in range(9):
        an = pi * (0.02 + i / 9.2)
        f.tondo(7.4 + 2.0 * cos(an), 6.75 + 1.0 * sin(an), 0.10, c(LUCI, 15 if i % 2 else 9))
    return f


def ciuffo(m, seme):
    r = np.random.default_rng(seme)
    f = Foglio(1.2, 0.8, m)
    for _ in range(13):
        x = (r.random() - 0.5) * 0.7
        f.linea(x * 0.55, 0, x * 1.25, 0.24 + 0.36 * r.random(), c(PAGLIA if r.random() < 0.7 else VERDE, 3 + 7 * r.random()), max(1, m / 60))
    return f


def sasso(m, seme):
    r = np.random.default_rng(seme)
    f = Foglio(1.5, 0.8, m)
    a, b = 0.48 + 0.2 * r.random(), 0.30 + 0.2 * r.random()
    f.poli([(-a, 0), (-a * 0.8, b * 0.7), (-a * 0.2, b), (a * 0.5, b * 0.86), (a, b * 0.3), (a * 0.9, 0)], c(TERRA, 3))
    f.poli([(-a * 0.2, b), (a * 0.5, b * 0.86), (a, b * 0.3), (a * 0.2, b * 0.36)], c(TERRA, 7))
    f.linea(-a * 0.2, b, a * 0.5, b * 0.86, c(TERRA, 12), 1)
    return f


def faro(m, _=0):
    """L'isolotto col faro, come in gioco/: sta fermo sull'orizzonte."""
    f = Foglio(140, 34, m)
    f.poli([(-66, 0), (-48, 3), (-30, 4.5), (-14, 8), (4, 9), (22, 7), (36, 4), (52, 2.5), (66, 0)], c(MARE, 1))
    f.poli([(2, 0), (4, 9), (22, 7), (36, 4), (52, 2.5), (66, 0)], c(TERRA, 2)), f.linea(4, 9, 22, 7, c(TERRA, 7), 1), f.linea(22, 7, 36, 4, c(TERRA, 6), 1)
    f.poli([(-3.6, 8), (-2.4, 25), (2.4, 25), (3.6, 8)], c(NUVOLE, 9)), f.poli([(0.8, 8), (0.6, 25), (2.4, 25), (3.6, 8)], c(NUVOLE, 14))
    for y in (11, 17.5):
        f.rett(-3.2, y, 3.2, y + 3.0, c(LUCI, 2)), f.rett(0.8, y, 3.2, y + 3.0, c(LUCI, 4))
    f.rett(-3.2, 25, 3.2, 26, c(ASFALTO, 2)), f.rett(-1.8, 26, 1.8, 29, c(LUCI, 14)), f.poli([(-2.6, 29), (0, 32), (2.6, 29)], c(LUCI, 2))
    f.rett(9, 7, 19, 11, c(NUVOLE, 9)), f.poli([(8, 11), (14, 14.5), (20, 11)], c(TERRA, 4)), f.rett(12, 8.2, 13.5, 9.8, c(PAGLIA, 12))
    return f


def barca(m, k):
    f = Foglio(15, 17, m)
    f.poli([(-6, 1.4), (6.5, 1.8), (4.8, 0), (-4.6, 0)], c(ASFALTO, 1) if k else c(NEUTRO, 12)), f.linea(-6, 1.4, 6.5, 1.8, c(PAGLIA, 12), 1)
    f.linea(0, 1.5, 0, 16, c(TERRA, 3), 1)
    f.poli([(-0.5, 15), (-0.5, 2.6), (-5.5, 2.6)], c(NUVOLE, 12)), f.poli([(0.5, 14), (0.5, 2.6), (5.6, 2.8)], c(NUVOLE, 15) if k else c(TERRA, 10))
    return f


def gabbiano(m, k):
    f = Foglio(2.6, 1.4, m)
    y = (0.75, 0.35)[k]
    for s in (-1, 1):
        f.linea(0, 0.4, s * 0.55, y, c(NEUTRO, 2), 1), f.linea(s * 0.55, y, s * 1.15, y - (0.35 if k == 0 else -0.05), c(NEUTRO, 2), 1)
    return f


COSE = {
    "palma_1": (palma, (11, 8.6, 1.0), MISURE), "palma_2": (palma, (23, 7.2, -1.3), MISURE), "palma_3": (palma, (37, 10.2, 0.45), MISURE),
    "cipresso_1": (cipresso, (5,), MISURE), "cipresso_2": (cipresso, (8,), MISURE),
    "cespuglio_1": (cespuglio, (3,), MISURE), "cespuglio_2": (cespuglio, (4, 1.1, 0.8, CIPRESSO), MISURE), "cespuglio_3": (cespuglio, (6, 1.9, 1.3), MISURE),
    "agave_1": (agave, (1,), MISURE), "agave_2": (agave, (2,), MISURE),
    "banco_1": (banco, (101,), MISURE), "banco_2": (banco, (202, 6.6, 3.9), MISURE), "banco_3": (banco, (303, 6.6, 3.0), MISURE), "banco_4": (banco, (404, 6.6, 4.4), MISURE),
    "collina_1": (collina, (7,), MISURE[3:]), "collina_2": (collina, (17, 60, 19), MISURE[3:]), "collina_3": (collina, (27, 46, 12), MISURE[3:]),
    "lampione": (lampione, (), MISURE), "palo": (palo, (), MISURE),
    "curva_d": (curva, (1,), MISURE), "curva_s": (curva, (-1,), MISURE), "freccia_d": (freccia, (1,), MISURE), "freccia_s": (freccia, (-1,), MISURE),
    "distanze_1": (stradale, (("SUNSET 12", "STARLITE 3"),), MISURE), "distanze_2": (stradale, (("STARLITE 1", "SAN LUIS 28"),), MISURE),
    "cartellone_1": (cartellone, ("starlite",), MISURE), "cartellone_2": (cartellone, ("sunset",), MISURE), "cartellone_3": (cartellone, ("pacific",), MISURE), "cartellone_4": (cartellone, ("kustom",), MISURE),
    "distributore": (distributore, (), MISURE[1:]), "motel": (motel, (), MISURE[1:]),
    "ciuffo_1": (ciuffo, (1,), MISURE[:7]), "ciuffo_2": (ciuffo, (2,), MISURE[:7]), "sasso_1": (sasso, (1,), MISURE[:7]), "sasso_2": (sasso, (5,), MISURE[:7]),
    "faro": (faro, (), (1.9,)), "barca_1": (barca, (0,), (2.0,)), "barca_2": (barca, (1,), (1.5,)), "gabbiano_1": (gabbiano, (0,), (7,)), "gabbiano_2": (gabbiano, (1,), (7,)),
}


# ------------------------------------------------------------------------------------------------------------------------- il fondale

LARGO, ALTO = 5120, 300      # un giro completo a 800 pixel di focale; l'orizzonte è sotto l'ultima riga
SOLE = LARGO // 2            # il sole sta al centro del fondale


def nuvola(a, x, y, largo, alto, seme, tono):
    """Una striscia di nuvole: pennellate orizzontali, ognuna accesa da sotto."""
    r = np.random.default_rng(seme)
    n = int(alto * 1.6)
    for i in range(n):
        q = i / max(1, n - 1) * 2 - 1
        l = largo * (1 - q * q) ** 0.7 * (0.55 + 0.45 * r.random())
        cx, yy = x + (r.random() - 0.5) * largo * 0.35, int(y + q * alto / 2)
        if not 0 <= yy < ALTO:
            continue
        xa = np.arange(int(cx - l / 2), int(cx + l / 2)) % LARGO
        a[yy, xa] = c(NUVOLE, tono + (3 if q > 0.35 else 1 if q > -0.2 else 0))
        bordi = r.integers(3, 14)
        a[yy, (np.arange(int(cx - l / 2 - bordi), int(cx - l / 2), 2)) % LARGO] = c(NUVOLE, tono)
        a[yy, (np.arange(int(cx + l / 2), int(cx + l / 2 + bordi), 2)) % LARGO] = c(NUVOLE, tono)


def aria():
    """Il cielo senza la terra: bande, stelle, sole e nuvole, uguali per tutti i luoghi. Restituisce anche il caso, che chi continua riprende da lì."""
    a = np.zeros((ALTO, LARGO), np.uint8)
    xx = np.arange(LARGO)
    dal_sole = np.abs(xx - SOLE) / (LARGO / 2)
    # bande orizzontali con due righe di scacchiera sul confine; lontano dal sole il cielo è già sera
    for y in range(ALTO):
        q = (y + 0.5) / ALTO
        t = 0.6 + 13.6 * q ** 1.25 - 2.8 * np.clip(dal_sole * 1.5 - 0.15, 0, 1) * q
        b = np.floor(t)
        r = t - b
        riga = b + np.where(r > 0.86, ((xx + y) % 2 == 0), np.where(r > 0.72, (xx % 4 == (y % 2) * 2), 0))
        a[y] = CIELO * 16 + np.clip(riga, 0, 14)
    r = np.random.default_rng(12)
    for _ in range(700):       # le prime stelle, solo dove è già scuro
        x, y = int(r.integers(LARGO)), int(150 * r.random() ** 1.6)
        if dal_sole[x] > 0.10 or y < 60:
            a[y, x] = c(NUVOLE, 9 + 4 * r.random())
            if r.random() < 0.06:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= y + dy < ALTO:
                        a[y + dy, (x + dx) % LARGO] = c(NUVOLE, 5)
    # il sole, con le fasce che lo tagliano
    X, Y = SOLE, ALTO - 46
    for y in range(ALTO):
        for rag, col in ((66, c(CIELO, 14)), (58, c(PAGLIA, 13)), (52, c(PAGLIA, 15))):
            d = rag * rag - (y - Y) ** 2
            if d > 0:
                a[y, X - int(d ** 0.5) : X + int(d ** 0.5)] = col
    for i in range(7):
        y = Y - 14 + i * 9
        a[y : y + 1 + i // 2, X - 78 : X + 78] = c(CIELO, 12 - i // 3)
    # nuvole: alte e viola, basse e accese
    for i in range(46):
        x = (i * 1223 + 311) % LARGO
        alto = r.random() < 0.55
        y = 40 + r.random() * 90 if alto else 150 + r.random() * 90
        nuvola(a, x, y, 120 + 330 * r.random(), 10 + 22 * r.random(), i, 3 if alto else 6)
    for i in range(130):
        x, y = int(r.integers(LARGO)), int(30 + r.random() * 235)
        a[y, np.arange(x, x + int(12 + 90 * r.random())) % LARGO] = c(NUVOLE, 4 + y // 32)
    return a, r


def monte(a, da, per, base, alto, passo, seme, tono, rampa, luce, sfuma=420):
    n = per - da
    h = rumore(n, 1, passo, seme)[0] * alto + rumore(n, 1, passo / 4, seme + 1)[0] * alto * 0.34 + rumore(n, 1, passo / 15, seme + 2)[0] * alto * 0.10
    rampa_su = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / sfuma, 0, 1) ** 0.7
    h = (base + h) * rampa_su
    for i in range(n):
        x, k = (da + i) % LARGO, int(h[i])
        if k < 1:
            continue
        a[ALTO - k :, x] = c(rampa, tono)
        sale = h[min(n - 1, i + 3)] - h[max(0, i - 3)]
        if sale < -0.4:            # il versante verso il sole prende la luce
            l = int(min(k * 0.5, 3 + 5 * abs(sale)))
            a[ALTO - k : ALTO - k + l, x] = np.where((np.arange(l) + x) % 2 == 0, c(rampa, tono + luce), a[ALTO - k : ALTO - k + l, x])
            a[ALTO - k, x] = c(rampa, tono + luce + 2)


def cielo():
    a, r = aria()
    # la terra: due catene di monti e un promontorio. Dal sole verso destra è tutto mare
    terra0, terra1 = SOLE + 1700 - LARGO, SOLE - 330       # il giro va dal largo, 120° a destra del sole, fino al promontorio alla sua sinistra
    monte(a, terra0 + 60, terra1 + 150, 34, 62, 190, 71, 3, NUVOLE, 3)
    monte(a, terra0, terra1 - 60, 16, 58, 130, 81, 2, CIELO, 2)
    monte(a, terra0 + 260, terra1 - 330, 8, 44, 90, 91, 1, NUVOLE, 1)
    for i in range(190):       # luci dei paesi sotto i monti
        x = int(terra0 + 300 + r.random() * (terra1 - terra0 - 800)) % LARGO
        if a[ALTO - 6, x] // 16 in (NUVOLE, CIELO):
            a[ALTO - 3 - int(9 * r.random()), x] = c(LUCI, 9 if r.random() < 0.6 else 15)
    return a


# ------------------------------------------------------------------------------------------------------------------------- impaginazione

def disegna(nome, m):
    f, arg, _ = COSE[nome]
    d = f(m, *arg)
    a = d.arr()
    ys, xs = np.nonzero(a)
    x, y = xs.min(), ys.min()
    return a[y : ys.max() + 1, x : xs.max() + 1], int(d.ax - x), int(d.ay - y)


def lavoro(q):
    return q, disegna(*q)


def main():
    from concurrent.futures import ProcessPoolExecutor

    from fogli import impagina, salva
    elenco = [(n, m) for n, (_, _, misure) in COSE.items() for m in misure]
    with ProcessPoolExecutor(8) as ex:
        attesa = ex.submit(cielo)
        fatti = dict(ex.map(lavoro, elenco, chunksize=4))
        fondale = attesa.result()
    foglio, posti = impagina([fatti[q][0] for q in elenco])
    USCITA.mkdir(parents=True, exist_ok=True)
    salva(foglio, PAL, USCITA / "paesaggio.png"), salva(fondale, PAL, USCITA / "litoranea_cielo.png")
    righe = ["# nome misura(px/m)  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for q, (x, y) in zip(elenco, posti):
        a, ax, ay = fatti[q]
        righe.append(f"{q[0]} {q[1]:g} {x} {y} {a.shape[1]} {a.shape[0]} {ax} {ay}")
    (USCITA / "paesaggio.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(COSE)} oggetti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}")


def prova(uscita, m=34, nomi=None):
    t = np.full((1100, 1900), c(ASFALTO, 5), np.uint8)
    x, y, alto = 0, 0, 0
    for n in nomi.split(",") if nomi else COSE:
        a, _, _ = disegna(n, min(float(m), COSE[n][2][0]))
        if x + a.shape[1] > 1900:
            x, y, alto = 0, y + alto + 6, 0
        if y + a.shape[0] > 1100:
            break
        z = t[y : y + a.shape[0], x : x + a.shape[1]]
        z[a > 0] = a[a > 0]
        x, alto = x + a.shape[1] + 8, max(alto, a.shape[0])
    Image.fromarray(PAL[t]).save(uscita)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        prova(*sys.argv[2:])
    else:
        main()
