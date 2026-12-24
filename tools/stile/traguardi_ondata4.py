#!/usr/bin/env python3
"""Le icone degli obiettivi della quarta ondata: sei rivali (Jeb, Tom, Juan, Phyllis, Patty, Sarge) e sei auto (Ford De Luxe '40, Dodge Custom Royal Lancer '55, Thunderbird '61, Plymouth Savoy '62,
Oldsmobile 4-4-2 '66, Corvette '68).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche, e gli strumenti di traguardi.py e delle ondate prima. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CIPRESSO, CORALLO, CREMA, CROMO, LUCI, MARE, MAT, NERO, NUVOLE, PAGLIA, ROSSO, TERRA, VERDE, VERDE_VIVO, alloro, bandiera, c, corona,
                       corvette, fiamma, ford32, freccia, giro, gto, luccica, morbida, scacchi, stellato, terra)
from traguardi_ondata2 import giu, gomma, scia
from traguardi_ondata3 import LETTERE, polara, quadricorpo, tbird

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"deluxe_km": ("prato", "alba", "notte", "alba"), "deluxe_cavalli": ("marche", "marche", "ovale", "fuoco"), "lancer_colori": ("salotto", "marche", "alba", "salotto"),
                              "lancer_quarto": ("prato", "prato", "ovale", "fuoco"), "bird_salotto": ("salotto", "salotto", "salotto", "alba"), "bird_decollo": ("notte", "alba", "alba", "notte"),
                              "savoy_quarto": ("alba", "marche", "ovale", "notte"), "savoy_vinte": ("alba", "prato", "salotto", "notte"), "olds_km": ("marche", "marche", "ovale", "marche"),
                              "olds_passo": ("prato", "marche", "alba", "notte"), "squalo_velocita": ("mare", "mare", "mare", "notte"), "squalo_quarto": ("alba", "notte", "marche", "fuoco")}.items() for g, q in enumerate(v)}

LETTERE = {**LETTERE, "X": "#.# #.# .#. #.# #.#".split(), "Y": "#.# #.# .#. .#. .#.".split(), "W": "#...# #...# #.#.# ##.## #...#".split(), "J": "..# ..# ..# #.# ###".split()}


def scritta(s, x, y, testo, col=AVORIO):
    """x, y è il centro; lettere 3 × 5."""
    g = [LETTERE[v] for v in testo]
    u = x - (sum(len(q[0]) + 1 for q in g) - 1) / 2
    for q in g:
        s.mappa(round(u), y - 2.5, q, {"#": col})
        u += len(q[0]) + 1


# ==================================================================================================== I RIVALI

def damigiana(s, tappo=True):
    """L'orcio di gres: mezzo bianco e mezzo bruno, tre X e l'anello per il pollice. La base è in y = 12."""
    s.a(5.6, -5.4, 3.2, 230, 80, 2, "mogano")
    s.piena([(-9, 12), (-10, 3), (-8, -3), (-3.4, -6), (3.4, -6), (8, -3), (10, 3), (9, 12)], "bianco", b=5), s.metti(s.M_p(morbida([(-9, 12), (-10, 3), (-8, -3), (-3.4, -6), (3.4, -6), (8, -3), (10, 3), (9, 12)], True)) & (s.V < 0), "mogano", 4, s=0, t=0.8)
    s.r(-3, -10, 6, 5, "mogano", b=2, t=0.8), s.r(-4, -10.6, 8, 2, "mogano", b=1, t=1.4)
    if tappo:
        s.r(-2.2, -14, 4.4, 4, "legno", b=1.2, t=1)
    scritta(s, 0, 6, "XXX", NERO)


def jeb(ic, g):
    """La ditta di famiglia: il vasetto, l'orcio che salta, il giro di notte senza fari, la botte buona."""
    if g == 0:
        with ic.cosa(0, 2) as s:              # il barattolo di vetro, pieno a metà
            s.r(-8, -11, 16, 24, "vetro", b=3, rad=3, t=0.6), s.r(-6.6, -1, 13.2, 12.4, "acqua", b=2, rad=2, t=1, s=0), s.r(-6.6, -1, 13.2, 1, BIANCO, s=0), s.r(-7, -15, 14, 5, "argento", b=1.4)
            for x in (-5, -2.4, 0.2, 2.8, 5.4):
                s.r(x - 0.4, -14, 1, 3.4, MAT["argento"][1], s=0)
            s.r(-5.4, -7.6, 1.6, 15, BIANCO, s=0), s.r(3.6, 8, 2, 2, BIANCO, s=0)
        for x, y in ((3, 4), (0, 8), (4, 0)):
            ic.pixel(x, y, BIANCO)
    elif g == 1:
        with ic.cosa(-2, 4) as s:
            damigiana(s, False)
        with ic.cosa(-2, 4, ombra=False) as s:         # lo spruzzo e il tappo in volo
            s.piena([(-2, -11), (-6, -17), (-3, -16), (-1, -21), (1.4, -16), (5, -18), (2, -11)], "acqua", b=2, t=1.4), s.d(-8, -16, BIANCO), s.d(6, -14, BIANCO), s.d(4, -21, ACQUA, 2, 2)
        with ic.cosa(12, -12, rot=38) as s:
            s.r(-2.6, -3, 5.4, 6, "legno", b=1.4, t=1.2), s.r(-2.6, -0.4, 5.4, 1, MAT["legno"][1], s=0)
        for x, y, w in ((8, -7, 2), (9, -4, 2), (5, -10, 1)):
            for i in range(w):
                ic.pixel(x + i, y - i, AVORIO)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.e(-9, -11, 5.6, mat="osso", b=3), s.e(-6.6, -12, 5, mat=c(CIELO, 0), s=0)
            for i, x in enumerate((-17, -11, -3, 5, 12, 18)):
                h = (17, 12, 15, 18, 13, 16)[i]
                for k in range(3):
                    s.p([(x, 6 - h + k * h / 4), (x + 3 + k * 1.2, 6 - h + (k + 1.7) * h / 4), (x - 3 - k * 1.2, 6 - h + (k + 1.7) * h / 4)], "petrolio", b=1, t=-1.4 + 0.5 * (i % 2))
        terra(ic, 8)
        with ic.cosa(0, 12, 0.78) as s:
            deluxe(s, "nero", spenta=True)
        for x in (-19, 19):
            ic.pixel(x, 4, AMBRA), ic.pixel(x + 2 * (-1 if x > 0 else 1), 4, AMBRA)          # qualcuno guarda dal bosco
    else:
        with ic.cosa(0, 2) as s:              # la botte di quercia, sul suo cavalletto
            s.p([(-15, 14), (-11, 8), (11, 8), (15, 14)], "mogano", b=1.4), s.e(0, -1, 13.4, mat="legno", b=4, t=0.6)
            for x in (-8, -4, 0, 4, 8):
                s.metti(s.M_r(x - 0.5, -13, 1, 24) & s.M_e(0, -1, 11), MAT["legno"][1], s=0)
            s.a(0, -1, 12.6, 0, 360, 2, "acciaio", s=0), s.r(-7.6, -5.6, 15.2, 9, "carta", b=1), scritta(s, 0, -1, "XXX", c(LUCI, 2))
            s.r(-1.4, 7, 3, 4, "ottone", b=1), s.r(-3, 6, 6, 1.6, "ottone", b=1)
        with ic.cosa(0, 1) as s:
            alloro(s, 0, 0, 17, "platino")


def ombrello(s, mat="rosso", mat2="bianco", manico=True):
    """Aperto, a spicchi. La punta in alto, il centro dell'arco in y = 0."""
    if manico:
        s.r(-0.8, -2, 1.8, 15, "legno", b=1), s.a(2.8, 12.6, 2.8, 0, 180, 1.8, "legno")
    m = s.M_e(0, 0, 16, 13) & (s.V < 0.4) & ~(s.M_e(-10.6, 1.6, 5.2, 3) | s.M_e(0, 1.6, 5.2, 3) | s.M_e(10.6, 1.6, 5.2, 3))
    s.metti(m, mat, 6)
    s.metti(m & (np.abs(s.U) < np.sqrt(np.clip(1 - (s.V / 13) ** 2, 0, 1)) * 5.4), mat2, 4, s=1), s.r(-0.8, -15, 1.6, 3, "ottone", b=1)


def tom(ic, g):
    """Porta a porta: il campanello, la polizza, l'ombrello sotto la grandine, e il giorno in cui serve davvero."""
    if g == 0:
        with ic.cosa(-5, 2) as s:             # la porta, con la fessura delle lettere
            s.r(-11, -18, 21, 34, "bianco", b=1.4), s.r(-9, -16, 17, 32, "petrolio", b=1.6), s.r(-6.6, -13.6, 12, 9, "giallo", b=1, t=1), s.r(-1, -13.6, 1, 9, BIANCO, s=0), s.r(-6.6, -9.4, 12, 1, BIANCO, s=0), s.r(-5, 3, 9, 2.4, "ottone", b=1), s.e(5.6, 0, 1.6, mat="ottone")
        with ic.cosa(12, -3) as s:
            s.r(-3.4, -6, 6.8, 11, "ottone", b=1.4, rad=1.4), s.e(0, -1, 2.2, mat="rosso", b=1.4)
        with ic.cosa(13, 6, rot=-28) as s:    # il dito
            s.r(-2, -6, 4.2, 8, "pelle", b=2, rad=2), s.r(-5, 0, 10, 7, "pelle", b=2.4, rad=2), s.r(-5.6, 6, 11.4, 5, "bianco", b=1), s.r(-6, 9, 12.4, 7, "cuoio", b=1.4)
        for a in (-60, -25, 10):
            x, y = giro(12, -4, 8.4, a)
            ic.pixel(x, y, AMBRA), ic.pixel(*giro(12, -4, 9.6, a), AMBRA)
    elif g == 1:
        with ic.cosa(-2, 1, rot=-6) as s:     # la polizza: tutto quello che non copre è scritto piccolo
            s.r(-12, -16, 24, 31, "carta", b=1), s.r(-9, -13, 18, 4, "blu", b=1), s.d(-3, -12, BIANCO, 6, 1)
            for i in range(6):
                s.r(-9, -6.6 + i * 2.2, 17 - (i * 5) % 7, 1, c(ASFALTO, 9), s=0)
            s.r(-9, 11, 14, 1, NERO, s=0), s.curva([(-8, 10), (-6, 6), (-4, 10), (-2, 7), (0, 10), (3, 8.4)], 1, c(MARE, 6), s=0), s.e(8, 9, 3.4, mat="rosso", b=1.4), s.p([(6, 11), (7.4, 11), (6.4, 15), (4.6, 14)], "rosso", b=1)
        with ic.cosa(9, 1, rot=34) as s:
            s.p([(-1, 8), (1, 8), (0, 12)], "ottone", b=1), s.r(-1.8, -9, 3.8, 17, "granata", b=1.4), s.r(-1.8, -2, 3.8, 1.4, "ottone", b=1), s.r(1, -10, 1, 7, "ottone", b=0)
    elif g == 2:
        with ic.cosa(0, 3) as s:
            ombrello(s, "blu", "giallo")
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # grandine come palle da baseball
            for x, y, q in ((-14, -14, 2.4), (-4, -17, 2), (7, -14, 2.8), (15, -9, 2), (-17, -4, 1.8), (13, -17, 1.6)):
                s.e(x, y, q, mat="bianco", b=1.6, t=0.6)
        for x, y in ((-14, -9), (-13, -8), (9, -10), (10, -9)):
            ic.pixel(x, y, BIANCO)
    else:
        terra(ic, 12)
        with ic.cosa(-1, 13, 0.92) as s:      # il muso piegato intorno a niente
            lancer(s, "rosa", "bianco"), s.p([(13, -13), (18, -16), (22, -10), (17, -11), (20, -6), (14, -8)], "rosa", b=1.2, t=1), s.via([(12, -12), (15, -9), (13, -6)], 1, NERO, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(15, -3, 3), (17, -7, 3.6), (13, -8, 2.6)], "nuvola", b=3)
        with ic.cosa(-6, -4, 0.72, rot=-14) as s:
            ombrello(s, "rosso", "bianco")
        with ic.cosa(12, -13) as s:           # l'assegno, il giorno dopo
            s.r(-8, -4, 15, 8, "verde", b=1, t=0.6), s.r(-7, -3, 13, 6, MAT["verde"][5], s=0), s.t(-0.4, 0.4, "$", MAT["verde"][0]), s.d(-6, 1, MAT["verde"][0], 2, 1), s.d(3, 1, MAT["verde"][0], 2, 1)


def rombi(s, x, y, w, h, mat="rosso", q=6.0):
    """La trapunta: rombi gonfi, un bottone a ogni incrocio."""
    u, v = np.mod(s.U - x + s.V - y, q) / q - 0.5, np.mod(s.U - x - s.V + y, q) / q - 0.5
    m = s.M_r(x, y, w, h, 2)
    s.metti(m, mat, 2.4)
    s.metti(m & (u * u + v * v < 0.09) & (u - v * 0.0 < 0.1), MAT[mat][5], s=0), s.metti(m & ((np.abs(u) > 0.42) | (np.abs(v) > 0.42)), MAT[mat][1], s=0)
    n = int(max(w, h) / q * 2) + 2
    for i in range(n):
        for j in range(n):
            if (i + j) % 2 == 1:
                a, b = x + i * q / 2, y + j * q / 2
                if x + 1.4 < a < x + w - 1.4 and y + 1.4 < b < y + h - 1.4:
                    s.d(a - 0.5, b - 0.5, AMBRA)


def poltrona(s, mat="rosso"):
    """Un sedile intero di tre quarti: schienale, seduta, il cordoncino chiaro. Base in y = 13."""
    s.piena([(-9, 4), (-10, -8), (-7, -14), (0, -15.4), (7, -14), (10, -8), (9, 4)], mat, b=3), rombi(s, -6.6, -12, 13.2, 14, mat, 5)
    s.piena([(-12, 6), (-10, 2), (0, 1), (10, 2), (12, 6), (11, 11), (0, 12.4), (-11, 11)], mat, b=3, t=0.6), s.via([(-11, 9), (0, 10.4), (11, 9)], 1, "bianco", s=0), s.r(-9, 11.4, 3, 3, "ferro", b=1, t=1), s.r(6, 11.4, 3, 3, "ferro", b=1, t=1)


def juan(ic, g):
    """La bottega: l'ago, la macchina da cucire, il pannello trapuntato, la poltrona finita con il metro ancora addosso."""
    if g == 0:
        with ic.cosa(2, 9) as s:              # due pezzi di stoffa tenuti dal filo
            s.p([(-20, -2), (-1, -5), (0, 8), (-20, 10)], "salvia", b=1.4), s.p([(1, -5), (18, -2), (18, 10), (1, 8)], "rosa", b=1.4)
            for i in range(4):
                s.l(-3.4, -3 + i * 3, 3.4, -4.6 + i * 3, 1.2, "giallo", s=1)
        with ic.cosa(1, -5, rot=40) as s:
            s.p([(-1.6, -14), (1.6, -14), (1.4, -6), (0.2, 12), (-0.2, 12), (-1.4, -6)], "argento", b=1, t=0.8), s.r(-0.5, -12.6, 1, 4, NERO, s=0)
        with ic.cosa(ombra=False) as s:
            s.curva([(10, -15), (3, -17), (-6, -13), (-13, -8), (-11, -2), (-4, -4), (-2, 4)], 1.2, "giallo", t=0.6)
    elif g == 1:
        with ic.cosa(0, 5) as s:              # la macchina, nera con i filetti d'oro
            s.r(-18, 7, 36, 5, "legno", b=1.4, t=0.8), s.r(-15, 3, 31, 5, "nero", b=1.4, t=0.6), s.r(8, -11, 7, 15, "nero", b=1.8, t=0.6), s.piena([(-13, -13), (12, -14), (15, -10), (13, -6), (-4, -6), (-6, 0), (-12, 0), (-14, -7)], "nero", b=2.4, t=0.8)
            s.via([(-10, -10), (11, -11)], 1, "oro", s=0), s.via([(-13, 5), (14, 5)], 1, "oro", s=0), s.r(-9.6, 0, 1.4, 4, "argento", b=0), s.r(-11.6, 2.4, 5, 1.2, "argento", b=0)
            s.e(17, -9, 4.4, mat="argento", b=1.6), s.e(17, -9, 2, mat="nero", b=1), s.r(2, -19, 5, 6, "rosso", b=1.4), s.r(1, -20, 7, 1.6, "legno", b=1, t=1), s.r(1, -14, 7, 1.4, "legno", b=1, t=1), s.via([(2, -17), (-9, -14), (-9, -2)], 1, CORALLO, s=0)
        with ic.cosa(-9, 9) as s:
            s.p([(-9, 0), (6, -1.4), (8, 3), (-10, 5)], "turchese", b=1)
            for i in range(4):
                s.d(-7 + i * 3, 1.4, BIANCO, 2, 1)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            rombi(s, -15, -16, 30, 31, "rosso", 7.5), s.via([(-15, -14), (-15, 13)], 1, "oro", s=0), s.via([(14.6, -14), (14.6, 13)], 1, "oro", s=0)
        with ic.cosa(9, 9, rot=-34) as s:     # il martelletto da tappezziere
            s.r(-1.2, -4, 2.6, 17, "legno", b=1.2, t=1), s.r(-7, -8, 14, 4.6, "acciaio", b=1.4, t=0.6), s.r(-8, -8.6, 2.4, 5.8, "argento", b=1)
    else:
        with ic.cosa(0, 2) as s:
            poltrona(s, "rosso")
        with ic.cosa(0, 2) as s:              # il metro, di traverso
            p = [(-13, -8), (-6, -4), (0, -7), (8, -3), (13, 4), (12, 12)]
            s.curva(p, 3.8, "giallo", t=0.6)
            q = morbida(p)
            for i in range(2, len(q) - 2, 3):
                s.d(q[i][0], q[i][1] - 1.4, NERO, 1, 2)
        with ic.cosa(0, -14) as s:
            corona(s, 0, 3, 12, 8)


def libro(s, mat="rosso", x=0, y=0, w=20, h=26, costola="oro"):
    """Un libro chiuso, di fronte, con le pagine sotto e di lato."""
    s.r(x - w / 2 + 2, y - h / 2 + 1.6, w, h, "carta", b=1), s.r(x - w / 2, y - h / 2, w, h, mat, b=1.6, rad=1), s.r(x - w / 2, y - h / 2, 3.4, h, mat, b=1, t=-1, s=0), s.r(x - w / 2 + 3.4, y - h / 2, 1, h, MAT[mat][1], s=0)
    s.via([(x - w / 2 + 6, y - h / 2 + 2.4), (x + w / 2 - 2.6, y - h / 2 + 2.4), (x + w / 2 - 2.6, y + h / 2 - 2.8), (x - w / 2 + 6, y + h / 2 - 2.8), (x - w / 2 + 6, y - h / 2 + 2.4)], 1, costola, s=0)


def phyllis(ic, g):
    """La biblioteca: il cassetto delle schede, il dito sulle labbra, il timbro rosso, il volume che non si presta."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            for i, (h, m) in enumerate(((17, "carta"), (15, "carta"), (13, "bianco"))):          # le schede
                s.r(-12 + i, -h + i * 2, 24 - i * 2, 16, m, b=1, t=0.4 * i)
            s.r(-2, -19, 8, 3, "rosso", b=1), s.r(-8, -8, 16, 1, c(MARE, 6), s=0), s.r(-8, -5.6, 11, 1, c(ASFALTO, 9), s=0), s.r(-8, -3.4, 13, 1, c(ASFALTO, 9), s=0)
            s.r(-15, -1, 30, 14, "legno", b=1.8, t=0.8), s.r(-10, 0, 20, 9, "ottone", b=1), s.r(-8.6, 1.2, 17.2, 6.8, MAT["carta"][5], s=0), scritta(s, 0, 4.6, "VIN", NERO), s.a(0, 10, 2.6, 0, 180, 1.4, "ottone")
    elif g == 1:
        with ic.cosa(0, 0) as s:              # la bocca chiusa e l'indice davanti
            s.piena([(-17, -2), (-9, -8), (-3, -9.6), (0, -8), (3, -9.6), (9, -8), (17, -2), (8, 5), (0, 6.4), (-8, 5)], "rosso", b=4), s.curva([(-16, -2), (-7, -2.6), (0, -1.4), (7, -2.6), (16, -2)], 1.2, MAT["rosso"][0], s=0), s.curva([(-9, 2), (-4, 3.6)], 1.4, CORALLO, s=0)
        with ic.cosa(1, 5) as s:
            s.r(-3, -20, 6.4, 24, "pelle2", b=2.6, rad=3), s.r(-1.6, -19, 3.4, 5, "rosata", b=1.4, rad=1.4), s.via([(-2, -8), (2, -8)], 1, MAT["pelle2"][1], s=0), s.piena([(-8, 13), (-9, 5), (-5, 1), (6, 2), (9, 7), (8, 13)], "pelle2", b=3)
            for x in (-2, 2, 6):
                s.l(x, 5, x, 10, 1, MAT["pelle2"][1], s=0)
            s.r(-9, 12, 18, 4, "giallo", b=1.2)
    elif g == 2:
        with ic.cosa(-1, 3, rot=-5) as s:     # la pagina delle date
            s.r(-13, -15, 26, 30, "carta", b=1), s.r(-13, -15, 26, 4, "salvia", b=1)
            for i in range(4):
                s.r(-13, -7 + i * 5, 26, 1, c(MARE, 9), s=0)
            s.r(-0.5, -11, 1, 26, c(LUCI, 4), s=0), s.t(-7, -8.4, "3", NERO), s.t(-7, -3.4, "17", NERO), s.t(6, -8.4, "24", NERO)
            s.r(-11, 1, 21, 8, "rosso", b=0), s.r(-10, 2, 19, 6, MAT["carta"][4], s=0), scritta(s, -0.5, 5.4, "LATE", ROSSO)
        with ic.cosa(9, -8, rot=18) as s:     # il timbro
            s.e(0, -8, 4, mat="legno", b=2.4, t=0.6), s.p([(-1.6, -5), (1.6, -5), (3, 2), (-3, 2)], "legno", b=1.4), s.r(-7, 2, 14, 4, "ferro", b=1.2, t=1), s.r(-6.4, 6, 12.8, 1.6, "rosso", b=0)
    else:
        with ic.cosa(0, 12) as s:             # il cuscino, il libro d'oro, la luce che viene da dentro
            s.piena([(-18, 2), (-15, -4), (0, -5.4), (15, -4), (18, 2), (14, 5), (0, 6), (-14, 5)], "viola", b=3, t=1)
            for v in (-1, 1):
                s.l(v * 17, 1, v * 19, 7, 2, "oro")
        ic.alone(0, -4, 17, 2)
        with ic.cosa(0, -3, rot=0) as s:
            libro(s, "granata", 0, 0, 21, 25), s.p(stellato(1.6, -2, 5.4, 2.4, 5), "oro", b=1.4)
            for a, b in ((-9, -11), (7.4, -11), (-9, 9), (7.4, 9)):
                s.r(a, b, 3, 3, "oro", b=1)
            s.r(-4, 5.6, 11, 4, "oro", b=1), s.d(-2, 7, NERO, 7, 1)
        luccica(ic, 11, -13), luccica(ic, -12, -7, 1)


def bicchiere(s, x, y, mat="giallo"):
    s.p([(x - 2.4, y - 12), (x + 2.4, y - 12), (x + 1.8, y - 3), (x, y - 1.6), (x - 1.8, y - 3)], "vetro", b=1, t=1), s.p([(x - 2, y - 9), (x + 2, y - 9), (x + 1.4, y - 3.4), (x, y - 2.4), (x - 1.4, y - 3.4)], mat, b=1, t=0.6, s=0), s.r(x - 0.5, y - 2, 1, 3, "vetro", b=0, t=2), s.r(x - 2.4, y + 0.6, 5, 1.2, "vetro", b=0, t=2)


def aereo(s, mat="bianco", riga="arancio"):
    """Un quadrigetto di profilo, il muso a destra: 36 pixel."""
    s.p([(-18, -9), (-13.4, -9), (-9, -2), (-15, -2)], riga, b=1.4)
    s.piena([(-18, -2), (-13, -4), (8, -4.4), (14, -3), (18, 0), (14, 2.4), (6, 3.4), (-10, 2.6)], mat, b=2.8), s.via([(-16, 0.4), (16, 0.4)], 1.2, riga, s=0)
    for i in range(8):
        s.d(-10 + i * 2.6, -2, MAT["notte"][2])
    s.p([(12.4, -3), (15, -2), (12.4, -1.4)], "vetro", b=0, t=1), s.p([(3, 0), (-3, 0), (-13, 9), (-9, 9)], "argento", b=1.2), s.r(-4, 4, 6, 2.6, "acciaio", b=1), s.r(-9, 7, 5, 2.4, "acciaio", b=1)


def patty(ic, g):
    """Il servizio a bordo: la fibbia, il carrello, il temporale, e davanti a tutti la poltrona numero uno."""
    if g == 0:
        with ic.cosa(0, 1, rot=-14) as s:
            s.r(-25, -5, 20, 10, "arancio", b=1.4), s.r(5, -5, 20, 10, "arancio", b=1.4)
            for x in (-24, 6):
                s.r(x, -3.4, 18, 1, MAT["arancio"][5], s=0), s.r(x, 2.4, 18, 1, MAT["arancio"][5], s=0)
            s.r(-10, -9, 20, 18, "argento", b=2.6, rad=2.4), s.r(-7, -6, 14, 12, "argento", b=1.6, rad=1.4, t=1.2), s.r(-7, -1, 14, 1, MAT["argento"][1], s=0), s.p([(0, -4.4), (3, -1.6), (-3, -1.6)], "rosso", b=0)
    elif g == 1:
        with ic.cosa(0, 5) as s:
            for x in (-9, 9):
                s.e(x, 11.4, 2.6, mat="gomma"), s.d(x - 0.5, 10.9, "argento")
            s.r(-13, -6, 26, 16, "argento", b=1.6), s.r(-11, -3.6, 10, 11, "turchese", b=1.2), s.r(1, -3.6, 10, 11, "turchese", b=1.2), s.r(-8, -2, 4, 1.4, "argento", b=0), s.r(4, -2, 4, 1.4, "argento", b=0), s.via([(13, -5), (17, -9), (17, -13)], 1.8, "acciaio"), s.r(-15, -8, 30, 2.6, "argento", b=1, t=1)
            s.r(-12, -16, 4.4, 8, "bosco", b=1.4), s.r(-10.8, -20, 2, 4, "bosco", b=1), s.r(-12, -13, 4.4, 2.6, "carta", b=0, s=0), s.r(-6, -14, 4, 6, "rosso", b=1.4), s.r(-6, -12.4, 4, 1, BIANCO, s=0)
            bicchiere(s, 1.6, -9.6), s.e(8, -9.4, 5, 2, "bianco", b=1), s.nuvola([(6, -11.4, 1.8), (9, -11.8, 2), (11, -10.6, 1.4)], "ottone", b=1.4)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, -11, 5), (-8, -15, 6), (1, -14, 6), (9, -16, 6), (15, -11, 5)], "nero", b=4, t=2)
            s.p([(8, -10), (13, -10), (10, -4), (14, -4), (5, 7), (7.6, -1), (4, -1)], "giallo", b=1.2, t=1)
        with ic.cosa(-1, 3, 0.94, rot=16) as s:
            aereo(s)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, 14, 4.4), (-8, 16, 5), (0, 14, 4.4), (8, 17, 5), (15, 13, 4.4)], "grigio", b=4)
        for x, y in ((-17, -2), (-16, 0), (14, 11), (16, 9)):
            ic.pixel(x, y, BIANCO)
    else:
        with ic.cosa(-3, 0) as s:             # la poltrona di pelle, il poggiatesta di lino
            s.piena([(-10, 6), (-11, -10), (-8, -16), (0, -17), (6, -16), (8, -10), (8, 6)], "blu", b=3, t=0.4), s.r(-8, -16, 14, 7, "bianco", b=1.2, t=0.6), scritta(s, -0.6, -12.4, "1A", c(LUCI, 3))
            for x in (-6, -1.4, 3.2):
                s.l(x, -7, x, 5, 1, MAT["blu"][1], s=0)
            s.piena([(-13, 8), (-11, 4), (10, 4), (12, 8), (10, 13), (-11, 13)], "blu", b=2.6, t=1), s.r(-14.6, -1, 4, 13, "blu", b=1.6, t=0.8), s.r(9.6, -1, 4, 13, "blu", b=1.6, t=0.8), s.r(7, -3, 10, 2.6, "legno", b=1, t=1)
        with ic.cosa(12, -4) as s:
            bicchiere(s, 0, 0)
        for x, y in ((11, -11), (13, -14), (12, -9)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(-3, 15) as s:            # le ali d'oro
            for v in (-1, 1):
                s.piena([(v * 2, -2), (v * 9, -5), (v * 15, -5), (v * 10, 0), (v * 3, 2)], "oro", b=1.4)
            s.e(0, -1, 3.6, mat="oro", b=2), s.e(0, -1, 1.8, mat="rosso", b=1)


def cassa(s, w=26, h=18, mat="bosco"):
    """Una cassa militare: assi, cantonali, base in y = 0."""
    s.r(-w / 2, -h, w, h, mat, b=1.4, t=0.6)
    for k in range(1, 3):
        s.r(-w / 2, -h + k * h / 3, w, 1, MAT[mat][1], s=0)
    for x in (-w / 2, w / 2 - 3.4):
        s.r(x, -h, 3.4, h, mat, b=1, t=1.4), s.d(x + 1.2, -h + 1.4, "argento"), s.d(x + 1.2, -2.4, "argento")


def crono(s, q=12, gradi=-90, mat="argento"):
    s.r(-1.8, -q - 5, 3.6, 5, mat, b=1), s.r(-3, -q - 6, 6, 2.4, mat, b=1, t=0.8), s.l(q * 0.66, -q * 0.74, q * 0.86, -q * 0.94, 2.6, mat), s.e(0, 0, q, mat=mat, b=2.6), s.e(0, 0, q - 2.4, mat="bianco", b=1, t=0.6)
    for a in range(0, 360, 30):
        s.d(*[v - 0.5 for v in giro(0, 0, q - 3.6, a)], NERO)
    s.l(0, 0, *giro(0, 0, q - 4.4, gradi), 1.2, "rosso", s=0), s.e(0, 0, 1.2, mat=NERO, s=0)


def sarge(ic, g):
    """Il magazzino: il modulo in tre colori, la cassa con dentro un'altra cosa, il cronometro, lo scaffale a posto e tutte le chiavi."""
    if g == 0:
        for i, (m, x, y, a) in enumerate((("rosa", 5, -3, 12), ("giallo", 1, -1, 2), ("carta", -3, 1, -8))):
            with ic.cosa(x, y, rot=a) as s:
                s.r(-10, -14, 20, 27, m, b=1, t=1 if m != "carta" else 0)
                if m == "carta":
                    s.r(-8, -12, 9, 3, "bosco", b=0), s.r(4, -12, 4, 3, NERO, s=0), s.r(5, -11.4, 2, 1.6, BIANCO, s=0)
                    for k in range(5):
                        s.r(-8, -6.6 + k * 2.8, 3, 2, NERO, s=0), s.r(-7, -6 + k * 2.8, 1, 1, BIANCO, s=0), s.r(-3.4, -6 + k * 2.8, 11 - (k * 3) % 5, 1, c(ASFALTO, 9), s=0)
                    s.r(-8, 9.4, 15, 1, NERO, s=0)
        with ic.cosa(9, 9) as s:
            s.e(0, 0, 6, mat="granata", b=2), s.e(0, 0, 4.4, mat=MAT["carta"][5], s=0), s.via([(-2.4, 0), (-0.6, 2), (2.6, -2.4)], 1.6, "granata", s=0)
    elif g == 1:
        with ic.cosa(0, 2) as s:              # la papera di gomma: non era nella lista
            s.piena([(-8, 4), (-10, -3), (-4, -2), (2, -4), (8, -2), (9, 4)], "giallo", b=3), s.e(1, -9, 6, mat="giallo", b=3), s.p([(6, -10), (12, -8.4), (6, -6)], "arancio", b=1.2), s.d(2.4, -11, NERO, 2, 2), s.d(2.4, -11, BIANCO)
        with ic.cosa(0, 15) as s:
            cassa(s, 30, 15), s.r(-9, -11, 18, 8, "carta", b=1), scritta(s, 0, -6.6, "BOLT", NERO)
        with ic.cosa(13, -8, rot=24) as s:    # il coperchio
            s.r(-2, -9, 4, 20, "bosco", b=1.2, t=1), s.d(-0.5, -7, "argento"), s.d(-0.5, 8, "argento")
        with ic.cosa(-13, -10) as s:
            s.via([(-3, -3), (-2, -5), (1.4, -5), (2, -2), (0, 0), (0, 2)], 2, "bianco"), s.e(0, 5.4, 1.3, mat="bianco")
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # il cordone
            s.curva([(-2, -18), (-14, -14), (-17, -4), (-13, 6), (-15, 14)], 2, "rosso"), s.curva([(2, -18), (12, -17), (17, -9), (15, 2), (17, 10)], 2, "rosso")
        with ic.cosa(0, 3) as s:
            crono(s, 13, -38)
        with ic.cosa(0, 9) as s:
            s.r(-7.4, -3.6, 15, 7, NERO), s.t(0.4, 0.2, "13.1", VERDE_VIVO)
    else:
        with ic.cosa(0, 2) as s:              # lo scaffale, tutto al suo posto
            s.r(-17, -17, 34, 33, "ferro", b=1.4, t=0.4)
            for j in range(3):
                s.r(-15, -15 + j * 10.4, 30, 8.6, c(CIPRESSO, 2), s=0), s.r(-17, -6.4 + j * 10.4, 34, 1.8, "acciaio", b=1)
                for i in range(4):
                    m = ("bosco", "legno", "rosso", "blu", "giallo", "salvia")[(i * 2 + j * 3) % 6]
                    h = (7.4, 5.6, 6.6, 4.8)[(i + j) % 4]
                    s.r(-14 + i * 7.3, -6.4 + j * 10.4 - h, 6, h, m, b=1), s.r(-12.6 + i * 7.3, -6.4 + j * 10.4 - h * 0.6, 3, 1.4, "carta", b=0, s=0)
        with ic.cosa(8, 6) as s:              # il mazzo di chiavi
            s.a(0, 0, 5, 0, 360, 2, "oro")
            for a in (50, 85, 120):
                x, y = giro(0, 0, 5, a)
                u, v = giro(0, 0, 13.4, a)
                s.l(x, y, u, v, 2.2, "oro"), s.e(x, y, 2.6, mat="oro", b=1.4), s.d(u + 1, v - 2, "oro", 2, 1)
        with ic.cosa(-9, -8) as s:            # e i galloni
            for i in range(3):
                s.via([(-6, 3 + i * 3.4), (0, -1 + i * 3.4), (6, 3 + i * 3.4)], 2, "oro")


# ==================================================================================================== LE SAGOME: ruote in y = 0, 44 pixel, il muso a destra

def deluxe(s, mat="granata", spenta=False, carica=False):
    """La Tudor del '40: il muso a prua di barca, il tetto a goccia che arriva fino al paraurti, i parafanghi staccati e tondi."""
    s.piena([(-18, -5), (-18.4, -11), (-14, -17), (-7, -20), (1, -20.2), (6, -18), (9, -13), (17, -12.6), (19.4, -10), (19, -4)], mat, b=3.4)
    s.p([(-10, -13), (-8.6, -16.6), (-5, -17.8), (-2.6, -17.8), (-2.6, -13)], "vetro", b=1, t=0.4), s.p([(-1, -13), (-1, -17.8), (2.4, -17.4), (4.8, -15.6), (5.8, -13)], "vetro", b=1, t=0.4)
    s.l(-1.8, -13, -1.8, -4, 1, giu(mat), s=0), s.via([(-16, -10.6), (18, -10.4)], 1, "argento", s=0, t=1), s.d(-0.4, -9.4, "argento", 2, 1)
    for i in range(3):
        s.d(12 + i * 2, -9.4, giu(mat), 1, 3)
    s.piena([(-20.4, -2.6), (-19, -8), (-13, -9.6), (-7.4, -7), (-5.6, -2.4)], mat, b=2.4, t=0.6), s.piena([(4.6, -2.4), (7.4, -7.4), (12.6, -10), (18.4, -8.6), (20.8, -4), (19.6, -2.4)], mat, b=2.4, t=0.6)
    s.r(-7, -3.8, 14, 1.8, mat, b=1), s.e(18.6, -8.6, 2.3, mat="argento", b=1), s.e(19, -8.6, 1.4, mat=c(ASFALTO, 7) if spenta else CREMA, s=0), s.r(17.6, -4, 5, 1.8, "argento", b=1), s.r(-22.6, -4, 4, 1.8, "argento", b=1), s.d(-20, -7, "rosso", 1, 2)
    gomma(s, -12.6, -3.6, 4, "granata"), gomma(s, 12.6, -3.6, 4, "granata")
    if carica:
        s.r(-13, -24, 8, 5, "legno", b=1, t=1), s.r(-5.4, -23, 7, 4, "legno", b=1, t=1.4), s.l(-9, -24, -9, -19, 1, "nero", s=0)


def lancer(s, mat="rosa", tetto="nero", basso="bianco"):
    """La Custom Royal Lancer del '55: tre tinte a fasce, la lama cromata che scende di traverso, le pinnette sopra i fanali, il montante che non c'è."""
    gomma(s, -12.6, -3.6, 4.1), gomma(s, 13, -3.6, 4.1)
    s.p([(-12, -11), (-9, -16), (-6.4, -17), (4, -17), (6.4, -15.8), (10, -11)], tetto, b=2, t=0.4)
    s.p([(-8.4, -11.4), (-6.6, -15), (-1, -15.4), (-1, -11.4)], "vetro", b=1, t=0.4), s.p([(0, -11.4), (0, -15.4), (3.8, -15.2), (7.8, -11.4)], "vetro", b=1, t=0.4)
    m = s.M_p([(-21.4, -12.6), (-19, -13), (-11, -11.6), (8, -11.6), (18, -12), (21, -10.4), (21, -4), (19, -2.6), (-19, -2.6), (-21.4, -4.6)])
    for x in (-12.6, 13):
        m &= ~(s.M_e(x, -3.6, 4.7) & (s.V > -7.8))
    s.metti(m, mat, 2.4), s.metti(m & (s.V > -7.4 + 0.06 * s.U) & (s.U < 14), basso, 1.6, s=0, t=0.4)
    s.via([(21, -9), (3, -8.6), (0, -6.4), (-21, -8)], 1.2, "argento", s=0, t=1), s.l(0.5, -11.4, 0.5, -4, 1, giu(mat), s=0), s.p([(-22, -14), (-18, -13.4), (-18.6, -11.6), (-21.6, -11)], "argento", b=1), s.r(-22, -11.4, 2, 2.4, "rosso", b=0), s.r(-21.8, -8, 1.8, 2, "rosso", b=0)
    s.p([(18, -13), (21.6, -12.4), (21.6, -8.6), (19, -8.6)], "argento", b=1), s.e(20.6, -10.4, 1.5, mat=CREMA, s=0), s.r(17.6, -5, 5.6, 2.2, "argento", b=1), s.r(-23.4, -4.8, 5, 2.2, "argento", b=1)


def bird(s, mat="acqua", aperta=False, ruote=True):
    """La «proiettile» del '61: il muso a punta di sigaro, il fianco dritto come un tubo, il tondo rosso in coda, la capotta squadrata."""
    if aperta:
        s.p([(3, -10.6), (5.4, -14.4), (6.8, -14.2), (7.6, -10.6)], "vetro", b=1, t=1), s.piena([(-15, -10), (-13, -12.4), (-5, -11.8), (-3, -10)], "bianco", b=1.4)
    else:
        s.p([(-13.4, -10.6), (-10.6, -15.4), (-8, -16.4), (2.4, -16.4), (4.6, -15.4), (8, -10.6)], "bianco", b=2, t=0.4), s.p([(-2.4, -15), (2.2, -15), (5.6, -11), (-2.4, -11)], "vetro", b=1, t=0.4), s.p([(-3.6, -15), (-3.6, -11), (-7.6, -11), (-6.6, -15)], "vetro", b=1, t=0.4)
    s.p([(-22, -10.4), (-18, -11.4), (8, -11), (17, -11), (22.6, -8.4), (23, -7), (20, -4.6), (18, -2.6), (-19, -2.6), (-22, -4.6)], mat, b=2.8)
    s.via([(-21, -9), (-6, -9.6), (21, -8.6)], 1, "argento", s=0, t=1.4), s.p([(-22, -10.4), (-14, -12.2), (-11, -11.4), (-16, -9.6)], mat, b=1, t=1), s.l(-0.5, -11, -0.5, -4, 1, giu(mat), s=0)
    for i in range(3):
        s.r(-9 + i * 2.4, -7.4, 1.6, 1.2, "argento", b=0)
    s.e(-21, -6.4, 2.9, mat="argento", b=1), s.e(-21.4, -6.4, 2, mat=ROSSO, s=0), s.d(-22, -7.4, CORALLO), s.e(20, -7.6, 1.5, mat=CREMA, s=1), s.r(17.6, -4.8, 6, 2, "argento", b=1), s.r(-20, -3.8, 4, 1.6, "argento", b=1)
    if ruote:
        gomma(s, -12, -3.8, 4.2), gomma(s, 12.4, -3.8, 4.2)


def savoy(s, mat="bianco", numero=None, su=0.0):
    """La Savoy del '62: la più povera della casa. Due porte, niente cromature, coppette nere, il tetto dritto da berlina."""
    s.p([(-12.6, -10.6), (-9, -16), (-6.6, -16.8), (2.6, -16.8), (4.6, -16), (8.6, -10.6)], mat, b=2)
    s.p([(-9, -11), (-7, -15), (-2.6, -15.2), (-2.6, -11)], "vetro", b=1, t=0.2), s.p([(-1.4, -15.2), (2.6, -15.2), (6.4, -11), (-1.4, -11)], "vetro", b=1, t=0.2)
    s.p([(-20.4, -9.6), (-17, -10.8), (8, -10.8), (15, -11.6), (19.6, -11), (21, -8.6), (20.4, -3.6), (17, -2.6), (-18, -2.6), (-20.4, -4)], mat, b=2.4)
    s.via([(20, -9), (6, -8.6), (-6, -6.4), (-20, -6)], 1, giu(mat, 3), s=0), s.l(-2, -10.6, -2, -3.4, 1, giu(mat), s=0), s.l(6.4, -10.6, 6.4, -3.4, 1, giu(mat), s=0), s.p([(9, -11.4), (11, -13), (15, -13), (15.6, -11.6)], mat, b=1, t=0.6), s.d(15, -12.8, NERO, 1, 1)
    s.e(19.8, -9.6, 1.9, mat="argento", b=1), s.e(20.2, -9.6, 1.1, mat=CREMA, s=0), s.e(-19.8, -7.4, 1.5, mat=ROSSO, s=1), s.r(17.6, -4.6, 4.4, 1.6, "argento", b=1), s.r(-21.6, -4.2, 4, 1.6, "argento", b=1)
    gomma(s, -11.6, -4, 4.6, "nero", "no"), gomma(s, 12, -3.6, 3.9, "nero", "no")
    if numero:
        s.e(2.2, -7, 3.8, mat=NERO), scritta(s, 2.4, -6.8, numero, BIANCO)


def olds(s, mat="oro", tetto="nero", numero=None):
    """La 4-4-2 del '66: fianchi a bottiglia, il lunotto incassato fra due pinne, la presa d'aria finta dietro la ruota davanti, le gomme con la riga rossa."""
    s.p([(-15.4, -10.8), (-8.4, -15.8), (-6, -16.4), (1.4, -16.4), (3.4, -15.6), (7.8, -10.8)], tetto, b=2, t=0.4), s.p([(-1.2, -15), (1.4, -15), (5.4, -11.2), (-1.2, -11.2)], "vetro", b=1, t=0.4), s.p([(-2.4, -15), (-2.4, -11.2), (-8.6, -11.2), (-5.6, -14.6)], "vetro", b=1, t=0.4)
    s.piena([(-21.4, -8.4), (-19.4, -11.4), (-13, -12), (-6, -10.8), (6, -10.8), (15, -11.4), (20.6, -10.4), (21.6, -7), (20, -3), (0, -2.6), (-19, -3)], mat, b=2.8)
    s.via([(-19, -8), (-6, -9), (6, -8.6), (20, -8.8)], 1, MAT[mat][5], s=0), s.l(5.4, -10.8, 5.4, -4, 1, giu(mat), s=0), s.via([(-7, -3.8), (7, -3.8)], 1, "argento", s=0)
    for i in range(3):
        s.d(7, -7.4 + i * 1.4, NERO, 2, 1)
    s.p([(20, -10.6), (21.8, -10), (21.8, -6.4), (20, -6.4)], NERO, s=0), s.d(20, -10, CREMA, 1, 2), s.d(20, -7.6, CREMA), s.r(-21.8, -9.4, 1.8, 2.8, "rosso", b=0), s.r(18.4, -5.6, 4.6, 2, "argento", b=1), s.r(-22.4, -5.2, 4.4, 2, "argento", b=1)
    gomma(s, -12.2, -3.8, 4.3, "argento", "rossa"), gomma(s, 12.4, -3.8, 4.3, "argento", "rossa")
    if numero:
        s.e(-0.6, -7, 4, mat=BIANCO), s.t(0, -6.8, numero, NERO)


def squalo(s, mat="arancio", fari=False, tetto=True, numero=None):
    """La Corvette del '68: la vita strettissima, i quattro parafanghi che fanno le onde, il lunotto verticale fra due archi, le branchie. `fari` li alza."""
    s.p([(-11.6, -9.4), (-6.4, -14.4), (-4.4, -14.8), (1, -14.6), (6.4, -9.4)], mat if tetto else "nero", b=2), s.p([(-0.6, -13.4), (1, -13.4), (4.6, -9.8), (-0.6, -9.8)], "vetro", b=1, t=0.4), s.p([(-1.8, -13.4), (-1.8, -9.8), (-4.8, -9.8), (-4.2, -13.4)], "vetro", b=1, t=0.4)
    if not tetto:
        s.metti(s.M_r(-4, -16, 5, 2.4), c(ASFALTO, 1), s=0), s.r(-4.4, -13.2, 1, 3.4, mat, b=0)
    s.piena([(-20.6, -9.8), (-17, -10.8), (-12, -11.6), (-6, -9.4), (1, -8.4), (7, -9.2), (12.4, -11.4), (17, -9.6), (22, -6.2), (20, -3.6), (17, -2.6), (-17, -2.6), (-19.6, -4)], mat, b=3)
    s.p([(-21.4, -10.8), (-18, -10.4), (-18, -8.8), (-20.6, -8.6)], mat, b=1, t=1), s.l(5.6, -8.6, 5.6, -3.6, 1, giu(mat), s=0), s.via([(-6, -3.4), (7, -3.4)], 1, giu(mat, 3), s=0)
    for i in range(4):
        s.l(6.8 + i * 0.0, -7.6 + i * 1.1, 8.4, -7.6 + i * 1.1, 1, NERO if i % 2 == 0 else MAT[mat][5], s=0)
    s.e(-20, -7, 1.3, mat=ROSSO, s=1), s.via([(17, -5), (21.4, -5.4)], 1, "argento", s=0)
    if fari:
        s.p([(14.4, -10.4), (16.4, -13.6), (18.6, -12.6), (18, -9.4)], mat, b=1, t=0.6), s.e(18, -11.4, 1.5, mat=CREMA, s=1)
    gomma(s, -11.8, -3.8, 4.4, "argento", "rossa"), gomma(s, 12.4, -3.8, 4.4, "argento", "rossa")
    if numero:
        s.e(-1.6, -6.2, 3.8, mat=BIANCO), s.t(-1.2, -6, numero, NERO)


def zampe(s, x=13, w=5):
    for v in (-1, 1):
        s.r(v * (x - w / 2) - w / 2, -4, w, 4.4, "gomma", b=1.4)


def muso_savoy(s, mat="bianco"):
    """Di fronte: la calandra concava, quattro occhi disuguali e nessuna intenzione di piacere."""
    zampe(s, 13)
    s.p([(-9.6, -12.4), (-7.4, -18.4), (-5.4, -19.2), (5.4, -19.2), (7.4, -18.4), (9.6, -12.4)], mat, b=2), s.p([(-8, -12.8), (-6, -17.4), (6, -17.4), (8, -12.8)], "vetro", b=1.4, t=0.4)
    s.p([(-16, -11), (-14.6, -14), (-8, -13.4), (8, -13.4), (14.6, -14), (16, -11), (15, -3), (-15, -3)], mat, b=2.4), s.p([(-6, -13.8), (-4.6, -15.6), (4.6, -15.6), (6, -13.8)], mat, b=1, t=0.8), s.r(-4, -14.8, 8, 1, NERO, s=0)
    s.p([(-14, -10.6), (14, -10.6), (11, -4.6), (-11, -4.6)], "ferro", b=1, t=0.6)
    for y in (-9.4, -7.6, -5.8):
        s.r(-10, y, 20, 1, NERO, s=0)
    for v in (-1, 1):
        s.e(v * 12, -9.4, 2.9, mat="argento", b=1), s.e(v * 12, -9.4, 1.9, mat=CREMA, s=0), s.e(v * 6.6, -7.4, 2.2, mat="argento", b=1), s.e(v * 6.6, -7.4, 1.3, mat=CREMA, s=0)
    s.r(-16, -4.4, 32, 2.4, "argento", b=1)


def coda_bird(s, mat="acqua", accesi=1.0):
    """La Thunderbird da dietro: due ugelli."""
    zampe(s, 13.4)
    s.p([(-10, -12), (-8, -18), (-6, -19), (6, -19), (8, -18), (10, -12)], "bianco", b=2), s.p([(-7.6, -12.6), (-6, -17), (6, -17), (7.6, -12.6)], "vetro", b=1.4, t=0.4)
    s.p([(-17, -11), (-15, -13.8), (-9, -12.4), (9, -12.4), (15, -13.8), (17, -11), (16, -3), (-16, -3)], mat, b=2.6), s.r(-6, -9, 12, 1, "argento", b=0, s=0), s.r(-3.4, -7.6, 7, 3, "carta", b=0)
    for v in (-1, 1):
        s.e(v * 10.8, -7.6, 5, mat="argento", b=1.4), s.e(v * 10.8, -7.6, 3.6, mat="rosso", b=2, t=accesi, s=0), s.e(v * 10.8, -7.6, 1.5, mat=CREMA if accesi > 0.5 else MAT["rosso"][1], s=0)
    s.r(-16.4, -3.8, 32.8, 2, "argento", b=1)


# ==================================================================================================== FORD DE LUXE 1940

def deluxe_km(ic, g):
    """Un mestiere di famiglia: le casse sul tetto, la polvere, i fari spenti, il cartello della contea dove lo sceriffo si ferma."""
    if g == 0:
        terra(ic, 13, False, c(TERRA, 6))
        with ic.cosa(0, 14, 0.94) as s:
            deluxe(s, "granata", carica=True)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-4, 4), (0, 4), (20, 20), (-22, 20)], c(PAGLIA, 9), s=0), s.p([(-2.4, 4), (-1.4, 4), (0, 20), (-3, 20)], c(PAGLIA, 6), s=0)
            for x in (-19, -13, 12, 18):
                s.r(x, -2, 1.4, 11, c(TERRA, 3), s=0)
            s.r(-24, 0, 13, 1, c(TERRA, 3), s=0), s.r(11, 0, 13, 1, c(TERRA, 3), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la polvere dietro
            s.nuvola([(-17, 7, 5), (-11, 9, 5.4), (-19, 1, 4), (-6, 11, 4)], "sabbia", b=4, t=0.4)
        with ic.cosa(4, 14, 0.86) as s:
            deluxe(s, "verde")
    elif g == 2:
        with ic.cosa(0, -4) as s:             # il quadro, con l'interruttore su OFF
            s.r(-16, -12, 32, 25, "mogano", b=2, rad=2, t=0.6), s.e(-6, -2, 7.4, mat="ottone", b=1.4), s.e(-6, -2, 6, mat="nero", b=1), s.l(-6, -2, -2.4, -5.4, 1, "rosso", s=0)
            for a in range(150, 400, 36):
                s.d(*[v - 0.5 for v in giro(-6, -2, 4.8, a)], AVORIO)
            s.r(1.4, -10, 14, 8, MAT["carta"][5]), scritta(s, 8.4, -6, "OFF", ROSSO), s.e(8.4, 4, 4, mat="ottone", b=1.6), s.l(8.4, 4, 5.6, 8, 2.6, "argento")
        with ic.cosa(0, 19, 0.6) as s:
            deluxe(s, "nero", spenta=True)
    else:
        terra(ic, 13)
        with ic.cosa(-8, -5) as s:            # il cartello di confine, con un buco di pallettoni
            s.r(-1.2, 8, 2.6, 12, "legno", b=1), s.r(-12, -9, 25, 18, MAT["bianco"][5], rad=2), s.r(-11, -8, 23, 16, MAT["verde"][1], s=0), scritta(s, 0.6, -3.6, "FINE", BIANCO), scritta(s, 0.6, 3.6, "ZONA", BIANCO), s.d(8, -7, NERO, 2, 2)
        with ic.cosa(6, 15, 0.72) as s:
            deluxe(s, "granata")
        with ic.cosa(-17, 12, 0.5, ombra=False) as s:         # la stella resta di là
            s.p(stellato(0, 0, 9, 4, 5), "argento", b=2)


def flathead(s, mat="notte", teste="notte", carb=1, trombe=False):
    """Il V8 a valvole laterali di fronte: basamento, le due teste piatte coi dadi, la ventola, uno, due o tre carburatori."""
    for v in (-1, 1):
        s.p([(v * 1, -4), (v * 10, -12), (v * 16, -5), (v * 7, 5)], mat, b=2), s.p([(v * 9, -13.4), (v * 11.4, -15.4), (v * 18.4, -7), (v * 16, -4.6)], teste, b=1.4, t=0.8)
        for i in range(3):
            s.d(v * (11.6 + i * 2) - 0.5, -12.6 + i * 2.6, "argento" if teste == mat else NERO)
        s.via([(v * 15, -1), (v * 14, 5), (v * 12, 12)], 3, "ferro", t=1)
    s.p([(-7, -4), (7, -4), (8, 12), (-8, 12)], mat, b=2), s.e(0, 7, 5, mat="acciaio", b=1.6), s.e(0, 7, 2, mat="nero")
    for a in (20, 80, 140, 200, 260, 320):
        s.l(0, -1, *giro(0, -1, 7.4, a), 2.6, "giallo", b=1)
    s.e(0, -1, 2, mat="argento")
    for i in range(carb):
        x = (i - (carb - 1) / 2) * 7.4
        s.r(x - 2.6, -15, 5.2, 7, "ottone", b=1.2), s.r(x - 3.6, -17, 7.2, 2.4, "argento", b=1)
        if trombe:
            s.p([(x - 3.4, -21), (x + 3.4, -21), (x + 2, -16.6), (x - 2, -16.6)], "argento", b=1, t=0.8)


def deluxe_cavalli(ic, g):
    """Lo stesso V8, quattro volte: di fabbrica, con le teste alettate, con due carburatori, e per scappare."""
    if g == 0:
        with ic.cosa(0, 6) as s:
            flathead(s), s.r(-5, -21, 10, 5, "nero", b=1.4, t=1)
        with ic.cosa(11, 13) as s:
            s.r(-6, -3.6, 12, 7.4, "carta", b=1), s.t(0.4, 0.2, "85", NERO)
    elif g == 1:
        with ic.cosa(0, 1, rot=-12) as s:     # la testa, lucida, con le alette e ventiquattro dadi
            s.r(-18, -9, 36, 18, "argento", b=2, rad=2)
            for i in range(9):
                s.r(-15.6 + i * 3.7, -6.4, 1.4, 12.8, MAT["argento"][1], s=0), s.r(-14.2 + i * 3.7, -6.4, 0.9, 12.8, BIANCO, s=0)
            for i in range(6):
                s.e(-15 + i * 6, -7.4, 1.4, mat="ottone", b=1), s.e(-15 + i * 6, 7.4, 1.4, mat="ottone", b=1)
            s.r(-9, -2.6, 18, 5.4, "rosso", b=1), s.d(-6, 0, BIANCO, 12, 1)
        luccica(ic, 13, -9), luccica(ic, -13, 6, 1)
    elif g == 2:
        with ic.cosa(0, 6) as s:
            flathead(s, "bosco", "argento", 2)
    else:
        with ic.cosa(0, 7) as s:
            for v in (-1, 1):
                fiamma(s, v * 14, 0, 10, 20)
        with ic.cosa(0, 6) as s:
            flathead(s, "rosso", "argento", 3, True)


def stella_sceriffo(s, q=13):
    p = stellato(0, 0, q, q * 0.52, 5)
    s.p(p, "ottone", b=2.4, t=0.6), s.e(0, 0, q * 0.42, mat="ottone", b=1.4, t=1.2)
    for i in range(0, 10, 2):
        s.e(*p[i], 1.8, mat="ottone", b=1.4, t=0.8)


def deluxe_sceriffo(ic):
    """Il Passo di notte: la De Luxe sopra il tornante, la stella rimasta sotto."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.p([(-24, 0), (-12, -14), (-4, -6), (8, -18), (24, -4), (24, 24), (-24, 24)], c(CIPRESSO, 2), s=0), s.p([(8, -18), (12, -14), (8, -12), (4, -14)], BIANCO, s=0), s.p([(-12, -14), (-9, -11), (-13, -10), (-15, -11)], BIANCO, s=0)
        s.via([(20, -3), (-10, 1), (-14, 5), (-8, 9), (18, 12), (22, 18)], 6, c(ASFALTO, 5), s=0), s.via([(20, -3), (-10, 1), (-14, 5), (-8, 9), (18, 12)], 1, c(PAGLIA, 9), s=0)
    with ic.cosa(1, 0, 0.62, flip=True) as s:
        deluxe(s, "granata")
    with ic.cosa(9, 12, rot=10) as s:
        stella_sceriffo(s, 9.4)
    with ic.cosa(-9, 13) as s:                # il cappello perso in curva
        s.e(0, 2, 8, 2.4, "sabbia", b=1.4), s.piena([(-4.4, 2), (-4, -4), (0, -3), (4, -4), (4.4, 2)], "sabbia", b=1.8, t=0.6), s.r(-4.4, 0, 9, 1.4, NERO, s=0)


def deluxe_dora(ic):
    """La '32 e la '40, una sopra l'altra, e il V8 che hanno in comune."""
    with ic.cosa(-3, -4, 0.72) as s:
        ford32(s, "blu")
    with ic.cosa(2, 17, 0.86) as s:
        deluxe(s, "granata")
    with ic.cosa(13, -10) as s:
        s.e(0, 0, 7, mat="blu", b=2), s.a(0, 0, 6.6, 0, 360, 1.4, "argento", s=0), s.t(0.4, 0.4, "V8", BIANCO)


# ==================================================================================================== DODGE CUSTOM ROYAL LANCER 1955

def secchio(s, x, y, col, w=11, h=12):
    s.a(x, y - h, w / 2, 180, 360, 1, "argento"), s.r(x - w / 2, y - h, w, h, "argento", b=1.8), s.e(x, y - h, w / 2, 1.8, col, b=1, t=1), s.r(x - w / 2, y - h * 0.7, w, 4, col, b=1, s=0), s.r(x - w * 0.36, y - h, 2, 6, col, b=1, t=0.8, s=0)


def lancer_colori(ic, g):
    """Un barattolo, due, tre; poi il campionario aperto con l'auto davanti."""
    if g < 3:
        with ic.cosa(0, 14) as s:
            for x, m in (((0, "rosa"),), ((-7, "rosa"), (7, "nero")), ((-10.4, "rosa"), (10.4, "nero"), (0, "bianco")))[g]:
                secchio(s, x - (3 if g == 0 else 0), 0 if g < 2 or x else 1, m, 21 if g == 0 else 11.4, 18 if g == 0 else 13)
        with ic.cosa(0 if g else 11, -6 if g else -7, rot=(34, 0, -8)[g]) as s:          # il pennello, o la fascia già dipinta
            if g == 0:
                s.r(-1.4, -12, 3, 11, "legno", b=1.2, t=1), s.r(-3.4, -2, 7, 4, "argento", b=1), s.p([(-3.4, 2), (3.4, 2), (2, 8), (-2.6, 7)], "rosa", b=1.4)
            elif g == 1:
                s.r(-15, -9, 30, 7, "rosa", b=1.4), s.r(-15, -2, 30, 1.6, BIANCO, s=0), s.r(-15, -0.4, 30, 6, "nero", b=1.4, t=1), s.r(-15, -11, 30, 2, "bianco", b=0)
            else:
                s.r(-15, -9, 30, 5, "nero", b=1.2, t=1), s.r(-15, -4, 30, 1, "argento", b=0, t=1), s.r(-15, -3, 30, 5, "rosa", b=1.2), s.r(-15, 2, 30, 1, "argento", b=0, t=1), s.r(-15, 3, 30, 4.4, "bianco", b=1.2)
    else:
        with ic.cosa(0, 3) as s:              # il ventaglio dei colori
            for i, m in enumerate(("rosso", "arancio", "giallo", "verde", "turchese", "blu", "viola", "rosa")):
                a = -162 + i * 18
                x, y = giro(0, 8, 24, a)
                u, v = giro(0, 8, 24, a + 16)
                s.p([(0, 8), (x, y), (u, v)], m, b=1.4)
        terra(ic, 12)
        with ic.cosa(0, 14, 0.9) as s:
            lancer(s, "rosa", "nero", "bianco")


def montone(s, mat="osso", corna="ottone", occhio=NERO, k=1.0):
    """La testa d'ariete di fronte, con le corna a chiocciola larghe `k`."""
    for v in (-1, 1):
        s.a(v * 9.6 * k, -2, 6 * k, *((150, 95) if v > 0 else (85, 30)), 5 * k, corna, b=2.4), s.e(v * 9.6 * k, -2, 1.6 * k, mat=NERO, s=0)
        for a in range(190, 420, 40):
            x, y = giro(v * 9.6 * k, -2, 6 * k, a)
            s.d(x - 0.5, y - 0.5, MAT[corna][1])
        s.p([(v * 5, -5), (v * 9, -3), (v * 5, -1)], mat, b=1)
    s.piena([(-6, -9), (0, -11), (6, -9), (5.4, 0), (3.6, 9), (0, 11.4), (-3.6, 9), (-5.4, 0)], mat, b=3), s.nuvola([(-3, -9.4, 2.6), (0, -10.6, 3), (3, -9.4, 2.6)], "bianco", b=2)
    for v in (-1, 1):
        s.d(v * 3 - 1, -3.4, occhio, 2, 2), s.d(v * 1.6 - 0.5, 7, NERO)
    s.via([(-1.6, 9.4), (1.6, 9.4)], 1, MAT[mat][0], s=0)


def lancer_quarto(ic, g):
    """Il montone cresce: agnellino sul prato, corna corte, testa bassa contro il muro, e infine rosso."""
    if g == 0:
        terra(ic, 12, False, c(VERDE, 6))
        with ic.cosa(-1, 3) as s:
            for x in (-7, -3, 4, 8):
                s.r(x - 1, 4, 2.2, 7, "nero", b=1, t=1)
            s.nuvola([(-8, 0, 5), (-3, -3, 5.4), (3, -3, 5.4), (7, 1, 5), (0, 3, 6)], "bianco", b=3), s.piena([(9, -6), (13, -7), (16, -2), (13, 1), (9, -1)], "osso", b=2), s.nuvola([(9, -7, 2.6), (12, -8, 2)], "bianco", b=2), s.d(13, -4, NERO), s.p([(8, -4), (5, -1), (9, -1.4)], "osso", b=1)
        with ic.cosa(9, 10) as s:             # la margherita
            s.p(stellato(0, 0, 3.6, 1.8, 6), "bianco", b=0), s.d(-0.5, -0.5, AMBRA)
    elif g == 1:
        with ic.cosa(0, 1, 1.24) as s:
            montone(s, "osso", "sabbia", NERO, 0.72)
    elif g == 2:
        with ic.cosa(14, 0, ombra=False, dentro=ic.dentro) as s:    # il muro
            s.r(-3, -20, 14, 40, "rosso", b=0, t=-1)
            for j in range(8):
                s.r(-3, -18 + j * 5, 14, 1, MAT["osso"][2], s=0), s.r(0 + (j % 2) * 4, -18 + j * 5, 1, 5, MAT["osso"][2], s=0)
            s.p(stellato(-4, 1, 8, 3, 8), "giallo", b=1, t=1)
        with ic.cosa(-4, 1, 1.0, rot=-64) as s:
            montone(s, "osso", "ottone", ROSSO)
        scia(ic, ((-20, -8, 6), (-21, 0, 5), (-20, 8, 6)))
    else:
        with ic.cosa(0, 3) as s:
            for x, h in ((-13, 20), (0, 25), (13, 20)):
                fiamma(s, x, 13, 13, h)
        with ic.cosa(0, 2, 1.16) as s:
            montone(s, "rosso", "oro", AMBRA)


def lancer_levetta(ic):
    """La plancia tricolore, la fessura con la levetta che spunta, le quattro lettere."""
    with ic.cosa(0, 0) as s:
        s.piena([(-20, -6), (-12, -11), (12, -11), (20, -6), (19, 8), (-19, 8)], "rosa", b=3), s.r(-18, 2, 36, 3.4, "bianco", b=1), s.e(-8, -3, 6.4, mat="argento", b=1.4), s.e(-8, -3, 5, mat="nero", b=1)
        for a in range(180, 361, 30):
            s.d(*[v - 0.5 for v in giro(-8, -3, 3.8, a)], AVORIO)
        s.l(-8, -3, -5, -6, 1, "rosso", s=0)
        s.r(4, -9, 5, 17, "argento", b=1.2), s.r(6, -7.6, 1, 14, NERO, s=0)
        for i, v in enumerate("RNDL"):
            s.t(13, -6.4 + i * 4.6 - 0.4, v, NERO if v != "D" else BIANCO)
    with ic.cosa(7, 3) as s:
        s.l(0, 0, 3, 6, 2, "argento"), s.e(4, 8.4, 3.4, mat="bianco", b=2)
    with ic.cosa(-4, 13) as s:                # la mano arriva
        s.a(-4, 1, 9, 180, 360, 3, "bianco", t=0.6)


def lancer_rossetto(ic):
    """La borsetta della casa: l'ombrello rosa coi boccioli, il rossetto, il portacipria. E l'auto in tinta."""
    with ic.cosa(-5, -5, 0.86, rot=-16) as s:
        ombrello(s, "rosa", "rosata")
        for x, y in ((-9, -5), (0, -8), (9, -5), (1, -3)):
            s.d(x, y, ROSSO, 2, 1)
    with ic.cosa(12, -4) as s:                # il rossetto
        s.p([(-2.4, -5), (-2.4, -10), (2.4, -13), (2.4, -5)], "rosso", b=1.4, t=0.6), s.r(-3, -5, 6, 4, "oro", b=1.2, t=0.8), s.r(-4, -1, 8, 8, "rosa", b=1.6), s.r(-4, -1, 8, 1.4, "oro", b=0)
    with ic.cosa(-1, 17, 0.82) as s:
        lancer(s, "rosa", "bianco", "bianco")


# ==================================================================================================== FORD THUNDERBIRD 1961

def bird_salotto(ic, g):
    """Si entra e si sta comodi: il volante che si sposta, la poltrona, la console, e si vola via."""
    if g == 0:
        with ic.cosa(4, 0) as s:
            s.l(2, 2, 12, 16, 4, "acciaio"), s.a(0, 0, 13, 0, 360, 3.4, "bianco", b=1.8), s.a(0, 0, 13, 200, 300, 3.4, "bianco", b=1.8, t=0.8), s.p([(-12, -2), (-3, -3), (3, -3), (12, -2), (3, 4), (-3, 4)], "argento", b=1.4), s.e(0, 0, 3.8, mat="acqua", b=2)
        with ic.cosa(ombra=False) as s:
            freccia(s, [(-6, 17), (-14, 13), (-18, 5), (-17, -4)], 2.4, "giallo", 4)
    elif g == 1:
        with ic.cosa(0, 1, 1.08) as s:
            s.piena([(-9, 5), (-11, -9), (-7, -15), (7, -15), (11, -9), (9, 5)], "acqua", b=3)
            for i in range(5):
                s.r(-6, -11 + i * 3.2, 12, 1, MAT["acqua"][1], s=0), s.r(-6, -10 + i * 3.2, 12, 1, MAT["acqua"][5], s=0)
            s.piena([(-13, 8), (-11, 3), (11, 3), (13, 8), (10, 13), (-10, 13)], "acqua", b=2.8, t=0.8), s.piena([(-14, 9), (-14, 0), (-11, -1), (-10, 9)], "acqua", b=1.6, t=0.4), s.piena([(14, 9), (14, 0), (11, -1), (10, 9)], "acqua", b=1.6), s.r(-11, 13, 22, 2, "argento", b=1)
    elif g == 2:
        with ic.cosa(0, 1) as s:              # vista da sopra: la console che corre in mezzo, il cambio, il posacenere, due poltrone ai lati
            [s.r(min(v * 8, v * 18), -14, 10, 30, "acqua", b=2.4, rad=3) for v in (-1, 1)]
            for v in (-1, 1):
                s.r(min(v * 8, v * 18) + 1, -14, 8, 6, "bianco", b=1.4, rad=2)
                for k in range(4):
                    s.r(min(v * 8, v * 18) + 1.6, -4 + k * 4.6, 7, 1, MAT["acqua"][1], s=0), s.r(min(v * 8, v * 18) + 1.6, -3 + k * 4.6, 7, 1, MAT["acqua"][6 if len(MAT["acqua"]) > 6 else 5], s=0)
            s.p([(-7, -17), (7, -17), (5, 18), (-5, 18)], "argento", b=1.6), s.p([(-5, -15), (5, -15), (3.6, 16), (-3.6, 16)], "nero", b=1.2, t=1), s.r(-4, -13, 8, 4, "argento", b=1), s.d(-2, -12, NERO, 4, 1)
            for i, k in enumerate((ACQUA, AMBRA, CORALLO)):
                s.d(-2.6 + i * 2, -7, k, 1, 2)
            s.r(-1, -3, 2, 9, NERO, s=0), s.l(0, 2, 1, -2, 2, "argento"), s.e(1.4, -3.4, 2.6, mat="bianco", b=1.6), s.r(-2.6, 9, 5.4, 5, "argento", b=1), s.d(-1, 11, NERO, 2, 1)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-17, 10, 6), (-9, 13, 7), (0, 11, 6.4), (9, 14, 7), (17, 10, 6), (-4, 18, 7), (5, 18, 7)], "nuvola", b=5, t=1)
        with ic.cosa(0, 7, 0.94, rot=5) as s:
            bird(s, "bianco", aperta=True, ruote=False)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-13, 9, 3.4), (-8, 10, 3), (12, 11, 3.6), (17, 9, 3)], "nuvola", b=3, t=1.4)
        luccica(ic, -12, -12, 1, AMBRA), luccica(ic, 10, -14, 1, AMBRA)


def bird_decollo(ic, g):
    """Prima le luci di pista, poi stacca, poi sopra le nubi; in fondo c'è il cono di vapore."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-5, -8), (5, -8), (24, 22), (-24, 22)], c(ASFALTO, 4), s=0)
            for i, (y, w, h) in enumerate(((-7, 0.8, 2), (-3, 1.2, 3), (3, 1.8, 4), (11, 2.6, 6))):
                s.r(-w / 2, y, w, h, BIANCO, s=0)
            for i in range(5):
                y = -7 + i * i * 1.5
                for v in (-1, 1):
                    s.r(v * (6 + (y + 8) * 0.62) - 0.5, y, 1 + i * 0.3, 1 + i * 0.3, ACQUA if i % 2 else AMBRA, s=0)
        with ic.cosa(0, 14, 0.9) as s:
            coda_bird(s, "acqua")
    elif g == 1:
        terra(ic, 13)
        with ic.cosa(-1, 9, 0.88, rot=-15) as s:
            bird(s, "granata")
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-18, 13, 3), (-14, 15, 3.6), (-9, 15, 2.4)], "nuvola", b=3)
        scia(ic, ((-20, -4, 7), (-20, 0, 4)))
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.e(11, -9, 5, mat=AMBRA, s=0), s.nuvola([(-18, 12, 5), (-11, 14, 6), (-3, 13, 5), (6, 15, 6), (14, 13, 6), (20, 14, 5)], "rosata", b=4)
        with ic.cosa(0, 6, 0.9, rot=-3) as s:
            bird(s, "nero", ruote=False)
        scia(ic, ((-22, 3, 5), (-22, 0, 3)), ACQUA)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # il cono
            s.p([(7, -17), (10, -10), (11, 1), (10, 12), (7, 18), (1, 15), (-3, 8), (-4, 0), (-3, -8), (1, -14)], "nuvola", b=4, t=0.6), s.a(-4, 0, 17, -60, 60, 1, BIANCO, s=0), s.a(-8, 0, 25, -40, 40, 1, ACQUA, s=0)
        with ic.cosa(0, 7, 0.96) as s:
            bird(s, "argento", ruote=False)
        with ic.cosa(-20, 1, ombra=False, dentro=ic.dentro) as s:     # il postbruciatore
            s.p([(3, -2), (-6, 0), (3, 2.4)], CORALLO, s=0), s.p([(3, -1), (-2, 0), (3, 1.4)], CREMA, s=0)


def bird_parata(ic):
    """Pennsylvania Avenue: la cupola in fondo, tre in fila, i coriandoli."""
    with ic.cosa(0, -5, ombra=False, dentro=ic.dentro) as s:  # la cupola
        s.r(-16, 0, 32, 9, "bianco", b=1.2)
        for i in range(8):
            s.r(-14.6 + i * 4, 1.6, 1.4, 6, MAT["bianco"][0], s=0)
        s.r(-7, -4, 14, 4.6, "bianco", b=1), s.metti(s.M_e(0, -4, 6.4, 7.6) & (s.V < -3.4), "bianco", 3), s.r(-1, -15, 2, 4, "bianco", b=0)
    terra(ic, 9)
    for x, y, k, m in ((9, 9, 0.5, "granata"), (-6, 12, 0.6, "bianco"), (2, 18, 0.8, "acqua")):
        with ic.cosa(x, y, k) as s:
            bird(s, m, aperta=True)
            if k == 0.8:
                for u in (-7, -2):
                    s.r(u - 1.6, -14, 3.6, 4, "nero" if u == -7 else "rosa", b=1), s.e(u, -15.6, 2.2, mat="pelle", b=1.4)
    for i in range(16):
        ic.pixel(-17 + (i * 23) % 35, -16 + (i * 11) % 19, (ROSSO, BIANCO, ACQUA)[i % 3])


def bird_quattro(ic):
    """Due posti in alto, quattro in basso: contare le teste."""
    def teste(s, dove, y):
        for i, x in enumerate(dove):
            s.r(x - 1.8, y, 4, 4, ("blu", "rosso", "verde", "giallo")[i], b=1), s.e(x, y - 1.6, 2.3, mat=("pelle", "pelle2")[i % 2], b=1.4), s.metti(s.M_e(x, y - 2, 2.5) & (s.V < y - 2.4), MAT[("mogano", "nero", "giallo", "grigio")[i]][3], s=0)
    with ic.cosa(-1, -3, 0.84) as s:
        teste(s, (-4, 1.4), -13), tbird(s, "corallo", aperta=True)
    with ic.cosa(0, 15, 0.94) as s:
        teste(s, (-11.4, -7.4, -2.4, 1.8), -13.6), bird(s, "acqua", aperta=True)
    with ic.cosa(13, -13) as s:
        s.e(0, 0, 5.6, mat="oro", b=2), s.t(0.4, 0.4, "+2", NERO)


# ==================================================================================================== PLYMOUTH SAVOY MAX WEDGE 1962

def savoy_quarto(ic, g):
    """La valigetta del campionario, il tappo al posto della radio, il cuneo, e una riga bianca nel buio."""
    if g == 0:
        terra(ic, 13)
        with ic.cosa(-2, 5, 0.86) as s:
            savoy(s)
        with ic.cosa(8, 14) as s:             # la valigetta
            s.a(0, -8, 3, 180, 360, 1.6, "cuoio"), s.r(-9, -8, 18, 12, "cuoio", b=1.8, rad=1), s.r(-9, -3, 18, 1, MAT["cuoio"][1], s=0), s.r(-5, -4, 2, 3, "ottone", b=0), s.r(3, -4, 2, 3, "ottone", b=0)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # la plancia con la piastra cieca
            s.r(-19, -12, 38, 24, "grigio", b=2.4, t=-0.4), s.r(-13, -7, 26, 13, "ferro", b=1.4, t=0.8), s.r(-11.4, -5.4, 22.8, 9.8, "bianco", b=1)
            for x, y in ((-10, -4), (9, -4), (-10, 2.6), (9, 2.6)):
                s.d(x, y, NERO)
            for v in (-1, 1):
                s.e(v * 15.8, 0, 2.2, mat="nero", b=1, t=1)
        with ic.cosa(0, -1) as s:             # la nota musicale, sbarrata
            s.r(1.4, -6, 1.4, 9, "blu", b=0), s.e(0, 3.4, 2.4, 1.8, "blu", b=1), s.p([(2, -6), (6, -3.6), (5.4, -1), (2.4, -3)], "blu", b=1)
        with ic.cosa(0, -1, ombra=False) as s:
            s.a(0, 0, 11, 0, 360, 2.4, "rosso"), s.l(-7.6, -7.6, 7.6, 7.6, 2.4, "rosso")
    elif g == 2:
        with ic.cosa(1, 4) as s:              # il cuneo entra nel ceppo
            s.p([(-17, 2), (-3, -1), (-2, 14), (-17, 14)], "legno", b=2, t=0.4), s.p([(17, 2), (3, -1), (2, 14), (17, 14)], "legno", b=2, t=0.6)
            for v in (-1, 1):
                for k in range(3):
                    s.l(v * 6, 4 + k * 3, v * 15, 5 + k * 3, 1, MAT["legno"][1], s=0)
            s.p([(-11, -14), (11, -14), (0, 10)], "acciaio", b=2, t=0.8), s.r(-12, -16, 24, 3, "acciaio", b=1, t=1.4)
            scritta(s, 0.4, -9.6, "MAX", NERO)
        for x, y in ((-10, -4), (-12, -6), (11, -4), (13, -7)):
            ic.pixel(x, y, AMBRA)
    else:
        terra(ic, 12)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-24, -1), (4, -1), (4, 11), (-24, 11)], c(CROMO, 5), s=0)
            for i in range(6):
                s.r(-24, -1 + i * 2, 20 + (i * 7) % 9, 1, c(CROMO, 13) if i % 2 else c(CROMO, 9), s=0)
        with ic.cosa(3, 13, 0.92) as s:
            savoy(s, numero="1")
        with ic.cosa(10, -9, ombra=False) as s:
            s.p([(-2, -9), (5, -9), (1.4, -2), (6, -2), (-5, 9), (-1, 1), (-5, 1)], "bianco", b=1.4, t=0.6)


def savoy_vinte(ic, g):
    """La scambiano per un taxi; poi le scoprono le orecchie, poi nessuno la vuole più alla festa, e infine il semaforo suda."""
    if g == 0:
        terra(ic, 13)
        with ic.cosa(0, 14) as s:
            savoy(s, "giallo"), s.r(-12, -25, 20, 9, MAT["bianco"][5]), scritta(s, -2, -20.6, "TAXI", NERO), scacchi(s, -16, -7.4, 30, 2.6, 1.3)
    elif g == 1:
        with ic.cosa(0, 2) as s:              # il lupo, con cuffietta e grembiule
            for v in (-1, 1):
                s.p([(v * 5, -10), (v * 9, -18), (v * 11, -7)], "grigio", b=1.4), s.p([(v * 6.6, -10.6), (v * 8.8, -15), (v * 9.6, -9)], "rosa", b=0, s=0)
            s.piena([(-11, -4), (-8, -11), (0, -12.4), (8, -11), (11, -4), (6, 4), (0, 7), (-6, 4)], "grigio", b=3.4), s.piena([(-5, -1), (0, -3), (5, -1), (3.4, 6), (0, 8), (-3.4, 6)], "bianco", b=2), s.e(0, 0.4, 2, 1.5, NERO)
            for v in (-1, 1):
                s.p([(v * 3, -6.4), (v * 7, -7.6), (v * 6, -4.4)], AMBRA, s=1), s.d(v * 5 - 0.5, -6.4, NERO), s.p([(v * 1, 4), (v * 2.6, 4), (v * 1.8, 6.4)], BIANCO, s=0)
            s.nuvola([(-7, -13, 2.6), (-3.4, -15, 2.8), (0, -15.6, 2.8), (3.4, -15, 2.8), (7, -13, 2.6)], "bianco", b=2), s.p([(-10, 9), (10, 9), (13, 16), (-13, 16)], "rosso", b=1.4), s.r(-6, 9, 12, 7, "bianco", b=1.2)
            for i in range(3):
                s.d(-4 + i * 3.4, 12, ROSSO)
    elif g == 2:
        with ic.cosa(0, -7) as s:             # due stemmi eleganti che si voltano
            for x, m in ((-11, "viola"), (11, "blu")):
                s.p([(x - 6, -8), (x + 6, -8), (x + 6, 1), (x, 7), (x - 6, 1)], m, b=2, t=0.6), corona(s, x, -8, 9, 6)
                s.d(x - 3, -3, BIANCO, 2, 2), s.d(x + 1, -3, BIANCO, 2, 2), s.d(x - (2 if x > 0 else 3) , -2, NERO), s.d(x + (1 if x > 0 else 2), -2, NERO), s.r(x - 1, 1.6, 2.4, 2, NERO, s=0)
        with ic.cosa(0, 16, 0.92) as s:
            muso_savoy(s)
    else:
        with ic.cosa(0, -1) as s:             # il semaforo trema
            s.r(-1.6, 10, 3.4, 10, "ferro", b=1), s.r(-7, -18, 14, 29, "giallo", b=1.8, rad=2, t=-0.4)
            for y, m, t in ((-13, "rosso", 0.8), (-4, "ottone", -1.6), (5, "bosco", -0.6)):
                s.e(0, y + 0.6, 4.6, mat=NERO), s.e(0, y + 0.6, 3.6, mat=m, b=2, t=t, s=0)
            s.d(-3, -13.6, BIANCO, 2, 2), s.d(1, -13.6, BIANCO, 2, 2), s.d(-2, -13, NERO), s.d(2, -13, NERO), s.a(0, 8, 2.6, 200, 340, 1, BIANCO, s=0)
        with ic.cosa(ombra=False) as s:
            for x, y in ((-11, -12), (11, -14), (-12, -3), (12, -4)):
                s.p([(x, y - 3), (x + 1.8, y + 1), (x - 1.8, y + 1)], "acqua", b=1, t=1), s.e(x, y + 1, 1.8, mat="acqua", b=1, t=1, s=0)
            for v in (-1, 1):
                s.a(0, 0, 20, *((-24, 24) if v > 0 else (156, 204)), 1, AVORIO)
        with ic.cosa(0, 19, 0.6) as s:
            muso_savoy(s)


def savoy_incrocio(ic):
    """Da sopra: due quadricorpi uno di qua e uno di là, otto condotti che si scambiano di posto."""
    with ic.cosa(0, 0) as s:
        s.r(-17, -14, 9, 28, "arancio", b=2), s.r(8, -14, 9, 28, "arancio", b=2)
        for i in range(4):
            y = -10.4 + i * 7
            s.l(-11, y - 2.4, 9, y - 0.6, 2.8, "argento", b=1.4), s.l(11, y + 2.4, -9, y + 0.6, 2.8, "argento", b=1.4, t=0.8)
        for x in (-14, 14):
            s.r(x - 6, -8, 12, 16, "ottone", b=1.8, rad=1.4)
            for a in (-2.6, 2.6):
                for b in (-3.8, 3.8):
                    s.e(x + a, b, 2.2, mat="argento", b=1), s.e(x + a, b, 1.3, mat=NERO, s=0)
    with ic.cosa(0, 15) as s:
        s.r(-8, -3.6, 16, 7.4, "rosso", b=1.2), s.t(0.4, 0.2, "413", BIANCO)


def savoy_cugina(ic):
    """Dodge e Plymouth sulla bilancia: stesso peso, cartellini diversi."""
    with ic.cosa(0, 1) as s:
        s.r(-1.2, -15, 2.6, 30, "ottone", b=1), s.r(-7, 13, 14, 3.4, "ottone", b=1.2), s.r(-18, -13, 36, 2, "ottone", b=1), s.e(0, -15, 2.6, mat="ottone")
        for x in (-11, 11):
            s.l(x, -12, x - 7, -1, 1, "ottone"), s.l(x, -12, x + 7, -1, 1, "ottone")
    with ic.cosa(-11, 1, 0.46) as s:
        polara(s, "rosso")
    with ic.cosa(11, 1, 0.46) as s:
        savoy(s)
    with ic.cosa(0, 1) as s:
        for x, m in ((-11, "rosso"), (11, "bianco")):
            s.r(x - 9, 1, 18, 2.4, "ottone", b=1, t=0.6), s.p([(x - 5, 6), (x + 3, 6), (x + 6, 9), (x + 3, 12), (x - 5, 12)], "carta", b=1), s.d(x + 2.4, 8.6, NERO), s.l(x, 3, x + 2, 8, 1, NERO, s=0)
        s.t(-12, 9.4, "$$", ROSSO), s.t(9.6, 9.4, "$", c(VERDE, 6))


# ==================================================================================================== OLDSMOBILE 4-4-2 1966

def corpi(s, quanti=4):
    """Un quadricorpo da sopra."""
    s.r(-13, -13, 26, 26, "ottone", b=2.4, rad=3), s.r(-16, -4, 4, 8, "ottone", b=1.2), s.r(12, -3, 5, 3, "argento", b=1), s.e(0, 0, 1.6, mat="argento", b=1)
    for a in (-5.8, 5.8):
        for b in (-5.8, 5.8):
            s.e(a, b, 5, mat="argento", b=1.4), s.e(a, b, 3.8, mat=NERO, s=0), s.r(a - 3.4, b - 0.5, 7, 1, "ottone", b=0, s=0)


def olds_km(ic, g):
    """La sigla, un pezzo alla volta: quattro bocche, quattro marce, due scarichi, e l'auto intera."""
    if g == 0:
        with ic.cosa(0, 0, 1.06) as s:
            corpi(s)
        with ic.cosa(12, 11) as s:
            s.e(0, 0, 5.4, mat="rosso", b=2), s.t(0.4, 0.4, "4", BIANCO)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # la leva e la griglia delle marce
            s.piena([(-13, 14), (-9, 5), (9, 5), (13, 14)], "nero", b=3, t=0.8), s.l(0, 8, 1.6, -6, 3, "argento"), s.e(2, -9, 8, mat="bianco", b=4)
            s.via([(-2, -12.4), (-2, -5.4)], 1, NERO, s=0), s.via([(5, -12.4), (5, -5.4)], 1, NERO, s=0), s.via([(-2, -9), (5, -9)], 1, NERO, s=0)
        with ic.cosa(12, 11) as s:
            s.e(0, 0, 5.4, mat="rosso", b=2), s.t(0.4, 0.4, "4", BIANCO)
    elif g == 2:
        with ic.cosa(0, -2) as s:             # la coda: due terminali che soffiano
            s.r(-20, -14, 40, 13, "oro", b=2.6), s.r(-18, -9, 9, 5, "rosso", b=1.2), s.r(9, -9, 9, 5, "rosso", b=1.2), s.r(-22, -3, 44, 5, "argento", b=1.6), s.r(-7, -11, 14, 8, MAT["carta"][5]), scritta(s, 0, -7, "442", NERO)
            for v in (-1, 1):
                s.r(v * 11 - 3.4, 3, 7, 5, "acciaio", b=1.6), s.e(v * 11, 8.4, 3.8, 2.6, "argento", b=1), s.e(v * 11, 8.4, 2.4, 1.4, NERO, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for v in (-1, 1):
                s.nuvola([(v * 11, 11, 2.6), (v * 13, 14, 3.4), (v * 10, 16, 3)], "nuvola", b=3)
        with ic.cosa(0, 11) as s:
            s.e(0, 0, 5.4, mat="rosso", b=2), s.t(0.4, 0.4, "2", BIANCO)
    else:
        terra(ic, 13)
        with ic.cosa(0, -9) as s:             # lo stemma
            s.r(-15, -5, 30, 10, "argento", b=1.6, rad=1), s.r(-13.6, -3.6, 27.2, 7.4, NERO, s=0), s.t(-9, 0.2, "4", CORALLO), s.t(0.4, 0.2, "4", BIANCO), s.t(9.6, 0.2, "2", ACQUA), s.d(-5, 0, "argento", 2, 1), s.d(4, 0, "argento", 2, 1)
        with ic.cosa(0, 14, 0.94) as s:
            olds(s, "oro")


def olds_passo(ic, g):
    """In curva sta piatta: la livella sul cruscotto, la barra che fa la differenza, i tornanti incoronati, le rotaie."""
    if g == 0:
        with ic.cosa(0, 0) as s:              # la livella: la bolla in mezzo
            s.r(-18, -6, 36, 13, "giallo", b=2, rad=1.4), s.r(-9, -3.4, 18, 7.4, "nero", b=1), s.r(-8, -2.4, 16, 5.4, "verde", b=2, t=1.4, s=0), s.e(0, 0.2, 3, 2, "bianco", b=1.6, t=1, s=0), s.r(-4, -2.4, 1, 5.4, NERO, s=0), s.r(3.4, -2.4, 1, 5.4, NERO, s=0), s.e(-14, 0.4, 1.8, mat="nero"), s.e(14, 0.4, 1.8, mat="nero")
        with ic.cosa(0, -6, 0.6) as s:
            olds(s, "oro")
        with ic.cosa(ombra=False) as s:
            freccia(s, [(-13, 11), (0, 15), (12, 11)], 2, "bianco", 3.4)
    elif g == 1:
        with ic.cosa(0, 1) as s:              # il ponte, le due ruote e la barra rossa davanti
            for v in (-1, 1):
                s.r(v * 16 - 4, -13, 8, 26, "gomma", b=2.4), s.r(v * 16 - 4, -13, 8, 26, "gomma", b=2.4, s=0)
                for i in range(6):
                    s.r(v * 16 - 3.4, -11 + i * 4.2, 6.8, 1, MAT["gomma"][5], s=0)
            s.r(-13, -3, 26, 5, "ferro", b=1.8, t=0.6), s.e(0, -0.6, 7, mat="ferro", b=3, t=0.8)
            for a in range(0, 360, 45):
                s.d(*[q - 0.5 for q in giro(0, -0.6, 5, a)], "argento")
            s.via([(-10, -9), (-10, 8), (10, 8), (10, -9)], 3, "rosso", b=1.6)
            for v in (-1, 1):
                s.e(v * 10, -9, 2.4, mat="argento", b=1)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-24, 6), (-8, -8), (6, 0), (24, -12), (24, 24), (-24, 24)], c(CIPRESSO, 3), s=0)
            p = [(-20, 18), (12, 14), (16, 10), (10, 7), (-8, 5), (-11, 1), (-6, -2), (8, -4)]
            s.via(p, 5, c(ASFALTO, 5), s=0), s.via(p, 1, AMBRA, s=0)
        with ic.cosa(-3, 17, 0.66) as s:
            olds(s, "oro")
        with ic.cosa(6, -8) as s:
            corona(s, 0, 4, 16, 11)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for i in range(6):                # le traversine
                y = -6 + i * i * 0.95 + i
                w = 5 + (y + 8) * 0.78
                s.r(-w, y, 2 * w, 1.6 + i * 0.5, MAT["mogano"][3], s=0)
            for v in (-1, 1):
                s.p([(v * 2.6, -9), (v * 3.6, -9), (v * 18, 22), (v * 13, 22)], c(CROMO, 10), s=0)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for v in (-1, 1):
                s.l(v * 6, 4, v * 20, 19, 3, AMBRA, s=0)
        with ic.cosa(0, 11, 0.86) as s:       # il muso
            zampe(s, 13), s.p([(-9.4, -12), (-7, -17.6), (-5, -18.4), (5, -18.4), (7, -17.6), (9.4, -12)], "nero", b=2, t=0.8), s.p([(-7.8, -12.4), (-5.8, -16.8), (5.8, -16.8), (7.8, -12.4)], "vetro", b=1.4, t=0.6)
            s.p([(-16, -10), (-14.6, -13), (14.6, -13), (16, -10), (15, -3), (-15, -3)], "oro", b=2.4), s.r(-14, -10.4, 28, 5.4, NERO, s=1), s.r(-4, -8.4, 8, 1.4, "argento", b=0)
            for v in (-1, 1):
                for x in (11.6, 7):
                    s.e(v * x, -7.8, 2.2, mat="argento", b=1), s.e(v * x, -7.8, 1.4, mat=BIANCO, s=0)
            s.r(-16, -4.6, 32, 2.6, "argento", b=1.2)


def olds_tre(ic):
    """Tre Rochester in fila, tre filtri di spugna, e la sigla."""
    with ic.cosa(0, 6) as s:
        s.p([(-18, 5), (18, 5), (15, 0), (-15, 0)], "bronzo", b=1.6)
        for x in (-10.6, 0, 10.6):
            s.r(x - 4, -8, 8, 8.4, "ottone", b=1.6), s.d(x - 2, -4.4, MAT["ottone"][6], 3, 1), s.r(x - 1, -1.6, 2, 1, NERO, s=0)
        s.via([(-13, -3), (13, -3)], 1, "argento", s=0)
        for x in (-12.4, 0, 12.4):            # ognuno con il suo filtro di spugna
            s.r(x - 5.4, -16, 11, 8, "nero", b=1.4, t=1.4), s.r(x - 6, -9, 12, 1.6, "acciaio", b=0)
            for i in range(8):
                s.d(x - 4.4 + (i % 4) * 2.4 + (i // 4), -14 + (i // 4) * 2.4, c(ASFALTO, 11))
            s.piena([(x - 6, -15.6), (x - 4, -19), (x + 4, -19), (x + 6, -15.6)], "ferro", b=1.4, t=0.8), s.r(x - 2, -21.6, 4, 2.8, "argento", b=1)
    with ic.cosa(0, 15) as s:
        s.r(-8, -3.6, 16, 7.4, "rosso", b=1.2), s.t(0.4, 0.2, "L69", BIANCO)


def olds_tigre(ic):
    """La GTO in coda, il guinzaglio, e la coda a strisce che spunta dal baule."""
    with ic.cosa(2, -4, 0.78) as s:
        gto(s, "blu")
    with ic.cosa(ombra=False) as s:
        s.curva([(17, -8), (21, -1), (12, 3), (-8, 2), (-16, 6)], 1.8, "cuoio", t=1)
    with ic.cosa(-2, 17, 0.88) as s:
        olds(s, "oro")
    with ic.cosa(-14, -8) as s:               # la coda della tigre
        p = [(3, 5), (-2, 3), (-4, -3), (-1, -7)]
        s.curva(p, 4, "arancio", t=0.4)
        for x, y in morbida(p)[2::5]:
            s.r(x - 2, y - 0.6, 4, 1.2, NERO, s=0)
        s.e(-1, -8, 2.2, mat=NERO, s=0)


# ==================================================================================================== CHEVROLET CORVETTE 1968

def pesce(s, mat="acciaio", bocca=False):
    """Uno squalo di profilo, il muso a destra: 38 pixel."""
    s.p([(-2, -6), (-5, -14), (5, -7)], mat, b=1.6), s.p([(-15, -1), (-21, -9), (-17, 0), (-20, 7), (-13, 2)], mat, b=1.6)
    s.piena([(-16, 0), (-8, -5.4), (4, -7), (13, -4.6), (19, 0), (12, 4), (0, 5.6), (-9, 3)], mat, b=3.4), s.piena([(-10, 2.4), (2, 2.4), (13, 1.6), (15, 3), (8, 5), (0, 5.6)], "bianco", b=1.4, s=0), s.p([(1, 4), (-4, 12), (6, 5)], mat, b=1.4)
    s.d(12, -2.6, NERO, 2, 2), s.d(12, -2.6, BIANCO)
    for i in range(3):
        s.l(4 + i * 2, -2.6, 3.4 + i * 2, 1.4, 1, MAT[mat][1], s=0)
    if bocca:
        s.p([(17.4, 1), (9, 2), (12, 6.4), (15.4, 5)], "granata", b=0)
        for x in (10.4, 12.6, 14.8):
            s.p([(x - 1, 1.8), (x + 1, 1.6), (x, 3.8)], BIANCO, s=0)


def acqua_(ic, y, tono=5):
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.metti(s.V > y + np.sin(s.U * 0.6) * 0.9, c(MARE, tono), s=0), s.metti(np.abs(s.V - y - np.sin(s.U * 0.6) * 0.9) < 0.8, c(MARE, tono + 6), s=0)
        for k in range(3):
            s.metti((np.abs(s.V - y - 4 - k * 4 - np.sin(s.U * 0.5 + k * 2) * 0.8) < 0.5) & (np.mod(s.U + k * 7, 13) < 7), c(MARE, tono + 3), s=0)


def squalo_velocita(ic, g):
    """La pinna, poi le ombre sotto, poi lui, poi la Corvette con la sua bocca."""
    if g == 0:
        with ic.cosa(0, 8) as s:
            s.piena([(-9, 0), (-6, -9), (2, -18), (5, -17), (4, -8), (8, 0)], "arancio", b=3), s.l(3, -12, 2, -3, 1, MAT["arancio"][1], s=0)
        acqua_(ic, 7)
        for x, y in ((-13, 5), (-15, 3), (12, 5), (14, 3), (11, 2)):
            ic.pixel(x, y, BIANCO)
    elif g == 1:
        acqua_(ic, -9, 4)
        with ic.cosa(-1, 4, 0.98) as s:
            pesce(s)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, y in ((11, -14), (-11, -13)):
                s.via([(x - 3, y - 1), (x, y), (x + 3, y - 1)], 1, BIANCO, s=0)
            for x, y, m in ((-13, 14, "giallo"), (-7, 16, "giallo"), (13, 13, "giallo")):          # chi scappa
                s.e(x, y, 2.4, 1.4, m, b=1), s.p([(x + 2, y), (x + 4, y - 1.6), (x + 4, y + 1.6)], m, b=0)
    elif g == 2:
        acqua_(ic, 4, 4)
        with ic.cosa(0, 0, 0.98, rot=-26) as s:
            pesce(s, "acciaio", True)
        for x, y in ((-12, 4), (-9, 1), (-16, 2), (-6, 7), (9, 8), (4, 9), (-14, 0)):
            ic.pixel(x, y, BIANCO), ic.pixel(x + 1, y, c(MARE, 11))
    else:
        terra(ic, 13)
        scia(ic, ((-20, -1, 9), (-20, 3, 6), (-20, 7, 10), (-20, 11, 6)), ACQUA)
        with ic.cosa(1, 14, 1.0) as s:
            squalo(s, "acciaio")
            s.p([(20.6, -6), (13.6, -5.4), (15.6, -2.8), (19.6, -3)], "granata", b=0)
            for x in (15.4, 17.4, 19.2):
                s.p([(x - 0.9, -5.4), (x + 0.9, -5.6), (x, -3.8)], BIANCO, s=0)
            s.d(16, -8, NERO, 2, 1)
        with ic.cosa(0, -10) as s:            # in cima alla catena
            corona(s, 0, 3, 14, 9)


def squalo_quarto(ic, g):
    """Si tolgono i pannelli, si alzano i fari, si scopre il triangolo, si legge la targhetta."""
    if g == 0:
        terra(ic, 13)
        for v, a in ((-1, -20), (1, 14)):     # i due pannelli per aria
            with ic.cosa(v * 9 - 2, -9 - v * 2, rot=a) as s:
                s.p([(-6, -2.4), (6, -3), (7, 2), (-6, 2.4)], "arancio", b=1.4, t=0.6), s.via([(-4, -1), (4, -1.4)], 1, BIANCO, s=0)
        with ic.cosa(0, 14, 0.96) as s:
            squalo(s, "arancio", tetto=False)
        for x in (-10, 4):
            ic.pixel(x, -3, AVORIO), ic.pixel(x, -5, AVORIO)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for v in (-1, 1):
                s.p([(v * 10, -3), (v * 1, 22), (v * 24, 22)], c(PAGLIA, 12), s=0)
        with ic.cosa(0, 9, 1.04) as s:        # di fronte, gli occhi appena svegli
            zampe(s, 14.4, 6), s.p([(-8.4, -10), (-6, -14.6), (6, -14.6), (8.4, -10)], "nero", b=1.4, t=0.8)
            s.piena([(-17, -5), (-15.4, -10.4), (-11, -11.6), (-6, -9.4), (0, -10), (6, -9.4), (11, -11.6), (15.4, -10.4), (17, -5), (14, -2.4), (0, -1.6), (-14, -2.4)], "blu", b=3.4), s.p([(-3, -9.4), (0, -11), (3, -9.4), (2.4, -4), (-2.4, -4)], "blu", b=1.2, t=1)
            for v in (-1, 1):
                s.r(v * 9.6 - 4, -15, 8, 5, "blu", b=1.2, t=0.8), s.e(v * 9.6 - 1.9, -12.6, 1.7, mat=BIANCO), s.e(v * 9.6 + 1.9, -12.6, 1.7, mat=BIANCO), s.p([(v * 3.6, -4.6), (v * 13, -5), (v * 11.6, -2.8), (v * 4, -2.6)], NERO, s=0)
            s.r(-14, -5.8, 28, 1.4, "argento", b=0, t=1)
    elif g == 2:
        with ic.cosa(0, 1) as s:              # il filtro, da sopra
            m = morbida([(-15, -9), (-10, -13), (10, -13), (15, -9), (13, -4), (4, 11), (0, 14), (-4, 11), (-13, -4)], True)
            s.p([(a * 1.1, b * 1.1) for a, b in m], "rosso", b=1.4), s.p(m, "argento", b=5, t=0.6), s.p([(a * 0.66, b * 0.66 - 0.6) for a, b in m], "argento", b=1.4, t=1.2)
            for x, y in ((-8, -7), (8, -7), (0, 7)):
                s.e(x, y, 2.4, mat="argento", b=1.4), s.d(x - 0.5, y - 0.5, NERO)
            s.r(-6, -4.4, 12, 5, "rosso", b=1), s.t(0.4, -1.6, "427", BIANCO)
        luccica(ic, 11, -11), luccica(ic, -10, -3, 1)
    else:
        with ic.cosa(0, 4) as s:
            for x, h in ((-15, 16), (-5, 22), (6, 21), (15, 17)):
                fiamma(s, x, 12, 11, h)
        with ic.cosa(0, -6) as s:
            s.r(-13, -6, 26, 11, "argento", b=1.6, rad=1), s.r(-11.6, -4.6, 23.2, 8.4, NERO, s=0), s.t(0.6, 0, "435", CORALLO, 1), s.d(-9, -1, AMBRA, 2, 1), s.d(8, -1, AMBRA, 2, 1)
        with ic.cosa(0, 17, 0.86) as s:
            squalo(s, "rosso", fari=True)


def squalo_sportello(ic):
    """Piove: lo sportello davanti al parabrezza si alza, e sotto ci sono le spazzole."""
    with ic.cosa(0, 0) as s:
        s.p([(-17, 2), (-11, -13), (11, -13), (17, 2)], "vetro", b=2.4), s.a(-5, 4, 14, 215, 330, 2, MAT["vetro"][5], s=0)
        s.piena([(-21, 6), (-16, 3), (16, 3), (21, 6), (20, 15), (-20, 15)], "arancio", b=3), s.r(-14, 4, 28, 4, NERO, s=1), s.p([(-14, 8), (14, 8), (16, 12), (-16, 12)], "arancio", b=1.6, t=1.2)
        for x, u, v in ((-9, -3, -9), (4, 10, -9)):
            s.l(x, 5, u, v, 1.4, "nero", t=1.4), s.l(u - 6, v - 1.6, u + 3, v + 1.4, 1.6, "nero", t=2)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        for i in range(13):
            x, y = -19 + (i * 17) % 38, -17 + (i * 7) % 17
            s.l(x, y, x - 1.4, y + 3, 1, ACQUA, s=0)


def squalo_razza(ic):
    """La razza sopra, lo squalo sotto, lo stesso fondale."""
    with ic.cosa(0, -9) as s:                 # la razza
        s.curva([(-6, 0), (-13, 2), (-19, -1)], 1.4, "petrolio", t=0.6), s.piena([(9, 0), (3, -4), (-1, -9), (-6, -2), (-6, 2), (-1, 9), (3, 4)], "petrolio", b=3, t=0.6), s.d(5, -2, AMBRA), s.d(5, 2, AMBRA)
    with ic.cosa(1, 4, 0.7) as s:
        corvette(s, "argento")
    with ic.cosa(1, 18, 0.88) as s:
        squalo(s, "arancio")
    for x, y in ((14, -12), (16, -15), (13, -17), (-15, 6), (-17, 3)):
        ic.pixel(x, y, ACQUA)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("jeb", "tom", "juan", "phyllis", "patty", "sarge",
           "deluxe_km", "deluxe_cavalli", "deluxe_sceriffo", "deluxe_dora", "lancer_colori", "lancer_quarto", "lancer_levetta", "lancer_rossetto",
           "bird_salotto", "bird_decollo", "bird_parata", "bird_quattro", "savoy_quarto", "savoy_vinte", "savoy_incrocio", "savoy_cugina",
           "olds_km", "olds_passo", "olds_tre", "olds_tigre", "squalo_velocita", "squalo_quarto", "squalo_sportello", "squalo_razza")
