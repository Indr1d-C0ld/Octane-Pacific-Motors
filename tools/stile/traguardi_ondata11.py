#!/usr/bin/env python3
"""Le icone degli obiettivi dell'undicesima ondata: sei rivali (Boone, Rico, Pippa, Sterling, Tex, Earl) e sei auto (Hudson Hornet '51, Mercury Eight '49,
Nash Metropolitan '56, Lincoln Continental '61, Cobra 427 '66, Plymouth Road Runner '69).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
from math import cos, radians, sin

from traguardi import (AMBRA, ASFALTO, BIANCO, CIELO, CREMA, CROMO, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, TERRA, VERDE, c, fiamma, freccia, giro, luccica, moneta, morbida,
                       palma, scacchi, sole, stellato, terra)
from traguardi_ondata2 import giu, gomma, scia, suolo
from traguardi_ondata6 import v8
from traguardi_ondata8 import cactus, finestre, scritta
from traguardi_ondata9 import nota_
from traguardi_ondata10 import cuscinetti, goccia

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"hornet_passo": ("ovale", "alba", "salotto", "notte"), "hornet_quarto": ("prato", "marche", "salotto", "alba"), "eight_stile": ("ovale", "marche", "salotto", "notte"),
                              "eight_strada": ("alba", "prato", "marche", "notte"), "metropolitan_strada": ("prato", "salotto", "alba", "mare"), "metropolitan_quarto": ("marche", "ovale", "prato", "salotto"),
                              "continental_strada": ("alba", "prato", "marche", "salotto"), "continental_velocita": ("salotto", "marche", "notte", "ovale"), "cobra427_quarto": ("ovale", "marche", "salotto", "alba"),
                              "cobra427_velocita": ("mare", "alba", "prato", "notte"), "roadrunner_quarto": ("mare", "salotto", "notte", "marche"), "roadrunner_fumo": ("marche", "notte", "prato", "alba")}.items() for g, q in enumerate(v)}


# ==================================================================================================== LE SEI SAGOME: di profilo, muso a destra, ruote in y = 0

def hornet(s, mat="salvia", tetto="sabbia", numero=None):
    """La Hornet: bassissima, il fianco alto e liscio, i vetri a feritoia, la coda che scivola giù, le ruote dietro nascoste per tre quarti."""
    s.piena([(-15, -10.4), (-10.6, -14), (-4.6, -16.6), (2, -16.8), (5.6, -15.2), (9, -11)], tetto, b=2.4)
    finestre(s, [(-9.4, -11.6), (-7, -13.6), (-3.6, -14.8), (-3.6, -11.6)], [(-2.2, -11.6), (-2.2, -15), (2, -15), (4.4, -13.8), (6.6, -11.6)])
    s.piena([(-22.4, -5.6), (-20.8, -8.8), (-14, -11.2), (-4, -11.8), (8, -11.8), (15, -11.2), (20.4, -9.2), (22, -5.6), (20.4, -2.4), (0, -1.6), (-20, -2.4)], mat, b=3.4)
    s.curva([(-19, -8.4), (-6, -9.8), (18, -9.4)], 1, MAT[mat][6], s=0), s.l(-2.6, -11, -2.6, -3, 1, giu(mat), s=0), s.l(8, -11, 7.6, -3, 1, giu(mat), s=0)
    s.l(-18, -6, 6, -5.6, 1, "argento", s=0, t=1), s.d(7.6, -6.2, ROSSO, 2, 1), s.r(-9, -2.6, 18, 1, "argento", s=0, t=1)
    s.metti(s.M_e(-12.8, -2.2, 3.6, 2.8) & (s.V > -2.6), "gomma", 1), s.metti(s.M_e(-12.8, -2, 2.2, 1.6) & (s.V > -2.2), c(NEUTRO, 13), s=0)
    gomma(s, 13, -3.6, 4.1)
    s.e(20, -7.8, 1.7, mat="argento", b=1), s.d(20.2, -8.4, CREMA, 1, 2), s.r(18, -4, 5.4, 1.8, "argento", b=1), s.r(-23.2, -4.4, 5, 1.8, "argento", b=1), s.d(-21.8, -7.4, ROSSO, 1, 2)
    if numero:
        s.e(2.4, -6.8, 4.8, mat=BIANCO, s=1), s.t(2.8, -6.6, numero, NERO)


def eight(s, mat="blu", tetto=None, tagliato=False, gonne=False, maniglie=True, cromo=True, filetto=None):
    """La Mercury: tonda come un sasso di fiume, il parafango davanti che muore nella porta e quello dietro che riparte. `tagliato`: il tetto abbassato."""
    q = 2.8 if tagliato else 0
    s.piena([(-16.4, -10.4), (-11.6, -15 + q * 0.7), (-5.4, -18.4 + q), (0.6, -18.8 + q), (4.8, -16.6 + q), (8, -11.6)], tetto or mat, b=3)
    finestre(s, [(-9.4, -12.4), (-7.4, -15 + q * 0.7), (-3.6, -16.8 + q), (-3.6, -12.4)], [(-2.2, -12.4), (-2.2, -17 + q), (0.6, -17 + q), (3.6, -15.4 + q * 0.9), (5.4, -12.4)])
    s.piena([(-21.4, -5), (-20.4, -8.6), (-14, -11.6), (-6, -12.2), (7, -12.4), (15, -12), (20, -9.6), (21, -5.6), (19.6, -2.4), (0, -1.8), (-19.6, -2.4)], mat, b=3.6)
    s.curva([(20, -9), (14, -10.6), (7, -9.8), (1, -6.8), (-1.8, -4)], 1, MAT[mat][6], s=0), s.curva([(19, -8), (14, -9.4), (7.4, -8.6), (2, -5.8), (-0.8, -3.4)], 1, giu(mat), s=0)
    s.curva([(-20, -7.6), (-14, -9.8), (-8, -8.8), (-4.4, -4.4)], 1, MAT[mat][6], s=0), s.l(-3, -11.4, -3, -9, 1, giu(mat), s=0), s.l(6.4, -11.8, 6, -3, 1, giu(mat), s=0)
    if cromo:
        s.l(-17, -6, 17.6, -6.2, 1, "argento", s=0, t=1)
    if maniglie:
        s.d(-1.6, -9.6, "argento", 2, 1)
    if filetto:
        s.curva([(18, -7), (8, -7.6), (2, -5.4), (-2, -3.4), (-6, -6.4), (-12, -8), (-19, -6.4)], 1, filetto, s=0)
    if gonne:
        s.piena([(-18, -2), (-17, -7), (-12.4, -8.4), (-7.6, -6.6), (-6.4, -2)], mat, b=2, t=0.5), s.metti(s.M_e(-12.4, -2, 3.4, 2.4) & (s.V > -2.2), "gomma", 1)
    else:
        gomma(s, -12.4, -3.6, 4)
    gomma(s, 12.6, -3.6, 4)
    s.e(19.2, -8.2, 1.7, mat="argento", b=1), s.d(19.4, -8.8, CREMA, 1, 2), s.r(17, -4.4, 5.4, 1.8, "argento", b=1), s.r(-22.4, -4.4, 5, 1.8, "argento", b=1), s.d(-20.8, -7.2, ROSSO, 2, 1)


def metropolitan(s, mat="turchese", sotto="bianco"):
    """La Metropolitan: corta e alta, due colori con il gradino a zigzag sulla porta, le ruote piccole mezze coperte, la scorta appesa in coda."""
    s.e(-16.6, -8.4, 1.8, 3.4, "gomma", b=1.2, t=0.6)
    s.piena([(-10.6, -11.4), (-8.6, -16.4), (-4, -18.8), (1.6, -18.6), (4.8, -16), (7.4, -11.4)], sotto, b=2.4, t=0.4)
    finestre(s, [(-8.4, -12.2), (-7.4, -15.6), (-5.4, -16.8), (-5.4, -12.2)], [(-4, -12.2), (-4, -17), (1, -17), (3.4, -15), (5, -12.2)])
    corpo = s.M_p(morbida([(-15.4, -4), (-15.6, -8.6), (-13, -11.4), (-6, -12), (6, -12), (12, -11.4), (15.4, -9), (15.8, -5), (14.4, -2.6), (0, -2.2), (-14, -2.6)], True))
    s.metti(corpo, mat, 2.8), s.metti(corpo & s.M_p([(18, -8.4), (3, -8.4), (-3, -4.8), (-18, -4.8), (-18, 0), (18, 0)]), sotto, 2.4, s=0, t=0.2)
    s.via([(15, -8.6), (3, -8.6), (-3, -5), (-14.6, -5)], 1, "argento", s=0, t=1.6), s.via([(15, -7.8), (3.2, -7.8), (-2.8, -4.2), (-14.6, -4.2)], 1, giu(sotto), s=0)
    s.l(5.4, -11.4, 5.4, -3, 1, giu(mat), s=0), s.l(-5, -11.4, -5, -5.4, 1, giu(mat), s=0), s.d(-3.4, -10, "argento", 2, 1)
    s.e(14.4, -9.4, 1.8, mat="argento", b=1), s.d(14.6, -10, CREMA, 1, 2), s.d(-15, -9.4, ROSSO, 1, 3), s.r(12.6, -4.2, 4.6, 1.8, "argento", b=1), s.r(-16.6, -4.2, 4, 1.8, "argento", b=1)
    gomma(s, -9, -3, 3.3, mat), gomma(s, 9.6, -3, 3.3, mat)


def continental(s, mat="blu", tetto="argento", bandiere=False):
    """La Continental: lunga, liscia come una lastra, un filo di cromo sullo spigolo e nient'altro, il tetto piccolo e quadrato."""
    s.p([(-10.4, -10.2), (-7.4, -15.4), (4, -15.6), (9.4, -10.2)], tetto or mat, b=1.8, t=0.6)
    finestre(s, [(-8, -10.8), (-6, -14.2), (-1.8, -14.2), (-1.8, -10.8)], [(-0.4, -10.8), (-0.4, -14.2), (3.4, -14.2), (6.8, -10.8)])
    s.p([(-23, -9.6), (-21.6, -10.8), (20.6, -10.8), (22.6, -9.6), (22.4, -3.4), (20.4, -2.6), (-21, -2.6), (-23, -4)], mat, b=2.4, t=0.4)
    s.r(-22.4, -10.8, 44.6, 1, "argento", s=0, t=2), s.l(-1.2, -9.6, -1.2, -3, 1, giu(mat), s=0), s.l(7.6, -9.6, 7.6, -3, 1, giu(mat), s=0), s.l(-9.6, -9.6, -9.6, -5, 1, giu(mat), s=0)
    s.d(-3.6, -8.4, "argento", 2, 1), s.d(0.4, -8.4, "argento", 2, 1)          # le due maniglie vicine: le porte si aprono ad armadio
    s.r(-8, -3.2, 16, 1, "argento", s=0, t=1.6)
    s.r(21, -9.2, 1.8, 3.8, "argento", b=1), s.d(21.4, -8.6, CREMA, 1, 2), s.r(-23.6, -9.2, 1.6, 3.6, "rosso", b=1), s.r(19, -4.8, 5, 1.8, "argento", b=1), s.r(-24, -4.8, 5, 1.8, "argento", b=1)
    gomma(s, -13.6, -3.6, 4), gomma(s, 13.8, -3.6, 4)
    if bandiere:
        s.l(18.6, -10.6, 18.6, -18, 1, "argento", t=1), s.p([(18, -18.4), (11.6, -17.6), (11.6, -13.8), (18, -14.4)], "rosso", b=1), s.r(11.6, -16.6, 6.4, 1, BIANCO, s=0)


def cobra(s, mat="blu", pilota=False, ruote="ottone", capelli="mogano"):
    """La Cobra 427: roadster corta, i parafanghi gonfi che stringono la vita, il parabrezza in piedi, i tubi di scarico sotto la porta, le gomme larghe."""
    s.r(-7.4, -13.6, 5, 4.6, "nero", b=1.6, rad=1.4, t=1.4), s.a(-7, -13, 3.6, 180, 360, 1.4, "argento", t=0.6)
    s.l(4, -11, 1.6, -17.4, 1.6, "argento", t=0.6), s.l(3, -11.4, 1.4, -15.8, 1, c(MARE, 12), s=0)
    if pilota:
        s.e(-3, -16.6, 2.6, mat="pelle", b=2), s.metti(s.M_e(-3.2, -17.2, 2.8) & (s.V < -16.6), capelli, 1, s=0), s.d(-1.6, -17, NERO, 2, 1), s.r(-5, -13.8, 4.6, 5, "sabbia", b=1.4), s.l(-2, -12, 1.4, -11.4, 1.6, "sabbia")
    s.piena([(-19.6, -6.4), (-18, -10), (-13, -12.8), (-8, -12), (-4, -9.6), (2.6, -9.8), (7, -12), (12.6, -12.4), (17.4, -9.8), (20.4, -6.6), (19, -4), (6, -2.4), (-6, -2.4), (-18, -4)], mat, b=3.4)
    s.curva([(-17, -9.8), (-12.6, -11.4), (-8, -10.6)], 1, MAT[mat][6], s=0), s.curva([(6.6, -10.4), (12, -11.2), (17, -8.6)], 1, MAT[mat][6], s=0)
    s.l(3.4, -9, 3.4, -3.4, 1, giu(mat), s=0), s.l(-4.4, -9, -4.8, -3.4, 1, giu(mat), s=0), s.d(5, -8, NERO, 1, 3), s.d(7, -8, NERO, 1, 3)
    for v, q in ((-11.6, 5), (12, 4.8)):
        s.e(v, -4.6, q + 1, mat=giu(mat, 1), s=0, su=True)
        s.e(v, -4.6, q, mat="gomma", b=1.8), s.e(v, -4.6, q - 1.9, mat=ruote, b=1.6), s.d(v - 0.5, -5.2, NERO)
    s.via([(6.4, -4.4), (5, -2.8), (-5.4, -2.6)], 2, "argento", t=0.4)
    s.e(18.4, -8, 1.6, mat="argento", b=1), s.d(18.6, -8.6, CREMA, 1, 2), s.d(-19, -8, ROSSO, 1, 2)


def roadrunner(s, mat="giallo", cofano=True, tetto=None):
    """La Road Runner: coupé squadrata col montante fra i vetri, cofano lungo con le prese a feritoia, ruote semplici."""
    s.p([(-15.4, -10.6), (-8, -16.6), (-6.6, -17.2), (2, -17.2), (3.4, -16.6), (8.8, -10.8)], tetto or mat, b=2, t=0.4)
    finestre(s, [(-9.6, -11.4), (-6, -15.4), (-4, -15.4), (-4, -11.4)], [(-2.2, -11.4), (-2.2, -15.5), (1.8, -15.5), (5.8, -11.4)])
    s.p([(-21.4, -9.8), (-20, -11.4), (-10, -11.8), (-2, -11), (8, -11.4), (20, -10.8), (21.4, -9.6), (20.8, -3), (-20.4, -3), (-21.6, -5.6)], mat, b=2.2)
    if cofano:
        s.p([(10.4, -11), (11.4, -12.8), (15.4, -12.4), (15.4, -11)], "grigio", b=1, t=-0.6), s.d(14.6, -12.4, ROSSO, 1, 2), s.r(9, -10.8, 10.6, 1, MAT["nero"][3], s=0)
    s.curva([(-20, -8.6), (-13, -9.4), (-7, -7.8), (19, -8)], 1, MAT[mat][6], s=0), s.l(-3, -10.6, -3.2, -4, 1, giu(mat), s=0), s.l(7, -10.6, 6.6, -4, 1, giu(mat), s=0), s.d(-1.6, -9.4, "argento", 2, 1)
    s.r(20, -9.4, 1.8, 4, "argento", b=1), s.d(20.4, -8.8, CREMA, 1, 2), s.r(-22, -9.2, 1.6, 3.2, "rosso", b=1), s.r(18, -4.8, 5, 1.8, "argento", b=1), s.r(-23, -4.8, 5, 1.8, "argento", b=1)
    gomma(s, -12.6, -3.8, 4.2, "argento", "rossa"), gomma(s, 12.8, -3.8, 4.2, "argento", "rossa")


SAGOME_PROVA = (("hornet", {}), ("eight", {}), ("eight", dict(tagliato=True, gonne=True, maniglie=False, cromo=False, filetto=AMBRA)), ("metropolitan", {}), ("continental", {}), ("continental", dict(mat="blu", tetto="bianco", bandiere=True)), ("cobra", dict(pilota=True)), ("cobra", dict(mat="rosso", ruote="argento")), ("roadrunner", {}), ("hornet", dict(mat="bianco", tetto="bianco", numero="7")))


# ==================================================================================================== I RIVALI

def toppa(s, x=0, y=0):
    """Il 7 di stoffa di Boone, rosso, con le cuciture attorno."""
    s.p([(x - 6, y - 8), (x + 6.4, y - 8), (x + 6.4, y - 4.6), (x + 1.4, y + 8), (x - 3, y + 8), (x + 1.6, y - 4), (x - 6, y - 4)], "rosso", b=1.4, t=0.4)


def boone(ic, g):
    """La curva quattro vista dall'alto e chi non ci è stato dentro, la gomma sul cordolo, il 7 scucito dalla tuta, la bandiera a scacchi davanti alle tribune vuote."""
    if g == 0:
        with ic.cosa(-2, -5, rot=-8) as s:
            s.e(0, 0, 18, 12, "sabbia", b=2, t=-0.4), s.e(0, 0, 9, 4.6, "verde", b=1.6)
            for a in range(0, 360, 30):
                s.d(13.6 * cos(radians(a)), 8.4 * sin(radians(a)), MAT["sabbia"][1], 2, 1)
        with ic.cosa(ombra=False, filo=False) as s:           # due strisce che non girano
            for k in (0, 4):
                s.via([(-12 + k * 0.3, -0.4 + k), (-3, 3 + k), (8, 8 + k)], 1.4, MAT["cuoio"][0], s=0)
        cuscinetti(ic, ((1, 12, 2.4), (5, 14, 2), (4, 10, 1.8), (-3, 11, 1.8)), "nuvola", 1.6)
        with ic.cosa(12, 12, 0.86, rot=112) as s:
            s.r(-5.4, -10, 10.8, 20, "salvia", b=2.4, rad=3), s.p([(-3.8, -3.8), (3.8, -3.8), (3.2, -0.8), (-3.2, -0.8)], "vetro", b=1, t=-1), s.r(-3.2, 0, 6.4, 4.6, "sabbia", b=1.4, s=0), s.r(-3.2, 4.8, 6.4, 1.8, "vetro", b=1, t=-1), s.d(-3, -9, CREMA, 1, 2), s.d(3, -9, CREMA, 1, 2)
        with ic.cosa(-14, 7) as s:            # il cartello della curva
            s.r(-0.8, 4, 1.8, 8, "legno", b=1), s.r(-5, -6, 10, 11, "bianco", b=1.2, rad=1), s.t(0.5, -0.5, "4", c(LUCI, 2), 1)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # il cordolo, in prospettiva
            for i in range(5):
                x, y = -21 + i * 8.4, 12 - i * 0.8
                m = "rosso" if i % 2 == 0 else "bianco"
                s.p([(x, y), (x + 8.4, y - 0.8), (x + 8.4, y - 5.8), (x, y - 5)], m, b=1.2, t=1), s.p([(x, y + 5), (x + 8.4, y + 4.2), (x + 8.4, y - 0.8), (x, y)], m, b=1, t=-1)
        with ic.cosa(-1, -8, rot=-10) as s:
            s.piena([(9, -13), (13, -9), (14, 0), (13, 9), (9, 13), (4, 13), (4, -13)], "gomma", b=2, t=0.6), s.e(0, 0, 13, mat="gomma", b=2.4), s.a(0, 0, 9.6, 0, 360, 1.8, c(NEUTRO, 13), s=0), s.e(0, 0, 7.6, mat="salvia", b=2), s.e(0, 0, 4.4, mat="argento", b=3), s.d(-2, -2, BIANCO, 2, 1)
            for y in (-8, -4, 0, 4, 8):
                s.l(12 - abs(y) * 0.12, y, 14 - abs(y) * 0.2, y + 1, 1, MAT["gomma"][0], s=0)
        with ic.cosa(ombra=False) as s:
            for x, y, q in ((-15, 2, 1.6), (-18, -3, 1.2), (-16, -7, 1.2)):
                s.e(x, y, q, mat="cuoio", b=1, t=0.6)
    elif g == 2:
        with ic.cosa(0, -3) as s:             # il petto della tuta bianca
            s.piena([(-15, -12), (-6, -16), (0, -13), (6, -16), (15, -12), (16, 14), (-16, 14)], "bianco", b=3, t=0.2), s.l(0, -13, 0, 14, 1, MAT["bianco"][0], s=0), s.p([(-6, -16.4), (0, -13), (6, -16.4), (4, -9), (0, -11), (-4, -9)], "rosso", b=1.4)
            for x, y in ((-4, -14), (3, -14), (-2, -11), (2, -10.4)):
                s.d(x, y, BIANCO)
            for y in (-5, 1, 7):
                s.e(1.8, y, 1, mat="acciaio", b=1, s=0)
            s.e(-11, 8, 2.6, 2, c(ASFALTO, 7), s=0), s.e(-8.6, 10.6, 1.4, 1, c(ASFALTO, 7), s=0)
        with ic.cosa(ombra=False, filo=False) as s:           # i buchi dell'ago, dove stava
            for x, y in ((3, -11), (6, -11), (9, -11), (12, -11)):
                s.d(x, y, c(LUCI, 2), 2, 1)
        with ic.cosa(8, 2, 1.06, rot=13) as s:
            toppa(s)
            for x, y in ((-5, -7), (-2, -7), (1, -7), (4, -7)):
                s.d(x, y, CREMA)
        with ic.cosa(ombra=False) as s:       # il filo che tiene ancora
            s.curva([(3, -10), (-1, -7), (-3, -2), (0, 3), (-2, 9), (-6, 12), (-10, 14)], 1, "rosso", t=1.4)
        with ic.cosa(-12, 14, rot=62) as s:
            s.p([(-0.8, -5), (0.8, -5), (0.4, 7), (-0.4, 7)], "argento", b=1, t=1.4), s.d(-0.4, -4, NERO)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # le gradinate: panche e nessuno
            for i in range(5):
                y = -17 + i * 4.6
                s.r(-24, y, 48, 2.2, "legno", b=1, t=1.6), s.r(-24, y + 2.2, 48, 2.4, MAT["mogano"][0], s=0)
            for x in (-12, 0, 12):
                s.r(x - 1, -18, 2, 24, MAT["mogano"][2], s=0)
            s.r(-24, 5, 48, 3, "bianco", b=1), s.r(-24, 8, 48, 14, c(PAGLIA, 8), s=0), s.r(-24, 8, 48, 1, c(PAGLIA, 11), s=0)
        with ic.cosa(ombra=False, filo=False) as s:           # un cappello dimenticato, una cartaccia
            s.r(-10, -9.6, 5, 1, c(TERRA, 11), s=0), s.r(-9, -11, 3, 2, c(TERRA, 11), s=0), s.r(5, -5, 2, 1, BIANCO, s=0)
        with ic.cosa(0, 16, 0.76) as s:
            hornet(s, "salvia", "sabbia", "7")
        with ic.cosa(-3, 4) as s:             # il giro si fa lo stesso
            s.l(0, 2, 5, -14, 1.4, "legno", t=1.4), scacchi(s, -8, -15, 13, 8, 2.2)
        cuscinetti(ic, ((-17, 13, 2.4), (-20, 10, 2.6), (-20, 15, 2)), "sabbia", 2)


def pennello(s, mat="mogano", setole=14, col="nero"):
    """Il pennello da filetti: la punta in 0, 0, setole lunghissime, il manico corto e tondo."""
    s.p([(0, 0), (-1.6, -4), (-2.2, -setole), (2.2, -setole), (1.6, -4)], "cuoio", b=1.4, t=1), s.p([(0, 0), (-1.4, -3.4), (-1.6, -5), (1.6, -5), (1.4, -3.4)], col, b=1, s=0, t=0.8)
    s.r(-2.4, -setole - 4, 4.8, 4.6, "ottone", b=1.2), s.piena([(-2, -setole - 3.6), (2, -setole - 3.6), (2.8, -setole - 8), (1.2, -setole - 13), (0, -setole - 15), (-1.2, -setole - 13), (-2.8, -setole - 8)], mat, b=2, t=1)


def rico(ic, g):
    """Il righello spezzato, il cofano nero con il filetto doppio, la martora che presta la coda, e lui che non ripassa."""
    if g == 0:
        with ic.cosa(-9, 7, rot=-28) as s:    # il righello non serve più
            s.p([(-12, -3), (6, -3), (4, -1), (7, 0.6), (5, 3.4), (-12, 3.4)], "giallo", b=1.2), [s.r(-11 + i * 2.6, -3, 1, 3 if i % 2 == 0 else 1.6, NERO, s=0) for i in range(7)]
        with ic.cosa(11, 9, rot=24) as s:
            s.p([(-6, -3), (8, -3), (8, 3.4), (-7, 3.4), (-4.6, 0.8), (-7.4, -1)], "giallo", b=1.2), [s.r(-4 + i * 2.6, -3, 1, 3 if i % 2 == 0 else 1.6, NERO, s=0) for i in range(5)]
        with ic.cosa(ombra=False) as s:       # la curva, a mano
            s.curva([(-17, -3), (-12, -11), (-5, -8), (-3, -1), (3, 1), (8, -3)], 2, "oro", t=0.8)
        with ic.cosa(8, -3, 0.92, rot=34) as s:
            pennello(s, "rosso", 9, "oro")
    elif g == 1:
        with ic.cosa(0, -2) as s:             # il cofano, lucido
            s.piena([(-15, 14), (-16, 0), (-12, -11), (0, -15), (12, -11), (16, 0), (15, 14), (0, 16)], "nero", b=5, t=0.4), s.r(-0.5, -14, 1, 28, MAT["nero"][5], s=0), s.p([(-1.6, -15), (1.6, -15), (1, -9), (-1, -9)], "argento", b=1)
        with ic.cosa(0, -2, ombra=False, filo=False) as s:
            for v in (-1, 1):
                s.curva([(v * 2.6, -8), (v * 9, -8), (v * 12, -1), (v * 8, 5), (v * 4, 2), (v * 6.4, -1.4)], 1.2, AMBRA, s=0), s.curva([(v * 2.6, -5), (v * 7, -5), (v * 9.4, -1)], 1, ROSSO, s=0)
                s.curva([(v * 12, 2), (v * 9, 9), (v * 3, 11), (v * 0.6, 14)], 1.2, AMBRA, s=0), s.curva([(v * 9, 6), (v * 5, 8), (v * 1.6, 6), (v * 1.2, 0)], 1, ROSSO, s=0)
        with ic.cosa(8, 9, 0.9, rot=128) as s:
            pennello(s, "rosso", 8, "oro")
    elif g == 2:
        with ic.cosa(-12, 11) as s:           # il barattolino
            s.r(-5, -4, 10, 9, "argento", b=2.4), s.r(-5, -1.4, 10, 4, "rosso", b=2, s=0), s.e(0, -4, 5, 1.8, "argento", b=1, t=1), s.e(0, -4, 3.8, 1.1, c(LUCI, 3), s=0)
        with ic.cosa(2, 3) as s:              # la martora, bassa e lunga, con la coda già in lavorazione
            for x in (-3, 8):
                s.l(x + 2.6, 5, x + 3, 9, 3, "mogano", t=0.4)
            s.curva([(-5, 2), (-9, -7), (-13, -12), (-17, -7), (-16, 0)], 5.4, "cuoio", t=0.2), s.p([(-18.6, -2), (-13.6, -2), (-15.4, 5)], "rosso", b=1)
            s.piena([(-8, 4), (-6, -2), (-1, -5), (4, -4), (8, -5), (12, -6), (14, -1), (12, 5), (6, 7), (0, 5), (-5, 8)], "cuoio", b=4, t=0.6)
            for x in (-7, 9):
                s.l(x, 4, x + 0.6, 9, 3.6, "mogano", t=0.6), s.r(x - 1.4, 8.4, 5, 2.2, "mogano", b=1)
            s.piena([(7, -5), (14, -5), (15, 0), (12, 5), (9, 2)], "sabbia", b=2, t=0.8, s=0)
            for x in (6.6, 14):
                s.e(x, -14, 2.6, mat="cuoio", b=1.4, t=0.4), s.e(x, -13.6, 1.4, mat="sabbia", b=1, s=0)
            s.piena([(4.4, -9), (6, -13.4), (11, -14.6), (15.4, -12), (19, -8), (17, -5), (11, -4), (6, -5)], "cuoio", b=3, t=0.8), s.piena([(12, -7), (18.6, -8.4), (17, -5), (12, -4.4)], "sabbia", b=1.6, s=0, t=0.6)
            s.d(11, -11, NERO, 2, 2), s.d(11, -11, BIANCO), s.d(18, -9, NERO, 2, 2), s.l(8, -6, 5, -5, 1, CREMA, s=0)
    else:
        with ic.cosa(0, 0) as s:              # la camicia da bowling
            s.piena([(-15, 18), (-13, 10), (-6, 7), (6, 7), (13, 10), (15, 18)], "granata", b=3, t=0.8), s.p([(-6, 7), (0, 15), (6, 7), (9, 9), (3, 18), (-3, 18), (-9, 9)], "sabbia", b=1.2, t=0.6)
        with ic.cosa(0, -5) as s:             # il viso, i capelli con la brillantina, i baffetti
            s.r(-3.4, 8, 6.8, 6, "pelle2", b=1.6, t=0.4), s.piena([(-8, -7), (8, -7), (8.6, 1), (6, 9), (0, 12.6), (-6, 9), (-8.6, 1)], "pelle2", b=3.4, t=1.2)
            s.e(-9, 1, 1.8, 2.6, "pelle2", b=1.4, t=0.8), s.e(9, 1, 1.8, 2.6, "pelle2", b=1.4, t=0.8)
            s.piena([(-9.4, -1), (-10, -8), (-6, -13.4), (2, -15), (9, -11), (10, -5), (9, -1), (7.4, -5), (4, -8), (-4, -8), (-7.6, -5)], "nero", b=3, t=0.8), s.curva([(-6, -10), (0, -12.4), (6, -10)], 1, c(CIELO, 9), s=0), s.curva([(-6, -8.6), (0, -10.6), (6.4, -8)], 1, NERO, s=0)
            for x in (-5.6, 2.6):
                s.r(x, -3.4, 3.6, 1, NERO, s=0), s.d(x + 0.6, -0.4, NERO, 2, 2), s.d(x + 0.6, -0.4, BIANCO)
            s.l(0.6, 0, 1, 3.4, 1, MAT["pelle2"][2], s=0), s.via([(-4.4, 6), (-0.6, 5), (0.6, 5), (4.4, 6)], 1, NERO, s=0), s.r(-2, 8, 4.4, 1, c(LUCI, 1), s=0)
        with ic.cosa(ombra=False) as s:       # una riga sola, da parte a parte
            s.curva([(-21, 13), (-10, 11.6), (2, 12.4), (12, 9)], 1.8, "oro", t=0.8)
        with ic.cosa(12, 9, 0.84, rot=32) as s:
            pennello(s, "rosso", 9, "oro")


def birillo(s, h=16, mat="arancio"):
    """Il cono da piazzale: la base in y = 0."""
    s.r(-h * 0.46, -2.4, h * 0.92, 2.6, mat, b=1, t=-0.8), s.p([(-h * 0.32, -2), (-1.4, -h), (1.4, -h), (h * 0.32, -2)], mat, b=2.4)
    for a, b in ((0.36, 0.52), (0.68, 0.8)):
        s.metti(s.M_p([(-h * 0.32, -2), (-1.4, -h), (1.4, -h), (h * 0.32, -2)]) & (s.V < -h * a) & (s.V > -h * b), "bianco", 2, s=0, t=0.4)


def fischio(s, mat="argento"):
    """Il fischietto d'argento di Pippa, il becco a destra."""
    s.piena([(13, -6), (-1, -6), (-7, -5), (-10, 0), (-8, 6), (-2, 8), (4, 5), (5, 0), (13, 0)], mat, b=3, t=0.4), s.e(-2.4, 1, 3.6, mat="acciaio", b=1.4, t=-1), s.e(-1.6, 2, 1.8, mat="legno", b=2, t=2), s.p([(2, -6.4), (6, -6.4), (4, -3)], NERO, s=0), s.a(-11, -4, 2.4, 0, 360, 1.4, mat)


def pippa(ic, g):
    """Lo specchietto con la freccia accesa, il foglio dell'esame con meno due, il birillo che non ce l'ha fatta, la promozione con la corona d'alloro."""
    if g == 0:
        with ic.cosa(-1, -4) as s:            # nello specchio, la strada già fatta
            s.l(4, 8, 13, 17, 4, "argento"), s.e(13, 17, 5, 2.6, "turchese", b=1.6), s.r(-16, -11, 29, 21, "turchese", b=3, rad=7), s.r(-13.4, -8.4, 23.8, 15.8, c(MARE, 11), s=1, rad=5)
            m = s.M_r(-13.4, -8.4, 23.8, 15.8, 5)
            s.metti(m & (s.V > 0), c(VERDE, 7), s=0), s.metti(m & s.M_p([(-3, 0), (-1, 0), (6, 9), (-10, 9)]), c(ASFALTO, 7), s=0), s.metti(m & s.M_p([(4, 0), (8, -4), (14, 0)]), c(VERDE, 5), s=0), s.d(-2.4, 2, AMBRA, 1, 2), s.d(-2.4, 5, AMBRA, 2, 3), s.l(-10, -2, -6, -6.4, 1, BIANCO, s=0)
        with ic.cosa(ombra=False) as s:       # la freccia, che lampeggia
            s.p([(-20, 11), (-12, 4), (-12, 8), (-3, 8), (-3, 14), (-12, 14), (-12, 18)], "arancio", b=1.6, t=1.4)
            for x0, y0, x1, y1 in ((-19, 5, -21, 2), (-15, 2, -16, -1), (-19, 17, -21, 20)):
                s.l(x0, y0, x1, y1, 1.4, "giallo")
    elif g == 1:
        with ic.cosa(-1, -3, rot=-5) as s:
            s.r(-12, -14, 24, 31, "cuoio", b=1.6, rad=1), s.r(-10, -11, 20, 26, "carta", b=1, t=0.6), s.r(-5, -16, 10, 4.4, "argento", b=1.4, rad=1)
            for i, y in enumerate((-8, -4, 0)):
                s.r(-3, y, 10 - i * 2, 1, c(ASFALTO, 9), s=0)
                s.via([(-8, y), (-7, y + 1), (-5, y - 2)] if i != 1 else [(-8, y - 1), (-5, y + 2)], 1, c(VERDE, 8) if i != 1 else c(LUCI, 3), s=0)
            s.l(-5, -5, -8, -2, 1, c(LUCI, 3), s=0)
            s.r(-8, 7, 5, 2, c(LUCI, 3), s=0), s.mappa(-1, 4, ["#####", "....#", "....#", "#####", "#....", "#....", "#####"], {"#": c(LUCI, 3)}), s.mappa(0, 4, ["#####", "....#", "....#", "#####", "#....", "#....", "#####"], {"#": c(LUCI, 3)})
        with ic.cosa(12, 9, rot=-24) as s:    # la matita rossa e blu
            s.p([(0, -10), (-2, -5), (2, -5)], "sabbia", b=1), s.d(-0.5, -9.6, ROSSO, 1, 2), s.r(-2, -5, 4, 9, "rosso", b=1.6), s.r(-2, 4, 4, 8, "blu", b=1.6)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 20, c(ASFALTO, 6), s=0), s.r(-24, 9, 48, 1, c(ASFALTO, 10), s=0), [s.r(x, 12, 5, 1.4, BIANCO, s=0) for x in (-18, -8, 2, 12)]
        with ic.cosa(-10, 13, 0.74) as s:      # il paraurti del colpevole
            metropolitan(s)
        with ic.cosa(7, 7, 1.06, rot=40) as s:
            birillo(s, 21)
        with ic.cosa(ombra=False) as s:       # la botta
            s.p(stellato(4, 8, 5.4, 2.6, 7), "giallo", b=1.2, t=0.8), s.p(stellato(4, 8, 2.8, 1.5, 7), BIANCO, s=0)
        with ic.cosa(ombra=False) as s:
            for x, y in ((-9, -12), (-3, -16), (4, -15)):
                s.p(stellato(x, y, 2.8, 1.2), "oro", b=1, t=1)
    else:
        with ic.cosa(ombra=False) as s:       # l'alloro
            for v in (-1, 1):
                for i in range(8):
                    a = 90 - v * (18 + i * 19)
                    x, y = giro(0, -2, 15.4, a)
                    s.l(*giro(x, y, 3.2, a - v * 62), *giro(x, y, 2.4, a - v * 62 + 180), 3.4, "verde" if i % 2 else "bosco", t=0.8), s.d(x - 0.5, y - 0.5, MAT["verde"][5])
        with ic.cosa(0, 0) as s:              # il cappottino, il foulard
            s.piena([(-11, 14), (-9, 9), (0, 7), (9, 9), (11, 14), (0, 16)], "giallo", b=2.4, t=0.6), s.d(-1, 13, "legno", 2, 2)
            s.piena([(-6, 6), (0, 8), (6, 6), (7, 10), (0, 12), (-7, 10)], "verde", b=1.6, t=0.4), s.p([(-1, 10), (3, 10), (6, 15), (2, 14)], "verde", b=1, t=0.8)
        with ic.cosa(0, -4) as s:             # lei: la frangia, il viso tondo
            s.piena([(-10, 8), (-11, -2), (-8, -10), (0, -13), (8, -10), (11, -2), (10, 8), (6, 10), (-6, 10)], "cuoio", b=4, t=0.2), s.piena([(-7.6, -4), (7.6, -4), (8, 3), (5, 9), (0, 11), (-5, 9), (-8, 3)], "pelle", b=3.4, t=0.6)
            s.piena([(-8.6, 0), (-9, -7), (0, -11), (9, -7), (8.6, 0), (5, -2.4), (0, -1.6), (-5, -2.4)], "cuoio", b=2, t=0.6)
            for x in (-4, -1, 2, 5):
                s.l(x, -8, x - 0.6, -3, 1, MAT["cuoio"][2], s=0)
            s.d(-5, 1.6, NERO, 2, 2), s.d(3, 1.6, NERO, 2, 2), s.d(-5, 1.6, BIANCO), s.d(3, 1.6, BIANCO), s.d(-7, 4.4, MAT["rosata"][2], 2, 1), s.d(5, 4.4, MAT["rosata"][2], 2, 1), s.via([(-3, 6.4), (0, 7.8), (3, 6.4)], 1, c(LUCI, 2), s=0)
        with ic.cosa(10, 13, 0.62, rot=16) as s:
            fischio(s)


def guanto(s, mat="bianco"):
    """Il guanto bianco, il palmo in su: il polso in basso a destra, le dita a sinistra. Largo 30."""
    s.p([(9, 1), (17, 4), (15, 13), (6, 10)], "grigio", b=1.6, t=-1.6), s.p([(7, 0), (10, 1), (8, 11), (5, 9.6)], mat, b=1, t=0.6)
    s.piena([(-15, 1), (-8, 3), (-3, 0), (4, -1), (8, 2), (7, 9), (0, 11), (-8, 9), (-15, 4)], mat, b=3, t=0.2), s.l(-13, 2.6, -5, 5, 1, MAT[mat][1], s=0), s.l(-12, 5.4, -3, 7.4, 1, MAT[mat][1], s=0), s.l(2, 0, -3, -4.4, 3.4, mat, t=0.4)


def sterling(ic, g):
    """L'orologio che segna un minuto alle dodici, la portiera tenuta aperta, il cartello con il nome coperto, il portico con le lampade a globo."""
    if g == 0:
        with ic.cosa(0, 7) as s:
            guanto(s)
        with ic.cosa(0, -6) as s:
            s.curva([(3, -13), (9, -17), (15, -12), (17, -4), (15, 4)], 1.8, "oro"), s.r(-1.6, -15, 3.2, 4, "oro", b=1), s.a(0, -14.4, 2.6, 180, 360, 1.4, "oro")
            s.e(0, 0, 12, mat="oro", b=2.4), s.e(0, 0, 9.4, mat="carta", b=1, t=0.8)
            for i in range(12):
                x, y = giro(0, 0, 8, i * 30)
                s.d(x - 0.5, y - 0.5, NERO if i % 3 == 0 else c(ASFALTO, 9))
            s.p([(0, 0), giro(0, 0, 8.4, 264), giro(0, 0, 8.4, 270)], c(LUCI, 4), s=0), s.l(0, 0, *giro(0, 0, 7.4, 263), 1, NERO, s=0), s.l(0, 0, *giro(0, 0, 4.6, 268), 1.8, NERO, s=0), s.e(0, 0, 1.2, mat="oro", b=1, s=0)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 10, 48, 20, c(ASFALTO, 5), s=0)
        with ic.cosa(ombra=False) as s:       # la passatoia
            s.p([(-9, 10), (4, 10), (11, 21), (-15, 21)], "rosso", b=1.2, t=0.2), s.l(-8, 10, -13.6, 21, 1, AMBRA, s=0), s.l(3, 10, 9.6, 21, 1, AMBRA, s=0)
        with ic.cosa(-1, -2) as s:            # il fianco dell'auto, l'apertura, il divano
            s.p([(-19, -5), (-15, -14), (9, -15), (14, -5), (17, -4), (17, 11), (-19, 11)], "blu", b=2.4, t=0.2), s.p([(-10, -12.6), (4, -12.6), (5, 11), (-10, 11)], MAT["mogano"][0], s=1)
            s.piena([(-9, 8), (-9.4, -3), (-6, -5), (-4, -3), (-3, 3), (3, 3), (4.4, 5), (4, 9), (-8, 10)], "carta", b=2, t=0.2), s.l(-3, 4.4, 3.6, 4.4, 1, MAT["carta"][1], s=0), s.e(-3, -11, 2.4, 1, CREMA, s=0), s.p([(7, -12.4), (8.4, -12.4), (12, -5), (7, -5)], "vetro", b=1), s.r(-19, -4.6, 9, 1, "argento", s=0, t=2), s.r(6, -4.6, 11, 1, "argento", s=0, t=2)
        with ic.cosa(-11, -1) as s:           # la porta, incernierata dietro
            s.p([(-7, -14), (1, -13), (1, 12), (-7, 15)], "blu", b=1.4, t=1), s.p([(-5.6, -12), (-0.4, -11.4), (-0.4, -4), (-5.6, -3.6)], "vetro", b=1), s.r(-1, 0, 1.4, 3, "argento", b=1, t=1)
        with ic.cosa(14, 8, 0.72) as s:       # il guanto che la tiene
            s.l(3, 0, 10, 6, 6, "grigio", t=-2), s.piena([(-6, -4), (2, -5), (5, 0), (2, 5), (-6, 3), (-9, 0)], "bianco", b=2.4)
    elif g == 2:
        with ic.cosa(0, 4) as s:              # le maniche e i guanti
            for v in (-1, 1):
                s.l(v * 16, 17, v * 14, 9, 7, "grigio", t=-2), s.r(v * 14 - 4, 7, 8, 2.6, "bianco", b=1)
        with ic.cosa(0, -5) as s:             # il cartello degli arrivi
            s.r(-17, -10, 34, 21, "carta", b=1.4, t=0.6), s.r(-15, -8, 30, 17, "carta", b=1, t=0.8, s=0), scritta(s, 0, -4.5, "SIG.RA", c(ASFALTO, 4)), s.r(-13, 0, 26, 6.4, NERO, s=0), s.r(-12, 1, 9, 1, c(ASFALTO, 5), s=0)
        with ic.cosa(0, 4) as s:
            for v in (-1, 1):
                for i in range(3):
                    s.l(v * 17, -2 + i * 2.8, v * 11, -1.6 + i * 2.8, 2.8, "bianco", t=0.2)
                s.l(v * 15, 6, v * 11, -4.4, 3, "bianco", t=0.6)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 20, c(ASFALTO, 5), s=0), s.r(-24, 9, 48, 1, c(ASFALTO, 10), s=0), s.r(-9, -6, 18, 16, "legno", b=1, t=0.4), s.r(-7, -4, 6, 13, c(PAGLIA, 12), s=0), s.r(1, -4, 6, 13, c(PAGLIA, 12), s=0)
        with ic.cosa(0, -3) as s:             # il portico
            s.p([(-18, -9), (0, -18), (18, -9)], "bianco", b=1.4, t=-0.2), s.p([(-10, -10), (0, -15), (10, -10)], "grigio", b=1, t=-1, s=0), s.r(-18, -9, 36, 3.4, "bianco", b=1.2, t=0.4)
            for x in (-16, -11, 9, 14):
                s.r(x - 0.4, -5.6, 3.4, 17, "bianco", b=1.2), s.r(x - 1.2, -6, 5, 1.6, "bianco", b=1, t=0.6)
        for x in (-6.4, 6.4):                 # le lampade a globo
            ic.alone(x, -5, 5, 2)
            with ic.cosa(x, -5) as s:
                s.l(0, -4, 0, -2, 1, "ottone"), s.e(0, 0, 2.8, mat="giallo", b=2.4, t=2.4)
        with ic.cosa(0, 17, 0.84) as s:
            continental(s, "blu", "argento", True)


def chiave_(s, x, y, rot, mat="ottone", k=1.0, forma=0):
    """Una chiave appesa in x, y, girata di `rot` gradi."""
    P = lambda u, v: (x + k * (u * cos(radians(rot)) - v * sin(radians(rot))), y + k * (u * sin(radians(rot)) + v * cos(radians(rot))))
    s.l(*P(0, 4), *P(0, 15), 2.2 * k, mat, t=0.4)
    for v in ((14, 3.4), (11.4, 2.6)) if forma != 1 else ((14, 3), (12, 3.6), (10, 2.4)):
        s.l(*P(0, v[0]), *P(v[1], v[0]), 1.8 * k, mat, s=0, t=0.4)
    if forma == 2:
        s.p([P(-3.4, 0), P(3.4, 0), P(3.4, 6), P(-3.4, 6)], mat, b=1.4)
    else:
        s.e(*P(0, 3), 3.8 * k, mat=mat, b=1.6)
    s.d(*[v - 0.5 for v in P(0, 1.6)], NERO)


def tex(ic, g):
    """La trivella che ha trovato una caverna vuota, lo stivale nella pozza che odora, il mazzo con troppe chiavi, lo zampillo che si porta via il cappello."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:     # la terra, tagliata a fette
            s.r(-24, -24, 48, 18, c(PAGLIA, 13), s=0), s.r(-24, -7, 48, 5, c(PAGLIA, 9), s=0), s.r(-24, -7, 48, 1, c(PAGLIA, 11), s=0), s.r(-24, -2, 48, 6, c(TERRA, 7), s=0), s.r(-24, 4, 48, 20, c(TERRA, 4), s=0)
            for x, y, m in ((-14, 0, TERRA), (-8, 2, TERRA), (6, 0, TERRA), (12, 2, TERRA), (-15, 7, LUCI), (13, 8, LUCI)):
                s.d(x, y, c(TERRA, 10) if y < 4 else c(TERRA, 7), 2, 1)
        with ic.cosa(ombra=False, filo=False) as s:           # la caverna: niente
            s.piena([(-11, 10), (-7, 6), (0, 5), (8, 6), (11, 10), (7, 14), (-6, 14)], NERO, s=0), s.curva([(-10, 12), (-5, 14.4), (6, 14.4), (10, 12)], 1, c(TERRA, 8), s=0)
        with ic.cosa(0, 0) as s:              # il tubo, e la ragnatela in fondo
            s.r(-1.4, -9, 3, 17, "argento", b=1.2), s.r(-2.4, -3, 5, 2, "argento", b=1, t=0.6), s.r(-2.4, 6.4, 5, 2, "argento", b=1, t=0.6)
        with ic.cosa(ombra=False, filo=False) as s:
            for a in (0, 45, 90):
                s.l(8.6, 8, *giro(8.6, 7, 5, 90 + a), 1, c(NEUTRO, 9), s=0)
        with ic.cosa(0, -7) as s:             # il traliccio
            s.via([(-6, 0), (-1.4, -13), (1.4, -13), (6, 0)], 2, "legno", t=1.4), s.l(-4.4, -4, 4.4, -4, 1.4, "legno", s=0, t=1.4), s.l(-3, -8.4, 3, -8.4, 1.4, "legno", s=0, t=1.4), s.r(-3.4, -15, 7, 2.6, "rosso", b=1)
        with ic.cosa(-12, -8, 0.9) as s:      # il teschio di bue, che lo sapeva
            for v in (-1, 1):
                s.curva([(v * 2.6, -2.4), (v * 6, -2.6), (v * 7, -6)], 1.8, "osso")
            s.piena([(-3.4, -4), (3.4, -4), (2.6, 1), (1.6, 5), (-1.6, 5), (-2.6, 1)], "osso", b=2), s.d(-2.4, -2, NERO, 2, 2), s.d(1, -2, NERO, 2, 2)
        with ic.cosa(12, -8) as s:            # il secchio, asciutto
            s.a(0, -2, 3.6, 180, 360, 1, "argento"), s.p([(-4, -2), (4, -2), (3, 5), (-3, 5)], "acciaio", b=1.6, t=0.8)
    elif g == 1:
        with ic.cosa(0, 13) as s:
            s.piena([(-19, 1), (-12, -3), (0, -3.4), (12, -3), (19, 0), (13, 5), (0, 6), (-12, 5)], "nero", b=2.4, t=0.4), s.d(-13, -1, c(CIELO, 9), 5, 1), s.d(9, 2, c(MARE, 11), 5, 1), s.d(-8, 3, c(CIELO, 7), 3, 1)
        with ic.cosa(-1, -1) as s:            # lo stivale
            s.p([(-9, 9), (-4, 9), (-3, 14), (-9, 14)], "mogano", b=1, t=1), s.piena([(-9, -16), (-4, -14), (2, -14), (6, -16), (5, -6), (5, 1), (10, 4), (16, 7), (17, 11), (10, 12), (0, 11), (-3, 8), (-9, 10), (-10, 4), (-8, -4)], "cuoio", b=4, t=0.4)
            s.curva([(-7, -10), (-2, -5), (3, -10)], 1, CREMA, s=0), s.curva([(-6.4, -6), (-2, -1), (3, -6)], 1, CREMA, s=0), s.curva([(5, 3), (3, 7), (6, 10)], 1, MAT["cuoio"][1], s=0), s.l(8, 11.6, 16, 11, 1.4, "mogano", s=0), s.a(-10, 6, 2.4, 60, 300, 1.4, "argento"), s.p(stellato(-13.4, 6, 2.6, 1.2), "argento", b=1, t=1)
        with ic.cosa(ombra=False) as s:       # l'odore
            for x, y in ((11, 0), (16, 2)):
                s.curva([(x, y), (x + 2, y - 3), (x, y - 6), (x + 2, y - 9), (x + 0.6, y - 12)], 1.6, "verde", t=1.4)
    elif g == 2:
        for a, m, q, f in ((82, "ottone", 0.95, 0), (-76, "argento", 0.95, 2), (55, "argento", 1.05, 2), (-50, "rame", 1.1, 1), (29, "rame", 1.15, 0), (-24, "argento", 1.2, 0), (4, "oro", 1.3, 2)):
            with ic.cosa(0, -11) as s:        # una per una, ognuna con il suo contorno
                x, y = giro(0, 0, 8, 90 + a)
                chiave_(s, x, y - 1, a, m, q, f)
        with ic.cosa(0, -11) as s:
            s.a(0, 0, 6, 0, 360, 2.2, "argento", t=1)
        with ic.cosa(0, -17) as s:            # il ferro da mandriano per portachiavi, con la pietra
            s.r(-3.4, -3, 6.8, 5.4, "argento", b=1.2, rad=1), s.e(0, -0.4, 2.2, 1.8, "turchese", b=1.4, t=0.6)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:     # mezzogiorno preciso
            s.r(-24, -24, 48, 40, c(MARE, 11), s=0), s.e(0, -6, 13, mat=c(PAGLIA, 13), s=0), s.e(0, -6, 11, mat=c(PAGLIA, 15), s=0), s.r(-24, 11, 48, 14, c(PAGLIA, 9), s=0), s.r(-24, 11, 48, 1, c(PAGLIA, 12), s=0)
        with ic.cosa(0, 14) as s:
            s.via([(-9, 0), (-3.4, -15), (3.4, -15), (9, 0)], 2, "rosso", t=0.4), s.l(-7, -5, 7, -5, 1.4, "rosso", s=0, t=0.4), s.l(-5, -10, 5, -10, 1.4, "rosso", s=0, t=0.4)
        with ic.cosa(0, 0) as s:              # il greggio
            s.r(-1.6, -9, 3.2, 21, "nero", b=1.6, t=1.6), s.nuvola([(-4, -8, 2.8), (0, -10.6, 3.4), (4, -8, 2.8)], "nero", b=2.4, t=1.4)
            for x, y, q in ((-8.6, -2, 1.8), (8.6, -2, 1.8), (-11, 5, 1.6), (11, 5, 1.6)):
                goccia(s, x, y, q, "nero")
        with ic.cosa(0, 14) as s:
            s.piena([(-14, 1), (-6, -2), (6, -2), (14, 1), (6, 3.4), (-6, 3.4)], "nero", b=1.6, t=0.8), s.d(-6, 0, c(MARE, 10), 5, 1)
        with ic.cosa(8, -15, 0.76, rot=24) as s:   # e il cappello panna
            s.piena([(-12, 0), (-7, 1.4), (0, 2), (7, 1.4), (12, 0), (8, 4), (0, 5), (-8, 4)], "sabbia", b=1.6, t=1), s.piena([(-6, 2), (-5.4, -4), (-2, -6), (0, -4.6), (2, -6), (5.4, -4), (6, 2)], "sabbia", b=2.4, t=1), s.r(-6, 0, 12, 1.8, "cuoio", b=1, s=0)


def maschera(s, alzata=False):
    """La maschera da saldatore, di fronte: il vetrino scuro, la fascia. Larga 20, alta 28, il centro in 0, 0."""
    s.a(0, -9, 9.4, 170, 370, 2.4, "cuoio"), s.piena([(-10, -9), (0, -13), (10, -9), (10.6, 2), (7, 11), (0, 15), (-7, 11), (-10.6, 2)], "ferro", b=4, t=0.8)
    s.r(-7.4, -6.4, 14.8, 7, "argento", b=1.2, rad=1), s.r(-5.8, -5, 11.6, 4.2, MAT["petrolio"][0], s=0), s.l(-4, -2, -1.4, -4.4, 1, MAT["turchese"][4], s=0), s.l(-1.6, -2, 0.4, -4, 1, MAT["petrolio"][4], s=0)
    for v in (-1, 1):
        s.e(v * 9.4, -7, 1.6, mat="ottone", b=1)


def scintille(ic, x, y, dove):
    """Le scintille: tratti chiari che partono da x, y, gialli in punta."""
    with ic.cosa(ombra=False, filo=False) as s:
        for a, r0, r1 in dove:
            u, v = giro(x, y, r1, a)
            s.l(*giro(x, y, r0, a), u, v, 1, c(TERRA, 11), s=0), s.d(u - 0.5, v - 0.5, c(PAGLIA, 15), 1, 1)


def scafo(s, mat="ferro"):
    """La prua di una nave vista di tre quarti, a destra: la chiglia rossa, la murata grigia. La base in y = 12."""
    s.p([(-20, -9), (8, -11), (18, -14), (13, -1), (9, 6), (5, 12), (-20, 12)], mat, b=3, t=0.8), s.metti(s.M_r(-24, 3, 50, 12), "rosso", 1.6, s=0, su=True), s.metti(s.M_r(-24, 2, 50, 1.2), BIANCO, s=0, su=True)
    for x in (-15, -9, -3):
        s.e(x, -4.4, 1.6, mat="ottone", b=1), s.d(x - 0.5, -5, NERO)
    s.e(10, -6, 1.6, mat="nero", b=1, t=1)


def earl(ic, g):
    """La maschera appesa e fuori è già sera, il cordone che avanza, la busta nel taschino di cuoio, la nave che scende in acqua."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la parete, e una finestra sul venerdì
            s.r(-24, -24, 48, 48, "petrolio", b=0, t=-1), [s.r(-24, y, 48, 1, MAT["petrolio"][1], s=0) for y in (-13, -5, 3, 11)]
        with ic.cosa(9, -8) as s:
            s.r(-8, -9, 15, 16, "legno", b=1.2, t=1), s.r(-6, -7, 11, 12, c(CIELO, 1), s=0), s.metti(s.M_e(0, -2, 3.6) & ~s.M_e(1.8, -3, 3), c(PAGLIA, 14), s=0), s.d(3, -5, BIANCO), s.d(-5, -6, BIANCO), s.d(3, 1, BIANCO), s.r(-6, 3, 11, 2, c(CIELO, 0), s=0)
        with ic.cosa(-6, -14) as s:
            s.r(-1, -3, 2.4, 5, "legno", b=1, t=1.4)
        with ic.cosa(-6, -2, 0.94, rot=-7) as s:
            maschera(s)
        with ic.cosa(10, 11) as s:            # il cestino del pranzo, vuoto
            s.a(0, -5, 3.6, 180, 360, 1.6, "argento"), s.piena([(-8, 0), (-7.6, -4), (-4, -5.6), (4, -5.6), (7.6, -4), (8, 0)], "rosso", b=1.6, t=0.2), s.r(-8, -0.4, 16, 7, "rosso", b=1.6), s.r(-8, -0.6, 16, 1, MAT["rosso"][0], s=0), s.r(-1.6, -1.6, 3.4, 3, "argento", b=1)
    elif g == 1:
        with ic.cosa(0, -1, rot=-32) as s:    # due lamiere e il cordone a squame
            s.r(-18, -13, 36, 13, "acciaio", b=1.6, t=0.4), s.r(-18, 0, 36, 13, "acciaio", b=1.6, t=-0.6)
            for x, y in ((-14, -9), (10, -9), (-14, 9), (12, 9)):
                s.e(x, y, 1.4, mat="ferro", b=1, t=1)
            for i in range(8):
                s.e(-16 + i * 2.6, 0, 2.4, 3, "argento" if i < 5 else "rame", b=1.6, t=0.4 if i < 6 else 1.6)
            s.r(5, -0.6, 13, 1.4, NERO, s=0)
        with ic.cosa(14, -14, rot=36) as s:   # la pinza con l'elettrodo
            s.r(-2, -7, 4.6, 9, "rosso", b=1.6), s.l(0.2, 2, 0.2, 12, 1.4, "argento", t=1)
        with ic.cosa(ombra=False) as s:       # l'arco
            s.p(stellato(6, -4, 6.4, 2.6, 8, 10), "giallo", b=1.2, t=1.6), s.p(stellato(6, -4, 3.6, 2, 8, 10), BIANCO, s=0)
        scintille(ic, 6, -4, ((60, 8, 13), (95, 8, 16), (130, 9, 14), (20, 8, 12), (170, 9, 13), (200, 8, 12), (76, 13, 19), (112, 12, 19)))
    elif g == 2:
        with ic.cosa(0, -6, rot=5) as s:      # la busta, con i biglietti che si affacciano
            for i, x in enumerate((-6, -1, 4)):
                s.r(x - 5, -13 - (i % 2) * 2, 11, 14, "verde", b=1.2, t=0.4 + 0.4 * (i % 2)), s.e(x + 0.4, -8 - (i % 2) * 2, 2, mat=MAT["verde"][6], s=0)
            s.r(-10, -5, 21, 22, "sabbia", b=1.4, t=0.4), s.p([(-10, -5), (11, -5), (11, -3), (0.5, 2), (-10, -3)], "sabbia", b=1, t=1.4), s.r(-4.6, 3.6, 11, 1, c(ASFALTO, 5), s=0)
        with ic.cosa(0, 6) as s:              # il taschino di cuoio
            s.p([(-14, -2), (14, -2), (14, 8), (0, 14), (-14, 8)], "cuoio", b=2.4), s.p([(-15, -3), (15, -3), (15, 1), (0, 5), (-15, 1)], "cuoio", b=1.4, t=0.8), s.e(0, 1.4, 1.8, mat="ottone", b=1.2)
            for i in range(6):                # la cucitura
                s.d(-12 + i * 2, 6 + i * 0.8, CREMA), s.d(11 - i * 2, 6 + i * 0.8, CREMA)
            for x, y in ((-8, 3), (7, 5), (9, 2), (-4, 9)):      # i segni delle scintille
                s.d(x, y, NERO)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 60, c(CIELO, 7), s=0), s.r(-24, -8, 48, 12, c(CIELO, 9), s=0), s.r(-24, 7, 48, 30, c(MARE, 5), s=0), s.r(-24, 7, 48, 1, c(MARE, 10), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la gru
            s.r(-15, -18, 2.4, 26, "arancio", b=1, t=-0.6), s.r(-20, -17, 26, 2.4, "arancio", b=1, t=-0.6), s.l(3, -15, 3, -9, 1, NERO, s=0)
        with ic.cosa(1, 2, rot=9) as s:
            scafo(s)
            s.r(-14, -14, 13, 5, "bianco", b=1.2), [s.r(x, -12.6, 2, 1.6, "vetro", b=1, s=0) for x in (-12, -8, -4)], s.r(-10, -19, 5, 5, "rosso", b=1.2), s.r(-10, -18, 5, 1.4, BIANCO, s=0)
        with ic.cosa(ombra=False) as s:       # l'onda del varo
            s.nuvola([(14, 11, 3.4), (18, 8, 2.8), (9, 13, 3), (19, 13, 2.6), (3, 14.6, 2.4)], "nuvola", b=2.4, t=0.8)
            s.piena([(-20, 14), (-10, 13), (0, 15), (12, 14.4), (20, 15), (14, 19), (-12, 19)], "acqua", b=1.6, t=0.6)
        with ic.cosa(ombra=False) as s:       # la bottiglia sulla prua
            s.p(stellato(17, -6, 5, 2.2, 7), "giallo", b=1, t=1.4), s.p([(19, -13), (22, -11), (20, -7), (17, -9)], "verde", b=1.4)
        for x, y, m in ((-6, -21, AMBRA), (8, -20, ROSSO), (12, -17, BIANCO), (-18, -4, ROSSO), (13, -11, c(MARE, 12))):
            ic.pixel(x, y, m)


# ==================================================================================================== HUDSON HORNET 1951

def muso_hornet(s, mat="salvia", tetto="sabbia"):
    """La Hornet di fronte: larga e bassa, la calandra a sorriso con il triangolo di cromo, il punto rosso in cima. Base in y = 0, larga 38."""
    for v in (-1, 1):
        s.r(v * 13.4 - 2.8, -4, 5.6, 5, "gomma", b=1.4)
    s.piena([(-12, -13), (-9, -19), (0, -20.4), (9, -19), (12, -13)], tetto, b=2.4), s.p([(-9.6, -13.6), (-7.4, -17.6), (-0.8, -18.4), (-0.8, -13.6)], "vetro", b=1), s.p([(9.6, -13.6), (7.4, -17.6), (0.8, -18.4), (0.8, -13.6)], "vetro", b=1)
    s.piena([(-18.6, -3), (-19, -9), (-14, -13), (-6, -14.4), (6, -14.4), (14, -13), (19, -9), (18.6, -3), (0, -1.6)], mat, b=4, t=0.4)
    s.piena([(-12, -3), (-10.6, -7.4), (0, -9.4), (10.6, -7.4), (12, -3)], "argento", b=1.4), s.piena([(-10, -3.4), (-8.6, -6), (0, -7.6), (8.6, -6), (10, -3.4)], NERO, s=0)
    s.via([(-6, -2.6), (0, -9.4), (6, -2.6)], 1.4, "argento", s=0, t=1), s.l(-9, -4.6, 9, -4.6, 1, "argento", s=0, t=0.6), s.e(0, -9.8, 1.6, mat="rosso", b=1, t=0.8)
    for v in (-1, 1):
        s.e(v * 14.4, -8.4, 2.9, mat="argento", b=1), s.e(v * 14.4, -8.4, 1.9, mat="carta", b=1, s=0, t=1)
    s.r(-19, -3, 38, 2.4, "argento", b=1.2)


def hornet_passo(ic, g):
    """La batteria con la bandiera sul morsetto, il gesso della prima fila, il telo a scacchi e le foglie d'ottobre, la corona larga quanto la pista."""
    if g == 0:
        with ic.cosa(-1, 4) as s:             # una batteria del sabato
            s.r(-14, -6, 28, 17, "nero", b=2, t=1), s.r(-15, -9, 30, 4.4, "nero", b=1.4, t=1.8), s.r(-14, 7, 28, 2, "nero", b=1, t=0.4, s=0), [s.e(x, -9.4, 1.6, 1, "giallo", b=1) for x in (-4.6, 0, 4.6)]
            s.r(-11, -2.6, 22, 8, "rosso", b=1, t=0.4), scritta(s, 0.4, 1.4, "SAB", CREMA)
            s.r(-12, -13, 4, 4.4, "argento", b=1.2), s.r(8, -13, 4, 4.4, "argento", b=1.2)
        with ic.cosa(9, -8) as s:             # la bandiera al polo positivo
            s.l(0, 0, 0, -11, 1.4, "legno", t=1.6), scacchi(s, -10, -11, 10, 7, 2)
        with ic.cosa(ombra=False) as s:       # e la scossa a quello negativo
            s.p([(-9, -16), (-13, -10.6), (-10.6, -10.6), (-13, -6), (-6.6, -12), (-9, -12), (-6, -16)], "giallo", b=1, t=1.4)
        cuscinetti(ic, ((-17, 14, 2.4), (-13, 15.4, 2), (15, 14, 2.6), (19, 15, 2)), "sabbia", 2)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 2, 48, 24, c(PAGLIA, 7), s=0), s.r(-24, 2, 48, 1, c(PAGLIA, 10), s=0), s.p([(-20, 12), (20, 12), (22, 14), (-22, 14)], BIANCO, s=0)
            for v in (-1, 1):
                s.p([(v * 11, 2), (v * 12, 2), (v * 15, 12), (v * 13, 12)], BIANCO, s=0)
        for v, m in ((-1, "rosso"), (1, "blu")):              # gli altri, mezza macchina indietro
            with ic.cosa(v * 17, 5, 0.52, dentro=ic.dentro) as s:
                muso_hornet(s, m, "bianco")
        with ic.cosa(0, 11, 0.78) as s:
            muso_hornet(s)
        with ic.cosa(0, -12) as s:            # il semaforo del via
            s.r(-9, -3, 18, 6, "nero", b=1.4, t=1), [s.e(x, 0, 2, mat=m, b=1.4, t=0.8) for x, m in ((-5.6, "ferro"), (0, "ferro"), (5.6, "verde"))]
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 20, c(PAGLIA, 6), s=0), s.r(-24, 9, 48, 1, c(PAGLIA, 9), s=0)
        with ic.cosa(0, -9) as s:             # il telo dell'arrivo
            s.l(-17, -6, -17, 20, 2, "legno", t=1.4), s.l(17, -6, 17, 20, 2, "legno", t=1.4), scacchi(s, -16, -5, 32, 9, 3), s.r(-16, 4, 32, 1.4, "rosso", b=1)
        with ic.cosa(-1, 14, 0.86) as s:
            hornet(s, numero="7")
        with ic.cosa(ombra=False) as s:       # ottobre
            for x, y, m in ((-13, -1, "arancio"), (12, 0, "rosso"), (5, -3, "giallo"), (-18, 5, "giallo"), (18, 13, "arancio"), (-6, 1, "rosso")):
                s.piena([(x - 2.6, y + 1.6), (x - 0.6, y - 1.8), (x + 2.6, y - 2.2), (x + 1, y + 1.4)], m, b=1.2, t=0.4)
    else:
        with ic.cosa(0, 7) as s:              # la pista, e la corona posata in mezzo
            s.e(0, 0, 19, 9.6, "sabbia", b=2.4, t=-0.4), s.e(0, -1, 11.6, 4.6, "verde", b=1.4)
            for a in range(0, 360, 24):
                s.d(15.4 * cos(radians(a)), 7.4 * sin(radians(a)), MAT["sabbia"][1], 2, 1)
        with ic.cosa(0, -5, 0.84) as s:
            s.p([(-11, 7), (-13, -8), (-6.6, -1), (0, -11), (6.6, -1), (13, -8), (11, 7)], "oro", b=2, t=0.4), s.e(0, 7, 11, 2.6, "oro", b=1.4), s.r(-10.6, 3, 21.4, 1, MAT["oro"][1], s=0)
            for x, y, m in ((-13, -9, "rosso"), (0, -12, "turchese"), (13, -9, "rosso")):
                s.e(x, y, 2, mat=m, b=1.6, t=0.8)
            for x, m in ((-6, "turchese"), (0, "rosso"), (6, "turchese")):
                s.e(x, 5.6, 1.6, mat=m, b=1, t=0.6)
        with ic.cosa(6, 18, 0.52, rot=-6) as s:
            hornet(s)
        cuscinetti(ic, ((-6, 15, 2.2), (-10, 13.4, 2.6), (-14, 11, 2)), "nuvola", 2)


def pistone(s, x, y, mat="argento"):
    """Un pistone con la sua biella: il cielo in y, la biella scende."""
    s.p([(x - 1, y + 5), (x + 1, y + 5), (x + 1.4, y + 12), (x - 1.4, y + 12)], "argento", b=1, t=0.4), s.r(x - 2.4, y, 4.8, 6, mat, b=1.4, t=0.4), s.r(x - 2.4, y + 1.6, 4.8, 1, MAT["ferro"][1], s=0)


def grossa_cifra(s, quale, mat, x=0, y=0):
    """Il 6 e l'8 a tutto tondo, alti 22."""
    if quale == 6:
        s.via(morbida([(x + 5, y - 10), (x - 2, y - 7), (x - 5.6, y + 1), (x - 5.4, y + 5)]), 4.6, mat), s.a(x, y + 4.6, 5.4, 0, 360, 4.6, mat, s=0)
    else:
        s.a(x, y - 5.4, 4.2, 0, 360, 4, mat), s.a(x, y + 4.8, 5.2, 0, 360, 4.4, mat, s=0)


def hornet_quarto(ic, g):
    """Il cartello del dritto che si addormenta, sei pistoni in riga, il sei in piedi e l'otto per terra, il calabrone."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:     # dritto fino in fondo
            s.r(-24, -24, 48, 30, c(MARE, 9), s=0), s.r(-24, 4, 48, 20, c(VERDE, 6), s=0), s.r(-24, 4, 48, 1, c(VERDE, 10), s=0), s.p([(7, 4), (8.6, 4), (20, 24), (-10, 24)], c(ASFALTO, 6), s=0), [s.r(7 - i * 0.6, y, 1.4, 1 + i, AMBRA, s=0) for i, y in enumerate((6, 9, 13))]
        with ic.cosa(-3, 0) as s:
            s.r(-1, 8, 2.4, 12, "argento", b=1), s.p([(0, -16), (13.4, -2.6), (0, 11), (-13.4, -2.6)], "giallo", b=1.6), s.via([(0, -13.4), (10.6, -2.6), (0, 8.2), (-10.6, -2.6), (0, -13.4)], 1, NERO, s=0)
            s.r(-1, -7, 2.4, 11, NERO, s=0), s.p([(0.2, -11.4), (4.4, -6), (-4, -6)], NERO, s=0)
            for v in (-1, 1):                 # le palpebre
                s.a(v * 5.4 + 0.2, -3, 2.2, 0, 180, 1, NERO, s=0)
        with ic.cosa(ombra=False) as s:
            scritta(s, 12, -5, "Z", BIANCO), s.t(16, -12, "Z", BIANCO, 2)
    elif g == 1:
        with ic.cosa(0, 1) as s:
            s.r(-18, 9, 36, 4, "ferro", b=1.6, t=0.6)
            for i in range(6):
                y = (-7, -1, -11, -11, -1, -7)[i]
                x = -15 + i * 6
                s.l(x, 11, x, y + 10, 1.8, "ferro", t=0.6), pistone(s, x, y, "argento" if i % 2 == 0 else "ottone")
            for i in range(7):
                s.e(-18 + i * 6, 11, 1.8, mat="acciaio", b=1.2, t=1)
        with ic.cosa(ombra=False) as s:
            for x in (-3, 3):
                s.p(stellato(x, -14, 2.8, 1.2, 4), "giallo", b=1, t=1)
    elif g == 2:
        suolo(ic, 12, c(TERRA, 5), c(TERRA, 9))
        with ic.cosa(9.6, 9, 0.92, rot=84) as s:      # l'otto, steso
            grossa_cifra(s, 8, "argento", -1, 0)
        with ic.cosa(-10, 0, 1.06) as s:
            grossa_cifra(s, 6, "oro", 0, 0)
        with ic.cosa(ombra=False) as s:       # le stelline che vede
            for x, y in ((3, -4), (9, -7), (15, -4)):
                s.p(stellato(x, y, 2.8, 1.2), "giallo", b=1, t=1)
        with ic.cosa(-7, -14, rot=8) as s:    # la fascia del vincitore
            s.p([(-5, 2.4), (-5.4, -2.6), (-2.4, 0), (0, -3.6), (2.4, 0), (5.4, -2.6), (5, 2.4)], "rosso", b=1.4, t=0.6)
    else:
        for x0, y0, x1, y1 in ((0, -5, -5, -17), (3, -5, 5, -17)):        # le ali
            with ic.cosa(ombra=False) as s:
                s.piena([(x0 - 2, y0), (x1 - 5, y1 + 4), (x1 - 3, y1), (x1 + 2, y1 + 1), (x0 + 3, y0 - 2), (x0 + 2, y0)], "acqua", b=2, t=1.6), s.l(x0, y0, x1 - 1, y1 + 2, 1, MAT["acqua"][3], s=0), s.l(x0 + 1, y0 - 3, x1 + 1, y1 + 3, 1, MAT["acqua"][3], s=0)
        with ic.cosa(0, 0) as s:              # il calabrone, di profilo
            for x, u in ((2, -2), (6, 4), (9, 10)):
                s.via([(x, 2), (u + 2, 8), (u, 13)], 1.6, "mogano", t=0.8)
            s.l(-17, 9, -21, 13, 1.4, "nero", t=1.4)
            m = s.M_p(morbida([(-1, -4), (-8, -5), (-14, -1), (-18, 6), (-18, 10), (-12, 10), (-5, 7), (0, 3)], True))
            s.metti(m, "giallo", 4)
            for k in (2.6, 8.4, 14.2):
                d = (-(s.U + 1) * 0.86 + (s.V + 1) * 0.5)
                s.metti(m & (d > k) & (d < k + 2.6), "mogano", 3, s=0, t=0.6)
            s.e(3, -2, 5.6, 5, "mogano", b=4, t=0.6), s.a(3, -2, 4, 200, 280, 1, MAT["cuoio"][5], s=0)
            s.e(12, -3, 4.8, 5, "arancio", b=3), s.piena([(12, -7), (16, -5), (15.4, 0), (12, 0)], "nero", b=2, t=1.4), s.d(13.4, -5, BIANCO, 2, 1), s.p([(12, 1), (16, 1), (14, 4.4)], "mogano", b=1, t=1)
            s.via([(13, -7), (16, -12), (20, -12)], 1.2, "mogano", t=1), s.via([(10.6, -7), (12, -13), (15.6, -15)], 1.2, "mogano", t=1)
        scia(ic, ((-19, -6, 6), (-18, -11, 5), (-14, 14, 5)))


def hornet_gradino(ic):
    """Il fianco tagliato: la soglia alta, il pavimento più giù, i longheroni fuori, e la scarpa che scende."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.r(-24, 15, 48, 12, c(ASFALTO, 4), s=0), s.r(-24, 15, 48, 1, c(ASFALTO, 8), s=0)
    with ic.cosa(0, 0) as s:
        s.piena([(-19, 14), (-20, 4), (-18, -3), (-12, -5), (-10, -3), (-10, 11), (-12, 14)], "salvia", b=3), s.r(-15.6, 1, 6, 9, "acciaio", b=1.4, t=0.6), s.r(-14, 2.6, 2.8, 6, MAT["ferro"][0], s=0)      # soglia e longherone
        s.r(-11, 9, 31, 3, "acciaio", b=1.2, t=0.4), s.r(-9.4, 7, 30, 2.4, "granata", b=1, t=0.8)
        s.piena([(9, 7), (9, 0), (14, -1), (20, -1), (20, 7)], "sabbia", b=2.4), s.piena([(16, 0), (17, -13), (21, -13), (21, 0)], "sabbia", b=2.4)
    with ic.cosa(1, -3, rot=16) as s:         # la gamba e la scarpa
        s.p([(-6, -16), (2, -16), (2.4, -2), (-4, -2)], "bianco", b=2, t=0.2), s.r(-3.4, -2, 5.4, 3, "rosso", b=1), s.piena([(-4, 0), (2, 0), (5, 3), (10, 5), (10, 8), (-4, 8)], "mogano", b=2.4, t=1), s.r(-4.4, 7, 15, 1.8, "nero", b=1, t=1)
    with ic.cosa(ombra=False) as s:
        freccia(s, [(-6, -14), (-7, -10), (-5.4, -5)], 2, "giallo", 3.4)


def hornet_doppio(ic):
    """Due filtri, due carburatori, un solo collettore, e la stessa nuvoletta."""
    with ic.cosa(0, 5) as s:
        s.piena([(-17, 12), (-15, 7), (15, 7), (17, 12)], "ferro", b=2, t=0.8), s.r(-18, 11, 36, 3, "ferro", b=1.2, t=0.4)
        for v in (-1, 1):
            s.r(v * 9 - 3.4, 0, 6.8, 8, "ottone", b=1.6), s.d(v * 9 - 1, 3, MAT["ottone"][1], 2, 2), s.r(v * 9 - 7.4, -7, 14.8, 6, "rosso", b=1.6, rad=1.4), s.r(v * 9 - 6.6, -4.6, 13.2, 1.4, MAT["rosso"][0], s=0), s.e(v * 9, -7, 7.4, 2, "rosso", b=1.4, t=0.8), s.e(v * 9, -8, 1.6, 1, "argento", b=1)
    with ic.cosa(ombra=False) as s:
        for v in (-1, 1):
            s.e(v * 7, -6, 1.1, mat="bianco", b=1, t=1), s.e(v * 5, -8.6, 1.6, mat="bianco", b=1, t=1)
        s.nuvola([(-8, -14, 4), (-2, -16, 4.6), (5, -15.6, 4.4), (10, -13.4, 3.4), (0, -12.6, 4)], "bianco", b=3, t=0.8)
    with ic.cosa(0, -14.4, ombra=False, filo=False) as s:     # il pensiero
        scacchi(s, -4, -3.4, 9, 6, 1.6), s.r(-5, -3.4, 1, 9, MAT["legno"][1], s=0)


def hornet_terra(ic):
    """Il sole a filo di pista, la Hornet controluce, la coda di polvere."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 48, c(TERRA, 9), s=0), s.r(-24, -10, 48, 40, c(TERRA, 11), s=0), s.r(-24, -3, 48, 40, c(PAGLIA, 11), s=0)
        s.e(6, 1, 12, mat=c(PAGLIA, 13), s=0), s.e(6, 1, 10, mat=c(PAGLIA, 15), s=0), s.r(-24, 7, 48, 20, c(TERRA, 5), s=0), s.r(-24, 7, 48, 1, c(PAGLIA, 12), s=0)
        for x, y, w in ((-10, 10, 7), (4, 14, 9), (-4, 17, 6), (10, 10, 5)):
            s.r(x, y, w, 1, c(TERRA, 8), s=0)
    with ic.cosa(ombra=False) as s:
        s.nuvola([(-9, 8, 4), (-14, 4, 5), (-18, -2, 5), (-19, 8, 5), (-13, 11, 3.6), (-14, -4, 3.4)], "sabbia", b=4, t=-0.2)
    with ic.cosa(4, 12, 0.8, rot=-3) as s:
        hornet(s, "mogano", "mogano")


# ==================================================================================================== MERCURY EIGHT 1949

def muso_eight(s, mat="blu"):
    """La Mercury tagliata, di fronte: tonda, i fari infossati, la calandra a denti. Base in y = 0, larga 36."""
    for v in (-1, 1):
        s.r(v * 13 - 2.6, -4, 5.4, 5, "gomma", b=1.4)
    s.piena([(-11, -12), (-8.6, -16.4), (0, -17.8), (8.6, -16.4), (11, -12)], mat, b=2.4), s.p([(-9, -12.4), (-7.4, -15), (-0.8, -15.6), (-0.8, -12.4)], "vetro", b=1), s.p([(9, -12.4), (7.4, -15), (0.8, -15.6), (0.8, -12.4)], "vetro", b=1)
    s.piena([(-18, -3), (-18.4, -8.4), (-14, -12.4), (-6, -13.6), (6, -13.6), (14, -12.4), (18.4, -8.4), (18, -3), (0, -1.6)], mat, b=4, t=0.6), s.piena([(-7, -13), (0, -14), (7, -13), (4, -8), (-4, -8)], mat, b=2, t=1.4, s=0)
    s.piena([(-11.6, -5), (-9, -7.8), (9, -7.8), (11.6, -5), (9, -2.6), (-9, -2.6)], "argento", b=1.2), s.r(-9.6, -6.8, 19.2, 3.4, NERO, s=0), [s.r(-9 + i * 2.6, -6.8, 1.4, 3.4, "argento", b=1, s=0, t=1) for i in range(8)]
    for v in (-1, 1):
        s.e(v * 14.4, -7.8, 2.8, mat=giu(mat, 2), s=0), s.e(v * 14.4, -7.8, 2, mat="carta", b=1, t=1)
    s.r(-18, -2.6, 36, 2.2, "argento", b=1.2)


def eight_stile(ic, g):
    """La porta senza maniglia, i profili che volano via, lo stagno sotto la lima, e l'auto di prima ridotta a un contorno."""
    if g == 0:
        with ic.cosa(-1, 1) as s:             # la porta, con il buco stuccato
            s.piena([(-15, -4), (-9, -14), (6, -14), (13, -14), (14, -4), (14, 14), (-13, 14)], "blu", b=2.4), s.p([(-11, -5), (-7, -12), (10, -12), (10, -5)], "vetro", b=1.2, t=-0.8), s.l(-2, -6.4, 4, -11, 1, MAT["vetro"][5], s=0)
            s.l(-14, 9, 14, 9, 1, "argento", s=0, t=1), s.e(6, 1.4, 6.4, 4, "grigio", b=1.4, t=-0.4), s.d(3, 1, NERO, 2, 2), s.d(8, 1, NERO, 2, 2)
        with ic.cosa(-7, 5, rot=-22) as s:    # la maniglia, per conto suo
            s.r(-8, -2, 15, 3.4, "argento", b=1.6, rad=1.4), s.r(-7, 0.6, 3, 3.4, "argento", b=1), s.r(3.4, 0.6, 3, 3.4, "argento", b=1), s.e(5, -0.4, 1, mat=NERO, s=0)
        with ic.cosa(14, 9, rot=30) as s:     # il cacciavite
            s.r(-2, 0, 4.4, 9, "rosso", b=1.6, rad=1), s.r(-0.8, -9, 1.8, 9, "argento", b=1), s.r(-1.4, -10, 3, 2, "argento", b=1)
    elif g == 1:
        terra(ic, 12)
        with ic.cosa(0, 15, 0.92) as s:
            eight(s, "blu", maniglie=False, cromo=False)
        with ic.cosa(-2, -8, rot=-7) as s:    # il profilo si arrotola
            s.curva([(-17, 6), (-6, 3), (4, 3), (11, 1), (15, -4), (11, -8), (7, -4), (10, -2)], 2.4, "argento", t=0.6)
        with ic.cosa(-10, -9, rot=16) as s:
            s.r(-7, -2, 14, 3.4, "argento", b=1.4, rad=1.4), s.r(-3, -1, 6, 1.4, "rosso", b=1, s=0)
        with ic.cosa(ombra=False, filo=False) as s:           # i buchi rimasti sul fianco
            for x in (-13, -8, -3, 2, 7):
                s.d(x, 9.4, NERO)
        luccica(ic, 13, -11, 1)
    elif g == 2:
        with ic.cosa(0, 9) as s:              # il parafango e la colata di stagno
            s.piena([(-20, 9), (-18, 0), (-8, -6), (4, -5), (14, 0), (20, 9)], "blu", b=4), s.piena([(-9, 0), (-5, -5), (3, -5), (8, -2), (4, 2), (-3, 3)], "argento", b=2.4, t=0.4)
        with ic.cosa(-3, -3, rot=-14) as s:   # la lima da carrozziere, con i due pomoli
            for x in (-10, 10):
                s.r(x - 1, -5, 2.4, 6, "ottone", b=1), s.e(x + 0.2, -6.4, 3.4, 2.8, "rosso", b=2.4)
            s.r(-15, 0, 30, 5, "argento", b=1.4, t=0.2), [s.l(-13 + i * 2.8, 1, -14.4 + i * 2.8, 4.4, 1, MAT["ferro"][1], s=0) for i in range(11)]
        with ic.cosa(ombra=False) as s:       # i trucioli
            for x, y, a in ((-16, 8, 0), (15, 3, 120), (17, 7, 200), (12, 6, 260)):
                s.a(x, y, 1.8, a, a + 230, 1.2, "argento", t=1)
        with ic.cosa(13, -10, rot=30) as s:   # la bacchetta di stagno
            s.r(-1.6, -6, 3.4, 11, "argento", b=1.4, t=0.8), s.piena([(-1.4, 4), (1.6, 4), (1.4, 8), (0, 9.4), (-1.2, 8)], "argento", b=1.4, t=1.4)
    else:
        for x, y in ((-15, -12), (14, -12), (17, -5), (-18, -6), (9, -14)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(ombra=False, filo=False) as s:           # com'era: tratteggiata
            q = morbida([(-17, 1), (-14, -3), (-9, -8), (-2, -10), (4, -8), (9, -2)], passi=10)
            for i in range(0, len(q) - 2, 4):
                s.l(*q[i], *q[i + 1], 1, c(CIELO, 11), s=0)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 13, 48, 12, c(MARE, 2), s=0), s.r(-24, 13, 48, 1, c(MARE, 6), s=0), s.e(0, 14.4, 17, 2, c(CIELO, 6), s=0)
        with ic.cosa(0, 13.6, 0.98) as s:
            eight(s, "viola", "viola", tagliato=True, gonne=True, maniglie=False, cromo=False, filetto=AMBRA)
        luccica(ic, 6, 1, 1), luccica(ic, -13, 4, 1)


def eight_strada(ic, g):
    """Il lungomare al tramonto, il signore che va più svelto, l'orologio che ha perso le lancette, la notte in cui si fermano tutti a guardarla."""
    if g == 0:
        sole(ic, 9, 6, 9)
        with ic.cosa(ombra=False) as s:
            palma(s, -16, 13, 22, 3), palma(s, 15, 13, 17, 2)
        terra(ic, 12)
        with ic.cosa(0, 15, 0.86) as s:
            eight(s, "turchese", "bianco")
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 26, c(MARE, 10), s=0), s.piena([(-26, 8), (-18, 0), (-6, -3), (6, 0), (16, -3), (26, 0), (26, 8)], c(VERDE, 6), s=0), s.r(-24, 4, 48, 6, c(NEUTRO, 9), s=0), s.r(-24, 4, 48, 1, c(NEUTRO, 12), s=0), s.r(-24, 9, 48, 20, c(ASFALTO, 5), s=0)
        with ic.cosa(11, 9, 1.3) as s:        # lui è già davanti, con il giornale
            s.l(-0.6, -5, -3.6, -1, 1.8, "jeans", t=0.6), s.l(0.6, -5, 3, -0.6, 1.8, "jeans", t=1), s.r(-2.4, -10.4, 5, 6, "rosso", b=1.4), s.l(1, -9, 3.6, -6.6, 1.4, "rosso", t=1), s.r(2.4, -8, 3, 3.6, "carta", b=1), s.e(0, -12.4, 2.3, mat="pelle", b=1.6), s.r(-3.4, -14.4, 6.8, 1, "cuoio", b=1), s.r(-2, -16.4, 4, 2.4, "cuoio", b=1)
        with ic.cosa(-7, 16, 0.8) as s:
            eight(s)
        with ic.cosa(ombra=False, filo=False) as s:
            for y in (-4, 0):
                s.r(1, y, 4, 1, BIANCO, s=0)
    elif g == 2:
        with ic.cosa(-3, -2) as s:            # il quadrante vuoto
            s.e(0, 0, 14.4, mat="ottone", b=2.4), s.e(0, 0, 11.6, mat="carta", b=1, t=0.8)
            for i in range(12):
                x, y = giro(0, 0, 9.6, i * 30)
                s.d(x - 0.5, y - 0.5, NERO, 2 if i % 3 == 0 else 1, 2 if i % 3 == 0 else 1)
            s.e(0, 0, 1.4, mat="ottone", b=1)
        with ic.cosa(14, 2, rot=24) as s:     # le lancette, cadute
            s.p([(-1.8, 9), (0, -11), (1.8, 9)], "rosso", b=1, t=0.8), s.e(0, 9, 2.6, mat="rosso", b=1.4, t=0.4), s.d(-0.5, 8.6, NERO)
        with ic.cosa(6, 14, rot=-68) as s:
            s.p([(-2.2, 6), (0, -7), (2.2, 6)], "rosso", b=1, t=0.8), s.e(0, 6, 2.6, mat="rosso", b=1.4, t=0.4), s.d(-0.5, 5.6, NERO)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:     # i lampioni e la strada bagnata
            for v in (-1, 1):
                s.p([(v * 15, -12), (v * 7, 12), (v * 23, 12)], c(CIELO, 4), s=0)
            s.r(-24, 11, 48, 14, c(MARE, 2), s=0), s.r(-24, 11, 48, 1, c(MARE, 6), s=0)
            for x, y, w in ((-13, 14, 8), (5, 14, 8), (-9, 16, 5), (4, 17, 6)):
                s.r(x, y, w, 1, c(CIELO, 8), s=0)
        for v in (-1, 1):
            with ic.cosa(ombra=False) as s:
                s.r(v * 18 - 0.8, -12, 1.8, 24, "ferro", b=1, t=1), s.l(v * 18, -13, v * 14, -14, 1.6, "ferro", t=1), s.e(v * 13.4, -12.6, 2.4, 1.8, "giallo", b=1.4, t=2)
        with ic.cosa(0, 12, 0.94) as s:
            muso_eight(s, "granata")
        with ic.cosa(ombra=False) as s:       # un cuore, senza dirlo a nessuno
            s.piena([(0, -8), (-4.4, -12), (-3.6, -15.4), (0, -13.4), (3.6, -15.4), (4.4, -12)], "rosa", b=2, t=1)
        luccica(ic, -9, 0, 1), luccica(ic, 11, 6, 1)


def eight_vernice(ic):
    """Le mani di trasparente una sull'altra, come fogli; in cima il blocchetto della carta vetrata."""
    toni = (("ferro", 0), ("grigio", 0), ("blu", -0.6), ("blu", 0.6), ("acqua", 0), ("acqua", 0.8), ("acqua", 1.6), ("vetro", 2.4))
    for i, (m, t) in enumerate(toni):
        y = 14 - i * 3
        with ic.cosa(-1, y, ombra=False) as s:
            s.p([(-17, 0), (0, -7), (17, 0), (0, 7)], m, b=1, t=t)
    with ic.cosa(0, -10, rot=-22) as s:
        s.r(-8, -4, 16, 6, "legno", b=1.6, t=1.4, rad=1), s.r(-8, 1.4, 16, 2.4, "arancio", b=1, t=-0.4)
    with ic.cosa(ombra=False) as s:
        s.a(1, -8, 13, 200, 238, 1.4, "bianco"), s.a(1, -8, 13, -30, 6, 1.4, "bianco")
    luccica(ic, 11, -2, 2), luccica(ic, -12, 0, 1)


def eight_litoranea(ic):
    """Il gomito fuori dal finestrino, e l'onda che va allo stesso passo."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 30, c(CIELO, 8), s=0), s.r(-24, -10, 48, 6, c(CIELO, 10), s=0), s.e(-9, -9, 4.4, mat=c(PAGLIA, 14), s=0), s.r(-24, -4, 48, 30, c(MARE, 6), s=0), s.r(-24, -4, 48, 1, c(MARE, 12), s=0)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:         # l'onda, che si arriccia
        s.piena([(-26, 10), (-20, 2), (-12, -5), (-3, -8), (4, -5), (5, 0), (1, 1), (0, -3), (-5, -2), (-8, 4), (-4, 10)], "acqua", b=3), s.curva([(-20, 1), (-12, -6), (-3, -9), (4, -6), (5.6, -1), (2, 1)], 2.2, "bianco", t=1)
    with ic.cosa(0, 0) as s:                  # la porta, il finestrino
        s.piena([(-22, 24), (-22, 7), (-8, 4), (8, 4), (22, 7), (22, 24)], "blu", b=3, t=0.2), s.l(-22, 7.4, 22, 7.4, 1.6, "argento", t=0.8), s.l(17, 6, 9, -16, 3, "argento", t=0.2)
    with ic.cosa(1, 3) as s:                  # la manica bordeaux e crema, l'avambraccio
        s.piena([(14, -6), (6, -7), (1, 0), (1, 8), (7, 10), (13, 5)], "granata", b=3, t=1), s.l(3, -4, 10, 6, 1.4, "sabbia", s=0, t=1), s.piena([(2, 5), (6, 8), (3, 11), (-9, 10), (-11, 6), (-8, 4)], "pelle2", b=2.4, t=1), s.piena([(-9, 4), (-14, 4), (-16, 7), (-13, 10), (-9, 10)], "pelle2", b=2, t=1.4)
        for x in (-15, -13, -11):
            s.d(x, 9, MAT["pelle2"][2], 1, 2)
    luccica(ic, -13, 6, 1)


def eight_affare(ic):
    """Il barattolo di vernice: sopra i pennelli, sotto i biglietti che traboccano."""
    with ic.cosa(1, -6) as s:                 # biglietti e pennello
        for x, r_, m in ((-7, -20, 0.2), (6, 18, 0.4), (-1, -4, 0.8)):
            th = radians(r_)
            P = lambda u, v: (x + u * cos(th) - v * sin(th), v * cos(th) + u * sin(th))
            s.p([P(-5, -10), P(5, -10), P(5, 8), P(-5, 8)], "verde", b=1.2, t=m), s.e(*P(0, -4), 2.4, mat=MAT["verde"][6], s=0), s.l(*P(-3.4, -8.6), *P(3.4, -8.6), 1, MAT["verde"][6], s=0)
        s.l(11, 0, 15, -9, 2.4, "legno", t=1.4), s.p([(12.6, -8), (17, -6), (20, -13), (16, -14)], "blu", b=1.4, t=0.6)
    with ic.cosa(0, 7) as s:
        s.curva([(-11, -6), (-15, 2), (-6, 9)], 1.4, "argento"), s.r(-11, -6, 22, 17, "argento", b=5), s.r(-11, -2, 22, 10, "granata", b=4, t=0.6, s=0), s.r(-12, -7, 24, 2.6, "argento", b=1.2, t=0.8)
        s.t(0.5, 3, "$", CREMA, 1), s.r(-8, 2.6, 5, 1, CREMA, s=0), s.r(4, 2.6, 5, 1, CREMA, s=0)
        s.piena([(-9, -7), (-4, -7), (-4.6, 0), (-6, 3), (-7.4, 0)], "blu", b=1.4, t=0.6)
    with ic.cosa(13, 14) as s:
        moneta(s, 0, 0, 4), moneta(s, -6, 2, 3)


# ==================================================================================================== NASH METROPOLITAN 1956

def sopra(s, mat="turchese", w=9, h=17):
    """Un'auto vista da sopra, il muso in alto."""
    s.r(-w / 2, -h / 2, w, h, mat, b=2, rad=2.4), s.r(-w / 2 + 1, -1, w - 2, 5, "bianco", b=1.4, s=0, t=0.6), s.p([(-w / 2 + 1, -1), (-w / 2 + 1.6, -3.4), (w / 2 - 1.6, -3.4), (w / 2 - 1, -1)], "vetro", b=1, t=-0.8), s.r(-w / 2 + 1.4, 4, w - 2.8, 1.6, "vetro", b=1, t=-0.8), s.d(-w / 2 + 1, -h / 2 + 0.4, CREMA, 1, 1), s.d(w / 2 - 1.6, -h / 2 + 0.4, CREMA, 1, 1)


def metropolitan_strada(ic, g):
    """I tre isolati visti dall'alto, la spesa sul tetto, la mucca che non ne aveva mai viste, l'oceano prima e l'oceano dopo."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 48, c(ASFALTO, 6), s=0)
        for x, m, n in ((-15, "sabbia", "rosso"), (-3, "granata", "sabbia"), (9, "salvia", "bianco")):       # tre isolati
            with ic.cosa(x, -3) as s:
                s.r(-4.4, -9, 9, 14, "grigio", b=1, t=0.4), s.r(-3.4, -8, 7, 5.4, m, b=1.2), s.r(-3.4, -1.6, 4, 5.4, n, b=1.2), s.r(1.4, -1.6, 2.4, 5.4, "verde", b=1, t=0.4)
        with ic.cosa(ombra=False) as s:       # andata, e ritorno
            s.via([(-17, 14), (13, 14), (16.4, 11), (16.4, 7)], 1.6, "giallo", t=0.6), s.via([(16.4, 7), (13, 5.4), (-8, 5.4)], 1.6, "giallo", t=0.6), s.p([(-7, 2.4), (-7, 8.6), (-12, 5.4)], "giallo", b=1, t=0.6)
        with ic.cosa(1, 11, 0.86, rot=90) as s:
            sopra(s)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la bottega
            s.r(-24, -10, 48, 24, "rame", b=0, t=-1.4), s.r(-15, -4, 13, 12, "giallo", b=1, t=1), s.r(2, -4, 13, 12, "giallo", b=1, t=1)
            for i in range(8):
                s.piena([(-20 + i * 5, -15), (-15 + i * 5, -15), (-15 + i * 5, -8), (-17.5 + i * 5, -6), (-20 + i * 5, -8)], "verde" if i % 2 == 0 else "bianco", b=1, t=0.4)
        terra(ic, 12)
        with ic.cosa(-1, -4, 0.94) as s:      # sul tetto ci sta tutto
            s.r(-8, -7, 7, 8, "sabbia", b=1.4), s.l(-6, -7, -7, -12, 2, "verde", t=0.6), s.l(-4, -7, -3, -12, 2, "arancio"), s.r(0, -6, 6, 7, "carta", b=1.4), s.e(2, -7, 2, mat="rosso", b=1.4), s.e(5, -7, 2, mat="arancio", b=1.4), s.via([(-9, 0.6), (7, 0.6)], 1, "cuoio")
        with ic.cosa(0, 15) as s:
            metropolitan(s)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.piena([(-26, 26), (-24, 3), (-12, -3), (0, 2), (12, -4), (26, 2), (26, 26)], c(VERDE, 7), s=0), s.piena([(-26, 26), (-26, 8), (-6, 6), (26, 9), (26, 26)], c(VERDE, 5), s=0), s.r(-24, 12, 48, 14, c(PAGLIA, 7), s=0), s.r(-24, 12, 48, 1, c(PAGLIA, 10), s=0)
        with ic.cosa(-10, 6) as s:            # la mucca
            for x in (-6, -4, 3, 5):
                s.r(x - 0.8, -3, 1.8, 7, "bianco", b=1)
            s.piena([(-8, -9), (0, -10), (6, -10), (7, -4), (4, -2), (-6, -2), (-8, -4)], "bianco", b=2.4), s.e(-4, -6.6, 2.6, 2, NERO, s=0), s.e(3, -5, 2, 1.8, NERO, s=0), s.l(-8, -8, -10, -2, 1, "bianco")
            s.piena([(5, -13), (10, -13), (11, -8), (9, -5), (6.4, -5), (5, -9)], "bianco", b=2), s.piena([(6.4, -7.6), (10.6, -7.6), (10, -4.4), (7, -4.4)], "rosata", b=1.4), s.d(6, -11, NERO, 1, 2), s.d(9, -11, NERO, 1, 2), s.l(4, -13, 2.4, -14, 1.6, "nero", t=1), s.l(11, -13, 13, -14, 1.6, "nero", t=1)
        with ic.cosa(6, 16, 0.86) as s:
            metropolitan(s)
        cuscinetti(ic, ((-12, 15, 2), (-15, 13.6, 1.8)), "sabbia", 1.6)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la terra, da mare a mare
            s.piena([(-17, 26), (-16, 11), (-13, 6), (-6, 3), (6, 3), (13, 6), (16, 11), (17, 26)], "verde", b=4)
            s.p([(-9, 5), (-1, -11), (7, 5)], "grigio", b=2, t=0.8), s.p([(-3.6, -6), (-1, -11), (1.6, -6), (0, -4.6), (-1.4, -6)], BIANCO, s=0)
        for v in (-1, 1):                     # un'onda per parte
            with ic.cosa(ombra=False, flip=v > 0, dentro=ic.dentro) as s:
                s.piena([(-24, 26), (-24, 5), (-18, 1), (-13, 2), (-11, 6), (-14, 6), (-16, 5), (-17, 9), (-13, 15), (-12, 26)], "acqua", b=2.4, t=0.4), s.curva([(-22, 3), (-18, 0.4), (-13, 1.4), (-11, 5)], 1.6, "bianco", t=1)
        with ic.cosa(ombra=False) as s:
            palma(s, -14, 5, 15, 2)
        with ic.cosa(13, 5) as s:             # e il faro dall'altra parte
            s.p([(-2, 0), (-1.4, -11), (1.4, -11), (2, 0)], "bianco", b=1.2), s.r(-2, -7, 4, 2.4, ROSSO, s=0), s.r(-1.8, -14, 3.6, 3, "giallo", b=1, t=1.6), s.p([(-2.4, -14), (0, -17), (2.4, -14)], "rosso", b=1)
        with ic.cosa(0, 15, 0.74) as s:
            metropolitan(s, "rosso")


def patente(s, w=34, h=23):
    s.r(-w / 2, -h / 2, w, h, "rosa", b=1.4, rad=2, t=1.4)


def metropolitan_quarto(ic, g):
    """Il tetto con il cartello della scuola, la gimcana dall'alto, la patente timbrata, il giocattolo a molla con la fiamma."""
    if g == 0:
        terra(ic, 12)
        with ic.cosa(0, -6) as s:             # il cartello sul tetto
            s.r(-14, -7, 28, 9.4, "giallo", b=1.4, rad=1), scritta(s, 0.5, -2.4, "SCUOLA", NERO)
        with ic.cosa(-1, 14, 0.96) as s:
            metropolitan(s)
        for x, h in ((-17, 11), (17, 13)):
            with ic.cosa(x, 16) as s:
                birillo(s, h)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 48, c(ASFALTO, 7), s=0), s.via(morbida([(-20, 12), (-13, 8), (-9, -6), (-3, -9), (2, 0), (6, 9), (11, 8)]), 5, c(ASFALTO, 5), s=0)
            q = morbida([(-20, 12), (-13, 8), (-9, -6), (-3, -9), (2, 0), (6, 9), (11, 8)])
            for i in range(0, len(q) - 2, 4):
                s.l(*q[i], *q[i + 1], 1.4, BIANCO, s=0)
        for x, y in ((-16, -5), (-3, 1), (7, -2), (-3, 12)):         # i birilli, da sopra
            with ic.cosa(x, y) as s:
                s.r(-3, -3, 6, 6, "arancio", b=1, t=-0.6), s.e(0, 0, 2.4, mat="arancio", b=1.6, t=0.6), s.e(0, 0, 1.3, mat="bianco", b=1, s=0, t=1)
        with ic.cosa(14, -9) as s:
            scacchi(s, -5, -4, 10, 5, 2)
        with ic.cosa(13, 8, 0.9, rot=60) as s:
            sopra(s)
    elif g == 2:
        with ic.cosa(-1, 1, rot=-6) as s:     # la patente
            patente(s), s.r(-14, -8.6, 12, 14, "carta", b=1), s.r(1, -8, 13, 2, c(CIELO, 3), s=0), s.r(-12.4, -7, 9, 11, c(MARE, 10), s=0), s.e(-8, -2.4, 2.6, 3, "pelle", b=1.6, s=0), s.metti(s.M_e(-8, -3.6, 3, 2.6) & (s.V < -3), "mogano", 1, s=0), s.r(-11.4, 1.4, 7, 2.8, "giallo", b=1, s=0)
            for y, w in ((-4, 12), (-1, 9), (2, 11)):
                s.r(1, y, w, 1, c(CIELO, 4), s=0)
            s.via([(-13, 8.4), (-9, 7), (-7, 9), (-4, 7), (0, 8.4)], 1, c(MARE, 3), s=0)
        with ic.cosa(-8, 16, 0.6) as s:
            metropolitan(s)
        with ic.cosa(10, 6, rot=-14) as s:    # il timbro
            s.a(0, 0, 7, 0, 360, 1.6, "rosso", t=0.6), s.via([(-3.6, 0), (-1, 3), (4, -3.4)], 2.2, "verde", t=0.8)
    else:
        with ic.cosa(ombra=False) as s:
            fiamma(s, -17, 13, 8, 15), fiamma(s, -12.6, 15, 6, 9)
        with ic.cosa(3, 13, 1.02, rot=-9) as s:
            metropolitan(s, "rosso", "bianco")
        with ic.cosa(-3, -12, rot=-9) as s:   # la chiavetta della molla
            s.r(-1, 0, 2.4, 7, "ottone", b=1), s.a(-4, -1.6, 3, 0, 360, 2.2, "ottone", t=0.4), s.a(4.4, -1.6, 3, 0, 360, 2.2, "ottone", t=0.4)
        with ic.cosa(ombra=False) as s:
            s.a(-3, -13, 11, 200, 238, 1.4, "bianco"), s.a(-3, -13, 11, -58, -20, 1.4, "bianco")
        scia(ic, ((-19, -5, 6), (-19, 0, 4)))


def metropolitan_passo(ic):
    """Il tornante visto dall'alto: la piccola gira, la lunga è rimasta di traverso."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 48, c(VERDE, 5), s=0)
        via = [(-26, -12), (-8, -13), (8, -10), (12.6, 0), (7, 9), (-8, 12), (-26, 12)]
        s.curva(via, 13.4, c(NEUTRO, 12), s=0), s.curva(via, 11.4, c(ASFALTO, 8), s=0), s.via(morbida(via)[20:24], 1, AMBRA, s=0)
    with ic.cosa(ombra=False) as s:
        for x, y, q in ((-9, 0, 3.4), (-15, 1, 2.6), (-2.6, -0.6, 3), (3, 0, 1.8)):
            s.e(x, y, q, mat="bosco", b=2, t=1.2)
    with ic.cosa(-7, -11, 0.88, rot=28) as s:            # l'altra è rimasta di traverso
        sopra(s, "rosso", 10, 24)
    with ic.cosa(ombra=False) as s:           # e fa manovra
        s.p([(-17, -6), (-17, 1), (-12.4, -2.6)], "giallo", b=1, t=0.8), s.p([(5, -17), (5, -10), (0.6, -13.4)], "giallo", b=1, t=0.8)
    with ic.cosa(10, 7, 0.96, rot=212) as s:
        sopra(s, "turchese", 9.4, 14)
    with ic.cosa(ombra=False, filo=False) as s:
        for q in ([(15, -1), (16, -5)], [(12, -2), (12.6, -6)]):
            s.via(q, 1, BIANCO, s=0)


def metropolitan_cento(ic):
    """Il tachimetro che finisce prima di lei: la lancetta esce dal quadrante, e lui arrossisce."""
    with ic.cosa(-1, 1) as s:
        s.e(0, 0, 16.4, mat="argento", b=2.4), s.e(0, 0, 13.4, mat="carta", b=1, t=0.8)
        for i in range(9):
            a = 150 + i * 26
            s.l(*giro(0, 0, 12.4, a), *giro(0, 0, 9.6 if i % 2 == 0 else 11, a), 1.4, NERO, s=0)
        s.e(-7, 3.6, 2.6, 1.8, "rosata", b=1, s=0, t=-0.8), s.e(7, 3.6, 2.6, 1.8, "rosata", b=1, s=0, t=-0.8)
        s.a(-5, 0, 2, 180, 360, 1, NERO, s=0), s.a(5, 0, 2, 180, 360, 1, NERO, s=0), s.a(0, 4.6, 3, 10, 170, 1.2, c(LUCI, 2), s=0)
    with ic.cosa(-1, 1) as s:
        s.l(0, 0, *giro(0, 0, 21, 22), 2, "rosso", t=0.6), s.e(0, 0, 2.4, mat="argento", b=1.6)
    with ic.cosa(ombra=False) as s:           # il vetro si è arreso
        for q in ([(13, 3), (17, 1), (16, 5)], [(17, 12), (20, 14), (16, 15)], [(20, 3), (22.4, 1), (22, 5)]):
            s.p(q, "acqua", b=1, t=2)


def metropolitan_cura(ic):
    """In un palmo di mano: il cerotto, la chiave da orologiaio."""
    with ic.cosa(0, 11) as s:                 # il palmo
        s.piena([(-17, -3), (-10, 0), (-4, -1), (6, -1), (13, -4), (17, -7), (18, -4), (13, 3), (8, 8), (-6, 9), (-13, 5), (-18, 0)], "pelle", b=3, t=0.6), s.l(-13, 1.4, -5, 3.4, 1, MAT["pelle"][2], s=0), s.l(-11, 4, -3, 6, 1, MAT["pelle"][2], s=0), s.p([(-6, 7), (9, 6), (12, 14), (-7, 14)], "verde", b=1.6)
    with ic.cosa(-1, 10.4, 0.92) as s:
        metropolitan(s)
    with ic.cosa(4, 1.4, rot=-30) as s:       # il cerotto sul cofano
        s.r(-4, -1.6, 8.4, 3.6, "sabbia", b=1, rad=1.4), s.r(-1.2, -1.6, 2.8, 3.6, "carta", b=1, s=0, t=0.8)
    with ic.cosa(14, -10, rot=38) as s:        # la chiave inglese, piccola anche lei
        s.r(-1.4, -2, 3, 13, "argento", b=1.2), s.a(0, -5, 3.4, -50, 230, 2.6, "argento"), s.e(0.1, 11, 2.4, mat="argento", b=1.2), s.d(-0.4, 10.6, NERO)
    with ic.cosa(-12, -9) as s:               # il dado appena tolto
        s.p([giro(0, 0, 4.4, i * 60) for i in range(6)], "ottone", b=1.4), s.e(0, 0, 1.8, mat=NERO, s=0)


# ==================================================================================================== LINCOLN CONTINENTAL 1961

def aereo(s, mat="argento"):
    """Il quadrigetto di profilo, il muso a destra."""
    s.p([(-20, -12), (-16, -12), (-11, -3), (-18, -3)], "rosso", b=1.4), s.piena([(-20, -3), (-10, -5), (12, -5), (19, -2), (20, 0), (15, 2.6), (-8, 2.6), (-18, -0.6)], mat, b=3, t=0.6), s.metti(s.M_r(-19, -1.6, 34, 1.4), "rosso", 1, s=0, su=True)
    for i in range(8):
        s.d(-9 + i * 3, -3.4, NERO)
    s.p([(14, -4.2), (17.4, -2.4), (14, -2.2)], NERO, s=0), s.p([(3, 0.6), (8, 0.6), (-3, 9), (-7, 9)], mat, b=1.4), s.r(-1, 4, 6, 2.8, "acciaio", b=1.2)


def bombetta(s, x=0, y=0, k=1.0, mat="nero"):
    """La bombetta: la tesa in y."""
    s.piena([(x - 7 * k, y), (x - 6.6 * k, y - 6 * k), (x, y - 9.4 * k), (x + 6.6 * k, y - 6 * k), (x + 7 * k, y)], mat, b=3, t=1.4), s.r(x - 7 * k, y - 2.6 * k, 14 * k, 2.2 * k, "granata", b=1, s=0, t=0.8), s.piena([(x - 11 * k, y - 1.6), (x, y - 0.4), (x + 11 * k, y - 1.6), (x + 7 * k, y + 1.6), (x - 7 * k, y + 1.6)], mat, b=1.2, t=1.6)


def continental_strada(ic, g):
    """Il decollo sopra la testa, il colonnato con le bandiere, il confine tratteggiato, il certificato con il sigillo e il contamiglia."""
    if g == 0:
        terra(ic, 12)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la torre di controllo
            s.r(-16, -2, 4, 14, "grigio", b=1.2), s.p([(-19, -8), (-9, -8), (-11, -2), (-17, -2)], "vetro", b=1, t=1), s.r(-19, -9.4, 10, 2, "bianco", b=1)
        with ic.cosa(3, -5, 0.86, rot=-16) as s:
            aereo(s)
        with ic.cosa(0, 15, 0.84) as s:
            continental(s)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 10, 48, 14, c(ASFALTO, 5), s=0), s.r(-24, 10, 48, 1, c(ASFALTO, 10), s=0)
        with ic.cosa(0, 0) as s:              # il palazzo
            s.r(-15, -7, 30, 17, "sabbia", b=1, t=-0.6), s.p([(-17, -8), (0, -16), (17, -8)], "bianco", b=1.4, t=0.2), s.e(0, -10.8, 1.8, mat="oro", b=1, s=0), s.r(-17, -8, 34, 2.4, "bianco", b=1, t=0.6), s.r(-3, 0, 6, 10, "mogano", b=1)
            for x in (-14, -8.4, 5.4, 11):
                s.r(x, -5.6, 3.2, 16, "bianco", b=1.2)
        for x, m in ((-17, "verde"), (17, "rosso")):           # due bandiere di nessun posto
            with ic.cosa(x, -4, flip=x > 0) as s:
                s.l(0, 13, 0, -9, 1, "argento", t=1), s.piena([(0.6, -9), (5, -8), (9, -9.4), (9, -3.4), (5, -2.4), (0.6, -3.4)], m, b=1.4, t=0.4), s.r(1, -6.6, 7, 1, BIANCO, s=0)
        with ic.cosa(0, 16, 0.8) as s:
            continental(s, "nero", "grigio", True)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:     # due stati, due colori
            s.r(-24, -24, 48, 48, c(VERDE, 7), s=0), s.p([(3, -24), (24, -24), (24, 24), (-4, 24), (-1, 10), (2, 2), (0, -8)], c(PAGLIA, 10), s=0)
            s.via([(-24, 7), (24, 7)], 9, c(NEUTRO, 13), s=0), s.via([(-24, 7), (24, 7)], 7.4, c(ASFALTO, 7), s=0), [s.r(x, 6.6, 4, 1, AMBRA, s=0) for x in range(-20, 24, 8)]
            for (x0, y0), (x1, y1) in (((3, -16), (2, -12)), ((1, -10), (0, -7)), ((1, -4), (2, -1)), ((0, 13), (-2, 16))):
                s.l(x0, y0, x1, y1, 1.8, c(LUCI, 3), s=0)
        with ic.cosa(ombra=False) as s:       # di qua i boschi, di là il deserto
            for x, y in ((-15, -4), (-9, -7), (-13, -10)):
                s.l(x, y, x, y + 4, 1.4, "legno"), s.p([(x - 3.4, y + 1.6), (x, y - 5), (x + 3.4, y + 1.6)], "bosco", b=1.6, t=0.6)
            cactus(s, 9, 0, 9), s.p([(12, 0), (13.4, -8), (18, -8), (20, 0)], "arancio", b=1.6), s.r(13, -5, 6, 1, MAT["arancio"][1], s=0)
        with ic.cosa(0, 11, 0.72) as s:
            continental(s)
    else:
        with ic.cosa(0, -1) as s:             # il certificato
            s.r(-17, -13, 34, 27, "carta", b=1.4, t=0.6), s.via([(-15, -11), (15, -11), (15, 12), (-15, 12), (-15, -11)], 1, c(VERDE, 6), s=0), s.r(-10, -8.4, 20, 1.6, c(VERDE, 4), s=0), s.r(-7, -5.4, 14, 1, c(ASFALTO, 9), s=0)
        with ic.cosa(0, 1) as s:              # il contamiglia
            s.r(-15, -4, 30, 9, "argento", b=1.4, rad=1)
            for i, v in enumerate("24000"):
                s.r(-13.4 + i * 5.4, -2.6, 5, 6.4, NERO if i < 4 else c(LUCI, 2), s=0), s.t(-10.4 + i * 5.4, 1, v, BIANCO)
        with ic.cosa(10, 11) as s:            # il sigillo
            s.p([(-4, 2), (-1, 3), (-2.4, 9), (-4.4, 7), (-6.6, 8)], "rosso", b=1), s.p([(4, 2), (1, 3), (2.4, 9), (4.4, 7), (6.6, 8)], "rosso", b=1), s.p(stellato(0, 0, 6, 4.8, 12), "oro", b=1.6), s.e(0, 0, 3.4, mat="oro", b=1.2, t=0.8), s.p(stellato(0, 0, 2.6, 1.2), c(PAGLIA, 5), s=0)
        with ic.cosa(-10, 9, ombra=False, filo=False) as s:
            s.via([(-4, 1), (-2, -1), (0, 1), (2, -1), (5, 0)], 1, c(MARE, 3), s=0)


def continental_velocita(ic, g):
    """Il signore guarda l'ora dal lunotto, la valigetta mette le ali, la lancetta dei minuti raggiunta, l'attaccapanni con il cappello già al suo posto."""
    if g == 0:
        with ic.cosa(0, 1) as s:              # il finestrino di dietro
            s.r(-19, -15, 38, 32, "blu", b=2, t=0.2), s.p([(-14, 5), (-10, -12), (14, -12), (14, 5)], c(CIELO, 2), s=1), s.r(-19, 6, 38, 1.6, "argento", s=0, t=1), s.r(4, 10, 8, 2, "argento", b=1, t=1)
        with ic.cosa(0, 1, dentro=None) as s:
            s.piena([(-9, 5.6), (-8, 0), (-3, -2.4), (3, -1), (6, 5.6)], "grigio", b=2, t=-1.2), s.p([(-1, -1.4), (2, -1), (1.4, 5.6), (-0.6, 5.6)], "bianco", b=1), s.l(1, 0, 1, 5.4, 1, ROSSO, s=0)
            s.piena([(-4, -9), (3, -9), (4, -5.6), (3, -2), (-2, -1.4), (-4.4, -5)], "pelle", b=2, t=0.4), s.d(1.4, -6, NERO, 1, 2), s.l(0.6, -3.6, 4, -3.6, 1.6, "grigio", t=1), bombetta(s, 0, -7.6, 0.64)
            s.l(-3, 3.6, 7.4, 2.4, 3.6, "grigio", t=-1), s.e(9, 2, 2.2, mat="pelle", b=1.4), s.e(5.6, 2.4, 2.4, mat="oro", b=1), s.e(5.6, 2.4, 1.2, mat=BIANCO, s=0)
        with ic.cosa(ombra=False) as s:
            for a in (-60, -30, 0):
                s.l(*giro(8, 0, 5, a), *giro(8, 0, 8, a), 1.4, "giallo")
    elif g == 1:
        for v, q in ((1, 0), (0, 1)):         # le ali
            with ic.cosa(-4 - v * 5, -4 - v) as s:
                s.piena([(3, 4), (0, -3), (-6, -9), (-12, -11), (-10, -7), (-13, -6), (-10, -3), (-11, 0), (-6, 2)], "bianco", b=2.4, t=0.6 if q else -0.4), s.curva([(1, 1), (-4, -4), (-9, -8)], 1, MAT["bianco"][1], s=0)
        with ic.cosa(3, 2, rot=-12) as s:     # la valigetta
            s.a(0, -8, 4, 180, 360, 2, "mogano", t=1), s.r(-13, -8, 26, 18, "cuoio", b=2.4, rad=1.6), s.r(-13, -1, 26, 1, MAT["cuoio"][0], s=0), s.r(-9, -3, 4, 4.4, "oro", b=1), s.r(5, -3, 4, 4.4, "oro", b=1), s.r(-13, -8, 3.4, 18, "mogano", b=1, s=0, t=0.8), s.r(9.6, -8, 3.4, 18, "mogano", b=1, s=0, t=0.8)
        for x, y, r_ in ((-14, 9, 20), (-10, 15, -14)):         # i fogli rimasti indietro
            with ic.cosa(x, y, rot=r_) as s:
                s.r(-3.4, -2.6, 7, 5.4, "carta", b=1, t=0.8), s.r(-2, -1, 4, 1, c(ASFALTO, 9), s=0)
        scia(ic, ((-19, 4, 6), (12, 15, 6), (4, 16, 5)))
    elif g == 2:
        with ic.cosa(0, 2) as s:              # l'orologio grande della stazione
            s.e(0, 0, 18.4, 15.6, "carta", b=1, t=0.4)
            for i in range(12):
                x, y = 15 * cos(radians(i * 30)), 12.6 * sin(radians(i * 30))
                s.d(x - 1, y - 1, NERO, 2, 2)
            s.p([(-1.4, 1), (-9, -8), (-6.6, -9), (1.4, -1)], "nero", b=1, t=1), s.p([(0, -1.6), (17, -1), (17, 1), (0, 1.6)], "rosso", b=1, t=0.4), s.e(0, 0, 2.6, mat="oro", b=1.6)
        with ic.cosa(3, 0.6, 0.72) as s:      # l'auto corre sulla lancetta
            continental(s, "blu", "argento")
        scia(ic, ((-18, -4, 5), (-19, -8, 5)))
        with ic.cosa(ombra=False) as s:
            s.p([(-13, 5), (-9.6, 5), (-10.4, 11), (-12.2, 11)], "rosso", b=1, t=0.6), s.e(-11.4, 13.4, 1.5, mat="rosso", b=1, t=0.6)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 37, "granata", b=0, t=-1), [s.r(x, -24, 1.4, 37, MAT["oro"][0], s=0) for x in (-16, -8, 0, 8, 16)], s.r(-24, 12, 48, 14, "legno", b=0, t=1), s.r(-24, 11, 48, 1.6, "mogano", b=1, t=1.4)
        with ic.cosa(-5, 1) as s:             # l'attaccapanni
            s.l(0, 13, -6, 16, 2, "legno", t=1.4), s.l(0, 13, 6, 16, 2, "legno", t=1.4), s.r(-1.2, -12, 2.6, 26, "legno", b=1.2, t=1.6)
            s.piena([(-1, -7), (4, -7), (7, -3), (7, 9), (0, 10), (-1, 4)], "grigio", b=2.4, t=-1), s.l(3, -6, 2, 9, 1, MAT["grigio"][0], s=0), s.p([(0, -7), (5, -7), (4, -2), (1, -1)], "bianco", b=1, t=0.4), s.curva([(-1, -6), (-6, -5), (-8, -9)], 1.8, "legno", t=1.6)
            s.l(-7, -7, -7, 5, 2.2, "nero", t=1), s.a(-8.4, -7, 1.6, 180, 360, 1.4, "oro"), s.l(-7, 5, -7, 8, 1, "argento")
            bombetta(s, 0.4, -9.4, 0.84)
        with ic.cosa(10, 8) as s:             # il caffè, ancora caldo
            s.r(-7, 1.4, 14, 1.6, "bianco", b=1, t=0.4), s.piena([(-4.6, -5), (4.6, -5), (3.6, 0), (2, 1.6), (-2, 1.6), (-3.6, 0)], "bianco", b=2, t=0.6), s.a(5, -2.4, 2, -90, 90, 1.4, "bianco"), s.e(0, -5, 4.4, 1.2, "mogano", b=1), s.r(-8, 3, 16, 2, "legno", b=1, t=2), s.r(-1, 5, 2, 6, "legno", b=1, t=1)
        with ic.cosa(ombra=False) as s:
            s.curva([(8.6, 0), (10, -3), (8.6, -6)], 1.4, "bianco", t=1), s.curva([(12, 0), (13.4, -3), (12, -6)], 1.4, "bianco", t=1)


def continental_banco(ic):
    """Il V8 sotto la campana di vetro, come un orologio da camino."""
    with ic.cosa(0, 5, 0.76) as s:
        v8(s, "rosso", "argento"), s.r(-5, -11, 10, 7, "acciaio", b=1.4, t=1), s.e(0, -12, 8.4, 3.2, "ottone", b=1.6, t=0.6)
    with ic.cosa(0, 14) as s:
        s.r(-16, 0, 32, 4.4, "mogano", b=1.6, t=1.4), s.r(-14, -2, 28, 2.4, "oro", b=1), s.r(-5, 1, 10, 2.4, "ottone", b=1)
    with ic.cosa(ombra=False, filo=False) as s:                # la campana: solo il bordo e i riflessi
        s.via(morbida([(-13.4, 11), (-13.6, -3), (-10, -12), (0, -16), (10, -12), (13.6, -3), (13.4, 11)]), 1.6, c(MARE, 13), s=0)
        s.via(morbida([(-10.6, 4), (-10.6, -3), (-7, -10)]), 1.4, BIANCO, s=0), s.l(10.6, 0, 10.6, 6, 1, c(MARE, 12), s=0)
    with ic.cosa(0, -17) as s:
        s.e(0, 0, 2.4, mat="oro", b=1.6)


def continental_guida(ic):
    """Il berretto con la visiera lucida, e i guanti piegati sul volante."""
    with ic.cosa(0, 5) as s:                  # il volante
        s.a(0, 0, 14.4, 0, 360, 3.4, "carta", t=0.2), s.r(-13, -1.6, 26, 3.4, "argento", b=1.4), s.e(0, 0, 4.6, mat="argento", b=2), s.e(0, 0, 2.4, mat="blu", b=1.4)
    for v in (-1, 1):                         # i guanti, uno per parte
        with ic.cosa(v * 13, 5, flip=v < 0) as s:
            s.p([(-3, 4), (4, 3), (5, 10), (-2, 11)], "bianco", b=1.4, t=-0.4), s.piena([(-5, -4), (1, -7), (5, -4), (5, 4), (-1, 6), (-5, 2)], "bianco", b=2.6, t=0.2)
            for i in range(3):
                s.l(-5, -2.6 + i * 2.4, 0, -2.4 + i * 2.4, 1, MAT["bianco"][1], s=0)
            s.d(1, 7, MAT["argento"][2], 2, 1)
    with ic.cosa(0, -10) as s:                # il berretto
        s.piena([(-14, -2), (-11, -8), (0, -10), (11, -8), (14, -2), (9, 1), (-9, 1)], "grigio", b=3, t=-0.6), s.r(-9.4, 0, 18.8, 4, "grigio", b=1.4, t=-1.6), s.piena([(-10, 3), (0, 3.4), (10, 3), (7, 7.4), (0, 9), (-7, 7.4)], "nero", b=2, t=1.2), s.curva([(-5, 5), (0, 6), (4, 5)], 1, c(MARE, 12), s=0), s.e(0, -2.6, 2, mat="argento", b=1.4)


def continental_affare(ic):
    """Le due porte spalancate come ante, il compratore già seduto, il cartellino."""
    with ic.cosa(0, 1) as s:                  # il tetto, il vano, la soglia
        s.p([(-14, -14), (14, -14), (17, -8), (-17, -8)], "blu", b=1.6, t=1), s.r(-11, -11, 22, 23, MAT["mogano"][0], s=1), s.r(-19, 11, 38, 3.4, "blu", b=1.4), s.r(-19, 11, 38, 1, "argento", s=0, t=1)
        s.r(-10, 5, 20, 6, "carta", b=1.6, t=0.2), s.r(-10, -4, 20, 9, "carta", b=1.6, t=-0.4), [s.r(x, -3, 1, 8, MAT["carta"][1], s=0) for x in (-5, 0, 5)]
    with ic.cosa(0, 1) as s:                  # lui
        s.piena([(-5, 11), (-5.4, 3), (-3, 1), (3, 1), (5.4, 3), (5, 11)], "verde", b=2), s.p([(-2, 1), (2, 1), (0, 6)], "bianco", b=1), s.l(0, 2, 0, 5, 1, ROSSO, s=0), s.piena([(-3.6, -7), (3.6, -7), (3.4, -1), (0, 1.4), (-3.4, -1)], "pelle", b=2.4, t=0.6), s.d(-2, -4, NERO, 1, 2), s.d(1.4, -4, NERO, 1, 2), s.via([(-1.6, -1), (0, -0.4), (1.6, -1)], 1, c(LUCI, 1), s=0)
        s.r(-7, -7.6, 14, 1.8, "cuoio", b=1, t=0.6), s.r(-3.6, -11.6, 7.4, 4, "cuoio", b=1.4, t=0.6), s.r(-3.6, -8.8, 7.4, 1.2, NERO, s=0)
    for v in (-1, 1):                         # le ante
        with ic.cosa(v * 15, 0, flip=v > 0) as s:
            s.p([(-6, -10), (3.4, -12), (3.4, 12), (-6, 16)], "blu", b=1.6, t=0.8 if v < 0 else 0), s.p([(-4.4, -8.4), (2, -9.8), (2, -2), (-4.4, -1)], "vetro", b=1), s.r(-6, 1, 9.4, 1, "argento", s=0, t=1), s.r(-0.6, 3, 3, 1.4, "argento", b=1, t=1)
    with ic.cosa(12, 14, rot=-16) as s:
        s.p([(-8, 0), (-4, -4), (8, -4), (8, 4), (-4, 4)], "giallo", b=1.4), s.e(-5, 0, 1, mat=NERO, s=0), s.t(2.6, 0.4, "$", NERO)


# ==================================================================================================== COBRA 427 1966

def cobra427_quarto(ic, g):
    """La bocca spalancata, la fiala verde, la scatola del pronto soccorso vuota, la sbarra della dogana che non ha fatto in tempo ad alzarsi."""
    if g == 0:
        with ic.cosa(0, 0) as s:              # una bocca che si chiude sull'asfalto
            s.piena([(-15, -2), (-16, -10), (-9, -16), (0, -17), (9, -16), (16, -10), (15, -2), (10, 1), (-10, 1)], "verde", b=4), s.piena([(-14, 4), (-10, 13), (0, 17), (10, 13), (14, 4), (9, 2), (-9, 2)], "verde", b=4, t=-0.4)
            s.piena([(-12, 0), (-11, -7), (0, -10), (11, -7), (12, 0), (9, 8), (0, 12), (-9, 8)], "granata", b=3, t=0.4), s.piena([(-4, 9), (-3, 3), (0, 1), (3, 3), (4, 9), (0, 11)], "rosa", b=2, t=0.4)
            for v in (-1, 1):
                s.p([(v * 4.6, -8.4), (v * 9.6, -7), (v * 7, 5)], "osso", b=1.6, t=0.6), s.p([(v * 5.6, 9.4), (v * 9, 7), (v * 7.6, 2)], "osso", b=1.2)
                s.e(v * 9, -12, 2.8, mat="giallo", b=1.6), s.r(v * 9 - 0.5, -14, 1.2, 4, NERO, s=0), s.d(v * 2.4, -14.6, MAT["verde"][0], 1, 2)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                goccia(s, v * 7, 7.4, 1.4, "giallo")
    elif g == 1:
        with ic.cosa(-3, 1, rot=10) as s:     # la fiala
            s.r(-3.4, -15, 7, 5, "cuoio", b=1.6), s.r(-4.4, -11, 9, 2.6, "vetro", b=1, t=2), s.piena([(-3.4, -9), (3.4, -9), (4, -4), (10, 2), (11, 9), (7, 14), (-7, 14), (-11, 9), (-10, 2), (-4, -4)], "vetro", b=2.4, t=1.4)
            s.piena([(-9, 3), (-3, 1.6), (3, 4), (9, 2.6), (9.6, 9), (6, 12.6), (-6, 12.6), (-9.6, 9)], "verde", b=3, t=1.4), s.e(-4, 8, 1.4, mat=c(VERDE, 13), s=0), s.e(3, 7, 1, mat=c(VERDE, 13), s=0), s.e(0, 10, 1, mat=c(VERDE, 13), s=0), s.l(-7, 2, -3, -5, 1, BIANCO, s=0)
        with ic.cosa(ombra=False) as s:       # la goccia che buca il pavimento
            s.curva([(6, -9), (11, -10), (14, -5)], 1.8, "verde", t=1.4), goccia(s, 14, 2, 2.6, "verde"), s.e(14, 12, 4.6, 1.8, "verde", b=1.4, t=1)
        with ic.cosa(ombra=False) as s:
            for x, y, q in ((11, 7, 1.4), (16, 6, 1.2), (18, 9, 1.4)):
                s.e(x, y, q, mat="nuvola", b=1, t=0.6)
    elif g == 2:
        with ic.cosa(-2, 2) as s:             # la cassetta, aperta
            s.p([(-15, -4), (-12, -15), (12, -15), (15, -4)], "bianco", b=1.4, t=0.2), s.r(-2, -13.4, 4, 8, "verde", b=1, t=0.4), s.r(-5, -11.4, 10, 3.6, "verde", b=1, t=0.4, s=0), s.r(-15, -4, 30, 14, "bianco", b=1.6, t=-0.4), s.r(-13, -2.6, 26, 11, MAT["acciaio"][0], s=0)
            for i in range(4):                # quattro posti per quattro fiale: niente
                s.r(-11.4 + i * 6, -1, 4.4, 8, "ferro", b=1, t=0.4), s.r(-10.4 + i * 6, 0.6, 2.4, 5.4, NERO, s=0)
            s.via([(-13, 8), (-9, 4), (-13, 1)], 1, c(NEUTRO, 9), s=0), s.via([(-13, 5), (-10.4, 8)], 1, c(NEUTRO, 9), s=0)
        with ic.cosa(10, 11, rot=62) as s:    # la siringa, tirata fino in fondo
            s.r(-2.4, -6, 5, 12, "vetro", b=1.2, t=2), [s.r(-2.4, y, 2.4, 1, NERO, s=0) for y in (-3, 0, 3)], s.r(-3.6, 6, 7.4, 1.8, "argento", b=1), s.r(-0.8, 7, 1.8, 3, "argento", b=1), s.r(-3, 9.6, 6.2, 1.8, "argento", b=1), s.r(-1, -8, 2.2, 2, "argento", b=1), s.l(0, -8, 0, -14, 1, "argento", t=1)
        with ic.cosa(-14, 13, rot=70) as s:   # l'ultima fiala
            s.r(-2, -3, 4.4, 7, "vetro", b=1.2, t=2), s.r(-1.2, -5, 2.8, 2, "vetro", b=1, t=1)
    else:
        terra(ic, 12)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la garitta
            s.r(9, -8, 11, 20, "bianco", b=1.4), s.r(7.4, -10.4, 14, 3, "rosso", b=1), s.r(11, -4.4, 7, 6, "vetro", b=1), s.r(9, 4, 11, 2, ROSSO, s=0)
        for x, y, r_, w in ((-10, -10, -34, 15), (4, -12, 28, 12)):       # la sbarra, in due
            with ic.cosa(x, y, rot=r_) as s:
                s.r(-w / 2, -1.6, w, 3.6, "bianco", b=1.2, t=0.4)
                for i in range(int(w // 5) + 1):
                    s.metti(s.M_p([(-w / 2 + i * 5, 2), (-w / 2 + i * 5 + 2, -2), (-w / 2 + i * 5 + 4.4, -2), (-w / 2 + i * 5 + 2.4, 2)]), "rosso", 1.2, s=0, su=True)
        with ic.cosa(ombra=False) as s:
            for x, y, a in ((-2, -13, 20), (0, -8, 80), (-4, -7, 130)):
                s.l(*giro(x, y, 1.4, a), *giro(x, y, 1.4, a + 180), 1.4, "legno", t=2)
        with ic.cosa(-1, 15, 0.98) as s:
            cobra(s, pilota=True)
        scia(ic, ((-19, 0, 5), (-19, 4, 4)))


def occhialini(s, k=1.0):
    """Gli occhiali da sole, di fronte."""
    for v in (-1, 1):
        s.piena([(v * 1.6 * k, -3 * k), (v * 10 * k, -4 * k), (v * 11 * k, 0), (v * 8 * k, 4.6 * k), (v * 4 * k, 4.4 * k), (v * 1.6 * k, 1 * k)], "nero", b=1.6, t=1.6), s.piena([(v * 3 * k, -1.8 * k), (v * 9 * k, -2.6 * k), (v * 9.4 * k, 0), (v * 7.4 * k, 3 * k), (v * 4.6 * k, 3 * k)], "turchese", b=1.4, s=0, t=-0.6), s.l(v * 6 * k - 1.6, 1.4 * k, v * 6 * k + 0.6, -1.4 * k, 1, BIANCO, s=0)
    s.r(-2 * k, -3 * k, 4 * k, 1.8 * k, "nero", b=1, t=1.6)


def cobra427_velocita(ic, g):
    """Prima il cappello, poi gli occhiali, poi il cervello con la valigia; alla fine due mani e un volante."""
    if g == 0:
        terra(ic, 12)
        with ic.cosa(2, 15, 0.96) as s:
            cobra(s, pilota=True)
        with ic.cosa(-10, -9, rot=-24) as s:  # il cappello, che ha preso un'altra strada
            s.piena([(-4.6, 1), (-4.8, -6), (-2, -7.4), (0, -6), (2, -7.4), (4.8, -6), (4.6, 1)], "bianco", b=2.4, t=0.4), s.r(-5, -2.4, 10, 2.6, NERO, s=0), s.piena([(-12, -1), (-6, 1), (0, 1.4), (6, 1), (12, -1), (8, 3), (0, 3.6), (-8, 3)], "bianco", b=1.4, t=0.6)
        with ic.cosa(ombra=False) as s:
            s.curva([(0, -4), (4, -8), (2, -11), (-1, -9)], 1.2, "bianco", t=1)
        scia(ic, ((-19, 3, 7), (-19, 7, 5), (8, -9, 9), (11, -5, 6)))
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:     # la strada, che scappa
            s.r(-24, 5, 48, 20, c(PAGLIA, 7), s=0), s.p([(-1, 5), (1, 5), (17, 24), (-17, 24)], c(ASFALTO, 6), s=0), [s.r(-0.6, y, 1.4, 1 + i, AMBRA, s=0) for i, y in enumerate((7, 10, 14))]
        with ic.cosa(-1, -3, 1.42, rot=-16) as s:
            occhialini(s)
        with ic.cosa(-1, -3, 1.42, rot=-16) as s:
            for v in (-1, 1):                 # le stanghette
                s.l(v * 10.6, -2.6, v * 12.4, -8, 1.4, "nero", t=1.8)
        scia(ic, ((-19, 9, 6), (12, -12, 7), (13, 5, 6), (-19, 13, 5)))
    elif g == 2:
        for v in (-1, 1):                     # le ali
            with ic.cosa(v * 9, -5, flip=v > 0) as s:
                s.piena([(3, 5), (0, -1), (-4, -7), (-9, -9), (-8, -5), (-11, -4), (-8, -1), (-9, 2), (-4, 4)], "bianco", b=2.4, t=0.6), s.curva([(1, 2), (-3, -3), (-7, -6)], 1, MAT["bianco"][1], s=0)
        with ic.cosa(0, -2) as s:             # il cervello
            s.nuvola([(-5, -4, 5), (0, -6, 5), (5, -4, 5), (-7, 1, 4.4), (7, 1, 4.4), (-3, 2, 5), (3, 2, 5)], "rosata", b=5, t=0.2), s.l(0, -11, 0, 6, 1, MAT["rosata"][0], s=0)
            for v in (-1, 1):
                s.curva([(v * 3, -9), (v * 6, -7), (v * 3, -4.6), (v * 6, -2)], 1, MAT["rosata"][0], s=0), s.curva([(v * 9, -3), (v * 7.4, 0), (v * 10, 2)], 1, MAT["rosata"][0], s=0), s.curva([(v * 2, 0), (v * 5, 1), (v * 3, 4)], 1, MAT["rosata"][0], s=0)
            s.l(3, 6, 6, 9, 1.6, "rosata")
        with ic.cosa(9, 11) as s:             # con la valigia pronta
            s.a(0, -4, 2.4, 180, 360, 1.4, "mogano", t=1), s.r(-6, -4, 12, 8.4, "cuoio", b=1.6, rad=1), s.r(-4, -4, 1.6, 8.4, "mogano", b=1, s=0), s.r(2.4, -4, 1.6, 8.4, "mogano", b=1, s=0), s.d(-1, -1, "oro", 2, 2)
        scia(ic, ((-17, 9, 8), (-13, 13, 9)))
    else:
        for x, y, w in ((-19, -11, 7), (12, -12, 7), (-19, -3, 4), (15, -4, 4), (-18, 13, 6), (13, 13, 6)):
            scia(ic, ((x, y, w),))
        with ic.cosa(0, -1) as s:             # il volante di legno, tre razze forate
            s.a(0, 0, 12.4, 0, 360, 3.4, "legno", t=1.8)
            for a in (90, 180, 0):
                s.l(*giro(0, 0, 3, a), *giro(0, 0, 11, a), 3, "argento", b=1), [s.d(*[v - 0.5 for v in giro(0, 0, q, a)], NERO) for q in (6, 9)]
            s.e(0, 0, 4.2, mat="argento", b=2), s.e(0, 0, 2.4, mat="nero", b=1.4, t=1)
        for v in (-1, 1):                     # le mani, ancora convinte
            with ic.cosa(v * 12.4, 1, flip=v > 0) as s:
                s.l(-3, 7, -5, 15, 5, "sabbia"), s.r(-5.6, 4.4, 5.4, 2.4, "sabbia", b=1, t=1), s.piena([(-4, -4), (1, -5), (3.4, -1), (3, 4), (-1, 6), (-5, 3)], "pelle", b=2.4, t=0.4), [s.l(0, y, 3.4, y + 0.4, 1, MAT["pelle"][1], s=0) for y in (-2, 0.4, 2.8)]
        with ic.cosa(ombra=False) as s:       # i bulloni che restano indietro
            for x, y in ((-4, 15), (4, 14)):
                s.p([giro(x, y, 2, i * 60) for i in range(6)], "ottone", b=1)


def cobra427_serie(ic):
    """Il pedale, e la scarpa che si alza."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.p([(-26, 26), (-26, 16), (10, 15), (18, 2), (26, -8), (26, 26)], "ferro", b=2, t=-0.4)
    with ic.cosa(3, 9, rot=-24) as s:         # il pedale, con la cerniera in basso
        s.r(-14, -1, 4, 4, "ferro", b=1.4, t=1), s.r(-11, -2.6, 24, 6.4, "argento", b=1.6, rad=2), s.r(-9.4, -1.4, 20.8, 3.8, "nero", b=1, t=0.4), [s.r(-7.6 + i * 4, -1.4, 1.4, 3.8, "argento", b=1, s=0, t=-0.6) for i in range(5)]
    with ic.cosa(-5, -5, 0.9, rot=-24) as s:       # la scarpa, un po' più su
        s.p([(-13, -13), (-5, -14), (-5, -3), (-12, -3)], "jeans", b=2, t=0.6), s.piena([(-12, -4), (-5, -4), (0, 0), (8, 1), (12, 4), (11, 7), (-12, 7)], "mogano", b=3, t=1), s.r(-13, 6, 25, 2.2, "nero", b=1, t=1.4), s.via([(-4, -2), (-2, 1)], 1, CREMA, s=0), s.via([(-1.4, -0.4), (0, 2)], 1, CREMA, s=0)
    with ic.cosa(ombra=False) as s:
        freccia(s, [(12.6, -1), (13, -6), (12, -11)], 2.4, "turchese", 4)


def cobra427_fumo(ic):
    """La ruota di dietro che gira ancora, il fumo, il cambio fermo sulla terza."""
    with ic.cosa(ombra=False) as s:
        s.nuvola([(-13, 9, 5.4), (-17, 2, 5), (-14, -6, 5), (-9, -12, 4.4), (-19, 9, 4), (-6, 13, 4.4), (-17, -11, 3)], "nuvola", b=5, t=0.4)
    with ic.cosa(4, 1) as s:                  # il parafango, lo scarico, la gomma
        s.piena([(-14, 1), (-12, -10), (-3, -15), (7, -14), (15, -7), (19, -5), (19, 7), (-12, 7)], "blu", b=4), s.r(8, 5, 12, 4.4, "argento", b=2), s.e(-1, 3, 13, mat=MAT["blu"][0], s=0, su=True), s.e(-1, 3, 11.6, mat="gomma", b=2.4), s.e(-1, 3, 7, mat="ottone", b=2)
        for i in range(6):
            s.e(*giro(-1, 3, 4.4, i * 60 + 12), 1.1, mat=NERO, s=0)
        s.e(-1, 3, 1.8, mat="argento", b=1.4)
        for a in (20, 110, 200, 290):
            s.a(-1, 3, 9.6, a, a + 34, 1, MAT["gomma"][6], s=0)
    with ic.cosa(12, -11) as s:               # la griglia del cambio, con la terza accesa
        s.r(-6, -6, 12.4, 12.4, "argento", b=1.4, rad=2), s.r(-4.4, -4.4, 9, 9, NERO, s=0)
        for x in (-3, 0, 3):
            s.r(x, -3, 1, 6, c(CROMO, 9), s=0)
        s.r(-3, 0, 7, 1, c(CROMO, 9), s=0), s.e(0.4, -3, 1.9, mat="rosso", b=1.4, t=0.8)
    with ic.cosa(-2, 15) as s:
        s.r(-14, 0, 28, 2, "gomma", b=1, t=0.4)


def cobra427_alto(ic):
    """Il ghiaccio, la luna, e lei di traverso con la sciarpa al collo."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 48, c(MARE, 2), s=0), s.e(10, -11, 5, mat=c(NEUTRO, 15), s=0), s.e(8.6, -12, 1.2, mat=c(NEUTRO, 12), s=0), s.e(11.4, -9.6, 1, mat=c(NEUTRO, 12), s=0)
        s.p([(-26, 8), (-16, -8), (-10, -2), (-4, -11), (6, 1), (12, -3), (26, 8)], c(MARE, 5), s=0), s.p([(-19.4, -2.6), (-16, -8), (-12.8, -4.8), (-15, -3), (-17, -4)], BIANCO, s=0), s.p([(-7, -6.4), (-4, -11), (0, -6.2), (-2, -5), (-4, -7)], BIANCO, s=0)
        s.r(-24, 6, 48, 24, c(MARE, 11), s=0), s.r(-24, 6, 48, 1, BIANCO, s=0)
        for q in ([(-14, 9), (-8, 13), (-10, 18)], [(4, 15), (10, 12), (15, 15)], [(-8, 13), (-1, 15)]):
            s.via(q, 1, c(MARE, 13), s=0)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:         # il riflesso nel ghiaccio
        s.e(0, 14.4, 15, 1.8, c(MARE, 7), s=0)
    with ic.cosa(0, 13, 0.92, rot=-7) as s:
        cobra(s, "argento", pilota=True, ruote="argento")
        s.curva([(-5, -13), (-10, -15), (-14, -13), (-18, -16)], 2, "rosso", t=0.6)
    for x, y in ((-12, -14), (0, -15), (4, -7), (-19, 1), (17, 0), (-2, -3), (14, -3)):
        ic.pixel(x, y, BIANCO)
    with ic.cosa(ombra=False) as s:           # le schegge
        for x, y, r_ in ((-17, 12, 0), (-20, 8, 1), (-15, 16, 0)):
            s.p([(x - 1.6, y + 1.4), (x, y - 2), (x + 1.8, y + 1)], "acqua", b=1, t=2)


# ==================================================================================================== PLYMOUTH ROAD RUNNER 1969

def biglietto(s, x=0, y=0, rot=0, t=0.4):
    """Una banconota di nessuna banca: il bordo, il tondo, il dollaro."""
    th = radians(rot)
    P = lambda u, v: (x + u * cos(th) - v * sin(th), y + v * cos(th) + u * sin(th))
    s.p([P(-5, -10), P(5, -10), P(5, 10), P(-5, 10)], "verde", b=1.2, t=t), s.via([P(-3.4, -8.4), P(3.4, -8.4), P(3.4, 8.4), P(-3.4, 8.4), P(-3.4, -8.4)], 1, MAT["verde"][6], s=0), s.e(*P(0, -2), 2.6, mat=MAT["verde"][6], s=0), s.e(*P(0, -2), 1.2, mat=MAT["verde"][2], s=0)


def roadrunner_quarto(ic, g):
    """La mano che conta tre biglietti, il sabato che vale due volte, l'abete con le monete al posto delle palle, l'elmetto rovesciato pieno d'oro."""
    if g == 0:
        with ic.cosa(1, -2) as s:
            for r_, x in ((-30, -8), (30, 8), (0, 0)):
                biglietto(s, x, -1 + abs(r_) * 0.06, r_, 0.2 if r_ else 0.8)
        with ic.cosa(0, 11) as s:             # la mano di chi salda, con il guanto
            s.r(-6, 3, 13, 9, "cuoio", b=2, t=-1), s.r(-7.4, 2, 15.6, 2.4, "cuoio", b=1, t=0.8), s.piena([(-8, -2), (-5, -5), (6, -5), (9, -2), (7, 4), (-6, 4)], "cuoio", b=2.4, t=0.4)
            for x in (-5.4, -1.8, 1.8, 5.4):
                s.l(x, -4, x, 0.4, 3.2, "cuoio", t=0.6)
            s.l(-8, 1, -9.4, -6, 3.2, "cuoio", t=0.8)
        with ic.cosa(-14, -9) as s:
            s.r(-4.4, -4.4, 9.4, 9, "bianco", b=1.2, t=0.6), s.r(-4.4, -4.4, 9.4, 2.6, ROSSO, s=0), s.t(0.5, 1.6, "V", NERO)
    elif g == 1:
        for x, y in ((6, 1), (-6, -1)):       # la stessa moneta, due volte
            with ic.cosa(x, y) as s:
                s.e(0, 0, 13, mat="oro", b=2.4), s.a(0, 0, 10.4, 0, 360, 1, MAT["oro"][1], s=0)
                for i in range(20):
                    u, v = giro(0, 0, 12.2, i * 18)
                    s.d(u - 0.5, v - 0.5, MAT["oro"][2])
        with ic.cosa(-6, -1) as s:
            s.t(0, 0, "$", c(TERRA, 3), 3)
        with ic.cosa(12, 9) as s:
            s.r(-7, -5, 15, 11, "rosso", b=1.4, rad=2), s.mappa(-5, -2, "#.#..##./#.#....#/.#....#./#.#..#../#.#..###", {"#": BIANCO})
        luccica(ic, -13, -9, 2)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 12, 48, 14, c(NEUTRO, 12), s=0), s.r(-24, 12, 48, 1, BIANCO, s=0)
        with ic.cosa(-2, 1) as s:             # l'abete
            s.r(-1.6, 9, 3.4, 5, "legno", b=1)
            for y, w in ((10, 13), (4, 10.4), (-2, 7.6), (-8, 4.6)):
                s.p([(-w, y), (0, y - 11), (w, y), (w * 0.5, y + 1.4), (0, y), (-w * 0.5, y + 1.4)], "bosco", b=2.4, t=1)
            for x, y in ((-7, 7), (0, 8), (7, 7), (-4, 1), (4, 2), (0, -4), (-2, -8)):
                s.e(x, y, 2, mat="oro", b=1.4, t=0.6)
            s.p(stellato(0, -16, 4, 1.8), "giallo", b=1.2, t=1.4)
        with ic.cosa(12, 11) as s:            # il pacco: tredici
            s.r(-6, -5, 12.6, 10, "rosso", b=1.6), s.r(-1, -5, 2.4, 10, "giallo", b=1, s=0), s.p([(0, -5), (-5, -9), (-5, -5)], "giallo", b=1), s.p([(0, -5), (5, -9), (5, -5)], "giallo", b=1)
        with ic.cosa(-14, 13, 0.4) as s:
            roadrunner(s)
        for x, y in ((-15, -10), (12, -9), (15, -1), (-17, 1), (-12, -3), (8, -13)):
            ic.pixel(x, y, BIANCO)
    else:
        with ic.cosa(ombra=False) as s:       # l'oro che esce
            for x, y in ((-8, -3), (0, -5), (8, -3), (-4, -6), (4, -7), (0, -9)):
                s.e(x, y, 3.8, 3, "oro", b=1.6, t=0.4), s.d(x - 0.5, y - 1.4, MAT["oro"][1], 1, 3)
        with ic.cosa(0, 1) as s:              # l'elmetto a testa in giù
            s.piena([(-12, 0), (-11, 7), (-5, 12), (5, 12), (11, 7), (12, 0)], "giallo", b=4), s.piena([(-2.4, 0), (-2.6, 10), (-1.6, 13.4), (1.6, 13.4), (2.6, 10), (2.4, 0)], "giallo", b=1.6, t=0.8), s.piena([(-15, -2), (0, -1), (15, -2), (14, 1.4), (0, 2.4), (-14, 1.4)], "giallo", b=1.4, t=0.6), s.r(-9, 4, 5, 4, "rosso", b=1, rad=1)
        with ic.cosa(ombra=False) as s:
            for x, y in ((-14, 14), (13, 14), (17, 11)):
                s.e(x, y, 3, 2, "oro", b=1.4)
        luccica(ic, -13, -8, 2), luccica(ic, 13, -9, 1)


def trombe(s, mat="oro"):
    """Le due trombe del clacson, una lunga e una corta, le bocche a destra."""
    for y, l in ((-5, 0), (6, 7)):
        s.l(-14 + l, y, 5, y, 3, mat), s.p([(1, y - 1.6), (7, y - 2.4), (13, y - 5.4), (13, y + 5.4), (7, y + 2.4), (1, y + 1.6)], mat, b=2.4, t=0.2), s.e(13, y, 2, 5.4, mat, b=1, t=1), s.e(13.2, y, 1, 3.6, NERO, s=0), s.r(-16 + l, y - 3.4, 5, 7, "nero", b=1.6, t=1.6)


def coda_rr(s, mat="giallo"):
    """La Road Runner da dietro: il lunotto, il baule piatto, due fanali quadrati. Base in y = 0, larga 32."""
    for v in (-1, 1):
        s.r(v * 11 - 3, -4, 6.4, 5, "gomma", b=1.4)
    s.p([(-11, -12), (-8, -19), (8, -19), (11, -12)], mat, b=1.8, t=0.4), s.p([(-9, -12.4), (-6.8, -17.4), (6.8, -17.4), (9, -12.4)], "vetro", b=1, t=-0.8), s.l(-4, -14, -1.4, -16.6, 1, MAT["vetro"][5], s=0)
    s.p([(-15.4, -11), (-13, -12.8), (13, -12.8), (15.4, -11), (15.6, -3), (-15.6, -3)], mat, b=2), s.r(-10, -8, 20, 3, giu(mat, 3), s=0)
    for v in (-1, 1):
        s.r(v * 12.6 - 2, -9, 4.4, 4.4, "argento", b=1), s.r(v * 12.6 - 1, -8, 2.4, 2.6, "rosso", b=1, s=0, t=0.8)
    s.r(-16.4, -4, 32.8, 2.4, "argento", b=1.2), s.r(-3, -3.8, 6.4, 2, "giallo", b=1, t=1), [s.e(v * 6, -0.8, 1.3, mat="acciaio", b=1) for v in (-1, 1)]


def gru(s, x, h=26, braccio=20, mat="arancio"):
    """La gru del cantiere: il piede in x, 0."""
    s.r(x - 1.4, -h, 3, h, mat, b=1, t=-0.2), [s.l(x - 1, -i * 4 - 1, x + 1.4, -i * 4 - 4, 1, MAT[mat][1], s=0) for i in range(h // 4)]
    s.r(x - 7, -h - 1, braccio + 7, 2.6, mat, b=1, t=0.4), s.r(x - 8, -h + 0.6, 5, 4, "acciaio", b=1), s.r(x - 2.4, -h - 4, 5, 4, mat, b=1, t=0.6), s.l(x + braccio - 2, -h + 1, x + braccio - 2, -h + 8, 1, "argento"), s.a(x + braccio - 2, -h + 9.4, 1.6, -60, 180, 1.2, "argento")


def roadrunner_fumo(ic, g):
    """Le due trombe e le loro due note, il cantiere che accende le luci, la gomma a spicchi con la moneta, le due nuvole uguali."""
    if g == 0:
        with ic.cosa(-5, 1, 0.92, rot=-5) as s:
            trombe(s)
        nota_(ic, 13.6, -8, "giallo"), nota_(ic, 14, 7, "rosso")
        with ic.cosa(ombra=False) as s:
            s.l(8, -13, 10, -16, 1.4, "bianco", t=1), s.l(9, 12, 11, 15, 1.4, "bianco", t=1)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # il capannone: a una a una le finestre
            s.r(-24, -5, 26, 18, "ferro", b=1, t=-0.4), s.p([(-24, -5), (-18, -11), (-18, -5)], "ferro", b=1), s.p([(-16, -5), (-10, -11), (-10, -5)], "ferro", b=1), s.p([(-8, -5), (-2, -11), (-2, -5)], "ferro", b=1)
            for i, x in enumerate((-17, -11, -5)):
                s.r(x, -2, 4, 4, c(PAGLIA, 13) if i != 1 else c(PAGLIA, 15), s=1)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.V = s.V - 12
            gru(s, 8, 25, 12)
        terra(ic, 12)
        with ic.cosa(3, 15, 0.86) as s:
            roadrunner(s)
        cuscinetti(ic, ((-13, 13, 3), (-17, 11, 3.4), (-18, 15, 3)), "nuvola", 2.4)
        nota_(ic, -11, -12, "giallo", True)
    elif g == 2:
        for a, d in ((45, 1.4), (135, 1.4), (225, 1.4), (315, 5.4)):         # quattro spicchi, e uno è già andato
            x, y = giro(-3, 1, d, a)
            with ic.cosa(x, y) as s:
                s.metti(s.M_a(0, 0, 9.6, a - 43, a + 43, 9.4), "gomma", 3, t=1), s.metti(s.M_a(0, 0, 8, a - 40, a + 40, 1.6), c(NEUTRO, 13), s=0)
                for i in range(-3, 4):
                    u, v = giro(0, 0, 13.4, a + i * 12)
                    s.d(u - 0.5, v - 0.5, MAT["gomma"][6])
        with ic.cosa(-3, 1) as s:
            moneta(s, 0, 0, 4.4)
        with ic.cosa(12, 11, rot=-10) as s:
            s.r(-7, -4.6, 14, 9.4, "carta", b=1.2, t=0.6), s.t(0.4, 0.4, "1-4", c(LUCI, 2))
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 20, c(ASFALTO, 5), s=0), s.r(-24, 9, 48, 1, c(ASFALTO, 10), s=0)
        for v in (-1, 1):                     # allo specchio
            with ic.cosa(0, 0, flip=v > 0) as s:
                s.nuvola([(-13, 9, 5), (-17, 4, 5), (-12, -1, 5.4), (-17, -6, 4.6), (-11, -9, 4.6), (-7, -5, 3.4), (-18, 11, 4)], "bianco", b=4.6, t=0.4 if v < 0 else 0)
                s.a(-12, -1, 3, 40, 200, 1, MAT["bianco"][1], s=0), s.a(-14, 8, 2.6, 40, 200, 1, MAT["bianco"][1], s=0)
        with ic.cosa(0, 13, 0.84) as s:
            coda_rr(s)


def roadrunner_banco(ic):
    """Il motore e nient'altro: il tappetino arrotolato resta in un angolo, con il suo cartellino."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:         # la lamiera nuda
        s.r(-26, 10, 52, 20, "ferro", b=1, t=0.4), [s.d(x, 13, c(CROMO, 9), 1, 1) for x in range(-16, 18, 5)]
    with ic.cosa(-2, 1, 0.94) as s:
        v8(s, "arancio", "nero"), s.r(-5, -12, 10, 8, "acciaio", b=1.4, t=0.6), s.e(0, -13, 10, 3.6, "arancio", b=1.6, t=0.4), s.e(0, -14.4, 2, 1, "argento", b=1)
        for v in (-1, 1):
            for i in range(3):
                s.l(v * (14 - i * 3), -2 + i * 2.6, v * (18 - i * 3), 4 + i * 3, 1.8, "argento", t=0.4)
    with ic.cosa(10, 14, rot=-8) as s:        # il tappetino
        s.r(-9, -4, 18, 8, "granata", b=3, t=0.8), s.e(9, 0, 2.4, 4, "granata", b=1.4, t=1.4), s.a(9, 0, 1.6, 0, 300, 1, MAT["granata"][0], s=0), s.r(-4, -4, 1.6, 8, "ottone", b=1, s=0), s.r(3, -4, 1.6, 8, "ottone", b=1, s=0)
    with ic.cosa(16, 5, rot=14) as s:
        s.p([(-5, -3), (3, -3), (5.4, 0), (3, 3), (-5, 3)], "giallo", b=1.2), s.t(-0.6, 0, "$", NERO)


def roadrunner_serie(ic):
    """La panca davanti, da sola, con le ruote e le fiamme."""
    with ic.cosa(ombra=False) as s:
        fiamma(s, -15, 14, 9, 17), fiamma(s, -20, 15, 6, 11)
    with ic.cosa(4, 0, 0.9) as s:
        s.r(-15, 6, 31, 3.4, "ferro", b=1.2, t=1)
        s.piena([(-15, 3), (-16, -10), (-13, -13), (13, -13), (16, -10), (15, 3)], "nero", b=3, t=1.6), [s.r(x, -11, 1, 13, MAT["nero"][1], s=0) for x in (-9, -3, 3, 9)], s.r(-15, -10.6, 30, 1, MAT["nero"][5], s=0)
        s.piena([(-17, 7), (-17, 1), (-13, -1), (13, -1), (17, 1), (17, 7)], "nero", b=2.6, t=2), [s.r(x, -0.4, 1, 6.4, MAT["nero"][2], s=0) for x in (-9, -3, 3, 9)], s.r(-16, 5, 32, 1.4, "giallo", b=1, s=0)
        s.l(6, 0, 9, 3.4, 2, "giallo", t=0.4), s.l(-6, 0, -9, 3.4, 2, "giallo", t=0.4), s.r(-2, 2.2, 4.4, 2.6, "argento", b=1)
    for x in (-6, 14):
        with ic.cosa(x, 12) as s:
            gomma(s, 0, 0, 4.6, "argento", "rossa")
    scia(ic, ((-20, -9, 5), (-21, -4, 6), (-20, 1, 4)))


def roadrunner_strada(ic):
    """Casa a sinistra, cantiere a destra, e in mezzo sempre la stessa strada."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 34, c(CIELO, 7), s=0), s.r(-24, -8, 48, 20, c(CIELO, 10), s=0), s.e(-1, -4, 5, mat=c(PAGLIA, 14), s=0), s.r(-24, 3, 48, 24, c(VERDE, 5), s=0)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.via([(-26, 13), (26, 13)], 9, c(ASFALTO, 6), s=0), s.r(-24, 8, 48, 1, c(ASFALTO, 10), s=0)
    with ic.cosa(-11, 7) as s:                # casa
        s.r(-6, -9, 12, 9, "carta", b=1.4), s.p([(-8, -8.4), (0, -16), (8, -8.4)], "rosso", b=1.6), s.r(3, -15, 2.4, 5, "granata", b=1), s.r(-4, -6, 3, 6, "mogano", b=1), s.r(1, -6, 3.4, 3.4, c(PAGLIA, 13), s=1)
    with ic.cosa(12, 7) as s:                 # cantiere
        gru(s, 3, 18, 6), s.r(-8, -7, 10, 7, "acciaio", b=1.4), s.p([(-8, -7), (-5, -10), (-5, -7)], "acciaio", b=1), s.p([(-4, -7), (-1, -10), (-1, -7)], "acciaio", b=1), s.r(-6, -4, 3, 4, NERO, s=0)
    with ic.cosa(0, 16, 0.66) as s:
        roadrunner(s)
    with ic.cosa(ombra=False) as s:           # andata e ritorno, tutti i giorni
        s.a(0, -7, 9, 215, 325, 2, "giallo", t=0.8), s.p([(9.4, -8.4), (10.6, -14.6), (4.6, -12.4)], "giallo", b=1, t=0.8), s.p([(-9.4, -8.4), (-10.6, -14.6), (-4.6, -12.4)], "giallo", b=1, t=0.8)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("boone", "rico", "pippa", "sterling", "tex", "earl",
           "hornet_passo", "hornet_quarto", "hornet_gradino", "hornet_doppio", "hornet_terra", "eight_stile", "eight_strada", "eight_vernice", "eight_litoranea", "eight_affare",
           "metropolitan_strada", "metropolitan_quarto", "metropolitan_passo", "metropolitan_cento", "metropolitan_cura", "continental_strada", "continental_velocita", "continental_banco",
           "continental_guida", "continental_affare", "cobra427_quarto", "cobra427_velocita", "cobra427_serie", "cobra427_fumo", "cobra427_alto", "roadrunner_quarto", "roadrunner_fumo",
           "roadrunner_banco", "roadrunner_serie", "roadrunner_strada")
