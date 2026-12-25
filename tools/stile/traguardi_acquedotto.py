#!/usr/bin/env python3
"""Le icone degli obiettivi dell'Acquedotto: dodici serie da quattro gradi e diciotto imprese; gli attrezzi sono quelli di traguardi.py.

La cornice è un'arcata, con i conci segnati uno per uno. Dentro c'è il tramonto del canale: il sole basso, la fila degli archi in controluce, il cemento e un filo d'acqua.
Le imprese tengono il sole di tutte le altre. Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CIPRESSO, CORALLO, CREMA, CROMO, DX, DY, LUCI, MARE, MAT, METALLO, N, NERO, NEUTRO, NUVOLE, PAGLIA, ROSSO, TERRA, VERDE, VERDE_VIVO,
                       VETRO, XX, YY, alloro, c, corona, daytona, di, ford32, giro, imperial, luccica, moneta, morbida, r, ruota, scacchi, stellato)
from traguardi_montagna import ombra_cornice
from traguardi_ondata2 import scia
from traguardi_ondata4 import scritta
from traguardi_usato import muso

ARCATA = ((np.hypot(DX, DY + 1.6) <= 21.6) | ((np.abs(DX) <= 21.6) & (DY > -1.6) & (DY <= 23)) | ((np.abs(DX) <= 23.6) & (((DY > 0) & (DY <= 4)) | ((DY > 18.4) & (DY <= 23)))) | ((np.abs(DX) <= 4.2 - (DY + 23.4) * 0.16) & (DY > -23.8) & (DY < -8)))
FORMA, SMALTO, FONDO = {"canale": ARCATA}, {"canale": "turchese"}, {"canale": (di(CIELO, 0, 1, 2, 3, 4), "liscio")}
PROPRI, NOTTI = {}, {}


# ---------------------------------------------------------------------------------------------------- il posto

def conci(ic, g):
    """Le commessure fra una pietra e l'altra, sulla cornice."""
    A = ARCATA & ~ic.dentro
    a = np.degrees(np.arctan2(DY + 1.6, DX)) % 360
    giunto = (DY < -1.6) & (np.abs((a - 180) % 22.5 - 11.25) > 10.2) & (np.abs(DX) > 4)
    giunto |= (DY > 4) & (np.floor(DY) % 5 == 1)
    M = MAT[METALLO[g]]
    for i in range(1, 7):
        ic.px[A & giunto & (ic.px == M[i])] = M[max(0, i - 3)]


CIELI = {"tramonto": di(CIELO, 2, 3, 5, 7, 9, 11), "sera": di(CIELO, 0, 1, 2, 3, 5, 7), "blu": di(VETRO, 2, 3, 4, 5, 6, 7), "notte": di(VETRO, 1, 1, 2, 3, 4, 5)}


def scena(ic, g, ora=None, y=8, archi=True, sole=None):
    """Il canale dentro la cornice: cielo a fasce, archi in controluce fino a y, cemento sotto."""
    conci(ic, g)
    ora = ora or ("tramonto", "sera", "tramonto", "notte")[g]
    d, x, v = ic.dentro, np.floor(XX - 24), np.floor(YY - 24)
    px = np.array(CIELI[ora], np.uint8)[np.clip(((v + 19) * 6 // (y + 19)).astype(int), 0, 5)]
    if ora == "notte":
        px[((x * 31 + v * 57) % 61 == 0) & (v < y - 4)] = AVORIO
    if sole:
        px[np.hypot(x - sole[0], v - sole[1]) < sole[2]] = CREMA if ora == "tramonto" else AVORIO
    if archi:
        buio, lume = (c(CIELO, 1), c(CIELO, 4)) if ora != "notte" else (c(VETRO, 0), c(MARE, 4))
        passo = 9
        u = (x + 40) % passo - 4
        pieno = (v >= y - 13) & (v < y) & ~((np.abs(u) <= 2.6) & (v > y - 7.6)) & ~((u * u + (v - y + 7) ** 2) <= 9)
        px[pieno] = buio
        px[(v == y - 13)] = lume
        px[pieno & (u == 4)] = lume
    suolo = v >= y
    px[suolo] = np.where((x * 5 + v * 3) % 17 < 3, c(NEUTRO, 4), c(NEUTRO, 5))[suolo] if ora != "notte" else np.where((x * 5 + v * 3) % 17 < 3, c(NEUTRO, 2), c(NEUTRO, 3))[suolo]
    px[v == y] = c(NEUTRO, 8) if ora != "notte" else c(NEUTRO, 5)
    ic.px[d] = px[d]
    ombra_cornice(ic)


# ---------------------------------------------------------------------------------------------------- le cose che tornano in più disegni

def arco(s, x, y, w, h, mat="cuoio", t=0.4):
    """Un'arcata di pietra, il piede in y: due pilastri, l'archivolto, il canale in cima."""
    q = w / 2 - 3.4
    m = s.M_r(x - w / 2, y - h, w, h) & ~(s.M_e(x, y - h + 4 + q, q) | s.M_r(x - q, y - h + 4 + q, 2 * q, h))
    s.metti(m, mat, 1.6, t=t)
    for i in range(1, int(h // 4)):
        for v in (-1, 1):
            s.l(x + v * (w / 2 - 3), y - i * 4, x + v * (w / 2 - 0.8), y - i * 4, 1, MAT[mat][1], s=0)
    s.r(x - w / 2 - 1.4, y - h - 1.6, w + 2.8, 2.6, mat, b=1, t=t + 1)


def pozza(s, x, y, rx, ry=2.6, t=0.4):
    s.e(x, y, rx, ry, "acqua", b=1.6, t=t), s.r(x - rx * 0.5, y - 0.6, rx * 0.7, 1, MAT["acqua"][6], s=0), s.r(x + rx * 0.1, y + 1, rx * 0.5, 1, CORALLO, s=0)


def goccia(s, x, y, q=6.0, mat="acqua", t=0.6):
    s.piena([(x, y - q * 1.7), (x + q * 0.55, y - q * 0.6), (x + q * 0.95, y + q * 0.25), (x + q * 0.6, y + q * 0.9), (x, y + q * 1.1), (x - q * 0.6, y + q * 0.9), (x - q * 0.95, y + q * 0.25), (x - q * 0.55, y - q * 0.6)], mat, b=q * 0.8, t=t)
    s.l(x - q * 0.4, y + q * 0.1, x - q * 0.2, y - q * 0.5, 1, BIANCO, s=0)


def lampada(s, x, y, luce=VERDE_VIVO, q=3.4, mat="nero"):
    """La lampada del varco nella sua scatola."""
    s.r(x - q - 1.6, y - q - 1.6, 2 * q + 3.2, 2 * q + 3.2, mat, b=1.2, rad=1, t=1), s.e(x, y, q, mat="ferro", b=1), s.e(x, y, q - 0.9, mat="verde" if luce == VERDE_VIVO else "rosso", b=2, t=1.4), s.d(x - 1.4, y - 1.4, BIANCO)


def cartello(s, x, y, numero, k=1, col=NERO, w=15, h=17):
    """MAX e il numero, su fondo chiaro con la testata rossa."""
    s.r(x - w / 2, y - h / 2, w, h, "carta", b=1, rad=1, t=0.6), s.r(x - w / 2 + 1, y - h / 2 + 1, w - 2, 4, "rosso", b=0.8), s.t(x, y + 2.4, numero, col, k)


def portale(s, y, w=34, h=24, luci=VERDE_VIVO, numero="80"):
    """Il varco visto di fronte: due montanti, la traversa, il limite, le due lampade."""
    for v in (-1, 1):
        s.r(v * w / 2 - 1.2, y - h, 2.4, h, "acciaio", b=1), s.r(v * w / 2 - 2.4, y - 1.6, 4.8, 2, "nuvola", b=0.8)
    s.r(-w / 2, y - h, w, 1.6, "argento", b=0.8), s.r(-w / 2, y - h + 4, w, 1.4, "acciaio", b=0.8)
    for i in range(int(w // 4)):
        s.l(-w / 2 + i * 4, y - h + 1, -w / 2 + i * 4 + 4, y - h + 4, 1, MAT["acciaio"][2], s=0)
    s.r(-6, y - h - 2, 12, 9, "carta", b=1, t=0.8), s.t(0.4, y - h + 2.6, numero, NERO)
    for v in (-1, 1):
        lampada(s, v * (w / 2 - 5.6), y - h + 2.6, luci, 2.2)


def guardiano(s, x, y, k=1.0, occhi=True):
    """Il guardiano a mezzo busto: berretto dell'acquedotto, baffi grigi, giaccone. Il mento in y."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.piena(P((-11, 12), (-10, 4), (-5, 1), (5, 1), (10, 4), (11, 12)), "bosco", b=3), s.p(P((-3, 1), (3, 1), (0, 6)), "carta", b=1), s.e(x + 6 * k, y + 6 * k, 1.8 * k, mat="ottone", b=1)
    s.e(x, y - 5 * k, 6 * k, 6.8 * k, "pelle", b=4, t=0.3)
    for v in (-1, 1):
        s.e(x + v * 6 * k, y - 4.6 * k, 1.4 * k, 2 * k, "pelle", b=1, t=-0.4)
    s.p(P((-7, -8), (-6.6, -13.6), (6.6, -13.6), (7, -8)), "notte", b=2, t=0.8), s.p(P((-8, -8.4), (8, -8.4), (9, -6.6), (-9, -6.6)), "nero", b=1, t=1), s.e(x, y - 11 * k, 1.7 * k, mat="oro", b=1)
    if occhi:
        for v in (-1, 1):
            s.d(x + v * 2.6 * k - 0.5, y - 5 * k, NERO, 1, 2)
    s.e(x, y - 2.8 * k, 1.5 * k, 1.3 * k, "pelle2", b=1, t=0.6)
    s.piena(P((0, -1.8), (3, -2.4), (6, 0.4), (3, 0.6), (0, -0.2), (-3, 0.6), (-6, 0.4), (-3, -2.4)), "nuvola", b=1.4, t=1.4)


def barile(s, x, y, k=1.0, mat="rosso"):
    s.r(x - 4 * k, y - 11 * k, 8 * k, 11 * k, mat, b=3 * k, rad=1), s.r(x - 4.4 * k, y - 8 * k, 8.8 * k, 1.4, "bianco", b=1, t=0.4), s.r(x - 4.4 * k, y - 4.4 * k, 8.8 * k, 1.4, "bianco", b=1, t=0.4), s.e(x, y - 11 * k, 3.8 * k, 1.2 * k, "ferro", b=1, t=1)


def lanterna(s, x, y, k=1.0, accesa=True):
    s.a(x, y - 7 * k, 4 * k, 180, 360, 1, "argento"), s.r(x - 3 * k, y - 8 * k, 6 * k, 2 * k, "ottone", b=1), s.r(x - 3 * k, y - 6 * k, 6 * k, 7 * k, "giallo" if accesa else "vetro", b=2, t=1.4), s.r(x - 3.8 * k, y + 1 * k, 7.6 * k, 2.4 * k, "ottone", b=1)
    s.d(x - 0.5, y - 4 * k, BIANCO, 1, 3)
    for v in (-1, 1):
        s.l(x + v * 3 * k, y - 6 * k, x + v * 3 * k, y + 1 * k, 1, "ottone", s=0)


def schizzi(s, x, y, k=1.0):
    """L'acqua che si apre ai due lati."""
    for v in (-1, 1):
        s.piena([(x + v * 6 * k, y), (x + v * 10 * k, y - 7 * k), (x + v * 17 * k, y - 11 * k), (x + v * 15 * k, y - 4 * k), (x + v * 18 * k, y - 2 * k), (x + v * 13 * k, y + 1.6 * k)], "acqua", b=2, t=1.4)
        for u, q in ((15, -14), (19, -7), (11, -11)):
            s.e(x + v * u * k, y + q * k, 1 * k, mat="acqua", t=2)


def scocca(s, mat="rosso", tetto="bianco"):
    """Una berlina di fianco, le ruote in y = 0: lunga 36."""
    s.p([(-9, -9), (-5, -15), (5, -15), (10, -9)], tetto, b=2, t=0.8), s.p([(-7, -9.6), (-4, -13.4), (-0.6, -13.4), (-0.6, -9.6)], "vetro", b=1, t=0.8), s.p([(0.8, -13.4), (4.4, -13.4), (8, -9.6), (0.8, -9.6)], "vetro", b=1, t=1.4)
    s.piena([(-18, -8), (-10, -10), (0, -9.6), (11, -9.6), (17.4, -8), (18.4, -4.6), (17, -2), (-17, -2), (-18.8, -4)], mat, b=3)
    s.l(-16, -5.6, 16, -5.6, 1, MAT["bianco"][5], s=0), s.e(17, -6.4, 1.4, mat="carta"), s.r(-18.6, -7, 1.6, 2.4, "rosso", b=1)
    for x in (-10.6, 11):
        ruota(s, x, -3.4, 4.2, fascia=True)


# ==================================================================================================== LE SERIE

def canale_traguardo(ic, g):
    """La bandiera a scacchi sotto l'arco: piantata nel cemento, con la corona d'alloro, la coppa sull'arcata, la piena che esce col trofeo."""
    scena(ic, g, y=(9, 10, 12, 11)[g], sole=(8, 4, 5) if g == 0 else None)
    if g == 0:
        with ic.cosa(0, 14) as s:
            s.r(-9.4, -27, 2, 28, "legno", b=1), s.e(-8.4, -28, 1.8, mat="oro", b=1)
            m = s.M_p(morbida([(-7, -26), (0, -28), (7, -25), (14, -27), (14, -12), (7, -10), (0, -13), (-7, -11)], True))
            s.metti(m, "bianco", 2), s.metti(m & ((np.floor((s.U + 40) / 3.5) + np.floor((s.V + 60) / 3.5)) % 2 == 0), "nero", 2, s=0, t=0.6)
            s.p([(-14, 2), (-11, -2), (-6, -1), (-3, 2)], "nuvola", b=1.4)
    elif g == 1:
        with ic.cosa(0, 13) as s:
            arco(s, 0, 0, 30, 25)
        with ic.cosa(0, 8) as s:
            alloro(s, 0, 0, 9, "verde"), scacchi(s, -4.5, -5, 9, 9, 3), s.t(0.4, 9, "10", AVORIO)
    elif g == 2:
        with ic.cosa(0, 17) as s:
            arco(s, 0, 0, 34, 18)
        with ic.cosa(0, -3) as s:
            for v in (-1, 1):
                s.a(v * 8, -8, 4, 0, 360, 1.8, "oro")
            s.piena([(-8.4, -14), (8.4, -14), (7, -4), (2, 0), (-2, 0), (-7, -4)], "oro", b=4), s.r(-1.6, -1, 3.2, 3, "oro", b=1), s.r(-5, 1.6, 10, 2.4, "legno", b=1, t=1), s.e(0, -14, 8.4, 1.6, "ottone", b=1, t=-1.4), s.t(0.4, -8, "35", MAT["mogano"][1])
        with ic.cosa(0, 13, ombra=False) as s:
            pozza(s, 0, 3, 9)
    else:
        with ic.cosa(0, 13) as s:
            arco(s, 0, 0, 32, 29, "nuvola", 0.8)
        with ic.cosa(0, 8, dentro=ic.dentro) as s:      # l'acqua che esce a cresta
            s.piena([(-10, -8), (-4, -12), (4, -11), (10, -8), (13, 0), (17, 4), (20, 14), (-20, 14), (-17, 4), (-13, 0)], "acqua", b=5, t=0.6)
            for x, y in ((-15, 5), (-8, 8), (0, 6), (8, 8), (15, 5), (-4, 11), (5, 12)):
                s.curva([(x - 4, y + 1), (x, y - 1.4), (x + 4, y + 1)], 1, BIANCO, s=0)
        with ic.cosa(0, 7) as s:
            corona(s, 0, -4, 18, 12, "oro", "rosso")
        luccica(ic, 11, -6, 1), luccica(ic, -10, -8, 2)


def canale_giorni(ic, g):
    """La lavagna del guardiano: tre tacche, il calendario con la pozza, il barometro, l'almanacco di tutta la stagione."""
    scena(ic, g, y=9, sole=(-9, 2, 4) if g == 0 else None)
    if g == 0:
        with ic.cosa(0, 1) as s:
            s.r(-13, -13, 26, 20, "legno", b=1.4, t=1), s.r(-11, -11, 22, 16, c(CIPRESSO, 3))
            for x, col in ((-7, BIANCO), (0, BIANCO), (7, AMBRA)):
                s.l(x - 1, 1, x + 1, -7, 1.6, col, s=0)
            for v in (-1, 1):
                s.l(v * 9, 7, v * 12, 17, 2, "legno")
    elif g == 1:
        with ic.cosa(0, 2) as s:
            s.r(-12, -14, 24, 27, "carta", b=1, t=0.6), s.r(-12, -14, 24, 6, "rosso", b=1)
            for x in (-7, 0, 7):
                s.r(x - 0.7, -16.4, 1.6, 4.4, "argento", b=0.6)
            for i in range(12):
                x, y = -8 + i % 4 * 5.4, -4 + i // 4 * 6
                goccia(s, x, y, 1.7) if i % 5 == 1 else s.e(x, y, 1.6, mat="giallo", b=1, t=1) if i % 3 == 0 else s.r(x - 1.5, y - 1.5, 3, 3, MAT["carta"][2], s=0)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            s.e(0, 0, 14.6, mat="oro", b=3), s.e(0, 0, 11.6, mat="carta", b=1.4, t=0.6)
            for a in range(150, 391, 24):
                s.l(*giro(0, 0, 8.6, a), *giro(0, 0, 10.4, a), 1, NERO, s=0)
            goccia(s, -5.6, 1.4, 2), s.e(6, 1, 2.2, mat="giallo", b=1, t=1), s.l(0, 0, *giro(0, 0, 8.6, 312), 1.4, "rosso", b=0.6), s.e(0, 0, 1.8, mat="ottone", b=1), scritta(s, 0, 7, "40", NERO)
    else:
        ic.alone(0, 0, 17, 2)
        with ic.cosa(0, 3) as s:
            s.piena([(-17, -10), (-8, -13), (0, -9), (8, -13), (17, -10), (17, 9), (8, 6), (0, 10), (-8, 6), (-17, 9)], "carta", b=2, t=0.8), s.l(0, -9, 0, 10, 1, MAT["carta"][0], s=0)
            s.e(-8.4, -5, 3, mat="giallo", b=1.4, t=1), goccia(s, 8.4, -4, 3), s.nuvola([(-10, 2.4, 2), (-7.6, 1, 2.4), (-5.4, 2.4, 1.8)], "nuvola", b=1.4)
            s.l(5, 4, 9, 0, 1, AMBRA, s=0), s.l(9, 0, 7, 1, 1, AMBRA, s=0), s.l(7, 1, 11, -3 + 2, 1, AMBRA, s=0)
            s.p([(-2, -10), (2, -10), (2, -17), (0, -15), (-2, -17)], "rosso", b=1)
        luccica(ic, 14, -10, 1)


def canale_km(ic, g):
    """L'acqua portata: un secchio, l'autocisterna, il serbatoio sulle gambe, la fontana della città."""
    scena(ic, g, y=(11, 11, 13, 12)[g], archi=g != 2, sole=(9, 5, 5) if g == 0 else None)
    if g == 0:
        with ic.cosa(0, 13) as s:
            s.a(0, -15, 10, 185, 355, 1.4, "argento"), s.p([(-10.6, -15), (10.6, -15), (7.6, 4), (-7.6, 4)], "acciaio", b=4, t=1), s.e(0, -15, 10.4, 3, "ferro", b=1), s.e(0, -14.6, 8.8, 2.2, "acqua", b=1.4, t=1)
            s.r(-9.6, -9, 19.2, 1.4, "acciaio", b=0.8, t=2), s.t(0.4, -3, "10", NERO)
    elif g == 1:
        with ic.cosa(0, 14) as s:
            s.r(-18, -5, 36, 2.4, "ferro", b=1), s.r(-18, -16, 25, 11.4, "turchese", b=5, rad=4, t=0.4), s.r(-17, -11.4, 23, 1.4, "bianco", b=0.8), s.p([(8, -4), (8, -14), (14, -14), (18, -8.4), (18, -4)], "rosso", b=2), s.p([(10, -9), (10, -12.4), (13.4, -12.4), (16, -9)], "vetro", b=1, t=1)
            goccia(s, -6, -9.6, 2.4, "bianco", 1)
            for x in (-13, -6, 13):
                ruota(s, x, -2.4, 3.6)
    elif g == 2:
        with ic.cosa(0, 16) as s:
            for a, b in ((-9, -12), (-3, -4), (3, 4), (9, 12)):
                s.l(a, -14, b, 0, 1.6, "acciaio", b=0.8)
            s.l(-10, -9, 10, -4, 1, "ferro", s=0), s.l(10, -9, -10, -4, 1, "ferro", s=0)
            s.r(-12, -28, 24, 15, "oro", b=5, t=0.2), s.p([(-13, -27.6), (0, -35), (13, -27.6)], "rosso", b=3), s.r(-13, -14.6, 26, 2, "legno", b=1), goccia(s, 0, -20.6, 4)
    else:
        with ic.cosa(0, 14) as s:
            for v in (-1, 1):
                s.curva([(0, -27), (v * 6, -29), (v * 11, -22), (v * 12, -9)], 1.8, "acqua", b=0.9, t=1.4), s.curva([(0, -20), (v * 4, -21), (v * 7, -16), (v * 7.6, -9)], 1.4, "acqua", b=0.8, t=2)
            s.r(-1.8, -26, 3.6, 24, "platino", b=1.4), s.p([(-8.6, -19), (8.6, -19), (3, -15), (-3, -15)], "platino", b=1.4), s.p([(-16.6, -8), (16.6, -8), (13, 2), (-13, 2)], "platino", b=3), s.e(0, -8, 16.4, 2.6, "acqua", b=1.4, t=1), s.t(0.4, -2.4, "600", NERO), s.e(0, -27.4, 2.4, mat="oro", b=1.4)
        luccica(ic, -10, -12, 1), luccica(ic, 11, -9, 1)


def canale_regola(ic, g):
    """Le lampade verdi: due sul palo, il portale intero, il cronometro con la spunta, la stella dello sceriffo."""
    scena(ic, g, y=(11, 14, 10, 9)[g])
    if g == 0:
        with ic.cosa(0, 14) as s:
            s.r(-1.4, -18, 2.8, 20, "acciaio", b=1), s.r(-14, -20, 28, 2, "argento", b=1)
            lampada(s, -8, -18, q=4.4), lampada(s, 8, -18, q=4.4)
        ic.alone(-8, -4, 6), ic.alone(8, -4, 6)
    elif g == 1:
        with ic.cosa(0, 15) as s:
            portale(s, 0, 32, 25)
        with ic.cosa(0, 15) as s:
            muso(s, 0, 0, "turchese", 0.62)
    elif g == 2:
        with ic.cosa(0, 1) as s:
            s.r(-2.4, -18.6, 4.8, 4, "oro", b=1), s.l(9.4, -12, 12, -14.6, 3, "oro", b=1), s.e(0, 0, 14.4, mat="oro", b=2.6), s.e(0, 0, 11.4, mat="bianco", b=1.4, t=0.6)
            for a in range(0, 360, 30):
                u, v = giro(0, 0, 9.8, a)
                s.d(u - 0.5, v - 0.5, NERO)
            s.via([(-6, 0), (-1.6, 5), (6.6, -5.4)], 3.4, "verde", b=1.2, t=0.6)
    else:
        ic.alone(0, 1, 17, 2)
        with ic.cosa(0, 1) as s:
            s.p(stellato(0, 0, 16.4, 8.4, 6), "platino", b=3, t=0.3)
            for i in range(6):
                s.e(*giro(0, 0, 16, -90 + 60 * i), 2, mat="oro", b=1.2)
            s.e(0, 0, 7.6, mat="oro", b=1.2), s.e(0, 0, 6, mat="verde", b=3, t=1), s.t(0.4, 0.2, "240", BIANCO)
        luccica(ic, -6, -8, 2)


def tachimetro(s, lancetta, mat="argento", quanto=14.6, limite=300):
    s.e(0, 0, quanto, mat=mat, b=2), s.e(0, 0, quanto - 2.4, mat="nero", b=1.4, t=0.6)
    s.a(0, 0, quanto - 4.4, 150, limite, 2, VERDE_VIVO, s=0), s.a(0, 0, quanto - 4.4, limite, 390, 2, ROSSO, s=0)
    for a in range(150, 391, 30):
        s.l(*giro(0, 0, quanto - 6.4, a), *giro(0, 0, quanto - 4.2, a), 1, AVORIO, s=0)
    s.l(*giro(0, 0, -2, lancetta), *giro(0, 0, quanto - 5, lancetta), 1.6, "arancio", b=0.8, t=1.6), s.e(0, 0, 2, mat="argento", b=1)


def canale_filo(ic, g):
    """La lancetta sul confine: il tachimetro, la scarpa di velluto, la bilancia dell'orefice, l'auto sulla corda."""
    scena(ic, g, y=(10, 12, 11, 13)[g], archi=g != 2)
    if g == 0:
        with ic.cosa(0, 0) as s:
            tachimetro(s, 297), s.t(0.4, 8, "79", CREMA)
    elif g == 1:
        with ic.cosa(3, 13, rot=-12) as s:              # il pedale
            s.r(-14, 0, 28, 3, "gomma", b=1, t=1)
            for i in range(6):
                s.l(-12 + i * 4.6, 0, -12 + i * 4.6, 2.6, 1, MAT["gomma"][5], s=0)
        with ic.cosa(0, 5, rot=-12) as s:
            s.piena([(-12, -17), (-3, -17), (-1.6, -7), (6, -4), (14, -1), (16, 4), (13, 6), (-13, 6), (-14, 0)], "viola", b=5, t=0.8), s.r(-13.4, -19, 12, 4.4, "oro", b=1.4), s.r(-13.6, 5, 28, 2, "legno", b=1), s.e(-3, -5, 2.4, mat="oro", b=1.4)
            for x, y in ((4, 0), (9, 2), (-7, -2), (-7, -9)):
                s.d(x, y, AMBRA)
    elif g == 2:
        with ic.cosa(0, 13) as s:
            s.r(-1.4, -26, 2.8, 26, "oro", b=1.2), s.r(-7, -1, 14, 3, "oro", b=1.4), s.e(0, -27, 2.4, mat="oro", b=1.4), s.l(-13, -22, 13, -24, 2, "oro", b=1)
            for x, y in ((-12.6, -22), (12.6, -24)):
                s.l(x, y, x - 5, y + 11, 1, "ottone", s=0), s.l(x, y, x + 5, y + 11, 1, "ottone", s=0), s.piena([(x - 6, y + 11), (x + 6, y + 11), (x + 3, y + 14.6), (x - 3, y + 14.6)], "oro", b=1.4)
            s.r(-15.6, -16.4, 6, 5, "ferro", b=1.2, t=0.6), s.r(9.6, -18, 6, 4.6, "rosso", b=1.2), s.e(11, -13.2, 1.2, mat="gomma"), s.e(14.4, -13.2, 1.2, mat="gomma")
    else:
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.p([(v * 19, 14), (v * 19, 1), (v * 16.4, 1), (v * 15, 14)], "nuvola", b=1.4)
            s.curva([(-18, 2), (-8, 5), (0, 6), (8, 5), (18, 2)], 1.6, "oro", b=0.8)
        with ic.cosa(0, 5.4, 0.8, rot=-4) as s:
            scocca(s, "rosso")
        with ic.cosa(0, -11) as s:                      # l'ombrellino
            s.l(0, 0, 0, 5, 1, "legno"), s.piena([(-8, 0), (-6, -4.4), (0, -6.4), (6, -4.4), (8, 0), (4, -1), (0, 0.4), (-4, -1)], "rosa", b=2, t=1)
        luccica(ic, 0, 13, 1)


def canale_multe(ic, g):
    """I foglietti del guardiano: uno sul parabrezza, il mazzo, il taccuino con la matita, la sdraio al mare pagata da te."""
    scena(ic, g, y=(12, 10, 10, 30)[g], archi=g < 3)
    if g == 0:
        with ic.cosa(0, 5, dentro=ic.dentro) as s:
            s.p([(-20, 8), (-14, -11), (14, -11), (20, 8)], "rosso", b=2), s.p([(-16, 6), (-11.6, -8.6), (11.6, -8.6), (16, 6)], "vetro", b=2, t=0.8), s.l(-9, 4, -4, -7, 1, c(VETRO, 13), s=0), s.r(-22, 8, 44, 14, "rosso", b=3)
            s.l(12, 7, -2, -1, 1.4, "nero", b=0.6)
        with ic.cosa(2, 3, rot=12) as s:
            s.r(-5, -8, 10, 15, "carta", b=1, t=1), s.r(-4, -7, 8, 2.4, ROSSO, s=0), s.t(0.4, 0.4, "3S", NERO), s.r(-3, 4, 6, 1, MAT["carta"][1], s=0)
    elif g == 1:
        for i, a in enumerate((-32, -11, 10, 32)):
            with ic.cosa(0, 14, rot=a) as s:
                s.r(-5.4, -29, 10.8, 18, "carta", b=1, t=0.6 + (i % 2) * 0.4), s.r(-4.4, -28, 8.8, 2.4, ROSSO, s=0), s.t(0.4, -21, "3S", NERO)
        with ic.cosa(0, 13) as s:                       # il pugno
            s.piena([(-7, -4), (-5, -8), (5, -8), (7, -4), (6, 3), (-6, 3)], "pelle", b=3)
            for x in (-3.4, 0, 3.4):
                s.l(x, -7, x, -2, 1, MAT["pelle"][1], s=0)
    elif g == 2:
        with ic.cosa(-1, 1, rot=-6) as s:
            s.r(-12, -15, 24, 31, "cuoio", b=2), s.r(-10, -13, 20, 27, "carta", b=1, t=1)
            for i in range(6):
                s.e(-8 + i * 3.3, -14.4, 1.2, mat="argento", b=0.8)
            for i in range(6):
                for j in range(5):
                    s.l(-7.6 + j * 2 + (i % 2) * 8.4 - (4.6 if j == 4 else 0), -8 + i * 3.6, -7.6 + j * 2 + (i % 2) * 8.4 + (1 if j == 4 else 0), -10.4 + i * 3.6 + (1 if j == 4 else 0), 1, ROSSO if j == 4 else NERO, s=0) if i % 2 == 0 else None
                s.r(-8, -6 + i * 3.6, 16, 1, MAT["carta"][2], s=0)
        with ic.cosa(9, 7, rot=38) as s:
            s.r(-1.6, -13, 3.4, 20, "giallo", b=1.2), s.r(-1.6, -16, 3.4, 3, "rosa", b=1), s.p([(-1.6, 7), (1.8, 7), (0, 11)], "legno", b=0.8, t=2), s.d(-0.5, 10, NERO)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 2, 48, 8, c(MARE, 5), s=0), s.r(-24, 9, 48, 20, c(PAGLIA, 9), s=0), s.r(-24, 9, 48, 1, BIANCO, s=0)
            for x, y in ((-12, 4), (3, 5), (10, 7), (-4, 7)):
                s.r(x, y, 5, 1, c(MARE, 10), s=0)
        with ic.cosa(3, 9) as s:                        # l'ombrellone
            s.l(3, 6, 0, -19, 1.4, "bianco", b=0.8), s.piena([(-15, -14), (-9, -21), (0, -24), (9, -22.6), (15, -17), (8, -17), (0, -16), (-8, -14.6)], "rosso", b=3), s.p([(-5, -22), (0, -24), (3, -23.6), (3, -16.6), (-4, -15.4)], "bianco", b=2, s=0)
        with ic.cosa(-3, 14) as s:                      # la sdraio e il guardiano, col berretto sugli occhi
            s.l(-13, 3, 8, 3, 1.6, "legno"), s.l(-12, -8, -4, 3, 1.6, "legno"), s.l(-12, -8, -5, 0, 3, "turchese", b=1), s.l(-5, 0, 10, 0, 3, "turchese", b=1), s.l(-8, -4, -2, -1.4, 4.4, "bosco", b=2, t=0.8), s.l(-1, -1.4, 10, -2, 2.8, "jeans", b=1.2), s.r(9.4, -5, 2.4, 4, "nero", b=1, t=1)
            s.e(-10.4, -9, 3.4, mat="pelle", b=2), s.p([(-14.6, -9.6), (-12, -13.6), (-7.6, -12), (-6, -8.4)], "notte", b=1.4, t=1), s.r(-9.6, -8, 4, 1.4, "nuvola", b=0.6, t=1.4)
        with ic.cosa(13, 14) as s:
            for i in range(3):
                s.e(0, 3 - i * 2, 4, 1.6, "oro", b=1)


def canale_acqua(ic, g):
    """L'auto nella pozza: le ruote a mollo, lo schizzo, l'onda, e infine sopra l'acqua, che cammina."""
    scena(ic, g, y=(8, 7, 10, 6)[g], sole=(0, 0, 6) if g == 3 else None)
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            pozza(s, 0, 14, 20, 5)
        with ic.cosa(0, 14, 0.92) as s:
            scocca(s, "giallo"), s.togli(s.V > -2)
        with ic.cosa(ombra=False, filo=False) as s:
            s.r(-17, 12, 9, 1, BIANCO, s=0), s.r(7, 12, 10, 1, BIANCO, s=0), s.r(-6, 13, 11, 1, MAT["acqua"][6], s=0)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            pozza(s, 0, 15, 20, 4.4)
        with ic.cosa(0, 14, dentro=ic.dentro) as s:
            schizzi(s, 0, 0, 1.0)
        with ic.cosa(0, 14) as s:
            muso(s, 0, 0, "giallo", 0.86)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 26), (-24, 4), (-18, -8), (-8, -13), (0, -11), (4, -5), (0, -5), (-4, -3), (-4, 5), (4, 12), (26, 14), (26, 26)], "acqua", b=6, t=0.6)
            for p in ([(-17, -4), (-10, -9), (-2, -9)], [(-18, 3), (-12, -4), (-7, -6)], [(-17, 11), (-11, 4), (-8, 3)], [(-8, 14), (0, 16), (12, 17)]):
                s.curva(p, 1, BIANCO, s=0)
            s.nuvola([(-8, -13, 3), (-3, -12.4, 2.6), (1.4, -10, 2.4), (4.4, -6.4, 2)], "bianco", b=2, t=0.8)
        with ic.cosa(6, 10, 0.78, rot=8) as s:
            scocca(s, "giallo")
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 7, 48, 20, c(MARE, 4), s=0)
            for y, w in ((8, 9), (10, 12), (12, 8), (15, 13), (18, 7)):
                s.r(-w / 2, y, w, 1, CREMA, s=0)
        ic.alone(0, -3, 14)
        with ic.cosa(0, 7, 0.9) as s:
            scocca(s, "oro", "platino")
        with ic.cosa(0, -15) as s:
            s.a(0, 0, 8, 0, 360, 1.6, "oro"), s.togli(np.abs(s.V) > 2.4)
        with ic.cosa(ombra=False, filo=False) as s:
            for x in (-10, 10):
                s.e(x, 9.4, 4.4, 1, BIANCO, s=0)
        luccica(ic, 14, 0, 1)


def canale_tempo(ic, g):
    """La clessidra ad acqua: di legno, di vetro e d'argento, col cronometro, la goccia ferma a mezz'aria."""
    scena(ic, g, ("tramonto", "sera", "tramonto", "notte")[g], y=11, sole=(-8, 3, 5) if g == 0 else None)
    if g < 3:
        mat = ("legno", "argento", "oro")[g]
        with ic.cosa((0, 0, -5)[g], 0, 1.0 if g < 2 else 0.86) as s:
            s.p([(-8, -13), (8, -13), (7, -5), (1.4, 0), (7, 5), (8, 13), (-8, 13), (-7, 5), (-1.4, 0), (-7, -5)], "vetro", b=2.4, t=1)
            su, giu = ((-9, 9), (-5, 6), (-6, 6))[g]
            s.metti(s.M_p([(-7, -12), (7, -12), (6, -5), (1, 0), (-1, 0), (-6, -5)]) & (s.V > su), "acqua", 1.6, s=0, t=0.8), s.metti(s.M_p([(-6, 5), (6, 5), (7, 12), (-7, 12)]) & (s.V > giu), "acqua", 1.6, s=0, t=0.8)
            s.l(0, 0, 0, giu, 1, MAT["acqua"][5], s=0)
            for v in (-1, 1):
                s.l(v * 10, -13, v * 10, 13, 2, mat, b=1), s.r(-12, v * 14.6 - 1.8, 24, 3.6, mat, b=1.4)
            s.l(-5, -11, -4, -7, 1, BIANCO, s=0)
        if g == 2:
            with ic.cosa(9, 7) as s:
                s.r(-1.4, -10.6, 2.8, 2.6, "argento", b=1), s.e(0, 0, 8.4, mat="argento", b=1.8), s.e(0, 0, 6.4, mat="carta", b=1, t=1), s.t(0.4, 0.4, "63", NERO)
    else:
        ic.alone(0, -1, 16, 2)
        with ic.cosa(0, 14, ombra=False, dentro=ic.dentro) as s:
            pozza(s, 0, 1, 15, 4), s.e(0, 0.6, 8, 1.8, MAT["acqua"][5], s=0), s.e(0, 0.8, 5, 1, "acqua", b=1)
        with ic.cosa(0, -1) as s:
            goccia(s, 0, 0, 10)
            s.a(0, 2, 5.4, 0, 360, 1, BIANCO), s.l(0, 2, 0, -1.6, 1, BIANCO, s=0), s.l(0, 2, 2.6, 3, 1, BIANCO, s=0)
        luccica(ic, 9, -9, 2), luccica(ic, -12, 2, 1)


def canale_battuti(ic, g):
    """I nomi sul muro del canale: la bomboletta e il primo cuore, dodici sigle, il muro pieno, la corona dipinta sopra la città."""
    scena(ic, g, y=12, archi=g == 0)
    if g == 0:
        with ic.cosa(-3, 4) as s:
            s.t(-4, -10, "5", c(CIELO, 8), 2), s.via([(3, -13), (6, -9), (13, -17)], 2, VERDE_VIVO, s=0)
        with ic.cosa(3, 7, rot=16) as s:
            s.r(-5, -8, 10, 18, "rosso", b=3, rad=1), s.r(-5.4, -4, 10.8, 8, "bianco", b=2), s.e(0, 0, 2.6, mat="rosso", b=1), s.r(-3.4, -11, 6.8, 3.4, "argento", b=1.4), s.r(-1.6, -14, 3.4, 3.4, "bianco", b=1)
        scia(ic, ((-7, -8, 4), (-9, -6, 5)), c(CIELO, 8))
    else:
        with ic.cosa(0, 0, ombra=False, dentro=ic.dentro) as s:
            s.r(-24, -16 if g < 3 else -8, 48, 29 if g < 3 else 21, "nuvola", b=1, t=-0.6 if g < 3 else -1.4)
            for x in (-12, 1, 14):
                s.r(x, -15 if g < 3 else -7, 1, 27 if g < 3 else 19, MAT["nuvola"][0], s=0)
        colori = (ROSSO, AMBRA, VERDE_VIVO, c(MARE, 9), c(CIELO, 7), CORALLO, ACQUA, BIANCO)
        if g == 1:
            with ic.cosa(0, 0, ombra=False, dentro=ic.dentro) as s:
                for i, n in enumerate(("JEB", "MILO", "TOM", "BILL", "DORA", "LUNA", "REX", "DICK")):
                    scritta(s, -9 if i % 2 == 0 else 9, -8 + i // 2 * 6 + i % 2, n, colori[i])
        elif g == 2:
            with ic.cosa(0, 0, ombra=False, dentro=ic.dentro) as s:
                for i, n in enumerate(("NINA", "ANDY", "DORA", "MIKE", "JEB", "REX", "JUAN", "JILL", "LUNA", "MILO")):
                    scritta(s, (-9, 9)[i % 2], (-13, -7, -1, 9, 9)[i // 2] + i % 2, n, colori[(i * 3) % 8])
            with ic.cosa(0, 3, rot=-8) as s:
                s.r(-15, -5.4, 30, 11, "rosa", b=2, t=0.4), s.t(0, 0, "22", BIANCO, 2)
        else:
            with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:     # la città sopra il muro
                for x, h, w in ((-17, 6, 4), (-12, 9, 4), (-6, 7, 5), (0, 12, 5), (6, 8, 4), (11, 10, 5), (16, 6, 4)):
                    s.r(x - w / 2, -8 - h, w, h, c(VETRO, 0), s=0)
                    for i in range(1, h, 2):
                        s.d(x - 1 + i % 3, -8 - h + i, AMBRA)
            with ic.cosa(0, 6) as s:
                s.t(0, 3, "31", BIANCO, 2), corona(s, 0, -5, 22, 11, "oro", "rosa")
            luccica(ic, 10, -3, 1)


def canale_guardiano(ic, g):
    """Lui: la lanterna alzata, la sedia vuota col termos, il guardiano di notte, il mazzo di chiavi d'oro."""
    scena(ic, g, y=(11, 11, 11, 10)[g])
    if g == 0:
        with ic.cosa(-4, 7, dentro=ic.dentro) as s:
            guardiano(s, 0, 2, 1.06)
        with ic.cosa(12, 0) as s:
            lanterna(s, 0, 0, 1.0)
        ic.alone(12, -2, 8)
    elif g == 1:
        with ic.cosa(-3, 14) as s:                      # la sedia pieghevole
            s.r(-9, -20, 16, 9, "turchese", b=1.6), s.r(-9, -8, 17, 3, "turchese", b=1.2, t=0.6)
            for a, b in ((-8, 8), (7, -8)):
                s.l(a, -7, b, 2, 1.8, "argento", b=0.9)
            s.l(-9, -21, -9, -6, 1.8, "argento", b=0.9), s.l(7, -21, 7, -6, 1.8, "argento", b=0.9)
        with ic.cosa(12, 14) as s:
            s.r(-3, -12, 6, 14, "verde", b=2, rad=1), s.r(-2.6, -15, 5.4, 3.6, "argento", b=1.4), s.r(-3, -7, 6, 1.4, "argento", b=0.8)
        with ic.cosa(-4, -5) as s:                      # il berretto lasciato lì
            s.p([(-6, 0), (-5.4, -5), (5.4, -5), (6, 0)], "notte", b=2, t=1), s.p([(-7, 0), (8, 0), (9, 1.8), (-7, 1.8)], "nero", b=0.8, t=1), s.e(0, -2.4, 1.6, mat="oro", b=1)
    elif g == 2:
        ic.alone(-10, 2, 9, 2)
        with ic.cosa(3, 7, dentro=ic.dentro) as s:
            guardiano(s, 0, 2, 1.06, False)
            for v in (-1, 1):                           # dorme
                s.l(v * 2.8 - 1.4, -3.2, v * 2.8 + 1.4, -3.2, 1, MAT["pelle"][0], s=0)
        with ic.cosa(-12, 9) as s:
            lanterna(s, 0, 0, 0.9)
        with ic.cosa(ombra=False) as s:
            s.t(12, -9, "Z", AVORIO), s.t(-9, -11, "Z", AVORIO)
    else:
        ic.alone(0, 0, 16, 2)
        with ic.cosa(0, -8) as s:
            s.a(0, 0, 7, 0, 360, 2.2, "platino")
        for a, k in ((38, "argento"), (0, "oro"), (-38, "ottone")):
            with ic.cosa(0, -3, rot=a) as s:
                s.a(0, 2, 3.4, 0, 360, 2.2, k), s.r(-1.2, 5, 2.4, 14, k, b=1), s.r(1, 12, 3.6, 2, k, b=0.8), s.r(1, 16, 4.4, 2, k, b=0.8)
        luccica(ic, 8, -10, 2), luccica(ic, 0, 9, 1)


def canale_pulite(ic, g):
    """I barili in piedi: uno solo, cinque in fila, i birilli della corsia, il pesce rosso che non tocca niente."""
    scena(ic, g, y=(12, 11, 9, 9)[g], sole=(9, 3, 5) if g == 0 else None)
    if g == 0:
        with ic.cosa(0, 14) as s:
            barile(s, 0, 1, 1.9), s.e(-3.4, -14, 1, 3, "bianco", b=1, t=1.4)
        luccica(ic, 6, -7, 2)
    elif g == 1:
        for x, y, k in ((-11, 5, 0.9), (0, 4, 0.9), (11, 5, 0.9), (-6.5, 16, 1.2), (6.5, 16, 1.2)):
            with ic.cosa(x, y) as s:
                barile(s, 0, 0, k)
    elif g == 2:
        with ic.cosa(0, 0, ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-9, 8), (9, 8), (22, 26), (-22, 26)], "legno", b=1, t=1.6, s=0)
            for x in (-3, 3):
                s.l(x, 8, x * 2.6, 24, 1, MAT["legno"][2], s=0)
        for x, y in ((-10, 4), (-3.4, 4), (3.4, 4), (10, 4), (-6.6, 8), (0, 8), (6.6, 8), (-3.4, 12), (3.4, 12), (0, 16)):
            with ic.cosa(x, y) as s:
                s.piena([(-2.6, 0), (-3, -4), (-1.2, -8.4), (-1.6, -11.4), (0, -13), (1.6, -11.4), (1.2, -8.4), (3, -4), (2.6, 0)], "bianco", b=2, t=0.4), s.r(-1.4, -9.4, 3, 1.4, "rosso", b=0.6)
    else:
        with ic.cosa(0, 2) as s:                        # il pesce d'oro nella boccia
            s.e(0, 0, 15.6, mat="vetro", b=4, t=1.4), s.metti(s.M_e(0, 0, 14.2) & (s.V > -7), "acqua", 5, t=0.4, s=0), s.e(0, -13.4, 9, 2.4, "platino", b=1.2)
            s.p([(6, 1), (13, -4), (12, 1), (13, 6)], "arancio", b=1.6, t=0.6), s.piena([(-9, 1), (-4, -4), (3, -4), (8, 1), (3, 5.4), (-4, 5.4)], "oro", b=3), s.p([(-2, -4), (2, -8), (4, -3)], "arancio", b=1.2, t=1), s.e(-5, -0.4, 1.8, mat=BIANCO), s.d(-5.6, -1, NERO, 1, 2)
            for x, y in ((-10, -3), (-9, -5.4)):
                s.d(x, y, BIANCO, 2, 2)
            s.curva([(-12, -6), (-13, 0), (-11, 6)], 1, BIANCO, s=0)
        luccica(ic, 10, -11, 1)


def canale_modelli(ic, g):
    """Le auto nel letto del canale: due di fronte, sei sotto l'arco, la sfilata, tutte a mollo coi salvagenti."""
    scena(ic, g, y=(9, 14, 5, 5)[g])
    if g == 0:
        for x, m in ((-9.4, "rosso"), (9.4, "blu")):
            with ic.cosa(x, 14) as s:
                muso(s, 0, 0, m, 0.7)
    elif g == 1:
        with ic.cosa(0, 16) as s:
            arco(s, 0, 0, 33, 28)
        for i, m in enumerate(("giallo", "viola", "turchese", "rosso", "verde", "arancio")):
            with ic.cosa(-5.4 + i % 2 * 11, 2 + i // 2 * 6.6) as s:
                muso(s, 0, 0, m, 0.4, occhi=False)
    elif g == 2:
        for i, (m, x, y, k) in enumerate((("viola", 9, 3, 0.4), ("turchese", 2, 5, 0.5), ("rosso", -4, 9, 0.62), ("giallo", 2, 16, 0.86))):
            with ic.cosa(x, y) as s:
                muso(s, 0, 0, m, k)
        with ic.cosa(ombra=False) as s:
            for i in range(9):
                s.p([(-17 + i * 4, -11 + abs(i - 4) * -0.8), (-13.6 + i * 4, -11 + abs(i - 4) * -0.8), (-15.4 + i * 4, -7 + abs(i - 4) * -0.8)], ("rosso", "giallo", "turchese")[i % 3], b=0.8, t=1)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 5, 48, 24, c(MARE, 5), s=0)
        for x, y, m, k in ((-9, 7, "rosa", 0.56), (9, 7, "verde", 0.56), (0, 15, "oro", 0.8)):
            with ic.cosa(x, y) as s:
                muso(s, 0, 0, m, k), s.togli(s.V > -1.6 * k)
            with ic.cosa(x, y - 1.4 * k, ombra=False) as s:       # il salvagente
                for i in range(6):
                    s.r((-13.6 + i * 4.6) * k, -2.6 * k, 4.8 * k, 3.6 * k, "rosso" if i % 2 else "bianco", b=1.2, s=0)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for x, y in ((-17, 9), (13, 11), (-14, 16), (12, 17), (-3, 8)):
                s.r(x, y, 5, 1, c(MARE, 12), s=0)
        with ic.cosa(0, -9) as s:
            s.t(0, 0, "30", AVORIO, 2)


# ==================================================================================================== LE IMPRESE

def tappeto(ic, y=12, col=None):
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, y, 48, 24, col or c(NEUTRO, 4), s=0), s.r(-24, y, 48, 1, c(NEUTRO, 8), s=0)


def canale_vega(ic):
    """Lo specchietto: dentro, i suoi fari che si allontanano; sotto pende la lampada verde."""
    with ic.cosa(0, -5) as s:
        s.r(-1.4, -13, 2.8, 8, "argento", b=1), s.r(-17, -7, 34, 15, "argento", b=2, rad=5), s.r(-14.6, -4.8, 29.2, 10.6, c(VETRO, 2), rad=3)
        for x, h in ((-11, 5), (-7, 7), (-3, 4), (5, 6), (9, 8), (12, 4)):
            s.r(x - 1.4, 1.4 - h, 3, h, c(VETRO, 0), s=0), s.d(x - 1, 2.4 - h, AMBRA), s.d(x, 4 - h, AMBRA)
        s.p([(-1, 1.4), (1, 1.4), (7, 5.6), (-7, 5.6)], c(ASFALTO, 5), s=0)
        for x in (-2.4, 1.6):
            s.d(x, 2, BIANCO, 2, 2)
    with ic.cosa(0, 11) as s:
        s.l(0, -8, 0, -3, 1, "ottone"), lampada(s, 0, 2, q=4)


def canale_jeb(ic):
    """La damigiana con le tre X che passa sotto l'arco, di notte."""
    tappeto(ic, 14)
    with ic.cosa(0, 15) as s:
        arco(s, 0, 0, 31, 27)
    with ic.cosa(0, 13) as s:
        s.a(5.4, -13, 3.6, 200, 90, 2, "cuoio"), s.piena([(-7.6, 1), (-8, -8), (-4, -13), (-2.4, -18), (2.4, -18), (4, -13), (8, -8), (7.6, 1)], "sabbia", b=4), s.metti(s.M_r(-9, -20, 18, 8.6) & s.m, "cuoio", 3, s=0), s.r(-1.8, -21, 3.6, 3.4, "legno", b=1, t=1.4), scritta(s, 0, -4, "XXX", NERO)


def canale_phyllis(ic):
    """Il libro sull'acquedotto col timbro della restituzione e gli occhiali."""
    with ic.cosa(0, 0, rot=-7) as s:
        s.r(-12, -16, 25, 31, "carta", b=1, t=0.4), s.r(-13.6, -17, 25, 31, "bosco", b=2), s.r(-13.6, -17, 3.4, 31, "bosco", b=1, t=-1), s.r(-8, -13, 17, 12, "oro", b=1), s.r(-7, -12, 15, 10, c(CIELO, 6), s=0)
        for x in (-4, 1, 6):
            s.metti(s.M_r(x - 2.6, -9, 5.2, 7) & ~(s.M_e(x, -5, 1.6) | s.M_r(x - 1.6, -5, 3.2, 4)), "mogano", 1, s=0)
        s.r(-7, 2.4, 15, 1, "oro", b=0), s.r(-5, 5, 11, 1, "oro", b=0)
    with ic.cosa(4, 11) as s:
        for v in (-1, 1):
            s.e(v * 5.4, 0, 4.2, mat="vetro", b=1.4, t=2), s.a(v * 5.4, 0, 4.4, 0, 360, 1.6, "rosso")
        s.l(-1.4, -0.6, 1.4, -0.6, 1.4, "rosso")


def canale_imperial(ic):
    """L'Imperial di traverso, incastrata a misura fra i pilastri."""
    tappeto(ic, 11)
    with ic.cosa(0, 12) as s:
        arco(s, 0, 0, 38, 24)
    with ic.cosa(0, 10, 0.64) as s:
        imperial(s, "notte")


def canale_tudor(ic):
    """La Tudor sotto l'arco, col cilindro sul tetto."""
    tappeto(ic, 13)
    with ic.cosa(0, 14) as s:
        arco(s, 0, 0, 34, 29)
    with ic.cosa(0, 10, 0.56) as s:
        ford32(s, "blu")
    with ic.cosa(-1, 0, 0.9) as s:
        s.r(-5.6, -1, 11.2, 1.8, "nero", b=0.8, t=1.4), s.r(-3.6, -7, 7.2, 6.4, "nero", b=2, t=1), s.r(-3.6, -2.8, 7.2, 1.6, "rosso", b=0.8)


def canale_doppio(ic):
    """I due cartelli, tutti e due con la lancetta un pelo sotto."""
    for x, y, n, q in ((-8, -2, "80", 79), (8, 4, "110", 109)):
        with ic.cosa(x, y) as s:
            s.r(-1, 8, 2, 11, "acciaio", b=1), cartello(s, 0, 0, n, w=15, h=17), s.r(-5.6, -4.8, 11.2, 2, "verde", b=0.8, t=1)
    with ic.cosa(0, 14) as s:
        s.via([(-5, 0), (-1, 4), (6, -4)], 3, "verde", b=1.2, t=1)


def canale_decimo(ic):
    """La lente d'ingrandimento sul confine: la lancetta e il rosso, e in mezzo un pixel."""
    with ic.cosa(-2, -3) as s:
        s.l(9, 9, 18, 18, 4.6, "legno", b=2, t=0.6), s.e(0, 0, 13.6, mat="oro", b=2), s.e(0, 0, 11.2, mat="carta", b=1, t=0.8)
        d = s.M_e(0, 0, 11)
        s.metti(d & (s.U > 2.6), ROSSO, s=0), s.metti(d & (s.V > -5) & (s.V < 5) & (s.U < 1.4) & (s.U > -11 + np.abs(s.V)), "nero", 1.6, s=0, t=1)
        for i in range(5):
            s.d(-9 + i * 4, 7, NERO, 1, 3)
        s.curva([(-8, -6), (-5, -9), (-1, -10)], 1, BIANCO, s=0)


def canale_caro(ic):
    """La multa pagata con una mancia: il vassoio, il foglietto, la coppa."""
    with ic.cosa(0, 10) as s:
        s.e(0, 2, 17, 4, "argento", b=1.6), s.e(0, 1.4, 13, 2.4, "argento", b=1, t=1.4)
    with ic.cosa(-7, 4, rot=-10) as s:
        s.r(-5, -11, 10, 17, "carta", b=1, t=1), s.r(-4, -10, 8, 2.4, ROSSO, s=0), s.t(0.4, -3, "3S", NERO), s.r(-3, 2, 6, 1, MAT["carta"][1], s=0)
    with ic.cosa(6, 8) as s:
        s.a(-6, -15, 3, 0, 360, 1.4, "oro"), s.a(6, -15, 3, 0, 360, 1.4, "oro"), s.piena([(-6.4, -20), (6.4, -20), (5, -11), (1.6, -8), (-1.6, -8), (-5, -11)], "oro", b=3), s.r(-1.2, -9, 2.4, 5, "oro", b=1), s.r(-4.4, -4, 8.8, 3.4, "legno", b=1, t=1), s.t(0.4, -14.6, "1", MAT["mogano"][1])
    with ic.cosa(-1, 13) as s:
        moneta(s, 0, 0, 3), moneta(s, 5, 1, 3)


def canale_regolare(ic):
    """Il cucù: al posto dell'uccellino esce la lampada verde."""
    with ic.cosa(0, -1) as s:
        for x in (-5, 5):
            s.l(x, 11, x, 15, 1, "ottone"), s.piena([(x - 1.8, 15), (x + 1.8, 15), (x + 1.4, 20), (x - 1.4, 20)], "bosco", b=1.2, t=0.6)
        s.p([(-12, -5), (12, -5), (12, 11), (-12, 11)], "legno", b=2, t=0.8), s.p([(-17, -4), (0, -19), (17, -4), (14, -1.6), (0, -13.6), (-14, -1.6)], "cuoio", b=2, t=0.4)
        s.e(0, 4, 6.4, mat="carta", b=1.2, t=1), s.a(0, 4, 6.6, 0, 360, 1.2, "oro"), s.l(0, 4, 0, 0, 1, NERO, s=0), s.l(0, 4, 3, 5.4, 1, NERO, s=0)
    with ic.cosa(0, -8) as s:
        lampada(s, 0, 0, q=2.8, mat="rosso")


def canale_fotofinish(ic):
    """Due musi sulla riga e una goccia in mezzo."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 11, 48, 20, c(ASFALTO, 5), s=0), scacchi(s, -21, 12, 42, 6, 3)
    for x, m in ((-10, "turchese"), (10, "rosso")):
        with ic.cosa(x, 12) as s:
            muso(s, 0, 0, m, 0.68)
    with ic.cosa(0, -8) as s:
        goccia(s, 0, 0, 7), s.t(0.4, 1.4, ".1", BIANCO)


def canale_rimonta(ic):
    """Il salmone che risale il canale, contro la corrente."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.p([(-22, -2), (-8, 0), (4, 6), (22, 9), (22, 26), (-22, 26)], "acqua", b=3, t=0.2)
        for p in ([(-16, 5), (-6, 7), (4, 12)], [(-14, 11), (-4, 13), (8, 16)], [(2, 9), (12, 12), (18, 12)]):
            s.curva(p, 1, BIANCO, s=0)
    with ic.cosa(0, -2, rot=34) as s:
        s.p([(11, 0), (19, -6), (17, 0), (19, 6)], "rosa", b=1.6, t=0.4), s.piena([(-16, 0.6), (-10, -4.4), (0, -6), (9, -2.4), (13, 0), (9, 2.6), (0, 5.4), (-10, 4)], "rosa", b=4, t=0.8), s.p([(-2, -5.6), (3, -10), (5, -4.4)], "rosso", b=1.2), s.p([(-3, 4.8), (1, 9), (3, 4.4)], "rosso", b=1.2)
        s.e(-11, -1, 1.8, mat=BIANCO), s.d(-11.6, -1.6, NERO, 2, 2), s.a(-8, 0, 4.4, 300, 60, 1, MAT["rosa"][1])
    with ic.cosa(ombra=False) as s:
        for x, y in ((14, 2), (17, -2), (10, 14)):
            s.e(x, y, 1.2, 1.6, "acqua", t=1.4)


def canale_fabbrica(ic):
    """Il rubinetto di cucina e il bicchiere: niente di elaborato."""
    with ic.cosa(-1, -2) as s:
        s.r(-18, -6, 8, 8, "argento", b=2.4), s.via([(-12, -2), (2, -2), (6, 0), (7, 5)], 5, "argento", b=2.4), s.r(4, 4, 6, 2.4, "argento", b=1), s.r(-4.6, -9, 3, 5, "argento", b=1), s.r(-10, -13, 14, 4.4, "rosso", b=2, rad=2)
        s.l(7, 7, 7, 15, 2, "acqua", b=1, t=1.4)
    with ic.cosa(6, 14) as s:
        s.p([(-6.4, -9), (6.4, -9), (5, 5), (-5, 5)], "vetro", b=1.6, t=2), s.p([(-5.4, -4), (5.4, -4), (4.4, 4), (-4.4, 4)], "acqua", b=2, t=0.8, s=0), s.l(-4, -7, -3.4, 0, 1, BIANCO, s=0)


def canale_oblo(ic):
    """L'oblò di ottone con le arcate dentro."""
    with ic.cosa(0, 0) as s:
        s.e(0, 0, 18, mat="ottone", b=3)
        for a in range(22, 360, 45):
            s.e(*giro(0, 0, 15.8, a), 1.3, mat="oro", b=1)
        d = s.M_e(0, 0, 13)
        s.metti(d, c(CIELO, 7))
        s.metti(d & (s.V < -3), c(CIELO, 5), s=0), s.metti(d & (s.V < -8), c(CIELO, 3), s=0), s.metti(s.M_e(5, 2, 4) & d, CREMA, s=0)
        u = np.mod(s.U + 40, 8) - 4
        s.metti(d & (s.V > -5) & (s.V < 6) & ~((np.abs(u) < 2.6) & (s.V > 0)) & ~(u * u + s.V ** 2 < 7), "mogano", 1, s=0, t=0.4)
        s.metti(d & (s.V >= 6), c(MARE, 5), s=0), s.r(-6, 8, 8, 1, c(MARE, 12), s=0), s.r(1, 10, 6, 1, CORALLO, s=0), s.curva([(-10, -4), (-7, -9), (-2, -11)], 1, BIANCO, s=0)


def canale_esperto(ic):
    """Il salvagente appeso al chiodo."""
    with ic.cosa(0, 2) as s:
        s.l(0, -20, -8, -9, 1, "sabbia"), s.l(0, -20, 8, -9, 1, "sabbia"), s.e(0, -20, 1.8, mat="ferro", b=1)
        m = s.M_e(0, 0, 14.6) & ~s.M_e(0, 0, 6.8)
        s.metti(m, "bianco", 4)
        a = np.degrees(np.arctan2(s.V, s.U)) % 90
        s.metti(m & (np.abs(a - 45) < 17), "rosso", 4, s=0)
        s.a(0, 0, 14.4, 0, 360, 1, "sabbia", s=0)


def canale_motoscafo(ic):
    """La Daytona che plana, con la scia e la bandierina."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 8, 48, 20, c(MARE, 5), s=0)
        for x, y in ((-15, 11), (4, 12), (-6, 15), (8, 16)):
            s.r(x, y, 7, 1, c(MARE, 10), s=0)
    with ic.cosa(1, 4, 0.8, rot=-9) as s:
        daytona(s, "arancio")
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-20, 4), (-14, 6), (-4, 8), (10, 7), (15, 10), (4, 12), (-10, 12), (-20, 11)], "bianco", b=2, t=0.6), s.nuvola([(-16, 5, 3), (-12, 7, 3), (-18, 1, 2)], "bianco", b=2, t=1)


def canale_sfacciato(ic):
    """La fotografia venuta mossa: una striscia rossa e il cappello che vola."""
    with ic.cosa(0, 1, rot=-6) as s:
        s.r(-16, -14, 32, 30, "bianco", b=1.2, t=0.4), s.r(-13.6, -11.6, 27.2, 21, c(CIELO, 4), s=0), s.r(-13.6, 4, 27.2, 5.4, c(ASFALTO, 5), s=0)
        for i, (y, a, b, q) in enumerate(((-3, -4, 13, "rosso"), (-1, -11, 13, "rosso"), (1, -13, 11, "rosso"), (3, -9, 13, "nero"))):
            s.r(a, y, b - a, 2, q, b=0.8, t=1 - i * 0.4, s=0)
        for x, y, w in ((-13, -5, 7), (-13, 3, 3), (-12, 6, 9)):
            s.r(x, y, w, 1, BIANCO, s=0)
        s.t(6, 12.6, "140", ROSSO)
    with ic.cosa(-5, -11, rot=-24) as s:
        s.p([(-6, 0), (-5.4, -5.4), (5.4, -5.4), (6, 0)], "notte", b=2, t=1), s.p([(-8, 0), (8, 0), (9, 2), (-9, 2)], "nero", b=1, t=1), s.e(0, -2.8, 1.6, mat="oro", b=1)


def canale_lanterna(ic):
    """La zanzara, ingrandita, davanti alla lanterna."""
    ic.alone(-7, 2, 14, 2)
    with ic.cosa(-7, 8) as s:
        lanterna(s, 0, 0, 1.7)
    with ic.cosa(8, -5, rot=-20) as s:
        for v in (-1, 1):
            s.piena([(0, 0), (v * 3 - 1, -8), (v * 7, -11), (v * 6, -4)], "vetro", b=1.4, t=2)
        for x in (-3, 0, 3):
            s.via([(x, 2), (x * 2.4 - 1, 6), (x * 2.4, 12)], 1, NERO, s=0)
        s.piena([(-3, -1), (2, -2), (9, 2), (12, 5), (7, 5), (-1, 3)], "ferro", b=2, t=1), s.e(-4, 0, 2.8, mat="ferro", b=2, t=0.6), s.d(-5.6, -1, ROSSO, 2, 2), s.l(-6, 1, -12, 6, 1, NERO, s=0)


def canale_alveo(ic):
    """Il letto vero, col cuscino, e l'auto finita per terra di fianco."""
    tappeto(ic, 13, c(TERRA, 4))
    with ic.cosa(-5, 12) as s:
        s.r(-13, -21, 3, 24, "legno", b=1.2, t=1), s.r(12, -13, 3, 16, "legno", b=1.2, t=1), s.r(-10, -9, 22, 7, "bianco", b=2), s.nuvola([(-7, -12, 3.4), (-4, -12, 3.2)], "bianco", b=2, t=0.6), s.piena([(-2, -13), (6, -13.4), (12.6, -11), (13, -1), (4, 0.4), (-2, -1)], "acqua", b=3)
        s.r(-12, -2.4, 26, 2.4, "legno", b=1)
    with ic.cosa(11, 11, 0.56, rot=28) as s:
        scocca(s, "rosso")
    with ic.cosa(ombra=False) as s:
        for x, y in ((6, -8), (12, -10), (17, -5)):
            s.p(stellato(x, y, 3, 1.3), "giallo", b=0.8, t=1)


DISEGNI = tuple(n for n in dict(globals()) if n.startswith("canale_"))
