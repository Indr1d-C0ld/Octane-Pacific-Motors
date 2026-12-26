#!/usr/bin/env python3
"""Le icone degli obiettivi della sesta ondata: sei rivali (Ernie, Barbara, Steve, Mitch, Ron, Phil) e sei auto (Chevrolet Master De Luxe '38, Ford Victoria '51, Mercury Custom '56, Plymouth Fury '62,
Ford Fairlane 500 '64, Ford Galaxie 500 7-Litre '66).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CREMA, LUCI, MARE, MAT, NERO, ROSSO, VERDE_VIVO, alloro, bandiera, c, candela, corona, fiamma, giro, luccica, moneta, pila, pistone, scacchi,
                       stellato, terra)
from traguardi_ondata2 import giu, gomma, scia
from traguardi_ondata3 import quadricorpo
from traguardi_ondata4 import deluxe, savoy
from traguardi_ondata5 import LETTERE, finestre, ogiva, victoria

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"nonna_km": ("salotto", "prato", "ovale", "alba"), "nonna_cavalli": ("marche", "ovale", "sale", "fuoco"), "scatola_quarto": ("mare", "salotto", "marche", "notte"),
                              "scatola_stile": ("salotto", "marche", "ovale", "alba"), "saetta_km": ("marche", "mare", "salotto", "prato"), "saetta_velocita": ("salotto", "notte", "alba", "fuoco"),
                              "furia_quarto": ("prato", "marche", "ovale", "fuoco"), "furia_vinte": ("marche", "salotto", "alba", "notte"), "ragioniere_giri": ("marche", "mare", "ovale", "fuoco"),
                              "ragioniere_quarto": ("prato", "marche", "mare", "alba"), "litri_velocita": ("salotto", "prato", "notte", "alba"), "litri_cavalli": ("marche", "notte", "ovale", "fuoco")}.items() for g, q in enumerate(v)}

LETTERE = {**LETTERE, "7": "### ..# .#. .#. .#.".split(), "V": "#.# #.# #.# #.# .#.".split(), "F": "### #.. ##. #.. #..".split()}


def scritta(s, x, y, testo, col=AVORIO):
    """x, y è il centro; lettere 3 × 5."""
    g = [LETTERE[v] for v in testo]
    u = x - (sum(len(q[0]) + 1 for q in g) - 1) / 2
    for q in g:
        s.mappa(round(u), y - 2.5, q, {"#": col})
        u += len(q[0]) + 1


# ==================================================================================================== I RIVALI

def copertone(s, q=16, fascia=True):
    """Un pneumatico visto di fronte, senza cerchio."""
    s.e(0, 0, q, mat="gomma", b=3)
    for i in range(20):
        x, y = giro(0, 0, q - 0.6, i * 18)
        s.d(x - 0.5, y - 0.5, MAT["gomma"][5])
    if fascia:
        s.a(0, 0, q * 0.7, 0, 360, q * 0.2, "bianco", s=0)
    s.a(0, 0, q * 0.52, 0, 360, 1.4, "gomma", t=1.6, s=0), s.togli(s.M_e(0, 0, q * 0.47))


def bombola(s, col="giallo"):
    """La bomboletta di vernice: alta 26, la base in y = 13."""
    s.r(-6, -7, 12, 20, col, b=3), s.r(-6, -7, 12, 2, "argento", b=1), s.r(-6, 11.4, 12, 2, "argento", b=1), s.piena([(-5.4, -7), (-3, -11), (3, -11), (5.4, -7)], "argento", b=1.6), s.r(-2, -14, 4, 3.4, "bianco", b=1)
    s.r(-6, -1, 12, 7, "bianco", b=2), s.e(0, 2.4, 2.6, mat=col, b=1)


def ernie(ic, g):
    """La bottega del gommista: il pneumatico, la bomboletta gialla, il cromo, la paga che finisce nella vernice."""
    if g == 0:
        with ic.cosa(-1, 0) as s:
            copertone(s, 16)
        with ic.cosa(8, 7, rot=-38) as s:     # la leva, infilata nel tallone
            s.r(-13, -1.6, 24, 3.4, "acciaio", b=1.2), s.piena([(-13, -2), (-18, -4), (-19, -1), (-13, 1.8)], "acciaio", b=1), s.r(8, -2, 5, 4.2, "rosso", b=1.2)
    elif g == 1:
        with ic.cosa(5, 3, rot=16) as s:
            bombola(s)
        with ic.cosa(ombra=False) as s:       # il getto
            s.nuvola([(-1, -13, 2), (-5, -13, 3.4), (-11, -12, 5), (-15, -8, 3.6), (-14, -15, 3.4)], "giallo", b=3, t=0.6)
        for x, y in ((-8, -4), (-13, -2), (-17, 0), (-5, -6)):
            ic.pixel(x, y, AMBRA)
        with ic.cosa(ombra=False) as s:       # e il gesto di agitarla
            s.a(5, 3, 17, -30, 20, 1.2, "bianco"), s.a(5, 3, 17, 150, 185, 1.2, "bianco")
    elif g == 2:
        with ic.cosa(0, 0) as s:              # la coppa ruota, uno specchio
            s.e(0, 0, 16.4, mat="argento", b=2), s.e(0, 0, 13, mat="argento", b=3, t=-1.2), s.metti(s.M_e(0, 0, 9.4) & (s.V < 0), c(CIELO, 8), s=0), s.metti(s.M_e(0, 0, 9.4) & (s.V >= 0), "bronzo", 3, s=0), s.l(-9, 0, 9, 0, 1, BIANCO, s=0)
            for i in range(10):
                x, y = giro(0, 0, 13.4, i * 36)
                s.e(x, y, 1.2, mat="nero", b=0.6)
            s.e(0, 0, 4, mat="argento", b=2, t=1)
        luccica(ic, -9, -10, 3), luccica(ic, 11, 8)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 11, 48, 14, "legno", b=1, t=-1)
        with ic.cosa(-9, 0) as s:             # il silo
            s.r(-7, -12, 14, 25, "argento", b=4), s.piena([(-7.6, -11), (-4, -17), (4, -17), (7.6, -11)], "rosso", b=2)
            for y in (-7, -1, 5):
                s.r(-7, y, 14, 1, MAT["argento"][1], s=0)
        with ic.cosa(9, 3) as s:              # il granaio
            s.p([(-9, 10), (-9, -4), (-5, -10), (4, -10), (9, -4), (9, 10)], "granata", b=1.6, t=0.8), s.via([(-10, -4), (-5.4, -10.6), (4.4, -10.6), (10, -4)], 2, "bianco"), s.r(-4.4, 0, 9, 10, "bianco", b=0.6), s.r(-3, 1.4, 6.2, 8.6, "granata", b=0.6, s=0), s.l(-3, 1.4, 3, 10, 1, BIANCO, s=0), s.l(3, 1.4, -3, 10, 1, BIANCO, s=0)
        with ic.cosa(-1, 14) as s:            # e lui che ci arriva dentro il grano
            s.nuvola([(-8, 2, 4), (-2, 0, 5), (5, 1, 4.4), (10, 3, 3)], "giallo", b=3)
        for x, y in ((-7, 10), (2, 10), (8, 12), (-3, 8), (-12, 13)):
            ic.pixel(x, y, CREMA)


def bobina(s, q=14, a=0, m="argento"):
    s.e(0, 0, q, mat=m, b=2)
    for i in range(3):
        x, y = giro(0, 0, q * 0.54, a + i * 120)
        s.e(x, y, q * 0.3, mat="nero", b=1, t=0.6)
    s.e(0, 0, q * 0.17, mat=NERO, s=0)


def pellicola(s, punti, w=7):
    """Il nastro, coi fori ai bordi."""
    from traguardi import morbida
    s.curva(punti, w, "nero", t=1.2)
    p = morbida(punti)
    for i in range(2, len(p) - 1, 3):
        (x0, y0), (x1, y1) = p[i - 1], p[i + 1]
        a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for v in (-90, 90):
            x, y = giro(p[i][0], p[i][1], w * 0.32, a + v)
            s.d(x - 0.5, y - 0.5, AVORIO)


def barbara(ic, g):
    """La cabina di proiezione: le due bobine, il fascio sfocato, il fotogramma che brucia, il cartello di fine."""
    if g == 0:
        with ic.cosa(-8, -6) as s:
            bobina(s, 11, 20)
        with ic.cosa(8, 7) as s:
            bobina(s, 11, 70, "ottone")
        with ic.cosa() as s:                  # le frecce del passaggio
            s.a(0, 0, 18, -72, -28, 2, "giallo"), s.a(0, 0, 18, 108, 152, 2, "giallo")
            for a in (-26, 154):
                x, y = giro(0, 0, 18, a)
                s.p([giro(x, y, 4, a + 90), giro(x, y, 4, a - 20), giro(x, y, 4, a + 200)], "giallo", b=1)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-2, -5), (24, -19), (24, 15), (-2, 1)], c(CIELO, 9), s=0), s.p([(-2, -4), (24, -13), (24, 9), (-2, 0)], c(LUCI, 13), s=0)
        with ic.cosa(12, -2, ombra=False, filo=False) as s:      # il cuore, visto due volte
            for d, m in ((-3, "acqua"), (2, "rosso")):
                s.piena([(d, 6), (d - 7, -1), (d - 5, -6), (d, -3), (d + 5, -6), (d + 7, -1)], m, b=1.4)
        with ic.cosa(-9, 5) as s:             # il proiettore
            s.r(-8, -9, 15, 13, "ferro", b=1.8, t=1), s.r(6, -7, 5, 7, "ottone", b=1.2), s.e(0, -2.6, 3.4, mat="acciaio", b=1), s.e(-6, -14, 5.4, mat="argento", b=1.4), s.e(5, -13, 4.4, mat="argento", b=1.4), s.e(-6, -14, 1.4, mat=NERO, s=0), s.e(5, -13, 1.2, mat=NERO, s=0), s.p([(-5, 4), (4, 4), (8, 13), (-9, 13)], "ferro", b=1.4)
    elif g == 2:
        with ic.cosa(0, 0, rot=-8) as s:
            s.r(-19, -12, 38, 24, "nero", b=1, t=1.4), s.r(-13, -8, 26, 16, "carta", b=1)
            for i in range(9):
                s.r(-17.6 + i * 4.3, -11, 2, 2, AVORIO, s=0), s.r(-17.6 + i * 4.3, 9, 2, 2, AVORIO, s=0)
            s.nuvola([(0, 0, 5.6), (4, -3, 3.6), (-4, 3, 4), (3, 4, 3.4)], "arancio", b=1.4), s.nuvola([(0, 0, 4), (3.6, -2.4, 2.4), (-3, 2.6, 2.6), (2.6, 3, 2)], NERO, b=0, s=0)
        with ic.cosa(3, 0, ombra=False) as s:
            fiamma(s, 0, 2, 12, 17), fiamma(s, -8, 6, 7, 10)
    else:
        with ic.cosa(ombra=False) as s:       # il sipario
            for v in (-1, 1):
                s.piena([(v * 20, -17), (v * 9, -17), (v * 12, -4), (v * 18, 6), (v * 17, 16), (v * 21, 16)], "rosso", b=2)
                for k in (13, 16.6):
                    s.l(v * k, -15, v * (k + 2.6), 0, 1, MAT["rosso"][1], s=0)
            s.r(-20, -20, 40, 5, "rosso", b=1.6)
            for i in range(9):
                s.d(-18.6 + i * 4.4, -15, AMBRA, 2, 2)
        with ic.cosa(0, -2) as s:
            s.r(-12, -8, 24, 16, "nero", b=1.4, t=0.6), s.t(0, 0, "FINE", BIANCO)
        with ic.cosa(0, 13) as s:             # i popcorn che ha perso
            s.nuvola([(-4, -5, 2.6), (0, -6, 3), (4, -5, 2.6)], "carta", b=1.6), s.p([(-6, -4), (6, -4), (4.4, 7), (-4.4, 7)], "bianco", b=1.2)
            for x in (-3, 0.6, 4):
                s.l(x, -4, x * 0.74, 7, 1.4, "rosso", s=0)


def pacco(s, w=20, h=16, mat="sabbia"):
    s.r(-w / 2, -h / 2, w, h, mat, b=1.8), s.r(-1, -h / 2, 2, h, "rosso", b=0, s=0), s.r(-w / 2, -1.4, w, 2, "rosso", b=0, s=0), s.r(-w / 2, -h / 2, w, 1, MAT[mat][5], s=0)


def tanica(s, mat="rosso"):
    s.p([(-10, -7), (-5, -12), (10, -12), (10, 13), (-10, 13)], mat, b=2.4), s.l(-6, -4, 6, 9, 1.4, mat, s=0, t=-1.4), s.l(6, -4, -6, 9, 1.4, mat, s=0, t=-1.4), s.l(-9, -10, -14, -16, 3, "giallo"), s.a(4, -12, 4, 180, 360, 2, mat)


def steve(ic, g):
    """Le consegne: il pacco con l'orologio, i galloni segnati sul taccuino, la firma, il pacco che non è arrivato."""
    if g == 0:
        with ic.cosa(-2, 4) as s:
            pacco(s, 28, 20), s.r(-12, 2, 8, 5, "bianco", b=0.6), s.d(-11, 4, NERO, 5, 1)
        with ic.cosa(9, -8) as s:
            s.e(0, 0, 8.6, mat="ottone", b=1.6), s.e(0, 0, 6.4, mat=MAT["carta"][5], s=0), s.l(0, 0, 0, -5, 1.2, NERO, s=0), s.l(0, 0, 3.4, 2, 1.2, ROSSO, s=0)
            for a in range(0, 360, 90):
                s.d(*(q - 0.5 for q in giro(0, 0, 5.4, a)), NERO)
    elif g == 1:
        with ic.cosa(-7, 2) as s:
            tanica(s)
        with ic.cosa(8, 1, rot=8) as s:       # quattro tacche e una di traverso
            s.r(-8, -12, 16, 23, "carta", b=1), s.r(-8, -12, 16, 3, "cuoio", b=0.6)
            for y in (-3, 5):
                for i in range(4):
                    s.l(-5 + i * 3, y - 3, -5 + i * 3, y + 3, 1, c(MARE, 5), s=0)
                s.l(-6.4, y + 2, 5.4, y - 2, 1, ROSSO, s=0)
    elif g == 2:
        with ic.cosa(0, 1) as s:              # la cartella con la bolla
            s.r(-13, -15, 26, 31, "legno", b=1.6), s.r(-11, -11, 22, 25, "carta", b=0.8), s.r(-5, -18, 10, 5, "argento", b=1.2)
            for y in (-7, -4, -1):
                s.r(-8, y, 16 - (y % 3) * 3, 1, c(ASFALTO, 9), s=0)
            s.r(-8, 9, 16, 1, NERO, s=0), s.curva([(-7, 7), (-4, 2), (-3, 7), (0, 3), (2, 7), (4, 4), (7, 6)], 1.2, c(MARE, 6), s=0), s.t(-7, 6, "+", ROSSO)
        with ic.cosa(11, -1, rot=36) as s:
            s.r(-1.4, -13, 3, 17, "blu", b=1.2), s.p([(-1.4, 4), (1.6, 4), (0, 8)], "oro", b=0.8)
    else:
        with ic.cosa(ombra=False) as s:       # la buca delle lettere, e il pacco che vola via con le ali
            for y, w in ((-10, 5), (-5, 7), (0, 4)):
                s.r(-21, y, w, 1, BIANCO, s=0)
        with ic.cosa(3, -6, rot=-14) as s:
            for v in (-1, 1):
                s.piena([(v * 9, 2), (v * 13, -9), (v * 20, -12), (v * 19, -5), (v * 16, 1)], "bianco", b=2.4), s.l(v * 12, -2, v * 18, -6, 1, MAT["bianco"][1], s=0)
            pacco(s, 19, 14)
        with ic.cosa(-3, 12) as s:            # il timbro
            s.r(-16, -4, 32, 9, "rosso", b=1), s.r(-14.6, -2.8, 29.4, 6.6, "carta", b=0, s=0), s.t(0, 0.6, "PERSO", ROSSO)


def pistola(s):
    """La pistola della pompa: il becco in basso a sinistra."""
    s.curva([(-3, -2), (-10, 0), (-15, 7), (-16, 13)], 3.6, "argento"), s.piena([(-5, -7), (4, -8), (10, -3), (9, 3), (0, 3), (-5, 1)], "rosso", b=2.6), s.a(3, 3, 5.4, 10, 170, 2, "rosso", t=-0.6), s.l(0, 2, 2, 6, 1.4, "argento"), s.curva([(9, -1), (16, -2), (17, 8), (11, 15)], 3, "nero", t=1.2)


def mitch(ic, g):
    """L'incrocio: la pistola, le otto candele, il semaforo che lui guarda tutto il giorno, la pompa vuota."""
    if g == 0:
        with ic.cosa(0, -4) as s:
            pistola(s)
        with ic.cosa(ombra=False) as s:
            s.piena([(-16, 11), (-13.4, 16), (-16, 19), (-18.6, 16)], "giallo", b=1.6)
    elif g == 1:
        for i, x in enumerate((-14, -5, 4, 13)):
            with ic.cosa(x, 2 - (i % 2) * 3, 0.92) as s:
                candela(s, 0, 0, scintilla=1 if i % 2 else 0)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            s.r(-1.6, 14, 3.4, 8, "ferro"), s.r(-8, -18, 16, 33, "giallo", b=2, rad=2)
            for k, (y, col) in enumerate(((-11.6, c(LUCI, 1)), (-1.6, c(ASFALTO, 5)), (8.4, VERDE_VIVO))):
                s.e(0, y, 4.8, mat="nero", b=1), s.e(0, y, 3.8, mat=col, s=0), s.a(0, y - 0.6, 5.6, 200, 340, 1.6, "giallo", t=-1)
        ic.alone(0, 8, 12, 1)
        luccica(ic, -1, 7, 2, BIANCO)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for a in (-24, 0, 24):
                    x0, y0 = giro(0, 8.4, 11, a if v > 0 else 180 - a)
                    x1, y1 = giro(0, 8.4, 15, a if v > 0 else 180 - a)
                    s.l(x0, y0, x1, y1, 1.2, VERDE_VIVO, s=0)
    else:
        with ic.cosa(-2, 1) as s:             # la pompa col globo spento
            s.e(0, -16, 5, mat="nuvola", b=2, t=-1), s.r(-8, -11, 16, 25, "bosco", b=2.4), s.r(-10, 13, 20, 4, "ferro", b=1.2), s.r(-6, -9, 12, 8, MAT["carta"][5], s=0), s.t(0, -4.6, "0.0", ROSSO), s.curva([(8, -3), (14, -4), (14, 6), (10, 10)], 2, "nero", t=1.2)
        with ic.cosa(2, 8, rot=-10) as s:     # il cartello appeso
            s.r(-13, -4, 26, 9, "carta", b=1), scritta(s, 0, 0.6, "VUOTA", ROSSO)


def barattolo_pesche(s, schiaccia=0.0):
    """La scatoletta della conserviera, alta 20."""
    h = 10 - schiaccia
    s.r(-9, -h, 18, h * 2, "argento", b=3), s.e(0, h, 9, 2.6, "argento", b=1), s.r(-9, -h + 3, 18, h * 2 - 5, "giallo", b=3), s.e(0, -h, 9, 2.8, "argento", b=1, t=1), s.e(0, -h, 6.6, 1.6, "acciaio", b=1, s=0)
    s.e(0, 1, 4.6, min(4.6, h * 0.6), "arancio", b=2), s.p([(0, -3), (5, -6), (4, -2)], "bosco", b=0.8)


def ron(ic, g):
    """La conserviera e le rate: la cambiale, la scatoletta, la banchina del molo, il timbro di pagato."""
    if g == 0:
        with ic.cosa(-2, 0, rot=-6) as s:     # il libretto dei tagliandi
            s.r(-16, -11, 32, 22, "salvia", b=1.2, t=1)
            for i in range(3):
                for j in range(2):
                    s.r(-14.4 + i * 10, -9 + j * 9.6, 8.6, 8.4, "carta", b=0.6), s.t(-10 + i * 10, -4.6 + j * 9.6, str(1 + i + j * 3), c(ASFALTO, 6))
            s.r(-14.4, -9, 8.6, 8.4, "rosso", b=0.8), s.t(-10, -4.6, "1", BIANCO)
        with ic.cosa(12, 9) as s:
            pila(s, 0, 5, 4)
    elif g == 1:
        with ic.cosa(0, 4) as s:
            barattolo_pesche(s, 3.6), s.l(-9, 0, -5, 2, 1, NERO, s=0), s.l(9, -1, 5, 1, 1, NERO, s=0)
        with ic.cosa(0, -12) as s:            # il peso che la schiaccia
            s.r(-13, -4, 26, 7, "ferro", b=1.6, t=1), s.r(-4, -9, 8, 5, "acciaio", b=1.2)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.l(v * 12, 2, v * 17, -1, 1.4, "giallo"), s.l(v * 13, 7, v * 19, 7, 1.4, "giallo"), s.l(v * 12, 12, v * 17, 15, 1.4, "giallo")
    elif g == 2:
        with ic.cosa(0, 1) as s:              # la serranda del molo tre
            s.r(-18, -15, 36, 31, "granata", b=1.6), s.r(-13, -6, 26, 19, "argento", b=1, t=-0.6)
            for y in range(-3, 13, 3):
                s.r(-13, y, 26, 1, MAT["argento"][1], s=0)
            s.r(-7, -14, 14, 7, "nero", b=1), s.t(0, -10.4, "3", AMBRA)
            for i in range(9):
                s.p([(-18 + i * 4, 13), (-14 + i * 4, 13), (-16 + i * 4, 17), (-20 + i * 4, 17)], "giallo" if i % 2 else "nero", b=0, s=0)
        with ic.cosa(7, 9, 0.62) as s:
            barattolo_pesche(s)
        with ic.cosa(-6, 9, 0.62) as s:
            barattolo_pesche(s)
    else:
        with ic.cosa(-1, 1, rot=-4) as s:     # la cambiale, timbrata
            s.r(-17, -13, 34, 27, "carta", b=1), s.r(-17, -13, 34, 4, "bosco", b=0.8)
            for y in (-6, -3, 0, 3):
                s.r(-14, y, 28 - (y % 5) * 2, 1, c(ASFALTO, 9), s=0)
            s.t(11, 9, "$0", MAT["verde"][1])
        with ic.cosa(-2, 3, rot=-16) as s:
            s.r(-15, -5, 30, 11, "rosso", b=0.8), s.r(-13.4, -3.6, 26.8, 8.2, "carta", b=0, s=0)
        with ic.cosa(ombra=False, filo=False) as s:
            s.t(-2, 3, "PAID", ROSSO)
        with ic.cosa(11, -9) as s:            # il timbro, ancora in mano
            s.e(0, -6, 3.6, mat="mogano", b=2), s.r(-1.6, -4, 3.4, 7, "mogano", b=1.2), s.r(-6, 2, 12, 4, "ferro", b=1.2)


def pennellessa(s, col="bianco", w=14):
    """La pennellessa da muri: le setole in basso, la punta in y = 14."""
    s.r(-2, -16, 4.4, 13, "legno", b=1.6, rad=1.4), s.r(-w / 2, -4, w, 5, "argento", b=1.2), s.p([(-w / 2, 1), (w / 2, 1), (w / 2 - 1, 11), (-w / 2 + 1, 11)], "sabbia", b=1.4), s.p([(-w / 2 + 0.4, 6), (w / 2 - 0.4, 6), (w / 2 - 1, 13), (0, 14), (-w / 2 + 1, 13)], col, b=1.4)


def latta(s, x, y, w=11, h=11, col="bianco"):
    s.r(x - w / 2, y - h, w, h, "argento", b=2), s.r(x - w / 2, y - h * 0.72, w, h * 0.45, col, b=2), s.e(x, y - h, w / 2, 1.8, col, b=0.8)


def phil(ic, g):
    """I mestieri del bianco: la pennellata, il cartello con la manata, la scala, le dodici latte."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-20, -9), (4, -11), (6, -4), (4, 2), (-20, 3)], "bianco", b=2)
            for x, h in ((-15, 9), (-9, 6), (-3, 11)):
                s.r(x, 0, 2, h, "bianco", b=0.6, s=0)
        with ic.cosa(7, 0, rot=-68) as s:
            pennellessa(s)
    elif g == 1:
        with ic.cosa(0, 1) as s:
            s.l(-9, -12, 0, -18, 1.2, "cuoio"), s.l(9, -12, 0, -18, 1.2, "cuoio"), s.r(-17, -13, 34, 27, "legno", b=1.4), s.r(-15.4, -11.4, 31, 24, "bianco", b=1), scritta(s, 0, -7, "WET", NERO)
        with ic.cosa(1, 6) as s:              # la manata di chi non ha letto
            s.e(0, 3, 4.4, 4, "turchese", b=2)
            for x, h in ((-3.6, 5), (-1.2, 7), (1.2, 7.4), (3.6, 6)):
                s.l(x, 1, x * 1.5, 2 - h, 2, "turchese", s=0)
            s.l(-4, 4, -8, 1, 2, "turchese", s=0)
            for x, h in ((-2, 5), (2, 7)):
                s.r(x, 5, 1, h, MAT["turchese"][3], s=0)
    elif g == 2:
        with ic.cosa(-3, 1) as s:             # la scala a libro
            s.l(4, -16, 14, 17, 2, "legno", t=-1), s.l(-1, -16, -12, 17, 2.4, "legno", t=1), s.l(6, -16, 3, 17, 2.4, "legno", t=1)
            for i in range(5):
                y = -11 + i * 6
                s.l(-2.6 - i * 2, y, 5.4 - i * 0.5, y, 2, "legno", t=1.6)
            s.r(-3, -18, 11, 3, "legno", b=1, t=1)
        with ic.cosa(12, -6, 0.9, rot=130) as s:  # la latta che cade
            latta(s, 0, 5, 12, 11)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(13, 2, 3), (11, 7, 2.4), (15, 10, 2), (10, 13, 3), (15, 16, 3)], "bianco", b=2)
    else:
        for y, xs in ((-8, (-7, 7)), (2, (-14, 0, 14)), (12, (-14, 0, 14)), (22, (-14, 0, 14))):
            for x in xs:
                with ic.cosa(x, y - 1) as s:
                    s.r(-5, -7, 11, 8, "argento", b=1.6), s.r(-5, -5, 11, 4, "turchese", b=1.6), s.d(-1, -4, BIANCO, 3, 2), s.e(0.4, -7, 5.4, 1.6, "bianco", b=0.8)
        with ic.cosa(0, -12) as s:            # la dodicesima, in cima e aperta: la prima che si usa
            s.r(-6, -6, 12, 9, "argento", b=1.8), s.r(-6, -3, 12, 4, "rosso", b=1.6), s.e(0, -6, 6, 1.8, "bianco", b=0.8), s.r(-4, -6, 2.4, 7, "bianco", b=0.6), s.r(2, -6, 1.6, 4, "bianco", b=0.4)
        luccica(ic, 9, -17, 2)


# ==================================================================================================== LE SAGOME DELLE SEI AUTO: il pavimento è in y = 0, il muso a destra

def nonna(s, mat="granata", tetto=None, parafanghi=None):
    """La Master De Luxe del '38: alta come una vetrina, i parafanghi staccati, il predellino, il muso a cascata e il faro a pera."""
    p = parafanghi or mat
    s.piena([(-15.6, -8), (-14.6, -15), (-10, -19.4), (-2, -20.4), (3.4, -18.4), (6, -12), (6, -7)], tetto or mat, b=3)
    finestre(s, [(-11.6, -13), (-10, -16.8), (-6, -17.8), (-6, -13)], [(-4.6, -13), (-4.6, -18), (-1, -18), (-0.4, -13)], [(1, -13), (0.8, -17.6), (2.4, -17), (4.2, -13)])
    s.r(-15, -13, 21, 9, mat, b=2.4), s.piena([(4, -13), (13, -13.4), (17.4, -12), (18.6, -7), (17, -3.4), (4, -3.4)], mat, b=2.4), s.l(-5.4, -12, -5.4, -4.6, 1, giu(mat), s=0), s.l(5, -12, 5, -5, 1, giu(mat), s=0)
    for y in (-10.4, -8.6):
        s.l(7, y, 13, y, 1, "argento", s=0)
    s.piena([(16.4, -13), (19, -12), (20, -7), (18.6, -4), (17, -5)], "argento", b=1)
    s.r(-9, -4.4, 16, 2.4, p, b=1, t=-0.6)
    s.piena([(-21.4, -3), (-20, -8), (-14.6, -10.6), (-9.4, -7.6), (-7.4, -3)], p, b=2.4, t=0.6), s.piena([(5.4, -3), (8, -8), (13, -10.4), (18.4, -8.4), (20.4, -3.4)], p, b=2.4, t=0.6)
    s.e(15.4, -11.6, 2, mat="argento", b=1), s.e(16, -11.6, 1.2, mat=CREMA, s=0), s.r(19, -4.6, 3.4, 1.8, "argento", b=1), s.r(-23, -4.6, 3, 1.8, "argento", b=1), s.d(-20, -8.4, ROSSO, 1, 2)
    gomma(s, -14, -3.8, 4.2), gomma(s, 13, -3.8, 4.2)


def scatola_(s, mat="blu", tetto="bianco", giu_=0.0):
    """La Victoria del '51: il fianco dritto, il tetto rigido senza montante, il mirino cromato sul fanale e l'ogiva nella calandra."""
    y = giu_
    s.piena([(-13, -11 + y), (-10, -16 + y), (-5, -17.8 + y), (2, -17.8 + y), (5.4, -15.8 + y), (8, -11 + y)], tetto, b=2.4)
    finestre(s, [(-9, -11.8 + y), (-7.4, -15.4 + y), (-2, -16 + y), (-2, -11.8 + y)], [(-1, -11.8 + y), (-1, -16 + y), (2.6, -15.8 + y), (6, -11.8 + y)])
    s.piena([(-21.6, -9.6 + y), (-19, -11.6 + y), (-8, -11.6 + y), (9, -11.8 + y), (18, -12 + y), (21, -10 + y), (21.6, -5 + y * 0.6), (20, -2.8 + y * 0.4), (0, -2.6 + y * 0.4), (-20, -2.8 + y * 0.4), (-22, -5 + y * 0.6)], mat, b=2.4)
    s.via([(-20, -7 + y), (-7, -7.4 + y)], 1.2, "argento", s=0, t=1), s.via([(1, -7.6 + y), (18, -8 + y)], 1.2, "argento", s=0, t=1)
    s.e(19.4, -9.6 + y, 1.9, mat="argento", b=1), s.d(19.4, -10 + y, CREMA, 2, 1), s.e(21.4, -6 + y * 0.6, 1.6, mat="argento", b=1), s.e(-21, -8.6 + y, 1.6, mat="rosso", b=1), s.l(-20, -8.6 + y, -15, -8.8 + y, 1, "argento", s=0)
    s.r(18.4, -4.4 + y * 0.4, 4.6, 2, "argento", b=1), s.r(-23.4, -4.4 + y * 0.4, 4.6, 2, "argento", b=1)
    gomma(s, -12.6, -3.8, 4.1), gomma(s, 12.8, -3.8, 4.1)


def saetta(s, mat="giallo", sotto="nero", tetto="nero"):
    """La Mercury del '56: il faro sotto il cappuccio e la Z cromata, sopra un colore e sotto l'altro."""
    s.p([(-13.4, -11), (-10, -15.8), (-7, -16.8), (3, -16.8), (5.6, -15.4), (8.6, -11)], tetto, b=2)
    finestre(s, [(-9.4, -11.6), (-7.6, -15), (-2, -15.4), (-2, -11.6)], [(-0.8, -11.6), (-0.8, -15.4), (3, -15.2), (6.4, -11.6)])
    m = s.M_p([(-22.6, -11.6), (-12, -11.6), (9, -11.6), (22.4, -12), (21, -9.4), (22, -4), (20, -2.8), (-20, -2.8), (-22.8, -5)])
    s.metti(m, mat, 2.2)
    s.metti(m & s.M_p([(-24, -8.4), (-2, -8.4), (-5, -5.4), (24, -6), (24, -2), (-24, -2)]), sotto, 1, s=0)
    s.via([(-22, -8.4), (-1.6, -8.4), (-5, -5.4), (21, -6)], 1.2, "argento", s=0, t=1.4)
    s.p([(17.6, -12.4), (23.6, -12.4), (21.6, -10.6), (18, -10.6)], "argento", b=0.8), s.e(20.4, -9.2, 1.7, mat="argento", b=1), s.d(20.4, -9.6, CREMA, 2, 1), s.p([(-23.6, -12), (-19, -11.6), (-20.6, -8), (-22.6, -8)], "rosso", b=0.8, t=0.6)
    s.r(18.6, -5, 5, 2.2, "argento", b=1), s.r(-24, -5, 5, 2.2, "argento", b=1)
    gomma(s, -13, -3.8, 4.1), gomma(s, 13.2, -3.8, 4.1)


def furia(s, mat="cuoio", tetto=None, su=0.0):
    """La Fury del '62: rimpicciolita di fretta. Il parafango che scende verso il muso, la gobba dietro, i fari esterni più grossi, il tetto a pagoda."""
    s.p([(-11.6, -11), (-8, -15.4), (-5.6, -16.4), (3, -16.4), (5, -15.4), (8.6, -11)], tetto or mat, b=1.8, t=0.4)
    finestre(s, [(-7.6, -11.6), (-6, -14.8), (-1.6, -15), (-1.6, -11.6)], [(-0.4, -11.6), (-0.4, -15), (3, -14.8), (6.4, -11.6)])
    s.piena([(-21, -8.4), (-19.4, -10.6), (-12, -11.8), (-4, -10.8), (6, -10.6), (13, -12.4), (19, -11.4), (21, -8), (19.4, -3.4), (17, -2.8), (-18, -2.8), (-20.6, -4.4)], mat, b=2.4)
    s.via([(-19, -7), (-6, -6), (8, -8.6), (18.4, -9.4)], 1.2, "argento", s=0, t=1.4), s.via([(-18, -5), (-4, -4.4), (8, -4.6)], 1, giu(mat, 1), s=0)
    s.e(18.8, -8.4, 2.3, mat="argento", b=1), s.e(19.2, -8.4, 1.4, mat=CREMA, s=0), s.e(-19.6, -7.4, 1.5, mat="rosso", b=1), s.r(16.8, -5, 5.2, 2, "argento", b=1), s.r(-22, -5, 4.8, 2, "argento", b=1)
    gomma(s, -12, -3.8, 4.1), gomma(s, 12.2, -3.8, 4.1)


def ragioniere(s, mat="petrolio", tetto=None, fascia="no"):
    """La Fairlane del '64: quadrata, corta, pulita; il fanale tondo e una riga sola sul fianco."""
    s.p([(-12, -11), (-9.4, -15.4), (-7.6, -16.2), (2, -16.2), (4, -15.4), (7.6, -11)], tetto or mat, b=1.6, t=0.4)
    finestre(s, [(-8.4, -11.6), (-7.2, -14.6), (-2.6, -14.8), (-2.6, -11.6)], [(-1.4, -11.6), (-1.4, -14.8), (2.2, -14.6), (5.6, -11.6)])
    s.p([(-20.6, -11), (8, -11), (19.6, -10.6), (20.6, -8.6), (20, -3), (18, -2.8), (-19, -2.8), (-21, -4.6)], mat, b=2)
    s.via([(-19, -8), (18, -8.2)], 1, "argento", s=0, t=1.4), s.e(18.6, -8.4, 1.8, mat="argento", b=0.8), s.d(18.6, -9, CREMA, 2, 2), s.e(-19.8, -7.8, 1.9, mat="argento", b=0.8), s.e(-20, -7.8, 1.2, mat=ROSSO, s=0)
    s.r(17, -4.8, 5, 1.8, "argento", b=1), s.r(-22.4, -4.8, 5, 1.8, "argento", b=1), s.d(9, -6.6, AMBRA, 2, 1)
    gomma(s, -11.8, -3.7, 4, "argento", fascia), gomma(s, 11.8, -3.7, 4, "argento", fascia)


def litri(s, mat="rosso", tetto=None):
    """La Galaxie del '66: il tetto che scivola in coda, il fianco che si alza sul parafango dietro, i fari uno sopra l'altro."""
    s.p([(-19, -10.6), (-9, -14.8), (-5, -15.8), (3, -15.8), (5.4, -14.8), (9.6, -10.8)], tetto or mat, b=2, t=0.4)
    finestre(s, [(-11, -11.4), (-7.4, -13.8), (-2.4, -14.4), (-2.4, -11.4)], [(-1.2, -11.4), (-1.2, -14.4), (3, -14.2), (6.8, -11.4)])
    s.piena([(-23.4, -9.6), (-21, -11.2), (-14, -12), (-6, -10.8), (10, -11), (21.6, -11.4), (23.6, -10.4), (23, -6), (23, -3.4), (20, -2.6), (-21, -2.6), (-23.4, -4.6)], mat, b=2.2)
    s.via([(-21, -5), (20, -5)], 1, "argento", s=0, t=1), s.r(20, -10.8, 3.4, 6, "argento", b=0.8), s.d(21, -10.6, CREMA, 2, 2), s.d(21, -7.4, CREMA, 2, 2), s.r(-23.6, -9.4, 2.4, 3.6, "rosso", b=0.6, t=0.6)
    s.r(19, -4.6, 5.4, 1.9, "argento", b=1), s.r(-24.4, -4.6, 5.4, 1.9, "argento", b=1)
    gomma(s, -13.2, -3.7, 4, "argento", "rossa"), gomma(s, 14, -3.7, 4, "argento", "rossa")


# ==================================================================================================== CHEVROLET 1938

def sei_cilindri(s, mat="bosco", n=6):
    """Il sei in linea di fianco: la base è in y = 9."""
    s.r(-15, 6, 29, 4, "ferro", b=1.2, t=0.6), s.r(-17, -4, 33, 11, mat, b=1.6), s.r(-17, -9, 33, 5.4, mat, b=1.4, t=1.4), s.r(-15, -12, 29, 3.4, mat, b=1.4, t=0.6)
    for i in range(n):
        x = -14 + i * 5.2
        s.d(x, -7.6, "bianco", 2, 3), s.e(x + 0.8, 1.4, 1.6, mat=giu(mat, 1), s=0)
    s.e(17.4, 1, 4.6, mat="ferro", b=1.4, t=1), s.e(17.4, 1, 1.8, mat="argento", b=1)


def molla(s, x, y0, y1, w=7, giri=5, mat="acciaio"):
    p = (y1 - y0) / giri
    for i in range(giri):
        s.l(x - w, y0 + i * p + p * 0.3, x + w, y0 + i * p + p * 0.9, 2.4, mat)


def valigia(s, mat="cuoio", w=26, h=16):
    s.a(0, -h / 2 - 0.4, 4, 180, 360, 2, "mogano"), s.r(-w / 2, -h / 2, w, h, mat, b=2, rad=1.6)
    for x in (-w * 0.3, w * 0.3):
        s.r(x - 1.2, -h / 2, 2.6, h, "mogano", b=0.8), s.d(x - 0.6, -1, "ottone", 2, 2)


def nonna_km(ic, g):
    """Il predellino, la sospensione a ginocchio, il baule, la torta."""
    if g == 0:
        with ic.cosa(0, 5) as s:              # si sale così: la scarpa sul predellino
            s.piena([(-22, -20), (4, -20), (6, 0), (-22, 0)], "salvia", b=2), s.l(-6, -20, -5, 0, 1, giu("salvia"), s=0), s.r(-3, -11, 5, 1.8, "argento", b=0.8), s.r(-21, 1, 42, 6, "gomma", b=1.4, t=1.4)
            for i in range(10):
                s.l(-18 + i * 4, 2, -18 + i * 4, 5, 1, NERO, s=0)
            s.r(-21, 6.4, 42, 2, "argento", b=0.8)
        with ic.cosa(10, 1) as s:
            s.p([(-4, -20), (4, -20), (3, -4), (-4, -4)], "jeans", b=2), s.piena([(-5, -5), (3, -5), (10, 0), (10, 4), (-6, 4)], "mogano", b=2), s.r(-6, 3, 16, 1.6, NERO, s=0)
    elif g == 1:
        with ic.cosa(0, 0) as s:              # la molla, che si piega sulle ginocchia
            s.r(-14, -19, 28, 5, "ferro", b=1.2), molla(s, 0, -14, 8, 7, 5), s.r(-11, 8, 22, 4, "ferro", b=1.2)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.a(v * 6, -3, 11, *((-40, 40) if v > 0 else (140, 220)), 1.4, "giallo"), s.a(v * 6, -3, 15, *((-24, 24) if v > 0 else (156, 204)), 1.2, "giallo")
        with ic.cosa(0, 16) as s:
            s.r(-18, -2, 36, 4, "acciaio", b=1)
    elif g == 2:
        with ic.cosa(0, 6) as s:
            valigia(s, "cuoio", 32, 20)
        with ic.cosa(-1, -9) as s:
            valigia(s, "salvia", 20, 9)
        with ic.cosa(9, 9, rot=-12) as s:     # le etichette degli alberghi
            s.r(-4, -3, 8, 6, "giallo", b=0.6), s.l(-2, 0, 2, 0, 1, ROSSO, s=0)
        with ic.cosa(-8, 6) as s:
            s.e(0, 0, 3.6, mat="turchese", b=1), s.p(stellato(0, 0, 2.6, 1), BIANCO, s=0)
    else:
        with ic.cosa(0, 13) as s:             # tante candeline quante servono
            s.e(0, 5, 19, 3, "argento", b=1), s.r(-16, -6, 32, 11, "rosata", b=2.4), s.piena([(-16, -7), (16, -7), (16, -2), (12, 0), (8, -2), (4, 1), (0, -2), (-4, 1), (-8, -2), (-12, 0), (-16, -2)], "bianco", b=1.4)
            s.r(-5, -1, 10, 7, "granata", b=0.8), s.t(0, 2.6, "38", BIANCO)
        with ic.cosa(0, 7, 0.74) as s:
            nonna(s)
        for x in (-17, 17):
            with ic.cosa(x, 6, ombra=False) as s:
                s.r(-1, -7, 2.4, 9, "bianco", b=0.6), s.d(-1, -4, ROSSO, 2, 1), s.d(-1, -1, ROSSO, 2, 1), fiamma(s, 0.2, -7, 4, 7)


def nonna_cavalli(ic, g):
    """Sei in fila, tre carburatori, la testata da record, il motore del camion."""
    if g == 0:
        with ic.cosa(0, 3) as s:
            sei_cilindri(s, "grigio")
        with ic.cosa(0, 15) as s:
            s.r(-6, -4, 12, 8, "ottone", b=1), s.t(0, 0, "85", NERO)
    elif g == 1:
        with ic.cosa(0, 10) as s:
            s.r(-20, -2, 40, 6, "argento", b=1.6), s.r(-18, 4, 36, 4, "grigio", b=1.4)
        for x in (-13, 0, 13):
            with ic.cosa(x, 4) as s:
                s.r(-3.6, -4, 7.4, 8, "ottone", b=1.4), s.r(-5, -8, 10, 4, "ottone", b=1.2, t=1), s.p([(-5, -14), (5, -14), (3.4, -8), (-3.4, -8)], "argento", b=1.4), s.e(0, -14, 5, 1.6, "argento", b=0.8), s.e(0, -14, 3.4, 1, NERO, s=0)
    elif g == 2:
        with ic.cosa(0, 3, rot=-10) as s:
            s.r(-19, -7, 38, 14, "argento", b=2)
            for i in range(6):
                s.e(-15.4 + i * 6.2, 1.4, 2.2, mat=NERO, s=0), s.d(-15.8 + i * 6.2, 0.8, AMBRA)
            for i in range(13):
                s.r(-18 + i * 3, -7, 1, 4.4, MAT["argento"][1], s=0)
        with ic.cosa(12, -11) as s:
            bandiera(s, -4, 6, 13, 9, 15)
        luccica(ic, -14, -5, 2)
    else:
        with ic.cosa(-5, 6) as s:             # il muso del camion, col cofano aperto e vuoto
            s.r(-14, -20, 18, 13, "verde", b=2, t=-0.6), s.r(-12, -18, 14, 7, "vetro", b=1.4), s.p([(-13, -9), (13, -9), (15, 9), (-14, 9)], "verde", b=2), s.r(-9, -5, 17, 12, NERO, s=0)
            for i in range(5):
                s.r(-8 + i * 3.6, -4, 1.4, 10, "ferro", b=0.4)
            s.e(-12, 2, 3, mat="argento", b=1), s.e(-12, 2, 1.8, mat=CREMA, s=0), s.e(12, 2, 3, mat="argento", b=1), s.e(12, 2, 1.8, mat=CREMA, s=0), s.r(-16, 8, 33, 4, "argento", b=1.2)
        with ic.cosa(7, -8, 0.66) as s:       # il motore appeso
            s.l(0, -12, 0, -24, 1.6, "ferro"), sei_cilindri(s, "blu")
        with ic.cosa(12, 15, ombra=False) as s:
            fiamma(s, 0, 3, 8, 12)


def nonna_parabrezza(ic):
    """I due vetri piatti con il montante in mezzo, e i moscerini divisi in parti uguali."""
    with ic.cosa(0, 0) as s:
        s.piena([(-21, 8), (-18, -13), (0, -16), (18, -13), (21, 8)], "granata", b=2.4)
        for v in (-1, 1):
            s.p([(v * 1.8, -12.6), (v * 15.6, -10.6), (v * 17.6, 6), (v * 1.8, 6)], "argento", b=1), s.p([(v * 3, -11.2), (v * 14.4, -9.6), (v * 16, 4.8), (v * 3, 4.8)], "vetro", b=2.4, t=0.4), s.l(v * 5 - 1, 2, v * 5 + 4, -7, 1.2, BIANCO, s=0)
            s.l(v * 9, 6, v * 5, -4, 1.4, NERO, s=0)
            for x, y in ((6, -6), (12, -4), (9, 1), (13, 3), (7, 3)):
                s.d(v * x - 0.5, y, NERO, 2, 1), s.d(v * x - 0.5, y - 1, VERDE_VIVO)
        s.r(-22, 7, 44, 7, "granata", b=2, t=0.6), s.piena([(-5, 13), (-3, 6), (3, 6), (5, 13)], "argento", b=1.4)


def nonna_jeb(ic):
    """La Ford '40 dietro, la Chevrolet davanti: 6 batte 8."""
    with ic.cosa(3, 0, 0.8) as s:
        deluxe(s, "notte")
    with ic.cosa(-2, 17, 0.88) as s:
        nonna(s)
    with ic.cosa(-12, -11) as s:
        s.e(0, 0, 5.6, mat="rosso", b=1.4), s.t(0, 0, "6", BIANCO)
    with ic.cosa(12, -13) as s:
        s.e(0, 0, 4.6, mat="grigio", b=1.4, t=-1), s.t(0, 0, "8", NERO)


# ==================================================================================================== FORD VICTORIA 1951

def scatola_quarto(ic, g):
    """I due tubi che gorgogliano, gli Stromberg, la testa alettata, la scatola da scarpe con le ali."""
    if g == 0:
        with ic.cosa(0, -4) as s:
            s.r(-20, -11, 40, 10, "blu", b=2), s.r(-21, -3, 42, 5, "argento", b=1.4)
        for x in (-11, 11):
            with ic.cosa(x, 3) as s:
                s.r(-3.6, -4, 7.4, 6, "argento", b=1.4), s.e(0, 2, 4, 3, "argento", b=1), s.e(0, 2, 2.6, 1.8, NERO, s=0)
            with ic.cosa(x, 0, ombra=False) as s:
                for k, (u, v, q) in enumerate(((0, 11, 2.6), (3, 15, 2), (-4, 16, 2.4), (0, 19, 1.4))):
                    s.e(u, v, q, mat="acqua", b=1.4, t=0.6), s.d(u - 1, v - 1, BIANCO)
    elif g == 1:
        with ic.cosa(0, 11) as s:
            s.p([(-19, 0), (19, 0), (13, 6), (-13, 6)], "argento", b=1.6)
        for x in (-9, 9):
            with ic.cosa(x, 7) as s:          # le tre viti in testa, che lo dicono tutto
                s.r(-4, -9, 8.4, 13, "ottone", b=1.6), s.e(0, -3, 3, mat="ottone", b=1, t=1), s.r(-6, -13, 12, 5, "ottone", b=1.4, t=0.6), s.p([(-6, -21), (6, -21), (4.4, -13), (-4.4, -13)], "argento", b=1.4), s.e(0, -21, 6, 1.8, "argento", b=1), s.e(0, -21, 4.4, 1, NERO, s=0)
                for u in (-4, 0, 4):
                    s.d(u - 0.5, -11, NERO)
    elif g == 2:
        with ic.cosa(0, 1, rot=-14) as s:
            s.piena([(-19, -7), (19, -7), (19, 5), (14, 8), (-14, 8), (-19, 5)], "argento", b=2)
            for i in range(11):
                s.r(-16 + i * 3.2, -6, 1.2, 11, MAT["argento"][1], s=0)
            for x in (-15, -5, 5, 15):
                s.e(x, -4.6, 1.5, mat="ottone", b=0.6), s.e(x - (2 if x > 0 else -2), 5, 1.5, mat="ottone", b=0.6)
            s.r(-6, -2, 12, 5.6, "rosso", b=0.8), s.t(0, 0.8, "V8", BIANCO)
        luccica(ic, 13, -13), luccica(ic, -15, 10, 1)
    else:
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.piena([(v * 12, 2), (v * 13, -8), (v * 20, -15), (v * 21, -8), (v * 19, 0)], "bianco", b=2.4)
                for k in (0, 3):
                    s.l(v * 14, -1 - k, v * (20 - k * 0.6), -6 - k * 1.6, 1, MAT["bianco"][1], s=0)
        with ic.cosa(0, 6) as s:              # la scatola, con il coperchio sollevato
            s.r(-14, -4, 28, 13, "sabbia", b=1.6), s.r(-7, 0, 14, 6, "bianco", b=0.6), s.t(0, 3, "51", NERO)
        with ic.cosa(0, 2, 0.6) as s:
            scatola_(s)
        with ic.cosa(3, -12, rot=10) as s:
            s.r(-15, -2, 30, 5, "legno", b=1.4, t=1)


def scatola_stile(ic, g):
    """La coperta, il dito, il piombo, il tramonto sul mare."""
    if g == 0:
        with ic.cosa(0, 0) as s:              # la coperta piegata, a quadri
            m = s.M_r(-16, -10, 32, 22, 2.4)
            s.metti(m, "rosso", 2.4)
            for q in (-11, 0, 11):            # il tartan: le fasce scure, più scure dove si incrociano, e un filo chiaro
                s.metti(m & (abs(s.U - q) < 2), MAT["granata"][1], s=0)
            for q in (-5, 6):
                s.metti(m & (abs(s.V - q) < 2), MAT["granata"][1], s=0), s.metti(m & (abs(s.V - q) < 2) & (abs(s.U % 11 - 5.5) > 3.5), NERO, s=0)
            for q in (-5.5, 5.5):
                s.metti(m & (abs(s.U - q) < 0.5), AMBRA, s=0)
            s.metti(m & (abs(s.V - 0.5) < 0.5), AMBRA, s=0)
            for i in range(11):
                s.l(-15 + i * 3, 12, -15 + i * 3, 15, 1, "rosso", s=0, t=1)
    elif g == 1:
        terra(ic, 10)
        with ic.cosa(0, 13, 0.86) as s:
            scatola_(s, "granata", "sabbia", 1.6)
        with ic.cosa(2, -5) as s:             # e il dito che la spinge giù
            s.l(0, -14, 0, 0, 4.6, "pelle", b=2), s.r(-2, -2.4, 4, 3, "rosata", b=1), s.r(-6, -18, 13, 9, "pelle", b=2.4, rad=2), s.r(-7, -20, 15, 4, "blu", b=1)
        with ic.cosa(ombra=False) as s:
            for x in (-12, 15):
                s.l(x, -13, x, -6, 1.6, "giallo"), s.p([(x - 3, -7), (x + 3, -7), (x, -3)], "giallo", b=0.8)
    elif g == 2:
        with ic.cosa(3, 6, rot=-24) as s:     # la lima da carrozziere
            s.r(-15, -3, 25, 6.4, "acciaio", b=1.2)
            for i in range(8):
                s.a(-12 + i * 3 - 3, 0, 4, -44, 44, 1, MAT["acciaio"][1], s=0)
            s.r(9, -1.6, 9, 3.6, "legno", b=1.6, rad=1.4), s.r(-19, -1.4, 5, 3, "legno", b=1.2)
        with ic.cosa(-4, -8, rot=18) as s:    # il lingotto
            s.p([(-13, -1), (-9, -5), (13, -5), (12, 4), (-13, 4)], "ferro", b=1.6, t=1.4), s.t(0, 0.4, "30 70", NERO)
        for x, y in ((-6, 15), (0, 17), (5, 14), (-12, 13), (10, 16)):
            ic.pixel(x, y, MAT["argento"][5]), ic.pixel(x + 1, y, MAT["argento"][3])
    else:
        with ic.cosa(ombra=False) as s:
            from traguardi import palma
            palma(s, -14, 11, 25, 3), palma(s, 15, 11, 19, -2)
        with ic.cosa(0, -4, ombra=False) as s:
            s.e(0, 0, 8, mat=c(CIELO, 13), s=0)
            for y in (1, 4):
                s.togli(s.M_r(-9, y, 18, 1))
        terra(ic, 12)
        with ic.cosa(0, 15, 0.94) as s:
            scatola_(s, "viola", "viola", 2.4)


def scatola_ogive(ic):
    """La calandra da davanti: i due mirini cromati sulla barra, e nient'altro da dire."""
    with ic.cosa(0, 0) as s:
        s.piena([(-21, 10), (-20, -3), (-13, -11), (0, -13), (13, -11), (20, -3), (21, 10)], "blu", b=3), s.via([(-2, -12), (-2, -4)], 1, giu("blu"), s=0), s.piena([(-3, -9), (0, -12), (3, -9), (0, -6)], "argento", b=1)
        for v in (-1, 1):
            s.e(v * 16, -3, 4, mat="argento", b=1.2), s.e(v * 16, -3, 2.7, mat=CREMA, s=0)
        s.piena([(-19, 2), (-10, 0), (10, 0), (19, 2), (17, 10), (-17, 10)], "nero", b=1), s.r(-18, 3.6, 36, 3, "argento", b=1.2)
        for v in (-1, 1):
            s.e(v * 8, 5, 5, mat="argento", b=1.4), s.e(v * 8, 5, 3.2, mat="acciaio", b=1, s=0), s.e(v * 8 - 0.6, 4.4, 1.6, mat="argento", b=1, t=2)
        s.r(-22, 10.6, 44, 5, "argento", b=1.6), s.r(-6, 11, 3, 5, "argento", b=1), s.r(3, 11, 3, 5, "argento", b=1)
    luccica(ic, -9, 3), luccica(ic, 7, 3)


def scatola_erica(ic):
    """La '55 dietro, la '51 davanti, e la V di tutte e due."""
    with ic.cosa(4, 0, 0.8) as s:
        victoria(s)
    with ic.cosa(-2, 17, 0.9) as s:
        scatola_(s)
    with ic.cosa(-13, -12) as s:
        s.p([(-6, -5), (-2.6, -5), (0, 2), (2.6, -5), (6, -5), (1.4, 6), (-1.4, 6)], "oro", b=1.4)


# ==================================================================================================== MERCURY CUSTOM 1956

def quadrante(s, quanto, q=15):
    """L'indicatore del carburante: da E (0) a F (1)."""
    s.e(0, 0, q, mat="argento", b=1.6), s.e(0, 0, q - 2.6, mat="nero", b=1, t=0.4)
    for i in range(5):
        x, y = giro(0, 3, q - 5, 205 + i * 32.5)
        s.d(x - 0.5, y - 0.5, ROSSO if i == 0 else BIANCO, 2, 2)
    s.l(0, 4, *giro(0, 4, q - 5, 205 + quanto * 130), 1.8, "arancio", s=0, t=1), s.e(0, 4, 2.6, mat="argento", b=1), s.t(-q * 0.5, 7, "E", ROSSO), s.t(q * 0.5, 7, "F", BIANCO)


def saetta_km(ic, g):
    """La benzina di Steve: il gallone, mezzo, pieno, e il giro con tutti i pacchi addosso."""
    if g == 0:
        with ic.cosa(0, 1) as s:              # la damigiana da un gallone
            s.a(7, -9, 4, 200, 60, 2, "vetro"), s.r(-3, -17, 6, 6, "vetro", b=1.2), s.r(-3.6, -18, 7.2, 3, "rosso", b=1), s.piena([(-4, -12), (4, -12), (11, -5), (11, 13), (-11, 13), (-11, -5)], "vetro", b=3, t=0.6), s.piena([(-9, -1), (9, -1), (9.4, 11.6), (-9.4, 11.6)], "arancio", b=2.4, t=0.6), s.r(-5, 2, 10, 7, "carta", b=0.6), s.t(0, 5.6, "1", NERO), s.l(-7.6, -5, -7.6, 8, 1, BIANCO, s=0)
    elif g == 1:
        with ic.cosa(0, 0) as s:
            quadrante(s, 0.5)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            quadrante(s, 1.0, 16)
        with ic.cosa(11, 12, ombra=False) as s:
            s.piena([(0, -8), (5, 1), (3, 6), (-3, 6), (-5, 1)], "giallo", b=2), s.d(-2, 1, BIANCO, 1, 3)
        luccica(ic, 10, -9)
    else:
        terra(ic, 10)
        with ic.cosa(-2, -3) as s:            # i pacchi sul tetto
            pacco(s, 13, 8)
        with ic.cosa(-4, -11) as s:
            pacco(s, 9, 7, "legno")
        with ic.cosa(6, -2) as s:
            pacco(s, 6, 6, "carta")
        with ic.cosa(0, 14, 0.92) as s:
            saetta(s)
        scia(ic, ((-20, 0, 4), (-20, 3, 6)))


def saetta_velocita(ic, g):
    """La M cromata, il faro col cappuccio, il fulmine del fianco, l'elmo con le ali."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            s.p([(-16, 13), (-13, -12), (-7, -12), (0, 1), (7, -12), (13, -12), (16, 13), (9.6, 13), (8.4, -1), (2, 10), (-2, 10), (-8.4, -1), (-9.6, 13)], "argento", b=2.4)
        luccica(ic, -10, -9), luccica(ic, 12, 8, 1)
    elif g == 1:
        with ic.cosa(0, 2) as s:
            s.piena([(-19, 14), (-19, -6), (-8, -12), (12, -13), (18, -8), (16, 14)], "giallo", b=3), s.e(0, 2, 11, mat="argento", b=1.6), s.e(0, 2, 8.6, mat=MAT["carta"][5], s=0)
            for x in (-6, -3, 0, 3, 6):
                s.l(x, -4, x, 8, 1, MAT["carta"][2], s=0)
            s.e(0, 2, 2.4, mat=BIANCO, s=0), s.piena([(-15, -3), (-13, -11), (0, -14), (15, -13), (19, -8), (11, -5), (0, -6), (-11, -3)], "argento", b=2)
        luccica(ic, 1, 2, 3)
    elif g == 2:
        with ic.cosa(0, 0) as s:              # il fianco da vicino: sopra giallo, sotto nero, in mezzo la saetta
            m = s.M_r(-20, -13, 40, 26, 3)
            s.metti(m, "giallo", 2.4), s.metti(m & s.M_p([(-22, 2), (8, 2), (-4, -4), (22, -4), (22, 16), (-22, 16)]), "nero", 2, s=0, t=0.6)
            s.via([(-20, 3), (8, 3), (-5, -4), (20, -4)], 3, "argento", t=1), s.l(13, -13, 13, 13, 1, NERO, s=0), s.r(4, -10, 7, 2.4, "argento", b=1)
        luccica(ic, 7, 3), luccica(ic, -13, 3, 1)
    else:
        with ic.cosa(0, 2) as s:              # l'elmo di Mercurio
            for v in (-1, 1):
                s.piena([(v * 8, 2), (v * 9, -9), (v * 16, -17), (v * 21, -16), (v * 20, -6), (v * 15, 1)], "bianco", b=2.4)
                for k in range(3):
                    s.l(v * (10 + k), -1 - k * 4, v * (18 + k * 0.6), -5 - k * 4, 1, MAT["bianco"][1], s=0)
            s.piena([(-12, 4), (-11, -7), (-5, -14), (0, -15.4), (5, -14), (11, -7), (12, 4)], "oro", b=4), s.r(-14, 2, 28, 5, "oro", b=1.6), s.r(-1, -15, 2.4, 17, MAT["oro"][5], s=0), s.e(0, 4.4, 2, mat="rosso", b=1)
        with ic.cosa(ombra=False) as s:       # e lascia la scia
            for x, h in ((-9, 5), (-3, 8), (3, 8), (9, 5)):
                s.l(x, 12, x, 12 + h, 1.4, "giallo")


def v8(s, mat="rosso", coperchi="ottone"):
    """Un V8 da davanti, nudo in cima: la valle è in y = -4."""
    s.p([(-6, -4), (6, -4), (6, 9), (0, 12), (-6, 9)], mat, b=2, t=0.4)
    for v in (-1, 1):
        s.p([(v * 13, -9), (v * 5, -4), (v * 6, 8), (v * 14, 0)], mat, b=1.6), s.p([(v * 17, -9), (v * 10, -13), (v * 4, -6), (v * 9, -3)], coperchi, b=1.4)
    s.e(0, 5, 3.4, mat="argento", b=1)


def saetta_banco(ic):
    """Due quadricorpo in fila su un motore solo."""
    with ic.cosa(0, 7) as s:
        v8(s, "granata", "argento")
    with ic.cosa() as s:
        s.r(-9, -4, 18, 4, "argento", b=1.2), quadricorpo(s, -6, -5, 0.9), quadricorpo(s, 7, -5, 0.9)
    with ic.cosa(0, 16) as s:
        s.r(-9, -4, 18, 8, "nero", b=1, t=1), s.t(0, 0, "260", AMBRA)


def saetta_betty(ic):
    """La '60 dietro, lunga il doppio; la '56 davanti."""
    with ic.cosa(2, 0, 0.8) as s:
        ogiva(s, "acqua", "bianco")
    with ic.cosa(-1, 17, 0.9) as s:
        saetta(s)
    with ic.cosa(0, -13) as s:
        s.p([(-8, -3), (3, -5), (-1, 0), (8, -1), (-4, 6), (0, 1), (-7, 2)], "giallo", b=1)


# ==================================================================================================== PLYMOUTH FURY 1962

def tasto(s, x, y, lettera, giu_=False, w=8):
    s.r(x - w / 2, y - 4, w, 8, "bianco" if not giu_ else "rosso", b=1.4, t=-0.8 if giu_ else 0.4), s.t(x, y, lettera, BIANCO if giu_ else NERO)


def furia_quarto(ic, g):
    """La gita, il bottone, le quattro bocche, e infine la furia."""
    if g == 0:
        terra(ic, 9)
        with ic.cosa(-1, -4) as s:            # la roba sul portapacchi
            s.l(-13, 2, 11, 2, 1, "argento"), s.r(-10, -4, 9, 6, "cuoio", b=1.2), s.r(0, -3, 8, 5, "turchese", b=1.2), s.r(-6, -8, 9, 4, "rosso", b=1.2)
        with ic.cosa(0, 13, 0.96) as s:
            furia(s)
    elif g == 1:
        with ic.cosa(0, 1) as s:
            s.r(-15, -16, 30, 32, "argento", b=2, rad=3), s.r(-11, -12, 22, 24, "nero", b=1.4, rad=2), s.r(-8, -9, 16, 18, "bianco", b=2.4, rad=2), s.t(0, 0, "D", ROSSO, 2)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.a(0, 1, 19, *((-30, 30) if v > 0 else (150, 210)), 1.4, "giallo")
    elif g == 2:
        with ic.cosa(0, 0) as s:              # il quadricorpo dall'alto
            s.e(0, 0, 16, mat="argento", b=1.6), s.e(0, 0, 13, mat="ottone", b=1.4, t=-0.4)
            for x, y, q in ((-5.4, -5, 4), (5.4, -5, 4), (-5.4, 5.4, 5), (5.4, 5.4, 5)):
                s.e(x, y, q, mat="argento", b=1), s.e(x, y, q - 1.4, mat=NERO, s=0), s.l(x - q + 1.4, y, x + q - 1.4, y, 1, "ottone", s=0)
            s.r(-0.6, -12, 1.4, 24, "argento", b=0.4)
        luccica(ic, 11, -11)
    else:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-19, 15), (-13, 20), (-6, 14)):
                fiamma(s, x, 16, 10, h)
        terra(ic, 12)
        with ic.cosa(3, 14, 0.96, rot=-7) as s:
            furia(s, "rosso", "nero")
        with ic.cosa(6, -12) as s:            # due occhi di furia
            for v in (-1, 1):
                s.p([(v * 2, 1), (v * 11, -5), (v * 10, 2), (v * 4, 4)], "giallo", b=1), s.d(v * 5 - 0.5, 0, NERO, 2, 2)


def muso_furia(s, mat="cuoio", storto=0.0, sacco=False):
    """Il muso da davanti: i fari esterni grandi e alti, gli interni piccoli e bassi, la calandra incavata."""
    s.piena([(-20, 9), (-19, -5), (-13, -11), (-6, -8), (0, -9), (6, -8), (13, -11), (19, -5), (20, 9)], mat, b=3)
    s.piena([(-14, 0), (-7, -3), (0, -2), (7, -3), (14, 0), (11, 7 + storto), (0, 6), (-11, 7 - storto)], "argento", b=1.2), s.piena([(-11.6, 1), (-6, -1.4), (0, -0.4), (6, -1.4), (11.6, 1), (9, 5.4 + storto), (0, 4.4), (-9, 5.4 - storto)], "nero", b=1)
    for i in range(-3, 4):
        s.l(i * 2.8, -1, i * 2.6, 4.6, 1, "argento", s=0)
    for v in (-1, 1):
        s.e(v * 15.4, -3, 4.4, mat="argento", b=1.2), s.e(v * 15.4, -3, 3, mat=CREMA, s=0), s.e(v * 9.4, 2, 2.6, mat="argento", b=1), s.e(v * 9.4, 2, 1.6, mat=CREMA, s=0)
    s.r(-21, 8, 42, 5, "argento", b=1.6)


def furia_vinte(ic, g):
    """Il sacchetto in testa, la barra che si torce, il sorriso, le rose."""
    if g == 0:
        with ic.cosa(0, 3) as s:              # il sacchetto della spesa sul muso, coi buchi per i fari
            muso_furia(s)
        with ic.cosa(0, -2) as s:
            s.p([(-17, -13), (-13, -15), (-9, -13), (-4, -15), (1, -13), (6, -15), (11, -13), (16, -14), (18, 8), (-18, 8)], "sabbia", b=2), s.l(-14, -12, -15, 7, 1, MAT["sabbia"][1], s=0), s.l(13, -12, 14, 7, 1, MAT["sabbia"][1], s=0)
            for v in (-1, 1):
                s.e(v * 8, -1, 4.4, mat=NERO, s=0), s.e(v * 8, -1, 3, mat=CREMA, s=0)
            s.a(0, 9, 5, 215, 325, 1.4, NERO, s=0)
    elif g == 1:
        with ic.cosa(0, 0, rot=-28) as s:     # la barra, col cartiglio che gira
            s.r(-21, -3, 42, 6.4, "acciaio", b=2)
            for i in range(8):
                s.l(-16 + i * 4.4, 3, -13 + i * 4.4, -3, 1.2, MAT["acciaio"][1], s=0)
            s.p([(-22, -5), (-16, -5), (-16, 5.6), (-22, 5.6)], "ferro", b=1.4, t=1), s.p([(16, -5), (22, -5), (22, 5.6), (16, 5.6)], "ferro", b=1.4, t=1)
        with ic.cosa() as s:
            s.a(0, 0, 13, 190, 300, 2.4, "giallo"), s.a(0, 0, 13, 10, 120, 2.4, "giallo")
            for a in (302, 122):
                x, y = giro(0, 0, 13, a)
                s.p([giro(x, y, 5, a + 90), giro(x, y, 4, a), giro(x, y, 4, a + 180)], "giallo", b=1)
    elif g == 2:
        with ic.cosa(0, 2, rot=-6) as s:
            muso_furia(s, "turchese", 2.4)
        luccica(ic, 9, 5, 2)
    else:
        with ic.cosa(0, 5) as s:
            muso_furia(s, "rosso")
        with ic.cosa(0, -8) as s:
            corona(s, 0, 2, 18, 12)
        for x, y in ((-15, 16), (15, 16), (-9, 18), (9, 18), (0, 18)):
            with ic.cosa(x, y) as s:
                s.e(0, 0, 3.4, mat="rosa", b=1.6), s.a(0, 0, 1.6, 0, 270, 1, MAT["rosa"][1], s=0)
        luccica(ic, -13, -12), luccica(ic, 14, -10)


def furia_dito(ic):
    """I cinque bottoni a sinistra del volante, e il dito su D."""
    with ic.cosa(0, -5) as s:
        s.r(-20, -8, 40, 16, "argento", b=1.6, rad=2), s.r(-18, -6, 36, 12, "nero", b=1)
        for i, t in enumerate("RND21"):
            tasto(s, -14 + i * 7, 0, t, t == "D", 6.4)
    with ic.cosa(1, 4) as s:
        s.l(0, 0, 1, 9, 5, "pelle", b=2.4), s.r(-1.6, -2, 3.4, 3, "rosata", b=1), s.r(-5, 7, 13, 9, "pelle", b=3, rad=3), s.r(-7, 14, 17, 7, "verde", b=1.6)
        for x in (1.4, 4.6):
            s.l(x, 8, x, 12, 1, MAT["pelle"][1], s=0)


def furia_sarge(ic):
    """La Savoy bianca d'ordinanza dietro, la Fury davanti, e i galloni strappati."""
    with ic.cosa(3, 0, 0.8) as s:
        savoy(s, "bianco")
    with ic.cosa(-1, 17, 0.9) as s:
        furia(s)
    with ic.cosa(-12, -11, rot=10) as s:
        for y in (-3, 1):
            s.via([(-6, y + 3), (0, y - 1), (6, y + 3)], 2.4, "giallo")
        s.l(-1, 7, 2, -7, 1, NERO, s=0)


# ==================================================================================================== FORD FAIRLANE 500 1964

def contagiri(s, valore, q=15.6, rosso=6.5, fondo=8):
    """Un contagiri da 0 a 8 mila; la lancetta a `valore`."""
    s.e(0, 0, q, mat="argento", b=1.6), s.e(0, 0, q - 2.4, mat="nero", b=1, t=0.4)
    g = lambda v: 150 + v / fondo * 240
    s.a(0, 0, q - 4, g(rosso), g(fondo), 2, "rosso", s=0, t=1)
    for i in range(fondo + 1):
        x, y = giro(0, 0, q - 4.4, g(i))
        s.d(x - 0.5, y - 0.5, BIANCO, 1 + (i % 2 == 0), 1 + (i % 2 == 0))
    s.l(*giro(0, 0, 3, g(valore) + 180), *giro(0, 0, q - 4.4, g(valore)), 1.8, "arancio", s=0, t=1), s.e(0, 0, 2.4, mat="argento", b=1)


def ragioniere_giri(ic, g):
    """La cravatta, le punterie che si regolano a mano, i settemila, e l'esplosione."""
    if g == 0:
        with ic.cosa(0, 1) as s:              # il colletto sbottonato
            s.p([(-19, 16), (-17, -6), (-7, -13), (7, -13), (17, -6), (19, 16)], "bianco", b=3), s.p([(-6, -13), (6, -13), (0, -1)], "pelle", b=2), s.p([(-8, -15), (-4, -13), (-1, -2), (-9, -5)], "bianco", b=1.4, t=0.6), s.p([(8, -15), (4, -13), (1, -2), (9, -5)], "bianco", b=1.4, t=0.6)
        with ic.cosa(2, 4, rot=-10) as s:
            s.p([(-3, -5), (3, -5), (2, 0), (-2, 0)], "petrolio", b=1.2), s.p([(-2, 0), (2, 0), (5, 11), (0, 15), (-5, 11)], "petrolio", b=1.6)
            for y in (3, 7, 11):
                s.l(-3, y + 1.6, 3, y - 1.4, 1, AMBRA, s=0)
    elif g == 1:
        with ic.cosa(0, 9) as s:              # l'albero a camme
            s.r(-20, -2, 40, 4.4, "acciaio", b=1.4)
            for i, a in enumerate((-90, 90, -40, 150)):
                x = -14 + i * 9.4
                s.e(x, 0.2, 3.6, 5, "acciaio", b=1.6), s.piena([(x - 3, 0), (x, -7 if a == -90 else -4), (x + 3, 0), (x, 6 if a != -90 else 4)], "argento", b=1.4)
        for i in range(4):
            with ic.cosa(-14 + i * 9.4, (-3 if i == 0 else 0)) as s:
                s.r(-3, -4, 6.4, 8, "argento", b=1.6), s.l(0, -4, 0, -15, 2, "ottone"), s.r(-3.4, -17, 7, 3, "argento", b=1)
    elif g == 2:
        with ic.cosa(0, 0) as s:
            contagiri(s, 7)
        with ic.cosa(0, 8) as s:
            s.r(-6, -3, 12, 7, NERO, s=0), s.t(0, 0.6, "7.0", AMBRA)
    else:
        with ic.cosa(ombra=False) as s:
            for x, h in ((-13, 16), (13, 16), (-6, 13), (6, 13)):
                fiamma(s, x, 19, 10, h)
        with ic.cosa(0, -2) as s:
            contagiri(s, 9.4, 14.6)
            s.via([(-3, -6), (-7, -9), (-5, -11), (-10, -13)], 1, BIANCO, s=0), s.via([(5, 4), (8, 5), (7, 8), (11, 10)], 1, BIANCO, s=0)
        with ic.cosa(14, -14, rot=30) as s:   # la molla che salta fuori
            molla(s, 0, -5, 5, 3, 4, "argento")


def ragioniere_quarto(ic, g):
    """L'orologio marcatempo, il permesso, le ferie, la lettera di dimissioni."""
    if g == 0:
        with ic.cosa(0, 0) as s:
            s.r(-14, -17, 28, 34, "petrolio", b=2.4, rad=2), s.e(0, -6, 9, mat="argento", b=1.2), s.e(0, -6, 7, mat=MAT["carta"][5], s=0), s.l(0, -6, -3.6, -9, 1.4, NERO, s=0), s.l(0, -6, 0, -11, 1.2, NERO, s=0)
            for a in range(0, 360, 90):
                s.d(*(v - 0.5 for v in giro(0, -6, 6, a)), NERO)
            s.r(-9, 6, 18, 3, NERO, s=0)
        with ic.cosa(0, 13) as s:             # il cartellino
            s.r(-7, -6, 14, 11, "carta", b=0.8), s.r(-7, -4, 14, 1.4, "rosso", b=0, s=0), s.t(0, 1, "8.5", c(MARE, 5))
    elif g == 1:
        with ic.cosa(-3, 0, rot=-8) as s:
            s.r(-13, -15, 26, 30, "carta", b=1), s.r(-13, -15, 26, 4, "petrolio", b=0.6)
            for y in (-8, -5, -2, 1):
                s.r(-10, y, 20 - (y % 3) * 4, 1, c(ASFALTO, 9), s=0)
            s.curva([(-8, 9), (-4, 4), (-2, 9), (2, 5), (7, 8)], 1.2, c(MARE, 6), s=0)
        with ic.cosa(10, 8) as s:
            s.e(0, 0, 8, mat="oro", b=1.4), s.r(-1.4, -11, 3, 3, "oro", b=0.8), s.e(0, 0, 6, mat=MAT["carta"][5], s=0), s.metti(s.M_e(0, 0, 5.4) & (s.U > 0) & (s.V < 0), "rosso", 0, s=0), s.l(0, 0, 0, -5, 1, NERO, s=0), s.l(0, 0, 4.4, 0, 1, NERO, s=0)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 13), (-10, 10), (10, 11), (26, 9), (26, 26), (-26, 26)], "sabbia", b=3, t=0.4)
        with ic.cosa(ombra=False) as s:
            s.r(9.4, -13, 1.6, 27, "bianco", b=0.4)
        with ic.cosa(10, -6) as s:            # l'ombrellone sopra il tetto
            s.piena([(-12, 1), (-9, -8), (0, -12), (9, -8), (12, 1)], "rosso", b=2.4), s.p([(-5, 1), (-3, -9), (0, -12), (0, 1)], "bianco", b=1, s=0), s.p([(5, 1), (5, -8), (8, -8), (11.6, 1)], "bianco", b=1, s=0)
        with ic.cosa(-3, 15, 0.86) as s:
            ragioniere(s)
        with ic.cosa(-14, -13) as s:
            s.e(0, 0, 5, mat="giallo", b=2, t=1)
    else:
        for x, y, a in ((-15, -10, -30), (-4, -15, 14), (9, -13, -12), (16, -3, 34), (-17, 2, 20)):
            with ic.cosa(x, y, rot=a) as s:   # i fogli per aria
                s.r(-3.4, -4.4, 7, 9, "carta", b=0.8)
                for k in (-2, 0, 2):
                    s.r(-2, k, 4, 1, c(ASFALTO, 9), s=0)
        terra(ic, 11)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-17, 12, 4), (-13, 14, 3.4), (-20, 9, 3)], "nuvola", b=2)
        with ic.cosa(3, 15, 0.94, rot=-8) as s:
            ragioniere(s)


def ragioniere_colpi(ic):
    """Il doppiopetto grigio, il cappello, e sotto la giacca un fulmine."""
    with ic.cosa(0, 3) as s:
        s.piena([(-19, 17), (-17, 1), (-8, -5), (8, -5), (17, 1), (19, 17)], "grigio", b=3, t=-1), s.p([(-6, -5), (6, -5), (5, 17), (-5, 17)], "bianco", b=1.2), s.p([(-7, -6), (-4, -5), (-4, 11), (-13, 2)], "grigio", b=1.4), s.p([(7, -6), (4, -5), (4, 11), (13, 2)], "grigio", b=1.4)
    with ic.cosa(0, 7) as s:
        s.p([(3, -11), (-5, 1), (-0.6, 1), (-3, 11), (6, -2), (1, -2), (5, -11)], "giallo", b=1.4, t=0.6)
    with ic.cosa(0, -9) as s:                 # il cappello sopra nessuno: è in borghese
        s.piena([(-8, 2), (-8, -5), (-3, -8), (0, -6.6), (3, -8), (8, -5), (8, 2)], "grigio", b=2.4, t=-0.6), s.r(-8, -1, 16, 3, "nero", b=0.8), s.e(0, 2.4, 13, 2.4, "grigio", b=1.2)


def ragioniere_luna(ic):
    """Il cavallo impennato dietro, la valigetta davanti."""
    with ic.cosa(-5, -3) as s:                # la testa del cavallo
        s.piena([(-12, 15), (-10, 2), (-5, -8), (2, -14), (5, -13), (8, -7), (15, 0), (15, 4), (10, 6), (4, 2), (2, 8), (4, 16)], "argento", b=3), s.p([(1, -13), (2, -18), (5, -13)], "argento", b=1), s.e(6, -6, 1.4, mat=NERO, s=0), s.d(13, 1, NERO)
        for i in range(5):
            s.piena([(-1 - i * 2.4, -12 + i * 4.4), (-7 - i * 1.8, -10 + i * 4.8), (-10 - i * 1.4, -5 + i * 5), (-4 - i * 2, -6 + i * 4.8)], "ferro", b=1.2, t=1)
    with ic.cosa(6, 11) as s:
        s.a(0, -7, 4, 180, 360, 2, "mogano"), s.r(-13, -7, 26, 16, "petrolio", b=2, rad=1.4), s.r(-13, -1, 26, 1, MAT["petrolio"][0], s=0), s.r(-2, -2.6, 4, 4, "ottone", b=1), s.t(8, 5, "289", AMBRA)


# ==================================================================================================== FORD GALAXIE 500 7-LITRE 1966

def bottiglia(s, x=0, y=0, k=1.0, latte="bianco"):
    """La bottiglia da un litro, la base in y."""
    s.piena([(x - 1.8 * k, y - 20 * k), (x + 1.8 * k, y - 20 * k), (x + 2 * k, y - 14 * k), (x + 5 * k, y - 10 * k), (x + 5 * k, y), (x - 5 * k, y), (x - 5 * k, y - 10 * k), (x - 2 * k, y - 14 * k)], latte, b=2.4 * k), s.r(x - 2.2 * k, y - 21.4 * k, 4.6 * k, 2.4 * k, "rosso", b=0.8)


def litri_velocita(ic, g):
    """Il salotto, le sette bottiglie, la corsia tutta sua, la cassaforte con le ruote."""
    if g == 0:
        with ic.cosa(0, 3) as s:              # la poltrona, e la nota barrata
            s.r(-13, -14, 26, 20, "rosso", b=3, rad=4), s.r(-10, 2, 20, 8, "rosso", b=2, rad=2, t=0.6), s.r(-17, -4, 7, 16, "rosso", b=2.4, rad=3), s.r(10, -4, 7, 16, "rosso", b=2.4, rad=3), s.r(-14, 11, 4, 4, "legno", b=0.8), s.r(10, 11, 4, 4, "legno", b=0.8)
            for x in (-6, 0, 6):
                s.d(x, -8, MAT["rosso"][0], 1, 1), s.d(x - 3, -4, MAT["rosso"][0], 1, 1)
        with ic.cosa(12, -11) as s:
            s.e(0, 0, 6.6, mat="bianco", b=1), s.e(-1.4, 2.4, 1.6, mat=NERO, s=0), s.l(0, 2, 0, -4, 1, NERO, s=0), s.l(0, -4, 2.6, -2.4, 1, NERO, s=0), s.a(0, 0, 5.8, 0, 360, 1.4, "rosso", s=0), s.l(-4, -4, 4, 4, 1.4, "rosso", s=0)
    elif g == 1:
        for i, (x, y) in enumerate(((-11, 6), (0, 4), (11, 6), (-16, 15), (-5.4, 17), (5.4, 17), (16, 15))):
            with ic.cosa(x, y, 0.94) as s:
                bottiglia(s, 0, 0, 0.9 if i != 6 else 0.9, "bianco" if i != 6 else "vetro")
                if i == 6:                    # la settima non è proprio piena
                    s.r(-4, -5, 8, 5, "bianco", b=1.2, s=0)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-7, -13), (7, -13), (26, 24), (-26, 24)], c(ASFALTO, 4), s=0), s.p([(-3, -13), (-2, -13), (-6, 24), (-10, 24)], AMBRA, s=0), s.p([(3, -13), (2, -13), (6, 24), (10, 24)], AMBRA, s=0)
        with ic.cosa(0, -14) as s:            # il portale: due croci e una freccia
            s.r(-20, -4, 40, 9, "nero", b=1, t=0.6)
            for x in (-13, 13):
                s.l(x - 2.4, -2, x + 2.4, 3, 1.4, ROSSO, s=0), s.l(x - 2.4, 3, x + 2.4, -2, 1.4, ROSSO, s=0)
            s.l(0, -3, 0, 1, 1.4, VERDE_VIVO, s=0), s.p([(-3, 0.4), (3, 0.4), (0, 4)], VERDE_VIVO, s=0)
        with ic.cosa(0, 8) as s:              # la Galaxie di spalle
            s.piena([(-9, -2), (-6, -8), (6, -8), (9, -2)], "rosso", b=2), s.piena([(-6.6, -2.4), (-4.6, -6.6), (4.6, -6.6), (6.6, -2.4)], "vetro", b=1), s.r(-13, -3, 26, 10, "rosso", b=2.4, rad=1.6), s.r(-12, -1, 6, 5, ROSSO, s=1), s.r(6, -1, 6, 5, ROSSO, s=1), s.r(-10.4, 0.6, 3, 2, BIANCO, s=0), s.r(7.4, 0.6, 3, 2, BIANCO, s=0), s.r(-14, 5.6, 28, 3, "argento", b=1), s.r(-12, 8.4, 5, 4, "gomma", b=1), s.r(7, 8.4, 5, 4, "gomma", b=1)
    else:
        terra(ic, 13)
        with ic.cosa(3, 0, rot=-8) as s:      # la cassaforte
            s.r(-14, -14, 28, 25, "acciaio", b=2.4, rad=1.6), s.r(-10.6, -10.6, 21, 18, "acciaio", b=1.4, t=0.6), s.e(0, -1.6, 5.4, mat="argento", b=1.4)
            for a in range(0, 180, 45):
                s.l(*giro(0, -1.6, 7, a), *giro(0, -1.6, 7, a + 180), 1.4, "ottone", s=0)
            s.e(0, -1.6, 2, mat="ottone", b=1), gomma(s, -9, 11.6, 4.6, "argento", "rossa"), gomma(s, 9, 11.6, 4.6, "argento", "rossa")
        for x, y in ((-15, -10), (-18, -3), (-14, 5)):
            with ic.cosa(x, y) as s:
                moneta(s, 0, 0, 2.6)
        scia(ic, ((-20, 1, 5), (-21, 9, 6)))


def litri_cavalli(ic, g):
    """Un litro, la polizia, il collettore di mezza altezza, i sette litri che traboccano."""
    if g == 0:
        with ic.cosa(-5, 14) as s:
            bottiglia(s, 0, 0, 1.4)
        with ic.cosa(10, 1) as s:             # e un pistone grande uguale
            pistone(s, 0, 0, 0.9)
    elif g == 1:
        with ic.cosa(0, 5) as s:              # la sirena sul tetto
            s.r(-19, 4, 38, 6, "bianco", b=1.6), s.r(-9, 1, 18, 4, "argento", b=1.2), s.piena([(-8, 1), (-7, -12), (0, -16), (7, -12), (8, 1)], "rosso", b=3.4, t=0.6), s.l(-3, -11, -3, -2, 1.4, BIANCO, s=0)
            s.p(stellato(0, 7, 3.4, 1.4), AMBRA, s=0)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                for a in (-26, 0, 26):
                    s.l(*giro(0, -3, 12, a if v > 0 else 180 - a), *giro(0, -3, 17, a if v > 0 else 180 - a), 1.6, "rosso", s=0, t=1)
    elif g == 2:
        with ic.cosa(0, 4) as s:              # il collettore: i condotti che salgono alla base del carburatore
            for v in (-1, 1):
                for k in range(3):
                    s.curva([(v * 3, -8 + k * 1.6), (v * 9, -7 + k * 4), (v * 17, -2 + k * 6)], 4, "argento")
                s.r(v * 17 - 2.4, -5, 5, 20, "argento", b=1.4)
            s.r(-7, -13, 14, 10, "argento", b=2)
            for x, y in ((-3, -10.4), (3, -10.4), (-3, -5.6), (3, -5.6)):
                s.e(x, y, 2, mat=NERO, s=0)
        with ic.cosa(0, 14) as s:
            s.r(-6, -4, 12, 8, "blu", b=1), s.t(0, 0, "428", BIANCO)
    else:
        with ic.cosa(0, 6) as s:
            v8(s, "blu", "argento"), s.r(-7, -11, 14, 6, "argento", b=1.2), s.e(0, -12.6, 10, 3.6, "oro", b=1.6)
        for x in (-18, 18):
            with ic.cosa(x, 13, ombra=False) as s:
                fiamma(s, 0, 4, 7, 14)
        with ic.cosa(ombra=False) as s:       # quello che trabocca
            for x, h in ((-13, 9), (-7, 5), (8, 7), (13, 11)):
                s.r(x - 1, -8, 2.4, h, "giallo", b=1), s.e(x, h - 8, 1.8, mat="giallo", b=1)
        with ic.cosa(0, 5) as s:
            s.r(-5, -6, 10, 13, "nero", b=1, t=0.6), s.t(0, 0.6, "7", AMBRA, 2)


def litri_fari(ic):
    """Un angolo del muso: i due fari uno sopra l'altro, e il cespuglio in mezzo."""
    with ic.cosa(0, -1) as s:
        s.piena([(-20, 14), (-20, -9), (-8, -14), (13, -15), (18, -11), (17, 14)], "rosso", b=3), s.r(1, -12, 14, 25, "argento", b=1.6, rad=3), s.r(-20, -4, 21, 11, "nero", b=1)
        for y in (-3, 0, 3, 6):
            s.r(-20, y, 21, 1, "argento", b=0, s=0)
        for y in (-5, 6):
            s.e(8, y, 5, mat="argento", b=1), s.e(8, y, 3.8, mat=CREMA, s=0), s.e(7, y - 1, 1.4, mat=BIANCO, s=0)
    with ic.cosa(ombra=False) as s:
        s.nuvola([(-15, 15, 4.6), (-8, 17, 4), (-1, 15, 3.6), (6, 18, 3.6), (13, 16, 4), (18, 13, 3)], "bosco", b=3, t=0.6), s.via([(-10, 14), (-12, 6), (-9, 2)], 1, "legno"), s.e(-13, 6, 2, 1.2, "verde", b=0.6), s.e(-8, 2, 2, 1.2, "verde", b=0.6)


def litri_biff(ic):
    """Due portaerei che si sorpassano: servirebbe un'icona più larga."""
    from traguardi import impala58
    with ic.cosa(3, -1, 0.84) as s:
        impala58(s, "nero")
    with ic.cosa(-1, 17, 0.88) as s:
        litri(s)
    with ic.cosa(0, -13) as s:                # l'ancora
        s.a(0, -4, 1.8, 0, 360, 1.4, "argento"), s.l(0, -2, 0, 6, 1.8, "argento"), s.l(-4, 0, 4, 0, 1.6, "argento"), s.a(0, 0, 6, 25, 155, 2, "argento")


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("ernie", "barbara", "steve", "mitch", "ron", "phil",
           "nonna_km", "nonna_cavalli", "nonna_parabrezza", "nonna_jeb", "scatola_quarto", "scatola_stile", "scatola_ogive", "scatola_erica",
           "saetta_km", "saetta_velocita", "saetta_banco", "saetta_betty", "furia_quarto", "furia_vinte", "furia_dito", "furia_sarge",
           "ragioniere_giri", "ragioniere_quarto", "ragioniere_colpi", "ragioniere_luna", "litri_velocita", "litri_cavalli", "litri_fari", "litri_biff")
