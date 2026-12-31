#!/usr/bin/env python3
"""Le icone degli obiettivi: 48 × 48 pixel nei colori fissi della tavolozza, una per ogni grado di ogni serie e una per ogni impresa di data/obiettivi.toml.

  OMP_NUM_THREADS=1 python3 tools/stile/traguardi.py                     rifà data/sprite/traguardi.png e .fgl
  OMP_NUM_THREADS=1 python3 tools/stile/traguardi.py --prova file.png [inizio di id ...]     una tavola ingrandita due volte su fondo scuro, tutte o solo quelle

La forma della cornice dice la categoria (scudo stradale, pneumatico, gagliardetto, monte innevato, arcata, cristallo di neve, coccarda, dado, etichetta, moneta, rimessa, stop, targa, portachiavi; il sole
per le imprese), il metallo dice il grado. Dentro una serie il soggetto resta lo stesso e a ogni grado si arricchisce. Il metodo viene dai traguardi di Aether:
forme semplici che diventano pixel interi, prendono volume dalla distanza dal bordo e pescano sette toni da una materia. Qui però ogni materia è un elenco
di indici della tavolozza: non c'è mai un colore di passaggio. Luce in alto a sinistra, contorno scuro di un pixel attorno a ogni oggetto.

Un disegno nuovo: una funzione con il nome dell'id, che riceve l'icona e il grado (per le imprese solo l'icona).
"""
import math
import os
import sys
import tomllib
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, RADICE, SISTEMA, TERRA, VERDE, VETRO, c
from palette import oklab

N = 48
YY, XX = np.mgrid[0:N, 0:N] + 0.5
DX, DY = XX - N / 2, YY - N / 2
CROCE = nd.generate_binary_structure(2, 1)
LIBERI = np.array([i for i in range(2, 256) if i // 16 not in (12, 13, 14)])        # le vernici cambiano in gioco, 0 è il trasparente, 1 l'ombra


def r(*q):
    return tuple(c(*v) for v in q)


def di(rampa, *toni):
    return tuple(c(rampa, t) for t in toni)


# ---------------------------------------------------------------------------------------------------- le materie: sette toni, dal buio al riflesso
S = lambda i: (SISTEMA, i)
MAT = {
    "oro": di(PAGLIA, 3, 5, 7, 9, 11, 13, 15), "ottone": di(PAGLIA, 1, 3, 5, 7, 9, 11, 14), "bronzo": di(TERRA, 3, 5, 7, 8, 9, 12, 14), "rame": di(TERRA, 2, 4, 6, 7, 9, 11, 13),
    "argento": di(CROMO, 4, 6, 7, 9, 10, 11, 15), "acciaio": di(CROMO, 3, 5, 6, 7, 8, 10, 12), "ferro": di(CROMO, 2, 3, 4, 5, 6, 7, 9),
    "platino": r(S(11), S(13), (CIPRESSO, 10), S(12), S(10), (MARE, 14), (NEUTRO, 15)),
    "rosso": r((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), S(7), S(8), (NUVOLE, 13)), "granata": r((TERRA, 0), (TERRA, 1), (LUCI, 0), (TERRA, 3), (LUCI, 1), (LUCI, 2), (LUCI, 4)),
    "arancio": di(TERRA, 4, 6, 8, 10, 11, 13, 15), "giallo": di(PAGLIA, 5, 7, 9, 10, 12, 13, 15), "rosa": di(CIELO, 2, 4, 5, 6, 7, 8, 11), "viola": di(CIELO, 0, 1, 2, 3, 4, 5, 7),
    "carta": r((TERRA, 6), (LUCI, 10), (LUCI, 11), (LUCI, 13), (LUCI, 14), (LUCI, 15), (NEUTRO, 15)), "rosata": di(NUVOLE, 5, 7, 8, 11, 13, 14, 15),
    "bianco": di(NEUTRO, 6, 8, 9, 10, 11, 13, 15), "nuvola": di(NEUTRO, 5, 6, 8, 9, 10, 11, 14),
    "nero": di(ASFALTO, 1, 2, 3, 4, 6, 8, 12), "gomma": di(ASFALTO, 0, 1, 2, 4, 5, 7, 10), "grigio": di(ASFALTO, 5, 7, 9, 10, 12, 13, 15),
    "legno": di(PAGLIA, 1, 3, 4, 5, 6, 7, 9), "mogano": di(TERRA, 1, 2, 3, 5, 6, 7, 9), "cuoio": di(TERRA, 2, 3, 5, 7, 8, 9, 12),
    "verde": di(VERDE, 3, 5, 7, 8, 9, 11, 13), "bosco": di(VERDE, 1, 3, 4, 5, 7, 8, 10), "salvia": di(CIPRESSO, 4, 6, 8, 10, 11, 12, 14), "petrolio": di(CIPRESSO, 2, 4, 5, 6, 8, 9, 11),
    "turchese": r(S(11), (CIPRESSO, 6), (CIPRESSO, 8), (CIPRESSO, 10), S(12), S(10), (MARE, 14)), "blu": r(S(14), (MARE, 1), S(11), S(13), (MARE, 8), (MARE, 10), (MARE, 12)),
    "notte": di(MARE, 1, 2, 3, 4, 5, 7, 9), "acqua": di(MARE, 3, 5, 7, 8, 10, 12, 13), "vetro": di(VETRO, 2, 3, 5, 7, 9, 12, 15), "pelle": r((TERRA, 4), (TERRA, 7), (LUCI, 10), (LUCI, 11), (NUVOLE, 12), (NUVOLE, 13), (NUVOLE, 14)),
    "pelle2": r((TERRA, 2), (TERRA, 4), (LUCI, 6), (LUCI, 7), (LUCI, 10), (LUCI, 11), (LUCI, 13)), "osso": r((TERRA, 5), (LUCI, 10), (LUCI, 12), (LUCI, 13), (LUCI, 14), S(2), (NEUTRO, 15)),
    "jeans": di(MARE, 1, 3, 4, 5, 6, 8, 10), "sabbia": r((TERRA, 5), (TERRA, 7), (LUCI, 10), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13), (PAGLIA, 14)),
}
DATI = Path(os.environ.get("DATI", RADICE / "data"))          # si può provare su un'altra cartella dei dati
NERO, BIANCO, AVORIO = c(*S(6)), c(NEUTRO, 15), c(*S(2))
ROSSO, CORALLO, SABBIA, CREMA, TURCHESE, ACQUA = (c(*S(i)) for i in (7, 8, 3, 9, 12, 10))
VERDE_VIVO, AMBRA = c(VERDE, 10), c(PAGLIA, 11)


def _lut(f, caldi=True):
    """Per ogni indice, quello libero più vicino al suo colore trasformato. Con `caldi` gli ori e i legni scuriscono restando ori e legni, senza finire nei verdi."""
    libere, tutte = oklab(PAL[LIBERI]), oklab(np.clip(f(PAL.astype(float)), 0, 255))
    d = ((tutte[:, None] - libere[None]) ** 2).sum(2)
    if caldi:
        fuori = ~np.isin(LIBERI // 16, (TERRA, PAGLIA))
        d[np.ix_(np.isin(np.arange(256) // 16, (TERRA, PAGLIA)), fuori)] += 9
    return LIBERI[d.argmin(1)].astype(np.uint8)


STACCO = _lut(lambda v: v * 0.40 + np.array([9, 6, 20]) * 0.6)      # il segno che separa una forma da quella sotto
FILO = _lut(lambda v: v * 0.13 + np.array([8, 7, 20]), False)       # il contorno: quasi nero, con un'idea del colore vicino
OMBRA = _lut(lambda v: v * 0.50 + np.array([4, 3, 12]))             # l'ombra portata
LUCE = np.array([i if i < 16 or i >= 240 else i // 16 * 16 + min(15, i % 16 + 2) for i in range(256)], np.uint8)      # un alone: due toni più su nella stessa rampa

CIFRE = {k: v.split("/") for k, v in {
    "0": "###/#.#/#.#/#.#/###", "1": ".#./##./.#./.#./###", "2": "###/..#/###/#../###", "3": "###/..#/.##/..#/###", "4": "#.#/#.#/###/..#/..#", "5": "###/#../###/..#/###", "6": "###/#../###/#.#/###",
    "7": "###/..#/.#./.#./.#.", "8": "###/#.#/###/#.#/###", "9": "###/#.#/###/..#/###", "R": "##./#.#/##./#.#/#.#", "N": "#..#/##.#/#.##/#..#/#..#", "D": "##./#.#/#.#/#.#/##.", "L": "#../#../#../#../###", "P": "##./#.#/##./#../#..",
    "E": "###/#../##./#../###", "F": "###/#../##./#../#..", "H": "#.#/#.#/###/#.#/#.#", "V": "#.#/#.#/#.#/#.#/.#.", "Z": "###/..#/.#./#../###", "S": ".##/#../.#./..#/##.", "A": ".#./#.#/###/#.#/#.#", "I": "###/.#./.#./.#./###", "K": "#.#/#.#/##./#.#/#.#",
    "T": "###/.#./.#./.#./.#.", "O": "###/#.#/#.#/#.#/###", "$": ".##/#../.#./..#/##.", "?": "##./..#/.#./.../.#.", ".": "./././././#".replace("/./#", "/#"), "+": ".../.#./###/.#./...", "-": ".../.../###/.../...", " ": "../../../../..", "G": "###/#../#.#/#.#/###", "M": "#...#/##.##/#.#.#/#...#/#...#",
}.items()}


def tono(m, b):
    """Da una sagoma al tono, 0-6: la forma si gonfia di `b` pixel dal bordo, il lato verso la luce sale e quello opposto scende."""
    b = max(1.0, b)
    u = np.clip(nd.distance_transform_edt(np.pad(m, 2)) / (b + 0.5), 0, 1)
    h = nd.gaussian_filter(np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)) * b * 0.9, 0.55)
    gy, gx = np.gradient(h)
    v = (gx * 0.52 + gy * 0.72 + 0.46) / np.sqrt(gx * gx + gy * gy + 1)
    return (3 + (v - 0.46) * 5.2)[2:-2, 2:-2]


def pulisci(t, m):
    """Un pixel solo, diverso da tutti i vicini della stessa forma, prende il tono di chi gli sta intorno."""
    a, q = np.pad(np.where(m, t, -9), 1, constant_values=-9), np.pad(m, 1)
    v = np.stack([a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:]])
    dentro = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]])
    solo = m & (v != t).all(0) & (dentro.sum(0) >= 3)
    media = np.where(dentro, v, 0).sum(0) / np.maximum(1, dentro.sum(0))
    return np.where(solo, np.round(media), t).astype(int)


class Icona:
    def __init__(self):
        self.px, self.a = np.zeros((N, N), np.uint8), np.zeros((N, N), bool)

    def cosa(self, x=0, y=0, k=1.0, rot=0.0, flip=False, ombra=True, filo=True, dentro=None):
        return Cosa(self, x, y, k, rot, flip, ombra, filo, dentro)

    def sotto(self, m, lut):
        self.px[m] = lut[self.px[m]]

    def alone(self, x, y, raggio, volte=1, ry=None):
        """Luce sul fondo, a gradini netti."""
        d = np.hypot(DX - x, (DY - y) * raggio / (ry or raggio))
        for i in range(volte):
            self.sotto(self.a & (d < raggio * (1 - i / (volte + 0.3))), LUCE)

    def pixel(self, x, y, col):
        X, Y = int(x + 24), int(y + 24)
        if 0 <= X < N and 0 <= Y < N:
            self.px[Y, X], self.a[Y, X] = col, True


class Cosa:
    """Il foglio di un oggetto: origine al centro dell'icona, x a destra, y in basso. Si usa con `with`: uscendo prende contorno e ombra."""

    def __init__(self, ic, x, y, k, rot, flip, ombra, filo, dentro):
        self.ic, self.k, self.th, self.flip, self.ombra, self.filo, self.dentro = ic, k, math.radians(rot), flip, ombra, filo, dentro
        self.cx, self.cy = N / 2 + x, N / 2 + y
        dx, dy = (XX - self.cx) / k, (YY - self.cy) / k
        self.U = dx * math.cos(self.th) + dy * math.sin(self.th)
        self.V = -dx * math.sin(self.th) + dy * math.cos(self.th)
        if flip:
            self.U = -self.U
        self.c, self.m = np.zeros((N, N), np.uint8), np.zeros((N, N), bool)

    def __enter__(self):
        return self

    def __exit__(self, tipo, *_):
        if tipo:
            return
        ic, m = self.ic, self.m
        if self.dentro is not None:
            m = m & self.dentro
        if self.ombra:
            o = np.zeros((N, N), bool)
            o[2:, 1:] = m[:-2, :-1]
            ic.sotto(o & ~m & ic.a, OMBRA)
        if self.filo:
            giro = nd.binary_dilation(m, CROCE) & ~m
            if self.dentro is not None:
                giro &= self.dentro
            col = np.zeros((N, N), np.uint8)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                q = np.roll(np.roll(m, dy, 0), dx, 1) & (col == 0)
                col[q] = np.roll(np.roll(self.c, dy, 0), dx, 1)[q]
            ic.px[giro], ic.a[giro] = FILO[col[giro]], True
        ic.px[m] = self.c[m]
        ic.a |= m

    def at(self, x, y):
        x = -x if self.flip else x
        return self.cx + self.k * (x * math.cos(self.th) - y * math.sin(self.th)), self.cy + self.k * (x * math.sin(self.th) + y * math.cos(self.th))

    # --- sagome
    def M_e(self, x, y, rx, ry=None):
        ry = rx if ry is None else ry
        lo = 0.72 / self.k
        return ((self.U - x) / max(rx, lo)) ** 2 + ((self.V - y) / max(ry, lo)) ** 2 <= 1.0

    def M_r(self, x, y, w, h, rad=0.0):
        w2, h2 = max(w, 1 / self.k) / 2, max(h, 1 / self.k) / 2
        qx, qy = np.abs(self.U - x - w / 2) - (w2 - rad), np.abs(self.V - y - h / 2) - (h2 - rad)
        if rad <= 0:
            return (qx < 0.001) & (qy < 0.001)
        return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) <= rad

    def M_p(self, p):
        m = np.zeros((N, N), bool)
        for i, (x0, y0) in enumerate(p):
            x1, y1 = p[(i + 1) % len(p)]
            if y0 != y1:
                m ^= ((y0 > self.V) != (y1 > self.V)) & (self.U < (x1 - x0) * (self.V - y0) / (y1 - y0) + x0)
        return m

    def M_l(self, x0, y0, x1, y1, w):
        dx, dy = x1 - x0, y1 - y0
        q = np.clip(((self.U - x0) * dx + (self.V - y0) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
        return np.hypot(self.U - x0 - q * dx, self.V - y0 - q * dy) <= max(w / 2, 0.56 / self.k)

    def M_a(self, x, y, raggio, a0, a1, w):
        d = np.abs(np.hypot(self.U - x, self.V - y) - raggio) <= max(w / 2, 0.56 / self.k)
        an = np.degrees(np.arctan2(self.V - y, self.U - x))
        return d & (((an - a0) % 360) <= ((a1 - a0) % 360 or 360))

    # --- forme piene. mat: una materia, o un indice per un colore piatto. b: quanto è tondo il bordo. t: tutto più chiaro o più scuro. s: stacca da quello che c'è sotto
    def metti(self, m, mat, b=2.0, t=0.0, s=1, su=False):
        if su:
            m = m & self.m
        if not m.any():
            return self
        if s:
            giro = nd.binary_dilation(m, CROCE) & ~m & self.m
            self.c[giro] = STACCO[self.c[giro]]
        if isinstance(mat, str):
            q = np.full((N, N), 3.0 + t) if b <= 0 else tono(m, b * max(0.6, self.k)) + t
            q = pulisci(np.clip(np.round(q), 0, 6).astype(int), m)
            self.c[m] = np.array(MAT[mat], np.uint8)[q][m]
        else:
            self.c[m] = mat
        self.m |= m
        return self

    def e(self, x, y, rx, ry=None, mat="oro", b=99, **k):
        return self.metti(self.M_e(x, y, rx, ry), mat, min(b, max(rx, ry or rx)), **k)

    def r(self, x, y, w, h, mat="oro", b=1.4, rad=0.0, **k):
        return self.metti(self.M_r(x, y, w, h, rad), mat, b, **k)

    def p(self, punti, mat="oro", b=2.0, **k):
        return self.metti(self.M_p(punti), mat, b, **k)

    def l(self, x0, y0, x1, y1, w=2.0, mat="oro", b=None, **k):
        return self.metti(self.M_l(x0, y0, x1, y1, w), mat, w / 2 if b is None else b, **k)

    def a(self, x, y, raggio, a0, a1, w=2.0, mat="oro", b=None, **k):
        return self.metti(self.M_a(x, y, raggio, a0, a1, w), mat, w / 2 if b is None else b, **k)

    def via(self, punti, w=2.0, mat="oro", b=None, **k):
        m = np.zeros((N, N), bool)
        for (x0, y0), (x1, y1) in zip(punti, punti[1:]):
            m |= self.M_l(x0, y0, x1, y1, w)
        return self.metti(m, mat, w / 2 if b is None else b, **k)

    def curva(self, punti, w=2.0, mat="oro", **k):
        return self.via(morbida(punti), w, mat, **k)

    def piena(self, punti, mat="oro", b=2.0, **k):
        return self.p(morbida(punti, True), mat, b, **k)

    def nuvola(self, tondi, mat="bianco", b=5, **k):
        m = np.zeros((N, N), bool)
        for x, y, q in tondi:
            m |= self.M_e(x, y, q)
        return self.metti(m, mat, b, **k)

    def togli(self, m):
        self.m &= ~m
        return self

    # --- pixel veri: non si scalano
    def d(self, x, y, col, w=1, h=1):
        X, Y = self.at(x, y)
        X, Y = int(math.floor(X + 1e-6)), int(math.floor(Y + 1e-6))
        q = np.zeros((N, N), bool)
        q[max(0, Y) : max(0, Y + h), max(0, X) : max(0, X + w)] = True
        self.c[q] = MAT[col][3] if isinstance(col, str) else col
        self.m |= q
        return self

    def mappa(self, x, y, righe, colori):
        """Un disegno fatto a mano, un carattere per pixel, con l'angolo in alto a sinistra in x, y."""
        X, Y = self.at(x, y)
        X, Y = int(math.floor(X + 1e-6)), int(math.floor(Y + 1e-6))
        for j, riga in enumerate(righe.split("/") if isinstance(righe, str) else righe):
            for i, v in enumerate(riga[::-1] if self.flip else riga):
                if v in colori and 0 <= Y + j < N and 0 <= X + i < N:
                    self.c[Y + j, X + i], self.m[Y + j, X + i] = colori[v], True
        return self

    def t(self, x, y, testo, col=AVORIO, k=1):
        """Cifre e lettere 3 × 5, centrate."""
        g = [CIFRE[v] for v in testo]
        larga = sum(len(q[0]) + 1 for q in g) - 1
        X, Y = self.at(x, y)
        X0, Y0 = round(X - larga * k / 2), round(Y - 5 * k / 2)
        for q in g:
            for j, riga in enumerate(q):
                for i, v in enumerate(riga):
                    if v == "#":
                        self.c[Y0 + j * k : Y0 + (j + 1) * k, X0 + i * k : X0 + (i + 1) * k], self.m[Y0 + j * k : Y0 + (j + 1) * k, X0 + i * k : X0 + (i + 1) * k] = col, True
            X0 += (len(q[0]) + 1) * k
        return self


def morbida(punti, chiusa=False, passi=8):
    """Una curva che passa per tutti i punti."""
    p, n, u = np.array(punti, float), len(punti), []
    t = (np.arange(passi) / passi)[:, None]
    for i in range(n if chiusa else n - 1):
        a, b, d, e = (p[(i + k) % n] if chiusa else p[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2))
        u.append(0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t**3))
    return [tuple(v) for v in np.vstack(u if chiusa else u + [p[-1:]])]


def giro(x, y, raggio, gradi):
    return x + raggio * math.cos(math.radians(gradi)), y + raggio * math.sin(math.radians(gradi))


def stellato(x, y, fuori, dentro, punte=5, gira=-90):
    return [giro(x, y, fuori if i % 2 == 0 else dentro, gira + i * 180 / punte) for i in range(2 * punte)]


# ---------------------------------------------------------------------------------------------------- la medaglia: forma, metallo, fondo

def poligono(p):
    m = np.zeros((N, N), bool)
    for i, (x0, y0) in enumerate(p):
        x1, y1 = p[(i + 1) % len(p)]
        if y0 != y1:
            m ^= ((y0 > DY) != (y1 > DY)) & (DX < (x1 - x0) * (DY - y0) / (y1 - y0) + x0)
    return m


def specchia(p):
    return p + [(-x, y) for x, y in p[::-1]]


ANG, RAG = np.arctan2(DY, DX), np.hypot(DX, DY)
FORMA = {
    "strada": poligono(specchia([(0, -20.5), (6, -19), (11, -20), (16, -23), (22.5, -16), (21, -10), (22.8, -3), (22.8, 6), (19.5, 13), (12, 17.5), (5, 20), (0, 23)])),
    "guida": (RAG <= 21.4) | ((RAG <= 23.6) & (np.floor((ANG / (2 * math.pi) + 0.5) * 40 + 0.5).astype(int) % 2 == 0)),
    "pista": (np.abs(DX) <= 21) & (DY >= -23) & (DY <= 15.5 + np.abs(DX) * 7.5 / 21),
    "rivali": np.hypot(DX, DY + 3) <= 19.4 + 1.3 * np.cos(np.arctan2(DY + 3, DX) * 18),
    "officina": poligono([giro(0, 0, 24.2, 30 + 60 * i) for i in range(6)]),
    "stile": (np.abs(DX) <= 22) & (np.abs(DY) <= 22) & (np.hypot(np.abs(DX) - 23, np.abs(DY) - 23) >= 7.5),
    "affari": RAG <= 21.7 + 1.4 * np.cos(ANG * 24),
    "rimessa": poligono(specchia([(0, -23.5), (23.5, -9.5), (23.5, -5), (21, -5), (21, 22), (0, 22)])),
    "disastri": poligono([giro(0, 0, 24.3, 22.5 + 45 * i) for i in range(8)]),
    "marche": (np.abs(DX) <= 23) & (np.abs(DY) <= 20) & ~((np.abs(DX) > 19) & (np.abs(DY) > 16) & (np.hypot(np.abs(DX) - 19, np.abs(DY) - 16) > 4.2)),
    "imprese": RAG <= 20.2 + 3.4 * np.abs(((ANG / (2 * math.pi) * 20 + 0.25) % 1) * 2 - 1),
}
SMALTO = {"strada": "blu", "guida": "arancio", "pista": "rosso", "rivali": "rosa", "officina": "verde", "stile": "rosa", "affari": "bosco", "rimessa": "rosso", "disastri": "nero", "marche": "blu", "imprese": "rosso"}
METALLO = ("bronzo", "argento", "oro", "platino", "oro")
# il fondo di ogni categoria: cinque toni, dal bordo al centro, e il disegno che ci corre sotto
FONDO = {
    "strada": (di(CIELO, 0, 1, 2, 3, 4), "tramonto"), "guida": (di(ASFALTO, 2, 3, 5, 6, 8), "corsia"), "pista": (di(VETRO, 2, 3, 4, 5, 6), "scacchi"), "rivali": (di(CIELO, 0, 1, 2, 4, 5), "raggi"),
    "officina": (di(CIPRESSO, 2, 3, 4, 5, 7), "pannello"), "stile": (di(NUVOLE, 0, 2, 3, 4, 6), "diagonali"), "affari": (di(VERDE, 1, 2, 3, 4, 6), "rombi"), "rimessa": (di(TERRA, 0, 1, 2, 3, 5), "assi"),
    "disastri": (r((TERRA, 0), (TERRA, 1), (LUCI, 0), (TERRA, 3), (LUCI, 1)), "pericolo"), "marche": (di(VETRO, 2, 4, 5, 6, 7), "righe"), "imprese": (r(S(14), (CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3)), "sole"),
    # fondi propri di certe icone
    "sale": (di(MARE, 4, 5, 6, 7, 9), "sale"), "ovale": (di(TERRA, 1, 2, 3, 4, 6), "righe"), "salotto": (r((TERRA, 0), (TERRA, 1), (LUCI, 0), (TERRA, 3), (LUCI, 1)), "rombi"), "mare": (di(CIPRESSO, 1, 2, 3, 5, 6), "onde"),
    "notte": (di(VETRO, 1, 2, 3, 4, 5), "stelle"), "alba": (di(CIELO, 1, 2, 4, 5, 7), "tramonto"), "prato": (di(VERDE, 1, 2, 3, 5, 6), "righe"), "lavagna": (di(CIPRESSO, 2, 2, 3, 3, 4), "liscio"), "fuoco": (di(TERRA, 1, 2, 3, 5, 6), "raggi"),
}


def trama(tipo):
    x, y = XX.astype(int), YY.astype(int)
    if tipo == "scacchi":
        return (x // 6 + y // 6) % 2 == 0
    if tipo == "raggi":
        return np.floor((ANG / (2 * math.pi) + 0.5) * 24).astype(int) % 2 == 0
    if tipo == "pannello":
        return (x % 5 == 2) & (y % 5 == 2)
    if tipo == "diagonali":
        return (x + y) % 9 < 3
    if tipo == "rombi":
        return ((x + y) % 8 == 0) | ((x - y) % 8 == 0)
    if tipo == "assi":
        return (y % 6 == 0) | ((x + (y // 6) * 11) % 23 == 0)
    if tipo == "pericolo":
        return (x + y) % 14 < 5
    if tipo == "righe":
        return y % 4 == 0
    if tipo == "corsia":
        return (np.abs((x - y) % 16) < 2) & ((x + y) % 14 < 9)
    if tipo == "onde":
        return (y + np.round(np.sin(x * 0.7) * 1.2).astype(int)) % 6 == 0
    if tipo == "stelle":
        return ((x * 31 + y * 57) % 61 == 0) | ((x * 13 + y * 29) % 97 == 0)
    return np.zeros((N, N), bool)


def fondo(ic, dentro, quale, g):
    toni, tipo = FONDO[quale]
    toni = np.array(toni, np.uint8)
    x, y = XX.astype(int), YY.astype(int)
    chiaro = g in (2, 3, 4)
    if tipo == "tramonto":                       # il cielo a fasce sul mare, l'orizzonte due terzi in basso
        k = np.clip((y - 4) // 6, 0, 4)
        px = toni[k]
        px[y == 33] = c(CIELO, 8)
        mare = y >= 34
        px[mare] = np.where((x * 5 + y * 3) % 11 < 4, c(MARE, 6), c(MARE, 4))[mare]
    elif tipo == "sale":                         # il lago: cielo di polvere e una lastra bianca
        px = toni[np.clip((y - 4) // 6, 0, 4)]
        lago = y >= 32
        px[lago] = np.where((x + (y - 32) * 3) % 13 < 2, c(NEUTRO, 9), c(NEUTRO, 11))[lago]
        px[(y == 31) & ((x % 17 > 3) & (x % 17 < 13))] = c(CIELO, 3)
        px[(y == 30) & ((x % 17 > 6) & (x % 17 < 11))] = c(CIELO, 3)
    elif tipo == "sole":                         # i raggi salgono dal basso, come sull'insegna
        a = np.degrees(np.arctan2(DY - 16, DX))
        d = np.hypot(DX, DY - 16)
        k = np.clip(4 - (d // 9).astype(int), 0, 3)
        px = toni[np.clip(k + (np.floor((a + 360) / 11.25).astype(int) % 2 == 0), 0, 4)]
    else:
        k = np.clip(4 - (np.hypot(DX + 1, DY + 3) / 5.6).astype(int), 0, 3 if g < 2 else 4)
        px = toni[k]
        m = trama(tipo)
        px[m] = toni[np.clip(k + 1, 0, 4)][m]
        if chiaro and tipo not in ("raggi", "liscio", "stelle"):
            a = np.floor((ANG / (2 * math.pi) + 0.5) * 24 + 0.5).astype(int) % 2 == 0
            q = a & (RAG < 21) & ~m
            px[q] = toni[np.clip(k + 1, 0, 4)][q]
    ic.px[dentro], ic.a[dentro] = px[dentro], True


LARGA = (3.2, 3.2, 4.2, 4.2, 4.2)
ALI = {     # il fregio in cima alla cornice d'oro e di platino: un distintivo con le ali, come sui radiatori
    2: ("....3553....", "444.5gg3.333", ".4445Gg3333.", "..4435533 3.".replace(" ", "3"), "....1221...."),
    3: ("4....3553....4", "5444.5gg3.4433", ".55445Gg34433.", "..5445gg3433..", "...4435533 3..".replace(" ", "3"), ".....1221....."),
}


def bordo(S_, gradi):
    for q in np.arange(33, 4, -0.25):
        x, y = giro(24, 24, q, gradi)
        if 0 <= x < N and 0 <= y < N and S_[int(y), int(x)]:
            return giro(0, 0, q - 1.9, gradi)
    return 0, 0


def medaglia(cat, g, quale=None):
    ic = Icona()
    S_ = FORMA[cat]
    d = nd.distance_transform_edt(np.pad(S_, 1))[1:-1, 1:-1]
    if cat == "rivali":                          # le due code della coccarda
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.p([(v * 1, 8), (v * 12, 8), (v * 14.5, 23.4), (v * 9, 20.5), (v * 4.5, 23.4)], SMALTO[cat] if g != 2 else "rosso", b=2.5, t=-0.6 if v > 0 else 0)
    larga = LARGA[g]
    A = S_ & (d <= larga)
    liscia = nd.gaussian_filter(nd.distance_transform_edt(np.pad(S_, 4))[4:-4, 4:-4], 1.0)
    gy, gx = np.gradient(liscia)
    luce = np.where(S_, (gx * 0.55 + gy * 0.83) / (np.hypot(gx, gy) + 1e-6), 0)
    v = 3 + luce * 2.2
    v = np.where(d <= 1.05, v + 0.7, v)
    v = np.where(d > larga - 1.0, 2.6 - luce * 2.4, v)          # il gradino interno guarda dall'altra parte
    m = np.array(MAT[METALLO[g]], np.uint8)
    px = m[np.clip(np.round(v), 0, 6).astype(int)]
    if g >= 2:                                   # lo smalto nel solco
        sol = (d > 1.9) & (d <= 2.9) & A
        px[sol] = np.array(MAT[SMALTO[cat]], np.uint8)[np.clip(np.round(3 + luce * 1.8), 0, 6).astype(int)][sol]
    dentro = S_ & ~A
    fondo(ic, dentro, quale or cat, g)
    ic.a |= S_
    ic.px[A] = px[A]
    om = nd.binary_dilation(A, CROCE) & dentro   # l'ombra che la cornice butta dentro
    ic.sotto(om, OMBRA)
    due = np.zeros((N, N), bool)
    due[2:, 2:] = A[:-2, :-2]
    ic.sotto(due & dentro & ~om, OMBRA)
    if cat == "marche":                          # i quattro bulloni della targa
        for x, y in ((-18, -15), (17, -15), (-18, 14), (17, 14)):
            ic.pixel(x, y, m[6]), ic.pixel(x + 1, y, m[4]), ic.pixel(x, y + 1, m[3]), ic.pixel(x + 1, y + 1, m[1])
    elif g == 1 or g == 3:                       # le borchie
        for q in ((0, 180) if g == 1 else (0, 180, 45, 135)) if cat != "rimessa" else ((30, 150) if g == 1 else (30, 150, 60, 120)):
            x, y = bordo(S_, q)
            with ic.cosa(round(x), round(y), ombra=False) as s:
                s.e(0, 0, 1.6 if g == 1 else 2.1, mat=METALLO[g])
                if g == 3:
                    s.d(-1, -1, MAT[SMALTO[cat]][5], 2, 2), s.d(0, 0, MAT[SMALTO[cat]][3]), s.d(-1, -1, BIANCO)
    m = ic.a.copy()
    est = nd.binary_dilation(m, CROCE) & ~m
    ic.px[est], ic.a[est] = NERO, True
    ic.dentro = dentro
    return ic


def fregio(ic, cat, g):
    """Il distintivo alato in cima, sopra la scena, e i riflessi sulla cornice."""
    if g not in (2, 3):
        return
    m, z = MAT[METALLO[g]], MAT[SMALTO[cat]]
    col = {str(i): m[i] for i in range(7)} | {"g": z[3], "G": z[6]}
    righe = ALI[g]
    y = -24 if cat not in ("marche",) else -22
    with ic.cosa(0, 0, ombra=False) as s:
        s.mappa(-len(righe[0]) // 2, y + (0 if g == 2 else 0), righe, col)


def luccica(ic, x, y, quanto=2, col=BIANCO):
    """Una stellina di luce, a croce."""
    for i in range(-quanto, quanto + 1):
        k = col if abs(i) < quanto else AVORIO
        ic.pixel(x + i, y, k), ic.pixel(x, y + i, k)


# ---------------------------------------------------------------------------------------------------- le cose che tornano in più disegni

def ruota(s, x, y, q, cerchio="argento", fascia=False):
    """Una ruota di fianco."""
    s.e(x, y, q, mat="gomma", b=1.6)
    if fascia:
        s.e(x, y, q - 1, mat=c(NEUTRO, 13), s=0)
    s.e(x, y, max(1.0, q - 2), mat=cerchio, b=2, s=0 if q < 4 else 1)
    s.d(x - 0.5, y - 0.5, NERO)


def ford32(s, mat="blu", calva=False, fiamme=False, sbuffa=False):
    """La Tudor del '32: alta, squadrata, il radiatore dritto e i parafanghi neri; calva, è un hot rod."""
    s.p([(-15, -4), (-16, -12), (-14.5, -18), (-12.5, -19.6), (1, -19.6), (3, -18), (3.5, -12.4), (13.5, -11.4), (14, -4)], mat, b=2.6)
    s.r(-12, -17.4, 5.4, 5, "vetro", b=1), s.r(-5, -17.4, 6, 5, "vetro", b=1)
    s.l(-5.8, -17, -5.8, -5, 1, STACCO[MAT[mat][2]], s=0), s.l(3.5, -12, 3.5, -5, 1, STACCO[MAT[mat][2]], s=0)
    if fiamme:
        s.p([(13.5, -11), (13.5, -5), (9, -4.6), (6, -5.6), (9, -6.4), (3, -7.4), (8, -8.4), (1, -10), (9, -10.4)], AMBRA, s=0), s.p([(13.5, -9.5), (13.5, -5.6), (10, -6), (10, -7.6), (7, -8), (11, -9.2)], ROSSO, s=0)
    else:
        for i in range(4):
            s.d(5.5 + i * 2, -9.5, STACCO[MAT[mat][2]], 1, 4)
    s.p([(13.4, -13), (16, -12.4), (16, -4), (13.4, -4)], "argento", b=1.2)
    s.e(17.4, -9.4, 1.8, mat="argento")
    if sbuffa:
        s.r(6, -16.4, 5, 4.6, "argento", b=1.4), s.p([(5.4, -20.4), (12, -20.4), (11, -16.6), (6.4, -16.6)], "rosso", b=1.4), s.d(11, -19.4, NERO, 1, 2)
    if calva:
        ruota(s, -10, -5.4, 5.6, "rosso"), ruota(s, 11.6, -4, 4, "rosso")
        s.via([(8, -6), (3, -3.6), (-4, -3.4)], 1.4, "argento")
    else:
        s.r(-8, -4.4, 16, 1.6, "nero", b=1)
        ruota(s, -11, -4.4, 4.4, "ottone"), ruota(s, 12, -4.4, 4.4, "ottone")
        s.a(-11, -3.6, 6, 185, 350, 2, "nero"), s.a(12, -3.6, 6, 185, 345, 2, "nero")


def valiant(s, mat="turchese", bagagli=0):
    """La Valiant: sei finestrini, la piega sul fianco dietro, la finta ruota sul baule."""
    if bagagli:
        s.r(-6.6, -20.4, 7, 4.8, "cuoio", b=1.4), s.r(1, -19, 4, 3.4, "granata", b=1.2), s.d(-3.6, -20.4, "ottone", 1, 5)
        s.via([(-8, -15.6), (6, -15.6)], 1, "argento", s=0)
    if bagagli > 1:
        s.p([(-14, -23), (8, -22.6), (13, -21.6), (8, -20.6), (-14, -20.6), (-16, -21.8)], "giallo", b=1.2), s.r(-14, -22, 24, 0.9, ROSSO, s=0)
    s.p([(-12.6, -9.4), (-7.6, -15), (4.4, -15), (9.6, -9.4)], mat, b=2)
    s.p([(-10.4, -9.8), (-6.8, -13.6), (-4.6, -13.6), (-4.6, -9.8)], "vetro", b=1), s.r(-3.6, -13.6, 4, 3.8, "vetro", b=1), s.p([(1.4, -13.6), (4, -13.6), (7.4, -9.8), (1.4, -9.8)], "vetro", b=1)
    s.p([(-19.6, -8.6), (-17, -10.4), (10, -10.2), (18.6, -9), (19.8, -7), (19.4, -3), (-19, -3), (-20, -5.4)], mat, b=2.6)
    s.curva([(-19, -8.4), (-13, -8), (-7, -6.4), (-3, -5)], 1, MAT[mat][6], s=0)
    s.e(18.4, -7, 1.6, mat="carta"), s.e(-18.8, -7.4, 1.2, 1.6, "rosso"), s.r(17, -4.6, 3.4, 1.4, "argento", b=1), s.r(-20.4, -4.8, 3.4, 1.4, "argento", b=1)
    ruota(s, -11.6, -3.6, 4), ruota(s, 12, -3.6, 4)


def imperial(s, mat="notte", tetto="bianco", fascia=True, bandiere=False):
    """L'Imperial: lunghissima, le pinne con il mirino, il fanale appeso davanti."""
    s.p([(-11.6, -10), (-8, -16), (4.6, -16), (9.6, -10)], tetto, b=2)
    s.p([(-7.6, -10.4), (-5.8, -14), (-1.2, -14), (-1.2, -10.4)], "vetro", b=1), s.p([(0, -14), (3.8, -14), (7, -10.4), (0, -10.4)], "vetro", b=1)
    s.p([(-22.4, -15.4), (-19.4, -15), (-9, -10.8), (12, -10.6), (20.6, -10), (22, -8.4), (22, -4), (20, -3), (-20, -3), (-21.6, -5), (-21, -11)], mat, b=2.6)
    s.via([(-20, -9.6), (20.4, -7.6)], 1, "argento", s=0)
    s.e(-21, -13, 1.3, mat="rosso"), s.e(20, -7, 1.7, mat="carta"), s.r(18.4, -4.8, 4.4, 1.6, "argento", b=1), s.r(-22.6, -5, 4.4, 1.6, "argento", b=1)
    ruota(s, -13, -3.6, 4, fascia=fascia), ruota(s, 13, -3.6, 4, fascia=fascia)
    if bandiere:
        s.via([(17, -10), (17, -18)], 1, "argento"), s.p([(17, -18.4), (11, -17.4), (11, -14), (17, -14.6)], "rosso", b=1), s.d(13, -17, BIANCO, 3, 1)


def corvette(s, mat="argento", numero=None, fari=False):
    """La Sting Ray: il muso a lama, i parafanghi a onda, il tetto che scende fino alla coda."""
    if fari:
        s.p([(18, -7.6), (28, -10.4), (28, -1), (18, -5.6)], c(PAGLIA, 13), s=0)
    s.p([(-13.6, -9), (-6, -13.6), (-1, -14.2), (3, -13.2), (8.4, -8.8)], mat, b=2)
    s.p([(-0.6, -12.6), (2.4, -11.8), (5.8, -9), (-1.6, -9)], "vetro", b=1), s.p([(-3, -12.4), (-3, -9.2), (-8.6, -9.2)], "vetro", b=1)
    s.piena([(-19.4, -6.4), (-17.4, -8.6), (-12, -10.6), (-6, -9), (2, -8.4), (8, -8.8), (12.4, -10), (17, -8.2), (20.6, -6), (19, -4), (17, -2.8), (0, -2.6), (-17, -2.8), (-19.2, -4.2)], mat, b=2.6)
    s.via([(-19, -6), (20, -5.8)], 1, STACCO[MAT[mat][2]], s=0)
    s.l(5.6, -5, 7.2, -5, 1, NERO, s=0), s.l(5.4, -7, 7.4, -7, 1, NERO, s=0)
    s.e(-19, -6.6, 1, mat="rosso")
    ruota(s, -11.6, -3.6, 4), ruota(s, 12.4, -3.6, 4)
    if numero:
        s.e(-2, -6, 4, mat=BIANCO, s=1), s.t(-1.6, -5.6, numero, NERO)


def mustang(s, mat="bianco", strisce=False, numero=None, fari=False):
    """La fastback: cofano lungo, coda corta, il tetto che arriva in fondo e la presa d'aria sul fianco."""
    if fari:
        s.p([(18, -8.6), (28, -11.4), (28, -2), (18, -6.4)], c(PAGLIA, 13), s=0)
    s.p([(-17.4, -9.6), (-6, -15), (2.4, -15), (8.4, -9.6)], mat, b=2)
    s.p([(-3.4, -13.4), (1.8, -13.4), (5.8, -10), (-3.4, -10)], "vetro", b=1)
    for i in range(3):
        s.l(-8.6 + i * 1.6, -11, -7.6 + i * 1.6, -13 - i * 0.2, 1, STACCO[MAT[mat][2]], s=0)
    if strisce:
        s.via([(-16.4, -10.6), (-6, -15), (2.4, -15)], 1.2, S13, s=0)
    s.p([(-19.4, -9.6), (-17, -10.6), (8, -10.4), (18.4, -9.6), (19.8, -7.8), (18.6, -3.4), (17, -2.8), (-18, -2.8), (-19.6, -5)], mat, b=2.6)
    s.via([(9, -7.4), (-3, -6.8), (-5, -5.4)], 1, STACCO[MAT[mat][2]], s=0), s.r(-6.4, -7.4, 1.8, 2.6, NERO, s=0)
    if strisce:
        s.r(-7, -4.4, 14, 1.6, S13, s=0), s.r(9, -10.2, 9, 1, S13, s=0)
    s.e(18.4, -7.4, 1.5, mat="carta"), s.r(-19.8, -8, 1.4, 3, "rosso", b=1)
    ruota(s, -11.6, -3.6, 4), ruota(s, 12, -3.6, 4)
    if numero:
        s.e(1.4, -7, 4.8, mat=BIANCO, s=1), s.t(1.4, -6.8, numero, NERO)


def daytona(s, mat="arancio", scia=False, numero=None):
    """La Daytona: il cuneo sul muso e l'ala alta più del tetto."""
    s.p([(-20, -10), (-19, -19), (-16.4, -19), (-15.4, -10)], "nero", b=1.6)
    s.p([(-22.6, -21.4), (-14, -20.6), (-14, -18.6), (-22.6, -19.2)], "nero", b=1.4, t=1)
    s.p([(-11, -10), (-5, -15), (3, -15), (9.6, -10)], mat, b=2)
    s.p([(-2, -13.4), (2.6, -13.4), (6.8, -10.4), (-2, -10.4)], "vetro", b=1), s.p([(-3.2, -13.2), (-3.2, -10.4), (-7.6, -10.4)], "vetro", b=1)
    s.p([(-21, -9.6), (-19, -10.6), (10, -10.4), (16, -8.8), (23, -4.6), (22.4, -3.2), (18, -2.8), (-20, -2.8), (-21.4, -5)], mat, b=2.6)
    s.p([(-20.8, -9.8), (-15.4, -10.4), (-14.4, -3), (-20.2, -3), (-21.2, -5)], "nero", b=1.6, t=0.5)
    s.via([(15, -8.4), (15, -3.4)], 1, STACCO[MAT[mat][2]], s=0)
    s.r(-21.6, -7.4, 1.4, 2.4, "rosso", b=1)
    ruota(s, -11.4, -3.6, 4), ruota(s, 10.6, -3.6, 4)
    if numero:
        s.t(0, -6.4, numero, BIANCO)


def deuce(s, mat="nero", fiamme=False, righe=False, tetto=None):
    """La coupé del '32 da hot rod: niente parafanghi, tetto abbassato, motore scoperto, gomme grosse dietro."""
    s.p([(-15, -4), (-16.4, -9), (-14.6, -12.4), (-11.4, -13), (-10.4, -17.6), (-8.6, -18.8), (0, -18.8), (2, -17.4), (3.4, -12.6), (4, -4)], mat, b=2.6)
    if tetto:
        s.p([(-10, -17.4), (-8.6, -18.8), (0, -18.8), (1.6, -17.4)], tetto, b=1, s=0)
    s.p([(-8.8, -16.8), (-4.4, -16.8), (-4.4, -13.4), (-9.6, -13.4)], "vetro", b=1), s.p([(-3, -16.8), (0.4, -16.8), (1.8, -13.4), (-3, -13.4)], "vetro", b=1)
    s.l(3.8, -12, 3.8, -5, 1, STACCO[MAT[mat][2]], s=0)
    s.p([(4, -5), (4, -11.6), (13.4, -10.8), (13.4, -5)], mat, b=1.6)
    if fiamme:
        s.p([(13.4, -10.6), (13.4, -5), (9, -5), (5, -5.8), (8, -6.8), (1, -7.8), (7, -8.8), (0, -10.2), (8, -10.6)], AMBRA, s=0), s.p([(13.4, -9), (13.4, -5.8), (10, -6), (10, -7.8), (7, -8), (11, -9)], ROSSO, s=0)
    else:
        s.r(5.4, -10, 6.4, 3.6, "acciaio", b=1, t=0.6)          # il motore a vista, con i tubi
        for i in range(3):
            s.d(6 + i * 2, -9.4, MAT["ferro"][1], 1, 3)
    if righe:
        s.via([(-14, -9.6), (-6, -8.6), (3, -8.4)], 1, ROSSO, s=0)
    s.p([(13.4, -12.4), (16, -11.8), (16, -4), (13.4, -4)], "argento", b=1.2), s.e(17.2, -9, 1.7, mat="argento")
    s.r(-9, -4.4, 20, 1.4, "nero", b=1), s.via([(8, -6), (2, -3.6), (-6, -3.2)], 1.4, "argento")
    ruota(s, -11, -5.4, 5.8, "rosso", righe), ruota(s, 12, -4, 4, "rosso", righe)


def belair(s, mat="turchese", tetto="bianco", gasser=False):
    """La Bel Air del '55: la fiancata a due tinte, il fanale con la palpebra, la calandra a griglia."""
    if gasser:
        s.via([(6, -3), (14, -1.6)], 1.6, "acciaio")
    s.p([(-12.6, -10), (-8.4, -16), (4.4, -16), (9, -10)], tetto, b=2)
    s.p([(-9.6, -10.6), (-6.8, -14.2), (-2, -14.2), (-2, -10.6)], "vetro", b=1), s.p([(-0.8, -14.2), (3.8, -14.2), (6.6, -10.6), (-0.8, -10.6)], "vetro", b=1)
    s.p([(-20.4, -10.6), (-17.6, -11.4), (9, -11), (18.6, -10.4), (20.4, -8.6), (20.2, -3.2), (-19.4, -3.2), (-20.6, -5.4)], mat, b=2.6)
    s.p([(-20, -10.4), (-12.4, -10.8), (-10, -7.6), (-20.4, -6.6)], tetto, b=1.4, s=0), s.via([(-20, -6.6), (-10, -7.4), (-12.4, -10.6)], 1, "argento", s=0), s.via([(-9, -7.4), (18, -7.6)], 1, "argento", s=0)
    s.e(18.8, -8.6, 1.7, mat="carta"), s.p([(-21, -10.4), (-19, -10.6), (-19.2, -7), (-21, -7.2)], "rosso", b=1)
    s.r(17.4, -5.4, 4, 1.8, "argento", b=1), s.r(-21.6, -5.4, 4, 1.8, "argento", b=1)
    ruota(s, -11.6, -3.6, 4.2, fascia=not gasser), ruota(s, 12.6, -3.6 if not gasser else -2, 4.2 if not gasser else 3.4, fascia=not gasser)


def impala58(s, mat="rosso", tetto="bianco", giu=0.0):
    """La '58: larga e lunga, i fari doppi, il parafango posteriore a gabbiano; `giu` è quanto si è seduta sulle sospensioni ad aria."""
    for x in (-13, 13):
        ruota(s, x, -3.6, 4.2, fascia=True)
    y = giu
    s.p([(-10.6, -10 + y), (-6.6, -15.6 + y), (3.6, -15.6 + y), (9.6, -10 + y)], tetto, b=2)
    s.p([(-7.4, -10.6 + y), (-4.8, -14 + y), (-0.8, -14 + y), (-0.8, -10.6 + y)], "vetro", b=1), s.p([(0.4, -14 + y), (3.2, -14 + y), (7.2, -10.6 + y), (0.4, -10.6 + y)], "vetro", b=1)
    corpo = s.M_p([(-22, -9.4 + y), (-19, -11.2 + y), (-10, -10.6 + y), (12, -10.6 + y), (21, -9.6 + y), (22.4, -7.4 + y), (22, -3 + y * 0.6), (-21.6, -3 + y * 0.6), (-22.8, -5.6 + y)])
    for x in (-13, 13):
        corpo &= ~(s.M_e(x, -3.6, 4.8 - y * 0.5) & (s.V > -7 + y))
    s.metti(corpo, mat, 2.6)
    s.via([(-21, -8 + y), (-12, -9.4 + y), (-6, -7 + y), (20, -7.4 + y)], 1, "argento", s=0)
    s.e(20.8, -7.8 + y, 1.4, mat="carta"), s.e(18.4, -7.8 + y, 1.2, mat="carta"), s.e(-21.8, -7 + y, 1.2, mat="rosso"), s.r(18.6, -5 + y * 0.8, 4.4, 1.7, "argento", b=1), s.r(-23, -5 + y * 0.8, 4.4, 1.7, "argento", b=1)


def belvedere(s, mat="sabbia", tetto="bianco", numero=None):
    """La Belvedere del '58: la pinna che parte da metà fiancata e sale fino in coda, il fregio dorato a freccia."""
    s.p([(-10.6, -10), (-5.8, -15.6), (4, -15.6), (9.4, -10)], tetto, b=2)
    s.p([(-7.6, -10.6), (-4.6, -14), (-0.8, -14), (-0.8, -10.6)], "vetro", b=1), s.p([(0.4, -14), (3.6, -14), (7, -10.6), (0.4, -10.6)], "vetro", b=1)
    s.p([(-22, -17), (-19.4, -16.6), (-4, -10.8), (11, -10.6), (19.6, -9.8), (21, -8), (20.6, -3), (-20, -3), (-21.6, -5.4), (-20.6, -9.6)], mat, b=2.6)
    s.p([(-20, -12.6), (-14, -11), (4, -8), (-14, -6.6), (-19.6, -6.4)], "ottone", b=1, s=0), s.via([(-20, -12.6), (4, -8), (-19.6, -6.4)], 1, "argento", s=0), s.via([(4, -8), (19, -7.8)], 1, "argento", s=0)
    s.p([(-21.6, -15.4), (-20, -14.8), (-20, -10.4), (-21, -10)], "rosso", b=1)
    s.e(19.4, -7.4, 1.4, mat="carta"), s.e(17, -7.6, 1.1, mat="carta"), s.r(17.4, -4.8, 4.2, 1.6, "argento", b=1), s.r(-22, -4.8, 4.2, 1.6, "argento", b=1)
    ruota(s, -12.6, -3.6, 4, fascia=True), ruota(s, 12.4, -3.6, 4, fascia=True)
    if numero:
        s.e(0, -7, 4.2, mat=BIANCO), s.t(0, -6.8, numero, NERO)


def gto(s, mat="blu", primer=False, scia=False):
    """La GTO del '66: il fianco a bottiglia, i montanti che proseguono fino in coda, il muso con i fari sovrapposti."""
    s.p([(-15.6, -10), (-6.4, -15.4), (2.6, -15.4), (8.6, -10)], mat, b=2)
    s.p([(-3.2, -14), (2, -14), (6, -10.4), (-3.2, -10.4)], "vetro", b=1), s.p([(-4.4, -14), (-4.4, -10.4), (-7.6, -10.4), (-6.4, -13)], "vetro", b=1)
    s.piena([(-20.8, -9.8), (-16, -11.4), (-9, -10.8), (-2, -9.6), (6, -10.2), (13, -10.8), (19.6, -10.2), (20.8, -7), (19.4, -3), (0, -2.8), (-19, -3), (-20.8, -6)], mat, b=2.6)
    if primer:          # il parafango e la portiera ancora da verniciare
        s.metti(s.M_p([(3, -12), (22, -12), (22, -2), (6, -2)]) & (s.M_p([(-21, -11.4), (21, -11.4), (21, -3), (-21, -3)])), "grigio", 2, s=0, su=True), s.r(-9, -9.4, 7.4, 5.8, "ferro", b=1, s=0, su=True)
    s.r(-7, -4.8, 14, 1, "argento", b=1, s=0), s.l(9, -7, 13, -7, 1, NERO, s=0)
    s.e(19.2, -8.8, 1.2, mat="carta"), s.e(19.4, -6.2, 1.2, mat="carta"), s.r(-21.2, -8.4, 1.4, 1.2, "rosso", b=1), s.r(-21.2, -6.4, 1.4, 1.2, "rosso", b=1)
    ruota(s, -11.8, -3.6, 4.2), ruota(s, 12.2, -3.6, 4.2)
    s.a(-11.8, -3.6, 3.2, 0, 360, 1, c(LUCI, 3), s=0), s.a(12.2, -3.6, 3.2, 0, 360, 1, c(LUCI, 3), s=0)          # la riga rossa sulle gomme


def charger66(s, mat="argento", numero=None, spoiler=False):
    """La prima Charger: un tetto solo dal parabrezza alla coda, il muso verticale tutto griglia."""
    s.p([(-19.4, -9.8), (-7, -15.8), (2, -15.8), (8.4, -10)], mat, b=2)
    s.p([(-2.4, -14.4), (1.6, -14.4), (6, -10.4), (-2.4, -10.4)], "vetro", b=1), s.p([(-3.6, -14.4), (-3.6, -10.4), (-10.4, -10.4), (-6.8, -13.8)], "vetro", b=1)
    s.p([(-21.4, -9.6), (-19, -10.6), (9, -10.6), (20, -10.2), (21.4, -9), (20.2, -3), (-20.4, -3), (-21.8, -5.4)], mat, b=2.6)
    s.via([(-20.6, -7.2), (19.8, -7.4)], 1, STACCO[MAT[mat][2]], s=0), s.r(19.6, -9.4, 1.6, 4.4, "ferro", b=1), s.r(-22, -8.6, 1.6, 2.8, "rosso", b=1)
    s.r(18.6, -4.8, 3.6, 1.6, "argento", b=1), s.r(-22, -4.8, 3.6, 1.6, "argento", b=1)
    if spoiler:
        s.p([(-22.4, -12), (-18, -11), (-18, -9.8), (-21.6, -9.8)], "nero", b=1)
    ruota(s, -12, -3.6, 4.2), ruota(s, 12.2, -3.6, 4.2)
    if numero:
        s.e(-0.6, -6.8, 4.4, mat=BIANCO), s.t(-0.4, -6.6, numero, NERO)


def tre_carburatori(s, x, y, filtri=False, aperte=False):
    """Tre doppi corpi in fila sul collettore."""
    s.p([(x - 17, y), (x + 17, y), (x + 14, y - 4), (x - 14, y - 4)], "ferro", b=1.4), s.via([(x - 13, y - 7), (x + 13, y - 7)], 1, "argento", s=0)
    for i in (-1, 0, 1):
        X = x + i * 10.4
        s.r(X - 3.4, y - 10.4, 6.8, 7, "ottone", b=1.4), s.d(X - 1.4, y - 7.6, MAT["ottone"][6], 2, 1)
        if filtri:
            s.r(X - 4.2, y - 15, 8.4, 4.4, "argento", b=1.6, rad=1), s.r(X - 3.4, y - 13, 6.8, 1, c(CROMO, 3), s=0), s.r(X - 1, y - 16.4, 2, 1.6, "ottone", b=1)
        else:
            s.e(X, y - 12, 4.6, 2.6 if aperte else 1.8, "argento", b=1.4), s.e(X, y - 12, 3.2, 1.6 if aperte else 0.9, NERO, s=0)


S13 = c(*S(13))


def dall_alto(s, mat="rosso", freni=False):
    """Un'auto vista da sopra, il muso in alto: 10 × 20."""
    s.r(-5, -9.6, 10, 19.4, mat, b=2.4, rad=2.6)
    s.p([(-3.6, -3.6), (3.6, -3.6), (3, -0.8), (-3, -0.8)], "vetro", b=1), s.r(-3, 4.4, 6, 1.8, "vetro", b=1), s.r(-3, -0.4, 6, 4.4, mat, b=1.4, t=0.8, s=0)
    s.d(-4, -9.4, CREMA, 2, 1), s.d(2, -9.4, CREMA, 2, 1), s.d(-4, 8.6, ROSSO if freni else c(LUCI, 2), 2, 1), s.d(2, 8.6, ROSSO if freni else c(LUCI, 2), 2, 1)


def fiamma(s, x, y, w, h, m="fuoco"):
    """Una fiamma ferma: rosso fuori, giallo dentro."""
    f = lambda k, sale: [(x - w / 2 * k, y - h * 0.24 * k), (x - w * 0.46 * k, y - h * 0.52 * k), (x - w * 0.2 * k, y - h * 0.5 * k), (x - w * 0.12 * k, y - h * k), (x + w * 0.16 * k, y - h * 0.6 * k), (x + w * 0.34 * k, y - h * 0.8 * k), (x + w / 2 * k, y - h * 0.3 * k), (x + w * 0.3 * k, y), (x - w * 0.3 * k, y)]
    s.piena(f(1, 0), c(LUCI, 3), s=1), s.piena(f(0.76, 0), c(TERRA, 11), s=0), s.piena(f(0.5, 0), AMBRA, s=0)
    if w > 7:
        s.piena(f(0.26, 0), CREMA, s=0)


def palma(s, x, y, h, piega=2, mat="bosco"):
    """Tronco e sette fronde."""
    s.curva([(x, y), (x + piega * 0.3, y - h * 0.5), (x + piega, y - h)], 2, "legno")
    X, Y, q = x + piega, y - h, h * 0.42
    for a, l in ((200, 1), (340, 1), (160, 0.9), (20, 0.9), (235, 0.8), (305, 0.8)):
        u, v = giro(X, Y, q * l, a)
        s.curva([(X, Y), ((X + u) / 2, (Y + v) / 2 - 1.6), (u, v + 1.6)], 2, mat, s=0)
    s.d(X - 1, Y, "cuoio", 2, 1)


def sole(ic, x, y, q, righe=True):
    """Il sole di Pacific Motors, tagliato a strisce in basso."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(x, y, q, mat=c(CIELO, 12), s=0), s.metti(s.M_e(x, y, q) & (s.V < y - q * 0.2), c(CIELO, 14), s=0), s.metti(s.M_e(x, y, q) & (s.V > y + q * 0.35), c(CIELO, 10), s=0)
        if righe:
            s.togli((s.V > y) & (np.floor(s.V - y).astype(int) % 3 == 2))


def moneta(s, x, y, q=3.4, mat="oro"):
    s.e(x, y, q, mat=mat, b=1.6)
    if q >= 3:
        s.r(x - 0.5, y - q * 0.45, 1, q * 0.9, MAT[mat][1], s=0)


def pila(s, x, y, n, q=4, mat="oro"):
    """Una pila di monete vista un po' dall'alto."""
    for i in range(n):
        s.e(x, y - i * 2, q, 1.8, mat, b=1.2)
    s.e(x, y - (n - 1) * 2 - 0.2, q - 1.2, 0.9, MAT[mat][5], s=0)


def scacchi(s, x, y, w, h, q=2, scuro=None):
    """Quadretti bianchi e neri dentro un rettangolo."""
    k = (np.floor((s.U - x) / q) + np.floor((s.V - y) / q)).astype(int) % 2 == 0
    m = s.M_r(x, y, w, h)
    s.metti(m & k, c(NEUTRO, 13), s=0), s.metti(m & ~k, scuro or c(ASFALTO, 2), s=0)


def bandiera(s, x, y, w=15, h=11, asta=24, onda=1.6, verso=1):
    """A scacchi, che sventola: l'asta in x, y (in basso)."""
    s.l(x, y, x, y - asta, 1.8, "legno")
    u, v = (s.U - x) * verso, s.V - (y - asta + 1) - np.sin(np.clip((s.U - x) * verso, 0, w) / w * 5.2) * onda
    m = (u >= 0.6) & (u <= w) & (v >= 0) & (v <= h)
    s.metti(m, c(NEUTRO, 13))
    s.metti(m & ((np.floor(u / 3) + np.floor(v / 2.8)).astype(int) % 2 == 0), c(ASFALTO, 2), s=0)
    s.metti(m & (np.floor(u / w * 4).astype(int) == 2) & ((np.floor(u / 3) + np.floor(v / 2.8)).astype(int) % 2 == 1), c(NEUTRO, 10), s=0)


def alloro(s, x, y, q, mat="oro", da=35, a=150):
    """Due rami, aperti in alto."""
    for v in (-1, 1):
        n = max(4, int(q * 0.42))
        for i in range(n):
            g = 90 + v * (18 + i * (a - 30) / n)
            X, Y = giro(x, y, q, g)
            s.e(X, Y, 2.3, 1.7, mat, b=1.2)
        s.metti(s.M_a(x, y, q - 1.4, *((90, 90 + a - 12) if v > 0 else (90 - a + 12, 90)), 1), MAT[mat][1], s=0)


def corona(s, x, y, w=14, h=9, mat="oro", gemme="rosso"):
    s.p([(x - w / 2, y), (x - w / 2 - 0.6, y - h * 0.8), (x - w * 0.24, y - h * 0.42), (x, y - h), (x + w * 0.24, y - h * 0.42), (x + w / 2 + 0.6, y - h * 0.8), (x + w / 2, y)], mat, b=2)
    s.r(x - w / 2, y - 1.4, w, 2.6, mat, b=1.2)
    s.d(x - 0.6, y - 0.6, gemme, 2, 1)
    for v in (-1, 0, 1):
        s.d(x + v * w / 2 - 0.5 + v * 0.2, y - (h if v == 0 else h * 0.8) - 1, MAT[mat][6])


def chiave_inglese(s, x0, y0, x1, y1, w=3.4, mat="argento"):
    """A forchetta da una parte, a stella dall'altra."""
    g = math.degrees(math.atan2(y1 - y0, x1 - x0))
    s.l(x0, y0, x1, y1, w, mat)
    s.e(x0, y0, w * 1.35, mat=mat, b=2), s.e(x1, y1, w * 1.2, mat=mat, b=2)
    u, v = giro(x0, y0, w * 1.6, g + 180)
    s.togli(s.M_l(x0 + (x0 - u) * 0.0, y0, u, v, w * 0.95)), s.togli(s.M_e(x1, y1, w * 0.5))


def candela(s, x, y, scintilla=0, cotta=False):
    """Una candela, il filetto in basso: alta 26."""
    s.r(x - 1.5, y - 14, 3, 3, "argento", b=1), s.p([(x - 1.6, y - 11), (x + 1.6, y - 11), (x + 2.8, y - 3), (x - 2.8, y - 3)], "bianco", b=2)
    for i in range(3):
        s.r(x - 2.2 - i * 0.2, y - 9.4 + i * 2.2, 4.4 + i * 0.4, 0.9, c(NEUTRO, 8), s=0)
    s.p([(x - 4.6, y - 3), (x + 4.6, y - 3), (x + 4.6, y + 1), (x + 3.4, y + 2), (x - 3.4, y + 2), (x - 4.6, y + 1)], "acciaio", b=1.4), s.l(x - 1.5, y - 2, x - 1.5, y + 1, 1, "acciaio", s=0, t=1.6)
    for i in range(3):
        s.r(x - 2.8, y + 2.4 + i * 1.9, 5.6, 1.9, "ottone", b=1)
    s.r(x - 0.8, y + 8, 1.6, 1.8, "argento" if not cotta else "nero", b=1), s.via([(x + 2.4, y + 8), (x + 2.4, y + 11), (x - 0.4, y + 11)], 1.2, "argento")
    if scintilla:
        s.p(stellato(x - 0.4, y + 10, 3 + scintilla * 1.6, 1.2 + scintilla * 0.5, 4 if scintilla < 2 else 8), TURCHESE, s=0), s.p(stellato(x - 0.4, y + 10, 1.6 + scintilla * 0.9, 1, 4), BIANCO, s=0)


def fumo_a_sbuffi(s, tondi, mat="nuvola"):
    s.nuvola(tondi, mat, b=4.5)


def freccia(s, punti, w=2.6, mat="giallo", testa=4):
    """Una freccia curva: la punta è sull'ultimo punto."""
    p = morbida(punti)
    (x0, y0), (x1, y1) = p[-4], p[-1]
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    m = s.M_p([giro(x1, y1, testa, a), giro(x1, y1, testa, a + 128), giro(x1, y1, testa, a - 128)])
    for (u, v), (z, t) in zip(p[:-2], p[1:-1]):
        m |= s.M_l(u, v, z, t, w)
    s.metti(m, mat, 1.4)


# ==================================================================================================== STRADA

def chilometri(ic, g):
    """La costiera che va verso il sole; poi la palma, l'auto, il cartello della Route 1."""
    q = 8 if g < 2 else 10
    ic.alone(3, 6, q + 4), sole(ic, 3, 6, q)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.piena([(-30, 28), (-24, 14), (-10, 9.6), (6, 10), (14, 9.6), (26, 14), (30, 28)], "bosco", b=1, t=-1, s=0)
        for i, k in ((0, AVORIO), (1, c(ASFALTO, 7))):                       # la banchina chiara, e dentro l'asfalto
            s.p([(-13 + i * 1.4, 25), (-5.4 + i * 1.2, 16), (0.4 + i, 10), (5.6 - i, 10), (9.4 - i * 1.2, 16), (13 - i * 1.4, 25)], k, s=0)
        for y, h, w in ((11, 2, 1), (14.4, 2.4, 1.4), (19, 3.4, 2)):
            s.r(2.6 - (y - 10) * 0.2 - w / 2, y, w, h, AMBRA, s=0)
    if g >= 1:
        with ic.cosa(dentro=ic.dentro) as s:
            palma(s, 13, 19, 27, 1.5)
    if g >= 2:
        with ic.cosa(-3, 18, 0.72) as s:
            s.p([(-6.4, -7), (-4.4, -12), (4.4, -12), (6.4, -7)], "vetro", b=1.4), s.r(-8.6, -7.4, 17.2, 6.6, "rosso", b=2.4, rad=2), s.e(-6, -4.2, 1.6, mat=CREMA), s.e(6, -4.2, 1.6, mat=CREMA), s.r(-3.4, -4.4, 6.8, 1.6, "argento", b=1, s=0), s.r(-8, -1.4, 3.4, 2.6, "gomma", b=1), s.r(4.6, -1.4, 3.4, 2.6, "gomma", b=1)
    if g >= 3:
        with ic.cosa(-10.5, -6) as s:
            s.r(-0.7, 4, 1.6, 12, "acciaio", b=1)
            s.p([(-6, -6), (-3, -5), (0, -6.6), (3, -5), (6, -6), (7, -1), (5, 5), (0, 7.4), (-5, 5), (-7, -1)], "bianco", b=1.6), s.p([(-6.2, -4), (6.2, -4), (6.6, -1.8), (-6.6, -1.8)], S13, s=0), s.t(0, 2, "1", NERO), s.d(-1, 0, NERO), s.d(-1, 4, NERO, 3, 1)


def velocita(ic, g):
    """Il tachimetro: l'ago va sempre più in là, all'ultimo grado il vetro si crepa e il fondo scala brucia."""
    ago = (-160, -100, -22, 22)[g]
    if g == 3:
        with ic.cosa(ombra=False) as s:
            fiamma(s, 14, 8, 13, 24), fiamma(s, 7, -8, 10, 13)
    with ic.cosa(0, 1) as s:
        s.e(0, 0, 16, mat="argento", b=3), s.e(0, 0, 13.4, mat=c(ASFALTO, 2)), s.metti(s.M_e(0, 0, 13.4) & (s.V < -2), c(ASFALTO, 4), s=0)
        s.a(0, 0, 11.6, -20, 32, 2.4, ROSSO, s=0)
        for i in range(9):
            a = -205 + i * 29
            u, v = giro(0, 0, 12, a)
            z, t = giro(0, 0, 9 if i % 2 == 0 else 10.4, a)
            s.l(u, v, z, t, 1, AVORIO, s=0)
        s.r(-4.6, 5, 9.2, 4, "nero", b=1)
        for i, q in enumerate(("130", "161", "210", "250")[g]):
            s.d(-4 + i * 3, 6, (AMBRA, AMBRA, CORALLO, ROSSO)[g], 2, 2)
        u, v = giro(0, 0, 11.4, ago)
        s.l(0, 0, u, v, 1.8, ROSSO if g < 3 else CREMA, s=1), s.e(0, 0, 2.6, mat="argento", b=2)
        if g >= 1:
            s.e(0, 0, 1, mat=ROSSO, s=0)
        if g == 3:
            for a in ((9, 2, 5, -4), (5, -4, 8, -9), (5, -4, -1, -7), (-1, -7, -4, -12)):
                s.l(*a, 1, BIANCO, s=0)
        else:
            s.a(0, 0, 11, 200, 250, 1, c(VETRO, 11), s=0)
    if g == 2:
        with ic.cosa(ombra=False) as s:
            for y in (-9, -3, 3):
                s.l(-21, y, -16 - abs(y) * 0.3, y, 1.2, BIANCO)


def sorpassi(ic, g):
    """La strada vista da sopra: a ogni grado l'auto rossa è più avanti, e quelle dietro aumentano."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-15, -24, 30, 48, c(ASFALTO, 5), s=0), s.r(-15, -24, 1.6, 48, AVORIO, s=0), s.r(13.4, -24, 1.6, 48, AVORIO, s=0)
        for y in range(-24, 24, 9):
            s.r(-1, y + (0, 3, 6, 2)[g], 2, 5, AMBRA, s=0)
    mie = (6.5, 1, -4, -7)[g]
    altre = ([(7, -6, "bianco")], [(7, 2, "bianco")], [(7, 6, "bianco"), (7.6, -15, "giallo")], [(7, 8, "bianco"), (7.4, -13, "giallo"), (-7, 17, "turchese")])[g]
    for x, y, m in altre:
        with ic.cosa(x, y, 0.92, dentro=ic.dentro) as s:
            dall_alto(s, m, True)
    if g >= 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x in (-10, -7, -4):
                s.l(x, mie + 12, x, mie + 18 - abs(x + 7) * 0.8, 1.2, BIANCO)
    with ic.cosa(-7, mie, 0.98, rot=(16, 8, 0, 0)[g], dentro=ic.dentro) as s:
        dall_alto(s, "rosso")
        if g == 3:
            s.r(-1.4, -9, 1, 18, BIANCO, s=0), s.r(0.6, -9, 1, 18, BIANCO, s=0)


def abitacolo(ic, g):
    """Il volante a tre razze con l'anello del clacson; poi i guanti, i dadi, la strada nel parabrezza."""
    if g >= 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-20, -2), (-16, -18), (16, -18), (20, -2)], c(CIELO, 6), s=0), s.p([(-18, -9), (18, -9), (20, -2), (-20, -2)], c(MARE, 5), s=0), s.p([(-2, -9), (3, -9), (13, -2), (-9, -2)], c(ASFALTO, 5), s=0), s.e(7, -10.5, 4, mat=c(CIELO, 13), s=0), s.r(-20, -9, 40, 1, c(CIELO, 10), s=0)
            s.r(-21, -2.4, 42, 26, "mogano", b=2)
    with ic.cosa(0, 3 if g >= 2 else 1) as s:
        s.a(0, 0, 14.4, 0, 360, 3.8, "nero", t=0.6)
        s.l(-13, 0, 13, 0, 3, "argento"), s.l(0, 0, 0, 13, 3, "argento"), s.a(0, 0, 8.4, 20, 160, 1.4, "argento")
        s.e(0, 0, 4.4, mat="rosso", b=3), s.e(0, 0, 2, mat="argento", b=1.6)
        s.a(0, 0, 14.4, 205, 260, 1, c(ASFALTO, 14), s=0)
    if g >= 1:
        for v in (-1, 1):
            with ic.cosa(v * 13.6, 0 if g >= 2 else -3, flip=v > 0) as s:
                s.p([(-4.6, -4), (1, -5.6), (3.4, -4), (3.6, 3), (1, 5), (-3, 9.6), (-7.4, 6)], "cuoio", b=2.4)
                for i in range(3):
                    s.l(0.6, -2.6 + i * 2.4, 3.6, -2.6 + i * 2.4, 1, STACCO[MAT["cuoio"][2]], s=0)
                s.d(-3, -1, NERO), s.d(-3, 2, NERO)
    if g >= 3:
        with ic.cosa(-6, -13) as s:
            s.l(4, -7, 1, -2, 1, AVORIO, s=0), s.l(4, -7, 8, -1, 1, AVORIO, s=0)
            s.r(-4, -3, 7, 7, "bianco", b=1.2), s.d(-3, -2, NERO), s.d(1, 2, NERO), s.d(-1, 0, NERO), s.r(5, -1, 7, 7, "bianco", b=1.2), s.d(6, 0, NERO), s.d(10, 4, NERO)


def uscita(ic, g):
    """La cartina: il percorso tratteggiato si allunga, e in fondo c'è la bandierina."""
    with ic.cosa(rot=-6) as s:
        for i, x in enumerate((-15.5, -5.5, 4.5)):
            s.p([(x, -12 + (i % 2) * 2.4), (x + 10.6, -12 + (1 - i % 2) * 2.4), (x + 10.6, 11 + (1 - i % 2) * 2.4), (x, 11 + (i % 2) * 2.4)], "carta", b=1.4, t=-0.4 if i % 2 else 0.2)
        s.p([(4, -11), (15, -10), (15, 11), (12, 8), (10, 2), (12, -3), (8, -7)], c(MARE, 11), s=0), s.p([(-15.4, 6), (-10, 4), (-6, 8), (-7, 12.6), (-15.4, 11)], c(VERDE, 11), s=0)
        via = morbida([(-12, 9), (-10, 2), (-4, 4), (0, -1), (-6, -6), (1, -8), (6, -4), (7, 4), (3, 9)])
        n = int(len(via) * (0.3, 0.52, 0.76, 1)[g])
        for i in range(0, n, 3):
            s.d(*via[i], c(LUCI, 3), 2, 2)
        s.e(*via[0], 2.2, mat="blu", b=1.6)
        fine = via[n - 1]
    with ic.cosa(*fine) as s:
        s.piena([(0, 1), (-4, -5), (-4, -9), (0, -11.6), (4, -9), (4, -5)], "rosso", b=2.6), s.e(0, -6.8, 1.7, mat=BIANCO, s=0)
    if g >= 2:
        with ic.cosa(-13, -11) as s:
            s.p(stellato(0, 0, 6, 1.8, 4), "ottone", b=1.2), s.d(-0.5, -0.5, NERO)
    if g >= 3:
        with ic.cosa(12, -11) as s:
            s.e(0, 0, 5, mat="giallo", b=3), s.togli(s.M_e(2.6, -1.4, 4.4))


def tramonti(ic, g):
    """Il sole che scende sul Pacifico: più uscite, più grande il sole. Poi i gabbiani, la palma, la vela."""
    q = (8, 11, 13, 15)[g]
    ic.alone(0, 6, q + 5, 2)
    sole(ic, 0, 7, q)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 10, 48, 16, c(MARE, 4), s=0)
        for i in range(6):
            w = (16, 11, 14, 8, 10, 5)[i] * (0.7 + g * 0.12)
            s.r(-w / 2 + (i % 2) * 2 - 1, 10 + i * 2, w, 1, c(CIELO, 13 - i), s=0)
        for x, y, w in ((-19, 12, 5), (12, 14, 6), (-15, 17, 4), (9, 18, 4)):
            s.r(x, y, w, 1, c(MARE, 8), s=0)
    if g >= 1:
        for x, y, k in ((-10, -9, 1), (9, -12, 1), (1, -15, 0))[: 2 if g < 3 else 3]:
            with ic.cosa(x, y, ombra=False, filo=False) as s:
                s.mappa(-4, -2, "##...##/..#.#../...#..." if k else "#.#/.#.", {"#": NERO})
    if g >= 2:
        with ic.cosa(dentro=ic.dentro) as s:
            palma(s, -14, 21, 27, 3, "bosco")
            s.piena([(-24, 24), (-22, 19), (-14, 18), (-6, 20), (0, 24)], "bosco", b=2)
    if g >= 3:
        with ic.cosa(10, 12) as s:
            s.p([(0, -13), (0, -2), (-6, -2)], "bianco", b=1.6), s.p([(1.4, -11), (1.4, -2), (6.4, -2)], "rosso", b=1.4), s.p([(-7, -0.6), (7.4, -0.6), (5, 2.6), (-5, 2.6)], "mogano", b=1.4, t=1)


# ==================================================================================================== GUIDA

def esperto(ic, g):
    """La testa di chi guida: cuffia di cuoio, casco aperto, casco con la striscia, casco con la visiera d'oro e le stelle."""
    with ic.cosa(0, 1) as s:
        s.piena([(-7, 8), (-8, 0), (-6, -6), (6, -6), (8, 0), (7, 8), (3, 13), (-3, 13)], "pelle", b=4)
        s.r(-1, 3, 2, 4, "pelle", b=1, t=1), s.r(-3, 9, 6, 1.2, MAT["pelle"][0], s=0)
        if g == 0:
            s.piena([(-9.6, 6), (-10.6, -4), (-7, -12), (0, -14.6), (7, -12), (10.6, -4), (9.6, 6), (7, 8), (7.4, -1), (-7.4, -1), (-7, 8)], "cuoio", b=3)
            s.l(0, -14, 0, -6, 1, MAT["cuoio"][1], s=0), s.curva([(-7, 8), (-5, 12), (0, 14.4)], 1.4, "cuoio"), s.curva([(7, 8), (5, 12), (0, 14.4)], 1.4, "cuoio")
            s.r(-10, -5, 20, 2, "nero", b=1), s.e(-4, -2, 4, 3.4, "argento", b=1.4), s.e(4, -2, 4, 3.4, "argento", b=1.4), s.e(-4, -2, 2.8, 2.3, "vetro", b=2, t=1), s.e(4, -2, 2.8, 2.3, "vetro", b=2, t=1), s.d(-6, -4, BIANCO, 2, 1), s.d(2, -4, BIANCO, 2, 1)
            return
        mat = ("", "bianco", "rosso", "blu")[g]
        s.piena([(-11, 7), (-13, -3), (-9, -12.4), (0, -16), (9, -12.4), (13, -3), (11, 7), (8, 8.6), (8, -2), (-8, -2), (-8, 8.6)], mat, b=5)
        s.curva([(-8, 8), (-5, 13), (0, 15)], 1.6, "nero"), s.curva([(8, 8), (5, 13), (0, 15)], 1.6, "nero")
        if g == 1:
            s.r(-9, -3, 18, 1.6, "nero", b=1), s.d(-5, 0, NERO, 2, 2), s.d(3, 0, NERO, 2, 2), s.e(-10, 3, 1.4, mat="argento"), s.e(10, 3, 1.4, mat="argento")
            return
        s.p([(-2.4, -15.8), (2.4, -15.8), (2.4, -4), (-2.4, -4)], "bianco", b=1.4, s=0)
        s.piena([(-9, -5), (0, -6.4), (9, -5), (9, 2), (5, 4), (0, 3), (-5, 4), (-9, 2)], "vetro" if g == 2 else "oro", b=3), s.l(-6, -2.6, -2, 1.4, 1.4, BIANCO if g == 2 else CREMA, s=0), s.l(-3, -3, 1, 1, 1, BIANCO if g == 2 else CREMA, s=0)
        s.e(-10.6, -3, 1.4, mat="argento"), s.e(10.6, -3, 1.4, mat="argento")
        if g == 3:
            for v in (-1, 1):
                s.p(stellato(v * 6.6, -9.4, 2.8, 1.2), AMBRA, s=0)


def derapate(ic, g):
    """Il cartello «strada sdrucciolevole»: poi le scie si allungano, il cartello si ammacca, prende i colpi e le toppe."""
    with ic.cosa(0, 0, rot=(0, 0, 8, -10)[g]) as s:
        s.r(-1.2, 8, 2.4, 13, "acciaio", b=1)
        s.p([(0, -17.4), (15.4, -2), (0, 13.4), (-15.4, -2)], "nero", b=1.4), s.p([(0, -15.6), (13.6, -2), (0, 11.6), (-13.6, -2)], "giallo", b=1.6)
        s.p([(-3.4, -8), (-2.2, -11), (2.4, -11), (3.6, -8)], NERO, s=0), s.r(-4.6, -8, 9.4, 4, NERO, s=0), s.r(-4.4, -4, 2.4, 1.6, NERO, s=0), s.r(2.2, -4, 2.4, 1.6, NERO, s=0), s.d(-4, -7, AMBRA, 2, 1), s.d(2, -7, AMBRA, 2, 1), s.r(-1.8, -10, 3.8, 1.6, AMBRA, s=0)
        n = (5, 8, 9, 9)[g]
        for v in (-1, 1):
            s.via([(v * 3 + math.sin(i * 0.9) * 2.2, -1.6 + i * 1.1) for i in range(n)], 1.4, NERO, s=0)
        if g >= 1:
            s.d(-1, -14, NERO), s.d(-1, 9, NERO), s.d(-12, -2, NERO), s.d(10, -2, NERO)
        if g >= 2:
            for x, y in ((8, -4), (-8, 1)):
                s.e(x, y, 1.6, mat=NERO, s=0), s.a(x, y, 2.4, 0, 360, 1, "argento", s=0)
        if g >= 3:
            s.e(-7.4, -5, 3.2, mat="rosso", b=1), s.t(-7, -4.6, "1", BIANCO), s.p(stellato(7, 2.4, 3.6, 1.5), "turchese", b=1)
    if g >= 1:
        with ic.cosa(ombra=False) as s:
            fumo_a_sbuffi(s, [(-15, 17, 2.8), (-11, 18.6, 2.2)][: g] + ([(14, 17, 3), (10, 18.8, 2.4)] if g > 1 else []))


def testacoda(ic, g):
    """La trottola: gira più forte, si riempie di righe e di scintille."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(0, 16, (6, 9, 12, 14)[g], 2.6, c(ASFALTO, 1), s=0)
        for i in range(g + 1):
            s.metti(s.M_a(0, 14, 9 + i * 3.4, 0, 360, 1.2) & ((np.degrees(np.arctan2(s.V - 14, s.U)) + i * 50) % 120 < 70) & (s.V > 11 - i), c(ASFALTO, 13), s=0)
    with ic.cosa(0, 1, rot=(12, -10, 14, 0)[g]) as s:
        s.r(-1.2, -16, 2.4, 6, "legno", b=1), s.e(0, -16, 2.4, 1.6, "legno")
        m = ("rosso", "rosso", "turchese", "viola")[g]
        s.piena([(-13, -4), (-9, -9.4), (0, -11), (9, -9.4), (13, -4), (9, 3), (3, 9), (0, 15), (-3, 9), (-9, 3)], m, b=6)
        s.metti((np.abs(s.V + 5.4 - np.abs(s.U) ** 2 * 0.012) < 1.5), "giallo", 1, s=0, su=True)
        if g >= 1:
            s.metti((np.abs(s.V - 0.6 - np.abs(s.U) ** 2 * -0.012) < 1.1), "bianco", 1, s=0, su=True)
        if g >= 2:
            s.metti((np.abs(s.V - 5) < 1), "arancio", 1, s=0, su=True)
        if g == 3:
            for x in (-9, -3, 3, 8):
                s.d(x, -7.4, BIANCO, 1, 1)
        s.l(0, 14, 0, 16.6, 1.6, "argento")
        s.l(-7, -7.6, -3, -9, 1.2, BIANCO, s=0)
    with ic.cosa(ombra=False) as s:
        for v in ((-1, 1) if g else (1,)):
            freccia(s, [(v * 11, -14), (v * 16.4, -9), (v * 17, -2)], 1.6, "giallo", 3)
    if g >= 2:
        for x, y in ((-15, 9), (15, 10), (-8, -17))[: g]:
            luccica(ic, x, y, 1)


def fumo(ic, g):
    """La gomma che fuma: un filo, una nuvola, una cortina, e sotto il fuoco."""
    x = (0, 3, 5, 6)[g]
    if g >= 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            fumo_a_sbuffi(s, [(-9, 10, 5), (-13, 5, 4.6), (-6, 3, 4)] + [(-14, -2, 5.4), (-8, -6, 5), (-15, 12, 5)] * (g >= 2) + [(-12, -11, 5.6), (-3, -13, 5), (5, -14, 4), (-17, 5, 5)] * (g >= 3))
    if g == 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            fiamma(s, -5, 16, 13, 15), fiamma(s, 14, 16, 8, 9)
    with ic.cosa(x, 2) as s:
        s.e(0, 0, 13.4, mat="gomma", b=4, t=0.7)
        for i in range(18):
            u, v = giro(0, 0, 13, i * 20 + g * 7)
            s.d(u - 0.5, v - 0.5, NERO)
        s.a(0, 0, 9.6, 0, 360, 1, AVORIO, s=0) if g < 2 else s.a(0, 0, 9.6, 0, 360, 1.2, ROSSO, s=0)
        s.e(0, 0, 7.4, mat="argento", b=2)
        for i in range(5):
            u, v = giro(0, 0, 4.4, i * 72 - 90)
            s.e(u, v, 1.5, mat=NERO, s=0)
        s.e(0, 0, 2, mat="argento", b=1.4)
    with ic.cosa(ombra=False) as s:
        s.r(x - 13, 16, 24, 1.4, NERO)
        if g == 0:
            s.curva([(-10, 15), (-13, 10), (-9, 5), (-13, -1), (-10, -7), (-12, -11)], 3, "bianco"), s.e(-8, 14, 3, mat="bianco"), s.e(-12, 14, 2.4, mat="bianco")


def scatto(ic, g):
    """L'impennata: il muso sale a ogni grado."""
    terra(ic, 15)
    gradi = (-4, -11, -20, -31)[g]
    with ic.cosa(ombra=False) as s:
        fumo_a_sbuffi(s, [(-15, 13, 3), (-18, 11, 2.4)] + [(-12, 15, 3), (-19, 7, 3.4)] * (g >= 1) + [(-15, 7, 4), (-20, 2, 3.4)] * (g >= 2))
    a = math.radians(gradi)
    # si gira attorno alla ruota dietro
    px, py = -11.6 * 0.92, -3.6 * 0.92
    x0, y0 = -9.4, 12
    with ic.cosa(x0 - (px * math.cos(a) - py * math.sin(a)), y0 - (px * math.sin(a) + py * math.cos(a)), 0.92, rot=gradi) as s:
        mustang(s, ("turchese", "arancio", "giallo", "rosso")[g])
        if g >= 2:
            s.p([(8, -10), (9, -13), (14, -13), (14, -10)], "argento", b=1.2)
        if g == 3:
            s.p([(-12, -9.6), (17, -8.6), (17, -7.4), (-12, -8.2)], BIANCO, s=0)
    if g >= 3:
        with ic.cosa(ombra=False) as s:
            fiamma(s, -18, 16, 8, 10)
    if g >= 1:
        with ic.cosa(ombra=False) as s:
            freccia(s, [(10, 11), (15, 7), (16.4, 1 - g)], 1.6, "giallo", 3)


def frenata(ic, g):
    """Il tamburo, il tamburo alettato, il disco con la pinza, il disco rovente."""
    with ic.cosa(-1, 0) as s:
        if g < 2:
            s.e(0, 0, 15, mat="acciaio" if g == 0 else "argento", b=4)
            if g == 1:
                for i in range(24):
                    u, v = giro(0, 0, 14.6, i * 15)
                    z, t = giro(0, 0, 11.6, i * 15)
                    s.l(u, v, z, t, 1, MAT["ferro"][1], s=0)
            else:
                s.a(0, 0, 13, 0, 360, 1, MAT["ferro"][2], s=0)
            s.e(0, 0, 10.4, mat="ferro", b=2.4, t=1.4)
            for i in range(4 if g == 0 else 0):
                u, v = giro(0, 0, 7.8, i * 90 + 45)
                s.e(u, v, 1.4, mat=NERO, s=0)
        else:
            s.e(0, 0, 15.4, mat="argento" if g == 2 else "arancio", b=2)
            for i in range(24):
                for q, d in ((8.8, 0), (11, 6), (13.2, 12)):
                    if i % 2 == 0:
                        u, v = giro(0, 0, q, i * 15 + d)
                        s.d(u - 0.5, v - 0.5, MAT["ferro"][1] if g == 2 else c(LUCI, 2))
            s.e(0, 0, 7.4, mat="ferro", b=2, t=1)
        for i in range(5):
            u, v = giro(0, 0, 5, i * 72 - 90)
            s.e(u, v, 1.4, mat="argento" if g != 2 else "ottone", b=1)
        s.e(0, 0, 2.8, mat="argento", b=2)
    if g >= 2:
        with ic.cosa(0, 0, rot=-28) as s:                                    # la pinza abbraccia il bordo del disco
            m = "rosso" if g == 2 else "giallo"
            s.a(0, 0, 13, -42, 42, 8.4, m, b=2.6), s.a(0, 0, 15.4, -26, 26, 1, MAT[m][1], s=0)
            for a in (-30, 30):
                s.e(*giro(0, 0, 13, a), 1.4, mat="argento", b=1)
    if g == 0:
        with ic.cosa(13, 11) as s:
            s.r(-3.4, -4, 7, 8, "rosso", b=1.4)
            for i in range(3):
                s.r(-2.4, -2.6 + i * 2.2, 5, 1, MAT["rosso"][1], s=0)
    if g == 3:
        with ic.cosa(ombra=False) as s:
            for x, y, u, v in ((-9, 13, -15, 17), (-4, 15, -7, 20), (-13, 8, -19, 10), (2, 15.4, 2, 20)):
                s.l(x, y, u, v, 1.4, AMBRA)
        luccica(ic, -17, 14, 1, CREMA), luccica(ic, -8, 18, 1, CREMA)


def cambiate(ic, g):
    """La leva: pomello nero, pomello con la H, impugnatura a T, la palla otto."""
    with ic.cosa(0, 0) as s:
        s.piena([(-13, 17), (-10, 11), (-4, 8), (4, 8), (10, 11), (13, 17)], "gomma", b=3, t=1)
        for i in range(3):
            s.a(0, 24, 9 + i * 3, 215, 325, 1, c(ASFALTO, 2), s=0)
        if g == 2:
            s.p([(-2.6, 10), (2.6, 10), (1.8, -8), (-1.8, -8)], "argento", b=1.6), s.r(-12, -14, 24, 7, "argento", b=3, rad=3), s.r(-9, -11.6, 18, 2, "rosso", b=1, s=0)
            for x in (-7.6, 7.4):
                s.r(x - 1.4, -7, 2.8, 1.6, "nero", b=1)
            return
        s.curva([(0, 11), (0.6, 4), (-0.6, -2)], 2.8, "argento")
        s.r(-2.4, -1, 5, 3, "argento", b=1)
        s.e(0, -8, 9.4 if g < 3 else 10.4, mat=("nero", "bianco", "", "nero")[g], b=8, t=(1.6, 0, 0, 0.6)[g])
        if g == 0:
            s.e(-3.4, -11.6, 2, 1.4, c(ASFALTO, 14), s=0)
        if g == 1:
            k = c(LUCI, 2)
            s.l(-4, -12, -4, -4, 1, k, s=0), s.l(0, -12, 0, -4, 1, k, s=0), s.l(4, -12, 4, -8, 1, k, s=0), s.l(-4, -8, 4, -8, 1, k, s=0)
        if g == 3:
            s.e(0, -8, 5.4, mat=BIANCO, s=0), s.t(0.6, -7.6, "8", NERO), s.e(-5.4, -14, 1.8, 1.2, c(ASFALTO, 15), s=0)
    if g == 3:
        luccica(ic, 10, -14), luccica(ic, -13, -1, 1)


def tegamino(ic, g):
    """L'uovo fritto sul freno rovente: prima solo caldo, poi l'uovo, poi con la pancetta, poi brucia tutto."""
    if g == 3:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-13, 14), (13, 14), (0, 18), (-7, 16), (7, 16)):
                fiamma(s, x, 6, 9, h + 6)
    with ic.cosa(0, 5) as s:
        s.e(0, 5, 17, 8, "ferro", b=3), s.e(0, 2, 17, 8.6, "acciaio" if g < 2 else "arancio" if g == 2 else "rosso", b=2.4)
        s.e(0, 2, 13, 6, "ferro" if g < 2 else "arancio", b=2, t=0.4 if g < 2 else 1)
        if g == 0:
            for i in range(5):
                u, v = giro(0, 0, 1, i * 72 - 90)
                s.e(u * 8, 2 + v * 3.8, 1.2, 1, "argento", b=1)
            s.e(0, 2, 3.4, 1.8, "argento", b=1.4)
        else:
            s.piena([(-9, 2), (-7, -2), (-2, -1.4), (2, -3), (7, -1), (9, 2.4), (5, 5), (1, 4.6), (-4, 6.4)], "bianco", b=2.4), s.e(-0.6, 1, 3.8, 2.8, "giallo", b=3), s.d(-3, -1, BIANCO, 2, 1)
        if g >= 2:
            s.curva([(-13, 6), (-9, 8.4), (-4, 7.4), (1, 9.4), (6, 8)], 3, "rosso"), s.curva([(-13, 6.4), (-9, 8.8), (-4, 7.8), (1, 9.8), (6, 8.4)], 1, c(NUVOLE, 14), s=0)
    if g < 3:
        with ic.cosa(ombra=False) as s:
            for x in ((-4, 4) if g == 0 else (-8, 0, 8)):
                s.curva([(x, -4), (x + 2, -7), (x - 1, -10), (x + 1, -14)], 1.6, "nuvola")


# ==================================================================================================== PISTA

def vittorie(ic, g):
    """La coppa: cresce, prende l'alloro, la stella, i coriandoli."""
    mat = ("bronzo", "argento", "oro", "oro")[g]
    if g >= 2:
        with ic.cosa(0, -1) as s:
            alloro(s, 0, 0, 16, "verde" if g == 2 else "platino")
    with ic.cosa(0, 1, (0.86, 1, 0.92, 0.96)[g]) as s:
        s.a(-8, -7, 5, 60, 300, 2.2, mat), s.a(8, -7, 5, 240, 120, 2.2, mat)
        s.p([(-9.6, -14), (9.6, -14), (9, -5), (5.4, 1), (1.6, 3.4), (1.6, 7), (-1.6, 7), (-1.6, 3.4), (-5.4, 1), (-9, -5)], mat, b=4)
        s.e(0, -14, 9.6, 1.8, mat, b=1, t=-1.4)
        s.r(-4.4, 6.6, 8.8, 2.4, mat, b=1.2), s.r(-7, 9, 14, 5.6, "mogano", b=1.6), s.r(-4, 10.6, 8, 2.4, "ottone", b=1)
        if g == 1:
            s.t(0, -6, "10", NERO)
        if g >= 2:
            s.p(stellato(0, -6, 4.6, 2), "rosso" if g == 2 else "platino", b=1.4)
    if g == 3:
        with ic.cosa(ombra=False, filo=False) as s:
            for x, y, k in ((-15, -12, ROSSO), (14, -13, TURCHESE), (-10, -17, AMBRA), (9, -16, CORALLO), (16, -3, AMBRA), (-17, -3, TURCHESE)):
                s.d(x, y, k, 2, 1)


def quarto(ic, g):
    """Il cronometro: la fetta di tempo si restringe; poi le ali, poi le fiamme."""
    if g == 3:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-13, 17), (13, 19)):
                fiamma(s, x, 12, 11, h)
    if g >= 2:
        with ic.cosa(0, 0) as s:
            for v in (-1, 1):
                for i in range(3):
                    s.piena([(v * 9, -4 + i * 4), (v * 17, -9 + i * 4.4), (v * (20 - i * 2.4), -8 + i * 4.6), (v * 16, -3 + i * 4), (v * 9, 0 + i * 4)], "bianco", b=1.6)
    with ic.cosa(0, 2) as s:
        s.r(-1.8, -17.6, 3.6, 4, "argento", b=1), s.r(-3.4, -18.6, 6.8, 2.8, "oro" if g >= 2 else "argento", b=1.2)
        s.l(9, -11, 11.4, -13.4, 3, "argento")
        s.e(0, 0, 13.4, mat="argento" if g < 3 else "oro", b=2.6), s.e(0, 0, 10.4, mat=AVORIO)
        a = (290, 215, 150, 90)[g]
        s.metti(s.M_e(0, 0, 9) & ((np.degrees(np.arctan2(s.V, s.U)) + 90) % 360 < a), (c(MARE, 12), c(CIELO, 12), CORALLO, ROSSO)[g], s=0)
        for i in range(12):
            u, v = giro(0, 0, 9.2, i * 30)
            s.d(u - 0.5, v - 0.5, NERO)
        u, v = giro(0, 0, 8.4, a - 90)
        s.l(0, 0, u, v, 1.6, NERO, s=0), s.e(0, 0, 1.6, mat=c(LUCI, 3), s=0)
        s.a(0, 0, 11.6, 195, 250, 1, BIANCO, s=0)


def trappola(ic, g):
    """Il tabellone d'arrivo: la velocità sale, si accendono le lampadine, qualcuna scoppia."""
    with ic.cosa(0, 1) as s:
        s.r(-11, 8, 2.6, 11, "acciaio", b=1), s.r(8.4, 8, 2.6, 11, "acciaio", b=1)
        s.r(-16.4, -14, 32.8, 23, "nero" if g < 3 else "granata", b=2, rad=1.4, t=1), s.r(-13, -8, 26, 14, c(ASFALTO, 0))
        s.t(1, -1, ("120", "145", "170", "195")[g], (AMBRA, AMBRA, CORALLO, CREMA)[g], 2)
        for i in range(8):
            acceso = g >= 1 and (g >= 2 or i % 2 == 0)
            s.d(-14 + i * 4, -12, CREMA if acceso else c(ASFALTO, 9), 2, 2)
            if g >= 2:
                s.d(-14 + i * 4, 7, CREMA, 2, 1)
    if g >= 1:
        with ic.cosa(0, -17) as s:
            s.r(-9, -2.6, 18, 5, "rosso", b=1.2), scacchi(s, -8, -1.6, 16, 3, 1.6)
    if g == 3:
        with ic.cosa(ombra=False) as s:
            s.p(stellato(15, -12, 6, 2.4, 6), AMBRA), s.p(stellato(15, -12, 3, 1.4, 6), BIANCO, s=0)
            s.p(stellato(-15, 7, 5, 2, 6), AMBRA), s.p(stellato(-15, 7, 2.6, 1.2, 6), BIANCO, s=0)


def reazioni(ic, g):
    """L'albero di Natale della partenza: la prima ambra, la seconda, la terza, il verde."""
    if g == 3:
        ic.alone(0, 9, 15, 2)
    with ic.cosa(0, 0) as s:
        s.r(-1.4, 14, 2.8, 6, "acciaio", b=1), s.r(-4.6, -19, 9.2, 34, "nero", b=1.6, t=1, rad=1)
        for x in (-2.4, 2.4):
            s.e(x, -16, 1.6, mat=AVORIO)
        for i, y in enumerate((-10, -4, 2)):
            for v in (-1, 1):
                acceso = i <= g or g == 3
                s.r(v * 7 - 3.4, y - 3, 6.8, 6, "nero", b=1, t=1.6, rad=1.4)
                s.e(v * 7, y, 2.7, mat="giallo" if acceso and g < 3 else "legno", b=2)
                if acceso and g < 3:
                    s.d(v * 7 - 1.6, y - 1.6, BIANCO)
        for v in (-1, 1):
            s.r(v * 7 - 3.4, 5.4, 6.8, 6, "nero", b=1, t=1.6, rad=1.4), s.e(v * 7, 8.4, 2.7, mat=VERDE_VIVO if g == 3 else "bosco", b=2, t=0 if g == 3 else -1), s.e(v * 7 - 0.4, 8, 1.5, mat=c(VERDE, 13), s=0) if g == 3 else None
            if g == 3:
                s.d(v * 7 - 1.6, 6.8, BIANCO)
            s.e(v * 2.4, 13, 1.6, mat=c(LUCI, 1))
    if g < 3:
        y = (-10, -4, 2)[g]
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for a in (-28, 0, 28):
                    u, w = giro(v * 7, y, 5.6, a if v > 0 else 180 - a)
                    z, t = giro(v * 7, y, 9, a if v > 0 else 180 - a)
                    s.l(u, w, z, t, 1, CREMA)
    else:
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for a in (-50, -20, 10, 40):
                    u, w = giro(v * 7, 8.4, 5.6, a if v > 0 else 180 - a)
                    z, t = giro(v * 7, 8.4, 10, a if v > 0 else 180 - a)
                    s.l(u, w, z, t, 1.2, VERDE_VIVO)


def striscia(ic, g):
    """Le bandiere a scacchi: una, due incrociate, con l'alloro, con la corona."""
    if g >= 2:
        with ic.cosa(0, 1) as s:
            alloro(s, 0, 0, 15.4, "oro")
    if g == 0:
        with ic.cosa(-2, 2, rot=10) as s:
            bandiera(s, -9, 16, 20, 14, 31, 2)
        return
    with ic.cosa(2, 3, 0.86, rot=30) as s:
        bandiera(s, 0, 15, 15, 11, 29, 1.6, 1)
    with ic.cosa(-2, 3, 0.86, rot=-30) as s:
        bandiera(s, 0, 15, 15, 11, 29, 1.6, -1)
    if g >= 2:
        with ic.cosa(0, 9) as s:
            s.e(0, 0, 4.6, mat="rosso", b=2), s.t(0.4, 0.4, "7" if g == 2 else "12", BIANCO) if g == 2 else s.p(stellato(0, 0, 3.6, 1.6), AMBRA, s=0)
    if g == 3:
        with ic.cosa(0, -5) as s:
            corona(s, 0, 0, 15, 10, "oro", "rosso")


def scontrini(ic, g):
    """Lo scontrino dei tempi: uno, un ventaglio, il rotolo, e la penna che firma."""
    for i in range(min(g, 2), 0, -1):
        with ic.cosa((0, -7, 7)[i] if g > 1 else -6, 0, rot=(0, -24, 24)[i] if g > 1 else -20) as s:
            s.p([(-6, -14), (6, -14), (6, 13), (4, 11.6), (2, 13), (0, 11.6), (-2, 13), (-4, 11.6), (-6, 13)], ("carta", "rosata", "giallo")[i], b=1)
            for y in range(-11, 10, 3):
                s.r(-4, y, 8, 1, MAT[("carta", "rosata", "giallo")[i]][0], s=0)
    with ic.cosa((0, 3, 0, 0)[g], 0, rot=(4, 8, 0, 0)[g]) as s:
        s.p([(-7.4, -15), (7.4, -15), (7.4, 14), (5, 12.4), (2.6, 14), (0, 12.4), (-2.6, 14), (-5, 12.4), (-7.4, 14)], "carta", b=1.2, t=0.4)
        scacchi(s, -7, -14.4, 14, 3, 1.5)
        for i, y in enumerate((-9, -6, -3, 0)):
            s.r(-5, y, 4, 1, c(NEUTRO, 6), s=0), s.r(1, y, 4 - (i % 2), 1, c(NEUTRO, 4), s=0)
        s.r(-5, 3.6, 10, 4.4, c(LUCI, 3) if g else c(NEUTRO, 4), s=0), s.d(-3, 5, BIANCO, 1, 2), s.d(-1, 5, BIANCO, 2, 2), s.d(2, 5, BIANCO, 2, 2)
    if g == 3:
        with ic.cosa(ombra=False, filo=False) as s:
            s.curva([(-5, 11), (-3, 9.6), (-1, 11.6), (1, 9.6), (3, 11)], 1, c(MARE, 4), s=0)
        with ic.cosa(8, 6, rot=35) as s:
            s.r(-1.8, -14, 3.6, 17, "rosso", b=1.6), s.r(-1.8, -4, 3.6, 2, "oro", b=1), s.p([(-1.8, 3), (1.8, 3), (0, 8)], "oro", b=1), s.r(1.4, -13, 1.2, 7, "oro", b=1)


def testa(s, x, y, chi):
    """Un rivale in dieci pixel: capelli, viso e una cosa che lo distingue."""
    pelle, ombra, cap, cap2, segno = chi
    s.e(x, y, 3.8, 4.4, MAT[pelle][4]), s.metti(s.M_e(x, y, 3.8, 4.4) & (s.U > x + 1.8), MAT[pelle][3], s=0)
    s.metti((s.M_e(x, y, 4.4, 5) & (s.V < y - 1.8)) if segno != "calvo" else s.M_r(0, 0, 0, 0) & False, MAT[cap][cap2], s=0)
    if segno == "lunghi":
        s.r(x - 5, y - 3, 2, 8, MAT[cap][cap2], s=0), s.r(x + 3, y - 3, 2, 8, MAT[cap][cap2], s=0)
    if segno == "berretto":
        s.r(x - 5, y - 3, 10, 1.4, BIANCO, s=0), s.r(x - 3.4, y - 5.4, 7, 2.6, ROSSO, s=0)
    if segno == "visiera":
        s.r(x - 5, y - 6.4, 10, 3.4, MAT["petrolio"][4], s=0), s.r(x - 4, y - 3.4, 9, 1.2, NERO, s=0), s.d(x - 0.5, y - 5.6, AMBRA, 2, 2)
    if segno == "ciuffo":
        s.p([(x - 5, y - 1), (x - 5, y - 6), (x + 2, y - 7), (x + 5, y - 4), (x - 1, y - 3)], MAT[cap][cap2], s=0)
    if segno == "caschetto":
        s.r(x - 4.6, y - 3.4, 9.2, 2, MAT[cap][cap2], s=0), s.r(x - 5, y - 3, 1.6, 4, MAT[cap][cap2], s=0), s.r(x + 3.4, y - 3, 1.6, 4, MAT[cap][cap2], s=0)
    if segno == "marinaio":
        s.r(x - 4, y - 6, 8, 2.4, BIANCO, s=0), s.r(x - 4, y - 4, 8, 1, S13, s=0)
    if segno == "occhiali":
        s.r(x - 3.6, y - 1.4, 7.2, 2, NERO, s=0), s.d(x - 3, y - 1, c(VETRO, 11))
    else:
        s.d(x - 2, y - 1, NERO), s.d(x + 1, y - 1, NERO)
    if segno == "corno":
        s.r(x - 3.6, y - 1.6, 7.2, 1, NERO, s=0), s.d(x - 3, y, c(CROMO, 10), 2, 1), s.d(x + 1, y, c(CROMO, 10), 2, 1)
    if segno == "baffi":
        s.r(x - 2.4, y + 1, 5, 1.2, MAT[cap][cap2], s=0)
    if segno == "fascia":
        s.r(x - 4, y - 3, 8, 1.2, ROSSO, s=0)
    s.d(x - 1, y + 2, MAT[pelle][1], 2, 1) if segno != "baffi" else None
    s.p([(x - 6, y + 9), (x - 4, y + 5), (x + 4, y + 5), (x + 6, y + 9)], cap if segno == "nulla" else {"berretto": "bianco", "fascia": "jeans", "lunghi": "viola", "marinaio": "notte", "biondi": "rosso", "baffi": "cuoio", "occhiali": "nero", "ciuffo": "salvia", "visiera": "nuvola", "calvo": "granata", "corno": "bianco", "caschetto": "grigio", "seta": "carta"}[segno], b=1.6)


FACCE = [("pelle", 0, "rame", 2, "berretto"), ("pelle2", 0, "nero", 2, "fascia"), ("pelle", 0, "nero", 1, "lunghi"), ("pelle2", 0, "legno", 1, "marinaio"), ("pelle", 0, "giallo", 3, "biondi"), ("pelle", 0, "legno", 2, "baffi"), ("pelle", 0, "grigio", 4, "occhiali"),
         ("pelle", 0, "giallo", 5, "ciuffo"), ("pelle2", 0, "nero", 2, "visiera"), ("pelle", 0, "nero", 1, "calvo"), ("pelle", 0, "nuvola", 2, "corno"), ("pelle", 0, "nero", 2, "caschetto"), ("pelle", 0, "mogano", 2, "seta")]


def facce(ic, g):
    """I rivali battuti, in posa: la foto di uno, poi quattro, otto, tutti e tredici."""
    if g == 0:
        with ic.cosa(0, 0, rot=-5) as s:
            s.r(-10, -14, 20, 25, "bianco", b=1.4, t=0.6), s.r(-8, -12, 16, 17, c(MARE, 6), s=0)
        with ic.cosa(0, -3, 1.36) as s:
            testa(s, 0, 0, FACCE[0])
        with ic.cosa(0, 9) as s:
            s.via([(-1, 1), (4, 6), (13, -7)], 3.4, "rosso")
        return
    posti = (None, [(-6, -8), (7, -8), (-10, 6), (9, 6)], [(-12, -9), (0, -11), (12, -9), (-14, 2), (-5, 0), (6, 0), (15, 2), (0, 9)], [(-13, -13), (-4.4, -14), (4.4, -14), (13, -13), (-16, -3), (-8, -4.4), (0, -5), (8, -4.4), (16, -3), (-12, 6), (-4, 5), (4, 5), (12, 6)])[g]
    for (x, y), i in zip(posti, ((), (0, 8, 2, 11), (0, 1, 2, 3, 4, 7, 9, 12), range(13))[g]):
        with ic.cosa(x, y, (0, 1.24, 0.92, 0.78)[g], dentro=ic.dentro) as s:
            testa(s, 0, 0, FACCE[i])


# ==================================================================================================== RIVALI

def milo(ic, g):
    """Il frappè del drive-in: la ciliegia, la cannuccia, il vassoio, il conto da pagare."""
    with ic.cosa(0 if g < 2 else -3, -1, 0.92 if g < 2 else 0.84) as s:
        s.r(-1.4, 7, 2.8, 5, "vetro", b=1, t=1), s.e(0, 13.4, 6.4, 1.8, "vetro", b=1.4, t=1.4)
        s.p([(-7.4, -7), (7.4, -7), (4.4, 7.4), (2, 9), (-2, 9), (-4.4, 7.4)], ("rosata", "rosa", "rosata", "rosa")[g], b=3), s.l(-5, -5, -3.4, 5, 1.2, BIANCO, s=0)
        if g >= 1:
            s.l(4, -8, 7.4, -18, 2, "rosso"), s.d(5.4, -14, BIANCO, 2, 1)
        s.nuvola([(-4.6, -8.6, 3.6), (0, -11, 4), (4.6, -8.6, 3.4)], "bianco", b=3)
        s.e(-0.6, -15.4, 2.2, mat="rosso", b=2), s.curva([(-0.6, -17), (0.6, -19)], 1, VERDE_VIVO, s=0)
    if g >= 2:
        with ic.cosa(9, 5) as s:
            s.e(0, -2, 5.4, 3.4, "arancio", b=3), s.r(-5.4, -1, 10.8, 1.6, "bosco", b=1, s=0), s.r(-5, 0.4, 10, 2, "mogano", b=1, s=0), s.r(-5.4, 2, 10.8, 2.6, "arancio", b=1.2)
            for x, y in ((-2, -4), (1, -3.6), (3, -2.4)):
                s.d(x, y, CREMA)
    if g == 3:
        with ic.cosa(9, -8, rot=10) as s:
            s.r(-4, -5, 8, 10, "carta", b=1), s.r(-2.6, -3, 5, 1, c(NEUTRO, 6), s=0), s.r(-2.6, -1, 5, 1, c(NEUTRO, 6), s=0), s.t(0, 2, "$", c(LUCI, 3))


def dora(ic, g):
    """L'oliatore dal becco lungo; poi la goccia, la valvola, la chiave."""
    if g >= 2:
        with ic.cosa(9, 4, rot=14) as s:
            s.r(-1, -14, 2, 20, "argento", b=1), s.p([(-6, 11), (-5, 9.4), (-1, 6), (1, 6), (5, 9.4), (6, 11)], "argento", b=1.6), s.r(-1.6, -13, 3.2, 2, "ottone", b=1)
    if g >= 3:
        with ic.cosa(0, 0) as s:
            chiave_inglese(s, -11, -13, 5, 11, 3)
    with ic.cosa(-3 if g < 2 else -5, 1) as s:
        s.p([(-9, 12), (-9, 3), (-6, -1), (6, -1), (9, 3), (9, 12)], "rosso" if g < 3 else "oro", b=3), s.r(-9.6, 10.6, 19.2, 2.6, "rosso" if g < 3 else "oro", b=1.2)
        s.p([(-2, -1), (2.6, -1), (2, -6), (-1.4, -6)], "ottone", b=1.4), s.via([(0.4, -5), (3, -9), (11, -15)], 2, "ottone"), s.via([(11, -15), (13.4, -14)], 1.6, "ottone")
        s.a(-9, 5, 4, 60, 290, 2, "rosso" if g < 3 else "oro"), s.r(-5, 3.6, 10, 5, "carta", b=1, s=1), s.r(-3.4, 5, 7, 1, c(LUCI, 3), s=0), s.r(-3.4, 7, 5, 1, c(NEUTRO, 6), s=0)
    if g >= 1:
        with ic.cosa(ombra=False) as s:
            for x, y in ((11, -9), (12, -2))[: 1 if g < 3 else 1]:
                s.piena([(x - (0 if g < 2 else 2), y - 4), (x + 2 - (0 if g < 2 else 2), y), (x - (0 if g < 2 else 2), y + 2), (x - 2 - (0 if g < 2 else 2), y)], "giallo", b=2)


def luna(ic, g):
    """Le fasi: falce, mezza, piena, eclissi. Sotto, il mare."""
    q = 11
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 9, 48, 14, c(MARE, 2), s=0)
        for i in range(4):
            s.r(-(7 - i) + (i % 2) * 2, 10 + i * 2, 13 - i * 2, 1, c(PAGLIA, 13) if g < 3 else ROSSO, s=0)
    ic.alone(0, -5, q + 4)
    with ic.cosa(0, -5, ombra=False) as s:
        if g == 3:
            for i in range(16):
                u, v = giro(0, 0, 11, i * 22.5)
                z, t = giro(0, 0, 15.4 if i % 2 == 0 else 13.4, i * 22.5)
                s.l(u, v, z, t, 2, AMBRA, s=0)
            s.e(0, 0, 11.4, mat=CREMA, s=0), s.e(0, 0, 9.8, mat=c(CIELO, 0), s=1), s.e(-7, -7, 1.8, mat=BIANCO, s=0)
            return
        s.e(0, 0, q, mat="osso", b=5)
        for x, y, r_ in ((-4, -3, 2.4), (3, 3, 3), (4, -5, 1.6), (-3, 5, 1.8), (-7, 1, 1.4)):
            s.e(x, y, r_, mat=MAT["osso"][2], s=0), s.metti(s.M_a(x, y, r_, 0, 90, 1), MAT["osso"][5], s=0)
        if g == 0:
            s.togli(s.M_e(5, -2.4, 10))
        elif g == 1:
            s.togli(s.U > 0.6)
    if g < 2:
        for x, y in ((8, -9), (5, -1), (11, -2)):
            ic.pixel(x, y, AVORIO)


def axel(ic, g):
    """L'ancora: con la cima, con il salvagente, con le stellette del congedo."""
    if g >= 2:
        with ic.cosa(0, -3) as s:
            s.a(0, 0, 11.4, 0, 360, 5.4, "bianco", b=2.6)
            for a in (45, 135, 225, 315):
                s.metti(s.M_a(0, 0, 11.4, a - 17, a + 17, 5.4), "rosso", 2.4)
    with ic.cosa(0, -3) as s:
        m = ("argento", "ottone", "notte", "oro")[g]
        s.a(0, -11, 3, 0, 360, 2, m, t=1), s.r(-1.6, -8.4, 3.2, 20, m, b=1.4, t=1), s.r(-7, -6.4, 14, 3, m, b=1.4, t=1, rad=1)
        s.a(0, 1.4, 10.4, 12, 168, 3, m, t=1)
        for v in (-1, 1):
            s.p([(v * 12.6, 0), (v * 11.6, 7), (v * 6.8, 3.6)], m, b=1.4, t=1)
    if g in (1, 3):
        with ic.cosa(0, -3) as s:
            s.curva([(1, -12), (6, -9), (3, -3), (-4, 1), (-3, 6), (4, 8), (7, 13)], 2, "osso")
    if g == 3:
        with ic.cosa(0, 15) as s:
            for x in (-6, 0, 6):
                s.p(stellato(x, 0, 3.2, 1.4), "giallo", b=1)


def nina(ic, g):
    """Il muro del bar: le tacche di gesso si riempiono; in fondo, la coroncina."""
    with ic.cosa(0, -2) as s:
        s.r(-14, -11, 28, 22, "legno", b=1.6), s.r(-12, -9, 24, 18, c(CIPRESSO, 4), s=1)
        s.metti(s.M_r(-12, -9, 24, 18) & ((s.U * 2 + s.V * 3).astype(int) % 23 == 0), c(CIPRESSO, 6), s=0)
        def cinque(x, y, n):
            for i in range(min(n, 4)):
                s.l(x + i * 2, y, x + i * 2, y + 5, 1, BIANCO, s=0)
            if n == 5:
                s.l(x - 1.4, y + 4.4, x + 7.4, y + 0.6, 1, CORALLO, s=0)
        if g == 0:
            s.l(0, -6, 0, 5, 2, BIANCO, s=0)
        elif g == 1:
            s.l(-6, -5, -6, 5, 1.6, BIANCO, s=0), s.l(-2, -5, -2, 5, 1.6, BIANCO, s=0), s.l(2, -5, 2, 5, 1.6, BIANCO, s=0), s.l(6, -5, 6, 5, 1.6, BIANCO, s=0), s.l(-9, 4, 9, -4, 1.6, CORALLO, s=0)
        else:
            for x, y, n in ((-9.5, -7.5, 5), (1.5, -7.5, 5), (-9.5, 1.5, 5 if g == 3 else 2), (1.5, 1.5, 5 if g == 3 else 0)):
                cinque(x, y, n)
        s.r(-9, 10.4, 18, 2, "legno", b=1, t=1)
    with ic.cosa(7, 9, rot=-20) as s:
        s.r(-4, -1, 8, 2.6, "bianco", b=1.2)
    if g >= 2:
        with ic.cosa(-8, 9) as s:
            s.r(-4, -2, 8, 4, "cuoio", b=1.2), s.r(-4, 1, 8, 1.6, "nuvola", b=1)
    if g == 3:
        with ic.cosa(0, -13) as s:
            corona(s, 0, 2, 15, 8, "platino", "rosso")


def rex(ic, g):
    """Il tirannosauro: con la corona dritta, con la corona storta, con il cerotto, fossile."""
    osso = g == 3
    mat = "osso" if osso else ("bosco", "verde", "salvia")[g]
    with ic.cosa(-1, 0) as s:
        if osso:
            s.piena([(-15, -15), (14, -15), (16, 0), (13, 11), (0, 15), (-13, 11), (-16, 0)], "mogano", b=3, t=0.4)
        s.piena([(-12, 13), (-11, 2), (-9, -7), (-3, -11.4), (4, -10), (12, -6.4), (13.4, -2), (12.4, 1), (3, 1.4), (0, 3), (1, 6), (-1, 13)], mat, b=4)          # testa e collo
        s.p([(0, 5), (9.4, 4.6), (11, 6.4), (9, 8.6), (1, 9)], mat, b=2)                                                   # la mandibola
        s.p([(1, 1.6), (12.4, 1.2), (9.4, 4.4), (0.6, 4.6)], c(LUCI, 1) if not osso else NERO, s=0)
        for i in range(5):
            s.p([(2 + i * 2.2, 1), (4 + i * 2.2, 1), (3 + i * 2.2, 3.6)], BIANCO, s=0)
        for i in range(3):
            s.p([(3.4 + i * 2.4, 5.4), (5.4 + i * 2.4, 5.4), (4.4 + i * 2.4, 3)], BIANCO, s=0)
        if osso:
            s.e(0.4, -5, 2.6, mat=NERO), s.e(8.4, -4, 1.4, mat=NERO), s.e(-5.4, -2.6, 2, 2.6, NERO)
        else:
            s.e(0.4, -5.6, 2.2, mat=AMBRA), s.d(0.4, -6.4, NERO, 1, 2), s.l(-2, -8.6, 3, -7.4, 1.2, MAT[mat][1], s=0), s.d(10, -4, NERO)
            for x, y in ((-7, 0), (-8, 5), (-5, 8), (-5, -4)):
                s.d(x, y, MAT[mat][1], 2, 1)
    if g == 0:
        with ic.cosa(-3, -11, rot=-14) as s:
            corona(s, 0, 1, 11, 7)
    if g == 1:
        with ic.cosa(7, -13, rot=34) as s:
            corona(s, 0, 1, 10, 6.4)
    if g == 2:
        with ic.cosa(-7, -2, rot=30) as s:
            s.r(-5, -1.8, 10, 3.6, "carta", b=1, rad=1.6), s.r(-1.4, -1.6, 2.8, 3.2, "carta", b=1, t=-1, s=0)
        with ic.cosa(11, -13, ombra=False) as s:
            s.p([(2, -2), (8, -7), (4, 1)], AMBRA), s.e(0, 0, 3, mat="mogano", b=2, t=1)


def vega(ic, g):
    """La stella con gli occhiali scuri: li abbassa, cade, esplode."""
    if g == 3:
        with ic.cosa(0, -3, ombra=False) as s:
            s.p(stellato(0, 0, 16, 9, 12, -75), c(LUCI, 3)), s.p(stellato(0, 0, 14, 8, 12), AMBRA, s=0)
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-2, -8), (15, -19), (18, -14), (7, 2)], c(CIELO, 10)), s.p([(0, -7), (17, -17), (5, 0)], AMBRA, s=0), s.p([(2, -6), (14, -15), (5, -2)], CREMA, s=0)
    with ic.cosa(0 if g != 2 else -3, -2 if g != 2 else 1, (1, 1, 0.84, 0.84)[g], rot=(0, 0, -24, 0)[g]) as s:
        s.p(stellato(0, 0, 15, 7.4), "giallo" if g < 3 else "platino", b=4)
        y = (-3.4, 0, -3.4, -3.4)[g]
        if g == 1:
            s.d(-4, -4, NERO, 2, 2), s.d(2, -4, NERO, 2, 2), s.d(-4, -4, BIANCO), s.d(2, -4, BIANCO)
        s.p([(-7.4, y), (-0.6, y), (-1, y + 3.4), (-3, y + 4.6), (-6, y + 4)], "nero", b=1), s.p([(7.4, y), (0.6, y), (1, y + 3.4), (3, y + 4.6), (6, y + 4)], "nero", b=1), s.r(-7.6, y - 0.6, 15.2, 1.4, NERO, s=0)
        s.l(-5.6, y + 1.4, -4, y + 2.8, 1, BIANCO, s=0), s.l(2.4, y + 1.4, 4, y + 2.8, 1, BIANCO, s=0)
        s.via([(-2, 5.4), (0, 4.6 if g else 6), (2, 5.4)], 1, MAT["giallo"][0], s=0)
    if g == 0:
        luccica(ic, 11, -13, 1), luccica(ic, -13, 5, 1)


def mike(ic, g):
    """L'onda che cresce, con la tavola sopra."""
    with ic.cosa(0, -3, ombra=False, dentro=ic.dentro) as s:
        h = (4, 8, 13, 17)[g]
        s.piena([(-24, 12), (-16, 8), (-8, 8 - h * 0.7), (0, 8 - h), (8, 8 - h * 0.92), (13, 8 - h * 0.5), (11, 8 - h * 0.34), (7, 8 - h * 0.44), (4, 8), (10, 12), (24, 13), (24, 24), (-24, 24)], "acqua", b=4)
        s.via(morbida([(-8, 8 - h * 0.7), (0, 8 - h), (8, 8 - h * 0.92), (13, 8 - h * 0.5), (11, 8 - h * 0.34)]), 2.2, "bianco")
        if g:
            s.nuvola([(13, 8 - h * 0.4, 2.6), (10, 9, 2.6), (15, 10, 3), (6, 11, 2)][: 2 + g], "bianco", b=2)
        for i in range(3):
            s.via([(-18 + i * 5, 14 + i), (-10 + i * 6, 13 + i)], 1, c(MARE, 12), s=0)
    with ic.cosa((-6, -7, -8, -7)[g], (0, -1, -4, -6)[g], (0.9, 0.9, 0.9, 1)[g], rot=(58, 48, 38, 30)[g]) as s:
        s.piena([(0, -12), (3.6, -6), (3.8, 4), (2, 11), (-2, 11), (-3.8, 4), (-3.6, -6)], ("giallo", "rosso", "turchese", "oro")[g], b=2), s.l(0, -11, 0, 10.4, 1, NERO if g != 1 else BIANCO, s=0)
        if g > 1:
            s.r(-3.8, -4, 7.6, 2, "rosso", b=1, s=0), s.r(-3.8, -1, 7.6, 1, BIANCO, s=0)


def butch(ic, g):
    """La pompa di benzina: il pieno, i vetri, l'olio, e il cartello di fine turno."""
    with ic.cosa(-3 if g else 0, -2, 0.94) as s:
        s.r(-6.6, -7, 13.2, 21, "rosso" if g < 3 else "petrolio", b=2.4, rad=1), s.r(-7.6, 13, 15.2, 3, "ferro", b=1), s.e(0, -12.6, 5.2, mat="carta", b=3), s.r(-2, -8.4, 4, 2, "argento", b=1)
        s.r(-4.6, -4.6, 9.2, 7, "bianco", b=1), s.t(0.4, -1, ("1", "5", "12", "25")[g], NERO), s.d(-1.6, -14, ROSSO, 3, 3)
        s.via([(6.6, -2), (10.4, 0), (10.4, 9), (7.4, 9)], 1.8, "nero"), s.r(6, -4, 2.4, 4, "argento", b=1)
    if g == 1:
        with ic.cosa(11, 5, rot=22) as s:
            s.r(-0.8, -10, 1.8, 14, "legno", b=1), s.r(-4.6, -13, 9.4, 3.4, "giallo", b=1.4), s.r(-4.6, -14.4, 9.4, 1.6, "nero", b=1)
    if g >= 2:
        with ic.cosa(12, 8 if g == 2 else 9) as s:
            s.r(-4, -5, 8, 10, "ottone", b=2), s.r(-4, -2, 8, 4, ROSSO, s=0), s.p([(-2, -5), (2, -5), (4.4, -9), (2.6, -9.4)], "argento", b=1)
    if g == 3:
        with ic.cosa(7, -10, rot=8) as s:
            s.via([(-5, -4), (0, -8), (5, -4)], 1, "argento"), s.r(-8.4, -4, 16.8, 8, "bianco", b=1.2, rad=1), s.r(-7.4, -3, 14.8, 6, "rosso", b=1), s.t(0.4, 0.4, "KO", BIANCO)


def biff(ic, g):
    """Il secchiello di popcorn, il biglietto strappato, la bobina, lo schermo dei titoli di coda."""
    if g == 3:
        with ic.cosa(0, -9) as s:
            s.r(-15, -9, 30, 17, "nero", b=1.4), s.r(-13, -7, 26, 13, c(NEUTRO, 12), s=0), s.t(0.4, -1, "FIN", NERO, 1)
    if g >= 2:
        with ic.cosa(10, 5 if g == 2 else 8) as s:
            s.e(0, 0, 7.4, mat="argento", b=2)
            for i in range(5):
                x, y = giro(0, 0, 4.4, i * 72 - 90)
                s.e(x, y, 1.6, mat=NERO, s=0)
            s.d(-0.5, -0.5, NERO)
    if g >= 1:
        with ic.cosa(-10 if g < 3 else -12, -9 if g < 3 else 3, rot=-18) as s:
            s.r(-7, -3.6, 14, 7.4, "giallo", b=1), s.r(-5, -2, 10, 1, c(TERRA, 6), s=0), s.r(-5, 1.2, 7, 1, c(TERRA, 6), s=0), s.d(6, -1, NERO, 1, 2)
    with ic.cosa(-1 if g < 2 else -3, 2 if g < 3 else 5, 1 if g < 3 else 0.84) as s:
        s.nuvola([(-5, -6, 3.2), (0, -8.4, 3.8), (5, -6, 3.2), (-2, -4, 3), (3, -4, 3)], "carta", b=2.4)
        for x, y in ((-5, -7), (0, -9), (3, -5), (5, -8), (-2, -5)):
            s.d(x, y, AMBRA)
        cor = [(-8, -4), (8, -4), (6, 13), (-6, 13)]
        s.p(cor, "bianco", b=2)
        s.metti(s.M_p(cor) & (np.floor((s.U / (1.3 - s.V * 0.018) + 20) / 3.2).astype(int) % 2 == 0), "rosso", 2, s=0)


def frank(ic, g):
    """L'aeroplanino di carta, il bimotore, il reattore, il cono del muro del suono."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        for x, y, q in ((-12, 8, 3), (-8, 9, 3.6), (-3, 9, 2.6), (12, -13, 2.6), (8, -12, 2)):
            s.e(x, y, q, q * 0.6, "nuvola", b=2)
    if g == 0:
        with ic.cosa(0, -3) as s:
            s.p([(15, -11), (-15, -2), (-4, 2)], "bianco", b=1.4), s.p([(15, -11), (-4, 2), (-3, 10)], "nuvola", b=1, t=-1), s.p([(15, -11), (-1, 4), (8, 9)], "bianco", b=1.4, t=0.6)
        return
    if g == 3:
        with ic.cosa(4, -4, ombra=False, rot=-24, dentro=ic.dentro) as s:
            s.e(-2, 0, 5, 14, c(NEUTRO, 13)), s.e(0, 0, 4, 11, c(MARE, 12), s=0)
    with ic.cosa(0, -3, 0.96, rot=-24) as s:
        if g == 1:
            s.p([(-4, -2), (-1, -15), (4, -15), (5, -2)], "acciaio", b=1.4), s.p([(-4, 2), (-1, 15), (4, 15), (5, 2)], "acciaio", b=1.4), s.p([(-14, -1), (-15, -6), (-12, -6), (-9, -1)], "acciaio", b=1), s.p([(-14, 1), (-15, 6), (-12, 6), (-9, 1)], "acciaio", b=1)
            s.piena([(-16, 0), (-8, -3), (8, -3.4), (14, 0), (8, 3.4), (-8, 3)], "argento", b=3)
            for v in (-1, 1):
                s.r(2, v * 8 - 2, 7, 4, "argento", b=1.4, rad=1), s.l(9.6, v * 8 - 4.4, 9.6, v * 8 + 4.4, 1, c(NEUTRO, 13), s=0)
        else:
            m = "argento" if g == 2 else "rosso"
            s.p([(-9, 0), (-13, -13), (-8, -13), (6, 0)], "acciaio" if g == 2 else "bianco", b=1.4), s.p([(-9, 0), (-13, 13), (-8, 13), (6, 0)], "acciaio" if g == 2 else "bianco", b=1.4), s.piena([(-15, 0), (-12, -2.6), (4, -2.8), (17, 0), (4, 2.8), (-12, 2.6)], m, b=2.4), s.p([(-15, -0.8), (-17, -5), (-12, -4), (-8, -0.8)], m, b=1)
            fiamma_ = [(-15, -1.6), (-22, 0), (-15, 1.6)]
            s.p(fiamma_, AMBRA)
        s.piena([(5, -1.6), (9, -1.4), (11, 0), (9, 1), (5, 1)], "vetro", b=1)


def andy(ic, g):
    """Il quaderno d'esame: diciotto, ventiquattro, trenta, e il tocco della laurea."""
    with ic.cosa(0 if g < 3 else -1, -3 if g < 3 else 1, rot=(-6, 4, -3, 0)[g]) as s:
        s.r(-10, -13, 20, 26, "carta" if g < 3 else "blu", b=1.4)
        if g < 3:
            for y in range(-10, 12, 3):
                s.r(-8, y, 16, 1, c(MARE, 11), s=0)
            s.r(-6.6, -13, 1, 26, c(LUCI, 5), s=0), s.t(1.4, 0.6, ("18", "24", "30")[g], c(LUCI, 3), 2)
        if g == 2:
            s.t(7.4, -8, "L", c(LUCI, 3))
        if g == 3:
            s.r(-8, 2, 16, 8, "carta", b=1), s.t(0.4, 6, "389", NERO)
    if g == 1:
        with ic.cosa(11, 4, rot=28) as s:
            s.r(-1.6, -11, 3.2, 15, "giallo", b=1), s.p([(-1.6, 4), (1.6, 4), (0, 8)], "carta", b=1), s.d(-0.5, 6, NERO), s.r(-1.6, -13, 3.2, 2.4, "rosata", b=1)
    if g == 2:
        luccica(ic, 13, -13, 2), luccica(ic, -14, 5, 1)
    if g == 3:
        with ic.cosa(0, -8) as s:
            s.p([(-7, 1), (7, 1), (6, 7), (-6, 7)], "nero", b=1.4), s.p([(0, -7), (16, -1), (0, 5), (-16, -1)], "nero", b=1.6, t=1), s.via([(0, -1), (11, 1), (12, 8)], 1, "oro"), s.r(10.6, 7, 3, 4, "oro", b=1)


def william(ic, g):
    """L'oblò della lavatrice: il prelavaggio, la schiuma, il colore che gira, la centrifuga."""
    with ic.cosa(0, -3) as s:
        s.r(-13, -14, 26, 28, "bianco" if g < 3 else "platino", b=1.6, rad=2), s.r(-11, -12, 11, 3, "nero", b=1), s.e(6, -10.4, 1.8, mat="rosso"), s.e(10, -10.4, 1.4, mat="verde")
        s.e(0, 2, 10, mat="argento", b=2), s.e(0, 2, 7.8, mat=c(CIPRESSO, 3), s=0)
        q = s.M_e(0, 2, 7.8)
        if g == 0:
            s.metti(q & (s.V > 3 + np.sin(s.U * 0.9) * 0.8), "acqua", 2, s=0)
        elif g == 1:
            s.metti(q & (s.V > 0), "acqua", 2, s=0)
            for x, y, w in ((-4, 0, 2.2), (0, -1, 2.6), (4, 0, 2.2), (-2, 2, 1.6), (3, 3, 1.4)):
                s.e(x, y, w, mat="bianco", b=1.6, s=0)
        else:
            a = np.degrees(np.arctan2(s.V - 2, s.U)) + np.hypot(s.U, s.V - 2) * (14 if g == 2 else 24)
            for i, m in enumerate((c(LUCI, 3), c(PAGLIA, 12), c(MARE, 9)) if g == 2 else (c(NEUTRO, 13), c(MARE, 10), c(CIELO, 7))):
                s.metti(q & (np.floor((a % 360) / 60).astype(int) % 3 == i), m, s=0)
        s.l(-4.6, -1.4, -2, -3.8, 1.2, BIANCO, s=0)
    if g == 3:
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.a(v * 13, -4, 5, -50 if v > 0 else 130, 50 if v > 0 else 230, 1.4, BIANCO)
    if g >= 1:
        with ic.cosa(ombra=False) as s:
            for x, y, w in ((11, -14, 2.4), (14, -8, 1.6), (-13, 7, 2))[: g]:
                s.e(x, y, w, mat="vetro", b=1, t=1.4), s.d(x - 1, y - 1, BIANCO)


# ==================================================================================================== OFFICINA

def scatola(s, x, y, w=18, h=12, marchio=None):
    """Una scatola di cartone aperta, vista di fronte."""
    s.r(x - w / 2, y - h, w, h, "legno", b=1.4, t=1.4), s.p([(x - w / 2, y - h), (x - w / 2 - 3.4, y - h - 4), (x - 1.4, y - h - 4), (x, y - h)], "legno", b=1.2, t=1.9), s.p([(x + w / 2, y - h), (x + w / 2 + 3.4, y - h - 4), (x + 1.4, y - h - 4), (x, y - h)], "legno", b=1.2, t=0.8)
    s.r(x - 1.4, y - h, 2.8, h, "sabbia", b=0, s=0)
    if marchio:
        s.r(x - w / 2 + 2, y - 5.4, 5, 3.4, marchio, b=1, s=0)


def pistone(s, x, y, k=1.0, biella=True, gradi=0, mat="argento"):
    """Un pistone con le fasce, lo spinotto e la biella."""
    if biella:
        a = math.radians(90 + gradi)
        u, v = x + 16 * k * math.cos(a), y + 16 * k * math.sin(a)
        s.l(x, y, u, v, 3.4 * k, "acciaio"), s.e(u, v, 4 * k, mat="acciaio", b=2), s.e(u, v, 2 * k, mat=NERO, s=0)
    s.r(x - 7.4 * k, y - 8 * k, 14.8 * k, 12 * k, mat, b=3 * k, rad=1)
    for i in range(3):
        s.r(x - 7.4 * k, y - (6 - i * 2) * k, 14.8 * k, 1, MAT[mat][1], s=0)
    s.e(x, y + 1 * k, 2 * k, mat="ferro", b=1)


def pezzi(ic, g):
    """La scatola del banco ricambi: ne esce un pistone; poi le scatole si impilano e i pezzi luccicano."""
    if g >= 2:
        with ic.cosa(-7.4, 3, 0.62) as s:
            scatola(s, 0, 0, 18, 13, "blu")
        with ic.cosa(8.4, 3, 0.62) as s:
            scatola(s, 0, 0, 18, 13, "verde")
    if g >= 3:
        with ic.cosa(1, -8, 0.7) as s:
            s.p(stellato(0, 0, 9, 7, 8, 0), "argento", b=2), s.e(0, 0, 3.4, mat="nero")
    with ic.cosa(0, 15 if g else 13) as s:
        if g < 2:
            pistone(s, -4, -17, 0.8, False) if g else (s.p([giro(0, -19, 6, 30 + i * 60) for i in range(6)], "ottone", b=2), s.e(0, -19, 2.6, mat=NERO))
            if g:
                s.r(5, -24, 2.4, 14, "ottone", b=1), s.e(6.2, -24, 3.6, 1.6, "ottone", b=1)
        else:
            pistone(s, -4, -15.6, 0.7, False, mat="oro" if g == 3 else "argento"), s.r(4, -20.4, 2.4, 12, "ottone", b=1), s.e(5.2, -20.4, 3, 1.4, "ottone", b=1)
        scatola(s, 0, 0, 21 if g else 18, 11 if g else 13, ("rosso", "rosso", "rosso", "viola")[g])


def montaggi(ic, g):
    """La chiave; la chiave col cacciavite; il dado; il set d'oro con l'ingranaggio."""
    m = "oro" if g == 3 else "argento"
    if g == 3:
        with ic.cosa(0, 0) as s:
            s.metti(s.M_e(0, 0, 13.4) | ((np.hypot(s.U, s.V) < 16.4) & (np.floor((np.arctan2(s.V, s.U) / (2 * math.pi) + 0.5) * 20 + 0.5).astype(int) % 2 == 0)), "acciaio", 2), s.e(0, 0, 9, mat="ferro", b=2)
    if g >= 1:
        with ic.cosa(0, 0, rot=45) as s:
            s.r(-1.2, -2, 2.4, 17, "argento", b=1), s.r(-1.8, 13, 3.6, 3.4, "argento", b=1), s.r(-3, -16, 6, 15, "rosso" if g < 3 else "viola", b=2, rad=2), s.l(-1, -14, -1, -4, 1, "rosso" if g < 3 else "viola", s=0, t=2)
    with ic.cosa() as s:
        chiave_inglese(s, -11, -11, 11, 11, 4, m)
        if g == 0:
            s.l(-7, -8.4, 7, 5.6, 1, MAT[m][6], s=0)
    if g >= 2:
        with ic.cosa(0, 0 if g == 3 else -1) as s:
            s.p([giro(0, 0, 6.4, 30 + i * 60) for i in range(6)], "ottone" if g == 2 else "platino", b=2), s.e(0, 0, 3, mat=NERO)


def motore(ic, g):
    """Il V8 da davanti: nudo, con il quadricorpo, con tre carburatori e i coperchi cromati, con il compressore."""
    y = 4 if g else 1
    with ic.cosa(0, y) as s:
        if g >= 3:
            s.r(-6, -19, 12, 9, "argento", b=2)
            for i in range(4):
                s.r(-4.6 + i * 2.6, -17.6, 1, 6, MAT["argento"][1], s=0)
            s.p([(-8, -26), (8, -26), (6.4, -19), (-6.4, -19)], "rosso", b=2), s.p([(-6, -25), (6, -25), (5, -21.6), (-5, -21.6)], NERO, s=0)
        elif g == 2:
            for x in (-8, 0, 8):
                s.r(x - 3, -13.6, 6, 5, "ottone", b=1.2), s.e(x, -14.6, 3.8, 1.8, "argento", b=1.2)
        elif g == 1:
            s.r(-4, -14, 8, 5, "ottone", b=1.4), s.r(-8.4, -18, 16.8, 4.4, "argento", b=1.6, rad=2)
        s.p([(-7, -9.4), (7, -9.4), (5, -3), (-5, -3)], "acciaio" if g < 2 else "argento", b=1.6)
        for v in (-1, 1):                         # le due bancate
            s.p([(v * 4, -2), (v * 12, -11), (v * 17, -6), (v * 9, 5)], "rosso" if g != 2 else "blu", b=2.4, t=0 if v < 0 else -0.5)
            s.p([(v * 10.6, -11.4), (v * 13.6, -14), (v * 19, -8.4), (v * 16.4, -5.4)], "argento" if g >= 2 else "nero", b=1.6, t=0 if g >= 2 else 1)
            s.curva([(v * 14, -1), (v * 16.4, 3), (v * 15, 9)], 3, "argento" if g >= 2 else "legno")
        s.p([(-8, -2), (0, -5), (8, -2), (9, 6), (6, 10), (-6, 10), (-9, 6)], "rosso" if g != 2 else "blu", b=2.4)
        s.e(0, 4.4, 5.6, mat="acciaio" if g < 3 else "oro", b=2), s.e(0, 4.4, 2, mat="nero"), s.e(0, -4.6, 3, mat="acciaio", b=1.6)
        if g == 3:
            s.l(-4.6, 1, -4.6, -16, 2, "nero", s=1), s.l(4.6, 1, 4.6, -16, 2, "nero", s=1)
        s.p([(-7, 10), (7, 10), (5.4, 13.6), (-5.4, 13.6)], "nero", b=1.6, t=1)


def ponte(ic, g):
    """L'auto sul ponte sollevatore: sale a ogni grado, e sotto arrivano la luce, gli attrezzi, il bidone."""
    alza = (3, 7, 10, 12)[g]
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 14, 48, 10, c(ASFALTO, 6), s=0), s.r(-24, 14, 48, 1, c(ASFALTO, 9), s=0)
    if g >= 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-3, 14 - alza), (3, 14 - alza), (9, 15), (-9, 15)], c(PAGLIA, 8), s=0)
    with ic.cosa(0, 14) as s:
        s.r(-2, -alza, 4, alza + 1, "argento", b=1.4), s.r(-5, 0, 10, 2.4, "acciaio", b=1), s.r(-13, -alza - 1.4, 26, 2.4, "giallo", b=1), s.r(-14.4, -alza - 2.4, 4, 2, "nero", b=1), s.r(10.4, -alza - 2.4, 4, 2, "nero", b=1)
    with ic.cosa(0, 14 - alza - 1.6, 0.78) as s:
        (lambda: valiant(s, "turchese"), lambda: mustang(s, "arancio"), lambda: corvette(s, "blu"), lambda: ford32(s, "rosso", True, True, True))[g]()
    if g >= 1:
        with ic.cosa(-12, 14) as s:
            s.r(-3, -6, 6, 7, "rosso", b=1.4), s.r(-2, -4, 4, 1, MAT["rosso"][6], s=0), s.r(-2, -2, 4, 1, MAT["rosso"][6], s=0)
    if g >= 3:
        with ic.cosa(12, 14) as s:
            s.r(-3.4, -8, 7, 9, "blu", b=2), s.r(-3.4, -6, 7, 1, MAT["blu"][1], s=0), s.r(-3.4, -2, 7, 1, MAT["blu"][1], s=0)


def cavalli(ic, g):
    """Una testa di cavallo: puledro, purosangue con le briglie, criniera al vento, criniera di fuoco."""
    m = ("sabbia", "cuoio", "bianco", "nero")[g]
    cr = ("cuoio", "nero", "giallo", "rosso")[g]
    k = (0.88, 1, 1, 1)[g]
    with ic.cosa(-1, 1, k) as s:
        if g == 3:
            for a in ((-8, -10, 9, 13), (-11, -3, 10, 13), (-12, 5, 9, 12), (-10, 12, 8, 11)):
                fiamma(s, a[0] - 1, a[1] + 3, a[2], a[3])
        s.piena([(-10, 16), (-9, 4), (-6, -5), (0, -11), (4, -12), (8, -7), (14, 1), (15, 5), (12, 8), (8, 7), (4, 3), (1, 4), (3, 10), (5, 16)], m, b=5)
        s.p([(-1, -10), (0.4, -17), (4.4, -11)], m, b=1.6), s.p([(3, -10.6), (5.6, -15.6), (7, -9)], m, b=1.6)
        if g < 3:
            s.piena([(0, -13), (-5, -11), (-10, -5), (-13, 3), (-14, 12), (-10, 15), (-9, 6), (-6, 0), (-3, -6), (2, -9)] if g < 2 else [(1, -13), (-5, -14), (-10, -10), (-16, -9), (-12, -4), (-17, 0), (-12, 3), (-16, 9), (-10, 12), (-9, 6), (-6, 0), (-3, -6), (2, -9)], cr, b=2.4)
            s.curva([(1.4, -13), (4, -9.4), (6.4, -7.4)], 2, cr)
        s.d(5, -5, NERO, 2, 2), s.d(5, -5, BIANCO), s.d(12, 3, NERO, 1, 2), s.l(9, 6.4, 13, 5.4, 1, MAT[m][0], s=0)
        if g >= 1:
            b = "rosso" if g < 3 else "oro"
            s.via([(8.6, -5.4), (6, 5)], 1.6, b), s.via([(1.4, -8), (4.4, 2.6)], 1.6, b), s.via([(3.4, -0.4), (11, 0)], 1.4, b), s.e(5.4, 3.8, 1.6, mat="ottone", b=1)
        if g >= 2:
            s.d(8, -9, AMBRA, 2, 2) if g == 3 else None


def banco(ic, g):
    """Il grafico del banco prova: la curva sale; poi la seconda, il pieno sotto, la cornice d'oro."""
    if g == 3:
        with ic.cosa(0, -1) as s:
            s.r(-17, -15, 34, 30, "oro", b=2)
    with ic.cosa(0, -1) as s:
        s.r(-15, -13, 30, 26, "carta", b=1, t=0.4)
        for i in range(-10, 14, 4):
            s.r(i, -11, 1, 20, c(MARE, 13), s=0)
        for i in range(-9, 9, 4):
            s.r(-12, i, 26, 1, c(MARE, 13), s=0)
        s.r(-12, -11, 1, 21, NERO, s=0), s.r(-12, 9, 26, 1, NERO, s=0)
        alta = (1, -3, -7, -9)[g]
        p = morbida([(-11, 7), (-5, 4 + alta * 0.2), (2, alta + 2.4), (8, alta), (12, alta + 2.4)])
        if g >= 2:
            s.p(p + [(12, 9), (-11, 9)], c(NUVOLE, 13), s=0)
        if g >= 1:
            s.curva([(-11, 4), (-5, 0), (2, -0.6), (8, 1), (12, 4)], 1.6, S13, s=0)
        s.via(p, 2, ROSSO, s=0)
        if g >= 1:
            s.r(6, alta - 2, 4, 4, AMBRA, s=1)
    if g >= 2:
        with ic.cosa(-11, 13, rot=-24) as s:
            s.r(-2, -1.4, 13, 3, "giallo", b=1), s.p([(11, -1.4), (11, 1.6), (15, 0)], "pelle", b=1), s.r(-4, -1.4, 2.4, 3, "rosso", b=1)


def tarature(ic, g):
    """Il carburatore e il cacciavite: un corpo, due corpi, quattro corpi, i cornetti aperti."""
    with ic.cosa(-3, 2) as s:
        w = (7, 10, 12, 12)[g]
        if g == 3:
            for x in (-9, -3, 3, 9):
                s.p([(x - 3.4, -18), (x + 3.4, -18), (x + 1.8, -13), (x + 1.8, -6), (x - 1.8, -6), (x - 1.8, -13)], "argento", b=1.6), s.e(x, -18, 3.4, 1.2, MAT["argento"][1], s=0)
        else:
            for x in ((0,), (-5, 5), (-7.4, 0, 7.4))[g]:
                s.r(x - 3.4, -14, 6.8, 7, "ottone", b=1.8), s.e(x, -14, 4, 1.8, "ottone", b=1), s.e(x, -14, 2.6, 1, NERO, s=0)
        s.r(-w, -7.4, 2 * w, 9.4, "ottone", b=2.4, rad=1), s.r(-w + 1.6, -5, 5, 4.4, "ottone", b=1, t=-1), s.e(w - 3.6, -3, 2, mat="argento", b=1)
        s.r(-w + 2, 2, 2 * w - 4, 4, "acciaio", b=1.4), s.r(-w - 1.6, 6, 2 * w + 3.2, 3.4, "acciaio", b=1.4), s.d(-w, 7, NERO, 2, 2), s.d(w - 2, 7, NERO, 2, 2)
        if g >= 1:
            s.curva([(-w - 1, -2), (-w - 4, 1), (-w - 3, 6)], 1.4, "rosso")
    with ic.cosa(9, 5, rot=(-52, -44, -38, -30)[g]) as s:
        s.r(-1, -11, 2, 11, "argento", b=1), s.r(-2.6, 0, 5.4, 12, ("rosso", "blu", "giallo", "viola")[g], b=2, rad=2)
    with ic.cosa(ombra=False) as s:
        s.a(1, -2 if g else -3, 5, 250, 20, 1.2, AVORIO) if g < 3 else None


def candele(ic, g):
    """Le candele: una nuova, una che scocca, tre, il ventaglio con il fulmine."""
    if g == 3:
        with ic.cosa(ombra=False) as s:
            s.p([(3, -20), (-9, 2), (-1, 2), (-6, 20), (11, -5), (2, -5), (9, -20)], "platino", b=2)
        for x, a in ((-10, -24), (10, 24)):
            with ic.cosa(x, 2, 0.9, rot=a) as s:
                candela(s, 0, 0, 1)
        return
    if g == 2:
        for x, a in ((-10, -14), (10, 14)):
            with ic.cosa(x, 0, 0.84, rot=a) as s:
                candela(s, 0, 0, 0)
    with ic.cosa(0, 1 if g else 1, (1.12, 1.12, 1)[g], rot=(16, 0, 0)[g]) as s:
        candela(s, 0, 0, (0, 1, 2)[g])
    if g == 0:
        luccica(ic, 9, -11, 2), luccica(ic, -9, 6, 1)


def giri(ic, g):
    """Il pistone: da solo, con la biella, due sull'albero, due con il fuoco sopra."""
    if g == 0:
        with ic.cosa(0, 2, 1.2) as s:
            pistone(s, 0, 0, 1, False)
        return
    if g == 1:
        with ic.cosa(0, -5, 1) as s:
            pistone(s, 0, 0, 1, True, -14)
        with ic.cosa(ombra=False) as s:
            freccia(s, [(12, 4), (13, -4), (12, -11)], 1.6, "giallo", 3), freccia(s, [(-12, -11), (-13, -4), (-12, 3)], 1.6, "giallo", 3)
        return
    if g == 3:
        with ic.cosa(ombra=False) as s:
            fiamma(s, -8, -8, 13, 13), fiamma(s, 8, -3, 13, 16)
    with ic.cosa(0, 0) as s:
        s.r(-17, 11, 34, 4, "acciaio", b=1.6), s.p([(-13, 7), (-4, 7), (-3, 18), (-13, 18)], "acciaio", b=2), s.p([(13, 7), (4, 7), (3, 18), (13, 18)], "acciaio", b=2)
        pistone(s, -8, -5 if g == 3 else -7, 0.86, True, 0, "argento"), pistone(s, 8, -1, 0.86, True, 0, "argento" if g < 3 else "oro")


# ==================================================================================================== STILE

def barattolo(s, x, y, col, w=11, h=11, cola=True):
    s.r(x - w / 2, y - h, w, h, "argento", b=2), s.r(x - w / 2, y - h * 0.72, w, h * 0.48, col, b=2, s=0), s.e(x, y - h, w / 2, 1.8, "argento", b=1), s.e(x, y - h, w / 2 - 1.2, 1.1, MAT[col][4], s=0)
    if cola:
        s.r(x - w / 2 + 1, y - h, 2, 4, MAT[col][4], s=0), s.r(x + 1, y - h, 1.6, 6, MAT[col][3], s=0)


def tinte(ic, g):
    """I barattoli: due, il ventaglio dei campioni, la pila, l'arcobaleno."""
    if g == 3:
        with ic.cosa(0, 5, ombra=False) as s:
            for i, k in enumerate((ROSSO, c(TERRA, 11), AMBRA, VERDE_VIVO, TURCHESE, c(CIELO, 4))):
                s.a(0, 0, 18 - i * 1.9, 180, 360, 2, k, s=0)
    if g >= 1:
        with ic.cosa(0, -1 if g == 1 else -3) as s:
            if g < 3:
                for i, k in enumerate(("rosso", "arancio", "giallo", "verde", "turchese", "viola")):
                    a = math.radians(-64 + i * 25.6)
                    x, y = math.sin(a), -math.cos(a)
                    s.p([(x * 2 - y * 2, y * 2 + x * 2 + 6), (x * 15 - y * 3, y * 15 + x * 3 + 6), (x * 15 + y * 3, y * 15 - x * 3 + 6), (x * 2 + y * 2, y * 2 - x * 2 + 6)], k, b=1)
    b = ([(-6.4, 13, "rosso"), (6.4, 13, "blu")], [(0, 15, "rosa")], [(-7, 16, "rosso"), (7, 16, "turchese"), (0, 9, "giallo")], [(-11, 16, "rosso"), (0, 16, "giallo"), (11, 16, "blu"), (-5.6, 7, "verde"), (5.6, 7, "viola")])[g]
    for x, y, k in b:
        with ic.cosa(x, y, (1.12, 1, 0.94, 0.86)[g]) as s:
            barattolo(s, 0, 0, k)
    if g == 0:
        with ic.cosa(1, -8, rot=62) as s:
            s.r(-1.6, -12, 3.2, 12, "legno", b=1, t=1), s.r(-3, 0, 6, 3, "argento", b=1), s.r(-3, 3, 6, 6, "rosso", b=1.4)


def verniciature(ic, g):
    """La pistola a spruzzo: la nuvola cresce e cambia colore."""
    col = ("rosso", "arancio", "turchese", "giallo")[g]
    m = MAT[col]
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        n = (3, 5, 7, 8)[g]
        s.nuvola([(-8 - i * 1.7, -5 + math.sin(i * 2.4) * (1 + i * 0.9), 1.4 + i * 0.75) for i in range(n)], m[3], s=0), s.nuvola([(-8 - i * 1.7, -6 + math.sin(i * 2.4) * (1 + i * 0.9), 0.8 + i * 0.5) for i in range(n)], m[5], s=0)
        if g == 3:
            for x, y, q, k in ((-17, -13, 4.4, "turchese"), (-11, -13, 2.6, "turchese"), (-17, 6, 4.4, "rosso"), (-12, 5, 3, "rosso"), (-17, 14, 4, "blu"), (-11, 11, 2.6, "blu")):
                s.e(x, y, q, mat=MAT[k][3], s=0), s.e(x - 0.6, y - 0.8, q * 0.55, mat=MAT[k][5], s=0)
        for i in range(4 + g * 3):
            s.d(-8 - (i * 7) % 11, -14 + (i * 5) % 20, m[4], 1, 1)
    with ic.cosa(5, 0) as s:
        s.r(-3.4, -17, 9, 8, col if g else "rosso", b=2.4, rad=1.4), s.r(-1, -9.4, 4.4, 2, "argento", b=1)
        s.r(-7, -8, 17, 6, "argento", b=2, rad=1.4), s.r(-10, -7, 4, 4, "ottone", b=1.2), s.r(-11.4, -6, 2, 2, "ottone", b=1)
        s.p([(4, -3), (10, -3), (13, 11), (7.6, 11)], "argento", b=2), s.curva([(1, -2), (-0.6, 2), (3, 5)], 1.6, "acciaio"), s.r(8.4, 11, 4, 3, "ottone", b=1)
        s.curva([(10.6, 14), (10, 18), (4, 18), (-4, 19)], 2, "nero", t=1)
        if g >= 2:
            s.r(-5, -6, 8, 1.4, m[4], s=0)


def dado(s, x, y, q, mat, punti):
    s.r(x - q / 2, y - q / 2, q, q, mat, b=1.8, rad=1.6)
    k = NERO if mat in ("bianco", "giallo", "rosata") else BIANCO
    for u, v in {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[punti]:
        s.e(x + u * q * 0.27, y + v * q * 0.27, 1.1, mat=k, s=0)


def dadi(ic, g):
    """I dadi di peluche allo specchietto; poi la collana di fiori, poi la ballerina hawaiana."""
    with ic.cosa(0, -1) as s:
        s.r(-1.2, -19, 2.4, 4, "argento", b=1), s.r(-13, -16.6, 26, 7.4, "argento", b=2, rad=3), s.r(-11.4, -15, 22.8, 4.4, "vetro", b=1.6, rad=1.6, t=1), s.l(-8, -14, -4, -12, 1, BIANCO, s=0)
    if g >= 2:
        with ic.cosa(0, -8) as s:
            for i in range(11):
                u, v = giro(0, 0, 14, 8 + i * 16.4)
                s.e(u, v * 1.24, 2.4, mat=("rosa", "giallo", "bianco")[i % 3], b=1.4)
    m = ("bianco", "rosa", "rosso", "turchese")[g]
    with ic.cosa(0, 0) as s:
        if g == 0:
            s.via([(0, -9), (0, 0)], 1, AVORIO), dado(s, 0, 6, 12.4, m, 5)
        else:
            s.via([(-1, -9), (-6, 0)], 1, AVORIO), s.via([(1, -9), (6, -2)], 1, AVORIO), dado(s, 6, 2, 10.4, m, 3), dado(s, -5, 7, 11, m, 5)
    if g == 3:
        with ic.cosa(12, 12, 0.94) as s:
            s.e(0, -11, 2.8, mat="pelle2"), s.e(0, -12.6, 3, 1.8, "nero"), s.d(1, -14, ROSSO, 2, 2), s.p([(-2.4, -8), (2.4, -8), (1.8, -3), (-1.8, -3)], "pelle2", b=1.6), s.r(-2.4, -7, 4.8, 1.8, "rosso", b=1, s=0), s.p([(-2, -3), (2, -3), (4.6, 4), (-4.6, 4)], "verde", b=1.6), s.via([(2, -7), (5.4, -9)], 1.2, "pelle2"), s.via([(-2, -7), (-5, -4)], 1.2, "pelle2"), s.e(0, 4.8, 4.4, 1.6, "legno", b=1)


def cerchi(ic, g):
    """La ruota: ferro stampato, coppa e fascia bianca, raggi, cinque razze che brillano."""
    with ic.cosa(0, 0) as s:
        s.e(0, 0, 16.4, mat="gomma", b=3, t=1)
        if g >= 1:
            s.a(0, 0, 13, 0, 360, 2.8 if g == 1 else 1.4, c(NEUTRO, 13) if g < 3 else ROSSO, s=0)
        if g == 0:
            s.e(0, 0, 11, mat="ferro", b=3, t=1.4)
            for i in range(8):
                u, v = giro(0, 0, 8, i * 45 + 22)
                s.e(u, v, 1.3, mat=NERO, s=0)
            s.e(0, 0, 4.4, mat="argento", b=3)
        elif g == 1:
            s.e(0, 0, 10.6, mat="argento", b=9), s.a(0, 0, 7.4, 0, 360, 1, MAT["argento"][2], s=0), s.e(0, 0, 3, mat="rosso", b=2)
        elif g == 2:
            s.e(0, 0, 11.4, mat="argento", b=2), s.e(0, 0, 9.4, mat=c(ASFALTO, 1))
            for i in range(12):
                u, v = giro(0, 0, 9.6, i * 30)
                s.l(0, 0, u, v, 1, MAT["argento"][5 if i % 2 else 3], s=0)
            s.e(0, 0, 3.4, mat="oro", b=2)
        else:
            s.e(0, 0, 11.4, mat="argento", b=2), s.e(0, 0, 9.4, mat=c(ASFALTO, 1))
            for i in range(5):
                a = i * 72 - 90
                s.p([giro(0, 0, 3, a - 60), giro(0, 0, 10.4, a - 13), giro(0, 0, 10.4, a + 13), giro(0, 0, 3, a + 60)], "platino", b=1.6)
            s.e(0, 0, 3.4, mat="oro", b=2)
        s.a(0, 0, 15, 205, 250, 1, c(ASFALTO, 14), s=0)
    if g >= 1:
        luccica(ic, -9, -9, g)
    if g == 3:
        luccica(ic, 10, 8, 2)


def pennello(ic, g):
    """Il pennello da filetti: una linea, il ricciolo, le fiamme, le fiamme coi riccioli e il pennello d'oro."""
    col = (ROSSO, TURCHESE, AMBRA, AVORIO)[g]
    if g >= 2:
        with ic.cosa(ombra=False, dentro=ic.dentro, filo=g == 3) as s:
            f = [(22, 16), (22, -2), (12, -3), (5, -8), (7, -1), (-3, -5), (1, 3), (-11, 1), (-4, 8), (-13, 11), (-2, 13), (4, 16)]
            s.piena(f, c(LUCI, 3), s=0), s.piena([(x * 0.78 + 5.4, y * 0.72 + 3) for x, y in f], c(TERRA, 11), s=0), s.piena([(x * 0.54 + 11, y * 0.44 + 6) for x, y in f], AMBRA, s=0)
    with ic.cosa(0, 2, ombra=False) as s:
        if g == 0:
            s.curva([(-16, 9), (-8, 11), (0, 8.4), (6, 6)], 1.6, col)
        elif g in (1, 3):
            with ic.cosa(0 if g == 1 else -6, 2 if g == 1 else 3, 1 if g == 1 else 0.86, ombra=False) as z:
                for v in (-1, 1):
                    z.curva([(0, 13), (v * 8, 11), (v * 13, 5), (v * 10, 0), (v * 6, 2.4), (v * 7.4, 5.4)], 1.6, col), z.curva([(0, 13), (v * 3, 6), (v * 2, 1)], 1.6, col)
    x, y = ((6, 7.4), (0, 1), (-3, -1), (-6, 2))[g]
    with ic.cosa(x, y, rot=38) as s:
        s.p([(-1.2, -5), (1.4, -5), (1, 1), (0, 4), (-0.8, 1)], ("rosso", "turchese", "giallo", "bianco")[g], b=1.4), s.r(-1.6, -9, 3.4, 4.4, "argento", b=1.2), s.p([(-1.4, -9), (1.6, -9), (2.4, -15), (1.4, -24), (-1.2, -24), (-2.2, -15)], ("legno", "legno", "rosso", "oro")[g], b=1.6, t=0.6)


# ==================================================================================================== AFFARI

def cassa(ic, g):
    """Il barattolo dei risparmi si riempie; alla fine i dollari escono dal collo."""
    with ic.cosa(0, 1) as s:
        if g == 3:
            for x, a in ((-6, -24), (0, 4), (6, 26)):
                q = math.radians(a)
                X, Y = x * 0.6, -11
                s.p([(X - 3.4 * math.cos(q), Y - 3.4 * math.sin(q)), (X + 3.4 * math.cos(q), Y + 3.4 * math.sin(q)), (X + 3.4 * math.cos(q) + 10 * math.sin(q), Y + 3.4 * math.sin(q) - 10 * math.cos(q)), (X - 3.4 * math.cos(q) + 10 * math.sin(q), Y - 3.4 * math.sin(q) - 10 * math.cos(q))], "verde", b=1.2)
                s.e(X + 5.6 * math.sin(q), Y - 5.6 * math.cos(q), 1.8, mat=MAT["verde"][6], s=0)
        s.r(-11.4, -9, 22.8, 24, "vetro", b=3.4, rad=4, t=0.9), s.r(-8.4, -12.4, 16.8, 4, "vetro" if g == 3 else "ottone", b=1.4, rad=1)
        alta = (6, 11, 16, 19)[g]
        dentro = s.M_r(-9.6, 13.4 - alta, 19.2, alta, 2.6)
        s.metti(dentro, "oro", 1.6, t=-1)
        k = 0
        for j in range(0, alta, 4):
            for x in (-7, -2.4, 2.2, 6.8):
                k += 1
                s.metti(s.M_e(x + (j // 4 % 2) * 2 - 1, 11 - j, 2.7, 1.9) & dentro, "oro" if k % 4 else "argento", 1.4)
        if g >= 1:
            s.metti(s.M_r(-7, 9 - alta * 0.5, 8, 4.4) & dentro, "verde", 1), s.d(-4, 10 - alta * 0.5, MAT["verde"][6], 2, 2)
        s.r(-9.4, -6, 1.6, 15, c(VETRO, 14), s=0), s.d(8, -5, c(VETRO, 14), 1, 5)
        if g < 3:
            s.r(-4, 1.6, 9, 6, "carta", b=1), s.t(1, 4.8, "$", c(LUCI, 3))


def borsa(ic, g):
    """La borsa: una busta, il sacchetto, il sacco con le monete, il sacco che trabocca."""
    if g == 0:
        with ic.cosa(0, 1, rot=-8) as s:
            s.r(-9, -12, 18, 9, "verde", b=1), s.e(0, -8, 2.4, mat=MAT["verde"][6], s=0)
            s.r(-13, -6, 26, 17, "carta", b=1.4), s.via([(-13, -6), (0, 4), (13, -6)], 1.2, MAT["carta"][0], s=0), s.e(0, 3.6, 2.8, mat="rosso", b=1.6)
        return
    k = (0, 0.84, 0.98, 1.06)[g]
    if g >= 2:
        with ic.cosa(0, 1) as s:
            pila(s, -13, 13, 3 if g == 2 else 5, 4), pila(s, 13, 14, 2 if g == 2 else 4, 4)
    with ic.cosa(0, 1, k) as s:
        if g == 3:
            for x, y in ((-5, -13), (0, -15), (5, -13), (-2, -11), (3, -11)):
                moneta(s, x, y, 3.6)
        else:
            s.p([(-5, -14), (-2, -11.6), (0, -14.6), (2, -11.6), (5, -14), (3, -8), (-3, -8)], "cuoio", b=1.6)
        s.piena([(-4, -8.6), (4, -8.6), (9, -2), (12, 6), (9, 13), (0, 14.4), (-9, 13), (-12, 6), (-9, -2)], "cuoio", b=6, t=0.5)
        s.r(-5, -9.4, 10, 2.4, "giallo", b=1), s.curva([(4, -8), (8, -6), (7, -2)], 1.4, "giallo")
        s.e(0, 4, 5.6, mat="carta", b=1.4), s.t(0.4, 4.4, "$", c(VERDE, 5))
    if g == 3:
        with ic.cosa(0, 16) as s:
            for x in (-6, 0, 6):
                moneta(s, x, 0, 3.2)


def lavoro(ic, g):
    """Il cestino del pranzo; poi il termos, il panino, il cartellino con la medaglia."""
    if g >= 1:
        with ic.cosa(9 if g < 3 else 11, 0) as s:
            s.r(-4, -10, 8, 22, "rosso", b=2.4, rad=1.4), s.r(-3, -15, 6, 5.4, "argento", b=1.8, rad=1), s.r(-4, -5, 8, 1.6, "argento", b=1, s=0), s.r(-4, 5, 8, 1.6, "argento", b=1, s=0)
    with ic.cosa(-1 if g == 0 else -4, 4) as s:
        s.a(0, -6, 4.6, 180, 360, 1.8, "nero", t=1)
        s.p([(-11, -1), (-11, -4), (-8, -7), (8, -7), (11, -4), (11, -1)], "blu", b=2), s.r(-11, -1, 22, 11, "blu", b=1.8), s.r(-11, -1, 22, 1, MAT["blu"][0], s=0)
        for x in (-7, 5):
            s.r(x, -2.4, 2.4, 4, "ottone", b=1)
        s.r(-3, 3, 6, 4, "carta", b=1, s=0), s.r(-2, 4.6, 4, 1, NERO, s=0)
    if g >= 2:
        with ic.cosa(-7, 14) as s:
            s.p([(-7, 1), (7, 1), (6, -3), (-6, -3)], "carta", b=1, t=-0.6), s.r(-6.4, -1.4, 12.8, 1.2, VERDE_VIVO, s=0), s.r(-6.4, -0.4, 12.8, 1, ROSSO, s=0)
        with ic.cosa(6, 14) as s:
            s.e(0, -1, 3.4, mat="rosso", b=3), s.d(0, -5, "bosco", 2, 1)
    if g == 3:
        with ic.cosa(-9, -10, rot=-10) as s:
            s.r(-5.4, -7, 11, 14, "carta", b=1), s.r(-4, -5.4, 8, 2, ROSSO, s=0)
            for j in range(3):
                for i in range(3):
                    s.d(-4 + i * 3, -2 + j * 3, S13 if (i + j) % 3 else ROSSO, 2, 2)


def benzina(ic, g):
    """La pompa: la tanica prima, poi la pompa con il globo, la coppia, il pozzo."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            s.p([(-10, -9), (4, -9), (10, -4), (10, 13), (-10, 13)], "rosso", b=2.6), s.r(-7, -14, 9, 2.4, "rosso", b=1.2), s.r(-7, -13, 2.4, 5, "rosso", b=1), s.r(-0.4, -13, 2.4, 5, "rosso", b=1)
            s.p([(5, -9), (8, -12), (11.4, -9), (8.6, -5.4)], "ottone", b=1.2), s.l(-6, -4, 6, 9, 1.4, MAT["rosso"][1], s=0), s.l(6, -4, -6, 9, 1.4, MAT["rosso"][1], s=0), s.l(-7.6, -6, -7.6, 9, 1.2, MAT["rosso"][6], s=0)
        return
    if g == 3:
        with ic.cosa(9, 3) as s:
            s.via([(-5, 14), (0, -17), (5, 14)], 1.8, "ferro", t=1), s.via([(-4, 7), (4, 7), (-3, 0), (3, 0), (-2, -7), (2, -7)], 1, "ferro", t=1)
            s.nuvola([(-1, -17, 3), (3, -19, 2.6), (0, -21, 2.4)], "nero", b=2, t=1)
    for i, x in enumerate(((0,), (0,), (-7, 7), (-7,))[g]):
        m = ("rosso", "turchese")[i]
        with ic.cosa(x, 2, 1 if g == 1 else 0.94) as s:
            s.r(-7, 13.4, 14, 2.6, "acciaio", b=1), s.r(-6, -8, 12, 22, m, b=2.4, rad=1.6), s.r(-4.4, -6, 8.8, 6, AVORIO, s=1), s.l(0, -1.4, 2.4, -4, 1, ROSSO, s=0), s.d(-3, -5, NERO, 1, 1), s.r(-4.4, 2.4, 8.8, 1.4, "argento", b=1, s=0), s.r(-4.4, 5.4, 8.8, 5, MAT[m][1], s=0)
            s.r(-2, -10.4, 4, 2.6, "argento", b=1), s.e(0, -14, 4.6, mat="bianco", b=3), s.p(stellato(0, -14, 3, 1.3), ROSSO, s=0)
            s.curva([(6, 0), (9.6, 3), (9, 10), (7.4, 11), (7, 5)], 1.6, "nero", t=1), s.r(6, -1.6, 3, 4, "argento", b=1)


def spese(ic, g):
    """Il registratore di cassa: lo scontrino si allunga, il cassetto si apre."""
    with ic.cosa(0, 1) as s:
        lunga = (4, 8, 12, 14)[g]
        s.piena([(3, -9), (9, -9), (9, -9 - lunga * 0.7), (11, -9 - lunga), (5, -9 - lunga), (3, -9 - lunga * 0.6)], "carta", b=1) if lunga < 6 else s.p([(3, -9), (9, -9), (9.6, -9 - lunga), (7.6, -8 - lunga), (5.6, -9 - lunga), (3.6, -8 - lunga)], "carta", b=1)
        for i in range(int(lunga / 2.4) - 1):
            s.r(4.4, -11.4 - i * 2.4, 4, 1, c(NEUTRO, 6), s=0)
        s.r(-10, -15, 10, 7, "ottone", b=1.6, rad=1), s.r(-8.4, -13.4, 7, 4, NERO, s=0), s.t(-4.6, -11.2, ("2", "10", "40", "99")[g], AMBRA) if g != 1 else s.t(-4.4, -11.2, "10", AMBRA)
        m = ("mogano", "rosso", "bosco", "viola")[g]
        s.p([(-11, -8), (11, -8), (13, 5), (-13, 5)], m, b=2, t=1 if g == 0 else 0)
        for j in range(3):
            for i in range(5):
                s.d(-9 + i * 4, -6 + j * 3, (AVORIO, AVORIO, SABBIA)[j] if i < 4 else CORALLO, 2, 2)
        if g >= 2:
            s.r(-15, 8, 30, 7, m, b=1.6), s.r(-13.4, 5.4, 26.8, 3.4, c(ASFALTO, 1))
            for i in range(4):
                s.r(-12 + i * 6.4, 4.4, 5, 3, "verde" if i % 2 == 0 else "oro", b=1)
        else:
            s.r(-14, 5, 28, 8, m, b=1.6, t=1 if g == 0 else 0)
        s.r(-3, 10.4 if g >= 2 else 8, 6, 2, "ottone", b=1)
        s.l(13, -3, 16.4, -9, 1.8, "argento"), s.e(16.4, -9.6, 1.8, mat="nero", t=1)


# ==================================================================================================== RIMESSA

def davanti(s, x, y, mat, k=1.0):
    """Un'auto vista di fronte: dodici per nove."""
    s.p([(x - 4.4 * k, y - 5 * k), (x - 3 * k, y - 9 * k), (x + 3 * k, y - 9 * k), (x + 4.4 * k, y - 5 * k)], "vetro", b=1.2), s.r(x - 6.4 * k, y - 5.4 * k, 12.8 * k, 4.6 * k, mat, b=1.8, rad=1.2 * k)
    s.e(x - 4.4 * k, y - 3.2 * k, 1.3 * k, mat=CREMA), s.e(x + 4.4 * k, y - 3.2 * k, 1.3 * k, mat=CREMA), s.r(x - 2.4 * k, y - 3.8 * k, 4.8 * k, 1.4 * k, "argento", b=1, s=0), s.r(x - 5.8 * k, y - 1 * k, 2.4 * k, 1.8 * k, "gomma", b=1), s.r(x + 3.4 * k, y - 1 * k, 2.4 * k, 1.8 * k, "gomma", b=1)


def rimessa(ic, g):
    """La serranda si alza e dentro ci sono sempre più auto; quante sono, si vede."""
    with ic.cosa(0, 0, dentro=ic.dentro) as s:
        s.r(-15, -10, 30, 30, c(ASFALTO, 2) if g < 3 else c(TERRA, 2))
        grandi = [(-6.6, 18.4, "turchese", 1), (6.6, 18.4, "rosso", 1)]
        for x, y, m, k in ([(0, 9, "giallo", 0.9)] + grandi, [(-6.6, 8, "giallo", 0.9), (6.6, 8, "bianco", 0.9)] + grandi, [], grandi)[g]:
            davanti(s, x, y, m, k)
        for x, y, m in ([(-13, 1, "bianco"), (-4, 1, "arancio"), (5, 1, "viola"), (-13, 11, "turchese"), (-4, 11, "giallo"), (5, 11, "rosso")] if g == 2 else
                        [(-13, -6, "bianco"), (-4, -6, "arancio"), (5, -6, "blu"), (-13, 2, "viola"), (-4, 2, "verde"), (5, 2, "giallo")] if g == 3 else []):
            q = MAT[m]                                                       # quelle in fondo: otto pixel per sei, a mano
            s.mappa(x, y, "..vVVv../.vvvvvv./aabbbbcc/lbggggbl/ddddddcd/kk....kk", {"v": c(VETRO, 6), "V": c(VETRO, 9), "a": q[5], "b": q[4], "c": q[3], "d": q[2], "l": CREMA, "g": MAT["argento"][4], "k": MAT["gomma"][3]})
    giu = (-4, -4, -7, -10)[g]
    with ic.cosa(0, 0, dentro=ic.dentro) as s:
        for y in range(-13, giu + 1, 3):
            s.r(-15, y, 30, 3, "acciaio", b=1, s=0)
        s.r(-15, giu + 2, 30, 1.6, "ferro", b=1), s.r(-1.6, giu + 1.6, 3.2, 1.6, "ottone", b=1)
        s.r(-18, -14, 3.4, 34, "legno", b=1.2, t=0.6), s.r(14.8, -14, 3.4, 34, "legno", b=1.2, t=0.6)
    if g >= 2:
        with ic.cosa(0, -14.4) as s:
            s.r(-9, -2.4, 18, 5, "rosso", b=1.2), s.r(-6.4, -0.4, 13, 1.2, AVORIO, s=0)


def libretto(s, x, y, w=20, h=14, timbro=False, firma=True):
    """Il libretto rosa."""
    s.r(x - w / 2, y - h / 2, w, h, "rosata", b=1.2), s.r(x - w / 2 + 1.6, y - h / 2 + 1.4, w - 3.2, 2, MAT["rosa"][3], s=0)
    for i in range(2):
        s.r(x - w / 2 + 2, y - h / 2 + 5 + i * 2.4, w * (0.62 - i * 0.16), 1, MAT["rosata"][0], s=0)
    if firma:
        s.curva([(x - w * 0.36, y + h * 0.3), (x - w * 0.22, y + h * 0.16), (x - w * 0.12, y + h * 0.34), (x, y + h * 0.2), (x + w * 0.08, y + h * 0.32)], 1, c(MARE, 3), s=0)
    if timbro:
        s.a(x + w * 0.3, y + h * 0.16, 2.8, 0, 360, 1.2, c(LUCI, 2), s=0), s.d(x + w * 0.3 - 0.5, y + h * 0.16 - 0.5, c(LUCI, 2))


def libretti(ic, g):
    """Il libretto rosa: uno, tre a ventaglio, il pacco con la chiave, la cartella del registro."""
    if g == 3:
        with ic.cosa(0, 3) as s:
            s.p([(-15, 13), (-15, -10), (-13, -12), (-5, -12), (-3, -9), (15, -9), (15, 13)], "legno", b=2, t=1)
    for i, a in enumerate(((), (-24, -10), (-24, -10), (-16, -5, 6))[g]):
        with ic.cosa(-2 + i * 1.6, (0, -2, -3, -4)[g] - 2 + i * 1.2, rot=a) as s:
            libretto(s, 0, 0, 21, 14, False, False)
    if g < 3:
        with ic.cosa(1 if g else 0, 2 if g else 0, 1.16 if g == 0 else 1, rot=(-8, 6, 6)[g]) as s:
            libretto(s, 0, 0, 23, 16, g >= 1)
    else:
        with ic.cosa(0, 6) as s:
            s.p([(-15, 10), (-13, -3), (16, -3), (14, 10)], "legno", b=2, t=1.8), s.r(-6, 1, 13, 5, "carta", b=1), s.r(-4, 3, 9, 1, c(LUCI, 3), s=0)
    if g >= 2:
        with ic.cosa(10, 9 if g == 2 else 12, 0.9, rot=-36) as s:
            chiave(s, 0, 0, "oro")


def chiave(s, x, y, mat="oro", testa_="nero"):
    """La chiave dell'auto, testa tonda in alto."""
    s.r(x - 1.3, y - 1, 2.8, 13, mat, b=1.2)
    for i in range(3):
        s.r(x + 1, y + 5 + i * 2.4, 2, 1.4, mat, b=1, s=0)
    s.e(x, y - 4, 4.8, mat=mat, b=2.4), s.e(x, y - 5, 1.5, mat=NERO)


def chiavi(ic, g):
    """La bacheca delle chiavi: i ganci occupati sono due, tre, quattro, sei."""
    with ic.cosa(0, 2) as s:
        s.r(-16, -14, 32, 30, "mogano", b=2, t=0.6), s.r(-14, -12, 28, 26, MAT["mogano"][1], s=0)
        n = (2, 3, 4, 6)[g]
        ordine = {2: (0, 4), 3: (0, 1, 5), 4: (0, 1, 3, 5), 6: range(6)}[n]
        m = MAT["ottone" if g < 3 else "oro"]
        for i in range(6):
            x, y = -13 + i % 3 * 9, -11 + i // 3 * 13
            s.r(x + 1, y, 3, 1.6, "argento", b=1)
            if i in ordine:
                k = MAT[("rosso", "turchese", "giallo", "bianco", "viola", "verde")[i]]
                s.mappa(x, y + 1, ".cbb./cb.ba/cb.ba/.bba./..b../..bb./..b../..bb./..a..", {"a": m[1], "b": m[3], "c": m[6]})
                s.mappa(x + 5, y + 3, ".g./kKk/kkk/kkk/ddd", {"k": k[3], "K": k[5], "d": k[1], "g": MAT["argento"][4]})


def carta_(s, seme, valore, rosso):
    """Una carta da gioco, 13 × 19."""
    s.r(-6.6, -9.6, 13.2, 19.2, "bianco", b=1, rad=1.6, t=0.8)
    k = c(LUCI, 3) if rosso else NERO
    X = valore
    s.mappa(-5.4, -8.4, X, {"#": k})
    if seme == "cuori":
        s.piena([(0, 5.4), (-4.4, 0), (-3.6, -3.4), (-1, -3.4), (0, -1.6), (1, -3.4), (3.6, -3.4), (4.4, 0)], k, s=0)
    elif seme == "picche":
        s.piena([(0, -4.6), (4.4, 0), (3.6, 3), (1, 2.6), (0, 1), (-1, 2.6), (-3.6, 3), (-4.4, 0)], k, s=0), s.p([(0, 1), (2, 5.4), (-2, 5.4)], k, s=0)
    elif seme == "quadri":
        s.p([(0, -4.6), (3.8, 0.4), (0, 5.4), (-3.8, 0.4)], k, s=0)
    else:
        s.e(0, -2, 2.2, mat=k, s=0), s.e(-2.4, 1.4, 2.2, mat=k, s=0), s.e(2.4, 1.4, 2.2, mat=k, s=0), s.p([(0, 0), (2, 5.4), (-2, 5.4)], k, s=0)


def carte(ic, g):
    """Coppia, tris, poker, scala reale."""
    A, K, Q, J, D = ".#./#.#/###/#.#/#.#", "#.#/#.#/##./#.#/#.#", "###/#.#/#.#/###/..#", "..#/..#/..#/#.#/.#.", "#.##/#.##/#.##/#.##/#.##"
    mano = ([("cuori", A, 1), ("picche", A, 0)], [("cuori", A, 1), ("picche", A, 0), ("quadri", A, 1)], [("fiori", A, 0), ("cuori", A, 1), ("picche", A, 0), ("quadri", A, 1)], [("cuori", D, 1), ("cuori", J, 1), ("cuori", Q, 1), ("cuori", K, 1), ("cuori", A, 1)])[g]
    n = len(mano)
    passo = (26, 21, 17, 15)[g]
    for i, (seme, v, r_) in enumerate(mano):
        a = (i - (n - 1) / 2) * passo
        u, w = giro(0, 17, 17, a - 90)
        with ic.cosa(u, w + 2, (1.06, 1, 0.96, 0.9)[g], rot=a) as s:
            carta_(s, seme, v, r_)
    if g == 3:
        with ic.cosa(0, 14) as s:
            corona(s, 0, 3, 13, 8, "oro", "rosso")


def giubbotto(ic, g):
    """Il giubbotto da club visto di spalle: le toppe aumentano."""
    m = ("jeans", "jeans", "granata", "nero")[g]
    ma = ("jeans", "bianco", "sabbia", "oro")[g]
    with ic.cosa(0, 1) as s:
        for v in (-1, 1):
            s.piena([(v * 8, -12), (v * 14, -8), (v * 17, 4), (v * 17, 12), (v * 12, 12), (v * 11, 2), (v * 9, -2)], ma, b=3, t=0.6 if g == 0 else 0), s.r(v * 14.4 - 2.6, 11, 5.4, 3, m, b=1, t=1)
        s.piena([(-10, -11), (-4, -14), (4, -14), (10, -11), (11, 0), (10.4, 13), (-10.4, 13), (-11, 0)], m, b=3, t=0.6)
        s.piena([(-5, -14), (0, -16), (5, -14), (3.4, -11), (-3.4, -11)], ma, b=1.6), s.r(-10, 12, 20, 3, ma, b=1.2)
        if g == 0:
            s.e(-4, -5, 3, mat="rosso", b=1.4), s.d(-4.5, -5.5, BIANCO, 1, 1)
        if g >= 1:
            s.e(0, 0, 6.4, mat="giallo" if g < 3 else "bianco", b=1.4), s.p(stellato(0, 0, 5, 2.2), "rosso", b=1)
            s.r(-7, -10, 14, 3, "rosso", b=1), s.r(-5, -9, 10, 1, BIANCO, s=0)
        if g >= 2:
            s.r(-7, 8, 14, 3, "rosso", b=1), s.r(-5, 9, 10, 1, BIANCO, s=0), s.e(-14, -1, 2, mat="turchese", b=1), s.e(14, -1, 2, mat="rosso", b=1), s.r(-16, 4, 4, 3, "verde", b=1), s.r(12.6, 4, 4, 3, "viola", b=1)
        if g >= 3:
            for x, y, k in ((-8, -5, "turchese"), (8, -5, "arancio"), (-8, 4.6, "verde"), (8, 4.6, "rosa")):
                s.e(x, y, 2, mat=k, b=1)


# ==================================================================================================== DISASTRI

def urti(ic, g):
    """Il guardrail che si piega: la botta è sempre più grossa, poi arrivano il cerchione e i cocci."""
    giu = (3, 7, 11, 14)[g]
    with ic.cosa(0, 0, dentro=ic.dentro) as s:
        for x in (-14, 12):
            s.r(x, -2, 3, 22, "legno", b=1.2)
        for y, t in ((-6, 0.6), (-1.6, 0), (2.6, -0.6)):
            s.curva([(-22, y), (-10, y + giu * 0.1), (-2, y + giu * 0.8), (2, y + giu * 0.8), (10, y + giu * 0.1), (22, y)], 4.4, "argento", t=t)
        for x in (-13, 13):
            s.d(x, -2, NERO, 2, 2)
    with ic.cosa(0, -5 + giu * 0.5, ombra=False) as s:
        q = (6, 8, 10, 11.4)[g]
        s.p(stellato(0, 0, q, q * 0.5, 8 + g), c(LUCI, 3)), s.p(stellato(0, 0, q * 0.72, q * 0.36, 8 + g), AMBRA, s=0), s.p(stellato(0, 0, q * 0.42, q * 0.22, 8 + g), BIANCO, s=0)
    if g >= 2:
        with ic.cosa(12, -11) as s:
            s.e(0, 0, 4.6, 4, "argento", b=2.4), s.e(0, 0, 1.6, mat="ferro")
        with ic.cosa(ombra=False) as s:
            for x, y, u, v in ((-13, -14, -9, -11), (-16, -8, -12, -8)):
                s.l(x, y, u, v, 1.6, "vetro", t=2)
    if g >= 3:
        with ic.cosa(-9, 14, rot=20) as s:
            s.r(-7, -2, 14, 4, "argento", b=1.6, rad=1.4), s.r(-3, -1, 5, 2, "carta", b=1)


def soccorsi(ic, g):
    """Il carro attrezzi: il gancio, l'auto appesa, il lampeggiante, il numero sulla porta."""
    terra(ic, 13)
    if g >= 2:
        ic.alone(5, -9, 9)
    with ic.cosa(1, 14, 0.96) as s:
        if g >= 1:
            with ic.cosa(-9, 11.4, 0.6, rot=-24, dentro=ic.dentro) as z:
                (valiant(z, "turchese"), ) if g < 3 else (daytona(z, "arancio"), )
        s.p([(-6, -4), (-6, -8), (4, -8), (4, -4)], "bianco", b=1.6), s.p([(-5, -8), (-11, -17), (-8.6, -17.6), (-1, -8)], "giallo", b=1.4), s.d(-10.4, -16, MAT["argento"][5], 1, 7 if g < 1 else 4), s.a(-10.4, -8.6, 1.6, 0, 250, 1.2, "acciaio") if g < 1 else None
        s.p([(3, -4), (3, -14.6), (10, -14.6), (13, -9.4), (19, -8.4), (19, -3), (3, -3)], "rosso", b=2.4), s.p([(5, -13), (9.4, -13), (11.6, -9.4), (5, -9.4)], "vetro", b=1.2), s.r(17.6, -7, 2, 2, CREMA, s=0), s.r(16.6, -4, 3.4, 1.8, "argento", b=1)
        ruota(s, -1.4, -3.4, 3.6), ruota(s, 14, -3.4, 3.6)
        if g >= 2:
            s.r(5, -17.4, 4, 3, "arancio", b=1.2), s.d(5, -17.4, BIANCO)
        if g == 3:
            s.e(7.4, -6, 2.4, mat=BIANCO), s.d(7, -7, NERO, 1, 3)
    if g >= 2:
        with ic.cosa(ombra=False) as s:
            for a in ((2, -7, -1, -10), (13, -7, 16, -10)):
                s.l(*a, 1.2, AMBRA)


def a_secco(ic, g):
    """La lancetta della benzina: scende, si accende la spia, arrivano la tanica vuota e la mosca."""
    with ic.cosa(0, -1 if g < 2 else -4) as s:
        s.piena([(-15, 7), (-14, -4), (-8, -11), (0, -13.4), (8, -11), (14, -4), (15, 7), (10, 9), (-10, 9)], "argento", b=2.4), s.piena([(-12.4, 5.4), (-11.4, -3), (-6.6, -8.6), (0, -10.6), (6.6, -8.6), (11.4, -3), (12.4, 5.4), (8, 6.6), (-8, 6.6)], c(ASFALTO, 2))
        for i in range(5):
            a = 210 + i * 30
            u, v = giro(0, 6, 13, a)
            z, t = giro(0, 6, 10.6, a)
            s.l(u, v, z, t, 1.4, ROSSO if i == 0 else AVORIO, s=0)
        s.t(-8, 3, "E", ROSSO), s.t(9, 3, "F", AVORIO)
        u, v = giro(0, 6, 11.4, (226, 212, 204, 198)[g])
        s.l(0, 6, u, v, 1.8, "arancio"), s.e(0, 6, 2.6, mat="argento", b=2)
        if g >= 1:
            s.e(0, -3, 2.2, mat="rosso", b=2), s.d(-1, -4, BIANCO)
    if g >= 2:
        with ic.cosa(8, 12, 0.6, rot=(14, 14, 14, 78)[g]) as s:
            s.p([(-10, -9), (4, -9), (10, -4), (10, 13), (-10, 13)], "rosso", b=3), s.r(-7, -14, 9, 3, "rosso", b=1.2), s.r(-7, -13, 3, 5, "rosso", b=1), s.r(-0.6, -13, 3, 5, "rosso", b=1), s.p([(5, -9), (8, -12), (12, -9), (8.6, -5)], "ottone", b=1.2), s.r(-5, -2, 9, 9, MAT["rosso"][1], s=0)
    if g == 3:
        with ic.cosa(-9, 12) as s:                                          # il pollice di chi chiede un passaggio
            s.r(-4, -2, 8, 7, "pelle", b=2, rad=1.6), s.r(-4, -8, 3, 7.4, "pelle", b=1.4, rad=1.4), s.r(4, -1, 5, 6, "jeans", b=1.4)
            for i in range(3):
                s.l(-1, 0 + i * 2, 3, 0 + i * 2, 1, MAT["pelle"][1], s=0)


def bollita(ic, g):
    """Il radiatore: fischia, fuma, zampilla, erutta."""
    with ic.cosa(ombra=False) as s:
        if g == 3:
            fiamma(s, -13, 14, 9, 14), fiamma(s, 13, 14, 9, 14)
        if g >= 2:
            s.p([(-1.6, -7), (-3.6, -17), (3.6, -17), (1.6, -7)], "acqua", b=2)
        fumo_a_sbuffi(s, ([(1, -11, 2.4), (4, -14, 2.8)], [(-1, -11, 3), (4, -13, 3.4), (-4, -15, 3.4)], [(0, -16, 5), (-7, -14, 4), (7, -14, 4), (-10, -9, 2.6), (10, -9, 2.6)], [(0, -16, 6), (-8, -15, 4.6), (8, -15, 4.6), (-13, -10, 3.6), (13, -10, 3.6)])[g])
    with ic.cosa(0, 5) as s:
        s.r(-2.4, -14, 4.8, 3.4, "ottone", b=1.2) if g < 2 else s.r(-2.4, -12, 4.8, 2, "ottone", b=1)
        s.piena([(-12, -6), (-8, -10.4), (0, -11.6), (8, -10.4), (12, -6), (12, 11), (8, 13.4), (-8, 13.4), (-12, 11)], "argento" if g != 2 else "ottone", b=2.4), s.r(-9, -6, 18, 16.4, c(ASFALTO, 1))
        for x in range(-8, 9, 2):
            s.r(x, -6, 1, 16.4, MAT[("acciaio", "acciaio", "acciaio", "rosso")[g]][3 if x % 4 else 4], s=0)
        s.r(-9, 1.4, 18, 1.4, "argento", b=1, s=0), s.e(0, -8.6, 1.8, mat="blu" if g < 3 else "rosso", b=1)
    if g >= 1:
        with ic.cosa(ombra=False, filo=False) as s:
            for x, y in ((-14, 4), (14, 1), (-13, 10), (14, 9))[: g + 1]:
                s.d(x, y, c(MARE, 12), 1, 2)


def rosse(ic, g):
    """La luce rossa: una, che lampeggia, la coppia, con il piede ancora giù."""
    if g < 2:
        ic.alone(0, -2, 15 + g * 3, 1 + g)
        with ic.cosa(0, 0) as s:
            s.r(-2, 11, 4, 8, "acciaio", b=1.4), s.r(-11, -13, 22, 24, "giallo" if g else "ferro", b=2.4, rad=3), s.e(0, -1, 8.4, mat="nero"), s.e(0, -1, 7, mat="rosso", b=6, t=0.7), s.e(-2.6, -4, 1.8, 1.2, BIANCO, s=0)
            s.a(0, -1, 8.8, 190, 350, 2, "nero", t=1)
        if g == 1:
            with ic.cosa(ombra=False) as s:
                for a in range(-160, 0, 40):
                    s.l(*giro(0, -1, 14.4, a), *giro(0, -1, 18, a), 1.4, CORALLO)
        return
    ic.alone(-7, -5, 10), ic.alone(7, -5, 10)
    with ic.cosa(0, -5) as s:
        s.r(-15.4, -8, 30.8, 16, "ferro", b=2, rad=3, t=1)
        for x in (-7, 7):
            s.e(x, 0, 6.4, mat="nero"), s.e(x, 0, 5.4, mat="rosso", b=5, t=0.8), s.d(x - 3, -3, BIANCO, 2, 1)
        s.r(-1.4, 8, 2.8, 14, "acciaio", b=1)
    if g == 3:
        with ic.cosa(-6, 13) as s:                                          # lo stivaletto nervoso
            s.piena([(-6, -7), (-1, -7), (0, -1), (7, 1), (9, 4), (-6, 4)], "cuoio", b=2.4), s.r(-6, 3.4, 15, 2, "nero", b=1, t=1), s.r(-6, -7.6, 5.4, 2, "jeans", b=1)
        with ic.cosa(ombra=False) as s:
            s.a(-3, 13, 10, 300, 340, 1.4, AVORIO), s.a(-3, 13, 13, 305, 335, 1.4, AVORIO)
    else:
        with ic.cosa(0, 12) as s:
            s.p([(-13, -2), (13, -2), (13, 4), (-13, 4)], "rosso", b=1.2), s.r(-9, 0, 18, 1.6, BIANCO, s=0)


def tartaruga(ic, g):
    """La tartaruga da corsa: il numero, lo scarico, le strisce e gli occhialoni."""
    terra(ic, 13)
    if g >= 2:
        with ic.cosa(ombra=False) as s:
            fumo_a_sbuffi(s, [(-17, 7, 2.6), (-19, 3, 2.2)] if g == 2 else [(-17, 8, 3), (-20, 5, 2.6), (-18, 1, 2.6)])
    with ic.cosa(-2, 3) as s:
        for x in (-8, 3):
            s.r(x - 2.4, 4, 5.4, 8, "verde", b=2, rad=1), s.r(x + 1, 9.4, 3.4, 2.6, "verde", b=1.2)
        s.p([(-13, 5), (-16.4, 8), (-11, 8)], "verde", b=1)
        s.via([(8, 5), (12, 1), (14, -3)], 5, "verde"), s.piena([(9.6, -6), (13, -9.6), (17.4, -8.6), (19.4, -5), (18, -1.6), (13, -1), (10, -3)], "verde", b=3, t=0.4)
        if g < 3:
            s.e(15.4, -6, 1.6, mat=BIANCO, s=0), s.d(15.4, -6.4, NERO, 1, 2)
        s.l(15.4, -2.6, 18.4, -3.4, 1, MAT["verde"][0], s=0)
        m = ("cuoio", "cuoio", "arancio", "rosso")[g]
        s.piena([(-14, 6), (-12.8, -3), (-7.4, -9.6), (-2, -11), (4, -9), (8.6, -2), (10, 6)], m, b=5), s.r(-14.6, 4.4, 25.4, 2.6, "sabbia", b=1.2)
        if g < 3:
            for q in ([(-7, -9), (-5, -3), (-8, 4)], [(3, -8.4), (1, -3), (4, 4)], [(-5, -3), (1, -3)], [(-12.4, -3), (-7, 0)], [(8, -3), (3, 0)]):
                s.via(q, 1, MAT[m][1], s=0)
        else:
            s.metti(s.M_p([(-6.4, -12), (-3.6, -12), (-3.6, 4), (-6.4, 4)]) | s.M_p([(-1, -12), (1.8, -12), (1.8, 4), (-1, 4)]), "bianco", 1, s=0, su=True)
            s.via([(10, -6.4), (18, -6)], 1.6, "nero"), s.e(15.6, -6, 2.8, mat="argento", b=1), s.e(15.6, -6, 1.6, mat="vetro", s=0, t=2)
        if g in (1, 2):
            s.e(-2, -2.6, 4.8, mat=BIANCO), s.t(-1.6, -2.2, "2", NERO)
        if g >= 2:
            s.r(-18, 1.4, 8, 2.8, "argento", b=1.2)


# ==================================================================================================== MARCHE

def terra(ic, y=13, asfalto=True, col=None):
    """La striscia di strada sotto un'auto di profilo."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, y, 48, 24, c(ASFALTO, 4) if asfalto else col, s=0), s.r(-24, y, 48, 1, c(ASFALTO, 8), s=0)
        for x in range(-22, 24, 9):
            s.r(x, y + 3, 5, 1, AMBRA, s=0)


def ford_km(ic, g):
    """Di serie, senza parafanghi, con le fiamme, con il compressore che esce dal cofano."""
    terra(ic)
    if g >= 1:
        with ic.cosa(-17, 10, ombra=False) as s:
            fumo_a_sbuffi(s, [(0, 0, 3.4), (-3, -2, 2.8), (3, -1, 2.4)][: 1 + g] if g < 3 else [(0, 0, 4), (-4, -3, 3.4), (3, -3, 3), (-3, 1, 3)])
    with ic.cosa(0, 14, 1.02, rot=0 if g < 3 else -4) as s:
        ford32(s, ("legno", "blu", "nero", "viola")[g], g >= 1, g >= 2, g >= 3)


def ford_sale(ic, g):
    """La saliera sul lago salato: il mucchio cresce, arrivano il palo del cronometraggio, l'auto lontana, la stella."""
    with ic.cosa(6, 15, ombra=False) as s:
        w = (7, 10, 13, 16)[g]
        s.piena([(-w, 2), (-w * 0.6, -1), (-w * 0.2, -3 - g), (w * 0.3, -2 - g * 0.6), (w * 0.8, 0), (w, 2)], "bianco", b=3)
    if g >= 2:
        with ic.cosa(-17, 14) as s:
            s.r(-1, -17, 2, 17, "acciaio", b=1), s.r(-3, -20, 9, 6, "rosso", b=1), s.t(1.8, -17, "1", BIANCO)
    if g >= 1:
        with ic.cosa(11 if g < 3 else 12, 14, 0.52) as s:
            ford32(s, "rosso", True)
    with ic.cosa(-5 if g < 2 else -4, 0, rot=0 if g < 1 else -10) as s:
        s.p([(-5.4, -7), (5.4, -7), (8, 13), (-8, 13)], "vetro", b=3, t=1.4), s.p([(-6.2, 1.4), (6.4, 0.4), (7.6, 12.6), (-7.6, 12.6)], "bianco", b=3, s=0)
        s.l(-5, -5, -6.4, 9, 1.2, BIANCO, s=0)
        s.r(-6.6, -9.6, 13.2, 4, "argento", b=1.6, rad=1), s.p([(-5.6, -9.4), (-4.6, -13.4), (-2, -15.4), (2, -15.4), (4.6, -13.4), (5.6, -9.4)], "argento", b=3)
        for x, y in ((-2.6, -13), (0.4, -14), (2.6, -12), (-0.6, -11.6)):
            s.d(x, y, NERO)
        s.t(0.4, 6, "S", c(LUCI, 3))
    if g == 3:
        luccica(ic, -12, -10), luccica(ic, 14, -9, 1)


def valiant_km(ic, g):
    """La Valiant di famiglia: poi le valigie, la tavola da surf, e il numero di gara sulla portiera."""
    terra(ic)
    if g == 3:
        with ic.cosa(-19, 11, ombra=False) as s:
            fumo_a_sbuffi(s, [(0, 0, 3), (-3, -2, 2.4)])
    with ic.cosa(0, 14 if g < 2 else 15, 1.0) as s:
        valiant(s, ("turchese", "turchese", "bianco", "rosso")[g], (0, 1, 2, 2)[g])
        if g == 3:
            s.e(-2, -7, 4, mat=BIANCO), s.t(-1.6, -6.6, "7", NERO)


def valiant_hyper(ic, g):
    """Lo Slant Six visto da sopra: la testa rossa con le sei candele e i sei condotti, che a ogni grado si allungano fino alla Hyper Pak."""
    lungo = (5, 9, 13, 15)[g]
    x = (4, 6, 8, 9)[g]
    n = (3, 6, 6, 6)[g]
    m = ("ferro", "acciaio", "argento", "platino")[g]
    with ic.cosa(0, 0) as s:
        for i in range(n):
            y = -12.5 + i * 5 if n == 6 else -10 + i * 10
            s.curva([(x - 2, y), (x - lungo * 0.55, y), (x - lungo - 2, y * 0.62)], 3 if n == 6 else 4, m, t=0.6 if g == 0 else 0)
        X = x - lungo - 3
        s.r(X - 3, -10.5, 5, 21, m, b=2, rad=2, t=0.6 if g == 0 else 0)
        s.e(X - 1, 0, (4, 4.4, 5, 5.6)[g], mat="ottone" if g < 3 else "oro", b=2.4)
        if g < 2:
            s.e(X - 1, 0, 1.8, mat=NERO, s=0)
        else:
            for u in (-1, 1):
                for v in (-1, 1):
                    s.e(X - 1 + u * 1.9, v * 1.9, 1.2, mat=NERO, s=0)
        s.r(x - 2, -15.4, 8, 31, "rosso", b=2.4, rad=1.4), s.r(x + 0.4, -13.4, 3, 27, "rosso", b=1.4, t=1, s=1)
        for i in range(6):
            s.r(x + 6, -13.6 + i * 5, 2.6, 2.4, "bianco", b=1)
        for y in (-8, 0, 8):
            s.d(x + 1.4, y, MAT["argento"][5], 1, 1)


def imperial_km(ic, g):
    """Il transatlantico: fascia bianca, bandierine da auto di stato, il tappeto rosso e l'aquila."""
    terra(ic)
    if g == 3:
        with ic.cosa(dentro=ic.dentro) as s:
            s.p([(-24, 14), (24, 14), (24, 20), (-24, 20)], "rosso", b=1), s.r(-24, 15, 48, 1, "oro", s=0)
        with ic.cosa(-1, -9) as s:
            s.piena([(0, -1), (-4, -3), (-10, -7), (-15, -6), (-11, -2), (-8, 1), (-3, 3), (0, 6), (3, 3), (8, 1), (11, -2), (15, -6), (10, -7), (4, -3)], "oro", b=2), s.e(0, -3.4, 2.2, mat="oro"), s.d(1.6, -3.6, AMBRA, 2, 1)
    if g == 1:
        with ic.cosa(ombra=False) as s:
            for x, y in ((-20, -10), (-21, -6)):
                s.l(x, y, x + 9, y, 1.2, BIANCO)
    with ic.cosa(0, 14 if g < 3 else 15, 0.98) as s:
        imperial(s, ("sabbia", "granata", "nero", "nero")[g], ("sabbia", "bianco", "nero", "bianco")[g], g >= 1, g >= 2)


def imperial_poltrona(ic, g):
    """La poltrona girevole trapuntata; il poggiapiedi, il lampadario, la corona."""
    if g >= 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(0, 16, 19, 4, c(LUCI, 2) if g < 3 else c(LUCI, 3), s=0), s.metti(s.M_a(0, 16, 16.4, 0, 360, 1) & (np.abs(s.V - 16) < 3), AMBRA, s=0)
    mat = ("petrolio", "blu", "rosso", "viola")[g]
    with ic.cosa(-1 if g < 2 else -4, 0) as s:
        s.r(-1.4, 10, 2.8, 4, "argento", b=1), s.e(0, 14.4, 7, 1.8, "argento", b=1.2)
        s.r(-9, -15, 18, 21, mat, b=3, rad=4)
        for y in range(3):
            for x in range(3 - y % 2):
                s.d(-5.4 + x * 5 + (y % 2) * 2.5, -11 + y * 5, MAT["oro" if g == 3 else mat][6 if g < 3 else 5]), s.d(-4.4 + x * 5 + (y % 2) * 2.5, -10 + y * 5, MAT[mat][1])
        s.r(-9, 2, 18, 7, mat, b=2.4, rad=2, t=0.6)
        s.r(-12.6, -3, 5, 13, mat, b=2.2, rad=2.2), s.r(7.6, -3, 5, 13, mat, b=2.2, rad=2.2), s.r(-12, -3.6, 4, 2, "argento" if g < 3 else "oro", b=1, rad=1), s.r(8.2, -3.6, 4, 2, "argento" if g < 3 else "oro", b=1, rad=1)
        if g == 3:
            corona(s, 0, 2, 11, 7)
    if g >= 2:
        with ic.cosa(14, 2) as s:
            s.r(-0.8, -10, 1.6, 23, "ottone", b=1), s.e(0, 13.4, 3.4, 1.4, "ottone"), s.p([(-3, -16), (3, -16), (5.4, -9), (-5.4, -9)], "giallo", b=2), s.d(-1, -9, CREMA, 2, 1)
    if g == 1:
        with ic.cosa(12.4, 11) as s:
            s.r(-5, -3, 10, 5, mat, b=2, rad=1.6), s.r(-4, 2, 1.6, 3, "argento", b=1), s.r(2.6, 2, 1.6, 3, "argento", b=1)


def corvette_sebring(ic, g):
    """La Sting Ray: poi il numero, i fari nella notte, la bandiera a scacchi."""
    terra(ic)
    if g == 3:
        with ic.cosa(-14, 14) as s:
            bandiera(s, 0, 0, 15, 10, 29, 1.4)
    with ic.cosa(-1 if g < 2 else -5, 14, 1.02 if g < 2 else 0.9) as s:
        corvette(s, ("argento", "argento", "rosso", "blu")[g], (None, "3", "2", "7")[g], g >= 2)


def corvette_razza(ic, g):
    """Una razza che nuota: cresce, le spunta il pungiglione, prende le macchie."""
    k = (0.72, 0.86, 0.98, 1.08)[g]
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        for x, y in ((-14, 9), (13, -10), (-12, -11), (15, 6))[: 2 + g]:
            s.mappa(x - 2, y - 2, ".##./#..#/#..#/.##.", {"#": c(MARE, 10)})
    with ic.cosa(1, -2, k, rot=28) as s:
        s.curva([(0, 8), (1.6, 13), (-2, 17), (0.6, 22)], 1.8, ("sabbia", "turchese", "blu", "viola")[g])
        if g >= 1:
            s.p([(-0.4, 11), (4.6, 14.6), (1.2, 14.6)], "osso" if g < 2 else "rosso", b=1)
        s.piena([(0, -13), (5, -9.4), (12, -5.6), (18, 1), (11, 3), (5, 8.4), (0, 10), (-5, 8.4), (-11, 3), (-18, 1), (-12, -5.6), (-5, -9.4)], ("sabbia", "turchese", "blu", "viola")[g], b=5)
        s.piena([(0, -9), (3, -5), (2.4, 4), (0, 8), (-2.4, 4), (-3, -5)], ("sabbia", "turchese", "blu", "viola")[g], b=2, t=1, s=0)
        s.d(-4, -8, NERO, 2, 2), s.d(3, -8, NERO, 2, 2), s.d(-4, -8, BIANCO), s.d(3, -8, BIANCO)
        if g >= 2:
            for x, y in ((-9, -2), (9, -2), (-6, 3), (6, 3), (-13, 0.6), (13, 0.6)):
                s.d(x, y, ACQUA if g == 2 else SABBIA, 2, 2)


def mustang_lemans(ic, g):
    """La fastback: bianca, con le strisce, con i fari nella notte, sotto l'orologio delle ventiquattr'ore."""
    terra(ic)
    if g == 3:
        with ic.cosa(-9, -9) as s:
            s.e(0, 0, 7.4, mat="oro", b=2), s.e(0, 0, 5.4, mat=AVORIO)
            for a in range(0, 360, 90):
                s.d(*[v - 0.5 for v in giro(0, 0, 4.4, a)], NERO)
            s.l(0, 0, 0, -4, 1.2, NERO, s=0), s.l(0, 0, 2.8, 1.4, 1.2, ROSSO, s=0)
        with ic.cosa(9, -6) as s:
            s.t(-3, 0, "24", AVORIO, 2)
    with ic.cosa(-1 if g < 2 else -5, 14, 1.02 if g < 2 else 0.9) as s:
        mustang(s, "rosso" if g == 0 else "bianco", g >= 1, (None, None, "5", "5")[g], g >= 2)


def mustang_cobra(ic, g):
    """L'uovo si schiude, il serpentello cresce, apre il cappuccio, morde."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            s.piena([(-3, -6), (-5.4, -11), (-3, -15), (2, -15.4), (5, -12), (3, -8), (3, -2)], "verde", b=2.6), s.d(-2, -13, NERO, 2, 2), s.d(-2, -13, BIANCO), s.l(5, -11.6, 9, -12.6, 1, ROSSO)
        with ic.cosa(0, 3) as s:
            s.piena([(-10, 0), (-9, -4), (-5, -2), (-2, -6), (2, -2), (6, -5), (9, -3), (10, 2), (7, 10), (0, 13), (-7, 10)], "osso", b=5), s.via([(3, 2), (5, 5), (3, 8)], 1, MAT["osso"][1], s=0)
        return
    with ic.cosa(0, 1) as s:
        s.e(0, 13, 13, 4.4, "verde", b=3), s.e(0, 9, 10, 3.8, "verde", b=3), s.e(0, 5.6, 6.6, 3, "verde", b=2.6)
        if g == 1:
            s.curva([(3, 5), (6, 0), (2, -4), (-1, -8), (1, -12)], 4.4, "verde"), s.e(1, -13, 4.2, 3.4, "verde", b=2.4)
            s.d(-1, -14, NERO, 1, 2), s.d(3, -14, NERO, 1, 2), s.via([(1, -10), (1, -7.6)], 1, ROSSO, s=0)
            return
        s.piena([(-3, 6), (-5, 0), (-11, -6), (-9.6, -14), (0, -18), (9.6, -14), (11, -6), (5, 0), (3, 6)], "verde", b=3.4)
        s.piena([(-2, 6), (-3, -2), (-4.4, -9), (0, -12), (4.4, -9), (3, -2), (2, 6)], "giallo", b=2.4)
        for i in range(4):
            s.r(-2.6, -5 + i * 2.8, 5.2, 0.9, MAT["giallo"][1], s=0)
        s.e(-7.4, -9.4, 1.6, 2.4, ROSSO), s.e(7.4, -9.4, 1.6, 2.4, ROSSO)
        s.piena([(0, -17.6), (5, -15), (4.4, -10), (0, -7.6), (-4.4, -10), (-5, -15)], "verde", b=2.6, t=0.8)
        s.d(-4, -14, AMBRA, 2, 2), s.d(2, -14, AMBRA, 2, 2), s.d(-3, -14, NERO, 1, 2), s.d(2, -14, NERO, 1, 2)
        if g == 3:
            s.e(0, -8.4, 3.4, 3, c(LUCI, 1)), s.d(-3, -10, BIANCO, 1, 3), s.d(2, -10, BIANCO, 1, 3)
        s.via([(0, -7), (0, -4), (-1.6, -2.4)], 1, ROSSO, s=0), s.via([(0, -4), (1.6, -2.4)], 1, ROSSO, s=0)


def daytona_velocita(ic, g):
    """Il cuneo e l'ala: poi le strisce d'aria, la curva sopraelevata, la fiammata."""
    terra(ic)
    if g >= 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-24, 13), (24, 13), (24, -4), (10, 2), (-24, 7)], c(ASFALTO, 6), s=0), s.p([(-24, 5.4), (10, 0.4), (24, -5.6), (24, -8), (10, -2), (-24, 3)], c(NEUTRO, 12), s=0)
            for i in range(-24, 24, 8):
                y = 4.2 - max(0, i + 24) * 0.147 - max(0, i - 10) * 0.28
                s.r(i, y - 1, 4, 2.6, ROSSO, s=0)
    if g >= 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, y, w in ((-22, -9, 9), (4, -13, 12), (12, -5, 9), (-6, -11, 8))[: g + 1]:
                s.l(x, y, x + w, y, 1.2, BIANCO)
    if g == 3:
        with ic.cosa(-20, 9, rot=-90, ombra=False, dentro=ic.dentro) as s:
            fiamma(s, 0, 2, 8, 13)
    with ic.cosa(1 if g == 3 else 0, 14, 0.96) as s:
        daytona(s, ("arancio", "blu", "rosso", "arancio")[g], numero=(None, None, "88", "71")[g])


def daytona_ala(ic, g):
    """La coda della Daytona con l'ala sopra il lunotto: il vento, i panni stesi, la misura, le duecento miglia."""
    terra(ic, 15)
    if g != 1:
        with ic.cosa(ombra=False) as s:
            for x, y, w in (((-19, -8, 7), (13, -5, 6)), (), ((-19, -4, 6), (14, -8, 5)), ((-21, -8, 8), (13, -10, 8), (-20, 0, 6), (15, -1, 6)))[g]:
                s.l(x, y, x + w, y, 1.2, BIANCO)
    mat = ("arancio", "blu", "arancio", "rosso")[g]
    with ic.cosa(0, 2) as s:
        s.r(-13.6, 9, 5, 7, "gomma", b=1.4, rad=1), s.r(8.6, 9, 5, 7, "gomma", b=1.4, rad=1)
        s.p([(-10, 2), (-7, -6), (7, -6), (10, 2)], mat, b=2), s.p([(-7.6, 1), (-5.4, -4.4), (5.4, -4.4), (7.6, 1)], "vetro", b=1.4)
        s.p([(-16, 12), (-16, 5), (-14, 1.6), (14, 1.6), (16, 5), (16, 12)], mat, b=2.6)
        s.r(-13, 5, 26, 4, "nero", b=1), s.r(-12, 6, 9, 2, ROSSO, s=0), s.r(3, 6, 9, 2, ROSSO, s=0), s.d(-12, 6, CORALLO, 3, 1), s.d(3, 6, CORALLO, 3, 1)
        s.r(-15, 10, 30, 2.6, "argento", b=1.2)
        s.p([(-15.4, 3), (-14.4, -13), (-11.6, -13), (-10.4, 3)], "nero", b=1.6, t=1.2), s.p([(15.4, 3), (14.4, -13), (11.6, -13), (10.4, 3)], "nero", b=1.6, t=1.2)
        s.r(-16.6, -16, 33.2, 4, "nero", b=1.6, rad=1, t=1.4)
    if g == 1:
        with ic.cosa(0, 2) as s:
            s.p([(-9, -11.4), (-2.4, -11.4), (-2, -3), (-5, -4), (-9, -2.4)], "bianco", b=1.4), s.p([(1, -11.4), (7.4, -11.4), (7.2, 1), (5, 1), (4.4, -6), (3.6, 1), (1.4, 1)], "turchese", b=1.4)
            for x in (-8, -4, 2, 6):
                s.d(x, -13, AMBRA, 1, 3)
    if g == 2:
        with ic.cosa(0, 2) as s:
            s.r(-0.6, -11, 1.4, 11, AVORIO), s.p([(0, -12), (-2.8, -8.6), (2.8, -8.6)], AVORIO, s=0), s.p([(0, 1), (-2.8, -2.4), (2.8, -2.4)], AVORIO, s=0)
            s.r(-5, -8.6, 10, 6.6, NERO), s.t(0, -5.4, "58", AMBRA)
    if g == 3:
        with ic.cosa(0, 2) as s:
            s.r(-7, -11, 14, 8, NERO), s.t(0, -7, "200", AMBRA)
        luccica(ic, -16, -13), luccica(ic, 16, -12, 1)


# ---------------------------------------------------------------- Deuce Coupe

def deuce_km(ic, g):
    """Primer grigio, nero con il filetto, le fiamme, il rosso candy da copertina."""
    terra(ic)
    if g == 3:
        with ic.cosa(0, -8, ombra=False) as s:
            s.p(stellato(0, 0, 15, 5.4, 8), c(PAGLIA, 9), s=0), s.p(stellato(0, 0, 9, 4, 8), c(PAGLIA, 13), s=0)
    if g == 2:
        with ic.cosa(-19, 11, ombra=False) as s:
            fumo_a_sbuffi(s, [(0, 0, 3.4), (-3, -2, 2.6), (2, -3, 2.4)])
    with ic.cosa(0, 14, 1.06, rot=0 if g < 2 else -3) as s:
        deuce(s, ("grigio", "nero", "nero", "granata")[g], g == 2, g in (1, 3), "carta" if g == 3 else None)


def deuce_carburatori(ic, g):
    """Gli Stromberg sul collettore: uno, due, tre, quattro."""
    n = g + 1
    with ic.cosa(0, 3) as s:
        larga = (8, 12, 17, 20)[g]
        s.p([(-larga, 11), (larga, 11), (larga - 2, 6), (-larga + 2, 6)], "argento", b=1.6)
        for i in range(int(larga * 2 / 4) - 1):
            s.r(-larga + 3 + i * 4, 7, 1, 3.4, MAT["argento"][1], s=0)
        passo, k = (0, 14, 11.6, 9.6)[g], (1.36, 1.1, 0.92, 0.76)[g]
        for i in range(n):
            x = (i - (n - 1) / 2) * passo
            s.r(x - 5 * k, 6 - 3 * k, 10 * k, 3 * k, "ferro", b=1)
            s.p([(x - 4 * k, 6 - 3 * k), (x + 4 * k, 6 - 3 * k), (x + 4 * k, 6 - 10 * k), (x - 4 * k, 6 - 10 * k)], "ottone", b=1.6), s.p([(x - 3 * k, 6 - 10 * k), (x + 3 * k, 6 - 10 * k), (x + 5.4 * k, 6 - 17 * k), (x - 5.4 * k, 6 - 17 * k)], "oro" if g == 3 else "ottone", b=2)
            s.e(x, 6 - 17 * k, 5.4 * k, 1.7 * k, "argento", b=1), s.e(x, 6 - 17 * k, 3.8 * k, 0.9 * k, NERO, s=0)
            if g < 2:
                s.t(x + 0.4, 6 - 6.4 * k, "97", NERO)
        if g:
            s.via([(-(n - 1) / 2 * passo, 6 - 4.6 * k), ((n - 1) / 2 * passo, 6 - 4.6 * k)], 1, "rame", s=0)
    if g == 3:
        with ic.cosa(0, -10, ombra=False) as s:
            for i in range(4):
                fiamma(s, (i - 1.5) * 9.6, 2.4, 6, 7 + (i in (1, 2)) * 2)


def deuce_tutti(ic):
    """Il numero 32 contro tre caschi segnati."""
    ic.alone(0, -6, 14)
    with ic.cosa(0, -5) as s:
        s.r(-14, -9, 28, 15, "giallo", b=1.6, rad=2), s.r(-12, -7, 24, 11, "nero", b=1, rad=1), s.t(0.5, -1, "32", c(PAGLIA, 13), 2)
    for i, m in enumerate(("rosso", "blu", "bianco")):
        with ic.cosa(-11 + i * 11, 10) as s:
            s.piena([(-4.4, 3), (-4.4, -1), (-2.6, -4), (1, -4.6), (4, -2.6), (4.6, 1), (4, 3)], m, b=3), s.p([(0.4, -1.6), (4.6, -1.2), (4.4, 1), (0.4, 1)], "vetro", b=1)
            s.l(-3.6, -3, 3.4, 4, 1.2, AMBRA, s=0), s.l(3.4, -3, -3.6, 4, 1.2, AMBRA, s=0)


def deuce_dora(ic):
    """Due calandre del '32, una di fronte all'altra."""
    for v, m, fari in ((-1, "nero", "ottone"), (1, "blu", "argento")):
        with ic.cosa(v * 9, 0, rot=v * -5) as s:
            s.piena([(-6.4, 12), (-7, -6), (-5, -11.4), (0, -13), (5, -11.4), (7, -6), (6.4, 12)], m, b=2), s.piena([(-4.8, 10.4), (-5.4, -5.4), (-3.4, -9), (0, -10), (3.4, -9), (5.4, -5.4), (4.8, 10.4)], "ferro", b=1)
            for i in range(-2, 3):
                s.l(i * 1.9, -7.4 + abs(i) * 0.8, i * 1.8, 9.6, 1, MAT["argento"][4], s=0)
            s.r(-1.4, -12, 3, 2, "rosso", b=1), s.e(-v * 0 - 8, -1, 2.8, mat=fari), s.e(8, -1, 2.8, mat=fari), s.e(-8, -1, 1.4, mat=c(LUCI, 14), s=0), s.e(8, -1, 1.4, mat=c(LUCI, 14), s=0)
    with ic.cosa(0, -13, ombra=False) as s:
        s.p([(2, -5), (-3, 2), (-0.4, 2), (-2, 7), (4, -0.6), (1, -0.6)], AMBRA)


# ---------------------------------------------------------------- Bel Air 1955

def belair_km(ic, g):
    """Due tinte per la domenica, il picnic sul tetto, il rosso e avorio, e infine il muso per aria."""
    terra(ic)
    if g == 1:
        with ic.cosa(-1, -2) as s:
            s.r(-6, -4, 7, 5, "cuoio", b=1.4), s.r(2, -2, 5, 3, "bianco", b=1), s.r(2, -1, 5, 1, ROSSO, s=0), s.via([(-8, 1), (8, 1)], 1, "argento", s=0)
    if g == 3:
        with ic.cosa(-19, 12, ombra=False) as s:
            fumo_a_sbuffi(s, [(0, 0, 4), (-3, -3, 3.4), (4, -1, 3), (0, -5, 2.6)])
    with ic.cosa(0, 14 if g < 3 else 13, 1.0, rot=0 if g < 3 else -9) as s:
        belair(s, ("turchese", "salvia", "rosso", "nero")[g], ("carta", "carta", "carta", "nero")[g], g == 3)
        if g == 3:
            s.r(6, -14.4, 6, 3.4, "argento", b=1.2), s.d(11, -14, NERO, 1, 2), s.t(-1.6, -5, "55", c(PAGLIA, 13))


def belair_calda(ic, g):
    """La V cromata del 265 che si scalda: tiepida, calda, rovente, incandescente."""
    ic.alone(0, -2, (9, 12, 15, 18)[g])
    if g:
        with ic.cosa(0, 0, ombra=False, dentro=ic.dentro) as s:
            for i, x in enumerate((-9, 0, 9, -15, 15)[: (0, 3, 5, 5)[g]]):
                fiamma(s, x, 6, (0, 9, 10, 12)[g], (0, 11, 17, 24)[g] - abs(x) * 0.5)
    with ic.cosa(0, 2) as s:
        m = ("argento", "argento", "ottone", "oro")[g]
        s.p([(-15.4, -10), (-9, -10), (0, 5), (9, -10), (15.4, -10), (3, 12), (-3, 12)], m, b=2)
        s.p([(-13, -8.8), (-9.8, -8.8), (0, 7.6), (9.8, -8.8), (13, -8.8), (1.6, 10.6), (-1.6, 10.6)], (c(MARE, 5), c(LUCI, 2), c(LUCI, 4), c(PAGLIA, 14))[g], s=0)
        if g == 3:
            s.l(-11, -8, -1, 9, 1, BIANCO, s=0), s.l(11, -8, 1, 9, 1, BIANCO, s=0)
    if g == 0:
        with ic.cosa(ombra=False) as s:
            for x in (-6, 0, 6):
                s.curva([(x, -6), (x - 1.6, -9), (x + 1.6, -12), (x, -15)], 1, c(NEUTRO, 11))
    if g == 3:
        luccica(ic, -14, -11, 1), luccica(ic, 14, -11, 1)


def belair_serie(ic):
    """L'etichetta di fabbrica sul finestrino e lo stabilimento dietro."""
    with ic.cosa(0, 5, dentro=ic.dentro) as s:
        s.p([(-19, 8), (-19, -6), (-13, -11), (-13, -6), (-7, -11), (-7, -6), (-1, -11), (-1, 8)], "granata", b=1.4)
        for x in (-17, -11, -5):
            s.r(x, -2, 3, 3, AMBRA, s=0), s.r(x, 3, 3, 3, AMBRA, s=0)
        s.r(-18, -19, 3, 12, "granata", b=1), s.nuvola([(-15, -20, 3), (-11, -21, 3.6), (-7, -20, 2.4)], "nuvola", b=3)
    with ic.cosa(7, 0, rot=5) as s:
        s.r(-8, -13, 16, 26, "carta", b=1.2), s.r(-8, -13, 16, 5, "blu", b=1), s.t(0, -10.4, "55", BIANCO)
        for y in (-5, -2, 1):
            s.r(-6, y, 7, 1, c(NEUTRO, 6), s=0), s.r(3, y, 3, 1, c(LUCI, 3), s=0)
        s.r(-6, 5, 12, 5.6, "turchese", b=1), s.t(0, 7.8, "265", NERO)


def belair_famiglia(ic):
    """Due V, nonno e nipote: 265 e 327."""
    for x, y, k, m, n, p in ((-7, -3, 1.0, "oro", "265", "turchese"), (9, 5, 0.72, "argento", "327", "rosso")):
        with ic.cosa(x, y, k) as s:
            s.p([(-13, -11), (-7.6, -11), (0, 4), (7.6, -11), (13, -11), (2.6, 11), (-2.6, 11)], m, b=2), s.p([(-6, -12.6), (6, -12.6), (4.6, -5), (0, -1.6), (-4.6, -5)], p, b=1.6)
            s.d(-1, -11, BIANCO, 2, 5), s.d(-3, -9, BIANCO, 6, 1)
        with ic.cosa(x, y + 13.6 * k) as s:
            s.r(-7, -3.4, 14, 7, "nero", b=1, rad=1), s.t(0.4, 0, n, c(PAGLIA, 13))


# ---------------------------------------------------------------- Impala 1958

def impala_km(ic, g):
    """Il giro lento: alta, più bassa, con la pancia a terra, e le scintille sotto."""
    terra(ic)
    if g >= 2:
        with ic.cosa(0, -9) as s:
            for x in (-14, 0, 14):          # i lampioni del viale
                s.r(x - 0.6, 0, 1.2, 14, "ferro", b=1, s=0), s.e(x, -1, 2.4, mat="giallo", b=1.4)
    with ic.cosa(0, 14, 0.94) as s:
        impala58(s, ("turchese", "sabbia", "granata", "viola")[g], ("bianco", "bianco", "carta", "bianco")[g], (0, 1.6, 3, 3.4)[g])
    if g == 3:
        with ic.cosa(-14, 14, ombra=False) as s:
            for x, y in ((-6, -1), (-4, -3), (-2, 0), (-8, -4), (0, -2)):
                s.d(x, y, CREMA if y % 2 else AMBRA, 2, 1)


def impala_salto(ic, g):
    """L'antilope: al trotto, al galoppo, in volo, sopra la luna."""
    if g == 3:
        ic.alone(0, 5, 15)
        with ic.cosa(1, 9, ombra=False, dentro=ic.dentro) as s:
            s.e(0, 0, 9, mat="osso", b=4), s.e(-3, -2, 2, mat=MAT["osso"][2], s=0), s.e(3, 3, 1.6, mat=MAT["osso"][2], s=0)
    else:
        with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 13, 48, 12, "sabbia", b=1, s=0)
            for x in (-16, -7, 5, 14):
                s.via([(x, 14), (x - 1, 11)], 1, VERDE_VIVO, s=0), s.via([(x, 14), (x + 1.4, 11.6)], 1, VERDE_VIVO, s=0)
    y, a = (3, 1, -3, -5)[g], (0, -6, -16, -20)[g]
    with ic.cosa(-1, y, 1.0, rot=a) as s:
        m = ("cuoio", "cuoio", "ottone", "oro")[g]
        aperte = g > 0
        s.via([(-8, 0), (-12, 4), (-15, 3) if aperte else (-9, 11)], 2, m), s.via([(-7, 1), (-9, 6), (-13, 8) if aperte else (-5, 11)], 2, m), s.via([(5, 1), (9, 4), (14, 1) if aperte else (5, 11)], 2, m), s.via([(4, 1), (7, 6), (12, 6) if aperte else (8, 11)], 2, m)
        s.piena([(-9.6, -1.6), (-7, -4.4), (0, -4), (5, -5), (7, -2), (4, 1.6), (-3, 1.6), (-8, 2.4)], m, b=3), s.p([(-5, 1.8), (2, 1.6), (0, 3), (-4, 3)], "carta", b=1, s=0)
        s.p([(3.4, -3), (7, -11), (9.6, -10), (7.4, -1)], m, b=2), s.piena([(6.4, -10), (8.6, -12.6), (11, -11.6), (14, -8.4), (11.6, -8), (8, -8.6)], m, b=1.6), s.d(10, -11, NERO)
        s.curva([(8, -12), (5, -15), (6.4, -18), (4, -21)], 1.6, "nero"), s.curva([(9.4, -12), (8, -15), (10, -18), (8, -21)], 1.6, "nero")
        s.via([(-9.4, -2), (-11, -4.4)], 1.6, "bianco")


def impala_tre(ic):
    """Il Tri-Power con le bocche spalancate."""
    ic.alone(0, -6, 16)
    with ic.cosa(0, 9, 1.06) as s:
        tre_carburatori(s, 0, 0, aperte=True)
        s.p([(-19, 7), (19, 7), (16, 0), (-16, 0)], "arancio", b=2), s.t(0.4, 3.8, "348", BIANCO)
    with ic.cosa(ombra=False) as s:
        for x in (-11, 0, 11):
            freccia(s, [(x + (2 if x < 0 else -2 if x else 0), -16), (x, -12), (x, -8)], 1.8, "turchese", 3)


def impala_fanali(ic):
    """La coda della '58 al buio: tre fanali per parte, quello in mezzo è la retromarcia, e chi guarda è rimasto indietro."""
    with ic.cosa(0, 0, dentro=ic.dentro) as s:
        s.p([(-11, -8), (-7, -14), (7, -14), (11, -8)], "nero", b=2), s.p([(-8.4, -8.4), (-5.6, -12), (5.6, -12), (8.4, -8.4)], "vetro", b=1)
        s.piena([(-19, 8), (-20, -1), (-17, -7), (-9, -8), (0, -6.6), (9, -8), (17, -7), (20, -1), (19, 8)], "notte", b=3)
        s.r(-19.4, 5, 38.8, 4, "argento", b=1.6, rad=1.4), s.r(-5, 1, 10, 4, "bianco", b=1), s.t(0.4, 3, "58", c(MARE, 2))
        for v in (-1, 1):
            s.r(v * 11.6 - 7.4, -4, 14.8, 6.2, "nero", b=1, rad=2.4)
            for i in (-1, 0, 1):
                s.e(v * 11.6 + i * 4.3, -0.9, 2.1, mat=ROSSO if i else c(CROMO, 9), s=0), s.d(v * 11.6 + i * 4.3 - 1, -1.9, CORALLO if i else c(CROMO, 13), 2, 2), s.d(v * 11.6 + i * 4.3 - 1, -1.9, CREMA)
        s.r(-15, 9, 5, 4.6, "gomma", b=1), s.r(10, 9, 5, 4.6, "gomma", b=1)
    ic.alone(-11, 0, 8), ic.alone(11, 0, 8)


# ---------------------------------------------------------------- Belvedere 1958

def belvedere_km(ic, g):
    """La freccia dorata sul fianco: la strada, il vento, il numero, il futuro in arrivo."""
    terra(ic)
    if g == 1:
        with ic.cosa(ombra=False) as s:
            for x, y in ((-21, -12), (-22, -7)):
                s.l(x, y, x + 8, y, 1.2, BIANCO)
    if g == 3:
        with ic.cosa(7, -9, rot=20) as s:          # il razzo che le sta sopra la testa
            s.piena([(0, -9), (3, -4), (3, 4), (-3, 4), (-3, -4)], "argento", b=2), s.e(0, -2, 1.4, mat="vetro"), s.p([(-3, 1), (-6, 6), (-3, 4)], "rosso", b=1), s.p([(3, 1), (6, 6), (3, 4)], "rosso", b=1), s.piena([(-2, 4.4), (0, 10), (2, 4.4)], AMBRA, s=0)
    with ic.cosa(0, 14, 1.0) as s:
        belvedere(s, ("sabbia", "salvia", "blu", "nero")[g], ("carta", "bianco", "bianco", "carta")[g], "8" if g == 2 else None)


def belvedere_pinna(ic, g):
    """La pinna che taglia l'acqua: un pesce rosso, un delfino, uno squalo, un razzo."""
    with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 7, 48, 18, c(CIPRESSO, 5), s=0)
        for i in range(4):
            s.r(-18 + i * 9 + (i % 2) * 3, 10 + i * 3, 8, 1, c(CIPRESSO, 9), s=0), s.r(8 - i * 8, 12 + i * 2, 6, 1, c(CIPRESSO, 9), s=0)
    if g == 0:
        with ic.cosa(0, 1) as s:
            s.piena([(-9, -1), (-4, -7), (4, -7.4), (10, -2), (8, 3), (2, 6), (-5, 4)], "arancio", b=4), s.p([(-7, 0), (-15, -7), (-13, 0), (-15, 7)], "arancio", b=2), s.p([(-3, -6), (0, -11), (4, -7)], "giallo", b=1.4), s.p([(0, 2), (-3, 7), (3, 4)], "giallo", b=1)
            s.e(6, -2.6, 1.6, mat=BIANCO), s.d(6, -3, NERO), s.d(12, -8, ACQUA, 2, 2), s.d(14, -12, ACQUA)
    elif g == 1:
        with ic.cosa(0, 0) as s:
            s.piena([(-15, 9), (-11, 0), (-4, -7), (4, -9), (10, -6), (16, -4), (12, -1), (7, 0), (0, 2), (-7, 6), (-11, 12)], "acqua", b=4), s.p([(-5, -6), (-4, -14), (2, -8.4)], "acqua", b=2), s.p([(2, 0), (0, 7), (6, 0)], "acqua", b=1.4), s.p([(-13, 8), (-19, 7), (-16, 11), (-17, 16), (-11, 11)], "acqua", b=1.6)
            s.piena([(4, -2), (12, -3), (6, 0.4), (-2, 3)], "bianco", b=1, s=0), s.d(9, -5, NERO)
    elif g == 2:
        with ic.cosa(0, 7) as s:
            s.piena([(-12, 2), (-7, -8), (2, -17), (7, -19), (6, -10), (8, -2), (13, 2)], "ferro", b=4), s.via([(0, -12), (-6, -4)], 1, MAT["ferro"][6], s=0)
        with ic.cosa(0, 9, ombra=False) as s:
            for x, w in ((-15, 5), (13, 6), (-2, 9)):
                s.e(x, 0 if x else 1, w, 1.3, "bianco", b=1)
    else:
        with ic.cosa(1, 6, rot=0) as s:
            s.p([(-15, 3), (-13, -15), (-8, -15), (12, -1), (14, 3)], "rosso", b=3), s.via([(-10.6, -12), (9, 0)], 1.2, "argento"), s.r(-15.4, -13, 2.6, 13, "argento", b=1)
            for i in range(3):
                s.e(-14.6, -10.6 + i * 4, 1.6, mat="rosso")
        with ic.cosa(-14, -1, ombra=False, dentro=ic.dentro) as s:
            for y in (-4, 0, 4):
                s.p([(0, y - 1.6), (-8, y), (0, y + 1.6)], AMBRA), s.p([(0, y - 0.8), (-4, y), (0, y + 0.8)], CREMA, s=0)
        with ic.cosa(0, 9, ombra=False) as s:
            s.e(0, 0, 16, 1.6, "bianco", b=1)


def belvedere_cavallo(ic):
    """Il coperchio dorato del 350: un cavallo per ogni pollice cubo."""
    ic.alone(0, 0, 17)
    with ic.cosa(0, 7) as s:
        s.r(-15, 0, 30, 6, "ferro", b=1.4)
        for x in (-7, 7):
            s.r(x - 4.4, -5, 8.8, 6, "ottone", b=1.4)
        s.piena([(-17, -8), (-14, -12), (14, -12), (17, -8), (14, -5), (-14, -5)], "oro", b=3), s.r(-16, -9, 32, 1.4, c(LUCI, 2), s=0)
        for x in (-7, 7):
            s.r(x - 1, -14, 2, 2.4, "argento", b=1)
    with ic.cosa(0, -9) as s:
        s.piena([(-6, 4), (-5.4, -2), (-2, -7), (0, -10), (1.6, -7.4), (6, -4), (7.4, -0.6), (5, 1), (1.4, -0.6), (3, 4)], "mogano", b=3), s.piena([(-6.4, 3), (-7, -2), (-3, -8), (-1, -8.4), (-3.4, -3), (-3.6, 3)], "nero", b=1.6), s.d(2, -5, BIANCO), s.d(5, -2, NERO)


def belvedere_sorella(ic):
    """Due pinne della stessa matita: la grande dell'Imperial e la piccola della Plymouth."""
    with ic.cosa(-3, 6) as s:
        s.p([(-15, 8), (-14, -20), (-10, -20), (14, -2), (14, 8)], "notte", b=3), s.via([(-11, -17), (12, -1)], 1.2, "argento", s=0), s.e(-13.4, -13, 2.4, 4, "argento", b=1.4), s.e(-13.4, -13, 1.4, 2.6, "rosso", b=1)
    with ic.cosa(3, 11) as s:
        s.p([(-10, 5), (-9, -13), (-6, -12.6), (13, -1), (13, 5)], "sabbia", b=3), s.p([(-7, -6), (8, 0), (-7, 3)], "ottone", b=1, s=0), s.via([(-7, -6), (8, 0), (-7, 3)], 1, "argento", s=0), s.r(-10, -10, 2.4, 7, "rosso", b=1)
    with ic.cosa(8, -11, rot=-32) as s:
        s.r(-7, -1.4, 11, 2.8, "giallo", b=1), s.p([(4, -1.4), (7.4, 0), (4, 1.4)], "carta", b=1), s.d(6, -0.4, NERO), s.r(-8.6, -1.4, 2, 2.8, "rosata", b=1)


# ---------------------------------------------------------------- GTO 1966

def gto_km(ic, g):
    """Comprata da finire: il primer, il motore, la vernice, l'ora della domenica."""
    terra(ic)
    if g == 1:
        with ic.cosa(ombra=False) as s:
            for x, y in ((-20, -8), (-21, -4)):
                s.l(x, y, x + 7, y, 1.2, BIANCO)
    if g == 3:
        with ic.cosa(-18, 12, ombra=False) as s:
            fumo_a_sbuffi(s, [(0, 0, 4), (-3, -3, 3), (4, -2, 3.4), (1, -5, 2.4)])
        with ic.cosa(13, 14) as s:
            bandiera(s, 0, 0, 13, 9, 29, 1.2, -1)
    with ic.cosa(0, 14, 1.0, rot=0 if g < 3 else -2) as s:
        gto(s, ("verde", "verde", "blu", "granata")[g], g == 0)


def gto_tigre(ic, g):
    """Gattino, tigrotto, tigre, denti a sciabola."""
    k = (0.76, 0.88, 1.0, 1.04)[g]
    with ic.cosa(0, 1, k) as s:
        m = ("arancio", "arancio", "arancio", "ottone")[g]
        for v in (-1, 1):
            s.e(v * 10, -11, 4.4, mat=m, b=2), s.e(v * 10, -10.6, 2.2, mat="rosata", b=1)
        s.piena([(-14, -3), (-11, -11), (0, -14), (11, -11), (14, -3), (12, 5), (7, 11), (0, 13), (-7, 11), (-12, 5)], m, b=5)
        s.piena([(-8, 5), (-3, 2), (0, 3), (3, 2), (8, 5), (6, 11), (0, 13), (-6, 11)], "bianco", b=3, s=0)
        for v in (-1, 1):
            if g:
                s.via([(v * 13.4, -3), (v * 8.6, -2)], 1.4, NERO, s=0), s.via([(v * 13, 2), (v * 9, 2)], 1.4, NERO, s=0), s.via([(v * 4, -13), (v * 3, -9)], 1.4, NERO, s=0)
            y = -3.6
            s.e(v * 5.4, y, 3, 2.4 if g > 1 else 3, BIANCO if g < 2 else AMBRA), s.d(v * 5.4 - 0.5, y - 1, NERO, 1 if g > 1 else 2, 3)
            if g > 1:
                s.l(v * 2.4, y - 1.6, v * 9, y - 4, 1.6, MAT[m][1], s=0)
            s.via([(v * 5, 7), (v * 13, 6)], 1, BIANCO, s=0)
        if g:
            s.via([(0, -13), (0, -8)], 1.4, NERO, s=0)
        s.p([(-2.6, 2), (2.6, 2), (0, 5)], "rosata" if g < 2 else "nero", b=1)
        if g == 0:
            s.via([(-3, 8), (0, 6.6), (3, 8)], 1, NERO, s=0)
        else:
            s.piena([(-5, 7), (0, 6.4), (5, 7), (3.6, 11.6), (0, 13), (-3.6, 11.6)], c(TERRA, 1), s=0), s.e(0, 11.4, 2.4, 1.2, CORALLO, s=0)
            for v in (-1, 1):
                s.p([(v * 4.6, 6.6), (v * 2.4, 6.6), (v * 3.6, (9.6, 9.6, 11, 17)[g])], BIANCO, s=1 if g == 3 else 0)


def gto_potenziale(ic):
    """Metà primer e metà vernice, con la pistola a spruzzo ancora in mano."""
    terra(ic, 12)
    with ic.cosa(1, 13, 0.94) as s:
        gto(s, "blu", True)
    with ic.cosa(6, -8) as s:
        s.p([(-7, -3), (6, -3), (6, 1), (-7, 1)], "argento", b=1.4), s.p([(3, 1), (7, 1), (8, 8), (4.6, 8)], "ferro", b=1.4), s.r(-3, -10, 7, 7, "blu", b=2, rad=1), s.r(-9, -2.4, 2.4, 2.8, "ottone", b=1), s.via([(1.6, 1), (1, 4)], 1.2, "ferro")
    with ic.cosa(ombra=False) as s:
        for x, y in ((-5, -9), (-8, -11), (-8, -7), (-11, -9), (-11, -5), (-12, -13), (-14, -8), (-14, -4), (-9, -3)):
            s.d(x, y, MAT["blu"][5], 1 + (x > -10), 1)


def gto_capra(ic):
    """La Capra al pascolo."""
    with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(4, 26, 26, 14, "bosco", b=4, s=0)
    with ic.cosa(0, 0, 1.06) as s:
        for v in (-1, 1):
            s.curva([(v * 3, -8), (v * 6, -14), (v * 11, -15), (v * 14, -11)], 3.4, "legno", s=1), s.p([(v * 5, -4), (v * 13, -3), (v * 9, 0)], "bianco", b=1.4)
        s.piena([(-6.4, -8), (0, -10), (6.4, -8), (6, 0), (3.6, 7), (0, 9), (-3.6, 7), (-6, 0)], "bianco", b=4), s.piena([(-2.6, 8), (0, 9), (2.6, 8), (1, 15), (0, 17), (-1, 14)], "nuvola", b=1.4)
        for v in (-1, 1):
            s.e(v * 3.6, -2.4, 1.6, mat=AMBRA), s.r(v * 3.6 - 1.4, -2.8, 2.8, 1, NERO, s=0), s.d(v * 1.4 - 0.5, 5, c(NUVOLE, 5))
        s.via([(-2, 7), (0, 7.6), (3, 6.6)], 1, c(NUVOLE, 5), s=0), s.via([(2.6, 6.8), (9, 5), (12, 7)], 1.2, VERDE_VIVO), s.e(12.4, 6, 1.8, mat="giallo", b=1)


# ---------------------------------------------------------------- Charger 1966

def charger_fari(ic, g):
    """Il muso tutto griglia: i fari girano su sé stessi, si aprono, si accendono, abbagliano."""
    terra(ic, 14)
    if g == 3:
        with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
            for v in (-1, 1):
                s.p([(v * 11, 0), (v * 30, -20), (v * 30, 18)], c(PAGLIA, 12), s=0), s.p([(v * 11, 0), (v * 2, -26), (v * 22, -26)], c(PAGLIA, 9), s=0)
    with ic.cosa(0, 2) as s:
        m = ("argento", "rosso", "blu", "nero")[g]
        s.p([(-11, -8), (-7.6, -14), (7.6, -14), (11, -8)], m, b=2), s.p([(-8.6, -8.4), (-6, -12.4), (6, -12.4), (8.6, -8.4)], "vetro", b=1)
        s.p([(-19, 7), (-19.6, -5), (-17, -8.6), (17, -8.6), (19.6, -5), (19, 7)], m, b=3), s.r(-18, -5, 36, 9, "argento", b=1.4, rad=1), s.r(-17, -4, 34, 7, "nero", b=1)
        for i in range(17):
            s.r(-16.4 + i * 2, -3.6, 1, 6.2, c(CROMO, 5), s=0)
        s.e(0, -0.6, 2, mat="rosso", b=1)
        for v in (-1, 1):
            for x in (7, 13):
                if g == 1:
                    s.e(v * x, -0.5, 1.5, 2.8, "bianco", b=1)
                elif g >= 2:
                    s.e(v * x, -0.5, 2.9, mat="argento", b=1), s.e(v * x, -0.5, 2, mat=c(NEUTRO, 11) if g == 2 else CREMA, s=0), s.d(v * x - 1, -1.6, BIANCO, 2 if g == 3 else 1, 1)
        s.r(-20, 4.6, 40, 3.4, "argento", b=1.6, rad=1.2), s.r(-15, 8, 5, 4.4, "gomma", b=1), s.r(10, 8, 5, 4.4, "gomma", b=1)
    if g == 3:
        ic.alone(-10, 1, 6), ic.alone(10, 1, 6), luccica(ic, -10, 1, 3), luccica(ic, 9, 1, 3)


def charger_elefante(ic, g):
    """L'Elefante: cucciolo, adulto, mammut, e infine con la corona arancione dell'Hemi."""
    m = ("ferro", "ferro", "mogano", "grigio")[g]
    k = (0.74, 0.92, 1.0, 1.0)[g]
    with ic.cosa(0, (3, 1, 1, 2)[g], k) as s:
        for v in (-1, 1):
            s.piena([(v * 6, -8), (v * 13, -12), (v * 19, -7), (v * 18, 2), (v * 13, 7), (v * 7, 3)] if g != 2 else [(v * 7, -6), (v * 13, -8), (v * 16, -3), (v * 14, 4), (v * 8, 3)], m, b=4), s.piena([(v * 8, -5), (v * 13, -8), (v * 16, -5), (v * 14.6, 1), (v * 10, 3)] if g != 2 else [(v * 9, -3), (v * 13, -4), (v * 12, 2)], "rosata" if g < 2 else "cuoio", b=2, s=0)
        s.piena([(-8, -9), (0, -14 if g != 2 else -17), (8, -9), (8.4, -1), (4.6, 5), (3.4, 5), (3.4, 11), (5.4, 14), (3, 16), (-2, 15), (-3.6, 11), (-3.6, 5), (-8, 0)], m, b=4)
        if g == 2:
            s.nuvola([(-4, -14, 3.6), (0, -16, 4), (4, -14, 3.6), (-6, -10, 2.8), (6, -10, 2.8)], "mogano", b=3, t=0.6)
        for i in range(3):
            s.l(-2.8, 6 + i * 2.6, 2.6, 6.4 + i * 2.6, 1, MAT[m][1], s=0)
        for v in (-1, 1):
            s.e(v * 4.8, -4, 1.5, mat=BIANCO), s.d(v * 4.8 - 0.5, -4.4, NERO)
            if g:
                s.curva([(v * 5.4, 2), (v * 8, 9), (v * (9 if g != 2 else 15), 11 if g != 2 else 11), (v * (13 if g != 2 else 17), 8 if g != 2 else 4)], 2.8 if g != 2 else 3.2, "carta", s=1)
        if g == 3:
            corona(s, 0, -11, 14, 8, "arancio", "blu")
    if g == 3:
        with ic.cosa(0, 13.4) as s:
            s.r(-8, -3.4, 16, 7, "arancio", b=1.2, rad=1), s.t(0.4, 0, "426", NERO)


def charger_poltrone(ic):
    """Quattro poltrone singole e la console lunga in mezzo, viste dall'alto."""
    with ic.cosa(0, 0) as s:
        s.r(-15, -17, 30, 34, "nero", b=2, rad=4), s.r(-13, -15, 26, 30, "granata", b=1.4, rad=3)
        for x in (-7.4, 7.4):
            for y in (-7, 8):
                s.r(x - 4.8, y - 5.6, 9.6, 11, "rosso", b=2.4, rad=2.4), s.r(x - 4.8, y + 2.4, 9.6, 3.6, "rosso", b=1.4, rad=1.6, t=0.8)
                for i in (-1, 1):
                    s.l(x + i * 1.6, y - 4, x + i * 1.6, y + 1.4, 1, MAT["rosso"][1], s=0)
        s.r(-1.6, -14, 3.2, 28, "argento", b=1), s.e(0, -8, 1.4, mat="nero", b=1), s.d(-0.5, -8.6, BIANCO), s.d(-0.5, 0, NERO, 1, 3), s.d(-0.5, 6, NERO, 1, 3)
        s.a(-7.4, -15.4, 4, 15, 165, 1.4, "legno")


def charger_ala(ic):
    """La Charger del '66 con il labbro sul baule, e l'ombra dell'ala che verrà."""
    terra(ic, 12)
    with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
        for p in ([(-19, 2), (-18, -14), (-14.6, -14), (-13.6, 2)], [(-22, -16.4), (-9, -15.6), (-9, -12.6), (-22, -13.4)]):
            m = s.M_p(p)
            s.metti(m & ((s.U + s.V).astype(int) % 2 == 0), c(NEUTRO, 11), s=0)
    with ic.cosa(1, 13, 0.94) as s:
        charger66(s, "arancio", "6", True)
    with ic.cosa(9, -11) as s:
        s.r(-5.4, -4, 11, 8, "nero", b=1.2, rad=1), s.t(0.4, 0.4, "66", c(PAGLIA, 13))


# ==================================================================================================== IMPRESE DELLE MARCHE

def ford_flathead(ic):
    """La flathead: teste piatte alettate, due Stromberg, i collettori che escono dal blocco."""
    with ic.cosa(0, 2) as s:
        for x in (-5, 5):
            s.r(x - 3, -16, 6, 5, "ottone", b=1.4), s.e(x, -16.4, 3.8, 1.8, "argento", b=1.2), s.e(x, -16.6, 2, 0.8, NERO, s=0)
        s.r(-9, -11, 18, 3, "argento", b=1.2)
        for v in (-1, 1):
            s.p([(v * 1.4, -8), (v * 13.6, -5), (v * 14.6, 0), (v * 3, -2)], "argento", b=1.6)
            for i in range(5):
                s.l(v * (3.6 + i * 2.2), -7 + i * 0.6, v * (4.4 + i * 2.2), -2.6 + i * 0.6, 1, MAT["argento"][1], s=0)
            s.p([(v * 2, -1.6), (v * 14, 0.6), (v * 11, 9), (v * 4, 11)], "bosco", b=2.4, t=0.6)
            for i in range(3):
                s.e(v * (12.6 - i * 1.6), 3 + i * 2.6, 1.8, mat="legno", b=1.4)
        s.p([(-6, 0), (6, 0), (7, 9), (4, 13), (-4, 13), (-7, 9)], "bosco", b=2.4, t=0.6)
        s.e(0, 6, 4.6, mat="acciaio", b=2), s.e(0, 6, 1.6, mat=NERO, s=0), s.e(0, -3, 3.4, mat="acciaio", b=2), s.e(0, -3, 1.2, mat=NERO, s=0)


def ford_golia(ic):
    """La fionda di Davide, con un bullone al posto del sasso."""
    with ic.cosa(-1, 2, rot=8) as s:
        s.p([(-2.4, 15), (2.4, 15), (2.4, 1), (-2.4, 1)], "legno", b=2, t=1)
        for v in (-1, 1):
            s.curva([(0, 2), (v * 6, -2), (v * 8.6, -8), (v * 9, -14)], 4.4, "legno", t=1), s.r(v * 9 - 2.8, -13.4, 5.6, 2.8, "rosso", b=1)
        s.r(-3, 6, 6, 1.4, "rosso", b=1), s.r(-3, 9, 6, 1.4, "rosso", b=1)
        s.via([(-8.6, -12), (-3, -5.4)], 1.8, "cuoio"), s.via([(8.6, -12), (3, -5.4)], 1.8, "cuoio")
        s.p([giro(0, -6, 5.4, 30 + i * 60) for i in range(6)], "argento", b=2), s.e(0, -6, 2.4, mat=NERO)
    luccica(ic, 13, 6, 1)


def valiant_sette(ic):
    """Il sette di gara fra due rami d'alloro."""
    with ic.cosa(0, 0) as s:
        alloro(s, 0, 0, 15, "verde", a=158)
    with ic.cosa(0, -1) as s:
        s.e(0, 0, 10, mat="bianco", b=2.4, t=0.6), s.a(0, 0, 8.6, 0, 360, 1, c(LUCI, 3), s=0)
        s.p([(-5, -6), (5.4, -6), (5.4, -3.4), (0.6, 6.4), (-2.6, 6.4), (1.8, -3), (-5, -3)], NERO, s=0)


def valiant_nina(ic):
    """Il sei con la corona, e l'otto a pancia all'aria."""
    with ic.cosa(7, 9, rot=58) as s:
        s.metti(s.M_e(0, -5.4, 5.4) | s.M_e(0, 4.6, 6.2), "argento", 2.4), s.e(0, -5.4, 2.2, mat=NERO), s.e(0, 4.6, 2.8, mat=NERO)
    with ic.cosa(-6, -2, 0.86) as s:
        s.piena([(5, -10.4), (-1, -11), (-6.4, -5), (-7.4, 4), (-6.4, 10), (0, 13), (6.4, 10), (7.4, 4), (4, -1.4), (-1, -1.6), (0, -5), (5, -6.4)], "rosso", b=3), s.e(0, 5.6, 2.8, 3.2, NERO)
        corona(s, 0, -11, 12, 8)
    with ic.cosa(ombra=False) as s:
        for x, y, u, v in ((10, -2, 12, -6), (15, 1, 18, -2)):
            s.l(x, y, u, v, 1.4, AVORIO)


def imperial_derby(ic):
    """La corona dell'Imperial, ammaccata e incerottata, che vince comunque: sotto c'è il divieto."""
    with ic.cosa(0, -5, rot=-7) as s:
        s.p([(-13, 8), (-15, -6), (-7.4, 0), (-3, -8), (1, -1), (4, -4.6), (7, 1), (15, -6), (13, 8)], "oro", b=2.6), s.r(-13, 6, 26, 4.4, "oro", b=1.6)
        for x, k in ((-8, "rosso"), (0, "turchese"), (8, "rosso")):
            s.e(x, 8.2, 1.6, mat=k, b=1)
        for x, y in ((-15, -7), (-3, -9), (15, -7)):
            s.e(x, y, 1.8, mat="platino", b=1.4)
        s.via([(4, -4), (5, 0), (3.4, 3)], 1, MAT["oro"][0], s=0)
    with ic.cosa(-6, -3, rot=-40) as s:
        s.r(-5, -1.8, 10, 3.6, "pelle", b=1.2, rad=1.6), s.r(-1.4, -1.8, 2.8, 3.6, "carta", b=1, s=0)
    with ic.cosa(6, 11) as s:
        s.e(0, 0, 7, mat="bianco", b=2), s.a(0, 0, 6, 0, 360, 2.6, "rosso"), s.l(-4, -4, 4, 4, 2.4, "rosso")


def imperial_pulsanti(ic):
    """La pulsantiera del TorqueFlite, e il dito che la preme."""
    with ic.cosa(-3, -2) as s:
        s.r(-11, -15, 19, 27, "argento", b=2.4, rad=3), s.r(-9, -13, 15, 23, NERO)
        for i, (k, m) in enumerate((("R", "bianco"), ("N", "bianco"), ("D", "rosso"), ("2", "bianco"))):
            s.r(-8, -12 + i * 5.6, 13, 5, m, b=1), s.t(-1.6, -9.5 + i * 5.6, k, NERO if m == "bianco" else BIANCO)
    with ic.cosa(6, 5, rot=-32) as s:
        s.r(-3, -7, 5.6, 14, "pelle", b=2, rad=2.6), s.r(-1.8, -6.4, 3.4, 3.4, "pelle", b=1, rad=1, t=1.4, s=0), s.r(-3.4, 6, 11, 9, "pelle", b=2.4, rad=2), s.r(-4.4, 13, 13, 5, "nero", b=1.4, t=1.4), s.r(-4, 12, 12, 1.6, BIANCO, s=0)
        for x in (3.4, 5.6):
            s.l(x, 6.4, x, 9.4, 1, MAT["pelle"][1], s=0)


def corvette_lunotto(ic):
    """La coda della Sting Ray del '63: due lunotti e la costola in mezzo."""
    with ic.cosa(0, 2) as s:
        s.r(-14, 7, 5, 6, "gomma", b=1.4), s.r(9, 7, 5, 6, "gomma", b=1.4)
        s.piena([(-15.4, 4), (-13, 0), (-9, -3), (-6.4, -10), (0, -13), (6.4, -10), (9, -3), (13, 0), (15.4, 4), (14.4, 9.6), (0, 11), (-14.4, 9.6)], "blu", b=4)
        s.piena([(-1.6, -10.6), (-5, -8.4), (-8, -1.6), (-1.6, -0.6)], "vetro", b=2, t=1), s.piena([(1.6, -10.6), (5, -8.4), (8, -1.6), (1.6, -0.6)], "vetro", b=2, t=0.6)
        s.l(-5.6, -5, -3.4, -8, 1, BIANCO, s=0), s.r(-0.8, -12.6, 1.8, 13, "blu", b=1, t=1)
        for x in (-11, -7, 7, 11):
            s.e(x, 4.6, 1.8, mat="rosso", b=1.4, t=0.6)
        s.r(-13.4, 7.4, 7, 2, "argento", b=1), s.r(6.4, 7.4, 7, 2, "argento", b=1), s.r(-3, 6, 6, 3, AMBRA), s.d(-2, 7, NERO, 1, 1), s.d(0, 7, NERO, 2, 1), s.e(0, 2.4, 1.6, mat="argento", b=1)


def corvette_nassau(ic):
    """L'isola: palma, spiaggia e una coppa al sole di dicembre."""
    sole(ic, 7, -5, 7, False)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 6, 48, 20, c(CIPRESSO, 9), s=0)
        for i in range(5):
            s.r(-16 + i * 7, 8 + (i % 3) * 4, 5, 1, c(CIPRESSO, 13), s=0)
    with ic.cosa(0, 0, dentro=ic.dentro) as s:
        s.piena([(-16, 13), (-10, 8), (0, 6.6), (9, 8), (15, 13), (6, 16), (-8, 16)], "sabbia", b=2.4, t=0.6), palma(s, -8, 10, 21, 4, "verde")
    with ic.cosa(6, 6, 0.62) as s:
        s.a(-7, -7, 4.4, 60, 300, 2.4, "oro"), s.a(7, -7, 4.4, 240, 120, 2.4, "oro"), s.p([(-8.6, -14), (8.6, -14), (7, -4), (1.6, 2), (1.6, 6), (-1.6, 6), (-1.6, 2), (-7, -4)], "oro", b=3), s.r(-6, 6, 12, 4, "mogano", b=1.4)


def mustang_debutto(ic):
    """Il foglio di calendario del 17 aprile."""
    with ic.cosa(0, 1, rot=-5) as s:
        s.r(-12, -13, 24, 26, "bianco", b=1.4, rad=1, t=0.7), s.r(-12, -13, 24, 7, "rosso", b=1.4)
        for x in (-7, 6):
            s.r(x - 1, -16, 2.4, 5.4, "argento", b=1)
        s.p([(-7, -1), (-3, -4), (-1.4, -4), (-1.4, 9.4), (-4.6, 9.4), (-4.6, 0), (-7, 1.4)], NERO, s=0), s.p([(0.6, -4), (9, -4), (9, -1.4), (5.4, 9.4), (2, 9.4), (5.4, -1), (0.6, -1)], NERO, s=0)
        s.p([(12, 6), (12, 13), (5, 13)], "bianco", b=1, t=-1.4)
    luccica(ic, 13, -12, 1)


def mustang_golden_gate(ic):
    """Il ponte rosso che esce dalla nebbia, e la Mustang verde davanti."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 48, c(MARE, 7), s=0), s.r(-24, -12, 48, 7, c(MARE, 9), s=0), s.r(-24, -6, 48, 12, c(MARE, 12), s=0), s.r(-24, 6, 48, 20, c(MARE, 5), s=0)
        s.piena([(-26, 7), (-18, 0), (-11, 3), (-4, 7)], c(MARE, 8), s=0)
        for x in (-14, -3, 1, 5, 16):
            s.r(x, -3 + abs(x - 1) * -0.4, 1, 8, c(LUCI, 2), s=0)
        s.curva([(-22, 1), (-14, -5), (-9, -13)], 1.2, c(LUCI, 2), s=0), s.curva([(-9, -13), (-4, -5), (1, -2.6), (6, -5), (11, -13)], 1.2, c(LUCI, 2), s=0), s.curva([(11, -13), (16, -5), (24, 1)], 1.2, c(LUCI, 2), s=0)
    with ic.cosa(0, 0, dentro=ic.dentro) as s:
        for x in (-9, 11):
            s.r(x - 2.6, -16, 5.4, 30, "rosso", b=1.4)
            for y in (-13, -7, -1):
                s.r(x - 0.8, y, 1.8, 3.6, c(MARE, 9), s=0)
        s.r(-24, 3.4, 48, 2.6, "rosso", b=1.2)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        fumo_a_sbuffi(s, [(-16, 11, 4), (-10, 13, 4), (15, 11, 4), (10, 13, 4), (0, 16, 5), (-6, 16, 4), (6, 16, 4)])
    with ic.cosa(1, 12, 0.7) as s:
        mustang(s, "verde")


def daytona_tunnel(ic):
    """La Daytona nella galleria del vento: i fili d'aria le scorrono addosso e si staccano dall'ala."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 9, 48, 20, c(ASFALTO, 6), s=0), s.r(-24, 9, 48, 1, c(ASFALTO, 10), s=0)
        for i, k in enumerate((c(MARE, 9), TURCHESE, ACQUA)):
            h = 9 - i * 3
            s.curva([(24, 5 - h * 0.9), (14, 3.6 - h), (4, -3.4 - h), (-6, -5 - h), (-14, -5 - h * 0.8), (-24, -4 - h * 0.6)], 1.2, k, s=0)
        s.curva([(24, 6), (18, 5.6), (13, 3)], 1.2, BIANCO, s=0), s.curva([(-15, 2), (-18, 5), (-20, 1), (-24, 3)], 1.2, ACQUA, s=0)
    with ic.cosa(2, 12, 0.78) as s:
        daytona(s, "arancio")
    with ic.cosa(0, 14) as s:
        s.r(-9, -1, 4, 2, "acciaio", b=1), s.r(6, -1, 4, 2, "acciaio", b=1), s.r(-13, 1, 27, 2.4, "giallo", b=1)


def daytona_specchio(ic):
    """La Daytona di Vega nello specchietto, che per una volta resta dietro alla nostra."""
    with ic.cosa(0, -7) as s:
        s.r(-1.4, -13, 2.8, 6, "acciaio", b=1.2), s.r(-17, -9, 34, 18, "argento", b=2.4, rad=5), s.r(-15, -7, 30, 14, c(CIELO, 3), rad=3.4)
        vetro = s.M_r(-15, -7, 30, 14, 3.4)
        s.metti(vetro & (s.V > -2.4), c(CIELO, 6), s=0), s.metti(vetro & (s.V > 1.6), c(ASFALTO, 5), s=0), s.metti(vetro & (np.abs(s.U) > 11) & (s.V > 1.6), c(ASFALTO, 3), s=0)
        s.r(-7, -6, 14, 2, "nero", b=1, t=1), s.r(-7, -5, 1.6, 6, "nero", b=1, t=1), s.r(5.4, -5, 1.6, 6, "nero", b=1, t=1)      # l'ala, più alta del tetto
        s.p([(-4.4, 0), (-3, -3.4), (3, -3.4), (4.4, 0)], "vetro", b=1), s.p([(-6.4, 0.4), (6.4, 0.4), (6, 4), (3, 6), (-3, 6), (-6, 4)], "turchese", b=2)
        s.d(-5, 1.6, CREMA, 2, 1), s.d(3, 1.6, CREMA, 2, 1)
        s.l(-13, -2, -10, -6, 1, c(CIELO, 10), s=0), s.l(-11.4, -1, -8.4, -5, 1, c(CIELO, 10), s=0)
    with ic.cosa(1.6, 17, 0.72) as s:
        daytona(s, "arancio")


def fotofinish(ic):
    """La macchina da presa del traguardo, con il lampo."""
    with ic.cosa(-1, 2) as s:
        s.r(-13, -7, 26, 17, "nero", b=2.4, rad=2, t=1.6), s.r(-13, -3, 26, 7, "cuoio", b=1, s=0), s.r(-6, -11, 12, 5, "argento", b=1.6), s.r(-12, -10, 4, 3.4, "argento", b=1)
        s.e(0, 1.4, 8, mat="argento", b=2), s.e(0, 1.4, 6, mat="nero", t=1), s.e(0, 1.4, 4.4, mat="vetro", b=3, t=1), s.e(-1.6, -0.4, 1.3, mat=BIANCO, s=0)
    with ic.cosa(10, -8, ombra=False) as s:
        s.p(stellato(0, 0, 8, 3, 8), AMBRA), s.p(stellato(0, 0, 5, 2, 8), BIANCO, s=0)


def fulmine(ic):
    """Il fulmine che accende il verde."""
    ic.alone(-6, 6, 9)
    with ic.cosa(-6, 6) as s:
        s.r(-7, -7, 14, 14, "ferro", b=2, rad=2.4, t=1), s.e(0, 0, 5, mat="verde", b=4, t=1.2), s.d(-2, -3, BIANCO, 2, 1)
    with ic.cosa(3, -2, 1) as s:
        s.p([(8, -16), (-4, -2), (2, -2), (-5, 12), (11, -5), (4.6, -5), (13, -16)], "giallo", b=2)


def pedale(ic):
    """Il piede di piombo: lo stivaletto a fondo sul pedale del gas."""
    with ic.cosa(0, 0) as s:
        s.p([(-15, 9), (-12.4, 7), (9, 15), (8, 18)], "argento", b=1.4)
        for i in range(5):
            s.l(-10 + i * 4, 9.4 + i * 1.5, -9 + i * 4, 11.4 + i * 1.5, 1, NERO, s=0)
    with ic.cosa(1, 0, rot=20) as s:
        s.piena([(-1, -17), (9, -17), (9.4, -8), (10, 1), (9.4, 5), (-11, 5), (-14, 3), (-13, 0), (-8, -2.4), (-3, -5), (-1.4, -10)], "cuoio", b=4)
        s.r(-13.6, 4.4, 17, 2.6, "nero", b=1, t=1.6), s.r(3.4, 4.4, 6.4, 5, "nero", b=1.2, t=1.6)
        s.curva([(-8.6, -2), (-7, 1), (-7.4, 4)], 1, MAT["cuoio"][1], s=0)
        for i in range(4):
            s.l(-3.4 + i * 0.6, -4 - i * 2.8, 0.4 + i * 0.6, -3 - i * 2.8, 1, CREMA, s=0)
        s.r(-2, -18.4, 11.6, 3.4, "jeans", b=1.2)
    with ic.cosa(ombra=False) as s:
        for x, y in ((-14, -3), (-10, -8), (-17, 2)):
            s.l(x, y - 5, x - 1.4, y, 1.4, AMBRA)


def sirena(ic):
    """Il lampeggiante della stradale."""
    ic.alone(0, -4, 17, 2)
    with ic.cosa(0, 1) as s:
        s.piena([(-9, 6), (-9, -4), (-6, -10), (0, -12), (6, -10), (9, -4), (9, 6)], "rosso", b=5, t=0.6), s.p([(-2.6, 5), (-3.6, -4), (0, -7), (3.6, -4), (2.6, 5)], AMBRA, s=0), s.p([(-1.4, 5), (-1.6, -3), (0, -5), (1.6, -3), (1.4, 5)], BIANCO, s=0), s.l(-6, -5, -4, -8, 1.4, BIANCO, s=0)
        s.r(-11, 5.4, 22, 4, "argento", b=1.6), s.r(-13, 9, 26, 5, "notte", b=1.6, t=1), s.p(stellato(0, 11.4, 3, 1.3), AMBRA, s=0)
    with ic.cosa(ombra=False) as s:
        for a in (-160, -130, -90, -50, -20):
            s.l(*giro(0, -2, 13.6, a), *giro(0, -2, 17.4, a), 1.6, CORALLO)


def colla(ic):
    """Il tubetto di colla rapida, spremuto."""
    with ic.cosa(ombra=False) as s:
        s.piena([(-14, 12), (-9, 9), (-5, 12), (0, 10.6), (2, 14), (-5, 16), (-12, 15)], "carta", b=2.4, t=1)
    with ic.cosa(1, -1, rot=42) as s:
        s.p([(-6, 6), (6, 6), (7.4, -12), (-7.4, -12)], "giallo", b=3), s.r(-8, -15.6, 16, 4, "argento", b=1.4), s.r(-6.4, -7, 13, 7, "rosso", b=1.2, s=0), s.p([(-3, 6), (3, 6), (1.4, 13), (-1.4, 13)], "rosso", b=1.6)
        s.l(-4, -10, -3, 4, 1, MAT["giallo"][6], s=0)
        s.e(0, -3.4, 3, mat="gomma", b=1.4, t=1), s.e(0, -3.4, 1.4, mat="argento")


def granchio(ic):
    """Il granchio, che va di lato per natura."""
    with ic.cosa(0, 3) as s:
        for v in (-1, 1):
            for i in range(3):
                s.via([(v * 8, 1 + i * 2.6), (v * (14 - i), -1 + i * 3.6), (v * (16 - i * 2), 5 + i * 3)], 1.8, "rosso", t=-0.4)
            s.via([(v * 8, -3), (v * 13, -8), (v * 11, -12)], 3, "rosso")
            s.piena([(v * 11.6, -10), (v * 6, -14), (v * 7, -20), (v * 11, -20), (v * 10, -16), (v * 13, -18), (v * 16, -19), (v * 17, -14)], "rosso", b=2.6)
            s.l(v * 3, -6, v * 3.6, -10, 1.4, "rosso"), s.e(v * 3.8, -11, 2, mat=BIANCO), s.d(v * 3.8 - 0.5, -11.5, NERO, 1, 2)
        s.piena([(-11, -2), (-6, -6.6), (0, -7.4), (6, -6.6), (11, -2), (9, 5), (0, 8), (-9, 5)], "rosso", b=6, t=0.4)
        s.via([(-3, 2), (0, 3.4), (3, 2)], 1, c(LUCI, 0), s=0)
        for x, y in ((-6, -3), (5, -3), (-4, 5), (4, 5)):
            s.d(x, y, CORALLO)


def giardiniere(ic):
    """Le margherite nella ruota."""
    with ic.cosa(0, 2) as s:
        s.piena([(-20, 16), (-15, 10), (-6, 12), (4, 10), (14, 12), (20, 16), (12, 22), (-12, 22)], "verde", b=3)
        s.e(0, -1, 12, mat="gomma", b=3, t=1), s.e(0, -1, 6.6, mat="argento", b=2), s.e(0, -1, 2, mat="ferro")
        s.a(0, -1, 10.4, 200, 250, 1, c(ASFALTO, 14), s=0)
        for x, y, h in ((-12, 14, 10), (10, 14, 13), (-4, 15, 5), (4, 15, 6)):
            s.curva([(x, y), (x + 1, y - h * 0.5), (x, y - h)], 1.4, "verde")
        for x, y, k in ((-12, 3, "bianco"), (10, 0, "giallo"), (-4, 9.4, "rosa"), (4, 8.4, "bianco")):
            for i in range(6):
                u, v = giro(x, y, 2.4, i * 60)
                s.e(u, v, 1.4, mat=k, b=1, s=0)
            s.e(x, y, 1.4, mat=AMBRA if k != "giallo" else ROSSO, s=0)


def biella(ic):
    """Il blocco sfondato, con la biella che esce."""
    with ic.cosa(-3, 4) as s:
        s.r(-11, -9, 22, 18, "rosso", b=2.4, rad=1), s.r(-12.6, -12, 25.2, 4, "acciaio", b=1.4)
        for i in range(3):
            s.r(-9 + i * 7, -15.6, 4, 4, "bianco" if i < 2 else "nero", b=1.2)
        s.p(stellato(3, 0.6, 8, 4.4, 7, 10), NERO)
        for x in (-9, -5):
            s.d(x, 5, MAT["rosso"][1], 2, 2)
    with ic.cosa(6, -1, rot=52) as s:
        s.l(0, 6, 0, -8, 3.6, "argento"), s.e(0, -10, 4.6, mat="argento", b=2), s.e(0, -10, 2.2, mat=NERO), s.e(0, 7, 3, mat="argento", b=1.6)
    with ic.cosa(ombra=False) as s:
        for x, y, u, v in ((4, -13, 6, -17), (15, 5, 18, 6), (12, 9, 14, 12)):
            s.l(x, y, u, v, 1.6, AMBRA)


def caffe(ic):
    """La tazza del drive-in, che fuma."""
    with ic.cosa(-2, 3) as s:
        s.e(1, 12, 14, 2.8, "bianco", b=1.4, t=-0.4), s.a(10.4, 1, 5, 250, 110, 2.8, "bianco")
        s.piena([(-10, -7), (10, -7), (9.4, 6), (6, 11), (-6, 11), (-9.4, 6)], "bianco", b=4, t=0.4), s.e(0, -7, 10, 2.8, "bianco", b=1.2, t=1), s.e(0, -6.8, 8, 1.8, c(TERRA, 3), s=0), s.r(-9.6, -1, 19.2, 2.6, "rosso", b=1, s=0), s.r(-9.4, 2.6, 18.8, 1, ROSSO, s=0)
    with ic.cosa(ombra=False) as s:
        for x in (-7, -2, 3):
            s.curva([(x, -6), (x + 2, -9), (x - 1, -12), (x + 1, -16)], 1.8, "nuvola")


def camaleonte(ic):
    """Il camaleonte sul ramo, che ha già provato tutte le tinte."""
    with ic.cosa(0, 2) as s:
        s.l(-19, 11, 19, 9, 3, "legno", t=1.4), s.l(12, 9.4, 17, 14, 2, "legno", t=1.4)
        s.curva([(-8, 2), (-13, 1), (-16.4, 4), (-14, 8), (-10.4, 6.6), (-11.4, 4)], 2.6, "viola", t=1.6)
        corpo = [(-11, 1), (-7, -5), (0, -8), (5, -7), (9, -14), (12, -9), (18, -4), (17, -0.6), (10, 1), (6, 5), (-4, 6.4)]
        s.piena(corpo, "verde", b=4)
        m = s.M_p(morbida(corpo, True))
        col = ("viola", "blu", "turchese", "verde", "giallo")
        t = np.clip(tono(m, 5), 1, 6)
        for i, k in enumerate(col):                                         # le tinte a bande oblique, con la stessa luce del corpo
            banda = m & (np.clip(np.floor((s.U - s.V * 0.35 + 9.4) / 3.5), 0, 4) == i)
            s.c[banda] = np.array(MAT[k], np.uint8)[pulisci(np.round(t).astype(int), m)][banda]
        for x, k in ((-5, "blu"), (4, "giallo")):
            s.via([(x, 4), (x - 1.4, 7), (x + 1, 9.6)], 2.6, k), s.l(x - 1, 10, x + 3, 9.6, 1.6, k)
        s.e(11, -5, 3.2, mat="arancio", b=2.4), s.e(11.4, -5, 1.2, mat=NERO, s=0), s.d(11, -6, BIANCO), s.l(13, -1, 17.4, -1.8, 1, MAT["ottone"][0], s=0)


def martello(ic):
    """Il martello da carrozziere e la lamiera che torna dritta."""
    with ic.cosa(0, 6, dentro=ic.dentro) as s:
        s.piena([(-22, 4), (-10, 0), (-4, 5), (2, 6), (8, 0), (22, 2), (22, 22), (-22, 22)], "blu", b=4, t=0.4), s.l(-20, 9, 20, 9, 1, MAT["blu"][1], s=0)
    with ic.cosa(1, -3, rot=-38) as s:
        s.r(-1.6, -8, 3.4, 22, "legno", b=1.4, t=1), s.p([(-10, -11), (-3, -12), (4, -12), (9, -10.6), (9, -6), (4, -5.6), (-3, -6), (-10, -7.6)], "argento", b=2.4), s.r(8, -12, 3.4, 7.4, "argento", b=1.4)
    with ic.cosa(ombra=False) as s:
        for a in (200, 235, 160):
            s.l(*giro(-9, 6, 4, a), *giro(-9, 6, 8, a), 1.6, AMBRA)


def cassa_da_sei(ic):
    """La confezione da sei: sei bottiglie, sei colori, un manico."""
    with ic.cosa(0, 2) as s:
        for i, k in enumerate(("rosso", "turchese", "giallo")):
            x = -8 + i * 8
            s.r(x - 1.4, -15, 3, 7, k, b=1.2), s.r(x - 1.8, -16.6, 3.8, 2.2, "argento", b=1), s.p([(x - 1.4, -9), (x + 1.6, -9), (x + 3.4, -4), (x + 3.4, 4), (x - 3.2, 4), (x - 3.2, -4)], k, b=2)
        s.p([(-13, -2), (13, -2), (12, 13), (-12, 13)], "rosso", b=2), s.r(-12, 1, 24, 2, AVORIO, s=0), s.e(0, 7, 4.6, mat="bianco", b=1.4), s.t(0.4, 7.4, "6", c(LUCI, 2))


def cicogna(ic):
    """La cicogna tiene nel becco il fagotto, e dal fagotto spunta un'auto nuova."""
    with ic.cosa(-3, -1) as s:
        s.l(-7, 9, -7, 17, 1.6, "arancio"), s.l(-3, 9, -3, 17, 1.6, "arancio")
        s.p([(-16, 9), (-8, 1), (-4, 8)], "nero", b=1.6, t=1.4)
        s.piena([(-14, 7), (-10, -1), (-3, -3), (2, 0), (1, 7), (-5, 10)], "bianco", b=5), s.curva([(-1, 1), (3, -4), (0, -9), (2, -13)], 4, "bianco")
        s.via([(-12, 5), (-7, 5.6), (-2, 3)], 1, MAT["bianco"][1], s=0)
        s.e(3, -13, 4, mat="bianco", b=3), s.p([(5.6, -14.6), (18, -11), (5.6, -10.6)], "rosso", b=1.4, t=0.6), s.d(3, -14, NERO, 2, 2)
    with ic.cosa(9, 0) as s:
        s.piena([(1.6, -11), (-1, -6), (-8, -1), (-9, 6), (-5, 12), (4, 13), (10, 8), (10, 0), (5, -5)], "rosata", b=5, t=0.6), s.p([(1, -11), (-3, -14), (-1, -9.6)], "rosata", b=1)
        s.e(0.6, 4, 7.4, 5.4, NERO, s=1), davanti(s, 0.6, 9, "turchese", 1.02)


def salvadanaio(ic):
    """Un ventaglio di dollari e il guanto da corsa che lo tiene."""
    for i, a in enumerate((-50, -25, 0, 25, 50)):
        u, v = giro(0, 9, 15, a - 90)
        with ic.cosa(u, v, rot=a) as s:
            s.r(-4.6, -8, 9.4, 16, "verde", b=1.2), s.r(-3, -6.4, 6.2, 12.8, MAT["verde"][1], s=0), s.e(0, 0, 2.4, mat=MAT["verde"][6], s=0)
    with ic.cosa(0, 11) as s:
        s.piena([(-7, -4), (0, -6), (7, -4), (7, 4), (5, 9), (-5, 9), (-7, 4)], "cuoio", b=3)
        for i in range(4):
            s.r(-6.4 + i * 3.3, -5, 2.8, 5, "cuoio", b=1.2, rad=1, t=0.6)
        s.r(-5.4, 4.6, 10.8, 2, "rosso", b=1)


def vetrina(ic):
    """La vetrina con le coppe di platino."""
    with ic.cosa(0, 0) as s:
        s.r(-14, -14, 28, 28, "mogano", b=2, t=1), s.r(-11.4, -11.4, 23, 23, c(MARE, 2)), s.r(-11.4, -0.6, 23, 2, "legno", b=1), s.r(-14, -16, 28, 3, "mogano", b=1.2, t=1.4)
        for x, y in ((-6, -1), (5.6, -1), (-6, 11), (5.6, 11)):
            s.p([(x - 3.4, y - 8), (x + 3.4, y - 8), (x + 2.4, y - 4), (x + 0.8, y - 2.6), (x + 0.8, y - 1.6), (x + 2.4, y - 0.4), (x - 2.4, y - 0.4), (x - 0.8, y - 1.6), (x - 0.8, y - 2.6), (x - 2.4, y - 4)], "platino", b=2)
        s.r(-0.6, -11.4, 1.2, 23, "mogano", b=1, t=1), s.l(-10, -4, -5, -10, 1, c(MARE, 11), s=0), s.l(3, 9, 9, 3, 1, c(MARE, 11), s=0)
    luccica(ic, -6, -9, 1), luccica(ic, 10, 10, 1)


def tela(ic):
    """La gomma liscia, con la tela che spunta e il chiodo."""
    with ic.cosa(0, 0) as s:
        s.e(0, 0, 15.4, mat="gomma", b=3, t=1.4), s.e(0, 0, 7, mat="ferro", b=2, t=1), s.e(0, 0, 2.6, mat="argento", b=2)
        m = s.M_a(0, 0, 12.4, 188, 300, 5) & s.M_e(0, 0, 15.4)
        s.metti(m, "sabbia", 1.4), s.metti(m & (((s.U + s.V).astype(int) % 3 == 0)), MAT["sabbia"][1], s=0)
    with ic.cosa(9, 10, rot=-40) as s:
        s.r(-1, -4, 2, 10, "argento", b=1), s.r(-3, 5, 6, 2, "argento", b=1)
    with ic.cosa(ombra=False) as s:
        for x, y, u, v in ((13, 1, 17, -1), (14, 6, 19, 6), (4, 14, 5, 18)):
            s.l(x, y, u, v, 1.2, BIANCO)


def a_piedi(ic):
    """Due scarpe consumate sul bordo della strada."""
    terra(ic, 12)
    for x, y, a in ((-3, 5, 0), (3, 10, 0)):
        with ic.cosa(x, y) as s:
            s.piena([(-9, -9), (-3, -9.4), (-1, -4), (5, -1.4), (10, 1), (11, 4), (-9.6, 4)], "cuoio", b=3, t=0.4 if y > 6 else -0.4), s.r(-9.6, 3.4, 20.6, 2.4, "nero", b=1, t=1.6), s.r(-9, -9.6, 6, 2, "cuoio", b=1, t=1.6)
            for i in range(3):
                s.l(-2.4 + i * 2, -5 + i * 1.6, 0 + i * 2, -6.4 + i * 1.8, 1, AVORIO, s=0)
            s.e(8.4, 2, 1.6, mat="pelle", b=1) if y > 6 else None
    with ic.cosa(8, -9) as s:
        s.r(-1, 3, 2, 14, "acciaio", b=1), s.r(-7.4, -6.4, 15, 10, "bosco", b=1.2, t=1), s.t(0, -1.4, "KM", BIANCO)


def boomerang(ic):
    """Il boomerang con la chiave attaccata: torna sempre."""
    with ic.cosa(ombra=False) as s:
        freccia(s, [(-15, 5), (-12, 13), (-3, 16), (6, 14)], 1.8, "bianco", 3.6)
    with ic.cosa(1, -2, rot=-12) as s:
        s.piena([(-14, 6), (-12, -2), (-4, -12), (0, -13.4), (4, -12), (12, -2), (14, 6), (11, 7.4), (6, 0), (0, -5), (-6, 0), (-11, 7.4)], "legno", b=3, t=1.4)
        for v in (-1, 1):
            s.l(v * 11.4, 0.4, v * 7.4, 2, 1.6, "rosso", s=0), s.l(v * 9.6, -2, v * 5.8, 0, 1.4, "giallo", s=0)
    with ic.cosa(3, 8, 0.72, rot=-24) as s:
        chiave(s, 0, 0, "oro")


def mulo(ic):
    """Il muso di un mulo che ha già deciso."""
    with ic.cosa(0, 1) as s:
        for v in (-1, 1):
            s.piena([(v * 3, -8), (v * 5, -17), (v * 9, -20), (v * 10.4, -15), (v * 7.4, -6)], "grigio", b=2.6, t=-1), s.piena([(v * 5.4, -9), (v * 6.6, -15), (v * 8.6, -17), (v * 8.4, -13), (v * 7, -8)], "rosata", b=1.4, t=-1.4, s=0)
        s.piena([(-7.4, -8), (0, -11), (7.4, -8), (7, 1), (6.4, 9), (4, 14.4), (-4, 14.4), (-6.4, 9), (-7, 1)], "grigio", b=5, t=-0.8)
        s.piena([(-6.4, 6), (0, 4), (6.4, 6), (6, 11), (3.6, 15), (-3.6, 15), (-6, 11)], "osso", b=3), s.d(-4, 8, NERO, 2, 2), s.d(2, 8, NERO, 2, 2), s.via([(-3, 12.6), (3, 12)], 1, MAT["osso"][0], s=0)
        s.piena([(-3, -11), (0, -14), (3, -11), (1, -5), (-1, -5)], "nero", b=1.6, t=1)
        s.d(-6, -4, BIANCO, 3, 2), s.d(3, -4, BIANCO, 3, 2), s.d(-5, -3, NERO, 2, 2), s.d(3, -3, NERO, 2, 2), s.l(-6.6, -5.4, -2.6, -3.8, 1.2, NERO, s=0), s.l(6.6, -5.4, 2.6, -3.8, 1.2, NERO, s=0)


def te_delle_cinque(ic):
    """La teiera sul radiatore bollente."""
    with ic.cosa(ombra=False) as s:
        s.curva([(14, -9), (16, -12), (13, -15), (15, -19)], 2, "bianco"), s.curva([(18, -9), (20, -12), (18, -15)], 1.6, "bianco")
    with ic.cosa(0, 11) as s:
        s.r(-14, 0, 28, 8, "argento", b=1.6)
        for x in range(-12, 13, 3):
            s.r(x, 1.6, 1, 6, MAT["ferro"][1], s=0)
    with ic.cosa(-1, 1) as s:
        s.a(-10, 1, 5, 80, 290, 2.4, "rosa"), s.p([(8, 4), (13, -6), (16, -7), (14.6, -3), (10, 7)], "rosa", b=2)
        s.piena([(-10, 5), (-9, -4), (-4, -8), (4, -8), (9, -4), (10, 5), (6, 10), (-6, 10)], "rosa", b=6, t=0.4), s.e(0, -8, 6, 1.8, "rosa", b=1.2, t=1), s.e(0, -11, 2, mat="oro", b=1.6)
        for x, y in ((-4, 0), (4, 0), (0, 4)):
            s.e(x, y, 1.6, mat=BIANCO, s=0), s.d(x - 0.5, y - 0.5, AMBRA)


def motore_dorme(ic):
    """La chiave nel quadro, e il motore che russa."""
    with ic.cosa(-3, 5) as s:
        s.e(0, 0, 11.4, mat="argento", b=2.4), s.e(0, 0, 8.6, mat="nero", b=3, t=1), s.e(0, 0, 5, mat="argento", b=2)
    with ic.cosa(-3, 5, rot=-24) as s:
        s.r(-1.6, -3, 3.2, 6, "ottone", b=1), s.r(-4, 2, 8, 9, "oro", b=2.4, rad=3), s.e(0, 8, 1.5, mat=NERO), s.a(0, 12, 2.4, 0, 360, 1, "argento")
    with ic.cosa(0, 0) as s:
        for x, y, k in ((4, -7, 1), (9.4, -13, 1)):
            s.t(x, y, "Z", ACQUA)
        s.t(-6, -14, "Z", ACQUA, 2)


def faro_rotto(ic):
    """Il faro che pende dal suo filo."""
    with ic.cosa(ombra=False) as s:
        s.curva([(-13, -14), (-6, -15), (-3, -9), (0, -5)], 2, "rosso")
    with ic.cosa(1, 4, rot=14) as s:
        s.e(0, 0, 13, mat="argento", b=3), s.e(0, 0, 10, mat="carta", b=6, t=0.4)
        for q in ([(1, 0), (-4, -5), (-5, -9)], [(1, 0), (6, -3), (9.4, -2)], [(1, 0), (3, 5), (1, 9.4)], [(1, 0), (-5, 3), (-9, 3)], [(-4, -5), (-8, -4)], [(3, 5), (7, 6)]):
            s.via(q, 1, NERO, s=0)
        s.p([(1, 0), (6, -3), (9, -6), (4, -9.4), (0, -6)], c(ASFALTO, 2), s=0)
    with ic.cosa(ombra=False) as s:
        for q in ([(13, -8), (16, -11), (17, -6)], [(8, -13), (12, -15), (12, -11)], [(-13, 14), (-9, 16), (-13, 18)]):
            s.p(q, "vetro", b=1, t=2.4)
    luccica(ic, -13, -14, 2, AMBRA)


# ---------------------------------------------------------------------------------------------------- composizione e uscita

PROPRI = {"ford_sale": "sale", "imperial_poltrona": "salotto", "corvette_razza": "mare", "mustang_cobra": "prato", "daytona_ala": "ovale", "valiant_hyper": "ovale",
          "deuce_km": "alba", "deuce_carburatori": "ovale", "belair_km": "strada", "belair_calda": "notte", "impala_salto": "alba", "belvedere_pinna": "mare", "gto_km": "alba", "gto_tigre": "prato", "charger_elefante": "alba"}
NOTTI = {(n, g): q for n, v in {"corvette_sebring": ("marche", "marche", "notte", "notte"), "mustang_lemans": ("alba", "alba", "notte", "notte"), "daytona_velocita": ("alba", "alba", "marche", "marche"), "ford_km": ("alba",) * 4, "valiant_km": ("alba",) * 4,
                              "imperial_km": ("alba",) * 4}.items() for g, q in enumerate(v)}

# le icone dell'usato e della seconda ondata stanno in moduli loro, che prendono gli attrezzi da questo: li devono trovare sotto «traguardi» anche quando questo file è lanciato da solo
MODULI = ("traguardi_usato", "traguardi_ondata2", "traguardi_ondata3", "traguardi_montagna", "traguardi_ondata4", "traguardi_collina", "traguardi_acquedotto", "traguardi_ondata5", "traguardi_passoalto", "traguardi_ondata6", "traguardi_ondata7")
MODULI += ("traguardi_ondata8",)          # i rivali e le auto dell'ottava ondata
MODULI += ("traguardi_ondata9",)          # i rivali e le auto della nona ondata
MODULI += ("traguardi_ondata10",)         # i rivali e le auto della decima ondata
MODULI += ("traguardi_ondata11",)         # i rivali e le auto dell'undicesima ondata
MODULI += ("traguardi_ondata12",)         # i rivali e le auto della dodicesima ondata
sys.modules.setdefault("traguardi", sys.modules[__name__])
for modulo in map(__import__, MODULI):
    for nome in ("FORMA", "SMALTO", "FONDO", "PROPRI", "NOTTI"):
        globals()[nome].update(getattr(modulo, nome, {}))
    globals().update({n: f for n, f in vars(modulo).items() if n in getattr(modulo, "DISEGNI", ()) or n.startswith("usato_")})


def spegni(ic):
    """La stessa medaglia di ferro, senza colori: ogni pixel prende il cromo o l'asfalto di pari luce."""
    grigi = np.array([c(ASFALTO, i) for i in range(12)], np.uint8)
    chiaro = oklab(PAL)[:, 0]
    ic.px[:] = grigi[np.abs(chiaro[ic.px][..., None] * 0.62 - chiaro[grigi]).argmin(-1)]


def ignota(ic):
    """L'impresa segreta: la medaglia in ombra e un punto di domanda."""
    spegni(ic)
    with ic.cosa(0, -1) as s:
        s.a(0, -4.6, 6, 175, 62, 4, "argento"), s.via([(3, 0.4), (0, 3.4), (0, 6)], 4, "argento"), s.e(0, 11.6, 2.6, mat="argento", b=2)


def cornice_vuota(ic):
    """Il posto di un traguardo non ancora preso."""
    spegni(ic)


def disegna(nome, cat, g):
    """Un'icona: medaglia, scena, fregio."""
    f = globals()[nome]
    ic = medaglia(cat, g, NOTTI.get((nome, g), PROPRI.get(nome)))
    f(ic, g) if g < 4 else f(ic)
    fregio(ic, cat, g)
    ic.px[~ic.a] = 0
    return ic.px


def da_fare():
    """Tutto quello che c'è da disegnare: (nome del disegno, funzione, categoria, grado). Il grado 4 è quello delle imprese."""
    t = tomllib.loads((DATI / "obiettivi.toml").read_text())
    return [(f"{q['id']}_{g}", q["id"], q["categoria"], g) for q in t["serie"] for g in range(4)] + [(q["id"], q["id"], "imprese", 4) for q in t["impresa"]] + [(n, n, "imprese", 4) for n in ("ignota", "cornice_vuota")]


def controlla_nomi(fare):
    """Ogni obiettivo ha un disegno, ogni nome è uno solo."""
    nomi = [v[0] for v in fare]
    guai = [f"nome ripetuto: {n}" for n in sorted({n for n in nomi if nomi.count(n) > 1})]
    guai += [f"manca il disegno di {f}" for f in sorted({v[1] for v in fare}) if getattr(globals().get(f), "__module__", None) not in (__name__, *MODULI)]
    guai += [f"categoria senza cornice: {k}" for k in sorted({v[2] for v in fare}) if k not in FORMA]
    if guai:
        sys.exit("\n".join(guai))


def controlla_disegni(icone):
    """Nessun disegno uguale a un altro, nessun indice che non sia un colore fisso, niente pixel che si perdono fuori dal quadrato."""
    guai, visti = [], {}
    for n, a in icone:
        if a.shape != (N, N) or a.dtype != np.uint8:
            guai.append(f"{n}: misura sbagliata")
        if vietati := sorted({int(v) for v in np.unique(a)} - {0} - set(LIBERI.tolist())):
            guai.append(f"{n}: indici vietati {vietati}")
        if (a > 0).sum() < 900:
            guai.append(f"{n}: quasi vuoto")
        if (gemello := visti.setdefault(a.tobytes(), n)) != n:
            guai.append(f"{n}: identico a {gemello}")
    if guai:
        sys.exit("\n".join(guai))


def tavola(icone, colonne=20, passo=52):
    righe = -(-len(icone) // colonne)
    a = np.zeros((righe * passo + 4, colonne * passo + 4), np.uint8)
    for i, (_, q) in enumerate(icone):
        x, y = 4 + i % colonne * passo, 4 + i // colonne * passo
        a[y : y + N, x : x + N] = q
    im = PAL.copy()
    im[0] = (24, 22, 40)
    return Image.fromarray(im[a]).resize((a.shape[1] * 2, a.shape[0] * 2), 0)


def scrivi(icone):
    from fogli import impagina, salva
    foglio, posti = impagina([a for _, a in icone])
    larga = max(x for x, _ in posti) + N
    dove = DATI / "sprite"
    salva(foglio[:, :larga], PAL, dove / "traguardi.png")
    righe = ["# le icone degli obiettivi, da tools/stile/traguardi.py: <serie>_<grado 0-3>, <impresa>, ignota, cornice_vuota", "# nome misura(1 = a grandezza naturale)  x y larghezza altezza  ancora_x ancora_y"]
    righe += [f"{n} 1 {x} {y} {N} {N} {N // 2} {N // 2}" for (n, _), (x, y) in zip(icone, posti)]
    (dove / "traguardi.fgl").write_text("\n".join(righe) + "\n")
    print("traguardi", len(icone), "disegni,", f"{larga} × {foglio.shape[0]},", (dove / "traguardi.png").stat().st_size // 1024, "KB")


def main():
    arg = sys.argv[1:]
    prova = arg[:1] == ["--prova"]
    if arg and (not prova or len(arg) < 2):
        sys.exit(__doc__)
    fare = da_fare()
    controlla_nomi(fare)
    if prova:
        fare = [v for v in fare if not arg[2:] or any(v[0].startswith(i) or v[2] == i for i in arg[2:])]
    icone = [(n, disegna(f, k, g)) for n, f, k, g in fare]
    controlla_disegni(icone)
    if prova:
        tavola(icone, 20 if len(icone) > 200 else 12).save(arg[1])
        print(len(icone), "icone in", arg[1])
    else:
        scrivi(icone)


if __name__ == "__main__":
    main()
