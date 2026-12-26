#!/usr/bin/env python3
"""Le icone degli obiettivi della settima ondata, l'ultima delle auto di Street Rod: quattro rivali (Hank, Otis, Spike, George) e quattro auto (Chevrolet Master 85 '40, Oldsmobile Super 88 '52,
Plymouth Valiant V-100 '63, Chevrolet Special De Luxe Cabriolet '40).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CREMA, LUCI, MARE, MAT, NERO, PAGLIA, ROSSO, VERDE_VIVO, bandiera, c, corona, fiamma, giro, luccica, moneta, palma, pistone, scacchi, sole, terra)
from traguardi_ondata2 import giu, gomma, rocket, scia, styleline
from traguardi_ondata3 import cofano, quadricorpo
from traguardi_ondata5 import finestre
from traguardi_ondata6 import LETTERE, bombola, contagiri, sei_cilindri, v8, valigia

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"commesso_km": ("salotto", "notte", "marche", "alba"), "commesso_quarto": ("marche", "ovale", "prato", "notte"), "fusto_cavalli": ("marche", "prato", "salotto", "notte"),
                              "fusto_velocita": ("salotto", "marche", "sale", "alba"), "tascabile_km": ("ovale", "alba", "marche", "prato"), "tascabile_giri": ("marche", "salotto", "ovale", "fuoco"),
                              "lungomare_km": ("alba", "mare", "alba", "mare"), "lungomare_stile": ("marche", "notte", "salotto", "alba")}.items() for g, q in enumerate(v)}

LETTERE = {**LETTERE, "8": "### #.# ### #.# ###".split(), "S": ".## #.. .#. ..# ##.".split(), "U": "#.# #.# #.# #.# ###".split(), "P": "##. #.# ##. #.. #..".split(), "E": "### #.. ##. #.. ###".split(), "R": "##. #.# ##. #.# #.#".split()}


def scritta(s, x, y, testo, col=AVORIO):
    """x, y è il centro; lettere 3 × 5."""
    g = [LETTERE[v] for v in testo]
    u = x - (sum(len(q[0]) + 1 for q in g) - 1) / 2
    for q in g:
        s.mappa(round(u), y - 2.5, q, {"#": col})
        u += len(q[0]) + 1


# ==================================================================================================== LE QUATTRO SAGOME

def coupe40(s, mat="bosco", aperta=False, tela="sabbia", pilota=None):
    """La Chevrolet del '40: il cofano lungo a coccodrillo, i fari annegati nei parafanghi. Da coupé ha il tetto corto e il baule che non finisce più; da cabriolet non ha il tetto."""
    if aperta:
        s.p([(4.6, -12), (2.6, -17.4), (4, -17.6), (7, -12)], "argento", b=0.8)
        if pilota:
            s.e(-1.6, -15, 2.4, mat="pelle2", b=2), s.a(-1.8, -15.6, 2.2, 170, 350, 2, pilota)
        s.piena([(-13, -11), (-13.6, -14), (-9, -14.8), (-6, -13), (-6, -11)], tela, b=2)
    else:
        s.piena([(-10.6, -11), (-9, -16.4), (-5, -19), (0, -19), (4.4, -16.6), (7, -11)], mat, b=3)
        finestre(s, [(-7.6, -12), (-6.4, -15.8), (-3.8, -16.8), (-3.8, -12)], [(-2.4, -12), (-2.4, -17), (0.6, -16.8), (3.2, -15), (4.8, -12)])
    s.piena([(-20, -5), (-19, -9.6), (-14, -11.6), (-6, -12), (6, -12.4), (15.4, -12.6), (18.6, -10), (19, -4), (0, -3.4)], mat, b=2.8)
    s.l(-3, -11, -3, -4.6, 1, giu(mat), s=0), s.l(6, -11.6, 6, -5, 1, giu(mat), s=0), s.via([(-17, -9.6), (17, -10.4)], 1, "argento", s=0, t=1)
    for y in (-8.8, -7, -5.2):          # la calandra a listelli
        s.l(17.4, y, 20, y + 0.2, 1, "argento", s=0, t=1)
    s.piena([(-21.6, -2.8), (-20, -7.6), (-14.4, -9.4), (-9, -6.8), (-7.4, -2.8)], mat, b=2.4, t=0.7), s.piena([(5, -2.8), (7.6, -7.6), (12.8, -9.6), (17.6, -8), (19.4, -3)], mat, b=2.4, t=0.7)
    s.r(-8, -4, 14, 1.8, "gomma", b=1), s.e(16.6, -9.4, 1.8, mat="argento", b=1), s.d(16.4, -9.8, CREMA, 2, 1), s.d(-20.6, -7.4, ROSSO, 1, 2), s.r(17.6, -4, 4.6, 1.8, "argento", b=1), s.r(-23, -4, 4, 1.8, "argento", b=1)
    gomma(s, -14, -3.6, 4), gomma(s, 12.6, -3.6, 4)


def super88(s, mat="verde", tetto="bosco", carico=False):
    """La Super 88 del '52: la gobba del parafango dietro, la lancia cromata che la attraversa, il lunotto in tre pezzi, il mappamondo sul muso."""
    s.piena([(-12, -11), (-9.4, -15.8), (-4, -18), (3, -17.8), (7, -14.8), (9, -11)], tetto, b=2.6)
    finestre(s, [(-8.8, -11.8), (-7, -15), (-3.4, -16.2), (-3.4, -11.8)], [(-2, -11.8), (-2, -16.3), (2.6, -16), (5, -14), (6.6, -11.8)])
    s.piena([(-22, -7), (-21, -10.6), (-15, -12), (-5, -11.6), (9, -12), (18, -11.8), (21, -9.6), (21.4, -5), (20, -2.8), (0, -2.6), (-20, -2.8), (-22.4, -5)], mat, b=2.6)
    s.piena([(-21, -4), (-20, -9.6), (-14, -11), (-8, -9), (-6, -4)], mat, b=2.4, t=0.6), s.via([(-20, -7.4), (-6, -6.6), (13, -6.2)], 1.2, "argento", s=0, t=1.4), s.l(-1.6, -11, -1.6, -4, 1, giu(mat), s=0)
    s.p([(10, -13.6), (16, -13.4), (18.6, -12.4), (16, -11.8), (10, -12.2)], "argento", b=1), s.e(19.2, -9, 2, mat="argento", b=1), s.d(19, -9.4, CREMA, 2, 1), s.p([(-22.4, -9.6), (-20.4, -9.6), (-20.4, -6.4), (-22.2, -6.4)], "rosso", b=1)
    s.r(17.6, -5, 5.8, 2.4, "argento", b=1.2), s.r(-24, -5, 5, 2.4, "argento", b=1.2)
    if carico:
        s.r(-17, -17.4, 6, 6, "acciaio", b=1.4), s.l(-17, -14.4, -11, -14.4, 1, MAT["acciaio"][1], s=0)
    gomma(s, -13.4, -3.8, 4.1), gomma(s, 13, -3.8, 4.1)


def v100(s, mat="bianco", fascia=None):
    """La V-100 del '63: raddrizzata, il cofano lungo e piatto, la coda tronca, una riga cromata sottile e basta."""
    s.p([(-11, -10), (-8, -15.6), (3.4, -15.8), (8.6, -10)], mat, b=2)
    finestre(s, [(-8.4, -10.6), (-6.4, -14.2), (-3, -14.2), (-3, -10.6)], [(-1.8, -10.6), (-1.8, -14.2), (2.8, -14.4), (6, -10.6)])
    s.p([(-20, -10), (-14, -10.8), (9, -10.8), (19.4, -10.4), (20.4, -8), (19.6, -3), (-19.4, -3), (-20.8, -6)], mat, b=2.2)
    if fascia:
        s.p([(-20, -8), (20, -8), (20, -5.4), (-20, -5.4)], fascia, b=1, s=0)
    s.via([(-19.6, -8.4), (19, -8.4)], 1, "argento", s=0, t=-0.6), s.l(-2.4, -10.6, -2.4, -4, 1, giu(mat), s=0)
    s.e(18.4, -7, 2, mat="argento", b=1), s.d(18, -7.4, CREMA, 2, 1), s.e(-19.4, -7, 1.4, mat="rosso", b=1), s.r(16.6, -4.2, 5, 1.6, "argento", b=1), s.r(-21.6, -4.2, 5, 1.6, "argento", b=1)
    gomma(s, -12, -3.4, 3.9, fascia=None), gomma(s, 12.4, -3.4, 3.9, fascia=None)


# ==================================================================================================== I RIVALI

def hank(ic, g):
    """Il mestiere di chi suona ai campanelli: il piede nella porta, l'apparecchio, il sacco che scoppia, e l'ora."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 23, 48, "turchese", b=2), s.r(-19, -15, 13, 13, "turchese", b=1.4, t=-1.4), s.r(-19, 1, 13, 10, "turchese", b=1.4, t=-1.4), s.r(-1, -24, 5, 48, NERO, s=0), s.e(-3.6, 0, 1.6, mat="oro", b=1)
        with ic.cosa(3, 10) as s:             # la scarpa bicolore, dentro di un palmo
            s.p([(3, -24), (14, -24), (13, -6), (4, -6)], "ottone", b=2.4), s.r(4, -8, 9.4, 3, "rosso", b=1)
            s.piena([(13.6, -6), (4, -6), (-4, -2), (-13, 1), (-15, 5), (14, 5)], "mogano", b=2.4, t=1), s.piena([(3, -5), (-5, -1), (-1, 3.4), (6, 3)], "bianco", b=1.4), s.r(-15, 4.6, 29, 2, NERO, s=0), s.r(8, 5, 6, 3, NERO, s=0)
        with ic.cosa(ombra=False) as s:
            s.via([(-11, 3), (-14, 0)], 1.2, "giallo"), s.via([(-7, 0), (-8, -4)], 1.2, "giallo")
    elif g == 1:
        with ic.cosa(1, 0) as s:              # l'aspirapolvere, di tre quarti
            s.l(-3, 4, -11, -17, 2, "argento"), s.l(-12.6, -17, -8, -19, 3, "nero")
            s.piena([(-10, -11), (-4, -11), (4, -2), (6, 7), (-3, 8), (-6, 0)], "blu", b=3), s.l(-7, -9, 1, 6, 1, MAT["blu"][5], s=0), s.r(-4.4, -2, 6, 5, "rosso", b=1)
            s.piena([(-9, 14), (-7, 8), (3, 5.6), (11, 8), (14, 14)], "argento", b=3), s.r(-10, 13, 25, 3, "nero", b=1), s.e(8.6, 10.4, 1.8, mat=CREMA, s=0)
        luccica(ic, 13, 6, 2, AMBRA)
        for x, y in ((14, 15), (17, 13), (16, 10)):
            ic.pixel(x, y, AVORIO)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # la nuvola di polvere di tutto l'isolato
            s.nuvola([(-12, -8, 6), (-4, -13, 6), (7, -13, 6), (14, -6, 5.6), (13, 5, 5), (-14, 4, 5)], "sabbia", b=4)
        with ic.cosa(0, 4) as s:
            s.piena([(-8, -9), (-10, 2), (-7, 12), (7, 12), (10, 2), (8, -9), (4, -5), (1, -11), (-2, -5), (-5, -10)], "blu", b=4), s.r(-3.4, 12, 7, 3, "argento", b=1), s.r(-5, 0, 10, 6, "rosso", b=1.2), s.d(-3, 2, BIANCO, 6, 1), s.d(-3, 4, BIANCO, 4, 1)
        for x, y in ((-6, -15), (2, -18), (9, -17), (-16, -2), (17, 1), (-1, -11)):
            ic.pixel(x, y, c(PAGLIA, 4))
    else:
        with ic.cosa(0, 2) as s:              # la sveglia che suona da un pezzo
            s.l(-8, 11, -11, 16, 3, "rosso"), s.l(8, 11, 11, 16, 3, "rosso"), s.e(-9, -13, 5.4, mat="ottone", b=3), s.e(9, -13, 5.4, mat="ottone", b=3), s.l(0, -13, 0, -17, 2, "argento"), s.r(-3, -19, 6, 3, "argento", b=1)
            s.e(0, 0, 14, mat="rosso", b=2.4), s.e(0, 0, 11, mat=c(PAGLIA, 15), s=0)
            for i in range(12):
                x, y = giro(0, 0, 9, i * 30)
                s.d(x - 0.5, y - 0.5, NERO)
            s.l(0, 0, -5, 3, 1.8, NERO, s=0), s.l(0, 0, 0, -8, 1.4, NERO, s=0), s.e(0, 0, 1.6, mat="rosso", b=1)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.a(v * 9, -11, 9, *((190, 250) if v < 0 else (290, 350)), 1.2, "giallo")


def boccale(s, x=0, y=0, k=1.0, vuoto=False):
    """Vetro spesso, birra, schiuma: alto 22, largo 16."""
    s.a(x + 9 * k, y + 1 * k, 5.4 * k, 275, 85, 3 * k, "vetro"), s.r(x - 8 * k, y - 9 * k, 16 * k, 20 * k, "vetro", b=1.6)
    if not vuoto:
        s.r(x - 6.4 * k, y - 7 * k, 12.8 * k, 16.4 * k, "arancio", b=2, s=0, t=0.8)
        s.nuvola([(x - 6 * k, y - 9 * k, 3.6 * k), (x, y - 10.4 * k, 4.4 * k), (x + 6 * k, y - 9 * k, 3.6 * k), (x - 6.6 * k, y - 5.6 * k, 2 * k)], "bianco", b=2.4)
    for q in (-3.4, 0.4, 4.2):
        s.l(x + q * k, y - 3 * k, x + q * k, y + 8 * k, 1, MAT["vetro" if vuoto else "arancio"][5], s=0)


def fusto(s, x=0, y=0, k=1.0, mat="acciaio"):
    """Il fusto da birra, in piedi."""
    s.piena([(x - 9 * k, y - 11 * k), (x + 9 * k, y - 11 * k), (x + 11 * k, y), (x + 9 * k, y + 11 * k), (x - 9 * k, y + 11 * k), (x - 11 * k, y)], mat, b=4 * k)
    for q in (-6.4, 6.4):
        s.r(x - 11 * k, y + q * k - 1, 22 * k, 2, "rosso", b=1)
    s.e(x, y - 11.4 * k, 8.4 * k, 2.4 * k, mat, b=1.4, t=1), s.e(x, y - 11.6 * k, 2 * k, 1.2, "ottone", b=1)


def otis(ic, g):
    """La birreria: il fusto, il boccale, il giro per tutti, e la campana dell'ultima ordinazione."""
    if g == 0:
        with ic.cosa(0, 1, rot=-12) as s:
            fusto(s, k=1.15)
            s.e(0, 0, 4.6, mat="carta", b=1), s.p([(0, -3), (1, -1), (3, -1), (1.4, 0.6), (2, 3), (0, 1.6), (-2, 3), (-1.4, 0.6), (-3, -1), (-1, -1)], ROSSO, s=0)
    elif g == 1:
        with ic.cosa(-1, 3) as s:
            boccale(s, k=1.25)
        for x, y in ((-3, 2), (2, 6), (-5, 9), (1, 12)):
            ic.pixel(x, y, CREMA)
    elif g == 2:
        with ic.cosa(0, -5) as s:
            boccale(s, 1, 0, 0.86)
        for x in (-11, 10):
            with ic.cosa(x, 2) as s:
                boccale(s, 0, 0, 0.8)
        with ic.cosa(0, 13) as s:             # il vassoio
            s.e(0, 0, 19, 3.6, "argento", b=1.6), s.e(0, -0.8, 16, 2, MAT["argento"][2], s=0)
    else:
        with ic.cosa(0, 1, rot=14) as s:
            s.a(0, -14, 3.6, 0, 360, 2, "ferro"), s.e(0, 13, 3.4, mat="ferro", b=2), s.piena([(-4, -12), (4, -12), (8, -4), (9.6, 6), (14, 11), (-14, 11), (-9.6, 6), (-8, -4)], "oro", b=4), s.r(-14, 9.6, 28, 2.6, "oro", b=1.2), s.via([(-9, 5), (9, 5)], 1, MAT["oro"][1], s=0)
            s.l(-4, -8, -6.4, 4, 1.4, MAT["oro"][6], s=0)
        with ic.cosa(ombra=False) as s:
            for v, a0, a1 in ((1, 200, 240), (1, -30, 10)):
                s.a(0, 2, 18, a0, a1, 1.4, "giallo"), s.a(0, 2, 21, a0 + 6, a1 - 6, 1.2, "giallo")


def piatti(s, n, y=12, w=15, mat="bianco"):
    for i in range(n):
        s.e(((i * 5) % 3 - 1) * 0.8, y - i * 3.2, w, 2.8, mat, b=1.4), s.e(((i * 5) % 3 - 1) * 0.8, y - i * 3.2 - 0.6, w * 0.74, 1.3, MAT["turchese"][3], s=0), s.e(((i * 5) % 3 - 1) * 0.8, y - i * 3.2 - 0.6, w * 0.62, 0.9, MAT[mat][5], s=0)


def spike(ic, g):
    """Il lavello: i guanti, la pila, i cocci, e le forbici del cuoco davanti al ciuffo."""
    if g == 0:
        for x, r, f in ((-6, -14, False), (7, 12, True)):
            with ic.cosa(x, 1, rot=r, flip=f) as s:
                for i, (q, h) in enumerate(((-5, 10), (-1.6, 13), (1.8, 13), (5.2, 10))):
                    s.l(q, -2, q * 1.1, -h, 3.4, "giallo")
                s.l(5, 4, 10, -2, 3.6, "giallo"), s.piena([(-7, -4), (7, -4), (7, 6), (5, 14), (-5, 14), (-7, 6)], "giallo", b=3), s.r(-6, 12, 12, 3.4, "arancio", b=1.2)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-9, 14, 3.4), (-4, 16, 3), (2, 15, 3.6), (8, 16, 3), (12, 13, 2.4)], "bianco", b=2), s.e(13, -11, 2, mat="vetro", b=1), s.e(-15, -7, 1.6, mat="vetro", b=1)
    elif g == 1:
        with ic.cosa(0, 2) as s:
            piatti(s, 9)
        luccica(ic, 9, -14), luccica(ic, -12, 5, 1)
    elif g == 2:
        with ic.cosa(-5, -5, rot=-24) as s:   # mezzo piatto di qua
            s.metti(s.M_e(0, 0, 12) & s.M_p([(-14, -14), (3, -14), (0, -6), (5, -1), (0, 4), (4, 9), (1, 14), (-14, 14)]), "bianco", 2), s.metti(s.M_a(0, 0, 9, 0, 360, 1.6) & s.m, MAT["turchese"][3], s=0)
        with ic.cosa(8, 4, rot=18) as s:      # e mezzo di là
            s.metti(s.M_e(0, 0, 12) & s.M_p([(14, -14), (4, -14), (1, -6), (6, -1), (1, 4), (5, 9), (2, 14), (14, 14)]), "bianco", 2), s.metti(s.M_a(0, 0, 9, 0, 360, 1.6) & s.m, MAT["turchese"][3], s=0)
        with ic.cosa(0, 14) as s:
            for x, y, q in ((-12, 0, 3), (-6, 2, 2.4), (1, 1, 3), (-1, -5, 2)):
                s.p([(x - q, y + q * 0.5), (x, y - q), (x + q, y + q * 0.7)], "bianco", b=1)
    else:
        with ic.cosa(-2, 4) as s:             # il ciuffo a spilli
            s.piena([(-10, 0), (10, 0), (9, 10), (4, 14), (-4, 14), (-9, 10)], "pelle", b=4)
            for x, h, d in ((-9, 10, -5), (-4.6, 14, -2.4), (0, 9, 0), (4.6, 14, 2.4), (9, 10, 5)):
                s.p([(x - 3, 3), (x + d, -h), (x + 3, 3)], "nero", b=1.4)
            s.r(-10, 0, 20, 3.4, "nero", b=1.2), s.d(-5, 6, NERO, 2, 2), s.d(3, 6, NERO, 2, 2), s.d(-6, 4, NERO, 3, 1), s.d(3, 4, NERO, 3, 1), s.r(-2, 10.6, 5, 1, MAT["rosso"][1], s=0)
        with ic.cosa(1, -9, rot=-8) as s:     # la punta che vola via
            s.p([(-2, 3), (0, -6), (3, 3)], "nero", b=1.2)
        with ic.cosa(12, -4, rot=-24) as s:   # le forbici
            s.l(4, 3, -9, -4, 2.4, "argento"), s.l(4, -3, -9, 4, 2.4, "argento"), s.a(7.4, 4.6, 3, 0, 360, 2, "rosso"), s.a(7.4, -4.6, 3, 0, 360, 2, "rosso"), s.d(-0.5, -0.5, NERO)


def salvagente(s, q=14, mat="rosso"):
    s.a(0, 0, q * 0.74, 0, 360, q * 0.5, "bianco", b=3)
    for a in range(4):
        s.metti(s.M_a(0, 0, q * 0.74, a * 90 + 24, a * 90 + 66, q * 0.5), mat, 3, s=0)
    s.a(0, 0, q * 1.04, 0, 360, 1, "sabbia", s=0)


def george(ic, g):
    """La torretta numero sette: il fischietto, la bandiera rossa, la faccia da spiaggia, e la pinna."""
    if g == 0:
        with ic.cosa(-1, 3) as s:
            s.via([(-9, -4), (-15, -14), (-4, -18), (10, -16), (14, -8)], 1.4, "bianco"), s.e(-4, 3, 9.6, mat="argento", b=4), s.p([(-5, -6.6), (15, -7.4), (15, 0), (4, 0)], "argento", b=2), s.r(1.6, -7, 3.4, 4, NERO, s=0), s.e(-4, 3, 4, mat="ferro", b=1.4), s.e(-3, 4, 1.8, mat="arancio", b=1), s.a(-9, -5, 2.4, 0, 360, 1.4, "argento")
        scia(ic, ((13, -13, 5), (15, -10, 6)), AMBRA)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 7, 48, 20, c(MARE, 6), s=0)
            for x, y, w in ((-18, 8, 8), (-4, 9, 7), (8, 8, 9), (-14, 13, 9), (4, 14, 10), (-6, 17, 8)):
                s.r(x, y, w, 1, c(MARE, 12), s=0)
        with ic.cosa(-7, 2) as s:
            s.l(0, 13, 0, -17, 2, "argento"), s.e(0, -18, 1.8, mat="oro", b=1), s.piena([(1, -16), (8, -18), (14, -15), (21, -17), (21, -5), (14, -3), (8, -6), (1, -4)], "rosso", b=3), s.l(8, -16, 8, -7, 1, MAT["rosso"][1], s=0), s.l(15, -14, 15, -5, 1, MAT["rosso"][5], s=0)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            s.piena([(-12, -9), (0, -13), (12, -9), (12, 5), (7, 14), (-7, 14), (-12, 5)], "bronzo", b=5), s.piena([(-13, -5), (-13, -14), (-4, -18), (6, -17), (14, -12), (13, -5), (8, -10), (-2, -9), (-9, -10)], "rame", b=3)
            for v in (-1, 1):
                s.piena([(v * 1.6, -5), (v * 11, -5.6), (v * 10.6, 1), (v * 6, 3), (v * 2, 0)], "nero", b=1.6), s.l(v * 4, -3.6, v * 6.6, -3.8, 1, ACQUA, s=0)
            s.l(-2, -4.4, 2, -4.4, 1.4, "nero"), s.piena([(-1.8, -2), (1.8, -2), (3.4, 5), (-3.4, 5)], "bianco", b=1.6), s.p([(-6, 7.4), (6, 7.4), (3.4, 11), (-3.4, 11)], "bianco", b=1), s.l(-6, 7.4, 6, 7.4, 1, MAT["granata"][1], s=0)
        luccica(ic, 4, 9, 1)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 4, 48, 22, c(MARE, 5), s=0)
            for x, y, w in ((-20, 6, 9), (6, 5, 10), (-16, 16, 12), (8, 17, 9)):
                s.r(x, y, w, 1, c(MARE, 11), s=0)
        with ic.cosa(3, -1, 1.15) as s:        # la pinna
            s.piena([(-9, 6), (-4, -4), (6, -14), (5, -4), (9, 6)], "grigio", b=3), s.l(-2, -2, 4, -10, 1, MAT["grigio"][6], s=0)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-8, 9, 2.4), (-3, 9, 3), (4, 9, 2.6), (11, 9, 3), (15, 9.6, 2)], "bianco", b=1.6)
        with ic.cosa(-11, 13, 0.5) as s:
            salvagente(s)


# ==================================================================================================== CHEVROLET MASTER 85 COUPÉ 1940

def commesso_km(ic, g):
    """La valigia dei campioni, la chiave del motel, le porte, la mappa con gli spilli."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            valigia(s, "mogano", 32, 21)
        with ic.cosa(-7, 5, rot=-10) as s:    # gli adesivi delle città
            s.e(0, 0, 4, mat="giallo", b=1), s.d(-1, -1, ROSSO, 2, 2)
        with ic.cosa(7, 7, rot=12) as s:
            s.r(-4.6, -3, 9, 6, "turchese", b=1), s.d(-3, -0.5, BIANCO, 5, 1)
    elif g == 1:
        with ic.cosa(-3, 4, rot=24) as s:     # il portachiavi a rombo
            s.p([(0, -13), (9, 0), (0, 14), (-9, 0)], "rosso", b=2.4), s.e(0, -9, 1.4, mat=NERO, s=0), s.t(0.5, 1, "9", BIANCO, 2)
        with ic.cosa(9, -8, rot=38) as s:
            s.a(0, -4, 4, 0, 360, 2.4, "oro"), s.l(0, 0, 0, 13, 2.4, "oro"), s.r(0, 7, 4.4, 2, "oro", b=1), s.r(0, 11, 5, 2, "oro", b=1)
    elif g == 2:
        for i, (x, m) in enumerate(((-13, "turchese"), (0, "rosso"), (13, "giallo"))):
            with ic.cosa(x, 2) as s:
                s.r(-6, -15, 12, 29, "bianco", b=1.2), s.r(-4.4, -13, 9, 27, m, b=1.4), s.r(-2.6, -10.6, 5.4, 7, m, b=1, t=-1.4), s.r(-2.6, 0, 5.4, 9, m, b=1, t=-1.4), s.d(2.6, -1.6, AMBRA if m != "giallo" else ROSSO, 1, 2)
        with ic.cosa(0, 16.4) as s:
            s.r(-19, -2, 38, 3.4, "grigio", b=1)
    else:
        with ic.cosa(0, -2, rot=-4) as s:     # la mappa piegata in quattro
            for i in range(4):
                s.p([(-18 + i * 9, -11 + (i % 2) * 2), (-9 + i * 9, -11 + (1 - i % 2) * 2), (-9 + i * 9, 9 + (1 - i % 2) * 2), (-18 + i * 9, 9 + (i % 2) * 2)], "carta", b=1, t=-0.8 * (i % 2))
            s.via([(-14, 5), (-9, -2), (-3, 2), (3, -6), (9, -1), (14, -7)], 1.4, ROSSO, s=0), s.via([(-16, -5), (-8, -7), (0, -4), (12, 6)], 1, c(MARE, 9), s=0)
        for x, y, m in ((-14, 2, "rosso"), (-3, -1, "blu"), (3, -9, "giallo"), (13, -11, "rosso")):
            with ic.cosa(x, y) as s:
                s.l(0, 0, 0, 3.6, 1, "argento"), s.e(0, -1.4, 2.2, mat=m, b=1.4)
        with ic.cosa(0, 18, 0.62) as s:
            coupe40(s)


def commesso_quarto(ic, g):
    """In ritardo, in orario, in anticipo, e prima del telegramma che lo annunciava."""
    if g == 0:
        with ic.cosa(0, 3) as s:              # la cipolla da taschino
            s.a(0, -16, 3, 0, 360, 1.8, "ottone"), s.r(-2, -14.6, 4, 3, "ottone", b=1), s.e(0, 0, 13.4, mat="ottone", b=2.4), s.e(0, 0, 10.4, mat=c(PAGLIA, 15), s=0)
            for i in range(12):
                x, y = giro(0, 0, 8.8, i * 30)
                s.d(x - 0.5, y - 0.5, ROSSO if i in (9, 10, 11) else NERO)
            s.l(0, 0, -5, -3, 1.6, NERO, s=0), s.l(0, 0, 3, -7, 1.2, NERO, s=0), s.e(0, 0, 1.4, mat="ottone", b=1)
        with ic.cosa(ombra=False) as s:       # la goccia di sudore
            s.piena([(14, -13), (17, -7), (14, -4), (11, -7)], "vetro", b=1.6, t=1)
    elif g == 1:
        with ic.cosa(0, 1) as s:              # l'agenda aperta
            s.r(-17, -12, 34, 25, "mogano", b=1.4), s.p([(-15, -10), (-1, -11), (-1, 11), (-15, 11)], "carta", b=1), s.p([(15, -10), (1, -11), (1, 11), (15, 11)], "carta", b=1)
            for i in range(4):
                y = -7 + i * 4.6
                s.r(-12, y, 8, 1, MAT["grigio"][1], s=0), s.r(3, y, 7, 1, MAT["grigio"][1], s=0)
            s.via([(-6, 5), (-4, 8), (1, 1)], 2, VERDE_VIVO, s=0), s.via([(10, -8), (11.4, -6), (14, -10)], 1.4, VERDE_VIVO, s=0), s.r(-0.8, -12, 1.8, 25, "mogano", b=0.8)
        with ic.cosa(12, 8, rot=36) as s:
            s.r(-1.6, -11, 3.2, 16, "rosso", b=1), s.p([(-1.6, 5), (1.6, 5), (0, 9)], "carta", b=1)
    elif g == 2:
        terra(ic, 10)
        with ic.cosa(2, 14, 0.94) as s:
            coupe40(s)
        scia(ic, ((-22, -1, 6), (-23, 3, 5), (-22, 7, 4)))
        with ic.cosa(-3, -13) as s:           # il campanile non ha ancora battuto
            s.r(-5, -5, 10, 9, "carta", b=1), s.p([(-6.4, -5), (0, -10), (6.4, -5)], "rosso", b=1.4), s.e(0, -0.4, 3, mat=BIANCO, s=0), s.l(0, -0.4, 0, -2.6, 1, NERO, s=0), s.l(0, -0.4, -1.6, -0.4, 1, NERO, s=0)
    else:
        with ic.cosa(0, 2, rot=-7) as s:      # il telegramma, ancora chiuso
            s.r(-17, -11, 34, 22, "giallo", b=1.4), s.p([(-16, -10), (16, -10), (0, 3)], "giallo", b=1.2, t=1), s.r(-13, 5, 14, 1, NERO, s=0), s.r(-13, 7.4, 10, 1, NERO, s=0), s.e(0, 0, 4, mat="rosso", b=2)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.piena([(v * 15, -4), (v * 18, -13), (v * 22, -16), (v * 22, -6), (v * 17, 1)], "bianco", b=2)
        with ic.cosa(12, 11) as s:
            s.p([(-1, -8), (5, -8), (1.6, -2), (6, -2), (-3, 8), (-0.6, 0), (-4.6, 0)], "oro", b=1.2)


def commesso_assale(ic):
    """L'assale rigido visto da davanti, storto, con una ruota nella buca."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.r(-24, 11, 48, 16, "grigio", b=1, t=-1), s.r(-24, 11, 48, 1, MAT["grigio"][5], s=0), s.metti(s.M_e(12, 11, 8.6, 6), NERO, s=0)
    with ic.cosa(0, 3, rot=13) as s:
        for v in (-1, 1):
            s.r(v * 13.4 - 3.6, -8, 7.2, 17, "gomma", b=2.4, t=0.6), s.r(v * 13.4 - 3.6, -3, 7.2, 1, MAT["gomma"][6], s=0), s.r(v * 13.4 - 3.6, 3, 7.2, 1, MAT["gomma"][6], s=0)
        s.r(-9.8, -1, 19.6, 3.6, "arancio", b=1.2)
        for v in (-1, 1):
            s.r(v * 6 - 3, -4.4, 6, 3, "argento", b=1), s.r(v * 6 - 1, -10, 2, 6, "argento", b=0.8)
    with ic.cosa(-1, -9, rot=5) as s:
        s.r(-12, -4, 24, 5, "bosco", b=1.6), s.r(-9, -8, 18, 4, "bosco", b=1.6, t=0.6)
    with ic.cosa(14, -9, ombra=False) as s:
        s.p([(0, -7), (1.6, -2), (7, -3), (3, 1), (6, 5), (0.6, 3), (-3, 7), (-2, 2), (-7, 1), (-2, -2)], "giallo", b=1)


def commesso_dick(ic):
    """La Styleline del '49 dietro, il coupé del '40 davanti, e il sei che hanno in comune."""
    with ic.cosa(3, 0, 0.8) as s:
        styleline(s)
    with ic.cosa(-1, 17, 0.88) as s:
        coupe40(s)
    with ic.cosa(-2, -14.6, 0.62) as s:
        sei_cilindri(s, "grigio")


# ==================================================================================================== OLDSMOBILE SUPER 88 1952

def razzo_(s, stadi=1, mat="bianco"):
    """In piedi, la punta in alto: ogni stadio in più lo allunga."""
    h = 9 * stadi
    s.p([(-4, 9), (-9, 14), (-9, 5), (-4, 1)], "rosso", b=1.4), s.p([(4, 9), (9, 14), (9, 5), (4, 1)], "rosso", b=1.4)
    for i in range(stadi):
        s.r(-4.6 + i * 0.5, 2 - i * 9, 9.2 - i, 9, mat if i % 2 == 0 else "grigio", b=2.4), s.r(-4.6 + i * 0.5, 9.4 - i * 9, 9.2 - i, 1.4, "nero", b=0.8)
    y, w = 11 - h, 4.6 - (stadi - 1) * 0.5
    s.piena([(-w, y), (-w * 0.7, y - 5), (0, y - 11), (w * 0.7, y - 5), (w, y)], "rosso", b=2.4), s.e(0, 5, 2, mat="vetro", b=1.2)


def fusto_cavalli(ic, g):
    """Le quattro bocche, il razzo nel cofano, la testata fresata, il terzo stadio."""
    if g == 0:
        with ic.cosa(0, 1) as s:              # il quadricorpo visto da sopra
            s.r(-13, -13, 26, 26, "ottone", b=2.4, rad=4)
            for x in (-5.6, 5.6):
                for y, q in ((-5.4, 4), (5.4, 4.8)):
                    s.e(x, y, q + 0.8, mat="ottone", b=1, t=1.4), s.e(x, y, q, mat=NERO, s=0), s.l(x - q + 1, y, x + q - 1, y, 1.2, "argento", s=0)
            for x in (-10.6, 10.6):
                for y in (-10.6, 10.6):
                    s.d(x - 0.5, y - 0.5, NERO)
            s.r(13, -2, 5, 3, "argento", b=1)
        luccica(ic, -10, -11, 2)
    elif g == 1:
        with ic.cosa(0, 9) as s:              # il cofano spalancato, il razzo che esce
            s.piena([(-19, 9), (-19, -1), (-14, -5), (14, -5), (19, -1), (19, 9)], "verde", b=3), s.r(-12, -4, 24, 5, NERO, s=0), s.e(-14.6, 3, 3, mat="argento", b=1), s.e(14.6, 3, 3, mat="argento", b=1), s.d(-15.4, 2.4, CREMA, 2, 2), s.d(13.8, 2.4, CREMA, 2, 2), s.r(-10, 3.4, 20, 2.6, "argento", b=1), s.r(-19, 7.4, 38, 2.6, "argento", b=1)
        with ic.cosa(0, -6, 0.9) as s:
            razzo_(s)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-7, 5, 2.6), (7, 5, 2.6), (-3, 6.4, 2.4), (3, 6.4, 2.4)], "nuvola", b=1.6)
    elif g == 2:
        with ic.cosa(0, 1, rot=-14) as s:     # la testata sul piano, e la fresa che la abbassa
            s.r(-19, 1, 38, 10, "verde", b=2), s.r(-19, 1, 38, 2, "argento", b=1, t=2)
            for i in range(4):
                s.e(-13.6 + i * 9, 7, 3, mat="verde", b=1, t=-1.6)
        with ic.cosa(3, -8) as s:
            s.r(-3, -10, 6, 9, "acciaio", b=2), s.r(-8, -2, 16, 5, "ferro", b=1.6)
            for x in (-6, -2, 2, 6):
                s.p([(x - 1.6, 3), (x + 1.6, 3), (x + 1.6, 5.4)], "argento", b=0.8)
        with ic.cosa(ombra=False, filo=False) as s:
            for x, y in ((12, -5), (15, -8), (16, -3), (14, -12), (18, -6)):
                s.d(x, y, AMBRA, 2, 1)
    else:
        with ic.cosa(0, 1, 0.94, rot=18) as s:
            razzo_(s, 3)
        with ic.cosa(-6, 16, rot=18, ombra=False) as s:
            fiamma(s, 0, 4, 9, -11) if False else s.p([(-4, -2), (4, -2), (2, 5), (0, 10), (-2, 5)], "arancio", b=1.6), s.p([(-2, -2), (2, -2), (0, 5)], "giallo", b=1, s=0)
        luccica(ic, -13, -9), luccica(ic, 14, 7, 1)


def fusto_velocita(ic, g):
    """La leva dell'Hydramatic, la targhetta sul fianco, la spiaggia che faceva da pista, la bandiera fra le palme."""
    if g == 0:
        with ic.cosa(0, -3) as s:             # il quadrante sul piantone
            s.p([(-18, -8), (18, -8), (15, 5), (-15, 5)], "argento", b=1.6), s.r(-14, -5.6, 28, 7.6, "nero", b=1)
            for x, v in ((-10.4, "N"), (-3, "D"), (3.4, "L"), (10, "R")):
                s.t(x, -1.8, v, ROSSO if v == "D" else AVORIO)
        with ic.cosa(-2, 3) as s:
            s.p([(-1, -1), (-4, 4), (2, 4)], "rosso", b=1), s.l(0, 6, 14, 12, 2.6, "argento"), s.e(15, 12.4, 3.4, mat="bianco", b=2)
    elif g == 1:
        with ic.cosa(0, 0) as s:
            s.piena([(-19, 6), (-12, -10), (15, -13), (20, -7), (13, 9), (-15, 11)], "argento", b=2.4), s.piena([(-16, 5), (-11, -7), (14, -10), (17, -6), (11, 7), (-13, 8)], "rosso", b=1.6), s.t(1, 0, "88", BIANCO, 2)
        with ic.cosa(1, 14) as s:
            s.r(-12, -3.4, 24, 7, "oro", b=1), scritta(s, 0.4, 0.4, "SUPER", NERO)
        luccica(ic, -12, -8)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 8, 48, 18, "sabbia", b=1), s.l(-24, 14, 24, 12, 1, MAT["sabbia"][1], s=0)
        with ic.cosa(1, 12, 0.96, rot=-3) as s:
            super88(s)
        with ic.cosa(ombra=False) as s:       # la sabbia che vola
            s.nuvola([(-14, 14, 2.6), (-18, 11, 3), (-21, 7, 2.4), (-17, 15, 2.4)], "sabbia", b=1.6, t=0.6)
        for x, y in ((-20, 2), (-17, 4), (-22, -1), (-14, 3)):
            ic.pixel(x, y, AMBRA)
    else:
        sole(ic, 0, 2, 13)
        with ic.cosa() as s:
            palma(s, -14, 12, 24, -2), palma(s, 14, 12, 22, 2)
        with ic.cosa(-1, 3) as s:
            bandiera(s, -5, 2, 15, 10, 18)
        with ic.cosa(0, 16, 0.86) as s:
            super88(s)


def fusto_vuoti(ic):
    """Il baule spalancato: dodici fusti, vuoti."""
    with ic.cosa(0, 7) as s:
        s.piena([(-17, -8), (-14, -21), (14, -21), (17, -8)], "bosco", b=2.4), s.piena([(-13, -9), (-11, -18), (11, -18), (13, -9)], NERO, s=0)
    for x, y in ((-9, -4), (0, -5), (9, -4)):
        with ic.cosa(x, y, 0.42) as s:
            fusto(s, mat="argento")
    with ic.cosa(0, 9) as s:                  # la coda della Super 88
        s.piena([(-20, 5), (-20, -4), (-16, -8), (16, -8), (20, -4), (20, 5)], "verde", b=3), s.r(-7, -5, 14, 8, "carta", b=1), s.t(0, -1, "52", NERO), s.r(-20, 3.4, 40, 3.4, "argento", b=1.4), s.r(-18.4, -4, 4, 6, "rosso", b=1.4), s.r(14.4, -4, 4, 6, "rosso", b=1.4)


def fusto_john(ic):
    """Il razzo del '49 dietro, quello del '52 davanti: due bocche contro quattro."""
    with ic.cosa(3, 0, 0.8) as s:
        rocket(s)
    with ic.cosa(-1, 17, 0.88) as s:
        super88(s)
    for x, n, m in ((-13, 4, "verde"), (10, 2, "acqua")):
        with ic.cosa(x, -15) as s:
            s.r(-5, -3, 10, 7, m, b=1)
            for i in range(n):
                s.e(-3 + (i % (n // 2 if n > 2 else 2)) * 5.4 if n > 2 else -2.4 + i * 5, 0.5 if n == 2 else -1 + (i // 2) * 3, 1.2, mat=NERO, s=0)


# ==================================================================================================== PLYMOUTH VALIANT V-100 1963

def tascabile_km(ic, g):
    """Il barattolo delle mance, il cartello dell'isolato, la garanzia lunga, il contachilometri."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            s.r(-10, -11, 20, 25, "vetro", b=2.4, rad=3), s.r(-8, 0, 16, 12, "ottone", b=1, s=0, t=-1)
            for x, y in ((-5, 9), (1, 9.6), (5.4, 8), (-3, 5), (3, 5.4), (-6, 2.4), (0, 1.4), (5.6, 2.6)):
                moneta(s, x, y, 2.8, "argento" if (x + y) % 2 > 1 else "oro")
            s.r(-11, -14, 22, 4, "argento", b=1.2), s.r(-6, -8, 12, 7, "carta", b=1), s.t(0, -4.6, "TIP", ROSSO), s.l(-8, -7, -8, 9, 1, BIANCO, s=0)
        with ic.cosa(5, -17, rot=22) as s:
            moneta(s, 0, 0, 3)
    elif g == 1:
        with ic.cosa(0, 2) as s:              # l'angolo di sempre
            s.r(-1.4, -16, 2.8, 34, "argento", b=1), s.r(-18, -13, 24, 8, "verde", b=1.2), s.t(-6, -9, "MAIN", BIANCO), s.r(-5, -3, 23, 8, "verde", b=1.2), s.t(6.6, 1, "5 ST", BIANCO)
        with ic.cosa(2, 18, 0.7) as s:
            v100(s)
    elif g == 2:
        with ic.cosa(0, 0, rot=-5) as s:      # cinque anni scritti in bella calligrafia
            s.r(-16, -13, 32, 25, "carta", b=1.2), s.a(0, 0, 0.1, 0, 1, 0.1, "carta"), s.r(-14, -11, 28, 21, MAT["ottone"][3], s=0), s.r(-13, -10, 26, 19, "carta", b=0.8, s=0), s.t(0, -5, "5", ROSSO, 2)
            for y, w in ((2, 18), (4.6, 14)):
                s.r(-w / 2, y, w, 1, MAT["grigio"][1], s=0)
        with ic.cosa(9, 11) as s:             # il sigillo
            s.p([(-4, 2), (-1, 2), (-2, 9), (-6, 8)], "rosso", b=1), s.p([(4, 2), (1, 2), (2, 9), (6, 8)], "rosso", b=1), s.e(0, 0, 5.4, mat="oro", b=2), s.e(0, 0, 2.6, mat="oro", b=1, t=1.4)
    else:
        with ic.cosa(0, -4) as s:             # cinquantamila, tonde
            s.r(-20, -9, 40, 17, "argento", b=1.6), s.r(-18, -7, 36, 13, NERO, s=0)
            for i, v in enumerate("50000"):
                s.r(-17 + i * 7, -5, 6, 9, "bianco" if i else "rosso", b=0, t=1 if i else 0), s.t(-14 + i * 7, -0.5, v, NERO if i else BIANCO)
        with ic.cosa(0, 16, 0.84) as s:
            v100(s)
        luccica(ic, 14, -12), luccica(ic, -16, -10, 1)


def tascabile_giri(ic, g):
    """Il sei coricato, la biella lunga, la cinghia che fischia, e la lancetta che prende fuoco."""
    if g == 0:
        with ic.cosa(3, 4, rot=30) as s:      # il sei visto di testa, coricato: coperchio, testata, cilindro, pistone
            s.r(-6, -19, 12, 6, "argento", b=2), s.r(-8, -13, 16, 6, "rosso", b=1.6, t=1), s.r(-8, -7, 16, 16, "rosso", b=1.6), s.r(-4.4, -6, 8.8, 14, NERO, s=0), s.r(-4, -5, 8, 6, "argento", b=1.4), s.l(0, 0, 0, 8, 2, "ferro")
        with ic.cosa(-3, 13) as s:
            s.piena([(-9, -3), (9, -3), (8, 5), (-8, 5)], "rosso", b=2, t=-1)
        with ic.cosa(ombra=False) as s:
            s.l(-3, 8, -3, -16, 1, "giallo"), s.a(-3, 10, 24, 270, 298, 1.2, "giallo"), s.t(-12, -12, "30", AMBRA)
    elif g == 1:
        with ic.cosa(-7, 0) as s:
            pistone(s, 0, -7, 1.0)
        with ic.cosa(8, 1) as s:              # e quanto fa su e giù
            s.r(-4, -15, 8, 30, "giallo", b=1.4)
            for i in range(9):
                s.r(-4, -13 + i * 3.2, 5 if i % 2 == 0 else 3, 1, NERO, s=0)
        with ic.cosa(16, 0, ombra=False) as s:
            s.l(0, -10, 0, 10, 1.6, "rosso"), s.p([(-3, -9), (0, -14), (3, -9)], "rosso", b=1), s.p([(-3, 9), (0, 14), (3, 9)], "rosso", b=1)
    elif g == 2:
        with ic.cosa(0, 1) as s:              # ventola, puleggia, dinamo no: alternatore
            m = s.M_l(-7, -8, 9, -5, 13) | s.M_l(9, -5, 0, 10, 9) | s.M_l(0, 10, -7, -8, 9)
            s.metti(s.M_l(-8, -7, 0, 11, 14) | s.M_l(10, -5, 0, 11, 12) | s.M_l(-8, -7, 10, -5, 13), "gomma", 1.6), s.metti(s.M_l(-8, -7, 0, 11, 10) | s.M_l(10, -5, 0, 11, 8) | s.M_l(-8, -7, 10, -5, 9), MAT["petrolio"][0], s=0)
            for x, y, q in ((-8, -7, 6), (10, -5, 5), (0, 11, 5)):
                s.e(x, y, q, mat="argento", b=2), s.e(x, y, q * 0.4, mat="ferro", b=1)
        with ic.cosa(ombra=False) as s:       # le note del fischio
            for x, y in ((-3, -17), (13, -16)):
                s.e(x, y + 3, 2, 1.6, "giallo", b=1), s.l(x + 1.6, y + 3, x + 1.6, y - 3, 1, "giallo"), s.l(x + 1.6, y - 3, x + 4, y - 1.4, 1.2, "giallo")
    else:
        with ic.cosa() as s:
            contagiri(s, 6.3)
        with ic.cosa(ombra=False) as s:
            for x, h in ((-14, 10), (-7, 13), (7, 13), (14, 10)):
                fiamma(s, x, 19, 8, h)


def tascabile_mancia(ic):
    """Sessantatré uscite: il grembiule resta appeso, la V-100 no."""
    with ic.cosa(-9, -4) as s:
        s.l(0, -15, 0, -12, 2, "ottone"), s.via([(-4, -9), (0, -13), (4, -9)], 1.2, "turchese"), s.piena([(-4, -9), (4, -9), (8, -2), (8, 10), (-8, 10), (-8, -2)], "turchese", b=2), s.r(-4.6, 1, 9, 6, "turchese", b=1, t=-1.2), s.e(-2, 3, 1.4, mat="bianco", b=1), s.e(3, -4, 1, mat="bianco", b=1)
    with ic.cosa(10, -9) as s:
        s.e(0, 0, 7, mat="carta", b=1.4), s.l(0, 0, 0, -5, 1.2, NERO, s=0), s.l(0, 0, 3, 2, 1.4, ROSSO, s=0)
    with ic.cosa(0, 17, 0.92) as s:
        v100(s)
    scia(ic, ((-22, 7, 5), (-23, 11, 4)))


def tascabile_milo(ic):
    """La V-200 del '61 dietro, la V-100 del '63 davanti: meno cromo, stessa testa calda."""
    from traguardi import valiant
    with ic.cosa(3, 0, 0.8) as s:
        valiant(s)
    with ic.cosa(-1, 17, 0.9) as s:
        v100(s)
    with ic.cosa(-9, -13, rot=-16) as s:
        s.r(-7, -3, 14, 7, "giallo", b=1), s.t(0, 0.5, "100", NERO)


# ==================================================================================================== CHEVROLET SPECIAL DE LUXE CABRIOLET 1940

def lungomare_km(ic, g):
    """Il foulard al vento, la sabbia, il segno del sole, la strada a memoria."""
    if g == 0:
        with ic.cosa(-3, 1) as s:             # chi si tiene il foulard
            s.piena([(-8, -8), (0, -14), (8, -9), (9, 3), (4, 11), (-4, 11), (-8, 4)], "pelle", b=5), s.piena([(-9, 6), (-11, -7), (-3, -16), (7, -14), (10, -7), (3, -9), (-4, -5), (-5, 5), (-4, 12)], "rosso", b=3)
            for x, y in ((-7, -6), (-2, -12), (4, -12), (-7, 2)):
                s.e(x, y, 1, mat=BIANCO, s=0)
            s.piena([(0, -4), (9, -4), (8, 1), (2, 1)], "nero", b=1.4), s.d(3, -3, ACQUA, 2, 1), s.r(2, 6, 4, 1.4, "rosso", b=1)
        with ic.cosa(-10, 6) as s:            # le punte che volano via
            s.piena([(3, 0), (-6, -4), (-12, -2), (-8, 1), (-12, 5), (-4, 5)], "rosso", b=1.6), s.e(-6, 0, 1, mat=BIANCO, s=0)
        scia(ic, ((9, -12, 9), (12, -8, 8), (12, 8, 7)))
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 26), (-24, 10), (-12, 7), (0, 10), (12, 8), (26, 12), (26, 26)], "sabbia", b=2)
        with ic.cosa(-5, 2) as s:
            s.a(0, -7, 8, 180, 360, 1.6, "argento"), s.p([(-9, -7), (9, -7), (7, 11), (-7, 11)], "turchese", b=2.4), s.r(-9.6, -8, 19.2, 3, "turchese", b=1, t=1), s.e(0, 2, 3.4, mat="giallo", b=1)
        with ic.cosa(11, 2, rot=24) as s:
            s.l(0, -13, 0, 2, 2, "legno"), s.piena([(-4, 1), (4, 1), (4, 8), (0, 12), (-4, 8)], "rosso", b=2)
        with ic.cosa(-14, 14) as s:
            s.piena([(0, -4), (1.4, -1), (4, -1), (2, 1), (3, 4), (0, 2.4), (-3, 4), (-2, 1), (-4, -1), (-1.4, -1)], "arancio", b=1)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 7, 48, 20, "verde", b=3), s.r(-24, 7, 48, 2, "argento", b=1)
        with ic.cosa(1, 4) as s:              # il gomito sulla portiera: di qua cotto, di là no
            s.piena([(-20, -2), (-8, -6), (4, -2), (10, 4), (4, 8), (-6, 3), (-20, 7)], "arancio", b=3), s.piena([(-26, -4), (-11, -8), (-9, 5), (-26, 9)], "bianco", b=2.4), s.piena([(8, 1), (15, -6), (19, -4), (15, 3), (9, 7)], "arancio", b=2)
            s.piena([(-9, -5.4), (-5, -5.4), (-4, 3), (-8, 4)], "rosata", b=1, s=0)
        with ic.cosa(9, -12) as s:
            for i in range(8):
                s.l(*giro(0, 0, 7, i * 45), *giro(0, 0, 9.6, i * 45), 1.6, "giallo")
            s.e(0, 0, 5.6, mat="giallo", b=2)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -8, 48, 40, c(MARE, 7), s=0), s.e(9, -10, 5, mat=c(PAGLIA, 14), s=0)
            for x, y, w in ((4, -5, 12), (10, -1, 9), (13, 4, 8)):
                s.r(x, y, w, 1, c(MARE, 13), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-28, -14), (-16, -13), (-6, -6), (2, 2), (-2, 10), (8, 16), (10, 28), (-28, 28)], "verde", b=3), s.curva([(-13, -12), (-6, -4), (-8, 3), (-12, 9), (-4, 14), (2, 24)], 6, "gomma", t=1), s.curva([(-13, -12), (-6, -4), (-8, 3), (-12, 9), (-4, 14), (2, 24)], 1, AMBRA, s=0)
        with ic.cosa(5, 13, 0.74) as s:
            coupe40(s, "rosso", aperta=True, pilota="mogano")


def lungomare_stile(ic, g):
    """La fascia bianca, i due faretti, la tela imbottita, la passerella."""
    if g == 0:
        with ic.cosa(0, 0) as s:
            s.e(0, 0, 17, mat="gomma", b=3), s.a(0, 0, 11.4, 0, 360, 5, "bianco", b=1.6), s.e(0, 0, 8, mat="rosso", b=1.6), s.e(0, 0, 5.4, mat="argento", b=2.4), s.e(0, 0, 2, mat="rosso", b=1)
        luccica(ic, -9, -8), luccica(ic, 4, -4, 1)
    elif g == 1:
        for x, f in ((-9, False), (9, True)):
            with ic.cosa(x, -1, flip=f) as s:
                s.l(2, 5, 6, 16, 2.4, "argento"), s.piena([(-1, -10), (6, -6), (7, 1), (2, 6), (-2, 6)], "argento", b=3), s.e(-2, -2, 7.4, 8.4, "argento", b=1.4), s.e(-2.6, -2, 5.4, 6.4, CREMA, s=0), s.e(-3.4, -3.4, 2.4, 3, BIANCO, s=0)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.l(v * 19, -9, v * 22, -12, 1.2, "giallo"), s.l(v * 20, -2, v * 23, -2, 1.2, "giallo")
    elif g == 2:
        with ic.cosa(0, 1) as s:              # l'imbottita, cucita a spicchi, col lunotto a feritoia
            s.piena([(-20, 10), (-17, -2), (-9, -11), (4, -13), (14, -9), (19, 2), (20, 10)], "bianco", b=5)
            for x0, x1 in ((-10, -14), (-3, -5), (4, 4), (11, 13)):
                s.l(x0, -12 + abs(x0 - 1) * 0.16, x1, 9, 1, MAT["bianco"][1], s=0)
            s.r(-21, 8.6, 42, 4.6, "verde", b=1.4), s.r(-21, 8.6, 42, 1.4, "argento", b=0.8)
            for x in range(-18, 20, 6):
                s.d(x, 7, "argento", 1, 1)
            s.piena([(7, 3), (8, -4), (12, -5), (15, 0), (15.4, 4)], "vetro", b=1)
        with ic.cosa(-10, 14, rot=-28) as s:
            s.l(-6, 0, 6, 0, 1.4, "argento"), s.via([(6, 0), (9, 2), (7, 4), (10, 6)], 1, "rosso")
    else:
        sole(ic, 0, -3, 12, False)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 13, 48, 12, "legno", b=1)
            for x in range(-22, 24, 6):
                s.r(x, 14, 1, 10, MAT["legno"][1], s=0)
        with ic.cosa(0, 14.6, 0.98) as s:
            coupe40(s, "turchese", aperta=True, tela="bianco", pilota="rame")
        with ic.cosa(0, -6) as s:
            corona(s, 0, 0, 15, 9)
        luccica(ic, -12, -4, 1), luccica(ic, 13, -7)


def lungomare_segreto(ic):
    """Il cofano sigillato, il lucchetto, e un V8 che da sotto spinge."""
    with ic.cosa(0, -7, 0.94) as s:
        v8(s, "arancio", "argento")
    with ic.cosa(0, 9) as s:
        s.piena([(-19, 8), (-18, -2), (-10, -6), (10, -6), (18, -2), (19, 8)], "verde", b=3), s.l(0, -5, 0, 7, 1, giu("verde"), s=0), s.r(-15, 4, 9, 1.4, "argento", b=0.8), s.r(6, 4, 9, 1.4, "argento", b=0.8)
    with ic.cosa(0, 12) as s:
        s.a(0, -4, 4, 180, 360, 2.2, "argento"), s.r(-6, -4, 12, 9, "oro", b=2), s.e(0, -0.4, 1.4, mat=NERO, s=0), s.r(-0.6, 0, 1.4, 3, NERO, s=0)


def lungomare_hank(ic):
    """Il coupé di Hank dietro, la scoperta davanti, e il sole che lo prende una sola."""
    with ic.cosa(3, 0, 0.8) as s:
        coupe40(s)
    with ic.cosa(-1, 17, 0.88) as s:
        coupe40(s, "rosso", aperta=True, pilota="rame")
    with ic.cosa(-12, -13) as s:
        for i in range(8):
            s.l(*giro(0, 0, 5.6, i * 45), *giro(0, 0, 7.6, i * 45), 1.4, "giallo")
        s.e(0, 0, 4.6, mat="giallo", b=2)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("hank", "otis", "spike", "george",
           "commesso_km", "commesso_quarto", "commesso_assale", "commesso_dick", "fusto_cavalli", "fusto_velocita", "fusto_vuoti", "fusto_john",
           "tascabile_km", "tascabile_giri", "tascabile_mancia", "tascabile_milo", "lungomare_km", "lungomare_stile", "lungomare_segreto", "lungomare_hank")
