#!/usr/bin/env python3
"""Le icone degli obiettivi della decima ondata: sei rivali (Clem, Vivian, Marigold, Claudette, Frisco, Mae) e sei auto (Ford Model A Roadster '29, Lincoln-Zephyr '40,
Volkswagen Tipo 2 '63, Studebaker Avanti '63, Meyers Manx '66, AMC SC/Rambler '69).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
from traguardi import (AMBRA, ASFALTO, BIANCO, CIELO, CREMA, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, STACCO, TERRA, VERDE, VERDE_VIVO, c, dall_alto, fiamma, freccia, giro, luccica, moneta, morbida,
                       palma, scacchi, sole, stellato, terra)
from traguardi_ondata2 import giu, gomma, scia, suolo
from traguardi_ondata6 import v8
from traguardi_ondata8 import cactus, finestre, margherita, matita, scritta
from traguardi_ondata9 import tavola

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"modela_quarto": ("prato", "salotto", "sale", "marche"), "modela_banco": ("ovale", "marche", "notte", "prato"), "zephyr_velocita": ("alba", "marche", "salotto", "notte"),
                              "zephyr_stile": ("ovale", "marche", "salotto", "prato"), "bus_strada": ("alba", "ovale", "notte", "notte"), "bus_quarto": ("mare", "prato", "marche", "alba"),
                              "avanti_velocita": ("salotto", "marche", "prato", "sale"), "avanti_quarto": ("marche", "prato", "salotto", "notte"), "manx_salti": ("marche", "mare", "alba", "notte"),
                              "manx_quarto": ("mare", "alba", "marche", "ovale"), "rambler_quarto": ("salotto", "marche", "mare", "ovale"), "rambler_fumo": ("notte", "prato", "marche", "salotto")}.items() for g, q in enumerate(v)}


# ==================================================================================================== LE SEI SAGOME: di profilo, muso a destra, ruote in y = 0

def filanti(s, x, y, q=5, mat="giallo"):
    """La ruota a raggi sottili della Model A: la gomma stretta, tanto cerchio."""
    s.e(x, y, q, mat="gomma", b=1.2), s.e(x, y, q - 1.3, mat=NERO, s=0)
    for i in range(4):
        s.l(*giro(x, y, q - 1.6, i * 45), *giro(x, y, q - 1.6, i * 45 + 180), 1, mat, s=0, t=0.6)
    s.e(x, y, 1.4, mat="argento", b=1, s=0)


def modela(s, mat="salvia", nuda=False, tela=True, ruote="giallo"):
    """La Model A Roadster: il radiatore dritto, il parabrezza in piedi, la capote piegata in coda, i parafanghi a onda. `nuda`: senza parafanghi, da corsa."""
    if tela:
        s.piena([(-17.4, -14), (-16.6, -17.4), (-10, -17.8), (-5.4, -16), (-6, -13.4)], "sabbia", b=2), s.l(-15.6, -15.4, -7, -15.2, 1, MAT["sabbia"][1], s=0)
    s.l(4.4, -13, 3, -21.4, 1.6, "argento"), s.l(2.4, -13, 1, -16, 1.6, NERO, s=0), s.l(-0.6, -15.4, 2, -17.4, 1.4, "nero", t=1.4)
    s.p([(-16.6, -5), (-17, -11), (-15.4, -14.2), (-5.4, -14.4), (-3.6, -12.6), (1.6, -12.8), (3.2, -14.4), (6, -14.2), (15, -13.6), (15, -5)], mat, b=2.2)
    s.l(-3.4, -12, -3.4, -5.4, 1, giu(mat), s=0), s.l(3.6, -13.6, 3.6, -5.4, 1, giu(mat), s=0), s.via([(-15.6, -11.4), (14, -11.4)], 1, MAT["giallo"][4], s=0)
    for i in range(4):
        s.d(6 + i * 2, -9.6, giu(mat), 1, 4)
    s.p([(14.4, -15), (17, -14.6), (17, -4.6), (14.4, -4.6)], "argento", b=1.2), s.d(15.4, -16.4, "argento", 1, 1)
    if nuda:
        s.via([(13, -6), (8, -3.4), (-3, -3.4)], 1.4, "argento")
    else:
        s.curva([(-21, -5.4), (-18.6, -9.6), (-12.6, -11), (-7.6, -8), (-5, -3.4), (4, -3.2), (7.4, -7.4), (12.6, -11), (17.4, -10), (20.6, -6.4)], 2.4, "nero", t=2)
    s.e(18.6, -11.6, 2.2, mat="argento", b=1.2), s.d(18.8, -12.4, CREMA, 1, 2), s.d(-18.6, -11, ROSSO, 1, 2)
    filanti(s, -12.8, -5, 5, ruote), filanti(s, 13, -5, 5, ruote)


def zephyr(s, mat="acqua"):
    """La Zephyr: una goccia, il muso a prua che taglia, il finestrino piccolo, le ruote dietro sotto le gonne."""
    s.piena([(-23, -4.6), (-20, -8.4), (-14, -12.2), (-8, -15), (-3, -16), (1, -14.8), (4.6, -11.8), (12, -12), (18.6, -11.4), (21.4, -8.4), (22.4, -4), (0, -2.8), (-21, -3)], mat, b=3.4)
    finestre(s, [(-10, -10.8), (-7.6, -12.8), (-4.8, -13.8), (-4.8, -10.8)], [(-3.4, -10.8), (-3.4, -14), (-0.4, -13.4), (2.6, -10.8)])
    s.l(-5, -10.4, -5, -4, 1, giu(mat), s=0), s.l(3.4, -10.4, 3, -4, 1, giu(mat), s=0), s.curva([(-18, -7.4), (-8, -9.4), (4, -9.6), (17, -10)], 1, "argento", s=0, t=1)
    s.piena([(5.4, -3), (7, -7.4), (12, -9.8), (17.4, -8), (20, -3)], mat, b=2.4, t=1), s.piena([(-20.4, -3), (-18, -6.6), (-12.6, -8.6), (-7.6, -6.4), (-6, -3)], mat, b=2.4, t=0.8)
    s.p([(19.4, -10), (21.4, -8.4), (22.6, -4.4), (18.4, -4.4)], "argento", b=1), s.d(20, -7, NERO, 1, 2)
    s.e(16.6, -7.4, 1.5, mat="argento", b=1), s.d(16.6, -8, CREMA, 1, 1), s.r(18.6, -4.2, 4.6, 1.8, "argento", b=1), s.r(-23, -4.2, 4.4, 1.8, "argento", b=1), s.d(-20.6, -6.4, ROSSO, 1, 2)
    s.metti(s.M_e(-12.8, -2.4, 3.6, 2.4) & (s.V > -2.8), "gomma", 1), gomma(s, 12.6, -3.6, 3.9)


def bus(s, mat="rosso", alto="bianco", lucernari=True):
    """Il Tipo 2: la pagnotta a due toni, la fila di finestre, i vetrini nel tetto, la V che scende sul muso tondo."""
    s.piena([(-20, -14), (-19.4, -21), (-16, -23.6), (0, -24.2), (13, -23.6), (17, -20.6), (19.6, -13), (19, -10), (-20, -10)], alto, b=2.4, t=0.6)
    s.piena([(-20.6, -13.4), (12, -13.4), (15.6, -11.4), (20.4, -13.6), (20.6, -7), (19.4, -3.4), (0, -3), (-19.6, -3.4), (-20.8, -8)], mat, b=2.6)
    if lucernari:
        for i in range(4):
            s.r(-13.6 + i * 5.6, -23, 4, 1.6, "acqua", b=1, t=0.6)
    finestre(s, *[[(x, -15.2), (x, -19.8), (x + 4.4, -19.8), (x + 4.4, -15.2)] for x in (-18, -11.8, -5.6, 0.6)], [(6.8, -15.2), (6.8, -19.8), (11.6, -19.8), (11.6, -15.2)], [(13.4, -15.2), (13.4, -19.8), (15.2, -19.4), (17.2, -15.2)])
    s.via([(-20, -12.8), (11.4, -12.8), (15.4, -10.8), (20, -13)], 1, "argento", s=0, t=1)
    for x in (-5, 0.6, 6.2, 12):
        s.l(x, -12, x, -5, 1, giu(mat), s=0)
    s.e(18.4, -9, 1.9, mat="argento", b=1), s.d(18.6, -9.8, CREMA, 1, 2), s.d(-21, -9.6, ROSSO, 1, 2), s.r(17, -4.6, 5, 1.8, "bianco", b=1), s.r(-22.4, -4.6, 4.6, 1.8, "bianco", b=1)
    gomma(s, -11.8, -3.7, 4), gomma(s, 10.6, -3.7, 4)


def bus_dietro(s, mat="turchese", alto="bianco"):
    """Il Tipo 2 da dietro: il lunotto con la tendina, il portellone, le luci tonde. La base in y = 0, largo 24."""
    for v in (-1, 1):
        s.r(v * 8 - 2.4, -4, 5, 4.4, "gomma", b=1.2)
    s.piena([(-11.4, -13), (-10.6, -21), (-7, -24.4), (7, -24.4), (10.6, -21), (11.4, -13)], alto, b=2.4, t=0.6), s.piena([(-12, -14), (12, -14), (12.4, -6), (11, -2.4), (-11, -2.4), (-12.4, -6)], mat, b=2.4, t=0.4)
    s.r(-7.4, -21, 14.8, 6, "vetro", b=1, t=-1, rad=1), s.r(-7, -12, 14, 7, mat, b=1, t=0.8), s.r(-2, -7, 4, 1.4, "argento", b=1), s.r(-12, -14.4, 24, 1, "argento", s=0, t=1)
    for v in (-1, 1):
        s.e(v * 9.6, -8.6, 1.6, 2, "rosso", b=1.4, t=0.8)
    s.r(-12.6, -3.8, 25.2, 2.2, "bianco", b=1)


def avanti(s, mat="turchese", numero=None):
    """La Avanti: un cuneo, il muso basso e liscio senza calandra, il fianco che si stringe a metà, la coda alta e tronca."""
    s.p([(-15.6, -11.8), (-8, -17), (-6, -17.6), (1, -17.6), (3.4, -16.6), (8.4, -11.4)], mat, b=1.6)
    finestre(s, [(-13.6, -12.2), (-8.4, -15.8), (-6.4, -15.8), (-6.4, -12.2)], [(-5, -12.2), (-5, -16), (0.6, -16), (2.6, -15.4), (5.8, -12.2)])
    s.piena([(-20.6, -12), (-16, -13), (-8, -11.6), (0, -11.2), (8, -11.8), (14, -11), (20, -9.2), (22, -6.8), (20.4, -3.4), (12, -2.8), (0, -3), (-18, -3), (-20.4, -6)], mat, b=2.8)
    s.curva([(-19, -9.4), (-10, -9), (-2, -7.4), (8, -8.6), (18, -8)], 1, MAT[mat][6], s=0), s.curva([(-18, -8.2), (-10, -7.8), (-2, -6.2), (8, -7.4), (18, -6.8)], 1, MAT[mat][1], s=0)
    s.l(-5.6, -11, -5.6, -4, 1, giu(mat), s=0), s.l(6, -11, 5.2, -4, 1, giu(mat), s=0)
    if numero:
        s.e(0, -7.4, 3.6, mat=BIANCO, s=1), s.t(0.4, -7, numero, NERO)
    s.e(19.2, -7.8, 1.9, mat="argento", b=1), s.d(19.4, -8.4, CREMA, 1, 2), s.r(18, -4.6, 4.8, 1.4, "argento", b=1), s.r(-22, -5, 4.6, 1.6, "argento", b=1), s.r(-21, -10.4, 1.6, 2.6, "rosso", b=1)
    gomma(s, -12.4, -3.7, 4.1, fascia="no"), gomma(s, 12.8, -3.7, 4.1, fascia="no")


def grossa(s, x, y, q, mat="argento"):
    """La gomma da sabbia, larga e scolpita."""
    s.e(x, y, q, mat="gomma", b=2)
    for i in range(10):
        u, v = giro(x, y, q - 0.7, i * 36 + 9)
        s.d(u - 0.5, v - 0.5, MAT["gomma"][5])
    s.e(x, y, q * 0.5, mat=mat, b=1.4), s.d(x - 0.5, y - 0.5, NERO)


def manx(s, mat="arancio", pilota=False):
    """La Manx: un guscio senza porte, i parafanghi gonfi, i fari dritti sul muso, il roll bar, dietro le ruote grosse e il motore all'aria."""
    s.via([(-9.6, -11), (-8.4, -20.6), (-5.4, -21.4), (-2.6, -11)], 1.8, "argento"), s.p([(7.4, -12), (3, -12), (0.6, -20), (4.4, -20)], "vetro", b=1, t=1.6), s.l(7, -12, 4, -20, 1.4, "argento", s=0, t=1), s.l(0.6, -20, 4.4, -20, 1, "argento", s=0, t=1)
    s.r(-6.6, -14.8, 4.4, 5, "nero", b=1.4, rad=1, t=1.6)
    if pilota:
        s.e(-2, -18.6, 2.6, mat="rosso", b=2), s.r(-3, -16, 4, 5, "bianco", b=1.4), s.d(-0.6, -18.8, NERO, 2, 1)
    s.r(-20.4, -10.6, 6, 5.4, "acciaio", b=1.4), s.l(-20, -5, -23, -8.6, 1.8, "argento"), s.e(-18, -11.4, 1.8, mat="argento", b=1)
    s.piena([(-18.6, -9), (-16, -13), (-10.4, -14.4), (-5.4, -12), (-3.6, -8.6), (3, -8.4), (5, -12.4), (10, -13.6), (16, -12.4), (20.4, -9.4), (20.6, -6.6), (15, -6), (8, -4.4), (-6, -4), (-17, -6)], mat, b=2.8)
    s.curva([(-15, -12), (-10, -13), (-6.6, -10.6)], 1, MAT[mat][6], s=0), s.curva([(6.6, -12), (11, -12.4), (17, -10.4)], 1, MAT[mat][6], s=0)
    s.l(11.4, -13, 11.4, -15, 1.4, "argento"), s.e(12, -16, 2.4, mat="argento", b=1.4), s.d(12.4, -17, CREMA, 2, 2), s.via([(18, -5), (21.6, -5.4), (22, -8.6)], 1.4, "argento")
    grossa(s, -11.6, -5.4, 5.8), grossa(s, 13.4, -4.2, 4.4)


def rambler(s, mat="bianco", strisce=True, scatola=True):
    """La SC/Rambler: una berlinetta tutta spigoli, bianca, la fascia rossa sul fianco, la riga blu, la scatola dell'aria sul cofano."""
    if scatola:
        s.p([(7.6, -11), (8, -15), (15, -15), (16.4, -11)], mat, b=1.2, t=0.6), s.r(14.4, -14.4, 1.8, 2.8, NERO, s=0), s.r(9, -13.6, 4, 1.4, ROSSO, s=0)
    s.p([(-14.4, -11), (-10.6, -17.6), (2, -17.8), (7, -11)], mat, b=1.8, t=0.4)
    if strisce:
        s.metti(s.M_r(-9, -18, 5, 2.2), MAT["blu"][3], s=0, su=True)
    finestre(s, [(-11.8, -11.4), (-9.2, -15.8), (-5, -15.8), (-5, -11.4)], [(-3.6, -11.4), (-3.6, -15.8), (1.2, -15.8), (4.6, -11.4)])
    s.p([(-20.6, -11), (-14, -11.8), (8, -11.8), (19.6, -11), (20.6, -9.6), (20, -3), (-20, -3), (-21, -6)], mat, b=2)
    if strisce:
        s.metti(s.M_r(-22, -9.4, 44, 3.6), "rosso", 1.4, s=0, t=0.4, su=True), s.metti(s.M_r(-22, -5, 44, 1.6), MAT["blu"][3], s=0, su=True)
    s.l(-4.2, -11, -4.2, -4, 1, STACCO[MAT[mat][3]], s=0), s.l(6, -11, 5.6, -4, 1, STACCO[MAT[mat][3]], s=0)
    s.r(19, -10.4, 2.4, 5, "argento", b=1), s.d(19.6, -9.6, CREMA, 1, 2), s.r(-21.6, -9.8, 1.6, 3, "rosso", b=1), s.r(17.6, -4.8, 5, 1.8, "argento", b=1), s.r(-22.6, -4.8, 5, 1.8, "argento", b=1)
    gomma(s, -12.4, -3.7, 4.1, "blu" if strisce else "argento", "no"), gomma(s, 12.6, -3.7, 4.1, "blu" if strisce else "argento", "no")


def cuscinetti(ic, tondi, mat="bianco", b=2.4, t=0.4):
    """Sbuffi in primo piano: polvere, schiuma, fumo."""
    with ic.cosa(ombra=False) as s:
        s.nuvola(tondi, mat, b=b, t=t)


# ==================================================================================================== I RIVALI

def oliatore(s, mat="rame"):
    """L'oliatore dal becco lungo di Clem: il fondo in y = 9, il becco in alto a destra."""
    s.a(-9.6, 1, 5, 80, 285, 2.2, mat, t=-0.4), s.l(3, -4, 15.6, -17, 2, mat, t=0.6), s.l(15.6, -17, 19, -15.4, 1.6, mat, t=0.6)
    s.piena([(-10.4, 8), (-10, 1), (-6, -4), (0, -6.4), (5, -4), (9, 1), (9.4, 8)], mat, b=5), s.r(-11.4, 7, 22, 2.8, mat, b=1.2, t=0.6), s.e(-1, -7.4, 3, 1.8, "argento", b=1.2)


def goccia(s, x, y, q, mat="oro"):
    """Una goccia che cade: x, y è il centro della pancia."""
    s.piena([(x, y - q * 2.1), (x + q * 0.5, y - q * 0.9), (x + q, y + q * 0.1), (x + q * 0.7, y + q * 0.8), (x, y + q), (x - q * 0.7, y + q * 0.8), (x - q, y + q * 0.1), (x - q * 0.5, y - q * 0.9)], mat, b=q * 0.8)
    if q > 3:
        s.d(x - q * 0.5, y - q * 0.2, BIANCO, 1, 2)


def covone(s, x, y, w=12, h=8):
    """Una balla di fieno legata con due spaghi: x, y è l'angolo in alto a sinistra."""
    s.r(x, y, w, h, "giallo", b=1.8)
    for i in range(int(w * h // 12)):
        s.d(x + 1 + (i * 5) % (w - 2), y + 1 + (i * 3) % (h - 2), MAT["giallo"][1 if i % 2 else 5], 2, 1)
    for k in (0.28, 0.72):
        s.r(x + w * k - 0.5, y, 1, h, MAT["cuoio"][2], s=0)


def fienile(s, porta=True):
    """Il fienile rosso con il tetto spezzato, la base in y = 14, largo 30."""
    s.p([(-15, 14), (-15, -4), (-10, -12), (0, -16.4), (10, -12), (15, -4), (15, 14)], "rosso", b=1.6, t=-0.4)
    for x in range(-12, 14, 4):
        s.metti(s.M_r(x, -16, 1, 30), MAT["rosso"][1], s=0, su=True)
    s.via([(-17, -2.6), (-11, -12.6), (0, -17.6), (11, -12.6), (17, -2.6)], 2.6, "bianco", b=1.2)
    if porta:
        s.r(-8, -1, 16, 15, "bianco", b=1), s.r(-6.6, 0.4, 13.2, 13.6, MAT["mogano"][0], s=0), s.r(-3, -10.4, 6, 6, "bianco", b=1), s.r(-2, -9.4, 4, 4, NERO, s=0)


def gallina(s, mat="bianco", cova=False):
    """La gallina di profilo, il becco a destra, i piedi in y = 0."""
    if not cova:
        s.l(-1, -4, -1, 0, 1, "arancio"), s.l(2, -4, 2, 0, 1, "arancio")
    s.piena([(-9, -12), (-6, -9), (-1, -9), (2, -12), (3, -15), (6, -15), (7, -11), (6, -5), (2, -3), (-4, -3), (-8, -6)], mat, b=3), s.curva([(-5, -7), (-1, -5), (2, -7.4)], 1, MAT[mat][1], s=0)
    s.nuvola([(3.6, -16.4, 1.4), (5.4, -16.8, 1.4)], "rosso", b=1), s.p([(6.6, -14), (9.4, -12.8), (6.6, -12)], "arancio", b=1), s.d(4.8, -14.4, NERO, 1, 1), s.d(6, -11, ROSSO, 1, 2)


def trattore(s, mat="verde", ruote="giallo"):
    """Il trattore di una volta, muso a destra: la ruota grande dietro, il camino, il volante, il sedile di ferro. In y = 0 la terra."""
    s.l(-5.4, -12, -9, -17, 1.4, "ferro", t=1), s.e(-5, -18, 1.4, 3.4, "nero", b=1, t=1.6), s.p([(-15, -15), (-8.4, -15), (-9, -12.6), (-13, -12)], "acciaio", b=1)
    s.l(9, -13, 9, -22, 2, "acciaio"), s.r(7.6, -19, 3, 4, "nero", b=1, t=1.6)
    s.p([(-9, -5), (-9, -11), (-1, -13.4), (15, -13.4), (16, -11), (16, -5.4)], mat, b=2.2), s.r(14.4, -12.6, 2.4, 7.4, "ferro", b=1, t=1)
    for i in range(3):
        s.r(3 + i * 3, -10, 1.4, 3.6, giu(mat), s=0)
    s.e(-9, -8, 8, mat="gomma", b=2.4)
    for i in range(14):
        x, y = giro(-9, -8, 7.6, i * 360 / 14)
        s.d(x - 0.5, y - 0.5, MAT["gomma"][6])
    s.e(-9, -8, 4.6, mat=ruote, b=1.8), s.e(-9, -8, 1.4, mat="rosso", b=1), s.e(12, -4.4, 4.4, mat="gomma", b=1.6), s.e(12, -4.4, 2, mat=ruote, b=1)


def cappello(s, x=0, y=0, k=1.0):
    """Il cappello di paglia sfrangiato di Clem."""
    s.p([(x - 11 * k, y + 1), (x - 8 * k, y - 0.6), (x + 8 * k, y - 0.6), (x + 11 * k, y + 1), (x + 9 * k, y + 2), (x + 6.6 * k, y + 1.4), (x + 4 * k, y + 2.4), (x, y + 1.6), (x - 4 * k, y + 2.4), (x - 7 * k, y + 1.4), (x - 9 * k, y + 2)], "sabbia", b=1.2, t=0.4)
    s.piena([(x - 6 * k, y), (x - 5.4 * k, y - 5 * k), (x - 1 * k, y - 7 * k), (x + 4 * k, y - 6 * k), (x + 6 * k, y)], "sabbia", b=2), s.r(x - 6 * k, y - 2 * k, 12 * k, 1.8, "rosso", b=1, s=0)


def clem(ic, g):
    """La goccia che ingrassa sotto il becco, il gallo davanti al sole, le balle nel fienile, la gallina che ha preso il posto sul trattore."""
    if g == 0:
        ic.alone(12, 2, 11, 2)
        with ic.cosa(-6, 3) as s:
            oliatore(s, "salvia")
        with ic.cosa(13.4, 4.4) as s:
            goccia(s, 0, 0, 6)
        luccica(ic, 19, -5, 1, AMBRA)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for i in range(12):
                s.l(*giro(1, 1, 12.6, i * 30 + 8), *giro(1, 1, 16, i * 30 + 8), 1.8, AMBRA, s=0)
            s.e(1, 1, 11, mat=c(PAGLIA, 11), s=0), s.e(1, 1, 8.6, mat=c(PAGLIA, 13), s=0)
        with ic.cosa(0, 10) as s:             # lo steccato
            s.r(-15, 1, 30, 2.6, "legno", b=1, t=1.4), [s.p([(x, 7), (x, -2), (x + 2, -4), (x + 4, -2), (x + 4, 7)], "legno", b=1.2, t=1) for x in (-14, -7, 3, 10)]
        with ic.cosa(-1, -2) as s:            # e lui, a becco aperto
            s.l(-1, 7, -1, 11, 1.2, "giallo"), s.l(3, 7, 3, 11, 1.2, "giallo")
            for q, m in (([(-4, 2), (-10, -2), (-15, -9), (-13, -13)], "bosco"), ([(-4, 3), (-11, 0), (-16.4, -4), (-17, -8)], "petrolio"), ([(-4, 4), (-10, 4), (-14, 2), (-16, -1)], "bosco")):
                s.curva(q, 3.2, m, t=1)
            s.piena([(-8, 1), (-3, -1), (2, -3), (3.4, -10), (7, -13), (10, -11), (9.4, -5), (9, 1), (6, 6), (0, 8), (-6, 6)], "arancio", b=4), s.piena([(2, -3), (4, -10), (7, -12.4), (9.4, -10), (9, -2), (5.4, 0)], "giallo", b=2, s=0), s.piena([(-5, 1), (1, 0), (3, 3), (-1, 6), (-6, 4)], "cuoio", b=2, t=0.4)
            s.nuvola([(4.6, -14.6, 1.8), (7.4, -16, 2), (10, -14.4, 1.6)], "rosso", b=1.4), s.p([(9.6, -11.4), (14.6, -14.4), (10.6, -9.6)], "giallo", b=1), s.p([(9.6, -9.4), (13.6, -8.4), (9.4, -7.8)], "giallo", b=1, t=-0.8), s.d(7, -11, NERO, 1, 2), s.piena([(9, -7), (11, -5), (10, -3), (8.4, -5)], "rosso", b=1)
        with ic.cosa(ombra=False) as s:
            for a in (-52, -24, 4):
                s.l(*giro(14, -13, 3.4, a), *giro(14, -13, 6.6, a), 1.6, "giallo")
    elif g == 2:
        with ic.cosa(0, -1) as s:
            fienile(s)
        with ic.cosa(0, -1) as s:
            covone(s, -6, 1.6, 12, 6), covone(s, -13, 7.6, 13, 8), covone(s, 0.6, 7.6, 13, 8)
        with ic.cosa(15, 3, rot=12) as s:     # il forcone
            s.l(0, -4, 0, 13, 2, "legno", t=1.4), s.a(0, -7, 3.6, 0, 180, 1.4, "argento"), [s.l(x, -7, x, -13, 1.4, "argento") for x in (-3.6, 0, 3.6)]
        with ic.cosa(ombra=False) as s:
            for x, y in ((-16, 16), (-3, 16), (11, 16.4), (17, 15)):
                s.l(x, y, x + 3, y - 1.4, 1, "giallo")
    else:
        with ic.cosa(0, 13) as s:
            trattore(s, "rosso")
        with ic.cosa(-11, -1, 0.72) as s:     # chi occupa il sedile
            gallina(s, cova=True)
        with ic.cosa(8.6, -8, 0.84, rot=10) as s:
            cappello(s)


def tasti(s, x=0, y=0, n=7, w=5, h=16):
    """Un pezzo di tastiera, di fronte: n tasti bianchi, i neri a gruppi. x, y è il centro del bordo alto."""
    X = x - n * w / 2
    for i in range(n):
        s.r(X + i * w, y, w, h, "bianco", b=1.2, t=0.6)
    for i in range(1, n):
        if i % 7 not in (3, 0):
            s.r(X + i * w - w * 0.3, y, w * 0.6, h * 0.6, "nero", b=1, t=0.8)


def pianoforte(s, mat="nero"):
    """Il gran coda di profilo con il coperchio alzato: i piedi in y = 14, la tastiera a sinistra."""
    for x in (-12, 11):
        s.r(x - 1.4, 5, 2.8, 8, mat, b=1.2, t=1), s.e(x, 13.4, 1.6, mat="oro", b=1)
    s.l(4, -2, 8, -10, 1.2, "oro"), s.piena([(-9, -1), (-6, -6), (2, -13), (12, -17), (17, -16), (17, -12), (13, -4), (12, -1)], mat, b=2, t=1.6)
    s.piena([(-15, 5.4), (-15.4, 1), (-13, -1), (15, -1), (17, 1.4), (15.6, 5.4)], mat, b=2, t=1.2), s.r(-16.6, -0.4, 6.6, 2.4, "bianco", b=1, t=0.6), s.r(-10, 0.4, 24, 1, MAT["oro"][3], s=0)


def vivian(ic, g):
    """Il metronomo, il guanto lungo sui tasti, il gran coda sotto il riflettore con la rosa, il bicchiere con la luna dentro."""
    if g == 0:
        for a, m in ((-40, c(CIELO, 9)), (-20, c(CIELO, 11))):           # dove l'asta era un attimo fa
            with ic.cosa(0, 5, rot=a, ombra=False, filo=False) as s:
                s.l(0, 0, 0, -20, 1, m, s=0), s.p([(-3, -14), (3, -14), (4.4, -19), (-4.4, -19)], m, s=0)
        with ic.cosa(0, -3) as s:
            s.p([(-12, 16), (-5, -15), (5, -15), (12, 16)], "mogano", b=2.4, t=1), s.p([(-7.6, 9), (-3.4, -11), (3.4, -11), (7.6, 9)], "sabbia", b=1.2), s.r(-13.4, 14, 26.8, 4, "mogano", b=1.4, t=1.8)
            for i in range(6):
                s.r(-1.8, -9 + i * 3, 3.6, 1, NERO, s=0)
            s.e(0, 12, 1.6, mat="oro", b=1)
        with ic.cosa(0, 5, rot=30) as s:
            s.l(0, 1, 0, -22, 1.6, "argento", t=1), s.p([(-3, -12), (3, -12), (4.4, -17.4), (-4.4, -17.4)], "oro", b=1.6), s.e(0, 0, 1.8, mat="oro", b=1)
    elif g == 1:
        with ic.cosa(0, 0, rot=-7) as s:
            tasti(s, 0, -3, 7, 5, 17), s.r(-18, -5.4, 36, 3, "rosso", b=1, t=-0.4)
        with ic.cosa(1, -3, rot=38) as s:     # vuoto, e ancora in posa
            s.piena([(-3.6, 1), (-4.6, -9), (-5.4, -16), (5.4, -16), (4.6, -9), (3.6, 1)], "blu", b=3, t=1)
            for x, y, l in ((-3.4, 9, 5), (-0.9, 9.6, 7), (1.6, 9.4, 6.4), (4, 8.4, 4.4)):
                s.l(x * 0.9, 4, x * 1.16, y + l * 0.5, 2.6, "blu", t=1)
            s.l(-3.4, 1, -8.4, 5, 2.8, "blu", t=1), s.piena([(-4, 0), (4, 0), (5, 6), (-4.6, 6)], "blu", b=2, s=0, t=1), s.r(-5.6, -17, 11.2, 2, "argento", b=1, t=0.6), [s.d(0, y, "argento", 1, 1) for y in (-13, -10, -7)]
        luccica(ic, -13, -12, 1)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-11, -24), (-5, -24), (17, 14), (-17, 14)], c(CIELO, 7), s=0), s.p([(-9, -24), (-7, -24), (10, 14), (-10, 14)], c(CIELO, 9), s=0), s.e(0, 12, 17, 3.4, c(PAGLIA, 12), s=0)
        with ic.cosa(0, -2) as s:
            pianoforte(s)
        with ic.cosa(-7, 12, rot=64) as s:    # la rosa lanciata dalla sala
            s.l(0, 0, 0, -13, 1.4, "verde"), s.p([(0, -5), (4, -8), (3, -4)], "verde", b=1), s.e(0, 2, 3.6, mat="rosso", b=2.4), s.a(0, 2, 1.6, 30, 290, 1, MAT["rosso"][1], s=0)
        with ic.cosa(-11, -11) as s:
            s.p([(-1, 4), (4, 4), (3, 9)], "bianco", b=1), s.r(-8, -5, 16, 10, "bianco", b=1.4, rad=2.4, t=0.4), scritta(s, 0, 0, "BIS", ROSSO)
    else:
        for x, y in ((-12, -12), (-15, -3), (13, -13), (15, -1), (11, -7)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(-1, -2) as s:
            s.r(-0.8, 2, 1.8, 9, "vetro", b=1, t=2.4), s.e(0, 11.4, 6, 1.8, "vetro", b=1, t=2.4), s.p([(-12, -9), (12, -9), (0.8, 3), (-0.8, 3)], "vetro", b=1.4, t=2), s.p([(-8.6, -6), (8.6, -6), (0, 2)], "rosa", b=1.4, t=0.8), s.l(-9, -8, -2, -1, 1, BIANCO, s=0), s.r(-12, -9.4, 24, 1, BIANCO, s=0)
        with ic.cosa(10, -13, 0.8, rot=-20) as s:             # la luna al posto della scorza
            s.metti(s.M_e(0, 0, 8) & ~s.M_e(4.6, -2, 6.6), "giallo", 2.4, t=0.6)
        with ic.cosa(0, 11) as s:
            tasti(s, 0, 0, 8, 4, 7)


def calendula(s, x, y, q=4, mat="arancio"):
    """Il fiore di Marigold: due giri di petali e il bottone scuro."""
    s.p(stellato(x, y, q, q * 0.78, 9), mat, b=1.2), s.e(x, y, q * 0.62, mat="giallo", b=1.2, s=0, t=0.4), s.e(x, y, q * 0.3, mat="cuoio", b=1, s=0)


def chitarra(s, mat="arancio", bocca=True):
    """La chitarra in piedi: la cassa in basso, la paletta in alto. Alta 40, il centro della buca in y = 4."""
    s.r(-1.8, -17, 3.6, 20, "mogano", b=1, t=0.6), s.p([(-2.6, -17), (-3, -22), (3, -22), (2.6, -17)], "mogano", b=1, t=1.4)
    for v in (-1, 1):
        for y in (-21, -18.6):
            s.d(v * 3.6 - 0.5, y, "argento", 1, 1)
    s.piena([(0, -3), (5.6, -3.6), (7.4, 0), (6, 4.6), (9, 9), (9, 14), (5, 17.4), (0, 18), (-5, 17.4), (-9, 14), (-9, 9), (-6, 4.6), (-7.4, 0), (-5.6, -3.6)], mat, b=3)
    if bocca:
        s.e(0, 4, 3.6, mat="mogano", b=1, t=1), s.e(0, 4, 2.6, mat=NERO, s=0)
    s.r(-4, 11.4, 8, 2, "mogano", b=1), [s.l(x, -20, x, 11.4, 1, c(NEUTRO, 13), s=0) for x in (-0.6, 0.8)]


def occhiali_tondi(s, x, y, q=3.6, lente="viola", mat="oro"):
    """Gli occhiali tondi."""
    for v in (-1, 1):
        s.e(x + v * (q + 0.8), y, q, mat=mat, b=1), s.e(x + v * (q + 0.8), y, q - 1.2, mat=lente, b=1, s=0, t=1.4), s.d(x + v * (q + 0.8) - q * 0.4, y - q * 0.4, BIANCO)
    s.r(x - 1, y - 0.6, 2, 1.2, mat, b=1)


def marigold(ic, g):
    """La calendula sul cruscotto, il sole nella buca della chitarra, la coroncina di traverso, il furgone che torna a casa con la chitarra nel lunotto."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:      # il parabrezza a due vetri, la strada, le colline
            s.r(-24, -24, 48, 27, c(MARE, 10), s=0), s.piena([(-26, 6), (-20, -3), (-10, -7), (0, -3), (10, -8), (20, -4), (26, 6)], "verde", b=2), s.p([(-3, 6), (-0.6, -5), (0.6, -5), (3, 6)], c(ASFALTO, 8), s=0), s.r(-1, -24, 2, 28, "bianco", b=1)
        with ic.cosa(0, 3) as s:
            s.piena([(-20, 12), (-19, 1), (-10, -1), (10, -1), (19, 1), (20, 12)], "rosso", b=2.4, t=0.4), s.e(-7, 5, 5, mat="argento", b=1.2), s.e(-7, 5, 3.8, mat=NERO, s=0), s.l(-7, 5, -5, 2.6, 1, AMBRA, s=0), [s.d(*[v - 0.5 for v in giro(-7, 5, 3, a)], BIANCO) for a in (150, 210, 270, 330, 30)]
            s.r(-16, 3, 3, 2, "argento", b=1), s.r(12, 5, 5, 3, "bianco", b=1)
        with ic.cosa(6, -2) as s:             # il vasetto con la ventosa
            s.curva([(0, 2), (-0.6, -5), (0, -8)], 1.6, "verde"), s.piena([(0, -2), (4, -5), (6, -4), (3, -1)], "verde", b=1.2), s.p([(-3, 0), (3, 0), (2, 8), (-2, 8)], "acqua", b=1.6, t=1.6), calendula(s, 0, -10.4, 7)
    elif g == 1:
        for i in range(12):
            with ic.cosa(0, 4, ombra=False, filo=False) as s:
                s.l(*giro(0, 0, 13, i * 30 + 15), *giro(0, 0, 17 if i % 2 else 15.6, i * 30 + 15), 1.6, AMBRA, s=0)
        with ic.cosa(0, 1) as s:
            s.r(-2, -21, 4, 20, "mogano", b=1, t=0.6), s.p([(-3, -18), (-3.4, -23), (3.4, -23), (3, -18)], "mogano", b=1, t=1.4)
            for y in (-14, -11, -8):
                s.r(-2, y, 4, 1, MAT["argento"][4], s=0)
            s.piena([(0, -9), (7, -10), (10, -6), (8.4, -0.6), (12.4, 5), (12.4, 12), (7, 16.4), (0, 17), (-7, 16.4), (-12.4, 12), (-12.4, 5), (-8.4, -0.6), (-10, -6), (-7, -10)], "cuoio", b=3, t=0.6)
            s.p(stellato(0, 1, 9, 5.6, 12, -90), "arancio", b=1.2, t=1), s.e(0, 1, 5.4, mat="giallo", b=4, t=0.8), s.r(-5, 11, 10, 2.4, "mogano", b=1), [s.l(x, -21, x, -7, 1, c(NEUTRO, 13), s=0) for x in (-1, 0.8)], [s.l(x, 8, x, 11, 1, c(NEUTRO, 13), s=0) for x in (-1, 0.8)]
            s.d(-2, 0, MAT["cuoio"][2], 1, 1), s.d(2, 0, MAT["cuoio"][2], 1, 1), s.via([(-2, 3), (0, 4), (2, 3)], 1, MAT["cuoio"][2], s=0)
    elif g == 2:
        with ic.cosa(0, -1) as s:             # i capelli ramati, crespi
            s.nuvola([(-9, -7, 5.4), (9, -7, 5.4), (0, -10, 7), (-9, 0, 5), (9, 0, 5), (-9, 9, 4), (9, 9, 4)], "rame", b=3)
            for i, (x, y) in enumerate(((-13, -5), (-14.4, 1), (-12, 5), (-14, 9), (-10, 13), (13, -5), (14.4, 1), (12, 5), (14, 9), (10, 13))):
                s.e(x, y, 3.4, mat="rame", b=2.4, t=0.6), s.a(x, y, 1.6, 20 + i * 40, 250 + i * 40, 1, MAT["rame"][1], s=0)
            s.piena([(-7.6, -6), (7.6, -6), (8.6, 2), (6, 9), (0, 12.6), (-6, 9), (-8.6, 2)], "pelle", b=4, t=0.4)
            s.d(-5, 1, NERO, 2, 2), s.d(3, 1, NERO, 2, 2), s.d(-5, 1, BIANCO), s.d(3, 1, BIANCO), s.e(0, 5, 1.4, 1, "rosata", b=1, s=0), s.via([(-3.4, 7.6), (0, 9), (3.4, 7.4)], 1, c(LUCI, 1), s=0)
            for x, y in ((-6, 5), (-4, 4), (-5, 6.6), (5, 5), (3, 4), (6, 6.4)):
                s.d(x - 0.5, y, MAT["pelle"][1])
        with ic.cosa(0, -5) as s:             # gli occhiali alzati
            occhiali_tondi(s, 0, 0.6, 3.4)
        with ic.cosa(-1, -11, rot=-15) as s:  # e la coroncina che scivola
            s.curva([(-12, 3), (-6, 0), (0, -1), (6, 0), (12, 3)], 2, "bosco", t=1)
            for x, y, m in ((-11, 2.4, "arancio"), (-5.6, -0.6, "giallo"), (0, -1.6, "arancio"), (5.6, -0.6, "giallo"), (11, 2.4, "arancio")):
                calendula(s, x, y, 3.8, m) if m == "arancio" else (s.p(stellato(x, y, 3.4, 2.4, 8), "giallo", b=1, t=0.6), s.e(x, y, 1.2, mat="cuoio", b=1, s=0))
    else:
        sole(ic, 0, -4, 14, False)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # si torna a casa verso il sole
            s.piena([(-26, 26), (-24, 4), (-12, 1), (0, 3), (12, 1), (26, 4), (26, 26)], c(VERDE, 6), s=0), s.p([(-3, 2), (3, 2), (17, 24), (-17, 24)], c(ASFALTO, 5), s=0), [s.r(-0.5, y, 1.4, 3, AMBRA, s=0) for y in (10, 15)]
        with ic.cosa(0, 10, 0.8) as s:
            bus_dietro(s)
            s.p([(-1.4, -16.4), (-1, -23), (1.4, -23), (1.4, -16.4)], "legno", b=1, t=1), s.e(0, -16.4, 3, 1.8, "arancio", b=1.4)      # il manico nel lunotto
        for x, y, m in ((-14, 10, "arancio"), (13, 12, "arancio"), (-9, 15, "giallo"), (17, 6, "giallo")):      # quello che resta sul prato
            with ic.cosa(x, y) as s:
                calendula(s, 0, 0, 3.4, m)


def foglio_(s, w=28, h=22, mat="bianco"):
    """Un foglio da disegno, con l'angolo piegato in basso a destra."""
    s.p([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - 5), (w / 2 - 5, h / 2), (-w / 2, h / 2)], mat, b=1, t=0.8), s.p([(w / 2, h / 2 - 5), (w / 2 - 5, h / 2), (w / 2 - 5, h / 2 - 5)], mat, b=1, t=-1.6)


def occhiali_bianchi(s, x=0, y=0, k=1.0):
    """Gli occhiali grandi e squadrati di Claudette."""
    for v in (-1, 1):
        s.r(x + v * 6.6 * k - 5.6 * k, y - 4.6 * k, 11.2 * k, 9.4 * k, "bianco", b=1.4, rad=1.6 * k, t=0.8), s.r(x + v * 6.6 * k - 3.6 * k, y - 2.8 * k, 7.2 * k, 5.8 * k, "vetro", b=1, t=-0.4), s.l(x + v * 6.6 * k - 2 * k, y + 1.4 * k, x + v * 6.6 * k + 0.6 * k, y - 1.6 * k, 1, BIANCO, s=0)
    s.r(x - 1.4 * k, y - 2.4 * k, 2.8 * k, 2 * k, "bianco", b=1, t=0.8)


SCHIZZO = ["........######...........", "......##.#....##.........", ".....#..#.......#........", "...##...#........#.......", "###++++#++++++++++#######", "#.......................#", "#..###............###...#", "#.#...#..........#...#..#", "##.....##########.....###", ".#..+..#........#..+..#..", ".#.....#........#.....#..", "..#...#..........#...#...", "...###............###...."]


def claudette(ic, g):
    """Lo schizzo con la matita rossa, la tavola con pianta e prospetto, la casa mezza disegnata e mezza costruita, la pietra con gli occhiali."""
    if g == 0:
        with ic.cosa(-2, -2) as s:
            foglio_(s, 32, 25), s.r(-13, -9, 11, 1, c(MARE, 11), s=0), s.r(-13, -7, 7, 1, c(MARE, 11), s=0), s.r(-14, 8, 18, 1, c(MARE, 11), s=0)
            s.mappa(-14, -5, SCHIZZO, {"#": c(ASFALTO, 3), "+": c(ASFALTO, 11)})
        with ic.cosa(9.4, 5, 1.1, rot=38) as s:
            matita(s, "rosso", 17)
    elif g == 1:
        with ic.cosa(0, -3) as s:             # la tavola blu: sopra la pianta, sotto il prospetto
            s.r(-15, -14, 30, 29, "blu", b=1, t=-0.4)
            q = c(NEUTRO, 13)
            for x, y, w, h in ((-12, -12, 23, 1), (-12, -12, 1, 11), (10, -12, 1, 11), (-12, -2, 8, 1), (0, -2, 11, 1), (-2, -12, 1, 4), (-2, -5, 1, 4), (4, -7, 7, 1), (-13, 12, 27, 1), (-11, 4, 1, 8), (-4, 4, 1, 8), (-13, 3, 25, 2), (9, 4, 1, 8), (-9, 6, 4, 3)):
                s.r(x, y, w, h, q, s=0)
            s.a(-4, -2, 3.6, 180, 270, 1, c(MARE, 12), s=0), s.r(-8, 6, 1, 3, c(MARE, 5), s=0)
            for x in (-2, 1, 4, 7):
                s.r(x, 5, 1, 7, c(MARE, 12), s=0)
        with ic.cosa(8, 6, rot=-8) as s:      # la squadra
            m = s.M_p([(9, -14), (9, 9), (-12, 9)]) & ~s.M_p([(5.4, -5), (5.4, 5.4), (-4, 5.4)])
            s.metti(m, "arancio", 1.4, t=0.8), [s.d(8, y, MAT["arancio"][1], 1, 1) for y in (-9, -6, -3, 0, 3)]
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # a sinistra la carta, a destra il prato vero
            s.r(-24, -24, 24, 48, "blu", b=1, t=-0.4), s.r(0, -24, 24, 34, c(MARE, 11), s=0), s.r(0, 9, 24, 20, c(VERDE, 7), s=0), s.e(10, -11, 3, mat=c(PAGLIA, 14), s=0)
            for x in (-18, -13, -8, -3):
                s.r(x, -24, 1, 48, c(MARE, 5), s=0)
            for y in (-16, -11, -6, -1, 4, 9, 14):
                s.r(-24, y, 24, 1, c(MARE, 5), s=0)
        with ic.cosa(0, 0) as s:              # la metà costruita: cemento e vetro
            s.r(0, -3, 14, 13, "vetro", b=1.4, t=2), s.l(6, 7, 11, 0, 1, BIANCO, s=0), s.r(4, -2, 1.4, 13, "bianco", b=1, s=0), s.r(0, 9, 17, 2.6, "bianco", b=1), s.r(0, -6, 19, 4, "bianco", b=1.4, t=0.6), s.r(12, -2, 3, 12, "grigio", b=1.2, t=0.6), s.r(0, -13, 8, 7, "bianco", b=1.4), s.r(1, -10, 4, 2, c(PAGLIA, 13), s=0)
        with ic.cosa(ombra=False, filo=False) as s:           # e quella ancora sulla carta
            for x, y, w, h in ((-8, -13, 8, 1), (-8, -13, 1, 7), (-20, -7, 20, 1), (-20, -7, 1, 5), (-20, -3, 20, 1), (-15, -3, 1, 13), (-5, -3, 1, 13), (-18, 9, 18, 1), (-18, 9, 1, 3), (-18, 11, 18, 1), (-5, -11, 3, 1), (-5, -11, 1, 3), (-3, -11, 1, 3), (-5, -9, 3, 1)):
                s.r(x, y, w, h, BIANCO, s=0)
            for y in range(-16, 16, 3):
                s.r(-0.5, y, 1, 2, ROSSO, s=0)
    else:
        with ic.cosa(0, 5) as s:              # la prima pietra, squadrata, vista d'angolo
            s.p([(-17, -5), (0, -11), (17, -5), (0, 1)], "grigio", b=1, t=2), s.p([(-17, -5), (0, 1), (0, 13), (-17, 7)], "grigio", b=1.6, t=0.4), s.p([(17, -5), (0, 1), (0, 13), (17, 7)], "grigio", b=1.6, t=-1.4)
            for x, y in ((-13, 1), (-8, 5), (-4, 8), (-12, 5), (6, 6), (11, 2), (8, 9), (13, 5)):
                s.d(x, y, MAT["grigio"][1 if x < 0 else 0], 2, 1)
        with ic.cosa(0, -5) as s:             # che sta a guardare chi arriva
            occhiali_bianchi(s, 0, 0, 1.06)
        with ic.cosa(12.6, 9, rot=-32) as s:  # la cazzuola
            s.p([(0, 10), (-6, -1), (6, -1)], "argento", b=1.6), s.l(0, -1, 0, -5, 1.6, "argento"), s.r(-1.6, -12, 3.4, 7, "legno", b=1.4, t=1.6)


def sdraio(s, a="arancio", b="bianco"):
    """La sdraio di profilo, la testa a sinistra: i piedi in y = 9."""
    s.l(-6, 9, 10, -4, 2, "legno", t=0.6), s.l(-15, -12, 10, 9, 2, "legno", t=1.4)
    tela = morbida([(-14, -12), (-9, -2), (-1, 3.4), (6, 1), (11, -4)])
    m = s.M_l(*tela[0], *tela[1], 4)
    for (x0, y0), (x1, y1) in zip(tela, tela[1:]):
        m = m | s.M_l(x0, y0, x1, y1, 4)
    s.metti(m, a, 1.6)
    s.metti(m & (((s.U + 14) % 6) < 2.6), b, 1.4, s=0, t=0.4)


def ombrellone(s, y=-6, r_=16, a="arancio", b="bianco", palo=18):
    """L'ombrellone aperto a spicchi: y è l'orlo, il palo scende di `palo`."""
    s.l(0, y - 2, 0, y + palo, 2, "legno", t=1.6)
    cupola = s.M_e(0, y, r_, r_ * 0.76) & (s.V < y + 0.5)
    s.metti(cupola, a, r_ * 0.4, t=0.2)
    for u0, u1 in ((0.3, 0.66),):
        for v in (-1, 1):
            z = (((s.U * v) / max(r_, 1)) ** 2 + ((s.V - y) / (r_ * 0.76)) ** 2)
            k = (s.U * v) / (r_ * ((1 - ((s.V - y) / (r_ * 0.76)).clip(-1, 1) ** 2) ** 0.5 + 1e-6))
            s.metti(cupola & (k > u0) & (k < u1) & (z <= 1), b, 2, s=0, t=0.4 if v < 0 else -0.4)
    s.e(0, y - r_ * 0.78, 1.4, mat="oro", b=1)


def gabbiano_(s, x=0, y=0):
    """Il gabbiano in piedi, il becco a destra: le zampe in y."""
    s.l(x - 1, y, x - 1, y - 3, 1, "arancio"), s.l(x + 1, y, x + 1, y - 3, 1, "arancio")
    s.piena([(x - 9, y - 5), (x - 3, y - 8.4), (x + 1, y - 8), (x + 2, y - 12), (x + 5, y - 12), (x + 5.4, y - 8), (x + 2, y - 3), (x - 3, y - 2.6)], "bianco", b=2.4, t=0.4), s.piena([(x - 10, y - 5.4), (x - 3, y - 7.4), (x + 1, y - 5.4), (x - 4, y - 4)], "grigio", b=1.4), s.p([(x + 5, y - 11), (x + 8.4, y - 10), (x + 5, y - 9.2)], "arancio", b=1, t=0.6), s.d(x + 3.4, y - 11, NERO)


def fischietto(s, mat="arancio"):
    """Il fischietto del bagnino, il becco a sinistra, con l'anello."""
    s.piena([(-15, -8), (3, -8), (9, -6), (12, 0), (10, 7), (4, 10), (-2, 8), (-5, 2), (-6, -1), (-15, -1)], mat, b=3.6), s.r(-16, -8.4, 3, 7.8, mat, b=1, t=1), s.e(3.4, 1.4, 5, mat=giu(mat, 1), s=1), s.e(4.6, 3, 2.8, mat="legno", b=2.4, t=2), s.p([(-7, -8.4), (-1, -8.4), (-4, -4.4)], NERO, s=0), s.a(14, -3, 3, 200, 160, 1.6, "argento")


def spiaggia(ic, y=5):
    """Il mare, la battigia, la sabbia."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, y - 9, 48, 10, c(MARE, 7), s=0), s.r(-24, y - 9, 48, 1, c(MARE, 12), s=0)
        for x, dy, w in ((-15, -6, 6), (-4, -5, 7), (8, -7, 6), (13, -4, 4), (-10, -3, 5)):
            s.r(x, y + dy, w, 1, c(MARE, 11), s=0)
        s.piena([(-26, 26), (-24, y + 1), (-12, y - 1), (0, y + 1), (12, y - 1), (26, y + 1), (26, 26)], c(PAGLIA, 11), s=0), s.curva([(-24, y + 1), (-12, y - 1), (0, y + 1), (12, y - 1), (24, y + 1)], 1.4, BIANCO, s=0)
        for x, dy in ((-14, 5), (-6, 8), (4, 5), (11, 8), (15, 4)):
            s.d(x, y + dy, c(PAGLIA, 8), 2, 1)


def frisco(ic, g):
    """La sveglia che prende il sole, il gabbiano sull'ombrellone chiuso, il fischietto, e la sdraio con la corona."""
    if g == 0:
        spiaggia(ic, 3)
        with ic.cosa(1, 5, 1.12) as s:
            sdraio(s, "turchese")
        with ic.cosa(3, -4, 0.76, rot=12) as s:   # la sveglia, con gli occhiali da sole
            for v in (-1, 1):
                s.l(v * 3.4, 6, v * 5, 9.4, 1.6, "rosso"), s.e(v * 5, -8, 3, 2.4, "ottone", b=1.4)
            s.e(0, 0, 9, mat="rosso", b=2), s.e(0, 0, 6.6, mat="bianco", b=1, t=1), s.r(-6, -2.6, 5, 3.4, NERO, s=0), s.r(1, -2.6, 5, 3.4, NERO, s=0), s.r(-6, -2.8, 12, 1.2, NERO, s=0), s.via([(-2.4, 3), (0, 4), (2.4, 3)], 1, NERO, s=0)
    elif g == 1:
        spiaggia(ic, 6)
        with ic.cosa(0, 1) as s:              # chiuso e legato
            s.l(0, 6, 0, 15, 2, "legno", t=1.6), s.p([(0, -10), (2.6, -6), (4, 1), (5.4, 8), (3.6, 9.4), (2, 8), (0, 9.4), (-2, 8), (-3.6, 9.4), (-5.4, 8), (-4, 1), (-2.6, -6)], "arancio", b=2), s.p([(0, -10), (1, -5), (1.6, 8), (0, 9.4), (-1.6, 8), (-1, -5)], "bianco", b=1.4, s=0, t=0.4), s.r(-4, 0, 8, 1.8, "rosso", b=1), s.d(4, 1.6, ROSSO, 1, 3)
        with ic.cosa(0, -7.6) as s:
            gabbiano_(s)
        with ic.cosa(ombra=False) as s:
            s.piena([(-9, 18), (-5, 14.6), (0, 13.6), (5, 14.6), (9, 18)], "sabbia", b=2)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # il cordino
            s.curva([(13, 0), (17, 6), (12, 13), (2, 15), (-8, 13), (-14, 16)], 1.8, "rosso")
        with ic.cosa(1, -2, 1.08, rot=-12) as s:
            fischietto(s, "acciaio")
        with ic.cosa(ombra=False) as s:       # e il fischio
            for x0, y0, x1, y1 in ((-16, -9, -20, -13), (-18, -4, -22.4, -5), (-13, -13, -14, -18), (-17, 1, -21, 3)):
                s.l(x0, y0, x1, y1, 1.8, "giallo")
    else:
        spiaggia(ic, 5)
        with ic.cosa(1, -4) as s:
            ombrellone(s, 0, 17, palo=14)
        with ic.cosa(1, -14.6) as s:          # la corona al posto del pomello
            s.p([(-5, 3), (-5.6, -3), (-2.4, 0), (0, -4.4), (2.4, 0), (5.6, -3), (5, 3)], "oro", b=1.4, t=0.6), s.d(-0.5, 0.6, ROSSO, 2, 1)
        with ic.cosa(-1, 7.6, 0.92) as s:
            sdraio(s, "rosso")
        with ic.cosa(12, 12) as s:            # il secchio con la bottiglia al fresco
            s.r(-0.8, -8, 2.4, 6, "verde", b=1), s.p([(-4, -4), (4, -4), (3, 4), (-3, 4)], "argento", b=1.6)


def registratore(s, mat="salvia"):
    """La cassa a pulsanti: il display in alto, la tastiera inclinata, il cassetto. La base in y = 12, larga 28."""
    s.r(-8, -15, 14, 7, mat, b=1.4), s.r(-6.4, -13.6, 10.8, 4.4, NERO, s=0), s.t(-1, -11.4, "0.00", VERDE_VIVO), s.r(-2, -9, 3, 3, "acciaio", b=1)
    s.p([(-11, -7), (11, -7), (14, 4), (-14, 4)], mat, b=1.8, t=0.6)
    for j in range(3):
        for i in range(5):
            s.r(-8.4 - j * 0.6 + i * (3.4 + j * 0.2), -5 + j * 2.8, 2.4, 1.8, "rosso" if (i, j) == (4, 2) else "giallo" if i == 4 else "bianco", b=1, s=0)
    s.r(-15, 4, 30, 8, mat, b=1.6, t=-0.4), s.r(-3, 7, 6, 2, "argento", b=1)


def mae(ic, g):
    """Lo scontrino che non finisce più, la lampada della cassa tre, il cassetto con le monete in fila, la cassaforte con dentro l'eredità."""
    if g == 0:
        with ic.cosa(-1, 1) as s:
            registratore(s)
        with ic.cosa(ombra=True) as s:        # esce, fa un giro e arriva in terra
            q = morbida([(9.4, -8), (13, -14), (18, -12), (17, -4), (13, 3), (15, 10), (19, 15), (15, 19)])
            s.via(q, 6.6, "bianco", b=1, t=0.8)
            for x, y, w in ((13.4, -13, 4), (15.4, -9, 4), (15, -6, 4), (13, -2, 4), (11.4, 2, 4), (12, 6, 4), (14, 10, 4)):
                s.r(x - 1, y, w, 1, c(ASFALTO, 8), s=0)
    elif g == 1:
        with ic.cosa(-2, 13) as s:            # il nastro con una mela sola
            s.r(-15, -2, 32, 3, "nero", b=1, t=1.6), s.r(-15, 1, 32, 6, "argento", b=1.4), s.piena([(-9, -2), (-12, -5), (-11, -8), (-8, -7.4), (-5, -8), (-4, -5), (-7, -2)], "rosso", b=2.4), s.l(-8, -7.4, -7, -10, 1, "legno")
        with ic.cosa(-3, -5) as s:            # la lampada è spenta
            s.r(-1.4, 6, 2.8, 12, "argento", b=1), s.r(-10, -11, 20, 18, "acciaio", b=1.6, rad=2), s.r(-8.4, -9.4, 16.8, 14.8, "grigio", b=2, t=-0.4, rad=1), s.t(0.5, -2, "3", c(LUCI, 1), 2)
        with ic.cosa(9, 1, rot=9) as s:       # e la catenella con il cartello
            s.l(-3, -6, 0, -12, 1, "argento"), s.l(3, -6, 0, -12, 1, "argento"), s.r(-7, -6, 14, 9, "rosso", b=1.2, rad=1), s.r(-4.6, -2.6, 9.4, 2.2, CREMA, s=0)
    elif g == 2:
        with ic.cosa(0, -1) as s:             # il cassetto dall'alto
            s.r(-18, -13, 36, 25, "salvia", b=1.6), s.r(-16, -11, 32, 21, MAT["petrolio"][0], s=0)
            for i in range(3):                # le banconote
                x = -15 + i * 10.4
                s.r(x, -10, 9, 10, "verde", b=1, t=0.6 + (i % 2) * 0.6), s.e(x + 4.5, -5, 2.2, mat=MAT["verde"][6], s=0), s.r(x, -7.4, 9, 1, "argento", b=1, s=0)
            for i, m in enumerate(("oro", "argento", "rame", "argento")):
                x = -14.6 + i * 7.8
                s.r(x - 0.6, 1, 6.8, 8.4, NERO, s=0)
                for j in range(3):
                    s.e(x + 2.8, 7.4 - j * 2.2, 2.8, 1.9, m, b=1.2)
        with ic.cosa(0, 14) as s:             # e la moneta giusta
            moneta(s, 0, 0, 5)
        luccica(ic, 4, 10, 1)
    else:
        with ic.cosa(-2, -2) as s:            # la cassaforte aperta: al posto dei soldi, l'auto
            s.r(-13, -15, 28, 30, "ferro", b=2, t=0.6), s.r(-10.4, -12.4, 23, 24, NERO, s=0), s.r(-10.4, 6, 23, 1.6, "argento", b=1), s.r(-11, 15, 5, 2.6, "nero", b=1, t=1), s.r(8, 15, 5, 2.6, "nero", b=1, t=1)
        with ic.cosa(ombra=False, filo=False) as s:
            s.r(-12, -14, 23, 11, c(LUCI, 0), s=0), s.e(-1, -8, 10, 4.6, c(LUCI, 1), s=0), s.r(-12, -3, 23, 2, "argento", b=1), s.r(-12, -1, 23, 13, c(CIELO, 1), s=0), s.e(-1, 7, 11, 6, c(CIELO, 3), s=0)
        with ic.cosa(-1, 11, 0.56) as s:
            rambler(s)
        with ic.cosa(-1, -8) as s:            # il testamento, con il sigillo
            s.r(-8, -4, 16, 8, "carta", b=1), s.r(-6, -2, 11, 1, c(ASFALTO, 8), s=0), s.r(-6, 0, 6, 1, c(ASFALTO, 8), s=0), s.e(4.6, 1.6, 2.2, mat="rosso", b=1.4)
        with ic.cosa(17, -1) as s:            # lo sportello
            s.p([(-3, -16), (3.6, -13), (3.6, 15), (-3, 17)], "ferro", b=1.6, t=1.6), s.e(0.4, 0, 2.4, 4, "oro", b=1.4)


# ==================================================================================================== FORD MODEL A ROADSTER 1929

def modela_quarto(ic, g):
    """Lo steccato e la cassetta della posta, la testata che esce dal catalogo, il lago asciutto senza parafanghi, la sedia a dondolo con le fiamme."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 26, c(MARE, 10), s=0), s.piena([(-26, 10), (-24, -2), (-12, -6), (0, -2), (12, -5), (26, -1), (26, 10)], c(VERDE, 5), s=0), s.r(-24, 3, 48, 24, c(PAGLIA, 7), s=0), s.r(-24, 3, 48, 1, c(VERDE, 9), s=0)
            for x, y, w in ((-19, 14, 8), (-4, 15, 9), (10, 14, 7)):
                s.r(x, y, w, 1, c(PAGLIA, 5), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:       # lo steccato, e il fienile in fondo
            s.r(-14.4, -9, 9, 7, "rosso", b=1), s.p([(-16, -8), (-10, -13), (-4, -8)], "bianco", b=1), s.r(-24, -1, 48, 1.4, "legno", b=1, t=2), s.r(-24, 2, 48, 1.4, "legno", b=1, t=2), [s.r(x, -3.4, 2, 8, "legno", b=1, t=2) for x in (-19, -8, 3, 14)]
        with ic.cosa(0, 14, 0.9) as s:
            modela(s)
        cuscinetti(ic, ((-19, 12, 2.4), (-21, 9, 2)), "sabbia", 2)
    elif g == 1:
        with ic.cosa(0, 7) as s:              # il catalogo aperto
            s.p([(-19, -6), (0, -3), (0, 9), (-19, 6)], "carta", b=1, t=0.4), s.p([(19, -6), (0, -3), (0, 9), (19, 6)], "carta", b=1, t=-0.2)
            for y in (0, 2, 4):
                s.l(-16, y, -3, y + 2, 1, c(ASFALTO, 9), s=0)
            s.l(5, 5.4, 16, 3.4, 1, c(LUCI, 3), s=0), s.p([(-19, 6), (0, 9), (19, 6), (19, 8), (0, 11), (-19, 8)], "blu", b=1)
        with ic.cosa(0, -3) as s:             # e la testata, che ne è già uscita
            s.r(-17, -4, 34, 9, "argento", b=1.6, rad=1.6), s.r(-17, 3.4, 34, 2.4, "rame", b=1)
            for i in range(9):
                s.r(-14.6 + i * 3.6, -2, 1, 4, MAT["argento"][1], s=0)
            for x in (-13, -5, 3, 11):
                s.r(x - 1, -6, 4, 3, "ottone", b=1), s.r(x, -11, 2, 5, "bianco", b=1), s.r(x, -13, 2, 2, "acciaio", b=1)
        luccica(ic, 16, -7, 2)
    elif g == 2:
        with ic.cosa(1, 12, 0.98) as s:
            modela(s, "arancio", nuda=True, tela=False, ruote="rosso")
        cuscinetti(ic, ((-20, 9, 3), (-17, 12, 2.6), (-22, 5, 2.4), (-13, 13.6, 1.8)), "nuvola")
        scia(ic, ((-19, -4, 8), (-16, -8, 7), (-14, 0, 4)))
    else:
        with ic.cosa(ombra=False) as s:       # le fiamme dal pattino
            for x, y, w, h in ((-15, 13, 9, 13), (-9, 14, 7, 8)):
                fiamma(s, x, y, w, h)
        with ic.cosa(1, 1) as s:              # la sedia a dondolo, di tre quarti
            s.curva([(-15, 9), (-8, 13.4), (2, 14), (11, 11.4), (16, 7)], 2.6, "legno", t=1.6)
            s.l(-6, 1, -8, 12, 2, "legno", t=1.4), s.l(9, 1, 10, 11, 2, "legno", t=1.4)
            s.p([(-13.4, -17), (-7, -18), (-1, 0), (-7, 1)], "legno", b=1.4, t=2), s.p([(-11, -14), (-7.6, -14.6), (-3.4, -2), (-6.4, -1.4)], "rosso", b=2), s.p([(-13.6, -17), (-15, -19), (-7.4, -20.4), (-6.6, -18)], "legno", b=1.2, t=1.4)
            s.via([(-7, -7), (9, -7), (10, 0)], 2, "legno", t=1.6), s.r(-8, -1.4, 19, 3.4, "legno", b=1.2, t=2), s.piena([(-4, -1), (-3, -4), (9, -4), (10, -1)], "rosso", b=2)
        with ic.cosa(7, -6) as s:             # la lana e i ferri
            s.l(-6, -7, 4, 4, 1.4, "argento"), s.l(7, -8, -3, 4, 1.4, "argento"), s.e(0, 0, 5, mat="arancio", b=4), s.a(0, 0, 3, 190, 330, 1, MAT["arancio"][1], s=0), s.a(1, 1, 1.6, 10, 160, 1, MAT["arancio"][1], s=0), s.a(-1, 1, 3.4, 40, 120, 1, MAT["arancio"][6], s=0)


TRATTORINO = ["......k..", "sss...k..", ".kmmmmmn.", "kkkmmmmn.", "kykkmnnn.", "yyykkmkkk", "kykk..kyk", ".kk...kkk"]


def quattro(s, mat="verde", ventola=True):
    """Il quattro in linea a valvole laterali: la testata piatta, quattro candele, la ventola a destra. La base in y = 10, largo 32."""
    s.r(-14, 6, 26, 5, "ferro", b=1.6, t=0.6), s.r(-15, -4, 28, 11, mat, b=1.8), s.r(-16, -8, 30, 5, "ferro", b=1.4, t=1.4)
    for x in (-12, -5.4, 1.2, 7.8):
        s.r(x - 1.2, -11, 2.6, 3.4, "bianco", b=1), s.d(x - 0.4, -12.4, "ottone", 1, 1), s.e(x, 1.6, 2.2, mat=giu(mat, 1), s=0)
    s.via([(-12, -12.4), (9, -12.4)], 1, "rosso", s=0)
    if ventola:
        s.e(15, 0, 2.4, mat="argento", b=1), s.l(16.6, -8, 16.6, 8, 2, "acciaio", t=0.6)


def modela_banco(ic, g):
    """Il quattro con un cavallino in più, l'otto sopra il bidone con dentro il quattro, il fienile che si scoperchia, la piramide dei trattori."""
    if g == 0:
        with ic.cosa(-2, 4) as s:
            quattro(s, ventola=False)
        with ic.cosa(9, -5, 0.9) as s:        # quello in più, a dondolo
            s.a(0, -2, 11, 42, 138, 2, "legno", t=1.8), s.l(-4, 3, -5, 8, 1.8, "sabbia"), s.l(4, 3, 5, 8, 1.8, "sabbia")
            s.piena([(-6, 4), (-7, -1), (0, -2), (3, -6), (5, -11), (8, -10.4), (12, -6), (10.6, -4), (7.6, -5), (6.4, 3)], "sabbia", b=3), s.p([(4.4, -10), (5.4, -13), (7, -10)], "sabbia", b=1), s.via([(4, -10), (1.6, -5), (-0.4, -2)], 1.8, "rosso"), s.r(-3, -3, 5, 3, "rosso", b=1.2), s.curva([(-7, -1), (-10, 1), (-9, 5)], 1.8, "rosso"), s.d(7.4, -8.6, NERO)
        with ic.cosa(-10, -12) as s:
            s.r(-1.2, -4, 2.6, 8.4, "giallo", b=1), s.r(-4, -1.2, 8.4, 2.6, "giallo", b=1, s=0)
    elif g == 1:
        with ic.cosa(12.6, 1.4, 0.6, rot=-62) as s:      # il quattro, con la testa all'ingiù
            quattro(s, ventola=False)
        with ic.cosa(12.4, 11) as s:          # nel bidone
            s.p([(-7, -4), (7, -4), (6, 7), (-6, 7)], "acciaio", b=2), [s.l(x, -3, x * 0.8, 6, 1, MAT["acciaio"][1], s=0) for x in (-3, 0, 3)], s.r(-8, -5, 16, 2.2, "acciaio", b=1, t=1)
        with ic.cosa(-5, 0, 0.94) as s:
            v8(s, "rosso", "argento")
            for v in (-1, 1):
                for i in range(4):            # quattro e quattro
                    s.r(v * (6.4 + i * 3) - 0.8, -10.6 + i * 1.2 - 3, 2, 3, "giallo", b=1)
            s.r(-4, -12, 8, 7, "acciaio", b=1.4), s.r(-7, -16, 14, 4.4, "blu", b=1.4, rad=1, t=0.6)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 13, 48, 12, c(VERDE, 5), s=0), s.r(-24, 13, 48, 1, c(VERDE, 9), s=0)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # la luce esce da tutte le fessure
            for a in (200, 222, 318, 340, 250, 290):
                s.p([giro(0, 2, 6, a - 6), giro(0, 2, 26, a - 5), giro(0, 2, 26, a + 5), giro(0, 2, 6, a + 6)], c(PAGLIA, 11), s=0)
        with ic.cosa(1, 1, 0.84, rot=6) as s:
            fienile(s, False), s.r(-7, -1, 14, 15, c(PAGLIA, 14), s=1), s.p([(-7, -1), (-12, 1), (-12, 16), (-7, 14)], "mogano", b=1.2, t=1), s.p([(7, -1), (12, 1), (12, 16), (7, 14)], "mogano", b=1.2, t=1)
            for x in (-11, 9.6):
                s.metti(s.M_r(x, -12, 1.4, 11), c(PAGLIA, 14), s=0, su=True)
        with ic.cosa(1, 14, 0.4) as s:
            modela(s, "rosso", nuda=True, tela=False)
        for x, y, r_ in ((-14, -11, 30), (15, -10, -40), (8, -17, 70)):       # le assi che volano via
            with ic.cosa(x, y, rot=r_) as s:
                s.r(-4, -1.2, 8, 2.6, "rosso", b=1)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.a(0, 6, 17, 165 if v < 0 else -15, 195 if v < 0 else 15, 1.6, "giallo"), s.a(0, 6, 20, 168 if v < 0 else -12, 192 if v < 0 else 12, 1.6, "giallo")
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 40, c(MARE, 11), s=0), s.r(-24, 2, 48, 13, c(MARE, 12), s=0), s.r(-24, 14, 48, 12, c(PAGLIA, 7), s=0), s.r(-24, 14, 48, 1, c(PAGLIA, 10), s=0)
        tinte = ("rosso", "verde", "arancio", "blu", "granata")
        for r_, quanti in enumerate((4, 3, 2, 1)):
            for i in range(quanti):
                m = MAT[tinte[(i * 2 + r_) % 5]]
                with ic.cosa(ombra=False) as s:
                    s.mappa((i - quanti / 2) * 10 + 0.5, 7 - r_ * 8, TRATTORINO, {"k": MAT["gomma"][1], "y": c(PAGLIA, 12), "m": m[4], "n": m[2], "s": MAT["acciaio"][4]})


def modela_sterrato(ic):
    """La ruota a raggi affondata nella carreggiata, gli schizzi, e un paletto che non segna niente."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.piena([(-26, 26), (-24, 4), (-12, 1), (4, 4), (26, 0), (26, 26)], c(PAGLIA, 6), s=0)
    with ic.cosa(-1, -1) as s:
        s.e(0, 0, 14.6, mat="gomma", b=2.4, t=0.4), s.e(0, 0, 11, mat=MAT["mogano"][0], s=0), s.a(0, 0, 10.4, 0, 360, 1.6, "giallo")
        for i in range(8):
            s.l(*giro(0, 0, 2, i * 45 + 10), *giro(0, 0, 10, i * 45 + 10), 1.4, "giallo", s=0)
        s.e(0, 0, 3.4, mat="argento", b=2), s.e(0, 0, 1.4, mat="ferro", b=1)
        for i in range(14):
            x, y = giro(0, 0, 14, i * 360 / 14)
            s.d(x - 0.5, y - 0.5, MAT["gomma"][6])
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, 26), (-26, 10), (-15, 7), (-9, 10), (-3, 13), (6, 12), (11, 8), (18, 7), (26, 10), (26, 26)], "cuoio", b=3, t=-0.4)
        for x, y in ((-13, 12), (-6, 16), (3, 15), (10, 13), (-1, 18)):
            s.e(x, y, 1.6, 1.2, "sabbia", b=1)
    with ic.cosa(ombra=False) as s:           # gli schizzi
        for x, y, q in ((-15, 3, 1.8), (-18, -2, 1.6), (-19, 7, 2), (15, 3, 1.8), (18, -3, 1.6), (19, 6, 1.8), (-14, -7, 1.2)):
            s.e(x, y, q, mat="cuoio", b=1.2)


def modela_vento(ic):
    """Il sorriso sotto gli occhialoni: due moscerini sui denti, un terzo in arrivo."""
    with ic.cosa(-2, 0) as s:
        s.piena([(9, -10), (18, -13), (21, -10), (16, -6), (20, -3), (12, -3)], "rosso", b=2)     # la sciarpa
    with ic.cosa(-2, 0) as s:
        s.piena([(-11, -6), (-9, -14), (0, -18), (9, -14), (12, -6), (12, 6), (8, 5), (-9, 5), (-12, 4)], "cuoio", b=4), s.piena([(-9, -5), (9, -5), (10, 5), (7, 13), (0, 16.6), (-7, 13), (-10, 5)], "pelle", b=4, t=0.6)
        s.e(0, 2, 2.6, 2.2, "rosata", b=2, t=-0.6)
        s.piena([(-9, 4), (0, 5.4), (9, 4), (7.4, 12), (0, 15), (-7.4, 12)], NERO), s.p([(-7.6, 5), (0, 6), (7.6, 5), (6, 12), (0, 13.4), (-6, 12)], BIANCO, s=0), s.r(-7, 9, 14, 1, c(NEUTRO, 10), s=0)
        s.mappa(-3, 6, "w...w/ww.ww/.kkk./kkkkk/k.k.k", {"w": c(MARE, 7), "k": NERO})
        s.r(-13, -7, 26, 3, "nero", b=1, t=1)
        for v in (-1, 1):
            s.e(v * 5.2, -5.4, 5, 4.4, "ottone", b=1.4), s.e(v * 5.2, -5.4, 3.4, 2.8, "acqua", b=1.6, t=1.4), s.d(v * 5.2 - 2, -7, BIANCO, 2, 1)
    for x, y in ((15, 8), (18, 2)):
        with ic.cosa(x, y, ombra=False) as s:
            s.e(0, 0, 1.8, 1.4, "nero", b=1, t=2), s.e(-1, -2, 1.2, 1.6, "acqua", b=1, t=2), s.e(1.4, -2, 1.2, 1.6, "acqua", b=1, t=2)
    scia(ic, ((8, 12, 5), (14, 12, 3)))


def modela_restauro(ic):
    """Il faro fasciato di filo di ferro, il rotolo, le pinze che stringono il nodo."""
    with ic.cosa(-10, 11) as s:               # il rotolo
        for q in (6.6, 4.4):
            s.a(0, 0, q, 0, 360, 1.8, "rame")
    with ic.cosa(-2, -4) as s:                # il faro, di fronte
        s.l(0, 10, 0, 16, 3.4, "ferro", t=1), s.e(0, 0, 13, mat="argento", b=2), s.e(0, 0, 10.4, mat="carta", b=5, t=0.4)
        for q in ([(-1, -2), (3, -6), (3, -10)], [(-1, -2), (-6, -4), (-10, -3)], [(-1, -2), (-2, 4), (-6, 8)]):
            s.via(q, 1, c(ASFALTO, 4), s=0)
        s.curva([(-12, -5), (-2, 1), (12, 4)], 1.6, "rame", t=1), s.curva([(-12.6, 0), (-2, 4), (10, 9)], 1.6, "rame", t=0.6), s.curva([(-6, 12), (2, 2), (5, -12)], 1.6, "rame", t=1.4)
        s.via([(3, 2), (7, 0), (6, 4), (9, 3)], 1.6, "rame", t=1.4)
    with ic.cosa(12, 4, rot=-46) as s:        # le pinze
        for v in (-1, 1):
            s.curva([(v * 1, 0), (v * 4, 5), (v * 4.4, 11), (v * 3, 17)], 3.4, "rosso"), s.p([(v * 0.2, 1), (v * 3.4, -1), (v * 2.6, -8), (v * 0.6, -9)], "acciaio", b=1.4, t=1)
        s.e(0, 0, 2.8, mat="acciaio", b=1.6, t=1), s.d(-0.5, -0.5, NERO)


# ==================================================================================================== LINCOLN-ZEPHYR 1940

def zefiro(s, mat="argento"):
    """Il dio del vento come fregio di cofano: il profilo cromato verso destra, l'ala sulla tempia, i capelli all'indietro."""
    for q, w in (([(2, -13), (-6, -14), (-13, -11), (-19, -12)], 4), ([(0, -9), (-8, -9), (-14, -5), (-20, -6)], 4), ([(0, -4), (-7, -3), (-12, 1), (-17, 0)], 4), ([(0, 1), (-5, 3), (-9, 7), (-14, 6)], 3.6)):
        s.curva(q, w, mat, t=-0.6)
    s.piena([(0, -14), (6, -15), (10, -11), (10.4, -7), (12, -4), (13.6, -1), (11, 0), (11.6, 2.4), (10.4, 4), (11, 6), (9, 9), (4, 9), (3, 15), (-6, 15), (-5, 6), (-6, -4), (-4, -11)], mat, b=4, t=0.6)
    s.p([(4, -8), (5, -3), (2, 1), (-4, 3), (-9, 2.4), (-7.4, 0.4), (-13, -0.6), (-10.6, -3), (-17, -5), (-13.4, -7), (-19, -11), (-12, -12), (-3, -10.4)], "oro", b=3, t=0.2)
    for q in ([(2, -2), (-3, -0.6), (-8, 0)], [(2, -4), (-4, -3.4), (-11, -3.4)], [(2, -6), (-5, -7), (-14, -7.6)]):
        s.curva(q, 1, MAT["oro"][1], s=0)
    s.l(6.4, -5.4, 9.4, -5, 1.4, MAT[mat][0], s=0), s.via([(8, 5), (10.6, 4.4)], 1, MAT[mat][0], s=0), s.d(7, -3.6, NERO, 2, 1)


def banderuola_punti(s, col, q=16):
    """La rosa dei venti: quattro punte lunghe, quattro corte."""
    for i in range(4):
        a = 45 + i * 90
        for v in (-1, 1):
            s.p([(0, 0), giro(0, 0, q * 0.3, a + v * 45), giro(0, 0, q * 0.72, a)], "acciaio", b=0.8, t=1.4 * v)
    for i in range(4):
        a = i * 90
        for v in (-1, 1):
            s.p([(0, 0), giro(0, 0, q * 0.3, a + v * 45), giro(0, 0, q, a)], col, b=0.8, t=1.4 * v)


def zephyr_velocita(ic, g):
    """Il tramonto a ponente, la rosa dei venti con la punta di maestro accesa, il treno con lo stesso muso, il dio del vento cromato."""
    if g == 0:
        sole(ic, -10, 9, 8)
        with ic.cosa(ombra=False) as s:       # la manica a vento
            s.l(14, 12, 14, -13, 1.8, "argento"), s.p([(14, -13), (14, -7), (7, -7.4), (7, -11.6)], "rosso", b=1.4), s.p([(8.4, -12), (8.4, -7), (3.4, -7), (3.4, -11)], "bianco", b=1.4), s.p([(4, -11.4), (4, -7), (-1, -5.4), (-1, -8.4)], "rosso", b=1.4)
        terra(ic, 11)
        with ic.cosa(0, 15, 0.94) as s:
            zephyr(s)
        scia(ic, ((-18, -8, 6), (-14, -11, 7), (-17, -5, 5)))
    elif g == 1:
        with ic.cosa(0, 0) as s:
            s.e(0, 0, 17, mat="ottone", b=1.6), s.e(0, 0, 14.8, mat=c(MARE, 2), s=0), banderuola_punti(s, "sabbia", 14)
            for v in (-1, 1):                 # il maestro soffia da qui
                s.p([(0, 0), giro(0, 0, 5, 225 + v * 40), giro(0, 0, 19, 225)], "rosso", b=1, t=1.2 * v)
            s.e(0, 0, 2.4, mat="oro", b=1.6)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 12, 48, 14, c(TERRA, 3), s=0), s.r(-24, 11, 48, 1.4, c(NEUTRO, 10), s=0), [s.r(x, 13, 3, 2, c(TERRA, 6), s=0) for x in range(-22, 24, 6)]
        with ic.cosa(0, 2) as s:              # il treno: la stessa prua, tanta lamiera ondulata
            s.piena([(-26, -9), (2, -10), (8, -8), (15, -2), (18.6, 5), (17, 9), (-26, 9)], "argento", b=4, t=0.2)
            for y in (2, 4, 6):
                s.metti(s.M_r(-26, y, 36, 1), MAT["argento"][1], s=0, su=True)
            s.metti(s.M_r(-26, -1, 50, 1.6), "rosso", 1, s=0, su=True)
            for x in (-20, -14.4, -8.8, -3.2):
                s.r(x, -6.4, 4, 4, "vetro", b=1, rad=1)
            s.p([(3.4, -6.6), (7, -6.4), (11.4, -2.4), (4.4, -2.4)], "vetro", b=1), s.e(15, 2.6, 2.2, mat="giallo", b=1.6, t=1), s.p([(12, 5), (18.4, 5), (17.4, 9), (12, 9)], "acciaio", b=1)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(17, 3.4), (26, 0), (26, 9), (17, 6)], c(PAGLIA, 13), s=0)
        scia(ic, ((-16, -13, 12), (-4, -11, 8), (4, -14, 9)))
    else:
        for x, y in ((14, -12), (17, -4), (15, 9), (-16, 12), (-12, 14)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(1, 1) as s:
            zefiro(s)
        with ic.cosa(ombra=False) as s:       # e il soffio
            s.curva([(14, 4), (18, 2), (20, 4), (18, 6)], 1.4, "acqua", t=2), s.curva([(14, 7.4), (18, 8.6), (19, 11), (16.6, 11)], 1.4, "acqua", t=2)


def zephyr_stile(ic, g):
    """La clessidra che conta in piombo, il metro che ha perso la misura, la goccia sotto il pennino, il piedistallo che si è messo in cammino."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False) as s:
            s.e(-1, 11, 12, 5, c(TERRA, 6), s=0)
        with ic.cosa(-3, 0) as s:
            s.r(-10, -16, 20, 4, "mogano", b=1.4, t=1), s.r(-10, 12, 20, 4, "mogano", b=1.4, t=1), s.r(-9, -12, 2, 24, "mogano", b=1), s.r(7, -12, 2, 24, "mogano", b=1)
            s.piena([(-6, -12), (6, -12), (5.4, -5), (1, 0), (5.4, 5), (6, 12), (-6, 12), (-5.4, 5), (-1, 0), (-5.4, -5)], "vetro", b=2, t=1.4), s.p([(-5, -7), (5, -7), (0.6, 0), (-0.6, 0)], "acciaio", b=1.4, t=1.4), s.piena([(-5, 12), (-3.4, 8), (0, 6.4), (3.4, 8), (5, 12)], "acciaio", b=2, t=1.4), s.r(-0.5, 0, 1.2, 8, MAT["argento"][5], s=0)
        with ic.cosa(13, 9, rot=-14) as s:    # il pane di piombo
            s.p([(-6, 3), (-4, -3), (4, -3), (6, 3)], "acciaio", b=1.4, t=0.8), s.p([(-4, -3), (-2.6, -5), (5, -5), (4, -3)], "acciaio", b=1, t=2)
        with ic.cosa(13, -6, rot=20) as s:    # la spatola di legno
            s.r(-1.4, -2, 3, 10, "legno", b=1.2, t=1), s.p([(-3, -10), (3, -10), (3, -2), (-3, -2)], "sabbia", b=1.4)
    elif g == 1:
        with ic.cosa(0, 6) as s:              # allungata apposta
            s.V = s.V * 1.12
            zephyr(s, "viola")
        with ic.cosa(0, 12) as s:             # il metro sotto
            s.r(-20, -2, 40, 5, "giallo", b=1), [s.r(-18 + i * 3, -1.4, 1, 3 if i % 4 == 0 else 1.8, NERO, s=0) for i in range(13)]
        with ic.cosa(ombra=False) as s:
            freccia(s, [(-7, -13), (-11, -13), (-15, -13)], 2.4, "giallo", 4), freccia(s, [(7, -13), (11, -13), (15, -13)], 2.4, "giallo", 4), freccia(s, [(0, -17), (0, -15), (0, -13.4)], 2.4, "arancio", 3.6)
    elif g == 2:
        with ic.cosa(-5, -10, rot=-52) as s:  # il pennino
            s.p([(-4, -14), (4, -14), (4.6, -4), (0, 6), (-4.6, -4)], "oro", b=2), s.l(0, -5, 0, 5, 1, NERO, s=0), s.e(0, -5.4, 1.2, mat=NERO, s=0), s.r(-4.6, -19, 9.2, 6, "nero", b=2, t=1.4)
        with ic.cosa(3, 6) as s:              # la goccia, che è già un'automobile
            s.piena([(-19, 2), (-12, -3), (-4, -7), (4, -8.4), (11, -5.4), (14.6, 0), (13, 5), (6, 7), (-6, 6)], "blu", b=5, t=0.4), finestre(s, [(-3, -2), (-1, -4.4), (3, -5), (3, -2)], [(4.4, -2), (4.4, -5), (7.4, -4), (9, -2)])
            s.d(-10, -1, MAT["blu"][6], 4, 1), s.d(12, 0, CREMA, 2, 2), s.e(7, 6, 2.8, mat="gomma", b=1), s.e(7, 6, 1.2, mat="argento", b=1), s.e(-6, 5.4, 2.8, mat="gomma", b=1), s.e(-6, 5.4, 1.2, mat="argento", b=1)
        with ic.cosa(ombra=False) as s:
            for x, y, q in ((-15, 13, 1.8), (-10, 15, 1.2), (16, 13, 1.6)):
                s.e(x, y, q, mat="blu", b=1)
    else:
        suolo(ic, 13, c(VERDE, 6), c(VERDE, 10))
        for v, gx in ((-1, 0), (1, 1)):       # due gambe di marmo, una più avanti
            with ic.cosa(v * 5, 9, rot=v * -16) as s:
                s.piena([(-3, -5), (3, -5), (2.4, 0), (2, 5), (-2, 5), (-2.6, 0)], "bianco", b=2, t=-0.2), s.piena([(-2.4, 4), (2, 4), (6, 6), (6, 8), (-2.4, 8)], "bianco", b=1.4, t=0.4)
        with ic.cosa(0, 2) as s:              # il piedistallo
            s.r(-13, -1, 26, 6, "bianco", b=1.4), s.r(-16, -3, 32, 3, "bianco", b=1.2, t=0.8), s.r(-5, 1, 10, 2.4, "oro", b=1)
        with ic.cosa(0, -1, 0.74) as s:
            zephyr(s, "oro")
        luccica(ic, 12, -13, 1), luccica(ic, -13, -10, 1)


def zephyr_dodici(ic):
    """Il V12 dall'alto: due file di sei candele, tenute per mano dai cavi come a scuola."""
    with ic.cosa(0, 0) as s:
        s.r(-5, -17, 10, 34, "ferro", b=2, t=0.6)
        for v in (-1, 1):
            s.r(v * 8.6 - 4.6, -16, 9.2, 32, "salvia", b=2, rad=1)
            for i in range(6):
                y = -13 + i * 5.2
                s.e(v * 8.6, y, 2.2, mat="bianco", b=1.4, t=0.8), s.d(v * 8.6 - 0.5, y - 0.5, "ottone", 1, 1)
            for i in range(5):
                s.d(v * 12.4 - 0.5, -10.6 + i * 5.2, MAT["salvia"][1], 1, 1)
        for i in range(6):                    # i cavi, a due a due
            y = -13 + i * 5.2
            s.curva([(-7.4, y), (0, y + 2), (7.4, y)], 1.2, "rosso" if i % 2 == 0 else "giallo")
    with ic.cosa(0, 0) as s:
        s.r(-3.6, -4, 7.2, 8, "argento", b=1.6, rad=1.4), s.e(0, 0, 2.2, mat=NERO, s=0)
    with ic.cosa(0, 17.4) as s:
        s.e(0, 0, 4.4, 2.8, "argento", b=1.4)


def zephyr_costa(ic):
    """L'orologio del locale: dalle nove alle due è notte, il resto non conta."""
    with ic.cosa(0, 0) as s:
        s.e(0, 0, 17.4, mat="oro", b=2), s.e(0, 0, 14.6, mat="carta", b=1, t=0.4)
        s.metti(s.M_a(0, 0, 7.3, 180, 330, 14.6), c(CIELO, 2), s=0), s.metti(s.M_a(0, 0, 12, 180, 330, 4), c(CIELO, 1), s=0)
        for i in range(12):
            x, y = giro(0, 0, 12.6, i * 30)
            if i not in (6, 11):
                s.d(x - 0.5, y - 0.5, AMBRA if 6 < i < 11 else c(ASFALTO, 5), 1 + (i % 3 == 0), 1 + (i % 3 == 0))
        s.t(-10.6, 0.4, "9", CREMA), s.t(10, -5, "2", CREMA)
        for x, y in ((-6, -8), (2, -11), (-1, -6), (6, -8)):
            s.d(x, y, BIANCO)
        s.metti(s.M_e(-5, -4.6, 2.6) & ~s.M_e(-3.6, -5.2, 2.2), "giallo", 1, s=0, t=1)
        for x, y, w in ((-4, 6, 1), (0, 6, 1), (4, 6, 1)):      # i tasti, a riposo
            s.r(x - 2, 4, 4, 7, "bianco", b=1)
        s.r(-2.6, 4, 1.6, 4, NERO, s=0), s.r(1.4, 4, 1.6, 4, NERO, s=0)
        s.l(0, 0, *giro(0, 0, 8, 180), 2.2, "rosso"), s.l(0, 0, *giro(0, 0, 9.4, 330), 2.2, "rosso"), s.e(0, 0, 2, mat="oro", b=1.4)


def muso_zephyr(s, mat="acqua"):
    """La Zephyr di fronte: la prua che divide due calandre basse, i fari nei parafanghi. Base in y = 0, larga 36."""
    for v in (-1, 1):
        s.r(v * 13 - 2.6, -4, 5.4, 5, "gomma", b=1.4)
    s.piena([(-10, -14), (-8, -20), (0, -22), (8, -20), (10, -14)], mat, b=2.4), s.p([(-7.4, -14.6), (-6, -19), (-0.8, -19.8), (-0.8, -14.6)], "vetro", b=1), s.p([(7.4, -14.6), (6, -19), (0.8, -19.8), (0.8, -14.6)], "vetro", b=1)
    for v in (-1, 1):
        s.piena([(v * 5, -2), (v * 6, -10), (v * 11, -13.4), (v * 16.4, -11), (v * 18, -5), (v * 17, -2)], mat, b=3, t=0.4 if v < 0 else -0.4)
    s.piena([(-9, -3), (-9, -10), (-5, -15.4), (0, -17), (5, -15.4), (9, -10), (9, -3), (0, -1)], mat, b=4, t=0.4), s.l(0, -16, 0, -9, 1, "argento", s=0, t=1)
    for v in (-1, 1):
        s.p([(v * 1, -8.6), (v * 7.6, -7), (v * 7, -2.4), (v * 1, -1.6)], "argento", b=1), [s.l(v * x, -8 + x * 0.2, v * x, -2.4, 1, NERO, s=0) for x in (2.6, 4.6, 6.4)]
        s.e(v * 13, -8, 2.8, mat="argento", b=1), s.e(v * 13, -8, 1.8, mat="carta", b=1, t=1, s=0)
    s.r(-18, -2.4, 36, 2.4, "argento", b=1.2)


def zephyr_affare(ic):
    """La linea in vetrina, il lucchetto sul cofano, la pozza d'olio che parla da sola."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 10, 48, 20, c(TERRA, 5), s=0), s.r(-24, 10, 48, 1, c(TERRA, 8), s=0)
    with ic.cosa(0, 13.6) as s:
        s.piena([(-14, 0), (-8, -2.4), (6, -2), (14, 0), (9, 3.4), (-6, 3)], "nero", b=2, t=0.6), s.d(-6, -0.6, c(CIELO, 8), 4, 1), s.d(2, 1, c(MARE, 10), 4, 1)
    with ic.cosa(0, 9.6, 0.96) as s:
        muso_zephyr(s)
    with ic.cosa(0, -3) as s:                 # il cofano resta chiuso
        s.curva([(-13, -4), (-7, 0), (0, 1)], 1.8, "ottone", t=0.6), s.curva([(13, -4), (7, 0), (0, 1)], 1.8, "ottone", t=0.6), s.a(0, 0, 3, 180, 360, 1.8, "argento"), s.r(-4.4, 0, 8.8, 7, "oro", b=1.6), s.e(0, 2.8, 1.2, mat=NERO, s=0), s.r(-0.5, 3, 1.2, 2.4, NERO, s=0)


# ==================================================================================================== VOLKSWAGEN TIPO 2 DEL 1963

def muso_bus(s, mat="rosso", alto="bianco"):
    """Il Tipo 2 di fronte: il parabrezza in due pezzi, la grande V bianca, i fari tondi. Base in y = 0, largo 26, alto 27."""
    for v in (-1, 1):
        s.r(v * 9 - 2.6, -4, 5.2, 4.6, "gomma", b=1.2)
    s.piena([(-12, -14), (-11.4, -22), (-7.6, -26), (7.6, -26), (11.4, -22), (12, -14), (12.6, -6), (11.4, -2.4), (-11.4, -2.4), (-12.6, -6)], mat, b=3)
    s.metti(s.M_p(morbida([(-12, -14), (-11.4, -22), (-7.6, -26), (7.6, -26), (11.4, -22), (12, -14)], True)) & (s.V < -13), alto, 2, s=0, t=0.4), s.metti(s.M_p([(-12.4, -14), (12.4, -14), (7, -11.6), (3, -7.4), (0, -3.6), (-3, -7.4), (-7, -11.6)]), alto, 2, s=1, t=0.4)
    for v in (-1, 1):
        s.p([(v * 1, -14.6), (v * 1, -20.4), (v * 9.4, -20), (v * 10, -14.6)], "vetro", b=1, t=0.4), s.l(v * 5 - 2, -16, v * 5 + 1, -19, 1, BIANCO, s=0)
        s.e(v * 8.4, -8, 2.6, mat="argento", b=1), s.e(v * 8.4, -8, 1.6, mat="carta", b=1, s=0, t=1)
    s.e(0, -9.6, 2.6, mat="argento", b=1.4), s.r(-13.4, -4, 26.8, 2.4, "bianco", b=1.2, t=0.6)


def bus_strada(ic, g):
    """La riva con il gabbiano, la polvere fra i cactus, il palco oltre le mani alzate, l'orlo della strada con sotto le stelle."""
    if g == 0:
        spiaggia(ic, 2)
        with ic.cosa(ombra=False) as s:
            palma(s, -15, 6, 18, 3)
        with ic.cosa(2, 14.4, 0.86) as s:
            tavola(s, -14, -27, 10, -27, 4, "giallo"), bus(s, "turchese")
        with ic.cosa(13, -13, 0.7) as s:      # il gabbiano fa strada
            s.via([(-7, -2), (-3, -4), (0, 0), (3, -4), (7, -2)], 2, "bianco", t=1)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 32, c(PAGLIA, 13), s=0), s.r(-24, -10, 48, 20, c(TERRA, 14), s=0), s.e(11, -9, 5, mat=c(NEUTRO, 15), s=0), s.p([(-24, 6), (-24, -7), (-13, -7), (-11, 0), (-6, 0), (-5, 6)], c(TERRA, 9), s=0), s.p([(8, 6), (10, -1), (18, -1), (20, 6)], c(TERRA, 9), s=0), s.r(-24, 5, 48, 20, c(PAGLIA, 9), s=0)
        with ic.cosa(ombra=False) as s:
            cactus(s, -14, 13, 19)
        with ic.cosa(3, 14, 0.94) as s:
            muso_bus(s, "arancio")
        cuscinetti(ic, ((-10, 14, 2.6), (-14, 15, 2.4), (16, 13, 3), (19, 10, 2.4), (13, 15, 2)), "sabbia", 2)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # i fasci del palco
            for a, m in ((250, c(CIELO, 6)), (290, c(CIELO, 6)), (232, c(MARE, 6)), (308, c(MARE, 6))):
                s.p([(0, 4), giro(0, 4, 34, a - 6), giro(0, 4, 34, a + 6)], m, s=0)
        with ic.cosa(0, -1) as s:             # il palco: il traliccio, le casse, la stella
            s.r(-15, -12, 30, 3, "argento", b=1), s.r(-15, -12, 2.6, 20, "argento", b=1), s.r(12.4, -12, 2.6, 20, "argento", b=1), s.r(-12, 5, 24, 4, "legno", b=1, t=1.6)
            for x, m in ((-10, "rosso"), (-3.4, "giallo"), (3.4, "turchese"), (10, "rosa")):
                s.e(x, -8, 1.8, mat=m, b=1, t=1)
            for v in (-1, 1):
                s.r(v * 8.4 - 3, -4, 6, 9, "nero", b=1, t=1.4), s.e(v * 8.4, -1.6, 1.4, mat="acciaio", b=1), s.e(v * 8.4, 2, 2, mat="acciaio", b=1)
            s.e(0, -4, 1.8, mat="pelle", b=1), s.r(-1.6, -2, 3.4, 5, "rosso", b=1), s.l(-1, 3, -1.6, 6, 1.4, "jeans"), s.l(1, 3, 1.6, 6, 1.4, "jeans"), s.l(-4, 1, 4, -2, 1.6, "arancio", t=1)
        for x, h, m in ((-17, 7, "pelle"), (-11, 10, "pelle2"), (-5, 7, "pelle"), (2, 10, "pelle"), (8, 7, "pelle2"), (14, 10, "pelle")):
            with ic.cosa(x, 17) as s:         # il pubblico
                s.l(-2, 0, -3, -h, 2, m), s.l(2.4, 0, 3, -h + 2, 2, m), s.e(0, -2, 3, mat="mogano" if h > 8 else "nero", b=2, t=1)
    else:
        for x, y in ((-15, -12), (-6, -14), (6, -13), (16, -8), (17, 4), (13, 12), (-13, -3), (9, -3), (19, -13), (16, 15)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(13, -11) as s:           # un pianeta con l'anello
            s.e(0, 0, 4.4, mat="arancio", b=4), s.l(-7.4, 2.6, 7.4, -2.6, 1.4, "sabbia", t=1)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:       # la terra finisce lì
            s.piena([(-26, 7), (6, 7), (9, 9), (7, 13), (2, 14), (1, 19), (-6, 21), (-26, 26)], "cuoio", b=3), s.p([(-26, 5), (5, 5), (9, 8), (6, 10), (-26, 10)], "grigio", b=1, t=-2.4), s.r(-20, 7, 5, 1, AMBRA, s=0), s.r(-11, 7, 5, 1, AMBRA, s=0), s.r(-2, 7, 5, 1, AMBRA, s=0)
        with ic.cosa(-7, 7, 0.72) as s:
            bus(s, "rosso")
        with ic.cosa(ombra=False) as s:       # i sassi che cadono
            for x, y, q in ((12, 11, 1.6), (9, 15, 1.4), (14, 17, 1.2)):
                s.e(x, y, q, mat="cuoio", b=1)


def gente(s, x, y, maglia, capelli, su=False, valigia_=None):
    """Una persona a piedi, alta 14: i piedi in y."""
    s.l(x - 1.2, y - 5, x - 1.2, y - 0.6, 1.8, "jeans", t=0.6), s.l(x + 1.2, y - 5, x + 1.2, y - 0.6, 1.8, "jeans", t=0.6), s.r(x - 2.4, y - 10, 5, 5.4, maglia, b=1.4), s.e(x, y - 12, 2.2, mat="pelle", b=1.6), s.metti(s.M_e(x, y - 12.6, 2.4) & (s.V < y - 12.4), capelli, 1, s=0)
    if su:
        s.l(x + 2.4, y - 9, x + 5, y - 13, 1.6, "pelle")
    if valigia_:
        s.r(x - 6.4, y - 5, 4.6, 4.4, valigia_, b=1)


def bus_quarto(ic, g):
    """La vela sul tetto, i passeggeri rimasti sul ciglio, la chitarra con il paracadute, le eliche a margherita."""
    if g == 0:
        with ic.cosa(1, 3) as s:              # la vela, gonfia
            s.l(-3, -6, -3, -23, 1.8, "legno", t=1.6), s.piena([(-2, -22), (6, -20), (12, -14), (13, -8), (5, -8.4), (-2, -8)], "bianco", b=3, t=0.4), s.metti(s.M_r(-2, -16, 18, 3), "rosso", 1.4, s=0, su=True), s.p([(-3, -23), (-9, -21), (-3, -19)], "giallo", b=1)
        with ic.cosa(0, 15, 0.86) as s:
            bus(s, "blu")
        scia(ic, ((-19, -9, 9), (-17, -4, 6), (-19, -13, 7)))
    elif g == 1:
        terra(ic, 11)
        with ic.cosa(10, -3, 0.46) as s:       # laggiù
            bus(s, "rosso")
        cuscinetti(ic, ((-1, -4, 2), (-4, -5, 2.4), (-8, -4, 1.6)), "nuvola", 2)
        with ic.cosa(ombra=True) as s:
            gente(s, -13, 14, "giallo", "mogano", valigia_="cuoio"), gente(s, -4, 15, "turchese", "nero", True), gente(s, 6, 14.4, "rosa", "arancio", True), gente(s, 14.6, 15.4, "bianco", "mogano", valigia_="rosso")
    elif g == 2:
        with ic.cosa(0, -6) as s:             # il paracadute
            for x in (-12, -4, 4, 12):
                s.l(x, -3, 0, 8, 1, "bianco")
            s.metti(s.M_e(0, -3, 16, 11) & (s.V < -2.4), "rosso", 6)
            for v in (-1, 1):
                s.metti(s.M_e(0, -3, 16, 11) & (s.V < -2.4) & (s.U * v > 3) & (s.U * v < 8.4), "bianco", 3, s=0, t=0.2)
        with ic.cosa(1, 7, 0.62, rot=24) as s:
            chitarra(s, "arancio")
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-16, 12, 2.6), (-12, 13, 3), (-8, 14, 2)], "bianco", b=2), s.nuvola([(12, 9, 2.4), (16, 8, 2.8)], "bianco", b=2)
    else:
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-16, 14, 3), (-10, 15, 3.4), (-4, 15.4, 2.6)], "bianco", b=2.4), s.nuvola([(9, 15, 2.6), (14, 14, 3.2), (18, 15, 2)], "bianco", b=2.4)
        with ic.cosa(-1, 9, 0.8, rot=-9) as s:
            bus(s, "rosa")
        with ic.cosa(-3, 4, rot=-9) as s:     # l'ala, e l'elica a petali
            s.piena([(4, 0), (3, -6), (-3, -11), (-9, -18), (-10, -14), (-14, -14), (-13, -10), (-16, -8), (-12, -5), (-13, -2), (-6, 1)], "bianco", b=3, t=0.6)
            for q in ([(1, -3), (-5, -8), (-9, -13)], [(0, -1.6), (-6, -5), (-12, -8.6)], [(-1, 0), (-6, -1.6), (-11, -3)]):
                s.curva(q, 1, MAT["bianco"][1], s=0)
        with ic.cosa(16, -1) as s:
            margherita(s, 0, 0, 7.4)
        for x, y, m in ((-20, 4, "arancio"), (10, -15, "rosso"), (-18, 9, "turchese")):
            with ic.cosa(x, y) as s:
                s.p(stellato(x * 0, 0, 2.8, 2, 7), m, b=1, t=0.4), s.d(-0.5, -0.5, CREMA)


def autino(s, x, y, mat):
    """Un'auto piccola di profilo, lunga 10, il muso a destra."""
    s.p([(x - 3, y - 3), (x - 1.6, y - 5.4), (x + 1.4, y - 5.4), (x + 3, y - 3)], "vetro", b=1), s.r(x - 5, y - 3.4, 10, 2.8, mat, b=1), s.d(x - 3.6, y - 1, NERO, 2, 2), s.d(x + 2, y - 1, NERO, 2, 2), s.d(x + 4, y - 3, CREMA, 1, 1)


def bus_passo(ic):
    """I tornanti, il furgone in testa, e tutti gli altri dietro."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, 26), (-20, 6), (-10, -4), (0, -14), (6, -17), (14, -8), (24, 2), (26, 26)], "bosco", b=5, t=0.4), s.p([(1, -13.4), (6, -17), (10.4, -12), (6, -10)], "bianco", b=1.4)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.curva([(-24, 16), (0, 17), (15, 12), (10, 6), (-6, 6), (-12, 1), (-4, -3), (10, -2)], 7, c(ASFALTO, 12), s=0), s.curva([(-24, 16), (0, 17), (15, 12), (10, 6), (-6, 6), (-12, 1), (-4, -3), (10, -2)], 5.4, c(ASFALTO, 7), s=0)
    with ic.cosa(ombra=False) as s:
        autino(s, -13, 17.6, "giallo"), autino(s, -1, 18.4, "turchese"), autino(s, 11, 15.4, "rosa")
    with ic.cosa(ombra=False, flip=True) as s:
        autino(s, -7, 8.4, "arancio"), autino(s, 5, 8.6, "bianco")
    with ic.cosa(3, -1, 0.56) as s:
        bus(s, "rosso")
    with ic.cosa(ombra=False) as s:
        for x, y in ((-17, 9), (-14, 8), (17, 5)):
            s.l(x, y, x + (1.4 if x > 0 else -1.4), y - 3, 1.4, "giallo")


def bus_fiori(ic):
    """La mano di fondo rosa, e sopra un'altra mano, quella di Marigold."""
    with ic.cosa(-1, 1) as s:                 # la lamiera
        s.r(-16, -14, 32, 28, "rosa", b=1.6, t=0.4, rad=2), s.p([(-16, 14), (-16, 4), (-9, 7), (-2, 3), (5, 8), (16, 5), (16, 14)], "turchese", b=1.4, t=0.2)
    with ic.cosa(-4, 0, rot=-10) as s:        # l'impronta, con i polpastrelli in fiore
        s.piena([(-5, 0), (5, 0), (5.6, 5), (3, 9), (-3, 9), (-5.6, 5)], "giallo", b=2, t=0.4)
        for x0, y0, x1, y1 in ((-4, 1, -6, -7), (-1.4, 0, -2, -10), (1.6, 0, 2.4, -9.6), (4, 1, 6.6, -6), (4.6, 5, 10, 1)):
            s.l(x0, y0, x1, y1, 2.8, "giallo", t=0.4)
        calendula(s, 0, 4.4, 3.4)
    for x, y, m in ((-13, -9, "arancio"), (9, -8, "bianco"), (-14, 9, "bianco"), (3, 12, "rosso")):
        with ic.cosa(x, y) as s:
            s.p(stellato(0, 0, 4, 2.8, 7), m, b=1.2, t=0.4), s.e(0, 0, 1.4, mat="giallo", b=1)
    with ic.cosa(11, 7, rot=24) as s:         # il pennello
        s.r(-1.6, 0, 3.4, 13, "legno", b=1.4, t=1.6), s.r(-3.6, -3, 7.2, 4, "argento", b=1.2), s.p([(-3.6, -3), (3.6, -3), (4, -8), (1, -10), (-3.4, -9)], "giallo", b=1.4)


def bus_cento(ic):
    """La pagnotta con le ruote, i tagli sul dorso, e il vento che le batte in faccia."""
    with ic.cosa(-3, 1) as s:
        s.piena([(-16, 8), (-17, -2), (-14, -9), (-6, -12), (6, -12), (14, -9), (17, -2), (16, 8), (0, 9)], "arancio", b=6, t=-0.4)
        for x in (-10, -3.4, 3.2, 9.8):
            s.p([(x - 1, -11), (x + 2.6, -12), (x + 1, -5), (x - 2, -5)], "sabbia", b=1.6, t=0.4)
        for x in (-13, -7, -1, 5):
            s.r(x, -3, 4.4, 4, "vetro", b=1, rad=0.8, t=-0.6)
        s.p([(11, -3), (14.4, -3), (16, 1), (11, 1)], "vetro", b=1, t=-0.6), s.e(15.4, 4.4, 1.8, mat="argento", b=1), s.d(15.4, 3.6, CREMA, 1, 2), s.r(-17, 6.6, 34, 2, "bianco", b=1)
        gomma(s, -9, 9, 4), gomma(s, 9, 9, 4)
    with ic.cosa(ombra=False) as s:           # il vento: arriva, sbatte, gira
        for q in ([(22, -6), (18, -6), (16, -9), (18, -12), (20, -10)], [(22, 0), (18, 0)], [(22, 5), (19, 5)]):
            s.curva(q, 1.6, "acqua", t=2)
    with ic.cosa(ombra=False) as s:
        for x, y in ((-20, 3), (-21, -2), (-19, 8), (-22, 6)):         # le briciole
            s.e(x, y, 1.3, mat="sabbia", b=1)


# ==================================================================================================== STUDEBAKER AVANTI 1963

def muso_avanti(s, mat="turchese"):
    """La Avanti di fronte: due fari tondi nei loro riquadri e, in mezzo, niente. Base in y = 0, larga 38."""
    for v in (-1, 1):
        s.r(v * 14 - 2.6, -4, 5.4, 5, "gomma", b=1.4)
    s.piena([(-12, -13), (-9, -20), (0, -21), (9, -20), (12, -13)], mat, b=2.4), s.p([(-10, -13.4), (-7.6, -18.6), (7.6, -18.6), (10, -13.4)], "vetro", b=1), s.l(-5, -15, -2, -18, 1, BIANCO, s=0)
    s.piena([(-18.4, -3), (-19, -9), (-16, -13.4), (-8, -14), (8, -14), (16, -13.4), (19, -9), (18.4, -3), (0, -2)], mat, b=4, t=0.4), s.piena([(-6, -13.6), (-3, -14.4), (-1, -7), (-5, -6.4)], mat, b=1.4, t=1.2, s=0)      # la gobba fuori centro
    for v in (-1, 1):
        s.r(v * 13.4 - 4, -11.4, 8, 6.6, "argento", b=1, rad=1.4), s.e(v * 13.4, -8.2, 2.8, mat="carta", b=2, t=0.8), s.d(v * 13.4 - 1.5, -9.6, BIANCO, 2, 1)
    s.r(-19, -3.8, 38, 2, "argento", b=1.2), s.r(-7, -2.4, 14, 1.6, NERO, s=0)


GRATTACIELI = ((-19, 9, 6), (-13, 15, 5), (-8, 11, 6), (-2, 18, 6), (4, 12, 5), (9, 16, 5), (14, 10, 6))


def avanti_velocita(ic, g):
    """La vetrina sfondata, la città nello specchietto, l'oro in mezzo al grigio, la saliera che ha fatto il lago."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 11, 48, 14, c(ASFALTO, 5), s=0), s.r(-24, 11, 48, 1, c(ASFALTO, 9), s=0)
        with ic.cosa(-4, -2) as s:            # la vetrina
            s.r(-15, -13, 26, 27, "ottone", b=1.2), s.r(-13, -11, 22, 23, "acqua", b=1, t=0.6), s.p(stellato(3, 3, 12, 6.4, 9, 10), NERO, s=0), [s.l(*giro(3, 3, 8, a), *giro(3, 3, 14, a), 1, BIANCO, s=0) for a in (200, 235, 262)]
        with ic.cosa(1, 14.6, 0.94) as s:
            avanti(s)
        for x, y, r_ in ((14, -6, 20), (18, -1, 70), (11, -12, -30), (19, -9, 110)):
            with ic.cosa(x, y, rot=r_) as s:
                s.p([(-2.4, 2), (0, -3.4), (2.4, 1.4)], "acqua", b=1, t=2)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # davanti, la strada vuota
            s.r(-24, 4, 48, 20, c(VERDE, 4), s=0), s.r(-24, 4, 48, 1, c(CIELO, 6), s=0), s.p([(-1, 4), (1, 4), (13, 24), (-13, 24)], c(ASFALTO, 5), s=0), [s.r(-0.5, y, 1.4, 2 + i, AMBRA, s=0) for i, y in enumerate((6, 10, 15))]
        with ic.cosa(0, -5) as s:             # dietro, nello specchietto
            s.r(-1.6, -12, 3.2, 6, "argento", b=1), s.r(-19, -8, 38, 18, "argento", b=2, rad=4)
            m = s.M_r(-16.6, -5.6, 33.2, 13.2, 2.4)
            s.metti(m, c(CIELO, 8), s=0), s.metti(m & (s.V > 0), c(CIELO, 11), s=0)
            s.metti(s.M_e(9, -1, 2.6) & m, c(PAGLIA, 14), s=0)
            for i, (x, h, w) in enumerate(GRATTACIELI):
                s.metti(s.M_r(x * 0.86, 8 - h * 0.62, w * 0.86, h) & m, c(CIELO, 1), s=0)
                for j in range(int(h * 0.62 // 3)):
                    s.d(x * 0.86 + 1 + (i + j) % 2 * 2, 9.4 - h * 0.62 + j * 3, AMBRA)
            s.l(-13, 3, -8, -4, 1, BIANCO, s=0)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 48, c(ASFALTO, 5), s=0)
            for y in (-9, -1, 7, 15):
                s.r(-24, y, 48, 1, c(ASFALTO, 7), s=0)
        for j in range(4):                    # tutte uguali, e una no
            for i in range(3):
                with ic.cosa(-13 + i * 13, -9.6 + j * 8) as s:
                    autino(s, 0, 0, "acciaio")
        ic.alone(0, 0, 13, 2)
        with ic.cosa(0, 7.6, 0.7) as s:
            avanti(s, "oro")
        luccica(ic, 6, -6, 1)
    else:
        with ic.cosa(-10, -4, rot=128) as s:  # la saliera
            s.p([(-5, -3), (5, -3), (7, 12), (-7, 12)], "vetro", b=2, t=1.6), s.p([(-5.6, 3), (5.6, 3), (6.6, 11), (-6.6, 11)], "bianco", b=1.4, t=1, s=0), s.piena([(-5.6, -3), (-5, -8), (0, -10), (5, -8), (5.6, -3)], "argento", b=2.4), [s.d(x - 0.5, y, NERO) for x, y in ((-2, -8), (2, -8), (0, -6.4))]
        with ic.cosa(ombra=False, filo=False) as s:
            for x, y in ((-2, 2), (0, 3), (-3, 4), (-1, 5), (-4, 6), (1, 5), (-2, 7), (-5, 9), (-3, 10), (0, 8), (-6, 11), (1, 1)):
                s.d(x, y, BIANCO)
        with ic.cosa(ombra=False) as s:
            s.piena([(-15, 18), (-8, 13), (-1, 11), (6, 13), (12, 18)], "bianco", b=3, t=0.6)
        with ic.cosa(10, 14.6, 0.56) as s:
            avanti(s, "rosso")
        scia(ic, ((-10, 5, 5), (6, -4, 8), (10, -8, 8)))


def compressore_(s, mat="argento"):
    """Il compressore a chiocciola di Claudette: la voluta, la bocca a destra in alto."""
    s.p([(0, -13), (17, -13), (17, -5), (4, -4)], mat, b=2), s.r(15, -14, 3.4, 10, mat, b=1, t=1), s.e(0, 0, 13, mat=mat, b=5), s.a(0, 0, 9, 60, 330, 1, MAT[mat][1], s=0), s.e(0, 0, 6, mat="ferro", b=1.4), s.e(0, 0, 4.4, mat=NERO, s=0)


def avanti_quarto(ic, g):
    """La cinghia dei pantaloni attorno al compressore, il serpente arrotolato, il bollitore, il lupo sulla roccia."""
    if g == 0:
        with ic.cosa(0, 0) as s:
            compressore_(s)
        with ic.cosa(-1, 3, rot=-6) as s:     # una cinghia vera, tirata all'ultimo buco
            s.p([(-17, -3.4), (17, -3.4), (17, 3.4), (-17, 3.4)], "cuoio", b=1.6, t=0.6), [s.d(x, -1, NERO, 2, 2) for x in (-14, -10, 7, 11)], s.l(-16, -2.4, 16, -2.4, 1, MAT["cuoio"][5], s=0)
            s.r(-6, -5.4, 11, 11, "oro", b=1.6, rad=1), s.r(-3.4, -3, 6, 6, MAT["cuoio"][2], s=0), s.r(-1, -0.8, 7, 1.8, "oro", b=1)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.l(v * 17, -8, v * 20, -11, 1.6, "giallo"), s.l(v * 18, 12, v * 21, 14, 1.6, "giallo")
    elif g == 1:
        with ic.cosa(-1, 2) as s:             # le spire come una chiocciola
            s.curva([(-2, 0), (2, -2), (4, 2), (0, 6), (-6, 5), (-9, -1), (-6, -8), (2, -10), (9, -6), (11, 2), (8, 9), (0, 12), (-10, 11), (-17, 13)], 5, "verde", t=0.4)
            for x, y in ((-9, -1), (-6, -8), (2, -10), (9, -6), (11, 2), (8, 9), (0, 12), (-9, 11.4), (0, 6)):
                s.e(x, y, 1.2, mat="giallo", b=1, s=0)
        with ic.cosa(7, -9, rot=-12) as s:    # la testa
            s.l(8, 1, 13, 2, 1.2, ROSSO), s.l(13, 2, 16, 0, 1, ROSSO), s.l(13, 2, 15.6, 4.4, 1, ROSSO)
            s.piena([(-5, -3), (2, -5), (8, -2), (9, 1), (6, 4), (-2, 4), (-6, 2)], "verde", b=3, t=0.8), s.e(3.4, -1.4, 1.8, mat="giallo", b=1, t=1), s.d(3.4, -2.4, NERO, 1, 2)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # la fiamma del fornello
            for x in (-10, -5, 0, 5):
                fiamma(s, x, 17, 5, 6)
        with ic.cosa(-3, 2) as s:             # il bollitore smaltato
            s.a(0, -6, 9, 190, 350, 2.4, "nero", t=1.4), s.p([(8, 3), (14, -6), (17, -6), (16, -3), (11, 8)], "arancio", b=2, t=-0.4), s.r(13.4, -9, 4.4, 3.4, "argento", b=1.2)
            s.piena([(-12, 9), (-12, 1), (-7, -6), (0, -8), (7, -6), (12, 1), (12, 9), (0, 10.4)], "arancio", b=5), s.e(0, -7.6, 5, 1.6, "arancio", b=1, t=1), s.e(0, -10, 1.8, mat="nero", b=1.4, t=1.6), s.r(-12, 7, 24, 2, "argento", b=1), s.curva([(-8.6, 0), (-6, -3.4), (-3, -4.6)], 1.2, BIANCO, s=0)
        with ic.cosa(ombra=False) as s:       # il fischio
            s.nuvola([(16, -10, 1.8), (18, -13, 2.4), (15, -16, 2.6), (10, -17, 2.2)], "bianco", b=2, t=0.6)
        with ic.cosa(ombra=False) as s:
            s.l(4, -13, 7, -11.4, 1.4, "giallo"), s.l(20, -6, 22, -5, 1.4, "giallo")
    else:
        with ic.cosa(5, -5, ombra=False, filo=False) as s:
            s.e(0, 0, 12, mat=c(PAGLIA, 13), s=0), s.e(-1, -1, 10, mat=c(PAGLIA, 14), s=0)
            for x, y, q in ((4, 3, 2), (-5, -4, 1.6), (3, -6, 1.4)):
                s.e(x, y, q, mat=c(PAGLIA, 12), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-26, 26), (-22, 12), (-14, 10), (-8, 11), (4, 9), (9, 12), (16, 14), (26, 18), (26, 26)], "acciaio", b=2, t=-1.4)
        with ic.cosa(-4, 4, 0.9) as s:        # seduto, il muso al cielo
            s.piena([(-8, 9), (-13, 7), (-16, 9), (-13, 11), (-7, 11)], "grigio", b=1.6, t=-0.8)
            s.piena([(-8, 9), (-8, 2), (-4, -4), (0, -8), (5, -9), (6, -4), (5, 2), (6, 9), (3, 10), (1, 5), (-1, 9), (-4, 10)], "grigio", b=3, t=-0.2)
            s.p([(-1, -7), (0, -12), (6, -16), (9, -20), (11, -19), (8.4, -14), (10, -13), (7, -9), (5, -6)], "grigio", b=2, t=0.2), s.p([(1, -10), (-3, -13), (3, -13)], "grigio", b=1, t=-1), s.d(4.4, -13.4, NERO, 1, 1), s.piena([(3, -4), (6, -7), (6, -1), (4, 2)], "bianco", b=1.4, s=0)
        for x, y in ((-14, -12), (-10, -6), (-16, -3), (18, 6)):
            ic.pixel(x, y, BIANCO)


def avanti_banco(ic):
    """Il V8 in incognito: gli occhiali, il naso, i baffi."""
    with ic.cosa(0, 1) as s:
        v8(s, "blu", "argento"), s.r(-5, -11, 10, 7, "acciaio", b=1.4), s.r(-7, -14.4, 14, 4, "argento", b=1.4, rad=1)
    with ic.cosa(0, 0) as s:
        for v in (-1, 1):
            s.e(v * 7, -1, 5.6, mat="nero", b=1.2, t=1), s.e(v * 7, -1, 3.8, mat="bianco", b=1, t=0.8), s.d(v * 7 - 1 + v, -1.4, NERO, 2, 2), s.p([(v * 2.4, -7), (v * 11, -10), (v * 12, -7.6), (v * 3, -5)], "nero", b=1, t=0.6)
        s.piena([(-2, -3), (2, -3), (3.6, 4), (4, 7), (0, 9), (-4, 7), (-3.6, 4)], "pelle", b=3, t=0.2)
        s.piena([(0, 8), (5, 7), (10, 10), (13, 9), (11, 13), (6, 14), (0, 11), (-6, 14), (-11, 13), (-13, 9), (-10, 10), (-5, 7)], "nero", b=2, t=1)


def avanti_notte(ic):
    """La consolle sul tetto, la luce rossa, la mano che cerca l'interruttore giusto."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # la cabina, tutta in rosso
        s.r(-24, -24, 48, 48, c(LUCI, 0), s=0), s.p([(-6, -6), (6, -6), (18, 24), (-18, 24)], c(LUCI, 1), s=0), s.p([(-3, -6), (3, -6), (9, 24), (-9, 24)], c(LUCI, 2), s=0)
    with ic.cosa(0, -5) as s:
        s.p([(-15, -10), (15, -10), (18, 8), (-18, 8)], "nero", b=2, t=1), s.e(0, -5, 4.4, 3.4, "rosso", b=3, t=1.4), s.d(-2, -7, BIANCO, 2, 1)
        for i, x in enumerate((-12, -6, 0, 6, 12)):
            s.r(x - 2, 0, 4.4, 6, "acciaio", b=1), s.l(x + 0.2, 3, x + 0.2, 0.4 if i != 3 else 6, 1.8, "argento", t=1), s.d(x - 0.4, -2.4, ROSSO if i != 3 else AMBRA, 2, 1)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # il fascio rosso che scende
        for v in (-1, 1):
            s.l(v * 6, -13, v * 9, -16, 1.4, ROSSO, s=0)
    with ic.cosa(8, 12, rot=-10) as s:        # il guanto traforato
        s.piena([(-4, 0), (4, -1), (7, 4), (7, 12), (-4, 12), (-6, 5)], "cuoio", b=3), s.l(-2, 1, -2.4, -6, 3, "cuoio", t=0.4), s.l(1.6, 1, 2, -1, 3, "cuoio"), s.l(-5, 5, -8, 2, 2.8, "cuoio", t=0.4)
        for x, y in ((-2, 5), (1, 4), (4, 5), (-0.4, 8), (3, 8)):
            s.d(x, y, NERO)


def avanti_griglia(ic):
    """La faccia liscia della Avanti, e la calandra restituita al mittente."""
    with ic.cosa(0, 7) as s:
        muso_avanti(s)
    with ic.cosa(4, 14, rot=-8) as s:         # la griglia, sbarrata
        s.r(-11, -4, 22, 8.4, "argento", b=1.4, rad=1.4), s.r(-9.4, -2.6, 18.8, 5.6, NERO, s=0), [s.r(-9 + i * 2.6, -2.6, 1.2, 5.6, "argento", b=1, s=0) for i in range(8)]
        s.l(-11, 5, 11, -5, 2, "rosso", t=0.6)


# ==================================================================================================== MEYERS MANX 1966

def dune(ic, punti, mat=None, riga=None):
    """Una linea di dune, fino in fondo alla cornice."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        q = morbida(punti)
        s.p(q + [(26, 26), (-26, 26)], mat or c(PAGLIA, 10), s=0), s.via(q, 1.4, riga or c(PAGLIA, 13), s=0)


def manx_salti(ic, g):
    """Il granello grosso come una casa, il granchio sotto la duna bassa, il cammello che guarda in su, la Manx davanti alla luna."""
    if g == 0:
        dune(ic, [(-26, 13), (-10, 12), (8, 13), (26, 12)])
        with ic.cosa(2, 7) as s:              # un granello, visto da vicino
            s.p([(-9, 9), (-12, 1), (-7, -5), (1, -7), (9, -4), (12, 3), (8, 9)], "giallo", b=3, t=0.4), s.p([(-7, -5), (1, -7), (3, -1), (-4, 1)], "giallo", b=1, t=2, s=0), s.p([(3, -1), (9, -4), (12, 3), (5, 5)], "giallo", b=1, t=-0.6, s=0), s.via([(-12, 1), (-4, 1), (3, -1)], 1, MAT["giallo"][2], s=0), s.via([(-4, 1), (-3, 9)], 1, MAT["giallo"][2], s=0), s.via([(3, -1), (5, 5), (4, 9)], 1, MAT["giallo"][2], s=0)
        with ic.cosa(-1, -1, 0.62, rot=-13) as s:
            manx(s)
        luccica(ic, -5, 4, 1)
        with ic.cosa(ombra=False) as s:
            for x, y in ((-15, 8), (-18, 5), (-16, 2)):
                s.e(x, y, 1.2, mat="sabbia", b=1)
    elif g == 1:
        dune(ic, [(-26, 5), (-16, 3), (-8, 7), (4, 13), (26, 13)])
        with ic.cosa(1, 1, 0.84, rot=-12) as s:
            manx(s, "rosso")
        with ic.cosa(11, 14) as s:            # il granchio si abbassa
            for v in (-1, 1):
                s.l(v * 4, 1, v * 8, 3, 1.4, "arancio"), s.l(v * 4, -1, v * 7, -3, 1.6, "arancio"), s.e(v * 7.4, -4, 2, mat="arancio", b=1.4), s.l(v * 1.6, -2, v * 1.8, -4.6, 1, "arancio"), s.d(v * 1.8 - 0.5, -5.4, NERO, 1, 1)
            s.e(0, 0, 5, 3, "arancio", b=2.4)
        with ic.cosa(ombra=False) as s:
            for x, y, q in ((-14, 5, 1.8), (-18, 7, 2), (-12, 9, 1.4)):
                s.e(x, y, q, mat="sabbia", b=1)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -24, 48, 48, c(MARE, 10), s=0), s.e(-10, -10, 4.4, mat=c(PAGLIA, 14), s=0)
        dune(ic, [(-26, 8), (-14, 6), (-2, -1), (6, -4), (10, 2), (18, 9), (26, 11)], c(PAGLIA, 9))
        dune(ic, [(-26, 14), (-8, 12), (8, 15), (26, 13)], c(PAGLIA, 11))
        with ic.cosa(9, -7, 0.6, rot=-16) as s:
            manx(s)
        with ic.cosa(-10, 15, 0.84) as s:     # il cammello
            for x in (-7, -4, 3, 6):
                s.l(x, -6, x, 0, 1.6, "cuoio", t=0.6)
            s.piena([(-9, -5), (-9, -10), (-6, -12), (-3.4, -16), (-0.6, -12), (1.4, -12), (4, -16), (6.4, -11), (8, -8), (7, -5)], "cuoio", b=3, t=0.6), s.via([(7, -7), (11, -8), (11.4, -15)], 2.6, "cuoio", t=0.6), s.p([(10, -17), (13, -20), (16, -20), (15.4, -17.6), (12, -14)], "cuoio", b=1.6, t=1), s.d(13, -18.6, NERO), s.r(-3, -13, 4, 3, "rosso", b=1)
    else:
        for x, y in ((-17, -12), (-15, 3), (17, -11), (18, 4), (-18, -4)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(1, -1, 15, mat=c(PAGLIA, 12), s=0), s.e(0, -2, 13.4, mat=c(PAGLIA, 14), s=0)
            for x, y, q in ((-7, -9, 2.6), (8, -8, 2), (10, 4, 2.4), (-8, 6, 1.6)):
                s.e(x, y, q, mat=c(PAGLIA, 12), s=0)
        dune(ic, [(-26, 9), (-18, 8), (-11, 12), (-4, 17), (26, 18)], c(CIELO, 1), c(CIELO, 4))
        with ic.cosa(1, 6, 0.84, rot=-15) as s:
            manx(s, "rosso", True)
        with ic.cosa(ombra=False) as s:
            for x, y, q in ((-17, 6, 2), (-20, 9, 2.4), (-15, 9, 1.4), (-21, 4, 1.4)):
                s.e(x, y, q, mat="sabbia", b=1)


def torre(s, x, y, w, h, merli=3):
    """Una torre di sabbia: x, y è il centro della base."""
    s.r(x - w / 2, y - h, w, h, "sabbia", b=2, t=-0.4)
    p = w / (merli * 2 - 1)
    for i in range(merli):
        s.r(x - w / 2 + i * 2 * p, y - h - 2.4, p, 3, "sabbia", b=1, t=-0.2)


def manx_quarto(ic, g):
    """Il secchiello con la stella, la paletta in piedi, il castello con la bandiera, il turbine che si porta via la spiaggia."""
    if g == 0:
        dune(ic, [(-26, 12), (-8, 11), (10, 12), (26, 11)])
        with ic.cosa(-1, 2) as s:
            s.piena([(-10, -9), (-7, -14), (0, -16), (7, -14), (10, -9)], "sabbia", b=4), [s.d(x, y, MAT["sabbia"][1], 2, 1) for x, y in ((-5, -12), (2, -13), (4, -11))]
            s.p([(-12, -9), (12, -9), (9, 12), (-9, 12)], "rosso", b=4), s.r(-13, -10.4, 26, 3.4, "rosso", b=1.4, t=1), s.p([(-10.6, -1), (10.6, -1), (10, 3), (-10, 3)], "giallo", b=3, s=0), s.via([(-12, -8), (-15, 0), (-9, 8), (2, 9), (13, 4), (12, -8)], 1.4, "bianco", t=0.6)
        with ic.cosa(11, 11, rot=14) as s:
            s.piena(stellato(0, 0, 7.4, 3.2), "arancio", b=2.4, t=0.6), [s.d(*[v - 0.5 for v in giro(0, 0, 3, -90 + i * 72)], CREMA) for i in range(5)]
    elif g == 1:
        dune(ic, [(-26, 9), (-10, 7), (6, 9), (26, 6)])
        with ic.cosa(1, -2, rot=32) as s:
            s.r(-1.8, -13, 3.6, 13, "giallo", b=1.4), s.p([(-5, -16), (5, -16), (3, -11), (-3, -11)], "giallo", b=1.6, t=0.4), s.p([(-2, -14.4), (2, -14.4), (1, -12.6), (-1, -12.6)], NERO, s=0)
            s.p([(-7, -1), (7, -1), (7.4, 9), (4, 14.4), (0, 17), (-4, 14.4), (-7.4, 9)], "turchese", b=2.4, t=0.2), s.p([(-3, 1), (3, 1), (2, 11), (0, 13), (-2, 11)], "turchese", b=1.4, t=-1), s.l(-5.4, 1, -5.4, 9, 1, BIANCO, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-24, 26), (-20, 15), (-12, 11), (-6, 13), (2, 14), (12, 15), (19, 26)], "sabbia", b=4), [s.d(x, y, MAT["sabbia"][1], 2, 1) for x, y in ((-14, 14), (-6, 16), (4, 17), (11, 17))]
        with ic.cosa(ombra=False) as s:       # quella appena lanciata
            for x, y, q in ((-9, -7, 1.6), (-13, -11, 1.8), (-16, -6, 1.4), (-10, -13, 1.2), (-17, -11, 1.2), (-14, -1, 1.2)):
                s.e(x, y, q, mat="sabbia", b=1)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 0, 48, 12, c(MARE, 7), s=0), s.r(-24, 0, 48, 1, c(MARE, 12), s=0), s.r(-24, 11, 48, 20, c(PAGLIA, 10), s=0), s.r(-24, 11, 48, 1, BIANCO, s=0)
        with ic.cosa(0, 1) as s:
            torre(s, 0, 8, 12, 16), torre(s, -11, 13, 11, 14), torre(s, 11, 13, 11, 14), s.r(-8, 3, 16, 11, "sabbia", b=1.4, t=-0.4)
            s.piena([(-3, 14), (-3, 8), (0, 5.6), (3, 8), (3, 14)], MAT["cuoio"][0], s=1)
            for x, y in ((-11, 3), (11, 3), (0, -4)):
                s.r(x - 1, y, 2, 3.4, MAT["cuoio"][0], s=0)
            for x in (-6.6, 6.6):
                s.e(x, 11, 1.6, mat="rosata", b=1)
        with ic.cosa(0, -10) as s:            # la bandiera a scacchi, da stuzzicadenti
            s.l(0, 0, 0, -9, 1.2, "legno", t=1.6), scacchi(s, 0.6, -9, 9, 6, 2)
    else:
        dune(ic, [(-26, 14), (0, 13), (26, 15)], c(PAGLIA, 7), c(PAGLIA, 10))
        with ic.cosa(-1, 0) as s:             # il turbine
            for i, (x, y, w) in enumerate(((3, -14, 17), (0, -9.4, 14.6), (2, -5, 11.4), (-1, -0.6, 9), (1, 3.6, 6.8), (-1, 7.4, 5), (0, 11, 3.4))):
                s.e(x, y, w, 3.4 - i * 0.14, "sabbia", b=2, t=0.6 if i % 2 else -0.4)
            s.piena([(-3, 14), (0, 11), (4, 14), (0, 16)], "sabbia", b=2)
        with ic.cosa(-13, 3, 0.7, rot=-30) as s:         # quello che c'era sulla spiaggia
            s.p([(-5, -4), (5, -4), (4, 5), (-4, 5)], "rosso", b=2), s.a(0, -4, 4, 180, 360, 1.4, "bianco")
        with ic.cosa(14, 3, 0.52, rot=38) as s:
            ombrellone(s, 0, 14, "turchese", "bianco", 14)
        with ic.cosa(3, -5) as s:
            grossa(s, 0, 0, 4.4)
        with ic.cosa(-9, -11, rot=20) as s:
            s.p(stellato(0, 0, 4.4, 2), "arancio", b=1.4, t=0.6)


def manx_sabbia(ic):
    """La scarpa da ginnastica rovesciata, e quello che ne esce."""
    with ic.cosa(ombra=False) as s:
        s.piena([(-18, 18), (-14, 11), (-9, 8), (-4, 11), (2, 18)], "sabbia", b=4), [s.d(x, y, MAT["sabbia"][1], 2, 1) for x, y in ((-12, 14), (-7, 12), (-5, 15))]
        s.p([(-11.4, -4), (-7, -4), (-7.6, 11), (-10.4, 11)], "sabbia", b=1.4, t=0.8)
    with ic.cosa(2, -3, 0.94, rot=-128) as s:
        s.piena([(-14, 6), (-14, -5), (-12, -9), (-5, -9), (-2, -5), (5, -2), (13, 0), (16, 4), (15, 7)], "rosso", b=3), s.piena([(9, -1), (13, 0), (16, 4), (15, 7), (9, 7)], "bianco", b=2.4, t=0.4), s.r(-14.6, 5, 31, 4, "bianco", b=1.4, t=0.8), s.r(-14, 6.6, 30, 1, ROSSO, s=0)
        s.e(-8.4, -8.6, 4.4, 1.8, MAT["mogano"][0], s=1), s.e(-9, -1, 2.8, mat="bianco", b=1)
        for i in range(3):
            s.l(-1.6 + i * 3, -5 + i * 1.6, -3.6 + i * 3, -1.4 + i * 1.6, 1.4, "bianco", t=1)
    with ic.cosa(ombra=False) as s:
        for x, y in ((-13, 3), (-5, 0), (-14, 8), (-4, 6)):
            s.e(x, y, 1.1, mat="sabbia", b=1)


def molo(s, x, verso=1):
    """Un molo su pali, con il casotto in punta: x è la radice."""
    for i in range(4):
        s.l(x + verso * i * 4, 0, x + verso * i * 4, 7, 1.6, "legno", t=-0.4)
    s.r(min(x, x + verso * 14), -2, 14, 2.6, "legno", b=1, t=1.8)


def manx_spiaggia(ic):
    """Il molo del faro, il molo della ruota, e in mezzo tutta la spiaggia."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 24, c(CIELO, 7), s=0), s.r(-24, -9, 48, 6, c(CIELO, 9), s=0), s.r(-24, -4, 48, 12, c(MARE, 7), s=0), s.r(-24, -4, 48, 1, c(MARE, 12), s=0), s.r(-24, 7, 48, 24, c(PAGLIA, 11), s=0), s.r(-24, 7, 48, 1, BIANCO, s=0), s.e(0, -10, 4, mat=c(PAGLIA, 14), s=0)
        [s.r(x, y, 5, 1, c(MARE, 11), s=0) for x, y in ((-3, 0), (-6, 4), (2, 3))]
    with ic.cosa(0, 0) as s:
        molo(s, -19), s.p([(-14, -2), (-13, -13), (-9, -13), (-8, -2)], "bianco", b=1.4), s.metti(s.M_r(-15, -9, 8, 3), "rosso", 1, s=0, su=True), s.r(-13.4, -16, 4.8, 3, "giallo", b=1, t=1), s.p([(-14, -15.6), (-11, -19), (-8, -15.6)], "rosso", b=1)
    with ic.cosa(0, 0) as s:
        molo(s, 19, -1), s.l(12, -9, 9, -2, 1.2, "argento"), s.l(12, -9, 15, -2, 1.2, "argento"), s.a(12, -9.4, 6, 0, 360, 1.4, "argento"), [s.l(*giro(12, -9.4, 6, a), *giro(12, -9.4, 6, a + 180), 1, "argento", s=0) for a in (0, 60, 120)]
        for i in range(6):
            x, y = giro(12, -9.4, 6, i * 60)
            s.e(x, y, 1.6, mat=("rosso", "giallo", "turchese")[i % 3], b=1)
    with ic.cosa(0, 17, 0.72) as s:
        manx(s, "arancio", True)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        [s.r(x, 16, 2, 1, c(PAGLIA, 7), s=0) for x in (-18, -14, 16)]


def manx_banco(ic):
    """La bilancia: da una parte il cavallo, dall'altra i suoi quattro chili, e sono pari."""
    with ic.cosa(0, 0) as s:
        s.r(-1.4, -14, 2.8, 28, "ottone", b=1.4), s.piena([(-8, 17), (-5, 13), (5, 13), (8, 17)], "ottone", b=2), s.r(-15, -13, 30, 2.4, "ottone", b=1.2, t=0.6), s.e(0, -14, 2.6, mat="oro", b=2)
        for v in (-1, 1):
            for u in (-6, 6):
                s.l(v * 13, -12, v * 11.4 + u, 7, 1, "argento")
            s.piena([(v * 11.4 - 8, 7), (v * 11.4 + 8, 7), (v * 11.4 + 5, 10.4), (v * 11.4 - 5, 10.4)], "oro", b=1.6)
    with ic.cosa(-11, 7, 0.62) as s:          # il cavallo
        for x in (-6, -3, 4, 7):
            s.l(x, -7, x, -0.6, 2, "cuoio")
        s.piena([(-9, -6), (-9, -12), (-3, -13.4), (3, -13), (6, -19), (8, -23), (11, -22), (16, -16), (14, -13.6), (10.6, -15), (9, -8), (7, -5)], "cuoio", b=3, t=0.6), s.via([(7, -22), (4, -17), (2, -13)], 2.6, "nero", t=1), s.curva([(-9, -11), (-13, -8), (-12, -3)], 2.6, "nero", t=1), s.d(10.6, -19, NERO)
    with ic.cosa(11.4, 7) as s:               # e i chili
        s.a(0, -9, 2.4, 0, 360, 1.6, "ferro", t=1), s.p([(-5, 0), (-4, -7), (4, -7), (5, 0)], "ferro", b=1.6, t=0.8), s.t(0, -3, "4", CREMA)


# ==================================================================================================== AMC SC/RAMBLER 1969

def carrello(s, mat="argento"):
    """Il carrello della spesa, il manico a sinistra: le ruote in y = 14."""
    s.l(-15, -10, -11, -9, 2.4, "rosso"), s.via([(-11.6, -9), (-7, 6), (12, 6)], 1.8, mat), s.via([(-7, 6), (-9, 10), (13, 10)], 1.6, mat)
    s.p([(-10.4, -6), (16, -6), (12.6, 4), (-7.4, 4)], MAT["acciaio"][1], s=1)
    for i in range(7):
        s.l(-8 + i * 3.6, -6, -5.8 + i * 2.9, 4, 1, mat, s=0, t=0.6)
    for y in (-6, -1.4, 4):
        s.l(-10.4 + (y + 6) * 0.3, y, 16 - (y + 6) * 0.34, y, 1.4, mat, s=0, t=1)


def rambler_quarto(ic, g):
    """Il carrello con lo scarico, l'auto sul nastro della cassa, il sacchetto con dentro un pistone, il cartellino dei saldi fra le foglie."""
    if g == 0:
        with ic.cosa(ombra=False) as s:       # va più forte dei carrelli normali
            fiamma(s, -14, 12, 7, 9), fiamma(s, -18, 13, 5, 6)
        with ic.cosa(1, 1) as s:
            s.r(-6, -14, 7, 10, "giallo", b=1.4), s.r(-5, -11, 5, 3, "rosso", b=1, s=0), s.p([(2, -5), (2, -11), (4, -14), (7, -14), (9, -11), (9, -5)], "bianco", b=1.4), s.r(2, -9, 7, 2.4, "blu", b=1, s=0, t=1), s.piena([(10, -4), (9, -9), (12, -12), (15, -9), (14.4, -4)], "rosso", b=2.4), s.l(12, -11.4, 13, -14, 1.2, "verde"), carrello(s)
            s.metti(s.M_l(-6, -2.6, 13, -2.6, 2), "rosso", 1, s=0, t=0.4), s.metti(s.M_l(-6, -0.4, 12, -0.4, 1), "blu", 1, s=0, t=1.6)
            grossa(s, -6, 12, 4), grossa(s, 11, 12.6, 3.2)
        scia(ic, ((-19, -4, 6), (-18, 1, 5), (-19, -12, 9)))
    elif g == 1:
        with ic.cosa(0, 7) as s:              # il nastro, il divisorio, i rulli
            s.r(-20, 0, 40, 3, "nero", b=1, t=1.4), s.r(-20, 3, 40, 7, "argento", b=1.6), s.r(-20, 5, 40, 1.4, "rosso", b=1, s=0), [s.d(x, 1, c(ASFALTO, 10), 3, 1) for x in range(-18, 20, 6)]
        with ic.cosa(-2, 7, 0.76) as s:
            rambler(s)
        with ic.cosa(17, 3) as s:
            s.p([(-2, 4), (-1.4, -5), (1.4, -5), (2, 4)], "giallo", b=1.2)
        with ic.cosa(10, -11) as s:           # il lettore di prezzi
            s.r(-6, -4, 12, 7, "salvia", b=1.6, rad=1), s.r(-4, -2.4, 8, 3.4, NERO, s=0), s.r(-3, -1, 6, 1, ROSSO, s=0)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.l(7, -7, 2, 6, 1, ROSSO, s=0), s.l(12, -7, 11, 6, 1, ROSSO, s=0)
        scia(ic, ((-19, -4, 8), (-17, -9, 9), (-19, -13, 6)))
    elif g == 2:
        with ic.cosa(3, -6, rot=12) as s:     # il pane, il latte, e il pezzo di ricambio
            s.r(-13, -9, 6, 20, "bianco", b=1.4), s.p([(-13, -8.6), (-10, -13), (-7, -8.6)], "bianco", b=1, t=0.8), s.r(-13, -5, 6, 4, "blu", b=1, s=0, t=1)
        with ic.cosa(10, -6, rot=16) as s:
            s.piena([(-3, 12), (-3.4, -8), (0, -12), (3.4, -8), (3, 12)], "arancio", b=2.4), [s.l(-1.6, y, 2, y - 2, 1.4, "sabbia", s=0) for y in (-7, -3, 1)]
        with ic.cosa(1, -6) as s:
            s.r(-6, -8, 12, 11, "argento", b=2.6), [s.r(-6, y, 12, 1.2, MAT["argento"][0], s=0) for y in (-5.4, -2.8)], s.e(0, 1, 2, mat="ferro", b=1)
        with ic.cosa(1, 7, 0.96) as s:        # il sacchetto di carta
            s.p([(-13, -8), (-10, -6), (-7, -8), (-4, -6), (-1, -8), (2, -6), (5, -8), (8, -6), (12, -8), (12, 12), (-12, 12)], "sabbia", b=2.4, t=-0.4), s.via([(7, -5), (8.4, 3), (7.6, 12)], 1, MAT["sabbia"][1], s=0)
            s.r(-9, -1, 13, 3, "rosso", b=1, s=0), s.r(-9, 3, 13, 1.6, "blu", b=1, s=0, t=1)
        with ic.cosa(-14, 12) as s:           # la mela che non ci stava
            s.piena([(-1, 4), (-4, 1), (-3, -3), (0, -2), (3, -3), (4, 1), (1, 4)], "rosso", b=2.4), s.l(0, -2, 1, -5, 1, "legno")
    else:
        with ic.cosa(ombra=False) as s:       # le foglie dell'ultima stagione
            for x, y, m in ((-16, -10, "arancio"), (-18, 6, "rosso"), (16, 11, "arancio"), (17, -5, "giallo"), (-10, 14, "giallo")):
                s.piena([(x - 3.4, y + 2), (x - 1, y - 2.4), (x + 3.4, y - 3), (x + 1.4, y + 1.6)], m, b=1.4), s.l(x - 3.4, y + 2.4, x + 2, y - 2, 1, MAT[m][1], s=0)
        with ic.cosa(1, 1, rot=10) as s:
            s.curva([(0, -12), (-4, -16), (-10, -15), (-13, -10)], 1.4, "bianco"), s.p(stellato(0, 1, 15.6, 12, 12), "rosso", b=2.4, t=0.4), s.e(0, -9.4, 1.8, mat="oro", b=1), s.e(0, -9.4, 0.8, mat=NERO, s=0)
        with ic.cosa(1, 1) as s:              # il segno di percento
            s.l(-5.6, 8, 5.6, -5, 2.8, "bianco", t=1), s.a(-5, -3, 2.9, 0, 360, 2.2, "bianco", t=1), s.a(5.4, 6, 2.9, 0, 360, 2.2, "bianco", t=1)


def rambler_fumo(ic, g):
    """Le sgommate a freccia, le due righe che arrivano fin sotto gli occhi, il fumo nei colori della fiancata, la tessera a punti del gommista."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:      # dall'alto
            s.r(-24, -24, 48, 48, c(ASFALTO, 9), s=0), [s.d(x, y, c(ASFALTO, 11), 2, 1) for x, y in ((-15, -12), (3, 13), (-6, -9), (15, 12), (-17, 10), (9, -14))]
            for v in (-1, 1):                 # due frecce di gomma, una per ruota posteriore
                y = 1 + v * 6
                s.via([(-19, y), (2, y)], 3, c(ASFALTO, 1), s=0), s.via([(-4, y - 5), (2.4, y), (-4, y + 5)], 3, c(ASFALTO, 1), s=0), [s.d(x, y, c(ASFALTO, 4), 1, 1) for x in range(-18, 0, 3)]
        with ic.cosa(12.6, 1, rot=90) as s:
            dall_alto(s, "bianco"), s.r(-1.4, -9, 3, 3.6, "blu", b=1, t=1), s.r(-5, -5, 1.4, 11, "rosso", b=1, s=0), s.r(3.8, -5, 1.4, 11, "rosso", b=1, s=0)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-7, -2), (7, -2), (28, 24), (-28, 24)], c(ASFALTO, 9), s=0), s.r(-24, -3, 48, 1, c(VERDE, 9), s=0)
            for v in (-1, 1):
                s.p([(v * 5, 2), (v * 7.6, 2), (v * 18, 24), (v * 10, 24)], c(ASFALTO, 1), s=0), [s.l(v * (7 + i * 1.6), 6 + i * 4, v * (8.6 + i * 2), 5.4 + i * 4, 1, c(ASFALTO, 4), s=0) for i in range(4)]
        with ic.cosa(0, 3) as s:              # la coda
            for v in (-1, 1):
                s.r(v * 8 - 2.4, -3, 5, 5, "gomma", b=1.4)
            s.p([(-8, -10), (-6, -16), (6, -16), (8, -10)], "bianco", b=1.6, t=0.4), s.p([(-6.4, -10.4), (-5, -14.4), (5, -14.4), (6.4, -10.4)], "vetro", b=1, t=-0.6), s.p([(-12, -10), (12, -10), (12.4, -2), (-12.4, -2)], "bianco", b=2), s.r(-12, -7.6, 24, 3, "rosso", b=1, s=0, t=0.4), s.r(-12, -4.6, 24, 1, MAT["blu"][3], s=0)
            for v in (-1, 1):
                s.r(v * 9 - 2, -9, 4, 3.6, "rosso", b=1.2, t=1)
            s.r(-13, -2.6, 26, 2, "argento", b=1.2)
        cuscinetti(ic, ((-13, 3, 2.6), (-17, 1, 2.4), (-15, -3, 1.8), (13, 3, 2.6), (17, 1, 2.4), (15, -3, 1.8)), "nuvola")
    elif g == 2:
        terra(ic, 12)
        for m, q in (("blu", ((-14, -11, 3.6), (-8, -13, 3), (-18, -7, 3))), ("bianco", ((-18, -1, 4), (-11, -5, 4.4), (-5, -9, 3))), ("rosso", ((-19, 7, 4), (-13, 4, 4.6), (-6, 0, 3)))):
            cuscinetti(ic, q, m, 3, 0.6)
        with ic.cosa(3, 15, 0.9) as s:
            rambler(s)
        cuscinetti(ic, ((-9, 14, 3), (-14, 14, 3.4), (-19, 13, 3)), "nuvola", 2.4)
    else:
        with ic.cosa(-1, 2) as s:             # la tessera: una ruota per ogni treno di gomme
            s.r(-17, -12, 34, 24, "carta", b=1.2, rad=2, t=0.4), s.r(-17, -12, 34, 5, "rosso", b=1.2, t=0.4), s.r(-14, -10, 14, 1, CREMA, s=0)
            for j in range(2):
                for i in range(4):
                    x, y = -12 + i * 8, -2.4 + j * 8.6
                    if (i, j) == (3, 1):
                        s.e(x, y, 3.6, mat="rosso", b=1), s.p(stellato(x, y, 3.4, 1.6), "oro", b=1, t=1, s=0)
                    else:
                        s.e(x, y, 3.4, mat="gomma", b=1, t=0.6), s.e(x, y, 1.6, mat="argento", b=1, s=0)
        with ic.cosa(12, -8, rot=24) as s:    # il timbro
            s.e(0, -9, 3.4, mat="legno", b=3, t=1.6), s.p([(-1.4, -7), (1.4, -7), (2.4, -1), (-2.4, -1)], "legno", b=1.4, t=1), s.r(-4.6, -1.4, 9.2, 3, "legno", b=1.2, t=1.4), s.r(-4, 1.4, 8, 2, "gomma", b=1)


def rambler_aria(ic):
    """La scatola sul cofano, la freccia che non lascia dubbi, l'aria che ci casca dentro."""
    with ic.cosa(0, 5) as s:
        s.piena([(-20, 12), (-18, 3), (-9, 0), (9, 0), (18, 3), (20, 12)], "bianco", b=3, t=-0.4)      # il cofano
        s.p([(-12, -19), (12, -19), (15, 4), (-15, 4)], "bianco", b=2, t=0.4), s.r(-12, -3.4, 24, 6.4, "bianco", b=1, t=-1), s.r(-11, -2.4, 22, 4.6, NERO, s=0), [s.r(x, -2.4, 1, 4.6, MAT["acciaio"][2], s=0) for x in (-7, -3, 2, 6)]
        s.p([(-3, -17), (3, -17), (3, -11), (7.4, -11), (0, -3.6), (-7.4, -11), (-3, -11)], "rosso", b=1, t=0.6)
        for v in (-1, 1):
            s.r(v * 10.4 - 1, -16, 2, 11, MAT["blu"][3], s=0)
        s.r(-20, 9, 40, 3, "rosso", b=1, s=0)
    with ic.cosa(ombra=False) as s:           # l'aria
        for v in (-1, 1):
            s.curva([(v * 19, -7), (v * 19.6, 0), (v * 15, 5), (v * 11, 4)], 1.8, "acqua", t=2), s.curva([(v * 22, 1), (v * 20, 7), (v * 15, 8.4)], 1.6, "acqua", t=2)


def rambler_serie(ic):
    """L'auto ancora nella sua scatola da negozio, con lo scontrino."""
    with ic.cosa(0, 0) as s:
        s.p([(-17, -9), (-13, -14), (18, -14), (15, -9)], "blu", b=1, t=1.4), s.p([(15, -9), (18, -14), (18, 8), (15, 13)], "blu", b=1, t=-1), s.r(-17, -9, 32, 22, "blu", b=1.4, t=0.2)
        s.r(-15, -6, 28, 14, "bianco", b=1), s.r(-14, -5, 26, 12, c(MARE, 11), s=0), s.r(-14, 4, 26, 3, c(ASFALTO, 6), s=0), s.r(-17, 9, 32, 2, "rosso", b=1, s=0)
    with ic.cosa(-1, 5.4, 0.58) as s:
        rambler(s)
    with ic.cosa(ombra=False, filo=False) as s:          # il riflesso del cellofan
        s.l(-12, 2, -6, -4, 1, BIANCO, s=0), s.l(-9, 2, -3, -4, 1, BIANCO, s=0)
    with ic.cosa(12, 9, rot=9) as s:
        s.p([(-3.6, -8), (3.6, -8), (3.6, 7), (1.8, 5.6), (0, 7), (-1.8, 5.6), (-3.6, 7)], "carta", b=1, t=0.8), [s.r(-2, y, w, 1, c(ASFALTO, 7), s=0) for y, w in ((-6, 4), (-4, 3), (-2, 4), (0, 3))], s.r(-2, 2.4, 4, 1, ROSSO, s=0)


def rambler_grigia(ic):
    """Grigia davanti allo specchio: lo specchio se la ricorda com'era."""
    with ic.cosa(0, -6) as s:                 # la cornice dorata e il vetro
        s.r(-17, -11, 34, 21, "oro", b=2, rad=2), s.r(-14.6, -8.6, 29.2, 16.2, c(MARE, 10), s=1), s.p([(-14.6, -2), (-8, -8.6), (-3, -8.6), (-14.6, 3)], c(MARE, 13), s=0)
    with ic.cosa(0, 3, 0.62, flip=True) as s:
        rambler(s)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 15, 48, 12, c(TERRA, 4), s=0)
    with ic.cosa(0, 17, 0.8) as s:
        rambler(s, "acciaio", False, False)
    with ic.cosa(15, -14) as s:               # la mela per la maestra
        s.piena([(-1, 4), (-4, 1), (-3.4, -3), (0, -2), (3.4, -3), (4, 1), (1, 4)], "rosso", b=2.4), s.l(0, -2, 1, -5, 1, "legno"), s.p([(1, -4), (4, -6), (3.4, -3)], "verde", b=1)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("clem", "vivian", "marigold", "claudette", "frisco", "mae",
           "modela_quarto", "modela_banco", "modela_sterrato", "modela_vento", "modela_restauro", "zephyr_velocita", "zephyr_stile", "zephyr_dodici", "zephyr_costa", "zephyr_affare",
           "bus_strada", "bus_quarto", "bus_passo", "bus_fiori", "bus_cento", "avanti_velocita", "avanti_quarto", "avanti_banco", "avanti_notte", "avanti_griglia",
           "manx_salti", "manx_quarto", "manx_sabbia", "manx_spiaggia", "manx_banco", "rambler_quarto", "rambler_fumo", "rambler_aria", "rambler_serie", "rambler_grigia")
