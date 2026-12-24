#!/usr/bin/env python3
"""Le icone degli obiettivi della terza ondata: sei rivali (Ralph, Eddie, Bill, Charlie, Lawrence, Johnny) e sei auto (Monterey '54, Fairlane 500 '57, Thunderbird '57, Polara 500 '62, Camaro SS '67, Cougar XR-7 '67).

Le cornici sono quelle di sempre, coccarda per i rivali e targa per le marche; gli attrezzi sono quelli di traguardi.py e di traguardi_ondata2.py. Ogni rivale ha la sua cosa, ogni auto la sua
sagoma e il suo muso o la sua coda. Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CIFRE, CIPRESSO, CORALLO, CREMA, LUCI, MARE, MAT, NERO, PAGLIA, ROSSO, TERRA, TURCHESE, VERDE, VERDE_VIVO, VETRO, alloro, bandiera,
                       c, chiave, corona, daytona, fiamma, freccia, giro, impala58, luccica, morbida, mustang, palma, scacchi, terra)
from traguardi_ondata2 import giu, gomma, muso_gt, scia, vette56

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {"monterey_kustom": "ovale", "tbird_volo": "alba"}
NOTTI = {(n, g): q for n, v in {"monterey_km": ("marche", "ovale", "marche", "alba"), "fairlane_viale": ("notte", "alba", "alba", "alba"), "fairlane_quarto": ("marche", "marche", "marche", "fuoco"),
                              "tbird_quarto": ("alba", "marche", "ovale", "notte"), "polara_quarto": ("alba", "marche", "marche", "notte"), "polara_risate": ("alba", "alba", "marche", "notte"),
                              "camaro_km": ("alba", "alba", "ovale", "marche"), "camaro_giri": ("ovale", "notte", "salotto", "fuoco"), "cougar_salotto": ("salotto", "salotto", "alba", "notte"), "cougar_quarto": ("salotto", "marche", "notte", "notte")}.items() for g, q in enumerate(v)}

LETTERE = {**CIFRE, "B": "##. #.# ##. #.# ##.".split(), "C": "### #.. #.. #.. ###".split(), "U": "#.# #.# #.# #.# ###".split()}
GRANDI = {"C": ".####. ##..## ##.... ##.... ##.... ##..## .####.", "D": "#####. ##..## ##..## ##..## ##..## ##..## #####.", "E": "###### ##.... ##.... #####. ##.... ##.... ######", "F": "###### ##.... ##.... #####. ##.... ##.... ##...."}


def scritta(s, x, y, testo, col=AVORIO):
    """Come s.t, con le lettere che là mancano: x, y è il centro."""
    g = [LETTERE[v] for v in testo]
    u = x - (sum(len(q[0]) + 1 for q in g) - 1) / 2
    for q in g:
        s.mappa(round(u), y - 2.5, q, {"#": col})
        u += len(q[0]) + 1


# ==================================================================================================== I RIVALI

def spatola(s, legno="legno"):
    """La spatola del carrozziere: lama larga in alto, manico di legno."""
    s.p([(-7.4, -14), (7.4, -14), (4, -3), (-4, -3)], "argento", b=1.4, t=0.4), s.r(-7.4, -14, 14.8, 1, BIANCO, s=0), s.r(-2, -3.4, 4, 3, "ottone", b=1)
    s.piena([(-2.4, 0), (2.4, 0), (3.4, 5), (2.8, 11), (0, 13), (-2.8, 11), (-3.4, 5)], legno, b=2.4, t=0.6), s.d(-0.5, 9.4, NERO)


def cannello(s, fuoco=1.0):
    """Il cannello a gas, la bocca a sinistra: corpo d'ottone, rubinetto rosso, il tubo che va via."""
    s.curva([(14, 1), (19, 2), (20, 8)], 2.6, "granata", t=1), s.r(1, -2.6, 14, 5.4, "ottone", b=2, rad=1.4), s.r(-6, -1.4, 8, 3, "ottone", b=1, t=0.6), s.r(6, 2.4, 2, 2.4, "ottone", b=0.6), s.r(4, 4.4, 6, 2.4, "rosso", b=1)
    s.r(-8, -2.2, 3, 4.6, "acciaio", b=1)
    if fuoco:
        q = fuoco
        s.piena([(-8, -2.6), (-13 * q, -4), (-22 * q, 0), (-13 * q, 4), (-8, 2.6)], c(LUCI, 3)), s.piena([(-8, -2), (-12 * q, -2.6), (-18 * q, 0), (-12 * q, 2.6), (-8, 2)], AMBRA, s=0), s.piena([(-8, -1.4), (-13 * q, 0), (-8, 1.4)], ACQUA, s=0)


def ralph(ic, g):
    """La carrozzeria: il foglio di cartavetro, la passata di stucco, il piombo che cola, e una lamiera in cui ci si specchia."""
    if g == 0:
        with ic.cosa(0, 11) as s:             # la lamiera da grattare
            s.piena([(-18, 6), (-17, -1), (-9, -5), (3, -6), (13, -4), (18, 1), (18, 6)], "petrolio", b=4, t=0.6), s.piena([(-9, -2), (-2, -5), (7, -4.4), (9, -1), (1, 1.4), (-7, 1)], "argento", b=1.4, s=0)
        with ic.cosa(1, -6, rot=9) as s:      # il foglio, con l'angolo arricciato
            s.r(-12, -10, 24, 21, "granata", b=1.4, t=1.4)
            q = s.M_r(-12, -10, 24, 21)
            n = (np.floor(s.U + 40) * 7 + np.floor(s.V + 40) * 13).astype(int)
            s.metti(q & (n % 11 == 0), CORALLO, s=0), s.metti(q & (n % 17 == 3), MAT["granata"][0], s=0)
            s.togli(s.M_p([(12.4, -10.4), (12.4, 1), (1, -10.4)])), s.piena([(1.4, -10), (4, -3), (12, 1), (7, 3), (0, 0), (-1, -6)], "carta", b=2.4, t=0.4), scritta(s, -6, 4, "80", CREMA)
        with ic.cosa(-3, 6, rot=-10) as s:    # il tampone
            s.r(-10, -3.4, 19, 7, "legno", b=2, rad=1.4, t=1), s.r(-10, 2.6, 19, 2.6, "granata", b=1, t=1.4), s.r(-7, -1.4, 11, 1, MAT["legno"][6], s=0)
        for x, y in ((9, 8), (12, 6), (14, 9), (10, 11), (-16, 4), (-18, 8), (15, 6), (12, 12)):
            ic.pixel(x, y, MAT["sabbia"][5])
    elif g == 1:
        with ic.cosa(-1, 7) as s:             # il parafango da rasare
            s.piena([(-18, 9), (-17.4, 0), (-11, -8), (-1, -11), (9, -9.4), (16, -3), (18, 9)], "petrolio", b=5, t=0.4), s.togli(s.M_e(1, 12, 8.4) & (s.V > 3))
            s.a(1, 12, 9.4, 200, 340, 1.4, "argento", s=0)
            s.piena([(-13, -1), (-6, -6.4), (4, -7.4), (12, -4), (8, 0), (1, -1), (-6, 2), (-12, 3)], "rosata", b=2, t=0.6)
            for i in range(3):
                s.curva([(-11, 0.6 + i * 0.6), (-5, -3.6 + i * 1.6), (4, -5.4 + i * 1.6)], 1, MAT["rosata"][2], s=0)
        with ic.cosa(9, -9, rot=-138) as s:
            spatola(s)
    elif g == 2:
        with ic.cosa(0, 12) as s:             # la giuntura che si riempie
            s.r(-17, -2, 34, 7, "granata", b=2, rad=2, t=0.6), s.piena([(-13, -1.6), (-7, -4.4), (0, -3.6), (6, -4), (10, -1.6), (3, 1.4), (-6, 1.4)], "argento", b=2, t=1)
        with ic.cosa(ombra=False) as s:
            for x, y, k in ((-5.4, 2, 1.1), (-3, 6, 0.8)):
                s.piena([(x, y - 4 * k), (x + 2.2 * k, y + 0.4), (x, y + 2.4 * k), (x - 2.2 * k, y + 0.4)], "argento", b=1.4, t=1.4)
        with ic.cosa(-11, -9, rot=38) as s:   # la bacchetta di piombo, che si ammorbidisce in punta
            s.r(-12, -2.4, 17, 5, "acciaio", b=1.6, t=0.6), s.piena([(4, -2.4), (9, -1.6), (12, 1.4), (9, 3.4), (4, 2.6)], "argento", b=2, t=1.4)
        with ic.cosa(8, -6, rot=-14) as s:
            cannello(s, 0.94)
    else:
        with ic.cosa(-9, 9, rot=-46) as s:
            cannello(s, 0)
        with ic.cosa(8, 7, 0.9, rot=140) as s:
            spatola(s, "mogano")
        with ic.cosa(0, -5) as s:             # il piombo lucidato: dentro ci sono il cielo, il sole e una palma
            s.r(-14.4, -13, 28.8, 25, "argento", b=2.4, rad=5, t=0.6)
            q = s.M_r(-12, -10.6, 24, 20.4, 3.4)
            for v, k in ((-20, c(CIELO, 4)), (-6, c(CIELO, 7)), (-2, c(CIELO, 10)), (2, c(MARE, 6)), (5, c(MARE, 4))):
                s.metti(q & (s.V > v), k, s=0)
            s.metti(q & s.M_e(-3, 2, 4.6) & (s.V < 2), AMBRA, s=0), s.r(-6, 3, 6, 1, CREMA, s=0), s.r(-5, 6, 4, 1, AMBRA, s=0)
            s.curva([(6, 9), (6.4, 2), (8, -4)], 1.4, "legno", s=0)
            for a in (195, 235, 285, 325, 355):
                s.l(8, -4, *giro(8, -3.4, 5.4, a), 1.4, "bosco", s=0)
            s.metti(q & (np.abs(s.U + s.V + 11) < 1.6), BIANCO, s=0), s.metti(q & (np.abs(s.U + s.V + 7) < 0.8), BIANCO, s=0)
        luccica(ic, -14, -14, 3), luccica(ic, 13, 6, 2)


def palo(s, h=26, w=8, gira=0):
    """Il palo del barbiere: il globo di vetro, i cappelli cromati, le strisce che salgono."""
    s.r(-w / 2, -h / 2, w, h, "bianco", b=w * 0.45, t=0.4)
    q, k = s.M_r(-w / 2, -h / 2, w, h), (s.U * 0.9 + s.V + 60 + gira) % 12
    s.metti(q & (k < 4), "rosso", 1, s=0), s.metti(q & (k >= 6) & (k < 10), "blu", 1, s=0, t=0.6), s.metti(q & (s.U > w / 2 - 1), MAT["nuvola"][1], s=0)
    for v in (-1, 1):
        s.r(-w / 2 - 1.4, v * h / 2 - 2, w + 2.8, 4, "argento", b=1.6)
    s.e(0, -h / 2 - 4.4, 3.8, mat="carta", b=3, t=0.8), s.e(0, h / 2 + 2.6, 2, 1.6, "argento", b=1.2)


def rasoio(s, manico="nero", apre=-150):
    """Il rasoio a mano libera: la lama a destra, il manico aperto."""
    x, y = giro(0, 0, 18, apre)
    s.l(0, 0, x, y, 4.4, manico, b=1.8, t=1), s.e(x * 0.92, y * 0.92, 0.9, mat="ottone")
    s.piena([(-2, -1.6), (4, -2), (6, -3), (18, -3), (19.4, -1), (18.6, 4), (16, 5), (6, 5), (4, 1.6), (-2, 1.4)], "argento", b=1.6, t=0.6), s.r(6, 3.6, 12, 1, BIANCO, s=0), s.l(6, -1, 17, -1, 1, MAT["argento"][2], s=0), s.e(0, 0, 1.4, mat="ottone", b=1)


def eddie(ic, g):
    """Il palo e il rasoio: forbici e pettine, la schiuma presa contropelo, la sfumatura con la macchinetta, la testa lucida."""
    if g == 0:
        with ic.cosa(-11, -2) as s:
            palo(s, 25, 9)
        with ic.cosa(13, -4) as s:            # il pettine
            s.r(-1, -14, 3.4, 27, "turchese", b=1, t=0.6)
            for i in range(9):
                s.r(-4, -14 + i * 3.1, 4, 1.4, "turchese", b=0, s=0)
        with ic.cosa(1, 1, 1.1, rot=6) as s:  # le forbici
            s.p([(-1.6, 1), (-5, -16), (-3.4, -16), (1.8, 0)], "argento", b=1, t=0.6), s.p([(1.6, 1), (5, -16), (3.4, -16), (-1.8, 0)], "argento", b=1), s.e(0, 0, 1.4, mat="ottone", b=1)
            for v in (-1, 1):
                s.l(v * 0.6, 1, v * 3.4, 6, 2.2, "argento"), s.e(v * 4.6, 9.6, 4, mat="rosso", b=1.6), s.togli(s.M_e(v * 4.6, 9.6, 1.9))
    elif g == 1:
        with ic.cosa(-13, -4, 0.9) as s:
            palo(s, 22, 7.4, 5)
        with ic.cosa(2, 1) as s:              # la guancia insaponata: la striscia pulita va all'insù
            s.e(0, 0, 14, 15, "pelle", b=7, t=0.4)
            for x, y in ((-3, 8), (0, 5), (3, 9), (-1, 11), (2, 2), (-3, 3)):
                s.d(x, y, MAT["pelle"][2], 1, 2)
            s.nuvola([(-9, -7, 4.4), (-10.4, 0, 4.4), (-9.4, 7, 4.4), (-6.4, 12, 3), (10, -4, 4), (10.4, 3, 4.4), (8.6, 10, 4), (0, -12, 4.4), (-5, -11, 4), (6, -10, 4.4)], "bianco", b=3, t=0.8), s.nuvola([(-3.4, -7, 3.4), (1, -8, 4), (5, -6.6, 3)], "bianco", b=3, t=1)
        with ic.cosa(ombra=False) as s:
            s.via([(2, 13), (2, 5)], 2, "verde", b=1), s.p([(-2.4, 5.4), (2, 0), (6.4, 5.4)], "verde", b=1)
        with ic.cosa(7, -4, rot=180) as s:
            rasoio(s, "nero", 155)
    elif g == 2:
        with ic.cosa(-2, -1) as s:            # la nuca, di spalle
            s.piena([(-16, 16), (-10, 10.4), (0, 12), (10, 10.4), (16, 16)], "turchese", b=2), s.r(-5.4, 4, 10.8, 9.4, "pelle", b=3, t=0.4), s.e(-10.4, 0, 2.6, 4, "pelle", b=1.6, t=0.4), s.e(10.4, 0, 2.6, 4, "pelle", b=1.6)
            F = morbida([(-9.6, -4), (-8, -13), (0, -16), (8, -13), (9.6, -4), (8.6, 4), (4, 8), (-4, 8), (-8.6, 4)], True)
            s.p(F, "pelle", b=6, t=0.6)
            q, x, y = s.M_p(F), np.floor(s.U).astype(int), np.floor(s.V).astype(int)
            for v0, v1, n in ((-6, -3, 1), (-3, 0, 2), (0, 3, 4)):       # la sfumatura: sempre meno capelli
                s.metti(q & (s.V >= v0) & (s.V < v1) & ((x + y * (1 if n < 4 else 3)) % n == 0 if n > 1 else q), MAT["nero"][4] if n == 1 else MAT["cuoio"][1], s=0)
            s.metti(q & (s.V < -5), "nero", 5, s=0, t=1)
            for i in range(4):
                s.curva([(-5 + i * 3, -14.4), (-6.4 + i * 3.8, -10), (-6.4 + i * 4, -6)], 1, MAT["nero"][5 if i < 2 else 2], s=0)
        with ic.cosa(10, 5, rot=-32) as s:    # la macchinetta
            s.r(-4.4, -2, 8.8, 15, "nero", b=2.4, rad=1.4, t=1.2), s.r(-5, -5, 10, 3.6, "argento", b=1), s.r(-1, 2, 2, 4, "rosso", b=0.8)
            for i in range(5):
                s.r(-4.6 + i * 2.1, -7, 1.2, 2.4, "argento", b=0, s=0, t=1)
    else:
        for v in (-1, 1):
            with ic.cosa(v * 14.4, -2, 0.92) as s:
                palo(s, 26, 7, 6 if v > 0 else 0)
        with ic.cosa(0, 0) as s:              # la testa, lucida come una palla da biliardo
            s.piena([(-15, 16), (-10, 9), (0, 11), (10, 9), (15, 16)], "turchese", b=2), s.r(-4, 6, 8, 5, "pelle", b=2, t=-0.8), s.e(-9, 1, 2, 3, "pelle", b=1.4), s.e(9, 1, 2, 3, "pelle", b=1.4, t=-0.6)
            s.piena([(-9, -4), (-6.6, -13), (0, -15.4), (6.6, -13), (9, -4), (8, 4), (4, 9.4), (-4, 9.4), (-8, 4)], "pelle", b=7, t=0.2)
            s.e(-3.6, -10, 2.4, 1.6, BIANCO, s=0), s.d(-6, -7, BIANCO, 1, 2)
            for v in (-1, 1):
                s.l(v * 2, -2.4, v * 5.4, -2.8, 1.2, "mogano", s=0), s.d(v * 3.6 - 1, 0, BIANCO, 3, 1), s.d(v * 3.6 - 0.5, 0, NERO)
            s.l(0.5, 0, 1, 3, 1, MAT["pelle"][2], s=0), s.curva([(-3.4, 5), (0, 6.6), (3.6, 4.6)], 1, MAT["pelle"][0], s=0)
        with ic.cosa(0, 12.4, 0.86, rot=6) as s:
            rasoio(s, "osso", 178)
        luccica(ic, 4, -16, 3)


def vasca(ic, y, onda=0):
    """L'acqua della piscina."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        T = MAT["turchese"]
        s.r(-24, y, 48, 30, T[3], s=0), s.r(-24, y, 48, 1, BIANCO, s=0)
        x, v = np.floor(s.U + 40 + onda).astype(int), np.floor(s.V).astype(int)
        s.metti((s.V > y + 1) & ((x + v * 5) % 13 < 5) & (v % 3 == 0), ACQUA, s=0), s.metti((s.V > y + 3) & ((x * 3 + v * 7) % 17 < 6) & (v % 3 == 1), T[2], s=0)


def bill(ic, g):
    """La piscina: un piede nell'acqua, la spanciata, il trampolino, le corsie dell'olimpica."""
    if g == 0:
        vasca(ic, 0)
        with ic.cosa(ombra=False, filo=False) as s:       # i cerchi attorno alle dita
            for q in (6, 11):
                s.metti(s.M_e(-6, 9, q, q * 0.34) & ~s.M_e(-6, 9, q - 1.2, q * 0.34 - 0.9), BIANCO if q == 6 else ACQUA, s=0)
        with ic.cosa(1, 0) as s:              # la gamba col risvolto dei calzoni
            s.p([(3, -5), (12, -19), (19, -13), (10, -1)], "pelle", b=3)
            s.piena([(3, -6), (10, -2), (9, 3), (5, 5), (-2, 7), (-9, 10), (-13, 10), (-13.4, 7), (-8, 3), (-2, -1)], "pelle", b=3, t=0.2)
            s.e(8, -3.4, 1.4, mat=MAT["pelle"][5], s=0)
            for i in range(4):
                s.l(-11.4 + i * 2, 6 - i * 0.9, -10.4 + i * 2, 8.4 - i * 0.6, 1, MAT["pelle"][1], s=0)
            s.d(-13, 7, BIANCO, 2, 1), s.p([(6, -12), (13, -23), (24, -16), (16, -5)], "jeans", b=2.4), s.p([(4, -11), (6.6, -13.4), (17, -5.4), (14.6, -2.6)], "jeans", b=1.2, t=1.6)
    elif g == 1:
        vasca(ic, 7, 4)
        with ic.cosa(ombra=False) as s:       # la corona di schizzi
            s.p([(-17, 10), (-19, -3), (-14, 3), (-13, -8), (-8, 1), (-5, -3), (0, 3), (5, -3), (8, 1), (13, -8), (14, 3), (19, -3), (17, 10)], "acqua", b=2, t=1.4), s.p([(-13, 10), (-14, 3), (-10, 6), (-9, 0), (-4, 6), (4, 6), (9, 0), (10, 6), (14, 3), (13, 10)], BIANCO, s=0)
        with ic.cosa(0, -2) as s:             # a pancia in giù, braccia larghe
            s.l(-9, 0, -16, -7, 3.2, "pelle"), s.l(-6, 3, -15, 4, 3.2, "pelle"), s.l(9, 1, 17, -5, 3.4, "pelle"), s.l(9, 3, 18, 1, 3.4, "pelle", t=-0.4), s.piena([(-9, -1), (-3, -3), (5, -2), (11, 0), (11, 5), (4, 7.4), (-5, 7), (-9, 4)], "pelle", b=3), s.piena([(4, -2.4), (11, -0.4), (12, 4), (6, 7.4), (3, 6)], "rosso", b=2), s.d(8, 1, BIANCO, 2, 1)
            s.e(-9.6, -1.4, 4.6, mat="pelle", b=3), s.metti(s.M_e(-9.6, -1.4, 5) & (s.V < -3.4), "mogano", 1.4), s.d(-12, -1.6, NERO, 1, 2), s.d(-9, -1.6, NERO, 1, 2), s.e(-10.4, 1.8, 1.4, 1.4, NERO, s=0)
        for x, y in ((-10, -13), (-3, -10), (4, -12), (11, -13), (0, -16), (-15, -11), (16, -10)):
            ic.pixel(x, y, BIANCO), ic.pixel(x, y + 1, ACQUA)
    elif g == 2:
        vasca(ic, 10, 2)
        with ic.cosa(12, 0) as s:             # la torre, la scaletta, la tavola che si flette
            s.r(-3.4, -4, 2, 20, "argento", b=1), s.r(3.6, -10, 2, 26, "argento", b=1)
            for i in range(5):
                s.r(-1.6, 0 + i * 3.4, 5.6, 1.2, "argento", b=0.6, s=0)
            s.via([(-3, -4), (-3, -9), (5, -10)], 1.4, "argento")
        with ic.cosa() as s:
            s.curva([(18, -2), (10, -1.6), (2, 2), (-7, 8.4)], 3, "turchese", b=1.4), s.e(10, 0.6, 1.6, mat="argento", b=1)
        with ic.cosa(-5, -5) as s:            # lo slancio: braccia in alto, appena staccato dalla tavola
            for v in (-1, 1):
                s.l(v * 1.8, -4.4, v * 7, -10, 2.4, "pelle", b=1, t=0.6), s.l(v * 1.2, 3, v * 1.7, 9.6, 2.6, "pelle", b=1, t=0.4 if v < 0 else -0.4)
            s.p([(-3.4, -6), (3.4, -6), (2.4, 1), (-2.4, 1)], "pelle", b=2, t=0.4), s.r(-2.8, -0.6, 5.8, 4.2, "rosso", b=1.4), s.e(0, -8.6, 2.9, mat="pelle", b=2, t=0.4), s.metti(s.M_e(0, -8.6, 3.2) & (s.V < -9.4), "mogano", 1), s.d(-1.4, -8.6, NERO), s.d(0.8, -8.6, NERO)
    else:
        with ic.cosa(0, -1) as s:             # la vasca lunga, vista dai blocchi di partenza
            T, A = [(-10, -14), (10, -14), (18, 14), (-18, 14)], MAT["turchese"]
            s.p([(-11.6, -15.6), (11.6, -15.6), (20.6, 15.6), (-20.6, 15.6)], "carta", b=1, t=0.6), s.p(T, A[3], s=1)
            q, k, u = s.M_p(T), (s.V + 14) / 28, s.U / (10 + 8 * (s.V + 14) / 28)
            s.metti(q & (np.floor(s.V).astype(int) % 6 == 0) & (np.floor(s.U + 40).astype(int) % 9 < 3), A[4], s=0)
            for i, w in enumerate((-0.6, -0.2, 0.2, 0.6)):
                m = q & (np.abs(u - w) * (10 + 8 * k) < 0.6)
                s.metti(m, ROSSO if i in (0, 3) else BIANCO, s=0)
            for w, v, m in ((-0.8, 2, "rosso"), (-0.4, 5, "nero"), (0, -5, "giallo"), (0.4, 1, "viola"), (0.8, 6, "rosso")):
                x = w * (10 + 8 * (v + 14) / 28)          # i nuotatori, e quello di mezzo è avanti
                s.d(x - 1.6, v + 1, MAT["pelle"][4], 4, 1), s.d(x - 0.6, v, MAT[m][3], 2, 2), s.d(x - 0.6, v + 2, MAT["pelle"][3], 2, 2), s.d(x - 0.6, v + 4, BIANCO, 2, 2)
            for w in (-0.8, -0.4, 0, 0.4, 0.8):
                s.r(w * 18.4 - 2, 12.6, 4.4, 4, "argento", b=1, t=0.6)
        with ic.cosa(ombra=False) as s:       # le bandierine del dorso
            s.curva([(-17, -13), (-8, -10), (0, -9.4), (8, -10), (17, -13)], 1, "argento")
            for i, x in enumerate(range(-14, 15, 4)):
                y = -9 - (abs(x) / 17) ** 2 * 3.4
                s.p([(x - 1.4, y), (x + 1.4, y), (x, y + 3.4)], ("rosso", "giallo", "bianco")[i % 3], b=0.6)


def autobus(s, mat="arancio", accesi=True, meta=None):
    """Il muso dell'autobus di città: due parabrezza, il cartello della destinazione, quattro fari; ruote in y = 0."""
    s.r(-12, -4, 5, 4.6, "gomma", b=1.4), s.r(7, -4, 5, 4.6, "gomma", b=1.4)
    s.r(-13.4, -29, 26.8, 27, mat, b=3, rad=3.4), s.metti(s.M_r(-13.4, -29, 26.8, 27, 3.4) & (s.V < -11.4) & (s.V > -24), "bianco", 2, s=0)
    s.r(-9.4, -28, 18.8, 5.4, NERO, s=1)
    for v in (-1, 1):
        s.r(v * 5.9 - 5, -21.6, 10, 9.4, "vetro", b=1.4, rad=1, t=0.4), s.l(v * 5.9 - 3, -14, v * 5.9 + 0.4, -20, 1, MAT["vetro"][5], s=0), s.l(v * 5.9 + 1.6, -12.4, v * 5.9 - 1.6, -16.6, 1, NERO, s=0)
        for x, q in ((10.4, 2.2), (6, 2)):
            s.e(v * x, -7.4, q, mat="argento", b=1), s.e(v * x, -7.4, q - 0.9, mat=CREMA if accesi else c(ASFALTO, 6), s=0)
        s.d(v * 11.4 - 0.5, -27.6, AMBRA if accesi else c(TERRA, 6)), s.r(v * 15.4 - 1.2, -21, 2.4, 5.4, "nero", b=1, t=1.4)
    s.r(-3, -9, 6, 3, "argento", b=1), s.r(-14, -5, 28, 2.6, "argento", b=1.2)
    if meta == "va":                          # la freccia sola, senza ritorno
        s.r(-6, -26, 9, 1, AMBRA, s=0), s.mappa(1, -28, "#../##./###/##./#..", {"#": AMBRA})
    elif meta:
        scritta(s, 0, -25.5, meta, AMBRA if accesi else c(TERRA, 7))


def charlie(ic, g):
    """Il biglietto bucato, l'autobus che va soltanto, la tessera del mese, la rimessa a fine corsa."""
    if g == 0:
        with ic.cosa(-3, -5, rot=-14) as s:   # il biglietto col talloncino
            s.r(-14, -9, 27, 18, "giallo", b=1, t=0.8), s.r(-12, -7, 23, 14, "carta", b=0, t=1), s.r(5, -9, 1, 18, MAT["giallo"][1], s=0)
            for i in range(5):
                s.togli(s.M_e(5.5, -8 + i * 4, 0.8))
            s.r(-10, -5.4, 13, 7, "arancio", b=1, rad=1), s.r(-8.4, -4, 4, 3, c(VETRO, 12), s=0), s.r(-3.4, -4, 4, 3, c(VETRO, 12), s=0), s.d(-8, 2, NERO, 2, 2), s.d(-1, 2, NERO, 2, 2), s.r(-10, 5, 12, 1, MAT["carta"][1], s=0)
            s.t(9, 0, "A", c(LUCI, 3)), s.togli(s.M_e(9.4, 5.4, 1.4))
        with ic.cosa(10, 8, rot=36) as s:     # la pinza che fora
            s.p([(-9, -4.4), (0, -4), (3, -1), (-1, 0), (-9, -1.6)], "argento", b=1.4), s.p([(-9, 4.4), (0, 4), (3, 1), (-1, 0), (-9, 1.6)], "argento", b=1.4)
            s.curva([(1, -1), (7, -4.6), (14, -4)], 2.8, "rosso", b=1.2), s.curva([(1, 1), (7, 4.6), (14, 4)], 2.8, "rosso", b=1.2), s.e(0.6, 0, 1.8, mat="ottone", b=1)
    elif g == 1:
        with ic.cosa(-15, 0) as s:            # la palina della fermata
            s.r(-1, -10, 2, 28, "argento", b=1), s.e(0, -11, 5, mat="blu", b=1.4, t=0.6)
            s.mappa(-1.5, -13.5, "###/.#./.#./.#./.#.", {"#": BIANCO})
        with ic.cosa(5, 14, 0.94) as s:
            autobus(s, "arancio", meta="va")
    elif g == 2:
        with ic.cosa(-1, -3, rot=-5) as s:    # la tessera: la foto, il mese, i timbri dei giorni
            s.r(-17, -13, 34, 25, "turchese", b=1.4, rad=2, t=0.4), s.r(-15, -6.4, 30, 16.4, "carta", b=0, t=1, s=0), s.r(-14, -5, 10, 13, c(CIELO, 6), s=1), s.e(-9, -0.4, 2.8, 3.4, "pelle", b=2, s=0), s.metti(s.M_e(-9, -0.8, 3.2, 3.8) & (s.V < -1.8), "nero", 1, s=0), s.metti(s.M_e(-9, 8, 5, 4) & (s.V < 8), "arancio", 1, s=0)
            scritta(s, 0, -9.4, "BUS", BIANCO), s.d(-13, -11, AMBRA, 3, 3), s.d(10, -11, AMBRA, 3, 3)
            for i in range(4):
                for j in range(4):
                    x, y = -2 + i * 4.2, -4.6 + j * 3.6
                    s.r(x, y, 3.2, 2.6, "sabbia" if i + j * 4 < 13 else "bianco", b=0, s=0), s.metti(s.M_l(x + 0.4, y + 0.4, x + 2.6, y + 2, 1), ROSSO, s=0) if i + j * 4 < 13 else None
        with ic.cosa(11, 9) as s:             # il timbro
            s.e(0, -6, 3, 2.6, "mogano", b=2), s.r(-1.4, -5, 2.8, 6, "mogano", b=1), s.r(-5, 0.4, 10, 4, "mogano", b=1.4, t=0.6), s.r(-5.4, 4, 10.8, 1.8, "rosso", b=0.6)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, y in ((-12, -13), (-6, -17), (3, -15), (14, -8), (-15, -5)):
                s.d(x, y, AVORIO)
        with ic.cosa(0, 11, 0.9) as s:
            autobus(s, "arancio", accesi=False, meta="FINE")
        with ic.cosa(0, 12) as s:             # i respingenti in fondo al binario: qui si scende
            s.r(-15, -1, 2.6, 7, "ferro", b=1, t=1), s.r(12.4, -1, 2.6, 7, "ferro", b=1, t=1), s.r(-18, -4.4, 36, 5.4, "bianco", b=1.2, t=0.4)
            s.metti(s.M_r(-18, -4.4, 36, 5.4) & (np.floor((s.U + s.V + 60) / 4).astype(int) % 2 == 0), "rosso", 1.2, s=0)
            for v in (-1, 1):
                s.e(v * 14, -7, 2.6, mat="rosso", b=1.6, t=1), s.d(v * 14 - 1, -8, BIANCO)


def cofano(s, mat="giallo", acceso=True, lucido=True):
    """Il cofano di Lawrence visto da davanti e dall'alto, grande: il parabrezza in cima, la fascia nera sul muso, la calandra coi fari tondi."""
    s.p([(-11, -17), (11, -17), (13.4, -11), (-13.4, -11)], "vetro", b=1.4, t=0.8), s.l(-9, -12, -3, -13.4, 1, NERO, s=0), s.l(1, -12, 7, -13.4, 1, NERO, s=0)
    s.piena([(-13.4, -11), (0, -12), (13.4, -11), (16.4, -3), (18, 5), (0, 6.4), (-18, 5), (-16.4, -3)], mat, b=4, t=0.4)
    for v in (-1, 1):
        s.via([(v * 9.6, -11), (v * 12, -3), (v * 12.6, 3)], 1, MAT[mat][1], s=0)
    q = s.M_p(morbida([(-13.4, -11), (0, -12), (13.4, -11), (16.4, -3), (18, 5), (0, 6.4), (-18, 5), (-16.4, -3)], True))
    s.metti(q & (s.V > 0.6) & (s.V < 4.4), "nero", 2, s=0, t=0.6)
    if lucido:
        s.metti(q & (np.abs(s.U + s.V * 1.2 + 10) < 1.4) & (s.V < 0), MAT[mat][6], s=0)
    s.r(-18, 5, 36, 6, NERO, s=1), s.r(-18, 5, 36, 1, "argento", b=0, s=0), s.r(-10, 7.6, 20, 1, c(ASFALTO, 5), s=0), s.r(-10, 9.4, 20, 1, c(ASFALTO, 5), s=0)
    for v in (-1, 1):
        s.e(v * 13.4, 8, 2.8, mat="argento", b=1), s.e(v * 13.4, 8, 1.8, mat=CREMA if acceso else c(ASFALTO, 7), s=0)
    s.r(-19, 10.8, 38, 2.6, "argento", b=1.2)


def bollo(s, x, y, q=4, mat="giallo"):
    """Un'ammaccatura: la luce sta dalla parte sbagliata."""
    s.e(x, y, q + 1, q * 0.7 + 1, MAT[mat][5], s=0), s.e(x, y, q, q * 0.7, MAT[mat][0], s=0), s.e(x + q * 0.16, y + q * 0.16, q * 0.84, q * 0.54, MAT[mat][1], s=0), s.e(x + q * 0.34, y + q * 0.3, q * 0.6, q * 0.34, MAT[mat][3], s=0), s.curva([(x - q * 0.4, y + q * 0.66), (x + q * 0.4, y + q * 0.6), (x + q * 0.94, y + 0.4)], 1, BIANCO, s=0)


def graffio(s, x, y, k=1.0, mat="giallo"):
    p = [(x - 9 * k, y - 3 * k), (x - 3 * k, y + 1 * k), (x - 1 * k, y - 1.4 * k), (x + 5 * k, y + 3 * k), (x + 9 * k, y + 1.6 * k)]
    s.via([(u, v + 1) for u, v in p], 1.4, MAT[mat][0], s=0), s.via(p, 1, BIANCO, s=0)


def lawrence(ic, g):
    """Il cofano incerato: ci lasciano una ditata, poi un graffio, poi un bollo; alla fine ha tutto, e il cartellino da auto dimostrativa."""
    if g < 3:
        with ic.cosa(0, (0, 1, 2)[g], (1, 0.98, 0.98)[g]) as s:
            cofano(s, lucido=False)
            if g == 0:
                for q in (2.4, 4.6, 6.8):     # l'impronta: tre giri aperti in basso
                    s.metti(s.M_e(-4, -3, q * 0.92, q) & ~s.M_e(-4, -3, q * 0.92 - 1.1, q - 1.1) & ((s.V < -2.4) | (np.abs(s.U + 4) > q * 0.6)) & (s.V < 0.6), c(TERRA, 4), s=0)
                s.d(-4.4, -3, c(TERRA, 4), 1, 2)
            if g == 1:
                graffio(s, -1.4, -4.4, 1.14)
            if g == 2:
                bollo(s, 2, -4, 6.4)
                s.l(-4, -8, -7, -10, 1, MAT["giallo"][1], s=0), s.l(8, -1, 11, 0, 1, MAT["giallo"][1], s=0)
    if g == 0:
        with ic.cosa(13, -10, rot=-38) as s:  # la mano colpevole
            s.r(6, -5, 5, 11.4, "bianco", b=1.4), s.l(-10, -2, 2, -2, 4, "pelle", b=1.8), s.piena([(-2, -4.4), (4, -5), (8, -4), (8, 5), (2, 6.4), (-2, 4)], "pelle", b=2.6), s.d(-11, -3, MAT["pelle"][6], 2, 1)
            for i in range(2):
                s.l(-2.6, 1.4 + i * 3, 2.4, 1.6 + i * 3, 2.8, "pelle", b=1.2)
    if g == 1:
        with ic.cosa(12, -8, rot=128) as s:
            chiave(s, 0, 0, "argento")
    if g == 2:
        with ic.cosa(6, -13) as s:            # la palla da baseball
            s.e(0, 0, 6, mat="bianco", b=4, t=0.4)
            for v in (-1, 1):
                s.metti(s.M_e(0, 0, 6) & (np.abs(np.hypot(s.U - v * 7.4, s.V) - 4.8) < 0.6), ROSSO, s=0)
        with ic.cosa(ombra=False) as s:
            s.l(-3, -16, -8, -19, 1.2, BIANCO), s.l(-3, -12, -9, -13.4, 1.2, BIANCO)
    if g == 3:
        with ic.cosa(ombra=False) as s:       # i festoni del salone
            s.via([(-18, -11), (18, -17)], 1, "argento")
            for i, m in enumerate(("rosso", "bianco", "blu", "giallo", "rosso", "bianco", "blu")):
                x = -15.4 + i * 5.2
                y = -14 - x / 6
                s.p([(x - 2.2, y + 0.4), (x + 2.2, y - 0.4), (x + 0.2, y + 6)], m, b=0.8, t=0.4)
        with ic.cosa(0, 5, 0.84) as s:
            cofano(s, acceso=False, lucido=False), bollo(s, 6, -5, 4.4), graffio(s, -5.4, -4.6, 0.64), s.e(-14.4, 0, 1.8, 1.2, "granata", b=1, s=0)
        with ic.cosa(3, 12, rot=-8) as s:     # il cartellino, legato alla calandra
            s.via([(-9, 0), (-10, -7)], 1, "carta"), s.p([(-13, 0), (-10, -5), (11, -5), (11, 5), (-10, 5)], "carta", b=1.2, t=0.8), s.e(-9.4, 0, 1, mat=NERO, s=0), scritta(s, 2, 0, "DEMO", c(LUCI, 3))


def microfono(s, spento=False):
    """Il microfono della radio di notte: la capsula a costole, la fascia, la forcella."""
    s.a(0, -4, 10.4, 5, 175, 2, "acciaio", b=1), s.r(-1.6, 6, 3.2, 7, "acciaio", b=1.4), s.e(0, 14, 8, 2.8, "ferro", b=2, t=1)
    s.r(-7.4, -17, 14.8, 21, "argento" if not spento else "ferro", b=4, rad=6.4, t=0.2 if not spento else 0.8)
    q, k = s.M_r(-7.4, -17, 14.8, 21, 6.4), np.floor(s.U + 40).astype(int)
    s.metti(q & (k % 3 == 1) & ((s.V < -9) | (s.V > -4)) & (np.abs(s.U) < 6), MAT["ferro"][1], s=0)
    s.r(-8, -8.6, 16, 4, "oro" if not spento else "ottone", b=1.2, t=0 if not spento else -1.4), s.r(-3, -7.4, 6, 1.6, NERO, s=0)


def quarantacinque(s, q=12, mat="nero", etichetta="rosso", larga=0.5, buco=None):
    """Un disco a 45 giri col buco largo."""
    s.e(0, 0, q, mat=mat, b=1.6, t=0.6 if mat == "nero" else 0.4)
    for w in (q - 2.4, q - 4.4):
        s.metti(s.M_e(0, 0, w) & ~s.M_e(0, 0, w - 0.9), MAT[mat][1], s=0)
    a = np.degrees(np.arctan2(s.V, s.U))
    for b in (-125, 55):                      # il riflesso a ventaglio
        s.metti(s.M_e(0, 0, q - 1) & (np.abs((a - b + 180) % 360 - 180) < 13), MAT[mat][5], s=0)
    s.e(0, 0, q * larga, mat=etichetta, b=1.4), s.e(0, 0, buco or q * 0.2, mat=NERO, s=0)


def johnny(ic, g):
    """Il microfono acceso, il 45 giri dalla parte sbagliata, il disco d'oro incorniciato, la spia ON AIR spenta."""
    if g == 0:
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for i, q in enumerate((12, 16)):
                    s.a(0, -9, q, *((-28, 28) if v > 0 else (152, 208)), 1.8, (AMBRA, CORALLO)[i])
        with ic.cosa(0, 0) as s:
            microfono(s)
    elif g == 1:
        with ic.cosa(-6, -1, rot=-7) as s:    # la bustina
            s.r(-12, -12, 24, 24, "turchese", b=1.2), s.r(-10, -10, 20, 4, "carta", b=0, t=1, s=0)
            for i in range(3):
                s.e(-6 + i * 6, 3, 2.4, mat=("giallo", "rosa", "carta")[i], b=1)
        with ic.cosa(5, -3) as s:
            quarantacinque(s, 14, "nero", "carta", 0.62, 2.2)
            s.mappa(-2.5, -8.4, "###./#..#/###./#..#/###.", {"#": ROSSO}), s.r(-5, 3.4, 10, 1, MAT["carta"][1], s=0), s.r(-3, 5.4, 6, 1, MAT["carta"][1], s=0)
        with ic.cosa(5, -3) as s:             # la freccia che dice di girarlo
            freccia(s, [giro(0, 0, 15.6, a) for a in (20, 45, 70, 95, 118)], 2.4, "giallo", 4.4)
    elif g == 2:
        with ic.cosa(0, -3) as s:
            s.r(-15, -17, 30, 34, "mogano", b=2.4, rad=1, t=0.6), s.r(-12.4, -14.4, 24.8, 28.8, c(CIELO, 1), s=1)
        with ic.cosa(0, -6) as s:
            quarantacinque(s, 11, "oro", "rosso")
        with ic.cosa(0, 9) as s:
            s.r(-8, -2.4, 16, 5, "oro", b=1.2), s.r(-5.4, -0.6, 11, 1, MAT["oro"][0], s=0)
        luccica(ic, -8, -13, 3), luccica(ic, 9, 0, 2)
    else:
        with ic.cosa(0, -10) as s:            # la spia, spenta
            s.r(-7, -10, 1.6, 4, "acciaio", b=0.6), s.r(5.4, -10, 1.6, 4, "acciaio", b=0.6), s.r(-17, -7, 34, 14, "ferro", b=2, rad=2, t=1), s.r(-15, -5, 30, 10, c(TERRA, 1), s=1)
            scritta(s, -7, 0, "ON", c(TERRA, 7)), scritta(s, 6, 0, "AIR", c(TERRA, 7))
        with ic.cosa(-7, 9, 0.7) as s:
            microfono(s, True)
        with ic.cosa() as s:                  # la spina staccata
            s.curva([(-2, 18), (4, 19), (8, 15), (10, 11)], 2, "granata", t=1.4)
        with ic.cosa(11, 7, rot=16) as s:
            s.r(-3.4, -2, 7, 6, "granata", b=1.6, t=1.4, rad=1), s.r(-2.4, -6, 1.6, 4, "ottone", b=0, t=1), s.r(1, -6, 1.6, 4, "ottone", b=0, t=1)


# ---------------------------------------------------------------------------------------------------- le sei sagome: di profilo, muso a destra, ruote in y = 0, lunghe una quarantina di pixel

def monterey(s, mat="bosco", tetto=None, giu_=0.0, fianco=None, gonne=True, verde=False, fiamme=False, ruote=True):
    """La Monterey del '54: bassa e tonda, il tetto corto a goccia, i parafanghi che scendono piano, la lancia cromata sul fianco, le gonne sulle ruote dietro. `giu_` è quanto è stata abbassata."""
    y = giu_
    if ruote:
        gomma(s, 12.4, -3.8, 4, "rosso", "bianca")
        if not gonne:
            gomma(s, -12, -3.8, 4, "rosso", "bianca")
        else:
            s.r(-15, -3, 7, 3, "gomma", b=1)
    s.piena([(-13, -11 + y), (-9.4, -15 + y), (-4, -17 + y), (3, -17 + y), (7.4, -14.6 + y), (10, -11 + y)], tetto or mat, b=2.4)
    if verde:                                 # la mezzaluna di plexiglas
        s.metti(s.M_p(morbida([(-13, -11 + y), (-9.4, -15 + y), (-4, -17 + y), (3, -17 + y), (7.4, -14.6 + y), (10, -11 + y)], True)) & (s.U > -2) & (s.V < -14 + y), "verde", 1.4, s=1, t=1.6)
    s.p([(-9.4, -12 + y), (-7, -14.6 + y), (-3, -15.4 + y), (-1.4, -15.4 + y), (-1.4, -12 + y)], "vetro", b=1, t=0.4), s.p([(-0.2, -12 + y), (-0.2, -15.4 + y), (3, -15.2 + y), (6, -13.4 + y), (7.4, -12 + y)], "vetro", b=1, t=0.4)
    F = morbida([(-21.6, -8 + y), (-18.6, -11 + y), (-12, -12 + y), (-3, -11.4 + y), (7, -11.8 + y), (15, -12 + y), (20, -10.4 + y), (21.4, -7.4 + y), (20.4, -3 + y * 0.5), (0, -2 + y * 0.4), (-20, -2 + y * 0.4), (-22, -5 + y)], True)
    m = s.M_p(F)
    if ruote:
        for x in (12.4,) if gonne else (12.4, -12):
            m &= ~(s.M_e(x, -3.8, 4.6) & (s.V > -8.4 + y))
    s.metti(m, mat, 3)
    if fianco:
        s.metti(m & (s.V > -7.4 + y), fianco, 2, s=0)
    if fiamme:
        s.p([(21, -9 + y), (12, -11 + y), (3, -10.4 + y), (8, -9.4 + y), (-2, -8.4 + y), (7, -7.4 + y), (1, -5.6 + y), (9, -5.8 + y), (20, -5 + y)], AMBRA, s=0), s.p([(20.4, -8.4 + y), (13, -9.8 + y), (10, -9 + y), (14, -8 + y), (6, -8 + y), (13, -6.8 + y), (20, -6 + y)], ROSSO, s=0)
    if not fiamme:
        s.via([(20, -8 + y), (4, -8 + y), (-5, -6.8 + y), (-6.4, -8.8 + y), (-19.4, -8 + y)], 1, "argento", s=0, t=1)
    s.l(-1.5, -11 + y, -1.5, -4 + y, 1, giu(mat), s=0)
    if gonne:
        s.via([(-17, -3 + y * 0.5), (-16, -6.4 + y), (-8.4, -6.4 + y), (-7.4, -3 + y * 0.5)], 1, giu(fianco or mat), s=0)
    s.e(20, -9.4 + y, 1.9, mat="argento", b=1), s.e(20.4, -9.4 + y, 1.1, mat=CREMA, s=0), s.r(-22, -9.4 + y, 2, 3.4, "rosso", b=1), s.r(18, -4.8 + y * 0.6, 5, 2, "argento", b=1), s.r(-23, -4.4 + y * 0.6, 5, 2, "argento", b=1)


def fairlane(s, mat="turchese", tetto="bianco", saetta="bianco"):
    """La Fairlane 500 del '57: lunghissima e bassa, la pinna che si inclina in coda, il fanale tondo sotto, la saetta sul fianco, la visiera sul faro."""
    gomma(s, -12.6, -3.6, 4), gomma(s, 13.4, -3.6, 4)
    s.p([(-11.6, -10), (-9.4, -14.4), (-7, -15.4), (4.4, -15.4), (6.4, -14.4), (9.4, -10)], tetto, b=2)
    s.p([(-7.8, -10.6), (-6.6, -13.6), (-1.6, -14), (-1.6, -10.6)], "vetro", b=1, t=0.4), s.p([(-0.4, -10.6), (-0.4, -14), (4, -14), (5.4, -13.2), (7.4, -10.6)], "vetro", b=1, t=0.4)
    m = s.M_p([(-23.4, -13), (-20, -12.6), (-12, -10.6), (8, -10.4), (20, -10.4), (23.6, -9.6), (22.4, -7), (22.8, -3), (20, -2.6), (-21, -2.6), (-22.8, -5), (-22, -8)])
    for x in (-12.6, 13.4):
        m &= ~(s.M_e(x, -3.6, 4.6) & (s.V > -7.6))
    s.metti(m, mat, 2.4)
    s.p([(-23.4, -13), (-20, -12.6), (-11, -10.4), (-14, -9.6), (-22, -10.4)], mat, b=1, t=1, s=0)
    s.p([(-22, -8.4), (-6, -8.4), (-2.6, -5.4), (17, -7.4), (6, -4.6), (-4, -3.6), (-8.4, -6), (-22, -6)], saetta, b=1, t=0.6, s=0), s.via([(-22, -8.8), (-6, -8.8), (-2.6, -6), (18, -8)], 1, "ottone", s=0, t=1.6)
    s.l(0.5, -10.4, 0.5, -7, 1, giu(mat), s=0)
    s.e(-22, -7.6, 2, mat="argento", b=1), s.e(-22.2, -7.6, 1.2, mat=ROSSO, s=0), s.p([(18, -10.4), (24, -9.8), (22.6, -8.6), (19, -8.8)], "argento", b=1), s.e(22, -7.6, 1.4, mat=CREMA, b=1), s.r(19.6, -5, 4.4, 2, "argento", b=1), s.r(-24, -4.8, 4.6, 2, "argento", b=1)


def tbird(s, mat="corallo", tetto=None, aperta=False, pilota=None):
    """La Thunderbird del '57: due posti in mezzo, il tetto rigido con l'oblò, la presa sul cofano, le pinne basse, il baule lungo."""
    mat = "rosata" if mat == "corallo" else mat
    if aperta:
        s.p([(2, -10), (4.4, -14), (5.6, -13.8), (5.6, -10)], "vetro", b=1, t=1), s.piena([(-7, -10), (-6, -12), (-2, -11.6), (-1, -10)], "bianco", b=1)
        if pilota:
            s.r(-3.4, -13, 4, 3.4, "pelle", b=1), s.r(-4, -11, 5, 3, "bianco", b=1), s.e(-1.6, -14, 2.4, mat=pilota, b=1.6)
    else:
        s.piena([(-9.4, -9.6), (-8.8, -13.4), (-6, -15.6), (0, -16.2), (4, -15.2), (7.6, -10)], tetto or "bianco", b=2, t=0.6)
        s.p([(-0.6, -10.6), (-0.6, -14), (2.8, -13.8), (5.6, -10.6)], "vetro", b=1, t=0.4), s.e(-4.6, -12.6, 1.7, mat=MAT["vetro"][1], s=0), s.d(-5.4, -13.4, MAT["vetro"][5])
    s.piena([(-22, -10.6), (-17, -10.6), (-9, -9.8), (4, -10), (13, -10.8), (19.4, -9.8), (21, -7), (20, -3), (0, -2.4), (-19.6, -3), (-21.6, -5), (-20.6, -8)], mat, b=2.6)
    s.p([(-22.6, -11.6), (-20, -11.4), (-9, -9.6), (-12, -8.8), (-21, -9)], mat, b=1, t=1), s.p([(8.4, -11.4), (12, -12.4), (15, -11.4), (15, -10.8), (8.4, -10.8)], mat, b=1, t=1), s.d(14.4, -11.6, NERO)
    s.l(-6.5, -9.6, -6.5, -4.4, 1, giu(mat), s=0), s.l(5.5, -9.6, 5.5, -4.4, 1, giu(mat), s=0), s.via([(-6, -4.4), (6, -4.4)], 1, "argento", s=0)
    s.d(8, -8, giu(mat), 2, 1), s.d(8, -6, giu(mat), 2, 1)
    s.e(-20.8, -7.6, 1.9, mat="argento", b=1), s.e(-21, -7.6, 1.2, mat=ROSSO, s=0), s.e(19.4, -8.4, 1.8, mat="argento", b=1), s.e(19.8, -8.4, 1.1, mat=CREMA, s=0), s.r(17.6, -5, 5, 2, "argento", b=1), s.r(-23, -4.8, 4.6, 2, "argento", b=1)
    gomma(s, -12.4, -3.8, 4.2), gomma(s, 12.4, -3.8, 4.2)


def polara(s, mat="rosso", tetto=None, numero=None, gomito=False, su=0.0):
    """La Polara 500 del '62: il muso sporgente col faro alto e quello basso, la nervatura che nasce sul parafango e cade verso la coda, il baule corto e spiovente."""
    s.p([(-13, -10.4), (-7.6, -15.6), (2.4, -15.8), (4, -15), (8, -10.4)], tetto or mat, b=2)
    s.p([(-9, -10.8), (-5.8, -14.2), (-2.4, -14.4), (-2.4, -10.8)], "vetro", b=1, t=0.4), s.p([(-1.2, -14.4), (2.4, -14.4), (5.8, -10.8), (-1.2, -10.8)], "vetro", b=1, t=0.4)
    s.p([(-20.4, -8.6), (-16, -10.8), (-4, -10.6), (8, -10.8), (15, -11.8), (20, -11.4), (21.4, -9), (20, -6.4), (20.6, -3.4), (17, -2.6), (-18, -2.6), (-20.4, -4)], mat, b=2.4)
    q = s.M_p([(-19.6, -5), (-4, -8), (10, -9.8), (20.4, -10), (20.4, -8.6), (10, -7.8), (-4, -5.4), (-19.6, -3.6)])
    s.metti(q, mat, 1.4, s=1, t=1.4), s.via([(20, -8.4), (10, -7.4), (-4, -4.8), (-19, -3.2)], 1, giu(mat), s=0), s.via([(20, -10.6), (10, -10), (-4, -8.4), (-19, -5.6)], 1, "argento", s=0, t=1)
    s.l(0.5, -10.4, 0.5, -3.4, 1, giu(mat), s=0)
    s.e(20.2, -10, 2, mat="argento", b=1), s.e(20.8, -10, 1.2, mat=CREMA, s=0), s.e(19.6, -6.4, 1.6, mat="argento", b=1), s.e(20, -6.4, 0.9, mat=CREMA, s=0), s.e(-19.6, -7, 1.8, mat="argento", b=1), s.e(-19.8, -7, 1.1, mat=ROSSO, s=0)
    s.r(17, -4.6, 5, 1.8, "argento", b=1), s.r(-21.6, -4, 4.4, 1.8, "argento", b=1)
    for x in (-11.4, 12):
        gomma(s, x, -3.8, 4.3, "argento", "rossa" if numero else "bianca")
    if numero:
        s.e(-4, -6.6, 4.4, mat=BIANCO), s.t(-3.6, -6.4, numero, NERO)


def camaro(s, mat="giallo", fascia="nero", tetto=None, numero=None, aperta=False):
    """La Camaro SS del '67: cofano lungo, fianchi a bottiglia, il tetto corto; la fascia a calabrone gira attorno al muso, le prese finte sul cofano."""
    if aperta:
        s.p([(3, -10.4), (5.4, -14.4), (6.6, -14.2), (7, -10.4)], "vetro", b=1, t=1), s.piena([(-10, -10), (-8, -12.6), (-4, -12), (-3, -10)], "bianco", b=1)
    else:
        s.piena([(-14, -10.4), (-8.4, -14.6), (-4, -15.8), (1.6, -15.6), (5, -13.4), (8.6, -10.4)], tetto or mat, b=2.2)
        s.p([(-1, -14.2), (1.4, -14.2), (5.6, -10.8), (-1, -10.8)], "vetro", b=1, t=0.4), s.p([(-2.4, -14.2), (-2.4, -10.8), (-8.4, -10.8), (-5.4, -13.6)], "vetro", b=1, t=0.4)
    F = morbida([(-20.4, -9.6), (-15, -11.6), (-9, -11.6), (-3, -10.2), (5, -10.2), (13, -11), (19, -10.6), (21, -8), (20, -4), (16, -2.6), (-17, -2.6), (-20.4, -4)], True)
    s.p(F, mat, b=2.8)
    s.metti(s.M_p(F) & s.M_p([(11.4, -12), (15, -12), (17.4, -3), (15.4, -2), (14.4, -7)]), fascia, 1.4, s=0, t=0.4)
    s.l(6.5, -10.2, 6.5, -4.4, 1, giu(mat), s=0), s.via([(-6, -4), (7, -4)], 1, giu(mat, 3), s=0)
    for i in range(2):
        s.d(7.6 + i * 2.2, -11.2, NERO, 1, 1)
    s.p([(19.6, -9.4), (21.4, -8.6), (20.6, -5.4), (19, -5.4)], NERO, s=0), s.d(19.4, -8.4, CREMA, 1, 2), s.p([(-21, -9), (-19.4, -9), (-19.4, -6.8), (-20.8, -6.8)], "rosso", b=1), s.r(17.4, -4.8, 4.4, 1.6, "argento", b=1), s.r(-21.4, -5, 4.4, 1.6, "argento", b=1)
    for x in (-12, 12):
        gomma(s, x, -3.8, 4.4, "argento", "rossa")
    if numero:
        s.e(-1, -6.8, 4.4, mat=BIANCO), s.t(-0.6, -6.6, numero, NERO)


def cougar(s, mat="granata", tetto="nero", numero=None):
    """La Cougar XR-7 del '67: cofano lunghissimo, coda corta, il tetto di vinile a spigolo, le lame della calandra che si vedono di taglio, davanti e dietro."""
    s.p([(-15.4, -10.4), (-10, -15.2), (-7, -15.8), (0, -15.8), (1.6, -15.2), (6, -10.4)], tetto, b=2)
    s.p([(-2, -14.4), (0, -14.4), (3.6, -10.8), (-2, -10.8)], "vetro", b=1, t=0.4), s.p([(-3.2, -14.4), (-3.2, -10.8), (-9, -10.8), (-7, -13.6)], "vetro", b=1, t=0.4)
    s.p([(-20.4, -9.4), (-17, -10.8), (-8, -10.8), (6, -10.6), (18, -10.6), (22, -9.8), (21, -7), (21, -4), (18, -2.8), (-18, -2.8), (-20.4, -4.6), (-20.8, -7.4)], mat, b=2.6)
    s.via([(-20, -8.2), (-12, -8.8), (6, -8), (21, -8.4)], 1, "argento", s=0, t=1), s.via([(-7, -3.8), (7, -3.8)], 1, "argento", s=0), s.l(4.5, -10.4, 4.5, -4.6, 1, giu(mat), s=0)
    for i in range(3):
        s.d(20, -9 + i * 2, "argento", 2, 1), s.d(-21, -8.6 + i * 1.6, CORALLO, 2, 1)
    s.r(18.6, -4.8, 4.4, 1.8, "argento", b=1), s.r(-22, -4.6, 4.4, 1.8, "argento", b=1)
    for x in (-12, 12.6):
        gomma(s, x, -3.8, 4.4, "argento", "bianca" if not numero else "no")
    if numero:
        s.e(-2, -6.8, 4.4, mat=BIANCO), s.t(-1.6, -6.6, numero, NERO)


# ---------------------------------------------------------------------------------------------------- i musi e le code: larghi una trentina di pixel, le ruote in y = 0

def zampe(s, x=13, w=5):
    """Le due gomme viste di fronte."""
    for v in (-1, 1):
        s.r(v * (x - w / 2) - w / 2, -4, w, 4.4, "gomma", b=1.4)


def muso_monterey(s, mat="bosco", tetto=None, francese=False, fiamme=False):
    """La Monterey di fronte: tonda, i fari in cima ai parafanghi e il paraurti coi denti grossi."""
    zampe(s, 12.6)
    s.piena([(-9.4, -12), (-7, -17.4), (0, -19), (7, -17.4), (9.4, -12)], tetto or mat, b=2.4), s.piena([(-7.8, -12.4), (-5.8, -16.2), (0, -17.2), (5.8, -16.2), (7.8, -12.4)], "vetro", b=1.4, t=0.6)
    s.piena([(-15.4, -7), (-14.6, -11.4), (-10, -13), (-5, -12.4), (0, -13.6), (5, -12.4), (10, -13), (14.6, -11.4), (15.4, -7), (14.4, -3), (0, -2), (-14.4, -3)], mat, b=4)
    if fiamme:
        s.p([(-9, -6), (-8, -11), (-6, -8.6), (-4, -12.4), (-2, -9), (0, -13), (2, -9), (4, -12.4), (6, -8.6), (8, -11), (9, -6)], AMBRA, s=0), s.p([(-7.6, -6), (-7, -8.4), (-5, -7), (-4, -9.6), (-2, -7.4), (0, -10), (2, -7.4), (4, -9.6), (5, -7), (7, -8.4), (7.6, -6)], ROSSO, s=0)
    for v in (-1, 1):
        if francese:                          # affondato nel parafango
            s.e(v * 11.4, -9.4, 3.6, mat=giu(mat), s=0), s.e(v * 11.4, -9.4, 2.3, mat=CREMA, s=0), s.d(v * 11.4 - 1, -10.6, BIANCO, 2, 1)
        else:
            s.e(v * 11.4, -9.4, 3, mat="argento", b=1), s.e(v * 11.4, -9.4, 1.9, mat=CREMA, s=0)
    s.e(0, -5.4, 10, 3, NERO, s=1), s.r(-10.4, -6, 20.8, 1.6, "argento", b=0.8, s=0, t=0.6)
    for x in (-7.4, -3.7, 0, 3.7, 7.4):
        s.r(x - 1, -7.4, 2, 5, "argento", b=1, t=0.8)
    s.r(-16, -4, 32, 2.6, "argento", b=1.2), s.d(-0.5, -11.6, ROSSO, 1, 2)
    for v in (-1, 1):
        s.e(v * 5.6, -3, 2, 2.4, "argento", b=1.4, t=0.8)


def coda_fairlane(s, mat="turchese", tetto="bianco", accesi=True):
    """La Fairlane da dietro: le pinne inclinate in fuori e i due fanaloni tondi."""
    zampe(s, 13.6)
    s.p([(-10, -11.4), (-7.4, -16.4), (-5.6, -17.2), (5.6, -17.2), (7.4, -16.4), (10, -11.4)], tetto, b=2), s.p([(-8, -11.8), (-5.8, -15.6), (5.8, -15.6), (8, -11.8)], "vetro", b=1.4, t=0.6)
    s.r(-15.4, -11.4, 30.8, 9, mat, b=2.6, rad=1.4)
    for v in (-1, 1):
        s.p([(v * 9, -10), (v * 11, -12.4), (v * 19, -15.4), (v * 17, -10), (v * 15.4, -7)], mat, b=1.6, t=0.8), s.l(v * 11, -12.4, v * 19, -15.6, 1, "argento", s=0, t=1)
        s.e(v * 12.4, -7.4, 3.7, mat="argento", b=1), s.e(v * 12.4, -7.4, 2.7, mat="rosso", b=2, t=1 if accesi else -1, s=0), s.d(v * 12.4 - 1, -8.4, BIANCO if accesi else CORALLO)
    s.p([(-6.4, -10.4), (6.4, -10.4), (4.4, -5.4), (-4.4, -5.4)], mat, b=1, t=-0.6), s.p([(-3, -9), (0, -6.4), (3, -9), (0, -7.6)], "oro", b=1), s.r(-16.4, -4.8, 32.8, 2.6, "argento", b=1.2), s.r(-4, -5, 8, 3, "carta", b=0, s=1)


def muso_polara(s, mat="rosso", tetto=None, ride=False):
    """La Polara di fronte, con la faccia storta: i fari di fuori in alto sui parafanghi, quelli di dentro in basso nella calandra concava."""
    zampe(s, 13)
    s.p([(-9.4, -12.4), (-7, -18), (-5.4, -18.8), (5.4, -18.8), (7, -18), (9.4, -12.4)], tetto or mat, b=2), s.p([(-7.8, -12.6), (-5.8, -17.2), (5.8, -17.2), (7.8, -12.6)], "vetro", b=1.4, t=0.6)
    s.p([(-16, -10), (-15.4, -13.8), (-9.6, -14), (-7, -12), (7, -12), (9.6, -14), (15.4, -13.8), (16, -10), (15, -3), (-15, -3)], mat, b=2.6)
    s.p([(-12.6, -8), (-7.6, -10.4), (7.6, -10.4), (12.6, -8), (10.4, -4), (-10.4, -4)], "argento", b=1.2, s=1), s.p([(-11, -7.8), (-7, -9.4), (7, -9.4), (11, -7.8), (9.4, -4.8), (-9.4, -4.8)], NERO, s=0)
    for x in (-3, -1, 1, 3):
        s.d(x - 0.5, -8.4, MAT["argento"][3], 1, 3)
    for v in (-1, 1):
        s.e(v * 12.8, -11, 2.7, mat="argento", b=1), s.e(v * 12.8, -11, 1.7, mat=CREMA, s=0), s.e(v * 7, -7, 2.2, mat="argento", b=1), s.e(v * 7, -7, 1.3, mat=CREMA, s=0)
    if ride:                                  # il paraurti fa il sorriso
        s.curva([(-14, -5), (-8, -2), (0, -1), (8, -2), (14, -5)], 2.6, "argento", b=1.2, t=0.4)
    else:
        s.r(-16, -4.4, 32, 2.6, "argento", b=1.2)


def muso_camaro(s, mat="giallo", fascia="nero", accesi=True):
    """La Camaro di fronte: la calandra nera da un capo all'altro coi due fari tondi dentro, e la fascia a calabrone sul muso."""
    zampe(s, 13)
    s.p([(-9.4, -12), (-6.8, -17.4), (-5, -18.2), (5, -18.2), (6.8, -17.4), (9.4, -12)], mat, b=2), s.p([(-7.8, -12.4), (-5.8, -16.6), (5.8, -16.6), (7.8, -12.4)], "vetro", b=1.4, t=0.6)
    F = morbida([(-15.6, -7.4), (-14.8, -11.4), (-9, -12.8), (0, -13.4), (9, -12.8), (14.8, -11.4), (15.6, -7.4), (14.6, -2.8), (0, -2.2), (-14.6, -2.8)], True)
    s.p(F, mat, b=3), s.metti(s.M_p(F) & (s.V > -12.4) & (s.V < -10.4), fascia, 1, s=0, t=0.6)
    s.p([(-14.6, -8.6), (14.6, -8.6), (13.4, -4.4), (-13.4, -4.4)], NERO, s=1), s.r(-14.4, -8.8, 28.8, 1, "argento", b=0, s=0), s.r(-7, -6.8, 14, 1, c(ASFALTO, 6), s=0)
    for v in (-1, 1):
        s.e(v * 10.6, -6.6, 2.5, mat="argento", b=1), s.e(v * 10.6, -6.6, 1.6, mat=CREMA if accesi else c(ASFALTO, 7), s=0), s.d(v * 3 - 1, -12.4, NERO, 2, 1)
    s.r(-2, -7.8, 4, 2.6, BIANCO, s=0), s.r(-1, -7, 2, 1, ROSSO, s=0), s.r(-15.6, -4.6, 31.2, 2.4, "argento", b=1.2)


def muso_cougar(s, mat="granata", tetto="nero"):
    """La Cougar di fronte: due griglie a lame verticali, i fari nascosti dietro, il naso che sporge in mezzo."""
    zampe(s, 13)
    s.p([(-9.4, -12), (-6.8, -17.6), (-5, -18.4), (5, -18.4), (6.8, -17.6), (9.4, -12)], tetto, b=2, t=0.8), s.p([(-7.8, -12.4), (-5.8, -16.8), (5.8, -16.8), (7.8, -12.4)], "vetro", b=1.4, t=0.6)
    s.piena([(-15.8, -7.4), (-15, -11.8), (-9, -12.8), (0, -13.6), (9, -12.8), (15, -11.8), (15.8, -7.4), (15, -2.8), (0, -2.2), (-15, -2.8)], mat, b=2.8)
    for v in (-1, 1):
        s.r(v * 8.6 - 6, -10, 12, 5.4, "argento", b=1, s=1), s.r(v * 8.6 - 5, -9, 10, 3.6, NERO, s=0)
        for i in range(5):
            s.d(v * 8.6 - 4.6 + i * 2.1, -9.4, MAT["argento"][5], 1, 4)
    s.p([(-2.4, -12), (2.4, -12), (1.8, -4), (-1.8, -4)], mat, b=1.4, t=0.8), s.r(-0.5, -9, 1, 3, "argento", b=0), s.r(-16, -4.6, 32, 2.6, "argento", b=1.2)


def coda_cougar(s, mat="granata", tetto="nero", accese=(1, 1, 1)):
    """La Cougar da dietro: gli stessi pettini del muso, rossi, tre luci per parte che si accendono in fila verso l'esterno (a destra)."""
    zampe(s, 14, 6)
    s.p([(-10, -12), (-7, -17.6), (-5, -18.4), (5, -18.4), (7, -17.6), (10, -12)], tetto, b=2, t=0.8), s.p([(-8, -12.4), (-5.8, -16.6), (5.8, -16.6), (8, -12.4)], "vetro", b=1.4, t=0.4)
    s.piena([(-15.8, -8), (-15, -12), (-8, -12.8), (0, -13), (8, -12.8), (15, -12), (15.8, -8), (15, -3), (0, -2.6), (-15, -3)], mat, b=2.6)
    for v in (-1, 1):
        s.r(v * 9 - 6.2, -10.6, 12.4, 5.8, "argento", b=1, s=1)
        for i in range(3):
            si = accese[i] if v > 0 else accese[0] and accese[1] and accese[2]
            s.r(v * (4.6 + i * 4) - 1.6 + 0.4 * v, -9.6, 3.6, 3.8, ROSSO if si else c(LUCI, 1), s=0), s.d(v * (4.6 + i * 4) - 0.6 + 0.4 * v, -9.6, CORALLO if si else c(LUCI, 2), 1, 4)
    s.r(-2.4, -9, 4.8, 3.6, mat, b=1, t=0.8), s.r(-16, -5, 32, 2.6, "argento", b=1.2)


# ==================================================================================================== MERCURY MONTEREY 1954

def monterey_km(ic, g):
    """La Monterey come un quadro: la lamiera nuda davanti alla tela, il fondo a spruzzo, la lacca che cola a mani, la passeggiata al tramonto con la pancia per terra."""
    if g == 0:
        with ic.cosa(0, -4) as s:             # il cavalletto con la tela ancora da dipingere
            s.r(-15, -12.4, 30, 21, "legno", b=1.4), s.r(-13, -10.4, 26, 17, "carta", b=0, t=0.6)
            q = s.M_r(-13, -10.4, 26, 17)
            s.metti(q & ((np.floor(s.U + 40) + np.floor(s.V + 40) * 2).astype(int) % 4 == 0), MAT["carta"][3], s=0)
            s.via([(-9, -2), (-6, -6), (2, -6), (6, -2)], 1, MAT["ferro"][3], s=0)       # due segni a matita
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:    # la lacca, una mano sull'altra
            for j, k in enumerate((MAT["rosso"][4], MAT["rosso"][3], MAT["rosso"][2], MAT["rosso"][1])[::-1]):
                h = 3 - j * 5.2
                s.metti((s.V < h + 2.4 * np.sin(s.U * 0.62 + j * 1.9) + 1.4 * np.sin(s.U * 0.27 + j)) & (np.abs(s.U) < 24), k, s=1)
            for x, y in ((-13, -11), (-3, -6), (9, -9), (15, 0)):
                s.d(x, y, MAT["rosso"][6], 1, 3)
    if g == 3:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(-2, 3, 11, mat=AMBRA, s=0), s.metti(s.M_e(-2, 3, 11) & (s.V > -4) & (np.floor(s.V).astype(int) % 3 == 0), c(CIELO, 7), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            palma(s, -15, 13, 22, 3), palma(s, 14, 13, 25, -2)
    terra(ic)
    with ic.cosa(0, 14, 0.94) as s:
        if g == 0:
            monterey(s, "acciaio", gonne=False)
        elif g == 1:
            monterey(s, "mogano", gonne=False), s.p([(-10, -11.6), (-7, -15), (-1, -15.8), (4, -15.4), (8, -11.6)], "carta", b=1, t=0.4), s.l(-4, -15, -4, -12, 1, MAT["carta"][1], s=0), s.l(2, -15, 2, -12, 1, MAT["carta"][1], s=0)
        elif g == 2:
            monterey(s, "rosso")
        else:
            monterey(s, "viola", giu_=3)
    if g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:    # la nebbia della pistola
            n = (np.floor(s.U + 40) * 3 + np.floor(s.V + 40) * 5).astype(int)
            s.metti(s.M_p([(6, -9), (8, -7), (-4, 6), (-15, 1), (-14, -4)]) & (n % 4 == 0), MAT["rame"][4], s=0)
        with ic.cosa(8, -8, rot=-22) as s:
            s.r(-3, -3, 12, 5, "argento", b=1.6, rad=1), s.r(-5.4, -1.6, 3, 2.4, "ottone", b=1), s.p([(4, 1), (9, 1), (11, 9), (7, 9)], "argento", b=1.4, t=-0.4), s.r(-1, -10, 7, 7, "mogano", b=2, t=0.8), s.r(-1.6, -11, 8.2, 1.8, "argento", b=0.6), s.l(3, 2, 2, 5, 1.2, "ferro")
    if g == 2:
        luccica(ic, -14, -1, 2), luccica(ic, 1, -2, 2), luccica(ic, 14, 2, 2)
    if g == 3:                                # le scintille sotto la pancia
        for x, y, k in ((-20, 14, AMBRA), (-18, 12, CREMA), (-19, 16, CORALLO), (-15, 15, AMBRA), (-10, 15, CREMA), (-5, 15, AMBRA), (2, 15, CREMA), (-12, 13, BIANCO)):
            ic.pixel(x, y, k)


def pennello(s, tinta, manico="legno"):
    """Un pennello, la punta a sinistra, intinta."""
    s.r(3, -1.2, 15, 2.6, manico, b=1.2, rad=1), s.r(-1, -2, 5, 4, "argento", b=1), s.piena([(-1, -2.4), (-5, -2.4), (-10, 0.4), (-5, 2.4), (-1, 2.4)], tinta, b=1.4)


def monterey_kustom(ic, g):
    """La faccia della Monterey dal carrozziere: due tinte, i fari affondati col basco, le fiamme a pennello, la copertina."""
    if g == 3:                                # la rivista
        with ic.cosa(0, 1) as s:
            s.r(-15, -18, 30, 35, "carta", b=1, t=0.6), s.r(-14, -17, 28, 33, c(CIELO, 5), s=0), s.metti(s.M_r(-14, -17, 28, 33) & (s.V > 6), c(ASFALTO, 5), s=0), s.metti(s.M_e(0, 3, 10) & (s.V < 6), c(CIELO, 9), s=0)
            s.r(-14, -17, 28, 9, ROSSO, s=0), scritta(s, 0.5, -11.5, "KUSTOM", BIANCO)
        with ic.cosa(0, 11, 0.86) as s:
            muso_monterey(s, "viola", francese=True, fiamme=True)
        with ic.cosa(0, 1) as s:
            s.r(-12, 11.4, 9, 1, AMBRA, s=0), s.r(-12, 13.4, 6, 1, BIANCO, s=0), s.r(3, 11, 10, 4.4, BIANCO, s=0)
            for x, w in ((4, 1), (6, 2), (9, 1), (11, 1)):
                s.r(x, 11.4, w, 3.4, NERO, s=0)
        luccica(ic, 14, -4, 2), luccica(ic, -14, 2, 2)
        return
    terra(ic)
    if g == 0:
        for v, m in ((-1, "verde"), (1, "sabbia")):       # i due barattoli, i due pennelli
            with ic.cosa(v * 9, -11, rot=v * 24 - 90) as s:
                pennello(s, m)
    if g == 1:
        with ic.cosa(14, -4) as s:            # la bandiera di Francia
            s.r(-6, -10, 1.6, 20, "ottone", b=1), s.r(-4.4, -10, 3.4, 8, "blu", b=1, t=0.8), s.r(-1, -9.6, 3.4, 8, "bianco", b=1), s.r(2.4, -9.2, 3.4, 8, "rosso", b=1)
    if g == 2:
        with ic.cosa(-1, 14, 0.96) as s:
            monterey(s, "nero", fiamme=True, giu_=1)
        with ic.cosa(12, -3, rot=-55) as s:
            pennello(s, "giallo", "rosso")
        with ic.cosa(-8, -10) as s:           # il barattolino
            s.r(-5, -4, 10, 9, "argento", b=2.4), s.e(0, -4, 5, 1.8, "argento", b=1), s.e(0, -4, 3.8, 1.1, AMBRA, s=0), s.p([(-5, -3), (-2, -3), (-3, 3)], AMBRA, s=0), s.r(-5, 0, 10, 3, "carta", b=2, s=0)
        return
    with ic.cosa(0 if g == 0 else -3, 14, 1.06) as s:
        if g == 0:
            muso_monterey(s, "verde", "sabbia")
        else:
            muso_monterey(s, "turchese", francese=True)
    if g == 1:
        with ic.cosa(-3, -8, rot=-8) as s:    # il basco
            s.piena([(-9, 2), (-11, -1), (-8, -5), (0, -7), (8, -5), (10, -1), (7, 2)], "blu", b=3, t=0.6), s.r(-7, 1, 14, 2, "nero", b=1, t=0.6), s.l(0, -7, 1, -9.4, 1.6, "blu", t=0.6)


def monterey_plexiglas(ic):
    """Il sole visto attraverso il tetto di plexiglas: verde, col 54."""
    V = MAT["verde"]
    with ic.cosa(1, -8, ombra=False) as s:
        for i in range(12):
            a = i * 30 + 15
            s.p([giro(0, 0, 15.4, a), giro(0, 0, 10, a - 9), giro(0, 0, 10, a + 9)], "verde", b=1, t=1.4)
        s.e(0, 0, 10, mat="verde", b=6, t=1), s.t(0.5, 0, "54", V[0], 2)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 14, 48, 14, c(ASFALTO, 4), s=0), s.r(-24, 14, 48, 1, c(ASFALTO, 8), s=0)
    with ic.cosa(0, 17, 0.96) as s:
        monterey(s, "sabbia", "sabbia")
        s.piena([(-2.4, -12.4), (-2.4, -17), (3, -17), (7.6, -14.4), (9.4, -11.6), (3, -11.8)], "verde", b=1.4, t=1.4), s.l(1, -14.6, 4, -15.4, 1, BIANCO, s=0), s.r(1.4, -14, 2, 2.4, V[1], s=0), s.l(-1.5, -17, -1.5, -12, 1, "argento", s=0)
    with ic.cosa(ombra=False, filo=False) as s:           # la luce verde sul cofano
        for x in (10, 13, 16):
            s.d(x, 6, V[6], 2, 1)


def monterey_rocket(ic):
    """La casa di due piani: sopra le valvole con le loro molle, la luce accesa; sotto la Monterey. Il razzo della 88 è finito nell'aiuola."""
    with ic.cosa(1, -4) as s:
        s.r(8, -18, 3.4, 7, "mogano", b=1), s.p([(-16, -8), (-11, -15.4), (11, -15.4), (16, -8)], "rosso", b=1.6), s.r(-14, -8, 28, 24, "carta", b=1.4), s.r(-12, -6.4, 24, 11, "giallo", b=0, t=1, s=1), s.r(-15, 5, 30, 2, "legno", b=1, t=1)
        for x in (-7, 0, 7):                  # le valvole in testa
            s.r(x - 0.8, -6, 1.8, 8, "argento", b=1), s.r(x - 2.4, -6.4, 5, 1.6, "ferro", b=0.6), s.p([(x - 3.4, 4), (x + 3.6, 4), (x + 1, 1), (x - 1, 1)], "argento", b=1)
            for i in range(3):
                s.r(x - 2.4, -4 + i * 2, 5, 1, ROSSO, s=0)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.r(-24, 14, 48, 14, "verde", b=1, t=-0.6)
    with ic.cosa(3, 17, 0.86) as s:
        monterey(s, "blu", "bianco")
    with ic.cosa(-14, 7, rot=16) as s:        # il razzo piantato a testa in giù
        s.piena([(-2.6, -8), (2.6, -8), (3, 1), (0, 7), (-3, 1)], "argento", b=2, t=0.6), s.p([(-2.4, -9), (-5.4, -11.4), (-5, -5), (-2.6, -3.4)], "rosso", b=1), s.p([(2.4, -9), (5.4, -11.4), (5, -5), (2.6, -3.4)], "rosso", b=1), s.e(0, -2, 1.4, mat="vetro", b=0, t=2)
    with ic.cosa(-14, 15, ombra=False) as s:
        s.piena([(-6, 3), (-5, 0), (-1, -1.4), (4, 0), (6, 3)], "mogano", b=1.4, t=0.6)


# ==================================================================================================== FORD FAIRLANE 500 1957

def fairlane_viale(ic, g):
    """Il corso: il sabato sotto i lampioni, i tre giri, il posto fisso al drive-in, e la coda con le pinne sul tappeto rosso."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, h, w in ((-13, 14, 9), (-4, 19, 8), (14, 16, 10)):
                s.r(x - w / 2, 13 - h, w, h, "notte", b=1, t=0.6)
                for i in range(int(h / 4) - 1):
                    s.d(x - 2, 15 - h + i * 4, AMBRA, 1, 2), s.d(x + 1, 15 - h + i * 4, AMBRA if (i + h) % 2 else c(MARE, 3), 1, 2)
        with ic.cosa(6, -8) as s:             # l'insegna al neon
            s.r(-1, 5, 2, 16, "ferro", b=1, t=1), s.r(-9, -6, 18, 11, "nero", b=1.2, rad=1.4, t=0.4), scritta(s, 0, -0.6, "SAB", CORALLO)
            for q in ((-8, -5, 16, 1), (-8, 3, 16, 1), (-8, -5, 1, 9), (7, -5, 1, 9)):
                s.r(*q, TURCHESE, s=0)
    elif g == 1:
        with ic.cosa(0, 0, ombra=False) as s: # tre volte su e giù
            for q, m in ((15.4, "rosso"), (10.6, "giallo"), (5.8, "turchese")):
                freccia(s, [giro(0, 1, q, a) for a in range(186, 346, 26)], 2.4, m, 3.6)
    elif g == 2:
        with ic.cosa(0, 0) as s:              # la pensilina
            s.r(12, -9, 2.4, 24, "bianco", b=1), s.p([(-19, -13), (16, -17), (18, -15), (18, -11), (-19, -9)], "rosso", b=1.4), s.p([(-19, -10), (18, -12.4), (18, -10.6), (-19, -8)], "carta", b=0.8)
            for i in range(6):
                s.d(-17 + i * 6, -8 - i * 0.4, AMBRA, 2, 1)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-13, -7), (7, -8), (12, 13), (-19, 13)], c(CIELO, 6), s=0)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:    # il viale in prospettiva, col tappeto
            s.r(-24, 1, 48, 24, c(ASFALTO, 5), s=0), s.p([(-3, 1), (3, 1), (17, 20), (-17, 20)], ROSSO, s=0), s.p([(-3, 1), (-2, 1), (-13, 20), (-17, 20)], AMBRA, s=0), s.p([(3, 1), (2, 1), (13, 20), (17, 20)], AMBRA, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            palma(s, -8, 3, 10, 1), palma(s, 8, 3, 10, -1), palma(s, -16, 9, 23, 2), palma(s, 16, 9, 23, -2)
        with ic.cosa(0, -9) as s:
            corona(s, 0, 4, 15, 11)
    if g < 3:
        terra(ic)
        with ic.cosa(0, 14, 0.9) as s:
            fairlane(s, ("turchese", "rosa", "nero")[g], ("bianco", "bianco", "rosso")[g], ("bianco", "carta", "oro")[g])
    if g == 2:
        with ic.cosa(-2, -0.6, 0.92) as s:    # il vassoio agganciato al finestrino
            s.r(-9, 1, 17, 1.8, "argento", b=1), s.piena([(-7.4, -3), (-4, -6), (-0.6, -3)], "arancio", b=1.6), s.r(-7.6, -3, 7.2, 1, "verde", b=0, t=1), s.r(-7.4, -2, 6.8, 1.4, "mogano", b=0.6), s.r(-7.2, -0.8, 6.4, 1.8, "arancio", b=0.8)
            s.p([(2, -5.4), (7, -5.4), (6.2, 1), (2.8, 1)], "rosa", b=1.2, t=1), s.e(4.5, -5.6, 2.6, 1.6, "bianco", b=1, t=1), s.l(5, -6, 7, -10, 1, ROSSO), s.d(3, -8, ROSSO, 2, 2)
    if g == 3:
        with ic.cosa(0, 16, 0.96) as s:
            coda_fairlane(s, "turchese")


def quadricorpo(s, x, y, k=1.0, filtro="oro", bocca=False):
    """Un carburatore di fianco col suo filtro; `bocca` è solo a due corpi, più stretto. y è la base."""
    w = 5.4 * k if not bocca else 3.6 * k
    s.r(x - w, y - 1.6, 2 * w, 1.6, "ferro", b=0.6, t=1), s.r(x - w * 0.86, y - 6.4 * k, w * 1.72, 5 * k, "ottone", b=1.4), s.r(x - w, y - 7.4 * k, 2 * w, 1.6, "ottone", b=0.8, t=1), s.d(x - w * 0.4, y - 4.4 * k, MAT["ottone"][6], 2, 1), s.d(x + w * 0.3, y - 3.4 * k, MAT["ottone"][0], 1, 2)
    if filtro:
        L = 9.4 * k if not bocca else 6 * k
        s.r(x - L, y - 12.4 * k, 2 * L, 5 * k, filtro, b=1.8, rad=1.4), s.r(x - L + 1, y - 10.4 * k, 2 * L - 2, 1.2, MAT[filtro][1], s=0), s.e(x, y - 12.8 * k, 1.4, 1, "argento", b=1)


def compressore(s, mat="argento"):
    """Il compressore centrifugo: la chiocciola, la puleggia, la bocca che esce in alto a destra."""
    s.p([(2, -11), (17, -11), (17, -5.4), (6, -5)], mat, b=1.8), s.r(15, -12.4, 3, 8.4, mat, b=1, t=0.6)
    s.e(0, 0, 11, mat=mat, b=4), s.a(0, 0, 7.4, 100, 400, 1.2, MAT[mat][1], s=0), s.e(0, 0, 5.4, mat="ferro", b=1.6, t=1), s.e(0, 0, 2.2, mat="ottone", b=1.2)
    for a in range(20, 380, 60):
        s.d(*[w - 0.5 for w in giro(0, 0, 9.4, a)], NERO)


def fairlane_quarto(ic, g):
    """La lettera del motore stampata sulla targhetta, e sopra quello che voleva dire: due corpi, quattro, otto, il compressore."""
    if g == 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, w, h in ((-16, 9, 27), (16, 9, 24), (-10, 10, 31), (10, 10, 30)):
                fiamma(s, x, 12, w, h)
    with ic.cosa(0, 0) as s:                  # il collettore
        s.p([(-17, 4), (17, 4), (13, 0), (-13, 0)], "ferro" if g < 2 else "argento", b=1.4, t=0.6)
    if g == 0:
        with ic.cosa() as s:
            quadricorpo(s, 0, 0, 1.1, "nero", True)
    elif g == 1:
        with ic.cosa() as s:
            quadricorpo(s, 0, 0, 1.16, "oro")
    elif g == 2:
        for x in (-9, 9):
            with ic.cosa() as s:
                quadricorpo(s, x, 0, 0.98, "argento")
    else:
        with ic.cosa(-3, -4, 0.98) as s:
            compressore(s)
    with ic.cosa(0, 10) as s:                 # la targhetta, coi rivetti
        m = ("bronzo", "argento", "oro", "nero")[g]
        s.r(-10, -7, 20, 13.4, m, b=1.4, rad=1.4, t=0.4), s.mappa(-3, -4, GRANDI["CDEF"[g]].split(), {"#": NERO if g < 3 else AMBRA})
        for x in (-8, 7):
            s.d(x, -5, MAT[m][0]), s.d(x, 4, MAT[m][0])


def fairlane_mignolo(ic):
    """Il volante grande e sottile della Fairlane, col 57 nel mezzo, e un mignolo che basta."""
    with ic.cosa(-2, 4) as s:
        s.metti(s.M_e(0, 0, 17, 14.6) & ~s.M_e(0, 0, 14.4, 12), "turchese", 1.4, t=0.6), s.metti(s.M_e(0, 0, 9.4, 7.6) & ~s.M_e(0, 0, 7.8, 6), "argento", 0.8)
        s.l(-15, 2, 15, 2, 2.4, "turchese", b=1.2, t=0.6), s.l(0, 2, 0, 13, 2.4, "turchese", b=1.2, t=0.6), s.e(0, 1.4, 6, 5, "bianco", b=2), s.t(0.5, 2, "57", c(LUCI, 3))
    with ic.cosa(12, -9, rot=-30) as s:       # la mano, col mignolo steso
        s.r(5, -5, 11, 10.4, "blu", b=2), s.r(3.4, -5.4, 3, 11, "bianco", b=1), s.piena([(-5, -4), (0, -6), (5, -4.4), (5, 4.4), (-1, 5), (-5, 2)], "pelle", b=3)
        for i in range(3):
            s.l(-5, -3 + i * 2.6, -1, -3.4 + i * 2.6, 2.6, "pelle", b=1.2)
        s.l(-1, 4.6, -11, 6.4, 2.6, "pelle", b=1.2, t=0.6), s.d(-11.4, 5, MAT["pelle"][6])


def fairlane_sorpasso(ic):
    """Il foglio del calendario col 57, la Impala, e la Fairlane che le passa davanti."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 0, 48, 30, c(ASFALTO, 5), s=0), s.r(-24, 0, 48, 1, c(ASFALTO, 9), s=0)
        for x in (-20, -9, 2, 13):
            s.r(x, 8, 6, 1, AMBRA, s=0)
    with ic.cosa(-7, -13) as s:
        s.r(-9, -7, 18, 17, "carta", b=1, t=0.8), s.r(-9, -7, 18, 4, "blu", b=1), s.t(0.5, 3, "57", c(LUCI, 3), 2)
        for x in (-6, 4):
            s.r(x, -9, 1.6, 4, "argento", b=0.6)
    with ic.cosa(-6, 7, 0.76) as s:
        impala58(s, "rosso")
    with ic.cosa(3, 19, 0.94) as s:
        fairlane(s, "turchese")
    with ic.cosa(ombra=False) as s:           # la mossa: fuori, e davanti
        freccia(s, [(6, -5), (11, -13), (17, -11), (18, -2)], 2.4, "giallo", 4.4)


# ==================================================================================================== FORD THUNDERBIRD 1957

def gabbiano(s, x, y, k=1.0):
    """Un gabbiano ad ali aperte."""
    s.piena([(x - 7 * k, y - 2 * k), (x - 4 * k, y - 3.4 * k), (x, y), (x + 4 * k, y - 3.4 * k), (x + 7 * k, y - 2 * k), (x + 3.6 * k, y - 1.4 * k), (x + 1 * k, y + 2 * k), (x - 1 * k, y + 2 * k), (x - 3.6 * k, y - 1.4 * k)], "bianco", b=1, t=0.8)
    s.d(x - 7 * k, y - 2 * k, NERO), s.d(x + 7 * k - 1, y - 2 * k, NERO), s.d(x - 0.5, y + 1.4 * k, AMBRA)


def mare_(ic, y, sabbia=None):
    """Il mare aperto da y in giù, con la spiaggia se serve."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        x, v = np.floor(s.U + 40).astype(int), np.floor(s.V).astype(int)
        s.r(-24, y, 48, 40, c(MARE, 6), s=0), s.r(-24, y, 48, 1, c(MARE, 10), s=0), s.metti((s.V > y + 1) & ((x + v * 5) % 14 < 5) & (v % 3 == 0), c(MARE, 9), s=0)
        if sabbia is not None:
            s.r(-24, sabbia - 1, 48, 1, BIANCO, s=0), s.r(-24, sabbia, 48, 30, MAT["sabbia"][4], s=0), s.metti((s.V > sabbia + 1) & ((x * 3 + v * 7) % 13 == 0), MAT["sabbia"][2], s=0)


def tbird_volo(ic, g):
    """La Thunderbird prende l'aria: giù dal molo, sopra i gabbiani, attraverso il miglio cronometrato, lungo la spiaggia che non finisce."""
    if g == 0:
        mare_(ic, 9)
        with ic.cosa() as s:                  # il molo di legno
            for x in (-18, -11, -4):
                s.r(x, 5, 2.6, 14, "mogano", b=1)
            s.r(-21, 2, 20, 3.4, "legno", b=1, t=0.6)
            for i in range(5):
                s.d(-19 + i * 4, 2, MAT["legno"][1], 1, 3)
        with ic.cosa(4, 2, 0.84, rot=-20) as s:
            tbird(s, "corallo")
        for x, y in ((-10, -2), (-13, 0), (-8, 0), (-15, -3)):
            ic.pixel(x, y, MAT["nuvola"][5])
    elif g == 1:
        mare_(ic, 14)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(13, -13, 3.4), (17, -14, 4), (9, -12, 2.4)], "nuvola", b=3, t=0.8)
        with ic.cosa(0, 1, 0.9, rot=-7) as s:
            tbird(s, "turchese")
        scia(ic, ((-19, -13, 7), (-19, -9, 4), (-19, 4, 5)))
        with ic.cosa(ombra=False) as s:
            gabbiano(s, -10, 8, 1), gabbiano(s, 4, 11, 1.2), gabbiano(s, 15, 6, 0.8)
    elif g == 2:
        terra(ic)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:    # il traguardo della base misurata
            for x in (-14, 14):
                s.r(x - 1, -11, 2, 25, "bianco", b=1)
            s.r(-16, -15, 32, 7, "nero", b=1.2, t=0.4), scacchi(s, -15, -14, 30, 2, 2)
            for i in range(5):
                s.d(-12 + i * 6, -11, AMBRA, 2, 2)
        scia(ic, ((-20, -4, 12), (-20, -1, 7), (-20, 3, 9), (-20, 7, 6), (-20, 10, 8)), ACQUA)
        for i, k in enumerate(("rosso", "arancio")):          # i fantasmi della velocità
            with ic.cosa(-8 + i * 5, 14, 0.9, ombra=False, filo=False, dentro=ic.dentro) as s:
                s.metti(s.M_p([(-22, -9), (-9, -10), (-6, -15), (2, -15), (7, -10), (20, -8), (20, -3), (-22, -3)]) & (np.floor(s.V).astype(int) % 2 == i), MAT[k][2 + i], s=0)
        with ic.cosa(2, 14, 0.92) as s:
            tbird(s, "rosso")
    else:
        mare_(ic, 3, 9)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.metti(s.M_e(-3, 3, 13) & (s.V < 3), AMBRA, s=0), s.metti(s.M_e(-3, 3, 13) & (s.V < 3) & (s.V > -5) & (np.floor(s.V).astype(int) % 3 == 0), c(CIELO, 8), s=0), s.r(-10, 5, 14, 1, AMBRA, s=0), s.r(-7, 7, 8, 1, AMBRA, s=0)
        with ic.cosa(14, 0, ombra=False, dentro=ic.dentro) as s:    # il faro in fondo
            s.p([(-2, -11), (2, -11), (3, 9), (-3, 9)], "bianco", b=1.4), s.p([(-2.4, -6), (2.4, -6), (2.6, -2), (-2.6, -2)], "rosso", b=1, s=0), s.p([(-2.8, 2), (2.8, 2), (3, 6), (-3, 6)], "rosso", b=1, s=0), s.r(-2, -14, 4, 3, AMBRA), s.p([(-3, -14), (0, -17), (3, -14)], "rosso", b=1)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la scia di sabbia, lunghissima
            s.piena([(-21, 4), (-15, 5), (-10, 8), (-8, 13), (-12, 16), (-21, 17)], "sabbia", b=2.4, t=1)
        with ic.cosa(1, 15, 0.9) as s:
            tbird(s, "nero", aperta=True, pilota="bianco")


def tuono(s, su=(1, 1), corpo="blu", ali="turchese", occhio=AMBRA):
    """L'uccello del tuono: ali a gradini, coda a ventaglio, la testa di profilo. `su` dice quanto è alzata ciascuna ala."""
    for v, k in ((-1, su[0]), (1, su[1])):
        if k <= 0:                            # piegata lungo il fianco
            s.piena([(v * 3, -6), (v * 8, -4), (v * 9.4, 3), (v * 7, 10), (v * 4, 6)], ali, b=2)
            for i in range(2):
                s.l(v * (5 + i * 2), 0, v * (5.4 + i * 1.4), 6, 1, MAT[ali][1], s=0)
            continue
        A = lambda u, w: (v * u, w - (u - 3) * 0.62 * k)
        s.p([A(2, -6), A(18, -7), A(19, -3), A(18, 1), A(15.6, 1), A(15.4, 3.4), A(12.4, 3.4), A(12, 5.4), A(9, 5.4), A(8.6, 7), A(3, 7)], ali, b=1.8)
        s.p([A(2, -6), A(18, -7), A(18.4, -4.6), A(2, -2)], corpo, b=1.4, t=0.6, s=0)
        for u in (6, 9, 12, 15):
            s.l(*A(u, -1), *A(u + 0.4, 4), 1, MAT[ali][1], s=0)
    s.p([(-3, 8), (3, 8), (7, 15), (2.4, 14), (0, 16), (-2.4, 14), (-7, 15)], ali, b=1.4), s.p([(-3.4, 8), (3.4, 8), (4.4, 11), (-4.4, 11)], "rosso", b=1, s=0)
    s.piena([(-4, -6), (0, -8), (4, -6), (4.4, 3), (0, 10), (-4.4, 3)], corpo, b=3, t=0.6), s.p([(-3, -1), (0, 2), (3, -1), (3, 1.4), (0, 4.4), (-3, 1.4)], "oro", b=0.8)
    s.e(0.6, -10.4, 4, 3.8, corpo, b=2, t=0.6), s.p([(3, -12), (8.4, -10.4), (8, -7.6), (6, -9), (3, -8.6)], "giallo", b=1), s.d(1.4, -11.6, occhio, 2, 2), s.d(2.4, -11.6, NERO), s.p([(-3, -12), (-6.4, -15), (0, -14)], "rosso", b=0.8)


def tbird_quarto(ic, g):
    """L'uccello sullo stemma: con l'ala al collo, appollaiato su due quadricorpi, sul coperchio della cassa del kit, e poi con i fulmini."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            s.r(-16, 11, 32, 3, "legno", b=1.2)
        with ic.cosa(0, 0) as s:
            tuono(s, (0.7, 0))
            s.l(4, -5, 9, 5, 1.8, "bianco", b=1), s.r(4.6, 1, 6, 4, "bianco", b=1), s.r(7, 1.4, 1.2, 3, ROSSO, s=0), s.r(6, 2.4, 3, 1, ROSSO, s=0)
        for x, y in ((12, -10), (15, -5), (13, 1)):
            with ic.cosa(x, y, ombra=False, rot=x * 9) as s:
                s.piena([(-3, 0), (0, -1.4), (3, 0), (0, 1.4)], "turchese", b=1)
    elif g == 1:
        with ic.cosa(0, 14) as s:
            s.p([(-18, 3), (18, 3), (15, -1), (-15, -1)], "ferro", b=1.2, t=1), quadricorpo(s, -8, 0, 0.94, None), quadricorpo(s, 8, 0, 0.94, None)
            for x in (-11, -6, 5, 10):
                s.e(x + 0.5, -7.4, 1.8, 0.9, NERO, s=0)
        with ic.cosa(0, -4, 0.86) as s:
            tuono(s, (0.5, 0.5))
    elif g == 2:
        with ic.cosa(0, -7) as s:             # il coperchio alzato, con lo stemma
            s.p([(-15, -10), (15, -10), (17, 6), (-17, 6)], "legno", b=1.4, t=0.6), s.via([(-13, -8), (13, -8), (14.6, 4), (-14.6, 4), (-13, -8)], 1, MAT["legno"][1], s=0)
        with ic.cosa(0, -8, 0.56) as s:
            tuono(s, (0.4, 0.4))
        with ic.cosa(-9, 3, rot=-24) as s:    # l'albero a camme
            s.r(-1, -11, 2.4, 18, "acciaio", b=1)
            for i, u in enumerate((-9, -5, -1, 3)):
                s.e(0.2 + (-1) ** i * 0.8, u, 2.8, 1.4, "argento", b=1)
        with ic.cosa(1, 6) as s:
            quadricorpo(s, 0, 0, 0.9, None)
        with ic.cosa(11, 2, rot=22) as s:     # il tubo e il cavo
            s.r(-1.6, -10, 3.4, 17, "argento", b=1.4), s.r(-2.2, -10.6, 4.6, 2.4, "rosso", b=1)
        with ic.cosa(0, 11) as s:
            s.r(-17, -5, 34, 11, "legno", b=1.6, t=0.4), s.r(-17, -1, 34, 1, MAT["legno"][1], s=0), s.r(-14, -5, 2.4, 11, "ferro", b=0.8, t=1), s.r(11.6, -5, 2.4, 11, "ferro", b=0.8, t=1), s.r(-7, -3.4, 14, 7, "carta", b=0.8), scritta(s, 0, 0.6, "KIT", c(LUCI, 3))
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-16, -14, 6), (-8, -17, 6), (0, -18, 5), (8, -17, 6), (16, -14, 6)], "nero", b=4, t=1.6)
        for v in (-1, 1):                     # i fulmini
            with ic.cosa(v * 13, 8, ombra=False, flip=v < 0) as s:
                s.p([(-1, -8), (5, -8), (2, -1.6), (6, -1.6), (-4, 10), (-0.6, 2), (-4.6, 2)], "giallo", b=1.2, t=1)
        with ic.cosa(0, 0, 1.06) as s:
            tuono(s, (0.9, 0.9), "granata", "oro", BIANCO)


def tbird_chiocciola(ic):
    """La lumaca che al posto del guscio ha il compressore: l'aria esce dalla bocca."""
    with ic.cosa(ombra=False) as s:           # la strada bagnata che si lascia dietro
        s.piena([(-20, 14), (-8, 12.4), (12, 13), (14, 15.4), (-8, 16.6), (-20, 16)], "acqua", b=1.4, t=1)
    with ic.cosa(0, 5) as s:                  # la lumaca
        s.piena([(-18, 9), (-10, 4), (0, 3), (8, 4), (11, -1), (13, -6), (17, -6.4), (18.6, -2), (17, 4), (13, 9)], "sabbia", b=3), s.l(-15, 8.4, 13, 8.4, 1, MAT["sabbia"][1], s=0)
        for x, a in ((12.6, -14.6), (18, -13)):
            s.l(15 + (x - 14) * 0.4, -5, x, a, 1.8, "sabbia"), s.e(x, a, 2.4, mat="bianco", b=1, t=0.8), s.d(x, a - 0.6, NERO, 1, 2)
        s.curva([(14, 1.6), (16, 2.4), (18, 0.6)], 1, MAT["sabbia"][0], s=0), s.e(13.4, -0.6, 1, mat=CORALLO, s=0)
    with ic.cosa(-2, -1, 0.94, flip=True) as s:
        compressore(s, "argento")
        s.a(0, 0, 9.6, -20, 150, 1.2, "oro", b=0, s=0)
    with ic.cosa(ombra=False) as s:           # il soffio
        for y in (-14.6, -11, -7.4):
            s.curva([(-20, y + 1.6), (-21.6, y + 0.6), (-24, y + 1.6)], 1.4, ACQUA)


def tbird_vette(ic):
    """Due posti contro due: alla Corvette ci piove dentro, la Thunderbird ha già alzato i vetri."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -3, 48, 30, c(ASFALTO, 5), s=0), s.r(-24, -3, 48, 1, c(ASFALTO, 9), s=0)
        for x in (-20, -8, 4, 16):
            s.r(x, 7, 6, 1, AMBRA, s=0)
    with ic.cosa(-5, 3, 0.8) as s:
        vette56(s, "blu", "bianco", pilota="mogano")
    with ic.cosa(ombra=False) as s:           # la nuvola, tutta per lei
        s.nuvola([(-13, -15, 4), (-7, -17, 5), (0, -16, 4.6), (4, -14, 3.4), (-9, -13, 4)], "nuvola", b=3.4)
        for x, y in ((-14, -9), (-10, -7), (-6, -10), (-1, -8), (3, -9), (-16, -4), (1, -4)):
            s.l(x, y, x - 1, y + 2, 1, ACQUA, s=0)
    with ic.cosa(2, 18, 0.96) as s:
        tbird(s, "corallo")
    with ic.cosa(12, -2, ombra=False) as s:   # il vetro che sale da solo
        s.p([(0, -5.4), (4.4, 0), (1.6, 0), (1.6, 5), (-1.6, 5), (-1.6, 0), (-4.4, 0)], "verde", b=1, t=1)


# ==================================================================================================== DODGE POLARA 500 1962

def faccina(s, x, y, umore="ride", pelle="pelle", capelli="mogano", k=1.0):
    """Uno del pubblico: ride, sta serio, resta a bocca aperta."""
    q = 4.6 * k
    s.e(x, y, q, mat=pelle, b=3), s.metti(s.M_e(x, y, q + 0.4) & (s.V < y - q * 0.5), capelli, 1.4, s=0)
    e = 1.8 * k
    if umore == "ride":
        for v in (-1, 1):
            s.d(x + v * e - 0.5, y - 1.4 * k, NERO), s.d(x + v * e - 1.5, y - 0.4 * k, NERO, 1, 1), s.d(x + v * e + 0.5, y - 0.4 * k, NERO, 1, 1)
        s.metti(s.M_e(x, y + 1 * k, 3 * k, 2.8 * k) & (s.V > y + 0.8 * k), NERO, s=0), s.r(x - 2 * k, y + 0.8 * k, 4 * k, 1, BIANCO, s=0)
    else:
        for v in (-1, 1):
            s.d(x + v * e - 0.5, y - 1 * k, NERO, 1, 2 if k > 0.8 else 1)
        if umore == "serio":
            s.r(x - 1.6, y + 2 * k, 3.4, 1, NERO, s=0)
        else:
            s.r(x - 1, y + 1.2 * k, 2, 2, NERO, s=0)


def anatra(s, mat="grigio", casco=False, storta=True, t=0.0):
    """Il testone dell'anatroccolo: un occhio più alto dell'altro, come i fari della Polara."""
    s.e(0, 0, 7.4, 7, mat, b=5, t=t)
    for x, a, b in ((-3.4, -7, -10), (0, -7.4, -11), (3, -7, -9.4)):
        if not casco:
            s.l(x * 0.6, a, x, b, 1.2, mat, t=t)
    if casco:
        s.metti(s.M_e(0, -0.6, 8, 8) & (s.V < -1.4), "bianco", 4, s=1, t=0.4), s.r(-8, -2.4, 16, 1.4, NERO, s=0), s.metti(s.M_e(0, -0.6, 8, 8) & (np.abs(s.U) < 1.6) & (s.V < -2.4), "rosso", 1, s=0)
    alto = -3 if storta and not casco else -1
    s.r(-5.6, alto - 0.6, 5.4, 5.4, MAT[mat][1], s=0), s.r(1, -0.6, 5.6, 4.4, MAT[mat][1], s=0)
    s.mappa(-5, alto, "WWWW/WWKK/WWKK/.WW.", {"W": BIANCO, "K": NERO}), s.mappa(1.6, 0, "WWWW/WWKW/WWWW", {"W": BIANCO, "K": NERO})
    s.piena([(-4, 3), (0, 1.8), (4.4, 3), (6, 5.4), (0, 6.6), (-6, 5)], "arancio", b=1.6), s.l(-4, 4.8, 4.4, 4.8, 1, MAT["arancio"][1], s=0)


def polara_quarto(ic, g):
    """L'anatroccolo: nello stagno, al volante col gomito fuori, col casco al semaforo, e poi cigno."""
    if g == 0:
        mare_(ic, 8)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, h, a in ((-16, 21, -1), (-13, 15, 1), (15, 23, 1), (18, 16, 2)):       # le canne
                s.curva([(x, 14), (x + a * 0.6, 14 - h * 0.6), (x + a, 14 - h)], 1.4, "bosco", t=0.8), s.l(x + a, 14 - h, x + a, 17.4 - h, 2.6, "mogano", b=1, t=0.8)
        with ic.cosa(-1, 4) as s:
            s.piena([(-12, 3), (-13, -3), (-9, -1), (-2, -2), (7, -2), (9, 3), (5, 8), (-7, 8)], "grigio", b=4), s.piena([(-7, 1), (0, 0), (3, 3), (-2, 6), (-7, 5)], "grigio", b=2, t=1)
        with ic.cosa(4, -5) as s:
            anatra(s, "grigio", t=0.8)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-15, 11, 28, 1, c(MARE, 11), s=0), s.r(-10, 13.4, 18, 1, c(MARE, 10), s=0)
    elif g == 1:
        with ic.cosa(0, 0, dentro=ic.dentro) as s:    # la fiancata da vicino: il finestrino, e la nervatura che cade
            s.r(-24, 0, 48, 24, "rosso", b=3), s.p([(-14, 0), (-7, -15), (24, -15), (24, 0)], "vetro", b=1, t=-1.4), s.via([(-24, 0), (-14, 0), (-6.4, -15), (24, -15)], 2.4, "argento", b=1.2), s.r(-24, -1, 48, 2.2, "argento", b=1)
            s.p([(-24, 13), (24, 3), (24, 7), (-24, 17)], "rosso", b=1.6, t=1.6, s=1), s.l(-24, 17, 24, 7, 1, MAT["rosso"][0], s=0), s.l(-24, 12, 24, 2, 1, MAT["argento"][5], s=0), s.l(-10.5, 1, -10.5, 18, 1, MAT["rosso"][0], s=0), s.r(-8, 3.4, 6, 1.8, "argento", b=0.8)
        with ic.cosa(14, -4, dentro=ic.dentro) as s:  # il volante
            s.metti(s.M_e(3, 1, 5, 10) & ~s.M_e(3, 1, 3, 8), "mogano", 1, t=1), s.l(3, 1, 12, 4, 2, "ferro", b=1, t=1)
        with ic.cosa(1, -7) as s:
            anatra(s, "grigio", t=0.8)
        with ic.cosa(-1, 1) as s:             # il gomito
            s.piena([(-9, -2), (-3, -4), (6, -2.6), (8, 0.6), (3, 3), (-5, 4), (-9.6, 2)], "grigio", b=2.4, t=1.2)
            for i in range(3):
                s.l(2 + i * 2, 1.4 - i * 0.6, 5 + i * 1.4, -0.4 - i * 0.4, 1, MAT["grigio"][1], s=0)
    elif g == 2:
        terra(ic)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for v in (-1, 1):                 # i due alberi di luci
                s.r(v * 16 - 1, -9, 2, 23, "ferro", b=1, t=1), s.r(v * 16 - 2.4, -15, 5, 16, "nero", b=1, t=0.6)
                for i, k in enumerate((AMBRA, AMBRA, AMBRA, VERDE_VIVO)):
                    s.d(v * 16 - 1, -13.4 + i * 3.6, k, 2, 2)
        with ic.cosa(0, -7, 0.92) as s:
            anatra(s, "nuvola", casco=True)
        with ic.cosa(0, 14, 0.98) as s:
            muso_polara(s, "rosso")
        with ic.cosa(0, 12) as s:             # la classe, sul paraurti
            s.r(-6.4, -4, 13, 8, "bianco", b=1, rad=1, t=0.8), scritta(s, 0.5, 0, "SS", c(LUCI, 3))
    else:
        mare_(ic, 8)
        with ic.cosa(-9, -5, ombra=False, dentro=ic.dentro) as s:     # la luna dietro le ali
            s.e(0, 0, 12.4, mat="osso", b=6), s.e(-7, -6, 2, mat=MAT["osso"][3], s=0), s.e(6, -8, 1.6, mat=MAT["osso"][3], s=0), s.e(-9, 2, 1.4, mat=MAT["osso"][3], s=0)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for i, w in enumerate((10, 7, 11, 5)):
                s.r(-6 - w, 10 + i * 2, w * 2, 1, MAT["osso"][4], s=0)
        with ic.cosa(-1, 3) as s:             # le ali alzate, il collo a esse
            s.p([(-16, 1), (-8, 1), (-8, 8), (-12, 6)], "nero", b=1.4, t=0.8), s.piena([(-12, 2), (-4, -2), (5, -1), (10, 3), (5, 8), (-8, 8)], "nero", b=4, t=0.8)
            for i in range(7):                # le penne, aperte a ventaglio
                a, q = 262 - i * 13, 13.4 + (0, 1.4, 2.4, 2.4, 1.6, 0.4, -1.4)[i]
                s.l(*giro(2, 3, 3, a), *giro(2, 3, q, a), 4.2, "nero", b=1.8, t=1.6 - i * 0.16)
            s.curva([(7, 4), (12, 0), (11, -5), (6, -9), (7, -14), (10.6, -15)], 4.6, "nero", b=2, t=1.4), s.e(11, -14.6, 3.2, 2.8, "nero", b=2, t=1.4), s.p([(13, -16.4), (19, -13), (13, -12)], "rosso", b=1.2, t=1), s.d(16, -14, BIANCO, 1, 2), s.d(11.4, -15.6, BIANCO)
        with ic.cosa(10, -16) as s:
            corona(s, 0, 1, 7, 6)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-17, 11, 28, 1, ACQUA, s=0), s.r(-12, 13.4, 20, 1, c(MARE, 10), s=0)


GENTE = (("pelle", "mogano"), ("pelle2", "nero"), ("pelle", "giallo"), ("pelle", "nero"), ("pelle2", "cuoio"), ("pelle", "rosso"), ("pelle", "grigio"), ("pelle2", "nero"), ("pelle", "legno"), ("pelle", "mogano"))


def polara_risate(ic, g):
    """La Polara e chi la guarda: in tre ridono, poi ride la tribuna, poi la tribuna tace, e alla fine il sorriso è suo."""
    if g == 0:
        for (x, y), (p, q) in zip(((-12, -7), (0, -10), (12, -7)), GENTE):
            with ic.cosa(x, y) as s:
                faccina(s, 0, 0, "ride", p, q, 1.14)
    elif g < 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:    # le gradinate
            for j in range(3):
                s.r(-21, -10 + j * 7, 42, 6, ("legno", "acciaio")[g - 1], b=1, t=-0.6)
        for i, (p, q) in enumerate(GENTE):
            j, n = divmod(i, 5)
            with ic.cosa(-16 + n * 8, -11 + j * 7.4, dentro=ic.dentro) as s:
                faccina(s, 0, 0, "ride" if g == 1 else ("serio", "oh")[i % 3 == 0], p, q, 0.8)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:    # i riflettori sono tutti per lei
            for v in (-1, 1):
                s.p([(v * 17 - 1, -17), (v * 17 + 1, -17), (v * 2 + 11, 14), (v * 2 - 11, 14)], c(CIELO, 6), s=0)
        with ic.cosa(0, -9) as s:
            alloro(s, 0, -1, 9.4, "oro", 35, 160)
        with ic.cosa(0, -9, 0.9) as s:
            s.p([(-5, -6), (5, -6), (4, 0), (1.4, 2.4), (-1.4, 2.4), (-4, 0)], "oro", b=2), s.r(-1, 2, 2, 3, "oro", b=1), s.r(-4, 4.6, 8, 2.4, "mogano", b=1, t=1), s.a(-5, -3.4, 2.4, 90, 270, 1.2, "oro"), s.a(5, -3.4, 2.4, 270, 90, 1.2, "oro")
    terra(ic)
    if g == 3:
        for i, (x, y) in enumerate(((-17, -11), (-13, -3), (-10, -14), (11, -13), (15, -5), (18, -12), (-18, 1), (17, 2), (-14, -8), (13, -9))):
            ic.pixel(x, y, (CORALLO, AMBRA, ACQUA, BIANCO)[i % 4]), ic.pixel(x + 1, y + i % 2, (CORALLO, AMBRA, ACQUA, BIANCO)[i % 4])
    with ic.cosa(0, 14, (1, 0.84, 0.94, 1.08)[g]) as s:
        muso_polara(s, "rosso" if g < 3 else "oro", ride=g == 3)


def polara_wedge(ic):
    """Il motore di fronte: i due quadricorpi sporgono di qua e di là, e i condotti si incrociano nel mezzo per andare alla testata opposta."""
    with ic.cosa(0, 2) as s:                  # il basamento, le due bancate, i coperchi neri
        s.p([(0, 0), (-9, -4), (-15, 4), (-8, 9), (-6.4, 15), (6.4, 15), (8, 9), (15, 4), (9, -4)], "rosso", b=2.4)
        for v in (-1, 1):
            s.p([(v * 8, -5), (v * 11, -7.4), (v * 19, 1), (v * 16, 4)], "nero", b=1.8, t=1)
            for i in range(3):
                s.d(v * (11 + i * 2.4) - 0.5, -4.4 + i * 2.4, MAT["argento"][5])
        s.e(0, 9.4, 4.8, mat="argento", b=1.6), s.e(0, 9.4, 2, mat="nero", b=1)
    for v, m in ((1, "acciaio"), (-1, "argento")):        # prima da destra a sinistra, poi da sinistra a destra, sopra
        with ic.cosa(0, 0) as s:
            for i in (1, 0):
                s.via([(v * 13, -8 + i * 3), (v * 7, -7 + i * 3.4), (v * -5, 0 + i * 3.6), (v * -8, 1.4 + i * 3.6)], 3.4, m, b=1.6, t=0.8 if v < 0 else 0.4)
    for v in (-1, 1):
        with ic.cosa(v * 12.4, -7) as s:
            s.r(-6.4, -1, 12.8, 4, "argento", b=1.2), quadricorpo(s, 0, -1, 0.92, "oro")

def polara_poker(ic):
    """La carta con la faccia della Polara, che non tradisce niente; dietro, la donna di cuori ha un'ala: è la Daytona. E le fiches sul tavolo."""
    PICCA = "..#../.###./#####/#####/..#../.###."
    with ic.cosa(10, -5, rot=17) as s:
        s.r(-11, -15, 22, 31, "bianco", b=1.4, rad=2, t=0.6), s.mappa(5, -12, "##.##/#####/.###./..#..", {"#": ROSSO})
    with ic.cosa(10, 1, 0.5, rot=17) as s:
        daytona(s, "arancio")
    with ic.cosa(-4, -1, rot=-5) as s:
        s.r(-15, -18, 30, 36, "bianco", b=1.4, rad=2, t=1), s.r(-12, -10, 24, 20, c(CIPRESSO, 4), s=1)
    with ic.cosa(-4, -1) as s:
        s.mappa(-13, -16, PICCA, {"#": NERO}), s.mappa(7, 11, "/".join(PICCA.split("/")[::-1]), {"#": NERO})
    with ic.cosa(-4, 7, 0.86, rot=-5) as s:
        muso_polara(s, "rosso")
    for x, y, n, m in ((11, 17, 3, "rosso"), (18, 16, 2, "blu")):
        with ic.cosa(x, y) as s:
            for i in range(n):
                s.e(0, -i * 2.4, 4.4, 2, m, b=1.2, t=0.4), s.d(-2.6, -i * 2.4 + 0.4, BIANCO, 1, 1), s.d(1.6, -i * 2.4 + 0.4, BIANCO, 1, 1)


# ==================================================================================================== CHEVROLET CAMARO SS 1967

def guanto(s, mat="bianco"):
    """Un guanto bianco, le dita a sinistra."""
    for i in range(4):
        s.l(-1, -4 + i * 2.8, -8 + abs(i - 1.4) * 0.9, -5 + i * 3.1, 3, mat, b=1.4, t=0.6)
    s.l(1, 4, -3, 9, 3.2, mat, b=1.4, t=0.4), s.piena([(-3, -5), (5, -5), (7, 0), (5, 6), (-3, 5.6)], mat, b=2.4, t=0.6), s.r(5, -4.4, 4, 9.4, mat, b=1.4, t=-0.4), s.r(8.4, -5, 8, 10.6, "nero", b=2, t=1)


def camaro_km(ic, g):
    """La Camaro tenuta come si deve: l'ago basso del rodaggio, la prima cera, il tagliando sul ponte, i guanti bianchi."""
    if g == 0:
        with ic.cosa(0, -3) as s:             # il contagiri: si sta nel verde
            s.metti(s.M_e(0, 0, 14.4) & (s.V < 1.4), "argento", 2), s.metti(s.M_e(0, 0, 12) & (s.V < 0), "nero", 0, t=0.4, s=0)
            for a0, a1, k in ((184, 236, VERDE_VIVO), (240, 298, AMBRA), (302, 356, ROSSO)):
                s.a(0, 0, 9.6, a0, a1, 2, k, s=0)
            s.l(0, 0, *giro(0, 0, 9, 212), 1.4, "bianco", t=1), s.e(0, 0, 2.2, mat="argento", b=1.4)
    if g == 2:                                # il ponte
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 13.4, 48, 10, c(ASFALTO, 5), s=0), s.r(-24, 13.4, 48, 1, c(ASFALTO, 9), s=0)
        with ic.cosa(-4, 0) as s:
            s.r(-2.4, 5, 5, 10, "argento", b=1.6), s.r(-14, 3, 28, 2.8, "giallo", b=1.2)
    elif g == 3:                              # il cuscino di velluto
        with ic.cosa(0, 13) as s:
            s.piena([(-20, 0), (-19, -4), (-10, -2.6), (0, -2), (10, -2.6), (19, -4), (20, 0), (19, 4), (0, 3.4), (-19, 4)], "viola", b=3, t=1), s.via([(-18, 1), (0, 1.6), (18, 1)], 1, "oro", s=0)
            for v in (-1, 1):
                s.e(v * 19.4, 0, 2, mat="oro", b=1.4)
    else:
        terra(ic)
    with ic.cosa((0, 0, -3, 0)[g], (14, 14, 4, 11)[g], (0.94, 0.96, 0.88, 0.94)[g]) as s:
        camaro(s) if g < 3 else muso_camaro(s)
    if g == 1:
        with ic.cosa(4, -5, rot=-24) as s:    # la mano col panno
            s.piena([(-9, 4), (-6, -3), (2, -4), (6, 1), (4, 7), (-4, 8)], "arancio", b=2.4, t=0.6)
        with ic.cosa(7, -9, rot=-34) as s:
            s.r(5, -4, 9, 8.4, "blu", b=2), s.piena([(-4, -4), (2, -4.6), (6, -3.6), (6, 3.6), (0, 4), (-4, 3)], "pelle", b=2.4)
            for i in range(3):
                s.l(-7, -2.4 + i * 2.6, -2, -2.6 + i * 2.6, 2.6, "pelle", b=1.2)
        with ic.cosa(-12, -8) as s:           # la scatola della cera
            s.e(0, 2, 6.4, 3, "rosso", b=1.4), s.e(0, 0, 6.4, 3, "argento", b=1.2), s.e(0, 0, 5, 2, "carta", b=1.4, t=0.8)
        luccica(ic, -14, 3, 2), luccica(ic, 15, 3, 2), luccica(ic, -5, 6, 1)
    if g == 2:
        with ic.cosa(-4, 11, ombra=False) as s:
            for x, y in ((9, -4), (9, 0)):
                s.piena([(x, y - 2), (x + 1.4, y + 0.6), (x, y + 1.6), (x - 1.4, y + 0.6)], "nero", b=1, t=1)
            s.r(5, 2, 8, 3, "ferro", b=1, t=1)
        with ic.cosa(13, 4, rot=7) as s:      # il foglio del tagliando, col timbro
            s.r(-7, -10, 14, 20, "carta", b=1.2, t=0.8), s.r(-7, -10, 14, 4, "blu", b=0.8)
            for i in range(3):
                s.r(-5, -3.6 + i * 2.6, 6, 1, MAT["carta"][1], s=0), s.d(3, -4 + i * 2.6, c(VERDE, 7), 2, 2)
            s.a(0, 6, 2.8, 0, 360, 1.4, ROSSO, s=0), s.d(-0.5, 5.5, ROSSO)
    if g == 3:
        with ic.cosa(9, -12, 0.84, rot=-18) as s:
            guanto(s)
        with ic.cosa(-11, -11, 0.72, rot=58) as s:
            chiave(s, 0, 0, "oro", "rosso")
        luccica(ic, -14, 1, 2), luccica(ic, 14, 0, 1)


def onda(s, y, passo, alto, col, da=-19, a=19, quadra=False):
    """La voce del motore, come la disegna l'oscilloscopio."""
    if quadra:
        p, x, su_ = [], da, 1
        while x < a:
            p += [(x, y - su_ * alto), (min(a, x + passo), y - su_ * alto)]
            x, su_ = x + passo, -su_
        s.via(p, 1.6, col)
    else:
        s.via([(da + i * passo / 2, y + (alto if i % 2 else -alto)) for i in range(int((a - da) / passo * 2) + 1)], 1.4, col)


def camaro_giri(ic, g):
    """La voce che sale: il rospo in gola, il bicchiere che si rompe, la gola spalancata, il 302 a fondo scala."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        if g == 0:
            onda(s, 11, 6, 3, AMBRA, quadra=True)
        elif g == 1:
            onda(s, 3, 5.4, 7, ACQUA, -20, 20)
        elif g == 2:
            for q, k in ((21, c(LUCI, 2)), (17.6, ROSSO), (14.2, AMBRA)):
                s.metti(s.M_e(0, 0, q, q * 0.84) & ~s.M_e(0, 0, q - 1.8, (q - 1.8) * 0.84), k, s=0)
        else:
            for x, w, h in ((-15, 11, 24), (15, 11, 25), (-6, 12, 33), (6, 12, 32)):
                fiamma(s, x, 15, w, h)
    if g == 0:
        with ic.cosa(-1, 5) as s:             # lo scarico cromato
            s.r(-20, -2, 30, 8, "argento", b=3), s.e(10, 2, 3.4, 4.8, "argento", b=1.4, t=1), s.e(10.6, 2, 2.2, 3.4, NERO, s=0)
        with ic.cosa(-3, -4) as s:            # il rospo
            for v in (-1, 1):
                s.piena([(v * 5, 6), (v * 12, 1), (v * 13, 5), (v * 9, 8), (v * 13.4, 9), (v * 5, 9)], "verde", b=2)
            s.piena([(-10, 5), (-9, -2), (-5, -6), (5, -6), (9, -2), (10, 5), (5, 9), (-5, 9)], "verde", b=4), s.piena([(-7, 2), (0, 0.6), (7, 2), (6, 7.6), (0, 9), (-6, 7.6)], "sabbia", b=4, t=0.4)
            for v in (-1, 1):
                s.e(v * 5.4, -6, 3.2, mat="verde", b=2, t=0.6), s.e(v * 5.4, -6.4, 2, mat=AMBRA, s=0), s.d(v * 5.4 - 1, -6.4, NERO, 2, 1)
            s.curva([(-8, -1), (-3, 0.8), (3, 0.8), (8, -1)], 1, MAT["verde"][0], s=0)
        with ic.cosa(-3, 4) as s:             # la sciarpa
            s.piena([(-8, -1.6), (0, 0.4), (8, -1.6), (8, 1.6), (0, 3.4), (-8, 1.6)], "rosso", b=1.4), s.p([(3, 2), (7, 1), (9, 8), (5, 9)], "rosso", b=1.2, t=0.6), s.l(4.6, 6, 8, 5.4, 1, BIANCO, s=0)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # il calice
            s.p([(-8, -14), (8, -14), (7, -3), (3, 2), (-3, 2), (-7, -3)], "vetro", b=2, t=1.6), s.p([(-6.6, -8), (6.6, -8), (6, -3), (2.6, 0.8), (-2.6, 0.8), (-6, -3)], "granata", b=2, t=1, s=0), s.r(-1, 1.6, 2, 10, "vetro", b=1, t=2), s.e(0, 12.4, 6.4, 2, "vetro", b=1.2, t=2), s.l(-6, -12.4, -5.4, -4, 1, BIANCO, s=0)
            s.via([(2, -14), (0, -10), (3, -7), (0, -3), (2, 1)], 1, BIANCO, s=0), s.via([(3, -7), (6.6, -9)], 1, BIANCO, s=0), s.togli(s.M_p([(4, -15), (9, -15), (8.4, -9.4), (5.4, -11.4)]))
        with ic.cosa(ombra=False) as s:       # le schegge
            for q in ([(9, -16), (13, -17), (11, -13)], [(13, -11), (17, -10), (14, -8)], [(9, -9), (12, -7), (9, -5)]):
                s.p(q, "vetro", b=1, t=2.4)
        with ic.cosa(-14, -8) as s:           # la nota
            s.e(-1.4, 5, 2.8, 2.2, "giallo", b=1.4), s.r(0.4, -7, 1.6, 12, "giallo", b=0.8), s.p([(1, -7), (6, -4), (5.4, -0.6), (2, -3.6)], "giallo", b=1)
    elif g == 2:
        with ic.cosa(0, 0) as s:              # la bocca spalancata, e in fondo la farfalla del carburatore
            s.piena([(-15, 0), (-8, -12), (-2.4, -13.4), (0, -12), (2.4, -13.4), (8, -12), (15, 0), (8, 12.4), (0, 14), (-8, 12.4)], "rosso", b=3, t=0.4), s.piena([(-11.4, 0), (-6, -8.6), (0, -9.4), (6, -8.6), (11.4, 0), (6, 9), (0, 10), (-6, 9)], NERO, s=1)
            s.p([(-7, -8), (7, -8), (6, -4.6), (-6, -4.6)], "bianco", b=1, t=0.8), s.d(-0.5, -8, MAT["bianco"][1], 1, 4), s.d(-3.5, -8, MAT["bianco"][1], 1, 3), s.d(2.5, -8, MAT["bianco"][1], 1, 3)
            s.metti(s.M_e(0, 10, 7.4, 4.4) & s.M_e(0, 0.4, 10, 9.4), "rosa", 3, s=0, t=0.4)
        with ic.cosa(0, 0.6) as s:
            s.e(0, 0, 5.4, mat="ottone", b=1.6, t=0.6), s.e(0, 0, 3.8, mat=c(ASFALTO, 1), s=0), s.r(-3.4, -0.6, 7, 1.4, "argento", b=0.6, s=0, t=1), s.d(-0.5, -0.5, NERO)
    else:
        with ic.cosa(0, 1) as s:              # il contagiri, con l'ago oltre la fine
            s.e(0, 0, 15, mat="argento", b=2.4), s.e(0, 0, 12.4, mat="nero", b=3, t=0.4)
            for i in range(9):
                a = 145 + i * 27.5
                s.l(*giro(0, 0, 11, a), *giro(0, 0, 8.4, a), 1.3, ROSSO if i > 5 else BIANCO, s=0)
            s.a(0, 0, 11.2, 305, 8, 1.4, ROSSO, s=0), s.r(-7.4, 3, 15, 8, NERO, s=1), s.t(0.5, 7, "302", AMBRA)
            s.l(0, 0, *giro(0, 0, 13.4, 14), 2, "arancio", t=1), s.e(0, 0, 2.8, mat="argento", b=1.4)


def camaro_indy(ic):
    """L'apripista: la Camaro bianca scoperta con le bandiere dietro, e la monoposto che le sta in coda."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -3, 48, 30, c(ASFALTO, 5), s=0), s.r(-24, -3, 48, 1, c(ASFALTO, 9), s=0)
        for x in (-20, -9, 2, 13):
            s.r(x, 5, 6, 1, BIANCO, s=0)
    with ic.cosa(ombra=False) as s:           # le bandiere della partenza
        bandiera(s, 3, -4, 15, 10, 17)
    with ic.cosa(-2, 3, 0.86) as s:           # la monoposto: un sigaro con le ruote scoperte
        s.piena([(-20, -5), (-14, -10), (-4, -9.6), (5, -8.4), (15, -6.8), (20, -4.4), (14, -2.6), (-15, -2.4)], "turchese", b=2.8), s.p([(-2, -9.4), (0, -13), (1.2, -12.6), (1.2, -9)], "vetro", b=0.8, t=2), s.e(-5.4, -11.4, 3.2, mat="bianco", b=2, t=0.4), s.r(-5, -12, 3.4, 1.6, NERO, s=0), s.r(-14, -8.4, 7, 1.4, "argento", b=0.8)
        s.e(4, -5.4, 3, mat=BIANCO, s=1), s.d(3.4, -7, NERO, 1, 3)
        for x in (-12.4, 12):
            gomma(s, x, -4, 5, "argento", "no")
    with ic.cosa(2, 20, 0.92) as s:
        for x, m in ((-19, "giallo"), (-14, "rosso")):        # le bandierine sul paraurti
            s.l(x + 1, -9, x, -17, 1.2, "argento"), s.p([(x, -17), (x - 6, -16), (x - 5, -12), (x + 0.6, -13)], m, b=1.2)
        camaro(s, "bianco", "blu", aperta=True)
        s.e(-1, -12.6, 2.6, mat="mogano", b=1.4), s.d(-1, -12.6, MAT["pelle"][4], 3, 2)


def camaro_mustang(ic):
    """La risposta: la Mustang chiede, l'orologio gira, la Camaro risponde."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 0, 48, 30, c(ASFALTO, 5), s=0), s.r(-24, 0, 48, 1, c(ASFALTO, 9), s=0)
        for x in (-20, -9, 2, 13):
            s.r(x, 8, 6, 1, AMBRA, s=0)
    with ic.cosa(-7, 6, 0.74) as s:
        mustang(s, "rosso", strisce=True)
    with ic.cosa(-10, -13) as s:              # la domanda
        s.r(-7, -6, 14, 11, "bianco", b=1.4, rad=2.4, t=0.8), s.p([(-1, 4), (4, 4), (4, 8.4)], "bianco", b=0.6, t=0.8, s=0), s.mappa(-2, -4, "###./...#/.##./..../.#..", {"#": c(LUCI, 3)})
    with ic.cosa(11, -9) as s:                # due giri e mezzo d'orologio
        s.e(0, 0, 8, mat="oro", b=1.6), s.e(0, 0, 6, mat="carta", b=1, t=1), s.l(0, 0, 0, -4.4, 1, NERO, s=0), s.l(0, 0, 0, 3.4, 1.4, NERO, s=0), s.metti(s.M_e(0, 0, 5) & (s.U > 0.6), c(LUCI, 13), s=0)
        for a in range(0, 360, 90):
            s.d(*[w - 0.5 for w in giro(0, 0, 5, a)], ROSSO)
    with ic.cosa(3, 19, 0.96) as s:
        camaro(s, "giallo")
    with ic.cosa(16, 3) as s:                 # la risposta
        s.e(0, 0, 4.6, 5, "giallo", b=1.4, t=0.8), s.d(-1, -3, NERO, 2, 4), s.d(-1, 2, NERO, 2, 1)


# ==================================================================================================== MERCURY COUGAR XR-7 1967

def cougar_salotto(ic, g):
    """L'abitacolo della Cougar: le luci di cortesia, la pelle col legno, le frecce che corrono in fila, la strada di notte con la radio accesa."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:    # i due coni di luce
            for v in (-1, 1):
                s.p([(v * 8 - 2.4, -8), (v * 8 + 2.4, -8), (v * 9 + 8, 18), (v * 9 - 8, 18)], c(PAGLIA, 7), s=0), s.p([(v * 8 - 1.4, -8), (v * 8 + 1.4, -8), (v * 9 + 4, 18), (v * 9 - 4, 18)], c(PAGLIA, 10), s=0)
        with ic.cosa(0, -12) as s:            # la mensola sul tetto, con le levette
            s.r(-17, -5, 34, 9, "nero", b=2, rad=2, t=1), s.r(-4, -3, 8, 5, "argento", b=1)
            for i in range(3):
                s.r(-2.6 + i * 2.1, -2, 1, 3, NERO, s=0)
            for v in (-1, 1):
                s.e(v * 10, 0, 4.4, 3, "argento", b=1), s.e(v * 10, 0.4, 3.2, 2.2, CREMA, s=0), s.d(v * 10 - 1, -0.6, BIANCO, 2, 1)
        for v in (-1, 1):                     # le due poltroncine
            with ic.cosa(v * 9, 9) as s:
                s.r(-3.4, -12, 6.8, 5, "cuoio", b=2, rad=1.4, t=1), s.r(-7, -7.4, 14, 13, "cuoio", b=2.6, rad=2.4, t=0.6), s.r(-7.4, 4, 14.8, 5, "cuoio", b=2, rad=2)
                for x in (-3, 0, 3):
                    s.r(x - 0.5, -5, 1, 8, MAT["cuoio"][2], s=0)
    elif g == 1:
        with ic.cosa(0, 0, dentro=ic.dentro) as s:    # la plancia di noce e gli strumenti tondi
            s.r(-24, -20, 48, 12, "cuoio", b=2, t=0.6), s.r(-24, -9, 48, 13, "legno", b=2, t=0.4)
            q = s.M_r(-24, -9, 48, 13)
            s.metti(q & (np.floor(s.V + np.sin(s.U * 0.34) * 1.4 + 40).astype(int) % 4 == 0), MAT["legno"][2], s=0)
            for x in (-14, -5, 5, 14):
                s.e(x, -2.6, 4, mat="argento", b=1), s.e(x, -2.6, 3, mat=NERO, s=0), s.l(x, -2.6, x + 1.6, -4.6, 1, CORALLO, s=0), s.d(x - 2.4, -3, BIANCO), s.d(x - 0.5, -5, BIANCO)
        with ic.cosa(0, 7) as s:              # il volante, corona di legno e tre razze forate
            for a in (180, 0, 90):
                s.l(0, 0, *giro(0, 0, 13, a), 3.4, "argento", b=1.2)
                for q in (7, 10):
                    s.d(*[w - 0.5 for w in giro(0, 0, q, a)], NERO)
            s.metti(s.M_e(0, 0, 15.4) & ~s.M_e(0, 0, 12.2), "mogano", 1.6, t=1.2)
            for a in (215, 325, 60, 120):
                s.e(*giro(0, 0, 13.8, a), 0.6, mat=MAT["ottone"][6], s=0)
            s.e(0, 0, 4.4, mat="nero", b=2, t=1), s.e(0, 0, 2.2, mat="argento", b=1)
    elif g == 2:
        terra(ic)
        for i, k in enumerate((MAT["rosso"][2], MAT["rosso"][3], CORALLO)):        # una, due, tre
            with ic.cosa(-9 + i * 9, -10) as s:
                s.p([(-4, -5.4), (0.4, -5.4), (5, 0), (0.4, 5.4), (-4, 5.4), (0.4, 0)], ("granata", "rosso", "arancio")[i], b=1.4, t=(0.6, 0.4, 1)[i])
        ic.alone(13, 6, 9)
        with ic.cosa(0, 14, 1.08) as s:
            coda_cougar(s, "petrolio", "nero", (1, 1, 1)), s.r(-15.8, -9.6, 13, 3.8, c(LUCI, 1), s=0)
            for x in (-14, -10, -6):
                s.r(x + 2.8, -10, 1.2, 4.6, "argento", b=0, s=0)
    else:
        with ic.cosa(0, 0, ombra=False, dentro=ic.dentro) as s:    # il parabrezza: la città in fondo alla strada
            s.r(-24, -20, 48, 24, c(VETRO, 2), s=0), s.e(10, -11, 4.6, mat="osso", b=3)
            for x, h in ((-19, 8), (-15, 12), (-11, 7), (-7, 10), (7, 9), (11, 6), (15, 11), (19, 8)):
                s.r(x - 2, 1 - h, 4, h + 2, "notte", b=1)
                for i in range(h // 3):
                    s.d(x - 1 + i % 2, 2.4 - h + i * 3, AMBRA if (x + i) % 3 else CORALLO)
            s.p([(-1, -2), (1, -2), (9, 6), (-9, 6)], c(ASFALTO, 5), s=0), s.r(-0.5, -1, 1, 2, AMBRA, s=0), s.r(-0.5, 2, 1, 3, AMBRA, s=0)
            for x, y in ((-14, -14), (-4, -13), (2, -16), (-18, -16), (17, -15)):
                s.d(x, y, AVORIO)
        with ic.cosa(0, 0, dentro=ic.dentro) as s:    # la plancia coi quadranti accesi, e la radio
            s.piena([(-26, 5), (-12, 2.6), (0, 3.4), (12, 2.6), (26, 5), (26, 26), (-26, 26)], "nero", b=3, t=0.6)
            for x in (-13.6, 13.6):
                s.e(x, 10, 5.4, mat="argento", b=1), s.e(x, 10, 4.2, mat=c(CIPRESSO, 3), s=0), s.a(x, 10, 3.2, 150, 390, 1.2, VERDE_VIVO, s=0), s.l(x, 10, *giro(x, 10, 3.4, 300), 1, CREMA, s=0)
            s.r(-7, 6, 14, 8, "argento", b=1, rad=1), s.r(-5.6, 7.4, 11.4, 3.2, AMBRA, s=0), s.r(1.4, 7.4, 1, 3.2, ROSSO, s=0), s.d(-4, 8.4, NERO), s.d(-1.6, 8.4, NERO), s.d(3.6, 8.4, NERO), s.e(-4.4, 12.4, 1, mat=NERO, s=0), s.e(4.6, 12.4, 1, mat=NERO, s=0)
        for x, y, m in ((-5, -5, "turchese"), (4, -8, "rosa")):
            with ic.cosa(x, y) as s:          # le note del programma
                s.e(-1, 4, 2.2, 1.8, m, b=1.2, t=1), s.r(0.4, -4, 1.2, 8, m, b=0.6, t=1), s.p([(1, -4), (4.4, -2), (4, 0.4), (1.4, -1.6)], m, b=0.6, t=1)


def muso_puma(s, mat="sabbia", dorme=False, soffia=False):
    """La testa del puma, di fronte."""
    for v in (-1, 1):
        s.e(v * 5.6, -5.6, 2.8, mat=mat, b=1.6), s.e(v * 5.6, -5.4, 1.4, mat=MAT["mogano"][3], s=0)
    s.piena([(-7.4, -1), (-5.4, -6.4), (0, -7.4), (5.4, -6.4), (7.4, -1), (5, 4), (0, 6), (-5, 4)], mat, b=4)
    s.piena([(-4, 1.4), (0, 0), (4, 1.4), (3.4, 4.4), (0, 5.6), (-3.4, 4.4)], "carta", b=1, t=1.4, s=0)
    for v in (-1, 1):
        if dorme:
            s.via([(v * 5, -1.4), (v * 3.4, -0.6), (v * 2, -1.4)], 1, NERO, s=0)
        else:
            s.r(v * 3.4 - 1.4, -2.6, 3, 2, VERDE_VIVO, s=0), s.d(v * 3.4 - 0.5, -2.6, NERO, 1, 2), s.l(v * 1.4, -2.4, v * 5.4, -4.4, 1.2, MAT[mat][1], s=0)
        s.d(v * 4 - 0.5, 2, MAT["mogano"][2])
    s.p([(-2, -0.4), (2, -0.4), (0, 2)], "mogano", b=0.8, s=0), s.d(-0.5, 2, MAT["mogano"][2], 1, 1), s.r(-1.6, 3.2, 3.4, 1, MAT["mogano"][2], s=0)


def puma_salto(s, mat="sabbia"):
    """Il puma nel salto, di profilo, verso destra: zampe avanti, coda lunga."""
    s.curva([(-11, -1), (-17, -4), (-20, -1), (-22, 4)], 2.6, mat, b=1.2, t=-0.4), s.e(-22, 4, 1.7, mat="mogano", b=1)
    s.piena([(-8, 0), (-13, 4), (-18, 9), (-20, 9), (-19, 11), (-15, 11), (-9, 7), (-5, 4)], mat, b=1.8, t=-0.8), s.piena([(7, 1), (13, 4), (18, 5), (19.4, 6.6), (17, 7.6), (11, 7), (5, 5)], mat, b=1.8, t=-0.8)
    s.piena([(-12, -2), (-6, -5), (2, -4), (8, -6), (12, -4), (10, 2), (3, 4), (-4, 3), (-10, 5), (-14, 3)], mat, b=3.4)
    s.piena([(-12, 0), (-7, 1), (-9, 6), (-13, 10), (-15, 14), (-18, 14), (-16, 9)], mat, b=2), s.piena([(6, -2), (12, 0), (18, 0), (20.6, 1.4), (19, 3), (12, 3.4), (5, 2)], mat, b=2), s.piena([(-3, 3), (4, 3.4), (8, 2), (3, 5), (-2, 4.4)], "carta", b=1, s=0, t=0.6)
    s.p([(8, -9), (8.6, -12.4), (11, -10)], mat, b=1, t=-0.6), s.piena([(6, -5), (8, -10), (13, -10.4), (17, -7), (18, -4.6), (15, -3), (9, -2)], mat, b=2.6, t=0.4), s.p([(11, -10), (12, -12.6), (14, -9.6)], mat, b=1)
    s.piena([(14, -6), (18, -6), (18.4, -4), (15, -2.8)], "carta", b=1, s=0, t=0.8), s.d(17.4, -6.6, NERO, 2, 1), s.d(13, -8, VERDE_VIVO, 2, 1), s.d(14, -8, NERO)


def cougar_quarto(ic, g):
    """Il puma: acciambellato che fa le fusa, l'unghiata sulla lamiera, gli occhi nell'erba, il salto sopra la strada."""
    if g == 0:
        with ic.cosa(0, 10) as s:             # il cuscino
            s.piena([(-19, 0), (-17, -4), (0, -3), (17, -4), (19, 0), (17, 5), (0, 5.4), (-17, 5)], "turchese", b=3, t=0.4)
        with ic.cosa(0, 5) as s:
            s.piena([(-15, 4), (-14, -4), (-7, -9), (3, -9), (12, -5), (15, 2), (11, 6), (-9, 7)], "sabbia", b=6), s.curva([(3, -5), (9, -1), (8, 4)], 1, MAT["sabbia"][1], s=0)
            s.curva([(13, 3), (8, 7), (-2, 8), (-10, 6.4)], 3.4, "sabbia", b=1.6, t=0.6), s.e(-11, 6, 2, mat="mogano", b=1.2)
        with ic.cosa(-6, 4, 0.94) as s:
            muso_puma(s, dorme=True)
        with ic.cosa(ombra=False) as s:       # le fusa
            for i, (x, y) in enumerate(((1, -9), (7, -12), (13, -14))):
                scritta(s, x, y, "R", (AMBRA, CORALLO, ACQUA)[i])
    elif g == 1:
        with ic.cosa(0, 2, dentro=ic.dentro) as s:    # la lamiera, coi quattro strappi
            s.r(-21, -22, 42, 42, "blu", b=3, t=0.6)
            for i in range(4):
                x = -13 + i * 7
                s.piena([(x + 5, -11), (x + 6.4, -8), (x + 3.4, 4), (x - 1, 14), (x - 2, 13), (x + 1, 3), (x + 3.4, -8)], NERO, s=0), s.via([(x + 5.6, -11), (x + 6.8, -8), (x + 4, 4), (x - 0.6, 14)], 1, BIANCO, s=0), s.via([(x + 4.4, -10), (x + 2.6, -6), (x + 0.4, 3), (x - 2.4, 12)], 1, MAT["blu"][6], s=0)
        with ic.cosa(8, -9, rot=22) as s:     # la zampa
            s.r(-6, -14, 12, 12, "sabbia", b=3), s.piena([(-8, -1), (-7, -6), (0, -8), (7, -6), (8, -1), (6, 4), (-6, 4)], "sabbia", b=3, t=0.4)
            for x in (-5.4, -1.8, 1.8, 5.4):
                s.e(x, 3.4, 2.3, 2.8, "sabbia", b=1.6, t=0.6), s.p([(x - 1.1, 5), (x + 1.1, 5), (x, 10)], "bianco", b=0.8, t=1)
    elif g == 2:
        with ic.cosa(9, -10, ombra=False, dentro=ic.dentro) as s:
            s.e(0, 0, 4.6, mat="osso", b=3), s.togli(s.M_e(-2.6, -1.4, 4))
        with ic.cosa(0, 5, dentro=ic.dentro) as s:    # le spalle basse, la schiena che monta dietro
            s.piena([(-20, 12), (-18, 0), (-12, -5), (-5, -3), (0, 0), (8, 2), (12, 8), (12, 13)], "sabbia", b=5, t=-1), s.curva([(-15, -2), (-19, -8), (-14, -13), (-10, -11)], 2.6, "sabbia", b=1.2, t=-0.8), s.e(-9.6, -11, 1.8, mat="mogano", b=1)
        with ic.cosa(4, 5, 1.16) as s:
            muso_puma(s)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # l'erba alta davanti
            for i, x in enumerate(range(-21, 22, 3)):
                h = 7 + (i * 5) % 7
                s.p([(x - 1.6, 18), (x + 1.6, 18), (x + ((i * 7) % 5 - 2) * 0.9, 18 - h)], "bosco" if i % 2 else "verde", b=1)
    else:
        terra(ic)
        with ic.cosa(-3, -4, ombra=False, dentro=ic.dentro) as s:     # la luna
            s.e(0, 0, 12.4, mat="osso", b=6), s.e(-5, -5, 2.4, mat=MAT["osso"][3], s=0), s.e(6, 4, 2, mat=MAT["osso"][3], s=0), s.e(-7, 4, 1.4, mat=MAT["osso"][3], s=0)
        with ic.cosa(1, -4, 0.98, rot=-12) as s:
            puma_salto(s)
        with ic.cosa(2, 16, 0.66) as s:       # sotto passa lei
            cougar(s, "granata")


def cougar_transam(ic):
    """In cordolo: la Cougar col numero davanti, la Camaro dietro, e la tabella del '67."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -1, 48, 30, c(ASFALTO, 5), s=0), s.r(-24, -3, 48, 3, "bianco", b=0, s=0)
        s.metti(s.M_r(-24, -3, 48, 3) & (np.floor((s.U + 60) / 5).astype(int) % 2 == 0), ROSSO, s=0)
    with ic.cosa(4, -12) as s:                # la tabella dei box
        s.r(-1, 5, 2, 7, "legno", b=1), s.r(-9, -7, 18, 13.4, "legno", b=1.2, rad=1), s.r(-7.6, -5.6, 15.2, 10.6, c(CIPRESSO, 2), s=0), s.t(0.5, -0.2, "67", BIANCO, 2)
    with ic.cosa(-7, 7, 0.78) as s:
        camaro(s, "giallo")
    with ic.cosa(3, 19, 0.94) as s:
        cougar(s, "blu", "bianco", numero="1")
    with ic.cosa(ombra=False) as s:
        for x, y, w in ((-22, 12, 4), (-21, 15, 3)):
            s.r(x, y, w, 1, BIANCO, s=0)


def cougar_shelby(ic):
    """La fotografia di famiglia: stesso telaio, la Cougar coi suoi pettini e la cugina con le strisce sul cofano."""
    with ic.cosa(0, 0) as s:                  # la cornice d'argento sul comò
        s.a(0, -16, 3, 180, 360, 1.4, "ottone"), s.r(-20, -16, 40, 31, "mogano", b=2.6, rad=1.4, t=1), s.r(-17, -13, 34, 25, "oro", b=1), s.r(-16, -12, 32, 23, c(CIELO, 7), s=1), s.r(-16, 3, 32, 8, c(VERDE, 5), s=0), s.e(0, -5, 9, mat=c(CIELO, 10), s=0)
    with ic.cosa(7, 4, 0.72) as s:            # la cugina, un passo indietro
        muso_gt(s, "blu")
        for v in (-1, 1):
            s.p([(v * 1, -19), (v * 3.4, -19), (v * 3.4, -17.4), (v * 1, -17.4)], BIANCO, s=0), s.p([(v * 0.8, -12.9), (v * 4.2, -12.9), (v * 5, -9.6), (v * 0.8, -9.6)], BIANCO, s=0)
    with ic.cosa(-6.4, 10, 0.74) as s:
        muso_cougar(s, "granata")
    with ic.cosa(0, 15) as s:                 # la targhetta, col cuore di famiglia
        s.r(-9, -3, 18, 6, "oro", b=1.2, rad=1), s.mappa(-2.5, -1.5, "##.##/#####/.###./..#..", {"#": ROSSO}), s.r(-7, -0.5, 3, 1, MAT["oro"][0], s=0), s.r(4, -0.5, 3, 1, MAT["oro"][0], s=0)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("ralph", "eddie", "bill", "charlie", "lawrence", "johnny",
           "monterey_km", "monterey_kustom", "monterey_plexiglas", "monterey_rocket", "fairlane_viale", "fairlane_quarto", "fairlane_mignolo", "fairlane_sorpasso",
           "tbird_volo", "tbird_quarto", "tbird_chiocciola", "tbird_vette", "polara_quarto", "polara_risate", "polara_wedge", "polara_poker",
           "camaro_km", "camaro_giri", "camaro_indy", "camaro_mustang", "cougar_salotto", "cougar_quarto", "cougar_transam", "cougar_shelby")
