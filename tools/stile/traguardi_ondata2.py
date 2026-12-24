#!/usr/bin/env python3
"""Le icone degli obiettivi della seconda ondata: sei rivali (Dick, John, Clyde, Robert, Chris, Jill) e sei auto (Styleline '49, Rocket 88 '49, Corvette '56, Falcon '63, Chevelle '68, GT500 '69).

Le cornici sono quelle di sempre, coccarda per i rivali e targa per le marche; gli attrezzi sono quelli di traguardi.py. Ogni rivale ha la sua cosa, ogni auto la sua sagoma:
una serie la racconta sulla strada, l'altra con un soggetto suo. Il modulo si carica da traguardi.py (le righe sono in fondo): da solo non scrive niente.
"""
import math

import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CIPRESSO, CORALLO, CREMA, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, STACCO, TERRA, TURCHESE, VERDE, VERDE_VIVO, VETRO, alloro, bandiera,
                       c, chiave, corona, corvette, di, fiamma, freccia, giro, luccica, morbida, mustang, palma, r, ruota, scacchi, stellato, terra)

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {"styleline_km": "alba", "styleline_quarto": "salotto", "vette_daytona": "alba", "falcon_montecarlo": "notte", "falcon_quarto": "strada", "chevelle_gomma": "alba", "chevelle_quarto": "ovale", "shelby_quarto": "marche"}
NOTTI = {(n, g): q for n, v in {"rocket_km": ("alba", "alba", "notte", "notte"), "rocket_vinte": ("marche", "alba", "marche", "marche"), "vette_sebring": ("alba", "alba", "notte", "marche"), "shelby_km": ("alba", "alba", "alba", "marche")}.items() for g, q in enumerate(v)}


# ---------------------------------------------------------------------------------------------------- le sei sagome: di profilo, muso a destra, ruote in y = 0, lunghe una quarantina di pixel

def giu(mat, q=2):
    """Il segno di una fuga su quella vernice."""
    return STACCO[MAT[mat][q]]


CIFRE = {"5": "####/#.../###./...#/...#/###.", "2": ".##./#..#/...#/..#./.#../####", "S": ".###/#.../.##./...#/...#/###."}


def tabella(s, x, y, testo, fondo=BIANCO, col=NERO):
    """Due cifre alte sei pixel, più leggibili di quelle di s.t, sulla loro tabella."""
    s.r(x - 6, y - 4.4, 12, 9, fondo, s=1, rad=1)
    righe = [a + "." + b for a, b in zip(CIFRE[testo[0]].split("/"), CIFRE[testo[1]].split("/"))]
    s.mappa(x - 4.5, y - 3, "/".join(righe), {"#": col})


def gomma(s, x, y=-3.8, q=4.2, cerchio="argento", fascia="bianca"):
    """Una ruota con la fascia bianca, la riga rossa o niente."""
    s.e(x, y, q, mat="gomma", b=1.6)
    s.e(x, y, q - 1.9, mat=cerchio, b=2, s=1 if fascia == "no" else 0), s.d(x - 0.5, y - 0.5, NERO)
    if fascia != "no":
        s.a(x, y, q - 1.4, 0, 360, 1, c(NEUTRO, 13) if fascia == "bianca" else c(LUCI, 3), s=0)


def styleline(s, mat="blu", tetto=None, visiera=True, fascia="bianca", ruote=True):
    """La Styleline DeLuxe del '49: alta e tonda, il parafango dietro a gobba con la lama cromata, la visiera sul parabrezza."""
    s.piena([(-14, -10.6), (-11, -16), (-6, -19.4), (1, -20), (6, -18.6), (8.6, -15), (10, -11)], tetto or mat, b=3)
    s.piena([(-20.6, -8), (-18.6, -11), (-13, -12.4), (-2, -12.2), (9, -12.8), (15.6, -12.4), (19, -10.4), (20, -7), (19.4, -3), (0, -2.4), (-19, -3), (-20.8, -5)], mat, b=3)
    s.p([(-8.6, -12.8), (-7.2, -16.4), (-4.6, -17.8), (-1.6, -17.9), (-1.6, -12.8)], "vetro", b=1), s.p([(-0.2, -12.8), (-0.2, -17.9), (4, -17.4), (6.4, -15.4), (7.4, -12.8)], "vetro", b=1)
    if visiera:
        s.p([(3.6, -18.8), (7, -18.2), (11.4, -15.4), (10.4, -14.8), (6.4, -16.6)], "argento", b=1)
    s.piena([(-18.6, -3.6), (-18, -8), (-14, -10.8), (-9, -10.4), (-5.6, -7), (-5, -3)], mat, b=2.6, t=0.4), s.p([(-6.4, -8.4), (-5, -8), (-4.4, -3), (-6, -3)], "argento", b=1)
    s.via([(-3.4, -9.8), (15, -10.2)], 1, "argento", s=0), s.l(-0.5, -12, -0.5, -4, 1, giu(mat), s=0)
    s.e(18, -9.4, 1.9, mat="argento", b=1), s.e(18.4, -9.4, 1.1, mat=CREMA, s=0), s.d(-20, -8.6, "rosso", 1, 2), s.r(16.6, -4.8, 5, 1.8, "argento", b=1), s.r(-22, -4.8, 5, 1.8, "argento", b=1)
    if ruote:
        gomma(s, -12, -3, 3.6, "granata", fascia), gomma(s, 11.6, -3.8, 4.2, "granata", fascia)


def rocket(s, mat="acqua", tetto=None, numero=None, fascia="bianca", razzo=True):
    """La Futuramic 88 del '49: il tetto a goccia corto, il baule che scende tondo, la lama bianca davanti alla ruota, il razzo sul cofano."""
    s.piena([(-12.4, -10), (-9.4, -14.6), (-4, -17.6), (2, -17.6), (6.6, -14.6), (9.4, -10.6)], tetto or mat, b=2.6)
    s.piena([(-21, -7.4), (-18, -10.6), (-12, -11.6), (-2, -11), (8, -11.6), (15, -11.8), (19.4, -10), (20.6, -7), (20, -3), (0, -2.4), (-19.6, -3), (-21.2, -5)], mat, b=3)
    s.p([(-8.6, -11.4), (-6.8, -14.6), (-4, -16), (-2, -16), (-2, -11.4)], "vetro", b=1), s.p([(-0.8, -11.4), (-0.8, -16), (2, -15.8), (5, -13.8), (6.6, -11.4)], "vetro", b=1)
    s.p([(-9, -8), (-6.6, -5), (-6, -3), (-8.8, -3)], "bianco", b=1), s.l(-1.5, -11, -1.5, -4, 1, giu(mat), s=0), s.via([(-4, -4.4), (7, -4.4)], 1, "argento", s=0)
    if razzo:
        s.p([(11, -13.4), (17, -13), (19, -12.2), (16, -11.8), (11, -12)], "argento", b=1)
    s.e(18.6, -8.8, 1.8, mat="argento", b=1), s.e(19, -8.8, 1, mat=CREMA, s=0), s.p([(-21.4, -9), (-19.6, -9.6), (-19.4, -6.8), (-21.2, -6.6)], "rosso", b=1)
    s.p([(15.6, -5.6), (22, -5), (22, -3), (15.6, -3.4)], "argento", b=1.2), s.p([(-15.6, -5), (-22.4, -5), (-22.4, -3), (-15.6, -3.2)], "argento", b=1.2)
    gomma(s, -12.4, cerchio=mat if fascia == "bianca" else "rosso", fascia=fascia), gomma(s, 12, cerchio=mat if fascia == "bianca" else "rosso", fascia=fascia)
    if numero:
        tabella(s, 0, -7.4, numero)


def vette56(s, mat="bianco", incavo="rosso", tetto=None, numero=None, fari=False, pilota=None):
    """La Corvette del '56: bassa, i parafanghi tondi, l'incavo chiaro sul fianco che si stringe verso la coda."""
    if fari:
        s.p([(18, -8.6), (28, -11.6), (28, -2), (18, -6.4)], c(PAGLIA, 13), s=0)
    if pilota:
        s.e(-3.4, -12, 3, 2, "blu", b=1), s.r(-3.4, -15, 4, 3.4, "pelle", b=1), s.piena([(-7.4, -14.4), (-6.6, -18), (-3, -19), (0.4, -17.6), (1, -15), (-3, -14.6)], pilota, b=2, t=1), s.r(-2.4, -15.4, 3.6, 1.4, NERO, s=0), s.p([(1.4, -10), (3.4, -13.6), (4.4, -13.4), (4.4, -10)], "vetro", b=1, t=1), s.piena([(-18, -9), (-12, -14), (-8, -13), (-7, -9)], mat, b=2)
    else:
        s.piena([(-10.6, -10), (-7.4, -14.6), (-2, -16), (3, -14.8), (6.4, -10.2)], tetto or mat, b=2.4), s.p([(-0.4, -10.6), (-0.4, -14.2), (2.2, -13.6), (4.4, -10.6)], "vetro", b=1), s.p([(-1.8, -10.6), (-1.8, -14.2), (-5.4, -13.6), (-7.6, -10.6)], "vetro", b=1)
    s.piena([(-21, -5.6), (-18.6, -9), (-13, -11), (-7, -10.4), (2, -10), (8, -11), (14, -11.6), (18.6, -9.8), (20.4, -7), (19.4, -3.2), (0, -2.6), (-17, -3), (-20.6, -3.8)], mat, b=2.8)
    s.piena([(8.4, -9.4), (7.4, -4.8), (2, -4.6), (-6, -7.4), (0, -9)], incavo, b=1.2, t=0.4), s.via([(8.4, -9.4), (0, -9), (-6, -7.4), (2, -4.4), (7.4, -4.4)], 1, "argento", s=0)
    s.e(18.4, -8.4, 1.9, mat="argento", b=1), s.e(18.8, -8.4, 1.1, mat=CREMA, s=0), s.d(-20, -6.8, "rosso", 2, 1), s.r(18, -5.4, 4, 1.8, "argento", b=1), s.r(-21.6, -4.2, 3.4, 1.6, "argento", b=1)
    gomma(s, -12), gomma(s, 12.6)
    if numero:
        s.e(-2.6, -6.8, 4, mat=BIANCO), s.t(-2, -6.4, numero, NERO)


def falcon(s, mat="petrolio", tetto=None, numero=None, fari=0):
    """La Falcon Sprint del '63: piccola e dritta, il tettuccio sottile da hardtop, il filo cromato sul fianco, il fanale tondo in coda."""
    for i in range(fari):
        s.p([(19, -7.4 + i * 0.6), (29, -11.6 + i * 2), (29, -5 + i * 3), (19, -5.6)], c(PAGLIA, 13), s=0)
    s.p([(-11.4, -10), (-5.6, -15.6), (3, -15.8), (4.6, -15), (8.6, -10)], tetto or mat, b=2)
    s.p([(-7.4, -10.6), (-4, -14.2), (-1.4, -14.4), (-1.4, -10.6)], "vetro", b=1), s.p([(-0.2, -14.4), (3, -14.4), (6.4, -10.6), (-0.2, -10.6)], "vetro", b=1)
    s.p([(-19.6, -9.8), (-17, -10.8), (9, -10.6), (18, -10), (19.6, -8.6), (19.4, -3.4), (17, -2.8), (-18, -2.8), (-19.8, -5)], mat, b=2.6)
    s.via([(-18.6, -7.6), (18, -8)], 1, "argento", s=0), s.via([(-17, -5.6), (17, -5.6)], 1, giu(mat, 3), s=0), s.l(-0.5, -10, -0.5, -4, 1, giu(mat), s=0)
    s.e(-19, -7.4, 1.9, mat="rosso", b=1), s.e(18.8, -7.2, 1.7, mat="argento", b=1), s.e(19.2, -7.2, 1, mat=CREMA, s=0), s.r(16.6, -4.6, 4.4, 1.6, "argento", b=1), s.r(-21, -4.6, 4.4, 1.6, "argento", b=1)
    gomma(s, -11.4, fascia="no", q=4), gomma(s, 11.8, fascia="no", q=4)
    for x in (-11.4, 11.8):
        s.a(x, -3.8, 2.6, 0, 360, 1, c(NEUTRO, 12), s=0)
    if numero:
        s.e(1.6, -7, 4.4, mat=BIANCO), s.t(2, -6.8, numero, NERO)


def chevelle(s, mat="giallo", tetto="nero", numero=None):
    """La Chevelle SS del '68: cofano lungo, fianchi larghi a bottiglia, il tetto di vinile che scivola fino al baule, la riga rossa sulle gomme."""
    s.piena([(-16, -10.4), (-9, -14.8), (-4, -16.2), (1.4, -16), (5, -13.6), (8, -10.4)], tetto, b=2.4)
    s.p([(-1.4, -14.4), (1, -14.4), (5, -10.8), (-1.4, -10.8)], "vetro", b=1), s.piena([(-2.8, -14.4), (-2.8, -10.8), (-7.6, -10.8), (-6, -13.2)], "vetro", b=1)
    s.piena([(-21, -8.6), (-17.6, -11), (-11, -11.8), (-4, -10.4), (4, -10.4), (12, -11.2), (18, -11), (21.4, -9.4), (19.6, -4), (16, -2.8), (-17, -2.8), (-20.4, -4)], mat, b=2.8)
    s.r(-6.6, -4.4, 13, 1.8, "nero", b=1, t=0.6, s=0), s.l(6.5, -10.4, 6.5, -5, 1, giu(mat), s=0), s.via([(9, -12), (14, -12.4), (17, -11.4)], 1.6, "nero", s=0)
    s.p([(-21.6, -8.4), (-19.8, -8.8), (-19.6, -6.4), (-21, -6.2)], "rosso", b=1), s.p([(20.4, -9), (21.6, -9), (20.4, -6), (19.2, -6)], "nero", b=1), s.d(19.4, -8, CREMA, 1, 2)
    s.r(17, -5.2, 4.4, 1.8, "argento", b=1), s.r(-21.6, -5.2, 4.4, 1.8, "argento", b=1)
    gomma(s, -12, fascia="rossa", q=4.4), gomma(s, 12, fascia="rossa", q=4.4)
    if numero:
        s.t(0, -7, numero, BIANCO)


def gt500(s, mat="petrolio", riga="oro", numero=None, cerchio="argento"):
    """La GT500 del '69: la fastback col labbro in coda, la bocca nera nel muso, la presa sul fianco e la striscia da un capo all'altro."""
    s.p([(-20, -11), (-9, -15.6), (-4, -16.6), (1.4, -16.4), (9, -10.8)], mat, b=2.2)
    s.p([(-3.4, -14.8), (0.8, -14.8), (6, -11.2), (-3.4, -11.2)], "vetro", b=1), s.p([(-4.8, -14.6), (-4.8, -11.2), (-8.4, -11.2), (-8, -13.2)], "vetro", b=1)
    s.piena([(-20.6, -11.4), (-13, -11.4), (-8, -10.6), (4, -10.8), (13, -10.8), (19, -9.6), (21.6, -7.4), (20.6, -4), (17, -2.8), (-17, -2.8), (-20.4, -4), (-21.4, -7.6)], mat, b=2.6)
    s.p([(-23, -13), (-17.6, -12.2), (-17, -10.8), (-21, -10.8)], mat, b=1, t=0.6)
    s.via([(-20.4, -7.6), (0, -6.6), (19, -6.6)], 1.4, riga, s=0), s.p([(-7.6, -10), (-4.6, -9.8), (-5.4, -8.6), (-7.6, -8.6)], NERO, s=0)
    s.p([(20, -8.6), (22, -7.8), (21.4, -4.6), (19.6, -4.6)], NERO, s=0), s.e(18.6, -7.4, 1.4, mat=CREMA, b=1), s.r(16.4, -4.6, 5, 1.4, "argento", b=1), s.r(-21.6, -4.8, 4.4, 1.4, "argento", b=1), s.p([(-21.8, -9.4), (-20.4, -9.6), (-20.4, -8), (-21.8, -7.8)], "rosso", b=1)
    for x in (11, 14.4):
        s.d(x, -11.4, NERO, 2, 1)
    gomma(s, -12, fascia="no", q=4.6, cerchio=cerchio), gomma(s, 12.4, fascia="no", q=4.6, cerchio=cerchio)
    if numero:
        s.e(3, -7, 4.4, mat=BIANCO), s.t(3.4, -6.6, numero, NERO)


# ==================================================================================================== I RIVALI

VITE = (".aaakbbb.", "aabbkbbcd", ".bbbbbcd.", "...abd...", "..aabcd..", "...abd...", "..aabcd..", "...abd...", "..aabcd..", "...abd...", "..aabcd..", "...abd...", "....c....")


def vite(s, x, y, verso="su", mat="argento"):
    """Una vite a testa piatta disegnata a mano: la testa in alto, a destra o a sinistra; x, y è il centro della testa."""
    m = MAT[mat]
    righe = VITE if verso == "su" else ["".join(q) for q in zip(*(VITE if verso == "sinistra" else VITE[::-1]))]
    s.mappa(x - (4.5 if verso == "su" else 1.5 if verso == "sinistra" else 11.5), y - (1.5 if verso == "su" else 4.5), righe, {"a": m[6], "b": m[4], "c": m[3], "d": m[1], "k": NERO})


def sacchetto(s, mat="sabbia", scritta="100"):
    """Il sacchetto di carta del ferramenta, col bordo tagliato a zigzag e l'etichetta."""
    s.p([(-8.6, -5), (-6.4, -3.4), (-4.3, -5), (-2.1, -3.4), (0, -5), (2.1, -3.4), (4.3, -5), (6.4, -3.4), (8.6, -5), (9.4, 12), (-9.4, 12)], mat, b=2, t=-0.4)
    s.via([(5.4, -3.4), (6.4, 4), (6, 11.4)], 1, MAT[mat][1], s=0), s.l(-7, 9.4, 5, 9.4, 1, MAT[mat][2], s=0)
    s.r(-6.6, -0.4, 12, 7.4, "carta", b=1, t=0.4), s.t(-0.4, 3.6, scritta, c(LUCI, 3))


def dick(ic, g):
    """Il sacchetto delle viti: un etto, con lo sconto dipendenti, reso e mezzo rotto, nella cornice del cliente del mese."""
    if g == 3:
        with ic.cosa(0, -3) as s:
            s.r(-14, -17, 28, 32, "oro", b=2.6, rad=1.6), s.r(-11, -14, 22, 24, c(CIPRESSO, 4)), s.r(-8, 11.4, 16, 3, "ottone", b=1, t=1), s.r(-6, 12.4, 12, 1, MAT["oro"][0], s=0)
    if g == 2:
        with ic.cosa(ombra=False) as s:
            freccia(s, [(13, -7), (9, -14), (0, -16.4), (-9, -14)], 2.8, "rosso", 4.6)
        with ic.cosa(-7, 2, 0.88, rot=-58) as s:
            sacchetto(s)
        for x, y, a in ((9, -1, "su"), (4, 6, "destra"), (6, 13, "sinistra")):
            with ic.cosa() as s:
                vite(s, x, y, a)
        return
    x, y, m = (0, -3, 0, 0)[g], (3, 3, 0, 1)[g], "oro" if g == 3 else "argento"
    for u, w in ((-8, -11), (7, -10), (0, -15)):
        with ic.cosa(x + u * (1 if g < 3 else 0.86), y + w + (0 if g < 3 else 2)) as s:
            vite(s, 0, 0, "su", m)
    with ic.cosa(x, y, 1 if g < 3 else 0.84) as s:
        sacchetto(s)
    if g == 1:
        with ic.cosa(10, 9) as s:
            s.p(stellato(0, 0, 8.4, 6.4, 11), "rosso", b=2), s.mappa(-3, -3, "##..#/##.#./..#../.#.##/#..##", {"#": BIANCO})
    if g == 3:
        with ic.cosa(10, 8) as s:
            s.p(stellato(0, 0, 7, 3), "giallo", b=2, t=0.6)


def basco(s, mat="bosco"):
    """Il basco verde, floscio da una parte, con lo scudetto."""
    s.piena([(-15.4, 3), (-16, -4), (-12, -10), (-4, -13.4), (5, -13), (11.4, -9), (14, -3), (12.4, 1), (4, 2.4), (-5, 5), (-10, 7), (-14, 6.4)], mat, b=5, t=1.4)
    s.curva([(-13, -1), (-9, -7), (-2, -10)], 1, MAT[mat][6], s=0), s.curva([(-11, 5), (-6, 0), (3, -2)], 1, MAT[mat][1], s=0)
    s.piena([(-7, 3.4), (2, 0.6), (12.4, -0.6), (13, 2), (4, 3.6), (-6, 6.4)], "nero", b=1.2, t=0.4)
    s.p([(3.4, -10), (7, -8.6), (10.6, -10), (10.6, -5), (7, -1.6), (3.4, -5)], "oro", b=1), s.p([(4.8, -8), (7, -7), (9.2, -8), (9.2, -5.4), (7, -3.4), (4.8, -5.4)], ROSSO, s=0), s.d(6.5, -6.4, BIANCO, 1, 2)


def john(ic, g):
    """Il basco del sergente: a riposo, col permesso di ventiquattr'ore, sotto il martelletto, col congedo e le medaglie."""
    if g == 1:
        with ic.cosa(3, 7, rot=-9) as s:
            s.r(-12, -6, 24, 12, "carta", b=1, t=0.4), s.t(-3, 0, "24H", c(VERDE, 5)), s.a(7, 0, 2.8, 0, 360, 1.4, ROSSO, s=0), s.d(6.5, -0.5, ROSSO)
    if g == 3:
        with ic.cosa(0, -3) as s:
            alloro(s, 0, 1, 15.4, "oro", 35, 150)
    with ic.cosa((0, -1, 0, 0)[g], (-1, -5, -5, -4)[g], (1.04, 0.94, 0.94, 0.78)[g]) as s:
        basco(s)
    if g == 0:
        with ic.cosa(0, 10) as s:             # i galloni
            for i in range(3):
                s.via([(-6, 2 - i * 2.6 + 2), (0, -1 - i * 2.6 + 2), (6, 2 - i * 2.6 + 2)], 1.6, "giallo", b=1)
    if g == 2:
        with ic.cosa(4, 12) as s:
            s.r(-11, 0.6, 15, 3.6, "mogano", b=1.4, t=1)
        with ic.cosa(3, 5, rot=-32) as s:
            s.r(1, -1.4, 15, 3, "legno", b=1.2), s.r(-5.4, -5, 9, 10, "mogano", b=2, t=1), s.r(-6, -6, 10.2, 2.4, "oro", b=1), s.r(-6, 4, 10.2, 2.4, "oro", b=1)
    if g == 3:
        for x, m, n in ((-7, "rosso", "oro"), (0, "blu", "argento"), (7, "verde", "oro")):
            with ic.cosa(x, 6) as s:
                s.r(-2.4, -2, 5, 6, m, b=1), s.r(-0.5, -2, 1, 6, BIANCO, s=0), s.p(stellato(0, 6.6, 4, 2), n, b=1.4) if x == 0 else s.e(0, 6.4, 3, mat=n, b=1.4)


def stellare(s, mat="argento"):
    """Un motore stellare a sette cilindri, visto davanti."""
    for i in range(7):
        a = -90 + i * 360 / 7
        s.l(*giro(0, 0, 5, a), *giro(0, 0, 11.4, a), 6.4, mat, b=2), s.l(*giro(0, 0, 13, a), *giro(0, 0, 13.4, a), 4, "ottone", b=1.4)
        for q in (7.4, 9.4, 11.4):
            u, v = giro(0, 0, q, a)
            s.l(*giro(u, v, 2.6, a + 90), *giro(u, v, 2.6, a - 90), 1, MAT[mat][1], s=0)
    s.e(0, 0, 5.4, mat="petrolio", b=2, t=1)


def elica(s, a, q=17, mat="legno", rotta=False):
    """L'elica a due pale con le punte gialle."""
    for v in (0, 180):
        L = lambda u, w, b=a + v: (u * math.cos(math.radians(b)) - w * math.sin(math.radians(b)), u * math.sin(math.radians(b)) + w * math.cos(math.radians(b)))
        if rotta and v:
            s.piena([L(1, -1.4), L(6, -2.8), L(10, -2), L(12, 3), L(9, 6), L(8.4, 2.4), L(5, 1.6), L(1, 1.4)], mat, b=2, t=1)
            continue
        s.piena([L(1, -1.4), L(6, -2.8), L(q - 3, -2.4), L(q, 0), L(q - 3, 1.6), L(5, 1.6), L(1, 1.4)], mat, b=2, t=1)
        s.metti(s.M_p([L(q - 3.6, -4), L(q + 1, -4), L(q + 1, 4), L(q - 3.6, 4)]), ROSSO, s=0, su=True) if mat == "legno" else None
    s.e(0, 0, 3, mat="rosso", b=2)


def clyde(ic, g):
    """Il motore stellare: con le luci di pista, con l'orologio del ritardo, con la pala piegata, con la torre di controllo."""
    if g == 2:
        with ic.cosa(ombra=False) as s:
            s.nuvola([(9, -12, 4), (13, -16, 4.6), (16, -20, 3.6), (6, -15, 3)], "nero", b=3, t=1.4)
        with ic.cosa(ombra=False) as s:
            fiamma(s, 10, -4, 13, 15)
    with ic.cosa((0, -3, -1, -6)[g], (-4, -4, -1, 0)[g], (1, 0.96, 0.96, 0.84)[g]) as s:
        stellare(s)
    with ic.cosa((0, -3, -1, -6)[g], (-4, -4, -1, 0)[g], (1, 0.96, 0.96, 0.84)[g]) as s:
        elica(s, (-62, -100, -24, -52)[g], 17, "legno" if g < 3 else "oro", g == 2)
    if g == 0:
        with ic.cosa(ombra=False) as s:
            for i, x in enumerate((-12, -6, 0, 6, 12)):
                y = 13 - abs(x) * 0.16
                s.e(x, y, 2, mat=("turchese", "giallo")[i % 2 == 0], b=1.2, t=0.6), s.d(x - 0.5, y - 1.4, BIANCO)
    if g == 1:
        with ic.cosa(9, 8) as s:
            s.e(0, 0, 8, mat="argento", b=1.8), s.e(0, 0, 6, mat="carta", b=1, t=1), s.via([(0, -4.4), (0, 0), (3.4, 1.4)], 1.2, NERO, s=0), s.l(0, 0, -2.6, 3, 1, ROSSO, s=0)
            for a in range(0, 360, 90):
                s.d(*[w - 0.5 for w in giro(0, 0, 5, a)], NERO)
    if g == 3:
        with ic.cosa(11, 1) as s:
            s.p([(-2.6, -4), (2.6, -4), (4, 13), (-4, 13)], "bianco", b=1.6), s.r(-1.6, 3, 3, 2, c(VETRO, 5), s=0), s.r(-1.6, 7, 3, 2, c(VETRO, 5), s=0)
            s.p([(-7.4, -10.6), (7.4, -10.6), (5, -4), (-5, -4)], "vetro", b=1.4, t=1.4), s.l(-2.4, -10, -1.6, -4.6, 1, MAT["bianco"][2], s=0), s.l(2.4, -10, 1.6, -4.6, 1, MAT["bianco"][2], s=0), s.p([(-8.4, -10), (-6, -13), (6, -13), (8.4, -10)], "rosso", b=1.2), s.r(-0.5, -18, 1, 5, "argento", b=1), s.d(-0.5, -19, ROSSO, 1, 2)
        with ic.cosa(ombra=False) as s:
            for q in (4.4, 7.4):
                s.a(11, -17, q, 205, 335, 1.2, ACQUA)


def occhiali(s, x, y, k=1.0, mat="nero", lente=None):
    """Gli occhiali quadrati del contabile."""
    for v in (-1, 1):
        s.r(x + v * 6.4 * k - 5 * k, y - 4 * k, 10 * k, 8 * k, mat, b=1, rad=1.4 * k, t=0.4), s.r(x + v * 6.4 * k - 3.2 * k, y - 2.4 * k, 6.4 * k, 5 * k, lente or c(VETRO, 12), s=0), s.l(x + v * 6.4 * k - 1.6 * k, y + 1.4 * k, x + v * 6.4 * k + 0.4 * k, y - 1.4 * k, 1, BIANCO, s=0)
    s.r(x - 1.6 * k, y - 2 * k, 3.2 * k, 2 * k, mat, b=1)


def robert(ic, g):
    """Il pallottoliere: una spesa in rosso, tutto in rosso, il filo che si spezza; alla fine i libri vanno sulla bilancia del tribunale."""
    if g < 3:
        with ic.cosa(0, -4, 1 if g < 2 else 1, rot=0 if g < 2 else -5) as s:
            s.r(-15, -14, 30, 25, "legno", b=2, rad=1), s.r(-12, -11, 24, 19, c(ASFALTO, 2))
            for j in range(4):
                y = -8.4 + j * 4.8
                rotto = g == 2 and j in (1, 2)
                s.r(-12, y - 0.5, 24 if not rotto else 9, 1, "argento", b=0, s=0, t=-1)
                rosse = ((), (1, 0), (), ())[j] if g == 0 else range(9)
                n, sx = ((6, 4), (5, 2), (6, 5), (5, 3))[j]
                for i in range(n if not rotto else 2):
                    x = -10.4 + i * 3.2 if i < sx else 10.6 - (n - 1 - i) * 3.2
                    m = "rosso" if i in rosse else ("sabbia", "turchese", "carta", "verde")[j]
                    s.e(x, y, 1.7, 2.2, m, b=1.4, s=1)
        if g == 2:
            with ic.cosa() as s:
                s.curva([(-3, -9), (1, -8), (3, -5)], 1, "argento"), s.curva([(-3, -3.6), (0, -2), (0, 2)], 1, "argento")
                for x, y in ((6, -4), (3, 1), (9, 3), (5, 7), (12, 9), (1, 11), (8, 13)):
                    s.e(x, y, 2.2, 1.9, "rosso", b=1.4, t=0.4)
        if g == 1:
            with ic.cosa(11, 0, rot=26) as s:
                s.r(-1.8, -14, 3.6, 17, "rosso", b=1.6), s.r(-1.8, -4, 3.6, 2, "oro", b=1), s.p([(-1.8, 3), (1.8, 3), (0, 7.6)], "oro", b=1)
        with ic.cosa(-2 if g else 0, 12) as s:
            occhiali(s, 0, 0, 0.94)
        return
    with ic.cosa(0, -2) as s:                 # la bilancia: il braccio è una riga del pallottoliere
        s.r(-1.4, -14, 2.8, 26, "oro", b=1.4), s.e(0, -15, 2.6, mat="oro", b=2), s.l(-14, -8, 14, -13, 1.4, "ottone")
        for i, u in enumerate((-10, -7, -4, 4, 7, 10)):
            s.e(u, -10.5 - u * 5 / 28, 1.8, 2.2, "rosso" if i < 3 else "turchese", b=1.4)
        for x, y in ((-13, -8), (13, -12.6)):
            s.via([(x - 5, y + 11), (x, y), (x + 5, y + 11)], 1, "oro"), s.piena([(x - 7, y + 11), (x + 7, y + 11), (x + 4, y + 14), (x - 4, y + 14)], "oro", b=1.4)
        s.r(-6, 11, 12, 2.6, "oro", b=1.2)
    with ic.cosa() as s:
        for i, m in enumerate(("rosso", "blu", "verde")):
            s.r(-18, -2 - i * 3, 11, 3, m, b=1), s.r(-8.6, -1.4 - i * 3, 1.6, 2, "carta", b=1, s=0)
        s.r(9.4, -4.6, 8, 2.4, "carta", b=1)
    with ic.cosa(0, 13) as s:
        occhiali(s, 0, 0, 0.94)


def latta(s, x, y, k=1.0, mat="rosso", scritta=True):
    """La latta dell'olio da un quarto: tonda, la fascia chiara nel mezzo."""
    w, h = 15 * k, 20 * k
    s.r(x - w / 2, y - h, w, h, mat, b=3 * k), s.r(x - w / 2, y - h * 0.72, w, h * 0.46, "carta", b=3 * k, s=0, t=0.6), s.r(x - w / 2, y - h * 0.76, w, 1, MAT["oro"][4], s=0), s.r(x - w / 2, y - h * 0.24, w, 1, MAT["oro"][4], s=0)
    s.r(x - w / 2 - 0.4, y - 1.6 * k, w + 0.8, 2 * k, "argento", b=1), s.e(x, y - h, w / 2 + 0.4, 2.4 * k, "argento", b=1.2), s.e(x, y - h, w / 2 - 1.6, 1.4 * k, MAT["argento"][2], s=0)
    if scritta:
        s.t(x + 0.5, y - h * 0.49, "OIL", c(LUCI, 3))


def astina(s, L=26):
    """L'astina dell'olio, con l'anello in alto e la punta unta."""
    s.a(0, -L / 2 - 2, 2.8, 0, 360, 1.6, "argento"), s.r(-0.8, -L / 2, 1.8, L, "argento", b=1), s.r(-1.2, L / 2 - 8, 2.6, 8, "giallo", b=1), s.r(-1.2, L / 2 - 6, 2.6, 1, NERO, s=0), s.r(-1.2, L / 2 - 3, 2.6, 1, NERO, s=0)


def chris(ic, g):
    """La latta dell'olio: col becco, con l'astina, col tagliando intero, e poi la piramide sotto il cartello delle ferie."""
    if g == 0:
        with ic.cosa(-1, 11, 1.08) as s:
            latta(s, 0, 0)
        with ic.cosa(1, -13) as s:            # il becco, piantato nel coperchio
            s.p([(-3, 4), (3, 4), (6, -1), (12, -4), (12.6, -1.6), (7.4, 2), (4, 6), (-3, 6)], "argento", b=1.4)
        with ic.cosa(ombra=False) as s:
            s.piena([(14, -15), (16, -10.4), (14, -8.4), (12, -10.4)], "giallo", b=1.6)
    elif g == 1:
        with ic.cosa(4, 11, 1.04) as s:
            latta(s, 0, 0)
        with ic.cosa(-9, -2, rot=16) as s:
            astina(s, 24)
        with ic.cosa(ombra=False) as s:
            s.piena([(-13, 11), (-11, 15), (-13, 17), (-15, 15)], "giallo", b=1.6)
    elif g == 2:
        with ic.cosa(12, -4, rot=-16) as s:
            astina(s, 22)
        with ic.cosa(-10, 1) as s:            # il filtro
            s.r(-5, -10, 10, 17, "arancio", b=2.4, rad=1.4), s.r(-5, -10, 10, 3, "nero", b=1, t=1)
            for x in (-3, 0, 3):
                s.r(x - 0.5, -5, 1, 9, MAT["arancio"][1], s=0)
        with ic.cosa(0, 10, 0.98) as s:
            latta(s, 0, 0)
        with ic.cosa(12, 11) as s:
            s.e(0, 0, 5.8, mat="verde", b=2, t=0.4), s.via([(-3, 0), (-0.8, 2.4), (3, -2.4)], 2, BIANCO, s=0)
    else:
        for x, y, m in ((-10, 13, "turchese"), (0, 13, "rosso"), (10, 13, "turchese"), (-5, 2.4, "rosso"), (5, 2.4, "turchese")):
            with ic.cosa(x, y, 0.62) as s:
                s.r(-7.5, -17, 15, 17, m, b=3), s.r(-7.5, -11.4, 15, 5.4, "carta", b=3, s=0, t=0.6), s.r(-8, -1.8, 16, 2.4, "argento", b=1), s.e(0, -17, 8, 2.6, "argento", b=1.2), s.r(-3, -9.4, 6, 1.6, MAT[m][3], s=0)
        with ic.cosa(0, -13, rot=-5) as s:    # il cartello: palma e sole
            s.via([(-7, -5), (0, -9.4), (7, -5)], 1, "argento"), s.r(-13, -6, 26, 13, "bianco", b=1.4, rad=1), s.r(-11.4, -4.4, 23, 10, c(CIELO, 8), s=0), s.r(-11.4, 2, 23, 3.6, c(MARE, 8), s=0), s.metti(s.M_e(-3, 2, 4.4) & (s.V < 2), AMBRA, s=0), s.r(-6, 3, 6, 1, CREMA, s=0)
            s.l(6, 5, 7, -1, 1.4, "legno")
            for a in (200, 240, 300, 340):
                s.l(7, -1, *giro(7, -0.4, 4.6, a), 1.4, "bosco", s=0)


def lenti(s, g):
    """Gli occhiali bianchi di Jill: tondi, grandi, e quello che ci si specchia dentro."""
    for v in (-1, 1):
        s.l(v * 14.6, -2, v * 18.4, -4.6, 2.4, "bianco", t=0.6)
        s.e(v * 8.4, 0, 8.4, mat="bianco", b=1.8, t=0.8), s.e(v * 8.4, 0, 6, mat="viola", b=6, t=0.6)
        q = s.M_e(v * 8.4, 0, 6)
        if g < 2:                             # la sera a Pacific: due palme e la notte
            s.metti(q & (s.V > 2.4), c(CIELO, 7), s=0), s.metti(q & (s.V > 4), c(MARE, 4), s=0)
        elif g == 2:                          # il traguardo che si avvicina
            k = (np.floor((s.U + 40) / 3) + np.floor((s.V + 40 + np.sin(s.U * 0.5)) / 3)).astype(int) % 2 == 0
            s.metti(q & k, BIANCO, s=0), s.metti(q & ~k, c(ASFALTO, 2), s=0)
        else:
            s.metti(q, "verde", 5, s=0, t=-0.6), s.t(v * 8.4 + 0.5 * (v > 0), 0.4, "$", CREMA)
        s.l(v * 8.4 - 4, -1, v * 8.4 - 1.6, -3.8, 1.2, BIANCO, s=0)
    s.a(0, 1, 2.6, 190, 350, 2, "bianco", t=0.8)


def labbra(s, x, y, k=1.0, aperte=0.0, storte=0.0):
    """Il rossetto di Jill."""
    P = lambda *q: [(x + u * k, y + v * k - u * storte) for u, v in q]
    if aperte:
        s.piena(P((-8, 0), (-4, -4 - aperte), (-1.4, -4.4 - aperte), (0, -3.6 - aperte), (1.4, -4.4 - aperte), (4, -4 - aperte), (8, 0), (4, 4 + aperte), (-4, 4 + aperte)), "rosso", b=2.4), s.piena(P((-5, 0), (-2, -1.4 - aperte), (2, -1.4 - aperte), (5, 0), (2, 1.4 + aperte), (-2, 1.4 + aperte)), NERO), s.piena(P((-4, -0.8), (-2, -1.4 - aperte), (2, -1.4 - aperte), (4, -0.8)), BIANCO, s=0)
        return
    s.piena(P((-8.4, 0), (-4, -2.8), (-1.6, -3.8), (0, -2.8), (1.6, -3.8), (4, -2.8), (8.4, 0), (4, 3.6), (0, 4.4), (-4, 3.6)), "rosso", b=2.6), s.via(P((-7, 0), (-2, 0.4), (0, -0.2), (2, 0.4), (7, 0)), 1, MAT["rosso"][0], s=0), s.l(*P((-3, 2))[0], *P((-0.6, 2.4))[0], 1, MAT["rosso"][6], s=0)


def jill(ic, g):
    """Gli occhiali e il rossetto: quasi un sorriso, la cena che si fredda, finalmente una sorpresa, e il conto in banca che torna."""
    with ic.cosa(0, (-8, -9, -8, -9)[g], 1 if g else 1.04) as s:
        lenti(s, g)
    with ic.cosa() as s:
        labbra(s, (0, -7, 0, -6)[g], (7, 5, 8, 5)[g], (1.1, 0.8, 0.9, 0.86)[g], 1.8 if g == 2 else 0, (0.10, 0, 0, 0.16)[g])
    if g == 1:
        with ic.cosa(6, 10) as s:             # la cena, col candelabro spento
            s.e(0, 3, 11, 3, "argento", b=1.6), s.piena([(-6, 2), (-5, -3), (0, -5), (5, -3), (6, 2)], "arancio", b=4, t=-0.4), s.l(5, -1, 9, -4, 2, "arancio"), s.e(9.6, -4.6, 1.6, mat="osso", b=1), s.d(-3, -2, CREMA, 2, 1), s.piena([(-8, 2), (-6, -0.4), (-4, 2)], "verde", b=1)
    if g == 2:
        luccica(ic, -14, 6, 2), luccica(ic, 14, 5, 3), luccica(ic, 11, 13, 1)
    if g == 3:
        with ic.cosa(0, 11) as s:             # il filo di perle
            for i in range(9):
                u, v = giro(0, -9, 14.4, 38 + i * 13)
                s.e(u, v * 0.94, 1.8, mat="bianco", b=1.4, t=0.8)
        with ic.cosa(9, 6, 0.94, rot=-38) as s:
            chiave(s, 0, 0, "oro")


# ---------------------------------------------------------------------------------------------------- i musi e le code: larghi una trentina di pixel, le ruote in y = 0

def muso_rocket(s, mat="acqua", numero=None):
    """La Rocket 88 di fronte: i fari in cima ai parafanghi e la bocca cromata larga quanto l'auto, col globo sul cofano."""
    s.r(-12.6, -4, 5, 4.4, "gomma", b=1.4), s.r(7.6, -4, 5, 4.4, "gomma", b=1.4)
    s.piena([(-9.6, -12), (-7.4, -18), (0, -20), (7.4, -18), (9.6, -12)], mat, b=2.4), s.p([(-7.4, -12.8), (-5.8, -17), (-0.6, -18), (-0.6, -12.8)], "vetro", b=1.2, t=0.6), s.p([(7.4, -12.8), (5.8, -17), (0.6, -18), (0.6, -12.8)], "vetro", b=1.2, t=0.6)
    s.piena([(-14.6, -8), (-13.4, -12), (-9, -13), (0, -14.4), (9, -13), (13.4, -12), (14.6, -8), (14, -3), (0, -2), (-14, -3)], mat, b=4)
    for v in (-1, 1):
        s.e(v * 11, -10.4, 2.7, mat="argento", b=1), s.e(v * 11, -10.4, 1.6, mat=CREMA, s=0)
    s.e(0, -5.6, 11.6, 3.4, "argento", b=1.4, t=0.6), s.e(0, -5.6, 9.6, 1.8, NERO, s=0), s.r(-9, -6, 18, 1, "argento", b=0, s=0, t=1)
    s.r(-15.4, -3.4, 30.8, 2.4, "argento", b=1.2), s.r(-6.4, -4.4, 2, 4, "argento", b=1), s.r(4.4, -4.4, 2, 4, "argento", b=1)
    if numero:
        tabella(s, 0, -13.4, numero)
    else:
        s.e(0, -10.8, 2, mat="rosso", b=1), s.d(-0.5, -11.4, BIANCO)


def muso_vette(s, mat="bianco", tetto=None, numero=None, fari=False):
    """La Corvette del '56 di fronte: i parafanghi tondi e la griglia coi denti."""
    if fari:
        for v in (-1, 1):
            s.e(v * 11.4, -8.4, 5.4, mat=c(PAGLIA, 12), s=0)
    s.r(-12.6, -4, 5, 4.4, "gomma", b=1.4), s.r(7.6, -4, 5, 4.4, "gomma", b=1.4)
    s.piena([(-8.6, -10), (-6.6, -15.4), (0, -17), (6.6, -15.4), (8.6, -10)], tetto or mat, b=2.4), s.piena([(-7, -10.6), (-5.4, -14), (0, -15), (5.4, -14), (7, -10.6)], "vetro", b=1.2, t=0.6)
    s.piena([(-15, -7), (-13.6, -10.6), (-10, -11.4), (-5.4, -10), (0, -11), (5.4, -10), (10, -11.4), (13.6, -10.6), (15, -7), (13.4, -2.6), (0, -2), (-13.4, -2.6)], mat, b=3)
    for v in (-1, 1):
        s.e(v * 11.4, -8.4, 2.5, mat="argento", b=1), s.e(v * 11.4, -8.4, 1.5, mat=CREMA, s=0), s.l(v * 9, -3, v * 15, -3.6, 2, "argento")
    s.e(0, -4.8, 8.8, 2.8, "argento", b=1, t=0.6), s.e(0, -4.8, 7.6, 1.7, NERO, s=0)
    for i in range(-3, 4):
        s.d(i * 2 - 0.5, -6.4, BIANCO, 1, 3)
    if numero:
        s.e(0, -9.4, 3.2, mat=BIANCO, s=1), s.t(0.5, -9, numero, NERO)


def muso_gt(s, mat="giallo", mat2=None, narici=True, denti=False):
    """La GT500 di fronte: la bocca nera coi fari dentro, i cinque sfoghi sul cofano."""
    s.r(-13, -4, 5, 4.4, "gomma", b=1.4), s.r(8, -4, 5, 4.4, "gomma", b=1.4)
    for v, m in ((-1, mat), (1, mat2 or mat)):
        meta = (s.U < 0) if v < 0 else (s.U >= 0)
        s.metti(s.M_p([(-9.4, -12), (-7, -18), (-5, -19), (5, -19), (7, -18), (9.4, -12)]) & meta, m, 2, s=0)
        s.metti(s.M_p(morbida([(-15.4, -7), (-14.4, -11), (-9.4, -13), (0, -13.6), (9.4, -13), (14.4, -11), (15.4, -7), (14.6, -2.6), (0, -2), (-14.6, -2.6)], True)) & meta, m, 3, s=0)
    s.p([(-7.6, -12.8), (-5.8, -17.4), (5.8, -17.4), (7.6, -12.8)], "vetro", b=1.4, t=0.6)
    s.r(-13.4, -9.4, 26.8, 4.6, NERO, s=1), s.r(-13.4, -9.4, 26.8, 1, "argento", b=0, s=0), s.r(-8, -7.6, 16, 1, c(ASFALTO, 5), s=0), s.r(-8, -5.8, 16, 1, c(ASFALTO, 5), s=0)
    for v in (-1, 1):
        s.e(v * 10.8, -7, 2.4, mat="argento", b=1), s.e(v * 10.8, -7, 1.5, mat=CREMA, s=0)
    s.r(-15.4, -4.6, 30.8, 1.8, "argento", b=1.2), s.r(-8, -2.6, 16, 1.6, NERO, s=0), s.mappa(3, -8.4, ".ab/ab./.ab", {"a": MAT["argento"][5], "b": MAT["argento"][3]})
    if denti:
        for v in (-1, 1):
            s.p([(v * 7, -5), (v * 3.6, -5), (v * 5, 2.4)], "osso", b=1), s.d(v * 5 - 0.5, 3.4, VERDE_VIVO, 1, 2)
    if narici:
        for x, y in ((-6.5, -11.4), (-3.5, -12.4), (-0.5, -12.4), (2.5, -12.4), (5.5, -11.4)):
            s.d(x, y, NERO, 2 if x != -0.5 else 1, 1)


def muso_chevelle(s, mat="giallo", strisce=True, sigla=True):
    """La Chevelle SS di fronte: quattro fari nella griglia nera e le strisce sul cofano."""
    s.r(-13, -4, 5, 4.4, "gomma", b=1.4), s.r(8, -4, 5, 4.4, "gomma", b=1.4)
    s.p([(-9, -12), (-6.6, -18), (-5, -18.8), (5, -18.8), (6.6, -18), (9, -12)], "nero", b=2, t=0.8), s.p([(-7.4, -12.4), (-5.6, -17), (5.6, -17), (7.4, -12.4)], "vetro", b=1.4, t=0.6)
    s.piena([(-15.4, -8), (-14.6, -11), (-9, -12.6), (0, -13), (9, -12.6), (14.6, -11), (15.4, -8), (14.6, -3), (0, -2.4), (-14.6, -3)], mat, b=3)
    if strisce:
        for v in (-1, 1):
            s.p([(v * 1.4, -12.8), (v * 4.4, -12.8), (v * 5.4, -9.6), (v * 1.6, -9.6)], "nero", b=1, t=0.6, s=0)
    s.r(-14.4, -9.4, 28.8, 4.4, NERO, s=1), s.r(-14.4, -9.4, 28.8, 1, "argento", b=0, s=0)
    for x in (-12.4, -8.6, 8.6, 12.4):
        s.e(x, -7, 1.9, mat="argento", b=1), s.e(x, -7, 1.1, mat=CREMA, s=0)
    if sigla:
        s.r(-5, -10.6, 10, 7, NERO, s=1), s.mappa(-3.5, -9.4, "###.###/#...#../###.###/..#...#/###.###", {"#": BIANCO})
    s.r(-15.6, -5 if not sigla else -4.2, 31.2, 2.4, "argento", b=1.2)


def muso_gto(s, mat="blu"):
    """La GTO del '66 di fronte: la griglia divisa e i fari uno sull'altro."""
    s.r(-13, -4, 5, 4.4, "gomma", b=1.4), s.r(8, -4, 5, 4.4, "gomma", b=1.4)
    s.p([(-9, -13), (-6.6, -18.4), (6.6, -18.4), (9, -13)], mat, b=2), s.p([(-7.4, -13), (-5.6, -17), (5.6, -17), (7.4, -13)], "vetro", b=1.4, t=0.6)
    s.r(-14.6, -13, 29.2, 10.4, mat, b=2.6, rad=2)
    for v in (-1, 1):
        s.r(v * 5.6 - 4, -9.6, 8, 4.6, NERO, s=1), s.r(v * 5.6 - 4, -7.6, 8, 1, c(ASFALTO, 6), s=0)
        for y in (-10, -6.2):
            s.e(v * 12, y, 2, mat="argento", b=1), s.e(v * 12, y, 1.2, mat=CREMA, s=0)
    s.r(-15.4, -4.4, 30.8, 2.4, "argento", b=1.2)


def coda_falcon(s, mat="petrolio", accese=True):
    """La Falcon da dietro: i due fanali tondi, grandi, e il nome sul baule."""
    s.r(-13, -4, 5, 4.4, "gomma", b=1.4), s.r(8, -4, 5, 4.4, "gomma", b=1.4)
    s.p([(-10, -12.6), (-7, -18.8), (-5, -19.6), (5, -19.6), (7, -18.8), (10, -12.6)], mat, b=2), s.p([(-8, -12.8), (-5.8, -17.6), (5.8, -17.6), (8, -12.8)], "vetro", b=1.4, t=0.4)
    s.r(-15.4, -13, 30.8, 10.4, mat, b=2.6, rad=2), s.r(-8, -11.6, 16, 7, c(ASFALTO, 2), s=1)
    s.mappa(-6.5, -10.4, "##.###.##..##./#..#.#.#.#.#.#/##.#.#.##..#.#/#..#.#.#.#.#.#/#..###.#.#.##.", {"#": BIANCO})
    for v in (-1, 1):
        s.e(v * 11.4, -8.6, 3.7, mat="argento", b=1), s.e(v * 11.4, -8.6, 2.7, mat="rosso", b=2, t=1 if accese else -1, s=0), s.d(v * 11.4 - 1, -9.6, BIANCO if accese else CORALLO)
    s.r(-15.8, -4.6, 31.6, 2.4, "argento", b=1.2)


def coda_chevelle(s, mat="giallo", accese=True):
    """La Chevelle da dietro: la fascia nera coi due fanali lunghi."""
    s.r(-14, -4, 6, 4.4, "gomma", b=1.4), s.r(8, -4, 6, 4.4, "gomma", b=1.4)
    s.p([(-10, -12), (-7, -17.6), (-5, -18.4), (5, -18.4), (7, -17.6), (10, -12)], "nero", b=2, t=0.8), s.p([(-8, -12.4), (-5.8, -16.6), (5.8, -16.6), (8, -12.4)], "vetro", b=1.4, t=0.4)
    s.piena([(-15.6, -9), (-14.6, -12), (-8, -12.8), (0, -13), (8, -12.8), (14.6, -12), (15.6, -9), (15, -3), (0, -2.6), (-15, -3)], mat, b=2.6)
    s.r(-14, -9.4, 28, 3.4, NERO, s=1)
    for v in (-1, 1):
        s.r(v * 10.4 - 3.4, -9, 6.8, 2.6, ROSSO if accese else c(LUCI, 2), s=0), s.r(v * 10.4 - 3, -8.6, 3, 1, CORALLO if accese else c(LUCI, 3), s=0)
    s.r(-5, -11, 10, 7, NERO, s=1), s.mappa(-3.5, -9.8, "###.###/#...#../###.###/..#...#/###.###", {"#": BIANCO}), s.r(-15.8, -5.4, 31.6, 2.4, "argento", b=1.2)


# ==================================================================================================== LE AUTO: LE SERIE

def suolo(ic, y=13, tono=None, riga=None):
    """Un terreno che non è asfalto: sabbia, neve, prato."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, y, 48, 24, tono, s=0), s.r(-24, y, 48, 1, riga, s=0)


def scia(ic, righe, col=BIANCO):
    """I segni della velocità: (x, y, lunghezza)."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        for x, y, w in righe:
            s.r(x, y, w, 1, col, s=0)


def styleline_km(ic, g):
    """Al mercato sotto la tenda, in giro per la contea, con le spazzole sul tetto, e la milionesima col fiocco e lo striscione."""
    if g == 0:                                # la tenda a strisce del mercato e le cassette
        with ic.cosa(0, 0, dentro=ic.dentro) as s:
            s.r(-17, -8, 1.8, 22, "legno", b=1), s.r(15.4, -8, 1.8, 22, "legno", b=1)
            for i in range(7):
                s.piena([(-19 + i * 5.5, -16), (-13.5 + i * 5.5, -16), (-13.5 + i * 5.5, -8), (-16.2 + i * 5.5, -6), (-19 + i * 5.5, -8)], "rosso" if i % 2 == 0 else "bianco", b=1)
    if g == 1:                                # il granaio rosso e il silo sulla collina
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.e(-6, 14, 22, 11, "verde", b=3), s.e(16, 14, 14, 8, "bosco", b=3, t=0.6)
        with ic.cosa(-9, 0, dentro=ic.dentro) as s:
            s.r(-6, -9, 11, 11, "rosso", b=1), s.p([(-7.4, -8.6), (-5, -13), (-0.5, -15.4), (4, -13), (6.4, -8.6)], "granata", b=1), s.r(-2, -5, 4, 6, "bianco", b=0), s.r(6.6, -12, 5, 14, "argento", b=2), s.e(9.1, -12, 2.6, 2.2, "argento", b=1.4, t=1)
    terra(ic)
    if g == 3:
        with ic.cosa(0, -10) as s:            # lo striscione
            s.r(-18, -4.4, 36, 9, "rosso", b=1.4), s.t(0.5, 0.2, "1000000", CREMA)
    with ic.cosa(0, 14, 0.92 if g in (0, 3) else 0.96) as s:
        styleline(s, ("blu", "verde", "sabbia", "oro")[g], "bianco" if g == 1 else None)
    if g == 2:                                # le spazzole legate sul tetto
        for x, y, m, a in ((-7, -9.4, "legno", -6), (3, -9.6, "rosso", 5)):
            with ic.cosa(x, y, rot=a) as s:
                s.r(-6, -4, 11, 3, m, b=1.2, rad=1)
                for i in range(6):
                    s.r(-5.4 + i * 1.9, -1, 1.2, 4, "carta", b=0, s=0)
        with ic.cosa(12, -9, rot=24) as s:
            s.r(-0.8, -7, 1.8, 11, "legno", b=1), s.e(0, -6, 2.8, 4, "bianco", b=1.6)
    if g == 3:
        for x, y, k in ((-15, -2, "giallo"), (-9, 0, "turchese"), (14, -1, "rosa"), (17, 4, "giallo"), (-18, 4, "rosa"), (9, -3, "bianco")):
            ic.pixel(x, y, MAT[k][5]), ic.pixel(x + 1, y, MAT[k][4])


def stufa(s, accesa=False, testa=False):
    """La stufa di ghisa col sei sullo sportello: il sei in linea della Chevrolet lo chiamavano «stovebolt»."""
    for x in (-8.4, 8.4):
        s.p([(x - 1.8, 9), (x + 1.8, 9), (x + (2.6 if x > 0 else -0.6), 14), (x + (0.6 if x > 0 else -2.6), 14)], "ferro", b=1, t=1)
    s.r(-10.4, -7, 20.8, 17, "ferro", b=3, rad=1.6, t=1), s.r(-12, 8, 24, 2.4, "ferro", b=1, t=2)
    if testa:                                 # la testa lucida, con le sei candele
        s.r(-12, -10, 24, 4, "argento", b=1.4, t=0.6)
        for i in range(6):
            s.r(-10.6 + i * 3.9, -13, 1.6, 3.4, "bianco", b=0.6)
    else:
        s.r(-12, -9, 24, 2.8, "ferro", b=1, t=2)
    s.r(-7.4, -4.4, 14.8, 11, "ferro", b=1.4, t=2.4, rad=1.4), s.r(-5.6, -3, 11.2, 8, c(TERRA, 11) if accesa else NERO, s=1)
    if accesa:
        s.metti(s.M_e(0, 3.4, 6, 4.4) & s.M_r(-5.6, -3, 11.2, 8), AMBRA, s=0)
    s.t(0.5, 1, "6", NERO if accesa else c(NEUTRO, 10)), s.r(7.4, 0, 2, 2, "ottone", b=1)


def styleline_quarto(ic, g):
    """La stufa di ghisa: spenta in salotto col gatto, accesa, con la testa lucida, lanciata sui pattini."""
    if g == 3:
        scia(ic, ((-19, -9, 6), (-19, -4, 4), (-19, 2, 5), (-19, 7, 3)))
    if g < 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-19, 13.4, 38, 4, "mogano", b=1, t=0.6)
        with ic.cosa(-2 if g == 0 else 0, 0) as s:   # il tubo
            s.r(-2.4, -17, 5, 9, "ferro", b=1.6, t=1.4), s.r(-3.2, -12, 6.6, 1.8, "ferro", b=1, t=2.4)
        with ic.cosa(-2 if g == 0 else 0, 0) as s:
            stufa(s, g > 0, g > 1)
        if g == 0:
            with ic.cosa(12, 8) as s:         # il gatto che dorme
                s.e(0, 3, 6, 3.4, "arancio", b=2), s.e(-4, 1.6, 2.8, mat="arancio", b=1.4, t=0.6), s.p([(-6.4, 0), (-6, -2.4), (-4.4, -0.6)], "arancio"), s.p([(-3.6, -0.6), (-2, -2.4), (-1.6, 0)], "arancio"), s.l(-5.4, 2, -4, 2, 1, NERO, s=0), s.curva([(5, 4), (3, 6.4), (-2, 6)], 1.6, "arancio", t=0.8)
        if g == 1:
            with ic.cosa(ombra=False) as s:
                s.nuvola([(16, -16, 2), (18, -18, 2.4)], "nuvola", b=2)
            with ic.cosa(8, -9) as s:         # il bollitore
                s.a(0, -5, 4, 200, 340, 1.4, "nero", t=1.6), s.piena([(-4.4, 0), (-5, -3), (-3, -6), (3, -6), (5, -3), (4.4, 0)], "turchese", b=2.4), s.p([(4, -1.6), (7.6, -5.6), (8.4, -4.4), (5, 0)], "turchese", b=1)
            with ic.cosa(-14, 13) as s:       # la legna
                for x, y in ((-2.4, 0), (2.4, 0), (0, -3.6)):
                    s.e(x, y, 2.4, mat="legno", b=1), s.e(x, y, 1.2, mat="sabbia", b=0, s=0)
        if g == 2:
            luccica(ic, -11, -10, 2), luccica(ic, 13, -7, 1)
        return
    with ic.cosa(ombra=False) as s:           # il fuoco dal tubo, tirato indietro dal vento
        s.piena([(5, -9), (2, -14), (-4, -16), (-2, -13.4), (-12, -15), (-7, -12), (-17, -10.4), (-8, -8.4), (-13, -5), (-2, -5)], c(LUCI, 3)), s.piena([(4, -9), (0, -12.4), (-3, -12), (-10, -11), (-4, -9), (-8, -7), (0, -6)], AMBRA, s=0)
    with ic.cosa(3, 2, 0.86, rot=-7) as s:
        stufa(s, True, True)
    with ic.cosa(1, 14) as s:                 # i pattini della slitta
        s.via([(-17, 1.4), (11, 1.4), (16, -1), (18, -5), (16, -7.4)], 2, "rosso", b=1), s.r(-9, -2.4, 2, 4, "rosso", b=1), s.r(6, -2.4, 2, 4, "rosso", b=1)


def rocket_km(ic, g):
    """La 88 come un razzo: sulla rampa, al decollo, in orbita, intorno alla Luna."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-20, 13, 40, 6, c(ASFALTO, 5), s=0), s.r(-20, 13, 40, 1, c(ASFALTO, 8), s=0)
        with ic.cosa(12, 0) as s:             # il traliccio
            s.r(-3, -14, 1.8, 28, "rosso", b=1), s.r(3, -14, 1.8, 28, "rosso", b=1)
            for i in range(4):
                s.l(-2, -13 + i * 7, 4, -7 + i * 7, 1, "rosso", s=0), s.r(-3, -14 + i * 7, 7, 1.2, "rosso", b=0)
        with ic.cosa(6, 0, 0.72, rot=-90) as s:
            rocket(s, "acqua")
        with ic.cosa(-13, -7) as s:
            s.r(-4.4, -6, 9, 12, "nero", b=1.4, rad=1), s.t(0.5, 0.4, "3", AMBRA, 2)
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, 13, 6), (-8, 15, 6), (0, 16, 5), (8, 16, 4), (-18, 6, 4)], "nuvola", b=4)
        with ic.cosa(-12, 9, rot=48) as s:
            s.piena([(-5, -4), (5, -4), (3, 4), (0, 11), (-3, 4)], c(LUCI, 3)), s.piena([(-3, -4), (3, -4), (0, 7)], AMBRA, s=0)
        with ic.cosa(5, 2, 0.84, rot=-42) as s:
            rocket(s, "rosso")
    elif g == 2:
        with ic.cosa(-2, 10, dentro=ic.dentro) as s:     # la Terra
            s.e(0, 6, 15, mat="blu", b=8, t=0.6)
            q = s.M_e(0, 6, 15)
            for p in ([(-10, 0), (-4, -7), (2, -6), (0, -1), (-4, 1), (-5, 6), (-9, 5)], [(5, -3), (10, -4), (13, 3), (9, 7), (6, 3)]):
                s.metti(s.M_p(morbida(p, True)) & q, "verde", 2, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for i in range(9):
                u, v = giro(-2, 13, 24, 196 + i * 8)
                s.d(u, v, AVORIO)
        with ic.cosa(2, 0, 0.8, rot=12) as s:
            rocket(s, "argento", "rosso")
    else:
        with ic.cosa(-3, -2) as s:            # la Luna
            s.e(0, 0, 14, mat="osso", b=7)
            for x, y, q in ((-6, -5, 3), (4, -8, 2), (7, -1, 2.4), (-8, 3, 1.8)):
                s.e(x, y, q, mat=MAT["osso"][2], s=0), s.e(x + 0.6, y + 0.6, q - 0.8, mat=MAT["osso"][3], s=0)
        with ic.cosa(ombra=False) as s:       # la scia che le gira attorno
            s.a(-3, -2, 17, 95, 235, 1.8, ACQUA)
        with ic.cosa(ombra=False) as s:
            s.piena([(-14, 3), (-21, 8), (-13, 8)], AMBRA)
        with ic.cosa(4, 12, 0.86, rot=-6) as s:
            rocket(s, "oro", "granata")


def rocket_vinte(ic, g):
    """Il muso con la bocca cromata: la prima coccarda, la spiaggia di Daytona, gli scacchi, l'alloro del '49."""
    if g == 1:
        suolo(ic, 7, MAT["sabbia"][4], MAT["sabbia"][6])
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-20, -3, 40, 10, c(MARE, 6), s=0), s.r(-20, 5, 40, 2, BIANCO, s=0), s.r(-14, 0, 8, 1, c(MARE, 9), s=0), s.r(9, -1, 7, 1, c(MARE, 9), s=0), s.e(13, -10, 4, mat=AMBRA, s=0)
    else:
        terra(ic)
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            bandiera(s, -14, 14, 13, 10, 29), bandiera(s, 14, 14, 13, 10, 29, verso=-1)
    if g == 3:
        with ic.cosa() as s:
            alloro(s, 0, 0, 16.4, "oro", 35, 156)
        with ic.cosa(0, -12) as s:
            s.r(-6, -4, 12, 8.4, "rosso", b=1.4, rad=1), s.t(0.5, 0.4, "49", CREMA)
    if g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, 12, 3.4), (-11, 14, 3), (15, 12, 3.4), (11, 14, 3)], "sabbia", b=2, t=1)
    with ic.cosa(0, 14, (1.04, 0.96, 1, 0.86)[g]) as s:
        muso_rocket(s, ("acqua", "verde", "rosso", "nero")[g], "22" if g else None)
    if g == 0:
        with ic.cosa(11, -8) as s:            # la prima coccarda
            s.p([(-3.4, 2), (0, 3), (-2, 9), (-5, 8)], "blu", b=1), s.p([(0, 3), (3.4, 2), (5, 8), (2, 9)], "blu", b=1), s.p(stellato(0, 0, 6, 4.8, 9), "blu", b=1.6, t=1), s.e(0, 0, 3.6, mat="bianco", b=1), s.t(0.5, 0.4, "1", c(LUCI, 3))


def vette_daytona(ic, g):
    """La Corvette sulla spiaggia: il miglio, gli spruzzi, il vento in poppa, Duntov col casco bianco."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-20, 1, 40, 9, c(MARE, (6, 5, 5, 6)[g]), s=0)
        for x, y, w in ((-16, 3, 6), (2, 2, 8), (12, 5, 6), (-6, 6, 5)):
            s.r(x, y, w, 1, c(MARE, 9), s=0)
        s.r(-20, 9, 40, 1, BIANCO, s=0), s.r(-20, 10, 40, 10, MAT["sabbia"][4 if g != 1 else 2], s=0), s.r(-20, 14, 40, 1, MAT["sabbia"][5 if g != 1 else 3], s=0)
    if g == 0:
        with ic.cosa(13, 0) as s:             # il cartello del miglio
            s.r(-1, -8, 2, 20, "legno", b=1), s.r(-6, -14, 11, 9, "bianco", b=1.2, rad=1), s.t(0, -9.4, "1", c(LUCI, 3)), s.r(-4, -12.6, 2, 1, NERO, s=0), s.r(2, -12.6, 2, 1, NERO, s=0)
    if g == 2:
        with ic.cosa(-11, -9) as s:           # la nuvola che soffia
            s.nuvola([(-4, 0, 4.4), (0, -2.4, 4.6), (4, 0, 4), (0, 2, 4)], "nuvola", b=4), s.d(1, -2, NERO, 1, 2), s.d(4, -2, NERO, 1, 2), s.e(6.4, 1.6, 1.6, mat="rosa", b=1)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.curva([(-2, -12), (5, -13), (11, -11), (18, -12)], 1.4, ACQUA), s.curva([(-2, -8), (6, -9), (12, -7), (18, -8)], 1.4, BIANCO), s.curva([(-2, -4), (4, -5), (11, -3)], 1.4, ACQUA)
    if g == 3:
        scia(ic, ((-19, -12, 9), (-6, -14, 14), (9, -11, 9), (-19, -8, 5)))
    if g:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            if g == 1:                        # l'acqua si alza a punte dietro la ruota
                s.p([(-4, 14), (-20, 14), (-20, 1), (-18, 4), (-17, -5), (-14.6, 1), (-12, -8), (-10.6, 0), (-7, -4), (-6, 4)], "acqua", b=1.6, t=1.2), s.p([(-7, 13), (-17, 13), (-17, 4), (-15, 7), (-12.4, 0), (-11, 6), (-8, 3)], BIANCO, s=0)
            else:
                s.nuvola([(-17, 12, 3), (-19, 8, 3.4), (-14, 14, 2.6)], "sabbia", b=2, t=1)
    if g == 1:
        for x, y in ((-18, -8), (-13, -7), (-9, -5), (-7, -1), (-15, -11), (-10, -10)):
            ic.pixel(x, y, BIANCO), ic.pixel(x, y + 1, ACQUA)
    with ic.cosa((-1, 1, 1, 1)[g], 15, 0.96) as s:
        vette56(s, ("rosso", "turchese", "blu", "bianco")[g], ("carta", "bianco", "argento", "blu")[g], numero="6" if g == 3 else None, pilota="bianco" if g == 3 else None)


def casco(s, mat="bianco"):
    """Un casco da corsa degli anni '50, con gli occhialoni."""
    s.piena([(-6, 1), (-6, -4), (-2, -7.4), (3, -7), (6, -3), (6.4, 1)], mat, b=3), s.r(-6, 0.4, 12.6, 1.8, "cuoio", b=1), s.r(-1, -3, 8, 3.6, "nero", b=1, rad=1), s.r(0, -2.4, 5.6, 2, c(VETRO, 12), s=0), s.p([(-6, 2), (-1, 2), (-2.4, 6), (-5, 6)], "cuoio", b=1)


def vette_sebring(ic, g):
    """La griglia coi denti alla Dodici Ore: il primo turno, il cambio di pilota, la nona piazza, la pagina di giornale."""
    if g == 3:                                # la pagina della pubblicità
        with ic.cosa(0, 0, rot=-3) as s:
            s.r(-16, -16, 32, 32, "carta", b=1.4, t=0.8), s.r(-13.4, -13.6, 27, 18, c(CIELO, 6), s=1), s.r(-13.4, 0.4, 27, 4, c(ASFALTO, 5), s=0), s.metti(s.M_e(7, -7, 5) & s.M_r(-13.4, -13.6, 27, 14), AMBRA, s=0)
            for i, k in enumerate(("##./#.#/##./#.#/#.#", "###/#../##./#../###", ".#./#.#/###/#.#/#.#", "#../#../#../#../###")):
                s.mappa(-12 + i * 4, 6.4, k, {"#": NERO})
            s.r(-12, 12.8, 15, 1, MAT["carta"][1], s=0)
        with ic.cosa(0, 3, 0.8) as s:
            muso_vette(s, "bianco", "blu")
        with ic.cosa(12, 10) as s:
            s.p(stellato(0, 0, 6.4, 5, 10), "oro", b=2), s.t(0.5, 0.4, "1", NERO)
        return
    terra(ic)
    if g == 0:
        with ic.cosa(0, -9) as s:             # l'orologio: dodici ore da fare
            s.e(0, 0, 7.6, mat="oro", b=1.6), s.e(0, 0, 5.8, mat="carta", b=1, t=1), s.l(0, 0, 0, -4.4, 1, NERO, s=0), s.l(0, 0, 2.6, 1.4, 1, ROSSO, s=0)
            for a in range(0, 360, 90):
                s.d(*[w - 0.5 for w in giro(0, 0, 5, a)], NERO)
    if g == 2:
        with ic.cosa(12, -4) as s:            # la lavagna dei box
            s.r(-1, 4, 2, 14, "legno", b=1), s.r(-6.4, -11, 12.4, 16, "legno", b=1, rad=1), s.r(-5, -9.6, 9.6, 13, c(CIPRESSO, 2), s=0), s.t(0.4, -2.8, "9", BIANCO, 2)
    with ic.cosa((0, 0, -3)[g], 14, (1.06, 1, 0.98)[g]) as s:
        muso_vette(s, "bianco", numero="1", fari=g == 2)
    if g == 1:
        with ic.cosa(-10, -9) as s:
            casco(s, "bianco")
        with ic.cosa(10, -9, flip=True) as s:
            casco(s, "rosso")
        with ic.cosa(ombra=False) as s:
            s.p([(-2.4, -12), (0.4, -12), (0.4, -13.6), (3.4, -11), (0.4, -8.6), (0.4, -10), (-2.4, -10)], "giallo", b=0.6)


def pino(s, x, y, h=16, neve=True):
    """Un abete, con la neve sui rami."""
    s.r(x - 0.8, y - 3, 1.8, 3, "legno", b=1)
    for i in range(3):
        w, v = h * (0.36 - i * 0.08), y - 2 - i * h * 0.24
        s.p([(x - w, v), (x, v - h * 0.42), (x + w, v)], "bosco", b=1)
        if neve:
            s.p([(x - w * 0.5, v - h * 0.21), (x, v - h * 0.42), (x + w * 0.5, v - h * 0.21), (x, v - h * 0.14)], "bianco", b=0.6, s=0)


def falcon_montecarlo(ic, g):
    """I due fanali tondi sulla neve: la prova speciale, il tornante di ghiaccio, la notte del Turini, il Principato."""
    neve = MAT["nuvola"]
    if g < 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:    # le Alpi
            for x, h, w in ((-12, 17, 12), (4, 21, 14), (17, 15, 10)):
                s.p([(x - w, 8), (x, 8 - h), (x + w, 8)], "petrolio" if g == 2 else "vetro", b=1.4), s.p([(x - w * 0.36, 8 - h * 0.64), (x, 8 - h), (x + w * 0.36, 8 - h * 0.64), (x + 1.6, 8 - h * 0.54), (x - 1.4, 8 - h * 0.7)], "nuvola" if g != 2 else "acqua", b=0.8, s=0)
        suolo(ic, 7, neve[4 if g != 2 else 2], neve[6 if g != 2 else 4])
    else:                                     # il casinò, il mare, i fuochi
        with ic.cosa(0, 2, dentro=ic.dentro) as s:
            s.r(-17, -8, 34, 14, "carta", b=1.4), s.r(-14, -14, 7, 8, "carta", b=1.4), s.r(7, -14, 7, 8, "carta", b=1.4), s.p([(-15, -13.4), (-10.5, -18), (-6, -13.4)], "verde", b=1), s.p([(6, -13.4), (10.5, -18), (15, -13.4)], "verde", b=1), s.e(0, -8, 6, 5, "verde", b=2)
            for x in (-14, -9, 7, 12):
                s.r(x, -5, 2.4, 5, AMBRA, s=0)
            s.r(-11.5, -11.6, 2, 3, AMBRA, s=0), s.r(9.5, -11.6, 2, 3, AMBRA, s=0)
        terra(ic)
    if g in (1, 2):
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            pino(s, -16, 10, 17 if g == 1 else 20)
            if g == 2:
                pino(s, 16, 10, 18)
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # i fari aprono la strada
            for v in (-1, 1):
                s.p([(v * 5, 3), (v * 19, -9), (v * 19, -2)], c(PAGLIA, 9), s=0), s.p([(v * 3, 3), (v * 7, -16), (v * 14, -13)], c(PAGLIA, 11), s=0)
    with ic.cosa(0, 15, 1) as s:
        coda_falcon(s, ("bianco", "bianco", "bianco", "rosso")[g])
    if g == 0:
        with ic.cosa(12, -9) as s:            # il cronometro
            s.r(-1.2, -8, 2.6, 3, "argento", b=1), s.e(0, 0, 6, mat="oro", b=1.6), s.e(0, 0, 4.4, mat="carta", b=1, t=1), s.l(0, 0, 2, -3, 1, ROSSO, s=0)
    if g == 1:
        with ic.cosa(12, -8) as s:            # il cartello del tornante
            s.r(-0.8, 2, 1.8, 9, "acciaio", b=1), s.p([(0, -8.4), (8.4, 0), (0, 8.4), (-8.4, 0)], "giallo", b=1.4), s.via([(-2.4, 4), (-2.4, -2), (0, -4), (2.6, -2), (2.6, 1)], 1.6, NERO, s=0), s.p([(0.4, 0.6), (4.8, 0.6), (2.6, 3.6)], NERO, s=0)
    if g < 3:
        for x, y in (((-14, -9), (-5, -13), (3, -8), (-9, -3), (17, 1)), ((-7, -12), (0, -8), (-12, -14), (4, -14), (-4, -4)), ((-8, -14), (0, -13), (8, -14), (-17, -8), (18, -9)))[g]:
            ic.pixel(x, y, BIANCO)
    if g == 3:
        for x, y, k in ((-1, -13, CORALLO), (4, -15, AMBRA), (-17, -13, ACQUA)):
            for a in range(0, 360, 60):
                u, v = giro(x, y, 3, a)
                ic.pixel(u, v, k)
            ic.pixel(x, y, BIANCO)


def rapace(s, mat="legno"):
    """Il falco posato, di tre quarti: petto macchiato, mustacchi scuri, becco giallo."""
    s.p([(-3, 9), (3, 9), (1.6, 16), (-3, 16)], mat, b=1, t=-0.6)
    s.piena([(-8, -3), (-5, -8), (4, -8), (8, -3), (7.4, 6), (3, 12), (-3, 12), (-7.4, 6)], "carta", b=4)
    for x, y in ((-2, 0), (2, 0), (0, 3), (-3, 5), (3, 5), (0, 7.6)):
        s.d(x - 0.5, y, MAT[mat][1], 1, 2)
    for v in (-1, 1):
        s.piena([(v * 5, -8), (v * 9.4, -4), (v * 9.6, 5), (v * 6, 13), (v * 5, 6), (v * 6, 0)], mat, b=2)
    s.e(0, -11, 6.6, 6, mat, b=3), s.piena([(-4, -9.4), (0, -11), (4, -9.4), (3, -5.6), (-3, -5.6)], "carta", b=1.4, s=0)
    for v in (-1, 1):
        s.e(v * 3, -11, 1.8, mat=AMBRA, s=1), s.d(v * 3 - 0.5, -11.6, NERO, 1, 2), s.l(v * 4.4, -9, v * 4, -6, 1.2, MAT[mat][0], s=0)
    s.p([(-1.6, -10), (1.6, -10), (0.8, -7), (-0.4, -6)], "giallo", b=1)
    for v in (-1, 1):
        s.r(v * 2.6 - 1.4, 11.6, 3, 2, "giallo", b=1)


def falcon_quarto(ic, g):
    """Il falco: il pulcino che ci prova, posato sulla leva delle due marce, con l'otto cilindri rubato, in picchiata."""
    if g == 0:
        with ic.cosa(0, 12) as s:             # il nido
            s.piena([(-13, -3), (13, -3), (10, 4), (-10, 4)], "legno", b=3)
            for i in range(6):
                s.l(-12 + i * 4, -2 + i % 2, -7 + i * 4, 2 - i % 2, 1, "sabbia", s=0)
        with ic.cosa(0, 0) as s:
            for v in (-1, 1):
                s.piena([(v * 5, 1), (v * 12, -8), (v * 14.6, -6), (v * 13, -2), (v * 12, 1), (v * 6, 6)], "sabbia", b=1.6)
            s.e(0, 3, 7.6, 7, "carta", b=4, t=0.6), s.e(0, -6, 6.4, mat="carta", b=3.4, t=0.8), s.e(-2.6, -6.4, 1.6, mat=NERO, s=0), s.e(2.8, -6.4, 1.6, mat=NERO, s=0), s.d(-3, -7.4, BIANCO), s.d(2.4, -7.4, BIANCO), s.p([(-1.8, -4.4), (1.8, -4.4), (0, -1.2)], "giallo", b=1)
            s.l(-1, -12, -2, -14.4, 1, "carta"), s.l(1, -12, 2.4, -14, 1, "carta")
    elif g == 1:
        with ic.cosa(0, 8.6) as s:            # la griglia con due marce sole
            s.r(-16, 0, 32, 8, "argento", b=1.6, rad=1), s.t(-10, 4, "1", NERO), s.t(11, 4, "2", NERO), s.r(-6, 3, 12, 2, NERO, s=0)
        with ic.cosa(0, 8.6) as s:
            s.r(-1.2, -4, 2.6, 8, "argento", b=1), s.e(0, -4, 4, mat="nero", b=2, t=1)
        with ic.cosa(0, -5, 0.74) as s:
            rapace(s)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # le ali aperte
            for v in (-1, 1):
                s.piena([(v * 4, -4), (v * 12, -14), (v * 18, -15), (v * 17, -9), (v * 17.4, -5), (v * 14, -4), (v * 13, 0), (v * 9, 0), (v * 5, 4)], "legno", b=2)
                for i in range(3):
                    s.l(v * (9 + i * 3), -4 - i * 2 + 2, v * (11 + i * 2.6), -10 - i, 1, MAT["legno"][1], s=0)
        with ic.cosa(0, -4, 0.8) as s:
            rapace(s)
        with ic.cosa(0, 11) as s:             # il V8 fra gli artigli
            s.p([(-6, -4), (6, -4), (8, 5), (-8, 5)], "blu", b=1.6), s.p([(-13, -3), (-6, -6), (-4, -2), (-11, 2)], "argento", b=1.4), s.p([(13, -3), (6, -6), (4, -2), (11, 2)], "argento", b=1.4)
            s.mappa(-4.5, -1.6, "#...#.###/#...#.#.#/.#.#..###/.#.#..#.#/..#...###", {"#": BIANCO})
    else:
        scia(ic, ((-19, -14, 9), (-16, -10, 8), (-19, -5, 7), (-13, 12, 6), (4, -15, 8)), ACQUA)
        with ic.cosa(-1, 0, 1, rot=40) as s:
            picchiata(s)


def chevelle_gomma(ic, g):
    """La coda della Chevelle e quello che lascia per terra: due righe, la firma, il quartiere nel fumo, la montagna di gomme."""
    suolo(ic, 2 if g != 2 else 4, c(ASFALTO, 7 if g != 1 else 9), c(ASFALTO, 11))
    y, k = (7, 4, 12, 11)[g], (0.86, 0.78, 0.92, 0.84)[g]
    if g == 2:                                # le case, che spariscono
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, h, m in ((-16, 13, "arancio"), (16, 14, "blu")):
                s.r(x - 6, 5 - h, 12, h, m, b=1), s.p([(x - 7.6, 6 - h), (x, -1 - h), (x + 7.6, 6 - h)], "granata", b=1), s.r(x - 3, 9 - h, 2, 3, AMBRA, s=0), s.r(x + 1.4, 9 - h, 2, 3, AMBRA, s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-16, 6, 6), (16, 6, 6), (-10, 0, 6), (10, 0, 6), (0, -5, 7), (-6, -9, 5), (7, -9, 5)], "nuvola", b=5)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        if g in (0, 3):
            for v in (-1, 1):
                s.p([(v * 7, y - 1), (v * 11.4, y - 1), (v * 18, 18), (v * 10.4, 18)], NERO, s=0), s.l(v * 9.6, y, v * 13.6, 18, 1, c(ASFALTO, 5), s=0)
        elif g == 1:                          # l'autografo
            giri = [(-15 + i * 0.58 - 4 * math.sin(i * 0.52), 11 + 3 * math.cos(i * 0.52) * (1 - i / 80)) for i in range(50)]
            s.via(giri, 1.6, NERO, s=0), s.via([(-14, 15.4), (14, 14.4)], 1, NERO, s=0)
    if g in (0, 1):
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, y - 2, 3.4), (15, y - 2, 3.4)] + ([(-18, y - 5, 3), (18, y - 5, 3)] if g else []), "nuvola", b=2)
    with ic.cosa(0, y, k) as s:
        coda_chevelle(s, ("giallo", "verde", "rosso", "nero")[g])
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-17, 13, 4.4), (-12, 15, 3.6), (17, 13, 4.4), (12, 15, 3.6)], "nuvola", b=3)
    if g == 3:                                # le gomme finite, in pila
        for v in (-1, 1):
            with ic.cosa(v * 15, 14, dentro=ic.dentro) as s:
                for i in range(6):
                    s.r(-4.8, -3.6 - i * 4.4, 9.6, 4.2, "gomma", b=1.6, rad=1.6, t=1), s.r(-3.6, -2.4 - i * 4.4, 7.2, 1, c(LUCI, 3), s=0)
        with ic.cosa(0, -11) as s:            # il cuore del gommista
            s.piena([(0, 5), (-6, -0.6), (-5, -4.4), (-2, -4.6), (0, -2), (2, -4.6), (5, -4.4), (6, -0.6)], "rosso", b=2.4), s.d(-4, -3, BIANCO, 1, 1)


def bigblock(s, mat="arancio", coperchi="arancio", larghe=False, filtro="argento"):
    """Il big block di fronte: il basamento, le due bancate a V coi coperchi, il filtro tondo, le pulegge, i collettori."""
    w = 1.6 if larghe else 0
    for v in (-1, 1):
        s.via([(v * 13, -1), (v * 14, 4), (v * 11, 9), (v * 10.4, 14)], 4, "ferro", b=1.6, t=1.4)
    s.p([(0, -5), (-8.6, -11.4), (-16, -4), (-8.6, 4), (-6.6, 13), (6.6, 13), (8.6, 4), (16, -4), (8.6, -11.4)], mat, b=2.6)
    for v in (-1, 1):
        s.l(v * 3, -3, v * 8, 3, 1, MAT[mat][1], s=0), s.p([(v * 7, -12 - w), (v * (9.6 + w), -14.6 - w), (v * (18.4 + w), -6), (v * 15.6, -3.2)], coperchi, b=1.8, t=0.8)
        for i in range(3):
            s.d(v * (9.6 + i * 2.6 + w * 0.5) - 0.5, -12.4 + i * 2.6 - w * 0.5, MAT[coperchi][1])
    s.r(-4.4, -11, 8.8, 7, "acciaio", b=1.4), s.e(0, -1.4, 3.6, mat="argento", b=1.4), s.e(0, -1.4, 1.4, mat="nero", b=1), s.via([(-4.8, 7), (-3.4, -1.4)], 1, NERO, s=0), s.via([(4.8, 7), (3.4, -1.4)], 1, NERO, s=0)
    s.e(0, 7.4, 5, mat="argento", b=1.6), s.e(0, 7.4, 2.2, mat="nero", b=1)
    s.r(-7.6, -15.4, 15.2, 4.8, filtro, b=1.6, rad=1.4), s.r(-7.6, -13.4, 15.2, 1.2, MAT[filtro][1], s=0), s.e(0, -16, 1.6, 1, "ottone", b=1)


def chevelle_quarto(ic, g):
    """Il 396: nudo, con le teste larghe cromate, col codice della concessionaria, coi camini da camion."""
    if g == 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, -15, 3.4), (-18, -13, 3), (15, -15, 3.4), (18, -13, 3)], "nero", b=2, t=1.6)
        with ic.cosa(dentro=ic.dentro) as s:
            for v in (-1, 1):
                s.r(v * 15.4 - 2, -13, 4, 28, "argento", b=1.6)
                for i in range(4):
                    s.r(v * 15.4 - 0.5, -8 + i * 3, 1.2, 1.4, NERO, s=0)
    with ic.cosa(0, (3, 3, -1, 2)[g], (1.02, 0.98, 0.88, 0.84)[g]) as s:
        bigblock(s, ("arancio", "arancio", "arancio", "rosso")[g], ("arancio", "argento", "argento", "oro")[g], g > 0, ("nero", "argento", "argento", "oro")[g])
    if g == 0:
        with ic.cosa(0, 14) as s:
            s.r(-8, -4, 16, 8, "nero", b=1, rad=1), s.t(0.5, 0.4, "396", BIANCO)
    if g == 2:
        with ic.cosa(0, 12.4) as s:
            s.r(-13, -5, 26, 10.4, "carta", b=1.2, rad=1), s.r(-11.6, -3.6, 23, 7.8, "carta", b=0, s=0, t=1), s.t(0.5, 0.6, "L78", c(LUCI, 3), 1)
            for x in (-11, 10):
                s.d(x, -0.6, NERO)
    if g == 3:                                # la griglia del camion
        with ic.cosa(0, 14) as s:
            s.r(-13, -3, 26, 6, "argento", b=1.2, rad=1)
            for i in range(9):
                s.r(-10 + i * 2.4, -1.6, 1, 3.4, NERO, s=0)


def shelby_km(ic, g):
    """La GT500: la chiave al posteggiatore, il circolo del golf, da una costa all'altra, sul piedistallo della collezione."""
    if g == 1:
        suolo(ic, 8, MAT["verde"][3], MAT["verde"][5])
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(12.4, -14, 1.4, 24, "bianco", b=0), s.p([(12.4, -14), (3, -10.6), (12.4, -7)], "rosso", b=1.4)
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:    # a sinistra l'oceano e la palma, a destra i grattacieli
            for x, h in ((3, 13), (8, 19), (13, 15), (17, 21)):
                s.r(x - 2.4, 13 - h, 4.8, h, "petrolio", b=1, t=0.6)
                for i in range(int(h / 4)):
                    s.d(x - 1, 15 - h + i * 3.4, AMBRA), s.d(x + 1, 15 - h + i * 3.4, AMBRA if i % 2 else c(ASFALTO, 5))
            s.e(-7, 1, 5, mat=AMBRA, s=0), palma(s, -15, 13, 21, 2)
    if g == 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for v in (-1, 1):                 # i faretti
                s.p([(v * 10 - 1.6, -14), (v * 10 + 1.6, -14), (v * 2 + 12 * v, 10), (v * 2 - 4 * v, 10)], c(VETRO, 10), s=0)
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.r(v * 10 - 2.4, -16, 5, 3, "argento", b=1)
        with ic.cosa(0, 12, dentro=ic.dentro) as s:
            s.r(-18, 0, 36, 5, "granata", b=1.4), s.r(-18, 0, 36, 1, MAT["oro"][5], s=0)
    elif g != 1:
        terra(ic)
    with ic.cosa(0, (14, 13, 14, 12)[g], (0.96, 0.92, 0.94, 0.88)[g]) as s:
        gt500(s, ("giallo", "rosso", "blu", "verde")[g], ("nero", "bianco", "bianco", "oro")[g])
    if g == 0:
        with ic.cosa(7, -10, rot=62) as s:
            chiave(s, 0, 0, "argento")
        with ic.cosa(-10, -10) as s:          # il berretto del posteggiatore
            s.piena([(-6, 0), (-8.4, -4), (-4, -6.4), (4, -6.4), (8.4, -4), (6, 0)], "rosso", b=2.4), s.r(-6, -1.4, 12, 2.4, "oro", b=0.8), s.piena([(-6.6, 1), (6.6, 1), (5, 3.8), (0, 4.8), (-5, 3.8)], "nero", b=1.2, t=1.6), s.e(0, -3.4, 1.4, mat="oro", b=1)
    if g == 1:
        with ic.cosa(0, 13) as s:
            s.e(0, 0, 2.6, mat="bianco", b=1.4, t=0.6)
    if g == 3:
        for v in (-1, 1):                     # il cordone di velluto
            with ic.cosa(v * 17, 15) as s:
                s.r(-1.2, -11, 2.4, 11, "oro", b=1), s.e(0, -11.6, 2, mat="oro", b=1)
        with ic.cosa() as s:
            s.curva([(-16, 6), (-8, 13), (0, 14.6), (8, 13), (16, 6)], 1.8, "rosso", b=1)


def shelby_quarto(ic, g):
    """La bocca nera: alle luci del semaforo, coi rapporti corti, col soffio del reattore, coi denti del cobra."""
    terra(ic)
    if g == 0:
        with ic.cosa(0, -9) as s:             # il semaforo della partenza
            s.r(-13, -5, 26, 9, "nero", b=1.4, rad=1.4, t=0.6)
            for i, k in enumerate((AMBRA, AMBRA, AMBRA, VERDE_VIVO)):
                s.e(-9 + i * 6, -0.6, 2.4, mat=k, s=0), s.d(-10 + i * 6, -2, BIANCO)
    if g == 1:
        with ic.cosa(0, -6) as s:             # la corona dei rapporti corti
            for a in range(0, 360, 30):
                s.l(*giro(0, 0, 8, a), *giro(0, 0, 11, a), 2.6, "ottone", b=1)
            s.e(0, 0, 9, mat="ottone", b=2), s.e(0, 0, 5.4, mat="acciaio", b=1.4), s.e(0, 0, 2, mat=NERO, s=0)
    if g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            for x, w, h in ((-12, 15, 24), (12, 15, 24), (0, 20, 31)):
                fiamma(s, x, 14, w, h)
    if g == 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # il cappuccio aperto dietro il tetto
            s.piena([(-6, 8), (-17, 0), (-17, -9), (-10, -15.6), (0, -17), (10, -15.6), (17, -9), (17, 0), (6, 8)], "verde", b=4)
            for v in (-1, 1):
                s.e(v * 11.6, -6, 2.8, 4, "giallo", b=1.4), s.e(v * 11.6, -6, 1.4, 2.4, NERO, s=0)
    with ic.cosa(0, 14 if g < 3 else 11, (1.06, 1.04, 1.04, 1.04)[g]) as s:
        muso_gt(s, ("giallo", "blu", "rosso", "bosco")[g], denti=g == 3)


# ==================================================================================================== LE AUTO: LE IMPRESE

def styleline_cucchiai(ic):
    """Il cucchiaio colmo d'olio sotto la biella: a 4.200 giri si pesca così."""
    with ic.cosa(4, -11) as s:                # la biella col suo cucchiaino
        s.r(-7, -10, 14, 9, "argento", b=2.6, rad=1), s.r(-7, -7.6, 14, 1, NERO, s=0), s.r(-7, -5, 14, 1, NERO, s=0), s.l(0, 0, -3, 9, 4.4, "argento", t=-0.6), s.e(-3.4, 10, 5, mat="argento", b=2, t=-0.6), s.e(-3.4, 10, 2.2, mat=NERO, s=0)
    with ic.cosa(-3, 8, rot=-24) as s:
        s.l(7, 0, 24, 0, 2.8, "argento", b=1.4), s.e(24, 0, 2.6, 2.2, "argento", b=1), s.e(-2, 0, 11, 7, "argento", b=3), s.e(-2, -0.6, 8.6, 4.8, "giallo", b=3, t=-0.4), s.l(-7, -2, -3, -3.4, 1.4, CREMA, s=0)
    with ic.cosa(ombra=False) as s:
        for x, y, k in ((-14, 15, 1), (-9, 20, 0.8), (-4, 17, 0.7)):
            s.piena([(x, y - 4 * k), (x + 2.4 * k, y + 0.6), (x, y + 2.6 * k), (x - 2.4 * k, y + 0.6)], "giallo", b=1.4)


def styleline_piombo(ic):
    """La Styleline abbassata, in fondo, con le fughe chiuse di piombo lucido, e il cannello che lo scioglie."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.r(-24, 12, 48, 14, c(ASFALTO, 4), s=0), s.r(-24, 12, 48, 1, c(ASFALTO, 8), s=0)
    with ic.cosa(-1, 14, 0.94) as s:
        styleline(s, "granata", ruote=True, visiera=False)
        for p in ([(-13, -12), (-6, -12.6), (2, -12.4), (9, -13)], [(-0.5, -11), (-0.5, -4)], [(-18, -8), (-14, -10.6), (-9, -10.2), (-6, -7)]):
            s.via(p, 1.8, "argento", b=0, s=0, t=1.4)
        for x, h in ((-10, 3), (3, 2.4), (7, 3.4)):
            s.r(x, -12.4, 1.4, h, "argento", b=0, s=0, t=1.4)
    with ic.cosa(7, -13, rot=-38) as s:       # il cannello
        s.r(2, -2.4, 11, 5, "ottone", b=2, rad=1), s.r(-4, -1.2, 7, 2.4, "ottone", b=1), s.r(5, 2, 3, 5, "rosso", b=1)
    with ic.cosa(3, -10, rot=-38) as s:
        s.piena([(2, -2.6), (2, 2.6), (-5, 1.6), (-10, 0), (-5, -1.6)], c(LUCI, 3)), s.piena([(2, -1.4), (2, 1.4), (-6, 0)], AMBRA, s=0)


def rocket_carrera(ic):
    """La 88 col 52 nel deserto messicano, fra il cactus e il sole col sombrero."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 9, 48, 16, c(TERRA, 8), s=0), s.r(-24, 9, 48, 1, AMBRA, s=0)
    with ic.cosa(4, -7) as s:                 # il sole
        s.e(0, 1, 8.4, mat="giallo", b=4), s.d(-3, 0, NERO, 2, 2), s.d(2, 0, NERO, 2, 2), s.via([(-4.4, 4), (-1.6, 3), (0, 3.6), (1.6, 3), (4.4, 4)], 1.6, "nero", s=0)
        s.e(0, -4.6, 13, 2.8, "rosso", b=1.4), s.piena([(-5, -5), (-3.4, -11), (0, -12.4), (3.4, -11), (5, -5)], "rosso", b=2.4), s.r(-5, -7, 10, 1.6, "verde", b=0, s=0, t=1), s.r(-4.6, -8.4, 9.2, 1, BIANCO, s=0)
    with ic.cosa(-14, 10) as s:               # il cactus
        s.r(-2, -18, 4.4, 19, "verde", b=2, rad=1.6), s.via([(-1, -7), (-5.4, -7), (-5.4, -12)], 2.8, "verde", b=1.2), s.via([(2, -9), (5.6, -9), (5.6, -14)], 2.8, "verde", b=1.2), s.r(-0.5, -16, 1, 15, MAT["verde"][1], s=0)
    with ic.cosa(1, 18, 0.9) as s:
        rocket(s, "blu", "bianco", "52")


def rocket_impala(ic):
    """Due palle da biliardo con l'otto: quella della 88 è arrivata sei anni prima di quella dell'Impala."""
    with ic.cosa(ombra=False) as s:           # la coda di fuoco
        s.piena([(-4, -16), (-14, -9), (-20, 2), (-12, -1), (-13, 5), (-4, 1)], c(LUCI, 3)), s.piena([(-4, -13), (-13, -6), (-15, -1), (-9, -3), (-6, 0)], AMBRA, s=0)
    with ic.cosa(12, 0) as s:
        s.e(0, 0, 6, mat="rosso", b=3), s.e(-0.4, -0.4, 3.4, mat=BIANCO, s=0), s.t(0, 0, "8", NERO)
    with ic.cosa(-1, -7) as s:
        s.e(0, 0, 10.4, mat="nero", b=5, t=1), s.e(0, 0, 6.4, mat="bianco", b=1.6, s=0, t=0.6), s.t(0.6, 0.4, "8", NERO, 2), s.l(-6.6, -5, -4, -7.4, 1.6, c(NEUTRO, 9), s=0)
    with ic.cosa(0, 18, 0.88) as s:
        rocket(s, "acqua")


def vette_resina(ic):
    """La Corvette inzaccherata dietro: dove passa la pompa torna come nuova, e sotto non c'è ruggine."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 11, 48, 14, c(TERRA, 5), s=0), s.r(-24, 11, 48, 1, c(TERRA, 8), s=0), s.e(6, 15, 13, 2, c(MARE, 8), s=0)
    with ic.cosa(-1, 14, 0.98) as s:
        vette56(s, "rosso", "bianco")
        for x, y, u, v in ((-18, -4.6, 3, 2), (-6, -4, 3.4, 1.8), (-15, -9.4, 2, 1.2), (-9, -9, 1.4, 1), (-1, -5, 1.4, 1), (-6, -13, 1.6, 1), (-20, -7, 1.2, 1)):
            s.e(x, y, u, v, "cuoio", b=1, s=0)
    with ic.cosa(12, -11, rot=-34) as s:      # la pompa
        s.r(0, -2, 8, 4, "ottone", b=1.4), s.r(-5, -1.4, 6, 2.8, "ottone", b=1), s.curva([(8, 0), (13, 0), (16, 5)], 3.4, "verde", b=1.4)
    with ic.cosa(ombra=False) as s:           # il getto si apre a ventaglio
        for u, v in ((-9, 0), (-5, 3), (0, 5)):
            s.l(7, -8, u, v, 1.8, "acqua", t=1.6, s=0)
        s.l(6, -7, -3, 2, 1, BIANCO, s=0)
    for x, y in ((-12, -3), (-8, -5), (-3, -7), (4, 1), (-14, 0), (3, -8)):
        ic.pixel(x, y, BIANCO), ic.pixel(x, y + 1, ACQUA)


def vette_sorella(ic):
    """Le due Corvette: davanti la maggiore, col fiocco; dietro la Sting Ray, che perde."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -5, 48, 30, c(ASFALTO, 5), s=0), s.r(-24, -5, 48, 1, c(ASFALTO, 9), s=0)
        for x in (-20, -8, 4, 16):
            s.r(x, 8, 6, 1, AMBRA, s=0)
    with ic.cosa(-3, -2, 0.8) as s:
        corvette(s, "argento")
    with ic.cosa(1, 18, 0.98) as s:
        vette56(s, "bianco", "rosso")
    with ic.cosa(11, 5, 0.8) as s:            # il fiocco sul cofano
        s.piena([(0, 0), (-6.4, -4.4), (-7.4, 0), (-6, 3)], "rosa", b=1.6, t=0.8), s.piena([(0, 0), (6.4, -4.4), (7.4, 0), (6, 3)], "rosa", b=1.6, t=0.8), s.e(0, 0, 2, mat="rosa", b=1.2, t=1.4)


def falcon_uscita(ic):
    """L'indicatore della benzina fermo a metà, e la Falcon che va ancora."""
    with ic.cosa(0, -3) as s:
        s.piena([(-17, 5), (-15.4, -6), (-8, -13), (0, -14.6), (8, -13), (15.4, -6), (17, 5)], "argento", b=2), s.piena([(-14.4, 3.4), (-13, -5), (-7, -10.6), (0, -12), (7, -10.6), (13, -5), (14.4, 3.4)], "nero", b=0, t=0.4)
        for i in range(9):
            a = 200 + i * 17.5
            s.l(*giro(0, 3, 13, a), *giro(0, 3, 10.4 if i % 4 else 9, a), 1.2, ROSSO if i < 2 else BIANCO, s=0)
        s.t(-8, 1, "E", CORALLO), s.t(9, 1, "F", BIANCO), s.l(0, 3, 0, -8.4, 1.8, "arancio", t=1), s.e(0, 3, 2.6, mat="argento", b=1.4)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 15, 48, 12, c(ASFALTO, 4), s=0), s.r(-24, 15, 48, 1, c(ASFALTO, 8), s=0)
    with ic.cosa(0, 17, 0.86) as s:
        falcon(s, "salvia", "bianco")


def falcon_mustang(ic):
    """Si alza la carrozzeria della Mustang e sotto c'è il telaio della Falcon."""
    with ic.cosa(ombra=False) as s:
        s.l(0, -22, 0, -17, 1.6, "acciaio"), s.via([(-11, -9), (0, -17), (9, -9)], 1.2, "acciaio")
    with ic.cosa(0, 6, 0.94) as s:            # la scocca, senza ruote
        mustang(s, "rosso")
        s.togli(s.V > -4.6), s.togli(s.M_e(-12, -3.6, 5) | s.M_e(12.4, -3.6, 5))
    with ic.cosa(ombra=False) as s:
        for v in (-1, 1):
            freccia(s, [(v * 15, 9), (v * 15, 6), (v * 15, 4)], 1.6, "giallo", 2.8)
    with ic.cosa(0, 17) as s:                 # il telaio
        s.r(-18.4, -7, 37, 3.6, "turchese", b=1.4, t=0.6), s.e(-18.6, -7, 2.4, mat="rosso", b=1, t=0.6), s.r(3, -10, 9, 4.6, "acciaio", b=1.4), s.r(5, -11.6, 5, 2, "nero", b=1, t=1), s.p([(-7, -6), (-6, -10), (-4.4, -10), (-4, -7.4), (0, -7.4), (0, -6)], "cuoio", b=1)
        for x in (-11.4, 11.6):
            gomma(s, x, -4, 4.4, fascia="bianca")


def chevelle_cugine(ic):
    """A tavola da parenti: la Chevelle, la GTO, la tovaglia a quadri e la candela."""
    with ic.cosa(-9.4, 4, 0.74) as s:
        muso_chevelle(s, "rosso", sigla=False)
    with ic.cosa(10.4, 4, 0.74) as s:
        muso_gto(s, "blu")
    with ic.cosa(0, 5) as s:                  # la tavola
        s.p([(-17, 0), (17, 0), (20, 7), (-20, 7)], "bianco", b=1), s.r(-20, 7, 40, 7, "rosso", b=1)
        q = s.M_p([(-17, 0), (17, 0), (20, 7), (-20, 7)])
        s.metti(q & ((np.floor((s.U + 40) / 3) + np.floor((s.V + 40) / 2.4)).astype(int) % 2 == 0), "rosso", 1, s=0)
        s.metti(s.M_r(-20, 7, 40, 7) & (np.floor((s.U + 40) / 3).astype(int) % 2 == 0), "bianco", 1, s=0)
        for x in (-10, 10):
            s.e(x, 3, 5, 2, "argento", b=1), s.e(x, 2.4, 3, 1.6, "arancio", b=1.4)
    with ic.cosa(0, 7) as s:
        s.e(0, 0, 3.4, 1.4, "oro", b=1), s.r(-1, -10, 2.4, 10, "bianco", b=1)
    with ic.cosa(ombra=False) as s:
        s.piena([(0, -11), (1.8, -6.4), (0, -4), (-1.6, -6.4)], AMBRA), s.d(-0.5, -7, BIANCO, 1, 2)


def chevelle_sabato(ic):
    """Il corso il sabato sera: le insegne accese e la Chevelle che passa per la ventesima volta."""
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        for x, h, w in ((-15, 25, 10), (15, 27, 10), (-5, 18, 8), (5, 20, 9)):
            s.r(x - w / 2, 9 - h, w, h, "notte" if abs(x) > 9 else "viola", b=1)
            for i in range(int(h / 4) - 1):
                for u in (-2, 1):
                    s.d(x + u, 11 - h + i * 4, AMBRA if (i * 3 + u + x) % 4 else c(CIELO, 4), 1, 2)
        s.r(-24, 9, 48, 16, c(ASFALTO, 3), s=0), s.r(-24, 9, 48, 1, c(ASFALTO, 7), s=0)
    with ic.cosa(12, -7) as s:                # l'insegna del bar: una freccia al neon
        s.r(-6, -7, 11, 8, "nero", b=1, rad=1), s.a(-1, -3, 2.6, 0, 360, 1, CORALLO, s=0), s.r(1.4, -4.4, 1, 3, CORALLO, s=0), s.via([(4.6, -10), (7, -10), (7, 5), (1, 5)], 1.4, AMBRA), s.p([(1.6, 2), (1.6, 8), (-2, 5)], AMBRA)
    with ic.cosa(-11, -9) as s:
        s.r(-6, -4.6, 12, 9.4, "nero", b=1, rad=1), s.t(0.5, 0.4, "20", ACQUA), s.r(-4.6, -3.6, 9.4, 1, TURCHESE, s=0), s.r(-4.6, 3, 9.4, 1, TURCHESE, s=0)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.p([(15, 8), (26, 6), (26, 17), (15, 11)], c(PAGLIA, 11), s=0), s.r(-14, 17, 9, 1, CORALLO, s=0), s.r(3, 18, 9, 1, TURCHESE, s=0)
    with ic.cosa(-1, 16, 0.98) as s:
        chevelle(s, "rosso")


def shelby_prese(ic):
    """Il cofano di fronte, dal parabrezza alla bocca: cinque narici che tirano aria a duecento all'ora."""
    with ic.cosa(ombra=False) as s:
        for x, y in ((-13, -19), (-5, -22), (5, -22), (13, -19)):
            s.curva([(x * 1.2, y), (x * 1.05, y + 5), (x, y + 10)], 1.6, ACQUA)
    with ic.cosa(0, 1) as s:
        s.p([(-11, -10), (-8, -16), (8, -16), (11, -10)], "vetro", b=1.6, t=1)
        s.piena([(-20, 14), (-19.4, 2), (-15, -6), (-11, -10), (0, -11), (11, -10), (15, -6), (19.4, 2), (20, 14)], "rosso", b=4, t=0.2)
        for v in (-1, 1):
            s.via([(v * 11, -9), (v * 14.4, 0), (v * 15, 7)], 1, MAT["rosso"][1], s=0)
        for x, y, q in ((-5.4, -5.4, 0.86), (5.4, -5.4, 0.86), (-9.8, 1.6, 1.06), (9.8, 1.6, 1.06), (0, 1.6, 1.06)):
            s.p([(x - 2.4 * q, y - 1 * q), (x + 2.4 * q, y - 1 * q), (x + 3.4 * q, y + 2 * q), (x - 3.4 * q, y + 2 * q)], NERO, s=1), s.r(x - 3.4 * q, y + 2 * q, 6.8 * q, 1, MAT["argento"][5], s=0)
        s.r(-18.4, 7.4, 36.8, 7.6, NERO, s=1), s.r(-18.4, 7.4, 36.8, 1.2, "argento", b=0, s=0), s.r(-11, 11, 22, 1, c(ASFALTO, 6), s=0)
        for v in (-1, 1):
            s.e(v * 14.4, 11.4, 3.4, mat="argento", b=1.2), s.e(v * 14.4, 11.4, 2.2, mat=CREMA, s=0)
        s.r(-21, 14.6, 42, 3, "argento", b=1.4)


def shelby_due(ic):
    """Metà del '69 e metà del '70: la stessa macchina, riverniciata per rivenderla."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 11, 48, 14, c(ASFALTO, 4), s=0), s.r(-24, 11, 48, 1, c(ASFALTO, 8), s=0)
    with ic.cosa(-9, -11) as s:
        s.r(-7, -5, 13.4, 11, "carta", b=1), s.r(-7, -5, 13.4, 3, "rosso", b=1), s.l(-6.4, 5.4, 6, -1.4, 1.2, CORALLO, s=0), s.t(0, 2.4, "69", NERO)
    with ic.cosa(10, -11) as s:
        s.r(-7, -5, 13.4, 11, "carta", b=1, t=1), s.r(-7, -5, 13.4, 3, "verde", b=1), s.t(0, 2.4, "70", NERO)
    with ic.cosa(0, 16, 1.06) as s:
        muso_gt(s, "sabbia", "turchese")


def picchiata(s):
    """Il pellegrino in picchiata, il muso verso destra: ali a falce raccolte all'indietro."""
    s.p([(-20, -2.4), (-9, -2.4), (-9, 2.4), (-20, 3), (-17, 0.4)], "vetro", b=1, t=0.6)
    s.piena([(6, 3), (2, 8.6), (-5, 10), (-16, 8), (-8, 6), (-4, 2)], "vetro", b=1.6)
    s.piena([(-12, 0), (-6, -4), (4, -5), (10, -4), (10, 4), (3, 5), (-6, 3.6)], "carta", b=3, t=0.4)
    for x, y in ((-6, 1.4), (-3, 2.4), (0, 1), (2, 3), (-1, 3.6), (5, 2)):
        s.l(x, y, x, y + 1, 1, MAT["vetro"][1], s=0)
    s.piena([(8, -3), (4, -9), (-4, -11), (-18, -8), (-9, -5.4), (-4, -1)], "vetro", b=2.4, t=1)
    for i in range(4):
        s.l(-12 + i * 4, -7.4 - i * 0.3, -7 + i * 3.4, -4.4, 1, MAT["vetro"][1], s=0)
    s.e(11.4, 0, 5.8, 5.2, "carta", b=2.4, t=1), s.metti(s.M_e(11.4, 0, 5.8, 5.2) & (s.V < -1.4 + (s.U - 11) * 0.12), "vetro", 2, s=0), s.p([(11, -2), (13, -2), (11.6, 3.6), (9.8, 2.6)], "vetro", b=0.6, s=0)
    s.e(13.4, -1.6, 1.9, mat=AMBRA, s=0), s.e(13.6, -1.6, 1, mat=NERO, s=0), s.piena([(16, -1.6), (19.4, -0.6), (20, 2.6), (18, 1.6), (16, 2)], "giallo", b=1)


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("dick", "john", "clyde", "robert", "chris", "jill",
           "styleline_km", "styleline_quarto", "styleline_cucchiai", "styleline_piombo", "rocket_km", "rocket_vinte", "rocket_carrera", "rocket_impala",
           "vette_daytona", "vette_sebring", "vette_resina", "vette_sorella", "falcon_montecarlo", "falcon_quarto", "falcon_uscita", "falcon_mustang",
           "chevelle_gomma", "chevelle_quarto", "chevelle_cugine", "chevelle_sabato", "shelby_km", "shelby_quarto", "shelby_prese", "shelby_due")


# COME SI COLLEGA. In traguardi.py, al posto delle righe che caricano traguardi_usato (dal commento «le icone dell'usato stanno in un modulo loro» fino a «usato_»):
#
#     # le icone dell'usato e della seconda ondata stanno in moduli loro, che prendono gli attrezzi da questo: li devono trovare sotto «traguardi» anche quando questo file è lanciato da solo
#     MODULI = ("traguardi_usato", "traguardi_ondata2")
#     sys.modules.setdefault("traguardi", sys.modules[__name__])
#     for modulo in map(__import__, MODULI):
#         for nome in ("FORMA", "SMALTO", "FONDO", "PROPRI", "NOTTI"):
#             globals()[nome].update(getattr(modulo, nome, {}))
#         globals().update({n: f for n, f in vars(modulo).items() if n in getattr(modulo, "DISEGNI", ()) or n.startswith("usato_")})
#
# e in controlla_nomi, al posto di «not in (__name__, "traguardi_usato")»:
#
#     not in (__name__, *MODULI)
