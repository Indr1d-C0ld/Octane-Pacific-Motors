#!/usr/bin/env python3
"""Le icone degli obiettivi della dodicesima ondata: sei rivali (Rusty, Preston, Deke, Nora, Tiny, Clay) e sei auto (Ford T-Bucket '23, Packard Four Hundred '55,
Chevrolet Bel Air '57, Austin-Healey 3000 '62, Dodge A100 '65, Pontiac GTO Judge '69).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
from math import cos, radians, sin

from traguardi import (AMBRA, ASFALTO, BIANCO, CIELO, CIPRESSO, CREMA, CROMO, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, TERRA, VERDE, c, corona, fiamma, giro, luccica, moneta, palma, scacchi,
                       sole, stellato, terra)
from traguardi_ondata2 import giu, gomma, scia, suolo
from traguardi_ondata6 import v8
from traguardi_ondata8 import finestre, scritta
from traguardi_ondata9 import nota_
from traguardi_ondata10 import cuscinetti, goccia

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"tbucket_quarto": ("marche", "mare", "salotto", "ovale"), "tbucket_vento": ("alba", "prato", "marche", "notte"), "packard_strada": ("prato", "alba", "marche", "notte"),
                              "packard_quarto": ("salotto", "marche", "prato", "ovale"), "belair57_quarto": ("marche", "salotto", "prato", "notte"), "belair57_costa": ("alba", "alba", "mare", "marche"),
                              "healey_quarto": ("marche", "prato", "alba", "salotto"), "healey_levetta": ("salotto", "marche", "mare", "notte"), "a100_quarto": ("marche", "alba", "prato", "ovale"),
                              "a100_strada": ("prato", "salotto", "marche", "alba"), "judge_quarto": ("marche", "mare", "notte", "salotto"), "judge_costa": ("alba", "notte", "salotto", "marche")}.items() for g, q in enumerate(v)}


# ==================================================================================================== LE SEI SAGOME: di profilo, muso a destra, ruote in y = 0

def tbucket(s, mat="giallo", pilota=False, capote=False, vapore=False):
    """La T-Bucket: una vasca in piedi dietro un motore nudo, il radiatore d'ottone, le ruote dietro il doppio di quelle davanti."""
    s.l(-15, -4.6, 18, -3.4, 2, "nero", t=1.6)
    if capote:
        s.piena([(-17, -20), (-10, -22.4), (0, -21.4), (1, -19.4), (-8, -18.6), (-16, -16)], "nero", b=1.6, t=1.6), s.l(-15, -17, -14, -10, 1, "ottone"), s.l(0, -20, -0.4, -12, 1, "ottone")
    s.l(0.4, -11, 1.4, -18.6, 1.6, "ottone", t=0.6), s.l(-0.4, -12, 0.4, -17.6, 1, c(MARE, 12), s=0)
    if pilota:
        s.e(-7, -18, 2.7, mat="pelle", b=2), s.metti(s.M_e(-7.4, -18.8, 2.8) & (s.V < -18), "mogano", 1, s=0), s.d(-5.6, -18.4, NERO, 2, 1), s.r(-9.4, -15.4, 5, 6, "verde", b=1.4), s.l(-5.4, -13.6, -2, -12.8, 1.6, "verde")
    s.p([(-15, -14), (-13.4, -15.4), (-10, -13), (-2, -12), (1.6, -12.4), (2, -5), (-13, -5), (-15.4, -9)], mat, b=2.4, t=0.4), s.l(-12, -13.2, -12, -6, 1, giu(mat), s=0), s.l(-1.4, -11.4, -1.4, -5.6, 1, giu(mat), s=0), s.curva([(-13, -7.4), (-6, -6.8), (1, -7.4)], 1, MAT[mat][6], s=0)
    s.p([(3, -5), (3.4, -9.6), (10.6, -9.6), (11, -5)], "rosso", b=1.4), s.r(3.8, -11.4, 6.6, 2.4, "argento", b=1), s.r(5.6, -14, 3, 3, "ottone", b=1), s.e(7.1, -15, 3.4, 1.6, "argento", b=1, t=0.4)
    for i in range(3):
        s.l(4.6 + i * 2.2, -7.6, 3 + i * 2.2, -3.8, 1.4, "argento", s=0, t=0.4)
    s.l(6, -3.4, -8, -2.4, 1.8, "argento", t=0.6)
    s.r(12.6, -14.6, 3.6, 10.6, "ottone", b=1.2, t=0.8), s.r(13.4, -12.6, 1.8, 7, MAT["nero"][2], s=0), s.e(14.4, -15.4, 1.2, mat="ottone", b=1, t=1), s.e(17, -9.6, 1.8, mat="ottone", b=1.2, t=0.8), s.d(17.4, -10.2, CREMA, 1, 2)
    gomma(s, -11.4, -5.6, 6, "argento", "bianca"), gomma(s, 17.4, -3.2, 3.4, "argento", "no")


def packard(s, mat="salvia", tetto="bianco", inclinata=0):
    """La Four Hundred: lunghissima, il fianco a due tinte con la fascia che arriva in fondo, il faro a occhio di cattedrale, la coda dritta."""
    s.piena([(-14, -10.4), (-10, -15.6), (-3, -17), (3.4, -16.6), (8.4, -10.8)], tetto, b=2.4)
    finestre(s, [(-9.6, -11.4), (-7, -14.6), (-3.4, -15.4), (-3.4, -11.4)], [(-2, -11.4), (-2, -15.4), (2.6, -15), (6, -11.4)])
    s.p([(-22.6, -11.6), (-21, -12.2), (-8, -11.4), (8, -11.4), (20, -10.8), (22, -9), (21.8, -3.4), (-22, -3), (-23, -6)], mat, b=2.4)
    s.p([(20.4, -7.2), (-9, -7.2), (-12, -9), (-22.4, -9), (-22.4, -5.8), (20.4, -5)], "bianco", b=1, s=0, t=0.4), s.via([(20.6, -7.2), (-9, -7.2), (-12, -9), (-22.2, -9)], 1, "argento", s=0, t=1), s.l(20.6, -4.8, -21.8, -5.4, 1, "argento", s=0)
    s.l(-2.8, -10.6, -3, -4, 1, giu(mat), s=0), s.l(8, -10.6, 7.6, -4, 1, giu(mat), s=0)
    s.p([(18.4, -11.6), (23, -11), (22, -7.6), (19, -7.6)], "argento", b=1), s.e(21, -9.4, 1.3, 1.6, CREMA, s=0), s.p([(-23.4, -12.4), (-20.8, -12.4), (-21.4, -7.6), (-23.4, -7.6)], "rosso", b=1), s.r(18.6, -4.6, 5.6, 2.2, "argento", b=1), s.r(-24, -4.8, 5, 2.2, "argento", b=1)
    s.p([(-16, -7.6), (-10, -7.6), (-9, -4), (-17, -4)], giu(mat, 3), s=0)
    gomma(s, -13, -3.4, 3.8), gomma(s, 13.4, -3.6, 4)


def belair57(s, mat="turchese", tetto="bianco", pinna="argento"):
    """La Bel Air del '57: la pinna che cresce dritta dietro il lunotto, il pannello d'alluminio a cuneo, le due ogive sul cofano."""
    s.piena([(-12.4, -10.8), (-8.6, -15.8), (-2, -17), (4, -16.4), (9, -10.8)], tetto, b=2.4)
    finestre(s, [(-9, -11.6), (-7, -14.6), (-2.8, -15.4), (-2.8, -11.6)], [(-1.4, -11.6), (-1.4, -15.4), (3.2, -15), (6.8, -11.6)])
    s.p([(-22.6, -14.4), (-20.4, -14), (-9, -11.4), (8, -11.4), (19.4, -10.4), (21, -8.4), (20.6, -3.4), (-20.8, -3), (-21.4, -7)], mat, b=2.2)
    s.p([(-22, -11.8), (-21, -5), (2, -7.4), (-6, -8.6)], pinna, b=1.2, s=0, t=0.8), s.via([(-21.8, -12.4), (-6, -9), (17, -8)], 1, "argento", s=0, t=1.4), s.l(2, -7.4, -20.8, -4.8, 1, "argento", s=0, t=1)
    [s.l(-19.6, y, -7 - i * 3.4, y - 0.4 + i * 0.3, 1, MAT["argento"][1], s=0) for i, y in enumerate((-9.6, -7.6))]
    s.l(-2.2, -10.8, -2.4, -4, 1, giu(mat), s=0), s.l(8, -10.8, 7.6, -4, 1, giu(mat), s=0), s.p([(9.6, -11.4), (12, -13), (15.4, -11.8), (12, -11)], "argento", b=1)
    s.p([(-23, -15), (-21, -14.4), (-20.8, -9), (-22.4, -8.4)], "argento", b=1), s.r(-22.6, -9, 1.8, 2.8, "rosso", b=1), s.e(20, -8.6, 1.8, mat="argento", b=1), s.d(20.2, -9.2, CREMA, 1, 2), s.p([(17.4, -5), (23, -5.6), (23.4, -3.6), (18, -2.6)], "argento", b=1, t=0.6), s.r(-23, -4.6, 5, 2, "argento", b=1)
    gomma(s, -12.4, -3.6, 4), gomma(s, 12.8, -3.6, 4)


def healey(s, mat="acqua", sotto="bianco", pilota=False, levetta=False):
    """La Healey: bassa, il cofano lungo, la piega che scende dietro la porta e divide i due colori, le ruote a raggi."""
    s.r(-9, -12.8, 5, 3.4, "granata", b=1.4, rad=1.2), s.l(3.4, -10.8, 0.4, -16, 1.4, "argento", t=0.8), s.l(2.4, -11, 0, -15, 1, c(MARE, 12), s=0)
    if pilota:
        s.e(-4, -15.6, 2.5, mat="pelle", b=2), s.metti(s.M_e(-4.4, -16.2, 2.8) & (s.V < -15.4), "rosso", 1, s=0), s.d(-2.8, -16, NERO, 2, 1), s.r(-6.2, -13, 4.6, 4, "sabbia", b=1.4)
    s.piena([(-20.6, -6), (-18.6, -9.4), (-12, -11), (-7, -9.8), (-2, -9.6), (3, -10.4), (11, -11), (17.6, -9.6), (20.4, -6.4), (19, -3.6), (0, -2.6), (-18.6, -3.4)], mat, b=3)
    s.metti(s.M_p([(18.4, -6.6), (6, -7.8), (-3, -6.6), (-9, -4.4), (-13, -7), (-20, -5.6), (-20, 0), (20, 0)]) & s.m & (s.V > -8.4), sotto, 1.6, s=0, t=0.6)
    s.curva([(19, -6.8), (6, -8), (-3, -6.8), (-9, -4.6)], 1, "argento", s=0, t=0.6), s.curva([(-9, -6.2), (-13, -7.4), (-20, -6)], 1, "argento", s=0, t=0.6)
    s.l(3.4, -9.4, 3, -3.6, 1, giu(mat), s=0), s.l(-6, -9, -6.4, -5.4, 1, giu(mat), s=0), s.r(5, -7.4, 3.6, 1, NERO, s=0)
    s.e(18.4, -8.2, 1.6, mat="argento", b=1), s.d(18.6, -8.8, CREMA, 1, 2), s.d(-20, -7.6, ROSSO, 1, 2), s.r(17.6, -4.6, 4.4, 1.6, "argento", b=1), s.r(-22, -4.8, 4, 1.6, "argento", b=1)
    for v in (-12.4, 12.4):
        s.e(v, -3.8, 4.2, mat="gomma", b=1.6), s.e(v, -3.8, 2.6, mat="argento", b=1, s=0, t=0.6), [s.d(v - 0.5 + a, -4.3 + b, MAT["argento"][1]) for a, b in ((-1.6, 0), (1.6, 0), (0, -1.6), (0, 1.6))], s.d(v - 0.5, -4.3, NERO)


def a100(s, mat="giallo", carico=0, inchino=False):
    """La A100: il muso piatto con le ruote sotto i sedili, il cassone corto, il faro tondo come un occhio."""
    if carico:
        s.r(-17, -14.6, 7, 6, "legno", b=1.2, t=1), s.l(-13.6, -14.4, -13.6, -9, 1, MAT["sabbia"][5], s=0), s.r(-9.6, -12.8, 6, 4.6, "cuoio", b=1.2, t=0.6)
        if carico > 1:
            s.r(-15.6, -19.4, 6, 5, "cuoio", b=1.2, t=0.8), s.l(-5.4, -13, -5.4, -17, 1, "ottone"), s.p([(-7.4, -21), (-3.4, -21), (-1.8, -16.4), (-9, -16.4)], "sabbia", b=1.4, t=1)
    s.p([(-2.4, -9), (-2.4, -20), (-1, -21.6), (11, -21.6), (13.6, -20), (17, -10), (17.4, -3), (-2.4, -3)], mat, b=2.4, t=0.2)
    finestre(s, [(0, -12.6), (0, -19.4), (6.6, -19.4), (6.6, -12.6)], [(8, -12.6), (8, -19.4), (11.8, -19.2), (14.4, -12.6)])
    s.p([(-20.4, -10), (-2.4, -10), (-2.4, -3), (-20.4, -3)], mat, b=1.8, t=-0.2), s.r(-20.6, -10.6, 18.4, 1.4, "argento", b=1, t=-0.4), s.r(-20, -7, 37, 1.6, "bianco", b=1, s=0, t=0.4)
    s.l(7.4, -12, 7.4, -3.6, 1, giu(mat), s=0), s.l(-1, -19, -1, -4, 1, giu(mat), s=0), s.d(0.6, -9.6, "argento", 2, 1)
    s.e(15.6, -8.4, 1.9, mat="argento", b=1), s.d(15.6, -9, CREMA, 2, 2), s.r(14.4, -4.2, 5, 2, "argento", b=1), s.r(-21.4, -4.4, 4, 2, "argento", b=1), s.r(-20.6, -9, 1.4, 2.4, "rosso", b=1)
    gomma(s, -13, -3.4, 4), gomma(s, 6.6, -3.4, 4)


def judge(s, mat="arancio", ala=True, strisce=True):
    """La Judge: il muso di gomma senza cromo, i fianchi a bottiglia, l'ala sul baule, le tre strisce che partono dalla ruota davanti."""
    s.piena([(-16, -10.4), (-8, -16), (-1, -17), (4, -16), (9.4, -10.8)], mat, b=2.4)
    finestre(s, [(-8.6, -11.4), (-5.4, -14.6), (-2.8, -15.4), (-2.8, -11.4)], [(-1.4, -11.4), (-1.4, -15.6), (3.2, -14.8), (6.8, -11.4)])
    if ala:
        s.l(-18.4, -11, -18.8, -14, 1.4, mat, t=-0.6), s.p([(-23, -15.4), (-14.6, -14.6), (-14.6, -13.2), (-23, -13.6)], mat, b=1, t=0.8)
    s.piena([(-21.6, -8), (-20, -10.8), (-12, -12), (-4, -10.6), (6, -11.4), (17, -11), (22, -8.6), (22.4, -5.6), (20.4, -3), (0, -2.6), (-20.4, -3)], mat, b=2.8)
    if strisce:
        for i, m in enumerate((c(PAGLIA, 12), NERO, c(LUCI, 2))):
            s.curva([(17.6, -9.8 + i), (8, -9.8 + i), (0, -9.2 + i), (-8, -9.8 + i * 0.8), (-14, -10.4 + i * 0.7)], 1, m, s=0)
    s.p([(12, -11.4), (13.4, -13), (17, -11.6)], "nero", b=1, t=1), s.l(-2.4, -10, -2.8, -3.4, 1, giu(mat), s=0), s.l(8, -10.4, 7.4, -3.4, 1, giu(mat), s=0)
    s.p([(20, -8.6), (22.4, -7.8), (22.4, -5), (20.4, -5)], "nero", b=1, t=1.4), s.d(20.6, -7.8, CREMA, 1, 2), s.r(-22.4, -8, 1.8, 2.6, "rosso", b=1), s.r(-23, -5, 4, 1.8, "argento", b=1)
    gomma(s, -12.6, -3.8, 4.4, "argento", "no"), gomma(s, 13, -3.8, 4.2, "argento", "no")


SAGOME_PROVA = (("tbucket", {}), ("tbucket", dict(pilota=True)), ("packard", {}), ("belair57", {}), ("healey", {}), ("healey", dict(pilota=True)), ("a100", {}), ("a100", dict(carico=2)), ("judge", {}), ("judge", dict(mat="turchese")))


# ==================================================================================================== I RIVALI

def scuolabus(s, mat="giallo", rotto=False):
    """Il muso di uno scuolabus: la fronte alta con la scritta, le quattro lampade, il parabrezza diviso. Base in y = 0, largo 26."""
    for v in (-1, 1):
        s.r(v * 9 - 2.6, -4, 5.4, 5, "gomma", b=1.4)
    s.r(-13, -30, 26, 27, mat, b=2.4, rad=3), s.r(-10.4, -28.4, 20.8, 4, "nero", b=1, t=0.6)
    for x, m in ((-9, "rosso"), (-6, "arancio"), (5, "arancio"), (8, "rosso")):
        s.d(x, -27, m, 2, 2)
    s.r(-3, -27, 6, 1, c(PAGLIA, 12), s=0)
    for x in (-10.6, 0.8):
        s.r(x, -22.6, 9.8, 7.4, "vetro", b=1.2, t=-0.8), s.l(x + 2, -17, x + 6, -21.4, 1, MAT["vetro"][5], s=0)
    if rotto:
        s.via([(4, -22), (6, -19), (4.6, -17), (8, -15.6)], 1, BIANCO, s=0), s.via([(6, -19), (9.4, -20)], 1, BIANCO, s=0)
    s.r(-7, -13, 14, 7.4, "nero", b=1.2, t=1), [s.r(-6, y, 12, 1, MAT[mat][2], s=0) for y in (-11.6, -9.4, -7.2)]
    for v in (-1, 1):
        s.e(v * 10, -9.4, 2.3, mat="argento", b=1), s.d(v * 10 - 0.8, -10.2, CREMA, 2, 2)
    s.r(-14, -5, 28, 2.6, "nero", b=1, t=1.6)


def rusty(ic, g):
    """La portiera sulla bilancia, la palina della fermata cancellata, il cannello acceso con gli occhiali, gli autobus uno sull'altro con la coroncina."""
    if g == 0:
        with ic.cosa(0, 0) as s:              # la stadera: quadrante, gancio
            s.l(0, -19, 0, -15, 2, "acciaio"), s.e(0, -10, 6.6, mat="argento", b=2), s.e(0, -10, 4.8, mat="carta", b=1, s=0, t=0.6), s.l(0, -10, 3.4, -12.6, 1, ROSSO, s=0)
            [s.d(giro(0, -10, 4.2, a)[0] - 0.5, giro(0, -10, 4.2, a)[1] - 0.5, NERO) for a in (180, 225, 270, 315, 0)], s.a(0, -1.6, 2, -80, 200, 1.4, "acciaio")
        with ic.cosa(0, 7, rot=5) as s:       # la portiera di un autobus, a due vetri
            s.r(-9, -7, 18, 18, "giallo", b=1.8, rad=1.6), s.r(-7, -5, 6, 7, "vetro", b=1, t=-0.6), s.r(1, -5, 6, 7, "vetro", b=1, t=-0.6), s.l(-6, 0.6, -3, -4, 1, MAT["vetro"][5], s=0), s.l(0, -6, 0, 10, 1, giu("giallo"), s=0), s.r(-8, 5, 16, 1.6, NERO, s=0), s.r(3, 3, 3.4, 1.4, "argento", b=1)
        with ic.cosa(13, -13, rot=10) as s:
            s.r(-5, -4, 10, 8, "carta", b=1), s.t(0.4, 0.4, "28", NERO)
    elif g == 1:
        terra(ic, 13)
        with ic.cosa(1, 13) as s:             # la palina, col palo che ha preso una botta
            s.via([(0, -18), (0, -12), (-4, -7), (0, 0)], 2.8, "argento"), s.r(-10, -32.4, 20, 15.6, "giallo", b=1.8, rad=2), scritta(s, 0, -28.6, "BUS", NERO), scritta(s, 0, -20.4, "STOP", c(LUCI, 2))
        with ic.cosa(1, 13) as s:
            s.piena([(-8, 1), (-5, -2.6), (1, -3), (6, -1.6), (8, 1)], "ferro", b=1.6, t=1)
        with ic.cosa(ombra=False) as s:       # una riga sopra: soppressa
            s.l(-12, -10, 14, -13, 2.2, "rosso", t=0.8)
        with ic.cosa(-12, 10, rot=-60) as s:
            s.r(-4, -2.4, 8, 5, "carta", b=1), s.r(-3, -1, 6, 1, c(ASFALTO, 9), s=0)
    elif g == 2:
        ic.alone(9, 7, 11, 2)
        with ic.cosa(-2, 6) as s:             # la lamiera, tagliata a metà
            s.p([(-15, 3), (11, 0), (12, 5), (-14, 9)], "giallo", b=1.4), s.l(-13, 7, 11, 3.6, 1, NERO, s=0)
        with ic.cosa(ombra=False) as s:       # il fuoco, piccolo e cattivo
            s.p([(3, 1), (9.4, 3.4), (12, 9), (6, 6)], c(MARE, 12), s=0), s.p([(5, 2.6), (9, 4.6), (10.6, 7.4), (6.4, 5)], BIANCO, s=0)
            for x, y in ((14, 5), (16, 9), (13, 12), (8, 13), (17, 2), (10, 16)):
                s.d(x, y, AMBRA), s.d(x - 1, y + 1, c(TERRA, 9))
        with ic.cosa(-3, -2, rot=32) as s:    # il cannello: due tubi, due rubinetti
            s.r(-16, -2.4, 14, 5, "ottone", b=1.6), s.l(-2, -1.4, 7, -1.4, 1.6, "rame"), s.l(-2, 1.6, 7, 0, 1.6, "ottone"), s.r(6, -2.4, 4, 3.4, "rame", b=1), s.e(-10, -4, 2, 1.4, "rosso", b=1), s.e(-10, 4.4, 2, 1.4, "verde", b=1)
        with ic.cosa(5, -12, 0.9, rot=-8) as s:         # gli occhiali
            s.l(-13, 0, 13, 0, 2.4, "cuoio")
            for v in (-5, 5):
                s.e(v, 0, 4.8, mat="ottone", b=1.6), s.e(v, 0, 3.2, mat="bosco", b=1.4, s=0), s.l(v - 1.6, 1.4, v + 1.4, -1.6, 1, MAT["verde"][6], s=0)
    else:
        terra(ic, 14)
        with ic.cosa(-7, 15, 0.62) as s:
            scuolabus(s, "legno", True)
        with ic.cosa(9, 15, 0.62) as s:
            scuolabus(s, "ottone")
        with ic.cosa(1, -2, 0.62) as s:
            scuolabus(s)
        with ic.cosa(1, -19, 0.7) as s:
            corona(s, 0, 0, 16, 9)


def paletta_(s, testo):
    """La paletta del compratore, col manico in giù."""
    s.r(-1.6, 7, 3.2, 12, "legno", b=1.2, t=0.6), s.e(0, 0, 9, mat="carta", b=1.6, t=0.8), s.a(0, 0, 7.6, 0, 360, 1, c(VERDE, 6), s=0), s.t(0.5, 0.5, testo, c(VERDE, 4), 2)


def martelletto(s):
    """Il martelletto, il manico verso destra in basso."""
    s.l(0, 0, 16, 0, 2.8, "legno", t=1), s.e(16.4, 0, 2.2, mat="legno", b=1.4, t=1), s.r(-5, -8, 10, 16, "mogano", b=3, rad=1.6, t=0.8), s.r(-5.4, -5, 10.8, 2, "ottone", b=1, s=0, t=0.6), s.r(-5.4, 3.4, 10.8, 2, "ottone", b=1, s=0, t=0.6)


def preston(ic, g):
    """Il vaso col cartellino, la paletta alzata, il lampadario nella carta sopra le sedie vuote, il martelletto che cade."""
    if g == 0:
        with ic.cosa(0, 0) as s:
            s.r(-10, 13, 20, 5, "mogano", b=1.4, t=0.6), s.r(-8, 11, 16, 2.4, "mogano", b=1, t=1.2)
        with ic.cosa(-1, 0) as s:             # il vaso
            s.piena([(-3.4, -14), (3.4, -14), (3, -10), (8.4, -5), (8.6, 2), (4.4, 10), (-4.4, 10), (-8.6, 2), (-8.4, -5), (-3, -10)], "acqua", b=4, t=0.8), s.r(-4.6, -16, 9.2, 2.6, "bianco", b=1, t=0.4), s.e(0, -1, 4.4, mat=c(NEUTRO, 14), s=0)
            for a in range(0, 360, 60):
                s.d(giro(0, -1, 2.8, a)[0] - 0.5, giro(0, -1, 2.8, a)[1] - 0.5, c(MARE, 5), 1, 1)
            s.d(-0.8, -1.8, c(MARE, 8), 2, 2), s.r(-6.6, 6.4, 13.2, 1, c(MARE, 13), s=0)
        with ic.cosa(10, 5, rot=12) as s:
            s.l(-4, -9, 0, -4, 1, "carta"), s.p([(-5, -2), (0, -5), (5, -2), (5, 8), (-5, 8)], "carta", b=1.2, t=0.6), s.e(0, -2.4, 0.9, mat=NERO, s=0), s.t(0.4, 3.6, "1", c(LUCI, 2))
    elif g == 1:
        with ic.cosa(0, 4) as s:              # la manica, la mano
            s.p([(-7, 8), (6, 8), (10, 18), (-10, 18)], "bosco", b=2, t=0.4), s.r(-5.6, 5.4, 11, 3.4, "bianco", b=1.2)
        with ic.cosa(0, -7) as s:
            paletta_(s, "41")
        with ic.cosa(0, 5) as s:
            for i in range(4):
                s.l(-4.4, -3 + i * 2.6, 3.6, -3.6 + i * 2.6, 2.8, "pelle", t=0.2)
            s.l(-4, 3, -5, -3, 3, "pelle", t=0.8)
        scia(ic, ((-19, -9, 5), (-18, -4, 4), (14, -9, 5), (14, -4, 4)), c(PAGLIA, 12))
    elif g == 2:
        with ic.cosa(0, 0) as s:              # il lampadario, nella carta
            s.l(0, -20, 0, -15, 1.4, "ottone"), s.piena([(0, -16), (9, -9), (7, -1), (0, 3), (-7, -1), (-9, -9)], "carta", b=4, t=0.6)
            for p in ([(0, -15), (-4, -8), (-2, 1)], [(0, -15), (4, -7), (3, 1)], [(-8, -8), (0, -6), (8, -8)]):
                s.curva(p, 1, MAT["carta"][1], s=0)
            s.l(-8, -10, 8, -10, 1, "legno", s=0)
        with ic.cosa(ombra=False) as s:
            [s.d(x, y, c(NEUTRO, 14), 1, 2) for x, y in ((-3, 4), (2, 5), (5, 2))]
        for x, y, k in ((-12, 16, 0.8), (0, 17, 0.84), (12, 16, 0.8)):          # le sedie
            with ic.cosa(x, y, k) as s:
                s.r(-5, -11, 10, 9, "mogano", b=1.4, rad=2.4, t=1), s.r(-3.2, -9, 6.4, 5, "rosso", b=1.4, rad=1.6), s.r(-5.6, -2.6, 11.2, 3, "rosso", b=1.2, t=0.4), s.r(-5.4, 0, 1.8, 4, "mogano", b=1), s.r(3.8, 0, 1.8, 4, "mogano", b=1)
    else:
        with ic.cosa(ombra=False) as s:       # il colpo
            s.p(stellato(-5, 9, 14, 7, 11), "oro", b=2, t=0.6), s.p(stellato(-5, 9, 9, 5, 11), "giallo", b=1.4, t=1.4, s=0)
        with ic.cosa(-5, 14) as s:
            s.e(0, 2, 11, 3.6, "mogano", b=1.6), s.e(0, 0, 9, 2.8, "mogano", b=1.6, t=1.2)
        with ic.cosa(-3, 0, rot=-34) as s:
            martelletto(s)


def lavagna_(s, x, y, w, h):
    s.r(x - 1.6, y - 1.6, w + 3.2, h + 3.2, "legno", b=1.2, t=0.8), s.r(x, y, w, h, c(CIPRESSO, 3), s=1)


def deke(ic, g):
    """La formula alla lavagna, il tester coi puntali, l'onda pulita sullo schermo tondo, la mela sul registro."""
    if g == 0:
        with ic.cosa(0, -2) as s:
            lavagna_(s, -17, -13, 34, 24), scritta(s, -9, -6, "V", c(NEUTRO, 14)), s.r(-5, -8, 4, 1, c(NEUTRO, 14), s=0), s.r(-5, -5, 4, 1, c(NEUTRO, 14), s=0), scritta(s, 3, -6, "RI", c(PAGLIA, 12))
            s.via([(-14, 5), (-9, 5), (-8, 2), (-6, 8), (-4, 2), (-2, 8), (0, 2), (1, 5), (6, 5)], 1, c(NEUTRO, 13), s=0), s.l(8, 2, 8, 8, 1, c(NEUTRO, 13), s=0), s.l(10, 3.6, 10, 6.4, 1, c(NEUTRO, 13), s=0), s.l(10, 5, 14, 5, 1, c(NEUTRO, 13), s=0)
        with ic.cosa(0, 12) as s:             # la vaschetta, i gessi, il cancellino
            s.r(-18, 0, 36, 2.6, "legno", b=1, t=1), s.r(-13, -2, 7, 2.2, "bianco", b=1), s.r(-4, -2, 5, 2.2, "giallo", b=1), s.r(6, -4, 9, 4.2, "mogano", b=1), s.r(6, -1.4, 9, 1.6, "nuvola", b=1, s=0)
    elif g == 1:
        with ic.cosa(ombra=False) as s:       # i due fili
            s.curva([(-4, 14), (-14, 18), (-18, 6), (-12, -8)], 1.6, "rosso"), s.curva([(4, 14), (14, 18), (18, 6), (13, -8)], 1.6, "nero", t=1.6)
        with ic.cosa(0, 1) as s:
            s.r(-10, -15, 20, 31, "nero", b=2.4, rad=2, t=1.4), s.r(-8, -13, 16, 12, "carta", b=1, t=0.8), s.a(0, 1, 11, 230, 310, 1, NERO, s=0), s.a(0, 1, 9, 290, 312, 1.4, c(LUCI, 3), s=0), s.l(0, -2, 4, -10.6, 1, c(LUCI, 2), s=0), s.r(-1.4, -3, 3, 2, NERO, s=0)
            s.e(0, 6.4, 5, mat="acciaio", b=2), s.l(0, 6.4, 2.8, 3, 1.6, BIANCO, s=0), [s.d(giro(0, 6.4, 6.6, a)[0] - 0.5, giro(0, 6.4, 6.6, a)[1] - 0.5, AMBRA) for a in range(150, 400, 40)], s.e(-5.6, 13.6, 1.4, mat="rosso", b=1), s.e(5.6, 13.6, 1.4, mat="grigio", b=1)
        for v, m in ((-1, "rosso"), (1, "nero")):
            with ic.cosa(v * 13, -10, rot=v * 14) as s:
                s.l(0, -2, 0, -7, 1, "argento"), s.r(-1.6, -3, 3.2, 8, m, b=1.2, t=0.8)
    elif g == 2:
        with ic.cosa(0, 0) as s:              # l'oscilloscopio
            s.r(-17, -15, 34, 31, "petrolio", b=2, rad=2, t=0.8), s.e(-3, -1, 12.4, mat="argento", b=1.4), s.e(-3, -1, 10.8, mat=c(CIPRESSO, 2), s=0)
            m = s.M_e(-3, -1, 10.8)
            for i in range(-2, 3):
                s.metti(m & (abs(s.U + 3 - i * 4) < 0.5), c(CIPRESSO, 5), s=0), s.metti(m & (abs(s.V + 1 - i * 4) < 0.5), c(CIPRESSO, 5), s=0)
            q = [(-13.6 + i * 0.5, -1 - 5 * sin(i * 0.5 * 0.60)) for i in range(44)]
            s.via(q, 2, c(CIPRESSO, 10), s=0), s.via(q, 1, c(NEUTRO, 15), s=0)
            for i, y in enumerate((-10, -2, 6)):
                s.e(12.8, y, 2.6, mat="argento", b=1.4), s.l(12.8, y, *giro(12.8, y, 2, 220 + i * 60), 1, NERO, s=0)
            s.d(12, 12, VERDE_ACCESO, 2, 2)
    else:
        with ic.cosa(0, 11) as s:             # il registro
            s.p([(-16, -2), (15, -4), (17, 4), (-14, 7)], "blu", b=1.4), s.p([(-14, 5), (17, 2.4), (17, 5), (-14, 8)], "carta", b=1), s.l(-14, 6.4, 17, 3.8, 1, MAT["carta"][2], s=0), s.p([(-14, 7.4), (17, 4.6), (17, 6), (-14, 9)], "blu", b=1), s.r(-10, -0.6, 8, 3, "carta", b=1, t=0.4)
        with ic.cosa(1, -2) as s:             # la mela
            s.piena([(0, -8), (6, -10.4), (11, -6), (10.4, 3), (5, 9.4), (0, 8), (-5, 9.4), (-10.4, 3), (-11, -6), (-6, -10.4)], "rosso", b=6, t=0.8), s.curva([(0, -8), (0.6, -12), (3, -15)], 1.8, "mogano"), s.piena([(2, -12), (6, -16), (11, -15), (8, -11)], "verde", b=1.6, t=0.8), s.curva([(-7.4, -5), (-8, -1), (-6.6, 3)], 1.6, c(NEUTRO, 14), s=0), s.e(0, -8.4, 2.4, 1, MAT["granata"][1], s=0)
        luccica(ic, 13, -10, 2)


VERDE_ACCESO = c(VERDE, 10)


def orologio_(s, x, y, q, ora, minuti, cassa="argento", fondo="carta", segno=NERO):
    s.e(x, y, q, mat=cassa, b=1.6), s.e(x, y, q - 1.8, mat=fondo, b=1, s=0, t=0.6 if fondo == "carta" else 0)
    for i in range(12):
        if q > 7 or i % 3 == 0:
            u, v = giro(x, y, q - 3, i * 30)
            s.d(u - 0.5, v - 0.5, segno if i % 3 == 0 else c(ASFALTO, 9))
    s.l(x, y, *giro(x, y, (q - 2) * 0.55, ora * 30 - 90), 1.6, segno, s=0), s.l(x, y, *giro(x, y, (q - 2) * 0.85, minuti * 6 - 90), 1, segno, s=0), s.d(x - 0.5, y - 0.5, ROSSO)


def nora(ic, g):
    """La sveglia delle sei col sole che spunta, il polso con due orologi, la cartina girata, la tabella tutta a zero."""
    if g == 0:
        sole(ic, 0, 9, 13)
        with ic.cosa(0, 1) as s:
            for v in (-1, 1):
                s.l(v * 6, 9, v * 9.4, 15, 2.6, "ottone"), s.e(v * 7.6, -11, 4.6, mat="ottone", b=2, t=0.6)
            s.r(-1, -16, 2, 5, "acciaio", b=1), s.a(0, -13, 3.4, 180, 360, 1.4, "argento"), orologio_(s, 0, 0, 12, 6, 0, "rosso")
        suolo(ic, 16, c(VERDE, 4), c(VERDE, 8))
    elif g == 1:
        with ic.cosa(0, 2, rot=-28) as s:     # il braccio e i due orologi
            s.p([(-23, -6), (8, -5.4), (8, 6), (-23, 7)], "pelle2", b=4, t=0.4), s.p([(-25, -8), (-15, -8), (-15, 9), (-25, 9)], "sabbia", b=2.4, t=0.4)
            s.piena([(7, -5.6), (13, -8), (20, -5), (21, 1), (18, 6), (11, 8), (7, 6)], "pelle2", b=3, t=0.6), s.curva([(12, 5), (17, 4), (20, 1)], 1, MAT["pelle2"][2], s=0), s.curva([(12, 1), (17, 0), (20.4, -2)], 1, MAT["pelle2"][2], s=0), s.l(10, -6, 14, -11, 3.6, "pelle2", t=0.8)
            s.r(-9.4, -7, 6, 14.4, "cuoio", b=1, t=0.4), s.r(1, -7, 6, 14, "nero", b=1, t=1.4)
        with ic.cosa(0, 0) as s:
            orologio_(s, -5.6, 5.2, 6.6, 6, 0, "ottone"), orologio_(s, 5, -0.8, 6.2, 6, 1, "argento", c(ASFALTO, 2), BIANCO)
    elif g == 2:
        with ic.cosa(0, 0, rot=172) as s:     # sottosopra
            for i, x in enumerate((-17, -8.5, 0, 8.5)):
                s.p([(x, -13 + i % 2 * 2), (x + 8.5, -11 - i % 2 * 2), (x + 8.5, 11 - i % 2 * 2), (x, 9 + i % 2 * 2)], "carta", b=1, t=0.8 if i % 2 else 0, s=0 if i else 1)
            s.piena([(-14, -9), (-8, -9), (-6, -4), (-12, -2), (-15, -5)], c(VERDE, 9), s=0), s.piena([(6, 3), (13, 2), (14, 7), (8, 8)], c(MARE, 11), s=0)
            s.curva([(-14, 6), (-8, 3), (-3, 5), (2, -2), (8, -4), (13, -8)], 2.2, c(LUCI, 3), s=0), s.e(-13.6, 6, 2, mat=NERO, s=0), s.e(13, -8, 2, mat=NERO, s=0)
        with ic.cosa(0, 0) as s:              # la bussola, che ha ragione lei
            s.e(9, 9, 8, mat="ottone", b=2), s.e(9, 9, 6, mat="bianco", b=1, s=0), s.p([(9, 4), (11, 9), (7, 9)], "rosso", b=1, s=0), s.p([(9, 14), (11, 9), (7, 9)], "blu", b=1, s=0), s.d(8.5, 8.5, BIANCO)
        with ic.cosa(-10, -10) as s:
            s.a(0, 0, 5.4, 150, 400, 2.2, "giallo", t=0.8), s.p([(1.4, 5.4), (8.4, 5), (4.4, 0.6)], "giallo", b=1, t=0.8)
    else:
        with ic.cosa(-1, 0, rot=-4) as s:     # la tabella di marcia
            s.r(-13, -16, 26, 34, "cuoio", b=1.6, rad=1.4), s.r(-11, -13, 22, 29, "carta", b=1, t=0.8), s.r(-5, -18, 10, 5, "argento", b=1.4, rad=1.2)
            for i in range(4):
                s.r(-9, -9 + i * 6, 9, 1, c(ASFALTO, 9), s=0), s.t(6, -8 + i * 6, "0", c(VERDE, 6))
            s.r(-9, 13, 18, 1, NERO, s=0)
        with ic.cosa(12, 9) as s:             # il cronometro fermo sul conto giusto
            s.r(-1.2, -9.4, 2.6, 3, "oro", b=1), s.e(0, 0, 7.4, mat="oro", b=2), s.e(0, 0, 5.4, mat="bianco", b=1, s=0), s.l(0, 0, 0, -4.4, 1, ROSSO, s=0), s.d(-0.5, -0.5, NERO)
        luccica(ic, 16, -1, 2)


def scatolone(s, x, y, w, h, fragile=False):
    """x, y è l'angolo in basso a sinistra."""
    s.r(x, y - h, w, h, "cuoio", b=1.6, t=0.8), s.r(x + w * 0.42, y - h, w * 0.16, h, MAT["sabbia"][5], s=0), s.r(x, y - h, w, 1, MAT["cuoio"][6], s=0)
    if fragile:
        s.p([(x + 2, y - 6), (x + 5, y - 6), (x + 4, y - 3.6), (x + 3, y - 3.6)], c(LUCI, 2), s=0), s.d(x + 3, y - 3, c(LUCI, 2), 1, 2)


def tiny(ic, g):
    """Lo scatolone che gira l'angolo, il divano sulle scale, il pianoforte appeso alle funi, l'abat-jour accesa nella stanza vuota."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # lo spigolo del muro, con la botta
            s.r(8, -26, 20, 52, "salvia", b=1.4, t=0.6), s.r(8, -26, 1.6, 52, "bianco", b=1, s=0), s.p([(8, -5), (12, -2), (8, 1)], "bianco", b=1, s=0), s.via([(12, -2), (15, -5), (17, -4)], 1, MAT["salvia"][1], s=0)
        with ic.cosa(-4, 2, rot=-7) as s:
            scatolone(s, -11, 9, 20, 18)
            for x in (-7, 4):
                s.l(x + 0.5, 4, x + 0.5, -2, 1.4, c(LUCI, 2), s=0), s.p([(x - 2.4, -2), (x + 0.5, -6), (x + 3.4, -2)], c(LUCI, 2), s=0)
        with ic.cosa(ombra=False) as s:
            s.p(stellato(7.6, -3, 6.4, 2.8, 8), "giallo", b=1.4, t=0.8), s.p(stellato(7.6, -3, 3.2, 1.6, 8), BIANCO, s=0)
        with ic.cosa(-5, 15) as s:            # i guanti che lo portano
            for x in (-9, 5):
                s.r(x, -5, 7, 5.4, "ottone", b=2, rad=2, t=0.4), [s.l(x + 1.6 + i * 2, -4.6, x + 1.6 + i * 2, -2, 1, MAT["ottone"][1], s=0) for i in range(3)]
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # quattro rampe
            for i in range(9):
                s.r(-24 + i * 5.4, 17 - i * 4, 60, 4.2, "legno", b=1, t=-0.4 + 0.1 * i), s.r(-24 + i * 5.4, 17 - i * 4, 60, 1, MAT["legno"][5], s=0)
        with ic.cosa(-1, 0, rot=-36) as s:    # il divano
            s.r(-14, -9, 28, 12, "rosso", b=3, rad=3), s.l(0, -8, 0, 1, 1, giu("rosso"), s=0), s.r(-13, 0, 26, 6, "rosso", b=2, rad=2, t=0.8), s.r(-17, -4, 6, 11, "rosso", b=2.4, rad=2.6, t=0.4), s.r(11, -4, 6, 11, "rosso", b=2.4, rad=2.6, t=0.4)
            for x in (-14, 12):
                s.r(x, 6.6, 2.4, 3, "mogano", b=1)
        with ic.cosa(12, -14) as s:
            s.r(-4.6, -4.6, 9, 9, "ottone", b=1.2, rad=1), s.t(0.4, 0.4, "4", NERO)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # la carrucola e le funi
            s.l(-14, -19, 14, -19, 3, "legno", t=1), s.l(0, -16, -12, -4, 1.2, "sabbia"), s.l(0, -16, 13, -4, 1.2, "sabbia"), s.e(0, -16.6, 3.4, mat="acciaio", b=1.4), s.d(-0.5, -17, NERO)
        with ic.cosa(0, 5, rot=6) as s:       # il pianoforte verticale
            s.r(-14, -10, 28, 20, "mogano", b=1.8, t=0.8), s.r(-15, -11.6, 30, 2.6, "mogano", b=1, t=1.6), s.r(-12, -7.4, 24, 6, "granata", b=1, t=-0.4), s.r(-15.4, -1, 31, 5, "mogano", b=1, t=1.2), s.r(-14, 0, 28, 3, c(NEUTRO, 14), s=0)
            for i in range(14):
                if i % 7 not in (2, 6):
                    s.d(-13 + i * 2, 0, NERO, 1, 2)
            for x in (-14, 11.4):
                s.r(x, 9.6, 3, 2.6, "ottone", b=1)
            s.r(-10, -6, 1.4, 3, "ottone", b=1), s.r(9, -6, 1.4, 3, "ottone", b=1)
        nota_(ic, -14, -10, "giallo"), nota_(ic, 11, -11, "rosso", True)
    else:
        ic.alone(0, -4, 18, 3)
        with ic.cosa(0, 0) as s:
            s.r(-1.2, 2, 2.4, 12, "ottone", b=1.2, t=0.6), s.e(0, 5, 2.4, mat="ottone", b=1.4, t=0.6), s.e(0, 14.6, 7, 2.2, "ottone", b=1.4, t=0.4)
            s.p([(-6, -16), (6, -16), (14, 2), (-14, 2)], "giallo", b=2.4, t=1), [s.l(v * 2.4, -15.6, v * 5.6, 1.4, 1, MAT["giallo"][3], s=0) for v in (-2, -1, 1, 2)], s.r(-6.6, -17.4, 13.2, 2, "rosso", b=1), s.r(-14.6, 1, 29.2, 2, "rosso", b=1)
            for x in range(-14, 15, 2):
                s.d(x, 3, AMBRA, 1, 3)
            s.l(5, 3, 5, 9, 1, "argento"), s.e(5, 9.6, 1.1, mat="argento", b=1)
        with ic.cosa(-12, 17) as s:
            scatolone(s, -6, 1, 10, 8)
        with ic.cosa(13, 17) as s:
            scatolone(s, -4, 1, 9, 6)


def microfono(s):
    """Il microfono da studio, a gabbia. Alto 26."""
    s.a(0, -3, 9.6, 10, 170, 2, "acciaio"), s.r(-1.4, 6, 2.8, 8, "acciaio", b=1.2), s.r(-7, 13, 14, 3.4, "acciaio", b=1.4, rad=1.4), s.r(-6.6, -17, 13.2, 21, "argento", b=3.4, rad=6), [s.r(-5.4, y, 11, 1, MAT["ferro"][2], s=0) for y in (-13, -10.6, -8.2, 0)], s.r(-7, -5.4, 14, 3.4, "oro", b=1, s=0, t=0.4)


def disco(s, x, y, q, etichetta="turchese", mat="nero"):
    s.e(x, y, q, mat=mat, b=1.4, t=0.4 if mat == "nero" else 1)
    for i in range(int((q - 6) // 2)):
        s.a(x, y, q - 2 - i * 2, 0, 360, 1, MAT[mat][3 if mat == "nero" else 2], s=0)
    for a in (-60, 120):
        s.a(x, y, q - 3, a, a + 34, 2, MAT[mat][5], s=0)
        if q > 11:
            s.a(x, y, q - 6, a + 4, a + 30, 1, MAT[mat][5], s=0)
    s.e(x, y, q * 0.42, mat=etichetta, b=1, s=0, t=0.6), s.d(x - 0.8, y - 0.8, NERO, 2, 2)


def clay(ic, g):
    """Il microfono con la luce rossa, il quarantacinque giri sul piatto, la dedica con il cuore spezzato, il disco d'oro in cornice."""
    if g == 0:
        with ic.cosa(-1, 3) as s:
            microfono(s)
        with ic.cosa(ombra=False) as s:       # le onde
            for v in (0, 180):
                for q in (12, 16):
                    s.a(-1, -6, q, v - 26, v + 26, 1.4, "turchese", t=0.8)
        ic.alone(12, -15, 6, 2)
        with ic.cosa(12, -15) as s:
            s.r(-4.6, -3, 9.4, 6, "nero", b=1, t=1), s.e(0, 0, 2, mat="rosso", b=1, t=1.6)
    elif g == 1:
        with ic.cosa(-3, 2) as s:
            s.r(-15, -14, 36, 31, "legno", b=1.8, rad=2, t=0.4), s.e(-1, 1, 13.6, mat="argento", b=1.2), disco(s, -1, 1, 12.6), s.e(-1, 1, 1.8, mat="oro", b=1)
            s.e(16, -9, 3.4, mat="argento", b=1.4), s.via([(16, -9), (16, 4), (8, 9)], 1.8, "argento", t=0.6), s.p([(9.4, 6.4), (10.6, 9.4), (5.4, 12), (4.4, 9)], "acciaio", b=1), s.r(14, 10.4, 4, 3, "rosso", b=1)
    elif g == 2:
        with ic.cosa(-1, 3, rot=-6) as s:     # la busta della dedica
            s.r(-15, -9, 30, 21, "carta", b=1.4, t=0.6), s.via([(-14.4, 11), (-3, 1.6)], 1, MAT["carta"][1], s=0), s.via([(14.4, 11), (3, 1.6)], 1, MAT["carta"][1], s=0), s.p([(-15, -9), (15, -9), (0, 4.6)], "carta", b=1.4, t=1)
        with ic.cosa(-1, 2, rot=-6) as s:     # il cuore, in due
            s.piena([(0, 7), (-8, -1), (-7.6, -6.4), (-3.6, -7.6), (0, -4), (3.6, -7.6), (7.6, -6.4), (8, -1)], "rosso", b=3, t=0.8), s.via([(0, -4.4), (-2, -1.4), (1.6, 1), (-1, 3.4), (0, 7)], 1.4, NERO, s=0)
        nota_(ic, -12, -14, "giallo", True), nota_(ic, 14, -13, "turchese")
    else:
        with ic.cosa(0, 0) as s:
            s.r(-16, -18, 32, 36, "mogano", b=2, t=0.8), s.r(-13.6, -15.6, 27.2, 31.2, "granata", b=1, t=-0.6), disco(s, 0, -3, 11.4, "rosso", "oro"), s.r(-8, 10.4, 16, 3.6, "ottone", b=1, t=0.8), s.r(-5, 11.8, 10, 1, NERO, s=0)
        luccica(ic, 6, -11, 3), luccica(ic, -8, 3, 2)


# ==================================================================================================== FORD T-BUCKET 1923

def vasca(s, mat="bianco", y=0):
    """Una vasca da bagno coi piedi di leone, larga 34."""
    s.r(-18, y - 8, 36, 3, mat, b=1.4, rad=1.4, t=0.6), s.piena([(-16, y - 6), (16, y - 6), (14.6, y + 2), (9, y + 7), (-9, y + 7), (-14.6, y + 2)], mat, b=4, t=0.4)
    for v in (-1, 1):
        s.piena([(v * 8, y + 5), (v * 12, y + 4), (v * 12.4, y + 9), (v * 14, y + 11), (v * 9, y + 11)], "ottone", b=1.4)


def tbucket_quarto(ic, g):
    """La vasca col termometro, il rubinetto rosso che scotta, le bolle dietro le ruote, il tappo che vola con la fiammata."""
    if g == 0:
        with ic.cosa(0, 6) as s:
            vasca(s), s.r(-15, -8, 30, 1.6, "acqua", b=1, s=0, t=1)
        with ic.cosa(6, -4, rot=14) as s:     # il termometro
            s.r(-2.6, -13, 5.2, 18, "carta", b=1.2, rad=2.4, t=0.6), s.l(0, -9, 0, 1, 1, c(NEUTRO, 9), s=0), s.l(0, -4, 0, 1, 1.4, c(LUCI, 3), s=0), s.e(0, 3, 2, mat="rosso", b=1.4)
        with ic.cosa(-10, -4) as s:           # la paperella
            s.piena([(-6, 0), (-3, -2), (3, -2), (5, -1), (3, 3), (-4, 3)], "giallo", b=2, t=0.6), s.e(3, -4, 3, mat="giallo", b=2, t=0.8), s.p([(5.6, -4.6), (8.6, -3.6), (5.6, -2.8)], "arancio", b=1), s.d(3.4, -5.4, NERO)
    elif g == 1:
        with ic.cosa(-3, -4) as s:            # il rubinetto
            s.r(-15, -4, 6, 9, "argento", b=1.6), s.piena([(-11, -3), (2, -3), (9, -1), (10, 7), (4, 7), (3, 3), (-11, 3)], "argento", b=2.4, t=0.4), s.r(-4, -8, 3.4, 5, "argento", b=1), s.r(-10, -12, 15, 4.4, "rosso", b=1.6, rad=1.6), s.d(-3, -10.6, BIANCO, 2, 1), s.r(3, 6.4, 8.4, 2, "argento", b=1, t=0.6)
        with ic.cosa(ombra=False) as s:
            s.r(1.4, 5, 4, 11, "acqua", b=1.4, t=1.4), s.e(3.4, 16, 9, 2.6, "acqua", b=1.4, t=1)
        cuscinetti(ic, ((13, 9, 3), (15, 3, 2.6), (13, -3, 2)), "nuvola", 2)
        cuscinetti(ic, ((-9, 13, 3), (-13, 8, 2.6)), "nuvola", 2)
    elif g == 2:
        terra(ic, 12)
        with ic.cosa(3, 13, 0.9) as s:
            tbucket(s, "giallo", True)
        with ic.cosa(ombra=False) as s:       # le bolle
            for x, y, q in ((-13, 7, 4), (-18, 2, 3), (-14, -4, 3.4), (-18, -10, 2), (-11, -12, 2.4), (-9, 12, 2.6)):
                s.e(x, y, q, mat="acqua", b=1.4, t=1.6), s.d(x - q * 0.5, y - q * 0.5, BIANCO, 2, 1)
    else:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-9, 13), (-3, 19), (3, 21), (9, 15)):
                fiamma(s, x, 9, 7, h)
        with ic.cosa(0, 9) as s:
            vasca(s, "rosso")
        with ic.cosa(8, -13, rot=24) as s:    # il tappo con la catenella
            s.via([(0, 2), (-2, 5), (1, 7), (-2, 10)], 1, "argento"), s.p([(-5, -2), (5, -2), (3.4, 3), (-3.4, 3)], "nero", b=1.6, t=1.6), s.a(0, -3.4, 2, 170, 370, 1.4, "argento")


def tbucket_vento(ic, g):
    """Il parabrezza dei moscerini, gli occhiali da aviatore, il viso di cuoio col foulard, la maniglia senza la porta."""
    if g == 0:
        with ic.cosa(0, 2) as s:
            for v in (-1, 1):
                s.l(v * 15, 12, v * 13, 17, 2.4, "ottone")
            s.r(-17, -14, 34, 27, "ottone", b=1.4, t=0.6), s.r(-14.6, -11.6, 29.2, 22.2, c(MARE, 8), s=1), s.r(-14.6, 3, 29.2, 7.6, c(PAGLIA, 11), s=0), s.p([(-3, 3), (2, 3), (10, 10.6), (-12, 10.6)], c(ASFALTO, 6), s=0), s.l(-11, 1, -3, -10, 1, c(MARE, 12), s=0), s.l(-8, 1, 0, -10, 1, c(MARE, 12), s=0), s.r(-17, -1, 34, 1.4, "ottone", b=1)
            for x, y in ((-7, -5), (6, -7), (10, 2)):          # i moscerini
                s.p(stellato(x, y, 3.4, 1.4, 6), c(VERDE, 10), s=0), s.d(x - 0.8, y - 0.8, NERO, 2, 2), s.d(x - 2, y - 2, BIANCO), s.d(x + 1.2, y - 2, BIANCO)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # il casco di cuoio, gli occhialoni socchiusi
            s.piena([(-12, 8), (-13, -4), (-8, -14), (0, -17), (8, -14), (13, -4), (12, 8), (8, 13), (-8, 13)], "cuoio", b=5, t=0.6), s.curva([(0, -16), (0, -8)], 1, MAT["cuoio"][1], s=0), s.piena([(-8, -2), (8, -2), (8.4, 5), (5, 12), (0, 14), (-5, 12), (-8.4, 5)], "pelle", b=3.4, t=0.6)
            s.r(-14, -5, 28, 3, "nero", b=1, t=1.4)
            for v in (-5.4, 5.4):
                s.e(v, -2.6, 5, 4.4, "ottone", b=1.4), s.e(v, -2.6, 3.4, 2.8, "pelle", b=1, s=0), s.r(v - 2.6, -3, 5.2, 1, NERO, s=0), s.l(v - 2, -4.4, v + 1, -5, 1, MAT["pelle"][2], s=0)
            s.r(-3, 8, 6, 1.4, BIANCO, s=1), s.d(-0.6, 3.6, MAT["pelle"][2], 2, 1)
        scia(ic, ((15, -11, 5), (14, 3, 6), (13, 9, 5), (-20, -9, 5), (-20, 6, 5)))
    elif g == 2:
        with ic.cosa(0, 13) as s:
            s.piena([(-12, 5), (-10, -2), (10, -2), (12, 5)], "rosso", b=2.4, t=0.4)
        with ic.cosa(ombra=False) as s:       # il foulard, all'indietro
            s.piena([(-5, 10), (-12, 6), (-19, 9), (-20, 5), (-12, 1), (-4, 5)], "rosso", b=2, t=0.8)
        with ic.cosa(1, -2) as s:             # il profilo, cotto dal sole
            s.piena([(-9, 8), (-10, -4), (-5, -13), (3, -13), (8, -8), (8, -3), (12, 1), (8.4, 3), (9, 6), (6, 11), (-2, 13)], "pelle2", b=4, t=0.4)
            for q in ([(1, -4), (-3, -2)], [(1, -3), (-3, 1)], [(1, -2), (-1, 3)], [(4, 5), (2, 9)]):
                s.via(q, 1, MAT["pelle2"][1], s=0)
            s.r(3, -4, 3.6, 1, NERO, s=0), s.r(5, 7, 3.4, 1, MAT["pelle2"][0], s=0), s.piena([(-11, -2), (-11, -11), (-3, -17), (5, -15), (6, -11), (-3, -9), (-5, -2)], "carta", b=2.4, t=0.2), s.e(-5, 1, 2, 3, "pelle2", b=1.4)
        with ic.cosa(12, -14) as s:
            s.e(0, 0, 4.4, mat="giallo", b=2, t=1)
    else:
        with ic.cosa(ombra=False, filo=False) as s:            # dove dovrebbe esserci la porta: tratteggio
            for i in range(9):
                s.r(-15 + i * 3.6, -16, 2, 1, BIANCO, s=0), s.r(-15 + i * 3.6, 15, 2, 1, BIANCO, s=0)
            for i in range(8):
                s.r(-15, -15 + i * 4, 1, 2, BIANCO, s=0), s.r(15.6, -15 + i * 4, 1, 2, BIANCO, s=0)
        with ic.cosa(2, -2) as s:             # la maniglia, sola
            s.e(-6, 0, 5.4, mat="argento", b=2), s.e(-6, 0, 3, mat="acciaio", b=1.4, s=0), s.piena([(-6, -3), (3, -3.4), (11, -1), (12, 2), (4, 1.6), (-6, 3)], "argento", b=2, t=0.8), s.l(-4, -1.6, 7, -1.4, 1, BIANCO, s=0)
        with ic.cosa(-10, 11, 0.9, rot=-20) as s:          # e la sua chiave
            s.a(0, 0, 3, 0, 360, 1.8, "ottone"), s.l(3, 0, 11, 0, 1.6, "ottone"), s.l(9, 0, 9, 3, 1.4, "ottone"), s.l(11, 0, 11, 2.6, 1.4, "ottone")


def tbucket_banco(ic):
    """Un V8 nudo su due longheroni e la bilancia da mercato."""
    with ic.cosa(ombra=False) as s:
        s.r(-19, 13, 38, 3, "nero", b=1.2, t=1.6), s.r(-19, 13, 38, 1, MAT["acciaio"][4], s=0)
    with ic.cosa(-6, 3, 0.86) as s:
        v8(s, "verde", "argento"), s.r(-4, -13, 8, 9, "argento", b=1.4), s.e(0, -14, 6, 2.6, "argento", b=1.2, t=0.6)
        for v in (-1, 1):
            [s.l(v * (13 - i * 3), -1 + i * 3, v * (17 - i * 2), 8 + i, 1.8, "ottone", t=0.4) for i in range(3)]
    with ic.cosa(12, 4) as s:                 # la bilancia
        s.r(-1, -8, 2.4, 16, "ottone", b=1), s.r(-5, 7, 10.4, 2.4, "ottone", b=1), s.e(0, -11, 5.4, mat="ottone", b=1.4), s.e(0, -11, 3.8, mat="carta", b=1, s=0), s.l(0, -11, 2, -13.4, 1, ROSSO, s=0), s.e(0, -3, 6, 1.8, "argento", b=1, t=0.6)


def tbucket_ottoni(ic):
    """Metà radiatore è lucido, metà no: il barattolo è lì accanto."""
    with ic.cosa(-3, 0) as s:
        s.r(-11, -13, 22, 27, "bronzo", b=2, rad=2, t=-0.8), s.metti(s.M_r(-11, -13, 22, 27, 2) & (s.U + s.V * 0.5 < 1), "oro", 2, s=0, t=0.8), s.r(-7.6, -7, 15.2, 18, "nero", b=1, t=0.4)
        [s.l(x, -6, x, 10, 1, MAT["acciaio"][2], s=0) for x in range(-6, 8, 2)], s.r(-3.6, -17, 7.2, 4.4, "oro", b=1.4, rad=1, t=0.4), s.e(0, -10, 3, 1.6, "rosso", b=1, s=0)
    with ic.cosa(11, 11) as s:                # il barattolo di pasta
        s.r(-6, -4, 12, 9, "blu", b=2), s.e(0, -4, 6, 2, "argento", b=1, t=0.6), s.e(0, -4, 4.4, 1.2, "carta", b=1, s=0), s.r(-6, -1, 12, 3, "giallo", b=1.6, s=0)
    with ic.cosa(7, -2, rot=-20) as s:        # lo straccio
        s.piena([(-5, -4), (2, -6), (7, -2), (5, 3), (0, 1), (-4, 5), (-7, 1)], "rosso", b=2, t=0.6), s.curva([(-4, -1), (0, -3), (4, 0)], 1, MAT["rosso"][1], s=0)
    luccica(ic, -10, -10, 3)


def tbucket_libretti(ic):
    """Quattro targhette di quattro anni, avvitate una sull'altra."""
    for i, (x, y, rot, m, anno) in enumerate(((-6, -12, -9, "acciaio", "23"), (5, -5, 6, "ottone", "29"), (-5, 4, -5, "rame", "39"), (5, 12, 7, "argento", "48"))):
        with ic.cosa(x, y, rot=rot) as s:
            s.r(-11, -5.4, 22, 11, m, b=1.4, rad=1.4), s.r(-9, -3.6, 18, 7.4, MAT["nero"][2], s=0), s.t(0.6, 0.4, anno, MAT[m][5]), s.d(-10, -0.6, NERO), s.d(9, -0.6, NERO), s.r(-7.6, -0.4, 3, 1, MAT[m][3], s=0), s.r(5, -0.4, 3, 1, MAT[m][3], s=0)


# ==================================================================================================== PACKARD FOUR HUNDRED 1955

def packard_strada(ic, g):
    """La biglia ferma sulla livella, l'orologio con sette spicchi, la barra lunga fra due ruote, il mappamondo con la strada intorno."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 14), (-14, 7), (-4, 13), (6, 16), (15, 9), (26, 13), (26, 30), (-26, 30)], c(VERDE, 6), s=0), s.curva([(-26, 14), (-14, 7), (-4, 13), (6, 16), (15, 9), (26, 13)], 1.4, c(VERDE, 10), s=0)
        with ic.cosa(0, 0) as s:              # la livella, col suo sigillo
            s.r(-18, -6, 36, 11, "mogano", b=2, rad=1.4, t=0.8), s.r(-18, -6, 4, 11, "ottone", b=1.4), s.r(14, -6, 4, 11, "ottone", b=1.4), s.r(-9, -4, 18, 6, "ottone", b=1), s.r(-7.6, -3, 15.2, 4, "verde", b=1.4, rad=2, t=1), s.e(0, -1, 2.6, 1.6, c(VERDE, 14), s=0), s.l(-3.4, -3, -3.4, 1, 1, NERO, s=0), s.l(3.6, -3, 3.6, 1, 1, NERO, s=0)
        with ic.cosa(0, -10) as s:
            s.e(0, 0, 3.8, mat="argento", b=3), s.d(-1.6, -1.8, BIANCO, 2, 1)
    elif g == 1:
        with ic.cosa(0, 1) as s:
            s.r(-2, -18, 4, 4, "oro", b=1), s.e(0, 0, 15, mat="oro", b=2.4), s.e(0, 0, 12.2, mat="carta", b=1, t=0.8, s=0)
            for i in range(7):                # sette secondi, uno per spicchio
                s.metti(s.M_a(0, 0, 7, -90 + i * 40 + 3, -90 + (i + 1) * 40 - 5, 7.6), "salvia" if i < 6 else "rosso", 1.4, s=0, t=0.4)
            s.l(0, 0, *giro(0, 0, 10.6, 190), 1.4, NERO, s=0), s.e(0, 0, 2, mat="oro", b=1)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # la barra, storta quanto basta
            s.l(-13, 8, 13, -8, 3.4, "acciaio", t=0.8), s.l(-9, 8.6, 11, -4, 1, MAT["acciaio"][5], s=0)
            for i in range(5):
                x, y = -8 + i * 4, 5 - i * 2.5
                s.l(x - 1, y - 2, x + 1, y + 2, 1, MAT["acciaio"][1], s=0)
        for x, y in ((-12, 9), (12, -9)):
            with ic.cosa(x, y) as s:
                gomma(s, 0, 0, 7.6, "argento"), s.e(0, 0, 2, mat="rosso", b=1)
        with ic.cosa(ombra=False) as s:       # la torsione: due frecce contrarie
            s.a(-3, -7, 6, 170, 300, 1.8, "giallo", t=0.8), s.p([(-1, -15), (3.4, -11), (-2.4, -9.6)], "giallo", b=1), s.a(4, 8, 6, -10, 120, 1.8, "giallo", t=0.8), s.p([(2, 16), (-2.6, 12), (3.2, 10.6)], "giallo", b=1)
    else:
        with ic.cosa(0, -3) as s:
            s.e(0, 0, 13, mat="acqua", b=6), s.piena([(-9, -7), (-2, -10), (1, -5), (-3, 0), (-8, -1)], c(VERDE, 9), s=0), s.piena([(3, 0), (8, -3), (10, 3), (5, 8)], c(VERDE, 8), s=0), s.piena([(-7, 6), (-2, 8), (-4, 11)], c(VERDE, 8), s=0)
            s.curva([(-13, 2), (-5, 6), (6, 4), (13, -3)], 4, c(ASFALTO, 6), s=0), s.curva([(-12, 2), (-5, 6), (6, 4), (12, -2)], 1, c(PAGLIA, 12), s=0)
        with ic.cosa(1, 17, 0.8) as s:
            packard(s)


def packard_quarto(ic, g):
    """La mano alzata col ventaglio di banconote, il primo colpo, il secondo, il martelletto sulla corona d'alloro con la Packard sotto."""
    if g == 0:
        for a in (-38, -14, 10, 34):
            with ic.cosa(0, 7, rot=a) as s:
                s.r(-4.6, -24, 9.2, 16, "verde", b=1.2, t=0.6), s.r(-3, -22, 6, 12, "salvia", b=1, s=0, t=0.4), s.t(0.4, -16, "$", c(VERDE, 3))
        with ic.cosa(0, 8) as s:
            s.p([(-6, 5), (6, 5), (8, 14), (-8, 14)], "notte", b=2, t=0.8), s.r(-5.4, 3, 11, 3, "bianco", b=1), [s.l(-4.4 + i * 3, 2, -4.6 + i * 3.2, -4, 2.8, "pelle", t=0.4) for i in range(4)], s.l(-5, 3, 3, 1, 2.8, "pelle", t=0.8)
    elif g in (1, 2):
        with ic.cosa(-4, 13) as s:
            s.e(0, 2, 11, 3.4, "mogano", b=1.6), s.e(0, 0.4, 9, 2.6, "mogano", b=1.6, t=1.2)
        with ic.cosa(ombra=False) as s:
            for i in range(g):
                s.a(-4, 9, 9 + i * 4, 200, 246, 1.6, "giallo", t=0.8), s.a(-4, 9, 9 + i * 4, 294, 340, 1.6, "giallo", t=0.8)
        with ic.cosa(-2, 0, rot=-34 if g == 1 else -22) as s:
            martelletto(s)
        with ic.cosa(12, 11) as s:            # quante volte: le dita alzate
            s.r(-4, 0, 8.4, 8, "pelle", b=2, rad=2), s.r(-4.4, 6, 9.4, 4, "bianco", b=1)
            for i in range(4):
                s.l(-3 + i * 2, 1, -3.4 + i * 2.4, -7 if i in ((1,) if g == 1 else (1, 2)) else 1.6, 2, "pelle", t=0.6)
    else:
        with ic.cosa(ombra=False) as s:
            s.p(stellato(0, -5, 17, 9, 12), "oro", b=2), s.p(stellato(0, -5, 11, 7, 12), "giallo", b=1.4, t=1.2, s=0)
        with ic.cosa(-1, -7, 0.84, rot=-30) as s:
            martelletto(s)
        terra(ic, 13)
        with ic.cosa(0, 16, 0.86) as s:
            packard(s)


def packard_banco(ic):
    """Il V8 avorio coi coperchi neri, e le scintille intorno."""
    with ic.cosa(ombra=False) as s:
        s.p(stellato(0, 0, 19, 13, 14), "arancio", b=2), s.p(stellato(0, 0, 15, 11, 14), "giallo", b=1.4, t=1, s=0)
    with ic.cosa(0, 3, 0.96) as s:
        v8(s, "carta", "nero")
        for v in (-1, 1):
            s.r(v * 4.4 - 3, -11, 6.4, 6, "argento", b=1.2), s.e(v * 4.4, -12.6, 4.6, 2.4, "nero", b=1.2, t=1.6), s.d(v * 4.4 - 1, -13.8, MAT["nero"][6], 2, 1)
        s.p([(0, 8), (-3, 4), (0, 2), (3, 4)], "rosso", b=1)


def packard_stile(ic):
    """La pietra verde tagliata a cuscino, nella sua fascia d'alluminio, sul velluto."""
    with ic.cosa(0, 9) as s:
        s.piena([(-18, 4), (-15, -3), (0, -5), (15, -3), (18, 4), (12, 9), (-12, 9)], "granata", b=4, t=0.8), s.curva([(-14, 3), (0, 6), (14, 3)], 1, MAT["granata"][5], s=0)
    with ic.cosa(0, -3) as s:
        s.r(-14, -11, 28, 21, "argento", b=1.6, rad=4, t=0.4), s.p([(-7, -8), (7, -8), (11, -4), (11, 3), (7, 7), (-7, 7), (-11, 3), (-11, -4)], "verde", b=1, t=0.4)
        s.p([(-7, -8), (7, -8), (4, -4), (-4, -4)], MAT["verde"][5], s=0), s.p([(-11, -4), (-7, -8), (-4, -4), (-6, -1.6)], MAT["verde"][6], s=0), s.p([(-4, -4), (4, -4), (6, -1.6), (6, 1.4), (4, 3.6), (-4, 3.6), (-6, 1.4), (-6, -1.6)], MAT["verde"][3], s=0), s.p([(11, -4), (11, 3), (6, 1.4), (6, -1.6)], MAT["verde"][2], s=0), s.p([(-7, 7), (7, 7), (4, 3.6), (-4, 3.6)], MAT["verde"][1], s=0), s.l(-4, 0, 0, -3.4, 1, MAT["verde"][6], s=0)
    luccica(ic, -8, -9, 3), luccica(ic, 12, 4, 2)


def packard_difetti(ic):
    """Una goccia d'olio con tre bolle dentro, e l'astina che dice la sua."""
    with ic.cosa(-4, 3) as s:
        goccia(s, 0, 0, 10.4, "arancio")
        for x, y, q in ((-3.4, 3, 2.6), (3, 0, 2), (2.6, 6, 1.6)):
            s.e(x, y, q, mat="giallo", b=1.2, t=1), s.d(x - q * 0.5, y - q * 0.6, BIANCO)
    with ic.cosa(12, 0, rot=12) as s:         # l'astina
        s.a(0, -14, 3, 0, 360, 1.8, "rosso"), s.r(-0.8, -11, 1.8, 27, "argento", b=1), s.r(-1.6, 6, 3.4, 11, "argento", b=1, t=0.4), s.r(-1.6, 9, 3.4, 8, "arancio", b=1, s=0), s.r(-1.6, 8, 3.4, 1, NERO, s=0), s.r(-1.6, 13, 3.4, 1, NERO, s=0)


# ==================================================================================================== CHEVROLET BEL AIR 1957

def pinna57(s, mat="turchese"):
    """La pinna di fianco: la punta in alto a sinistra, il pannello a coste, il fanale."""
    s.p([(-17, -14), (-13, -13), (17, -5), (17, 13), (-14, 13), (-16, 0)], mat, b=2.4, t=0.4), s.p([(-15, -7), (15, 1), (3, 4), (-14, 9)], "argento", b=1.4, t=0.4)
    for i in range(6):
        s.l(-14.6 + i * 0.2, -4 + i * 2.2, 8 - i * 3.6, 0.6 + i * 0.7, 1, MAT["argento"][1], s=0)
    s.via([(-15, -8), (16, 0.6)], 1.4, "argento", s=0, t=1), s.via([(-14, 9.6), (3, 4.4), (16, 0.6)], 1.4, "argento", s=0, t=1)
    s.p([(-19, -15.6), (-15, -14), (-14.6, -3), (-18, -2)], "argento", b=1.2), s.p([(-19.4, -2), (-14.4, -3), (-14, 5), (-19, 5)], "rosso", b=1.6, t=0.4)


def belair57_quarto(ic, g):
    """Le quattro marce con la prima allungata, il calibro sulla ruota, i due cronometri uguali, la lancetta che esce dal quadrante."""
    if g == 0:
        with ic.cosa(0, 5) as s:              # la griglia del cambio: la prima è più lunga
            s.r(-15, -13, 30, 25, "nero", b=2, rad=2.4, t=1), s.via([(-9, -21), (-9, 8)], 2.4, "argento", t=0.4), s.via([(0, -8), (0, 8)], 2, "argento", s=0), s.via([(9, -8), (9, 8)], 2, "argento", s=0), s.l(-9, 0, 9, 0, 2, "argento", s=0)
        with ic.cosa(-9, -14) as s:
            s.e(0, 0, 5.4, mat="bianco", b=2.4, t=0.4), s.t(0.5, 0.5, "1", NERO)
        with ic.cosa(ombra=False) as s:
            s.l(-2, -13, 14, -13, 2, "giallo", t=0.8), s.p([(12, -17), (18, -13), (12, -9)], "giallo", b=1, t=0.8)
    elif g == 1:
        with ic.cosa(3, 3) as s:
            gomma(s, 0, 0, 12, "argento"), s.e(0, 0, 3.4, mat="rosso", b=1.6)
        with ic.cosa(0, -9, rot=0) as s:      # il calibro
            s.r(-19, -6, 38, 5, "argento", b=1.2, t=0.4), [s.r(-17 + i * 3, -5.4, 1, 3 if i % 4 == 0 else 1.8, NERO, s=0) for i in range(12)], s.p([(-13, -2), (-8.4, -2), (-8.4, 14), (-10, 14)], "argento", b=1), s.p([(14.6, -2), (20, -2), (16.4, 14), (14.6, 14)], "argento", b=1), s.r(9, -8, 11, 8, "acciaio", b=1.2), s.d(14, -7.4, "argento", 2, 2)
    elif g == 2:
        for x, y, m in ((-8, -4, "argento"), (8, 6, "oro")):
            with ic.cosa(x, y) as s:
                s.r(-1.6, -13.4, 3.4, 4, m, b=1), s.p([(-6, -12), (-4, -9), (-9, -5.6), (-11, -9)], m, b=1.2), s.e(0, 0, 9.8, mat=m, b=2), s.e(0, 0, 7.4, mat="bianco", b=1, s=0, t=0.4), [s.d(giro(0, 0, 6, a)[0] - 0.5, giro(0, 0, 6, a)[1] - 0.5, NERO) for a in range(0, 360, 45)], s.l(0, 0, 3.4, -4.4, 1, ROSSO, s=0), s.d(-0.5, -0.5, NERO)
        with ic.cosa(ombra=False) as s:
            s.r(8, -12, 9, 2, "verde", b=1, t=1), s.r(8, -8, 9, 2, "verde", b=1, t=1)
    else:
        with ic.cosa(-3, 4) as s:             # il quadrante a ventaglio, e la lancetta che esce
            s.metti(s.M_e(0, 6, 16, 16) & (s.V < 8), "argento", 2), s.metti(s.M_e(0, 6, 13.4, 13.4) & (s.V < 6), "nero", 1, s=0, t=1)
            for i in range(9):
                u, v = giro(0, 6, 11, 190 + i * 20)
                s.d(u - 0.5, v - 0.5, BIANCO if i < 7 else ROSSO, 1 + i % 2, 1 + i % 2)
        with ic.cosa(ombra=False) as s:
            s.p([(-4, 9), (-2, 11.4), (18, -9), (19.4, -13), (15.4, -11.4)], "rosso", b=1, t=0.8)
        with ic.cosa(-3, 10) as s:
            s.e(0, 0, 3, mat="argento", b=1.4)
        with ic.cosa(ombra=False) as s:       # i vetri
            for q in ([(10, -9), (13, -13), (14, -8)], [(15, -1), (18, -3), (18, 1)], [(4, -13), (7, -17), (8, -12)]):
                s.p(q, "vetro", b=1, t=2)
        luccica(ic, 18, -13, 2, AMBRA)


def belair57_costa(ic, g):
    """La radio accesa col cruscotto a ventaglio, le due pinne contro il sole, l'anello della strada col mare in mezzo, la cartolina."""
    if g == 0:
        ic.alone(0, 0, 16, 2)
        with ic.cosa(0, 1) as s:
            s.r(-18, -9, 36, 19, "argento", b=2, rad=3), s.r(-13, -6, 26, 8, c(PAGLIA, 13), s=1), [s.r(-11 + i * 4, -5, 1, 3 if i % 2 else 2, NERO, s=0) for i in range(6)], s.r(3, -6, 1, 8, c(LUCI, 3), s=0), s.r(-11, 0, 22, 1, c(PAGLIA, 8), s=0)
            [s.r(-9 + i * 4, 4, 3, 3.4, "nero", b=1, t=1.4) for i in range(5)]
            for v in (-15, 15):
                s.e(v, 5.6, 2.8, mat="argento", b=1.4, t=0.6), s.d(v - 0.5, 3.6, NERO, 1, 2)
        nota_(ic, -10, -14, "turchese", True), nota_(ic, 11, -14, "rosa")
    elif g == 1:
        sole(ic, 0, -1, 12)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 6, 48, 20, c(MARE, 4), s=0), [s.r(-8 + i * 2, 8 + i * 2, 16 - i * 4, 1, c(PAGLIA, 13), s=0) for i in range(4)]
        for v in (-1, 1):                     # le due pinne, viste da chi sta seduto dietro
            with ic.cosa(v * 14, 9, flip=v > 0) as s:
                s.p([(-8, 12), (-6, -12), (-3, -16), (0, -12), (4, 12)], "turchese", b=2, t=0.4), s.p([(-6, -11), (-3, -15), (-2, -4), (-6, -3)], "argento", b=1), s.p([(-6.4, -3), (-2, -4), (-1.4, 4), (-7, 4)], "rosso", b=1.4, t=0.6)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            s.e(0, 0, 17, 14, c(ASFALTO, 6), s=0), s.a(0, 0, 13, 0, 360, 1, c(PAGLIA, 12), s=0), s.e(0, 0, 10.4, 7.6, "acqua", b=2, t=0.4), [s.r(x, y, 4, 1, c(NEUTRO, 14), s=0) for x, y in ((-6, -2), (1, 1), (-3, 4))]
        with ic.cosa(1, -6, 0.7) as s:
            belair57(s, "rosso")
        with ic.cosa(0, 14) as s:             # ancora uno: la freccia che ricomincia
            s.a(0, -2, 5.6, 20, 290, 2.4, "giallo", t=0.8), s.p([(-0.6, -11), (5.4, -8), (0.4, -3.4)], "giallo", b=1, t=0.8)
    else:
        with ic.cosa(0, 0, rot=-6) as s:
            s.r(-19, -14, 38, 28, "carta", b=1.2, t=1), s.r(-17, -12, 34, 24, c(CIELO, 9), s=1), s.r(-17, 0, 34, 6, c(MARE, 8), s=0), s.r(-17, 5, 34, 7, c(PAGLIA, 12), s=0), s.e(8, -3, 5, mat=c(PAGLIA, 14), s=0), s.r(-17, 0, 34, 1, c(MARE, 11), s=0)
            palma(s, -12, 7, 15), belair57_piccola(s)
        with ic.cosa(12, -11, rot=-6) as s:   # il francobollo
            s.r(-4, -5, 8, 9, "rosso", b=1), s.r(-3, -4, 6, 7, "rosata", b=1, s=0), s.d(-1, -2, c(LUCI, 3), 2, 3)


def belair57_piccola(s):
    """La Bel Air della cartolina, grande come un'unghia."""
    s.p([(-8, 9), (-8, 4), (-4, 5), (-2, 2.4), (4, 2.4), (7, 5), (12, 6), (12, 9)], "turchese", b=1, t=0.6), s.p([(-2, 4.6), (-1, 3.2), (3.4, 3.2), (5, 4.6)], MAT["vetro"][1], s=0), s.e(-4, 9, 2, mat=NERO, s=0), s.e(8, 9, 2, mat=NERO, s=0), s.d(-4.5, 8.5, BIANCO), s.d(7.5, 8.5, BIANCO)


def trombette(s, n=4, mat="argento"):
    """Le trombe d'aspirazione in fila sul cassone. Base in y = 0."""
    s.r(-n * 4 - 2, -3, n * 8 + 4, 6, "ferro", b=1.4, t=1.6)
    for i in range(n):
        x = -n * 4 + 4 + i * 8
        s.p([(x - 2, -3), (x - 2, -8), (x - 3.6, -12), (x + 3.6, -12), (x + 2, -8), (x + 2, -3)], mat, b=1.6, t=0.4), s.e(x, -12, 3.6, 1.2, mat, b=1, t=1), s.e(x, -12, 2.2, 0.8, NERO, s=0)


def belair57_settemila(ic):
    """La lancetta oltre il rosso, e sotto le trombe che tirano il fiato."""
    with ic.cosa(0, -4) as s:
        s.e(0, 0, 13, mat="argento", b=2), s.e(0, 0, 10.6, mat="nero", b=1, t=1, s=0), s.a(0, 0, 8.4, -50, 20, 2, c(LUCI, 3), s=0)
        for i in range(8):
            u, v = giro(0, 0, 8.4, 150 + i * 30)
            s.d(u - 0.5, v - 0.5, BIANCO)
        s.l(0, 0, *giro(0, 0, 9, 8), 1.6, "rosso", s=0, t=1), s.e(0, 0, 2, mat="argento", b=1), s.t(-1.6, 5.6, "7", AMBRA)
    with ic.cosa(0, 18, 0.9) as s:
        trombette(s)


def belair57_cavallo(ic):
    """Un ferro di cavallo dentro il suo pollice, misurato col regolo."""
    with ic.cosa(0, -2) as s:
        s.a(0, -2, 9, 140, 400, 5.4, "acciaio", b=2, t=0.8), s.l(-7, 3.4, -5.4, 11, 5, "acciaio", b=2, t=0.8), s.l(7, 3.4, 5.4, 11, 5, "acciaio", b=2, t=0.8)
        for a in (170, 205, 240, 300, 335, 370):
            s.d(giro(0, -2, 9, a)[0] - 0.5, giro(0, -2, 9, a)[1] - 0.5, NERO, 1, 2)
    with ic.cosa(ombra=False) as s:
        for x0, y0, x1, y1 in ((-16, -16, -11, -16), (-16, -16, -16, -11), (16, -16, 11, -16), (16, -16, 16, -11)):
            s.l(x0, y0, x1, y1, 1.6, "giallo", t=0.8)
    with ic.cosa(0, 15) as s:                 # il regolo da un pollice
        s.r(-17, -3, 34, 6.4, "giallo", b=1.2, t=0.4), [s.r(-15 + i * 3.7, -3, 1, 4 if i % 4 == 0 else 2.4, NERO, s=0) for i in range(9)]


def belair57_ritrovata(ic):
    """La scatola di cartone, e dentro il cassone dell'iniezione."""
    ic.alone(0, -8, 13, 2)
    with ic.cosa(0, 3, 0.9) as s:             # quello che spunta
        s.r(-13, -15, 26, 12, "argento", b=2, rad=1.6), [s.r(-11 + i * 3, -14, 1, 9, MAT["argento"][1], s=0) for i in range(8)], s.r(-7, -11.4, 14, 4, "rosso", b=1, t=0.4), s.r(-5, -9.8, 10, 1, BIANCO, s=0), s.r(12, -13, 5, 6, "argento", b=1.2), s.e(17, -10, 1.6, 3, NERO, s=0)
    with ic.cosa(0, 8) as s:
        s.p([(-14, -6), (-20, -10), (-19, -13), (-12, -8)], "cuoio", b=1, t=1), s.p([(14, -6), (20, -10), (19, -13), (12, -8)], "cuoio", b=1, t=1), s.r(-14.6, -6.4, 29.2, 16, "cuoio", b=1.8, t=0.6), s.r(-3, -6.4, 6, 16, MAT["sabbia"][4], s=0), s.p([(7, 0), (12, 0), (12, 5), (7, 5)], "carta", b=1, s=0), s.t(9.9, 2.8, "?", NERO)


# ==================================================================================================== AUSTIN-HEALEY 3000 1962

def healey_quarto(ic, g):
    """L'orologio della stazione in ritardo, il cronometro col più e il meno, la Healey al palo alle sei, il gallo che non ha ancora cantato."""
    if g == 0:
        with ic.cosa(0, -2) as s:
            s.r(-1.6, -20, 3.2, 6, "ferro", b=1), s.e(0, 0, 14, mat="bosco", b=2.4), orologio_(s, 0, 0, 12, 6, 1, "bianco")
        with ic.cosa(10, 13) as s:
            s.r(-8, -5, 16, 9, "rosso", b=1.4, rad=1), s.t(0.4, -0.2, "+1", BIANCO)
    elif g == 1:
        with ic.cosa(0, 1) as s:
            s.r(-1.8, -17, 3.6, 4, "argento", b=1), s.e(0, 0, 13, mat="argento", b=2.4), s.e(0, 0, 10.4, mat="carta", b=1, t=0.8, s=0), s.metti(s.M_a(0, 0, 7, -90, 0, 5), c(LUCI, 4), s=0), s.metti(s.M_a(0, 0, 7, 180, 270, 5), c(VERDE, 10), s=0), s.l(0, 0, 0, -9, 1.4, NERO, s=0), s.e(0, 0, 1.8, mat="argento", b=1)
        with ic.cosa(ombra=False) as s:
            s.r(-20, -11, 7, 2.4, "verde", b=1, t=1), s.r(13, -11, 7, 2.4, "rosso", b=1, t=1), s.r(15.4, -13.4, 2.4, 7, "rosso", b=1, t=1)
    elif g == 2:
        sole(ic, 4, 1, 9)
        terra(ic, 11)
        with ic.cosa(-13, 12) as s:           # il palo di controllo con l'orologio
            s.r(-1, -24, 2.4, 24, "bianco", b=1), orologio_(s, 0, -22, 6.4, 6, 0, "rosso")
        with ic.cosa(4, 14, 0.82) as s:
            healey(s, pilota=True)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-26, 22), (-26, 12), (0, 5), (26, 12), (26, 22)], "rosso", b=1.4, t=-0.6), [s.l(-20 + i * 8, 11, -20 + i * 8, 24, 1, MAT["rosso"][0], s=0) for i in range(6)]
        with ic.cosa(0, -3) as s:             # il gallo addormentato, col berretto da notte
            s.l(-2, 7, -3, 11, 1.6, "arancio"), s.l(2, 7, 2, 11, 1.6, "arancio"), s.piena([(-10, 2), (-16, -6), (-14, -13), (-9, -8), (-4, -3), (3, -6), (5, -12), (11, -13), (12, -6), (9, 3), (3, 8), (-5, 7)], "carta", b=4, t=0.6), s.piena([(-14, -12), (-17, -4), (-11, 0), (-8, -4)], "bosco", b=2, t=0.8)
            s.p([(12, -10), (16, -8), (12, -7)], "giallo", b=1), s.piena([(9, -7), (12, -7), (11, -2)], "rosso", b=1), s.r(8, -10.4, 3, 1, NERO, s=0), s.piena([(4, -11), (8, -14), (13, -13), (6, -19), (-1, -17)], "blu", b=1.6, t=0.6), s.e(-1.6, -16, 1.8, mat="bianco", b=1)
        with ic.cosa(12, -14) as s:
            s.t(2, 0, "Z", BIANCO)


def healey_levetta(ic, g):
    """La levetta con la targhetta OD, la levetta alzata con la lancetta che scende, il faro nella nebbia, il telegramma sorpassato."""
    if g in (0, 1):
        with ic.cosa(-1, 1) as s:             # la piastra e l'interruttore a levetta
            s.r(-14, -15, 28, 31, "nero", b=2, rad=2, t=1.4), s.e(0, 3, 7.4, mat="argento", b=2), s.e(0, 3, 4.6, mat="acciaio", b=1.4, t=-1), s.r(-9, 11, 18, 3, "argento", b=1, s=0)
            if g == 0:
                s.l(0, 3, 0, 11, 4, "argento", t=0.4), s.e(0, 12, 3.4, mat="argento", b=2, t=0.8), scritta(s, 0, -9.5, "OD", BIANCO)
            else:
                s.l(0, 3, 0, -7, 4, "argento", t=0.4), s.e(0, -8, 3.4, mat="argento", b=2, t=0.8), s.e(-9, -10, 2, mat="verde", b=1, t=2)
        if g == 1:
            ic.alone(-10, -9, 5, 1)
            with ic.cosa(12, 10) as s:        # i giri che scendono, la strada no
                s.e(0, 0, 7.6, mat="argento", b=1.6), s.e(0, 0, 5.8, mat="nero", b=1, s=0, t=1), s.l(0, 0, *giro(0, 0, 5, 190), 1, ROSSO, s=0), s.a(0, 0, 4.4, 200, 300, 1, AMBRA, s=0), s.d(-0.5, -0.5, BIANCO)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 8, 48, 20, c(MARE, 6), s=0), s.p([(-26, 14), (-26, 1), (-12, 0), (-7, 6), (-5, 14)], "bianco", b=2, t=0.2), s.r(-26, 0, 15, 1.6, c(VERDE, 7), s=0)
        ic.alone(-14, -12, 8, 2)
        with ic.cosa(-14, 0) as s:            # il faro sulla scogliera
            s.p([(-3.4, 0), (-2.4, -11), (2.4, -11), (3.4, 0)], "bianco", b=1.2), s.r(-3, -5, 6, 3, "rosso", b=1, s=0), s.r(-2.4, -14, 5, 3, "giallo", b=1, t=1.4), s.p([(-3, -14), (0, -17), (3, -14)], "rosso", b=1)
        with ic.cosa(5, 14, 0.78) as s:
            healey(s)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:         # la nebbia
            for x, y, w in ((-2, -9, 24), (4, -5, 20), (-24, 9, 16), (2, 17, 22), (-10, 19, 14)):
                s.r(x, y, w, 2, c(NEUTRO, 12), s=0), s.r(x + 3, y + 2, w - 7, 1, c(NEUTRO, 9), s=0)
    else:
        with ic.cosa(ombra=False) as s:       # il palo del telegrafo
            s.r(-13, -20, 2.6, 34, "legno", b=1), s.r(-19, -17, 15, 2, "legno", b=1), [s.d(x, -19, "acqua", 2, 2) for x in (-18, -7)], s.curva([(-6, -18), (6, -12), (24, -16)], 1, c(ASFALTO, 11), s=0)
        with ic.cosa(6, -7, rot=-8) as s:     # il telegramma, con le ali piccole
            s.r(-9, -6, 18, 12, "giallo", b=1.2, t=0.8), s.r(-7, -4, 14, 1, NERO, s=0), s.r(-7, -1, 11, 1, NERO, s=0), s.r(-7, 2, 8, 1, NERO, s=0), s.p([(-9, -3), (-16, -7), (-14, -2), (-17, 0), (-9, 2)], "bianco", b=1.2)
        terra(ic, 12)
        with ic.cosa(2, 15, 0.86) as s:
            healey(s, "rosso", "bianco", True)
        scia(ic, ((-22, 5, 6), (-22, 9, 5)))


def healey_abingdon(ic):
    """Tre cornetti in fila sul collettore, e la fiammata blu."""
    with ic.cosa(0, 9) as s:
        s.r(-17, -2, 34, 9, "acqua", b=2, t=0.4), s.r(-17, 5, 34, 2, giu("acqua", 3), s=0), [s.d(-15 + i * 7, 1, NERO, 1, 1) for i in range(5)]
    for x in (-11, 0, 11):
        with ic.cosa(x, 4) as s:
            s.r(-4, -7, 8, 9, "ottone", b=1.6, t=0.4), s.d(-2, -4, MAT["ottone"][1], 4, 1), s.p([(-2.6, -7), (-2.6, -12), (-5, -17), (5, -17), (2.6, -12), (2.6, -7)], "argento", b=1.8, t=0.4), s.e(0, -17, 5, 1.6, "argento", b=1, t=1), s.e(0, -17, 3.4, 1, NERO, s=0)
    luccica(ic, 12, -13, 2)


def healey_bicolore(ic):
    """Un pezzo di fiancata: sopra un colore, sotto un altro, in mezzo la piega. E la cinghia di cuoio."""
    with ic.cosa(0, 0) as s:
        s.r(-18, -15, 36, 31, "acqua", b=2.4, rad=3, t=0.4)
        m = s.M_r(-18, -15, 36, 31, 3) & s.M_p([(-18, 3), (-8, 1), (0, 6), (8, 1), (18, -2), (18, 16), (-18, 16)])
        s.metti(m, "bianco", 2.4, s=0, t=0.4), s.curva([(-18, 2.6), (-8, 0.8), (0, 5.4), (8, 0.8), (18, -2.4)], 1.4, "argento", s=0, t=0.6), s.curva([(-17, -9), (-4, -11), (16, -10)], 1, MAT["acqua"][6], s=0)
        for i in range(3):                    # le feritoie
            s.r(-14 + i * 4.4, -6, 2.4, 4, NERO, s=0)
    with ic.cosa(8, 0) as s:
        s.r(-3, -17, 6, 35, "cuoio", b=1.4, t=0.6), s.r(-4.6, -5, 9.2, 8, "ottone", b=1.4), s.r(-2.6, -3, 5.2, 4, "cuoio", b=1, t=0.4), s.r(-0.4, -4, 1.4, 5, "ottone", b=1, t=1), [s.d(-0.5, y, NERO) for y in (6, 9, 12)]


def healey_fondo(ic):
    """La marmitta schiacciata, col cerotto, e il sasso che non si pente."""
    suolo(ic, 12, c(TERRA, 5), c(TERRA, 9))
    with ic.cosa(0, -3) as s:
        s.l(-20, -4, -11, -3, 3, "acciaio"), s.l(11, -2, 20, -4, 3, "acciaio"), s.piena([(-14, -7), (-4, -8), (6, -8), (14, -6), (14, 2), (7, 3), (3, -1), (-3, -0.6), (-7, 4), (-14, 2)], "argento", b=3, t=-0.4), s.curva([(-6, 2), (-2, -2), (3, -2.4), (7, 1)], 1, MAT["argento"][0], s=0), s.l(-10, -7, -10, 2, 1, MAT["argento"][1], s=0), s.l(10, -7, 10, 2, 1, MAT["argento"][1], s=0)
    with ic.cosa(-1, -8, rot=-24) as s:       # il cerotto
        s.r(-8, -2.6, 16, 5.4, "rosata", b=1.6, rad=2.4, t=0.4), s.r(-2.6, -2.6, 5.2, 5.4, "carta", b=1, s=0, t=0.6), [s.d(x, y, MAT["rosata"][2]) for x, y in ((-6, -1), (-6, 1), (5, -1), (5, 1))]
    with ic.cosa(1, 13) as s:                 # il sasso
        s.piena([(-10, 3), (-7, -5), (0, -9), (6, -6), (10, 3)], "ferro", b=3, t=1.6), s.l(-3, -5, 1, -1, 1, MAT["ferro"][1], s=0)
    with ic.cosa(ombra=False) as s:
        s.l(15, 3, 15, 11, 1, "giallo"), s.p([(13, 4), (15.5, 1), (18, 4)], "giallo", b=1), s.p([(13, 10), (15.5, 13), (18, 10)], "giallo", b=1)


# ==================================================================================================== DODGE A100 1965

def a100_quarto(ic, g):
    """Il pacco con lo spago, lo stesso pacco con le ali, il muso piatto contro il vento, mezza cabina con il fuoco dentro."""
    def pacco(s):
        s.r(-11, -9, 22, 18, "cuoio", b=2, t=0.8), s.r(-1.2, -9, 2.6, 18, "carta", b=1, s=0), s.r(-11, -1.4, 22, 2.6, "carta", b=1, s=0), s.a(-3, -11, 2.8, 0, 360, 1.6, "carta"), s.a(3, -11, 2.8, 0, 360, 1.6, "carta"), s.r(3.4, 3, 6, 4, "bianco", b=1), s.r(4.4, 4.4, 4, 1, NERO, s=0)
    if g == 0:
        with ic.cosa(0, 3) as s:
            pacco(s)
        with ic.cosa(12, -12) as s:
            orologio_(s, 0, 0, 6, 5, 0, "ottone")
    elif g == 1:
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for i in range(3):
                    s.piena([(v * 8, -2 + i * 3), (v * 16, -11 + i * 5), (v * 22, -12 + i * 6), (v * 17, -3 + i * 4), (v * 9, 3 + i * 2)], "bianco", b=1.6, t=0.6)
        with ic.cosa(0, 3, 0.8) as s:
            pacco(s)
        with ic.cosa(ombra=False) as s:       # un lampo: espressa
            s.p([(3, -20), (-4, -12), (0, -12), (-3, -6), (6, -14), (1.6, -14)], "giallo", b=1, t=1)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # il vento: arriva dritto e deve girare
            for y in (-13, -5, 3):
                s.via([(20, y), (15, y), (13, y - 3 if y < 0 else y + 3)], 1.6, "acqua", t=1.4)
        terra(ic, 13)
        with ic.cosa(-4, 15, 1.0) as s:
            a100(s)
    else:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-13, 12), (-7, 17), (-2, 13)):
                fiamma(s, x, 6, 7, h)
        terra(ic, 13)
        with ic.cosa(0, 15, 1.0) as s:        # il motore fuori dal cassone
            s.r(-17, -15, 12, 6, "rosso", b=1.4), s.r(-15, -18, 8, 3.4, "argento", b=1), s.e(-11, -19.4, 5, 2, "argento", b=1, t=0.6), a100(s, "blu")
        cuscinetti(ic, ((-18, 13, 3), (-20, 10, 2.6)), "nuvola", 2)


def a100_strada(ic, g):
    """Il primo scatolone, il tavolo con le gambe all'aria, il cassone stracarico, il palazzo legato con le corde."""
    if g == 0:
        with ic.cosa(0, 2) as s:
            scatolone(s, -14, 13, 28, 22, True), s.p([(-14, -9), (-18, -14), (-6, -14), (0, -9)], "cuoio", b=1.2, t=1.2), s.p([(14, -9), (18, -14), (6, -14), (0, -9)], "cuoio", b=1.2, t=1), s.t(8, 4, "1", c(LUCI, 2), 2)
    elif g == 1:
        with ic.cosa(0, 4) as s:              # il tavolo a gambe in su, la credenza, la pentola
            s.r(-18, 6, 36, 4, "legno", b=1.4, t=1)
            for x in (-16, -8, 6, 14):
                s.r(x, -7, 2.4, 13.4, "legno", b=1, t=0.6)
            s.r(-12, -5, 9, 11, "acqua", b=1.4, t=0.8), s.l(-7.6, -4, -7.6, 5, 1, giu("acqua"), s=0), s.d(-9, 0, "ottone"), s.d(-6.4, 0, "ottone")
            s.r(-1, -1, 13, 7, "rosso", b=2, rad=1.6, t=0.4), s.r(-3, 0, 17, 1.6, "nero", b=1, t=1), s.e(5.6, -2, 6.6, 1.8, "rosso", b=1, t=1), s.e(5.6, -4, 1.2, mat="nero", b=1, t=1)
        with ic.cosa(6, -9, rot=30) as s:     # il mestolo
            s.l(0, -8, 0, 4, 1.6, "argento"), s.e(0, 6, 3, 2.4, "argento", b=1.4)
    elif g == 2:
        terra(ic, 13)
        with ic.cosa(1, 15, 0.98) as s:
            a100(s, "giallo", 2)
        with ic.cosa(ombra=False) as s:       # giuro
            s.l(-17, -12, -13, -16, 1.6, "bianco", t=1), s.l(-19, -7, -15, -8, 1.6, "bianco", t=1)
    else:
        with ic.cosa(0, 5) as s:              # il condominio, impacchettato
            s.r(-13, -22, 26, 32, "rosata", b=2, t=0.2), s.r(-15, -24, 30, 3.4, "cuoio", b=1.2, t=0.6), s.r(5, -29, 4, 6, "rosso", b=1)
            for j in range(4):
                for i in range(4):
                    s.r(-10.6 + i * 6, -18 + j * 6, 3.6, 3.8, c(PAGLIA, 13) if (i * 3 + j) % 4 else c(MARE, 5), s=1)
            s.r(-2.6, 4, 5.4, 6, "mogano", b=1), s.l(-14, -14, 14, 5, 1.6, "sabbia", t=0.8), s.l(14, -14, -14, 5, 1.6, "sabbia", t=0.8), s.e(0, -4.4, 2.6, mat="sabbia", b=1.2, t=0.6)
        for x in (-10, 10):
            with ic.cosa(x, 17) as s:
                gomma(s, 0, 0, 4)


def a100_passo(ic):
    """Il tornante, e la A100 che si inchina."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, 26), (-26, -4), (-12, -14), (2, -8), (12, -16), (26, -8), (26, 26)], "bosco", b=2, t=0.4)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.curva([(-26, 17), (0, 16), (16, 12), (15, 3), (2, 0), (-10, -5)], 7, c(ASFALTO, 6), s=0), s.curva([(-26, 17), (0, 16), (16, 12), (15, 3), (2, 0), (-10, -5)], 1, c(PAGLIA, 12), s=0)
    with ic.cosa(-3, 14, 0.86, rot=11) as s:
        a100(s)
    with ic.cosa(ombra=False) as s:
        s.l(17, -2, 19, 3, 1.4, "bianco", t=1), s.l(13, -5, 16, -8, 1.4, "bianco", t=1)


def a100_uscita(ic):
    """Due sedili, e in mezzo il coperchio aperto con il fuoco."""
    with ic.cosa(ombra=False) as s:
        fiamma(s, -3, 5, 8, 18), fiamma(s, 4, 5, 8, 22), fiamma(s, 0, 5, 7, 14)
    for v in (-1, 1):                         # i sedili
        with ic.cosa(v * 13, 0) as s:
            s.r(-5.6, -13, 11.2, 19, "turchese", b=2.4, rad=3), s.r(-6, 4, 12, 9, "turchese", b=2.4, rad=2.4, t=0.8), [s.l(-2.4 + i * 2.4, -10, -2.4 + i * 2.4, 3, 1, MAT["turchese"][1], s=0) for i in range(3)], s.r(-4, 12.6, 8, 2.4, "nero", b=1)
    with ic.cosa(0, 7) as s:                  # il V8 a metà, sotto il coperchio
        s.r(-7, 0, 14, 10, "nero", b=1.6, t=1.6), s.r(-5.4, -4, 10.8, 5, "rosso", b=1.4), s.e(0, -5, 5, 2, "argento", b=1.2, t=0.6)
    with ic.cosa(0, -15, rot=-7) as s:
        s.r(-8, -2.4, 16, 5, "nero", b=1.6, rad=1.6, t=2), s.r(-2, 1.4, 4, 1.6, "argento", b=1)


def a100_vernice(ic):
    """La tastiera, e il pennello che ci suona sopra."""
    with ic.cosa(0, 5) as s:
        s.r(-18, -7, 36, 17, "mogano", b=2, t=1), s.r(-16, -4, 32, 12, c(NEUTRO, 14), s=1)
        for i in range(8):
            s.r(-16 + i * 4, -4, 1, 12, c(NEUTRO, 8), s=0)
            if i % 7 not in (2, 6) and i < 7:
                s.r(-13 + i * 4, -4, 2.4, 7, NERO, s=0)
        for x, m in ((-15, "rosso"), (-3, "giallo"), (9, "turchese")):         # tre tasti già verniciati
            s.r(x, 4, 3, 4, m, b=1, s=0, t=0.6)
    with ic.cosa(6, -7, rot=30) as s:         # il pennello piatto
        s.r(-2, -13, 4, 11, "legno", b=1.4, t=1), s.r(-4.4, -3, 8.8, 4, "argento", b=1.2), s.p([(-4.4, 1), (4.4, 1), (3.6, 8), (-3.6, 8)], "sabbia", b=1), s.p([(-4, 5), (4, 5), (3.6, 9), (0, 11), (-3.6, 9)], "rosso", b=1.2, t=0.6)
    nota_(ic, -11, -11, "giallo", True)


# ==================================================================================================== PONTIAC GTO JUDGE 1969

STRISCE = ("giallo", "nero", "rosso")


def judge_quarto(ic, g):
    """Le tre strisce che finiscono a virgola, la leva a T in quarta, le due bocche sul cofano, il martello del giudice sul tocco con la Judge sotto."""
    if g == 0:
        with ic.cosa(0, 0) as s:
            s.r(-18, -14, 36, 28, "arancio", b=2.4, rad=3, t=0.4)
            for i, m in enumerate(STRISCE):
                s.curva([(15, -8 + i * 4), (4, -8.4 + i * 4), (-6, -5 + i * 4), (-15, 1 + i * 3.4)], 3.6 - i * 0.2, m, s=0, t=0.6)
        luccica(ic, 13, -11, 2)
    elif g == 1:
        with ic.cosa(0, 7) as s:              # lo schema, inciso
            s.r(-16, -4, 32, 14, "legno", b=2, rad=2, t=0.6), s.via([(-7, -1), (-7, 7)], 1.4, c(NEUTRO, 14), s=0), s.via([(0, -1), (0, 7)], 1.4, c(NEUTRO, 14), s=0), s.l(-7, 3, 0, 3, 1.4, c(NEUTRO, 14), s=0), s.t(8, 3, "4", AMBRA, 2)
        with ic.cosa(0, 6, rot=8) as s:       # la leva a T
            s.l(0, 0, 0, -14, 3, "argento", t=0.4), s.r(-9, -20, 18, 6, "argento", b=2.4, rad=2.6, t=0.4), s.r(-7, -18.4, 14, 1, BIANCO, s=0), s.e(0, 0, 4, 2, "nero", b=1.2, t=1.6)
        with ic.cosa(ombra=False) as s:
            s.l(17, -16, 17, -5, 2, "giallo", t=0.8), s.p([(13.4, -6), (17, 0), (20.6, -6)], "giallo", b=1, t=0.8)
    elif g == 2:
        with ic.cosa(0, 3) as s:              # il cofano visto da davanti, con le due prese aperte
            s.p([(-13, -7), (-10, -17), (10, -17), (13, -7)], "arancio", b=1.6, t=0.2), s.p([(-11.4, -7.6), (-8.8, -15.4), (8.8, -15.4), (11.4, -7.6)], "vetro", b=1, t=-0.6), s.l(-5, -9, -1, -14.6, 1, MAT["vetro"][5], s=0)
            s.p([(-18, 13), (-14, -8), (14, -8), (18, 13)], "arancio", b=2.4, t=0.4), s.l(0, -7, 0, 12, 1, giu("arancio", 3), s=0)
            for v in (-1, 1):
                s.p([(v * 3, 7), (v * 4, -2), (v * 10, -2), (v * 13, 7)], "arancio", b=1.8, t=1), s.p([(v * 4, 6), (v * 4.6, 1.4), (v * 9.6, 1.4), (v * 11.6, 6)], NERO, s=0)
        with ic.cosa(ombra=False) as s:       # l'aria che entra
            for v in (-1, 1):
                s.curva([(v * 9, 19), (v * 8, 14), (v * 7.6, 9)], 1.8, "acqua", t=1.6), s.p([(v * 7.6 - 3, 9.6), (v * 7.6, 5), (v * 7.6 + 3, 9.6)], "acqua", b=1, t=1.6)
    else:
        with ic.cosa(ombra=False) as s:
            s.p(stellato(0, -5, 16, 9, 12), "oro", b=2)
        with ic.cosa(-1, -7, 0.84, rot=-30) as s:
            martelletto(s)
        terra(ic, 13)
        with ic.cosa(0, 16, 0.9) as s:
            judge(s)
        cuscinetti(ic, ((-18, 14, 3), (-20, 10, 2.4)), "nuvola", 2)


def judge_costa(ic, g):
    """La scritta della stazione, l'antenna sulla costa di notte, la lettera senza firma, il monoscopio coi colori."""
    if g == 0:
        with ic.cosa(0, 1) as s:              # la radiolina
            s.l(10, -10, 17, -20, 1.4, "argento"), s.r(-17, -10, 34, 23, "rosso", b=2.4, rad=3), s.e(-7, 2, 8, mat="argento", b=1.4), s.e(-7, 2, 6.4, mat="nero", b=1, s=0, t=1)
            for x in range(-12, 0, 3):
                for y in range(-3, 8, 3):
                    s.d(x, y, c(CROMO, 9))
            s.r(3, -7, 11, 6, c(PAGLIA, 13), s=1), s.r(8, -7, 1, 6, c(LUCI, 3), s=0), s.e(8.6, 6, 4, mat="argento", b=1.6), s.d(8, 3, NERO, 1, 2)
        nota_(ic, -11, -14, "giallo", True)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 8, 48, 20, c(MARE, 3), s=0), [s.r(x, y, 5, 1, c(MARE, 8), s=0) for x, y in ((-18, 10), (-6, 13), (8, 11))]
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-2, 14), (4, 5), (14, 2), (26, 3), (26, 14)], "bosco", b=1.6)
        with ic.cosa(6, 5) as s:              # l'antenna
            s.via([(-4, 0), (0, -20), (4, 0)], 1.6, "rosso", t=0.6), [s.l(-3.4 + i * 0.8, -3 - i * 4, 3.4 - i * 0.8, -3 - i * 4, 1, "bianco", s=0) for i in range(4)], s.l(0, -20, 0, -22, 1, "argento")
        ic.alone(6, -16, 4, 2)
        with ic.cosa(ombra=False) as s:
            for q in (5, 9, 13):
                s.a(6, -16, q, 145, 215, 1.4, "giallo", t=0.8)
            s.a(6, -16, 5, -35, 35, 1.4, "giallo", t=0.8), s.a(6, -16, 9, -35, 35, 1.4, "giallo", t=0.8)
        with ic.cosa(-7, 17, 0.66) as s:
            judge(s)
    elif g == 2:
        with ic.cosa(0, -2, rot=5) as s:      # il foglio: tre righe, un cuore, e la firma che manca
            s.r(-13, -15, 26, 31, "carta", b=1.4, t=0.8), [s.r(-9, -10 + i * 4, 18 - i * 3, 1, c(MARE, 7), s=0) for i in range(4)], s.piena([(0, 8.4), (-4.4, 4), (-4, 1), (-2, 0.6), (0, 2.4), (2, 0.6), (4, 1), (4.4, 4)], "rosso", b=1.6, t=0.6), s.r(1, 12, 9, 1, NERO, s=0)
        with ic.cosa(11, 9, rot=28) as s:     # la penna
            s.r(-1.8, -14, 3.6, 16, "nero", b=1.2, t=1.6), s.r(-1.8, -4, 3.6, 2, "oro", b=1), s.p([(-1.8, 2), (1.8, 2), (0, 7)], "oro", b=1), s.r(1, -13, 1.2, 7, "oro", b=1)
        with ic.cosa(-12, 11) as s:
            s.t(0, 0, "?", ROSSO, 2)
    else:
        with ic.cosa(0, 0) as s:              # il televisore col monoscopio
            s.r(-18, -13, 36, 27, "legno", b=2, rad=2.4, t=0.6), s.r(-15, -10.6, 24, 21, "nero", b=1.6, rad=3, t=1)
            m = s.M_r(-13.6, -9.4, 21.4, 18.6, 3)
            for i, q in enumerate((c(NEUTRO, 13), c(PAGLIA, 12), c(MARE, 12), c(VERDE, 10), c(CIELO, 6), c(LUCI, 3), c(MARE, 5))):
                s.metti(m & (s.U >= -13.6 + i * 3.06) & (s.U < -13.6 + (i + 1) * 3.06), q, s=0)
            s.metti(m & (s.V > 4), c(ASFALTO, 4), s=0), s.e(-3, -0.6, 5, mat=c(ASFALTO, 3), s=0), s.a(-3, -0.6, 4, 0, 360, 1, BIANCO, s=0), s.l(-7, -0.6, 1, -0.6, 1, BIANCO, s=0), s.l(-3, -4.6, -3, 3.4, 1, BIANCO, s=0)
            s.e(13.6, -6, 2.4, mat="argento", b=1.2), s.e(13.6, 0, 2.4, mat="argento", b=1.2), [s.r(11.4, 5 + i * 2, 4.4, 1, NERO, s=0) for i in range(3)], s.l(-12, 14, -14, 18, 2, "legno"), s.l(12, 14, 14, 18, 2, "legno")
        with ic.cosa(0, -13) as s:
            s.l(0, 0, -8, -7, 1, "argento"), s.l(0, 0, 8, -7, 1, "argento"), s.e(0, 0, 3, 1.6, "nero", b=1, t=1)


def judge_banco(ic):
    """La vasca nera con l'anello di spugna attorno al quadricorpo, e la lancetta a fondo scala."""
    with ic.cosa(-2, 4) as s:
        s.piena([(-17, 3), (-14, -8), (0, -11), (14, -8), (17, 3), (12, 11), (-12, 11)], "nero", b=3, t=1.4), s.e(0, -1, 13, 8, "grigio", b=2.4, t=-1), s.e(0, -1, 9.6, 5.6, "nero", b=1.4), s.r(-5, -5, 10, 8, "ottone", b=1.4, t=0.4)
        for x in (-2.4, 2.4):
            for y in (-3, 1):
                s.e(x, y, 1.7, 1.4, NERO, s=0)
        s.r(-6, -1.4, 12, 1, "argento", s=0)
    with ic.cosa(11, -10) as s:
        s.e(0, 0, 8, mat="argento", b=1.6), s.e(0, 0, 6.2, mat="carta", b=1, s=0, t=0.6), s.a(0, 0, 5, -30, 40, 1.4, c(LUCI, 3), s=0), [s.d(giro(0, 0, 5, a)[0] - 0.5, giro(0, 0, 5, a)[1] - 0.5, NERO) for a in (140, 180, 220, 260, 300)], s.l(0, 0, *giro(0, 0, 5.6, 36), 1, ROSSO, s=0), s.d(-0.5, -0.5, NERO)


def judge_vernice(ic):
    """Il barattolo d'arancio, e tre pennelli per le tre strisce."""
    for a, m, x in ((-26, "giallo", -7), (0, "rosso", 0), (26, "nero", 7)):
        with ic.cosa(x, -3, rot=a) as s:
            s.r(-1.6, -4, 3.2, 12, "legno", b=1.2, t=1), s.r(-2.6, -7, 5.2, 4, "argento", b=1), s.p([(-2.6, -7), (2.6, -7), (2.4, -13), (0, -16), (-2.4, -13)], m, b=1.4, t=0.8 if m != "nero" else 1.8)
    with ic.cosa(0, 8) as s:
        s.a(0, -4, 11.4, 0, 180, 1.4, "argento"), s.r(-11, -6, 22, 16, "argento", b=2.4), s.r(-11, -2.4, 22, 9, "arancio", b=2.4, s=0, t=0.6), s.e(0, -6, 11, 3, "argento", b=1.2, t=0.4), s.e(0, -6, 9, 2, "arancio", b=1, s=0, t=0.8), s.p([(4, -5), (8, -5.6), (8, 1), (6, 3), (4.6, 0)], "arancio", b=1.2, t=1.2)
        for i, m in enumerate((c(PAGLIA, 13), NERO, c(LUCI, 2))):
            s.r(-8, 0 + i * 1.6, 10 - i * 2, 1, m, s=0)


def judge_nylon(ic):
    """La corona della camma, di nylon bianco, con tre denti che non ci sono più."""
    with ic.cosa(-2, 0) as s:
        for i in range(16):
            if i not in (12, 13, 14):
                a = i * 22.5
                s.l(*giro(0, 0, 11, a), *giro(0, 0, 15.6, a), 3.4, "bianco", b=1.4)
        s.e(0, 0, 12.4, mat="bianco", b=2.4, t=0.2), s.e(0, 0, 8.6, mat="acciaio", b=1.6), s.e(0, 0, 3, mat=NERO, s=0), [s.e(*giro(0, 0, 5.8, a), 1.3, mat=NERO, s=0) for a in (30, 150, 270)]
        for a in (270, 292.5, 315):           # dove si sono spezzati
            u, v = giro(0, 0, 12, a)
            s.d(u - 1, v - 0.5, c(PAGLIA, 9), 2, 1)
    with ic.cosa(ombra=False) as s:
        for x, y, a in ((12, -12, 20), (16, -4, 70), (6, -17, -20)):
            s.l(*giro(x, y, 2, a), *giro(x, y, 2, a + 180), 3, "bianco", b=1.2, t=0.4)
    with ic.cosa(ombra=False) as s:           # la catena, che gira a vuoto
        for i in range(7):
            s.e(-16 + i * 5, 17 - abs(i - 3) * 0.8, 2.2, 1.5, "ferro", b=1, t=1.4), s.d(-16.5 + i * 5, 16.5 - abs(i - 3) * 0.8, NERO)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("rusty", "preston", "deke", "nora", "tiny", "clay",
           "tbucket_quarto", "tbucket_vento", "tbucket_banco", "tbucket_ottoni", "tbucket_libretti", "packard_strada", "packard_quarto", "packard_banco", "packard_stile", "packard_difetti",
           "belair57_quarto", "belair57_costa", "belair57_settemila", "belair57_cavallo", "belair57_ritrovata", "healey_quarto", "healey_levetta", "healey_abingdon", "healey_bicolore",
           "healey_fondo", "a100_quarto", "a100_strada", "a100_passo", "a100_uscita", "a100_vernice", "judge_quarto", "judge_costa", "judge_banco", "judge_vernice", "judge_nylon")
