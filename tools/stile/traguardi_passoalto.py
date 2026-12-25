#!/usr/bin/env python3
"""Le icone degli obiettivi del Passo Alto: dodici serie da quattro gradi e venti imprese; gli attrezzi sono quelli di traguardi.py.

La cornice è un cristallo di neve: un esagono con una punta a ogni spigolo. Dentro è sempre notte: la luna, le creste innevate, la neve per terra.
Le imprese tengono il sole di tutte le altre. Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CORALLO, CREMA, CROMO, DX, DY, LUCI, MARE, MAT, METALLO, N, NERO, NEUTRO, PAGLIA, ROSSO, TERRA, VERDE, VERDE_VIVO, VETRO, XX, YY, alloro, c, corona, di,
                       giro, imperial, luccica, moneta, morbida, ruota, scacchi, stellato)
from traguardi_montagna import ombra_cornice
from traguardi_ondata2 import muso_rocket, pino, scia
from traguardi_ondata4 import scritta
from traguardi_usato import muso


def _cristallo():
    m = np.max([np.abs(DX * np.cos(q) + DY * np.sin(q)) for q in np.radians((0, 60, 120))], axis=0) <= 19.8
    for g in range(30, 390, 60):                        # una punta a ogni spigolo, con i due rami
        u, v = DX * np.cos(np.radians(g)) + DY * np.sin(np.radians(g)), -DX * np.sin(np.radians(g)) + DY * np.cos(np.radians(g))
        m |= (np.abs(v) <= 2.2) & (u > 0) & (u <= 23.6)
    return m


CRISTALLO = _cristallo()
FORMA, SMALTO, FONDO = {"vetta": CRISTALLO}, {"vetta": "acqua"}, {"vetta": (di(VETRO, 1, 2, 3, 4, 5), "liscio")}
PROPRI, NOTTI = {}, {}
CIELI = {"notte": di(VETRO, 1, 1, 2, 3, 4, 5), "alba": di(CIELO, 0, 1, 2, 3, 5, 7), "blu": di(MARE, 1, 2, 3, 4, 5, 7), "viola": di(CIELO, 0, 0, 1, 2, 3, 4)}


# ---------------------------------------------------------------------------------------------------- il posto

def brina(ic, g):
    """La brina sulla cornice: un granello chiaro ogni tanto."""
    A = CRISTALLO & ~ic.dentro
    M = MAT[METALLO[g]]
    x, y = np.floor(XX), np.floor(YY)
    ic.px[A & ((x * 7 + y * 13) % 19 == 0)] = M[6]
    ic.px[A & ((x * 11 + y * 5) % 23 == 0)] = M[2]


def scena(ic, g, ora=None, y=9, luna=None, cime=True):
    """La notte dentro la cornice: cielo a fasce e stelle, le creste, la neve fino in fondo."""
    brina(ic, g)
    ora = ora or ("notte", "blu", "viola", "notte")[g]
    d, x, v = ic.dentro, np.floor(XX - 24), np.floor(YY - 24)
    px = np.array(CIELI[ora], np.uint8)[np.clip(((v + 19) * 6 // (y + 19)).astype(int), 0, 5)]
    px[((x * 31 + v * 57) % 53 == 0) & (v < y - 5)] = AVORIO
    if luna:
        lx, ly, r = luna
        q = np.hypot(x - lx, v - ly)
        px[q < r] = c(NEUTRO, 14)
        px[(q < r) & (np.hypot(x - lx - r * 0.4, v - ly + r * 0.2) < r * 0.36)] = c(NEUTRO, 12)
    if cime:
        alta = y - 3 - 7 * np.abs(np.sin((x + 31) * 0.19)) - 2.4 * np.abs(np.sin((x + 5) * 0.47))
        m = (v >= alta) & (v < y)
        px[m] = c(VETRO, 3)
        px[m & (v < alta + 3 + (x % 3))] = c(CROMO, 9)
        px[m & (v < alta + 3 + (x % 3)) & (np.cos((x + 31) * 0.19) * np.sin((x + 31) * 0.19) < 0)] = c(CROMO, 6)
    neve = v >= y
    px[neve] = np.where((x * 5 + v * 3) % 17 < 2, c(CROMO, 8), c(CROMO, 10))[neve]
    px[v == y] = c(CROMO, 13)
    px[neve & (v > y + 4) & ((x * 3 + v * 7) % 13 < 3)] = c(CROMO, 9)
    ic.px[d] = px[d]
    ombra_cornice(ic)


# ---------------------------------------------------------------------------------------------------- le cose che tornano in più disegni

def fiocco(s, x, y, q=8.0, mat="bianco", w=1.6, rami=True):
    for a in range(30, 390, 60):
        s.l(x, y, *giro(x, y, q, a), w, mat, b=0.8)
        if rami:
            p = giro(x, y, q * 0.6, a)
            for v in (-48, 48):
                s.l(*p, *giro(*p, q * 0.36, a + v), max(1, w - 0.4), mat, b=0.6)
    s.e(x, y, w * 0.9, mat=mat, b=0.8, t=1)


def pneumatico(s, x, y, q=13.0, cerchio="argento", consumo=0.0, denti=20):
    """La gomma di fianco coi tasselli: più è consumata, meno sporgono."""
    alto = 2.2 * (1 - consumo)
    if alto > 0.5:
        for i in range(denti):
            a = i * 360 / denti
            s.l(*giro(x, y, q - 1, a), *giro(x, y, q + alto, a), 2.4, "gomma", b=0.8, t=0.6)
    s.e(x, y, q, mat="gomma", b=3), s.a(x, y, q * 0.72, 0, 360, 1.2, "bianco"), s.e(x, y, q * 0.56, mat=cerchio, b=2.4)
    for i in range(5):
        s.e(*giro(x, y, q * 0.33, i * 72 - 90), 1.1, mat="nero", b=0.6)
    s.e(x, y, q * 0.14, mat="ferro", b=1)


def busta(s, x, y, w=16, h=11, francobollo="rosso", mat="carta"):
    s.r(x - w / 2, y - h / 2, w, h, mat, b=1.2, t=0.6)
    s.l(x - w / 2 + 1, y - h / 2 + 1, x, y + 1, 1, MAT[mat][1], s=0), s.l(x + w / 2 - 1, y - h / 2 + 1, x, y + 1, 1, MAT[mat][1], s=0)
    s.r(x + w / 2 - 4.6, y + h / 2 - 5, 3.4, 3.8, francobollo, b=0.8, t=1)


def corriere(s, x, y, k=1.0, occhi=True):
    """Il corriere a mezzo busto: colbacco, sciarpa, la borsa a tracolla. Il mento in y."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.piena(P((-11, 13), (-10, 4), (-5, 1), (5, 1), (10, 4), (11, 13)), "blu", b=3), s.l(x - 8 * k, y + 3 * k, x + 7 * k, y + 13 * k, 2.4 * k, "cuoio", b=1)
    s.e(x, y - 5 * k, 6 * k, 6.6 * k, "pelle", b=4, t=0.3)
    s.piena(P((-7, 0), (0, 2.4), (7, 0), (7, 4), (0, 6.4), (-7, 4)), "rosso", b=1.6, t=0.4), s.r(x + 2 * k, y + 3 * k, 4 * k, 8 * k, "rosso", b=1.4)
    s.piena(P((-8.4, -5), (-8, -14), (0, -16), (8, -14), (8.4, -5), (5.4, -5.6), (5, -9.4), (-5, -9.4), (-5.4, -5.6)), "mogano", b=3, t=1), s.e(x, y - 12 * k, 1.7 * k, mat="oro", b=1)
    if occhi:
        for v in (-1, 1):
            s.d(x + v * 2.6 * k - 0.5, y - 6 * k, NERO, 1, 2)
    s.e(x, y - 3.4 * k, 1.4 * k, 1.2 * k, "rosa", b=1, t=0.6)


def lastra(s, x, y, rx, ry=3.4, crepa=False):
    s.piena([(x - rx, y), (x - rx * 0.6, y - ry), (x + rx * 0.1, y - ry * 0.8), (x + rx * 0.7, y - ry), (x + rx, y + ry * 0.1), (x + rx * 0.5, y + ry), (x - rx * 0.2, y + ry * 0.8), (x - rx * 0.7, y + ry)], "vetro", b=1.6, t=2)
    s.l(x - rx * 0.5, y - ry * 0.2, x - rx * 0.1, y - ry * 0.5, 1, BIANCO, s=0), s.l(x + rx * 0.2, y + ry * 0.4, x + rx * 0.6, y, 1, BIANCO, s=0)
    if crepa:
        s.curva([(x - rx * 0.3, y - ry * 0.6), (x, y), (x - 2, y + ry * 0.4), (x + 2, y + ry * 0.7)], 1, c(MARE, 3), s=0)


def palina(s, x, y, h=20):
    for i in range(5):
        s.r(x - 1.4, y - h + i * h / 5, 2.8, h / 5, "arancio" if i % 2 == 0 else "nero", b=1, t=0.4)
    s.r(x - 1, y - h + 1, 2, 2, CREMA, s=0)


def baita(s, x, y, k=1.0, luce=True):
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.r(x - 11 * k, y - 10 * k, 22 * k, 10 * k, "mogano", b=1.6, t=0.4)
    for i in range(3):
        s.l(x - 11 * k, y - (2.4 + i * 3) * k, x + 11 * k, y - (2.4 + i * 3) * k, 1, MAT["mogano"][1], s=0)
    s.r(x + 5 * k, y - 21 * k, 3.4 * k, 7 * k, "ferro", b=1)
    s.p(P((-14, -8.6), (-8, -17.4), (8, -17.4), (14, -8.6)), "bianco", b=2.4, t=0.4)
    s.r(x - 8 * k, y - 7.4 * k, 5 * k, 4.4 * k, AMBRA if luce else "notte", s=0), s.r(x - 5.9 * k, y - 7.4 * k, 1, 4.4 * k, MAT["mogano"][1], s=0), s.r(x + 1.4 * k, y - 7.8 * k, 5 * k, 7.8 * k, "legno", b=1, t=0.8), s.d(x + 5 * k, y - 4 * k, AMBRA)


def pattino(s, x, y, k=1.0, mat="bianco"):
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.piena(P((-7, -16), (1, -16), (2, -7), (9, -4), (10, 1), (-7, 1)), mat, b=3, t=0.4), s.r(x - 7.6 * k, y - 18 * k, 9.6 * k, 3 * k, "rosso", b=1.2)
    for i in range(3):
        s.l(x - 1 * k, y - (13 - i * 3.4) * k, x + 2.4 * k, y - (12.4 - i * 3.4) * k, 1, ROSSO, s=0)
    for u in (-5, 6):
        s.r(x + u * k, y + 1 * k, 2, 3.4 * k, "ferro", b=0.8)
    s.via(P((-9, 5), (8, 5), (11, 2.6)), 1.8 * k, "argento", b=1)


# ==================================================================================================== LE SERIE

def vetta_traguardo(ic, g):
    """La bandiera in cima: piantata nella neve, con l'alloro, la coppa di ghiaccio, la corona sulla montagna."""
    scena(ic, g, y=(9, 10, 11, 12)[g], luna=(10, -9, 4) if g < 2 else None, cime=g != 3)
    if g == 0:
        with ic.cosa(0, 14) as s:
            s.piena([(-15, 3), (-8, -5), (0, -8), (8, -4), (15, 3)], "bianco", b=3, t=-0.4), s.r(-5.4, -30, 2, 24, "legno", b=1), s.e(-4.4, -31, 1.8, mat="oro", b=1)
            m = s.M_p(morbida([(-3, -29), (3, -31), (9, -28), (15, -30), (15, -17), (9, -15), (3, -18), (-3, -16)], True))
            s.metti(m, "bianco", 2), s.metti(m & ((np.floor((s.U + 40) / 3.5) + np.floor((s.V + 60) / 3.5)) % 2 == 0), "nero", 2, s=0, t=0.6)
    elif g == 1:
        with ic.cosa(0, 1) as s:
            alloro(s, 0, 0, 13, "verde"), s.piena([(-9, 8), (-3, -6), (0, -9), (4, -5), (10, 8)], "acciaio", b=3), s.piena([(-4.4, -2.6), (0, -9), (5.6, -1.6), (3, -3.4), (0.6, -0.6), (-1.8, -3)], "bianco", b=1.6, t=1), s.t(0.4, 5, "10", AVORIO)
    elif g == 2:
        with ic.cosa(0, 1) as s:
            for v in (-1, 1):
                s.a(v * 9, -6, 4.4, 0, 360, 2, "vetro", t=1)
            s.piena([(-9.4, -14), (9.4, -14), (8, -2), (2.4, 3), (-2.4, 3), (-8, -2)], "vetro", b=4, t=1.4), s.r(-1.6, 2, 3.2, 6, "vetro", b=1, t=1), s.r(-6, 7.6, 12, 4, "legno", b=1, t=1), s.e(0, -14, 9.4, 1.8, "vetro", b=1, t=2), s.t(0.4, -6, "35", NERO), s.l(-7, -11, -5.6, -3, 1, BIANCO, s=0)
            for x, h in ((-7, 4), (-3.6, 3), (5, 4.6)):
                s.p([(x - 1.2, 0), (x + 1.2, 0), (x, h)], "vetro", b=0.6, t=2.4)
    else:
        ic.alone(0, -6, 15, 2)
        with ic.cosa(0, 14) as s:
            s.piena([(-20, 5), (-11, -9), (-6, -8), (0, -20), (6, -9), (10, -11), (20, 5)], "acciaio", b=5, t=0.2), s.piena([(-6, -8), (0, -20), (6, -9), (3.4, -10.6), (1.4, -6.6), (-1.4, -10), (-3.4, -6)], "bianco", b=2, t=1), s.piena([(7, -7.6), (10, -11), (14, -5.4), (11, -7)], "bianco", b=1.2, t=1), s.piena([(-14, -4.4), (-11, -9), (-7.4, -8), (-10, -4.6)], "bianco", b=1.2, t=1)
        with ic.cosa(0, -9) as s:
            corona(s, 0, 0, 20, 12, "oro", "blu")
        luccica(ic, 12, -10, 2), luccica(ic, -11, -3, 1)


def vetta_notti(ic, g):
    """Le lune: tre fasi in fila, dodici sul quadrante, il calendario dell'inverno, la luna piena che non finisce mai."""
    scena(ic, g, y=(12, 13, 12, 13)[g], cime=g != 2)
    if g == 0:
        for x, y, k in ((-11, 2, 0.35), (0, -5, 0.0), (11, 2, -0.35)):
            with ic.cosa(x, y) as s:
                m = s.M_e(0, 0, 5.4)
                if k:
                    m &= ~s.M_e(k * 10, -0.6, 4.8)
                s.metti(m, "carta", 3, t=0.6)
                if not k:
                    s.e(-1.6, 1, 1.2, mat="sabbia", s=0), s.e(1.8, -1.8, 1, mat="sabbia", s=0)
        ic.alone(0, -5, 9)
    elif g == 1:
        with ic.cosa(0, -1) as s:
            s.e(0, 0, 14.6, mat="argento", b=2.6), s.e(0, 0, 11.8, mat="notte", b=1.4)
            for i in range(12):
                x, y = giro(0, 0, 9, i * 30 - 90)
                s.metti(s.M_e(x, y, 1.9) & ~(s.M_e(x + (i - 6) * 0.5, y, 1.7) if i != 6 else np.zeros_like(s.U, bool)), "carta", 1, t=1)
            s.piena(stellato(0, 0, 4.4, 1.8), "oro", b=1.4, t=0.6)
    elif g == 2:
        with ic.cosa(0, 1) as s:
            s.r(-13, -14, 26, 28, "carta", b=1, t=0.6), s.r(-13, -14, 26, 6.4, "blu", b=1.2)
            for x in (-7.6, 0, 7.6):
                s.r(x - 0.8, -16.6, 1.8, 4.8, "argento", b=0.6)
            for i in range(15):
                x, y = -9.6 + i % 5 * 4.8, -4 + i // 5 * 5.6
                fiocco(s, x, y, 2.4, "blu", 1, False) if i % 3 == 0 else s.metti(s.M_e(x, y, 1.9) & ~s.M_e(x + 1.2, y - 0.4, 1.6), "viola", 1) if i % 3 == 1 else s.r(x - 1.5, y - 1.5, 3, 3, MAT["carta"][2], s=0)
    else:
        ic.alone(0, -2, 18, 2)
        with ic.cosa(0, -2) as s:
            s.e(0, 0, 13.4, mat="platino", b=6, t=0.6)
            for x, y, q in ((-5, -4, 3), (4, 3, 3.6), (5.4, -6, 1.8), (-5, 5.4, 1.8), (0, -9, 1.2)):
                s.e(x, y, q, q * 0.9, "argento", b=1.2, s=0, t=0.4)
            s.t(0.4, 0, "100", NERO, 1)
        with ic.cosa(0, 14, ombra=False) as s:           # le nuvole sotto
            s.nuvola([(-14, 0, 4), (-7, -2, 5), (1, 0, 4.4), (8, -2, 5), (15, 0, 4)], "nuvola", b=2, t=0.6)
        luccica(ic, -7, -10, 2)


def vetta_km(ic, g):
    """La posta: il sacco, il furgone, la locomotiva con lo spazzaneve, l'aereo."""
    scena(ic, g, y=(11, 11, 11, 15)[g], luna=(11, -9, 3.4) if g != 3 else None, cime=g < 3)
    if g == 0:
        with ic.cosa(0, 13) as s:
            busta(s, -4, -18, 11, 8), s.piena([(-9, 2), (-12, -6), (-8, -13), (-4, -15), (5, -15), (8, -13), (12, -6), (10, 2)], "sabbia", b=5), s.l(-6, -14, 7, -14, 2.2, "cuoio", b=1), s.via([(7, -14), (11, -17), (12, -12)], 1.4, "cuoio"), scritta(s, 0, -4, "MAIL", c(MARE, 4))
    elif g == 1:
        with ic.cosa(0, 14) as s:
            s.piena([(-18, -3), (-18, -18), (-14, -20), (6, -20), (9, -13), (17, -11), (18.6, -3)], "bianco", b=3), s.r(-18, -9, 25, 3, "rosso", b=1), s.r(-18, -6, 36, 2, "blu", b=1), s.p([(3, -18), (6, -18), (8, -12.4), (3, -12.4)], "vetro", b=1, t=1), s.r(-18, -20.6, 25, 2.4, "bianco", b=1, t=1.4)
            busta(s, -8, -14, 9, 6)
            for x in (-10.6, 11):
                ruota(s, x, -3, 4.2, fascia=True)
    elif g == 2:
        with ic.cosa(1, 14) as s:
            s.r(-19, -18, 13, 15, "rosso", b=2), s.r(-20, -20, 15, 3, "nero", b=1.2, t=1), s.r(-16, -15.4, 7, 5.4, AMBRA, s=0), s.r(-7, -14, 19, 10, "nero", b=4, t=1), s.r(5, -20, 4, 7, "nero", b=1.4, t=1), s.e(-1, -14, 3, 2.6, "ottone", b=1.4), s.r(1.4, -14.4, 1.4, 10.6, "oro", b=0.6), s.e(12, -9, 3, mat="carta", b=1.4, t=1)
            s.p([(11, -3), (20, 3), (11, 3)], "rosso", b=1.6, t=0.6)
            for x, q in ((-14, 4), (-5, 3), (2, 3), (8.4, 2.4)):
                s.e(x, -1, q, mat="ferro", b=1.4), s.e(x, -1, q * 0.4, mat="rosso", b=0.8)
            s.nuvola([(5, -24, 2.6), (1, -27, 3.4), (-5, -28, 3)], "nuvola", b=2, t=0.6)
    else:
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-15, 13, 4), (-8, 11, 5), (0, 13, 5), (8, 11, 5), (15, 13, 4)], "nuvola", b=2, t=0.6)
        with ic.cosa(0, -2, rot=-10) as s:
            s.p([(-14, -1), (-19, -9), (-15, -9), (-9, -1)], "rosso", b=1.4), s.piena([(-17, 0), (-10, -4), (9, -4.4), (15, -1), (16, 1.4), (12, 3.4), (-9, 3.6)], "platino", b=3), s.p([(-2, 0), (6, 0), (1, 10), (-5, 10)], "argento", b=1.6), s.p([(1, -4), (5, -4), (0, -10), (-3, -10)], "argento", b=1.2, t=-0.6)
            for x in (-7, -3, 1, 5):
                s.d(x, -1.6, c(MARE, 4), 2, 2)
            s.p([(9, -4), (13, -2), (9, -1.4)], "vetro", b=1, t=1), s.l(17, -4, 17, 6, 1.4, "nuvola", s=0)
        with ic.cosa(-9, 8, rot=14) as s:
            busta(s, 0, 0, 9, 6)
        luccica(ic, 12, -9, 2)


def vetta_limite(ic, g):
    """La gomma misurata: col calibro, il gommista che annuisce, il salvadanaio di gomma, la gomma d'oro con l'infinito."""
    scena(ic, g, y=(12, 12, 11, 12)[g], cime=g < 2)
    if g == 0:
        with ic.cosa(-4, 3) as s:
            pneumatico(s, 0, 0, 11.6)
        with ic.cosa(10, -1) as s:                      # il calibro
            s.r(-1.6, -15, 3.4, 30, "argento", b=1), s.r(-7, -11, 8, 3, "argento", b=1), s.r(-7, -4, 9, 3, "ottone", b=1)
            for i in range(8):
                s.d(0, -7 + i * 2.4, NERO, 1 + i % 2, 1)
    elif g == 1:
        with ic.cosa(0, 7, dentro=ic.dentro) as s:      # il gommista
            s.piena([(-13, 15), (-11, 4), (-5, 1), (5, 1), (11, 4), (13, 15)], "jeans", b=3), s.r(-6, 5, 12, 12, "cuoio", b=1.4), s.e(0, -5, 6.2, 6.8, "pelle2", b=4, t=0.4), s.p([(-7, -8), (-6, -13.6), (6, -13.6), (7, -8)], "rosso", b=2, t=0.6), s.r(-8, -8.6, 12, 2, "rosso", b=0.8, t=-0.6)
            s.l(-3.6, -5.4, -1.4, -5.4, 1, NERO, s=0), s.l(1.4, -5.4, 3.6, -5.4, 1, NERO, s=0), s.piena([(-5, -1.6), (0, -3.4), (5, -1.6), (3, 0.4), (-3, 0.4)], "nero", b=1.2, t=1.4)
        with ic.cosa(12, -5) as s:
            s.via([(-4, 0), (-1, 4), (5, -5)], 3.2, "verde", b=1.2, t=1)
    elif g == 2:
        with ic.cosa(0, 5) as s:                        # il maialino
            for x in (-7, 6):
                s.r(x - 2, 6, 4.4, 5, "rosa", b=1.2, t=-0.4)
            s.a(13, -2, 2.4, 0, 300, 1.2, "rosa"), s.e(0, 0, 13, 9.4, "rosa", b=5, t=0.6), s.p([(-9, -6), (-7, -12), (-3, -8)], "rosa", b=1.2, t=1), s.e(-12, 0, 3.4, 3, "rosa", b=1.4, t=1.2), s.d(-13.4, -0.6, NERO, 1, 2), s.d(-11, -0.6, NERO, 1, 2), s.d(-7, -3, NERO, 2, 2)
            s.metti(s.M_e(0, 0, 13, 9.4) & (np.abs(s.U - 2) < 4.6), "gomma", 3, t=1)      # la fascia di battistrada attorno alla pancia
            for i in range(5):
                s.l(-1.6, -6 + i * 3.4, 2, -4.6 + i * 3.4, 1, MAT["gomma"][6], s=0), s.l(2, -4.6 + i * 3.4, 5.6, -6 + i * 3.4, 1, MAT["gomma"][6], s=0)
            s.r(-2, -9.8, 6, 1.4, NERO, s=0)
        with ic.cosa(1, -9) as s:
            moneta(s, 0, 0, 4.4)
    else:
        ic.alone(0, 0, 17, 2)
        with ic.cosa(0, 0) as s:
            for i in range(20):
                s.l(*giro(0, 0, 13, i * 18), *giro(0, 0, 16, i * 18), 2.6, "oro", b=0.9)
            s.e(0, 0, 14, mat="oro", b=3), s.e(0, 0, 10, mat="platino", b=2)
            for v in (-1, 1):
                s.a(v * 3.7, 0, 3.4, 0, 360, 2.2, "notte", t=0.6)
        luccica(ic, -9, -10, 2), luccica(ic, 11, 6, 1)


def vetta_gomme(ic, g):
    """La mano leggera: il guanto sul volante, la ballerina, la volpe, la neve senza un'orma."""
    scena(ic, g, y=(12, 11, 9, 5)[g], luna=(9, -10, 4) if g == 3 else None)
    if g == 0:
        with ic.cosa(0, 6) as s:
            s.a(0, 0, 13, 0, 360, 3, "legno"), s.l(-12, 0, 12, 0, 2.4, "argento", b=1), s.e(0, 0, 4, mat="argento", b=1.6)
        with ic.cosa(-1, -7) as s:                      # due dita di guanto
            s.r(-6, -10, 13, 7, "cuoio", b=2.4), s.r(-7, -12, 15, 3, "bianco", b=1.4)
            for x in (-3.6, 0.6):
                s.r(x, -4, 3.4, 6, "cuoio", b=1.4, rad=1.4, t=0.6)
    elif g == 1:
        with ic.cosa(0, 12) as s:                       # sulle punte
            s.l(0, 0, 0.6, -13, 2.4, "pelle", b=1), s.l(0.6, -12, -9, -9, 2.2, "pelle", b=1), s.p([(-1.4, 0), (1.4, 0), (0.6, 3.4), (-0.6, 3.4)], "rosa", b=0.8)
            s.piena([(-11, -13), (-4, -17), (4, -17), (12, -13.4), (6, -11), (0, -12), (-6, -11)], "rosa", b=2, t=1), s.p([(-3, -23), (3, -23), (2, -16), (-2, -16)], "rosa", b=1.4), s.e(0, -26, 3, mat="pelle", b=2), s.e(0, -28.4, 2, mat="mogano", b=1.2)
            s.via([(-2.4, -22), (-9, -25), (-7, -30)], 1.6, "pelle", b=0.8), s.via([(2.4, -22), (9, -25), (7, -30)], 1.6, "pelle", b=0.8)
    elif g == 2:
        with ic.cosa(0, 10) as s:
            s.piena([(8, -4), (15, -10), (20, -6), (17, 1), (9, 0)], "arancio", b=2.4), s.e(18.4, -6, 2.6, mat="bianco", b=1.4), s.piena([(-9, -9), (3, -10), (10, -5), (9, 0), (-8, 0)], "arancio", b=3)
            for x in (-7, -3, 5, 8):
                s.l(x, -2, x - 0.6, 5, 1.8, "mogano", b=0.8)
            s.piena([(-17, -8), (-11, -14), (-6, -13), (-6, -7), (-11, -6)], "arancio", b=2.4, t=0.6), s.p([(-10, -12), (-9.4, -18.4), (-5.6, -12.6)], "arancio", b=1.2), s.p([(-16, -7.4), (-10, -8.6), (-8, -6), (-12, -5.4)], "bianco", b=1), s.d(-17.4, -8.4, NERO, 2, 2), s.d(-11.4, -10.6, NERO, 1, 2)
    else:
        with ic.cosa(-9, 9) as s:
            pino(s, 0, 0, 20)
        with ic.cosa(10, 6) as s:
            pino(s, 0, 0, 13)
        with ic.cosa(3, 15, ombra=False) as s:          # il cappello del maestro, e nessun'orma attorno
            s.e(0, 0, 8, 2, "bianco", b=1, t=1), s.p([(-8, 0), (0, -6), (8, 0)], "platino", b=2.4, t=0.6)
        luccica(ic, 3, 8, 2), luccica(ic, -3, 13, 1), luccica(ic, 13, 12, 1)


def vetta_ghiaccio(ic, g):
    """Il pattino: di legno col laccio, d'acciaio, il salto, il cigno sul lago."""
    scena(ic, g, y=(8, 8, 9, 3)[g], cime=g < 3, luna=(0, -9, 5) if g == 3 else None)
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            lastra(s, 0, 14, 17, 4)
        with ic.cosa(0, 8) as s:
            pattino(s, 0, 0, 1.0, "cuoio")
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            lastra(s, 0, 14, 19, 4), s.l(-15, 15, 15, 12, 1, BIANCO, s=0)
        with ic.cosa(1, 8, rot=-12) as s:
            pattino(s, 0, 0, 1.12)
        with ic.cosa(ombra=False) as s:
            for x, y in ((-13, 9), (-16, 5), (-11, 4)):
                s.d(x, y, BIANCO, 2, 2)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            lastra(s, 0, 15, 19, 3.6, True)
        with ic.cosa(0, 0, 0.9, rot=28) as s:           # l'auto in aria che gira
            s.piena([(-15, -4), (-8, -5), (-4, -10), (5, -10), (10, -5), (15, -3.6), (15, 2), (-15, 2)], "rosso", b=3), s.p([(-6, -5), (-3, -9), (4, -9), (8, -5)], "vetro", b=1.2, t=1)
            for x in (-9, 9):
                ruota(s, x, 2, 3.8)
        with ic.cosa(ombra=False, filo=False) as s:
            s.a(0, 0, 17, 200, 262, 1.6, BIANCO), s.a(0, 0, 17, 20, 82, 1.6, BIANCO)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 4, 48, 24, c(VETRO, 6), s=0)
            for x, y, w in ((-4, 7, 8), (-7, 10, 14), (-3, 13, 7), (-6, 16, 12)):
                s.r(x, y, w, 1, c(NEUTRO, 13), s=0)
        with ic.cosa(0, 7) as s:
            s.piena([(-12, 0), (-10, -6), (-2, -8), (8, -10), (15, -13), (13, -4), (8, 2), (-6, 3)], "platino", b=4, t=0.6), s.via([(-8, -4), (-12, -9), (-10, -15), (-6, -16)], 3, "platino", b=1.4, t=0.8), s.e(-6, -16, 2.6, 2.2, "platino", b=1.4, t=1), s.p([(-4.4, -17), (0, -15), (-4.4, -14.4)], "arancio", b=0.8), s.d(-6, -17, NERO)
            for p in ([(-2, -4), (4, -6), (11, -9)], [(-1, -1), (5, -3), (11, -5)]):
                s.curva(p, 1, MAT["platino"][2], s=0)
            corona(s, -6.4, -19, 6, 4, "oro")
        luccica(ic, 13, -3, 1)


def vetta_lastre(ic, g):
    """Il ghiaccio scansato: il cartello, lo slalom, il rompighiaccio in secca, il cubetto nel bicchiere degli altri."""
    scena(ic, g, y=(12, 6, 11, 10)[g], luna=(-10, -9, 4) if g == 0 else None)
    if g == 0:
        with ic.cosa(1, 0) as s:
            s.r(-1.2, 4, 2.6, 16, "acciaio", b=1), s.p([(0, -15), (13, -2), (0, 11), (-13, -2)], "giallo", b=1.8), s.p([(0, -12), (10, -2), (0, 8), (-10, -2)], "giallo", b=0.8, t=1.2, s=0)
            fiocco(s, 0, -2, 6.4, "nero", 1.4)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-3, 6), (3, 6), (22, 26), (-22, 26)], c(ASFALTO, 5), s=0), lastra(s, -4, 11, 5, 1.8), lastra(s, 6, 16, 6.4, 2.4), lastra(s, -8, 21, 7, 2.4)
            s.curva([(1, 7), (4, 10), (-3, 14), (-4, 17), (5, 21)], 1.4, AMBRA, s=0)
        with ic.cosa(0, 3, 0.62) as s:
            muso(s, 0, 0, "rosso", 0.9)
        for x in (-13, 13):
            with ic.cosa(x, 8) as s:
                palina(s, 0, 2, 17)
    elif g == 2:
        with ic.cosa(0, 11) as s:
            s.piena([(-18, -6), (17, -9), (12, 3), (-13, 3)], "rosso", b=3), s.r(-17, -8, 30, 2.4, "bianco", b=1), s.r(-10, -15, 15, 8, "bianco", b=2), s.r(-7, -20, 5, 6, "giallo", b=1.4), s.r(-7, -17.6, 5, 1.6, "nero", s=0)
            for x in (-8, -4, 0):
                s.d(x, -12.4, c(MARE, 4), 2, 2)
            s.l(9, -9, 9, -18, 1.2, "acciaio")
        with ic.cosa(0, 14, ombra=False) as s:
            for x, h in ((-14, 5), (-7, 4), (1, 6), (9, 4), (15, 5)):
                s.p([(x - 4, 3), (x - 2, -h + 2), (x + 2, -h + 1), (x + 4, 3)], "vetro", b=1.2, t=2)
        with ic.cosa(12, -9) as s:
            s.via([(-4, -4), (4, 4)], 2.8, "rosso", b=1), s.via([(4, -4), (-4, 4)], 2.8, "rosso", b=1)
    else:
        ic.alone(0, 0, 16, 2)
        with ic.cosa(0, 0) as s:
            s.p([(-9, -12), (9, -12), (7, 14), (-7, 14)], "vetro", b=2, t=1.8), s.p([(-8, -4), (8, -4), (6.4, 12.4), (-6.4, 12.4)], "arancio", b=3, t=0.6, s=0), s.l(-7, -9, -5.6, 8, 1, BIANCO, s=0)
            s.l(3, -7, 10, -19, 1.8, "rosso", b=0.8), s.e(-8.4, -12, 4.4, mat="giallo", b=1.4), s.e(-8.4, -12, 2.8, mat="carta", b=0.8, s=0)
        with ic.cosa(12, 12, rot=14) as s:              # il cubetto resta fuori
            s.r(-4.6, -4.6, 9.2, 9.2, "platino", b=1.6, rad=1, t=1), s.r(-2.4, -2.4, 3, 1, BIANCO, s=0)
        luccica(ic, 11, 7, 2)


def vetta_tempo(ic, g):
    """La candela, la pila, il cronometro gelato, la stella cadente."""
    scena(ic, g, y=(12, 12, 12, 12)[g], cime=g != 2)
    if g == 0:
        ic.alone(0, -6, 13, 2)
        with ic.cosa(0, 13) as s:
            s.e(0, 1, 11, 3, "ottone", b=1.4), s.a(11, -1, 3, 0, 360, 1.6, "ottone"), s.r(-4, -17, 8, 18, "carta", b=2.6), s.r(-4, -14, 2.4, 6, "carta", b=1, t=1.4), s.l(0, -20, 0, -17, 1, NERO, s=0)
            s.piena([(0, -31), (3.4, -23), (0, -19), (-3.4, -23)], "arancio", b=2, t=0.6), s.piena([(0, -27), (1.6, -22.6), (0, -20.4), (-1.6, -22.6)], "giallo", b=1, t=1.4)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-3, 1), (0, -4), (24, -20), (24, 6)], c(PAGLIA, 11), s=0), s.p([(0, 0), (2, -3), (24, -14), (24, 0)], c(PAGLIA, 14), s=0)
        with ic.cosa(-7, 3, rot=-22) as s:
            s.r(-11, -3.4, 15, 7, "rosso", b=2.4), s.p([(3, -3.4), (8, -6.4), (8, 6.4), (3, 3.4)], "argento", b=1.6), s.e(8.4, 0, 2, 6, "giallo", b=1, t=1), s.r(-5, -5, 4, 2, "argento", b=0.8)
    elif g == 2:
        with ic.cosa(0, 1) as s:
            s.r(-2.4, -18.6, 4.8, 4, "argento", b=1), s.l(9.4, -12, 12, -14.6, 3, "argento", b=1), s.e(0, 0, 14.4, mat="argento", b=2.6), s.e(0, 0, 11.4, mat="carta", b=1.4, t=0.6)
            for a in range(0, 360, 30):
                u, v = giro(0, 0, 9.6, a)
                s.d(u - 0.5, v - 0.5, NERO)
            s.t(0.4, 3.4, "73", NERO, 1), s.l(0, 0, *giro(0, 0, 8, 290), 1.4, "rosso", b=0.6), s.e(0, 0, 1.6, mat="ferro", b=0.8)
            for x, h in ((-10, 6), (-6, 4), (-1, 7), (5, 5), (9, 7)):
                y = (14 ** 2 - x * x) ** 0.5
                s.p([(x - 1.6, y - 1), (x + 1.6, y - 1), (x, y + h)], "vetro", b=0.8, t=2.4)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for i, col in enumerate((c(MARE, 6), c(MARE, 9), c(PAGLIA, 12), CREMA)):
                s.p([(-22, -20 + i * 1.6), (6, -2 - 3 + i), (4, 5 - i)], col, s=0)
        ic.alone(6, 1, 12, 2)
        with ic.cosa(6, 1, rot=14) as s:
            s.p(stellato(0, 0, 10.6, 4.6), "oro", b=2.6, t=0.6), s.t(0.4, 0.8, "66", NERO)
        luccica(ic, -9, 4, 1), luccica(ic, 13, -9, 2)


def vetta_battuti(ic, g):
    """Il libro del rifugio: cinque firme, dodici guidoni, il palo coi cartelli, la montagna scolpita."""
    scena(ic, g, y=(13, 13, 12, 13)[g], cime=g < 3, luna=(11, -10, 3) if g == 2 else None)
    if g == 0:
        with ic.cosa(0, 2) as s:
            s.piena([(-16, -10), (-8, -12), (0, -9), (8, -12), (16, -10), (16, 10), (8, 8), (0, 11), (-8, 8), (-16, 10)], "carta", b=2, t=0.8), s.l(0, -9, 0, 11, 1, MAT["carta"][0], s=0)
            scritta(s, -8, -5, "TOM", c(MARE, 4)), scritta(s, -8, 2, "REX", c(TERRA, 4)), scritta(s, 8, -5, "JEB", c(MARE, 4))
            for x, y, q in ((-13, 7, TERRA), (3, 1, MARE)):     # due firme che non si leggono
                s.curva([(x, y), (x + 2, y - 2), (x + 4, y + 1), (x + 6, y - 2), (x + 9, y)], 1, c(q, 4), s=0)
        with ic.cosa(9, 9, rot=30) as s:
            s.r(-1, -14, 2, 15, "rosso", b=0.8), s.p([(-1, 1), (1, 1), (0, 4)], "oro", b=0.6)
    elif g == 1:
        with ic.cosa(0, 0) as s:
            for r in range(3):
                y = -13 + r * 9
                s.curva([(-18, y), (-6, y + 2.6), (6, y + 2.6), (18, y)], 1, "sabbia", s=0)
                for i in range(4):
                    x = -13.4 + i * 9
                    s.p([(x - 3.4, y + 1.6), (x + 3.4, y + 1.6), (x, y + 9)], ("rosso", "giallo", "turchese", "verde", "arancio", "viola", "bianco")[(r * 4 + i) % 7], b=1.2, t=0.4)
    elif g == 2:
        with ic.cosa(0, 16) as s:
            s.r(-1.6, -33, 3.4, 35, "legno", b=1.2)
            for i, (n, v, m) in enumerate((("REX", 1, "rosso"), ("NINA", -1, "blu"), ("JUAN", 1, "turchese"), ("LUNA", -1, "viola"), ("JEB", 1, "verde"))):
                y = -31 + i * 6
                s.p([(-10 * v, y), (9 * v, y), (13 * v, y + 2.6), (9 * v, y + 5.2), (-10 * v, y + 5.2)], m, b=1, t=0.2), scritta(s, 0, y + 2.6, n, AVORIO)
            s.nuvola([(-3, 1, 3), (3, 1, 3)], "bianco", b=1.4, t=0.6)
    else:
        with ic.cosa(0, 13) as s:                       # le facce nella roccia, coi cappelli diversi
            s.piena([(-20, 5), (-18, -12), (-10, -18), (0, -20), (10, -18), (18, -12), (20, 5)], "acciaio", b=4, t=0.2)
            for x, y, m in ((-11, -5, 0), (0, -8, 1), (11, -5, 2)):
                s.e(x, y, 5, 6.4, "platino", b=3.4, t=0.2)
                for v in (-1, 1):
                    s.d(x + v * 2 - 0.5, y - 1.4, MAT["ferro"][0], 1, 2)
                s.r(x - 1.6, y + 3, 3.4, 1, MAT["ferro"][1], s=0)
                s.r(x - 5.6, y - 6, 11.4, 1.8, "nuvola", b=0.8, t=0.6), s.r(x - 3.6, y - 9, 7.4, 3.6, "nuvola", b=1.4)
        with ic.cosa(0, -13) as s:
            s.t(0.4, 0, "37", MAT["oro"][5], 1)
        luccica(ic, 7, -11, 1)


def vetta_corriere(ic, g):
    """Lui: la lettera espressa, il timbro della raccomandata, il corriere nella notte, l'ufficio postale con la neve sul tetto."""
    scena(ic, g, y=(12, 13, 13, 12)[g], cime=g != 1, luna=(-11, -9, 3.4) if g == 2 else None)
    if g == 0:
        scia(ic, ((-12, -5, 6), (-14, 0, 7), (-12, 5, 6)))
        with ic.cosa(4, 0, rot=-12) as s:
            busta(s, 0, 0, 24, 16)
            for i in range(6):                          # il bordo della posta espressa
                s.p([(-12 + i * 4, -8), (-10 + i * 4, -8), (-11 + i * 4, -6), (-13 + i * 4, -6)], ROSSO if i % 2 else c(MARE, 6), s=0)
    elif g == 1:
        with ic.cosa(-2, 4, rot=-6) as s:
            busta(s, 0, 2, 27, 18, "blu"), s.a(-6, 4, 5, 0, 360, 1.4, ROSSO, s=0), s.t(-5.6, 4, "10", ROSSO)
        with ic.cosa(8, -4, rot=18) as s:
            s.e(0, -12, 4, mat="legno", b=2), s.r(-1.8, -10, 3.6, 9, "legno", b=1.2), s.r(-6, -2, 12, 4, "ferro", b=1.4), s.r(-6, 2, 12, 1.4, ROSSO, s=0)
    elif g == 2:
        with ic.cosa(0, 7, dentro=ic.dentro) as s:
            corriere(s, 0, 2, 1.12)
        with ic.cosa(12, 9, rot=10) as s:
            busta(s, 0, 0, 10, 7)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for x, y in ((-13, 0), (12, -6), (-9, -14), (6, -15), (15, 2), (-16, 8)):
                s.d(x, y, BIANCO, 2, 2)
    else:
        ic.alone(0, 2, 17, 2)
        with ic.cosa(0, 14) as s:
            s.r(-15, -16, 30, 17, "granata", b=2, t=0.6), s.p([(-18, -15), (0, -26), (18, -15)], "bianco", b=3, t=0.4), s.p([(-10, -16), (0, -22), (10, -16)], "carta", b=1.4), s.r(-12, -15, 24, 5, "blu", b=1), scritta(s, 0, -12.6, "POST", AVORIO), s.r(-3, -9, 6, 10, "legno", b=1.2, t=1)
            for x in (-12, 6):
                s.r(x, -8, 6, 5, AMBRA, s=0), s.r(x + 2.6, -8, 1, 5, MAT["granata"][0], s=0)
        with ic.cosa(13, 15) as s:
            s.r(-0.8, -5, 1.8, 7, "ferro", b=0.8), s.r(-4, -10, 8, 6, "oro", b=1.6, rad=2), s.r(3, -12, 1.4, 4, "rosso", b=0.6)
        luccica(ic, 0, -11, 1)


def vetta_pulite(ic, g):
    """La neve intatta: un fiocco, le paline in fila, il cristallo grande, il globo di neve."""
    scena(ic, g, y=(13, 8, 12, 12)[g], cime=g in (1, 3))
    if g == 0:
        with ic.cosa(0, -1) as s:
            fiocco(s, 0, 0, 13, "bianco", 2.4)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-1, 8), (4, 8), (12, 26), (-22, 26)], c(ASFALTO, 5), s=0)
        for x, y, h in ((-5, 10, 9), (8, 10, 9), (-9, 14, 15), (12, 14, 15), (-15, 20, 26)):
            with ic.cosa(x, y) as s:
                palina(s, 0, 0, h)
    elif g == 2:
        ic.alone(0, 0, 15, 2)
        with ic.cosa(0, 0) as s:
            s.p([giro(0, 0, 8, a) for a in range(30, 390, 60)], "vetro", b=3, t=1.6), fiocco(s, 0, 0, 16, "vetro", 2.6)
            for a in range(0, 360, 60):
                s.e(*giro(0, 0, 11, a), 1.4, mat="bianco", b=0.8, t=1)
            s.e(0, 0, 3, mat="bianco", b=1.4, t=1)
        luccica(ic, -4, -8, 2)
    else:
        with ic.cosa(0, 0) as s:                        # il globo
            s.piena([(-12, 16), (-10, 9), (10, 9), (12, 16)], "platino", b=2.4), s.r(-7, 11.4, 14, 3, "oro", b=1), s.e(0, -2, 14, mat="vetro", b=4, t=1.4), s.metti(s.M_e(0, -2, 12.4), "notte", 6, s=0), s.metti(s.M_e(0, -2, 12.4) & (s.V > 4), "bianco", 3, s=0, t=0.4)
            baita(s, 3, 6, 0.44), pino(s, -6, 7, 11)
            for x, y in ((-6, -9), (0, -11), (6, -7), (-9, -3), (9, -2), (1, -6), (-2, -3)):
                s.d(x, y, BIANCO)
            s.curva([(-10, -5), (-8, -10), (-3, -13)], 1, BIANCO, s=0)
        luccica(ic, 9, -10, 1)


def vetta_modelli(ic, g):
    """La cordata: due legate, sei al rifugio, la carovana, tutte sotto la neve."""
    scena(ic, g, y=(8, 7, 3, 6)[g], cime=g != 3)
    if g == 0:
        with ic.cosa(-8, 14) as s:
            muso(s, 0, 0, "arancio", 0.72)
        with ic.cosa(10, 5) as s:
            muso(s, 0, 0, "turchese", 0.58)
        with ic.cosa(ombra=False) as s:
            s.curva([(-3, 9), (3, 11), (6, 7), (8, 2)], 1.8, "rosso", b=0.8)
    elif g == 1:
        with ic.cosa(0, 5) as s:
            baita(s, 0, 0, 1.0)
        for i, m in enumerate(("giallo", "viola", "verde", "rosso", "blu", "arancio")):
            with ic.cosa(-12 + i % 3 * 12, 10 + i // 3 * 7) as s:
                muso(s, 0, 0, m, 0.42, occhi=False)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.via([(6, 3), (12, 7), (-8, 12), (4, 24)], 9, c(ASFALTO, 5), s=0)
        for m, x, y, k in (("viola", 7, 4, 0.3), ("verde", 11, 8, 0.38), ("turchese", 2, 10, 0.46), ("rosso", -7, 14, 0.56), ("giallo", 2, 20, 0.72)):
            with ic.cosa(x, y) as s:
                muso(s, 0, 0, m, k)
    else:
        for x, y, m, k in ((-10, 4, "rosso", 0.6), (10, 4, "blu", 0.6), (0, 13, "oro", 0.86)):
            with ic.cosa(x, y) as s:
                muso(s, 0, 0, m, k), s.nuvola([(-6 * k, -14.6 * k, 3 * k), (0, -16 * k, 4 * k), (6 * k, -14.6 * k, 3 * k)], "bianco", b=1.6, t=0.6)
        with ic.cosa(0, 17, ombra=False) as s:
            s.nuvola([(-16, 0, 4), (-9, 1, 4), (9, 1, 4), (16, 0, 4)], "bianco", b=2, t=0.4)
        with ic.cosa(0, -13) as s:
            s.t(0.4, 0, "36", AVORIO, 1)


# ==================================================================================================== LE IMPRESE

def neve_a_terra(ic, y=12):
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, y, 48, 24, c(CROMO, 10), s=0), s.r(-24, y, 48, 1, c(CROMO, 14), s=0)
        for x, v in ((-14, 4), (-3, 6), (9, 3), (3, 9), (-9, 9)):
            s.r(x, y + v, 4, 1, c(CROMO, 8), s=0)


def vetta_quota(ic):
    """L'insegna del valico."""
    neve_a_terra(ic, 13)
    with ic.cosa(0, 0) as s:
        for x in (-11, 11):
            s.r(x - 1.4, -4, 2.8, 20, "legno", b=1)
        s.r(-17, -12, 34, 19, "bosco", b=1.6, rad=1), s.r(-15.4, -10.4, 30.8, 1, AVORIO, s=0), s.r(-15.4, 4.4, 30.8, 1, AVORIO, s=0), scritta(s, 0, -6, "SUMMIT", AVORIO), s.t(0, 1, "9180", AVORIO, 1)
        s.nuvola([(-13, -13, 3), (-7, -14, 3.4), (0, -13.6, 3.4), (7, -14, 3), (13, -13, 3)], "bianco", b=1.8, t=0.6)


def vetta_alpinista(ic):
    """La piccozza e la corda."""
    with ic.cosa(0, 1) as s:
        s.a(1, 4, 9, 0, 360, 2.4, "rosso"), s.a(-1, 5, 9, 0, 360, 2.4, "arancio")
    with ic.cosa(0, 0, rot=36) as s:
        s.r(-1.6, -12, 3.4, 29, "legno", b=1.2, t=0.6), s.p([(-1.4, 17), (1.6, 17), (0, 21)], "ferro", b=0.8), s.piena([(-14, -9), (-7, -14), (0, -15), (8, -14), (11, -16), (11, -10), (0, -11), (-7, -11)], "argento", b=2, t=0.4), s.r(-2.6, -15, 5.4, 5, "acciaio", b=1.2)


def vetta_vega(ic):
    """Gli occhiali scuri con la luna riflessa su tutte e due le lenti."""
    with ic.cosa(0, 0) as s:
        s.l(-17, -4, -20, 2, 2, "nero", b=0.8), s.l(17, -4, 20, 2, 2, "nero", b=0.8), s.r(-3, -6, 6, 2.4, "nero", b=1, t=1)
        for v in (-1, 1):
            x = v * 9.4
            s.piena([(x - 8, -7), (x + 8, -7), (x + 7, 5), (x + 2 * v, 9), (x - 6, 6)], "nero", b=2, t=0.8), s.e(x - 1, -1, 3.6, mat="carta", b=1.4, t=1), s.metti(s.M_e(x + 0.8, -2, 2.8), c(VETRO, 1), s=0)
            s.p([(x - 6, 5), (x - 2, 1.6), (x + 1, 3), (x + 4, 1), (x + 6, 4), (x + 2 * v, 7.4)], c(CROMO, 9), s=0)


def vetta_luna(ic):
    """L'eclissi: la Terra a forma di ruota davanti alla luna."""
    ic.alone(0, 0, 19, 2)
    with ic.cosa(3, -2) as s:
        s.e(0, 0, 14, mat="carta", b=4, t=0.8), s.e(8, -6, 2.4, mat="sabbia", b=1, s=0), s.e(9, 3, 1.8, mat="sabbia", b=1, s=0)
    with ic.cosa(-4, 3) as s:
        pneumatico(s, 0, 0, 11.4, "viola", 0.3)


def vetta_john(ic):
    """Due musi col razzo sul cofano e una busta contesa fra i paraurti."""
    neve_a_terra(ic, 12)
    for x, m, a in ((-10, "acqua", 8), (10, "granata", -8)):
        with ic.cosa(x, 11, 0.56, rot=a) as s:
            muso_rocket(s, m)
    with ic.cosa(0, -8, rot=6) as s:
        busta(s, 0, 0, 15, 10)


def vetta_jeb(ic):
    """La damigiana sulla slitta."""
    neve_a_terra(ic, 13)
    with ic.cosa(0, 15) as s:
        s.via([(-15, 1), (11, 1), (17, -4), (15, -8)], 2, "rosso", b=1), s.r(-13, -5, 25, 2.4, "legno", b=1, t=0.8)
        for x in (-10, 0, 8):
            s.r(x, -4, 1.6, 5, "ferro", b=0.8)
    with ic.cosa(-1, 9) as s:
        s.a(6, -14, 3.8, 200, 90, 2, "cuoio"), s.piena([(-8.4, 1), (-9, -9), (-4.4, -14), (-2.6, -19), (2.6, -19), (4.4, -14), (9, -9), (8.4, 1)], "sabbia", b=4), s.metti(s.M_r(-10, -21, 20, 9) & s.m, "cuoio", 3, s=0), s.r(-2, -22, 4, 3.6, "legno", b=1, t=1.4), scritta(s, 0, -5, "XXX", NERO)


def vetta_postino(ic):
    """Il berretto del corriere sul volante della Rocket 88."""
    with ic.cosa(0, 5) as s:
        s.a(0, 0, 14, 0, 360, 3, "carta"), s.a(0, 0, 9.6, 20, 160, 1.6, "argento"), s.via([(-13, 0), (0, 2), (13, 0)], 2.6, "argento", b=1), s.e(0, 1, 5, mat="argento", b=2), s.p([(0, -3), (2, 1), (1.4, 4), (-1.4, 4), (-2, 1)], "rosso", b=1), s.r(-0.6, 4, 1.4, 1.6, AMBRA, s=0)
    with ic.cosa(-1, -8, rot=-10) as s:
        s.piena([(-13, -1), (-13, -8), (-5, -12), (6, -12), (13, -8), (12, -1)], "blu", b=3, t=0.6), s.r(-12.4, -3, 25, 3.4, "notte", b=1), s.piena([(-12, 0), (12, 0), (9, 4), (-9, 4)], "nero", b=1.4, t=1.4), busta(s, 0, -6, 8, 5.4, mat="oro")


def vetta_slitta(ic):
    """L'Imperial sui pattini, con le renne al traino."""
    neve_a_terra(ic, 12)
    with ic.cosa(-3, 8, 0.56) as s:
        imperial(s, "granata")
    with ic.cosa(-3, 13) as s:
        s.via([(-14, 0), (11, 0), (15, -4)], 1.8, "oro", b=1)
    with ic.cosa(14, 9) as s:
        s.e(0, -4, 4.4, 2.6, "cuoio", b=1.6), s.l(-2, -2, -2.6, 4, 1.4, "mogano"), s.l(2.4, -2, 3, 4, 1.4, "mogano"), s.l(2.6, -5, 5, -10, 2, "cuoio", b=1), s.e(6, -11, 2.6, 2, "cuoio", b=1.2), s.e(8.4, -11, 1, mat="rosso", t=1)
        s.via([(5, -13), (3, -18), (1, -17)], 1, "legno", s=0), s.via([(6, -13), (8, -18), (10, -17)], 1, "legno", s=0)


def vetta_sei(ic):
    """La gomma con la fetta tolta: il sei per cento."""
    with ic.cosa(0, 0) as s:
        pneumatico(s, 0, 0, 14.6)
        s.togli(s.M_p([(0, 0), (22, -14), (22, -4)]))
    with ic.cosa(6, -3.4) as s:
        a = s.M_p([(0, 0), (16, -10.4), (16, -2.6)]) & (np.hypot(s.U, s.V) < 15)
        s.metti(a, "rosso", 1.6, t=0.4)
    with ic.cosa(-1, 1) as s:
        s.e(0, 0, 6.4, mat="carta", b=1.4, t=0.8), s.t(0.4, 0.2, "6", NERO, 1), s.a(0, 0, 6.4, 0, 360, 1.2, "oro")


def vetta_filo(ic):
    """L'ultimo tassello, sotto la lente."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, 10), (-10, 6), (10, 6), (26, 10), (26, 28), (-26, 28)], "gomma", b=3, t=0.6)
        for x in (-16, -9, 10, 17):
            s.r(x - 2, 5 + abs(x) * 0.12, 4.4, 1.6, "gomma", b=0.8, t=1.6)
    with ic.cosa(-1, 7) as s:
        s.r(-3.4, -5, 7, 6, "gomma", b=1.4, t=2.4)
    with ic.cosa(-1, -2) as s:
        s.l(8, 8, 17, 17, 4.4, "legno", b=2, t=0.6), s.a(0, 0, 11.4, 0, 360, 2.8, "oro"), s.curva([(-7, -4), (-4, -7), (0, -8)], 1, BIANCO, s=0)


def vetta_penale(ic):
    """Il biglietto della funivia con la multa attaccata."""
    with ic.cosa(-2, 2, rot=-10) as s:
        s.r(-15, -8, 30, 17, "sabbia", b=1.4, t=0.4), s.r(-13, -6, 26, 13, "carta", b=0.8, t=0.6)
        for y in (-5, -1, 3):
            s.togli(s.M_e(-15, y + 1, 1.4) | s.M_e(15, y + 1, 1.4))
        s.piena([(-9, 5), (-3, -4), (3, 5)], c(MARE, 6), s=0), s.p([(-4.6, -1.6), (-3, -4), (-1.4, -1.6)], BIANCO, s=0), s.l(-12, -5, 12, -2, 1, NERO, s=0), s.r(4, -2.6, 5, 4, "rosso", b=1)
    with ic.cosa(9, -6, rot=12) as s:
        s.r(-5, -8, 10, 14, "bianco", b=1, t=0.6), s.r(-4, -7, 8, 2.4, ROSSO, s=0), s.t(0.4, 0, "+2", NERO), s.e(0, -8, 1.8, mat="rosso", b=1, t=1)


def vetta_ragioniere(ic):
    """L'abaco con le gomme al posto delle palline."""
    with ic.cosa(0, 0) as s:
        s.r(-17, -15, 34, 3.4, "legno", b=1.2), s.r(-17, 12, 34, 3.4, "legno", b=1.2)
        for x in (-17, 14):
            s.r(x, -15, 3.4, 30, "legno", b=1.2, t=0.4)
        for i, y in enumerate((-7, 0, 7)):
            s.r(-14, y - 0.6, 28, 1.4, "ottone", b=0.6)
            for j in range(4):
                x = -10.4 + j * 5 + (5.4 if j > i else 0)
                s.e(x, y, 2.4, 3, "gomma", b=1, t=1), s.e(x, y, 1, 1.4, "argento", b=0.6)


def vetta_ovest(ic):
    """La bussola con l'ago sull'ovest."""
    with ic.cosa(0, 1) as s:
        s.a(0, -16.6, 3, 0, 360, 1.6, "oro"), s.e(0, 0, 15.6, mat="oro", b=3), s.e(0, 0, 12.4, mat="carta", b=1.4, t=0.6)
        for a in range(0, 360, 30):
            s.l(*giro(0, 0, 9.6, a), *giro(0, 0, 11.6, a), 1, NERO, s=0)
        s.p([(-9.6, 0), (0, -2.6), (0, 2.6)], "rosso", b=1.4, t=0.6), s.p([(9.6, 0), (0, -2.6), (0, 2.6)], "ferro", b=1.4), s.e(0, 0, 1.8, mat="oro", b=1), s.t(0.4, -7, "N", NERO), s.t(-6, 5.6, "O", ROSSO)


def vetta_fotofinish(ic):
    """Due musi sulla riga di neve e un fiocco in mezzo."""
    neve_a_terra(ic, 11)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        scacchi(s, -21, 13, 42, 6, 3)
    for x, m in ((-10, "viola"), (10, "giallo")):
        with ic.cosa(x, 12) as s:
            muso(s, 0, 0, m, 0.68)
    with ic.cosa(0, -9) as s:
        fiocco(s, 0, 0, 8, "bianco", 1.8)


def vetta_rimonta(ic):
    """La palla di neve che cresce rotolando in su."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.p([(-26, 18), (26, -8), (26, 28), (-26, 28)], "bianco", b=2, t=-0.4)
        s.l(-20, 16, 4, 4, 3, c(CROMO, 9), s=0)
    with ic.cosa(6, -5) as s:
        s.e(0, 0, 11, mat="bianco", b=6, t=0.6), s.a(0, 0, 7, 200, 330, 1, c(CROMO, 9), s=0), s.a(0, 0, 4, 20, 150, 1, c(CROMO, 9), s=0)
    with ic.cosa(1, -8, 0.36, rot=-30) as s:
        muso(s, 0, 0, "rosso", 0.9)
    with ic.cosa(-11, 6, rot=-27) as s:
        s.p([(-6, -1.6), (2, -1.6), (2, -5), (8, 0), (2, 5), (2, 1.6), (-6, 1.6)], "verde", b=1.4, t=0.8)


def vetta_fabbrica(ic):
    """Il pupazzo di neve col cappello da fabbrica."""
    neve_a_terra(ic, 13)
    with ic.cosa(0, 15) as s:
        s.e(0, -7, 10, 9, "bianco", b=5), s.e(0, -20, 6.8, 6.4, "bianco", b=4)
        s.l(-9, -10, -16, -17, 1.4, "mogano"), s.l(9, -10, 16, -15, 1.4, "mogano")
        for y in (-10, -5):
            s.e(0, y, 1.2, mat="nero", b=0.8)
        for v in (-1, 1):
            s.d(v * 2.6 - 0.8, -22, NERO, 2, 2)
        s.p([(-0.6, -20), (-0.6, -17.6), (7, -18)], "arancio", b=0.9, t=0.6), s.piena([(-7, -24), (-6, -29), (0, -31), (6, -29), (7, -24)], "giallo", b=2.4), s.r(-9, -25, 18, 2, "giallo", b=0.8, t=0.6), s.r(-5.4, -15, 11, 2.6, "rosso", b=1), s.r(2, -14, 3, 7, "rosso", b=1)


def vetta_abitacolo(ic):
    """Il parabrezza appannato col cerchio pulito a mano."""
    with ic.cosa(0, 0) as s:
        s.piena([(-18, 11), (-14, -12), (14, -12), (18, 11)], "nero", b=2, t=0.6), s.p([(-15.4, 8.6), (-12, -9.8), (12, -9.8), (15.4, 8.6)], "platino", b=1.4, t=0.4)
        d = s.M_e(0, -0.6, 10.6, 7.6)
        s.metti(d, c(VETRO, 2), s=0), s.metti(d & (s.V > 1 - np.abs(np.sin(s.U * 0.5)) * 3), c(VETRO, 4), s=0), s.metti(d & (s.V > 2), c(CROMO, 10), s=0)
        s.metti(d & (s.V > 2) & (np.abs(s.U) < (s.V - 1) * 0.9), c(ASFALTO, 5), s=0), s.metti(d & (s.V > 3) & (np.abs(s.U) < 0.6), AMBRA, s=0), s.metti(s.M_e(5, -4, 1.9), CREMA, s=0)
        for x, y in ((-5, -4), (-1, -6), (-7, -1)):
            s.d(x, y, BIANCO)
        for x, y in ((-11, -6), (11, -6), (-13, 5), (13, 5)):    # i fiori di ghiaccio negli angoli
            fiocco(s, x, y, 2.6, "bianco", 1, False)


def vetta_vuoto(ic):
    """Il cartello che indica la valle, e l'auto col paracadute."""
    with ic.cosa(3, -8) as s:
        s.piena([(-13, 1), (-9, -8), (0, -11), (9, -8), (13, 1), (6.6, -1.6), (0, 0.6), (-6.6, -1.6)], "arancio", b=3, t=0.6), s.p([(-4, -10), (4, -10), (5, -1.4), (0, 0.4), (-5, -1.4)], "bianco", b=2, s=0)
        for x in (-12, -4, 4, 12):
            s.l(x, 0, x * 0.4, 12, 1, "sabbia", s=0)
    with ic.cosa(3, 13, rot=8) as s:
        muso(s, 0, 0, "blu", 0.62)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, -4), (-16, -3), (-14, 5), (-16, 14), (-13, 26), (-26, 26)], "acciaio", b=2), s.piena([(-26, -5), (-15, -4), (-15, -1), (-26, 0)], "bianco", b=1.4, t=0.6)


def vetta_fumo(ic):
    """La gomma sulle braci, come una castagna."""
    with ic.cosa(0, 10) as s:
        s.e(0, 2, 16, 5, "nero", b=2, t=1), s.e(0, 0.6, 13, 3, "rosso", b=1.4, t=1)
        for x in (-8, -3, 2, 7):
            s.e(x, 0.6, 2, 1.2, "arancio", b=0.8, t=2)
        s.l(14, 1, 21, -4, 2.4, "legno", b=1)
    with ic.cosa(0, 2) as s:
        pneumatico(s, 0, 0, 9, "ferro", 0.8)
    with ic.cosa(ombra=False, filo=False) as s:
        for x, a in ((-7, 0), (0, 2), (7, 0)):
            s.curva([(x, -9 - a), (x + 2.4, -12 - a), (x - 2.4, -15 - a), (x + 1, -18 - a)], 1.6, c(NEUTRO, 11), s=0)


def vetta_trottola(ic):
    """La trottola sul ghiaccio."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        lastra(s, 0, 14, 18, 5), s.a(0, 14, 9, 0, 360, 1, BIANCO, s=0)
    with ic.cosa(0, 0, rot=14) as s:
        s.r(-1.4, -17, 3, 9, "legno", b=1), s.piena([(-14, -7), (0, -10), (14, -7), (8, 3), (1.4, 13), (-1.4, 13), (-8, 3)], "rosso", b=4), s.piena([(-12, -4), (12, -4), (9, 1), (-9, 1)], "bianco", b=2, s=0, t=0.4), s.piena([(-7.4, 3.6), (7.4, 3.6), (4.6, 7.6), (-4.6, 7.6)], "blu", b=2, s=0, t=0.6), s.e(0, 13.4, 1.4, mat="argento", b=0.8)
    with ic.cosa(ombra=False, filo=False) as s:
        s.a(0, -2, 18, 150, 200, 1.4, BIANCO), s.a(0, -2, 18, -30, 20, 1.4, BIANCO)


DISEGNI = tuple(n for n in dict(globals()) if n.startswith("vetta_"))
