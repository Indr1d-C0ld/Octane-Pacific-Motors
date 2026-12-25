#!/usr/bin/env python3
"""Le icone degli obiettivi della quinta ondata: sei rivali (Wally, Erica, Betty, Chip, Sam, Wendell) e sei auto (Pontiac Chieftain Eight '50, Ford Fairlane Victoria '55, Mercury Monterey '60,
Corvette a iniezione '61, Ford Torino GT '68, Pontiac Firebird 400 '69).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CORALLO, CREMA, LUCI, MARE, MAT, NERO, ROSSO, VERDE_VIVO, alloro, bandiera, c, corona, fiamma, giro, luccica, morbida, moneta, scacchi,
                       stellato, terra)
from traguardi_ondata2 import giu, gomma, scia
from traguardi_ondata3 import fairlane, monterey, quadricorpo
from traguardi_ondata4 import LETTERE

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"silver_km": ("prato", "alba", "ovale", "notte"), "silver_cavalli": ("marche", "marche", "ovale", "fuoco"), "victoria_quarto": ("salotto", "marche", "alba", "notte"),
                              "victoria_cupola": ("salotto", "salotto", "notte", "alba"), "ogiva_km": ("notte", "prato", "marche", "mare"), "ogiva_velocita": ("mare", "salotto", "notte", "notte"),
                              "anatra_quarto": ("notte", "mare", "marche", "alba"), "anatra_giri": ("salotto", "marche", "ovale", "fuoco"), "torino_velocita": ("alba", "prato", "ovale", "notte"),
                              "torino_quarto": ("marche", "prato", "alba", "fuoco"), "fenice_quarto": ("prato", "alba", "ovale", "fuoco"), "fenice_vinte": ("marche", "alba", "ovale", "notte")}.items() for g, q in enumerate(v)}

LETTERE = {**LETTERE, "K": "#.# #.# ##. #.# #.#".split(), "I": "# # # # #".split(), "P": "##. #.# ##. #.. #..".split(), " ": ". . . . .".split()}


def scritta(s, x, y, testo, col=AVORIO):
    """x, y è il centro; lettere 3 × 5."""
    g = [LETTERE[v] for v in testo]
    u = x - (sum(len(q[0]) + 1 for q in g) - 1) / 2
    for q in g:
        s.mappa(round(u), y - 2.5, q, {"#": col})
        u += len(q[0]) + 1


# ==================================================================================================== I RIVALI

def otto(s, mat="petrolio", testa=None):
    """L'otto in linea, di fianco: 40 pixel di ghisa. La base è in y = 9."""
    s.r(-18, 6, 34, 4, "ferro", b=1.2, t=0.6), s.r(-20, -4, 38, 11, mat, b=1.6), s.r(-20, -9, 38, 5.4, testa or mat, b=1.4, t=1.2)
    for i in range(8):
        x = -17.4 + i * 4.6
        s.r(x, -12, 1.6, 3.4, "bianco", b=0), s.d(x, -13, "argento", 2, 1), s.e(x + 0.8, 0.6, 1.4, mat=giu(mat, 1), s=0)
    s.e(19, 1, 5, mat="ferro", b=1.4, t=1), s.e(19, 1, 2, mat="argento", b=1)


def cofano_(s, mat="granata"):
    """Un cofano chiuso visto da davanti: il muso, le cinque strisce, i fari."""
    s.piena([(-17, 10), (-17, -2), (-11, -12), (0, -14.6), (11, -12), (17, -2), (17, 10)], mat, b=3)
    for x in (-3, -1.5, 0, 1.5, 3):
        s.l(x * 0.8, -14, x * 1.5, 1, 0.9, "argento", s=0, t=1.4)
    s.e(-12, 2, 3.8, mat="argento", b=1), s.e(12, 2, 3.8, mat="argento", b=1), s.e(-12, 2, 2.4, mat=CREMA, s=0), s.e(12, 2, 2.4, mat=CREMA, s=0)
    s.r(-9, 3, 18, 5.4, "argento", b=1.2), s.r(-7.4, 4.4, 14.8, 1, NERO, s=0), s.r(-7.4, 6.2, 14.8, 1, NERO, s=0), s.r(-18, 9, 36, 3.6, "argento", b=1.4, t=0.6)


def wally(ic, g):
    """L'otto è di serie, dice. Il lucchetto, il numero limato, il paranco, l'aureola."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            cofano_(s)
        with ic.cosa(0, -1) as s:             # il lucchetto
            s.a(0, -5, 4.4, 180, 360, 2, "argento"), s.r(-6, -5, 12, 10, "ottone", b=1.6, rad=1), s.e(0, -1.4, 1.6, mat=NERO, s=0), s.r(-0.6, -1, 1.4, 4, NERO, s=0)
    elif g == 1:
        with ic.cosa(0, 2) as s:              # il numero del motore, con la lima passata sopra
            s.r(-18, -9, 36, 20, "petrolio", b=2, t=0.4), s.r(-14, -6, 28, 11, "acciaio", b=1.2, t=1), s.t(-6, -0.4, "268", NERO)
            for i in range(6):
                s.l(2 + i * 2, -5, i * 2 - 1.6, 4, 1, MAT["argento"][6 if i % 2 else 4], s=0)
            for x, y in ((-16, -7), (15, -7), (-16, 8), (15, 8)):
                s.e(x + 0.5, y + 0.5, 1.4, mat="argento", b=0.6)
        with ic.cosa(6, -7, rot=-32) as s:
            s.r(-6, -1.8, 17, 3.8, "acciaio", b=1), s.r(-15, -2.4, 9, 5, "legno", b=1.6, rad=1.4, t=1)
            for i in range(7):
                s.l(-4 + i * 2, -1, -5.4 + i * 2, 1.4, 1, MAT["acciaio"][1], s=0)
        for x, y in ((-3, 12), (2, 14), (-7, 15), (7, 12)):
            ic.pixel(x, y, AMBRA)
    elif g == 2:
        with ic.cosa(ombra=False) as s:
            s.r(-21, -20, 42, 4, "ferro", b=1, t=1.4)
            for i in range(4):
                s.a(0, -14 + i * 3.4, 1.4, 0, 360, 1, "argento", s=0)
            s.l(0, -2, -12, 5, 1, "argento"), s.l(0, -2, 12, 5, 1, "argento")
        with ic.cosa(0, -14) as s:
            s.r(-5, -4, 10, 7, "giallo", b=1.4), s.e(0, -0.6, 2, mat="ferro", b=1)
        with ic.cosa(-1, 11, 0.86, rot=6) as s:
            otto(s, "bosco")
        for x in (-21, 21):
            for y in (4, 8, 12):
                ic.pixel(x, y, AVORIO)
    else:
        with ic.cosa(0, 6, 0.92) as s:
            otto(s, "turchese", "argento")
        with ic.cosa(0, -10) as s:            # l'aureola, e le dita incrociate dietro
            s.metti(s.M_e(0, -4, 11, 3.8) & ~s.M_e(0, -4, 8, 1.8), "oro", 1.4, t=1)
        luccica(ic, -13, -16), luccica(ic, 14, -12, 1)
        with ic.cosa(0, 17) as s:
            s.r(-13, -3.4, 26, 7, "carta", b=1), scritta(s, 0, 0, "STOCK", ROSSO)


def biglietto(s, w=30, h=15, mat="giallo", numero="1"):
    m = s.M_r(-w / 2, -h / 2, w, h) & ~s.M_e(-w / 2, 0, 2.8) & ~s.M_e(w / 2, 0, 2.8)
    s.metti(m, mat, 1.2, t=0.6), s.via([(-w / 2 + 4, -h / 2 + 2), (w / 2 - 4, -h / 2 + 2)], 1, "rosso", s=0), s.via([(-w / 2 + 4, h / 2 - 2), (w / 2 - 4, h / 2 - 2)], 1, "rosso", s=0)
    for i in range(5):
        s.d(w / 2 - 9, -h / 2 + 3 + i * 2.2, MAT[mat][0])
    s.t(-3, 0.4, numero, ROSSO)


def secchiello(s):
    """Il popcorn: il bicchierone a righe, e quello che ne esce. Base in y = 14."""
    s.nuvola([(-8, -6, 4), (-3, -10, 4.4), (3, -9, 4.4), (8, -6, 4), (0, -5, 5), (-5, -13, 3), (6, -13, 3)], "carta", b=2.4)
    for x, y in ((-6, -9), (0, -12), (5, -8), (-2, -6), (8, -8)):
        s.d(x, y, MAT["giallo"][3], 2, 1)
    s.p([(-11, -4), (11, -4), (8, 14), (-8, 14)], "bianco", b=1.6)
    for i in (-2, 0, 2):
        s.p([(i * 4.6 - 1.4, -4), (i * 4.6 + 1.6, -4), (i * 3.4 + 1.2, 14), (i * 3.4 - 1, 14)], "rosso", b=0.6, s=0)


def erica(ic, g):
    """Il botteghino: il biglietto, il popcorn, la pizza della pellicola, la platea che applaude dalle auto."""
    if g == 0:
        with ic.cosa(3, -5, rot=14) as s:
            biglietto(s, 30, 15, "rosa", "2")
        with ic.cosa(-1, 4, rot=-10) as s:
            biglietto(s, 32, 16, "giallo", "1")
    elif g == 1:
        with ic.cosa(0, 2) as s:
            secchiello(s)
        for x, y in ((-14, -13), (13, -15), (-10, -18), (16, -7)):
            with ic.cosa(x, y, ombra=False) as s:
                s.nuvola([(-1, 0, 1.6), (1, -0.6, 1.6), (0, 1, 1.4)], "carta", b=1)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # la pellicola che si srotola
            s.curva([(6, 12), (14, 15), (19, 11), (17, 4)], 5, "nero", t=1)
            for x, y in ((8, 13), (12, 15), (17, 13), (18, 8)):
                s.d(x, y, AVORIO)
        with ic.cosa(-2, 0) as s:
            s.e(0, 0, 15.6, mat="argento", b=2), s.e(0, 0, 12.6, mat="nero", b=1, t=0.8)
            for a in range(0, 360, 60):
                x, y = giro(0, 0, 8.6, a + 12)
                s.e(x, y, 3.2, mat="argento", b=1, t=-0.6), s.e(x, y, 2.2, mat=c(CIELO, 2), s=0)
            s.e(0, 0, 3.8, mat="argento", b=1.4), s.e(0, 0, 1.2, mat=NERO, s=0)
    else:
        with ic.cosa(0, -4) as s:             # lo schermo, con la scritta che non ha bisogno di audio
            s.p([(-18, -13), (18, -13), (16, 8), (-16, 8)], "ferro", b=1, t=1), s.p([(-16, -11), (16, -11), (14.4, 6), (-14.4, 6)], "carta", b=1, t=0.8), s.l(-12, 8, -14, 19, 2, "ferro"), s.l(12, 8, 14, 19, 2, "ferro")
            s.e(0, -2.6, 7.4, mat="rosso", b=2), s.p([(-3.4, -4), (0, -1.4), (3.4, -4), (3.4, -0.6), (0, 3), (-3.4, -0.6)], "bianco", b=0.6)
        for x in (-13, 0, 13):
            with ic.cosa(x, 15) as s:
                s.piena([(-6, 3), (-5.6, -1), (-3, -4), (3, -4), (5.6, -1), (6, 3)], ("blu", "granata", "bosco")[(x + 13) // 13], b=1.6), s.r(-2.4, -3, 5, 2, "vetro", b=0, t=1), s.d(-5, 0, ROSSO, 2, 1), s.d(4, 0, ROSSO, 2, 1)


def tazza(s, mat="bianco", x=0, y=0):
    s.a(x + 9, y - 1, 4, 270, 90, 2, mat), s.piena([(x - 10, y - 8), (x + 9, y - 8), (x + 8, y + 3), (x + 4, y + 8), (x - 5, y + 8), (x - 9, y + 3)], mat, b=2.6), s.e(x - 0.5, y - 8, 9.6, 2.6, mat, b=1, t=1), s.e(x - 0.5, y - 7.8, 7.8, 1.6, "mogano", b=1, s=0)


def betty(ic, g):
    """Il turno di notte: la tazza, il piatto, la torta, il cartello girato."""
    if g == 0:
        with ic.cosa(0, 5) as s:
            s.e(0, 9, 16, 3.6, "bianco", b=1.4), tazza(s), s.via([(-9, -2), (8, -2)], 1.2, "turchese", s=0)
        with ic.cosa(ombra=False) as s:
            for x in (-5, 1, 7):
                s.curva([(x, -6), (x + 2, -10), (x - 1, -13), (x + 1, -18)], 1.4, "nuvola", t=0.8)
    elif g == 1:
        with ic.cosa(0, 2) as s:
            s.e(0, 0, 18, 14, "bianco", b=2.4), s.e(0, 0, 14, 10.4, "bianco", b=1, t=1.2)
            for x, y in ((-6, -3), (1, -5)):
                s.nuvola([(x, y, 4.6), (x + 2, y + 2, 3.4), (x - 2, y + 1.4, 3.4)], "carta", b=1.4, t=1), s.e(x + 0.4, y + 0.4, 2.2, mat="giallo", b=1.4), s.d(x + 0.6, y - 0.8, BIANCO)
            for k in (0, 4):
                s.curva([(-9, 5 + k * 0.7), (-4, 3.4 + k * 0.7), (1, 5.4 + k * 0.7), (6, 3.6 + k * 0.7), (10, 5 + k * 0.7)], 2.4, "rosso", t=0.4), s.curva([(-8, 4.8 + k * 0.7), (-4, 3.4 + k * 0.7), (1, 5.2 + k * 0.7), (6, 3.6 + k * 0.7)], 1, "rosata", s=0)
            s.nuvola([(8, -3, 3), (10, -1, 2.4)], "legno", b=1.4, t=1.4)
        with ic.cosa(-19, 2, 0.9) as s:
            s.r(-0.8, -4, 1.8, 15, "argento", b=1)
            for x in (-2.4, -0.4, 1.6):
                s.r(x, -11, 1, 6, "argento", b=0)
            s.r(-2.4, -6, 5, 2.4, "argento", b=1)
    elif g == 2:
        with ic.cosa(0, 4) as s:
            s.e(0, 7, 18, 4, "argento", b=1.4), s.p([(-15, -1), (15, -1), (11, 7), (-11, 7)], "legno", b=1.6, t=1.6), s.piena([(-16, -1), (-10, -8), (0, -10), (10, -8), (16, -1)], "arancio", b=3, t=0.4)
            for i in range(9):
                s.e(-16 + i * 4, -0.6, 2.4, 2, "arancio", b=1, t=1)
            for x in (-7, 0, 7):
                s.l(x - 1.6, -4, x + 1.6, -7, 1.4, "granata", s=0)
        with ic.cosa(0, -10, ombra=False) as s:   # la ciliegia, e la panna
            s.nuvola([(-3, 0, 3), (3, 0, 3), (0, -2, 3.4)], "bianco", b=2), s.e(0, -5, 2.6, mat="rosso", b=1.6), s.curva([(0, -7), (1.4, -9), (4, -10)], 1, "bosco")
    else:
        with ic.cosa(0, -2) as s:             # il cartello girato
            s.l(-10, -4, 0, -15, 1, "argento"), s.l(10, -4, 0, -15, 1, "argento"), s.e(0, -15, 1.6, mat="ottone"), s.r(-18, -5, 36, 15, "granata", b=1.6, rad=2), s.r(-16, -3, 32, 11, MAT["carta"][5], s=0), scritta(s, 0, 2.4, "CLOSED", ROSSO)
        with ic.cosa(9, 12, rot=20) as s:     # le chiavi del locale
            s.a(0, 0, 4.4, 0, 360, 1.8, "ottone"), s.r(3.6, -1, 11, 2.2, "ottone", b=1), s.r(10, 1, 2, 3, "ottone", b=0), s.r(13, 1, 1.6, 2.4, "ottone", b=0)
        with ic.cosa(-10, 13) as s:
            s.e(0, 0, 5, mat="osso", b=2), s.e(2.6, -1, 4.2, mat=c(CIELO, 1), s=0)


def paglietta(s, mat="sabbia"):
    """La paglietta, di tre quarti. La tesa è in y = 0."""
    s.e(0, 2, 18, 5, mat, b=1.6, t=0.6), s.p([(-10.6, 1), (-10, -9), (10, -9), (10.6, 1)], mat, b=2, t=0.6), s.e(0, 1, 10.6, 2.4, mat, b=1, s=0), s.r(-10.6, -4, 21.2, 5.4, "blu", b=1.4, t=-0.6), s.r(-10.6, -2.4, 21.2, 2, "rosso", b=0, s=0, t=0.6), s.e(0, -9, 10, 2.6, mat, b=1, t=1.4)
    s.r(-9, -4.6, 3.6, 6, "blu", b=1)


def chip(ic, g):
    """Tutto quello che ha pagato papà: l'assegno, la paglietta, la buca, il mazzo di chiavi con il fiocco."""
    if g == 0:
        with ic.cosa(0, 1, rot=-6) as s:
            s.r(-19, -10, 38, 20, "salvia", b=1, t=1), s.r(-17, -8, 34, 16, MAT["carta"][5], s=0), s.r(-14, -3, 20, 1, c(ASFALTO, 9), s=0), s.r(-14, 1, 14, 1, c(ASFALTO, 9), s=0), s.t(11, -4.6, "$", MAT["verde"][1]), s.curva([(2, 5), (4, 1), (6, 5), (8, 2), (10, 5), (14, 3)], 1, c(MARE, 6), s=0), s.t(-10, 4.6, "315", ROSSO)
        with ic.cosa(12, 9, rot=40) as s:
            s.r(-1.4, -12, 3, 13, "nero", b=1.2, t=1), s.p([(-1.4, 1), (1.6, 1), (0, 6)], "oro", b=1), s.r(1, -12, 1, 7, "oro", b=0)
    elif g == 1:
        with ic.cosa(-1, 3, rot=-22) as s:
            paglietta(s)
        for a in (-40, -20, 0):
            x, y = giro(0, 3, 20, a - 40)
            ic.pixel(x, y, AVORIO), ic.pixel(x + 1, y + 1, AVORIO)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.e(0, 18, 26, 10, "bosco", b=4, t=1)
        with ic.cosa(2, 2) as s:
            s.r(-0.6, -19, 1.6, 29, "bianco", b=0.6), s.e(0, 10, 4.4, 1.6, NERO, s=0), s.piena([(1, -19), (8, -17), (15, -18), (15, -8), (8, -7), (1, -8)], "rosso", b=1.6), s.t(8, -12.6, "18", BIANCO)
        with ic.cosa(-10, 11) as s:
            s.e(0, 0, 4.4, mat="bianco", b=2.4), s.d(-1, 0, MAT["grigio"][3]), s.d(1, -1, MAT["grigio"][3]), s.d(0, 2, MAT["grigio"][3])
    else:
        with ic.cosa(0, -6) as s:             # l'anello con tutte le chiavi del salone
            s.a(0, 0, 9, 0, 360, 2.4, "oro")
        for a, m in ((-50, "oro"), (-22, "argento"), (6, "ottone"), (34, "argento")):
            with ic.cosa(*giro(0, -6, 9, 90 + a * 0.8), rot=a * 0.8) as s:
                s.e(0, 2, 3.4, mat=m, b=1.4), s.e(0, 1, 1, mat=NERO, s=0), s.r(-1, 4.4, 2.2, 11, m, b=1), s.r(1, 11, 2.4, 1.6, m, b=0), s.r(1, 13.6, 1.8, 1.6, m, b=0)
        with ic.cosa(0, -15) as s:            # il fiocco del regalo
            for v in (-1, 1):
                s.piena([(0, 0), (v * 7, -5), (v * 11, -2), (v * 10, 4), (v * 5, 3)], "rosso", b=2), s.p([(0, 1), (v * 6, 9), (v * 2.6, 9)], "rosso", b=1)
            s.e(0, 0, 2.8, mat="rosso", b=1.4, t=1)


def sam(ic, g):
    """Il banco dei ricambi e la domenica di corse: il catalogo, la scatola giusta, la radio, il giro con la bandiera."""
    if g == 0:
        with ic.cosa(0, 6) as s:              # il catalogo aperto, spesso così
            for v in (-1, 1):
                s.piena([(0, 6), (0, -7), (v * 8, -10), (v * 18, -8), (v * 18, 5), (v * 8, 3)], "carta", b=1.6, t=0.4)
                for k in range(4):
                    s.l(v * 4, -5.4 + k * 2.6, v * 15, -6.4 + k * 2.6, 1, c(ASFALTO, 9), s=0)
            s.r(-18, 5.4, 36, 3, "rosso", b=1), s.r(-0.6, -8, 1.4, 15, MAT["carta"][1], s=0)
        with ic.cosa(3, -10, rot=30) as s:
            s.r(-1.6, -9, 3.4, 15, "giallo", b=1), s.p([(-1.6, 6), (1.8, 6), (0, 10)], "carta", b=0.6), s.r(-1.6, -10.6, 3.4, 2.4, "rosa", b=1)
    elif g == 1:
        with ic.cosa(0, 4) as s:
            s.p([(-16, -4), (0, -9), (16, -4), (0, 1)], "cuoio", b=1, t=1.4), s.p([(-16, -4), (0, 1), (0, 14), (-16, 8)], "cuoio", b=1.4, t=0.6), s.p([(16, -4), (0, 1), (0, 14), (16, 8)], "cuoio", b=1.4, t=-0.4), s.p([(-13, 0), (-4, 3), (-4, 9), (-13, 6)], "carta", b=0.6), s.d(-11, 3, NERO, 2, 1), s.d(-8, 4, NERO, 3, 1), s.d(-11, 5, ROSSO, 5, 1)
        with ic.cosa(0, -11) as s:            # il punto interrogativo che resta
            s.t(0, 0, "?", AMBRA, 2)
    elif g == 2:
        with ic.cosa(0, 5) as s:
            s.l(10, -9, 17, -21, 1.2, "argento"), s.e(17, -21, 1.4, mat="argento"), s.r(-18, -9, 36, 20, "rosso", b=2.4, rad=3), s.e(-8, 1, 7, mat="ottone", b=1.4)
            for y in (-3, -0.6, 1.8, 4.2):
                s.r(-13, y, 10, 1, NERO, s=0)
            s.r(2, -6, 13, 6, MAT["carta"][5], s=0), s.r(9, -6, 1, 6, ROSSO, s=0), s.e(5, 6, 2.2, mat="argento", b=1), s.e(12, 6, 2.2, mat="argento", b=1)
        with ic.cosa(ombra=False) as s:       # la voce che non prende fiato
            for q in (4, 7.4, 10.8):
                s.a(-12, -9, q, 215, 300, 1.4, "giallo")
    else:
        terra(ic, 11)
        with ic.cosa(-1, 13, 0.92) as s:
            torino(s, "rosso", numero="17")
        with ic.cosa(7, -1) as s:
            bandiera(s, -5, 4, 17, 11, 20)


def bombetta(s, mat="nero"):
    s.piena([(-11, 1), (-11, -7), (-7, -14), (0, -16), (7, -14), (11, -7), (11, 1)], mat, b=4.4, t=1), s.r(-11.4, -4, 22.8, 5, "granata", b=1.4), s.curva([(-17, -1), (-13, 3), (0, 4.4), (13, 3), (17, -1)], 3, mat, t=1.4), s.l(-5, -12, -2, -13.6, 1.4, MAT[mat][6], s=0)


def wendell(ic, g):
    """La partita doppia: il registro in pari, la calcolatrice, la bombetta che vola, e la prima colonna in rosso."""
    def registro(s, rosso_):
        s.r(-17, -13, 34, 27, "bosco", b=1.6, t=-0.4), s.r(-15.4, -14, 15, 26, "carta", b=1), s.r(0.4, -14, 15, 26, "carta", b=1), s.r(-0.4, -14, 1, 26, MAT["carta"][0], s=0)
        for v in (-15, 1):
            for k in range(7):
                s.r(v + 1, -11 + k * 3, 6 + (k * 5) % 3, 1, c(ASFALTO, 9), s=0), s.r(v + 10, -11 + k * 3, 3, 1, rosso_ if v > 0 else c(MARE, 6), s=0)
            s.r(v + 1, 9, 12, 1, NERO, s=0)
    if g == 0:
        with ic.cosa(0, 1) as s:
            registro(s, VERDE_VIVO)
        with ic.cosa(8, 6, rot=36) as s:
            s.r(-1.2, -13, 2.6, 13, "granata", b=1), s.p([(-1.2, 0), (1.4, 0), (0, 5)], "oro", b=0.6)
    elif g == 1:
        with ic.cosa(0, -8) as s:             # la striscia
            s.piena([(-5, 6), (-5, -4), (0, -11), (8, -10), (9, -5), (4, -4), (5, 6)], "bianco", b=1.4, t=0.6)
            for k in range(3):
                s.d(-3, -2 + k * 3, NERO, 4, 1)
        with ic.cosa(0, 6) as s:
            s.p([(-13, -9), (13, -9), (17, 11), (-17, 11)], "notte", b=2, t=1), s.r(-10, -7.4, 20, 5, NERO, s=0), s.t(1, -5, "0.0", VERDE_VIVO)
            for j in range(3):
                for i in range(5):
                    s.e(-9.6 - j * 0.6 + i * (4.6 + j * 0.3), 0.6 + j * 3.6, 1.5, mat="rosso" if i == 4 else "bianco", b=0.6)
            s.l(16, 2, 21, -8, 2, "argento"), s.e(21, -8, 2.4, mat="rosso", b=1)
    elif g == 2:
        with ic.cosa(3, -3, rot=24) as s:
            bombetta(s)
        with ic.cosa(ombra=False) as s:
            for y, l in ((-6, 7), (0, 10), (6, 8)):
                s.curva([(-20, y), (-20 + l * 0.6, y - 1.4), (-20 + l, y)], 1.4, "nuvola", t=1)
            s.curva([(-14, 15), (-6, 12), (2, 15), (10, 13), (16, 15)], 1.6, "nuvola", t=1)
    else:
        with ic.cosa(0, 1) as s:
            registro(s, ROSSO)
        with ic.cosa(1, 0) as s:              # la freccia in giù, a scalini
            s.via([(-13, -9), (-6, -4), (-3, -7), (5, 3), (8, 0), (13, 8)], 2.6, "rosso", t=0.6), s.p([(16, 12), (9, 11), (15, 5)], "rosso", b=1, t=0.6)
        with ic.cosa(-11, -13, 0.6, rot=-16) as s:
            bombetta(s)


# ==================================================================================================== LE SAGOME DELLE SEI AUTO: il pavimento è in y = 0, il muso a destra

def finestre(s, *pp):
    for p in pp:
        s.p(p, "vetro", b=1, t=0.4)


def silver(s, mat="granata", tetto=None, giu_=0.0):
    """La Chieftain del '50: il muso lungo e alto, il tetto tondo a metà, le strisce d'argento sul cofano e il fregio d'ambra in punta."""
    y = giu_
    s.piena([(-14, -11 + y), (-11, -15.6 + y), (-6, -18.4 + y), (0, -18.8 + y), (4.4, -17 + y), (8, -11 + y)], tetto or mat, b=2.8)
    finestre(s, [(-10, -12 + y), (-7.6, -15.4 + y), (-3.4, -16.6 + y), (-2, -16.6 + y), (-2, -12 + y)], [(-0.6, -12 + y), (-0.6, -16.6 + y), (2.6, -16 + y), (5.6, -12 + y)])
    s.piena([(-21, -7 + y), (-18.6, -10.6 + y), (-12, -12 + y), (-2, -11.6 + y), (7, -12.6 + y), (16, -12.6 + y), (20.6, -10.6 + y), (22, -7 + y), (21, -3 + y * 0.5), (0, -2.4 + y * 0.4), (-20, -3 + y * 0.4), (-22, -5 + y)], mat, b=2.8)
    s.via([(7, -12.6 + y), (13, -12.8 + y), (19, -11.4 + y)], 1.2, "argento", s=0, t=1.4), s.via([(-19, -10.4 + y), (-15, -11.8 + y)], 1.2, "argento", s=0, t=1.4)
    s.via([(-19, -6 + y), (-2, -6.4 + y), (17, -6.6 + y)], 1, "argento", s=0), s.l(-0.6, -11 + y, -0.6, -4 + y * 0.4, 1, giu(mat), s=0), s.d(17, -14.4 + y, AMBRA, 3, 1), s.d(18, -13.4 + y, AMBRA, 2, 1)
    s.e(20.4, -8.4 + y, 2, mat="argento", b=1), s.e(20.8, -8.4 + y, 1.2, mat=CREMA, s=0), s.r(18, -5 + y * 0.6, 5.4, 2.2, "argento", b=1), s.r(-23, -5 + y * 0.6, 5, 2.2, "argento", b=1), s.d(-21.6, -8 + y, ROSSO, 1, 2)
    gomma(s, -12.6, -3.8, 4.2), gomma(s, 13, -3.8, 4.2)


def victoria(s, mat="turchese", tetto="bianco"):
    """La Victoria del '55: il tetto rigido senza montante, la saetta che scende sulla porta, la visierina sul faro."""
    s.p([(-12.4, -11), (-9.6, -15.6), (-7, -16.8), (3.4, -16.8), (5.6, -15.6), (8.6, -11)], tetto, b=2)
    finestre(s, [(-8.6, -11.6), (-7, -15), (-1.6, -15.4), (-1.6, -11.6)], [(-0.6, -11.6), (-0.6, -15.4), (3, -15.4), (4.4, -14.6), (6.6, -11.6)])
    m = s.M_p([(-22, -12.4), (-18, -12), (-11, -11.6), (9, -11.4), (18.6, -11.6), (21.6, -10.4), (21, -6), (21.4, -3), (18, -2.6), (-20, -2.6), (-21.8, -5), (-21, -8.6)])
    s.metti(m, mat, 2.2), s.metti(m & (s.V < -7.4 + 0.02 * s.U) & (s.U < 1) & (s.V > -11.4), tetto, 1, s=0)
    s.via([(21, -8.4), (3, -8), (0.4, -5), (-2.4, -7.6), (-21, -7)], 1.1, "argento", s=0, t=1.4)
    s.e(20, -9.4, 2.1, mat="argento", b=1), s.e(20.4, -9.4, 1.2, mat=CREMA, s=0), s.p([(18, -12), (23, -11.4), (21, -10.8)], "argento", b=0.6), s.e(-21, -8, 1.9, mat="argento", b=1), s.e(-21.2, -8, 1.2, mat=ROSSO, s=0)
    s.r(17.6, -5, 5.6, 2.2, "argento", b=1), s.r(-23, -5, 5.4, 2.2, "argento", b=1)
    gomma(s, -12.6, -3.8, 4.2), gomma(s, 12.8, -3.8, 4.2)


def ogiva(s, mat="bianco", tetto=None, accesa=False):
    """La Monterey del '60: cinque metri e mezzo, il tetto sottile, la scanalatura sul fianco e in coda l'ogiva rossa."""
    s.p([(-9.6, -10.6), (-7, -14.6), (-4.6, -15.4), (4.6, -15.4), (6.6, -14.4), (10, -10.6)], tetto or mat, b=1.6, t=0.6)
    finestre(s, [(-6.6, -11), (-5.4, -14), (-0.8, -14.2), (-0.8, -11)], [(0.4, -11), (0.4, -14.2), (4.6, -14.2), (5.8, -13.4), (8, -11)])
    s.p([(-24, -10), (-20, -11.4), (-9, -11), (10, -10.8), (21, -10.8), (24.4, -9.4), (23.6, -6.4), (24, -3), (21, -2.6), (-22, -2.6), (-24, -5), (-23, -7.4)], mat, b=2.2)
    s.p([(-23, -7.6), (3, -7.2), (6, -6.2), (3, -5.2), (-23, -5)], "argento", b=0.8, t=0.4), s.via([(6, -8.4), (22, -8.6)], 1, "argento", s=0)
    s.piena([(-26, -9), (-22, -10.4), (-17, -9), (-22, -7.6)], "argento", b=1), s.piena([(-27.4, -9), (-24, -10), (-21, -9), (-24, -8)], "rosso", b=1, t=2 if accesa else 0.6)
    s.e(22.4, -8.4, 1.5, mat="argento", b=0.6), s.d(22, -9, CREMA, 2, 1), s.r(20, -5, 5.6, 2, "argento", b=1), s.r(-25.4, -4.8, 5.4, 2, "argento", b=1)
    gomma(s, -13.4, -3.6, 3.9), gomma(s, 14.6, -3.6, 3.9)


def anatra(s, mat="rosso", incavo="bianco", tetto=None, pilota="mogano"):
    """La Corvette del '61: i quattro fari davanti, l'incavo chiaro sul fianco, e dietro la coda nuova, tesa e corta."""
    if tetto:
        s.piena([(-7, -10), (-6, -14), (-1, -16), (4, -14.6), (7, -10)], tetto, b=2), finestre(s, [(-1.6, -10.6), (-1, -14), (2.8, -13.4), (5, -10.6)])
    else:
        s.p([(3, -10), (5.4, -14.4), (6.6, -14.2), (6.4, -10)], "vetro", b=0.6, t=1), s.r(-4, -13.4, 4, 4, "pelle", b=1), s.r(-4.6, -11.6, 5.4, 3, "bianco", b=1), s.e(-2, -14.4, 2.6, mat=pilota, b=1.6)
    s.piena([(-20.6, -10.4), (-15, -11), (-8, -10.4), (2, -10.2), (9, -11.6), (15.6, -11.8), (20, -9.6), (20.6, -6), (19, -2.8), (0, -2.4), (-17, -2.8), (-19.4, -5), (-19.6, -8)], mat, b=2.6)
    s.piena([(1, -9), (11, -9.4), (9.4, -6), (4, -4.2), (-3, -4), (0, -6)], incavo, b=1.2), s.via([(-19, -8.8), (-9, -8.4)], 1, "argento", s=0)
    for x in (18.4, 20.4):
        s.e(x, -8.6, 1.3, mat="argento", b=0.6), s.d(x - 0.4, -9, CREMA)
    for x in (-19.6, -17.4):
        s.d(x, -7.6, ROSSO, 1, 2)
    s.r(18, -4.6, 3.4, 1.8, "argento", b=1), s.r(-20.6, -4.6, 3.6, 1.8, "argento", b=1)
    gomma(s, -11.6, -3.8, 4.1), gomma(s, 12.4, -3.8, 4.1)


def torino(s, mat="rosso", numero=None, striscia="bianco"):
    """La Torino GT del '68: il tetto che scende dritto fino in coda, la fascia a C dietro la ruota anteriore, il muso lungo."""
    s.p([(-22.6, -10), (-9, -14.6), (-4, -15.4), (2.4, -15.2), (8.6, -10.4)], mat, b=2.2, t=0.4)
    finestre(s, [(-10.4, -11), (-8.4, -13), (-2.8, -13.8), (-2.8, -11)], [(-1.6, -11), (-1.6, -13.9), (1.8, -13.8), (5.8, -11)])
    s.p([(-23.6, -10.4), (-12, -10.8), (8, -10.6), (21, -10), (24, -8.4), (22.6, -4.6), (21, -2.8), (-21, -2.8), (-23.4, -5)], mat, b=2.2)
    if striscia:
        s.via([(-22, -9), (19, -8.8)], 1.1, striscia, s=0, t=1), s.via([(19, -8.8), (20.4, -7), (19, -5.2)], 1.1, striscia, s=0, t=1), s.via([(19, -5.2), (-7, -5.2)], 1.1, striscia, s=0, t=1)
    s.p([(9, -10.6), (13, -12), (17, -10.4)], "nero", b=0.6, t=1), s.d(22, -8.6, CREMA, 2, 2), s.d(-23.6, -8, ROSSO, 2, 2), s.r(20.4, -4.8, 3.4, 1.6, "argento", b=0.6), s.r(-24, -4.8, 3.6, 1.6, "argento", b=0.6)
    gomma(s, -13, -3.7, 4.1, "argento", "bianca"), gomma(s, 14, -3.7, 4.1, "argento", "bianca")
    if numero:
        s.e(-0.6, -7, 4.6, 3.6, "bianco", b=0.6), scritta(s, -0.4, -6.8, numero, NERO)


def fenice(s, mat="arancio", tetto=None, striscia=None):
    """La Firebird del '69: corta e larga, il paraurti a becco, il contagiri sul cofano, le quattro feritoie sul parafango."""
    s.p([(-13, -10), (-9.4, -14), (-6, -15.4), (1.4, -15.2), (7.4, -10)], tetto or mat, b=2)
    finestre(s, [(-8.4, -10.8), (-6, -13.8), (-2.6, -14), (-2.6, -10.8)], [(-1.4, -10.8), (-1.4, -14), (1, -13.8), (4.8, -10.8)])
    s.piena([(-20.6, -10.6), (-15, -11), (-8, -10.6), (7, -10.6), (15, -10.8), (19.6, -9.8), (22.6, -7.4), (20.4, -4), (18, -2.8), (-18, -2.8), (-20.6, -5)], mat, b=2.4)
    s.via([(-20, -5.4), (19, -5.4)], 1, giu(mat, 1), s=0), s.p([(9.6, -10.6), (10.2, -12.8), (12.4, -12.6), (13, -10.6)], "nero", b=0.6, t=1), s.d(10, -12.4, CREMA)
    for i in range(3):
        s.r(-8.6 - i * 2.2, -8.6, 1, 2, NERO, s=0)
    if striscia:
        s.via([(-20, -9), (18, -8.8)], 1.2, striscia, s=0, t=1)
    s.p([(19, -9.4), (23.4, -7.6), (22.4, -5), (18.6, -5.6)], "argento", b=0.8), s.d(19.4, -8, CREMA, 2, 2), s.r(-21.4, -9, 2, 3, "rosso", b=0, t=0.6), s.p([(-21.6, -11.4), (-15, -11.8), (-15, -10.8), (-21, -10.6)], mat, b=0.6, t=1)
    gomma(s, -12, -3.8, 4.2, "argento", "bianca"), gomma(s, 12.6, -3.8, 4.2, "argento", "bianca")


# ==================================================================================================== PONTIAC 1950

def fregio(s, acceso=False):
    """Il fregio del cofano: un'ala d'ambra sul piedistallo cromato, con le cinque strisce dietro. Base in y = 10."""
    s.p([(-15, 10), (-10, 6), (12, 5), (15, 10)], "argento", b=1.6)
    s.piena([(14, -3), (8, -8), (0, -10), (-10, -9), (-17, -12), (-14, -5), (-9, -1), (-4, 5), (6, 6), (11, 2)], "giallo" if acceso else "arancio", b=3, t=0.8 if acceso else -0.4)
    for y in (-7, -4, -1):
        s.via([(-13 + (y + 7) * 0.9, y - 1.4), (2, y + 0.6)], 1, MAT["giallo" if acceso else "arancio"][1], s=0)
    s.e(8.6, -3, 1.2, mat=NERO, s=0)


def silver_km(ic, g):
    """Otto cilindri in fila, il muso che spunta dal bordo, le strisce cromate, la strada dritta."""
    if g == 0:
        with ic.cosa(0, 4) as s:
            for i in range(8):                # gli otto pistoni, che salgono e scendono
                x, h = -17.6 + i * 5, (0, -4, -7, -4, 0, -4, -7, -4)[i]
                s.r(x - 2, -4 + h, 4.2, 5.4, "argento", b=1.2), s.r(x - 2, -2.8 + h, 4.2, 1, NERO, s=0), s.l(x, 1 + h, x, 9, 1.6, "acciaio")
            s.r(-20, 8, 40, 4, "ferro", b=1.4, t=1)
    elif g == 1:
        terra(ic, 10)
        with ic.cosa(9, 13, 1.28) as s:
            silver(s, "petrolio", "bianco")
        with ic.cosa(ombra=False) as s:
            for y in (-14, -10):
                s.l(-19, y, -13, y, 1.2, "bianco")
    elif g == 2:
        with ic.cosa(0, 5) as s:              # il cofano dall'alto, con le cinque strisce che bruciano
            s.piena([(-15, 14), (-14, -4), (-8, -15), (0, -18), (8, -15), (14, -4), (15, 14)], "granata", b=4)
            for x in (-5, -2.5, 0, 2.5, 5):
                s.l(x * 0.6, -16, x, 13, 1.2, "argento", s=0, t=2)
        luccica(ic, 0, -9), luccica(ic, 5, 6, 1), luccica(ic, -5, 0, 1)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-3, -5), (3, -5), (24, 24), (-24, 24)], c(ASFALTO, 4), s=0)
            for a, b, w in ((-4, 0, 1), (2, 7, 2), (10, 18, 3)):
                s.r(-w / 2, a, w, b - a, AMBRA, s=0)
            s.e(0, -8, 6, mat="osso", b=2)
        with ic.cosa(0, 9) as s:              # di spalle, con le strisce fin sul baule
            s.piena([(-12, 6), (-12, -2), (-8, -8), (0, -10), (8, -8), (12, -2), (12, 6)], "granata", b=3), s.piena([(-6, -4), (-4, -8), (4, -8), (6, -4)], "vetro", b=1), s.r(-13, 5, 26, 3, "argento", b=1.2), s.e(-9.4, 1.6, 1.8, mat=ROSSO), s.e(9.4, 1.6, 1.8, mat=ROSSO)
            for x in (-2, 0, 2):
                s.r(x - 0.4, -3, 1, 7, "argento", b=0, s=0, t=1)


def silver_cavalli(ic, g):
    """L'otto cresce: contato, con due carburatori, con la testata d'alluminio, e poi via, al suo posto un V."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            otto(s, "petrolio")
        with ic.cosa(0, 14) as s:
            s.r(-8, -4, 16, 8, "ottone", b=1), s.t(0, 0, "108", NERO)
    elif g == 1:
        with ic.cosa(0, 8) as s:
            otto(s, "petrolio")
        for x in (-9, 8):
            with ic.cosa(x, -6, 0.8) as s:
                s.r(-4, 0, 8, 6, "ottone", b=1.4), s.r(-5, -2.4, 10, 3, "ottone", b=1, t=1), s.e(0, -5.6, 7, 3.4, "nero", b=1.6, t=1.4), s.e(0, -7, 7, 1.6, "argento", b=0.8)
    elif g == 2:
        with ic.cosa(0, 1, rot=-12) as s:     # la testata, lunga e lucida, con le alette
            s.r(-20, -6, 40, 13, "argento", b=2)
            for i in range(8):
                s.e(-17 + i * 4.9, 0.6, 1.7, mat=NERO, s=0), s.d(-17.4 + i * 4.9, 0, AMBRA)
            for y in (-4.4, 4.6):
                s.r(-18, y, 36, 1, MAT["argento"][1], s=0)
        luccica(ic, 14, -12), luccica(ic, -14, 9, 1)
    else:
        with ic.cosa(0, 7) as s:              # la sagoma dell'otto, tratteggiata, e il V8 che ci scende dentro
            for i in range(7):
                s.r(-19 + i * 6, 8, 3.4, 1.4, AVORIO, s=0), s.r(-19 + i * 6, -6, 3.4, 1.4, AVORIO, s=0)
        with ic.cosa(0, 4) as s:
            s.p([(-13, -9), (-5, -4), (-6, 8), (-14, 0)], "turchese", b=1.6), s.p([(13, -9), (5, -4), (6, 8), (14, 0)], "turchese", b=1.6), s.p([(-6, -4), (6, -4), (6, 9), (0, 12), (-6, 9)], "turchese", b=2, t=0.6), s.e(0, 5, 3.4, mat="argento", b=1)
            s.p([(-16, -10), (-10, -13), (-4, -6), (-9, -4)], "argento", b=1.2), s.p([(16, -10), (10, -13), (4, -6), (9, -4)], "argento", b=1.2), s.r(-6, -12, 12, 7, "acciaio", b=1.4), s.e(0, -13, 9, 3.4, "argento", b=1.6)
        for x in (-19, 19):
            with ic.cosa(x, 12, ombra=False) as s:
                fiamma(s, 0, 3, 6, 11)


def silver_ambra(ic):
    """Il fregio acceso, di notte, davanti ai due fari."""
    ic.alone(0, -3, 17, 2)
    with ic.cosa(0, 0) as s:
        fregio(s, True)
    for x in (-13, 13):
        with ic.cosa(x, 13) as s:
            s.e(0, 0, 4.4, mat="argento", b=1.4), s.e(0, 0, 3, mat=CREMA, s=0)
    luccica(ic, 13, -13)


def silver_wally(ic):
    """Due Pontiac: una con il cofano spalancato, l'altra con la catena."""
    with ic.cosa(0, -1, 0.82) as s:
        silver(s, "petrolio"), s.p([(7, -12), (4, -21), (15, -22), (17, -13)], "petrolio", b=1.4, t=1), s.r(8, -14, 9, 2.4, "argento", b=0.6)
    with ic.cosa(0, 18, 0.82) as s:
        silver(s, "granata")
        for i in range(6):
            s.a(7 + i * 2.6, -11 + (i % 2), 1.2, 0, 360, 1, "giallo", s=0)
        s.r(11, -10, 5, 4.6, "ottone", b=1), s.a(13.4, -10, 1.8, 180, 360, 1, "argento")


# ==================================================================================================== FAIRLANE VICTORIA 1955

def leva(s, alta=True, pomello="bianco"):
    """La leva del cambio al pavimento, con la cuffia. Base in y = 12."""
    s.p([(-9, 12), (-3, 3), (3, 3), (9, 12)], "nero", b=1.6, t=1.4), s.l(-6, 8.6, 6, 8.6, 1, MAT["nero"][1], s=0), s.l(0, 3, 3, -9, 2.4, "argento"), s.e(3.4, -12, 5, mat=pomello, b=3)


def victoria_quarto(ic, g):
    """Dal cambio al volante al quattro marce che si è montata Erica: la leva, il pomello, l'auto che parte, i fari sullo schermo."""
    if g == 0:
        with ic.cosa(-2, 2) as s:             # il volante bianco, con la levetta di lato
            s.l(8, 2, 20, -5, 2, "argento"), s.e(20, -6, 2.8, mat="bianco", b=1.4), s.a(0, 0, 14, 0, 360, 3, "bianco"), s.l(-13, 2, 13, 2, 3, "turchese"), s.e(0, 2, 5, mat="turchese", b=2), s.e(0, 2, 2.4, mat="argento", b=1)
    elif g == 1:
        with ic.cosa(-1, 3) as s:
            leva(s)
        with ic.cosa(-12, -9) as s:
            s.l(-4, -5, -4, 5, 1.2, "bianco"), s.l(4, -5, 4, 5, 1.2, "bianco"), s.l(-4, 0, 4, 0, 1.2, "bianco")
    elif g == 2:
        with ic.cosa(0, 0) as s:              # il pomello da vicino
            s.e(0, 0, 16, mat="bianco", b=9), s.a(0, 0, 12.6, 0, 360, 1, "turchese", s=0)
            for x in (-5, 5):
                s.l(x, -6, x, 6, 1.4, NERO, s=0)
            s.l(-5, 0, 5, 0, 1.4, NERO, s=0), s.t(-5, -9, "1", NERO), s.t(5, -9, "3", NERO), s.t(-5, 9.6, "2", NERO), s.e(5, 9.4, 4, mat="rosso", b=1), s.t(5, 9.6, "4", BIANCO)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-17, -15), (17, -15), (15, 0), (-15, 0)], "carta", b=1, t=0.8), s.p([(-10, -6), (-5, -12), (2, -10), (8, -13), (15, -4), (15, 0), (-15, 0)], c(CIELO, 6), s=0)
        terra(ic, 9)
        with ic.cosa(0, 13, 0.94, rot=-5) as s:
            victoria(s, "turchese", "bianco")
        scia(ic, ((-20, 14, 5), (-20, 17, 7)))


def victoria_cupola(ic, g):
    """Il tachimetro con la cupola di plastica trasparente: la luce del cielo ci passa attraverso."""
    if g in (0, 2):
        with ic.cosa(0, 4) as s:
            s.r(-20, 4, 40, 9, "turchese", b=1.6), s.r(-20, 4, 40, 1.4, "argento", b=0, t=1), s.piena([(-15, 5), (-13, -6), (-6, -12), (0, -13), (6, -12), (13, -6), (15, 5)], "vetro" if g == 0 else "notte", b=3, t=0.6 if g == 0 else 0)
            for i in range(7):
                a = math.radians(200 + i * 23.3)
                s.l(10 * math.cos(a), 4 + 11 * math.sin(a), 12.4 * math.cos(a), 4 + 13.4 * math.sin(a), 1, BIANCO, s=0)
            s.l(0, 4, 7, -5, 1.6, "rosso", s=0), s.e(0, 4, 2.4, mat="argento", b=1)
            if g == 2:
                for x, y in ((-6, -8), (2, -10), (-9, -2), (6, -8), (-2, -4), (9, -2)):
                    s.d(x, y, AVORIO)
                s.e(-5, -3, 1.8, mat=CREMA, s=0)
    elif g == 1:
        with ic.cosa(0, 2) as s:              # il divano a due colori
            s.r(-19, -12, 38, 16, "bianco", b=3, rad=4), s.r(-16, -9, 32, 13, "turchese", b=2, rad=2), s.r(-20, 3, 40, 11, "bianco", b=3, rad=3), s.r(-17, 4, 34, 7, "turchese", b=2, rad=2)
            for x in range(-12, 14, 5):
                s.l(x, -8, x, 3, 1, MAT["turchese"][1], s=0), s.l(x, 5, x, 10, 1, MAT["turchese"][1], s=0)
    else:
        with ic.cosa(0, 0) as s:              # il parabrezza panoramico e il mare di fuori
            s.piena([(-20, 5), (-18, -9), (-8, -13), (8, -13), (18, -9), (20, 5)], "argento", b=1.6), s.piena([(-18, 4), (-16, -8), (-7, -11), (7, -11), (16, -8), (18, 4)], c(CIELO, 7), s=0)
            s.e(5, -3, 5, mat=CREMA, s=0), s.metti(s.M_r(-18, -1, 36, 5) & s.M_p([(-18, 4), (-17, -8), (17, -8), (18, 4)]), c(MARE, 5), s=0), s.r(3, 0, 5, 1, CREMA, s=0), s.r(-21, 4, 42, 10, "turchese", b=2), s.r(-21, 4, 42, 1.6, "bianco", b=0)
            s.a(-8, 12, 8, 180, 360, 2, "bianco"), s.r(6, 7, 10, 4, NERO, s=0), s.r(7, 8, 8, 1, AMBRA, s=0)


def victoria_saetta(ic):
    """La portiera a due colori, con la saetta cromata che la taglia."""
    with ic.cosa(0, 2) as s:
        s.p([(-15, -4), (-12, -17), (15, -17), (17, -4)], "argento", b=1.2), s.p([(-12.6, -5), (-10, -15), (13, -15), (14.4, -5)], "vetro", b=2, t=0.6), s.l(-7, -6, -3, -14, 1.4, BIANCO, s=0)
        m = s.M_r(-17, -5, 34, 20, 2)
        s.metti(m, "turchese", 2.4, t=0.4), s.metti(m & s.M_p([(-17, -5), (17, -5), (17, 3), (10, 3), (6, 10), (1, 5), (-17, 5)]), "bianco", 1, s=0)
        s.via([(-17, 5), (1, 5), (6, 10.6), (10.4, 2.6), (17, 2.6)], 2.2, "argento", t=1), s.r(8, -2, 7, 2, "argento", b=1, t=1), s.e(8, -1, 1.6, mat="argento", b=1)
    luccica(ic, 6, 9), luccica(ic, -13, -10, 1)


def victoria_eddie(ic):
    """La '57 davanti nel listino, la '55 davanti in strada."""
    with ic.cosa(-3, 0, 0.8) as s:
        fairlane(s, "nero", "bianco")
    with ic.cosa(3, 17, 0.9) as s:
        victoria(s, "rosa", "bianco")
    with ic.cosa(12, -12) as s:
        s.r(-7, -4, 14, 9, "rosso", b=1.2, rad=1), s.t(0, 0.6, "-2", BIANCO)


# ==================================================================================================== MERCURY MONTEREY 1960

def ogiva_km(ic, g):
    """Il fanale, il metro che non basta, il serbatoio, la nave."""
    if g == 0:
        with ic.cosa(1, 0) as s:              # il fanale posteriore, da vicino: un'ogiva
            s.piena([(18, -9), (6, -10), (-6, -6), (-12, 0), (-6, 6), (6, 10), (18, 9)], "argento", b=4), s.piena([(8, -6), (0, -5.6), (-9, -3), (-17, 0), (-9, 3), (0, 5.6), (8, 6)], "rosso", b=3, t=1)
            for x in (-6, -1, 4):
                s.a(x + 8, 0, 9.4, 140, 220, 1, MAT["rosso"][1], s=0)
        with ic.cosa(ombra=False) as s:
            for y in (-8, 0, 8):
                s.l(-22, y * 1.2, -18, y, 1, CORALLO, s=0)
    elif g == 1:
        terra(ic, 5)
        with ic.cosa(0, 8, 0.82) as s:
            ogiva(s, "acqua", "bianco")
        with ic.cosa(0, 14) as s:             # il metro da sarta, che finisce prima
            s.r(-19, -2.4, 32, 5, "giallo", b=1)
            for i in range(8):
                s.r(-17 + i * 4, -2.4, 1, 2 + (i % 2), NERO, s=0)
            s.r(12, -3, 2.4, 6.4, "argento", b=1)
    elif g == 2:
        with ic.cosa(-3, 1) as s:             # la pompa e i numeri che corrono
            s.r(-8, -16, 16, 31, "rosso", b=2.4, rad=2), s.r(-6, -13, 12, 9, MAT["carta"][5], s=0), s.t(0, -8.6, "20", NERO), s.r(-10, 14, 20, 3, "ferro", b=1, t=1), s.e(0, 4, 4, mat="bianco", b=1), s.d(-1, 3, ROSSO, 2, 3)
            s.curva([(8, -4), (15, -8), (16, 4), (13, 11), (17, 13)], 2, "nero", t=1.4), s.r(14, -12, 6, 3, "argento", b=1)
        for y in (-3, 3, 9):
            ic.pixel(18, y, ACQUA), ic.pixel(18, y + 1, ACQUA)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 16, c(MARE, 3), s=0)
            for i in range(9):
                s.r(-20 + (i * 11) % 38, 11 + (i * 3) % 8, 4, 1, c(MARE, 8), s=0)
        with ic.cosa(0, 13, 0.92) as s:       # al posto delle ruote, l'onda di prua
            ogiva(s, "bianco", "rosso", True)
            for x, m in ((-6, "rosso"), (0, "rosso")):
                s.r(x, -21, 4, 6, m, b=1), s.r(x, -21, 4, 1.8, NERO, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(20, 12, 3), (16, 13.4, 3), (10, 14, 2.6), (-14, 14, 2.6), (-20, 13, 2.8), (2, 14.4, 2.4), (-6, 14.4, 2.4)], "nuvola", b=2)
            s.nuvola([(-12, -11, 2.4), (-16, -13, 3)], "grigio", b=2)


def razzo(s, mat="bianco"):
    s.piena([(20, 0), (13, -5), (0, -6), (-12, -5), (-12, 5), (0, 6), (13, 5)], mat, b=4), s.piena([(20, 0), (13.6, -4.6), (10, -5), (10, 5), (13.6, 4.6)], "rosso", b=2), s.e(4, 0, 2.6, mat="vetro", b=1), s.p([(-12, -5), (-17, -11), (-6, -6)], "rosso", b=1), s.p([(-12, 5), (-17, 11), (-6, 6)], "rosso", b=1), s.r(-14, -3.4, 2.4, 7, "ferro", b=1)


def ogiva_velocita(ic, g):
    """Prima spinge come un rimorchiatore, poi il vento, poi il razzo, poi l'orbita."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 8, 48, 18, c(MARE, 4), s=0)
        with ic.cosa(0, 3) as s:
            s.piena([(-18, -1), (17, -3), (20, 1), (15, 8), (-15, 8)], "rosso", b=2), s.r(-6, -10, 12, 9, "bianco", b=1.4), s.r(-4, -8, 3, 3.4, "vetro", b=0), s.r(1, -8, 3, 3.4, "vetro", b=0), s.r(-13, -13, 5, 12, "nero", b=1.4, t=1), s.r(-13, -11, 5, 2, "giallo", b=0)
            for x in (-12, -4, 4, 12):
                s.a(x, 3, 2, 0, 360, 1.4, "gomma", t=1)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-14, -13, 3), (-18, -16, 3.4)], "grigio", b=2), s.nuvola([(18, 11, 3), (12, 12, 2.4), (-16, 12, 2.6), (-4, 13, 2.4), (4, 13, 2.4)], "nuvola", b=2)
    elif g == 1:
        with ic.cosa(-1, 5) as s:             # il finestrino aperto e il foulard che scappa
            s.piena([(-19, 8), (-15, -14), (10, -14), (18, 8)], "acqua", b=2), s.piena([(-15, 6), (-12, -11), (8, -11), (14, 6)], c(MARE, 1), s=0), s.r(-20, 7, 40, 6, "acqua", b=1.6), s.r(-20, 7, 40, 1.4, "argento", b=0)
        with ic.cosa(-4, -1) as s:
            s.piena([(12, 2), (6, -4), (-2, -3), (-8, -8), (-16, -6), (-11, -2), (-17, 2), (-8, 3), (-2, 1), (5, 5)], "rosso", b=2.4)
            for x, y in ((6, 0), (0, -1), (-6, -3), (-11, 0)):
                s.d(x, y, BIANCO)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, y in ((-14, -15), (4, -18), (15, 8), (-17, 4), (17, -13), (-4, 17)):
                s.d(x, y, AVORIO)
        with ic.cosa(4, -4, rot=-36) as s:
            razzo(s), s.p([(-14, -3), (-14, 3), (-26, 0)], "arancio", b=1.4, t=1), s.p([(-14, -1.6), (-14, 1.6), (-20, 0)], c(LUCI, 13), s=0)
        with ic.cosa(-12, 14, 0.7, rot=20) as s:  # il primo stadio che se ne va
            s.r(-9, -5, 15, 10, "bianco", b=2.4), s.r(-9, -5, 3, 10, "ferro", b=1)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.e(-2, 18, 26, 14, "acqua", b=5), s.piena([(-14, 9), (-6, 7), (-2, 11), (-9, 15)], "bosco", b=1, t=1), s.piena([(6, 8), (13, 10), (10, 15), (4, 13)], "bosco", b=1, t=1)
            for x, y in ((-14, -15), (4, -18), (17, -4), (-18, -3), (17, -14)):
                s.d(x, y, AVORIO)
        with ic.cosa(0, -2, 0.82, rot=-12) as s:
            ogiva(s, "argento", "bianco", True)
        with ic.cosa(ombra=False) as s:
            s.a(0, 16, 24, 206, 250, 1.2, "giallo")


def ogiva_turno(ic):
    """L'orologio del cartellino: le sei del mattino."""
    with ic.cosa(0, -1) as s:
        s.r(-14, -17, 28, 31, "legno", b=2, rad=2, t=1), s.e(0, -6, 9.4, mat="argento", b=1.2), s.e(0, -6, 7.8, mat=MAT["carta"][5], s=0)
        for a in range(0, 360, 90):
            s.d(*[v - 0.5 for v in giro(0, -6, 6.4, a)], NERO)
        s.l(0, -6, 0, -12, 1.2, NERO, s=0), s.l(0, -6, 0, -2, 1.4, NERO, s=0), s.r(-9, 6, 18, 2.4, NERO, s=1)
    with ic.cosa(0, 12) as s:
        s.r(-7, -5, 14, 13, "carta", b=1), s.r(-7, -5, 14, 2, "turchese", b=0), s.t(0, 2.6, "60", ROSSO)


def ogiva_ralph(ic):
    """La '54 e la '60, sorella piccola e sorella grande."""
    with ic.cosa(-3, -1, 0.8) as s:
        monterey(s, "bosco")
    with ic.cosa(0, 17, 0.9) as s:
        ogiva(s, "acqua", "bianco")
    with ic.cosa(0, -15) as s:
        s.r(-13, -4, 26, 8, "rosso", b=1.2, rad=1), s.t(0, 0.4, "+15", BIANCO)


# ==================================================================================================== CORVETTE 1961

def coda(s, mat="rosso", accesi=4):
    """La coda della '61 da dietro: tesa, con quattro fanalini tondi. Prima, tonda, ne aveva due."""
    s.piena([(-19, 8), (-19, -4), (-14, -9), (0, -10), (14, -9), (19, -4), (19, 8)], mat, b=3), s.via([(-17, -5), (0, -6.4), (17, -5)], 1, giu(mat, 1), s=0)
    for i, x in enumerate((-14.4, -8.4, 8.4, 14.4)):
        s.e(x, 0.6, 2.9, mat="argento", b=1), s.e(x, 0.6, 2, mat=ROSSO if i < accesi else c(LUCI, 0), s=0), s.d(x - 0.6, -0.4, CORALLO if i < accesi else c(LUCI, 1))
    s.r(-4, 0, 8, 5, "carta", b=0.6), s.r(-19, 6.4, 13, 3, "argento", b=1.2), s.r(6, 6.4, 13, 3, "argento", b=1.2), s.r(-15, 9.4, 5, 3, "gomma", b=1), s.r(10, 9.4, 5, 3, "gomma", b=1), s.e(0, -5, 2.2, mat="bianco", b=0.6)


def papero(s, x=0, y=0, k=1.0):
    s.piena([(x - 13 * k, y - 4 * k), (x - 9 * k, y + 1 * k), (x + 1 * k, y - 1 * k), (x + 4 * k, y - 5 * k), (x + 9 * k, y + 1 * k), (x + 6 * k, y + 8 * k), (x - 6 * k, y + 8 * k), (x - 12 * k, y + 3 * k)], "bianco", b=3), s.e(x + 6 * k, y - 8 * k, 5 * k, mat="petrolio", b=2.4), s.p([(x + 10 * k, y - 9 * k), (x + 16 * k, y - 7 * k), (x + 10 * k, y - 5.4 * k)], "giallo", b=1), s.d(x + 7 * k, y - 9.4 * k, BIANCO), s.via([(x + 2 * k, y - 3.4 * k), (x + 8 * k, y - 3 * k)], 1.2, "bianco", s=0)


def anatra_quarto(ic, g):
    """I quattro fanalini, l'anatra vera, l'ugello, il volo radente."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            coda(s)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 16, c(MARE, 4), s=0)
            for x, y in ((-17, 11), (-6, 14), (8, 12), (14, 16), (-14, 17)):
                s.r(x, y, 5, 1, ACQUA, s=0)
        with ic.cosa(-1, 3) as s:
            papero(s)
        with ic.cosa(-1, 13, ombra=False) as s:
            s.via([(-13, 0), (13, 0)], 1.2, ACQUA, s=0)
    elif g == 2:
        with ic.cosa(-2, -6, rot=20) as s:    # l'ugello e il suo ventaglio di benzina
            s.r(-5, -12, 10, 6, "argento", b=1.4), s.r(-3.6, -6, 7.4, 8, "ottone", b=1.4), s.r(-5, -4, 10, 3, "ottone", b=1, t=1), s.p([(-2.4, 2), (2.6, 2), (1, 6), (-0.8, 6)], "argento", b=1)
        with ic.cosa(-3, 0, rot=20, ombra=False) as s:
            s.p([(-0.6, 0), (1.4, 0), (10, 17), (-9, 17)], "acqua", b=2, t=1.4)
            for i in range(9):
                s.d(-8 + (i * 7) % 17, 8 + (i * 5) % 9, BIANCO)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 12, 48, 14, c(ASFALTO, 4), s=0), s.r(-24, 12, 48, 1, c(ASFALTO, 9), s=0)
        with ic.cosa(-1, 12, 0.94) as s:
            anatra(s, "rosso", "bianco")
        for x, y, k in ((-12, -13, 0.34), (-3, -16, 0.34), (7, -13, 0.34)):
            with ic.cosa(x, y, ombra=False) as s:
                s.curva([(-4, -1.4), (-1.6, -2.4), (0, 0), (1.6, -2.4), (4, -1.4)], 1.2, "bianco")
        scia(ic, ((-20, 4, 6), (-20, 8, 4)))


def anatra_giri(ic, g):
    """La voce che sale: il disco, le note, l'acuto, il bicchiere."""
    if g == 0:
        with ic.cosa(0, 1) as s:              # un V8 piccolo così, con la bocca aperta
            s.p([(-14, -4), (-5, 0), (-6, 12), (-15, 4)], "arancio", b=1.6), s.p([(14, -4), (5, 0), (6, 12), (15, 4)], "arancio", b=1.6), s.r(-7, -4, 14, 16, "arancio", b=2, t=0.6), s.r(-9, -12, 18, 8, "argento", b=2, t=0.6)
            for x in (-7, -3, 1, 5):
                s.r(x, -11, 1, 6, MAT["argento"][1], s=0)
            s.e(0, 5, 4, 5, mat=c(LUCI, 0), s=1), s.e(0, 7, 2.6, 2, mat=CORALLO, s=0), s.d(-4, -1, NERO, 2, 2), s.d(3, -1, NERO, 2, 2)
        nota(ic, 16, -12), nota(ic, -16, -10)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # il pentagramma
            for y in (-8, -4, 0, 4, 8):
                s.curva([(-20, y + 3), (-8, y - 1), (6, y + 1), (20, y - 4)], 1, "bianco", s=0)
        for x, y in ((-13, 6), (-5, 3), (3, 0), (11, -5)):
            nota(ic, x, y, "giallo")
    elif g == 2:
        with ic.cosa(0, 2) as s:              # il contagiri con la lancetta a mezzogiorno passato
            s.e(0, 0, 17, mat="argento", b=2), s.e(0, 0, 14.6, mat="nero", b=1)
            for i in range(9):
                x, y = giro(0, 0, 11.6, 140 + i * 32)
                s.d(x - 0.5, y - 0.5, ROSSO if i > 6 else BIANCO, 2 if i > 6 else 1, 2)
            s.a(0, 0, 13.4, 340, 40, 1.8, "rosso", s=0), s.t(0, 7, "7", AVORIO), s.l(0, 0, *giro(0, 0, 11, -14), 1.6, "arancio", s=0, t=1), s.e(0, 0, 2.6, mat="argento", b=1)
    else:
        with ic.cosa(0, 1) as s:              # il calice che va in pezzi
            s.piena([(-9, -15), (9, -15), (7, -4), (0, 1), (-7, -4)], "vetro", b=2, t=1), s.r(-1, 0, 2, 10, "vetro", b=0, t=1.6), s.e(0, 11, 8, 2.2, "vetro", b=1, t=1.2)
            s.via([(-2, -15), (1, -10), (-3, -7), (2, -2)], 1.4, NERO, s=0), s.via([(1, -10), (7, -8)], 1, NERO, s=0)
        for x, y, r_ in ((14, -13, 20), (-14, -10, 70), (15, -3, 130), (-15, 0, 10), (11, -18, 50)):
            with ic.cosa(x, y, rot=r_) as s:
                s.p([(-2.4, 2), (0, -3), (2.6, 1)], "vetro", b=0.6, t=1.6)


def nota(ic, x, y, mat="bianco"):
    with ic.cosa(x, y) as s:
        s.e(-1.6, 3, 2.6, 2, mat, b=1), s.r(0.2, -7, 1.2, 10, mat, b=0), s.p([(0.2, -7), (4.6, -4.6), (4.6, -2.4), (0.2, -4.6)], mat, b=0.6)


def anatra_ugelli(ic):
    """La cassetta dell'iniezione, a cassonetto, con le otto trombe sotto."""
    with ic.cosa(0, -4) as s:
        s.r(-18, -9, 36, 11, "argento", b=2.4, rad=2)
        for i in range(12):
            s.r(-15 + i * 2.6, -7, 1, 7, MAT["argento"][1], s=0)
        s.r(-8, -6, 16, 5, "rosso", b=0.6), scritta(s, 0, -3.4, "FI", BIANCO)
    for i in range(8):
        x = -15.6 + i * 4.4
        with ic.cosa(x, 4) as s:
            s.p([(-1.6, -5), (1.6, -5), (1, 2), (-1, 2)], "ottone", b=1)
        with ic.cosa(x, 10, ombra=False) as s:
            s.piena([(0, -3), (1.8, 1.4), (0, 3), (-1.8, 1.4)], "acqua", b=1.2, t=1)


def anatra_clyde(ic):
    """La coda tonda del '56 sopra, quella tesa del '61 sotto."""
    with ic.cosa(0, -9, 0.78) as s:
        s.piena([(-19, 8), (-20, -1), (-15, -8), (0, -9), (15, -8), (20, -1), (19, 8)], "turchese", b=5)
        for x in (-14, 14):
            s.e(x, -1, 2.6, 3.4, "argento", b=1), s.e(x, -1, 1.7, 2.4, ROSSO, s=0)
        s.r(-4, 1, 8, 4, "carta", b=0.6), s.r(-19, 6.4, 12, 3, "argento", b=1), s.r(7, 6.4, 12, 3, "argento", b=1)
    with ic.cosa(0, 9, 0.86) as s:
        coda(s, "rosso")


# ==================================================================================================== TORINO 1968

def torino_velocita(ic, g):
    """La domenica di corsa: il cancello, la scia, la sopraelevata, davanti a tutti."""
    if g == 0:
        terra(ic, 10)
        with ic.cosa(ombra=False) as s:       # il cancello del circuito
            s.r(-20, -13, 3, 24, "bianco", b=1), s.r(17, -13, 3, 24, "bianco", b=1), s.r(-21, -17, 42, 6, "rosso", b=1), scacchi(s, -19, -16, 38, 4, 2)
        with ic.cosa(1, 13, 0.86) as s:
            torino(s, "blu")
    elif g == 1:
        terra(ic, 9)
        with ic.cosa(15, 12, 0.8) as s:
            torino(s, "giallo")
        with ic.cosa(-11, 13, 0.86) as s:
            torino(s, "rosso")
        with ic.cosa(ombra=False) as s:
            for y in (-9, -5):
                s.curva([(-20, y), (-6, y - 2), (8, y - 1), (20, y - 3)], 1.2, "nuvola", t=1)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-26, 24), (-26, 10), (26, -14), (26, 24)], c(ASFALTO, 4), s=0), s.l(-26, 9, 26, -15, 2.4, "bianco", s=0), s.l(-26, 22, 26, -2, 1, AMBRA, s=0)
            for i in range(8):
                s.d(-22 + i * 6, 6.4 - i * 2.8, ROSSO, 3, 2)
        with ic.cosa(0, 9, 0.9, rot=-25) as s:
            torino(s, "rosso", numero="17")
    else:
        terra(ic, 9)
        with ic.cosa(0, 12, 0.92) as s:
            torino(s, "bianco", numero="1", striscia="rosso")
        with ic.cosa(0, -10) as s:
            s.r(-15, -6, 30, 11, "nero", b=1.2, t=1), scritta(s, 0, -0.4, "LAP 1", AMBRA)
        with ic.cosa(ombra=False) as s:
            s.l(-11, -4, -11, 2, 1, "ferro", t=1), s.l(11, -4, 11, 2, 1, "ferro", t=1)


def cobra(s, alto=True, mat="bosco"):
    """Il serpente, dritto sulla coda. Base in y = 14."""
    s.a(-1, 9, 8, 20, 330, 5, mat), s.a(-1, 9, 3, 0, 360, 3, mat, t=0.6), s.curva([(6, 10), (8, 4), (2, 0), (0, -6)], 5, mat)
    if alto:
        s.piena([(0, -18), (6, -14), (9, -7), (5, -1), (0, 1), (-5, -1), (-9, -7), (-6, -14)], mat, b=3, t=0.6), s.piena([(0, -13), (3.6, -7), (2, -1), (-2, -1), (-3.6, -7)], "giallo", b=1.4)
        for y in (-8, -5, -2):
            s.l(-2.4, y, 2.4, y, 1, MAT["giallo"][1], s=0)
        s.e(0, -15, 4, 3.4, mat, b=2, t=1), s.d(-2.6, -16, ROSSO, 1, 2), s.d(2, -16, ROSSO, 1, 2), s.l(0, -12, 0, -9, 1, CORALLO, s=0)


def torino_quarto(ic, g):
    """La presa d'aria, il cesto, il cobra in piedi, il cobra con la corona e il fuoco."""
    if g == 0:
        with ic.cosa(0, 3) as s:              # la presa sul cofano, che respira
            s.piena([(-20, 12), (-14, -4), (14, -4), (20, 12)], "rosso", b=3), s.piena([(-12, 5), (-10, -8), (10, -8), (12, 5)], "nero", b=2, t=1), s.r(-8, -6, 16, 5, NERO, s=1)
            for x in (-4, 1, 6):
                s.r(x - 1, -6, 1, 5, MAT["ferro"][3], s=0)
        with ic.cosa(ombra=False) as s:
            for x in (-7, 0, 7):
                s.curva([(x * 2, -18), (x * 1.6, -13), (x, -7)], 1.6, "acqua", t=1)
    elif g == 1:
        with ic.cosa(0, 5) as s:              # il cesto
            s.piena([(-14, -2), (14, -2), (12, 11), (-12, 11)], "legno", b=2.4, t=1.4)
            for j in range(3):
                for i in range(6):
                    s.r(-12 + i * 4 + (j % 2) * 2, 0 + j * 3.6, 2.4, 1.4, MAT["legno"][1], s=0)
            s.e(0, -2, 14.4, 3, "legno", b=1, t=1.8), s.e(0, -2, 11.6, 1.8, NERO, s=0)
        with ic.cosa(0, 1) as s:
            s.curva([(3, 2), (4, -4), (0, -8)], 4, "bosco"), s.e(-1, -9, 4.4, 3.4, "bosco", b=2, t=1), s.d(-3, -10, ROSSO), s.d(1, -10, ROSSO)
        with ic.cosa(-3, -13, rot=-20) as s:
            s.piena([(-12, 2), (-8, -3), (0, -5), (8, -3), (12, 2)], "legno", b=2, t=1.6)
    elif g == 2:
        with ic.cosa(0, 2) as s:
            cobra(s)
    else:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-14, 19), (14, 19), (-7, 13), (7, 13)):
                fiamma(s, x, 17, 10, h)
        with ic.cosa(0, 4, 0.94) as s:
            cobra(s, True, "petrolio")
        with ic.cosa(0, -15) as s:
            corona(s, 0, 2, 11, 7)


def torino_apripista(ic):
    """La capote giù, le due bandiere, e trentatré musi nello specchietto."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.r(-24, 11, 48, 14, "cuoio", b=0, t=0.6)
        for i in range(7):
            s.r(-24, 11 + i * 2.4, 48, 1, MAT["cuoio"][1], s=0)
    with ic.cosa(0, 12, 0.88) as s:
        torino(s, "rosso")
    for v in (-1, 1):
        with ic.cosa(v * 7, 0) as s:
            bandiera(s, 0, 4, 13, 9, 18, 1.2, v)


def torino_rex(ic):
    """L'ala contro il fastback, sotto la bandiera a scacchi."""
    from traguardi import daytona
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        scacchi(s, -24, -23, 48, 8, 4)
    with ic.cosa(-3, 2, 0.78) as s:
        daytona(s, "arancio")
    with ic.cosa(3, 18, 0.86) as s:
        torino(s, "blu", numero="17")


# ==================================================================================================== FIREBIRD 1969

def uccello(s, mat="arancio", ali=1.0):
    """La fenice, di fronte, con le ali alzate. Il centro è il petto."""
    for v in (-1, 1):
        s.piena([(v * 2, 2), (v * 7, -3), (v * 11, -12 * ali), (v * 17, -15 * ali), (v * 18, -6 * ali), (v * 14, 2), (v * 8, 7)], mat, b=3)
        for k in range(3):
            s.l(v * (8 + k * 3), 3 - k * 1.6, v * (12 + k * 2), (-9 - k) * ali, 1, MAT[mat][1], s=0)
    s.piena([(0, -9), (3.6, -4), (4, 4), (0, 10), (-4, 4), (-3.6, -4)], mat, b=2.4, t=1)
    for x in (-5, 0, 5):
        s.curva([(0, 8), (x * 0.6, 12), (x, 17)], 2, "rosso", t=0.6)
    s.e(0, -10, 3.6, mat=mat, b=1.8, t=1), s.p([(2, -11), (6.6, -9.4), (2, -8)], "giallo", b=0.6), s.d(0, -11, NERO), s.curva([(-1, -13), (-3, -16), (-6, -16)], 1.4, "rosso")


def fenice_quarto(ic, g):
    """L'uovo nel fuoco, il pulcino, le ali, la fenice intera."""
    if g == 0:
        with ic.cosa(0, 4) as s:
            for x, h in ((-9, 13), (9, 13), (0, 11)):
                fiamma(s, x, 13, 11, h)
        with ic.cosa(0, 0) as s:
            s.piena([(0, -15), (7, -8), (9.4, 1), (6, 9), (0, 11), (-6, 9), (-9.4, 1), (-7, -8)], "carta", b=5), s.via([(-9, 0), (-5, -3), (-2, 1), (2, -3), (5, 1), (9, -1)], 1.2, "arancio", s=0)
            for x, y in ((-3, -8), (3, -5), (-4, 5), (4, 6)):
                s.d(x, y, MAT["arancio"][3], 2, 1)
    elif g == 1:
        with ic.cosa(0, 3) as s:              # mezzo guscio, un pulcino molto serio
            s.e(0, -4, 9, mat="arancio", b=4), s.e(-3.4, -6, 2, mat=BIANCO, s=0), s.e(3.8, -6, 2, mat=BIANCO, s=0), s.d(-3, -6.4, NERO), s.d(4, -6.4, NERO), s.p([(-2, -3.6), (2.4, -3.6), (0, 0)], "giallo", b=0.8), s.curva([(0, -13), (-1.6, -17), (-5, -17)], 1.6, "rosso"), s.curva([(1, -13), (2, -17), (5, -17)], 1.6, "rosso")
            s.p([(-11, 1), (-7, -2), (-3.6, 2), (0, -2), (3.6, 2), (7, -2), (11, 1), (8, 10), (0, 13), (-8, 10)], "carta", b=2.4)
    elif g == 2:
        with ic.cosa(0, 1) as s:
            uccello(s)
    else:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-13, 15), (-5, 11), (5, 11), (13, 15)):
                fiamma(s, x, 19, 10, h)
        ic.alone(0, -3, 16, 1)
        with ic.cosa(0, 7, 0.96) as s:
            fenice(s, "arancio", striscia="bianco")
        with ic.cosa(0, -10, 0.62) as s:
            uccello(s, "giallo")


def fenice_vinte(ic, g):
    """Le due narici del cofano, l'aria fredda, la freccia d'argento del marchio, e la fenice sopra un'altra coppa."""
    if g == 0:
        with ic.cosa(0, 2) as s:              # il muso da davanti
            s.piena([(-19, 8), (-18, -3), (-11, -10), (0, -11), (11, -10), (18, -3), (19, 8)], "verde", b=3, t=-0.4)
            for v in (-1, 1):
                s.piena([(v * 3, -4), (v * 4, -8), (v * 9, -7.4), (v * 9.6, -4)], NERO, s=1), s.r(v * 9.6 - 6.6, 0, 13.2, 7, "argento", b=1.2), s.r(v * 9.6 - 5.4, 1.2, 10.8, 4.6, NERO, s=0), s.e(v * 7, 3.4, 2, mat=CREMA, s=0), s.e(v * 12.4, 3.4, 2, mat=CREMA, s=0)
            s.p([(-3, -2), (3, -2), (2, 9), (-2, 9)], "verde", b=1.2, t=1)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-24, 14), (-10, -10), (-2, 2), (6, -14), (24, 14)], "viola", b=2, t=1), s.p([(6, -14), (2, -6), (5, -7), (8, -4), (11, -6)], BIANCO, s=0), s.p([(-10, -10), (-14, -3), (-10, -5), (-6, -4)], BIANCO, s=0)
        terra(ic, 10)
        with ic.cosa(0, 13, 0.88) as s:
            fenice(s, "blu", "bianco")
        scia(ic, ((-20, 1, 5), (-19, -3, 4)))
    elif g == 2:
        with ic.cosa(0, 1) as s:              # la punta di freccia della marca
            s.piena([(0, 16), (-9, -3), (-9, -13), (0, -16), (9, -13), (9, -3)], "argento", b=2), s.piena([(0, 12), (-6.4, -3), (-6.4, -11), (0, -13), (6.4, -11), (6.4, -3)], "rosso", b=2), s.p(stellato(0, -5, 4.4, 1.6, 4), "argento", b=1, t=1)
        luccica(ic, 7, -12)
    else:
        with ic.cosa(0, 5) as s:              # la coppa
            s.piena([(-9, -9), (9, -9), (7, 0), (2, 4), (-2, 4), (-7, 0)], "oro", b=3), s.a(-9, -4, 4, 90, 270, 1.8, "oro"), s.a(9, -4, 4, 270, 90, 1.8, "oro"), s.r(-1.6, 4, 3.4, 5, "oro", b=1), s.r(-8, 9, 16, 5, "mogano", b=1.2)
        with ic.cosa(0, -10, 0.66) as s:
            uccello(s, "arancio")


def fenice_contagiri(ic):
    """Il contagiri fuori, sul cofano, con la pioggia e tutto."""
    with ic.cosa(0, 8) as s:
        s.piena([(-20, 14), (-20, 5), (0, 2), (20, 5), (20, 14)], "arancio", b=3)
        s.p([(-13, 6), (-10, -12), (-4, -18), (4, -18), (10, -12), (13, 6)], "arancio", b=2.4, t=0.6), s.e(0, -7, 9.6, mat="argento", b=1.2), s.e(0, -7, 8, mat="nero", b=1)
        for i in range(8):
            x, y = giro(0, -7, 6, 150 + i * 34)
            s.d(x - 0.5, y - 0.5, ROSSO if i > 5 else BIANCO)
        s.l(0, -7, *giro(0, -7, 6.4, -30), 1.4, "arancio", s=0, t=1), s.e(0, -7, 1.6, mat="argento", b=0.6)


def fenice_lawrence(ic):
    """Due musi nella stessa culla."""
    from traguardi_ondata3 import camaro
    with ic.cosa(-1, -1, 0.72) as s:
        camaro(s, "giallo")
    with ic.cosa(1, 11, 0.76) as s:
        fenice(s, "arancio")
    with ic.cosa(0, 12) as s:                 # la culla, sotto tutte e due
        s.a(0, -14, 24, 50, 130, 2.6, "legno", t=1), s.r(-17, -4, 2.6, 9, "legno", b=1, t=1), s.r(14.4, -4, 2.6, 9, "legno", b=1, t=1)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("wally", "erica", "betty", "chip", "sam", "wendell",
           "silver_km", "silver_cavalli", "silver_ambra", "silver_wally", "victoria_quarto", "victoria_cupola", "victoria_saetta", "victoria_eddie",
           "ogiva_km", "ogiva_velocita", "ogiva_turno", "ogiva_ralph", "anatra_quarto", "anatra_giri", "anatra_ugelli", "anatra_clyde",
           "torino_velocita", "torino_quarto", "torino_apripista", "torino_rex", "fenice_quarto", "fenice_vinte", "fenice_contagiri", "fenice_lawrence")
