#!/usr/bin/env python3
"""Le icone degli obiettivi «usato»: comprare e vendere auto usate. Quattordici serie da quattro gradi e nove imprese; gli attrezzi sono quelli di traguardi.py.

La cornice è il portachiavi di pelle dell'usato: il collo stretto con l'occhiello, il corpo largo, la cucitura che corre dentro il bordo.
Il modulo si carica da traguardi.py (le righe sono in fondo): da solo non scrive niente.
"""
import math

import numpy as np
from scipy import ndimage as nd

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CIPRESSO, CREMA, DX, DY, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, S13, TERRA, VERDE, VERDE_VIVO, VETRO, c, chiave, chiave_inglese,
                       corona, dall_alto, di, freccia, giro, luccica, morbida, pila, poligono, specchia, stellato, valiant)

# ---------------------------------------------------------------------------------------------------- la cornice: il portachiavi di pelle
FORMA = {"usato": poligono(morbida(specchia([(0, -23.6), (5, -23), (8, -20), (9.4, -16.4), (15, -13.6), (20.4, -8), (22.9, 0), (23, 9), (20.8, 17), (15, 21.8), (7, 23.4), (0, 23.6)]), True)) & (np.hypot(DX, DY + 17) > 2.3)}
SMALTO = {"usato": "viola"}
FONDO = {"usato": (di(TERRA, 1, 2, 3, 4, 5), "liscio")}
PROPRI = {}
NOTTI = {}


def cucitura(ic, col=None):
    """Il filo cerato che corre dentro il bordo del portachiavi."""
    d = nd.distance_transform_edt(np.pad(ic.dentro, 1))[1:-1, 1:-1]
    a = np.floor((np.arctan2(DY - 3, DX) / (2 * math.pi) + 0.5) * 34).astype(int) % 2 == 0
    q = ic.dentro & (d > 2) & (d <= 3) & a
    ic.px[q] = col or c(PAGLIA, 8)


# ---------------------------------------------------------------------------------------------------- le cose che tornano in più disegni

def muso(s, x, y, mat, k=1.0, luci="carta", occhi=True):
    """Un'auto degli anni Cinquanta vista di fronte: 26 × 18, le ruote in y."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.r(x - 11 * k, y - 4 * k, 5 * k, 4.4 * k, "gomma", b=1.4), s.r(x + 6 * k, y - 4 * k, 5 * k, 4.4 * k, "gomma", b=1.4)
    s.p(P((-8.6, -10), (-6.4, -17), (-4.6, -18), (4.6, -18), (6.4, -17), (8.6, -10)), mat, b=2), s.p(P((-7, -10.6), (-5.2, -16), (5.2, -16), (7, -10.6)), "vetro", b=1.4, t=0.6)
    s.l(x - 4 * k, y - 11.4 * k, x - 1.6 * k, y - 15 * k, 1, c(VETRO, 13), s=0)
    s.piena(P((-12.4, -8), (-10, -11), (-5, -11.4), (0, -12), (5, -11.4), (10, -11), (12.4, -8), (12.4, -3.4), (8, -2), (-8, -2), (-12.4, -3.4)), mat, b=3 * k)
    if occhi:
        for v in (-1, 1):
            s.e(x + v * 9 * k, y - 7.6 * k, 2.7 * k, mat="argento", b=1), s.e(x + v * 9 * k, y - 7.6 * k, 1.7 * k, mat=luci, b=1, s=0)
    s.r(x - 5.6 * k, y - 8 * k, 11.2 * k, 3.4 * k, "argento", b=1)
    for i in range(4):
        s.r(x + (-4.4 + i * 2.6) * k, y - 7 * k, 1, 1.6 * k, NERO, s=0)
    s.r(x - 13 * k, y - 4 * k, 26 * k, 2.4 * k, "argento", b=1.2)


def stretta(s, k=1.0, oro=False):
    """Due mani che si stringono."""
    s.p([(-19, -6), (-12, -7.4), (-10.4, 6.4), (-19, 9)], "blu", b=2.4), s.p([(19, -6), (12, -7.4), (10.4, 6.4), (19, 9)], "rosso", b=2.4)
    s.p([(-12.6, -7.4), (-9.4, -7.6), (-7.8, 6), (-11, 7)], "bianco", b=1.2), s.p([(12.6, -7.4), (9.4, -7.6), (7.8, 6), (11, 7)], "bianco", b=1.2)
    s.piena([(-9, -5.4), (-3, -6.4), (4, -4.6), (8, -1), (8.4, 3.4), (4, 6.4), (-3, 6), (-8, 4.4)], "pelle", b=3.4)
    for i in range(4):
        s.l(-4 + i * 3.1, 2.6 + (i == 1 or i == 2) * 0.6, -2.6 + i * 3.1, 6.6 + (i == 1 or i == 2) * 0.8, 3, "pelle2", b=1.4)
    s.piena([(9, -5.4), (4, -7), (-1, -6.4), (-4.6, -3), (-3.4, -0.6), (1, -2.4), (5, 0.6), (8, 4)], "pelle2", b=2.6)
    if oro:
        s.r(3.6, 2.6, 2.4, 1.4, "oro", b=1)


def cartellino(s, x, y, w, h, prezzo, mat="carta", barrato=True, k=2):
    """Il cartellino del prezzo, con l'occhiello a sinistra e una riga rossa sopra la cifra."""
    s.p([(x - w / 2, y - h / 2 + 4), (x - w / 2 + 4, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2 + 4, y + h / 2), (x - w / 2, y + h / 2 - 4)], mat, b=1.4, t=0.4)
    s.e(x - w / 2 + 3.4, y, 1.7, mat="ottone", b=1), s.d(x - w / 2 + 3, y - 0.5, NERO)
    s.t(x + 2.4, y + 0.5, prezzo, c(NEUTRO, 3), k)
    if barrato:
        s.l(x - w * 0.24, y + h * 0.3, x + w * 0.43, y - h * 0.3, 1, c(LUCI, 3), s=0)


def signora(s, x, y, k=1.0, vestito="viola"):
    """La signora sulla porta, con la crocchia grigia e il filo di perle: alta 24."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.piena(P((-6.4, 14), (-5.6, 5), (-3.4, 1.6), (3.4, 1.6), (5.6, 5), (6.4, 14)), vestito, b=3, t=1)
    s.e(x, y - 9.4 * k, 2.2 * k, 1.8 * k, "nuvola", b=1.4), s.e(x, y - 4 * k, 4.6 * k, 4.8 * k, "nuvola", b=2), s.e(x, y - 2.6 * k, 3.4 * k, 3.8 * k, "pelle", b=2.4)
    s.d(x - 2, y - 3.4 * k, NERO), s.d(x + 1, y - 3.4 * k, NERO), s.d(x - 1, y - 0.6 * k, c(LUCI, 3), 2, 1)
    for u in (-2.4, -0.4, 1.6):
        s.d(x + u * k, y + 2.4 * k + (u == -0.4), BIANCO)


def quadrifoglio(s, x, y, q, mat="verde", t=0.6):
    """Il quadrifoglio: quattro cuori con la punta al centro e il gambo che gira."""
    s.curva([(x, y), (x + q * 0.1, y + q * 0.8), (x + q * 0.5, y + q * 1.3)], 1.8, mat, t=-1)
    for a in (45, 135, 315, 225):
        q0, q1 = math.cos(math.radians(a)), math.sin(math.radians(a))
        L = lambda u, v: (x + q * (u * q0 - v * q1), y + q * (u * q1 + v * q0))
        s.piena([L(0.04, 0), L(0.5, -0.5), L(0.92, -0.52), L(1.06, -0.24), L(0.9, 0), L(1.06, 0.24), L(0.92, 0.52), L(0.5, 0.5)], mat, b=2.6, t=t), s.l(*L(0.2, 0), *L(0.66, 0), 1, MAT[mat][6], s=0)


def fiocco(s, x, y, k=1.0, mat="rosso"):
    """Il nastro da regalo."""
    for v in (-1, 1):
        s.p([(x + v * 1, y), (x + v * 4 * k, y + 6 * k), (x + v * 7 * k, y + 5 * k), (x + v * 2 * k, y - 1)], mat, b=1.2, t=-0.6)
        s.piena([(x, y), (x + v * 4 * k, y - 4.4 * k), (x + v * 8 * k, y - 4 * k), (x + v * 8.4 * k, y + 0.6 * k), (x + v * 4 * k, y + 1.6 * k)], mat, b=2.4), s.l(x + v * 3 * k, y - 0.8 * k, x + v * 5.6 * k, y - 1.8 * k, 1, MAT[mat][1], s=0)
    s.e(x, y - 0.6 * k, 2 * k, mat=mat, b=1.4, t=0.6)


def tavola_(s, w=30, h=20, mat="legno"):
    """Il cartello di assi sul palo."""
    s.r(-2, 0, 4, 21, mat, b=1.4), s.r(-w / 2, -h / 2 - 2, w, h, mat, b=1.4, t=0.8)
    for i in (1, 2):
        s.r(-w / 2, -h / 2 - 2 + i * h / 3, w, 1, MAT[mat][1], s=0)
    for x in (-w / 2 + 2, w / 2 - 3):
        s.d(x, -h / 2, NERO), s.d(x, h / 2 - 4, NERO)


def cacciato(s, x, y, serio=True):
    """Il cliente messo alla porta, in posa per la foto: cappello, baffi e occhio nero."""
    s.p([(x - 8, y + 10), (x - 5, y + 6), (x + 5, y + 6), (x + 8, y + 10)], "granata", b=1.4, t=1.4), s.p([(x - 2, y + 6), (x + 2, y + 6), (x, y + 9)], BIANCO)
    s.r(x - 4.4, y - 4, 8.8, 10.4, "pelle", b=3, rad=3), s.d(x - 6, y, "pelle", 2, 2), s.d(x + 4, y, "pelle", 2, 2)
    s.r(x - 7, y - 4.4, 14, 1.6, "cuoio", b=1), s.r(x - 4.4, y - 8, 8.8, 4, "cuoio", b=1.6, rad=1), s.r(x - 4.4, y - 5.4, 8.8, 1, NERO, s=0)
    s.d(x - 3, y - 1, NERO, 2, 1), s.d(x + 1, y - 2, c(CIELO, 2), 3, 3), s.d(x + 1, y - 1, NERO, 2, 1), s.d(x - 3, y + 2, NERO, 6, 1), s.d(x - 4, y + 3, NERO, 2, 1), s.d(x + 2, y + 3, NERO, 2, 1)


def scambio(ic, q=15.6, cx=0, cy=4, mat=("turchese", "giallo")):
    """Le due frecce che si rincorrono: una sopra, una sotto."""
    for i, (a, b) in enumerate(((198, 322), (18, 142))):
        with ic.cosa() as s:
            freccia(s, [giro(cx, cy, q, a + (b - a) * k / 5) for k in range(6)], 3, mat[i], 4.6)


def testa_cavallo(s, mat="cuoio", criniera="nero"):
    s.piena([(-10, 16), (-9, 4), (-6, -5), (0, -11), (4, -12), (8, -7), (14, 1), (15, 5), (12, 8), (8, 7), (4, 3), (1, 4), (3, 10), (5, 16)], mat, b=5)
    s.p([(-1, -10), (0.4, -17), (4.4, -11)], mat, b=1.6), s.p([(3, -10.6), (5.6, -15.6), (7, -9)], mat, b=1.6)
    s.piena([(0, -13), (-5, -11), (-10, -5), (-13, 3), (-14, 12), (-10, 15), (-9, 6), (-6, 0), (-3, -6), (2, -9)], criniera, b=2.4)
    s.d(5, -5, NERO, 2, 2), s.d(5, -5, BIANCO), s.d(12, 3, NERO, 1, 2), s.via([(8.6, -5.4), (6, 5)], 1.6, "rosso"), s.via([(3.4, -0.4), (11, 0)], 1.4, "rosso")


def lampadine(s, x, y, w, h, passo=4, accese=True):
    """Le lampadine attorno a un'insegna, una accesa e una no."""
    p = [(x + i, y) for i in range(0, w, passo)] + [(x + w - 1, y + i) for i in range(0, h, passo)] + [(x + w - 1 - i, y + h - 1) for i in range(0, w, passo)] + [(x, y + h - 1 - i) for i in range(0, h, passo)]
    for i, (u, v) in enumerate(p):
        s.d(u, v, (c(PAGLIA, 14) if i % 2 == 0 else c(PAGLIA, 9)) if accese else c(PAGLIA, 7))


def piatto(s, x, y, q, mat="bianco", posate="argento"):
    """Il piatto visto da sopra, con la forchetta e il coltello."""
    s.r(x - q - 5.4, y - 9, 1.8, 19, posate, b=1), s.r(x - q - 7, y - 10, 5, 4, posate, b=1.2), s.d(x - q - 6, y - 12, posate, 1, 4), s.d(x - q - 4.4, y - 12, posate, 1, 4), s.d(x - q - 2.8, y - 12, posate, 1, 4)
    s.p([(x + q + 3.4, y - 12), (x + q + 6.6, y - 9), (x + q + 6.6, y), (x + q + 3.4, y)], posate, b=1.2), s.r(x + q + 3.6, y, 2.4, 10, posate, b=1, t=-0.6)
    s.e(x, y, q, mat=mat, b=2), s.e(x, y, q * 0.72, mat=mat, b=1.4, t=0.4 if mat == "bianco" else -0.6)


def mazzetta(s, x, y, w=16, h=6, fascia="carta"):
    """Un mazzo di banconote con la fascetta: si vede il taglio davanti e la prima banconota sopra."""
    s.r(x - w / 2, y - h, w, h, "verde", b=1, t=-0.8)
    for i in range(1, int(h), 2):
        s.r(x - w / 2, y - h + i, w, 1, MAT["verde"][5], s=0)
    s.p([(x - w / 2, y - h), (x - w / 2 + 3.4, y - h - 4.6), (x + w / 2 + 3.4, y - h - 4.6), (x + w / 2, y - h)], "verde", b=1, t=1)
    s.r(x - 2.4, y - h, 5, h, fascia, b=1), s.p([(x - 2.4, y - h), (x + 1, y - h - 4.6), (x + 6, y - h - 4.6), (x + 2.6, y - h)], fascia, b=1, t=0.4, s=0)


def bistecca(s, x, y, k=1.0):
    """La bistecca con l'osso a T."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.piena(P((-10, -3), (-6, -7.4), (1, -7), (7, -8), (11, -3), (9, 3), (3, 5), (-1, 8.4), (-6, 7), (-10, 3)), "rosata", b=2, t=0.4)
    s.piena(P((-8.4, -2.6), (-5, -5.8), (1, -5.6), (6.4, -6.4), (9.4, -2.8), (7.8, 1.8), (2.4, 3.6), (-1.4, 6.8), (-5.4, 5.6), (-8.4, 2.4)), "granata", b=3, t=1.6)
    s.l(x - 5.6 * k, y - 3.4 * k, x + 4.6 * k, y - 4 * k, 2.6 * k, "osso", t=1), s.l(x - 0.4 * k, y - 3 * k, x - 1.2 * k, y + 2.6 * k, 2.4 * k, "osso", s=0, t=1)


def cuore(s, mat="rosso", tubi="argento"):
    """Il cuore di ghisa: due collettori in alto, i bulloni, le alette."""
    s.r(-8, -15, 4.4, 8, tubi, b=1.6), s.r(-9, -16, 6.4, 2.4, tubi, b=1.2)
    s.via([(4, -8), (4, -13), (10, -13)], 4, tubi), s.r(9.4, -15.6, 2.4, 5.4, tubi, b=1.2)
    s.piena([(0, 13), (-8.4, 6), (-13, -1), (-12.4, -7), (-7.4, -10), (-2.4, -9), (0, -6), (2.4, -9), (7.4, -10), (12.4, -7), (13, -1), (8.4, 6)], mat, b=6, t=0.2)
    s.a(-6.6, -3.4, 4.4, 190, 265, 1.6, MAT[mat][6], s=0)
    for x, y in ((-10, 0), (10, 0), (0, 9)):
        s.e(x, y, 1.4, mat=tubi, b=1)


def cerotto(s, x, y, a=35, k=1.0):
    q0, q1 = math.cos(math.radians(a)), math.sin(math.radians(a))
    L = lambda u, v: (x + k * (u * q0 - v * q1), y + k * (u * q1 + v * q0))
    s.l(*L(-6.4, 0), *L(6.4, 0), 5.4 * k, "pelle", t=0.6), s.p([L(-3, -2.6), L(3, -2.6), L(3, 2.6), L(-3, 2.6)], "osso", b=1, s=0)
    for u in (-6.4, 6.4):
        for v in (-1, 1):
            s.d(*[w - 0.5 for w in L(u, v)], MAT["pelle"][1])


VOLTI = {      # i venditori in otto pixel per dieci: la crocchia, il ciuffo rosso, la paglia, la bandana con la barba, il caschetto, la bustina, gli occhiali, i baffi
    "vedova": ("...hh.../..hhhh../.hhhhhh./.hppppq./.hkppkq./.hppppq./..pmmq../..pppq../.vbbbbv./vvvvvvvv", "nuvola", "pelle", "viola", 5),
    "al": ("..hhhhh./.hhhhhhh/.hhhhpp./.hppppq./..kppkq./..ppppq./..bbbbq./..pppq../.vvvrvv./vvvvrvvv", "arancio", "pelle", "legno", 3),
    "elmer": ("...hh.../..hhhh../..rrrr../hhhhhhhh/..kppk../..pppq../..bbbb../...bb.../.vpppqv./vvvvvvvv", "giallo", "pelle2", "blu", 4),
    "roy": ("..rrrr../.rrbrrr./.rrrrbr./.pppppq./..kppk../..hhhh../.hhhhhh./.hhhhhh./.vhhhhv./vvvhhvvv", "grigio", "pelle", "bianco", 4),
    "delacroix": ("..hhhh../.hhhhhh./.hhpphh./.hppppH./.hkppkH./.hppppH./hhpmmqHh/h.pppq.h/.vvbbvv./vvvvvvvv", "mogano", "pelle2", "turchese", 2),
    "tommy": ("..vvvv../.vvvvvv./.vvbbvv./.hppphh./..kppkq./..ppppq./..pbbpq./...ppq../.vvppvv./vvvvvvvv", "nero", "pelle2", "blu", 2),
    "okafor": ("..hhhh../.hhhhhh./hhhhhhhh/hhpppqhh/hkkpkkqh/hhpppqhh/.hpmmqh./..pppq../.vbbbbv./vvvvvvvv", "nero", "cuoio", "giallo", 1),
    "walt": ("..hhhh../.hhhhhh./.hppphh./.pppppq./..kppkq./..ppppq./.hhhhhh./..pmmq../.vvppvv./vvvvvvvv", "grigio", "pelle", "jeans", 3),
}


def volto(s, x, y, chi):
    righe, capelli, pelle, veste, k = VOLTI[chi]
    s.mappa(x, y, righe, {"h": MAT[capelli][k], "H": MAT[capelli][max(0, k - 1)], "p": MAT[pelle][{"pelle": 5, "pelle2": 4, "cuoio": 3}[pelle]], "q": MAT[pelle][{"pelle": 3, "pelle2": 2, "cuoio": 1}[pelle]], "k": NERO, "m": c(LUCI, 3), "v": MAT[veste][3], "b": BIANCO, "r": ROSSO})


def cornetta(s, x, y, k=1.0, mat="oro"):
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.piena(P((-9, -1), (-7, -4), (-3, -5), (3, -5), (7, -4), (9, -1), (9, 3.4), (4, 3.4), (3.6, -0.6), (-3.6, -0.6), (-4, 3.4), (-9, 3.4)), mat, b=2 * k)


def auto_su(s, x, y, mat, piccola=False):
    """Un'auto vista dall'alto, a mano: sette pixel per dodici, o cinque per otto."""
    m = MAT[mat]
    k = {"a": m[5], "b": m[4], "c": m[3], "d": m[1], "v": c(VETRO, 4), "V": c(VETRO, 11), "l": CREMA, "r": ROSSO}
    s.mappa(x, y, ".aba./abbbc/bVvvc/abbbc/abbbd/bvvvd/bbccd/.rcr." if piccola else ".laaal./aabbbbc/abbbbcc/bVVvvvc/bvvvvvd/aabbbcc/abbbbcd/abbbbcd/bvvvvvd/abbbccd/bbcccdd/.rcccr.", k)


# ==================================================================================================== LE SERIE

def usato_visite(ic, g):
    """La porta di chi vende: chiusa, con l'annuncio cerchiato, col dito sul campanello, e infine aperta prima ancora di suonare."""
    cucitura(ic)
    if g == 3:
        with ic.cosa(1, 4) as s:
            s.r(-13, 11.6, 27, 3.4, "grigio", b=1.2), s.r(-9.6, -15.4, 21.2, 27.4, "bianco", b=1.6), s.r(-7, -13, 16, 25, "giallo", b=4, t=0.8, s=1)
            s.p([(-9, -15), (-18, -12), (-18, 15), (-9, 12)], "turchese", b=1.4, t=-0.4), s.p([(-16, -9.4), (-11.4, -10.8), (-11.4, -3), (-16, -2)], "giallo", b=1), s.p([(-16, 1.4), (-11.4, 0.6), (-11.4, 8.4), (-16, 10)], "petrolio", b=1, t=0.6)
        with ic.cosa(2, 4) as s:
            signora(s, 0, 0, 1)
            s.l(5, 4, 9.4, -2, 2.6, "viola", t=1), s.e(10, -4, 2, 2.2, "pelle", b=1.4)
        with ic.cosa(-1, 13) as s:            # la torta, appena uscita dal forno
            s.e(0, 1, 7.6, 2, "argento", b=1.2), s.p([(-6, 0.4), (-5, -3), (5, -3), (6, 0.4)], "arancio", b=1.4), s.e(0, -3, 5.4, 1.8, "granata", b=1, t=1.4), s.l(-4, -3, 4, -3, 1, AMBRA, s=0)
        with ic.cosa(ombra=False) as s:
            s.piena([(15, 1.6), (11.6, -1.6), (12, -4.4), (14, -4.6), (15, -3), (16, -4.6), (18, -4.4), (18.4, -1.6)], "rosso", b=1.6)
        return
    with ic.cosa((0, 1, -4)[g], 4) as s:
        s.r(-12, 11.6, 24, 3.4, "grigio", b=1.2)
        s.r(-9.6, -15.4, 19.2, 27.4, "bianco", b=1.6)
        s.r(-7, -13, 14, 25, "turchese", b=1.4, t=-0.4)
        for x in (-5, 0.8):
            s.r(x, -11, 4.4, 7, "giallo" if g else "vetro", b=1, t=0 if g else 0.6), s.r(x, 1.6, 4.4, 8, "petrolio", b=1, t=0.6)
        s.r(-3, -2.4, 6, 1.8, "ottone", b=1), s.e(5, 0.6, 1.4, mat="oro", b=1)
    if g:
        with ic.cosa(-9 if g == 1 else -11, 11 if g == 1 else 13, 1 if g == 1 else 0.8, rot=-10) as s:
            s.r(-8, -7, 17, 13, "carta", b=1), s.r(-6.4, -5.4, 14, 2, c(NEUTRO, 4), s=0)
            for y in (-2, 0, 2, 4):
                s.r(-6.4, y, 5, 1, c(NEUTRO, 7), s=0)
            s.r(1, -1.6, 5, 1.6, c(MARE, 6), s=0), s.r(0, 0, 7, 2, c(MARE, 6), s=0), s.d(1, 2, NERO), s.d(5, 2, NERO), s.a(3.4, 0.8, 5, 0, 360, 1.4, ROSSO, s=0)
    if g == 2:
        with ic.cosa(ombra=False) as s:
            for q in (6, 9):
                s.a(11, -5, q, 215, 325, 1.4, BIANCO)
        with ic.cosa(11, -4) as s:
            s.r(-3.4, -4, 7, 9, "ottone", b=1.2), s.e(0, 0, 2, mat="rosso", b=1.4)
        with ic.cosa(13, 7, rot=-10) as s:
            s.r(-4, 8, 11, 7, "blu", b=1.6), s.r(-3.6, 6, 10, 2.6, "bianco", b=1)
            s.piena([(-3.4, 7), (-3.6, 2), (-1.6, -0.6), (5, 0), (6.6, 3), (6, 7)], "pelle", b=2.4), s.r(-3.2, -7, 3.4, 10, "pelle", b=1.4, rad=1.6)
            for i in range(3):
                s.r(0.4 + i * 2.1, 0.6 + i * 0.4, 2, 4, "pelle", b=1, rad=1, t=-0.3)
            s.d(-2.4, -6, BIANCO, 1, 2)


def usato_compra(ic, g):
    """La stretta di mano: da sola, con la chiave, con l'auto appena presa, con la rimessa che non basta più."""
    cucitura(ic)
    if g == 1:
        with ic.cosa(-1, 12.4, rot=-90) as s:
            s.r(-1.6, -2, 3.4, 15, "oro", b=1.4), s.r(1, 6, 3.4, 2, "oro", b=1), s.r(1, 10, 3.4, 2, "oro", b=1), s.e(0, -5, 5.4, mat="oro", b=2), s.e(0, -6, 1.8, mat=NERO)
        with ic.cosa(-13, 13) as s:
            s.a(2, 0, 3, 0, 360, 1.2, "argento"), s.r(-5, 0, 6, 6, "rosso", b=1.4, rad=1.4)
    if g >= 2:
        for x, y, m, k in ([(0, 4, "giallo", 1)] if g == 2 else [(-10.6, -0.6, "turchese", 0.68), (10.6, -0.6, "arancio", 0.68), (0, 4.4, "giallo", 0.74)]):
            with ic.cosa() as s:
                muso(s, x, y, m, k)
    with ic.cosa(0, (3, -2.6, 10, 11)[g], (1, 0.94, 0.94, 0.92)[g]) as s:
        stretta(s, oro=g == 3)
    if g == 0:
        with ic.cosa(ombra=False) as s:
            for a in (-120, -90, -60):
                s.l(*giro(0, 3, 10, a), *giro(0, 3, 13.4, a), 1.6, "giallo")


def usato_occhio(ic, g):
    """La lente: sulla ruggine, con l'occhio del falco, coi raggi X, e poi anche al telefono."""
    cucitura(ic)
    x, y, q = ((-3, 2, 12.6), (-3, 2, 12.6), (-3, 2, 12.6), (-5, 0, 11.6))[g]
    with ic.cosa(x, y) as s:
        s.l(9, 9, 17, 17, 5, "mogano", t=0.8), s.l(8, 8, 11, 11, 4, "ottone")
        s.e(0, 0, q, mat=("ottone", "argento", "oro", "oro")[g], b=2)
        v = s.M_e(0, 0, q - 2.4)
        P = lambda m, mat, b=2, **k: s.metti(m & v, mat, b, **k)
        if g == 0:
            P(v, "turchese", 1, t=0.4, s=1), P(s.M_r(-14, -3, 28, 2.4), "argento", 1), P(s.M_r(2, -14, 1, 11), MAT["turchese"][1], s=0)
            P(s.M_p(morbida([(-7, 4), (-4, 1), (0, 2), (3, 1), (6, 4), (4, 7), (0, 8), (-5, 8)], True)), "cuoio", 2), P(s.M_e(-2, 4.6, 2), "arancio", 1), P(s.M_e(2.4, 5, 1.2), NERO)
        elif g == 1:
            P(v, "cuoio", 1, t=0.6)
            for u, w in ((-7, 6), (-3, 8.4), (2, 9), (7, 7), (-9, 3)):
                P(s.M_l(u, w, u + 1, w + 3, 1), MAT["cuoio"][1], s=0)
            P(s.M_e(1, 1.4, 6.6), "nero", 1), P(s.M_e(1, 1.4, 5.4), "giallo", 3), P(s.M_e(1.4, 1.4, 2.6), NERO), P(s.M_e(0, 0, 1), BIANCO, s=0)
            P(s.M_p([(-12, -12), (12, -12), (12, -4.4), (4, -3.4), (-12, 1.4)]), "mogano", 2, t=0.4), P(s.M_l(-11, 0.4, 4, -4, 1), MAT["mogano"][6], s=0)
        else:
            P(v, c(MARE, 1)), P(s.M_e(-1, -1, 8), c(MARE, 2), s=0)
            o = MAT["platino"]
            P(s.M_r(-5, -8, 10, 7, 1.4), o[4], s=0), P(s.M_r(-5, -6, 10, 1), c(MARE, 2), s=0), P(s.M_r(-5, -4, 10, 1), c(MARE, 2), s=0), P(s.M_l(0, -1, 2, 6, 2.4), o[3], s=0), P(s.M_e(2.4, 6.4, 3.4), o[4], s=0), P(s.M_e(2.4, 6.4, 1.6), c(MARE, 1), s=0)
            P(s.M_r(-8, -9.6, 1.6, 17), o[2], s=0), P(s.M_r(6.6, -9.6, 1.6, 12), o[2], s=0), P(s.M_l(-3, -8, 0, -4, 1), ROSSO, s=0)
        P(s.M_a(0, 0, q - 4.4, 190, 250, 1.4), BIANCO, s=0)
    if g == 3:
        with ic.cosa(ombra=False) as s:       # tossisce
            s.nuvola([(12, -9, 3.4), (15.4, -7.4, 2.6), (9.4, -7.6, 2.2)], "nuvola", b=2.4), s.nuvola([(17, -1, 2.6), (19.4, 0, 2)], "nuvola", b=2)
        with ic.cosa(3.4, 10, rot=-40) as s:
            s.piena([(-14, -2), (-12, -5), (-5, -6), (5, -6), (12, -5), (14, -2), (14, 4), (7, 4), (6, -0.6), (-6, -0.6), (-7, 4), (-14, 4)], "rosso", b=2.4), s.r(-14.4, 3, 8, 2.2, "granata", b=1, t=1), s.r(6.4, 3, 8, 2.2, "granata", b=1, t=1)
            s.l(-9, -4.4, 8, -4.6, 1, MAT["rosso"][5], s=0)


def usato_sconto(ic, g):
    """Il cartellino sbarrato: col resto, con la lingua sciolta, con la faccia di bronzo, col portafoglio e il suo avvocato."""
    cucitura(ic)
    if g == 0:
        with ic.cosa(0, -1) as s:
            cartellino(s, 0, 0, 29, 17, "99")
        with ic.cosa(ombra=False) as s:
            s.curva([(-11, -1), (-16, -4), (-15, -9), (-9, -10)], 1.2, "bianco")
        with ic.cosa(2, 12) as s:
            s.e(-7, 2, 4, mat="argento", b=1.6), s.e(-7, 2, 2, mat=MAT["argento"][2], s=0), s.e(6, 1, 4.6, mat="oro", b=1.6), s.t(6.4, 1.4, "1", MAT["oro"][0])
    elif g == 1:
        with ic.cosa(-1, -4) as s:
            cartellino(s, 0, 0, 30, 15, "75", "giallo")
        with ic.cosa(1, 11, 0.92) as s:
            s.piena([(-12, 0), (-6, -5), (-2, -6), (0, -5), (2, -6), (6, -5), (12, 0), (6, 5), (0, 6.4), (-6, 5)], "rosso", b=2.6), s.piena([(-8.4, 0), (-3, -2.6), (3, -2.6), (8.4, 0), (4, 3), (-4, 3)], NERO), s.piena([(-7, -0.6), (-3, -2.4), (3, -2.4), (7, -0.6), (3, 0.2), (-3, 0.2)], BIANCO, s=0)
            s.piena([(-3, 1), (4, 1), (6.4, 6), (5, 11), (1, 11.4), (-1, 7)], "rosa", b=2.4, t=1.4), s.l(1.6, 2, 2.8, 8, 1, MAT["rosa"][2], s=0)
    elif g == 2:
        with ic.cosa(-3, -1) as s:
            s.piena([(-12, -8), (-5, -9), (0, -8), (5, -9), (12, -8), (12, 1), (8, 10), (0, 14), (-8, 10), (-12, 1)], "bronzo", b=5, t=0.6)
            for v in (-1, 1):
                s.piena([(v * 3, -1.4), (v * 6, -4), (v * 9, -2), (v * 6, 0)], NERO), s.via([(v * 2.6, -5), (v * 6, -7), (v * 9.4, -5)], 1.4, "bronzo", t=1.6)
            s.p([(-1.4, -4), (1.4, -4), (2.6, 2.4), (-2.6, 2.4)], "bronzo", b=1.6, t=1.2), s.piena([(-8.4, 2.6), (0, 4.6), (8.4, 2.6), (4.4, 9.4), (-4.4, 9.4)], NERO), s.piena([(-6.4, 4), (0, 5.4), (6.4, 4), (3, 6.6), (-3, 6.6)], BIANCO, s=0)
        with ic.cosa(8, 13) as s:
            cartellino(s, 0, 0, 25, 13, "50", "bianco")
    else:
        with ic.cosa(0, 7) as s:
            for x, a in ((-6, -8), (0, 0), (6, 8)):
                s.p([(x - 6, -8), (x + 6, -8), (x + 6 + a * 0.2, -14 + abs(a) * 0.2), (x - 6 + a * 0.2, -14 + abs(a) * 0.2)], "verde", b=1.2)
            s.r(-15, -8, 30, 18, "cuoio", b=2.6, rad=2.4, t=0.6), s.r(-15, 0, 30, 1, MAT["cuoio"][0], s=0), s.r(7, -2, 9, 6, "cuoio", b=1.6, rad=1.6, t=1.2), s.e(11, 1, 1.6, mat="oro", b=1)
        with ic.cosa(-4, 11) as s:
            cartellino(s, 0, 0, 20, 13, "9", "bianco", False)
        with ic.cosa(-3, -6, rot=-24) as s:
            s.r(3, -1.6, 17, 3.4, "legno", b=1.4), s.r(-5, -6, 10, 12, "mogano", b=2, t=1), s.r(-6, -7, 12, 2.6, "oro", b=1.2), s.r(-6, 4.6, 12, 2.6, "oro", b=1.2)


def usato_affari(ic, g):
    """L'auto col fiocco, quasi regalata: poi il quadrifoglio, il naso da tartufi, la mascherina del rapinatore."""
    cucitura(ic)
    if g == 0:
        with ic.cosa(0, 17, 1.24) as s:
            muso(s, 0, 0, "turchese"), s.r(-1.2, -11.6, 2.4, 3.4, "rosso", b=1)
        with ic.cosa(0, -6) as s:
            fiocco(s, 0, 0, 1.1)
    elif g == 1:
        with ic.cosa(2, 19, 1.08) as s:
            muso(s, 0, 0, "turchese")
        with ic.cosa(8, 1) as s:
            fiocco(s, 0, 0, 0.86)
        with ic.cosa(-7, -1) as s:
            quadrifoglio(s, 0, 0, 9.4)
    elif g == 2:
        with ic.cosa(8, 3, 0.86) as s:
            muso(s, 0, 0, "bianco")
        with ic.cosa(8, -11) as s:
            fiocco(s, 0, 0, 0.7)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 15, 48, 10, "bosco", b=1, t=-1, s=0)
        with ic.cosa(-6, 5) as s:             # il segugio, col naso a terra
            s.piena([(-14, -4), (-10, -10), (-2, -10), (4, -5), (11, 2), (14, 6), (12.4, 10), (6, 10.6), (-1, 8), (-6, 12), (-13, 12)], "cuoio", b=4, t=1), s.piena([(4, 4.4), (10, 4), (13, 8), (11, 10.6), (6, 10.6), (2, 7.6)], "osso", b=2)
            s.piena([(-5, -8), (-1, -4), (-1, 5), (-5, 10), (-9, 6), (-10, -3)], "mogano", b=3, t=0.8), s.e(13, 5, 2.8, 2.4, "nero", b=1.6, t=1), s.d(12, 4, BIANCO)
            s.d(2, -3, BIANCO, 3, 2), s.d(3, -3, NERO, 2, 2), s.l(1, -5, 5, -4, 1, MAT["cuoio"][1], s=0)
        with ic.cosa(12, 16) as s:
            s.nuvola([(-1.4, 0, 2.8), (1.6, -0.6, 2.8), (0.4, 1, 2.6)], "mogano", b=2.4, t=0.4), s.d(-1, -2, MAT["mogano"][6], 2, 1)
        luccica(ic, 16, 11, 1)
    else:
        with ic.cosa(-1, 16, 1.2) as s:
            muso(s, 0, 0, "bianco", occhi=False)
            s.piena([(-14, -11.4), (-7, -12), (0, -10.4), (7, -12), (14, -11.4), (12.4, -6.4), (7, -5.4), (2, -7.4), (-2, -7.4), (-7, -5.4), (-12.4, -6.4)], "nero", b=2, t=0.8)
            for v in (-1, 1):
                s.p([(v * 3, -7.6), (v * 5, -10), (v * 11, -10.6), (v * 10, -7.4), (v * 6, -6.4)], "carta", b=1, t=0.6), s.d(v * 6.4 - 1, -9, NERO, 2, 2)
        with ic.cosa(-1, -6) as s:
            fiocco(s, 0, 0, 1)
        with ic.cosa(13, 13, 0.6) as s:       # il bottino
            s.piena([(-4, -8), (4, -8), (9, -2), (11, 6), (8, 11), (-8, 11), (-11, 6), (-9, -2)], "legno", b=5, t=1.4), s.p([(-6, -13), (0, -11), (6, -13), (3, -7), (-3, -7)], "legno", b=1.6, t=1.4), s.r(-5, -8.6, 10, 2.4, "rosso", b=1), s.t(0.6, 2, "$", c(VERDE, 5))


def usato_cacciato(ic, g):
    """Il cartello all'ingresso: la mano che indica l'uscita, lo stivale nel divieto, la foto segnaletica, la foto e il cane."""
    cucitura(ic)
    with ic.cosa(0, 0 if g < 2 else -1) as s:
        tavola_(s, 34 if g < 2 else 28, 20)
        if g == 0:
            s.r(-15, -10, 30, 15, "petrolio", b=1, t=-0.6)
            s.r(-14, -7, 5, 9, "blu", b=1.4), s.r(-9.4, -6.4, 2.4, 8, "bianco", b=1)
            s.piena([(-7, -6), (1, -6.4), (4, -4), (4, 1), (0, 2.6), (-7, 1.6)], "pelle", b=2.4), s.r(1, -6, 13, 3.4, "pelle", b=1.4, rad=1.6)
            for i in range(3):
                s.r(-1 + i * 0.2, -2.6 + i * 1.8, 5, 1.8, "pelle", b=1, rad=0.8, t=-0.4)
            s.r(-5, -8.4, 5, 3, "pelle", b=1.4, rad=1.4, t=0.6)
        elif g == 1:
            s.e(0, -1.4, 12.4, mat="bianco", b=1.4, t=0.6), s.a(0, -1.4, 11.2, 0, 360, 3, "rosso"), s.l(7.6, -9, -7.6, 6.2, 3, "rosso")
        else:
            s.r(-11.4, -13, 23, 20, "bianco", b=1), s.r(-10, -11.6, 20, 17, c(MARE, 7), s=0)
            for i in range(4):
                s.r(-10, -10 + i * 4, 20, 1, c(MARE, 5), s=0)
            cacciato(s, 0, -4)
    if g == 1:
        with ic.cosa(-1.4, -1.6, 0.8, rot=-14) as s:          # lo stivale, che ha appena finito
            s.piena([(-6, -10), (0.4, -10), (1, -4), (3, -1), (8, 0.4), (10, 3), (9.6, 5), (-5.4, 5), (-5, 0)], "mogano", b=3, t=0.4), s.r(-6, 4.4, 16.4, 2.4, "nero", b=1, t=0.4), s.r(-6, 5, 5, 3.6, "nero", b=1, t=0.4), s.r(-6.6, -11, 7.6, 2.8, "cuoio", b=1.2, t=1)
        with ic.cosa(ombra=False) as s:
            for x0, y0, x1, y1 in ((11, 9, 15, 11), (10, 13, 13, 17), (14, 5, 18, 5)):
                s.l(x0, y0, x1, y1, 1.6, "giallo")
    if g == 2:
        with ic.cosa(0, 7) as s:
            s.r(-10, -3.4, 20, 8, "nero", b=1, t=0.6), s.t(0.4, 0.6, "1515", BIANCO)
    if g == 3:
        with ic.cosa(0, 10) as s:             # Rex
            for v in (-1, 1):
                s.piena([(v * 6, -8), (v * 9, -12.4), (v * 12, -9), (v * 10, -3)], "cuoio", b=2, t=-0.4)
            s.piena([(-10, -7), (-4, -10), (4, -10), (10, -7), (11, 0), (12, 5), (7, 9), (-7, 9), (-12, 5), (-11, 0)], "cuoio", b=4, t=0.8), s.p([(-1.4, -10), (1.4, -10), (2, -3), (-2, -3)], "osso", b=1.4)
            for v in (-1, 1):
                s.d(v * 5 - 1.5, -5, AMBRA, 3, 2), s.d(v * 4.6 - 0.5, -5, NERO, 1, 2), s.l(v * 1.8, -4.4, v * 8, -7.4, 2, "mogano", s=0)
                s.piena([(v * 0.4, -1), (v * 6, -1), (v * 10, 4), (v * 7, 6), (v * 1, 3.4)], "osso", b=2.4)
            s.e(0, -1.4, 3, 2, "nero", b=1.4, t=1), s.d(-1, -2.6, BIANCO)
            s.piena([(-6, 4), (0, 3), (6, 4), (4, 7.6), (-4, 7.6)], c(LUCI, 1))
            for x in (-5, -2, 1, 4):
                s.p([(x - 0.8, 4), (x + 1.6, 4), (x + 0.4, 7)], BIANCO, s=0)
        with ic.cosa(0, 20) as s:
            s.r(-10, -1.4, 20, 3, "rosso", b=1)
            for x in range(-8, 10, 4):
                s.d(x - 0.5, -1, BIANCO, 2, 2)


def usato_permuta(ic, g):
    """Le due frecce dello scambio: fra due chiavi, fra due auto, fra un'auto e un cavallo, fra una graffetta e una casa."""
    cucitura(ic)
    if g < 2:
        scambio(ic)
    if g == 0:
        for x, m, a in ((-6, "oro", 14), (6, "argento", -14)):
            with ic.cosa(x, 2, 0.94, rot=a) as s:
                chiave(s, 0, 0, m)
    elif g == 1:
        with ic.cosa(-7, 6, 0.78) as s:
            muso(s, 0, 0, "rosso")
        with ic.cosa(7, 15, 0.78) as s:
            muso(s, 0, 0, "bianco")
    elif g == 2:
        with ic.cosa(-6, 2, 0.84) as s:
            testa_cavallo(s, "bianco", "nero")
        with ic.cosa(10, 14.4, 0.68) as s:
            muso(s, 0, 0, "rosso")
        scambio(ic, 16, 1, 3.6)
    else:
        with ic.cosa() as s:
            freccia(s, [(-15, -3), (-13, -9), (-7, -12)], 3, "turchese", 4.6)
        with ic.cosa() as s:
            freccia(s, [(8, 18), (0, 20), (-8, 18.4)], 3, "giallo", 4.6)
        with ic.cosa(7, 4) as s:
            s.r(6, -13, 4, 8, "mogano", b=1.2, t=1), s.r(-9, -5, 19, 15, "carta", b=1.4, t=0.4), s.p([(-12, -4), (0.4, -14.6), (13, -4)], "rosso", b=2), s.r(-2.6, 2, 5.6, 8, "turchese", b=1), s.d(1, 5, AMBRA)
            for x in (-7.6, 4.4):
                s.r(x, -1, 4, 5, "giallo", b=1), s.r(x + 1.6, -1, 1, 5, MAT["carta"][2], s=0)
            s.r(-11, 10, 23, 2, "bosco", b=1, t=1)
        with ic.cosa(-13, 7) as s:            # la graffetta
            s.via([(-1.5, 4), (-1.5, -5), (0, -6.5), (1.5, -5), (1.5, 7), (0, 8.5), (-3, 8.5), (-4.5, 7), (-4.5, -8), (-3, -9.5), (3, -9.5), (4.5, -8), (4.5, 5)], 1, BIANCO, s=0)
            s.metti(s.m & (s.U > 1), MAT["argento"][3], s=0)


def usato_vendute(ic, g):
    """Il cartello VENDUTA: appeso, sopra l'auto, con le bandierine, con le lampadine e la corona."""
    cucitura(ic)
    y = (4, -3, 0, 0)[g]
    if g == 0:
        with ic.cosa(ombra=False) as s:
            s.via([(-13, -4), (0, -12), (13, -4)], 1.4, "argento"), s.e(0, -12, 2, mat="ottone", b=1)
    if g == 1:
        with ic.cosa(0, 18, 1.06) as s:
            muso(s, 0, 0, "turchese")
    if g >= 2:
        for x, m in ((-9, "giallo"), (9, "turchese")) if g == 2 else ((-10, "giallo"), (10, "turchese")):
            with ic.cosa(x, 19, 0.76) as s:
                muso(s, 0, 0, m)
    if g == 3:
        with ic.cosa(0, 19, 0.84) as s:
            muso(s, 0, 0, "bianco")
    with ic.cosa(0, y) as s:
        s.r(-19, -9, 38, 17, "rosso", b=1.6, rad=2 if g else 1)
        s.t(0.5, 0, "SOLD", AVORIO, 2)
        if g >= 2:
            lampadine(s, -18, -8, 36, 15)
    if g == 2:
        with ic.cosa(ombra=False) as s:
            s.curva([(-18, -13), (-8, -9.6), (0, -9), (8, -9.6), (18, -13)], 1, AVORIO)
            for i, x in enumerate((-15, -9, -3, 3, 9, 15)):
                w = -9.6 - abs(x) ** 2 * 0.011
                s.p([(x - 2.6, w), (x + 2.6, w), (x, w + 4)], ("giallo", "turchese", "bianco")[i % 3], b=1)
    if g == 3:
        with ic.cosa(0, -9) as s:
            corona(s, 0, 0, 17, 9, "oro", "rosso")


def usato_colpo(ic, g):
    """Il guadagno servito in tavola: una banconota, la mazzetta dell'affitto, la bistecca, il piatto d'oro che trabocca."""
    cucitura(ic)
    if g < 3:
        with ic.cosa(0, 4) as s:
            piatto(s, 0, 0, (12, 12, 13)[g])
    if g == 0:
        with ic.cosa(0, 4, rot=-14) as s:
            s.r(-8.4, -4.6, 17, 9.4, "verde", b=1, t=0.6), s.r(-7, -3.2, 14, 6.6, MAT["verde"][2], s=0), s.e(0, 0, 3.4, mat="verde", b=1, t=1.6), s.t(0.4, 0.4, "$", c(VERDE, 3))
    elif g == 1:
        with ic.cosa(-1, 11) as s:
            mazzetta(s, 0, 0, 17, 6)
        with ic.cosa(0, -1) as s:             # la casetta dell'affitto
            s.r(-4.6, -3, 9.4, 7, "carta", b=1), s.p([(-7, -2.4), (0, -9), (7, -2.4)], "rosso", b=1.4), s.r(-1.4, 0, 3, 4, "blu", b=1)
    elif g == 2:
        with ic.cosa(0, 5) as s:
            bistecca(s, -1, 0, 1.1)
        with ic.cosa(6, -3) as s:
            s.l(0, 6, 0, -8, 1, "legno", t=1), s.r(0.6, -9, 11, 7, "verde", b=1, t=0.8), s.e(6, -5.6, 2, mat=MAT["verde"][6], s=0)
    else:
        with ic.cosa(0, 9) as s:
            s.e(0, 4, 19, 6.4, "oro", b=2), s.e(0, 3, 15, 4.4, "oro", b=1.4, t=-1)
        for x, y, f in ((-7.4, 13, "carta"), (6.4, 13, "carta"), (-0.6, 6, "rosso")):
            with ic.cosa() as s:
                mazzetta(s, x - 1, y, 12.4, 6, f)
        with ic.cosa(2, -5, rot=16) as s:     # la campana, alzata di colpo
            s.metti(s.M_e(0, 3, 13, 11) & (s.V < 2), "argento", 4), s.r(-14, 1.4, 28, 2.4, "argento", b=1.2), s.e(0, -9, 2, mat="oro", b=1.4), s.a(-1, 3, 9, 200, 250, 1.6, BIANCO, s=0)
        luccica(ic, -17, 1), luccica(ic, 17, 9, 1)


def usato_guadagno(ic, g):
    """L'auto in cima alle monete: la pila bassa, quella alta, il libro mastro, il toro della borsa."""
    cucitura(ic)
    if g == 2:
        with ic.cosa(0, 12) as s:             # il libro mastro aperto, dare e avere
            s.p([(-18, -5), (0, -3), (18, -5), (18, 6), (0, 8), (-18, 6)], "mogano", b=1.4, t=1), s.p([(-16.4, -6), (-8, -7), (0, -4.4), (0, 6), (-8, 4), (-16.4, 5)], "carta", b=1.4), s.p([(16.4, -6), (8, -7), (0, -4.4), (0, 6), (8, 4), (16.4, 5)], "carta", b=1.4, t=0.4)
            for i in range(3):
                s.d(-14, -3 + i * 2.4, c(NEUTRO, 5), 6, 1), s.d(-7, -3 + i * 2.4, c(LUCI, 3), 4, 1), s.d(3, -3 + i * 2.4, c(NEUTRO, 5), 5, 1), s.d(10, -3 + i * 2.4, c(VERDE, 6), 4, 1)
    pile = ([(0, 17, 4)], [(-9, 17, 3), (6, 17, 7)], [(-11, 8, 2), (-1, 9, 4), (10, 8, 7)], [(-14, 17, 4), (14, 17, 6)])[g]
    for x, y, n in pile:
        with ic.cosa() as s:
            pila(s, x, y, n, (12.4, 7, 5, 4.6)[g], "oro")
    if g < 3:
        x, y, n = pile[-1]
        with ic.cosa(x if g < 2 else x - 1, y - n * 2 + 1.6, (1, 0.8, 0.56)[g]) as s:
            muso(s, 0, 0, ("rosso", "rosso", "rosso")[g])
    if g in (1, 2):
        with ic.cosa() as s:
            freccia(s, ([(-14, 7), (-12, 0), (-8, -6)], [(-14, 1), (-9, -3), (-5, -9)])[g - 1], 2.4, "verde", 4.2)
    if g == 3:
        with ic.cosa(0, -1, 0.6) as s:
            muso(s, 0, 0, "rosso")
        with ic.cosa(0, 8.4) as s:            # il toro
            for v in (-1, 1):
                s.curva([(v * 5, -5), (v * 12, -6), (v * 14, -13)], 3.4, "osso"), s.piena([(v * 6, -3), (v * 13, -3), (v * 11, 1), (v * 6, 0)], "ottone", b=1.6)
            s.piena([(-7, -7), (0, -9), (7, -7), (7, 0), (5, 7), (5.4, 11), (0, 13.4), (-5.4, 11), (-5, 7), (-7, 0)], "oro", b=4)
            s.piena([(-3, -9), (0, -11), (3, -9), (1.4, -4), (-1.4, -4)], "ottone", b=1.4), s.piena([(-5, 8), (0, 6), (5, 8), (4, 12.4), (-4, 12.4)], "sabbia", b=2)
            for v in (-1, 1):
                s.d(v * 4 - 1, -1, NERO, 2, 2), s.l(v * 1.8, -1.4, v * 6, -3.4, 1.4, MAT["oro"][0], s=0), s.d(v * 2.4 - 0.5, 9, NERO, 1, 2)
            s.a(0, 12, 2.6, 0, 180, 1.2, "argento")


def usato_onesta(ic, g):
    """La scheda col disegno dell'auto e i difetti cerchiati in rosso: poi la penna, la mano alzata, il sigillo e la chiave d'oro."""
    cucitura(ic)
    x = (0, -1, -4, -2)[g]
    with ic.cosa(x, 4) as s:
        s.r(-13, -13, 26, 29, "mogano" if g < 3 else "viola", b=2, rad=1.6, t=1), s.r(-11, -10.4, 22, 24.4, "carta", b=1, t=0.4)
        s.r(-5, -15, 10, 4.4, "argento" if g < 3 else "oro", b=1.4, rad=1)
        for i in range(3 if g else 2):
            y = 5 + i * 3
            s.r(-6, y, (13, 10, 12)[i], 1, c(NEUTRO, 6), s=0)
            if g:
                s.d(-10, y - 1, VERDE_VIVO), s.d(-9, y, VERDE_VIVO), s.d(-8, y - 1, VERDE_VIVO), s.d(-7, y - 2, VERDE_VIVO)
            else:
                s.d(-10, y - 1, c(NEUTRO, 8), 2, 2)
    with ic.cosa(x, 7.4, 0.52, ombra=False, filo=False) as s:
        valiant(s, "blu")
    with ic.cosa(x, 7, ombra=False, filo=False) as s:
        s.a(6.4, -4.6, 3.8, 0, 360, 1.4, ROSSO, s=0)
        if g:
            s.a(-6, -3, 3.4, 0, 360, 1.4, ROSSO, s=0)
    if g == 1:
        with ic.cosa(10, 10, rot=34) as s:
            s.r(-2.2, -15, 4.4, 17, "blu", b=1.8), s.r(-2.2, -3, 4.4, 2, "oro", b=1), s.p([(-2, 2), (2, 2), (0, 8.4)], "oro", b=1), s.r(1.6, -14, 1.2, 8, "oro", b=1)
    if g == 2:
        with ic.cosa(11, 7) as s:             # la mano alzata del giuramento
            s.r(-5.6, 7, 11.4, 6, "blu", b=1.6), s.r(-5, 5, 10, 2.6, "bianco", b=1)
            for i, (u, h) in enumerate(((-4.6, 9), (-2, 11), (0.6, 10.4), (3.2, 8))):
                s.r(u, -3 - h + 2, 2.6, h, "pelle", b=1.2, rad=1.2)
            s.piena([(-4.8, -3), (5.6, -3), (5.4, 3), (4, 6), (-4, 6), (-5, 2)], "pelle", b=2.4), s.l(-5, 3.4, -8, -1, 2.8, "pelle")
    if g == 3:
        with ic.cosa(ombra=False) as s:
            s.e(-2, -12, 8, 2.6, "giallo", b=1, t=0.6), s.togli(s.M_e(-2, -12, 5.6, 1.2))
        with ic.cosa(11, 6, 1.06, rot=-20) as s:
            chiave(s, 0, 0, "oro")
        with ic.cosa(-10, 14) as s:
            s.p([(-3, 1), (0, 1), (-1, 8), (-3, 6), (-5, 7)], "rosso", b=1), s.p([(3, 1), (0, 1), (1, 8), (3, 6), (5, 7)], "rosso", b=1), s.p(stellato(0, 0, 6, 4.8, 10), "rosso", b=2, t=0.4), s.p(stellato(0, 0, 3, 1.4), AMBRA, s=0)


def usato_riparati(ic, g):
    """Il cuore a motore: col cerotto, coi ferri, in rianimazione, e poi con le ali."""
    cucitura(ic)
    if g == 1:
        with ic.cosa(0, 5) as s:
            chiave_inglese(s, -15, -12, 14, 12, 3.6)
        with ic.cosa(0, 5, rot=45) as s:
            s.r(-1.2, 4, 2.4, 14, "argento", b=1), s.r(-1.8, 17, 3.6, 2.4, "argento", b=1), s.r(-3, -22, 6, 13, "giallo", b=2, rad=2)
    if g == 3:
        with ic.cosa(ombra=False) as s:
            for a in range(-170, 0, 20):
                s.l(*giro(0, 3, 15, a), *giro(0, 3, 19, a), 1.6, "giallo")
        with ic.cosa(0, 2) as s:
            for v in (-1, 1):
                s.piena([(v * 4, -1), (v * 9, -8), (v * 17, -12), (v * 22.4, -11), (v * 22.6, -7), (v * 20, -5), (v * 21, -2), (v * 18, 0), (v * 18.4, 3), (v * 15, 4.4), (v * 14, 7.4), (v * 6, 6)], "bianco", b=3, t=0.6)
                for q in ([(20, -5), (13, -5), (9, -2)], [(18, 0), (13, -0.4), (9, 2)], [(15, 4.4), (12, 3.6), (9, 4.4)]):
                    s.via([(v * u, w) for u, w in q], 1, MAT["bianco"][1], s=0)
    with ic.cosa((0, 0, -4, 0)[g], (6, 5, 3, 6)[g], (1.06, 0.88, 0.92, 0.94)[g]) as s:
        cuore(s, "rosso", "argento" if g < 3 else "oro")
        if g == 0:
            cerotto(s, 1, 0, 38), cerotto(s, 1, 0, -38)
        elif g == 1:
            cerotto(s, 0, 0, -30, 0.94)
    if g == 2:
        with ic.cosa(0, 11) as s:             # il monitor col battito
            s.r(-15, -4, 30, 12, "grigio", b=1.6, rad=2), s.r(-13, -2.4, 26, 8.6, c(VERDE, 1), s=1), s.via([(-13, 3), (-6, 3), (-4, 1), (-2, 4), (0, -2), (2, 5.6), (4, 3), (12.6, 3)], 1, VERDE_VIVO, s=0)
        with ic.cosa(ombra=False) as s:       # la flebo d'olio
            s.via([(13, 8), (13, -2)], 1.2, "bianco"), s.r(8.6, -12, 9, 11, "vetro", b=1.6, rad=1.6, t=1.6), s.r(10, -8, 6.4, 5.6, AMBRA, s=0), s.r(10, -8, 6.4, 1, CREMA, s=0), s.r(11, -14, 4, 2, "argento", b=1)
    if g == 3:
        with ic.cosa(0, 6) as s:
            s.p(stellato(0, 0, 5.4, 2.4), "giallo", b=1.6, t=0.6)


def usato_rubrica(ic, g):
    """La rubrica dei venditori: tre linguette, poi piena da scoppiare, poi aperta sulle facce e sulla mappa, poi il telefono non smette più."""
    cucitura(ic)
    if g < 2:
        w, h = ((19, 25), (22, 28))[g]
        with ic.cosa((-2, -4)[g], 4, rot=(-6, 0)[g]) as s:
            for i in range((3, 6)[g]):
                s.r(w / 2 - 1, -h / 2 + 2 + i * (7.4, 4.2)[g], 7, (6, 4)[g], ("rosso", "giallo", "verde", "arancio", "bianco", "viola")[i], b=1)
            if g:
                for u, a, m in ((-7, -4, "carta"), (0, -5.4, "rosata"), (5, -3.4, "bianco")):
                    s.r(u - 3, -h / 2 + a, 6, 8, m, b=1)
            s.r(-w / 2 + 1.4, -h / 2 + 1.4, w, h, "carta", b=1), s.r(-w / 2, -h / 2, w, h - 1.4, "turchese", b=2, rad=1.6, t=-0.6), s.r(-w / 2, -h / 2, 4, h - 1.4, "petrolio", b=1.4, rad=1.4, t=0.6)
            cornetta(s, 1.6, -3.4, (0.72, 0.84)[g]), s.r(-3, 4, 10, 3.4, "carta", b=1), s.r(-1.6, 5.4, 7, 1, c(NEUTRO, 5), s=0)
        if g:
            with ic.cosa(-13, 12, 0.9, rot=-20) as s:
                s.r(-1.8, -14, 3.6, 17, "giallo", b=1.4), s.r(-1.8, -16, 3.6, 3, "rosa", b=1.2), s.r(-1.8, -13.4, 3.6, 1.4, "argento", b=1), s.p([(-1.8, 3), (1.8, 3), (0, 7)], "carta", b=1), s.d(-0.4, 5.6, NERO, 1, 2)
        return
    with ic.cosa(0, 8) as s:
        for i in range(4):
            s.r(17, -10 + i * 5, 4, 4, ("rosso", "giallo", "verde", "viola")[i], b=1)
        s.r(-19.4, -11.4, 38.8, 24, "turchese" if g == 2 else "oro", b=1.6, rad=1.4, t=-0.4 if g == 2 else 0)
        for v in (-1, 1):
            s.p([(0, -9.4), (v * 5, -11), (v * 17.4, -10.4), (v * 17.4, 10), (v * 5, 9.4), (0, 11)], "carta", b=1.4, t=0.6)
    with ic.cosa(ombra=False, filo=False) as s:
        if g == 2:
            volto(s, -16, -1, "vedova"), volto(s, -8, 8, "al")
            s.r(-7, 1, 5, 1, c(NEUTRO, 6), s=0), s.r(-7, 3, 4, 1, c(NEUTRO, 6), s=0), s.r(-16, 11, 6, 1, c(NEUTRO, 6), s=0), s.r(-16, 13, 5, 1, c(NEUTRO, 6), s=0)
        else:
            for i, chi in enumerate(("vedova", "elmer", "walt", "delacroix", "al", "okafor", "tommy", "roy")):
                volto(s, (-17, -9, 1, 9)[i % 4], -2 + i // 4 * 10, chi)
    if g == 2:
        with ic.cosa(9.4, 7.6) as s:          # la contea, coi segnalini
            s.p([(-7.4, -7), (-2.4, -6), (2.4, -7), (7, -6), (7, 8), (2.4, 7), (-2.4, 8), (-7.4, 7)], "verde", b=1), s.piena([(-7.4, -2), (-4, 1), (-5, 5), (-7.4, 7)], c(MARE, 8), s=0), s.via([(-3, 7), (0, 2), (3, 0), (6, -5)], 1, AVORIO, s=0)
        for x, y in ((5, 2), (13, 0), (10, 9)):
            with ic.cosa() as s:
                s.mappa(x - 2, y - 2, ".rr./rbrr/rrrd/.rd./..d.", {"r": ROSSO, "b": BIANCO, "d": c(LUCI, 2)})
    else:
        with ic.cosa(0, -7) as s:
            cornetta(s, 0, 0, 1.24, "rosso")
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for q in (3.4, 6.4):
                    s.a(v * 13, -8, q, *((-50, 30) if v > 0 else (150, 230)), 1.4, "giallo")


def usato_rimessa(ic, g):
    """Le auto viste dall'alto, e si possono contare: quattro in doppia fila, otto col vicino, quattordici nell'hangar, e poi il museo."""
    cucitura(ic) if g else None
    tinte = ("rosso", "turchese", "giallo", "bianco", "viola", "arancio", "verde", "rosa", "blu", "sabbia")
    if g < 2:
        with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 48, "bosco", b=0, t=-0.6, s=0)
            for x, y in ((-17, -3), (-15, 6), (-18, 12), (15, 0), (17, 8), (14, 15), (-12, -9), (12, -8)):
                s.d(x, y, MAT["bosco"][5], 1, 2), s.d(x + 1, y + 1, MAT["bosco"][4])
            w = (22, 35)[g]
            s.r(-w / 2, -24, w, 48, "grigio", b=0, t=-1.4, s=1), s.r(-w / 2, 4.4, w, 1, c(ASFALTO, 5), s=0)
    if g == 0:
        for v in (-1, 1):                    # le siepi del vialetto
            with ic.cosa(dentro=ic.dentro) as s:
                s.nuvola([(v * 15.4, -4, 2.8), (v * 14.6, 0, 3), (v * 16, 4, 3), (v * 14.6, 8, 3), (v * 15.4, 12, 2.8)], "bosco", b=2.6, t=1)
        for x, y, m in ((-5, -3, "rosso"), (5, -3, "bianco"), (-5, 12, "turchese"), (5, 12, "giallo")):
            with ic.cosa(x, y, 0.74, dentro=ic.dentro) as s:
                dall_alto(s, m)
    elif g == 1:
        for i in range(8):
            with ic.cosa(dentro=ic.dentro) as s:
                auto_su(s, -17 + i % 4 * 9, -6 + i // 4 * 13, tinte[i])
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:       # lo steccato, e il vicino
            for x in range(-18, 18, 4):
                s.p([(x, -7), (x, -11), (x + 1.6, -13), (x + 3.2, -11), (x + 3.2, -7)], "bianco", b=1)
        with ic.cosa(2, -10) as s:
            s.r(-5, -4, 10, 9, "rosso", b=3, rad=3, t=0.6), s.r(-5, -5, 10, 2.4, "mogano", b=1, rad=1), s.d(-3, -1, BIANCO, 2, 2), s.d(1, -1, BIANCO, 2, 2), s.d(-2, 0, NERO), s.d(1, 0, NERO), s.l(-4, -3, -1, -1.4, 1, NERO, s=0), s.l(4, -3, 1, -1.4, 1, NERO, s=0), s.r(-2, 2.4, 4, 1.6, NERO, s=0)
        with ic.cosa(12, -10) as s:
            s.r(-2, 0, 5, 6, "jeans", b=1.2), s.mappa(-3, -5, ".p.p.p./pqpqpqp/pqpqpqp/pppppqp/ppppqq./.qqqq..", {"p": MAT["pelle"][5], "q": MAT["pelle"][2]})
    elif g == 2:
        with ic.cosa(0, 4) as s:
            m = s.M_e(0, 0, 19.4, 16.6) & (s.V < 0) | s.M_r(-19.4, -0.6, 38.8, 16)
            s.metti(m, "acciaio", 2)
            for a in range(-170, 0, 20):
                s.l(*giro(0, 0, 14, a), giro(0, 0, 19, a)[0], giro(0, 0, 16.4, a)[1], 1, MAT["ferro"][2], s=0)
            m = s.M_e(0, 0, 16.4, 13.4) & (s.V < 0) | s.M_r(-16.4, -0.6, 32.8, 16)
            s.metti(m, c(ASFALTO, 3))
        with ic.cosa(ombra=False, filo=False) as s:
            for i in range(14):
                r_, k = (0, i) if i < 4 else (1 + (i - 4) // 5, (i - 4) % 5)
                auto_su(s, (-11 if r_ == 0 else -14) + k * 6, -8 + r_ * 9, tinte[(i * 3) % 10], True)
    else:
        with ic.cosa(0, 4) as s:
            s.r(-19, 10, 38, 3, "carta", b=1), s.r(-17, -5, 34, 15, c(TERRA, 2)), s.p([(-3, -5), (3, -5), (9, 10), (-9, 10)], c(PAGLIA, 7), s=0), s.p([(-1.4, -5), (1.4, -5), (5.4, 10), (-5.4, 10)], c(PAGLIA, 11), s=0)
            s.p([(-20, -8), (0, -17), (20, -8)], "carta", b=2, t=0.4), s.p([(-12, -9), (0, -14.4), (12, -9)], "sabbia", b=1, t=-1.4), s.r(-19, -8, 38, 3.4, "carta", b=1.2, t=0.6)
            for x in (-18, -13, 10, 15):
                s.r(x, -4, 3.4, 14, "bianco", b=1.4, t=0.6), s.r(x - 0.6, -4.6, 4.6, 1.6, "bianco", b=1, t=1), s.r(x - 0.6, 8.8, 4.6, 1.6, "bianco", b=1)
        with ic.cosa(0, 15) as s:
            s.r(-9, -1, 18, 3.4, "oro", b=1), muso(s, 0, -1.4, "rosso", 0.74)
        with ic.cosa(0, 17) as s:             # il cordone
            for x in (-16, -10, 10, 16):
                s.r(x - 0.8, -4, 1.6, 7, "oro", b=1), s.e(x, -4.6, 1.4, mat="oro", b=1)
            s.curva([(-16, -3), (-13, 0), (-10, -3)], 1.6, "rosso"), s.curva([(16, -3), (13, 0), (10, -3)], 1.6, "rosso")


# ==================================================================================================== LE IMPRESE

def usato_vedova(ic):
    """Il ritratto di Harold, con il nastro nero e la rosa davanti."""
    with ic.cosa(-3, -1) as s:
        s.r(-12, -15, 24, 29, "oro", b=2.4, rad=2), s.r(-9.4, -12.4, 19, 23.6, "carta", b=1, t=-1), s.e(0, -0.4, 8.6, 10.6, c(CIPRESSO, 5), s=1)
        v = s.M_e(0, -0.4, 8.6, 10.6)
        s.metti(s.M_p(morbida([(-9, 12), (-8, 6), (-3, 4), (3, 4), (8, 6), (9, 12)], True)) & v, "nero", 2, t=1.4), s.p([(-2.6, 4), (2.6, 4), (0, 9)], BIANCO), s.p([(-0.8, 5), (0.8, 5), (1, 9), (-1, 9)], c(LUCI, 2), s=0)
        s.r(-4.6, -5, 9.2, 10, "pelle", b=3, rad=3.4), s.d(-3, -2, NERO, 1, 2), s.d(2, -2, NERO, 1, 2), s.r(-3.4, 1, 7, 1.6, "nuvola", b=1, s=0, t=1), s.d(-0.5, -1, MAT["pelle"][2], 1, 2)
        s.r(-7, -5.4, 14, 1.8, "cuoio", b=1, t=0.6), s.r(-4.6, -9.6, 9.2, 4.4, "cuoio", b=1.6, rad=1.4, t=0.6), s.r(-4.6, -6.6, 9.2, 1, NERO, s=0)
        s.p([(5.4, -15), (8.4, -15), (12, -11.4), (12, -8.4)], c(ASFALTO, 3))
    with ic.cosa(11, 9) as s:
        s.curva([(0, 4), (0.6, -4), (0, -9)], 1.6, "bosco", t=1), s.piena([(0.4, -3), (4, -6), (6.4, -4.6), (4, -2)], "verde", b=1.4), s.piena([(0.2, -1), (-3, -3.6), (-5, -2), (-3, 0)], "verde", b=1.4)
        s.nuvola([(-2.4, -10, 3), (2.4, -10, 3), (0, -12.4, 3.2), (0, -8.6, 3)], "rosso", b=2.6), s.a(0, -10.6, 1.8, 120, 400, 1.2, MAT["rosso"][1], s=0), s.d(-1, -13, MAT["rosso"][6], 2, 1)
        s.p([(-3.4, 0), (3.4, 0), (4.4, 9), (-4.4, 9)], "acqua", b=2.4), s.l(-2, 2, -2.6, 7, 1, BIANCO, s=0)


def usato_fienile(ic):
    """Il fienile di Elmer: il telo si alza da un angolo, e la gallina non si è spostata."""
    with ic.cosa(0, -2) as s:
        s.p([(-14, 14), (-14, -3), (-9, -10), (0, -15), (9, -10), (14, -3), (14, 14)], "rosso", b=1, t=-0.6)
        for x in range(-12, 14, 4):
            s.r(x, -15, 1, 30, MAT["rosso"][1], s=0, su=True)
        s.via([(-15.4, -2), (-9.6, -10.4), (0, -15.8), (9.6, -10.4), (15.4, -2)], 2.8, "bianco"), s.r(-3.4, -9, 7, 5, c(ASFALTO, 1)), s.r(-2.4, -6.4, 5, 2.4, "giallo", b=1, s=0)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 12, 48, 12, "legno", b=0, t=-1, s=0)
        for x, y in ((-12, 14), (-6, 16), (2, 15), (9, 17), (12, 14), (-2, 18)):
            s.d(x, y, AMBRA, 3, 1)
    with ic.cosa(0, 15) as s:
        s.piena([(1, -9.4), (9, -11), (15, -9.6), (18, -7), (17.6, -2.4), (1, -2)], "giallo", b=2.4), s.e(15.6, -7, 2.6, mat="argento", b=1), s.e(15.8, -7, 1.6, mat=CREMA, s=0), s.r(14, -3.4, 5.6, 2, "argento", b=1)
        s.e(9.4, -2.4, 4.4, mat="gomma", b=1.6), s.e(9.4, -2.4, 2.4, mat="argento", b=1.6)
        s.piena([(-18.4, 1), (-18.4, -6), (-16, -8.6), (-9.6, -9.4), (-5.6, -15.6), (3.4, -16), (7, -10.8), (9, -9.8), (6.6, -7), (3.6, -5), (2.4, -1), (0, 1.4), (-4, 0), (-8, 1.6), (-13, 0)], "salvia", b=3.4, t=0.2)
        for q in ([(-5, -14), (-8, -8), (-9, -1)], [(3, -14.6), (1, -8), (-2, -2)], [(7, -9), (4, -7.4), (1, -3)]):
            s.curva(q, 1, MAT["salvia"][1], s=0)
        s.l(-14, -8, -15, -2, 1, MAT["salvia"][1], s=0)
    with ic.cosa(-12, 3) as s:
        s.piena([(-5, -6), (-4, -2), (0, -2), (2, -6), (4, -6), (4.4, -2), (2, 2.4), (-3, 2.4), (-5.4, -1)], "bianco", b=2.4, t=0.6), s.d(3, -8, ROSSO, 2, 2), s.d(3, -5, NERO), s.d(5, -5, AMBRA, 2, 1), s.d(4, -3, ROSSO), s.a(-1, -1, 2, 10, 170, 1, MAT["bianco"][1], s=0)


def usato_al(ic):
    """Honest Al Brannigan: il ciuffo, la giacca a quadri, il sorriso che arriva prima di lui."""
    with ic.cosa(0, 1) as s:
        s.piena([(-17, 19), (-15, 12), (-6, 8), (6, 8), (15, 12), (17, 19)], "legno", b=2, t=0.4)
        g = s.M_p(morbida([(-17, 19), (-15, 12), (-6, 8), (6, 8), (15, 12), (17, 19)], True))
        s.metti(g & (s.U.astype(int) % 5 == 0), c(LUCI, 3), s=0), s.metti(g & (s.V.astype(int) % 4 == 0), AMBRA, s=0)
        s.p([(-6, 8), (0, 12), (6, 8), (4, 18), (-4, 18)], BIANCO), s.p([(-5, 11), (0, 13), (-5, 16)], "turchese", b=1.2), s.p([(5, 11), (0, 13), (5, 16)], "turchese", b=1.2), s.e(0, 13.4, 1.4, mat="turchese", b=1)
        s.r(-4, 4, 8, 7, "pelle", b=2, t=-1)
        for v in (-1, 1):
            s.e(v * 9.4, -1, 2, 3, "pelle", b=1.4)
        s.piena([(-9, -9), (9, -9), (9.4, 0), (7, 7), (3, 10), (-3, 10), (-7, 7), (-9.4, 0)], "pelle", b=4)
        s.piena([(-10, -3), (-11, -10), (-8, -16), (-1, -18), (7, -17), (11, -13), (10, -8), (10, -3), (8.4, -7), (3, -9), (-4, -8), (-8.4, -7)], "arancio", b=3.4, t=-1)
        s.curva([(-7, -12), (0, -15), (7, -13)], 1, MAT["arancio"][4], s=0), s.curva([(-6, -9.4), (1, -12), (7, -10.4)], 1, MAT["arancio"][0], s=0)
        for v in (-1, 1):
            s.d(v * 4 - 1.5, -3, BIANCO, 3, 2), s.d(v * 4 - 0.5, -3, NERO, 1, 2), s.l(v * 2, -5.4, v * 6.6, -6.4, 1.4, "mogano", s=0)
        s.d(-1, -1, MAT["pelle"][2], 2, 3), s.piena([(-6.6, 2.6), (0, 4), (6.6, 2.6), (4.4, 7), (0, 8.4), (-4.4, 7)], c(LUCI, 1)), s.piena([(-6, 2.8), (0, 4), (6, 2.8), (4.4, 5.6), (0, 6.4), (-4.4, 5.6)], BIANCO, s=0)
        s.e(-10.4, 15, 2.8, mat="bianco", b=1), s.d(-11, 14, ROSSO, 2, 2)
    luccica(ic, 6, 4, 3)


def usato_pressa(ic):
    """La pressa del Last Stop, ferma a un palmo dal tetto."""
    with ic.cosa(0, -3, dentro=ic.dentro) as s:
        s.r(-15, -18, 3.6, 34, "acciaio", b=1.4), s.r(11.4, -18, 3.6, 34, "acciaio", b=1.4)
        s.r(-4, -20, 8, 13, "argento", b=2.4), s.r(-5, -11, 10, 3, "ferro", b=1, t=1)
    with ic.cosa(0, -6) as s:
        s.r(-17, -3, 34, 7, "giallo", b=1.4)
        m = s.M_r(-16, -2, 32, 5)
        s.metti(m & ((s.U + s.V).astype(int) % 8 < 4), c(ASFALTO, 2), s=0)
    with ic.cosa(0, 16) as s:
        s.r(-17, -2.4, 34, 6, "ferro", b=1.6, t=1)
    with ic.cosa(0, 13.6, 1.06) as s:
        muso(s, 0, 0, "turchese", 1, occhi=False)
        for v in (-1, 1):
            s.e(v * 8.6, -7.6, 3.2, mat="bianco", b=1.2, t=1), s.d(v * 8.6 - 1, -10, NERO, 2, 2), s.l(v * 5.4, -12.6, v * 10, -11.4, 1.2, "petrolio", s=0)
    with ic.cosa(ombra=False) as s:
        s.piena([(14, -2), (16, 1.4), (14, 3), (12, 1.4)], "acqua", b=1.4, t=1), s.piena([(-14, 0), (-12, 3.4), (-14, 5), (-16, 3.4)], "acqua", b=1.4, t=1)


def usato_vetrina(ic):
    """Il salone di Harbor Motors: l'auto sulla pedana, sotto i faretti, e la tazza con l'ancora."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 7, 48, 20, c(CIPRESSO, 4), s=0)
        for x, k in ((-9, c(CIELO, 4)), (3, c(CIELO, 4))):
            s.p([(x - 1, -18), (x + 1, -18), (x + 9, 7), (x - 9, 7)], k, s=0)
        s.p([(-3.4, -18), (-2.6, -18), (4, 7), (-10, 7)], c(CIELO, 6), s=0)
    with ic.cosa(-3, 0, dentro=ic.dentro) as s:
        s.e(0, 7.6, 16, 4, "granata", b=1.4, t=1), s.e(0, 6.4, 16, 3.4, "rosso", b=1.4)
    with ic.cosa(-3, 6.4, 1.04) as s:
        muso(s, 0, 0, "argento")
    luccica(ic, -13, -9, 3), luccica(ic, 5, -12, 2)
    with ic.cosa(ombra=False) as s:
        s.curva([(8, 1), (6.4, -1.4), (9, -4), (7.6, -7)], 1.8, "bianco"), s.curva([(13, 1), (11.4, -1.4), (14, -4)], 1.8, "bianco")
    with ic.cosa(10, 11) as s:
        s.a(7, -2, 3.4, -100, 100, 2, "bianco"), s.p([(-7.4, -8), (7.4, -8), (5.4, 5), (3.4, 6.4), (-3.4, 6.4), (-5.4, 5)], "bianco", b=3, t=0.6), s.e(0, -8, 7.4, 2, "bianco", b=1, t=1), s.e(0, -7.8, 5.8, 1.2, "mogano", b=1, s=0)
        s.mappa(-3.5, -4, "..#../.#.#./..#../#.#.#/#.#.#/.###.", {"#": S13}), s.e(0, 7, 9, 1.8, "bianco", b=1.2)


def usato_cassetta(ic):
    """La cassetta di chi compra usato: la torcia accesa, la calamita, il compressimetro."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.p([(-13.6, -5), (-5.4, -5), (0, -26), (-19, -26)], c(PAGLIA, 9), s=0), s.p([(-12, -5), (-7, -5), (-4, -26), (-15, -26)], c(PAGLIA, 14), s=0)
    with ic.cosa(-9.5, 2) as s:               # la torcia, in piedi
        s.r(-3, -3, 6, 14, "blu", b=1.8, t=0.6), s.p([(-3, -2), (3, -2), (5, -6), (-5, -6)], "argento", b=1.6), s.r(-5.6, -8, 11.2, 2.6, "argento", b=1.2, t=0.6), s.r(-1, 0, 2, 3, "rosso", b=1)
    with ic.cosa(3.4, -2, 0.88) as s:         # la calamita, coi poli in su
        s.a(0, 2, 5.4, 0, 180, 4.4, "rosso"), s.r(-7.6, -6, 4.4, 8.4, "rosso", b=1.6, s=0), s.r(3.2, -6, 4.4, 8.4, "rosso", b=1.6, s=0), s.r(-7.6, -9.4, 4.4, 4, "bianco", b=1.2, t=0.6), s.r(3.2, -9.4, 4.4, 4, "bianco", b=1.2, t=0.6)
    with ic.cosa(ombra=False) as s:
        for v in (-1, 1):
            s.l(3.4 + v * 5, -12.6, 3.4 + v * 6, -15, 1, ACQUA), s.l(3.4 + v * 2, -12.6, 3.4 + v * 1.4, -14.6, 1, ACQUA)
    with ic.cosa(14, -2) as s:                # il compressimetro
        s.r(-1.2, 4, 2.4, 9, "ottone", b=1), s.e(0, 0, 6, mat="argento", b=1.8), s.e(0, 0, 4.4, mat="carta", b=1, t=1), s.a(0, 0, 3.4, 150, 330, 1, c(NEUTRO, 5), s=0), s.a(0, 0, 3.4, -30, 30, 1, ROSSO, s=0), s.l(0, 0, 1.8, -2, 1, NERO, s=0)
    with ic.cosa(0, 11) as s:
        s.r(-16, -6, 32, 13, "rosso", b=2.2, rad=1), s.r(-16, -6, 32, 3, "rosso", b=1.2, t=1), s.r(-16, -2.6, 32, 1, MAT["rosso"][0], s=0)
        for x in (-11, 8):
            s.r(x, -4.4, 3.4, 4.4, "ottone", b=1)
        s.r(-4, 0.6, 8, 3, "argento", b=1.2), s.r(-3, 2, 6, 1, c(ASFALTO, 3), s=0)


def usato_dora(ic):
    """Dora con la bandana a pallini, e il suo parere."""
    with ic.cosa(-3, 3) as s:
        s.nuvola([(-9, -2, 4.4), (-10, 3, 4.4), (-8.4, 8, 4), (9, -2, 4.4), (10, 3, 4.4), (8.4, 8, 4), (0, -6, 9)], "mogano", b=3, t=-0.4)
        s.piena([(-14, 19), (-12, 13), (-5, 10), (5, 10), (12, 13), (14, 19)], "petrolio", b=3, t=1.4), s.p([(-5, 9.6), (0, 14), (5, 9.6), (3, 8), (-3, 8)], "giallo", b=1.2), s.r(-3, 5, 6, 7, "pelle2", b=2, t=0.4)
        s.piena([(-6.6, -5), (6.6, -5), (7, 1), (5, 6), (2, 8.6), (-2, 8.6), (-5, 6), (-7, 1)], "pelle2", b=4, t=1.2)
        s.piena([(-8.6, -3), (-9, -7), (-5, -11), (0, -12), (5, -11), (9, -7), (8.6, -3), (4, -5), (-4, -5)], "rosso", b=3)
        for v in (-1, 1):
            s.piena([(0, -12), (v * 3, -16.4), (v * 7, -17), (v * 6.4, -13), (v * 2.4, -11)], "rosso", b=1.8, t=0.4 if v < 0 else -0.4)
        s.e(0, -12, 1.8, mat="rosso", b=1.4)
        for x, y in ((-6, -7), (-2, -9), (2, -7), (6, -8), (-5, -15), (4, -15)):
            s.d(x, y, BIANCO)
        for v in (-1, 1):
            s.d(v * 3.4 - 1, -1, NERO, 2, 2), s.d(v * 3.4 - 1, -1, BIANCO), s.l(v * 2, -2.8, v * 5.4, -3.6 if v > 0 else -2.4, 1, MAT["mogano"][1], s=0)
        s.d(-0.5, 2, MAT["pelle2"][2], 1, 1), s.l(-2, 5, 2.4, 4.4, 1.4, c(LUCI, 3), s=0)
    with ic.cosa(11, -10) as s:
        s.piena([(-8, -5), (0, -6.6), (8, -5), (9, 0), (7, 4.4), (0, 5.4), (-3, 5), (-7, 9), (-6.4, 4), (-9, 0)], "bianco", b=1.6, t=0.8), s.t(0.5, 0, "NO", c(LUCI, 3))


def usato_normale(ic):
    """«È fatta così»: le spalle di chi vende, alzate."""
    with ic.cosa(0, 3) as s:
        s.piena([(-12, 18), (-12, 8), (-7, 4), (7, 4), (12, 8), (12, 18)], "jeans", b=3, t=0.6), s.p([(-3, 6), (3, 6), (0, 12)], "bianco", b=1)
        for v in (-1, 1):
            s.via([(v * 10, 8), (v * 12, 14), (v * 17, 6)], 5, "jeans", t=0.4 if v < 0 else 0)
            s.piena([(v * 14.4, 4), (v * 15, 1), (v * 19, 0), (v * 23, -2), (v * 23, 0.4), (v * 20, 4), (v * 18, 6)], "pelle", b=2), s.l(v * 15.6, 2, v * 14, -2, 2.2, "pelle")
        s.r(2, 11, 6, 3.4, "bianco", b=1, rad=1), s.r(3.4, 12.4, 3, 1, ROSSO, s=0)
    with ic.cosa(0, 1, rot=7) as s:
        for v in (-1, 1):
            s.e(v * 7.4, -4, 1.8, 2.6, "pelle", b=1.2)
        s.piena([(-7, -11), (7, -11), (7.4, -3), (5.4, 4), (2, 6.4), (-2, 6.4), (-5.4, 4), (-7.4, -3)], "pelle", b=4)
        s.piena([(-8, -5), (-8, -12), (-4, -16), (3, -16.4), (8, -12), (8, -5), (6, -9.4), (-1, -10.6), (-6, -9)], "grigio", b=2.6)
        for v in (-1, 1):
            s.l(v * 2, -4, v * 5, -4, 1, NERO, s=0), s.d(v * 3.4 - 0.5, -5, NERO), s.a(v * 3.4, -5.4, 2.6, 200, 340, 1.4, "grigio", s=0)
        s.e(0, -1.6, 1.6, 2, "pelle", b=1.2, t=0.6), s.piena([(-6, 3), (-3, 0.4), (0, 1), (3, 0.4), (6, 3), (3, 3), (0, 2.4), (-3, 3)], "grigio", b=1.4, t=-0.4), s.via([(-2, 4), (0, 4.6), (2.4, 3.6)], 1, c(LUCI, 1), s=0)


def usato_tornano(ic):
    """Il cliente che torna: rosso, col fumo dalle orecchie, e il volante in mano."""
    with ic.cosa(ombra=False) as s:
        for v in (-1, 1):
            for u, w, q in ((11.4, -6, 1.8), (14.4, -8.6, 2.6), (18, -12.4, 3.6)):
                s.nuvola([(v * u, w, q), (v * (u + q * 0.7), w - q * 0.5, q * 0.7)], "bianco", b=2.4, t=0.4)
    with ic.cosa(0, -1) as s:
        s.piena([(-15, 20), (-13, 11), (-5, 8), (5, 8), (13, 11), (15, 20)], "blu", b=3)
        for v in (-1, 1):
            s.e(v * 9, -3, 2.2, 3, "rosso", b=1.4, t=0.4)
        s.piena([(-8.6, -10), (8.6, -10), (9, -1), (7, 6), (3, 9), (-3, 9), (-7, 6), (-9, -1)], "rosso", b=5, t=0.6)
        s.r(-11, -11, 22, 2.4, "cuoio", b=1, t=0.6), s.r(-7.6, -17, 15.2, 6.4, "cuoio", b=2, rad=2, t=0.6), s.r(-7.6, -12.6, 15.2, 1.6, NERO, s=0)
        for v in (-1, 1):
            s.d(v * 4 - 1.5, -5, BIANCO, 3, 3), s.d(v * 3.4 - 0.5, -4, NERO, 1, 2), s.l(v * 1.4, -4.6, v * 7, -7.6, 2.2, "nero", s=0)
        s.e(0, -1, 2, mat="rosso", b=1.4, t=1.4), s.r(-5, 1.6, 10, 4.4, NERO), s.r(-4, 2, 8, 1.4, BIANCO, s=0), s.r(-4, 4.4, 8, 1.4, BIANCO, s=0)
        for x in (-2, 0, 2):
            s.d(x, 2, NERO), s.d(x, 4.6, NERO)
    with ic.cosa(0, 15) as s:                 # il volante, venuto via
        s.l(-8, 0, 8, 0, 2.4, "argento"), s.l(0, 0, 0, 7, 2.4, "argento"), s.a(0, 0, 9, 0, 360, 3, "osso", t=0.4), s.e(0, 0, 3, mat="oro", b=1.4), s.e(0, 0, 1.2, mat=ROSSO, s=0)
        for v in (-1, 1):
            s.r(v * 9 - 2.6, -2.6, 5.2, 5.4, "rosso", b=1.8, rad=1.6, t=1), s.d(v * 9 - 2, 0, MAT["rosso"][2], 4, 1)


# ==================================================================================================== COME SI COLLEGA A traguardi.py
#
# 1. Subito dopo la definizione di PROPRI e NOTTI, prima di `def spegni`:
#
#     # le icone dell'usato stanno in un modulo loro, che prende gli attrezzi da questo: li deve trovare sotto «traguardi» anche quando questo file è lanciato da solo
#     sys.modules.setdefault("traguardi", sys.modules[__name__])
#     import traguardi_usato as usato
#     for nome in ("FORMA", "SMALTO", "FONDO", "PROPRI", "NOTTI"):
#         globals()[nome].update(getattr(usato, nome))
#     globals().update({n: f for n, f in vars(usato).items() if n.startswith("usato_")})
#
# 2. In controlla_nomi, perché accetti anche le funzioni di questo modulo:
#
#     guai += [f"manca il disegno di {f}" for f in sorted({v[1] for v in fare}) if getattr(globals().get(f), "__module__", None) not in (__name__, "traguardi_usato")]
#
# Chi usa le icone da fuori importa `traguardi`, mai questo modulo per primo.
