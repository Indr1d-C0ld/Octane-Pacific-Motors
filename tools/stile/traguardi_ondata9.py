#!/usr/bin/env python3
"""Le icone degli obiettivi della nona ondata: sei rivali (Maggie, Sunny, Stubby, Sol, Nigel, Eugene) e sei auto (Chevrolet 3100 '53, Ford Woodie '48, Willys Americar '41,
Cadillac Eldorado Biarritz '59, Jaguar E-Type '63, Chevrolet Corvair Corsa '65).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
from traguardi import (ACQUA, AMBRA, ASFALTO, BIANCO, CIELO, CREMA, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, TERRA, VERDE, VERDE_VIVO, c, fiamma, freccia, giro, luccica, moneta, morbida, palma, sole,
                       stellato, terra)
from traguardi_ondata2 import giu, gomma, scia, suolo
from traguardi_ondata6 import v8
from traguardi_ondata8 import finestre, grande, matita, regolo, scritta, uovo

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"pickup_quarto": ("alba", "prato", "marche", "salotto"), "pickup_stile": ("prato", "mare", "alba", "ovale"), "woodie_costa": ("notte", "alba", "marche", "salotto"),
                              "woodie_quarto": ("salotto", "marche", "mare", "notte"), "willys_velocita": ("marche", "prato", "salotto", "notte"), "willys_banco": ("ovale", "alba", "marche", "fuoco"),
                              "biarritz_litoranea": ("alba", "mare", "alba", "notte"), "biarritz_quarto": ("salotto", "marche", "alba", "notte"), "etype_velocita": ("alba", "prato", "ovale", "marche"),
                              "etype_quarto": ("mare", "salotto", "marche", "notte"), "etype_stile": ("marche", "ovale", "prato", "salotto"), "corvair_quarto": ("notte", "salotto", "prato", "mare")}.items() for g, q in enumerate(v)}


# ==================================================================================================== LE SEI SAGOME: di profilo, muso a destra, ruote in y = 0

def pesca(s, x=0, y=0, q=9, foglia=True, morso=False, mat="arancio"):
    """La pesca: due guance, la fossetta, la foglia. Con `morso` manca un boccone a destra e si vede il nocciolo."""
    tondo = [(x, y - q * 0.86), (x + q * 0.6, y - q), (x + q * 1.04, y - q * 0.3), (x + q * 0.86, y + q * 0.5), (x + q * 0.2, y + q), (x - q * 0.3, y + q * 0.98), (x - q * 0.92, y + q * 0.46), (x - q * 1.04, y - q * 0.3), (x - q * 0.6, y - q)]
    s.piena(tondo, mat, b=q * 0.7, t=0.4)
    if q > 4:
        guancia = s.M_p(morbida(tondo, True)) & s.M_e(x + q * 0.5, y + q * 0.34, q * 0.72, q * 0.8)
        s.metti(guancia, "rosso", q * 0.4, s=0, t=0.8), s.curva([(x, y - q * 0.84), (x - q * 0.3, y - q * 0.2), (x - q * 0.1, y + q * 0.6)], 1, MAT[mat][1], s=0)
        s.d(x - q * 0.62, y - q * 0.5, MAT[mat][6], 2, 2)
    if foglia:
        s.l(x, y - q * 0.8, x + q * 0.1, y - q * 1.3, max(1.2, q * 0.16), "legno"), s.piena([(x + q * 0.1, y - q * 1.1), (x + q * 0.6, y - q * 1.7), (x + q * 1.3, y - q * 1.5), (x + q * 0.8, y - q * 1.0)], "verde", b=1.6)
    if morso:
        a = s.M_p(morbida(tondo, True))
        s.metti(a & (s.M_e(x + q * 1.0, y - q * 0.5, q * 0.72) | s.M_e(x + q * 1.1, y + q * 0.16, q * 0.72)), "giallo", 1.4, s=0, t=1.4), s.togli(s.M_e(x + q * 1.04, y - q * 0.54, q * 0.46) | s.M_e(x + q * 1.16, y + q * 0.18, q * 0.46))

def pesche(s, posti, q=3.4):
    """Un mucchio di pesche piccole."""
    for x, y in posti:
        s.e(x, y, q, mat="arancio", b=q, t=0.4), s.d(x, y, ROSSO, 2, 1), s.d(x - q * 0.5, y - q * 0.6, MAT["arancio"][6])


def pickup(s, mat="verde", tetto="carta", carico=False):
    """Il 3100: la cabina tonda e alta, il muso alto, i parafanghi staccati, il cassone con la sponda e le assi, il predellino."""
    if carico:
        pesche(s, ((-18.4, -15.4), (-13.4, -15.8), (-8.6, -15.4), (-16, -18.4), (-11, -18.8)), 3)
    s.r(-21, -14.6, 15.4, 3, "legno", b=1, t=1.4), s.r(-21, -11.4, 15.4, 8, mat, b=1.8)
    for x in (-20.6, -13.8, -7.4):
        s.r(x, -14.6, 1.6, 4, "legno", b=1)
    q = [(-5.6, -4), (-5.8, -12), (-4.6, -18.4), (-0.6, -21), (3.6, -20.4), (6.6, -16.4), (8.4, -12), (8.4, -4)]
    s.piena(q, mat, b=2.6)
    if tetto:
        s.metti(s.M_p(morbida(q, True)) & (s.V < -12.4), tetto, 2, s=0, t=0.4)
    finestre(s, [(-3.2, -12.6), (-3, -16.4), (-1, -18), (2, -18), (4.8, -14.4), (5.4, -12.6)])
    s.piena([(6.4, -4), (6.6, -12.6), (11, -14), (16, -13), (18.4, -9.6), (18.4, -4)], mat, b=3), s.via([(9, -11.4), (16, -11)], 1, MAT[mat][1], s=0)
    s.piena([(-18.8, -3), (-17.6, -7.6), (-12.8, -9.6), (-8, -7.4), (-6.8, -3)], mat, b=2.4, t=0.8), s.piena([(5, -3), (7.4, -7.6), (12.4, -10), (17.4, -7.8), (19.4, -3)], mat, b=2.4, t=0.8)
    s.r(-7, -4, 12.6, 1.8, "nero", b=1, t=1), s.e(17.8, -9, 2, mat="argento", b=1), s.d(17.8, -9.6, CREMA, 1, 2), s.r(17, -4.4, 4, 1.8, "argento", b=1), s.d(-21, -9, ROSSO, 1, 2), s.l(-4.4, -10.4, -2.6, -10.4, 1, "argento", s=0)
    gomma(s, -12.6, -3.7, 4, "giallo", "no"), gomma(s, 12.4, -3.7, 4, "giallo", "no")


def tavola(s, x0, y0, x1, y1, w=4, mat="giallo", riga=ROSSO):
    """Una tavola da surf: a punta davanti, tonda dietro, la riga in mezzo."""
    dx, dy = (x1 - x0) / 10, (y1 - y0) / 10
    nx, ny = -dy / ((dx * dx + dy * dy) ** 0.5) * w / 2, dx / ((dx * dx + dy * dy) ** 0.5) * w / 2
    P = lambda t, k: (x0 + dx * t + nx * k, y0 + dy * t + ny * k)
    s.piena([P(0, 0), P(0.8, 0.72), P(3, 1), P(6.4, 1), P(9, 0.5), P(10, 0), P(9, -0.5), P(6.4, -1), P(3, -1), P(0.8, -0.72)], mat, b=max(1, w * 0.4), t=0.4)
    if riga is not None:
        s.l(*P(0.8, 0), *P(9.2, 0), 1, riga, s=0)


def woodie(s, mat="granata", asse="giallo"):
    """La giardiniera: il muso tondo di lamiera, e dal parabrezza in poi solo legno, telaio chiaro e pannelli scuri."""
    s.piena([(-19.6, -16.6), (-18, -19.8), (-6, -20.6), (3, -20.2), (6.8, -17), (8, -12), (-19, -12)], "cuoio", b=2, t=1.4)
    s.p([(-20.4, -17.4), (6, -17.4), (8.6, -12), (8.6, -3.4), (-20.4, -3.4)], "sabbia", b=1.4)
    finestre(s, [(-18.4, -12.2), (-18.4, -16), (-11.6, -16), (-11.6, -12.2)], [(-9.6, -12.2), (-9.6, -16), (-3, -16), (-3, -12.2)], [(-1, -12.2), (-1, -16), (4, -16), (6.2, -12.2)])
    for x, w in ((-18.4, 6), (-10, 6), (-1.4, 6.4)):
        s.r(x, -9.6, w, 5, "mogano", b=1, t=0.4, s=0)
    s.r(-20.4, -11.6, 29, 1, MAT["sabbia"][5], s=0), s.l(-2.6, -11, -2.6, -4, 1, MAT["sabbia"][1], s=0), s.l(-11, -11, -11, -4, 1, MAT["sabbia"][1], s=0)
    s.piena([(7.4, -3.4), (7.4, -12.4), (12, -13), (17, -11.4), (19.6, -8), (19.6, -3.4)], mat, b=3)
    s.piena([(-18.6, -3), (-17.4, -7.4), (-12.8, -9.2), (-8, -7.2), (-7, -3)], mat, b=2.2, t=0.6), s.piena([(6, -3), (8, -7.6), (12.6, -9.6), (17.4, -7.6), (19.4, -3)], mat, b=2.4, t=0.8)
    s.e(18, -9, 2, mat="argento", b=1), s.d(18, -9.8, CREMA, 1, 2), s.r(17, -4.6, 4.4, 1.8, "argento", b=1), s.r(-22.4, -4.6, 4.4, 1.8, "argento", b=1), s.d(-21, -9, ROSSO, 1, 2)
    gomma(s, -12.6, -3.6, 4), gomma(s, 12.4, -3.6, 4)
    if asse:
        s.r(-13, -22, 1.6, 2.6, "nero", b=1, t=2), s.r(1, -22, 1.6, 2.6, "nero", b=1, t=2), tavola(s, -20, -23.4, 11, -23.4, 4, asse)


def slick(s, x, y, q):
    """La gomma liscia da accelerazione, larga di spalla."""
    s.e(x, y, q, mat="gomma", b=2), s.a(x, y, q - 1.6, 200, 280, 1, MAT["gomma"][5], s=0), s.e(x, y, q * 0.46, mat="argento", b=1.6), s.d(x - 0.5, y - 0.5, NERO)


def willys(s, mat="rosso"):
    """La Willys da gasser: corta e tonda, il muso a punta per aria sulle ruotine, dietro le slick."""
    s.l(10, -7, 13, -3, 1.8, "acciaio"), s.l(4, -5.4, 13, -3.4, 1.2, "acciaio")
    s.piena([(-17.6, -8), (-17, -13), (-12.6, -18), (-7, -21.6), (-1, -21.8), (3, -19), (5.4, -15.4), (4, -7.4), (-6, -5.6)], mat, b=3.4)
    s.p([(3, -16.4), (8, -17.4), (14, -16.6), (20.6, -13.6), (17.4, -8.6), (3, -6.4)], mat, b=2.6)
    s.p([(17, -14.4), (20.8, -13.6), (18.4, -10), (16.6, -9)], "argento", b=1)
    finestre(s, [(-11.6, -14.6), (-9, -18), (-5.8, -19.4), (-5.8, -14.6)], [(-4, -14.6), (-4, -19.6), (-1, -19.4), (1.6, -17.2), (2.8, -14.6)])
    s.l(-4.8, -14, -4.6, -7, 1, giu(mat), s=0), s.l(3.4, -14.4, 2.8, -7.4, 1, giu(mat), s=0)
    s.piena([(7.4, -6.4), (8, -11), (11.4, -12.6), (14.8, -10.6), (15, -8)], mat, b=2, t=0.8), s.e(15.6, -13.6, 1.6, mat="argento", b=1), s.d(15.6, -14.2, CREMA, 1, 1)
    s.r(6, -20, 6, 4, "argento", b=1.2), s.p([(5.4, -20), (6, -23), (12, -23.4), (12.6, -20)], "acciaio", b=1), s.d(11, -22.4, NERO, 1, 2)
    s.l(4, -5.6, 8.6, -5.4, 1.6, "argento"), s.d(-18, -12, ROSSO, 1, 2)
    slick(s, -9.6, -5.4, 5.8), s.e(13, -3, 3.2, mat="gomma", b=1.2), s.e(13, -3, 1.5, mat="argento", b=1)


def biarritz(s, mat="rosa", interni="rosso"):
    """La Biarritz: scoperta, lunghissima e bassa, le pinne a lama con i due proiettili rossi."""
    s.r(-12, -12.4, 6, 4, interni, b=1.6, rad=1), s.r(-3.6, -12.6, 4.4, 4, interni, b=1.6, rad=1)
    s.p([(5.4, -9), (2.4, -14.4), (4, -14.8), (8.6, -9)], "vetro", b=1, t=0.6), s.l(6, -9, 2.6, -14.6, 1, "argento", s=0, t=1)
    s.p([(-23, -7), (-21, -9.4), (-8, -9.8), (8, -9.8), (19, -9), (22.6, -7.4), (22, -3), (-22.4, -3)], mat, b=2.4)
    s.p([(-23.6, -20.4), (-21.4, -19), (-14, -12.4), (-4, -9.6), (-4, -8), (-21.6, -7.6), (-20, -13)], mat, b=1.4, t=0.8)
    for y in (-13.8, -10.6):
        s.p([(-19.6, y - 1.4), (-22, y - 1.2), (-24, y), (-22, y + 1.2), (-19.6, y + 1.4)], "rosso", b=1.2, t=0.8)
    s.via([(-21, -5.2), (19, -5.2)], 1, "argento", s=0, t=1), s.l(-2, -9, -2, -4, 1, giu(mat), s=0), s.l(7, -9, 6.4, -4, 1, giu(mat), s=0)
    s.e(20.4, -7.6, 1.7, mat="argento", b=1), s.d(20.6, -8, CREMA, 1, 1), s.r(18.6, -5, 5, 2, "argento", b=1.2), s.r(-23.4, -5, 5, 2, "argento", b=1.2)
    gomma(s, -13.4, -3.6, 4), gomma(s, 13.6, -3.6, 4)


def raggiata(s, x, y, q=4, mat="argento"):
    """La ruota a raggi: il mozzo, il cerchio e in mezzo il buio."""
    s.e(x, y, q, mat="gomma", b=1.4), s.e(x, y, q * 0.68, mat=mat, b=1, s=0, t=0.6)
    for a in (45, 135, 225, 315):
        u, v = giro(x, y, q * 0.42, a)
        s.d(u - 0.5, v - 0.5, NERO)
    s.d(x - 0.5, y - 0.5, BIANCO)


def etype(s, mat="verde", filo=False):
    """La E-Type: metà auto è cofano, l'abitacolo in fondo, la coda che scende, le ruote a raggi."""
    s.piena([(-20, -6), (-15.6, -9.8), (-10.6, -13), (-6, -14.2), (-2.6, -13.4), (1.6, -9.6), (-4, -7)], mat, b=2.4)
    finestre(s, [(-13, -9.6), (-9.6, -12), (-7.4, -12.6), (-7.4, -9.6)], [(-6, -9.6), (-6, -12.8), (-3.6, -12.6), (-0.6, -9.6)])
    s.piena([(-21.4, -6), (-18, -8.2), (-9, -8.6), (1, -9), (9, -10.4), (17, -9), (22.6, -5.8), (21, -3), (0, -2.6), (-18, -2.8), (-21.6, -4.4)], mat, b=2.8)
    s.l(-6.6, -9, -6.8, -4, 1, giu(mat), s=0), s.l(0.6, -9, 0, -4, 1, giu(mat), s=0), s.via([(3, -8.4), (9, -9), (15, -8)], 1, MAT[mat][6], s=0)
    if filo:
        s.via([(-18, -6), (18, -6)], 1, "oro", s=0, t=1)
    s.e(17.8, -8, 1.8, 1.4, "argento", b=1), s.d(18, -8.4, CREMA, 1, 1), s.r(20, -4.4, 3, 1.4, "argento", b=1), s.r(-23, -5, 3.4, 1.4, "argento", b=1), s.d(-21, -6.6, ROSSO, 2, 1)
    raggiata(s, -13, -3.7, 4), raggiata(s, 12.6, -3.7, 4)


def corvair(s, mat="acqua", tetto=None):
    """La Corvair: bassa e pulita, il tetto sottile su tanto vetro, il fianco a onda, il muso senza calandra."""
    s.p([(-14.6, -10), (-8, -15.6), (2, -16), (9.4, -10)], tetto or mat, b=1.4)
    finestre(s, [(-11.4, -10.4), (-7, -14.2), (-3.4, -14.4), (-3.4, -10.4)], [(-2, -10.4), (-2, -14.4), (1.4, -14.4), (6.6, -10.4)])
    s.piena([(-20.6, -7), (-19, -10), (-13, -11.2), (-5, -10), (4, -10.2), (13, -10.6), (19, -9.4), (21, -6.4), (19, -3.2), (0, -3), (-18.6, -3.2)], mat, b=2.6)
    s.curva([(-19, -8.4), (-12, -9), (-4, -7), (6, -7.4), (18, -7.6)], 1, MAT[mat][6], s=0), s.curva([(-19, -7.2), (-12, -7.8), (-4, -5.8), (6, -6.2), (18, -6.4)], 1, MAT[mat][1], s=0)
    s.l(-3, -10, -3, -4, 1, giu(mat), s=0), s.l(7, -10, 6.4, -4, 1, giu(mat), s=0)
    s.e(19, -7.8, 1.7, mat="argento", b=1), s.d(19, -8.4, CREMA, 1, 2), s.d(-21, -8, ROSSO, 1, 2), s.r(17.4, -4.6, 4.4, 1.6, "argento", b=1), s.r(-21.8, -4.6, 4.4, 1.6, "argento", b=1)
    gomma(s, -12, -3.6, 4, fascia="no"), gomma(s, 12.6, -3.6, 4, fascia="no")


# ==================================================================================================== I RIVALI

def cassetta(s, x=0, y=0, w=26, h=13):
    """La cassetta da frutta, di fronte: tre assi e due montanti. x, y è il centro del bordo alto."""
    for i in range(3):
        s.r(x - w / 2, y + i * h / 3, w, h / 3 - 0.4, "legno", b=1.2, t=1.6 - i * 0.3)
    for v in (-1, 1):
        s.r(x + v * (w / 2 - 2) - 1.8, y - 1, 3.6, h + 1.6, "legno", b=1.2, t=1), s.d(x + v * (w / 2 - 2) - 0.5, y + 1.4, NERO), s.d(x + v * (w / 2 - 2) - 0.5, y + h - 2.4, NERO)


def maggie(ic, g):
    """La pesca con le ali, la cassetta riempita a metà, il banco sbarrato, l'albero carico con la scala."""
    if g == 0:
        with ic.cosa(0, -2) as s:             # le ali
            for v in (-1, 1):
                s.p([(v * 4, 3), (v * 12, 6), (v * 13, 3.4), (v * 17, 3), (v * 17, -0.4), (v * 20.4, -2), (v * 19.4, -5), (v * 21.4, -9.4), (v * 17, -10.4), (v * 9, -7), (v * 4, -3)], "bianco", b=3, t=0.6)
                s.l(v * 8, 1.4, v * 16, -0.4, 1, MAT["bianco"][1], s=0), s.l(v * 8, -2, v * 18.6, -5, 1, MAT["bianco"][1], s=0)
        with ic.cosa(-1, 0) as s:
            pesca(s, 0, 1, 11, morso=True)
    elif g == 1:
        with ic.cosa(0, -2) as s:             # metà piena, l'altra metà si vede il fondo
            s.r(-15, -7, 30, 9, MAT["mogano"][1], s=0), s.r(-15, -8.4, 30, 2.4, "legno", b=1, t=0.6)
            pesche(s, ((2.4, -1.4), (-11, -8.4), (-3.4, -7.6), (-7, -2.6), (-13, -1)), 4.4)
        with ic.cosa(0, -2) as s:
            cassetta(s, 0, 1, 32, 13), s.r(-6, 4, 12, 6, "carta", b=1), s.p([(-3, 9), (3, 9), (3, 5), (-3, 5)], "arancio", b=2, t=0.4), s.d(-0.5, 5, MAT["verde"][4], 2, 1)
    elif g == 2:
        with ic.cosa(0, -2) as s:             # la tenda, la serranda di assi, il cartello
            for v in (-1, 1):
                s.r(v * 13 - 1.4, -10, 2.8, 24, "legno", b=1, t=1)
            s.r(-12, -6, 24, 12, "mogano", b=1.4), [s.r(-12, -3 + i * 3, 24, 1, MAT["mogano"][0], s=0) for i in range(3)]
            s.r(-15, 5.6, 30, 3, "legno", b=1, t=2), s.r(-13, 8.6, 26, 6, "legno", b=1.4)
            for i in range(6):
                x = -16.4 + i * 5.4
                s.piena([(x + 1.2, -15), (x + 4.6, -15), (x + 5.4, -9), (x + 5, -6.4), (x + 2.7, -5), (x + 0.4, -6.4), (x, -9)], "rosso" if i % 2 == 0 else "bianco", b=1.4, t=0.4)
            s.r(-15.4, -16.4, 31, 2.4, "legno", b=1, t=1.6)
        with ic.cosa(0, 1) as s:
            s.l(-8, -3, 0, -8, 1, "sabbia"), s.l(8, -3, 0, -8, 1, "sabbia"), s.r(-13.4, -4, 27, 9, "carta", b=1), scritta(s, 0.4, 0.6, "CHIUSO", ROSSO)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.e(0, 20, 24, 10, "verde", b=3)
        with ic.cosa(0, -4) as s:             # l'albero
            s.p([(-2.6, 16), (-2, 3), (2, 3), (3, 16)], "mogano", b=1.6, t=0.6), s.nuvola([(-9, -2, 6.4), (-5, -9, 6.6), (4, -10, 7), (10, -3, 6.4), (0, -1, 7.4)], "bosco", b=5, t=1)
            pesche(s, ((-10, -2), (-5, -9), (3, -11), (9, -4), (-2, -3), (4, -2), (12, 2)), 2.8)
        with ic.cosa(-9, 5) as s:             # la scala
            [s.r(-3, y, 6, 1, "sabbia", b=1) for y in (-8, -4, 0, 4)], s.r(-4, -11, 2, 20, "sabbia", b=1), s.r(2, -11, 2, 20, "sabbia", b=1)
        with ic.cosa(8, 7) as s:
            pesche(s, ((-4, -1), (0, -1.6), (4, -1)), 2.6), cassetta(s, 0, 0, 15, 8)


def sunny(ic, g):
    """Le gambe nell'acqua bassa, le tre tavole con la pialla, la torretta del bagnino sommersa, l'onda che non finisce."""
    if g == 0:
        with ic.cosa(9, -4, rot=5) as s:
            tavola(s, 0, -13, 0, 16, 7.4, "giallo")
        with ic.cosa(-3, -3) as s:            # i calzoncini, le ginocchia, e giù
            for v in (-1, 1):
                s.piena([(v * 1.4, -4), (v * 8, -4), (v * 7.4, 3), (v * 6.6, 8), (v * 7, 15), (v * 2.4, 15), (v * 2.4, 8), (v * 1.4, 2)], "pelle", b=2.4), s.curva([(v * 2.8, 5.4), (v * 4.6, 6.4), (v * 6.2, 5.4)], 1, MAT["pelle"][1], s=0)
            s.p([(-9.4, -13), (9.4, -13), (10, -3), (1, -2.4), (0, -6), (-1, -2.4), (-10, -3)], "turchese", b=2), s.r(-9.4, -14, 19, 2.4, "bianco", b=1)
            for x, y in ((-7, -8), (5, -9), (-4, -5), (7, -5)):
                s.d(x, y, CREMA, 2, 2), s.d(x - 1, y, CREMA, 4, 1), s.d(x, y, AMBRA)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 5, 48, 20, c(MARE, 8), s=0), s.r(-24, 5, 48, 1, c(MARE, 13), s=0)
            for x, y, w in ((-15, 8, 7), (-4, 9, 7), (7, 8, 7), (-8, 12, 8), (3, 12, 6)):
                s.r(x, y, w, 1, c(MARE, 12), s=0)
            for x in (-7.6, 1.6):             # sotto si vedono ancora i piedi, sopra il giro di schiuma
                s.r(x - 2, 6, 4.4, 7, MAT["pelle2"][1], s=0), s.r(x - 4.6, 5, 9.6, 1.6, BIANCO, s=0)
    elif g == 1:
        for x, m, r_ in ((-9, "rosso", CREMA), (0, "giallo", ROSSO), (9, "turchese", CREMA)):
            with ic.cosa(x, -4, rot=x * 0.7) as s:
                tavola(s, 0, -15, 0, 15, 8.4, m, r_)
        with ic.cosa(-1, 6) as s:             # la pialla, con il ricciolo che esce
            s.r(-13, 1, 26, 4, "acciaio", b=1.2), s.p([(-13, 1), (-12, -4), (12, -4), (13, 1)], "legno", b=1.6, t=1.4), s.piena([(-10, -4), (-11, -10), (-8, -11), (-5, -7), (-5, -4)], "cuoio", b=1.8, t=1), s.e(9, -6, 2.8, mat="cuoio", b=1.8, t=1)
            s.p([(-1, -4), (2, -11), (4, -10), (3, -4)], "argento", b=1)
        with ic.cosa(7, -5, ombra=False) as s:
            s.curva([(-3, 4), (-1, -1), (4, -3), (7, 1), (4, 4), (2, 1)], 2, "bianco", t=0.6)
    elif g == 2:
        with ic.cosa(-7, -12) as s:
            s.e(0, 0, 5, mat="carta", b=5, t=0.6), s.d(-2, -1, MAT["carta"][2], 2, 2), s.d(1, 1, MAT["carta"][2], 2, 1)
        with ic.cosa(3, 0) as s:              # la torretta: ne resta fuori la metà
            s.l(-6, 5, -5, -2, 2, "legno", t=1), s.l(6, 5, 5, -2, 2, "legno", t=1), s.r(-9, -3, 18, 2.4, "legno", b=1, t=2), s.r(-6.4, -11, 13, 8, "bianco", b=1.4), s.r(-3, -9, 6, 4, c(MARE, 3), s=1)
            s.p([(-9.4, -10.4), (0, -16.4), (9.4, -10.4)], "rosso", b=1.6)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.piena([(-26, 26), (-24, 1), (-15, 2.4), (-7, 0.4), (2, 2.4), (11, 0.4), (24, 2), (26, 26)], c(MARE, 6), s=0), s.curva([(-24, 1), (-15, 2.4), (-7, 0.4), (2, 2.4), (11, 0.4), (24, 2)], 1.4, c(MARE, 13), s=0)
            for x, y, w in ((-13, 5, 6), (-2, 6, 5), (7, 4, 6), (-8, 10, 6), (3, 11, 7)):
                s.r(x, y, w, 1, c(MARE, 11), s=0)
            for x, y, w in ((-9, 4, 4), (-10, 7, 6), (-9, 13, 4)):
                s.r(x, y, w, 1, c(PAGLIA, 13), s=0)
        with ic.cosa(-6, 5, rot=-14) as s:
            s.a(0, 0, 4, 0, 360, 3, "bianco"), [s.metti(s.M_a(0, 0, 4, a, a + 45, 3), "rosso", 1.4, s=0) for a in (20, 110, 200, 290)]
    else:
        with ic.cosa(0, -2) as s:             # il muro d'acqua
            s.piena([(-18, 14), (-17, 2), (-13, -9), (-4, -16), (7, -16), (14, -10), (15, -3), (11, 0), (10, -5), (5, -9), (-1, -7), (-3, 0), (2, 7), (16, 10), (15, 15), (0, 17)], "acqua", b=5)
            for q in ([(-14, 9), (-13, -1), (-8, -9), (-1, -13)], [(-10, 11), (-9, 2), (-5, -6), (1, -10.6)], [(-4, 12), (-5, 6), (-6, 0)]):
                s.curva(q, 1.2, MAT["acqua"][6], s=0)
            s.nuvola([(-2, -16, 2.6), (4, -16.6, 3), (10, -14, 3.2), (14.4, -9.4, 3.2), (15, -4, 2.8), (12, -0.6, 2.4)], "bianco", b=2.4, t=0.4), s.nuvola([(-15, 14, 3), (-9, 15.4, 3), (-2, 15, 3.4), (5, 14.4, 3.2), (11, 13, 3.4), (15.4, 11, 2.4)], "bianco", b=2.4, t=0.4)
        with ic.cosa(3, 3, rot=17) as s:      # e lui, sulla tavola gialla
            tavola(s, 9, 4, -8, 4, 3.4, "giallo", None), s.via([(-3, 3), (-1, 0), (-1, -3)], 2, "pelle2", t=1), s.via([(3, 3), (2, 0), (0, -3)], 2, "pelle2", t=1), s.l(-0.5, -3, 0, -7, 3, "rosso"), s.l(0, -6, 5, -7, 1.6, "pelle2", t=1), s.l(-1, -6, -5, -4.4, 1.6, "pelle2", t=1), s.e(0.4, -10, 2, mat="giallo", b=1.4)


def termos(s, x=0, y=0, mat="verde"):
    """Il termos ammaccato: la base in y, alto 23."""
    s.a(x + 5, y - 9, 3.4, 270, 90, 1.8, "nero", t=1.6), s.r(x - 5, y - 16, 10, 16, mat, b=2.6, rad=1), s.r(x - 5, y - 16, 10, 2, "argento", b=1), s.r(x - 5, y - 2.4, 10, 2.4, "argento", b=1), s.p([(x - 4.4, y - 16), (x - 3.6, y - 22), (x + 3.6, y - 22), (x + 4.4, y - 16)], "argento", b=2), s.r(x - 5, y - 11, 10, 1.4, "rosso", s=0, b=1)


def berretto(s, x=0, y=0):
    """Il berretto da benzinaio: la calotta piatta, la visiera lucida, lo stemma."""
    s.piena([(x - 12, y - 2), (x - 14, y - 7), (x - 7, y - 11), (x + 7, y - 11), (x + 14, y - 7), (x + 12, y - 2)], "blu", b=3), s.p([(x - 11, y - 4), (x + 11, y - 4), (x + 10.4, y + 1), (x - 10.4, y + 1)], "blu", b=1.6, t=-0.6)
    s.r(x - 10.6, y - 0.6, 21.2, 1.2, "oro", b=1, s=0), s.piena([(x - 10.4, y + 0.6), (x + 10.4, y + 0.6), (x + 9, y + 3.6), (x, y + 5.4), (x - 9, y + 3.6)], "nero", b=1.8, t=1), s.p(stellato(x, y - 5.4, 4, 1.8), "oro", b=1)


def pompa(s, mat="rosso"):
    """La pompa di benzina con il globo: la base in y = 15, alta 32."""
    s.r(-8, 12.4, 16, 3, "acciaio", b=1), s.r(-6.6, -9, 13.2, 22, mat, b=2.4, rad=1), s.r(-4.6, -6.4, 9.2, 6.4, "bianco", b=1), s.r(-3.4, -5, 7, 1, NERO, s=0), s.r(-3.4, -3, 5, 1, NERO, s=0), s.r(-4.4, 2.6, 8.8, 6, mat, b=1, t=1)
    s.e(0, -12.6, 4.6, mat="carta", b=4, t=0.6), s.p([(-0.6, -16), (-2.4, -12), (0, -12), (-0.8, -9.4), (2.4, -13.4), (0.4, -13.4), (1.6, -16)], ROSSO, s=0)
    s.curva([(6.6, -4), (11, -3), (11.4, 5), (10, 10), (7, 9)], 2, "nero", t=1.4), s.r(6, -6, 3, 5, "argento", b=1)


def brandina(s, coperta="rosso"):
    """La brandina con la coperta a righe e il cuscino: i piedi in y = 6, lunga 32."""
    for x in (-10, 10):
        s.l(x - 4, 6, x + 4, -1, 2, "legno", t=0.4), s.l(x + 4, 6, x - 4, -1, 2, "legno", t=1.4)
    s.r(-16, -3, 32, 2.6, "legno", b=1, t=1.6), s.piena([(-15, -3), (-15, -8), (-10, -9), (-7, -6), (-7, -3)], "bianco", b=2), s.piena([(-8, -2), (-8, -7), (0, -8.4), (10, -7.4), (15.4, -5), (15.4, 1), (4, 0.4), (-8, 1)], coperta, b=2.6)
    for x, m in ((-4, "giallo"), (2, "turchese"), (8, "giallo")):
        s.metti(s.M_r(x, -9, 2.4, 11), m, 1, s=0, t=0.6, su=True)


def stubby(ic, g):
    """Un occhio solo aperto sotto il berretto, la pompa e l'oliatore, la brandina sotto la luna, il furgone con le chiavi."""
    if g == 0:
        with ic.cosa(-1, -1) as s:
            s.piena([(-10, -6), (10, -6), (11.4, 3), (8.4, 11), (0, 14), (-8.4, 11), (-11.4, 3)], "pelle", b=5)
            s.metti(s.M_p(morbida([(-10.6, 5), (-5, 7), (0, 5.4), (5, 7), (10.6, 5), (8, 11), (0, 14), (-8, 11)], True)), "sabbia", 3, s=0, t=-1.4)
            s.e(0, 4, 2.8, 2.4, "rosata", b=2, t=-1), s.via([(-3.4, 9.4), (0, 10), (4, 8.6)], 1.2, NERO, s=0)
            s.via([(-8, 0.4), (-5.4, 1.8), (-3, 0.4)], 1.6, NERO, s=0)                    # quello che dorme ancora
            s.e(5, 1, 3, 2.6, BIANCO, s=1), s.d(4.4, 0.4, NERO, 2, 2)                     # quello sveglio
        with ic.cosa(-1, -9, rot=-7) as s:
            berretto(s)
        with ic.cosa(13, 8, rot=16) as s:     # il campanello
            s.piena([(-5.4, 4), (-4, 1), (-3.4, -4), (0, -6), (3.4, -4), (4, 1), (5.4, 4)], "oro", b=2.4), s.e(0, 5.4, 1.6, mat="ottone", b=1), s.e(0, -7, 1.4, mat="oro", b=1)
        with ic.cosa(ombra=False) as s:
            s.l(18.4, -1, 20, -4, 1.6, "giallo"), s.l(20, 5, 22, 4, 1.6, "giallo")
    elif g == 1:
        with ic.cosa(-5, -2) as s:
            pompa(s)
        with ic.cosa(8, 7) as s:              # l'oliatore dal becco lungo
            s.l(1, -4, 9, -15, 1.6, "ottone"), s.p([(-5.4, 6), (-4.6, 0), (-1, -5), (2, -5), (4, 0), (5, 6)], "ottone", b=2.6), s.a(-5, 0, 4, 90, 280, 1.6, "ottone"), s.r(-6, 5, 12, 2, "ottone", b=1)
        with ic.cosa(17, -4, ombra=False) as s:
            s.piena([(0, -4), (2, 0), (0, 2.4), (-2, 0)], "ottone", b=1.4)
    elif g == 2:
        with ic.cosa(-7, -11) as s:           # la mezzaluna
            s.metti(s.M_e(0, 0, 6) & ~s.M_e(3, -1.6, 5.2), "giallo", 2, t=0.6)
        for x, y in ((3, -16), (10, -12), (-14, -4), (1, -9)):
            ic.pixel(x, y, BIANCO)
        with ic.cosa(-1, 7) as s:
            brandina(s)
        with ic.cosa(9, 2, 0.72) as s:
            termos(s)
        with ic.cosa(ombra=False) as s:
            s.t(-7, -3.4, "Z", ACQUA), s.t(-2, -8, "Z", ACQUA)
    else:
        with ic.cosa(0, -2) as s:             # il furgone da dietro, le ante spalancate, e dentro la branda
            for v in (-1, 1):
                s.r(v * 9 - 2.4, 9, 5, 6, "gomma", b=1.2)
            s.piena([(-11.4, 11), (-11.4, -11), (-8, -16), (8, -16), (11.4, -11), (11.4, 11)], "osso", b=2.4), s.r(-8.4, -12, 16.8, 21, NERO, s=0)
            s.r(-8.4, 3, 16.8, 2.4, "legno", b=1, t=1), s.piena([(-8, 3), (-8, -3), (-2, -4), (-2, 3)], "bianco", b=2), s.piena([(-3, 3), (-3, -4), (4, -5), (8.2, -3), (8.2, 3)], "rosso", b=2.4), s.r(1, -5, 2, 8, "giallo", s=0, b=1), s.r(5, -5, 2, 8, "turchese", s=0, b=1)
            s.e(0, -9.6, 1.8, mat="giallo", b=1.6, t=1), s.r(-11.6, 9, 23.2, 2.6, "argento", b=1)
            for v in (-1, 1):
                s.p([(v * 10, -13), (v * 17.4, -10.4), (v * 17.4, 11), (v * 10, 9.4)], "osso", b=1.6, t=0.6 if v < 0 else -0.6), s.p([(v * 11.8, -9.6), (v * 15.8, -8), (v * 15.8, -1.4), (v * 11.8, -2)], "vetro", b=1), s.d(v * 11.6 - 1, 3, "argento", 2, 1)
        with ic.cosa(4, 8, rot=24) as s:      # e le chiavi sono queste
            s.a(0, -6, 3.4, 0, 360, 2.4, "oro"), s.r(-1.2, -3, 2.6, 11, "oro", b=1), s.r(1, 3, 3, 1.8, "oro", b=1), s.r(1, 6, 3, 1.8, "oro", b=1)

def lente(s, x=0, y=0, q=8):
    """La lente da orologiaio, d'ottone, con il vetro azzurro."""
    s.e(x, y, q, mat="ottone", b=2), s.e(x, y, q - 2.4, mat="acqua", b=3, t=1.4), s.a(x, y, q - 4, 190, 255, 1.2, BIANCO, s=0)


def cartellino_(s, col="giallo"):
    """Il cartellino con il foro in alto: 14 × 20, centrato."""
    s.p([(-4, -11), (4, -11), (7, -7), (7, 9), (-7, 9), (-7, -7)], col, b=1.4, t=0.6), s.e(0, -7.4, 1.6, mat="rosso", b=1), s.d(-0.5, -8, NERO)


def tromba(s, mat="oro"):
    """La tromba, la campana a destra: larga 36."""
    s.a(-7, 0.4, 4.4, 90, 270, 2, mat), s.l(-7, -4, 8, -4, 2.2, mat), s.l(-7, 4.6, 6, 4.6, 2.2, mat), s.a(6, 0.4, 4.4, 270, 90, 2, mat), s.l(-18, -4, -7, -4, 1.8, mat), s.r(-19.4, -6, 2.4, 4.4, "argento", b=1)
    s.p([(6, -5.2), (11, -6.6), (15, -10.4), (16.6, -10.4), (16.6, 2.6), (15, 2.6), (11, -1.4), (6, -2.8)], mat, b=2.4)
    for x in (-4.4, -0.6, 3.2):
        s.r(x - 1.4, -7, 3, 13, mat, b=1.2, t=-0.4), s.r(x - 0.8, -10, 1.8, 3.4, "argento", b=1), s.r(x - 1.4, -11, 3, 1.6, "bianco", b=1)


def tre_palle(s, storte=0):
    """Le tre palle del banco dei pegni, appese al braccio di ferro."""
    s.r(-14, -14, 28, 2.4, "ferro", b=1, t=1), s.e(-14.6, -12.8, 2.2, mat="ferro", b=1.4, t=1), s.e(14.6, -12.8, 2.2, mat="ferro", b=1.4, t=1)
    for x, y, d in ((-9, -2, -2), (9, -2, 1), (0, 5, -1)):
        s.l(x, -12, x + d * storte, y - 5, 1.2, "ferro", t=2), s.e(x + d * storte, y, 6, mat="oro", b=6, t=0.2)
        s.e(x + d * storte - 2.2, y - 2.4, 1.2, mat=BIANCO, s=0)


def sol(ic, g):
    """La lente sul primo cartellino, la tromba mai riscattata, le tre palle, e il banco che non sta fermo."""
    if g == 0:
        with ic.cosa(4, -4) as s:
            s.curva([(0, -7), (3, -13), (8, -13), (10, -8)], 1.4, "bianco"), cartellino_(s), s.r(-4, -3.4, 9, 1, NERO, s=0), s.r(-1, 5.4, 6, 1, NERO, s=0), s.r(0, 7, 5, 1, NERO, s=0), s.t(3, 1, "1", c(LUCI, 1))
        with ic.cosa(-5, 4) as s:
            s.l(-5, 5, -10, 10, 3.6, "mogano", t=0.6), lente(s, 0, 0, 8.4), s.t(0.6, 0.6, "1", NERO, 2)
    elif g == 1:
        with ic.cosa(1, -7) as s:
            tromba(s)
        with ic.cosa(4, 7) as s:              # i giorni rimasti
            s.curva([(0, -6), (-4, -9), (-6, -14)], 1.2, "bianco"), cartellino_(s, "carta"), s.t(0.5, 1.6, "0", ROSSO, 2)
    elif g == 2:
        with ic.cosa(0, -1, 0.94) as s:
            tre_palle(s)
        luccica(ic, 12, -8, 1), luccica(ic, -4, 9, 1)
    else:
        with ic.cosa(1, -5, 0.76, rot=8) as s:
            tre_palle(s, 3)
        with ic.cosa(0, 6, rot=-5) as s:      # il banco: il piano, i pannelli, la crepa
            s.r(-14, 0, 28, 10, "mogano", b=1.6, t=0.8), [s.r(x, 2, 7, 6, "mogano", b=1, t=1.6) for x in (-12, -3.4, 5.2)], s.r(-16, -3, 32, 3.6, "legno", b=1.2, t=2), s.via([(2, -3), (0.4, 1), (3, 3), (1, 6), (3, 10)], 1.4, NERO, s=0)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.l(v * 17, 0, v * 20, -3, 1.6, "giallo"), s.l(v * 17.6, 5, v * 21, 5, 1.6, "giallo")
        with ic.cosa(-12, 0) as s:            # salta anche la cassa
            moneta(s, 0, 0, 2.4, "argento")

def tazza_te(s, mat="bianco", orlo="blu"):
    """La tazza da tè, bassa e larga, col piattino: il piattino è in y = 9."""
    s.e(0, 9, 15, 3, mat, b=1.4), s.e(0, 8.4, 9, 1.4, MAT[mat][2], s=0), s.a(11.4, -1, 4, 250, 110, 2.2, mat), s.piena([(-12, -6), (12, -6), (10.6, 2), (6, 7.4), (3, 9), (-3, 9), (-6, 7.4), (-10.6, 2)], mat, b=4, t=0.4)
    s.e(0, -6, 12, 3, mat, b=1, t=1), s.r(-11, -2, 22, 1.6, orlo, b=1, s=0, t=1), s.e(0, -5.8, 10, 2, "cuoio", b=1, s=0, t=0.4)


def telescopio(s, mat="ottone"):
    """Il cannocchiale sul treppiede: la bocca guarda in alto a destra, i piedi in y = 15."""
    for x in (-9, 0, 8):
        s.l(-1, 2, x, 15, 2, "legno", t=1)
    s.e(-1, 1, 2.6, mat="ferro", b=1.6, t=1)


def nigel(ic, g):
    """Il Sole morsicato, il planetario d'ottone, la tazza con i ghiaccioli, il cannocchiale e la stella che lo acceca."""
    if g == 0:
        ic.alone(0, -3, 17, 2)
        with ic.cosa(ombra=False) as s:
            for i in range(12):
                s.l(*giro(-1, -2, 12.4, i * 30), *giro(-1, -2, 15.6 if i % 2 else 14, i * 30), 1.6, "giallo")
        with ic.cosa(-1, -2) as s:
            s.e(0, 0, 11.4, mat="giallo", b=9, t=0.4)
        with ic.cosa(5, -6) as s:
            s.e(0, 0, 9.4, mat="notte", b=7, t=-0.4)
            for x, y, q in ((-3, -3, 1.6), (2, 1, 2), (-2, 4, 1.2)):
                s.e(x, y, q, mat=c(MARE, 2), s=0)
        for x, y in ((-13, -13), (13, 7), (14, -14), (-14, 8)):
            ic.pixel(x, y, BIANCO)
    elif g == 1:
        with ic.cosa(0, -3) as s:
            s.piena([(-7, 16), (-3, 12.4), (3, 12.4), (7, 16)], "mogano", b=2, t=0.6), s.r(-1, 2, 2.2, 11, "ottone", b=1)
            s.metti(s.M_e(0, -1, 16, 7) & ~s.M_e(0, -1, 14, 5.2), "ottone", 1), s.metti(s.M_e(0, -1, 9, 3.8) & ~s.M_e(0, -1, 7.4, 2.4), "ottone", 1)
            s.e(0, -3, 4.6, mat="oro", b=4, t=0.6)
            s.e(-13, 2, 3.2, mat="acqua", b=3), s.e(9.6, -6, 2.4, mat="rosso", b=2.4), s.e(7, 3, 2, mat="sabbia", b=2)
            s.metti(s.M_e(-13, 2, 5.4, 1.4) & ~s.M_e(-13, 2, 3.2), "carta", 1)
        for x, y in ((-10, -14), (3, -15), (12, -13), (-14, -7)):
            ic.pixel(x, y, BIANCO)
    elif g == 2:
        with ic.cosa(-1, -1) as s:
            tazza_te(s)
            s.r(-7, -12, 8, 7, "acqua", b=1.6, t=1.4), s.d(-5, -10, BIANCO, 3, 1), s.d(-5, -9, BIANCO, 1, 2), s.r(2, -9.4, 6, 4, "acqua", b=1.4, t=1.4), s.d(3, -8, BIANCO, 2, 1)
            for x, l in ((-9.4, 9), (-5, 6), (0.6, 10), (5, 6), (9, 8)):               # i ghiaccioli dall'orlo
                s.p([(x - 2, -4), (x + 2, -4), (x + 0.4, -4 + l), (x - 0.4, -4 + l)], "acqua", b=1.2, t=2)
        for x, y in ((-13, -11), (13, -10), (-1, -17), (12, -3)):
            for u, v in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                ic.pixel(x + u, y + v, BIANCO if u or v else ACQUA)
    else:
        ic.alone(8, -11, 11, 2)
        with ic.cosa(-3, 0) as s:
            telescopio(s)
        with ic.cosa(-3, 1, rot=-42) as s:
            s.r(-13, -2, 6, 4, "nero", b=1.4, t=1), s.r(-8, -3, 9, 6, "ottone", b=2.4), s.r(0, -4, 11, 8, "ottone", b=3, t=0.4), s.r(10, -5, 3.4, 10, "ottone", b=1.4, t=1), s.r(-1, -3.8, 1.6, 7.6, "ottone", b=1, t=1.4)
        with ic.cosa(9, -11, ombra=False) as s:
            s.p(stellato(0, 0, 8, 2.2, 4), "acqua", b=1.6, t=2), s.p(stellato(0, 0, 4.6, 2, 4, -45), "acqua", b=1.6, t=2), s.e(0, 0, 2.2, mat=BIANCO, s=0)
        for x, y in ((-12, -13), (-5, -16), (-14, -4)):
            ic.pixel(x, y, BIANCO)


def lavagna(s, w=30, h=22):
    s.r(-w / 2, -h / 2, w, h, "legno", b=1.4, t=0.6), s.r(-w / 2 + 2, -h / 2 + 2, w - 4, h - 4, MAT["petrolio"][1], s=0), s.metti(s.M_r(-w / 2 + 2, -h / 2 + 2, w - 4, h - 4) & (abs(s.U + s.V + 6) < 3), MAT["petrolio"][2], s=0)


def eugene(ic, g):
    """Il compito col sei, il regolo e il sette meno, la lavagna con i vettori, la cattedra con la mela."""
    if g == 0:
        with ic.cosa(-2, -3, rot=-6) as s:
            s.r(-11, -14, 22, 28, "bianco", b=1.2, t=0.8), s.r(-7.6, -14, 1, 28, c(LUCI, 5), s=0)
            for y in (-10, -7, 8, 11):
                s.r(-5.6, y, 14, 1, c(MARE, 12), s=0)
            s.a(1.4, 0.4, 7, 0, 360, 1.8, ROSSO, s=0), s.t(1.8, 0.4, "6", ROSSO, 2)
        with ic.cosa(8, 9, rot=52) as s:
            matita(s, "rosso", 12)
    elif g == 1:
        with ic.cosa(0, -10) as s:
            regolo(s, -17, 17, -6)
        with ic.cosa(1, 4) as s:
            s.e(0, 0, 9.4, mat="bianco", b=1.4, t=0.6), s.a(0, 0, 8.2, 0, 360, 1.6, ROSSO, s=0), s.t(-1.6, 0.4, "7", ROSSO, 2), s.r(2.6, 0, 4, 2, ROSSO, s=0)
    elif g == 2:
        with ic.cosa(0, -5) as s:             # il piano inclinato, il peso, le forze
            lavagna(s, 32, 24)
            s.via([(-12, 7.6), (12, 7.6), (12, -4.4), (-12, 7.6)], 1.2, BIANCO, s=0), s.a(3, -4, 3.6, 0, 360, 1.4, BIANCO, s=0)
            s.l(3, -4, 3, 4, 1.4, ROSSO, s=0), s.p([(0, 3), (6.4, 3), (3.2, 7)], ROSSO, s=0), s.l(2, -3.6, -4, -0.4, 1.4, AMBRA, s=0), s.p([(-2, -4), (-4.6, 2.4), (-8.4, 1.6)], AMBRA, s=0)
            s.t(-8.4, -5.4, "10", CREMA)
        with ic.cosa(6, 10, rot=-28) as s:    # il gesso, e la sua polvere
            s.r(-7, -2, 14, 4.4, "bianco", b=2, t=0.6), s.e(-7, 0.2, 1.4, 2.2, "bianco", b=1, t=1)
        for x, y in ((-6, 9), (-9, 11), (-4, 12), (-7, 13), (-11, 9)):
            ic.pixel(x, y, BIANCO)
    else:
        with ic.cosa(0, -9, 0.9) as s:
            lavagna(s, 32, 17), s.t(-9, -1, "F", BIANCO), s.d(-6.4, -2, BIANCO, 3, 1), s.d(-6.4, 0.4, BIANCO, 3, 1), s.t(3, -1, "MA", BIANCO)
        with ic.cosa(0, 5) as s:
            s.r(-13, 1, 26, 12, "cuoio", b=1.6), s.r(-10.6, 3, 6.6, 8, "cuoio", b=1, t=1), s.r(4, 3, 6.6, 8, "cuoio", b=1, t=1), s.r(-3, 3, 6, 10, NERO, s=0), s.r(-15.4, -2, 31, 3.4, "cuoio", b=1.2, t=1.6), s.d(-8, 6, "ottone", 2, 1), s.d(6.6, 6, "ottone", 2, 1)
        with ic.cosa(-8, -1) as s:            # i libri e la mela
            s.r(-5, 1.4, 11, 2.6, "blu", b=1), s.r(-4, -1.4, 9, 2.8, "verde", b=1)
        with ic.cosa(8, -1, 0.86) as s:
            s.metti(s.M_e(-1.6, 0, 3.6, 4.4) | s.M_e(1.6, 0, 3.6, 4.4), "rosso", 3, t=0.4), s.l(0, -3, 1, -6, 1.2, "legno"), s.e(3, -6, 2, 1.2, "verde", b=1), s.d(-3, -2, BIANCO)


# ==================================================================================================== CHEVROLET 3100 1953

def sveglia(s, x=0, y=0, q=9, ore=-90, minuti=-90):
    """La sveglia con le due campanelle; le lancette in gradi, zero a destra."""
    s.l(x - q * 0.6, y + q * 0.7, x - q * 0.9, y + q * 1.25, 2, "ottone"), s.l(x + q * 0.6, y + q * 0.7, x + q * 0.9, y + q * 1.25, 2, "ottone")
    for v in (-1, 1):
        s.e(x + v * q * 0.62, y - q * 0.98, q * 0.42, mat="oro", b=2)
    s.l(x, y - q * 0.9, x, y - q * 1.36, 1.6, "ferro", t=1), s.e(x, y, q, mat="rosso", b=1.6), s.e(x, y, q - 2, mat="bianco", b=1, t=0.8)
    for a in (0, 90, 180, 270):
        u, v = giro(x, y, q - 3.2, a)
        s.d(u - 0.5, v - 0.5, NERO)
    s.l(x, y, *giro(x, y, q * 0.42, ore), 1.6, NERO, s=0), s.l(x, y, *giro(x, y, q * 0.62, minuti), 1.2, ROSSO, s=0)


def pickup_quarto(ic, g):
    """La sveglia che non è ancora sulle otto, la pesca aperta con la rugiada, il mercato, la primizia sotto la campana di vetro."""
    if g == 0:
        sole(ic, 9, 8, 9)
        terra(ic, 11)
        with ic.cosa(-9, -7, 0.94) as s:
            sveglia(s, 0, 0, 8, 128, -108)
        with ic.cosa(1, 15, 0.86) as s:
            pickup(s, carico=True)
    elif g == 1:
        with ic.cosa(-7, 1) as s:
            pesca(s, 0, 0, 10.4)
        with ic.cosa(9, 4, rot=8) as s:       # l'altra metà, col nocciolo
            s.piena([(0, -9), (6, -9.4), (9, -3), (7.6, 5), (0, 9), (-7.6, 5), (-9, -3), (-6, -9.4)], "rosso", b=2, t=0.8), s.piena([(0, -7), (5, -7.4), (7.4, -2.6), (6, 4), (0, 7.4), (-6, 4), (-7.4, -2.6), (-5, -7.4)], "giallo", b=3, s=0, t=0.8)
            s.e(0, -0.6, 3.8, 4.6, "arancio", b=1, s=0, t=-0.6), s.e(0, -0.6, 2.8, 3.6, "mogano", b=2.4), s.d(-1, -2, MAT["mogano"][6], 1, 2)
        for x, y, q in ((-13, 3, 2), (-4, 8, 1.7), (-15, -9, 2), (15, -10, 2)):
            with ic.cosa(x, y, ombra=False) as s:
                s.piena([(0, -q * 1.7), (q, 0), (0, q), (-q, 0)], "acqua", b=1.6, t=1.6)
    elif g == 2:
        terra(ic, 12)
        with ic.cosa(0, -3) as s:             # la tettoia, l'insegna, le due colonne
            for v in (-1, 1):
                s.r(v * 16 - 1.6, -6, 3.2, 22, "sabbia", b=1.2), s.r(v * 16 - 2.6, 13, 5.2, 3, "sabbia", b=1)
            s.p([(-20, -5), (-16, -9), (16, -9), (20, -5)], "rosso", b=1.4), s.r(-20, -5.4, 40, 2.4, "rosso", b=1, t=1), s.r(-15, -15, 30, 8, "carta", b=1), scritta(s, 0.4, -10.6, "OAKLAND", c(LUCI, 1))
        with ic.cosa(0, 15, 0.8) as s:
            pickup(s, carico=True)
    else:
        with ic.cosa(0, 9) as s:              # il cuscino con i fiocchi
            s.r(-15, 4, 30, 3.4, "ottone", b=1.4), s.piena([(-13, 4), (-15, 0), (-12, -3), (0, -2), (12, -3), (15, 0), (13, 4), (0, 5)], "viola", b=3, t=1.4), s.e(-14.4, 3, 1.6, mat="oro", b=1), s.e(14.4, 3, 1.6, mat="oro", b=1)
        with ic.cosa(0, 1) as s:
            pesca(s, 0, -1, 7.4, mat="giallo")
        with ic.cosa(ombra=False, filo=False) as s:      # la campana: solo il bordo e i riflessi
            q = [(-12, 9), (-12, -6), (-8, -13), (0, -15.4), (8, -13), (12, -6), (12, 9)]
            s.curva(q, 1.4, c(MARE, 12), s=0), s.curva([(-9.4, 4), (-9.4, -5), (-6.4, -10.4)], 1.4, BIANCO, s=0), s.l(9.4, 0, 9.4, 5, 1, c(MARE, 13), s=0)
        with ic.cosa(0, -16) as s:
            s.e(0, 0, 2, mat="ottone", b=1.6)
        luccica(ic, 14, -10, 2), luccica(ic, -15, -5, 1)


def maiale(s, mat="rosa"):
    """Il maiale: il corpo di profilo, il muso girato verso chi guarda, e non è contento. Zoccoli in y = 0, lungo 24."""
    for x in (-5, 0, 6, 10):
        s.r(x - 1.6, -5, 3.4, 5, mat, b=1.2, t=-0.4), s.d(x - 1.4, -1, MAT["mogano"][1], 2, 1)
    s.a(14, -11, 2, 90, 380, 1.4, mat), s.piena([(-6, -13), (2, -15), (9, -14.4), (13, -11), (13, -6), (8, -3), (-4, -3), (-8, -6)], mat, b=5, t=0.6)
    for v in (-1, 1):
        s.p([(-6 + v * 2, -16), (-6 + v * 7, -18.4), (-6 + v * 6.4, -12.4)], mat, b=1.4, t=-0.4)
    s.e(-6, -10.6, 6.6, 6.2, mat, b=4, t=1), s.e(-6, -8.6, 3.6, 2.6, "rosata", b=1.6, t=0.4)
    s.d(-7.6, -9, MAT["granata"][1], 1, 2), s.d(-4.8, -9, MAT["granata"][1], 1, 2), s.d(-10, -13.6, NERO, 2, 2), s.d(-3.6, -13.6, NERO, 2, 2)


def rosetta(s, x, y, q=5, mat="blu", numero=None):
    """La coccarda di una fiera, con le due code."""
    s.p([(x - q * 0.7, y), (x, y), (x - q * 0.2, y + q * 2), (x - q * 0.8, y + q * 1.6), (x - q * 1.1, y + q * 2)], mat, b=1.2, t=-0.6), s.p([(x + q * 0.7, y), (x, y), (x + q * 0.2, y + q * 2), (x + q * 0.8, y + q * 1.6), (x + q * 1.1, y + q * 2)], mat, b=1.2, t=-0.6)
    s.p(stellato(x, y, q, q * 0.8, 10), mat, b=1.6, t=0.6), s.e(x, y, q * 0.6, mat="oro" if numero is None else "carta", b=1.4)
    if numero:
        s.t(x + 0.4, y + 0.4, numero, NERO)


def pickup_stile(ic, g):
    """Il getto della canna, la porta dipinta a mano, la ruota della fiera, e il podio con il maiale offeso."""
    if g == 0:
        suolo(ic, 12, c(VERDE, 6), c(VERDE, 10))
        with ic.cosa(1, 15, 0.9) as s:
            pickup(s, tetto="bianco")
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for q in ([(-9, -11), (-2, -13), (4, -9), (7, -3)], [(-9, -10), (-3, -10), (0, -6), (0, -4)], [(-9, -10), (-6, -8), (-6, -2), (-7, 2)]):
                s.curva(q, 1.6, c(MARE, 12), s=0)
            for x, y in ((9, -6), (11, -2), (5, -13), (14, 0), (-11, 1), (3, -6)):
                s.d(x, y, BIANCO, 1, 2)
        with ic.cosa(-14, -10) as s:          # la lancia e il tubo verde
            s.curva([(-6, 12), (-7, 5), (-3, 1), (0, 0)], 2.6, "verde", t=1), s.p([(-1, -2), (5, -1.4), (5, 1.4), (-1, 2)], "ottone", b=1.2, t=1)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-13, 14, 2.6), (-8, 15, 2.8), (6, 15, 2.6), (12, 14.4, 2.8), (17, 13, 2)], "bianco", b=2, t=0.4)
    elif g == 1:
        with ic.cosa(-1, 0) as s:             # la porta: il vetro sopra, la maniglia, la lamiera
            s.piena([(-15, 15), (-15, -3), (-13, -11), (-8, -15), (8, -15), (12, -10), (14, -3), (14, 15)], "verde", b=2.4), s.piena([(-12, -4.4), (-10.4, -10), (-7, -12.4), (7, -12.4), (10, -8), (11, -4.4)], "vetro", b=1.4), s.l(-6, -6, -1, -11, 1.4, MAT["vetro"][6], s=0)
            s.r(-14, -2, 5, 1.6, "argento", b=1), s.r(-13, 1, 26, 12, "carta", b=1), scritta(s, 0.4, 5, "PESCHE", c(LUCI, 1)), s.r(-11, 9.4, 15, 1, c(VERDE, 5), s=0)
        with ic.cosa(6, 10.4, rot=82) as s:      # il pennello sta ancora tirando la riga
            s.r(-1.2, -15, 2.6, 9, "legno", b=1, t=1.4), s.r(-1.8, -7, 3.6, 3.6, "argento", b=1), s.p([(-1.8, -3.4), (1.8, -3.4), (0, 2)], "bosco", b=1)
    elif g == 2:
        with ic.cosa(-3, -3) as s:            # la ruota panoramica
            s.l(0, 0, -8, 17, 1.8, "acciaio"), s.l(0, 0, 8, 17, 1.8, "acciaio")
            for i in range(4):
                s.l(*giro(0, 0, 12, i * 45), *giro(0, 0, 12, i * 45 + 180), 1, "argento", s=0)
            s.a(0, 0, 12, 0, 360, 1.6, "argento"), s.e(0, 0, 2, mat="oro", b=1.4)
            for i in range(8):
                x, y = giro(0, 0, 12, i * 45)
                s.r(x - 1.8, y - 0.6, 3.8, 3.4, ("rosso", "giallo", "turchese", "rosa")[i % 4], b=1.2, t=0.6)
        with ic.cosa(13, -8) as s:            # e il tendone
            s.l(0, -4, 0, -8, 1, "legno"), s.p([(0, -8), (5, -6.6), (0, -5)], "rosso", b=1), s.p([(-6, 3), (0, -4), (6, 3)], "rosso", b=1.4), s.p([(-2, 3), (0, -4), (2, 3)], "bianco", b=1, s=0), s.r(-5.4, 3, 11, 8, "bianco", b=1.4), s.r(-1.6, 4, 3.4, 7, "rosso", b=1)
        with ic.cosa(1, 15.4, 0.8) as s:
            pickup(s, "granata")
    else:
        with ic.cosa(0, 0) as s:              # il podio
            s.r(-19, 1, 20, 15, "bianco", b=1.4), s.r(1, 6, 18, 10, "bianco", b=1.4, t=-0.8), s.t(-4, 8.6, "1", ROSSO, 2), s.t(10.6, 11.4, "2", c(MARE, 5))
        with ic.cosa(-8, 1, 0.56) as s:
            pickup(s)
        with ic.cosa(8.6, 6, 0.78) as s:
            maiale(s)
        with ic.cosa(-13, 7) as s:
            rosetta(s, 0, 0, 3.6, "blu")

def pickup_pesche(ic):
    """Il cassone colmo lungo la costa, e nemmeno un'ammaccatura."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -3, 48, 8, c(MARE, 6), s=0), s.r(-24, -3, 48, 1, c(MARE, 11), s=0), s.r(-24, 5, 48, 24, c(ASFALTO, 4), s=0), s.r(-24, 5, 48, 1.4, c(NEUTRO, 12), s=0)
        for x, y, w in ((-13, 0, 6), (-2, 1, 6), (9, -1, 6), (4, 3, 5)):
            s.r(x, y, w, 1, c(MARE, 11), s=0)
        s.e(-7, -9, 4.4, mat=c(PAGLIA, 14), s=0)
        for x in (-12, -2, 8):
            s.r(x, 14, 5, 1, AMBRA, s=0)
    with ic.cosa(ombra=False) as s:
        palma(s, 13, 5, 18, -2)
    with ic.cosa(0, 12, 0.92) as s:
        pesche(s, ((-14, -21), (-9, -20.4)), 3), pickup(s, carico=True)


def pickup_banco(ic):
    """La puleggia grande della trebbia, quella piccola del motore, la cinghia di cuoio, le spighe."""
    with ic.cosa(0, -4) as s:
        s.metti((s.M_p([(-7.4, -12.6), (12, -2.4), (12, 6.4), (-7.4, 12.6)]) | s.M_e(-6, 0, 12.8) | s.M_e(11.4, 2, 5.6)), "cuoio", 1.6, t=0.6)
        s.metti((s.M_p([(-7, -10.6), (11.4, -0.4), (11.4, 4.4), (-7, 10.6)]) | s.M_e(-6, 0, 10.8) | s.M_e(11.4, 2, 3.6)), NERO, s=0)
        s.a(-6, 0, 9.4, 0, 360, 2.4, "rosso", t=0.6)
        for i in range(6):
            s.l(-6, 0, *giro(-6, 0, 8.6, i * 60 + 12), 2, "rosso", s=0)
        s.e(-6, 0, 3, mat="argento", b=2), s.d(-6.5, -0.5, NERO), s.e(11.4, 2, 3.4, mat="argento", b=1.6), s.d(11, 1.6, NERO)
        for x, y in ((3, -7.4), (4, 9)):      # la giunta della cinghia
            s.d(x, y, CREMA, 2, 1)
    with ic.cosa(-3, 13, rot=80) as s:        # una spiga matura
        s.l(0, 13, 0, -4, 1.6, "giallo"), s.piena([(0, 9), (3, 6), (4, 1), (1, 4)], "oro", b=1.2, t=-0.4)
        for i in range(4):
            for v in (-1, 1):
                s.e(v * 2.4, -3 - i * 3.6, 2, 2.6, "oro", b=2)
        s.e(0, -17.6, 1.8, 2.6, "oro", b=2)

def pickup_affare(ic):
    """Il cavallo sta già nel cassone, e il cartello non c'è più niente da discutere."""
    with ic.cosa(-8, 1, 0.86, flip=True) as s:          # la testa sopra la sponda
        s.piena([(-7, 8), (-7, -1), (-4, -8), (1, -12), (5, -11), (12, -4), (13, -0.6), (10, 1.6), (6, -0.6), (3, 0), (2, 8)], "cuoio", b=4), s.p([(0, -11), (0.6, -16), (3.6, -11.4)], "cuoio", b=1.4), s.piena([(2, -13), (-3, -10), (-7, -4), (-9, 4), (-5, 4), (-4, -3), (-1, -8)], "nero", b=2, t=0.8)
        s.d(4, -7, NERO, 2, 2), s.d(4, -7, BIANCO), s.d(11, -2, NERO, 1, 1), s.l(8, -8, 7, 0, 1.2, "rosso", s=0)
    with ic.cosa(1, 15, 0.92) as s:
        pickup(s, "blu", None)
    with ic.cosa(0, -17) as s:
        s.r(-15, -4, 30, 8.4, "rosso", b=1.2, t=0.4), scritta(s, 0.4, 0.4, "VENDUTO", CREMA)


# ==================================================================================================== FORD WOODIE 1948

def woodie_costa(ic, g):
    """I fari accesi prima dell'alba, la stella marina all'asciutto, la carta della costa con i due spilli, il 32 di agosto."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 3, 48, 8, c(MARE, 3), s=0), s.r(-24, 1, 48, 2, c(CIELO, 6), s=0), s.r(-24, 2, 48, 1, c(CIELO, 9), s=0), s.r(-24, 11, 48, 14, c(ASFALTO, 3), s=0), s.r(-24, 11, 48, 1, c(ASFALTO, 7), s=0)
            s.p([(12, 6), (24, 2), (24, 14), (12, 9)], c(PAGLIA, 12), s=0)
        with ic.cosa(12, -10) as s:
            s.metti(s.M_e(0, 0, 4.4) & ~s.M_e(2.4, -1, 3.8), "carta", 1.6, t=1)
        with ic.cosa(-3, 15, 0.82) as s:
            woodie(s)
        for x, y in ((-15, -12), (-8, -14), (3, -13), (-12, -7), (6, -7)):
            ic.pixel(x, y, BIANCO)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -8, 48, 6, c(MARE, 7), s=0), s.r(-24, -8, 48, 1, c(MARE, 12), s=0), s.piena([(-26, 26), (-24, -1), (-10, -3), (4, -1), (24, -4), (26, 26)], c(PAGLIA, 9), s=0), s.curva([(-24, -1), (-10, -3), (4, -1), (24, -4)], 1.6, BIANCO, s=0)
            for x, y, w in ((-16, 3, 9), (4, 3, 8), (-2, 14, 8), (-17, 12, 6)):       # la sabbia ancora bagnata
                s.r(x, y, w, 1, c(PAGLIA, 7), s=0)
        with ic.cosa(-7, 6, rot=-12) as s:
            s.piena(stellato(0, 0, 10, 4.4, 5), "rosso", b=3, t=0.6)
            for i in range(5):
                for q in (3, 6):
                    u, v = giro(0, 0, q, -90 + i * 72)
                    s.d(u - 0.5, v - 0.5, CREMA)
        with ic.cosa(9, 9) as s:              # la conchiglia
            s.piena([(-1.6, 5), (-6, 0), (-5, -4), (0, -6), (5, -4), (6, 0), (1.6, 5)], "rosata", b=2.4), s.r(-2.4, 4, 5, 2, "rosata", b=1), [s.l(0, 4, x, -4, 1, MAT["rosata"][1], s=0) for x in (-3, 0, 3)]
        with ic.cosa(10, -1, 0.46) as s:
            woodie(s)
    elif g == 2:
        with ic.cosa(0, 0, rot=-3) as s:      # la terra a destra, il mare a sinistra
            s.r(-17, -13, 34, 27, "carta", b=1.2, t=0.4)
            t = s.M_p([(-10, -11), (15, -11), (15, 12), (11, 12), (6, 6), (4, 2), (-2, -1), (-6, -5)])
            s.metti(s.M_r(-15, -11, 30, 23), c(MARE, 9), s=0), s.metti(t, c(PAGLIA, 11), s=0), s.via([(-10, -11), (-6, -5), (-2, -1), (4, 2), (6, 6), (11, 12)], 1.4, c(PAGLIA, 7), s=0)
            for x, y in ((-7, -9), (-3, -5), (1, -2), (5, 0), (8, 4), (11, 8)):
                s.d(x, y, ROSSO, 2, 2)
            s.r(-5, -13, 1, 27, MAT["carta"][2], s=0), s.r(6, -13, 1, 27, MAT["carta"][2], s=0)
        for x, y, m in ((-8, -10, "rosso"), (12, 6, "blu")):
            with ic.cosa(x, y) as s:
                s.r(-0.6, 0, 1.4, 5, "argento", b=1), s.e(0, -1.4, 3, mat=m, b=2.4, t=0.6)
        with ic.cosa(-9, 8) as s:
            tavola(s, -6, 3, 7, -4, 4, "giallo")
    else:
        with ic.cosa(0, -2) as s:             # il calendario si rifiuta di passare a settembre
            s.r(-14, -11, 29, 26, "carta", b=1, t=-0.6), s.r(-15, -12, 29, 26, "bianco", b=1.2, t=0.8), s.r(-15, -14, 29, 8, "rosso", b=1.2, t=0.4), scritta(s, 0, -9.6, "AGOSTO", CREMA)
            for x in (-13, 12):
                s.r(x - 1, -16.4, 2.4, 4.6, "argento", b=1)
            s.t(0, 0, "32", NERO, 2)
        with ic.cosa(1, 17, 0.52) as s:
            woodie(s)

def comodino(s, mat="cuoio"):
    """Il comò di una volta: il piano, tre cassetti con i pomelli, e al posto dei piedi le gomme. La base in y = 15."""
    gomma(s, -8.6, 10.6, 4.4), gomma(s, 8.6, 10.6, 4.4)
    s.r(-12, -10, 24, 19, mat, b=1.6), s.r(-14, -12.4, 28, 3.4, mat, b=1.2, t=1.4)
    for i in range(3):
        s.r(-10, -8 + i * 5.6, 20, 4.6, mat, b=1.2, t=0.8), s.e(-5, -5.6 + i * 5.6, 1, mat="oro", b=1), s.e(5, -5.6 + i * 5.6, 1, mat="oro", b=1)


def ceppo(s, x, y, q=4):
    """Un pezzo di legna visto di testa."""
    s.e(x, y, q, mat="mogano", b=1.4, t=0.6), s.e(x, y, q - 1.4, mat="sabbia", b=1, s=0), s.a(x, y, q - 2.6, 0, 360, 1, MAT["sabbia"][1], s=0)


def woodie_quarto(ic, g):
    """Il comò con le gomme a fascia bianca, l'armadio in discesa, la credenza con le ali, e il falò."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            comodino(s)
        with ic.cosa(-5, -13) as s:           # il centrino e l'orologio da camino
            s.piena([(-5, 2), (-4, -3), (0, -5), (4, -3), (5, 2)], "ottone", b=1.6), s.e(0, -0.6, 2.4, mat="bianco", b=1), s.d(-0.5, -2, NERO, 1, 2)
        with ic.cosa(7, -12) as s:
            s.piena([(-2, 2), (-3, -1), (-1, -3), (1, -3), (3, -1), (2, 2)], "acqua", b=1.6), s.e(-1.8, -3.6, 1.6, mat="rosa", b=1.4), s.e(1.8, -4, 1.6, mat="rosso", b=1.4)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-24, -1), (24, 19), (24, 24), (-24, 24)], c(ASFALTO, 4), s=0), s.via([(-24, -1), (24, 19)], 1.6, c(ASFALTO, 9), s=0)
        with ic.cosa(2, 1.4, rot=22.6) as s:    # le ante si sono aperte da sole
            gomma(s, -6.6, 5, 3.6), gomma(s, 6.6, 5, 3.6)
            s.r(-10, -18, 20, 22, "cuoio", b=1.8), s.r(-12, -20.4, 24, 3.4, "cuoio", b=1.2, t=1.4), s.r(-7.6, -15, 15.2, 16, NERO, s=0), s.r(-7, -14, 14, 1.2, "argento", b=1)
            for x, m in ((-5.4, "rosso"), (-1.8, "giallo"), (1.8, "turchese"), (5.2, "bianco")):
                s.p([(x - 0.6, -13), (x + 0.6, -13), (x + 1.8, -10), (x + 1.6, -2), (x - 1.6, -2), (x - 1.8, -10)], m, b=1.2)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for x, y, w in ((-17, -10, 8), (-19, -5, 8), (-14, -14, 7)):
                s.l(x, y, x + w, y + w * 0.42, 1, BIANCO, s=0)
    elif g == 2:
        with ic.cosa(0, -2) as s:             # le ali, e in mezzo la credenza con i piatti
            for v in (-1, 1):
                s.p([(v * 9, 5), (v * 15, 6), (v * 16, 3), (v * 19.4, 2), (v * 19, -2), (v * 21.4, -5), (v * 20, -9), (v * 9, -4)], "bianco", b=3, t=0.6), s.l(v * 11, 3, v * 18.6, 0, 1, MAT["bianco"][1], s=0), s.l(v * 11, -0.6, v * 20, -4.4, 1, MAT["bianco"][1], s=0)
            s.r(-10, 3, 20, 11, "cuoio", b=1.6), s.r(-8.4, 5, 7.4, 7, "cuoio", b=1, t=1), s.r(1, 5, 7.4, 7, "cuoio", b=1, t=1), s.d(-2.6, 8, "oro", 1, 2), s.d(2, 8, "oro", 1, 2)
            s.r(-9, -13, 18, 16, "cuoio", b=1.4), s.r(-7.4, -11, 14.8, 12.6, MAT["mogano"][0], s=0), s.r(-10.4, -15, 20.8, 3, "cuoio", b=1.2, t=1.6), s.r(-7.4, -4.6, 14.8, 1.4, "cuoio", b=1, t=1), s.r(-11, 1.6, 22, 2.6, "cuoio", b=1.2, t=1.6)
            for x in (-4.4, 0, 4.4):
                s.e(x, -7.4, 2.2, mat="bianco", b=1.4, t=0.6), s.e(x, -1.2, 2.2, mat="acqua", b=1.4, t=0.6)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-14, 13, 3), (-9, 14.4, 3), (-4, 14.4, 2.4)], "bianco", b=2.4, t=0.4), s.nuvola([(8, 14.4, 2.6), (12, 13.6, 3), (16, 14, 2)], "bianco", b=2.4, t=0.4)
    else:
        ic.alone(0, -2, 17, 2)
        with ic.cosa(0, 0) as s:
            fiamma(s, -1, 9, 25, 25)
        with ic.cosa(0, 10) as s:
            s.l(-15, 4, 10, -2, 5, "mogano", t=1), s.l(15, 4, -10, -2, 5, "mogano", t=1.4), ceppo(s, -14.4, 3.4, 3.8), ceppo(s, 14.4, 3.4, 3.8)
        for x, y in ((-12, -7), (11, -9), (-9, -13), (13, -2), (7, -14)):
            ic.pixel(x, y, AMBRA)


def woodie_cavalli(ic):
    """Il ferro di cavallo sull'asse, con i suoi chiodi, e il martello."""
    with ic.cosa(0, -1) as s:
        s.r(-15, -13, 24, 27, "legno", b=1.4), s.r(-7.4, -13, 1, 27, MAT["legno"][1], s=0), s.r(1, -13, 1, 27, MAT["legno"][1], s=0), [s.r(x, y, 4, 1, MAT["legno"][1], s=0) for x, y in ((-13, -10), (4, -11), (-13, 11), (3, 11))]
    with ic.cosa(-4, 0) as s:
        s.curva([(-6, 9.6), (-8.4, 2), (-7, -6), (0, -9.4), (7, -6), (8.4, 2), (6, 9.6)], 5, "argento"), s.r(-8.4, 8, 4.4, 3, "argento", b=1, s=0), s.r(4, 8, 4.4, 3, "argento", b=1, s=0)
        for x, y in ((-7.4, 6), (-8.6, 1), (-6.6, -5), (0, -9.4), (6.6, -5), (8.4, 1)):
            s.d(x - 1, y - 1, NERO, 2, 2)
    with ic.cosa(13, 3, 0.88, rot=-14) as s:
        s.r(-1.6, -4, 3.4, 18, "rosso", b=1.4, t=0.4), s.p([(-8, -10), (6, -10), (6, -4), (-8, -4)], "acciaio", b=1.8, t=0.6), s.p([(6, -10), (11, -5), (10, -4), (6, -5)], "acciaio", b=1.4, t=0.6)
    with ic.cosa(ombra=False) as s:
        s.l(4, -9, 3, -13, 1.6, "giallo"), s.l(7, -10, 8, -14, 1.6, "giallo")


def woodie_stile(ic):
    """L'asse d'acero mezza lucida, il barattolo della coppale, il pennello."""
    with ic.cosa(0, 6, rot=-10) as s:
        s.r(-16, -5, 32, 11, "sabbia", b=1.4, t=-0.8), s.metti(s.M_r(-16, -5, 18, 11), "arancio", 1.4, s=0, t=0.4), [s.curva([(-14, y), (-6, y - 1), (2, y + 1), (14, y)], 1, MAT["legno"][2], s=0) for y in (-1.4, 2.4)]
        s.l(-13, -3.4, -5, -3.4, 1, BIANCO, s=0)
    with ic.cosa(-7, -7) as s:
        s.a(0, -4, 6.4, 190, 350, 1, "argento"), s.r(-6, -5, 12, 12, "argento", b=2), s.e(0, -5, 6, 2, "argento", b=1, t=1), s.e(0, -5, 4.6, 1.2, "arancio", s=0), s.r(-6, -1, 12, 5, "rosso", b=1.6), s.r(-3, 0.6, 6, 2, CREMA, s=0), s.curva([(3, -5), (3.6, -1), (3, 2)], 1.8, "arancio", t=1)
    with ic.cosa(3, 4, rot=36) as s:          # la pennellessa
        s.r(-2, -21, 4, 11, "legno", b=1.6, t=1.4), s.r(-4.6, -11, 9.2, 4, "argento", b=1.2), s.p([(-4.6, -7), (4.6, -7), (4, 0), (0, 1.4), (-4, 0)], "mogano", b=1.4, t=1.4), s.p([(-4.2, -2), (4.2, -2), (4, 0), (0, 1.4), (-4, 0)], "arancio", b=1, s=0, t=1)


def woodie_restauro(ic):
    """Il dito preme, e il montante cede."""
    with ic.cosa(-6, 0) as s:
        s.r(-6, -16, 12, 32, "sabbia", b=1.8), s.l(-2, -14, -2, 14, 1, MAT["sabbia"][1], s=0), s.piena([(-1, -8), (5, -9), (6, 0), (6, 9), (1, 8), (-4, 3), (-4, -3)], "mogano", b=2, s=1, t=-1)
        s.piena([(2, -4), (6, -5), (6, 5), (2, 4), (0, 0)], NERO, s=0)
        for q in ([(0, -8), (-2, -12), (-1, -15)], [(0, 8), (-3, 11), (-2, 15)]):
            s.via(q, 1.2, MAT["mogano"][0], s=0)
    with ic.cosa(6, 0) as s:                  # indice e nocche, l'unghia tutta dentro
        s.piena([(-8, -2.6), (-5, -4), (4, -4), (10, -6), (15, -5), (15, 9), (6, 9.4), (3, 4), (-5, 3.6), (-8, 2)], "pelle", b=3.4), s.piena([(-8.4, -2), (-5, -3.4), (-3, -2), (-3, 1.4), (-6, 1.8), (-8.4, 1)], "rosata", b=1.2, t=1)
        s.via([(3, 4), (8, 4.6)], 1, MAT["pelle"][1], s=0), s.via([(2, -3), (2.6, 0)], 1, MAT["pelle"][2], s=0), s.r(12, -6, 5, 15.4, "jeans", b=1.4)
    for x, y, a in ((-1, -9, 30), (1, 8, -40), (3, -7, 70)):
        with ic.cosa(x, y, rot=a, ombra=False) as s:
            s.r(-1.4, -0.8, 3.4, 1.6, "legno", b=1, t=1)


# ==================================================================================================== WILLYS AMERICAR 1941

def willys_velocita(ic, g):
    """Le uova nel cartone, le uova sotto la frusta, la frittata, l'omelette fra le stelle."""
    if g == 0:
        with ic.cosa(0, 0) as s:              # il cartone da sei, e il coperchio alzato
            s.piena([(-16, -2), (-15, -13), (15, -13), (16, -2)], "grigio", b=2.4, t=-0.8)
            for x in (-10, 0, 10):
                s.d(x - 3, -10, MAT["grigio"][1], 6, 1)
            for x, m in ((-10, "osso"), (0, "cuoio"), (10, "osso")):
                uovo(s, x, 0, 0.78, m)
            s.p([(-18, 3), (-14, 5.4), (-10, 3), (-5, 5.4), (0, 3), (5, 5.4), (10, 3), (14, 5.4), (18, 3), (16, 13), (-16, 13)], "grigio", b=2), [s.l(x, 6, x, 12, 1, MAT["grigio"][1], s=0) for x in (-5, 5)]
    elif g == 1:
        with ic.cosa(ombra=False) as s:       # gli schizzi
            for x, y, q in ((-12, -10, 1.8), (-6, -13, 1.4), (-15, -4, 1.4), (13, 0, 1.4)):
                s.e(x, y, q, mat="giallo", b=1.4, t=0.6)
        with ic.cosa(3, -3, rot=26) as s:     # la frusta
            s.r(-1.6, -17, 3.4, 11, "legno", b=1.4, t=1), s.r(-1.6, -7, 3.4, 2, "argento", b=1)
            for w in (6, 2.4):
                s.metti(s.M_e(0, 2, w, 8) & ~s.M_e(0, 2, w - 1.3, 6.8), "argento", 1, t=0.6)
        with ic.cosa(-1, 3) as s:             # la ciotola
            s.e(0, -1, 16, 4.4, "acqua", b=1.4, t=1.4), s.e(0, -0.6, 13.8, 3, "giallo", b=1.4, s=0, t=0.4), s.via([(-8, -1), (-3, 0.4), (4, -1), (9, 0)], 1, CREMA, s=0)
            s.metti(s.M_e(0, -1, 16, 13.4) & (s.V > 0.6) & ~s.M_e(0, -1, 16, 4.4), "acqua", 4), s.r(-6, 11, 12, 2, "acqua", b=1, t=-0.6), s.via([(-13.6, 4.6), (-5, 7.6), (5, 7.6), (13.6, 4.6)], 1.2, BIANCO, s=0)
    elif g == 2:
        with ic.cosa(-1, 2) as s:             # con lo spicchio già fuori
            s.e(0, 1, 18, 12, "bianco", b=1.6), s.a(0, 1, 9, 0, 360, 1, MAT["bianco"][2], s=0)
            torta, fetta = s.M_e(0, -1, 13, 8.6), s.M_p([(1, -1), (17, -7), (20, 5), (8, 9)])
            s.metti(torta & ~fetta, "ottone", 1.4, t=-0.6), s.metti(s.M_e(0, -2.6, 13, 8) & ~fetta, "giallo", 3)
            for x, y in ((-8, -4), (-3, -7), (3, -6), (-5, 0), (-1, -3), (-9, 1), (0, 3), (-4, 4)):
                s.d(x, y, VERDE_VIVO if (x + y) % 2 else MAT["ottone"][2], 2, 1)
        with ic.cosa(9, 5) as s:
            s.p([(-5, -1), (8, -6), (9.6, 2), (3, 5)], "ottone", b=1.4, t=-0.6), s.p([(-5, -2.6), (8, -7.4), (9.6, 0), (3, 3)], "giallo", b=2, s=0), s.d(3, -3, VERDE_VIVO, 2, 1), s.d(5, 0, VERDE_VIVO, 2, 1)
    else:
        with ic.cosa(7, 8, dentro=ic.dentro) as s:              # il pianeta sotto
            s.e(2, 6, 14, mat="acqua", b=12), s.metti(s.M_e(2, 6, 14) & (s.M_e(-3, -2, 5, 2.6) | s.M_e(8, 1, 5, 3) | s.M_e(0, 5, 6, 2)), "verde", 2, s=0, t=0.4)
        for i in range(13):                   # l'orbita, a puntini
            x, y = giro(9, 14, 24.4, 176 + i * 8)
            if abs(x) < 18 and -16 < y < 15:
                ic.pixel(round(x), round(y), c(MARE, 13)), ic.pixel(round(x) + 1, round(y), c(MARE, 13))
        with ic.cosa(-5, -5, rot=-24) as s:   # l'omelette piegata, con la scia
            s.metti(s.M_e(0, 3, 12, 11) & (s.V < 4), "giallo", 4), s.via([(-11, 4), (-6, 5.4), (0, 4.4), (6, 5.4), (11, 4)], 2.6, "ottone", t=0.6), s.d(-5, -3, MAT["ottone"][3], 3, 1), s.d(2, -5, MAT["ottone"][3], 3, 1), s.d(3, 0, MAT["ottone"][3], 2, 1), s.d(-3, 1, VERDE_VIVO, 2, 1), s.d(-1, -1, VERDE_VIVO)
        for x, y in ((-15, 9), (14, -11), (8, -13), (-11, 13), (-16, -12)):
            ic.pixel(x, y, BIANCO)
        luccica(ic, 14, -7, 1)


def quattrino(s, mat="petrolio"):
    """Il quattro cilindri a valvole laterali: piccolo, basso, la testa piatta. Largo 22, la base in y = 10."""
    s.r(-11, 0, 22, 10, mat, b=2, t=0.6), s.r(-12, -3, 24, 3.6, "acciaio", b=1.2)
    for x in (-8, -2.6, 2.8, 8.2):
        s.r(x - 1, -6, 2, 3.4, "bianco", b=1)
    s.e(13, 4, 3.4, mat="ferro", b=1.4, t=1), s.r(-9, 9.4, 18, 2.6, mat, b=1, t=-0.6)
    for x in (-7, -1, 5):
        s.d(x, 5, MAT[mat][1], 2, 2)


def willys_banco(ic, g):
    """Il motorino barrato con il suo doppio, il razzo nel campo di fieno, gli alambicchi, il compressore grande quanto lui."""
    if g == 0:
        with ic.cosa(-3, 3) as s:
            quattrino(s)
        with ic.cosa(-9, -6) as s:
            s.r(-3, -2, 6, 5, "ottone", b=1.4), s.e(0, -4, 4.4, 2.4, "nero", b=1.4, t=1)
        with ic.cosa(9, -8) as s:
            s.r(-9.6, -7, 20, 14, "rosso", b=1.2), s.r(-8, -5.6, 17, 11, "carta", b=1, s=0), grande(s, 0.6, 0, "X2", NERO)
    elif g == 1:
        suolo(ic, 11, c(PAGLIA, 6), c(PAGLIA, 10))
        with ic.cosa(12, 4) as s:             # il fienile
            s.p([(-7, 9), (-7, -3), (-5, -8), (0, -11), (5, -8), (7, -3), (7, 9)], "rosso", b=1.6), s.r(-3, 1, 6, 8, "bianco", b=1), s.l(-2.4, 1.6, 2.4, 8, 1, ROSSO, s=0), s.l(2.4, 1.6, -2.4, 8, 1, ROSSO, s=0), s.r(-1.4, -5, 3, 3, NERO, s=0)
        with ic.cosa(-6, -3, rot=9) as s:     # rattoppato, ma razzo
            for v in (-1, 1):
                s.p([(v * 4, 3), (v * 9, 9), (v * 9, 13), (v * 4, 10)], "rosso", b=1.6)
            s.piena([(-5, 10), (-5.6, 0), (-3.6, -8), (0, -13), (3.6, -8), (5.6, 0), (5, 10)], "argento", b=3), s.metti(s.M_p(morbida([(-5, 10), (-5.6, 0), (-3.6, -8), (0, -13), (3.6, -8), (5.6, 0), (5, 10)], True)) & (s.V < -7), "rosso", 2, s=0), s.e(0, -2.6, 2.4, mat="acqua", b=1.4), s.r(-3.4, 3, 5, 4, "legno", b=1, t=1.4), s.d(-3, 3, NERO), s.d(1, 6, NERO)
        with ic.cosa(-7, 12) as s:            # la rampa è una balla di fieno
            s.r(-9, -3, 18, 8, "oro", b=1.6), s.r(-4, -3, 1, 8, MAT["mogano"][3], s=0), s.r(3, -3, 1, 8, MAT["mogano"][3], s=0), [s.d(x, y, MAT["oro"][1], 2, 1) for x, y in ((-7, 0), (-1, 1), (5, 0), (0, 3))]
    elif g == 2:
        with ic.cosa(-8, 2) as s:             # la beuta, il pallone, le bolle
            s.p([(-2.6, -10), (2.6, -10), (2.6, -5), (9, 9), (8, 12), (-8, 12), (-9, 9), (-2.6, -5)], "vetro", b=1.6, t=1.4), s.p([(-3.6, 0), (3.6, 0), (7, 9), (6, 10.4), (-6, 10.4), (-7, 9)], "verde", b=2, s=0, t=1), s.r(-3.6, -11.4, 7.4, 2.4, "vetro", b=1, t=2), s.e(-2, 5, 1.4, mat=VERDE_VIVO, s=0), s.e(2, 7, 1.4, mat=c(VERDE, 13), s=0)
        with ic.cosa(9, 5) as s:
            s.r(-2.4, -13, 5, 8, "vetro", b=1.4, t=1.4), s.e(0, 1, 8.4, mat="vetro", b=2, t=1.4), s.metti(s.M_e(0, 1, 6.8) & (s.V > -1), "rosso", 3, s=0, t=0.6), s.r(-3.4, -14, 7, 2.2, "vetro", b=1, t=2), s.d(-3, 2, MAT["rosso"][6], 2, 1), s.d(1, 4, MAT["rosso"][6], 2, 1), s.d(-5, -3, BIANCO, 1, 2)
        with ic.cosa(ombra=False) as s:
            for x, y, q, m in ((-8, -13, 2, "verde"), (8, -12, 1.8, "rosso"), (12, -14, 2, "rosso"), (-12, -10, 1.4, "verde")):
                s.e(x, y, q, mat=m, b=1.4, t=1)
    else:
        with ic.cosa(0, 6) as s:
            v8(s, "arancio", "argento")
        with ic.cosa(0, 0) as s:             # la cassa di traverso, la farfalla in cima
            s.r(-13, -9, 26, 10, "argento", b=2.4), [s.r(-10.6 + i * 4, -8, 1.4, 8, MAT["argento"][1], s=0) for i in range(6)]
            s.p([(-9, -9), (-11, -16), (11, -16), (9, -9)], "acciaio", b=1.6, t=0.6), [s.e(x, -12.6, 2.4, 2, NERO, s=0) for x in (-6, 0, 6)]
        with ic.cosa(0, 14) as s:
            s.r(-12, -4.4, 24, 9, "nero", b=1.2, t=0.6), scritta(s, 0.4, 0.4, "X10", AMBRA)


def willys_ruote(ic):
    """Il muso per aria davanti alla luna."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(6, -7, 8, mat=c(PAGLIA, 14), s=0), s.e(4, -9, 1.6, mat=c(PAGLIA, 12), s=0), s.e(9, -5, 2, mat=c(PAGLIA, 12), s=0), s.r(-24, 13, 48, 12, c(ASFALTO, 4), s=0), s.r(-24, 13, 48, 1, c(ASFALTO, 9), s=0)
    with ic.cosa(ombra=False) as s:
        s.nuvola([(-14, 12, 3.6), (-17, 8, 3), (-10, 13, 3)], "nuvola", b=3)
    with ic.cosa(1, 12, 0.92, rot=-23) as s:
        willys(s)


def willys_candy(ic):
    """La pistola soffia scaglie d'oro, il cofano le beve, la caramella dà il nome alla tinta."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, 26), (-24, 8), (-12, 3), (2, 4), (14, 9), (26, 8), (26, 26)], "rosso", b=5, t=0.4)
    with ic.cosa(7, -7, 0.94, rot=-20) as s:
        s.r(-8, -4, 16, 5.4, "argento", b=1.8), s.r(-11, -3, 4, 3.4, "ottone", b=1), s.p([(3, 1), (8, 1), (10, 12), (5.6, 12)], "argento", b=1.6), s.a(1.6, 3, 3, 0, 170, 1.4, "ferro"), s.r(-4.6, -12, 8, 8.6, "oro", b=2), s.r(-5.4, -13.4, 9.6, 2.2, "argento", b=1)
    for x, y, q in ((-7, 0, 1), (-11, 4, 1), (-6, 6, 0), (-13, -1, 0), (-9, 9, 0), (-14, 8, 0), (-3, 4, 0), (-10, -4, 0), (-5, 10, 0), (-16, 4, 0)):
        for u, v in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if q else ((0, 0), (1, 0)):
            ic.pixel(x + u, y + v, AMBRA if u or v else CREMA)
    with ic.cosa(5, 11, rot=-14) as s:        # la mou, incartata
        for v in (-1, 1):
            s.p([(v * 5, -1.6), (v * 11.4, -6), (v * 10, 0), (v * 11.4, 6), (v * 5, 1.6)], "carta", b=1.8, t=0.4)
        s.r(-7, -5, 14, 10, "ottone", b=3, rad=2, t=0.4), s.l(-4, -2.4, 1, -2.4, 1.4, CREMA, s=0)

def willys_uova(ic):
    """Il cesto della spesa sul sedile, con la cintura."""
    with ic.cosa(0, 0) as s:
        s.r(-15, -16, 30, 19, "cuoio", b=3, rad=4, t=-0.6), s.r(-16, 2, 32, 12, "cuoio", b=3, rad=3), [s.l(x, -13, x, 1, 1, MAT["cuoio"][1], s=0) for x in (-8, 0, 8)]
    with ic.cosa(0, 3) as s:
        s.a(0, -2, 11, 185, 355, 2.2, "legno", t=1)
        for x, y, m in ((0, -7, "cuoio"), (-7, -4, "osso"), (7, -4, "osso"), (-2.6, -3, "osso"), (3, -2.6, "cuoio")):
            uovo(s, x, y, 0.62, m)
        s.p([(-12, -1), (12, -1), (9, 9), (-9, 9)], "sabbia", b=2.4), s.r(-13, -2.4, 26, 3, "sabbia", b=1.2, t=0.8)
        for i in range(5):
            for j in range(3):
                s.d(-8 + i * 4 - (j % 2) * 2, 2 + j * 2.4, MAT["sabbia"][0], 2, 1)
    with ic.cosa(ombra=False) as s:
        s.r(-15, 7, 30, 3, "grigio", b=1), s.r(-4, 5.6, 8, 6, "argento", b=1.4), s.r(-2, 7.4, 4, 2, ROSSO, s=0)


# ==================================================================================================== CADILLAC ELDORADO BIARRITZ 1959

def pinna(s, mat="rosa"):
    """La pinna da vicino, la coda a sinistra: la lama, i due proiettili rossi nel loro guscio. Larga 34, la base in y = 12."""
    s.p([(-17, -15), (-13, -13.4), (-3, -4), (18, 2), (18, 12), (-15, 12), (-13, 4), (-12.6, -4)], mat, b=3, t=0.6), s.via([(-14.6, -13), (-4, -3), (17, 3)], 1, MAT[mat][6], s=0), s.via([(-12, 8.4), (18, 8.4)], 1.4, "argento", s=0, t=1)
    for y in (-3.4, 3):
        s.e(-9.6, y, 3.4, 2.8, "argento", b=1.2), s.p([(-10.4, y - 2.2), (-14, y - 1.8), (-18.4, y), (-14, y + 1.8), (-10.4, y + 2.2)], "rosso", b=2, t=0.8), s.d(-14, y - 1.4, BIANCO, 2, 1)


def coda_biarritz(s, mat="rosa", interni="rosso"):
    """La Biarritz da dietro, scoperta: larga 40, le ruote in y = 0, le pinne che arrivano a -20."""
    for v in (-1, 1):
        s.r(v * 14 - 2.6, -4, 5.2, 5, "gomma", b=1.4)
    s.p([(-12, -9), (-10.4, -14.6), (10.4, -14.6), (12, -9)], interni, b=2.4), [s.l(x, -13.6, x, -9, 1, MAT[interni][1], s=0) for x in (-6, -2, 2, 6)]
    s.piena([(-19, -3), (-19.6, -7), (-14, -9.6), (0, -9), (14, -9.6), (19.6, -7), (19, -3), (0, -2.4)], mat, b=2.6)
    for v in (-1, 1):
        s.p([(v * 20.4, -22), (v * 21.6, -4), (v * 14, -4), (v * 14.4, -10), (v * 17.4, -13)], mat, b=2.2, t=0.8)
        for y in (-12.6, -9):
            s.e(v * 18, y, 1.8, 1.6, "rosso", b=1.4, t=1), s.d(v * 18 - 1, y - 1, MAT["rosso"][6])
    s.r(-13, -6, 26, 2.4, "argento", b=1), [s.d(x, -6, NERO, 1, 2) for x in range(-11, 12, 3)], s.r(-19, -3.6, 38, 2.6, "argento", b=1.2), s.r(-4, -4, 8, 3, "giallo", b=1)


def paglia(s, x=0, y=0, k=1.0):
    """Il cappello di paglia a falda corta, col nastro bordò."""
    s.e(x, y + 3 * k, 14 * k, 3.8 * k, "sabbia", b=1.6, t=0.6), s.piena([(x - 8 * k, y + 2.4 * k), (x - 7.6 * k, y - 6 * k), (x - 3 * k, y - 8.4 * k), (x, y - 7 * k), (x + 3 * k, y - 8.4 * k), (x + 7.6 * k, y - 6 * k), (x + 8 * k, y + 2.4 * k)], "sabbia", b=3), s.r(x - 8 * k, y - 1.6 * k, 16 * k, 3.4 * k, "granata", b=1.2, t=0.6)


def biarritz_litoranea(ic, g):
    """La mano che tiene il cappello, il divano fra le pinne con la sciarpa al vento, la spiaggia, la capote che non sale più."""
    if g == 0:
        with ic.cosa(-1, -4, 1.06, rot=10) as s:
            paglia(s)
        with ic.cosa(6, 5, rot=-10) as s:     # le dita sulla falda, e il polsino
            s.p([(-5, 4), (6, 4), (9, 14), (-3, 14)], "bianco", b=1.6, t=0.6), s.piena([(-6, 5), (-7, 0), (-4, -3), (5, -3), (7, 0), (6, 6)], "pelle", b=3)
            for i in range(4):
                s.l(-5 + i * 3.2, 0, -5.4 + i * 3.4, -4.6, 2.8, "pelle", t=0.4)
            s.r(-2.6, 0, 3, 1.8, "oro", b=1)
        scia(ic, ((-19, -11, 7), (-20, -6, 5), (-19, 6, 8), (-17, 10, 6)))
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 11, 48, 14, c(ASFALTO, 4), s=0), s.r(-24, 11, 48, 1, c(ASFALTO, 8), s=0)
        with ic.cosa(-3, -3) as s:            # la sciarpa, dal sedile in su
            p = morbida([(6, 9), (5.6, 1), (1, -2.4), (-4, -1.6), (-9, -6), (-15, -5)])
            s.p([(x + 2.6 * (1 if i < 14 else 0), y - 2.6 * min(1, i / 10)) for i, (x, y) in enumerate(p)] + [(x - 2.6 * (1 if i < 14 else 0), y + 2.6 * min(1, i / 10)) for i, (x, y) in reversed(list(enumerate(p)))], "giallo", b=2, t=0.4)
            s.metti((s.U + 40) % 5 < 2, "rosso", 1.4, s=0, su=True, t=0.6)
            for y in (-7.4, -5, -2.6):        # la frangia
                s.r(-17.4, y, 3, 1, "giallo", s=0, b=1, t=1)
        with ic.cosa(0, 14, 0.9) as s:
            coda_biarritz(s)
        scia(ic, ((5, -12, 9), (8, -7, 6), (-18, -1, 5)))
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 9, 48, 16, c(PAGLIA, 9), s=0), s.r(-24, 9, 48, 1.4, c(PAGLIA, 13), s=0), s.e(6, -8, 5, mat=c(PAGLIA, 14), s=0)
        with ic.cosa(ombra=False) as s:
            palma(s, -12, 9, 19, 3)
        with ic.cosa(11, -2) as s:             # l'ombrellone
            s.l(0, 12, 0, -6, 1.4, "legno"), s.piena([(-8, -1), (-5, -6), (0, -8), (5, -6), (8, -1), (0, -2)], "rosso", b=2), s.piena([(-2.6, -1.6), (-2, -6), (0, -8), (2, -6), (2.6, -1.6)], "bianco", b=1, s=0), s.e(0, -8, 1, mat="oro", b=1)
        with ic.cosa(1, 15, 0.86) as s:
            biarritz(s)
    else:
        with ic.cosa(1, 14, 0.9) as s:
            biarritz(s)
        with ic.cosa(1, 14, 0.9) as s:        # le centine, ferme a metà
            for q in ([(-9, -11), (-12, -18), (-9, -24), (-3, -25)], [(-9, -11), (-8, -18), (-4, -22), (0, -23)], [(-9, -11), (-4, -15), (1, -18), (4, -18)]):
                s.curva(q, 2, "rame", t=-0.2)
            s.p([(-13, -17), (-9.6, -24.6), (-3, -26), (0, -24), (-4, -21), (-8, -17), (-9, -11), (-11, -11)], "arancio", b=1.6, t=-1), s.d(-9, -22, MAT["arancio"][1], 3, 2), s.d(-10, -16, MAT["arancio"][0], 2, 2), s.d(-5, -24, MAT["arancio"][1], 2, 1)
        with ic.cosa(12, -8, ombra=False, filo=False) as s:      # la ragnatela nell'angolo, con l'inquilino
            for a in (90, 135, 180):
                s.l(7, -8, *giro(7, -8, 15, a), 1, c(NEUTRO, 9), s=0)
            for q in (6, 11):
                s.via([giro(7, -8, q, 90), giro(7, -8, q * 0.8, 112), giro(7, -8, q, 135), giro(7, -8, q * 0.8, 158), giro(7, -8, q, 180)], 1, c(NEUTRO, 9), s=0)
        with ic.cosa(10, -3, ombra=False) as s:
            s.l(0, -5, 0, 0, 1, "bianco"), s.e(0, 1, 2, mat="granata", b=1.4, t=0.6)


def carburatore(s, x, y):
    """Un bicorpo dorato col filtro a pentola: la base in y."""
    s.r(x - 3, y - 8, 6, 8, "ottone", b=1.4), s.r(x - 4.4, y - 2, 8.8, 2.4, "acciaio", b=1), s.d(x - 1, y - 5, NERO, 2, 2)
    s.e(x, y - 9, 6, 2.2, "oro", b=1.4), s.r(x - 6, y - 13, 12, 4, "oro", b=1.6, s=0), s.e(x, y - 13, 6, 2, "oro", b=1.2, t=1), s.e(x, y - 13.2, 1.2, 0.9, "ferro", b=1)


def biarritz_quarto(ic, g):
    """I passi segnati sul pavimento, i tre carburatori, la palla al piede che si è spezzata, la poltrona a razzo."""
    if g == 0:
        for x, y, v in ((-18, 6, 0), (-11.5, 1, 1), (-5, -6, 0)):      # sinistra, destra, e si gira
            with ic.cosa(ombra=False) as s:
                q = (".###.", "#####", "#####", "#####", ".####", "..###", ".....", "..###", "..###")
                s.mappa(x, y, [r[::-1] for r in q] if v else q, {"#": CREMA if v else MAT["rosa"][5]})
        with ic.cosa(ombra=False) as s:
            freccia(s, [(-15, 2), (-14, -7), (-7, -12.4), (6, -12)], 1.8, "giallo", 4)
        with ic.cosa(9, 9, 0.9, rot=-6) as s:      # la scarpa col tacco
            s.piena([(-9, -7), (-5, -8.4), (-1, -2), (5, 2), (10, 3), (11, 6), (3, 6), (-3, 2.6), (-6, -1)], "rosso", b=2.4, t=0.4), s.p([(-9, -6), (-5.4, -2), (-6.4, 6), (-8, 6)], "rosso", b=1.2, t=-0.4), s.l(1, 6, 10, 6.4, 1, NERO, s=0), s.e(3, -1, 1.8, mat="oro", b=1)
    elif g == 1:
        with ic.cosa(0, 9) as s:
            for x in (-12, 0, 12):
                carburatore(s, x, 0)
            s.r(-17, 0, 34, 5, "argento", b=1.8), [s.r(x - 1.4, 1, 2.8, 5, "argento", b=1, t=-0.6) for x in (-12, 0, 12)]
        luccica(ic, -14, -8, 1), luccica(ic, 10, -8, 1)
    elif g == 2:
        terra(ic, 11)
        with ic.cosa(3, 10, 0.86, rot=-5) as s:
            biarritz(s)
        with ic.cosa(-12, 10) as s:           # la palla, e l'anello aperto
            s.e(0, 0, 6.4, mat="ferro", b=6, t=1), s.t(0.4, 0.6, "2T", BIANCO)
        with ic.cosa(-8, 0, ombra=False) as s:
            for x, y in ((-2, 2), (1, -1)):
                s.a(x, y, 1.6, 0, 360, 1.2, "argento")
        scia(ic, ((-17, -10, 9), (-13, -6, 7), (4, -11, 10)))
    else:
        with ic.cosa(0, 0, ombra=False) as s:
            for x, w, h in ((-7, 7, 11), (7, 7, 11), (0, 9, 15)):
                s.p([(x - w / 2, 5), (x + w / 2, 5), (x + w * 0.4, 5 + h * 0.5), (x, 5 + h), (x - w * 0.4, 5 + h * 0.5)], "arancio", b=1.6), s.p([(x - w / 4, 5), (x + w / 4, 5), (x, 5 + h * 0.6)], "giallo", b=1, s=0, t=0.6)
        with ic.cosa(0, -3) as s:             # la poltrona rossa con le pinne rosa
            for v in (-1, 1):
                s.p([(v * 10, 8), (v * 10, -2), (v * 19.4, -12), (v * 18, 3), (v * 19, 9)], "rosa", b=2, t=0.6)
                for y in (-2.4, 2):
                    s.e(v * 15.4, y, 1.7, mat="rosso", b=1.4, t=1)
            s.r(-9, -13, 18, 15, "rosso", b=3, rad=4), [s.d(x, y, MAT["rosso"][0], 1, 1) for x, y in ((-4, -9), (3, -9), (-1, -6), (-4, -3), (3, -3))], s.r(-8, 0, 16, 6, "rosso", b=2, rad=2, t=0.6)
            for v in (-1, 1):
                s.r(v * 9 - 2.6, -4, 5.2, 12, "rosso", b=2, rad=2)
            s.r(-9, 6.4, 18, 2.4, "argento", b=1)
        for x, y in ((-15, -13), (14, 10), (-14, 12), (15, -14)):
            ic.pixel(x, y, BIANCO)


def biarritz_cavalli(ic):
    """L'otto a V dorato col compressore, e il metro da falegname che lo misura."""
    with ic.cosa(-1, 3, 0.86) as s:
        v8(s, "blu", "oro"), s.r(-7, -10, 14, 6, "argento", b=1.6)
        s.e(0, -11, 6.4, mat="argento", b=3), s.e(0, -11, 3.4, mat="nero", b=1, t=0.6), s.e(0, -11, 1.4, mat="ottone", b=1), s.r(4, -17, 9, 4.4, "argento", b=1.4)
    with ic.cosa(0, 0) as s:                  # le stecche gialle, a zigzag
        s.via([(-14, 14), (14, 14)], 4, "giallo", b=1.2, t=0.4), s.via([(14, 14), (15, -9)], 4, "giallo", b=1.2, t=0.6), s.via([(15, -9), (5, -15)], 3.6, "giallo", b=1.2, t=0.4)
        for i in range(8):
            s.d(-12 + i * 3, 12, NERO, 1, 3 if i % 2 == 0 else 2)
        for i in range(6):
            s.d(13.4 if i > 2 else 14, 9 - i * 3, NERO, 3 if i % 2 == 0 else 2, 1)
        for x, y in ((14, 14), (15, -9)):
            s.e(x, y, 1.4, mat="acciaio", b=1)


def biarritz_stile(ic):
    """La pinna, la bomboletta rosa, il pennello: e ancora non basta."""
    with ic.cosa(1, 5, 0.94) as s:
        pinna(s)
    with ic.cosa(2, -8, 0.8, rot=24) as s:    # la bomboletta
        s.r(-5, -7, 10, 16, "rosa", b=3, t=0.6), s.r(-5, -7, 10, 2, "argento", b=1), s.r(-5, 7.4, 10, 2, "argento", b=1), s.piena([(-4.4, -7), (-2.4, -10.4), (2.4, -10.4), (4.4, -7)], "argento", b=1.6), s.r(-1.8, -13, 3.6, 3, "bianco", b=1), s.r(-5, -2, 10, 5, "bianco", b=1.6), s.e(0, 0.6, 1.6, mat="rosa", b=1)
    with ic.cosa(12, -5, rot=-24) as s:
        s.r(-1.2, -3, 2.6, 13, "legno", b=1, t=1.4), s.r(-2, -6, 4.2, 3.6, "argento", b=1), s.piena([(-2.2, -5.6), (2.2, -5.6), (2.6, -9), (0, -13), (-2.6, -9)], "oro", b=1.4)
    luccica(ic, -11, -14, 2)


def biarritz_pegno(ic):
    """La clessidra dei novanta giorni, il biglietto, e lei che aspetta."""
    with ic.cosa(-8, -4) as s:
        s.piena([(-6, -10), (6, -10), (5.4, -4), (1, 0), (5.4, 4), (6, 10), (-6, 10), (-5.4, 4), (-1, 0), (-5.4, -4)], "vetro", b=1.6, t=2.4), s.p([(-4, 9), (4, 9), (3.4, 5), (0, 2.4), (-3.4, 5)], "oro", b=1.6, s=0, t=0.6), s.l(0, -2, 0, 5, 1, AMBRA, s=0), s.p([(-3, -5), (3, -5), (0, -1)], "oro", b=1, s=0, t=0.6)
        s.r(-8, -13, 16, 3.4, "mogano", b=1.2, t=1), s.r(-8, 9.6, 16, 3.4, "mogano", b=1.2, t=1), s.r(-8, -10, 1.6, 20, "mogano", b=1, t=1.4), s.r(6.4, -10, 1.6, 20, "mogano", b=1, t=1.4)
    with ic.cosa(9, -6) as s:
        s.curva([(0, -6), (-1, -10), (2, -12)], 1.2, "bianco"), s.p([(-5, -10), (6, -10), (10, -6), (10, 8), (-9, 8), (-9, -6)], "giallo", b=1.2, t=0.6), s.d(0, -8, NERO, 2, 2), grande(s, 0.6, 1.4, "90", c(LUCI, 1))
    with ic.cosa(1, 17, 0.82) as s:
        biarritz(s)


# ==================================================================================================== JAGUAR E-TYPE 1963

def muso_etype(s, mat="verde", spalanca=1.0):
    """Di fronte: la bocca ovale con la barra e la stella, i fari sotto vetro, la gobba sul cofano. Larga 40, le ruote in y = 0."""
    for v in (-1, 1):
        s.r(v * 15.6 - 2.6, -5, 5.2, 6, "gomma", b=1.4)
    s.piena([(-9.6, -13), (-7, -18.4), (7, -18.4), (9.6, -13)], mat, b=2), s.p([(-8, -13), (-6, -17), (6, -17), (8, -13)], "vetro", b=1, t=0.6)
    s.piena([(-19.6, -3.4), (-20, -9), (-16, -13), (-10, -12.6), (-5, -14.6), (5, -14.6), (10, -12.6), (16, -13), (20, -9), (19.6, -3.4), (0, -2)], mat, b=4)
    for v in (-1, 1):
        s.e(v * 14.6, -9, 3.4, 3.4, "argento", b=1), s.e(v * 14.6, -9, 2.4, mat=CREMA, s=0), s.d(v * 14.6 - 1, -10, BIANCO, 2, 1), s.r(v * 14.4 - 3.6, -4.4, 7.2, 2, "argento", b=1)
    s.e(0, -6, 9.4, 4 * spalanca, "argento", b=1.2), s.e(0, -6, 8, 2.9 * spalanca, NERO, s=0), s.r(-8, -6.6, 16, 1.4, "argento", b=1, s=0), s.e(0, -6, 1.6, mat="oro", b=1)


def cartello(s, x=0, y=0, q=9):
    """Il cartello inglese di fine limite: bianco, la sbarra nera. Il palo scende di 20."""
    s.r(x - 1, y, 2.2, 20, "acciaio", b=1), s.e(x, y, q, mat="bianco", b=1.4, t=0.6), s.metti(s.M_l(x - q, y + q, x + q, y - q, q * 0.46) & s.M_e(x, y, q - 1), NERO, s=0)


def etype_velocita(ic, g):
    """Il cartello di fine città, quello di fine limite, la gomma sul giornale, la lancetta oltre il centocinquanta."""
    if g == 0:
        terra(ic, 11)
        with ic.cosa(-3, -7) as s:            # i tetti sbarrati
            s.r(-9, 8, 2.2, 14, "acciaio", b=1), s.r(7, 8, 2.2, 14, "acciaio", b=1), s.r(-14, -9, 28, 17, "bianco", b=1.4, t=0.6), s.p([(-11, 5), (-11, -1), (-8, -1), (-8, -4), (-5, -7), (-2, -4), (-2, 0), (1, 0), (1, -3), (3, -5), (5, -3), (5, 1), (8, 1), (8, -2), (11, -2), (11, 5)], NERO, s=0)
            for x, y in ((-6, -2), (-6, 1), (2, 1), (8, 1), (-10, 2)):
                s.d(x, y, AMBRA, 1, 2)
            s.l(-12.4, 6.4, 12.4, -7.6, 2.4, ROSSO, s=0)
        with ic.cosa(1, 15, 0.86) as s:
            etype(s)
    elif g == 1:
        suolo(ic, 5, c(VERDE, 6), c(VERDE, 10))
        with ic.cosa(-9, -6) as s:
            cartello(s, 0, 0, 9)
        with ic.cosa(10, 0) as s:             # una pecora, e nessun altro
            for x in (-3, 0, 4, 6):
                s.r(x - 0.8, 2, 1.8, 4, "nero", b=1, t=1.6)
            s.nuvola([(-3, -1, 3.6), (0, -3, 3.8), (4, -3, 3.8), (6.4, -0.4, 3.2), (2, 0.6, 3.6)], "bianco", b=3, t=0.6), s.piena([(-9, -3), (-7, -6), (-3.6, -5), (-4, -1), (-7, 0.4), (-9, -0.6)], "nero", b=2, t=2), s.d(-7, -4, BIANCO), s.l(-4, -5.4, -2, -4, 1.6, "nero", t=2)
        with ic.cosa(1, 16, 0.86) as s:
            etype(s)
        scia(ic, ((3, -12, 11), (6, -9, 8)))
    elif g == 2:
        with ic.cosa(-3, 0, rot=-7) as s:     # la prima pagina
            s.r(-14, -14, 26, 29, "carta", b=1, t=-0.6), s.r(-15, -15, 26, 29, "bianco", b=1.2, t=0.6), s.r(-12, -12.6, 20, 4, NERO, s=0), s.r(-10, -11.4, 16, 1.4, BIANCO, s=0), s.r(-12, -6.6, 20, 10, c(ASFALTO, 11), s=0)
            for y, w in ((5.4, 9), (7.6, 9), (9.8, 7)):
                s.r(-12, y, w, 1, c(ASFALTO, 9), s=0), s.r(-1, y, w, 1, c(ASFALTO, 9), s=0)
        with ic.cosa(-5, 3, 0.44, rot=-7, ombra=False) as s:
            etype(s, "nero")
        with ic.cosa(9, 6) as s:              # e la gomma fresca d'inchiostro
            s.e(0, 0, 10, mat="gomma", b=2.4, t=0.4)
            for i in range(16):
                x, y = giro(0, 0, 9.4, i * 22.5)
                s.d(x - 0.5, y - 0.5, MAT["gomma"][6])
            s.e(0, 0, 6, mat="argento", b=1.4, t=0.6), s.e(0, 0, 4.8, mat=NERO, s=0)
            for i in range(6):
                s.l(*giro(0, 0, 5, i * 30), *giro(0, 0, 5, i * 30 + 180), 1, "argento", s=0)
            s.e(0, 0, 1.6, mat="argento", b=1)
    else:
        with ic.cosa(0, 1) as s:
            s.e(0, 0, 16.4, mat="argento", b=1.8), s.e(0, 0, 14, mat="nero", b=1, t=0.4)
            g_ = lambda v: 140 + v / 160 * 260
            s.a(0, 0, 12, g_(148), g_(164), 2.4, "rosso", s=0, t=1)
            for v in range(0, 161, 20):
                x, y = giro(0, 0, 11.6, g_(v))
                s.d(x - 1, y - 1, BIANCO, 2, 2)
            s.l(*giro(0, 0, 4, g_(156) + 180), *giro(0, 0, 11, g_(156)), 2, "arancio", s=0, t=1), s.e(0, 0, 2.6, mat="argento", b=1.4), s.t(0, -5.4, "150", BIANCO), scritta(s, -2.4, 7.6, "MPH", ACQUA)
        luccica(ic, 14, 10, 2, AMBRA)


def nota_(ic, x, y, mat="giallo", doppia=False):
    """Una nota, o due legate."""
    with ic.cosa(x, y, ombra=False) as s:
        s.e(-1, 3, 2.2, 1.7, mat, b=1.4, t=0.6), s.r(0.4, -5, 1.4, 8, mat, b=1, t=0.6)
        if doppia:
            s.e(5, 2, 2.2, 1.7, mat, b=1.4, t=0.6), s.r(6.4, -6, 1.4, 8, mat, b=1, t=0.6), s.p([(0.4, -5), (7.8, -6), (7.8, -3.6), (0.4, -2.6)], mat, b=1, t=0.6)
        else:
            s.p([(1.4, -5), (4.4, -2.4), (4, 0), (1.4, -2.4)], mat, b=1, t=0.6)


def campana(s, x, y, k=1.0):
    """La campana del carburatore: lucida, con il pomello d'ottone in cima. La bocca è in y."""
    s.e(x, y + 0.6 * k, 2 * k, mat="ottone", b=1.4), s.piena([(x - 6.6 * k, y), (x - 5 * k, y - 3 * k), (x - 4.2 * k, y - 9 * k), (x, y - 12 * k), (x + 4.2 * k, y - 9 * k), (x + 5 * k, y - 3 * k), (x + 6.6 * k, y)], "argento", b=3), s.r(x - 6.4 * k, y - 2.4 * k, 12.8 * k, 1.2, MAT["argento"][1], s=0), s.r(x - 1.8 * k, y - 15 * k, 3.6 * k, 3.6 * k, "ottone", b=1.2)


def etype_quarto(ic, g):
    """L'ingranaggio di prima che fischia, le tre campane in fila, la bocca davanti, i due coperchi della bialbero."""
    if g == 0:
        with ic.cosa(-5, 2) as s:
            s.p([giro(0, 0, 12.4 if i % 4 in (0, 1) else 9.4, i * 9 + 4) for i in range(40)], "acciaio", b=2.4, t=0.8), s.e(0, 0, 6.8, mat="acciaio", b=1.4, t=-0.4), s.e(0, 0, 5, mat="ottone", b=1.4), s.t(0.4, 0.4, "1", NERO, 1)
        nota_(ic, 9, -9, "giallo", True), nota_(ic, 13, 5, "turchese")
    elif g == 1:
        with ic.cosa(0, 0) as s:
            s.r(-18, -13, 36, 3, "ottone", b=1.2)
        for x, y, a in ((-11.6, 9, 12), (0, 9.4, 0), (11.6, 9, -12)):
            with ic.cosa(x, y, 0.86, rot=a) as s:
                s.r(-0.8, -23, 1.6, 9, "ferro", b=1, t=1), campana(s, 0, 0)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:       # le fughe della strada
            for a in range(190, 360, 16):
                s.l(*giro(0, 4, 15, a), *giro(0, 4, 30, a), 1, c(MARE, 9), s=0)
        with ic.cosa(0, 13, 0.98) as s:
            muso_etype(s, "verde", 1.36)
    else:
        with ic.cosa(0, 1) as s:              # dall'alto: i due coperchi, le sei candele in mezzo
            s.r(-18, -12, 36, 25, "acciaio", b=1.6), s.r(-16, -2, 32, 5, MAT["ferro"][0], s=0)
            for y in (-7, 8):
                s.r(-17.4, y - 4.4, 35, 8.8, "argento", b=3.4, rad=3.6, t=0.4), s.l(-13, y - 1.6, 12, y - 1.6, 1, BIANCO, s=0)
                for x in (-12, -4, 4, 12):
                    s.d(x - 1, y, "ottone", 2, 2), s.d(x - 1, y, MAT["ottone"][6])
            for i in range(6):
                s.d(-14 + i * 5.2, -1, BIANCO, 2, 2), s.d(-14 + i * 5.2, 1, ROSSO, 2, 1)
        luccica(ic, -14, -9, 2), luccica(ic, 13, 6, 1)


def etype_stile(ic, g):
    """Il rocchetto del filo d'oro, il manichino del sarto, la ruota a raggi con la coccarda, il cordone del museo."""
    if g == 0:
        with ic.cosa(-8, -4) as s:
            s.r(-6, -8, 12, 14, "oro", b=3), [s.r(-6, -7 + i * 2.6, 12, 1, MAT["oro"][1], s=0) for i in range(5)], s.r(-8, -11, 16, 3.4, "legno", b=1.2, t=1), s.r(-8, 5.6, 16, 3.4, "legno", b=1.2, t=1)
        with ic.cosa(ombra=False) as s:
            s.curva([(-2, 0), (3, 2), (6, -4), (10, -9), (15, -7), (13, -3)], 1.4, "oro", t=0.6)
        with ic.cosa(11, -6, rot=28) as s:    # l'ago
            s.p([(-1.2, -8), (1.2, -8), (1, 4), (0, 10), (-1, 4)], "argento", b=1), s.d(-0.5, -7, NERO, 1, 2)
        with ic.cosa(1, 17, 0.84) as s:
            etype(s, "notte", filo=True)
    elif g == 1:
        with ic.cosa(-5, 0) as s:             # il busto con mezza giacca di tweed, imbastita
            s.r(-1, 8, 2.4, 6, "legno", b=1, t=1), s.piena([(-7, 16), (-3, 13), (4, 13), (8, 16)], "legno", b=1.6, t=1), s.piena([(-3, -12), (3, -12), (4, -9), (10, -7), (11, 0), (8, 5), (8, 10), (-8, 10), (-8, 5), (-11, 0), (-10, -7), (-4, -9)], "sabbia", b=3.4, t=0.4), s.r(-2, -15, 4.4, 3, "legno", b=1.2, t=1)
            m = s.M_p(morbida([(-3, -12), (3, -12), (4, -9), (10, -7), (11, 0), (8, 5), (8, 10), (-8, 10), (-8, 5), (-11, 0), (-10, -7), (-4, -9)], True)) & (s.U < 0.4 + abs(s.V + 1) * 0.12)
            s.metti(m, "bosco", 3, t=0.4), s.metti(m & ((s.U.astype(int) + s.V.astype(int)) % 4 == 0), MAT["bosco"][1], s=0), s.p([(-4, -9), (0, 0), (-3, 1), (-7, -6)], "bosco", b=1.2, t=1)
            for y in (-4, 0, 4, 8):
                s.d(2, y, BIANCO, 1, 2)
        with ic.cosa(-5, 0) as s:             # il metro al collo
            s.via([(-3, -11), (0, -9.6), (3, -11)], 2, "giallo", t=0.6), s.via([(3, -11), (5.4, -6), (5.4, 8)], 2.4, "giallo", b=1, t=0.6), [s.d(5, y, NERO, 2, 1) for y in (-3, 0, 3, 6)]
        with ic.cosa(11, 2, rot=16) as s:     # e le forbici
            s.l(-2.6, 4, 2.6, -11, 2.2, "argento"), s.l(2.6, 4, -2.6, -11, 2.2, "argento"), s.a(-3, 7, 2.8, 0, 360, 1.8, "nero", t=2), s.a(3, 7, 2.8, 0, 360, 1.8, "nero", t=2), s.d(-0.5, -3.6, NERO)
    elif g == 2:
        suolo(ic, 11, c(VERDE, 7), c(VERDE, 11))
        with ic.cosa(-4, -1) as s:
            s.e(0, 0, 14.4, mat="gomma", b=2.4), s.e(0, 0, 11, mat="argento", b=1.6, t=0.4), s.e(0, 0, 9.4, mat=MAT["nero"][1], s=0)
            for i in range(12):
                s.l(*giro(0, 0, 2, i * 30 + 40), *giro(0, 0, 9.4, i * 30), 1, MAT["argento"][5 if i % 2 else 3], s=0)
            s.e(0, 0, 3.4, mat="argento", b=2)
            for v in (0, 180):                # il gallettone
                s.p([giro(0, 0, 1.6, v - 62), giro(0, 0, 7, v - 20), giro(0, 0, 7, v + 6), giro(0, 0, 1.6, v + 62)], "argento", b=1.4, t=0.8)
            s.e(0, 0, 1.4, mat="ottone", b=1)
        with ic.cosa(11, 3) as s:
            rosetta(s, 0, 0, 6.4, "rosso", "1")
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 11, 48, 14, "bianco", b=1, t=-1)
        with ic.cosa(0, -5) as s:             # la cornice del quadro grande quanto la parete
            s.r(-16, -10, 32, 20, "oro", b=1.6), s.r(-13.4, -7.4, 27, 15, c(MARE, 3), s=1), s.e(0, -4, 11, 3, c(MARE, 5), s=0)
        with ic.cosa(0, 7) as s:
            s.r(-19, 0, 38, 4, "bianco", b=1.2, t=0.6)
        with ic.cosa(0, 7, 0.8) as s:
            etype(s, "rosso")
        with ic.cosa(0, 0) as s:              # il cordone di velluto
            for x in (-17, 0, 17):
                s.r(x - 1, 8, 2.4, 9, "oro", b=1), s.e(x + 0.2, 7.4, 1.8, mat="oro", b=1.4)
            s.curva([(-16, 9), (-8.4, 13), (-1, 9)], 2, "granata", t=1.4), s.curva([(1, 9), (8.4, 13), (16, 9)], 2, "granata", t=1.4)


def etype_banco(ic):
    """Sui rulli, col numero che finalmente è quello."""
    with ic.cosa(0, -8) as s:
        s.r(-15, -7, 30, 15, "acciaio", b=1.6), s.r(-13, -5, 26, 11, NERO, s=0), s.t(0, 0.4, "265", VERDE_VIVO, 2)
    with ic.cosa(0, 13) as s:
        s.r(-19, -1, 38, 5, "ferro", b=1.4), [s.e(x, -0.6, 3, mat="argento", b=1.6) for x in (-14, -8, 7.4, 13.4)]
    with ic.cosa(0, 11.4, 0.84) as s:
        etype(s)
    with ic.cosa(ombra=False) as s:
        s.a(-11, 9, 7, 110, 170, 1.2, AMBRA), s.a(11, 9, 7, 10, 70, 1.2, AMBRA)


def etype_uscite(ic):
    """La lampadina accesa sopra la strada buia, e la goccia d'olio di sempre."""
    ic.alone(0, -9, 13, 2)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 12, 48, 12, c(ASFALTO, 3), s=0), s.r(-24, 12, 48, 1, c(ASFALTO, 7), s=0), s.p([(14, 5), (24, 1), (24, 14), (14, 8)], c(PAGLIA, 13), s=0)
    with ic.cosa(0, -9) as s:
        s.piena([(-3, 6), (-6.6, -1), (-5, -6.6), (0, -9), (5, -6.6), (6.6, -1), (3, 6)], "giallo", b=5, t=1.4), s.via([(-2, 4), (-2.4, -1), (0, -3), (2.4, -1), (2, 4)], 1, c(TERRA, 9), s=0), s.r(-3, 5.4, 6.4, 4.4, "acciaio", b=1.4), s.r(-3, 7, 6.4, 1, MAT["acciaio"][1], s=0)
    with ic.cosa(ombra=False) as s:
        for a in (-160, -125, -55, -20):
            s.l(*giro(0, -10, 10, a), *giro(0, -10, 13, a), 1.6, "giallo")
    with ic.cosa(-1, 13, 0.84) as s:
        etype(s)
    with ic.cosa(-1, 16, ombra=False) as s:
        s.e(0, 0, 4, 1.3, "ottone", b=1)


# ==================================================================================================== CHEVROLET CORVAIR CORSA 1965

def chiocciola_(s, mat="argento"):
    """La turbina vista di fianco: la spirale, la bocca in alto a destra."""
    s.p([(0, -13), (15, -13), (15, -5), (4, -5)], mat, b=2.4), s.r(14, -14.4, 3.4, 11, mat, b=1.4, t=0.6), s.e(-2, 1, 12.4, mat=mat, b=5)


def corvair_quarto(ic, g):
    """La chiocciola con la cuffia da notte, la chiocciola con gli occhi aperti, il manometro a dieci, il soffio che non finisce."""
    if g == 0:
        with ic.cosa(-1, 4) as s:
            chiocciola_(s), s.a(-2, 1, 8.6, 60, 330, 1.2, MAT["argento"][1], s=0)
            s.via([(-9, -1), (-7, 0.6), (-4.4, -1)], 1.6, NERO, s=0), s.via([(-0.6, -1), (2, 0.6), (4.6, -1)], 1.6, NERO, s=0), s.e(-2, 5.4, 1.6, 1.8, NERO, s=0)
        with ic.cosa(-1, -7, rot=14) as s:    # la cuffia
            s.p([(8, 3), (5, -5), (-2, -9), (-9, -7), (-13, -1), (-7, -4), (-8, 3)], "blu", b=2.4, t=0.6), s.r(-9, 1.4, 18, 3.6, "bianco", b=1.4), s.e(-13, 0, 2.2, mat="bianco", b=1.6)
        with ic.cosa(ombra=False) as s:
            s.t(7, -12.4, "Z", ACQUA), s.t(12, -14, "Z", ACQUA)
    elif g == 1:
        with ic.cosa(-3, 2) as s:
            chiocciola_(s), s.a(-2, 1, 9.4, 70, 330, 1.2, MAT["argento"][1], s=0)
            for x in (-7, 1.6):
                s.e(x, -1.4, 3.6, 4, BIANCO, s=1), s.d(x, -2, NERO, 2, 3)
            s.e(-2, 6.6, 3.4, 2.4, NERO, s=0), s.r(-4, 7.6, 4, 1, ROSSO, s=0)
        with ic.cosa(ombra=False) as s:       # l'aria che esce
            for y, w in ((-10, 4), (-6.6, 5), (-3, 4)):
                s.l(16.4, y, 16.4 + w * 0.7, y, 1.6, "acqua", t=1)
        with ic.cosa(ombra=False) as s:
            for a in (150, 220):
                s.l(*giro(-5, 3, 14.4, a), *giro(-5, 3, 17, a), 1.6, "giallo")
    elif g == 2:
        with ic.cosa(0, 1) as s:
            s.e(0, 0, 16.4, mat="argento", b=2), s.e(0, 0, 13.6, mat="nero", b=1, t=0.4), s.a(0, 0, 11.6, 150, 330, 2, "verde", s=0, t=0.6), s.a(0, 0, 11.6, 330, 395, 2, "rosso", s=0, t=1)
            for i in range(6):
                x, y = giro(0, 0, 8.8, 150 + i * 48)
                s.d(x - 0.5, y - 0.5, BIANCO, 1, 1)
            s.l(*giro(0, 0, 4, 201), *giro(0, 0, 11, 21), 2, "arancio", s=0, t=1), s.e(0, 0, 2.6, mat="argento", b=1.4), s.t(0, -5.4, "10", BIANCO), s.t(0, 8, "PSI", ACQUA)
        luccica(ic, 15, 8, 2, AMBRA)
    else:
        with ic.cosa(-14, -7) as s:           # la nuvola che gonfia le guance
            s.nuvola([(-3, -4, 5), (3, -4, 4.6), (-4, 2, 5), (3, 3, 4.6)], "bianco", b=4, t=0.4), s.e(3, 2.4, 2.8, mat="rosata", b=2, s=0), s.d(1, -3, NERO, 3, 1), s.e(7, 1, 1.8, mat="rosata", b=1.2), s.d(7, 0.6, NERO)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for q in ([(-5, -7), (3, -9), (11, -7), (18, -9)], [(-4, -5), (4, -5.4), (10, -3.4), (18, -4)], [(-5, -3), (0, -1), (5, 0), (9, -1)]):
                s.curva(q, 1.4, c(MARE, 13), s=0)
            s.r(-24, 12, 48, 12, c(ASFALTO, 4), s=0), s.r(-24, 12, 48, 1, c(ASFALTO, 8), s=0)
        with ic.cosa(2, 14, 0.86) as s:
            corvair(s)
        scia(ic, ((-19, 4, 4), (-20, 9, 4)))


def corvair_carico(ic):
    """Il tornante dall'alto, e la freccia dove sta il peso."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -24, 48, 48, c(VERDE, 5), s=0)
        for x, y in ((-12, 0), (-15, 5), (-4, 3), (12, -13), (9, 12), (-13, -13)):
            s.d(x, y, c(VERDE, 8), 2, 1)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        q = [(-26, -11), (0, -12), (9, -9), (10.6, 0), (9, 9), (0, 12), (-26, 11)]
        s.curva(q, 12.4, "bianco", b=1), s.curva(q, 10.4, c(ASFALTO, 4), s=0), s.curva(q, 1, AMBRA, s=0)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        for x, y in ((-10, -1), (-4, 0), (-15, 1)):
            abete_(s, x, y)
    with ic.cosa(10, 0) as s:                 # sale: il muso in alto, il motore in fondo
        s.r(-5, -11, 10, 22, "acqua", b=2.4, rad=2.6, t=0.6), s.p([(-4, -4), (4, -4), (3, -1), (-3, -1)], "vetro", b=1), s.r(-3, -1, 6, 5, "acqua", b=1.2, t=1.4), s.p([(-3, 4), (3, 4), (4, 6), (-4, 6)], "vetro", b=1)
        for x in (-4, 2):
            s.d(x, -11, CREMA, 2, 1), s.d(x, 9, ROSSO, 2, 1)
        s.d(-2, 7, MAT["acqua"][1], 4, 1)
    with ic.cosa(ombra=False) as s:
        freccia(s, [(-14, 17), (-9, 17), (-2, 15.6), (3, 11.6)], 4, "rosso", 6.4)

def abete_(s, x, y):
    s.p([(x - 3, y + 2), (x, y - 4), (x + 3, y + 2)], "bosco", b=1.4), s.p([(x - 2.4, y - 1), (x, y - 6), (x + 2.4, y - 1)], "bosco", b=1.4, t=0.6)


def corvair_centottanta(ic):
    """Il sei contrapposto dall'alto: tre cilindri per parte, la ventola coricata in mezzo, e il numero giusto."""
    with ic.cosa(0, -4) as s:
        for v in (-1, 1):
            s.r(v * 15 - 2.4, -11, 4.8, 23, "acciaio", b=1.6, t=0.4)
            for y in (-7.6, 0, 7.6):
                s.r(v * 10 - 4, y - 3, 8, 6.4, "argento", b=1.4)
                for i in range(3):
                    s.r(v * (8.2 + i * 2) - 0.5, y - 3, 1, 6.4, MAT["argento"][1], s=0)
        s.r(-8, -13, 16, 26, "nero", b=2.4, rad=2.4, t=1.4), s.e(0, -1, 7.6, mat="argento", b=1.4), s.e(0, -1, 6.2, mat=NERO, s=0)
        for i in range(9):
            a = i * 40
            s.p([giro(0, -1, 1.4, a - 20), giro(0, -1, 6, a), giro(0, -1, 6, a + 19), giro(0, -1, 1.4, a + 30)], "acciaio", b=1, t=1.4)
        s.e(0, -1, 2.2, mat="ottone", b=1.4)
    with ic.cosa(0, 13) as s:
        s.r(-10, -5, 20, 10, "nero", b=1.2, t=0.6), s.t(0.4, 0, "180", AMBRA)


def corvair_coda(ic):
    """Il pannello d'argento con le quattro luci tonde, il fiocco, i coriandoli."""
    for x, y, m in ((-13, -9, "rosso"), (-7, -14, "giallo"), (9, -14, "turchese"), (14, -8, "rosa"), (-3, -16, "verde"), (13, 11, "giallo"), (-10, 13, "turchese"), (4, 14, "rosso"), (-15, -3, "giallo")):
        with ic.cosa(x, y, ombra=False, filo=False) as s:
            s.d(0, 0, MAT[m][4], 2, 2)
    with ic.cosa(0, 11) as s:
        for v in (-1, 1):
            s.r(v * 14 - 2.6, -4, 5.2, 5, "gomma", b=1.4)
        s.piena([(-12, -11), (-9, -17), (9, -17), (12, -11)], "acqua", b=2), s.p([(-10, -11.4), (-8, -15.6), (8, -15.6), (10, -11.4)], "vetro", b=1, t=0.6)
        s.piena([(-19.4, -3), (-20, -9), (-16, -11.8), (0, -12), (16, -11.8), (20, -9), (19.4, -3), (0, -2.4)], "acqua", b=3), s.r(-18, -9.6, 36, 5.6, "argento", b=1.2, t=0.4)
        for x in (-15, -9.4, 9.4, 15):
            s.e(x, -6.8, 2.7, mat="rosso", b=2, t=0.8), s.d(x - 1, -8, BIANCO)
        s.r(-4.6, -8.6, 9.2, 4, "giallo", b=1), s.r(-19, -3.6, 38, 2.4, "argento", b=1.2)
    with ic.cosa(0, -6) as s:                 # il fiocco sul tetto
        for v in (-1, 1):
            s.piena([(0, 0), (v * 4, -6), (v * 9, -5.4), (v * 9, 0), (v * 5, 2)], "rosso", b=2.4, t=0.4), s.p([(0, 0), (v * 3, 1), (v * 6, 6), (v * 3, 5.4)], "rosso", b=1.2, t=-0.4)
        s.e(0, -1, 2.4, mat="rosso", b=2, t=0.8)


def corvair_cinghia(ic):
    """La cartolina di leva, e sopra la cinghia di scorta, arrotolata."""
    with ic.cosa(-1, -3, rot=-8) as s:
        s.r(-16, -11, 32, 22, "carta", b=1.2, t=0.4), s.r(-16, -11, 32, 3.4, "bosco", b=1), s.r(8, -5.4, 5.4, 6.4, "rosso", b=1), s.p(stellato(10.7, -2.2, 2, 1), CREMA, s=0), s.p(stellato(-9, -2, 5, 2.2), c(MARE, 6), s=0)
        for y, w in ((-4, 9), (-1, 8), (5, 7)):
            s.r(-2, y, w, 1, c(ASFALTO, 8), s=0)
    with ic.cosa(2, 7, rot=-18) as s:         # la cinghia: un anello largo ripiegato su un altro, i dentini, lo spago
        for x, y, a, b in ((-2, -1, 13, 7.4), (4, 2, 9, 6)):
            m = s.M_e(x, y, a, b) & ~s.M_e(x, y, a - 2.6, b - 2.4)
            s.metti(m, "gomma", 1.6, t=1.6)
            for i in range(9):
                u, v = giro(0, 0, 1, 20 + i * 40)
                s.d(x + (a - 0.8) * u - 0.5, y + (b - 0.8) * v - 0.5, MAT["gomma"][6])
        s.r(-13.4, -4, 4.4, 5, "sabbia", b=1, t=0.6), s.r(-13.4, -2, 4.4, 1, MAT["sabbia"][1], s=0)

# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("maggie", "sunny", "stubby", "sol", "nigel", "eugene",
           "pickup_quarto", "pickup_stile", "pickup_pesche", "pickup_banco", "pickup_affare", "woodie_costa", "woodie_quarto", "woodie_cavalli", "woodie_stile", "woodie_restauro",
           "willys_velocita", "willys_banco", "willys_ruote", "willys_candy", "willys_uova", "biarritz_litoranea", "biarritz_quarto", "biarritz_cavalli", "biarritz_stile", "biarritz_pegno",
           "etype_velocita", "etype_quarto", "etype_stile", "etype_banco", "etype_uscite", "corvair_quarto", "corvair_carico", "corvair_centottanta", "corvair_coda", "corvair_cinghia")
