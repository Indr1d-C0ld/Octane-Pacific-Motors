#!/usr/bin/env python3
"""Le icone degli obiettivi dell'ottava ondata: sei rivali (Greta, Otto, Dottie, Madge, Fergus, Amos) e sei auto (Volkswagen Maggiolino '63, Porsche 356B '60, Austin Mini Cooper S '65,
Oldsmobile Toronado '66, Oldsmobile Jetfire '62, Ford Bronco '66).

Cornici e attrezzi sono quelli di sempre: coccarda per i rivali, targa per le marche. Ogni rivale ha la sua cosa, ogni auto la sua sagoma.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CREMA, LUCI, MARE, MAT, NERO, NEUTRO, PAGLIA, ROSSO, TERRA, VERDE, VERDE_VIVO, alloro, c, corona, fiamma, freccia, giro, luccica, moneta,
                       morbida, palma, scacchi, sole, stellato, terra)
from traguardi_ondata2 import giu, gomma, scia, suolo
from traguardi_ondata6 import v8
from traguardi_ondata7 import LETTERE

FORMA, SMALTO, FONDO = {}, {}, {}
PROPRI = {}
NOTTI = {(n, g): q for n, v in {"maggiolino_quarto": ("prato", "alba", "marche", "alba"), "maggiolino_km": ("ovale", "marche", "salotto", "prato"), "uovo_quarto": ("mare", "salotto", "marche", "fuoco"),
                              "uovo_litoranea": ("alba", "alba", "marche", "alba"), "mini_quarto": ("marche", "prato", "salotto", "mare"), "mini_passo": ("prato", "salotto", "notte", "ovale"),
                              "mini_banco": ("ovale", "marche", "prato", "salotto"), "toronado_quarto": ("mare", "salotto", "marche", "notte"), "toronado_stile": ("salotto", "marche", "alba", "ovale"),
                              "jetfire_quarto": ("marche", "salotto", "ovale", "notte"), "jetfire_km": ("mare", "marche", "salotto", "notte"), "bronco_quarto": ("prato", "alba", "salotto", "ovale"),
                              "bronco_sterrato": ("prato", "ovale", "mare", "notte"), "bronco_stile": ("mare", "ovale", "prato", "salotto")}.items() for g, q in enumerate(v)}


def scritta(s, x, y, testo, col=AVORIO):
    """x, y è il centro; lettere 3 × 5."""
    g = [LETTERE[v] for v in testo]
    u = x - (sum(len(q[0]) + 1 for q in g) - 1) / 2
    for q in g:
        s.mappa(round(u), y - 2.5, q, {"#": col})
        u += len(q[0]) + 1


def grande(s, x, y, testo, col=AVORIO):
    """Come `scritta`, a pixel doppi."""
    u = x - (sum(len(LETTERE[v][0]) + 1 for v in testo) - 1)
    for q in (LETTERE[v] for v in testo):
        s.mappa(round(u), y - 5, ["".join(z * 2 for z in riga) for riga in q for _ in (0, 1)], {"#": col})
        u += 2 * len(q[0]) + 2


# ==================================================================================================== LE SEI SAGOME: di profilo, muso a destra, ruote in y = 0

def finestre(s, *pp):
    """Vetri scuri, con un riflesso nell'angolo: staccano dai tetti chiari."""
    for p in pp:
        s.p(p, "vetro", b=1, t=-1.2)
        x, y = max(q[0] for q in p), min(q[1] for q in p)
        s.metti(s.M_p(p) & (abs((s.U - x) + (s.V - y) + 0.6) < 0.75), MAT["vetro"][4], s=0)


def ali(s, x, y, k=1.0):
    """Due ali da insetto, trasparenti e alzate."""
    for a, q in ((-122, 13), (-78, 11)):
        u, v = giro(x, y, q * k, a)
        m = s.M_l(x, y, u, v, 1.6 * k) | s.M_e((x + 3 * u) / 4, (y + 3 * v) / 4, 3.8 * k, 4.6 * k)
        s.metti(m, "acqua", 2, t=2), s.l(x, y, u, v, 1, MAT["acqua"][3], s=0)


def maggiolino(s, mat="acqua", alato=False, faro=CREMA):
    """La cupola che scende fino in coda, i parafanghi staccati, la pedana."""
    s.piena([(-16, -4), (-15.4, -9), (-11.4, -14.4), (-5, -18.4), (1.6, -18.4), (5.6, -16), (8, -11.8), (12.6, -10.6), (16, -7), (16, -4), (0, -3)], mat, b=3.4)
    finestre(s, [(-10.4, -12), (-7.4, -15.2), (-4.6, -16.6), (-4.6, -12)], [(-3, -12), (-3, -16.8), (1.6, -16.6), (4, -15), (5.6, -12)])
    s.l(-3.8, -11.4, -3.8, -4.6, 1, giu(mat), s=0), s.l(6, -11.4, 5.4, -5, 1, giu(mat), s=0), s.via([(-14, -10.6), (14, -9.6)], 1, "argento", s=0, t=0.6)
    s.piena([(-19, -3), (-17.6, -7.6), (-12.6, -9.8), (-7.6, -7), (-6, -3)], mat, b=2.4, t=0.8), s.piena([(6, -3), (7.6, -7), (12.4, -9.8), (17, -7.6), (18.4, -3)], mat, b=2.4, t=0.8)
    s.r(-7, -4, 14, 1.8, "gomma", b=1), s.e(17, -7.4, 2, mat="argento", b=1), s.d(17, -8, faro, 1, 2), s.d(-18.4, -7.4, ROSSO, 1, 2), s.r(17, -4.4, 4, 1.8, "argento", b=1), s.r(-21.4, -4.4, 4, 1.8, "argento", b=1)
    gomma(s, -12.6, -3.6, 3.9), gomma(s, 12.2, -3.6, 3.9)
    if alato:
        ali(s, -3, -17)


def porsche(s, mat="rosso"):
    """La 356: una goccia bassa, senza uno spigolo, il muso che scende tra i parafanghi."""
    s.piena([(-19, -5.6), (-17, -9), (-11, -12.6), (-5, -15.6), (1, -15.8), (5, -13.8), (8.6, -10.6), (14, -9.8), (18.2, -7), (18.4, -4), (16, -2.6), (0, -2.4), (-17, -2.8)], mat, b=3.4)
    finestre(s, [(-9.8, -10.8), (-6.8, -13), (-4, -14), (-4, -10.8)], [(-2.6, -10.8), (-2.6, -14.2), (0.8, -14.2), (3.4, -12.6), (5, -10.8)])
    s.l(-3.2, -10, -3.2, -4, 1, giu(mat), s=0), s.l(5.4, -10, 4.6, -4, 1, giu(mat), s=0), s.r(-7, -3.8, 13, 1, "argento", b=1, s=0), s.via([(-15.4, -8.4), (-10, -9.6), (-6, -8.6)], 1, MAT[mat][5], s=0)
    s.e(16.8, -7.6, 1.8, mat="argento", b=1), s.d(16.6, -8.4, CREMA, 1, 2), s.d(-18.6, -6.8, ROSSO, 1, 2), s.r(16.4, -4.4, 4, 1.6, "argento", b=1), s.r(-20.6, -4.4, 4, 1.6, "argento", b=1)
    gomma(s, -11.6, -3.5, 3.9, fascia="no"), gomma(s, 11.8, -3.5, 3.9, fascia="no")


def mini(s, mat="salvia", tetto="bianco", righe=False):
    """La scatola con le ruote agli angoli: tre metri in tutto."""
    s.p([(-13.6, -10), (-12, -17.4), (-10.6, -18.4), (2.4, -18.4), (4, -17.4), (8, -10)], tetto, b=2, t=1)
    finestre(s, [(-11.4, -11), (-10.4, -16), (-5.8, -16), (-5.8, -11)], [(-4.2, -11), (-4.2, -16), (2, -16), (5, -11)])
    s.piena([(-15, -4), (-15.4, -8), (-14, -10.8), (0, -11), (9, -11), (14, -10), (15.4, -7), (15, -3.4), (0, -3)], mat, b=2.6)
    if righe:
        for x in (-10, -2, 6):
            s.metti(s.M_r(x, -11, 4, 8), NERO, s=0, su=True)
    s.l(-5, -10.4, -5, -4, 1, giu(mat), s=0), s.l(6, -10.4, 6, -5, 1, giu(mat), s=0), s.via([(-14, -9.4), (13, -9.4)], 1, MAT[mat][6], s=0)
    s.e(14, -8, 1.9, mat="argento", b=1), s.d(14, -8.6, CREMA, 1, 2), s.d(-15, -8, ROSSO, 1, 3), s.r(13, -4.6, 4.4, 1.6, "argento", b=1), s.r(-17.4, -4.6, 4.4, 1.6, "argento", b=1)
    gomma(s, -10, -3, 3.4, fascia="no"), gomma(s, 9.8, -3, 3.4, fascia="no")


def toronado(s, mat="ottone", fumo=False):
    """Il muso a lama, i passaruota svasati, il tetto che scivola fino in coda."""
    s.piena([(-20.6, -9), (-14, -12), (-7, -15), (0, -15.4), (4.6, -13.6), (9, -10)], mat, b=2.4)
    finestre(s, [(-9.6, -10.6), (-6.4, -13.2), (-4, -13.6), (-4, -10.6)], [(-2.6, -10.6), (-2.6, -13.8), (0.6, -13.8), (5.4, -10.6)])
    s.piena([(-22, -7.4), (-19, -9.8), (-8, -9.4), (6, -9.8), (14, -10.8), (21, -9.6), (22.6, -7), (20.6, -3.4), (0, -2.6), (-19, -3), (-22, -5)], mat, b=2.6)
    for x in (-12.6, 12.6):
        s.a(x, -4.2, 6, 188, 352, 1.4, mat, t=1.8, s=0)
    s.l(-3.2, -9.4, -3.2, -4, 1, giu(mat), s=0), s.l(6.4, -9.4, 5.6, -4, 1, giu(mat), s=0), s.r(-6, -3.8, 12, 1, "argento", b=1, s=0)
    s.p([(19.4, -9.4), (22.6, -8.4), (22.6, -6), (19.4, -5.6)], "nero", b=1), s.r(18.8, -5.4, 4.6, 2, "argento", b=1), s.r(-23, -5.4, 4.6, 2, "argento", b=1), s.r(-22.4, -8, 1.6, 2, "rosso", b=1)
    gomma(s, -12.6, -4, 4.3, "ottone"), gomma(s, 12.6, -4, 4.3, "ottone")


def jetfire(s, mat="rosso"):
    """La coupé hardtop, tutta spigoli, con la fascia d'alluminio da un capo all'altro."""
    s.p([(-13, -10), (-7.4, -15.4), (2, -15.6), (8, -10)], mat, b=2)
    finestre(s, [(-9.4, -10.6), (-6, -14), (-3.4, -14), (-3.4, -10.6)], [(-2.2, -10.6), (-2.2, -14.2), (1.4, -14.2), (5.4, -10.6)])
    s.p([(-20.6, -10.2), (-16, -11), (9, -10.8), (19.6, -10.2), (20.8, -8.4), (19.6, -3), (-19.6, -3), (-21.4, -6)], mat, b=2.4)
    s.p([(-20.4, -8.8), (20, -9), (20, -6.8), (-14, -6.4), (-20.8, -6.4)], "bianco", b=1, t=0.4), s.l(-2.8, -10.4, -2.8, -4, 1, giu(mat), s=0), s.l(7, -10.4, 6.4, -4, 1, giu(mat), s=0)
    s.r(19, -9.8, 2.4, 4.6, "argento", b=1), s.d(19.4, -9, CREMA, 1, 2), s.d(-21, -8.4, ROSSO, 2, 3), s.r(17.6, -5, 4.8, 2, "argento", b=1), s.r(-22.4, -5, 4.8, 2, "argento", b=1)
    gomma(s, -12.4, -3.6, 4.1), gomma(s, 12.4, -3.6, 4.1)


def bronco(s, mat="turchese", tetto="bianco", macchie=False, ruggine=False):
    """Il cassone alto su quattro ruote grosse: il tetto avvitato, il parabrezza dritto, il muso piatto."""
    if tetto:
        s.p([(-16.4, -11), (-15.8, -22), (2.8, -22), (6.4, -11.4)], tetto, b=1.6, t=1.4)
        finestre(s, [(-13.6, -12.6), (-13.4, -17.8), (-6.4, -17.8), (-6.4, -12.6)], [(-4.4, -12.6), (-4.4, -17.8), (1.4, -17.8), (3.6, -12.6)])
    else:
        s.l(5, -12, 2.6, -19, 1.6, "argento"), s.r(-13, -14.4, 5, 3.4, "cuoio", b=1), s.r(-5, -15, 4, 4, "cuoio", b=1)
    corpo = s.M_p([(-16.6, -12.4), (14.6, -12.4), (16.6, -11), (16.6, -4.6), (-16.6, -4.6)])
    for x in (-9.4, 10):
        corpo &= ~s.M_e(x, -3.8, 5.6)
    s.metti(corpo, mat, 2.4)
    if macchie:
        for x, y, a, b in ((-15, -9, 2.6, 3), (-3, -8, 3, 2.4), (3, -11.6, 2.6, 1.6), (13.4, -8.6, 2.4, 1.8)):
            s.metti(s.M_e(x, y, a, b), NERO, s=0, su=True)
    if ruggine:
        for x, y, a, b in ((-14.4, -6, 2.4, 2), (-1.4, -5.4, 3.4, 1.6), (15, -7, 2, 2.6)):
            s.metti(s.M_e(x, y, a, b), "arancio", 1, s=0, su=True)
    s.l(-5.4, -12, -5.4, -5.4, 1, giu(mat), s=0), s.l(4.4, -12, 4.4, -5.4, 1, giu(mat), s=0)
    if not macchie:
        s.via([(-16, -10), (15, -10)], 1, "bianco", s=0)
    s.r(15.4, -11.4, 2, 5, "bianco", b=1), s.d(16, -10.6, CREMA, 1, 2), s.d(-17, -9.4, ROSSO, 1, 2), s.r(14.4, -5.6, 5, 1.8, "argento", b=1), s.r(-19, -5.6, 4.4, 1.8, "argento", b=1)
    gomma(s, -9.4, -4, 4.6), gomma(s, 10, -4, 4.6)


# ==================================================================================================== I RIVALI

def millimetrata(s, w=30, h=26):
    s.r(-w / 2, -h / 2, w, h, "bianco", b=1, t=1)
    for i in range(1, int(w // 4) + 1):
        if -w / 2 + i * 4 < w / 2 - 1:
            s.r(-w / 2 + i * 4, -h / 2 + 1, 1, h - 2, c(MARE, 13), s=0)
    for i in range(1, int(h // 4) + 1):
        if -h / 2 + i * 4 < h / 2 - 1:
            s.r(-w / 2 + 1, -h / 2 + i * 4, w - 2, 1, c(MARE, 13), s=0)


def regolo(s, x0=-18, x1=18, cursore=3):
    """Il regolo calcolatore: due staffe, l'asta che scorre, il cursore di vetro."""
    w = x1 - x0
    s.r(x0, -5, w, 10, "sabbia", b=1.2, t=0.8), s.r(x0, -1.6, w, 3.4, "bianco", b=1)
    for i in range(int(w // 3)):
        s.r(x0 + 2 + i * 3, -1, 1, 2.6, ROSSO if i % 3 == 0 else NERO, s=0)
    if cursore is not None:
        s.r(cursore - 3.4, -6.4, 6.8, 2.2, "argento", b=1), s.r(cursore - 3.4, 4.4, 6.8, 2.2, "argento", b=1), s.r(cursore - 3.4, -4.2, 1, 8.6, "argento", b=1, s=0), s.r(cursore + 2.4, -4.2, 1, 8.6, "argento", b=1, s=0), s.r(cursore - 0.5, -4.2, 1, 8.6, ROSSO, s=0)


def matita(s, col="giallo", lunga=18):
    """La punta è in 0, 0, il resto sale."""
    s.p([(0, 0), (-2, -5), (2, -5)], "sabbia", b=1), s.d(-0.5, -1.4, NERO, 1, 2), s.r(-2, -lunga, 4, lunga - 5, col, b=1.6), s.r(-2, -lunga - 2, 4, 2.4, "argento", b=1), s.r(-2, -lunga - 5, 4, 3.4, "rosa", b=1.2)


def greta(ic, g):
    """Il grafico, la misura che esce dalla barra, il manuale grigio con i segnalibri, il regolo che si arrende."""
    if g == 0:
        with ic.cosa(-1, -3, rot=-6) as s:
            millimetrata(s, 28, 26), s.r(-11, -11, 1.4, 22, NERO, s=0), s.r(-12, 9, 24, 1.4, NERO, s=0), s.l(-6, 4, 5, -5, 1, c(MARE, 7), s=0), s.e(-6, 4, 2.6, mat="blu", b=1.6), s.e(5, -5, 3, mat="rosso", b=1.6)
        with ic.cosa(5.4, -9, rot=38) as s:
            matita(s, lunga=14)
    elif g == 1:
        with ic.cosa(0, -3) as s:             # tre barre in fila, e un punto che non ne vuole sapere
            s.r(-16, -13, 32, 27, "legno", b=1.4), s.r(-14, -11, 28, 23, MAT["petrolio"][1], s=0), s.r(-11.6, -9, 1, 18, MAT["bianco"][3], s=0), s.r(-11.6, 9, 23, 1, MAT["bianco"][3], s=0)
            for x, y in ((-7, 4), (0, 2), (7, 0)):
                s.r(x - 0.5, y - 4, 1, 9, BIANCO, s=0), s.r(x - 2, y - 4, 4, 1, BIANCO, s=0), s.r(x - 2, y + 4, 4, 1, BIANCO, s=0), s.d(x - 1.5, y - 0.5, ACQUA, 3, 2)
        with ic.cosa(7, -11) as s:
            s.p(stellato(0, 0, 6.4, 3, 8), "giallo", b=1), s.e(0, 0, 3, mat="rosso", b=1.6)
    elif g == 2:
        with ic.cosa(-1, -2, rot=-8) as s:
            for x, m in ((-7, "bianco"), (-1, "acqua"), (6, "bianco")):
                s.r(x - 2, -17, 4, 9, m, b=1)
            s.r(-10, -11.6, 22, 26, "carta", b=1), s.r(-12, -13, 22, 26, "grigio", b=1.6, rad=1), s.r(-12, -13, 4, 26, "acciaio", b=1.2, s=0), s.r(-5, -9, 13, 14, "carta", b=1, s=1), grande(s, 2.4, -2, "?", ROSSO)
        with ic.cosa(7, 8) as s:              # gli occhiali tondi, posati sopra
            s.l(-1, 0, 1, 0, 1.2, "ottone"), s.a(-5, 0, 4, 0, 360, 1.4, "ottone"), s.a(5, 0, 4, 0, 360, 1.4, "ottone")
            s.metti(s.M_e(-5, 0, 3.4) | s.M_e(5, 0, 3.4), "vetro", 2, t=2, s=0)
    else:
        with ic.cosa(-7, 1, rot=-32) as s:
            regolo(s, -12, 9, -4), s.togli(s.M_p([(10, -8), (7, -5), (9, -2), (5.6, 1), (8, 3), (5, 8), (12, 8)]))
        with ic.cosa(8, -5, rot=28) as s:
            regolo(s, -9, 11, None), s.togli(s.M_p([(-10, -8), (-6, -5), (-8, -2), (-4.6, 1), (-7, 3), (-3.6, 8), (-12, 8)]))
        with ic.cosa(1, -15, ombra=False) as s:
            s.l(-1, 7, -1, 2, 1.4, "giallo"), s.l(-5, 7, -8, 3, 1.4, "giallo"), s.l(3, 6, 6, 1, 1.4, "giallo")


def calibro(s, apre=9):
    """Il calibro a corsoio visto dritto: l'asta in alto, i due becchi in giù, la bocca aperta di `apre`."""
    a = apre / 2
    s.r(-a - 7, -15, 26, 5, "argento", b=1.2)
    for i in range(int(apre // 3)):
        s.d(-a + 1.5 + i * 3, -15, NERO, 1, 2 if i % 2 else 3)
    s.p([(-a - 7, -15), (-a, -15), (-a, 9), (-a - 2, 9), (-a - 7, -4)], "argento", b=1.6), s.p([(a, -9), (a + 7, -9), (a + 7, -4), (a + 2, 9), (a, 9)], "acciaio", b=1.6), s.r(a, -17, 9, 9, "acciaio", b=1.6, t=0.6), s.e(a + 4.4, -12.4, 2.2, mat="ottone", b=1)


def uovo(s, x=0, y=0, k=1.0, mat="osso"):
    s.piena([(x, y - 10 * k), (x + 6 * k, y - 4.6 * k), (x + 7.6 * k, y + 2.4 * k), (x + 4.6 * k, y + 7.6 * k), (x, y + 9 * k), (x - 4.6 * k, y + 7.6 * k), (x - 7.6 * k, y + 2.4 * k), (x - 6 * k, y - 4.6 * k)], mat, b=6 * k)


def otto(ic, g):
    """La fettuccia, il calibro con un dito di troppo, la tabella dell'ottico, e l'uovo nel micrometro."""
    if g == 0:
        with ic.cosa(3, 8) as s:              # la lingua gialla che esce
            s.p([(-4, -3), (13, -3), (13, 3), (-4, 3)], "giallo", b=1, t=0.4), s.r(12, -4, 2.4, 9, "argento", b=1)
            for i in range(5):
                s.r(3 + i * 2, -3, 1, 4 if i % 2 == 0 else 2.4, NERO, s=0)
        with ic.cosa(-4, -4) as s:
            s.e(0, 0, 13, mat="cuoio", b=3), s.a(0, 0, 10.4, 0, 360, 1, MAT["cuoio"][6], s=0), s.e(0, 0, 5.4, mat="ottone", b=2), s.l(0, 0, 7, -4, 2.4, "ottone"), s.e(7, -4, 2, mat="ottone", b=1), s.d(-1, -1, NERO, 2, 2)
    elif g == 1:
        with ic.cosa(-3, 1) as s:      # il dito in mezzo ai becchi
            s.piena([(-4.6, 14), (-4.6, -3), (-2.6, -7), (2.6, -7), (4.6, -3), (4.6, 14)], "pelle", b=3.4), s.piena([(-2.8, -1), (-2, -5), (2, -5), (2.8, -1), (0, 1)], "rosata", b=1, t=1), s.via([(-2, 6), (2, 6)], 1, MAT["pelle"][1], s=0)
        with ic.cosa(-3, 1) as s:
            calibro(s, 11)
    elif g == 2:
        with ic.cosa(0, -5) as s:             # la tabella: sfocata fuori dalla lente, nitida dentro
            s.r(-12, -13, 24, 28, "bianco", b=1.2, t=0.6), s.t(0, -7, "E", MAT["grigio"][2], 1)
            for y, n in ((-1, 3), (5, 4), (10, 5)):
                for i in range(n):
                    s.d((i - (n - 1) / 2) * 4.4 - 1, y, MAT["grigio"][3], 3, 3)
        with ic.cosa(1, -3) as s:
            s.l(7, 7, 14, 15, 4, "legno"), s.e(0, 0, 10.4, mat="ottone", b=2), s.e(0, 0, 8, mat=BIANCO, s=0), s.t(0.5, 0.4, "E", NERO, 2), s.a(0, 0, 7, 190, 250, 1, c(MARE, 13), s=0)
        luccica(ic, 9, -14, 2, AMBRA)
    else:
        with ic.cosa(0, -3) as s:
            s.a(-2, 1, 14, 20, 200, 5, "blu", b=2, t=0.6), s.r(-18, -8, 5, 7, "blu", b=1.4), s.r(-14, -7, 5, 5, "argento", b=1), s.r(9, -8, 5, 9, "blu", b=1.4), s.r(6, -7, 4, 5, "argento", b=1), s.r(13, -8.4, 6, 8, "argento", b=1.4)
            for i in range(3):
                s.r(14 + i * 2, -7, 1, 5, NERO, s=0)
        with ic.cosa(-1.6, -4, rot=0) as s:
            uovo(s, k=1.02)
        with ic.cosa(-1, 11, ombra=False) as s:
            for x in (-6, 6):
                s.via([(x - 3.4, -1), (x - 1, 2), (x + 3.4, -4)], 2.4, "verde", t=2)


def busta(s, w=28, h=18, mat="bianco"):
    """Posta aerea: il bordo a strisce rosse e blu."""
    s.r(-w / 2, -h / 2, w, h, mat, b=1, t=0.6)
    b = s.M_r(-w / 2, -h / 2, w, h) & ~s.M_r(-w / 2 + 2, -h / 2 + 2, w - 4, h - 4)
    k = ((s.U + s.V) // 3).astype(int) % 4
    s.metti(b & (k == 0), ROSSO, s=0), s.metti(b & (k == 2), c(MARE, 7), s=0)


def dottie(ic, g):
    """La lettera che torna indietro, la cartolina firmata, la borsa piena, la cassetta al numero quaranta."""
    if g == 0:
        with ic.cosa(0, -5, rot=-6) as s:
            busta(s, 30, 20), s.r(8, -7, 4.4, 5, "rosa", b=1), s.r(-10, -5, 9, 1, NERO, s=0), s.r(-10, -2.6, 7, 1, NERO, s=0)
        with ic.cosa(0, 3) as s:              # il dito del timbro dice: indietro
            s.p([(-15, 1), (-6, -7), (-6, -3), (13, -3), (13, 5), (-6, 5), (-6, 9)], "rosso", b=1.6)
    elif g == 1:
        with ic.cosa(0, -4, rot=7) as s:
            s.r(-15, -11, 30, 22, "rosata", b=1.2, t=0.3), s.r(-12, -8, 12, 1, MAT["granata"][3], s=0), s.r(-12, -5.4, 9, 1, MAT["granata"][3], s=0), s.r(-12, 7, 15, 1, MAT["granata"][1], s=0)
            s.curva([(-11, 5), (-8, 0), (-7, 5), (-4, 2), (-2, 5), (1, 2), (3, 5)], 1.2, c(MARE, 5), s=0)
            s.a(8, -4, 5, 0, 360, 1.2, c(LUCI, 2), s=0), s.r(5, -4.5, 7, 1.4, c(LUCI, 2), s=0)          # l'annullo
        with ic.cosa(5, 9, rot=52) as s:
            s.r(-1.8, -15, 3.6, 13, "blu", b=1.4), s.p([(-1.6, -2), (1.6, -2), (0, 3)], "oro", b=1), s.r(-1.8, -9, 3.6, 1.4, "oro", b=1)
    elif g == 2:
        with ic.cosa(0, -6) as s:
            s.a(0, 3, 13, 190, 350, 2.4, "mogano")
        for x, y, a, m in ((-7, -7, -14, "bianco"), (7, -8, 12, "carta"), (0, -10, -2, "bianco")):
            with ic.cosa(x, y, rot=a) as s:
                s.r(-5, -6, 10, 14, m, b=1, t=0.6), s.r(1.6, -4.6, 2.4, 3, "rosso", b=1), s.r(-3.6, -1, 5, 1, MAT["grigio"][1], s=0)
        with ic.cosa(0, 4) as s:
            s.piena([(-13, -6), (13, -6), (14.4, 2), (12, 9), (0, 10.4), (-12, 9), (-14.4, 2)], "cuoio", b=4), s.piena([(-13.6, -7), (13.6, -7), (12, 1), (0, 4), (-12, 1)], "cuoio", b=2.4, t=1), s.r(-2.4, 0, 5, 6, "ottone", b=1.2), s.d(-0.5, 2.4, NERO, 1, 2)
    else:
        with ic.cosa(-1, 0) as s:             # la cassetta a botte sul palo, con la bandierina su
            s.r(-3, 5, 5, 12, "legno", b=1.4), s.p([(-14, 7), (-14, -6), (-11, -12), (-5, -14), (9, -14), (14, -10), (15, -4), (15, 7)], "blu", b=2.6)
            s.p([(-14, 7), (-14, -6), (-11.6, -11), (-7, -13), (-2.6, -11), (0, -6), (0, 7)], "blu", b=1.4, t=1.4), s.e(-7, -5, 1.4, mat="argento", b=1)
            s.t(8, 0, "40", BIANCO)
        with ic.cosa(9, -10) as s:
            s.r(-1, -8, 2, 11, "rosso", b=1), s.r(-1, -9, 8, 5, "rosso", b=1.2)
        with ic.cosa(-8, 3, rot=-10) as s:
            s.r(-6, -3, 12, 7, "bianco", b=1, t=0.6), s.via([(-5, -2), (0, 1), (5, -2)], 1, MAT["grigio"][1], s=0)


def tulipano(s, mat="arancio", guscio="bianco"):
    """La poltrona a guscio su un piede solo: la seduta è in y = 3, il piede in y = 15."""
    s.piena([(-8, 15), (-2, 12), (-1.6, 6), (1.6, 6), (2, 12), (8, 15)], guscio, b=2), s.piena([(-11, -13), (-3, -16), (7, -13), (10, -4), (12, 2), (7, 8), (-7, 8), (-12, 2), (-12, -6)], guscio, b=4)
    s.piena([(-8.6, -10), (-2, -13), (5, -10.6), (7, -3), (8, 1), (-9, 1), (-9.4, -5)], mat, b=2.6, t=-0.8), s.piena([(-9.4, 0), (8.6, 0), (7, 5), (-7, 5)], mat, b=2.4, t=1)


def dischetto(s, q=8, mat="bianco"):
    """L'orecchino a disco, con il gancio."""
    s.a(0, -q - 3, 2.4, 150, 40, 1.2, "argento"), s.e(0, 0, q, mat=mat, b=2.4), s.e(0, 0, q * 0.55, mat="grigio", b=1.2, t=1), s.e(0, 0, q * 0.32, mat=mat, b=1.4, t=1)


def madge(ic, g):
    """La poltrona a guscio, il ventaglio dei campioni, l'orecchino a disco, il televisore che è già domani."""
    if g == 0:
        with ic.cosa(0, -3) as s:
            tulipano(s)
    elif g == 1:
        for a, m in ((-58, "bosco"), (-32, "ottone"), (-6, "arancio"), (20, "rosso"), (46, "rosa")):
            with ic.cosa(-1, 9, rot=a) as s:  # le stoffe hanno il bordo a zigzag
                s.p([(-3.4, 2), (-4.6, -20), (-3, -22), (-1.4, -20), (0, -22), (1.6, -20), (3.2, -22), (4.6, -20), (3.4, 2)], m, b=1.4)
                for y in (-16, -11, -6):
                    s.d(-2.5, y, MAT[m][5], 2, 2), s.d(0.5, y + 2, MAT[m][1], 2, 2)
        with ic.cosa(-1, 9) as s:
            s.e(0, 0, 3.4, mat="argento", b=1.6), s.d(-0.5, -0.5, NERO)
    elif g == 2:
        with ic.cosa(-1, 0, rot=5) as s:      # uno solo, grande, e scheggiato
            dischetto(s, 12), s.togli(s.M_p([(1, 14), (4, 8), (2, 5), (7, 3), (6, -1), (14, -2), (14, 14)]))
        with ic.cosa(10, 9, rot=10) as s:
            s.piena([(-5, 3), (-3, -1), (0, -2), (1, -6), (5, -6), (4, 0), (0, 4)], "bianco", b=1.6)
    else:
        with ic.cosa(0, -3) as s:             # la sfera, l'antenna, l'anno che lampeggia
            s.l(-2, -12, -8, -19, 1.2, "argento"), s.l(2, -12, 8, -19, 1.2, "argento"), s.e(-8, -19, 1.4, mat="rosso", b=1), s.e(8, -19, 1.4, mat="rosso", b=1)
            s.piena([(-9, 16), (-5, 11), (5, 11), (9, 16)], "bianco", b=2), s.e(0, 0, 14, mat="bianco", b=6), s.r(-11.4, -6.4, 23, 13, "nero", b=1, rad=3.4), s.r(-10, -5, 20, 10, MAT["petrolio"][1], s=0, rad=2), scritta(s, 0.4, 0, "1985", ACQUA), s.d(-8, 8.4, ROSSO, 2, 2), s.d(-4, 9.4, "grigio", 2, 1), s.d(0, 9.4, "grigio", 2, 1)


LINGUETTE = ("rosso", "giallo", "verde", "acqua", "arancio")


def manuale(s, w=22, h=27, mat="blu"):
    """Il manuale della Jetfire: copertina, pagine e cinque linguette colorate a destra."""
    for i, m in enumerate(LINGUETTE):
        s.r(w / 2 - 1, -h / 2 + 2 + i * 4.8, 6, 4, m, b=1)
    s.r(-w / 2 + 2, -h / 2 + 1.6, w, h, "carta", b=1), s.r(-w / 2, -h / 2, w, h, mat, b=1.6, rad=1), s.r(-w / 2, -h / 2, 4, h, mat, b=1, t=-1, s=0)


def flacone(s, mat="vetro", liquido="rosso", quanto=0.6, etichetta="bianco", tappo="rosso"):
    """La bottiglia di fluido: alta 32, la base in y = 15."""
    s.r(-3.6, -17, 7.2, 5, tappo, b=1.4, t=0.4), s.r(-2.8, -12, 5.6, 5, mat, b=1.4, t=0.6), s.piena([(-3, -9), (3, -9), (8, -4), (8.4, 4), (8, 14), (0, 15), (-8, 14), (-8.4, 4), (-8, -4)], mat, b=2.4, t=0.6)
    if quanto:
        y = 13 - 17 * quanto
        s.r(-6.6, y, 13.2, 13.4 - y, liquido, b=1.6, s=0), s.r(-6.6, y, 13.2, 1, MAT[liquido][6], s=0)
    if etichetta:
        s.r(-8, 0, 16, 9, etichetta, b=1)


def fergus(ic, g):
    """Il manuale con le linguette, l'asterisco in fondo alla pagina, il livello a matita, le correzioni in rosso."""
    if g == 0:
        with ic.cosa(-2, -3, rot=-5) as s:
            manuale(s), s.r(-5, -9, 13, 18, "carta", b=1), s.t(2, 0, "7", ROSSO, 3)
    elif g == 1:
        with ic.cosa(-1, -3) as s:            # la pagina, la riga, e quello che nessuno legge
            s.r(-11, -15, 23, 29, "carta", b=1.2, t=0.4)
            for i, w in enumerate((17, 17, 14)):
                s.r(-8, -12 + i * 2.6, w, 1, MAT["grigio"][1], s=0)
            s.r(-8, 7, 9, 1, NERO, s=0), s.r(-8, 10, 17, 1, MAT["grigio"][1], s=0)
        with ic.cosa(3, 1) as s:              # l'asterisco sotto la lente
            s.l(-7, 7, -13, 13, 3.6, "mogano"), s.e(0, 0, 10, mat="argento", b=1.8), s.e(0, 0, 7.8, mat=BIANCO, s=0)
            for a in (30, 90, 150):
                s.l(*giro(0, 0, 5.4, a), *giro(0, 0, 5.4, a + 180), 2.2, ROSSO, s=0)
    elif g == 2:
        with ic.cosa(-3, -2) as s:
            flacone(s, "vetro", "turchese", 0.68, None), s.l(-5, -4, -5, 11, 1, BIANCO, s=0)
            for y in (-2, 2, 6, 10):
                s.r(2, y, 5, 1, BIANCO, s=0)
        with ic.cosa(6, -1, rot=62) as s:     # la matita segna il punto esatto
            matita(s, "giallo", 11)
    else:
        with ic.cosa(-1, -3, rot=5) as s:
            s.r(-13, -15, 26, 29, "carta", b=1.2, t=0.4)
            for i, w in enumerate((20, 15, 20, 18, 10)):
                s.r(-10, -12 + i * 5, w, 1.6, MAT["grigio"][1], s=0)
            s.l(-11, -4.6, 5, -8.6, 1.8, ROSSO, s=0), s.l(-11, -8.6, 5, -4.6, 1.8, ROSSO, s=0), s.via([(-10, 7.4), (-7, 4), (-4, 7.4)], 1.6, ROSSO, s=0)
        with ic.cosa(7, 2, rot=34) as s:      # la gomma che ha già lavorato
            s.p([(-4, -8), (4, -8), (4, 1), (-4, 1)], "blu", b=1.6), s.p([(-4, 1), (4, 1), (4, 6), (2, 8), (-4, 7)], "rosa", b=1.8, t=1), s.r(-4, 0.4, 8, 1.4, "bianco", b=1)
        for x, y in ((-2, 12), (1, 14), (5, 13)):
            ic.pixel(x, y, MAT["rosa"][6])


def orma(s, x, y, k=1.0, col=None):
    """Lo zoccolo spaccato del cervo: due mezze gocce."""
    for v in (-1, 1):
        s.piena([(x + v * 0.9 * k, y + 3.6 * k), (x + v * 1.1 * k, y - 4.6 * k), (x + v * 3.8 * k, y - 0.4 * k), (x + v * 3.8 * k, y + 3 * k), (x + v * 2.4 * k, y + 4.4 * k)], col, b=1, s=0)


def abete(s, x, y, h=16, mat="bosco"):
    s.r(x - 1, y - 3, 2, 3, "mogano", b=1)
    for i in range(3):
        w, t = h * (0.36 - i * 0.08), y - 2 - i * h * 0.26
        s.p([(x - w, t), (x, t - h * 0.46), (x + w, t)], mat, b=1.6)


def amos(ic, g):
    """Le orme, il cartello del sentiero, il cervo, e il cappello appeso al cartello della riserva."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, -9, 48, 40, c(NEUTRO, 12), s=0), s.r(-24, -9, 48, 1, BIANCO, s=0)
            for x, y, w in ((-13, -3, 5), (6, 7, 6), (-12, 9, 4), (9, -4, 4)):
                s.r(x, y, w, 1, c(NEUTRO, 10), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            abete(s, -10, -7, 11), abete(s, 11, -7, 9), abete(s, 5, -8, 7)
        for x, y, k in ((-5, 8, 1.4), (6, 1, 1.15), (-3, -4, 0.8)):          # la fila si allontana
            with ic.cosa(x, y, rot=14, ombra=False, filo=False) as s:
                orma(s, 0, 0, k, c(MARE, 3))
    elif g == 1:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            abete(s, -10, 9, 24), abete(s, 12, 9, 18)
        with ic.cosa(0, -2) as s:
            s.r(-2, -14, 4.4, 29, "legno", b=1.4), s.p([(-12, -11), (9, -11), (14, -6.6), (9, -2), (-12, -2)], "legno", b=1.6, t=1.4), s.p([(12, 1), (-7, 1), (-12, 5), (-7, 9), (12, 9)], "legno", b=1.6, t=0.8)
            s.r(-8, -7.4, 14, 1.8, CREMA, s=0), s.p([(6, -10), (10.4, -6.6), (6, -3.4)], CREMA, s=0), s.r(-4, 4.2, 12, 1.8, CREMA, s=0)
    elif g == 2:
        with ic.cosa(0, -1) as s:             # il cervo, di fronte
            for v in (-1, 1):
                s.curva([(v * 3, -4), (v * 7, -9), (v * 12, -11), (v * 13, -17)], 2.2, "sabbia"), s.l(v * 7, -9, v * 6, -16, 2, "sabbia"), s.l(v * 11, -10.4, v * 9.6, -15.6, 1.8, "sabbia"), s.piena([(v * 4, -3), (v * 11, -5), (v * 13, -2), (v * 7, 1)], "cuoio", b=1.6)
            s.piena([(-5, -5), (0, -6.4), (5, -5), (5.4, 1), (3.4, 8), (2.4, 12), (-2.4, 12), (-3.4, 8), (-5.4, 1)], "cuoio", b=4), s.piena([(-2.8, 7), (2.8, 7), (2.4, 12.4), (-2.4, 12.4)], "bianco", b=1.4, s=0), s.r(-2, 8.6, 4, 2.4, "nero", b=1)
            for v in (-1, 1):
                s.d(v * 3.4 - 1, -0.6, NERO, 2, 2), s.d(v * 3.4 - 1, -0.6, BIANCO)
    else:
        with ic.cosa(1, 3) as s:              # il cartello della riserva, inchiodato al palo
            s.r(-2, -12, 4.4, 26, "legno", b=1.4), s.r(-11, -6, 22, 18, "bianco", b=1.2, t=1.4), s.r(-10, -5, 20, 16, ROSSO, s=0), s.r(-8, -3, 16, 12, CREMA, s=0), orma(s, 0, 3.6, 1.05, NERO)
        with ic.cosa(1, -9, 0.96, rot=-9) as s:      # e il suo cappello appeso in cima
            s.piena([(-8, 2), (-7.4, -5), (-4, -9), (0, -7.4), (4, -9), (7.4, -5), (8, 2)], "sabbia", b=3.4, t=-0.8), s.r(-8, -1.4, 16, 2.6, "mogano", b=1), s.e(0, 2.6, 16, 3.4, "sabbia", b=1.8, t=-0.6), s.e(0, 0, 1.6, mat="ottone", b=1)


# ==================================================================================================== VOLKSWAGEN MAGGIOLINO 1963

def boxer(s, ventola="argento", nastro="rosso"):
    """Il quattro contrapposto visto da dietro: il convogliatore con la ventola, i due cilindri alettati, la puleggia. Largo 36, base in y = 12."""
    for v in (-1, 1):
        s.r(v * 12.4 - 4.4, 0, 8.8, 10, "argento", b=2, t=0.6)
        for i in range(3):
            s.r(v * (10.4 + i * 2.4) - 0.5, 0, 1, 10, MAT["argento"][1], s=0)
        s.r(v * 18 - 1.8, -1, 3.6, 12, "rosso", b=1.4)
    s.piena([(-8, 9), (-9, 0), (-10, -8), (-5, -13), (5, -13), (10, -8), (9, 0), (8, 9)], "petrolio", b=2.6, t=1), s.e(0, -5, 7, mat="nero", b=1.4, t=-1)
    for i in range(8):
        s.l(*giro(0, -5, 2.4, i * 45), *giro(0, -5, 6, i * 45 + 16), 1.6, ventola, s=0)
    s.e(0, -5, 2.6, mat=nastro, b=1.4), s.e(0, 8, 4.6, mat="argento", b=1.4), s.e(0, 8, 1.8, mat="ferro", b=1)


def insetto(s):
    """Il maggiolino vero, dall'alto: le antenne a ventaglio, le elitre di rame, sei zampe."""
    for v in (-1, 1):
        for y0, y1, x1 in ((-4, -8, 12), (1, 1, 14), (6, 11, 12)):
            s.via([(v * 5, y0), (v * (x1 - 3), (y0 + y1) / 2 - 1), (v * x1, y1)], 1.6, "mogano", t=1)
        s.l(v * 2, -12, v * 5, -15, 1.4, "mogano", t=1)
        for a in (-80, -55, -30):
            x, y = giro(0, 0, 5, a)
            s.l(v * 5, -15, v * (5 + x), -15 + y, 1.6, "arancio")
    s.e(0, -10.6, 4, 3.4, "nero", b=2, t=1), s.e(0, -6, 6.6, 4.4, "mogano", b=2.4), s.piena([(-7.6, -3), (0, -4), (7.6, -3), (8.4, 4), (5, 11), (0, 14.6), (-5, 11), (-8.4, 4)], "rame", b=5)
    s.l(0, -3, 0, 13, 1, MAT["rame"][0], s=0)
    for v in (-1, 1):
        s.curva([(v * 4, -2), (v * 4.6, 4), (v * 2.6, 10)], 1, MAT["rame"][1], s=0), s.d(v * 2.4 - 0.5, -12, BIANCO)


def maggiolino_quarto(ic, g):
    """La chiocciola, la salita, l'insetto che dà il nome a tutto, e lo sciame."""
    if g == 0:
        suolo(ic, 11, c(VERDE, 6), c(VERDE, 10))
        with ic.cosa(1, 1) as s:
            s.piena([(-17, 11), (-10, 7), (6, 7), (9, 0), (10, -7), (14, -8), (17, -4), (15, 4), (13, 11)], "sabbia", b=3), s.l(11, -7, 9, -14, 1.4, "sabbia"), s.l(15, -7, 17, -14, 1.4, "sabbia"), s.e(9, -14, 1.6, mat="nero", b=1), s.e(17, -14, 1.6, mat="nero", b=1), s.d(14, -4, NERO, 1, 2)
            s.e(-4, -2, 11, mat="turchese", b=4), s.curva([(-14, 2), (-11, -8), (-3, -10.4), (4, -5), (2, 3), (-5, 5), (-9, 0), (-6, -5), (-1, -3)], 1.6, MAT["turchese"][0], s=0)
        scia(ic, ((-19, 5, 1),))
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-24, 20), (24, -4), (24, 24), (-24, 24)], c(ASFALTO, 4), s=0), s.via([(-24, 20), (24, -4)], 1.6, c(ASFALTO, 9), s=0)
            for i in range(5):
                s.l(-14 + i * 9, 19 - i * 4.5, -10 + i * 9, 17 - i * 4.5, 1.2, AMBRA, s=0)
        with ic.cosa(1, 7.6, 0.84, rot=-26.6) as s:
            maggiolino(s, "giallo")
        with ic.cosa(-12, -8, ombra=False, filo=False) as s:          # il ronzio
            for q in (4, 8):
                s.a(6, 6, q, 185, 265, 1.4, BIANCO)
    elif g == 2:
        with ic.cosa(0, 1, 1.0, rot=24) as s:
            insetto(s)
    else:
        for x, y, k, m in ((-9, -2, 0.46, "salvia"), (9, -4, 0.46, "rosso")):
            with ic.cosa(x, y, k, rot=-6) as s:
                maggiolino(s, m, True)
        with ic.cosa(0, 15.4, 0.82, rot=-6) as s:
            maggiolino(s, "giallo", True)


def margherita(s, x, y, q=5, petali="bianco"):
    for i in range(8):
        u, v = giro(x, y, q * 0.68, i * 45 + 22.5)
        s.e(u, v, q * 0.36, mat=petali, b=1, t=0.6)
    s.e(x, y, q * 0.38, mat="giallo", b=1.2)


def maggiolino_km(ic, g):
    """Il boxer lucido, le parole nuove, la quinta cifra, e la margherita al posto dell'ultimo zero."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            boxer(s)
        luccica(ic, -7, -10, 2), luccica(ic, 14, -7, 1, AMBRA)
    elif g == 1:
        with ic.cosa(-6, -6) as s:
            s.p([(-6, 5), (0, 5), (-6, 12)], "bianco", b=1), s.r(-12, -8, 24, 15, "bianco", b=1.6, rad=3, t=0.4), grande(s, 0, -0.6, "JA", NERO)
        with ic.cosa(6, 7) as s:
            s.p([(6, 4), (0, 4), (7, 10)], "giallo", b=1), s.r(-12, -7, 24, 14, "giallo", b=1.6, rad=3, t=0.4), grande(s, 0, 0, "SI", ROSSO)
    elif g == 2:
        with ic.cosa(0, 0) as s:              # lo strumento unico, tondo, con la finestrella
            s.e(0, 0, 16, mat="argento", b=2), s.e(0, 0, 13.4, mat="nero", b=1, t=0.5)
            for i in range(9):
                a = 160 + i * 27.5
                s.l(*giro(0, 0, 10.4, a), *giro(0, 0, 12, a), 1.4, BIANCO, s=0)
            s.l(0, 0, *giro(0, 0, 9.6, 292), 1.6, "rosso", s=0, t=1), s.e(0, 0, 2, mat="argento", b=1)
        with ic.cosa(0, 7) as s:
            s.r(-13, -4, 26, 8.4, "argento", b=1), s.r(-12, -3, 24, 6.4, NERO, s=0), s.t(0.4, 0.4, "12345", BIANCO)
    else:
        with ic.cosa(0, 0) as s:              # tutti i rulli a zero, e l'ultimo è fiorito
            s.r(-20, -10, 40, 20, "argento", b=1.6), s.r(-18, -8, 36, 16, NERO, s=0)
            for i in range(3):
                x = -17 + i * 8.4
                s.r(x, -7, 7.6, 14, "nero", b=3, t=2), s.t(x + 4, 0.4, "0", BIANCO, 2)
        with ic.cosa(12, 0) as s:
            margherita(s, 0, 0, 10)


def maggiolino_banco(ic):
    """Quattro trombette in fila sul collettore, e il Maggiolino che se le porta dietro."""
    with ic.cosa(0, -3.4, 0.86) as s:
        s.r(-15, 2, 30, 4, "argento", b=1.4)
        for x in (-11.4, -3.8, 3.8, 11.4):
            s.r(x - 1.6, -5, 3.2, 8, "oro", b=1.4), s.p([(x - 1.6, -5), (x - 3.4, -11), (x + 3.4, -11), (x + 1.6, -5)], "oro", b=1.4), s.e(x, -11, 3.6, 1.7, "oro", b=1, t=1), s.e(x, -11, 2.2, 0.9, NERO, s=0)
    with ic.cosa(0, 18, 0.88) as s:
        maggiolino(s)


def pistola(s, mat="argento"):
    """La pistola a spruzzo, l'ugello a sinistra."""
    s.r(-8, -4, 16, 5.4, mat, b=1.8), s.r(-11, -3, 4, 3.4, "ottone", b=1), s.p([(3, 1), (8, 1), (10, 12), (5.6, 12)], mat, b=1.6), s.a(1.6, 3, 3, 0, 170, 1.4, "ferro"), s.r(-4.6, -12, 8, 8.6, "arancio", b=2), s.r(-5.4, -13.4, 9.6, 2.2, mat, b=1)


def maggiolino_vernice(ic):
    """Una margherita sul parafango, a spruzzo."""
    with ic.cosa(0, 17, 0.94) as s:
        maggiolino(s, "rosa")
    with ic.cosa(ombra=False, filo=False) as s:
        s.p([(-1, -8), (-9, 6), (3, 7)], c(NEUTRO, 11), s=0), s.p([(-1, -8), (-6, 6), (0, 7)], BIANCO, s=0)
    with ic.cosa(-3, 10) as s:
        margherita(s, 0, 0, 4.8)
    with ic.cosa(8, -9, 0.8, rot=-24) as s:
        pistola(s)


def maggiolino_uscite(ic):
    """Il cartello nell'aiuola, e la chiave che gira."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(0, 24, 26, 13, "bosco", b=3, s=0, t=1)
    with ic.cosa(-3, 0) as s:
        s.r(-10, -4, 2.6, 18, "legno", b=1), s.r(8, -4, 2.6, 18, "legno", b=1), s.r(-13, -14, 27, 17, "carta", b=1.2, t=0.4)
    with ic.cosa(-3, 1, 0.6, ombra=False) as s:
        maggiolino(s, "acqua")
    for x, y, m in ((-12, 12, "bianco"), (-5, 14, "rosa"), (3, 13, "bianco")):
        with ic.cosa(x, y) as s:
            margherita(s, 0, 0, 3.6, m)
    with ic.cosa(10, 5, rot=-20) as s:
        s.a(0, 5, 4, 0, 360, 2.6, "oro"), s.l(0, 1, 0, -10, 2.6, "oro"), s.r(0, -10, 4.4, 2, "oro", b=1), s.r(0, -6, 3.6, 2, "oro", b=1)
    with ic.cosa(10, 3, ombra=False) as s:
        s.a(0, 0, 10, -70, 0, 1.4, "giallo")


# ==================================================================================================== PORSCHE 356B 1960

def uovo_quarto(ic, g):
    """Sodo, alla coque, strapazzato, e dalla bocca del cannone."""
    if g == 0:
        with ic.cosa(-8, 0, rot=-12) as s:
            uovo(s, 0, 0, 1.2, "bianco"), s.e(0, 2, 5.4, mat="giallo", b=3), s.d(-3, -1, BIANCO, 2, 1)
        with ic.cosa(9, 1, rot=14) as s:
            uovo(s, 0, 0, 1.2, "osso"), s.e(-3, -4, 1.6, 2.4, BIANCO, s=0)
        for x, y in ((-2, 14), (1, 15), (4, 14), (-14, 15), (16, 15)):
            ic.pixel(x, y, BIANCO)
    elif g == 1:
        with ic.cosa(-3, 2) as s:             # nel portauovo, col cappello già tolto
            s.piena([(-8, -2), (-8, -8), (-5, -11), (5, -11), (8, -8), (8, -2)], "osso", b=3), s.e(0, -9.4, 5.6, 2.6, "giallo", b=1.4), s.curva([(3, -8.4), (5.4, -5), (5, -1)], 2, "giallo", s=0, t=0.6)
            s.piena([(-10, -3), (10, -3), (7, 5), (2, 7), (2, 10), (7, 13), (-7, 13), (-2, 10), (-2, 7), (-7, 5)], "turchese", b=3), s.via([(-8.6, 0), (8.6, 0)], 1, BIANCO, s=0)
        with ic.cosa(13, 0, rot=16) as s:
            s.r(-1.2, -4, 2.4, 18, "argento", b=1), s.e(0, -8, 3.6, 5.4, "argento", b=2)
        with ic.cosa(-14, -10, rot=-24) as s:
            s.metti(s.M_e(0, 2, 5, 5.4) & (s.V < 2), "osso", 2)
    elif g == 2:
        with ic.cosa(-3, 2) as s:             # in padella
            s.l(12, -7, 23, -15, 4, "nero", t=1), s.e(0, 0, 15, 12.6, "ferro", b=2), s.e(0, 0.6, 12.4, 10, "nero", b=1.4)
            s.nuvola([(-6, -2, 4), (0, -4, 4.4), (6, -1, 4), (4, 4, 4), (-3, 4, 4.4), (-8, 2, 3)], "giallo", b=3, t=0.4)
            for x, y in ((-5, -4), (2, -6), (6, 1), (-2, 2), (3, 5), (-8, 3)):
                s.d(x, y, BIANCO, 2, 1)
            for x, y in ((-2, -2), (5, -3), (0, 6), (-6, 5)):
                s.d(x, y, VERDE_VIVO)
    else:
        with ic.cosa(-7, 6) as s:             # il cannone di bronzo e il colpo in canna
            s.p([(-9, 8), (-12, 1), (7, 1), (10, 8)], "rosso", b=2)
        with ic.cosa(-6, 2, rot=-28) as s:
            s.piena([(-12, -4), (-8, -6.4), (12, -5), (12, 5), (-8, 6.4), (-12, 4)], "bronzo", b=4), s.e(-13.4, 0, 2.4, mat="bronzo", b=1.6), s.r(9.4, -6.4, 3.6, 12.8, "bronzo", b=1.4, t=1), s.r(-5, -6.2, 2, 12.4, "bronzo", b=1, t=1)
        with ic.cosa(-9, 11) as s:
            s.e(0, 0, 6, mat="legno", b=1.6), s.e(0, 0, 3.8, mat="mogano", b=1), s.l(-4, 0, 4, 0, 1.4, "legno", s=0), s.l(0, -4, 0, 4, 1.4, "legno", s=0)
        with ic.cosa(7, -5, rot=62) as s:
            s.p([(-5, 4), (-7, -3), (-3, 0), (0, -7), (3, 0), (7, -3), (5, 4)], "arancio", b=1.6), s.p([(-3, 4), (-3, 0), (0, -3), (3, 0), (3, 4)], "giallo", b=1, s=0)
        with ic.cosa(13, -10, 0.72, rot=62) as s:
            uovo(s)


def coda_porsche(s, mat="rosso", freni=False):
    """La 356 da dietro: larga 32, le ruote in y = 0."""
    for v in (-1, 1):
        s.r(v * 11.6 - 2.6, -5, 5.2, 6, "gomma", b=1.4)
    s.piena([(-9.6, -10), (-7.6, -16.6), (-3, -19), (3, -19), (7.6, -16.6), (9.6, -10)], mat, b=2.6), s.piena([(-6.4, -11.6), (-5, -16), (5, -16), (6.4, -11.6)], "vetro", b=1, t=0.6)
    s.piena([(-16, -4), (-16, -8), (-12, -11.4), (-5, -11.8), (5, -11.8), (12, -11.4), (16, -8), (16, -4), (12, -2.6), (-12, -2.6)], mat, b=3.4)
    for i in range(4):                        # a pixel interi, così le feritoie restano tutte uguali
        s.d(i * 2 / s.k - 3.5 / s.k, -10.4, NERO, 1, 3)
    for v in (-1, 1):
        s.e(v * 12.4, -7.4, 1.8, 1.8, "rosso" if not freni else "arancio", b=1, t=1.6 if freni else 0.8)
    s.r(-16, -4.4, 32, 2.2, "argento", b=1), s.r(-7.4, -6, 1.8, 4, "argento", b=1), s.r(5.6, -6, 1.8, 4, "argento", b=1), s.r(-4, -5, 8, 3.4, "giallo", b=1)


def costa(ic, notte=False):
    """La Litoranea vista da chi segue: il mare a sinistra, la roccia a destra."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.p([(-3, -2), (4, -2), (26, 24), (-26, 24)], c(ASFALTO, 4), s=0), s.p([(4, -2), (8, -9), (13, -12), (24, -13), (24, 24)], "cuoio", b=4, s=0, t=-1), s.via([(-3, -2), (-26, 24)], 1.6, c(NEUTRO, 12), s=0)
        for y, w in ((1, 1), (5, 1), (10, 2), (15, 2)):
            s.r(0 - w / 2, y, w, 2, AMBRA, s=0)


def uovo_litoranea(ic, g):
    """La coda della 356: educata, che ci pensa su, che scappa, e presa al lazo."""
    if g != 2:
        costa(ic)
    if g == 0:
        with ic.cosa(0, 14, 0.92) as s:
            coda_porsche(s)
    elif g == 1:
        with ic.cosa(-3, 15, 0.84) as s:
            coda_porsche(s, freni=True)
        with ic.cosa(7, -8) as s:             # il pensiero: la curva
            s.nuvola([(-6, 0, 5), (0, -3.6, 5.6), (7, -1, 5.4), (2, 3, 5.4), (-3, 3, 4)], "bianco", b=3, t=0.6), s.e(-8, 7, 1.8, mat="bianco", b=1), freccia(s, [(-3, 4), (-3, -1), (2, -2), (5, -2)], 2, "rosso", 3.4)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 2, 48, 24, c(ASFALTO, 4), s=0), s.r(-24, 2, 48, 1, c(ASFALTO, 8), s=0)
            for d in (0, 17):
                s.curva([(-24, 6 + d * 0.1), (-14, 5 + d * 0.3), (-6 + d * 0.6, 9)], 3, NERO, s=0)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-15, 8, 4.4), (-19, 3, 4), (-12, 12, 3.6), (-17, 12, 3.4)], "nuvola", b=3)
        with ic.cosa(3, 11, 0.9, rot=-17) as s:
            coda_porsche(s, freni=True)
    else:
        with ic.cosa(1, 15, 0.86) as s:
            coda_porsche(s)
        with ic.cosa(1, 2) as s:              # il lazo
            s.a(0, 0, 11, 20, 160, 2, "sabbia"), s.curva([(-10.4, 3.4), (-14, -4), (-8, -11), (4, -13), (12, -9), (6, -6), (-4, -9), (-8, -16)], 2, "sabbia")


def uovo_cento(ic):
    """La ventola del boxer, con quattro pale accese."""
    with ic.cosa() as s:
        s.e(0, 0, 15.6, mat="argento", b=2), s.e(0, 0, 13, mat="nero", b=1)
        for i in range(12):
            a = i * 30
            m = "giallo" if i % 3 == 0 else "acciaio"
            if i % 3 == 0:
                s.p([giro(0, 0, 3, a - 16), giro(0, 0, 13, a - 12), giro(0, 0, 13, a + 20), giro(0, 0, 3, a + 18)], c(LUCI, 3), s=0)
            s.p([giro(0, 0, 4, a - 10), giro(0, 0, 12.4, a - 4), giro(0, 0, 12.4, a + 12), giro(0, 0, 4, a + 12)], m, b=1, t=1.4 if i % 3 == 0 else 0)
        s.e(0, 0, 5, mat="argento", b=2), s.e(0, 0, 2, mat="ferro", b=1)


def uovo_campionario(ic):
    """La coppa ruota fa da tavolozza."""
    with ic.cosa(-1, 1) as s:
        s.e(0, 0, 15.4, mat="argento", b=3), s.a(0, 0, 13, 0, 360, 1, MAT["argento"][2], s=0), s.e(0, 0, 4, mat="argento", b=2, t=1)
        for i, m in enumerate(("rosso", "arancio", "giallo", "verde", "acqua", "blu", "viola")):
            x, y = giro(0, 0, 9, -140 + i * 47)
            s.e(x, y, 3, mat=m, b=1.6)
    with ic.cosa(9, 8, rot=42) as s:
        s.r(-1.6, -22, 3.2, 14, "legno", b=1.2, t=1), s.r(-2, -9, 4, 4, "argento", b=1), s.piena([(-2.4, -5), (2.4, -5), (2.6, -1), (0, 4), (-2.6, -1)], "rosso", b=1.4)
    with ic.cosa(-5, 14) as s:
        s.r(-10, -4, 20, 8, "carta", b=1), scritta(s, 0.4, 0.4, "6011", NERO)


def uovo_quaderno(ic):
    """Il quaderno con il dente in copertina, e la penna."""
    with ic.cosa(-2, 0, rot=-6) as s:
        s.r(-10, -13, 23, 28, "carta", b=1), s.r(-12, -14, 23, 28, "verde", b=1.6, rad=1)
        for i in range(6):
            s.d(-13, -11 + i * 4.4, "argento", 4, 1)
        s.piena([(-5, -7), (-2, -8), (0.6, -7), (3, -8), (6.4, -6.6), (6.6, -1), (5, 3), (4, 8), (2, 7), (0.6, 2.6), (-1, 7), (-3, 8), (-4, 3), (-5.6, -1)], "bianco", b=3, t=0.6)
    with ic.cosa(11, 4, rot=24) as s:
        s.r(-1.8, -14, 3.6, 18, "rosso", b=1.4), s.p([(-1.8, 4), (1.8, 4), (0, 9)], "oro", b=1), s.r(-1.8, -9, 3.6, 1.4, "oro", b=1), s.l(2.6, -13, 2.6, -6, 1, "oro")


# ==================================================================================================== AUSTIN MINI COOPER S 1965

def pungiglione(s, corpo="giallo", strisce=NERO, grosso=1.0):
    """Un insetto di profilo, il muso a destra: addome a strisce, torace, testa con l'occhio, ali alzate."""
    g = grosso
    for x0, x1 in ((-1, -4), (3, 2), (6, 8)):
        s.via([(x0, 4 * g), (x1, 9 * g), (x1 - 1, 12 * g)], 1.4, "nero", t=1)
    s.p([(-15 * g, 5 * g), (-20 * g, 9 * g), (-13 * g, 8 * g)], "nero", b=1)
    a = s.M_e(-7 * g, 2 * g, 9 * g, 6.4 * g)
    s.metti(a, corpo, 4 * g)
    for x in (-12, -7.4, -2.8):
        s.metti(a & s.M_r(x * g, -8 * g, 2.6 * g, 20 * g), strisce, s=0)
    s.e(4 * g, 0, 5.6 * g, mat="mogano" if corpo != "giallo" else "nero", b=3, t=0.6), s.e(11 * g, 1 * g, 4.4 * g, mat=corpo, b=2.4), s.e(12.4 * g, 0, 1.8 * g, 2.2 * g, "rosso", b=1), s.d(12.4 * g, -1, BIANCO)
    s.via([(12 * g, -3 * g), (14 * g, -8 * g), (17 * g, -8 * g)], 1.2, "nero", t=1)
    for q, l in ((-130, 14), (-100, 13)):
        u, v = giro(3 * g, -4 * g, l * g, q)
        s.metti(s.M_l(3 * g, -4 * g, u, v, 2.4) | s.M_e((3 * g + 3 * u) / 4, (-4 * g + 3 * v) / 4, 4 * g, 3.4 * g), "acqua", 2, t=2), s.l(3 * g, -4 * g, u, v, 1, MAT["acqua"][3], s=0)


def mini_quarto(ic, g):
    """La ruota da dieci, la zanzara, la vespa nel casco, il calabrone che non dovrebbe volare."""
    if g == 0:
        with ic.cosa(-3, -3) as s:
            s.e(0, 0, 11, mat="gomma", b=2.4), s.e(0, 0, 7, mat="argento", b=2)
            for i in range(8):
                x, y = giro(0, 0, 5, i * 45)
                s.d(x - 0.5, y - 0.5, NERO)
            s.e(0, 0, 2.4, mat="argento", b=1.2, t=1)
        with ic.cosa(0, 12) as s:             # il righello: dieci e non di più
            s.r(-17, -3, 34, 7, "giallo", b=1.2)
            for i in range(11):
                s.r(-14 + i * 2.2, -3, 1, 4 if i in (0, 5, 10) else 2.4, NERO, s=0)
            s.t(12.6, 0.6, "10", ROSSO)
    elif g == 1:
        with ic.cosa(0, 0, rot=12) as s:      # tutta zampe
            for x0, x1, x2 in ((-3, -9, -13), (0, -2, -5), (3, 6, 6), (4, 11, 13)):
                s.via([(x0, 1), (x1, -4 if x1 != -2 else 7), (x2, 13)], 1, "osso")
            s.l(0, 0, -16, 5, 3.2, "osso"), s.l(-6, 2, -8, 2.6, 3.2, NERO, s=0), s.l(-11, 3.4, -13, 4, 3.2, NERO, s=0), s.e(2, -1, 4.6, 3.8, "osso", b=2.4), s.e(8, 1, 2.8, mat="osso", b=1.6), s.d(8, -0.4, ROSSO, 2, 2), s.l(9.6, 3, 16, 10, 1.2, "rosso")
            for a, l in ((-150, 17), (-112, 15)):
                u, v = giro(1, -3, l, a)
                s.metti(s.M_l(1, -3, u, v, 3) | s.M_e((1 + 2 * u) / 3, (-3 + 2 * v) / 3, 4.4, 2.6), "acqua", 2, t=2), s.l(1, -3, u, v, 1, MAT["acqua"][3], s=0)
    elif g == 2:
        with ic.cosa(-1, 2) as s:
            s.piena([(-13, 11), (-15, 0), (-11, -11), (0, -15), (11, -11), (15, 0), (14, 6), (13, 11)], "rosso", b=6), s.r(-2.4, -15, 5, 6, "bianco", b=1, s=0), s.piena([(-9, -2), (0, -4), (14, -3), (14, 6), (2, 8), (-8, 6)], NERO, b=1), s.r(-13, 9.4, 26, 3, "nero", b=1.2, t=1)
        with ic.cosa(2.4, 4, 0.56) as s:
            pungiglione(s)
        with ic.cosa(ombra=False) as s:
            for x, y, x1, y1 in ((-17, -8, -20, -11), (-12, -14, -14, -17), (17, -9, 20, -12)):
                s.l(x, y, x1, y1, 1.6, "giallo")
    else:
        with ic.cosa(0, -4, 1.0, rot=-8) as s:
            pungiglione(s, "arancio", NERO, 1.05)
        with ic.cosa(0, 17, 0.56) as s:
            mini(s, "rosso")
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.l(v * 9, 3, v * 6, 7, 1, AVORIO, s=0)


def mini_passo(ic, g):
    """Il muso nel tornante, chi legge le note, la notte del Turini, la strada in tasca."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            q = [(-26, 11), (-4, 12), (9, 9), (13, 0), (9, -8), (-4, -10), (-26, -9)]
            s.curva(q, 13, "bianco", b=1), s.curva(q, 11, c(ASFALTO, 4), s=0), s.curva(q, 1, AMBRA, s=0)
        with ic.cosa(9, 1, 0.8, rot=-20) as s:   # da sopra, con il tetto bianco
            s.r(-6, -9, 12, 18, "rosso", b=2.4, rad=2.6), s.p([(-4.6, -4), (4.6, -4), (4, -1), (-4, -1)], "vetro", b=1), s.r(-4.4, -1, 8.8, 7, "bianco", b=1.4), s.d(-5, -9, CREMA, 3, 1), s.d(3, -9, CREMA, 3, 1)
    elif g == 1:
        with ic.cosa(-4, -1) as s:            # verde come il casco, quasi
            s.piena([(-9, -4), (9, -4), (9, 5), (5, 12), (-5, 12), (-9, 5)], "salvia", b=4, t=1.4), s.piena([(-11, 0), (-11, -8), (-6, -14), (6, -14), (11, -8), (11, 0), (8, -4), (-8, -4)], "bianco", b=3), s.r(-1.6, -14, 3.4, 9, ROSSO, s=0)
            for v in (-1, 1):
                s.e(v * 4, 0, 2.8, mat=BIANCO, s=0), s.d(v * 4 - 0.5, 0, NERO, 2, 2), s.r(v * 10 - 1, -3, 2, 10, "mogano", b=1)
            s.curva([(-4, 8), (-2, 6.6), (0, 8), (2, 6.6), (4, 8)], 1.4, NERO, s=0), s.d(-5, 3.6, ACQUA, 2, 3)
        with ic.cosa(10, 8, rot=9) as s:      # le note
            s.r(-7, -8, 14, 16, "carta", b=1), s.r(-7, -8, 14, 2.4, "rosso", b=1), s.via([(-4, 5), (-4, 1), (3, 1), (3, -3), (-2, -3)], 1.4, NERO, s=0)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-24, 4), (-14, -9), (-7, -2), (3, -13), (13, -3), (18, -7), (24, 0), (24, 24), (-24, 24)], "notte", b=3), s.p([(3, -13), (-1, -8), (2, -7), (4, -9), (8, -7.6)], "bianco", b=1), s.p([(-14, -9), (-17, -5), (-13, -6), (-11, -5)], "bianco", b=1), s.r(-24, 10, 48, 14, "nuvola", b=1, t=0.8)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(11, 5), (24, 0), (24, 13), (11, 9)], c(PAGLIA, 13), s=0)
        with ic.cosa(-3, 15) as s:
            mini(s, "rosso"), s.e(15.6, -11, 1.8, mat="giallo", b=1), s.e(12.6, -12, 1.8, mat="giallo", b=1), s.r(-3.4, -9, 6, 5.6, BIANCO, s=0), s.t(-0.2, -6, "3", NERO)
        for x, y in ((-15, -12), (-6, -10), (11, -11), (16, -13), (-10, 1), (14, -1)):
            ic.pixel(x, y, BIANCO)
    else:
        with ic.cosa(1, -4) as s:             # il nastro di strada che esce dalla tasca
            q = [(-3, 12), (-2, 4), (9, 1), (9, -4), (-8, -4), (-10, -8), (2, -8)]
            s.curva(q, 6.4, "gomma", b=1, t=1.4), s.curva(q, 1, AMBRA, s=0)
        with ic.cosa(0, 7) as s:
            s.p([(-15, -7), (15, -7), (14, 5), (0, 10), (-14, 5)], "jeans", b=2.4, t=0.6), s.r(-15.4, -8, 31, 4, "jeans", b=1.2, t=1.4)
            for i in range(9):
                s.d(-13 + i * 3.2, -2.6, AMBRA, 2, 1)
            s.via([(-12, 3), (0, 7.6), (12, 3)], 1, AMBRA, s=0), s.d(-15, -7, "rame", 2, 2), s.d(13, -7, "rame", 2, 2)
        with ic.cosa(3, -7, 0.52) as s:
            mini(s, "rosso")


def mini_banco(ic, g):
    """I due SU, l'aria che gira nella testata, la targa da corsa con la tromba, il motore nella scatola."""
    if g == 0:
        for x in (-9, 9):
            with ic.cosa(x, 1) as s:          # la campana, il corpo, la vaschetta
                s.r(-1.6, -15, 3.2, 3, "ottone", b=1), s.r(-3.4, -13, 6.8, 7, "argento", b=2), s.piena([(-7, 1), (-6, -5), (-3, -7), (3, -7), (6, -5), (7, 1)], "argento", b=3), s.r(-7, 0, 14, 8, "acciaio", b=1.6), s.e(0, 4, 3.4, mat=NERO, s=0), s.r(-2, 8, 4, 5, "acciaio", b=1.4)
        with ic.cosa(0, 5) as s:
            s.r(-3, -1, 6, 2, "ottone", b=1)
    elif g == 1:
        with ic.cosa(0, 8) as s:              # la testata, con i condotti lucidati
            s.r(-18, -7, 36, 14, "verde", b=2.4), s.r(-18, 5, 36, 2.6, "argento", b=1)
            for x in (-11.4, 0, 11.4):
                s.e(x, -1, 4.8, mat="argento", b=1.2, t=0.6), s.e(x, -1, 3, mat=NERO, s=0)
        with ic.cosa(ombra=False) as s:       # e il vento che ci si infila
            for x in (-11.4, 0, 11.4):
                freccia(s, [(x, -15), (x, -12), (x, -8), (x, -4)], 2.6, "acqua", 4.4)
    elif g == 2:
        with ic.cosa(-5, 0) as s:             # il Weber coricato: due bocche verso chi guarda
            s.r(-12, -9, 25, 19, "ottone", b=2.4, rad=2), s.r(-5, -13, 11, 5, "ottone", b=1.4)
            for x in (-6, 7):
                s.e(x, 1, 6.6, mat="argento", b=1.6), s.e(x, 1, 4.6, mat=NERO, s=0), s.l(x, -3, x, 5, 1.4, "ottone", s=0)
        with ic.cosa(12, 7) as s:
            s.e(0, 0, 7.4, mat="bianco", b=1.4, t=0.6), s.t(0.4, 0.4, "2", ROSSO, 2)
    else:
        with ic.cosa(-9, -12, rot=-24) as s:  # il coperchio
            s.r(-10, -2.6, 20, 5.4, "arancio", b=1.4)
        with ic.cosa(1, -2) as s:             # il quattro di traverso che spunta
            s.r(-12, -5, 24, 12, "bosco", b=2, t=0.8), s.r(-11, -9, 22, 5, "argento", b=1.6), s.e(0, -10, 2, 1.4, "nero", b=1), s.e(14, 1, 4, mat="ferro", b=1.4, t=1)
            for i in range(4):
                s.r(-9 + i * 5.4, -3, 2.4, 3, "bianco", b=1)
        with ic.cosa(0, 9) as s:
            s.r(-17, -5, 34, 12, "arancio", b=1.6), s.r(-17, -5, 34, 2, "arancio", b=1, t=1.6), s.r(-5, -1, 10, 6, "carta", b=1), s.piena([(-4, 4), (-4, 2), (-1, 1.4), (0, 0), (3, 0), (3.4, 4)], NERO, b=1, s=0)


def mini_carnaby(ic):
    """La targa della via, la Mini rosa con il girasole sulla portiera."""
    with ic.cosa(0, 16, 1.0) as s:
        mini(s, "rosa", "bianco"), margherita(s, 0.4, -6.6, 3.6, "giallo")
    with ic.cosa(0, -10) as s:
        s.r(-16, -5, 32, 10, "bianco", b=1.2, t=1.6), s.r(-15, -4, 30, 1, NERO, s=0), s.r(-15, 3, 30, 1, NERO, s=0), scritta(s, 0.4, 0.4, "CARNABY", ROSSO)
    with ic.cosa(10, 0) as s:
        margherita(s, 0, 0, 4.4)


def mini_onesta(ic):
    """Lo stetoscopio sul cofano: battito regolare."""
    with ic.cosa(0, 15, 1.08) as s:
        mini(s)
    with ic.cosa() as s:
        s.curva([(-14, -13), (-13, -7), (-8, -4), (-3, -7), (-2, -13)], 2, "giallo"), s.curva([(-8, -4), (-6, -1), (2, -3), (10, -3), (12, 3)], 2, "giallo"), s.e(-14, -14, 1.8, mat="argento", b=1), s.e(-2, -14, 1.8, mat="argento", b=1), s.e(11, 6, 4.4, mat="argento", b=1.6), s.e(11, 6, 2, mat="argento", b=1, t=1.4)
    with ic.cosa(9, -12) as s:
        s.piena([(0, 6), (-6, 0), (-5.4, -4), (-2.4, -5), (0, -2.6), (2.4, -5), (5.4, -4), (6, 0)], "rosso", b=2.4), s.via([(-5, 0), (-2, 0), (-1, -2.4), (1, 2), (2, 0), (5, 0)], 1, BIANCO, s=0)


# ==================================================================================================== OLDSMOBILE TORONADO 1966

def muso_toronado(s, mat="ottone", aperti=False):
    """Di fronte: larga 40, bassissima, i fari che dormono nel cofano. Le ruote in y = 0."""
    for v in (-1, 1):
        s.r(v * 15.4 - 3, -5, 6, 6, "gomma", b=1.4)
    s.piena([(-11, -11), (-8, -17.4), (8, -17.4), (11, -11)], mat, b=2), s.p([(-9, -11.4), (-7, -16), (7, -16), (9, -11.4)], "vetro", b=1, t=0.6)
    s.piena([(-20, -4), (-20.4, -9), (-17, -12), (-8, -11.4), (8, -11.4), (17, -12), (20.4, -9), (20, -4)], mat, b=2.4)
    if aperti:
        for v in (-1, 1):
            s.r(v * 11 - 5, -14, 10, 5, mat, b=1.2, t=0.6)
            for x in (-2.4, 2.4):
                s.e(v * 11 + x, -11.6, 2, mat=CREMA, s=1), s.d(v * 11 + x - 0.5, -12, BIANCO)
    else:
        for v in (-1, 1):
            s.r(v * 11 - 4.6, -10.6, 9.2, 1, giu(mat), s=0)
    s.r(-18, -8, 36, 4, "nero", b=1)
    for y in (-7, -5):
        s.r(-17, y, 34, 1, MAT["argento"][3], s=0)
    s.p([(-21, -8.6), (-17.6, -8.6), (-16, -4.4), (16, -4.4), (17.6, -8.6), (21, -8.6), (21, -2), (-21, -2)], "argento", b=1.4)


def toronado_quarto(ic, g):
    """Il muso basso, la bilancia, il fumo dalla parte sbagliata, e il cilindro."""
    if g == 0:
        terra(ic, 11)
        with ic.cosa(0, 13, 0.92) as s:
            muso_toronado(s)
        with ic.cosa(0, -11) as s:            # quanto è bassa: la quota
            s.p([(-3.4, -4), (3.4, -4), (0, 1)], "rosso", b=1), s.r(-1, -7, 2, 4, "rosso", b=1), s.r(-16, 2, 32, 1.4, "bianco", b=1)
    elif g == 1:
        with ic.cosa(0, 1) as s:              # la piuma pesa di più
            s.r(-1.4, -12, 3, 24, "ottone", b=1), s.piena([(-8, 15), (-3, 11), (3, 11), (8, 15)], "ottone", b=2), s.l(-15, -6, 15, -12, 2, "ottone"), s.e(0, -11, 2.4, mat="ottone", b=1.4)
            for x, y in ((-14, -6), (14, -12)):
                s.l(x, y, x - 5, y + 10, 1, "argento"), s.l(x, y, x + 5, y + 10, 1, "argento"), s.metti(s.M_e(x, y + 10, 6.4, 5) & (s.V > y + 10), "ottone", 1.6)
        with ic.cosa(14, -4) as s:            # il peso
            s.a(0, -7, 2, 0, 360, 1.4, "ferro"), s.p([(-3, -5), (3, -5), (5, 3), (-5, 3)], "ferro", b=1.6, t=1), s.t(0.4, -0.6, "2T", BIANCO)
        with ic.cosa(-13, 1, rot=24) as s:
            s.piena([(0, 3), (-3, -2), (-3, -9), (1, -14), (3.6, -8), (3, -1)], "bianco", b=2, t=0.6), s.l(0, 5, 0.6, -11, 1, MAT["grigio"][1], s=0)
    elif g == 2:
        terra(ic, 11)
        with ic.cosa(-3, 14, 0.86) as s:
            toronado(s)
        scia(ic, ((-16, -8, 8), (-6, -11, 10), (-13, -4, 5)))
        with ic.cosa(ombra=False) as s:       # davanti
            s.nuvola([(5, 12.6, 2.8), (9, 11, 3.6), (14, 10, 4.4), (18, 6, 4.4), (12, 5, 3.6), (18, 13, 3.4), (18, 0, 3)], "bianco", b=3)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 11, 48, 20, c(LUCI, 1), s=0), s.r(-24, 11, 48, 1, c(LUCI, 3), s=0)
        with ic.cosa(0, 16, 0.86) as s:
            toronado(s, "bianco")
        with ic.cosa(-4, -5, 0.84) as s:            # cilindro, papillon
            s.p([(-7, 2), (-8, -10), (8, -10), (7, 2)], "nero", b=2.4, t=1), s.r(-7.4, -2, 14.8, 3, "rosso", b=1), s.e(0, 3, 12, 2.4, "nero", b=1.4, t=1.4)
        with ic.cosa(12, -7) as s:
            s.p([(-1, 0), (-6, -4), (-6, 4)], "rosso", b=1.6), s.p([(1, 0), (6, -4), (6, 4)], "rosso", b=1.6), s.e(0, 0, 1.8, mat="rosso", b=1)
        luccica(ic, -13, -12, 2)


def toronado_stile(ic, g):
    """Il tappeto, le frange che se ne vanno, il soggiorno sul tetto, la finestra."""
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-22, 15), (-8, 1), (16, 1), (14, 15)], "osso", b=3)
            for i in range(26):
                s.d(-15 + (i * 7) % 27, 3 + (i * 5) % 11, MAT["osso"][2 if i % 2 else 6], 2, 1)
        with ic.cosa(13, 0) as s:             # il rotolo
            s.p([(-5, -9), (5, -9), (4, 15), (-8, 15)], "osso", b=4, t=-0.4), s.e(0, -9, 5.4, 4, "osso", b=1.4), s.curva([(3, -9), (0, -11.4), (-3, -9), (0, -7), (1, -9)], 1, MAT["osso"][0], s=0)
        luccica(ic, -8, -8, 2)
    elif g == 1:
        with ic.cosa(-3, -1) as s:            # il paralume della nonna, a metà taglio
            s.r(-1.4, 3, 3, 10, "ottone", b=1), s.e(0, 14, 7, 2.4, "ottone", b=1.4), s.p([(-6, -13), (6, -13), (12, 2), (-12, 2)], "rosa", b=3)
            for i in range(5):
                s.l(-11 + i * 2.6, 3, -11 + i * 2.6, 7, 1.2, "giallo")
        for x, y, a in ((7, 12, 50), (13, 14, 80), (3, 15, 20)):
            with ic.cosa(x, y, rot=a, ombra=False) as s:
                s.l(0, -2, 0, 2, 1.2, "giallo")
        with ic.cosa(8, 5, rot=-12) as s:
            s.l(6, 3, -7, -2, 2.2, "argento"), s.l(6, -3, -7, 2, 2.2, "argento"), s.a(9, 4, 3, 0, 360, 1.8, "rosso"), s.a(9, -4, 3, 0, 360, 1.8, "rosso"), s.d(-0.5, -0.5, NERO)
    elif g == 2:
        terra(ic, 12)
        with ic.cosa(0, 15, 0.88) as s:
            toronado(s)
        with ic.cosa(-4, 1) as s:             # il divano, legato
            s.r(-10, -8, 19, 7, "arancio", b=2.4, rad=2), s.r(-10, -3, 19, 4.4, "arancio", b=1.6, t=1), s.r(-12, -5, 4, 7, "arancio", b=1.6), s.r(7, -5, 4, 7, "arancio", b=1.6), s.l(-0.5, -7, -0.5, 1, 1, giu("arancio"), s=0)
        with ic.cosa(10, 0) as s:             # e la lampada
            s.l(0, 2, 0, -10, 1.4, "argento"), s.p([(-2.6, -14), (2.6, -14), (4.6, -8), (-4.6, -8)], "giallo", b=1.6, t=0.6)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:     # la finestra ad arco sul mare
            s.r(-24, 9, 48, 14, "osso", b=1)
        with ic.cosa(-5, -2) as s:
            s.piena([(-12, 11), (-12, -6), (-8, -12), (0, -14), (8, -12), (12, -6), (12, 11)], "bianco", b=1.4)
        with ic.cosa(-5, -2, ombra=False, filo=False) as s:
            v = s.M_e(0, -3, 9.4) | s.M_r(-9.4, -3, 18.8, 12)
            s.metti(v, c(CIELO, 8), s=0), s.metti(v & (s.V > 2), c(MARE, 7), s=0), s.metti(s.M_e(3, 0, 4) & (s.V < 2), c(PAGLIA, 13), s=0), s.metti(s.M_r(0, 4, 6, 1) | s.M_r(-7, 6, 6, 1), c(MARE, 12), s=0), s.metti(v & s.M_r(-0.6, -14, 1.4, 30), BIANCO, s=0)
        with ic.cosa(10, 3, 0.74, flip=True) as s:
            tulipano(s)


def toronado_banco(ic):
    """La catena larga due pollici, e il fulmine che ci passa dentro."""
    with ic.cosa(0, 1) as s:
        m = s.M_l(-9, 3, 9, -3, 17)
        s.metti(m, "ferro", 2, t=0.6)
        for i in range(24):                   # le maglie, tutto attorno
            a = i * 15
            x, y = giro(0, 0, 8.4, a)
            cx, cy = (9, -3) if x * 9 - y * 3 > 0 else (-9, 3)
            s.d(cx + x - 0.5, cy + y - 0.5, MAT["argento"][5], 2, 2)
        s.metti(s.M_l(-9, 3, 9, -3, 11.4), MAT["ferro"][0], s=0)
        for x, y in ((-9, 3), (9, -3)):
            s.p(stellato(x, y, 6.4, 5, 12), "argento", b=1.4), s.e(x, y, 2.2, mat="ferro", b=1)
    with ic.cosa(0, 0) as s:
        s.p([(3, -16), (-7, 2), (-1, 2), (-4, 16), (8, -3), (2, -3), (8, -16)], "giallo", b=2, t=0.4)


def toronado_litoranea(ic):
    """La palpebra del faro a metà, la luce sulla strada e il mare dietro."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, -4, 48, 9, c(MARE, 5), s=0), s.r(-24, 5, 48, 24, c(ASFALTO, 3), s=0)
        for x, y in ((-14, -2), (-4, 0), (6, -3), (12, 1), (-10, 3)):
            s.r(x, y, 6, 1, c(MARE, 11), s=0)
        s.e(-8, -9, 4, mat=c(PAGLIA, 14), s=0)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        for v in (-1, 1):
            s.p([(v * 5, 6), (v * 13, 6), (v * 19, 22), (v * 3, 22)], c(PAGLIA, 9), s=0), s.p([(v * 7, 6), (v * 11, 6), (v * 14, 22), (v * 6, 22)], c(PAGLIA, 13), s=0)
    with ic.cosa(0, 8, 0.84) as s:
        muso_toronado(s, "ottone", True)


def toronado_madge(ic):
    """L'orecchino a disco appeso allo specchietto."""
    with ic.cosa(0, -7) as s:
        s.r(-1.6, -9, 3.4, 6, "argento", b=1), s.piena([(-15, -3), (-12, -6), (12, -6), (15, -3), (13, 3), (-13, 3)], "argento", b=1.6), s.piena([(-12.4, -2.6), (-10.6, -4.4), (10.6, -4.4), (12.4, -2.6), (11, 1.4), (-11, 1.4)], "vetro", b=1.4, t=1.4), s.l(-8, 0, -5, -3.4, 1, BIANCO, s=0)
    with ic.cosa(0, 7) as s:
        s.l(0, -11, 0, -6, 1.2, "argento"), dischetto(s, 7.4)
    with ic.cosa(ombra=False) as s:
        for v in (-1, 1):
            s.a(0, 5, 11, *((-20, 40) if v > 0 else (140, 200)), 1.4, "giallo")


# ==================================================================================================== OLDSMOBILE JETFIRE 1962

def girante(s, q=14, mat="argento", calda=False):
    """La turbina di fronte: undici pale ricurve."""
    s.e(0, 0, q, mat="nero", b=1.4, t=-0.4)
    for i in range(11):
        a = i * 360 / 11
        s.p([giro(0, 0, q * 0.26, a - 14), giro(0, 0, q * 0.62, a + 2), giro(0, 0, q * 0.95, a + 24), giro(0, 0, q * 0.92, a + 38), giro(0, 0, q * 0.6, a + 22), giro(0, 0, q * 0.26, a + 16)], "arancio" if calda else mat, b=1.2, t=0.6)
    s.e(0, 0, q * 0.3, mat=mat, b=2, t=0.6), s.e(0, 0, q * 0.12, mat="ottone", b=1)


def jetfire_quarto(ic, g):
    """La lancetta della pressione che trema, la zona rossa, la chiocciola piena, la girante."""
    if g == 0:
        with ic.cosa(0, 2) as s:              # lo strumento a ventaglio sulla consolle
            s.metti(s.M_e(0, 8, 19) & (s.V < 10), "argento", 2), s.metti(s.M_e(0, 8, 16.4) & (s.V < 8), "nero", 1, s=0, t=0.6), s.a(0, 8, 14, 185, 265, 2.4, "verde", s=0, t=1), s.a(0, 8, 14, 275, 355, 2.4, "rosso", s=0, t=1)
            for a in (238, 262):
                s.l(*giro(0, 8, 4, a), *giro(0, 8, 11, a), 1, MAT["grigio"][1], s=0)
            s.l(0, 8, *giro(0, 8, 12.4, 250), 1.8, "arancio", s=0, t=1), s.metti(s.M_e(0, 8, 4) & (s.V < 10), "argento", 1.4)
        with ic.cosa(ombra=False) as s:
            s.a(-4, -6, 4, 200, 280, 1.2, AVORIO), s.a(3, -6, 4, 260, 340, 1.2, AVORIO)
    elif g == 1:
        with ic.cosa(-1, 1) as s:             # il manometro di coda, rosso fino in fondo
            s.e(0, 0, 15, mat="ottone", b=2), s.e(0, 0, 12.6, mat="bianco", b=1, t=0.8)
            for m in (s.M_p([(0, 0), giro(0, 0, 18, -70), giro(0, 0, 18, -20), giro(0, 0, 18, 35)]) & s.M_e(0, 0, 11.4),):
                s.metti(m, "rosso", 2, s=0, t=0.4)
            for i in range(9):
                a = 145 + i * 31
                s.l(*giro(0, 0, 9, a), *giro(0, 0, 11, a), 1.2, NERO, s=0)
            s.l(*giro(0, 0, 4, 190), *giro(0, 0, 10, 10), 1.8, NERO, s=0), s.e(0, 0, 2.4, mat="ottone", b=1)
        luccica(ic, 12, 2, 2, AMBRA)
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # l'aria che entra a forza
            for y in (-9, -4, 1):
                s.l(-21, y, -15, y, 1.6, "acqua", t=1)
        with ic.cosa(-1, 0) as s:
            s.r(1, -14, 17, 9, "acciaio", b=2.4), s.r(16, -15.4, 3.6, 12, "acciaio", b=1.4, t=1), s.e(-1, 0, 13.4, mat="acciaio", b=4.4), s.e(-1, 1, 7.4, mat="nero", b=1)
            for i in range(8):
                s.l(*giro(-1, 1, 2, i * 45), *giro(-1, 1, 6.4, i * 45 + 24), 1.4, "argento", s=0, t=1)
            s.e(-1, 1, 2, mat="ottone", b=1)
        with ic.cosa(11, 8) as s:
            s.e(0, 0, 5.6, mat="bianco", b=1.2, t=0.6), s.l(0, 0, 3, 2, 1.2, ROSSO, s=0), s.a(0, 0, 4.4, 150, 30, 1, NERO, s=0)
    else:
        with ic.cosa(0, -3) as s:
            girante(s, 13.6, calda=True)
        with ic.cosa(ombra=False) as s:
            s.a(0, -3, 16.4, 150, 190, 1.6, "giallo"), s.a(0, -3, 16.4, 330, 370, 1.6, "giallo")
        with ic.cosa(0, 13) as s:
            s.r(-15, -4, 30, 8.4, "nero", b=1, t=0.6), scritta(s, 0.4, 0.4, "90000", AMBRA)


def razzetto(s, x=0, y=0, k=1.0, col=ROSSO):
    """Il razzo dell'etichetta, piatto."""
    s.p([(x, y - 5 * k), (x + 1.8 * k, y - 2 * k), (x + 1.8 * k, y + 2 * k), (x + 3.6 * k, y + 4.4 * k), (x - 3.6 * k, y + 4.4 * k), (x - 1.8 * k, y + 2 * k), (x - 1.8 * k, y - 2 * k)], col, s=0)


def jetfire_km(ic, g):
    """La bottiglia col razzo, la scorta nel baule, le due metà della miscela, il pieno che decolla."""
    if g == 0:
        with ic.cosa(0, 1) as s:
            flacone(s, "argento", "rosso", 0, "bianco"), razzetto(s, 0, 4.6, 0.86)
    elif g == 1:
        with ic.cosa(0, 5) as s:              # il baule aperto
            s.piena([(-17, -6), (-15, -19), (15, -19), (17, -6)], "granata", b=2.4), s.r(-14, -8, 28, 7, NERO, s=0)
        for x in (-9, -3, 3, 9):
            with ic.cosa(x, 0, 0.5) as s:
                flacone(s, "argento", "rosso", 0, "bianco"), s.r(-3, 2, 6, 5, ROSSO, s=0)
        with ic.cosa(0, 9) as s:
            s.p([(-20, -6), (20, -6), (19, 6), (-19, 6)], "rosso", b=2.4), s.r(-12, -4, 24, 4, "argento", b=1), s.r(-19.6, 4, 39, 3, "argento", b=1.2), s.r(-4.6, 1, 9, 4, "giallo", b=1)
            for v in (-1, 1):
                s.e(v * 16, -2, 2.6, mat="rosso", b=1.4, t=1.4), s.e(v * 16, -2, 1, mat=BIANCO, s=0)
    elif g == 2:
        with ic.cosa(0, 2) as s:              # il becher
            s.p([(-11, -13), (11, -13), (11, 11), (9, 13), (-9, 13), (-11, 11)], "vetro", b=1.6, t=1.2), s.r(-9.4, 1, 18.8, 10.6, "acqua", b=1.6, s=0, t=0.6), s.r(-9.4, -8, 18.8, 9, "rosa", b=1.6, s=0, t=0.4), s.r(-9.4, 0.4, 18.8, 1, BIANCO, s=0), s.r(-13, -14.4, 26, 2.6, "vetro", b=1, t=2)
            for i in range(5):
                s.r(5, -6 + i * 3.4, 4 if i % 2 == 0 else 2.4, 1, BIANCO, s=0)
        with ic.cosa(-5, -11) as s:
            s.piena([(0, -5), (2.8, 0), (0, 3), (-2.8, 0)], "acqua", b=1.6, t=1)
        with ic.cosa(3, -13) as s:
            s.piena([(0, -5), (2.8, 0), (0, 3), (-2.8, 0)], "rosa", b=1.6, t=1)
    else:
        with ic.cosa(1, -2, 0.86, rot=24) as s:      # la bottiglia con le alette
            for v in (-1, 1):
                s.p([(v * 7, 4), (v * 14, 13), (v * 13, 18), (v * 7, 14)], "rosso", b=1.6)
            flacone(s, "argento", "rosso", 0, "bianco"), razzetto(s, 0, 4.6, 0.86), s.p([(-3.6, -16), (0, -22), (3.6, -16)], "rosso", b=1.6)
        with ic.cosa(-5, 11, rot=24, ombra=False) as s:
            s.p([(-5, -1), (5, -1), (3.6, 5), (0, 10), (-3.6, 5)], "arancio", b=1.6), s.p([(-2.4, -1), (2.4, -1), (0, 6)], "giallo", b=1, s=0)
        luccica(ic, -13, -8, 2), luccica(ic, 14, 9, 1)


def jetfire_pollice(ic):
    """Un cavallo sopra il righello: uno per pollice."""
    with ic.cosa(-1, -3, 0.86) as s:
        s.piena([(-12, 13), (-10, 3), (-6, -5), (0, -11), (4, -12), (8, -7), (14, 1), (15, 5), (12, 8), (8, 7), (4, 3), (2, 4), (4, 13)], "rosso", b=5), s.p([(-1, -10), (0.4, -17), (4.4, -11)], "rosso", b=1.6)
        s.piena([(1, -14), (-6, -12), (-11, -6), (-14, 3), (-16, 12), (-10, 12), (-9, 4), (-6, -1), (-2, -7)], "bianco", b=2.4), s.d(5, -5, NERO, 2, 2), s.d(12, 3, NERO, 1, 2), s.l(9, 6.4, 13, 5.4, 1, MAT["rosso"][0], s=0)
    with ic.cosa(0, 11) as s:
        s.r(-16, -4, 32, 8.4, "giallo", b=1.2)
        for i in range(8):
            s.r(-14 + i * 4, -4, 1, 5 if i % 2 == 0 else 3, NERO, s=0)
    luccica(ic, 11, -11, 2, AMBRA)


def jetfire_vernice(ic):
    """Il campionario: tre file da cinque, e la fascia col razzo."""
    with ic.cosa(0, -4) as s:
        s.r(-16, -12, 32, 21, "carta", b=1.2, t=0.4)
        for i, m in enumerate(("bianco", "nero", "argento", "rosso", "granata", "arancio", "giallo", "sabbia", "verde", "bosco", "turchese", "acqua", "blu", "viola", "rosa")):
            s.r(-14 + i % 5 * 5.8, -10 + i // 5 * 6, 4.8, 5, m, b=1)
    with ic.cosa(0, 15, 0.84) as s:
        jetfire(s)


def jetfire_fergus(ic):
    """Due Jetfire, e il manuale con le linguette fra loro."""
    with ic.cosa(6, 1, 0.76) as s:
        jetfire(s, "salvia")
    with ic.cosa(-1, 17, 0.88) as s:
        jetfire(s)
    with ic.cosa(-10, -9, 0.64, rot=-10) as s:
        manuale(s), s.r(-5, -9, 13, 17, "carta", b=1), [s.l(*giro(1.4, -0.6, 5, a), *giro(1.4, -0.6, 5, a + 180), 2.4, ROSSO, s=0) for a in (30, 90, 150)]


# ==================================================================================================== FORD BRONCO 1966

def capra(s, corre=False, mat="bianco"):
    """Di profilo, il muso a destra: corna all'indietro, barbetta, coda all'insù. Zoccoli in y = 12."""
    if corre:
        zampe = (((-8, 3), (-13, 7), (-17, 6)), ((-6, 3), (-8, 8), (-12, 12)), ((6, 3), (12, 5), (11, 10)), ((7, 2), (13, 3), (17, 7)))
    else:
        zampe = (((-8, 3), (-9, 7), (-8, 12)), ((-4.6, 4), (-5, 12)), ((4, 4), (4, 12)), ((7.4, 3), (7.6, 12)))
    for i, q in enumerate(zampe):
        s.via(q, 2.4, mat, t=-1 if i % 2 else 0), s.d(q[-1][0] - 1, q[-1][1] - 1, NERO, 2, 2)
    s.piena([(-10, -4), (-4, -5), (5, -5), (9, -3), (9, 3), (3, 5), (-6, 5), (-10.4, 3)], mat, b=4), s.l(-10, -3, -12.6, -7, 2, mat)
    s.piena([(5, 0), (5, -6), (9, -13), (13, -14), (18, -9), (18, -6.6), (13, -7), (10, 0)], mat, b=3), s.p([(14.4, -7), (17, -6.6), (15, -2)], "nuvola", b=1), s.curva([(11, -13), (8, -17), (3, -17), (1, -14)], 2.2, "legno", t=0.6), s.p([(10, -12), (5, -11), (9, -9)], mat, b=1, t=-1)
    s.d(13.6, -11, NERO, 1, 2), s.d(17, -8, MAT["rosata"][1])


def bronco_quarto(ic, g):
    """La capra legata, la capra che trotta, il toro, il cavallo che non vuole nessuno sopra."""
    if g == 0:
        suolo(ic, 11, c(VERDE, 6), c(VERDE, 10))
        with ic.cosa(-14, 2) as s:
            s.r(-1.6, -11, 3.6, 22, "legno", b=1.2), s.a(0, -7, 2.6, 0, 360, 1.6, "sabbia")
        with ic.cosa(3, 0) as s:
            capra(s), s.l(6, -4, 11, -2, 2, "rosso")
        with ic.cosa(ombra=False) as s:
            s.curva([(-13, -5), (-6, 0), (3, -2), (10, -3)], 1.2, "sabbia")
    elif g == 1:
        suolo(ic, 12, c(TERRA, 8), c(TERRA, 11))
        with ic.cosa(1, 0) as s:
            capra(s, True), s.l(6, -4, 11, -2, 2, "rosso"), s.e(9.6, 0, 2, mat="oro", b=1)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-16, 11, 2.6), (-12, 13, 2.4), (-19, 9, 2)], "sabbia", b=1.6)
        scia(ic, ((-20, -8, 7), (-21, -4, 6), (-20, 0, 5)))
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # il fiato
            for v in (-1, 1):
                s.nuvola([(v * 9, 12, 3), (v * 13, 13, 3.4), (v * 17, 11, 2.6)], "bianco", b=2)
        with ic.cosa(0, 0) as s:
            for v in (-1, 1):
                s.piena([(v * 5, -8), (v * 12, -9), (v * 15, -16), (v * 18, -12), (v * 15, -5), (v * 7, -4)], "osso", b=2), s.piena([(v * 6, -4), (v * 14, -3), (v * 13, 1), (v * 7, 0)], "mogano", b=1.6)
            s.piena([(-8, -8), (0, -11), (8, -8), (8, 0), (6, 7), (6, 13), (-6, 13), (-6, 7), (-8, 0)], "mogano", b=5, t=0.6), s.piena([(-6.4, 7), (6.4, 7), (7, 12), (4, 15), (-4, 15), (-7, 12)], "rosata", b=2.4, t=-0.6)
            for v in (-1, 1):
                s.d(v * 4 - 1, -2, AMBRA, 2, 2), s.l(v * 2, -4.4, v * 6.4, -3, 1.4, NERO, s=0), s.d(v * 3.4 - 1, 9, NERO, 2, 2)
            s.a(0, 13, 3.6, 0, 180, 1.8, "oro"), s.piena([(-3, -10), (0, -13), (3, -10), (0, -5)], "nero", b=1.4)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 24), (-24, 13), (-6, 11), (10, 13), (26, 11), (26, 24)], "sabbia", b=2)
        with ic.cosa(-1, 0) as s:             # impennato
            s.curva([(-9, 6), (-15, 4), (-17, 10)], 3.4, "nero", t=1)
            s.via([(-6, 5), (-9, 9), (-6, 15)], 3, "cuoio", t=-1), s.via([(-2, 6), (-1, 10), (1, 15)], 3, "cuoio"), s.via([(5, -3), (12, -1), (12, 4)], 2.6, "cuoio", t=-1), s.via([(5, -6), (12, -7), (15, -3)], 2.6, "cuoio")
            s.piena([(-10, 5), (-8, -1), (-1, -7), (3, -11), (7, -6), (6, 0), (0, 7), (-6, 9)], "cuoio", b=4), s.piena([(-1, -6), (2, -13), (6, -17), (10, -16), (15, -12), (14.6, -10), (10, -11), (7, -5)], "cuoio", b=3)
            s.curva([(7, -17), (2, -15), (-2, -10), (-4, -6)], 3, "nero", t=1), s.d(9, -14.4, NERO, 1, 2)
            for x, y in ((-7, 14), (0, 14), (11, 3), (14, -4)):
                s.d(x, y, NERO, 3, 2)


def bronco_sterrato(ic, g):
    """Mezza sull'erba, l'impronta che lascia l'asfalto, il guado, la cima."""
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-24, 12), (0, 12), (24, 5), (24, 24), (-24, 24)], c(VERDE, 6), s=0), s.p([(-24, 12), (-1, 12), (-8, 24), (-24, 24)], c(ASFALTO, 4), s=0), s.via([(-1, 12), (-8, 24)], 1.6, BIANCO, s=0)
            for x, y in ((3, 11), (7, 10), (12, 8), (17, 7), (6, 16), (14, 14)):
                s.p([(x - 1.6, y + 1), (x - 1, y - 3), (x, y), (x + 1, y - 3), (x + 1.6, y + 1)], c(VERDE, 11), s=0)
        with ic.cosa(0, 12.4, 0.96, rot=-9) as s:
            bronco(s)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:       # dall'alto: asfalto, riga, terra
            s.r(-24, -24, 48, 48, c(PAGLIA, 9), s=0), s.p([(-24, -24), (2, -24), (-8, 24), (-24, 24)], c(ASFALTO, 5), s=0), s.via([(-1, -24), (-11, 24)], 2, BIANCO, s=0)
            for x, y in ((14, -12), (17, 4), (6, 14), (3, -14), (13, 12), (18, -4)):
                s.d(x, y, c(PAGLIA, 7), 2, 1)
        with ic.cosa(0, 0, rot=58, ombra=False, dentro=ic.dentro) as s:      # il tassello
            for i in range(-6, 7):
                y = i * 4.4
                s.p([(-7, y + 2), (-1, y - 1), (-1, y + 1.6), (-7, y + 4.6)], c(TERRA, 3), s=0), s.p([(6, y + 4), (1, y + 1), (1, y + 3.4), (6, y + 6.4)], c(TERRA, 3), s=0)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 12), (-24, 0), (-14, -3), (0, 1), (14, -2), (26, 1), (26, 12)], "bosco", b=3)
        with ic.cosa(0, 11, 0.98, rot=-3) as s:
            bronco(s)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 8, 48, 18, c(MARE, 7), s=0), s.r(-24, 8, 48, 1, c(MARE, 13), s=0)
            for x, y, w in ((-18, 11, 8), (-4, 12, 9), (9, 11, 8), (-10, 15, 9), (5, 15, 8)):
                s.r(x, y, w, 1, c(MARE, 12), s=0)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(14, 8, 3), (18, 5, 2.4), (10, 9.4, 2.4), (-9, 9, 2.6), (-14, 8, 2.4), (-18, 6, 2)], "bianco", b=2)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(-9, -8, 6, mat=c(PAGLIA, 14), s=0), s.e(-11, -9, 1.4, mat=c(PAGLIA, 11), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-26, 26), (-20, 13), (-9, 12), (0, 6), (8, 3), (19, -3), (26, -2), (26, 26)], "cuoio", b=3, t=-0.6), s.via([(-6, 12), (-3, 18)], 1, MAT["cuoio"][0], s=0), s.via([(8, 6), (12, 14)], 1, MAT["cuoio"][0], s=0)
        with ic.cosa(2, 5, 0.82, rot=-27) as s:
            bronco(s)
        with ic.cosa(-13, 15) as s:           # il cartello indica giù
            s.r(-1, -8, 2.2, 14, "legno", b=1), s.p([(-6, -8), (3, -8), (6, -5), (3, -2), (-6, -2)], "giallo", b=1), s.r(-4, -5.5, 6, 1.4, NERO, s=0)


def bronco_stile(ic, g):
    """La schiuma e la spazzola, il barattolo del tetto, le macchie della mandria, il pennacchio."""
    if g == 0:
        with ic.cosa(0, 14, 0.94) as s:
            bronco(s)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-15, 12, 3), (-10, 14, 3.4), (-3, 14, 3), (4, 15, 3.4), (12, 14, 3.4), (16, 12, 2.6)], "bianco", b=2.4), s.nuvola([(-13, -5, 2.6), (-9, -6.4, 3), (-5, -5.4, 2.4)], "bianco", b=2)
            for x, y, q in ((14, -5, 2.4), (17, -10, 1.8), (-17, -10, 2)):
                s.e(x, y, q, mat="vetro", b=1, t=1.6)
        with ic.cosa(6, -9, rot=18) as s:     # la spazzola
            s.r(-8, -4, 16, 4, "legno", b=1.6, t=1, rad=1.4), s.r(-7, 0, 14, 4, "giallo", b=1)
            for x in range(-6, 7, 2):
                s.r(x, 0.4, 1, 3.6, MAT["giallo"][1], s=0)
    elif g == 1:
        with ic.cosa(-2, 3) as s:
            s.a(0, -8, 11, 190, 350, 1.4, "argento"), s.r(-13, -8, 26, 20, "argento", b=3), s.e(0, -8, 13, 3.4, "argento", b=1.2, t=1), s.e(0, -8, 11, 2.4, BIANCO, s=0), s.r(-13, -3, 26, 13, "carta", b=2), s.curva([(6, -7), (7, -2), (6.4, 2)], 3, "bianco", t=1)
        with ic.cosa(-2, 11.4, 0.54, ombra=False) as s:
            bronco(s, "turchese")
        with ic.cosa(6, -9, 0.9, rot=60) as s:     # la pennellessa di traverso
            s.r(-1.8, -15, 3.8, 10, "legno", b=1.4, t=1), s.r(-4.4, -6, 9, 4, "argento", b=1.2), s.p([(-4.4, -2), (4.4, -2), (4, 5), (0, 6), (-4, 5)], "bianco", b=1.4, t=0.6)
    elif g == 2:
        suolo(ic, 12, c(VERDE, 7), c(VERDE, 11))
        with ic.cosa(1, 15) as s:             # pezzata
            bronco(s, "bianco", "bianco", macchie=True), s.metti(s.M_e(-10, -21, 3.4, 2), NERO, s=0, su=True), s.metti(s.M_e(1, -21, 2, 1.6), NERO, s=0, su=True)
        with ic.cosa(12, -8, 1.4) as s:           # il campanaccio
            s.a(0, -2, 2, 180, 360, 1.4, "nero"), s.p([(-2.4, -2), (2.4, -2), (4, 4), (-4, 4)], "oro", b=1.6), s.e(0, 5, 1.2, mat="ferro", b=1)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 12, 48, 12, "rosso", b=1, t=-0.6), s.r(-24, 12, 48, 1.4, "oro", b=1)
        with ic.cosa(0, 15, 0.94) as s:
            bronco(s, "blu"), s.via([(-14, -10), (-9, -7.4), (-4, -10), (1, -7.4), (6, -10), (11, -7.4), (15, -10)], 1.4, "oro", s=0), s.e(15.6, -13, 2, mat="oro", b=1)
        with ic.cosa(13, 1.4) as s:           # il pennacchio: tre piume dritte
            for x, m in ((-3.6, "bianco"), (3.6, "acqua"), (0, "rosso")):
                s.piena([(x * 0.2 - 0.6, 1), (x - 2, -7), (x, -12 if x else -14), (x + 2, -7), (x * 0.2 + 0.6, 1)], m, b=1.8, t=0.6)
            s.r(-2, 0, 4.4, 2.6, "oro", b=1)
        for x in (-13, -5):
            with ic.cosa(x, -11) as s:
                s.p([(-2, 1), (0, 6), (2, 1)], "rosso" if x < -8 else "blu", b=1), s.p(stellato(0, 0, 4.4, 2, 5), "oro", b=1.4)


def cactus(s, x, y, h=16):
    s.l(x, y, x, y - h, 4.6, "verde", b=2.3), s.via([(x, y - h * 0.4), (x - 5, y - h * 0.4), (x - 5, y - h * 0.75)], 3, "verde"), s.via([(x, y - h * 0.55), (x + 5, y - h * 0.55), (x + 5, y - h * 0.85)], 3, "verde")
    for i in range(3):
        s.d(x - 0.5, y - 3 - i * 4, MAT["verde"][6], 1, 2)


def bronco_baja(ic):
    """Il V8 blu che esce dalla sabbia, il cactus, il cartello per La Paz."""
    with ic.cosa(ombra=False) as s:
        cactus(s, -12, 11, 20)
    with ic.cosa(5, 3, 0.86) as s:
        v8(s, "blu", "argento")
    with ic.cosa(6, -8) as s:                 # il filtro
        s.r(-5, -2, 10, 4, "rosso", b=1.4), s.r(-1.4, -4, 3, 2, "argento", b=1)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(-26, 26), (-24, 11), (-12, 9), (-2, 11), (8, 9), (26, 12), (26, 26)], "sabbia", b=3)
    with ic.cosa(1, 15) as s:
        s.r(-12, -4, 24, 8, "legno", b=1.2, t=0.6), scritta(s, 0.4, 0.4, "LA PAZ", CREMA)


def bronco_affare(ic):
    """La ruggine, le banconote, e la capra che non si è spostata."""
    with ic.cosa(-7, 0, 0.72) as s:
        capra(s)
    with ic.cosa(0, 15, 0.98) as s:
        bronco(s, "salvia", None, ruggine=True)
    with ic.cosa(12, -8, rot=12) as s:        # il cartellino
        s.p([(-4, -7), (4, -7), (6, -3), (6, 7), (-6, 7), (-6, -3)], "giallo", b=1.2, t=0.4), s.e(0, -4.8, 1.2, mat=NERO, s=0), grande(s, 0.4, 2, "$", c(VERDE, 5))


# ==================================================================================================== che cosa prende traguardi.py

DISEGNI = ("greta", "otto", "dottie", "madge", "fergus", "amos",
           "maggiolino_quarto", "maggiolino_km", "maggiolino_banco", "maggiolino_vernice", "maggiolino_uscite", "uovo_quarto", "uovo_litoranea", "uovo_cento", "uovo_campionario", "uovo_quaderno",
           "mini_quarto", "mini_passo", "mini_banco", "mini_carnaby", "mini_onesta", "toronado_quarto", "toronado_stile", "toronado_banco", "toronado_litoranea", "toronado_madge",
           "jetfire_quarto", "jetfire_km", "jetfire_pollice", "jetfire_vernice", "jetfire_fergus", "bronco_quarto", "bronco_sterrato", "bronco_stile", "bronco_baja", "bronco_affare")
