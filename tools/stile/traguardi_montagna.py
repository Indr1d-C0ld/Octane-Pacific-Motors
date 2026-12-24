#!/usr/bin/env python3
"""Le icone degli obiettivi «montagna»: le corse sul Passo. Quindici serie da quattro gradi e dodici imprese; gli attrezzi sono quelli di traguardi.py.

La cornice è il profilo di un monte con la neve in cima; dentro ci sono il cielo di quella sera e le creste viola del Passo. Le imprese tengono il sole di tutte le altre.
Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

import numpy as np
from scipy import ndimage as nd

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CIPRESSO, CORALLO, CREMA, CROCE, DY, LUCI, MARE, MAT, METALLO, N, NERO, NEUTRO, NUVOLE, OMBRA, PAGLIA, ROSSO, TERRA, TURCHESE,
                       VERDE_VIVO, VETRO, XX, YY, c, corona, dall_alto, di, fiamma, ford32, giro, luccica, morbida, poligono, ruota, stellato, valiant)
from traguardi_ondata2 import vette56
from traguardi_usato import muso

# ---------------------------------------------------------------------------------------------------- la cornice: un monte, con la spalla a sinistra e l'anticima a destra
MONTE = [(0, -23.7), (3.4, -20), (5, -16.6), (8, -14), (9.6, -11.4), (13, -13.4), (16, -10.6), (17.6, -7.4), (21, -4), (23.2, 2), (23.4, 15), (21, 20.4), (15.6, 23.2),
         (-15.6, 23.2), (-21, 20.4), (-23.4, 15),
         (-23.2, 3), (-20.6, -2), (-18.6, -6.4), (-15, -9), (-12, -8.4), (-9.4, -12), (-7.4, -15.4), (-4.4, -17.4), (-3, -20.6)]
FORMA = {"montagna": poligono(MONTE)}
SMALTO = {"montagna": "petrolio"}
FONDO = {"montagna": (di(CIELO, 0, 1, 2, 3, 4), "liscio")}
PROPRI, NOTTI = {}, {}

CIELI = {     # il cielo dall'alto all'orizzonte, le creste lontane e il loro filo di luce, le creste vicine e il loro
    "tramonto": (di(CIELO, 1, 2, 4, 6, 8, 10), (c(CIELO, 3), c(CIELO, 6)), (c(CIELO, 0), c(CIELO, 2))), "sera": (di(CIELO, 0, 1, 2, 3, 4, 5), (c(MARE, 2), c(CIELO, 4)), (c(VETRO, 2), c(MARE, 3))),
    "notte": (di(VETRO, 1, 2, 3, 4, 5, 6), (c(VETRO, 4), c(MARE, 4)), (c(VETRO, 1), c(VETRO, 4))), "alba": (di(MARE, 4, 5, 6, 8, 9, 11), (c(MARE, 5), c(NUVOLE, 11)), (c(CIPRESSO, 3), c(CIPRESSO, 6))),
    "fuoco": (di(TERRA, 0, 1, 2, 3, 5, 7), (c(TERRA, 1), c(TERRA, 6)), (c(TERRA, 0), c(TERRA, 2))),
}
PROFILI = [(-24, 2), (-17, -5), (-13, -2), (-6, -9), (-2, -5), (4, -11), (9, -4), (14, -7), (24, 1)], [(-24, 1), (-19, -2), (-11, 3), (-5, 0), (3, 5), (10, 1), (17, -3), (24, 0)]


def cresta(x, punti, y):
    return np.floor(np.interp(x, [p[0] for p in punti], [p[1] for p in punti]) + y)


def panorama(ic, ora="sera", y=6, vicine=True, stelle=None):
    """Il cielo a fasce nette, due file di creste viola con il filo di luce sul lato destro, e l'ombra che la cornice butta dentro."""
    d, x, v = ic.dentro, np.floor(XX - 24), np.floor(YY - 24)
    toni, lontana, vicina = CIELI[ora]
    fascia = (y - 4 + 18) / 6
    px = np.array(toni, np.uint8)[np.clip(((v + 18) // fascia).astype(int), 0, 5)]
    if stelle if stelle is not None else ora in ("notte", "sera"):
        px[(((x * 31 + v * 57) % 83 == 0) | ((x * 13 + v * 29) % 101 == 0)) & (v < y - 8)] = c(NEUTRO, 12)
    for (tono, filo), punti, giu in ((lontana, PROFILI[0], 0), (vicina, PROFILI[1], 4))[: 2 if vicine else 1]:
        q = v >= cresta(x, punti, y + giu)
        px[q] = tono
        orlo = q & (v == cresta(x, punti, y + giu)) & (cresta(x + 1, punti, y + giu) >= cresta(x, punti, y + giu))
        px[orlo] = filo
    ic.px[d] = px[d]
    ombra_cornice(ic)


def ombra_cornice(ic):
    A = ic.a & ~ic.dentro
    om = nd.binary_dilation(A, CROCE) & ic.dentro
    ic.sotto(om, OMBRA)
    due = np.zeros((N, N), bool)
    due[2:, 2:] = A[:-2, :-2]
    ic.sotto(due & ic.dentro & ~om, OMBRA)


def neve(ic, g):
    """La neve sulla cima della cornice: lo stesso rilievo del metallo, in bianco, con l'orlo che cola."""
    A = FORMA["montagna"] & ~ic.dentro
    x, y = np.floor(XX - 24).astype(int), np.floor(YY - 24)
    orlo = np.array([1, 0, 2, 3, 1, 0, 1, 2, 0])[x % 9]
    q = A & (y < np.where(x > 9, -9, -13) + orlo)
    M, B = MAT[METALLO[g]], MAT["bianco"]
    for i in range(7):
        ic.px[q & (ic.px == M[i])] = B[min(6, i + 1)]
    ic.px[q & ~np.isin(ic.px, B)] = B[2]


def scena(ic, g, ora=None, **k):
    """Quello che ogni serie ha in comune: la neve sulla cornice e il cielo di quel grado."""
    neve(ic, g)
    panorama(ic, ora or ("tramonto", "sera", "tramonto", "notte")[g], **k)


# ---------------------------------------------------------------------------------------------------- le cose che tornano in più disegni

def abete(s, x, y, h, bianco=False, mat="petrolio"):
    """Un abete a palchi, il piede in x, y; il lato destro prende l'ultimo sole."""
    n = 3 if h < 13 else 4
    s.r(x - 0.8, y - 2, 1.8, 2, "legno", b=1)
    for i in range(n):
        k = 1 - i / n
        w, b, a = h * 0.36 * (0.42 + 0.58 * k), y - 1.4 - h * 0.86 * i / n, h * (0.94 - 0.86 * i / n) if i == n - 1 else h * 0.46
        s.p([(x - w, b), (x, b - a), (x + w, b), (x + w * 0.4, b + 0.9), (x - w * 0.4, b + 0.9)], mat, b=1.6)
        if bianco:
            s.p([(x - w * 0.5, b - a * 0.42), (x, b - a), (x + w * 0.5, b - a * 0.42), (x + w * 0.1, b - a * 0.56), (x - w * 0.16, b - a * 0.36)], "bianco", b=1, s=0)
        else:
            s.l(x + 0.6, b - a * 0.62, x + w * 0.66, b - a * 0.14, 1, MAT[mat][5], s=0)


def barile(s, x=0, y=0, w=10, h=14, tappo=True, mat="rosso"):
    """Il barile del Passo: rosso, due fasce bianche, i cerchi di rinforzo, il coperchio con il tappo."""
    a = max(1.2, w * 0.16)
    s.metti(s.M_r(x - w / 2, y - h / 2, w, h) | s.M_e(x, y + h / 2, w / 2, a), mat, w * 0.42)
    q = s.M_r(x - w / 2, y - h / 2, w, h + a)
    for v in (-0.22, 0.24):
        curva_ = s.V - y - h * v - a * np.sqrt(np.clip(1 - ((s.U - x) / (w / 2)) ** 2, 0, 1))
        s.metti(q & (np.abs(curva_) < h * 0.115), "bianco", w * 0.42, s=0)
    if h >= 11:
        for v in (0.0, 0.42):
            curva_ = s.V - y - h * v - a * np.sqrt(np.clip(1 - ((s.U - x) / (w / 2)) ** 2, 0, 1))
            s.metti(q & (np.abs(curva_) < 0.5 / s.k), MAT[mat][1], s=0)
    s.e(x, y - h / 2, w / 2, a, mat, b=1, t=1.6)
    if tappo and w >= 8:
        s.e(x, y - h / 2, w / 2 - 1.4, a - 0.8, MAT[mat][2], s=0), s.d(x + w * 0.12, y - h / 2 - 0.5, "argento", 2, 1)


def nastro(s, punti, w=7.0, tratto=3.0, vuoto=2.6, sfasa=0.0, passi=10, bordo=None, orlo=True):
    """Una strada vista dall'alto: l'asfalto fra due righe bianche, i trattini gialli in mezzo."""
    p = morbida(punti, passi=passi)
    if orlo:
        s.via(p, w + 2, c(ASFALTO, 0), s=0)
    s.via(p, w, bordo or c(NEUTRO, 11), s=0), s.via(p, w - 2, c(ASFALTO, 5), s=0)
    corsa, acceso = sfasa, []
    for a, b in zip(p, p[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if corsa % (tratto + vuoto) < tratto:
            acceso.append((a, b))
        corsa += L
    for a, b in acceso:
        s.via([a, b], 1, AMBRA, s=0)


def cartello(s, x, y, w, h, scritta, mat="bosco", col=BIANCO, k=1):
    """Il cartello verde delle strade americane, con il filo bianco dentro il bordo."""
    s.r(x - w / 2, y - h / 2, w, h, mat, b=1, rad=1.4, t=0.6)
    s.metti(s.M_r(x - w / 2 + 1, y - h / 2 + 1, w - 2, h - 2, 1) & ~s.M_r(x - w / 2 + 2, y - h / 2 + 2, w - 4, h - 4, 0.6), col, s=0)
    s.t(x + 0.5, y + 0.5, scritta, col, k)


def fumi(ic, *vie, mat="nuvola", w=2):
    with ic.cosa(ombra=False) as s:
        for v in vie:
            s.curva(v, w, mat)


# ==================================================================================================== LE SERIE

def cima(s, bianco, mat="viola"):
    """Un monte di roccia: il fianco in ombra, quello al sole, la neve che scende nei canaloni."""
    s.p([(-20, 22), (-13, 9), (-10, 6), (-6, -1), (-3, -5), (0, -9), (3, -5), (6, 0), (10, 5), (13, 11), (20, 22)], mat, b=2, t=-1)
    s.p([(0, -9), (3, -5), (6, 0), (10, 5), (13, 11), (20, 22), (7, 22), (4, 13), (6, 8), (1, 3), (2.4, -3)], mat, b=2, t=1.4, s=0)
    for q in ([(-6, 2), (-8, 8), (-5, 12), (-8, 18)], [(-1, 6), (-2, 12), (1, 17)], [(9, 8), (8, 13), (12, 18)]):
        s.via(q, 1, MAT[mat][0], s=0)
    if bianco:
        s.p([(0, -9), (3, -5), (6, 0), (8, 3), (6, 4), (5, 2), (4, 6), (2.4, 2), (0, 5), (-1, 0.6), (-3.6, 4), (-4.4, 0), (-7, 3), (-6, -1), (-3, -5)], "bianco", b=2, t=0.6)
        s.p([(0, -9), (-3, -5), (-6, -1), (-7, 3), (-4.4, 0), (-3.6, 4), (-1.4, 0.6), (0.4, -4)], MAT["nuvola"][3], s=0)


def fumi_tondi(ic, tondi, mat="nuvola"):
    with ic.cosa(ombra=False) as s:
        s.nuvola(tondi, mat, b=3)


def passo_vetta(ic, g):
    """La cima con la bandierina: arriva la neve, poi gli abeti e la bandiera a scacchi, poi la corona."""
    scena(ic, g, y=8, vicine=False)
    if g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(9, 0, 7, mat=c(CIELO, 13), s=0)
    if g == 3:
        ic.alone(0, -4, 17, 3)
    with ic.cosa(0, 1, dentro=ic.dentro) as s:
        cima(s, g > 0, "viola" if g < 3 else "acqua")
    if g < 3:
        with ic.cosa(0, -7) as s:
            s.r(-0.6, -10, 1.4, 11, "argento", b=0.8)
            if g == 0:
                s.p([(0.8, -10), (9, -7.6), (0.8, -5)], "rosso", b=1)
            else:
                m = (s.U >= 0.8) & (s.U < 11) & (np.abs(s.V + 7 - np.sin((s.U - 1) * 0.6)) < 3.4)
                s.metti(m, c(NEUTRO, 13)), s.metti(m & ((np.floor((s.U - 0.8) / 2) + np.floor((s.V + 10.4) / 2)) % 2 == 0), c(ASFALTO, 2) if g == 1 else ROSSO, s=0)
    if g == 3:                                # la strada con i fari che sale
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.via([(-5, 21), (7, 16.4), (-6, 12), (5, 8.4), (-2, 5.6)], 1, c(NEUTRO, 9), s=0), s.d(5, 15, CREMA, 3, 2), s.d(-6, 11, CREMA, 3, 2), s.d(4, 7, ROSSO, 2, 2)
    if g >= 2:
        with ic.cosa(dentro=ic.dentro) as s:
            for x, y, h in ((-16, 19, 13), (-10, 20.4, 10), (11, 20.4, 11), (17, 19, 14)):
                abete(s, x, y, h, g == 3)
    if g == 3:
        with ic.cosa(0, -7) as s:
            corona(s, 0, 1, 15, 10)
        luccica(ic, 8, -14, 2), luccica(ic, -10, -4, 1)


def passo_discesa(ic, g):
    """La china: ci rotola una ruota persa, poi un sasso, poi la palla di neve che si è portata via uno sci, poi la valanga."""
    scena(ic, g, ("tramonto", "sera", "alba", "sera")[g], y=2)
    with ic.cosa(dentro=ic.dentro) as s:
        s.p([(-24, -2), (-14, 1), (-6, 7), (2, 11), (10, 17), (24, 20), (24, 24), (-24, 24)] if g < 3 else [(-24, -14), (-10, -4), (2, 8), (12, 16), (24, 19), (24, 24),
                                                                                                            (-24, 24)], "viola" if g < 2 else "bianco", b=3, t=0 if g < 2 else -0.6)
        if g < 2:
            s.via([(-24, -1.4), (-14, 1.6), (-6, 7.6), (2, 11.6), (10, 17.6), (24, 20.6)], 2, "bosco", s=0, t=1)
            for x, y in ((-16, 8), (-10, 14), (-18, 15), (-2, 17), (5, 20)):
                s.p([(x - 2, y + 1), (x, y - 1.4), (x + 2.4, y + 1)], MAT["viola"][5], s=0), s.d(x - 2, y + 1, MAT["viola"][0], 4, 1)
        elif g == 2:
            for x, y in ((-17, 6), (-9, 13), (-15, 16), (0, 18), (6, 19)):
                s.d(x, y, MAT["nuvola"][2], 4, 1), s.d(x + 1, y + 1, MAT["nuvola"][3], 3, 1)
    if g == 0:
        with ic.cosa(3, 0) as s:              # la ruota, coi dadi che se ne vanno per conto loro
            s.e(0, 0, 9.6, mat="gomma", b=2.4, t=1.6), s.a(0, 0, 6.6, 0, 360, 1.6, c(NEUTRO, 13), s=0), s.e(0, 0, 5.4, mat="rosso", b=2), s.e(0, 0, 2, mat="argento", b=1.4)
            for i in range(5):
                s.d(*[v - 0.5 for v in giro(0, 0, 3.8, i * 72 - 20)], NERO)
        with ic.cosa(ombra=False) as s:
            s.a(3, 0, 12.6, 172, 235, 1.4, AVORIO), s.a(3, 0, 15.4, 182, 222, 1.2, AVORIO)
            for x, y in ((13, 11), (16, 6), (-7, 10)):
                s.r(x, y, 2, 2, "argento", b=0.6)
    elif g == 1:
        with ic.cosa(3, 0) as s:
            s.p([(-9, 2), (-7, -6), (-1, -9.4), (6, -7), (9, -1), (7, 6), (0, 9), (-6, 7)], "grigio", b=5, t=0.2)
            for q in ([(-3, -5), (0, -2), (-1, 2)], [(4, -4), (5, 1), (2, 5)], [(-6, 2), (-4, 4)]):
                s.via(q, 1, MAT["grigio"][0], s=0)
            s.p([(-7, -5), (-2, -9), (1, -8), (-3, -6), (-5, -3)], "verde", b=1.4, s=0)
        with ic.cosa(ombra=False) as s:
            s.a(3, 0, 12.4, 170, 232, 1.4, AVORIO), s.a(3, 0, 15.4, 182, 215, 1.2, AVORIO)
            for x, y, q in ((-6, 9, 1.8), (13, 12, 2), (16, 7, 1.4)):
                s.e(x, y, q, mat="grigio", b=1.2, t=0.6)
    elif g == 2:
        with ic.cosa(dentro=ic.dentro) as s:
            abete(s, -15, 3, 11, True)
        with ic.cosa(-7, -7, rot=-62) as s:   # lo sci che spunta
            s.r(-10, -1.4, 20, 2.8, "rosso", b=1, rad=1), s.p([(9, -1.4), (13, -3.4), (14, -2), (10, 1.4)], "rosso", b=1)
        with ic.cosa(3, 0) as s:
            s.e(0, 0, 11, mat="bianco", b=9, t=0.6)
            for r_, a0, a1 in ((8, 200, 300), (5, 180, 330), (8.4, 20, 100), (4.4, 30, 130)):
                s.a(0.4, 0.4, r_, a0, a1, 1, MAT["bianco"][2], s=0)
            s.r(2, 2, 8, 3, "turchese", b=1), s.p([(9, 1.6), (13, -1), (14, 3), (10, 5)], "turchese", b=1), s.p([(-7, 5), (-2, 7), (-3, 4)], "petrolio", b=1)
        for x, y in ((14, 11), (17, 8), (12, 14), (-9, 3)):
            ic.pixel(x, y, BIANCO), ic.pixel(x + 1, y + 1, MAT["nuvola"][4])
    else:
        with ic.cosa(dentro=ic.dentro) as s:
            abete(s, 12, 3, 13, True), abete(s, 17.6, 6, 11, True)
        with ic.cosa(dentro=ic.dentro, ombra=False) as s:         # il fronte: sbuffi uno davanti all'altro
            for x, y, q, t in ((-15, -6, 5, -1), (-8, -6, 4.6, -1), (-2, -2, 4.4, -1), (4, 2, 4, -1), (-18, 1, 5, -0.4), (-11, 0, 5.4, -0.2), (-4, 4, 5, 0), (2, 8, 4.4, 0),
                               (-15, 8, 6, 0.4), (-8, 11, 5.6, 0.5), (0, 14, 5, 0.6), (6, 13, 3.4, 0.4), (-16, 17, 5.6, 0.8), (-7, 18.4, 5, 0.9)):
                s.e(x, y, q, mat="bianco", b=q * 0.8, t=t)
        with ic.cosa(-11, -1, rot=-24) as s:  # il cartello che non ce l'ha fatta
            s.r(-0.8, 2, 1.8, 6, "legno", b=1), s.p([(0, -5.6), (5, -0.6), (0, 4.4), (-5, -0.6)], "giallo", b=1), s.d(-0.5, -3, NERO, 1, 3), s.d(-0.5, 1, NERO)
        with ic.cosa(10, 18.4, 0.56, rot=12) as s:
            valiant(s, "rosso")
        for x, y in ((9, 6), (12, 8), (7, 3), (16, 10), (11, 11), (3, -5), (8, -1)):
            ic.pixel(x, y, BIANCO)


def passo_dislivello(ic, g):
    """Il cartello verde della quota: alle spalle l'Empire State, il Vesuvio, il monte Whitney, l'Everest."""
    scena(ic, g, ("tramonto", "alba", "tramonto", "notte")[g], y=9, vicine=False)
    with ic.cosa(0, 1, dentro=ic.dentro) as s:
        if g == 0:                            # i ripiani, la guglia, le finestre accese
            for x, w, h in ((-17, 7, 9), (-10, 6, 13), (7, 6, 11), (12, 8, 8)):
                s.r(x, 12 - h, w, h + 4, "viola", b=1, t=-0.6)
                for i in range(int(w // 2) - 1):
                    for j in range(int(h // 3)):
                        s.d(x + 1 + i * 2, 13.4 - h + j * 3, AMBRA) if (i * 3 + j * 5 + int(x)) % 4 == 0 else None
            s.r(-0.5, -19, 1, 6, "argento", b=0.6), s.r(-1.5, -14, 3, 4, "argento", b=1), s.r(-3, -11, 6, 4, "nuvola", b=1.2), s.r(-5, -8, 10, 8, "nuvola", b=1.6), s.r(-7, -1, 14, 16, "nuvola", b=2)
            for i in range(-2, 3):
                s.r(i * 2.4 - 0.5, -6.6 if abs(i) < 2 else 1, 1, 20, MAT["nuvola"][1], s=0)
            for x, y in ((-3, -3), (2, 0), (-5, 4), (0, 6), (4, 8), (-3, 9), (4, 2), (-1, -5)):
                s.d(x, y, AMBRA)
        elif g == 1:                          # il cono mozzo, il pennacchio, il golfo e il pino a ombrello
            s.nuvola([(2, -9, 3), (5, -12, 3.4), (9, -12, 3), (13, -9, 2.6)], "nuvola", b=3)
            s.p([(-20, 16), (-12, 8), (-6, 0), (-3, -6), (0, -4.6), (3, -6), (7, 1), (13, 9), (20, 16)], "viola", b=2.4, t=-0.4)
            s.p([(0, -4.6), (3, -6), (7, 1), (13, 9), (20, 16), (6, 16), (3, 6)], "viola", b=2, t=1.4, s=0), s.p([(-3, -6), (0, -4.6), (3, -6), (2, -3.6), (-2, -3.6)], c(LUCI, 3), s=0)
            s.d(-0.5, -5, AMBRA, 2, 1)
            for q in ([(-2, -2), (-5, 5), (-4, 9)], [(5, 2), (7, 8)], [(0, 0), (-1, 6)]):
                s.via(q, 1, MAT["viola"][0], s=0)
            s.curva([(-14.6, 12), (-15, 5), (-13, 0)], 1.6, "legno"), s.nuvola([(-16.6, -1, 2.6), (-12.6, -2.4, 3), (-9, -0.8, 2.4)], "bosco", b=2, t=0.6)
        elif g == 2:                          # le guglie di granito, al sole di sera
            P = [(-20, 16), (-17, 5), (-14, 6), (-12, -2), (-10, 0), (-8, -7), (-6, -3), (-3, -8), (-1, -12), (3, -10), (6, -5), (8, 0), (11, -1), (14, 6), (20, 13), (20, 16)]
            s.p(P, "arancio", b=2, t=-1.4)
            for q in ([(-1, -12), (3, -10), (6, -5), (8, 0), (4, 4), (5, 12), (0, 12), (1, -2)], [(-8, -7), (-6, -3), (-7, 4), (-9, 0)], [(11, -1), (14, 6), (17, 14), (12, 14),
                                                                                                                                          (11, 5)], [(-12, -2), (-10, 0), (-11, 8), (-13, 4)]):
                s.p(q, "arancio", b=1.4, t=0.8, s=0)
            for q in ([(-4, -6), (-4, 2), (-3, 10)], [(-7, -4), (-8, 6)], [(8, 0), (9, 8)], [(2, -7), (3, 0)], [(-14, 6), (-14, 12)]):
                s.via(q, 1, MAT["mogano"][1], s=0)
            s.p([(-1, -12), (3, -10), (4, -7), (2, -8), (1, -5), (-1, -8), (-2.4, -6), (-3, -8)], "bianco", b=1, t=1, s=0), s.p([(-6, 5), (-3, 3), (-1, 7), (-3, 10)], "bianco", b=1, s=0)
            s.p([(7, 3), (9, 6), (7, 10)], "bianco", b=1, s=0)
        else:                                 # la piramide nera, la fascia gialla, il pennacchio di neve strappato dal vento
            for x, y, w in ((3, -13, 15), (5, -11, 12), (6, -15, 8)):
                s.p([(x - 3, y), (x + w * 0.4, y - 1.4), (x + w, y - 0.4), (x + w * 0.5, y + 1.2)], "nuvola", b=1)
            s.p([(-21, 16), (-15, 6), (-11, 4), (-6, -4), (0, -13), (5, -6), (10, -1), (15, 7), (21, 16)], "notte", b=2, t=0.4)
            s.p([(0, -13), (5, -6), (10, -1), (15, 7), (21, 16), (5, 16), (3, 6), (4, 0), (1, -4)], "bianco", b=2.4, t=-0.4, s=0)
            s.p([(0, -13), (1, -4), (-2, -2), (-1, -7), (-4, -4)], "bianco", b=1.4, t=0.6, s=0)
            s.via([(-7, -2), (-3, -0.6), (1, -1.6)], 1.2, "ottone", s=0, t=1), s.via([(1.6, -1.6), (5, -3.4)], 1.2, "ottone", s=0, t=1.6)
            for q in ([(-9, 3), (-8, 9), (-11, 13)], [(-3, 2), (-4, 9)], [(8, 3), (7, 9), (10, 13)], [(4, 3), (5, 8)]):
                s.via(q, 1, MAT["notte"][5] if q[0][0] < 0 else MAT["nuvola"][2], s=0)
    with ic.cosa(0, 14) as s:                 # la quota
        for x in (-11, 9.4):
            s.r(x, 2, 1.8, 7, "legno", b=1)
        cartello(s, 0, -1, 30 if g else 26, 11, ("381", "1281", "4421", "8849")[g])
    if g == 2:
        with ic.cosa(dentro=ic.dentro) as s:
            abete(s, -18, 19, 11), abete(s, 18.6, 19, 10)
    if g == 3:                                # le bandierine di preghiera
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.curva([(-20, 0), (-10, 6), (0, 7), (10, 6), (20, 0)], 1, AVORIO)
            for i, k in enumerate(("blu", "bianco", "rosso", "verde", "giallo", "blu", "bianco", "rosso")):
                x = -14.6 + i * 4
                s.r(x - 1, 7 - (x / 20) ** 2 * 6, 2.6, 3, k, b=0, s=0)
        luccica(ic, -9, -9, 1)


def nodo(s, k, w, passo=132):
    """Il nodo a trifoglio fatto con la strada: si disegna dal tratto più sotto a quello più sopra."""
    t = np.linspace(0, 2 * math.pi, passo + 1)
    x, y, z = k * (np.sin(t) + 2 * np.sin(2 * t)), k * (np.cos(t) - 2 * np.cos(2 * t)), -np.sin(3 * t)
    p = list(zip(x, y))
    for sopra in (False, True):
        for i in range(passo):
            if (z[i] > 0) == sopra:
                s.via(p[i : i + 2], w + 2, c(ASFALTO, 0), s=0)
        for largo, col in ((w, c(NEUTRO, 11)), (w - 2, c(ASFALTO, 5))):
            for i in range(passo):
                if (z[i] > (0 if not sopra else -0.42)) == sopra:
                    s.via(p[i : i + 2], largo, col, s=0)
        for i in range(passo):
            if (z[i] > 0) == sopra and i % 6 < 3:
                s.via(p[i : i + 2], 1, AMBRA, s=0)


def elicoide(s, y0, giri, passo, q, w):
    """La strada a cavatappi: i mezzi giri dietro sono più scuri, quelli davanti hanno le righe."""
    P = lambda a: (q * math.cos(a), y0 + passo * a / (2 * math.pi) + 1.6 * math.sin(a))
    n = int(giri * 2)
    for i in range(1, n, 2):                  # dietro
        p = [P(math.pi * (i + j / 8)) for j in range(9)]
        s.via(p, w + 1, c(ASFALTO, 0), s=0), s.via(p, w - 0.6, c(NEUTRO, 7), s=0), s.via(p, w - 2.4, c(ASFALTO, 6), s=0)
    for i in range(0, n, 2):                  # davanti
        p = [P(math.pi * (i + j / 8)) for j in range(9)]
        s.via(p, w + 1.4, c(ASFALTO, 0), s=0), s.via(p, w, c(NEUTRO, 12), s=0), s.via(p, w - 2, c(ASFALTO, 5), s=0)
        s.via(p[1:3], 1, AMBRA, s=0), s.via(p[4:6], 1, AMBRA, s=0), s.via(p[7:8] + p[8:9], 1, AMBRA, s=0)


def passo_tornanti(ic, g):
    """Lo stesso nastro d'asfalto: una forcina, un cavatappi, un nodo, un piatto di spaghetti."""
    scena(ic, g, ("sera", "tramonto", "sera", "fuoco")[g], y=(-1, 6, 4, 2)[g], vicine=g == 1)
    if g == 0:
        with ic.cosa(1, 3, rot=-24, dentro=ic.dentro) as s:
            nastro(s, [(-22, 9.4), (-10, 7.4), (4, 7.6), (11, 4.6), (12, 0), (11, -4.6), (4, -7.6), (-8, -7), (-24, -10)], 8)
        with ic.cosa(12, -2.6, 0.62, rot=158) as s:
            dall_alto(s, "rosso")
        with ic.cosa(-8, 2) as s:             # il cartello giallo della forcina
            s.r(-0.8, 4, 1.8, 6, "legno", b=1), s.p([(0, -6.6), (6.8, 0), (0, 6.6), (-6.8, 0)], "giallo", b=1.2), s.via([(-2, 3), (-2, -1.6), (0, -3.2), (2, -1.6), (2, 1)], 1.2, NERO, s=0)
            s.p([(0, 1), (4, 1), (2, 3.6)], NERO, s=0)
    elif g == 1:
        with ic.cosa(0, -9) as s:             # l'asta e il manico
            s.r(-1.4, 0, 2.8, 6, "argento", b=1), s.r(-11, -3, 22, 5.4, "rosso", b=2, rad=2.4), s.r(-3, -3.6, 6, 6.4, "ottone", b=1.4)
        with ic.cosa(0, 0) as s:
            elicoide(s, -4, 2.5, 8.8, 9.4, 4.4)
        with ic.cosa(0, 17) as s:             # il tappo, già infilato
            s.r(-7, -2, 14, 7, "legno", b=3, t=1.8), s.e(0, -2, 7, 2, "legno", b=1, t=2.8), s.d(-4, 2, MAT["legno"][2]), s.d(3, 3, MAT["legno"][2]), s.d(0, 1, MAT["legno"][2])
            s.r(-2, -3, 4, 1.6, c(ASFALTO, 4), s=0)
    elif g == 2:
        with ic.cosa(0, 5) as s:
            nodo(s, 5, 6)
        with ic.cosa(0.6, -4.6, 0.5, rot=92) as s:
            dall_alto(s, "rosso")
        with ic.cosa(ombra=False) as s:       # stringe
            for v in (-1, 1):
                s.l(v * 15.6, -5, v * 13, -3.6, 1.4, CORALLO), s.l(v * 17, 0, v * 14.6, 0, 1.4, CORALLO)
    else:
        with ic.cosa(0, 4) as s:              # il piatto visto da sopra, con gli spaghetti d'asfalto
            s.e(0, 0, 17, 15.4, "bianco", b=2.4, t=0.6), s.metti(s.M_e(0, 0, 13.6, 12.2) & ~s.M_e(0, 0, 12.6, 11.2), c(LUCI, 3), s=0), s.e(0, 0, 11.6, 10.4, MAT["nuvola"][3], s=0)
            for i, q in enumerate(([(-11, 3), (-6, 9), (2, 10), (9, 6)], [(-10, -4), (-4, -9), (4, -9), (10, -3), (10, 4)], [(-11, 0), (-5, 4), (2, 1), (8, 7)],
                                   [(-8, -7), (-7, 0), (-1, 7), (5, 8)], [(-3, -9), (2, -4), (9, -5)], [(-9, 6), (-2, 2), (3, -4), (1, -9)])):
                nastro(s, q, 5, sfasa=i * 1.4)
        with ic.cosa(-3, 5) as s:             # polpette, sugo, basilico
            s.piena([(-5, 1), (-2, -4), (5, -3), (7, 2), (2, 5), (-3, 4)], "rosso", b=1.4), s.e(-1.4, 0, 3, mat="mogano", b=2.4, t=1), s.e(4, 1, 2.6, mat="mogano", b=2.4, t=1)
            s.piena([(0, -4), (3, -8), (6, -7), (4, -3)], "verde", b=1.4, t=0.6)
        with ic.cosa(9, -4, rot=38) as s:     # la forchetta
            s.r(-1.4, -14, 3, 13, "argento", b=1, t=0.6), s.piena([(-3.6, 3), (-3.6, 0), (-1, -2), (1.4, -2), (4, 0), (4, 3)], "argento", b=1.2, t=0.6)
            for x in (-3.6, -0.6, 2.4):
                s.r(x, 2, 1.6, 6, "argento", b=0.8, t=0.6)
        with ic.cosa(10, 13, 0.5, rot=54) as s:
            dall_alto(s, "giallo")


def passo_slalom(ic, g):
    """Le righe nere delle gomme che girano attorno ai barili; poi i paletti dello slalom, poi piovono barili dal cielo."""
    scena(ic, g, ("sera", "tramonto", "alba", "notte")[g], y=2 if g < 3 else 6, vicine=False)
    if g < 3:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:         # la strada, vista da chi guida; al terzo grado è innevata
            s.p([(-9, 0), (9, 0), (27, 24), (-27, 24)], c(ASFALTO, 8) if g < 2 else c(NEUTRO, 12), s=1)
            for v in (-1, 1):
                s.p([(v * 9, 0), (v * 7.6, 0), (v * 19, 24), (v * 27, 24)], c(ASFALTO, 10) if g < 2 else BIANCO, s=0)
                s.p([(v * 7.6, 0), (v * 7, 0), (v * 17, 24), (v * 19, 24)], BIANCO if g < 2 else c(NEUTRO, 9), s=0)
            punti = ([(7, 26), (-5, 19), (-9, 13), (-4, 6), (0, 0)], [(-3, 26), (-9, 18), (-3, 12), (5, 8), (4, 4), (0, 0)], [(-2, 26), (5, 19), (1, 13), (-5, 9), (0, 5), (2, 2), (0, 0)])[g]
            p = morbida(punti)
            for v in (-1, 1):                 # le due righe di gomma, che si stringono verso il fondo
                s.via([(x + v * (0.7 + y * 0.12), y) for x, y in p], 1.6, NERO if g < 2 else c(ASFALTO, 9), s=0)
    if g == 0:
        with ic.cosa(8, 7) as s:
            barile(s, 0, 0, 13, 18)
            s.r(-1.6, -13.4, 3.6, 3, "nero", b=1), s.e(0.2, -15, 3, 2.6, "arancio", b=2), s.d(-1, -17, BIANCO, 2, 1)       # il lampeggiante, che saluta
        with ic.cosa(ombra=False) as s:
            for a in (205, 240, 300, 335):
                s.l(*giro(8.4, -8, 5.6, a), *giro(8.4, -8, 8.6, a), 1.2, AMBRA)
    elif g == 1:
        with ic.cosa(-8, 1) as s:
            barile(s, 0, 0, 8, 11)
        with ic.cosa(12, 0) as s:
            s.r(-0.6, -9, 1.4, 16, "argento", b=0.8), s.p([(-0.6, -9), (-7, -7), (-0.6, -4.6)], "acqua", b=1, t=0.6)
        with ic.cosa(9, 11) as s:
            barile(s, 0, 0, 11, 15)
        with ic.cosa(-18, 9) as s:
            s.r(-0.6, -9, 1.4, 18, "argento", b=0.8), s.p([(0.8, -9), (8, -6.4), (0.8, -3.6)], "rosso", b=1)
    elif g == 2:
        for x, y, w in ((-5, 1, 5.6), (9, 5, 8), (-11, 11, 11)):
            with ic.cosa(x, y) as s:
                barile(s, 0, 0, w, w * 1.36)
        for x, y, k, q in ((5, -1, "blu", 0.7), (-15, -1, "rosso", 0.9), (15, 14, "rosso", 1.1)):
            with ic.cosa(x, y, q) as s:       # le bandierine delle porte
                s.r(-0.8, -7, 1.6, 13, "argento", b=0.8), s.r(0.8, -7, 5.4, 5, k, b=1)
    else:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.r(-24, 16, 48, 8, c(ASFALTO, 4)), s.r(-24, 16, 48, 1, c(ASFALTO, 9), s=0)
            for x, y, h in ((-7, -9, 5), (3, -14, 5), (15, 5, 5), (-18, 8, 5), (10, -6, 4), (-13, 0, 4)):
                s.l(x + 1, y - h, x, y, 1, ACQUA, s=0)
        for x, y, w, a in ((-13, -4, 7, 24), (13, -2, 7, -30), (1, -9, 6, 50), (-17, 9, 6, -40), (17.4, 10, 6, 18)):
            with ic.cosa(x, y, rot=a) as s:
                barile(s, 0, 0, w, w * 1.36)
        with ic.cosa(0, 19.4, 0.84) as s:
            muso(s, 0, 0, "turchese")
        with ic.cosa(1, 4) as s:              # l'ombrello, aperto sul tetto
            s.r(-0.6, -3, 1.4, 7, "legno", b=0.8)
            s.piena([(-12, 0), (-10, -5), (-5, -8), (0, -9), (5, -8), (10, -5), (12, 0), (8, -1.4), (4, 0), (0, -1.4), (-4, 0), (-8, -1.4)], "giallo", b=4)
            s.r(-0.5, -11, 1, 3, "legno", b=0.6)
            for v in (-1, 1):
                s.curva([(v * 0.6, -8.4), (v * 3.6, -5), (v * 4, -0.6)], 1, MAT["giallo"][1], s=0)


def palla(s, x, y, q, mat="notte"):
    """La palla da bowling, con i tre buchi."""
    s.e(x, y, q, mat=mat, b=q, t=0.6), s.d(x - q * 0.45, y - q * 0.55, BIANCO, 2, 1)
    for u, v in ((0.1, -0.5), (0.5, -0.44), (0.24, -0.1)):
        s.e(x + u * q, y + v * q, max(0.8, q * 0.13), mat=NERO, s=0)


def passo_birilli(ic, g):
    """I barili come birilli: uno a terra, i due che restavano, tutti all'aria, e il tabellone con il punteggio pieno."""
    scena(ic, g, ("tramonto", "sera", "fuoco", "notte")[g], y=4, vicine=False)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:             # la corsia: legno, frecce, canali
        s.p([(-11, 4), (11, 4), (24, 24), (-24, 24)], "legno", b=0, t=1.6), s.p([(-11, 4), (-9, 4), (-19, 24), (-24, 24)], c(ASFALTO, 2), s=0)
        s.p([(11, 4), (9, 4), (19, 24), (24, 24)], c(ASFALTO, 2), s=0)
        for u in (-0.6, -0.2, 0.2, 0.6):
            s.l(u * 9, 4, u * 19, 24, 1, MAT["legno"][3], s=0)
    if g == 0:
        with ic.cosa(7, 9, rot=72) as s:
            barile(s, 0, 0, 13, 18)
        with ic.cosa(-9, 11) as s:
            palla(s, 0, 0, 7.4)
        with ic.cosa(-1, 2) as s:
            s.p(stellato(0, 0, 6, 2.6, 7), AMBRA), s.p(stellato(0, 0, 3.4, 1.6, 7), BIANCO, s=0)
    elif g == 1:
        for x, y, a in ((-10, -1, -36), (10, -3, 40)):
            with ic.cosa(x, y, rot=a) as s:
                barile(s, 0, 0, 10, 14)
        with ic.cosa(0, -4) as s:             # il segno della barra: tutti giù in due tiri
            s.r(-5, -5, 10, 10, "bianco", b=1), s.p([(4, -4), (4, 4), (-4, 4)], NERO, s=0), s.l(-3.6, 3.6, 3.6, -3.6, 1, NERO, s=0)
        with ic.cosa(0, 12) as s:
            palla(s, 0, 0, 7.6, "granata")
        with ic.cosa(ombra=False) as s:
            for v in (-1, 1):
                s.l(v * 9, 8, v * 13, 6, 1.4, AVORIO), s.l(v * 10, 12, v * 15, 11.6, 1.4, AVORIO)
    elif g == 2:
        with ic.cosa(0, 3) as s:              # lo scoppio
            s.p(stellato(0, 0, 15, 7.4, 11), c(LUCI, 3)), s.p(stellato(0, 0, 11.4, 5.6, 11, -76), AMBRA, s=0), s.p(stellato(0, 0, 7, 3.6, 11), BIANCO, s=0)
        for x, y, a, w in ((-13, -3, -40, 8), (13, -5, 34, 8), (-1, -11, 12, 7.4), (-16, 11, -78, 8), (16, 9, 66, 8)):
            with ic.cosa(x, y, rot=a) as s:
                barile(s, 0, 0, w, w * 1.36)
        with ic.cosa(0, 11) as s:
            palla(s, 0, 0, 8, "blu")
    else:
        with ic.cosa(0, -4) as s:             # il tabellone
            s.r(-14.4, -8, 28.8, 15, "nero", b=1.4, rad=1, t=0.6), s.r(-12.4, -6, 24.8, 11, c(VETRO, 1), s=0), s.t(0.5, -0.5, "300", AMBRA, 2)
            for i in range(8):
                s.d(-13.6 + i * 3.8, -8, AMBRA if i % 2 else ROSSO), s.d(-13.6 + i * 3.8, 6, ROSSO if i % 2 else AMBRA)
        for x in (-13, 13):
            with ic.cosa(x, 12) as s:
                barile(s, 0, 0, 8, 11)
        with ic.cosa(0, 11) as s:             # la palla d'oro sul piedistallo
            s.r(-6, 5, 12, 4, "mogano", b=1, t=1), palla(s, 0, -0.6, 6.6, "oro")
        luccica(ic, 5, 6, 2), luccica(ic, -13, -13, 1)


def cruscotto(ic, g):
    """La plancia imbottita sotto il parabrezza, con il suo filo cromato: il bicchiere sta lì sopra."""
    with ic.cosa(dentro=ic.dentro, ombra=False) as s:
        s.p([(-24, 9), (-12, 7.4), (0, 7), (12, 7.4), (24, 9), (24, 24), (-24, 24)], ("cuoio", "blu", "granata", "nero")[g], b=3, t=0.4), s.r(-24, 15, 48, 1.4, "argento", b=0.6)
        for i, x in enumerate((-13, 13)):
            s.e(x, 18.6, 3, mat="argento", b=1), s.e(x, 18.6, 2, mat=NERO, s=0), s.l(x, 18.4, x + 1.4 - i * 2.4, 17.4, 1, ROSSO, s=0)


def calice(s, x, y, k=1.0, pieno=True):
    """Un calice di cristallo, il piede in y: alto 17."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.r(x - 0.6 * k, y - 8 * k, 1.4 * k, 7.4 * k, "vetro", b=0.8, t=2), s.e(x, y - 0.6 * k, 3.4 * k, 1.1 * k, "vetro", b=1, t=2)
    s.piena(P((-4, -17), (4, -17), (3.8, -11.6), (1.4, -8.4), (-1.4, -8.4), (-3.8, -11.6)), "vetro", b=2, t=1.6)
    if pieno:
        s.p(P((-3.4, -14.6), (3.4, -14.6), (3, -11.4), (1, -9), (-1, -9), (-3, -11.4)), "giallo", b=1.4, s=0), s.d(x - 1, y - 12 * k, CREMA), s.d(x + 1, y - 13.4 * k, CREMA)
    s.l(x - 2.6 * k, y - 16 * k, x - 2.6 * k, y - 12 * k, 1, BIANCO, s=0)


def passo_bicchiere(ic, g):
    """Il bicchiere sul cruscotto: mezzo pieno, colmo, poi la tazzina col piattino, poi la piramide di cristalli."""
    scena(ic, g, ("tramonto", "sera", "alba", "notte")[g], y=1)
    cruscotto(ic, g)
    if g < 2:
        with ic.cosa(0, 1) as s:
            s.p([(-7.4, -11), (7.4, -11), (5.6, 11), (-5.6, 11)], "vetro", b=2, t=0.6)
            y = 0 if g == 0 else -9.6
            s.p([(-6.4 + (y + 11) * 0.075, y), (6.4 - (y + 11) * 0.075, y), (4.7, 9.4), (-4.7, 9.4)], "acqua", b=2.4, t=1, s=0), s.e(0, y, 6.2 - (y + 11) * 0.075, 1.6, "acqua", b=1, t=3, s=0)
            s.l(-5, -8, -4, 8, 1, BIANCO, s=0), s.l(5.4, -6, 4.6, 2, 1, MAT["vetro"][5], s=0)
            if g == 1:                        # la pancia dell'acqua, sopra l'orlo
                s.e(0, -11, 6.6, 1.9, "acqua", b=1, t=2.4), s.d(-3, -12, BIANCO, 3, 1)
            else:
                s.e(0, -11, 7.4, 1.6, "vetro", b=1, t=1.6), s.e(0, -11, 6, 0.8, c(VETRO, 4), s=0)
        if g == 1:
            with ic.cosa(ombra=False) as s:
                for v in (-1, 1):
                    s.a(0, 0, 11.4, 90 - v * 90 - 24, 90 - v * 90 + 24, 1.2, ACQUA), s.a(0, 0, 14.4, 90 - v * 90 - 18, 90 - v * 90 + 18, 1.2, ACQUA)
            luccica(ic, -4, -14, 1)
    elif g == 2:
        with ic.cosa(0, 3) as s:
            s.e(0, 9, 15, 3.6, "bianco", b=1.6, t=0.4), s.e(0, 8.4, 9, 1.8, MAT["nuvola"][2], s=0), s.a(9, 0, 4.4, 250, 110, 2.4, "bianco")
            s.piena([(-10, -6), (10, -6), (9, 2), (5, 8), (-5, 8), (-9, 2)], "bianco", b=4, t=0.4), s.e(0, -6, 10, 2.8, "bianco", b=1, t=1), s.e(0, -5.8, 8, 1.8, c(TERRA, 3), s=0)
            s.a(0, -5.8, 5, 190, 300, 1, c(TERRA, 7), s=0)
            s.p([(-7, 4), (-3, -2), (0, 1), (3, -3), (7, 4)], c(MARE, 3), s=0), s.p([(-3, -2), (-4, -0.6), (-2, -0.6)], BIANCO, s=0), s.p([(3, -3), (1.6, -1), (4.4, -1)], BIANCO, s=0)
        with ic.cosa(12, 13, rot=-14) as s:   # il cucchiaino
            s.e(-6, 0, 2.6, 1.6, "argento", b=1), s.r(-4, -0.6, 10, 1.4, "argento", b=0.6)
        fumi(ic, [(-4, -6), (-2, -9), (-5, -12), (-3, -15)], [(2, -6), (4, -9), (1, -12), (3, -14.6)])
    else:
        with ic.cosa(0, 13) as s:
            s.r(-16, -1, 32, 2.6, "argento", b=1)
            for x in (-10.4, 0, 10.4):
                calice(s, x, -1, 0.86)
        with ic.cosa(0, -1) as s:
            for x in (-5.4, 5.4):
                calice(s, x, 0, 0.72)
        luccica(ic, -13, -2, 2), luccica(ic, 9, -11, 2), luccica(ic, 13, 1, 1)


def cappello(s, x, y, k=1.0, mat="sabbia", stella=True):
    """Il cappellone a tesa larga della Stradale: le fosse in cima, il cordone blu, la stella."""
    P = lambda *q: [(x + u * k, y + v * k) for u, v in q]
    s.e(x, y, 16 * k, 3.6 * k, mat, b=2.4), s.e(x, y + 1.2 * k, 12.4 * k, 1.8 * k, MAT[mat][1], s=0)
    s.piena(P((-8.4, 0), (-8.6, -5), (-7, -11), (-3, -13), (0, -11.4), (3, -13), (7, -11), (8.6, -5), (8.4, 0), (0, 1.6)), mat, b=5, t=0.4)
    s.curva(P((0, -11.4), (-0.6, -8), (0, -5.4)), 1, MAT[mat][1], s=0), s.curva(P((-5.6, -11), (-4.6, -8)), 1, MAT[mat][1], s=0), s.curva(P((5.6, -11), (4.6, -8)), 1, MAT[mat][1], s=0)
    s.metti(s.M_p(P((-8.6, -4), (8.6, -4), (8.6, -0.4), (0, 1.6), (-8.6, -0.4))), "blu", b=1.4, t=0.4)
    if stella:
        s.p(stellato(x, y - 3.4 * k, 4.4 * k, 1.9 * k), "oro", b=1.4)


def passo_stradale(ic, g):
    """Il cappellone della pattuglia: sulla strada, in testa all'agente, sul blocco dei verbali rimasto in bianco, sulla placca da agente vero."""
    scena(ic, g, ("tramonto", "sera", "tramonto", "notte")[g], y=6, vicine=g == 0)
    if g == 0:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.p([(-5, 9), (5, 9), (20, 24), (-20, 24)], c(ASFALTO, 5)), s.p([(-0.6, 9), (0.8, 9), (2, 24), (-2, 24)], AMBRA, s=0), s.r(-3, 13, 6, 2, c(ASFALTO, 5), s=0)
        with ic.cosa(0, 6) as s:
            cappello(s, 0, 0, 1.02)
    elif g == 1:
        with ic.cosa(0, 5) as s:
            s.piena([(-15, 18), (-11, 9.6), (-4, 8), (4, 8), (11, 9.6), (15, 18)], "sabbia", b=3, t=-0.8), s.p([(-2, 9), (2, 9), (1.4, 16), (-1.4, 16)], "blu", b=1)
            s.r(-3.4, 5, 7, 5, "pelle", b=2, t=-0.8)
            s.piena([(-7.4, -6), (7.4, -6), (7.4, 1), (4.6, 6.6), (0, 8), (-4.6, 6.6), (-7.4, 1)], "pelle", b=5, t=0.2)
            for v in (-1, 1):                 # gli occhiali a goccia: dentro c'è la strada
                s.piena([(v * 0.8, -3.6), (v * 6.6, -3.6), (v * 6.4, -0.4), (v * 3.6, 1.4), (v * 1, -0.6)], "vetro", b=1.4), s.l(v * 2.4, 0, v * 4.6, -3, 1, MAT["vetro"][5], s=0)
            s.l(-1, -3.4, 1, -3.4, 1, "ottone", s=0), s.d(-0.5, 0.6, MAT["pelle"][1], 1, 2), s.piena([(-4, 3.8), (0, 2.4), (4, 3.8), (3, 5), (0, 4.4), (-3, 5)], "mogano", b=1, s=0)
            s.d(-10, 13, AMBRA, 2, 2)
            cappello(s, 0, -5.6, 0.92)
    elif g == 2:
        with ic.cosa(1, 9, rot=-5) as s:      # il blocco: righe vuote
            s.r(-12, -11, 24, 22, "carta", b=1, t=1), s.r(-12, -11, 24, 4, "granata", b=1, t=1)
            for i in range(4):
                s.r(-9, -3.6 + i * 3.4, 18 - (i == 3) * 8, 1, c(NEUTRO, 9), s=0)
            s.l(5, 5, 9, 9, 1, c(LUCI, 3), s=0), s.l(9, 5, 5, 9, 1, c(LUCI, 3), s=0)
        with ic.cosa(12, 9, rot=32) as s:     # la penna, tappata
            s.r(-1.6, -11, 3.4, 15, "blu", b=1.4, rad=1), s.r(-1.6, 3, 3.4, 5, "oro", b=1.4, rad=1), s.r(1.4, 2.4, 1, 5, "oro", b=0.6)
        with ic.cosa(-2, -3, rot=-8) as s:
            cappello(s, 0, 0, 0.9)
    else:
        with ic.cosa(0, 9) as s:              # le ali e la placca a sette punte
            for v in (-1, 1):
                for i in range(4):
                    s.p([(v * 6, -3 + i * 2.6), (v * (21 - i * 2.6), -6 + i * 2.8), (v * (19 - i * 2.6), -2.4 + i * 2.6), (v * 6, 1 + i * 2.2)], "argento", b=1.2, t=0.4 if v < 0 else -0.4)
            s.p(stellato(0, 0, 13, 7.4, 7), "oro", b=2.4), s.e(0, 0, 6.6, mat="blu", b=1.6), s.e(0, 0, 5, mat=c(MARE, 9), s=0)
            q = s.M_e(0, 0, 5)
            s.metti(q & s.M_p([(-6, 6), (-1.4, -3.4), (1.6, 0), (3, -1.6), (6, 6)]), "bosco", 1, s=0), s.metti(q & s.M_p([(-3, -0.4), (-1.4, -3.4), (0.4, -1), (-1, 0)]), BIANCO, s=0)
        with ic.cosa(0, -4) as s:
            cappello(s, 0, 0, 0.88, stella=False), s.p(stellato(0, -3, 3, 1.4), "platino", b=1)
        luccica(ic, 9, 3, 2)


def rullo(s, x, y, cifra, w=8, h=13):
    """Una rotella del contatore: la cifra in mezzo, la prima e l'ultima che spariscono dietro il bordo."""
    s.r(x - w / 2, y - h / 2, w, h, "bianco", b=1, t=1.4), s.t(x + 0.5, y + 0.5, cifra, NERO, 1 if h < 11 else 2)
    s.r(x - w / 2, y - h / 2, w, 1, MAT["nuvola"][1], s=0), s.r(x - w / 2, y + h / 2 - 1, w, 1, MAT["nuvola"][0], s=0)


def passo_combinazione(ic, g):
    """Le tre cifre del tracciato: sul contatore, sul lucchetto, sulla manopola di una cassaforte; che poi si apre, e dentro c'è la strada."""
    scena(ic, g, ("tramonto", "sera", "sera", "notte")[g], y=6)
    if g == 0:
        with ic.cosa(0, 5) as s:
            s.r(-16.6, -10, 33.2, 20, "ottone", b=2, rad=2.4), s.r(-14.4, -7.8, 28.8, 15.6, NERO, s=1)
            for x, k in ((-9, "2"), (0, "0"), (9, "8")):
                rullo(s, x, 0, k)
            for x, y in ((-15.4, -9), (14.4, -9), (-15.4, 8), (14.4, 8)):
                s.d(x, y, MAT["ottone"][0])
        with ic.cosa(17, 3) as s:             # la levetta che le rimescola
            s.r(-1, -7, 2, 10, "argento", b=1), s.e(0, -8, 2.6, mat="rosso", b=2)
    elif g == 1:
        with ic.cosa(0, -1) as s:             # il cavo di gomma e la serratura a rotelle
            s.a(0, 1, 11.6, 0, 360, 4, "turchese", b=1.6), s.a(0, 1, 8, 20, 330, 3.4, "turchese", b=1.6, t=-0.8), s.a(0, 1, 12.6, 200, 290, 1, MAT["turchese"][6], s=0)
        with ic.cosa(0, 11) as s:
            s.r(-15, -5, 30, 10.6, "argento", b=2, rad=2), s.r(-10.4, -5, 20.8, 10.6, NERO, s=1)
            for x, k in ((-7, "4"), (0, "1"), (7, "7")):
                rullo(s, x, 0.3, k, 6, 10)
            s.d(-13.4, -1, NERO, 2, 2), s.d(12, -1, NERO, 2, 2)
    elif g == 2:
        with ic.cosa(-1, 4) as s:             # lo sportello d'acciaio e la manopola con le tacche
            s.r(-17, -15, 34, 31, "acciaio", b=2, rad=2), s.r(-14.6, -12.6, 29.2, 26, "ferro", b=1.4, rad=1), s.e(0, 0, 11.4, mat="argento", b=1.4), s.e(0, 0, 10, mat="nero", b=2)
            for i in range(20):
                s.l(*giro(0, 0, 8.6 if i % 5 else 7, i * 18), *giro(0, 0, 9.4, i * 18), 1, BIANCO, s=0)
            s.e(0, 0, 5, mat="argento", b=3), s.r(-0.8, -4, 1.8, 5, c(LUCI, 3), s=0), s.p([(-1.6, -13.4), (2, -13.4), (0.2, -10.6)], "rosso", b=0.8)
        with ic.cosa(9, 9) as s:              # le dita guantate
            s.piena([(16, 12), (4, 12), (-1, 5), (-2, 0), (4, -3), (10, 0), (16, 3)], "cuoio", b=3, t=0.4), s.r(10.4, 0, 5, 13, "granata", b=1.4, t=0.6)
            for x, y, u, v in ((1, -1, -6, -8), (3.6, -2, -1, -10), (7, -1, 4, -9)):
                s.l(x, y, u, v, 3.6, "cuoio", b=1.6, t=0.8)
            s.l(-1, 3, -7, 0, 3.6, "cuoio", b=1.6, t=0.4)
        with ic.cosa(ombra=False) as s:       # si ascolta lo scatto
            s.a(-12, -8, 3, 150, 300, 1.2, AMBRA), s.a(-12, -8, 6, 160, 290, 1.2, AMBRA)
    else:
        ic.alone(0, 3, 16, 3)
        with ic.cosa(3, 4) as s:              # il vano: dentro ci sono i monti, il sole e una strada d'oro
            s.r(-14, -14, 28, 29, "acciaio", b=2, rad=2), s.r(-11, -11, 22, 23, c(CIELO, 3), s=1)
            q = s.M_r(-11, -11, 22, 23)
            for v, k in ((-6, 5), (-2, 8), (1, 11)):
                s.metti(q & (s.V > v), c(CIELO, k), s=0)
            s.metti(q & s.M_e(2, 1, 5), CREMA, s=0), s.metti(q & s.M_p([(-11, 3), (-6, -2), (-2, 3), (2, 0), (7, 4), (11, 1), (11, 12), (-11, 12)]), "viola", 2, s=0)
            s.metti(q & (s.V > 8), "bosco", 2, s=0)
            s.via([(-6, 12), (6, 9.4), (-4, 6.8), (3, 4.6)], 1.6, MAT["oro"][5], s=0), s.via([(-6, 11.4), (5, 9)], 1, CREMA, s=0)
        with ic.cosa(-13, 4) as s:            # lo sportello spalancato, di taglio, con i chiavistelli
            s.p([(-6, -16), (4, -14), (4, 15), (-6, 18)], "argento", b=2), s.p([(-4, -12), (2, -11), (2, 11), (-4, 13)], "ferro", b=1.4), s.e(-1, 0.4, 2.6, 4.4, "ottone", b=1.4)
            s.d(-1.6, -1, NERO, 1, 3)
            for y in (-9, 0, 9):
                s.r(3.4, y - 1, 3, 2.4, "argento", b=0.8)
        luccica(ic, 10, -4, 2), luccica(ic, 1, 13, 1)


def tamburo(s, caldo, k=1.0):
    """Un tamburo di ghisa alettato, visto di fronte: `caldo` sono i toni dal bordo al centro."""
    n = 28
    for i in range(n):
        s.l(*giro(0, 0, 11 * k, i * 360 / n), *giro(0, 0, 14.4 * k, i * 360 / n), 1.6, caldo[0], s=0)
    s.e(0, 0, 13 * k, mat=caldo[0]), s.e(0, 0, 12 * k, mat=caldo[1], b=2), s.e(0, 0, 9 * k, mat=caldo[2], b=2.4)
    s.e(0, 0, 4.2 * k, mat=caldo[3], b=2), s.e(0, 0, 1.8 * k, mat=NERO, s=0)
    for i in range(5):
        x, y = giro(0, 0, 6.6 * k, i * 72 - 90)
        s.e(x, y, 1.1, mat=NERO, s=0), s.d(x - 0.5, y - 0.5, MAT["argento"][4])


def passo_freni(ic, g):
    """Il tamburo del freno: tiepido, che fuma, con le castagne sopra, incandescente come una lanterna appesa nella notte."""
    scena(ic, g, ("alba", "tramonto", "tramonto", "notte")[g], y=(13, 13, 6, 6)[g], vicine=g > 1)
    if g == 0:
        with ic.cosa(0, 5) as s:
            tamburo(s, (MAT["ferro"][4], "ferro", "acciaio", "argento")), s.a(0, 0, 11, 0, 360, 1.2, c(LUCI, 2), s=0)
        fumi(ic, [(4, -8), (6, -11), (3, -14), (5, -17)])
    elif g == 1:
        with ic.cosa(0, 6) as s:
            tamburo(s, (c(LUCI, 1), "granata", "ferro", "argento")), s.a(0, 0, 11, 0, 360, 1.6, c(LUCI, 5), s=0), s.a(0, 0, 9.4, 0, 360, 1, c(LUCI, 2), s=0)
        fumi(ic, [(-6, -5), (-8, -9), (-4, -12), (-6, -15)], [(1, -7), (3, -11), (-1, -14), (1, -18)], [(8, -5), (11, -8), (8, -11), (11, -14)], w=2.6)
    elif g == 2:
        with ic.cosa(0, 11) as s:
            for x in (-8, 0, 8):
                fiamma(s, x, 12, 8, 9)
            tamburo(s, (c(LUCI, 2), "rosso", "granata", "argento"), 0.88), s.a(0, 0, 9.8, 0, 360, 1.6, AMBRA, s=0)
        for x, y, a in ((-10.6, 1, -34), (10.6, 1, 34), (0, -3.6, 0)):
            with ic.cosa(x, y, rot=a) as s:   # le caldarroste, col taglio aperto
                s.piena([(0, -6.4), (2, -4), (5, -1.6), (5, 2), (2.4, 4), (-2.4, 4), (-5, 2), (-5, -1.6), (-2, -4)], "mogano", b=3.4, t=0.6)
                s.metti(s.M_p(morbida([(5, 1), (5, 2.4), (2.4, 4), (-2.4, 4), (-5, 2.4), (-5, 1), (0, 2)], True)), "sabbia", 1, s=0, su=True)
                s.via([(-2.4, -2), (0, 0), (2.4, -2)], 1, CREMA, s=0), s.via([(0, -3), (0, 0)], 1, CREMA, s=0)
        fumi(ic, [(-11, -6), (-13, -9), (-10, -12)], [(1, -11), (3, -13), (0, -16)], [(11, -6), (13, -8), (10, -11)])
    else:
        ic.alone(1, 6, 18, 4)
        with ic.cosa(0, 0) as s:              # il palo col gancio
            s.r(-18, -8, 2.6, 30, "legno", b=1.2, t=1), s.curva([(-17, -7), (-10, -12), (-1, -12), (1, -9)], 2, "ferro", b=1, t=1), s.a(1, -7, 2.4, 0, 360, 1.4, "ferro", t=1)
        with ic.cosa(1, 7) as s:
            tamburo(s, (c(LUCI, 3), "arancio", "giallo", "carta"), 0.84), s.a(0, 0, 9.4, 0, 360, 1.6, CREMA, s=0)
        with ic.cosa(ombra=False) as s:
            for i in range(12):
                s.l(*giro(1, 7, 14, i * 30 + 15), *giro(1, 7, 16.6, i * 30 + 15), 1.2, AMBRA)
        for x, y in ((14, -7), (-9, -2), (18, 6)):          # le falene
            with ic.cosa(x, y, ombra=False) as s:
                s.mappa(-2, -1, "#.#/###/.#.", {"#": MAT["osso"][5]})


def frenata_nera(s, punti, w=6.0, fondo=None):
    """Due righe di gomma parallele, con l'asfalto in mezzo."""
    p = morbida(punti)
    s.via(p, w, c(ASFALTO, 2), s=0), s.via(p, w - 4, fondo or c(ASFALTO, 12), s=0)


def passo_calligrafia(ic, g):
    """Le sgommate viste dall'alto: una virgola, due parentesi, una e commerciale, una firma con lo svolazzo."""
    neve(ic, g)
    A = c(ASFALTO, 12)
    ic.px[ic.dentro] = A
    x, y = np.floor(XX).astype(int), np.floor(YY).astype(int)
    ic.px[ic.dentro & ((x * 7 + y * 13) % 23 == 0)], ic.px[ic.dentro & ((x * 11 + y * 5) % 31 == 0)] = c(ASFALTO, 11), c(NEUTRO, 9)
    ic.px[ic.dentro & (np.abs(DY - 17.5) < 1)] = BIANCO
    ombra_cornice(ic)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        if g == 0:
            frenata_nera(s, [(3, -2), (4, 5), (-1, 11), (-10, 15)], 6, A), s.e(-1, -3, 6.8, mat=c(ASFALTO, 2), s=0), s.a(-1, -3, 4, 130, 380, 1.2, A, s=0)
        elif g == 1:
            frenata_nera(s, [(-9, -8), (-14, -1), (-14, 7), (-9, 14)], 6, A), frenata_nera(s, [(9, -8), (14, -1), (14, 7), (9, 14)], 6, A)
        elif g == 2:
            p = [(14, 14), (5, 5), (-3, -3), (-5, -8), (-1, -12), (4, -9), (2, -4), (-6, 1), (-10, 7), (-6, 13), (2, 13), (8, 7), (11, 2)]
            frenata_nera(s, p, 5.4, A)
        else:                                 # la firma: una riga sola, piena, e sotto lo svolazzo doppio
            s.curva([(-16, 6), (-12, -4), (-7, -11), (-5, -7), (-9, 4), (-6, 8), (-1, -1), (1, 0), (-1, 7), (3, 7), (6, -1), (8, 1), (6, 7), (10, 6), (13, 1)], 2, c(ASFALTO, 2), s=0)
            frenata_nera(s, [(16, 8), (8, 12), (-2, 12), (-12, 14)], 4.8, A)
    if g == 0:
        with ic.cosa(-10, 15, 0.66, rot=-108) as s:
            dall_alto(s, "rosso")
        fumi_tondi(ic, [(-17, 11, 2.4), (-14, 8.6, 2), (-18, 7.6, 1.6)])
    elif g == 1:
        with ic.cosa(0, 3, 0.96, rot=14) as s:
            dall_alto(s, "giallo")
    elif g == 2:
        with ic.cosa(12, 1, 0.72, rot=20) as s:
            dall_alto(s, "turchese", True)
        fumi_tondi(ic, [(15, 14, 2.6), (12, 16, 2), (17, 10, 1.8)])
    else:
        with ic.cosa(-14, 14, 0.62, rot=-100) as s:
            dall_alto(s, "rosso", True)
        with ic.cosa(12, -6, rot=36) as s:    # il pennino, che firma
            s.r(-2.4, -14, 5, 9, "granata", b=2, t=1), s.r(-2.8, -6, 5.8, 2, "oro", b=1), s.p([(-2.6, -4), (3, -4), (3.4, 1), (0.4, 8), (-2.8, 1)], "oro", b=1.6)
            s.l(0.4, 1, 0.4, 7, 1, NERO, s=0), s.d(0, 0, NERO)


def scalatore(s, x, y, giacca, k=1.0, cap="rosso", piccozza=True, lampada=False):
    """Un rivale in cordata, alto undici pixel: berretto, faccia, giacca, zaino, piccozza."""
    s.r(x - 4.4 * k, y - 6 * k, 3 * k, 5 * k, "cuoio", b=1.2), s.r(x - 2.6 * k, y - 6.4 * k, 5.4 * k, 5 * k, giacca, b=1.6, t=0.4)
    s.r(x - 2.4 * k, y - 1.8 * k, 2 * k, 3 * k, "jeans", b=0.8), s.r(x + 0.8 * k, y - 1.8 * k, 2 * k, 3 * k, "jeans", b=0.8)
    s.e(x + 0.4 * k, y - 8.6 * k, 2.6 * k, 2.6 * k, "pelle", b=2, t=0.4), s.metti(s.M_e(x + 0.4 * k, y - 9 * k, 2.9 * k, 2.9 * k) & (s.V < y - 9.2 * k), cap, 1.2), s.d(x + 1.4 * k, y - 8.6 * k, NERO)
    if piccozza:
        s.l(x + 2 * k, y - 4 * k, x + 5 * k, y - 8.6 * k, 1, "legno", t=1), s.via([(x + 3.4 * k, y - 9.8 * k), (x + 6.6 * k, y - 8 * k)], 1, "argento", t=1)
    if lampada:
        s.d(x + 1.6 * k, y - 10.4 * k, CREMA, 2, 1)


def passo_cordata(ic, g):
    """La cordata dei rivali battuti: tre in salita, il rifugio pieno, la fotografia in vetta, le lampade accese sotto l'ultimo gradino."""
    scena(ic, g, ("tramonto", "sera", "alba", "notte")[g], y=4)
    COL = (("rosso", "blu"), ("giallo", "rosso"), ("turchese", "arancio"), ("arancio", "verde"), ("viola", "giallo"), ("verde", "bianco"), ("blu", "rosso"), ("rosa", "turchese"))
    if g in (0, 1):
        P = [(-24, 20), (-14, 14), (-4, 10), (6, 2), (14, -2), (24, -6), (24, 24), (-24, 24)] if g == 0 else [(-24, 20), (-14, 16), (-2, 13), (4, 8), (10, 7), (24, 6), (24, 24), (-24, 24)]
        with ic.cosa(dentro=ic.dentro) as s:
            s.p(P, "viola", b=3, t=0.2), s.via(P[:6], 2, "bianco", s=0)
            for u, v in ((-8, 16), (4, 11), (12, 4), (0, 19), (15, 14)):
                s.p([(u - 2, v + 1), (u, v - 2), (u + 3, v + 1)], MAT["viola"][5], s=0), s.d(u - 2, v + 1, MAT["viola"][0], 5, 1)
    if g == 0:
        posti = ((-13, 13), (-1.4, 7), (10, -1.4))
        with ic.cosa(ombra=False) as s:
            s.curva([(-13, 9), (-7, 8), (-1.4, 3), (4, 1), (10, -5.4)], 1.2, "giallo")
        for (x, y), k in zip(posti, COL):
            with ic.cosa(x, y) as s:
                scalatore(s, 0, 0, k[0], 1, k[1])
    elif g == 1:
        with ic.cosa(8, 7) as s:              # il rifugio: pietra, legno, neve sul tetto, tutte le finestre accese
            s.r(-9, -9, 19, 10, "legno", b=1.4, t=1), s.r(-9, -2, 19, 3.4, "grigio", b=1), s.p([(-12, -8), (-1, -16.4), (2, -16.4), (13, -8), (11, -7), (-10, -7)], "bianco", b=1.6)
            s.r(5, -18, 3, 5, "grigio", b=1)
            for x in (-7, 3.6):
                s.r(x, -6, 4, 3.6, AMBRA), s.r(x + 1.6, -6, 1, 3.6, MAT["legno"][0], s=0)
            s.r(-1.6, -6, 3.6, 7, "rosso", b=1)
        fumi(ic, [(15, -12), (17, -15), (14, -17)])
        with ic.cosa(ombra=False) as s:
            s.curva([(-17, 12), (-11, 10), (-6, 9)], 1.2, "giallo")
        for (x, y), k in zip(((-17, 16), (-10.4, 14.6), (-4, 13), (4, 19), (11, 19.4), (17.4, 18)), COL):
            with ic.cosa(x, y, 0.86) as s:
                scalatore(s, 0, 0, k[0], 1, k[1], piccozza=x < -4)
    elif g == 2:
        with ic.cosa(dentro=ic.dentro) as s:
            s.p([(-24, 22), (-19, 14), (-13, 12), (13, 12), (19, 14), (24, 22), (24, 24), (-24, 24)], "bianco", b=3)
        with ic.cosa(0, 3) as s:              # la croce di vetta
            s.r(-1, -16, 2.4, 22, "legno", b=1, t=1), s.r(-5, -12, 10.4, 2.4, "legno", b=1, t=1)
        for (x, y), k in zip(((-12.6, 7), (-4.6, 6), (4.6, 6), (12.6, 7), (-15.6, 16), (-6, 17), (4, 17), (14, 16)), COL):
            with ic.cosa(x, y, 0.98) as s:
                scalatore(s, 0, 0, k[0], 1, k[1], piccozza=False)
        with ic.cosa(ombra=False) as s:       # il lampo
            s.p(stellato(17, -5, 6, 2, 4), CREMA, s=0), s.p(stellato(17, -5, 3, 1.4, 4), BIANCO, s=0)
    else:
        with ic.cosa(1, 1, dentro=ic.dentro) as s:
            s.p([(-24, 24), (-16, 16), (-11, 13), (-8, 6), (-3, 3), (0, -5), (4, -5), (8, 2), (12, 5), (15, 12), (24, 20), (24, 24)], "jeans", b=2.4, t=0.4)
            s.p([(0, -5), (4, -5), (8, 2), (12, 5), (9, 7), (6, 3), (4, 7), (2, 0), (-1, 4), (-3, 3)], "bianco", b=2, s=0)
        with ic.cosa(ombra=False) as s:       # la fila di lampade che sale
            p = morbida([(-15, 19), (-4, 15), (9, 14), (6, 8), (-4, 7), (-2, 1), (2, -4)])
            s.via(p, 1, MAT["giallo"][1], s=0)
            for i in range(2, len(p), 5):
                s.e(*p[i], 1.4, mat=AMBRA), s.d(p[i][0] - 0.5, p[i][1] - 0.5, BIANCO)
        with ic.cosa(3, -5) as s:             # in cima, braccia in alto
            for v in (-1, 1):
                s.l(v * 1.6, -6, v * 5.6, -11, 1.8, "rosso", b=0.8)
            scalatore(s, 0, 0, "rosso", 1.06, "blu", piccozza=False)
        luccica(ic, -10, -6, 2), luccica(ic, 13, -5, 1)


def onde(s, y, col=None):
    """Il mare attorno all'arca."""
    s.r(-24, y, 48, 30, "acqua", b=0, t=-1)
    s.metti((s.V > y) & (np.floor(s.V - y).astype(int) % 4 == 0) & ((np.floor(s.U + 40) + np.floor(s.V) * 3).astype(int) % 11 < 6), col or MAT["acqua"][5], s=0)


def arca(s, k=1.0, oblo=3):
    """L'arca: lo scafo di assi, la casetta col tetto a due falde; la chiglia in y = 0. Alta 24."""
    P = lambda *q: [(u * k, v * k) for u, v in q]
    s.p(P((-9, -10), (-9, -18), (9, -18), (9, -10)), "legno", b=1.4, t=1.6), s.p(P((-11.4, -17), (-7, -23), (7, -23), (11.4, -17)), "rosso", b=1.4)
    s.piena(P((-20, -13), (-14, -10.6), (0, -10), (14, -10.6), (20, -13), (17, -3), (11, 0), (-11, 0), (-17, -3)), "legno", b=3, t=0.8)
    for v in (-7, -3.6):
        s.via(P((-17.6, v), (17.6, v)), 1, MAT["legno"][1], s=0, su=True)
    s.via(P((-19.4, -12.4), (-14, -10), (0, -9.4), (14, -10), (19.4, -12.4)), 1, MAT["legno"][6], s=0)
    for i in range(oblo):
        s.r((i - (oblo - 1) / 2) * 5.4 * k - 1.6, -16 * k, 3.2, 3.2, AMBRA)


def musetto(s, x, y, mat, k=0.36):
    """Un'auto che si affaccia dal ponte: tetto, vetro, cofano e due fari."""
    s.r(x - 2.6, y - 6, 5.2, 3, mat, b=1, t=0.4), s.r(x - 1.8, y - 5, 3.6, 2, "vetro", b=0.6, t=1), s.r(x - 4, y - 3, 8, 4, mat, b=1.4, rad=0.8, t=0.4), s.d(x - 3.4, y - 2, CREMA, 2, 1)
    s.d(x + 1.6, y - 2, CREMA, 2, 1), s.r(x - 1.4, y - 1.6, 3, 1, "argento", b=0)


def stella_alpina(s, x, y, q=8, occhi=False):
    """La stella alpina: due giri di petali di feltro, i bottoncini gialli."""
    for n, k, t in ((8, 1, -0.6), (7, 0.72, 0.8)):
        for i in range(n):
            a = i * 360 / n + (0 if k == 1 else 14)
            u, v = giro(x, y, q * k * 0.6, a)
            z, w = giro(x, y, q * k, a)
            s.l(u, v, z, w, max(1.6, q * 0.34 * k), "bianco", b=1, t=t)
    s.e(x, y, q * 0.34, mat="giallo", b=1.4)
    for i in range(5):
        s.d(*[v - 0.5 for v in giro(x, y, q * 0.2, i * 72)], MAT["ottone"][2])


def passo_arca(ic, g):
    """L'arca: due auto alla passerella, il ponte che si riempie, la pioggia, e poi in secca sulla cima con l'arcobaleno e la colomba."""
    scena(ic, g, ("tramonto", "sera", "notte", "alba")[g], y=6, vicine=g == 0, stelle=False)
    if g == 0:
        with ic.cosa(dentro=ic.dentro) as s:
            s.p([(-24, 15), (24, 15), (24, 24), (-24, 24)], "bosco", b=1)
        with ic.cosa(3, 15, 0.92) as s:
            arca(s)
        with ic.cosa(-9, 17) as s:            # la passerella e la prima coppia
            s.p([(-13, 3), (4, -10), (7, -8), (-7, 4)], "legno", b=1, t=2)
        for x, y in ((-6.4, 9), (-14, 16)):
            with ic.cosa(x, y) as s:
                musetto(s, 0, 0, "turchese")
    elif g == 1:
        with ic.cosa(0, 15) as s:
            arca(s)
        for x, y, k in ((-13, 3, "rosso"), (13, 3, "giallo"), (-4.6, 4.4, "blu"), (4.8, 4.4, "bianco")):
            with ic.cosa(x, y) as s:
                musetto(s, 0, 0, k)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            onde(s, 13)
        for x, y in ((-10, 14), (9, 14), (-1, 17)):
            ic.pixel(x, y, BIANCO), ic.pixel(x + 1, y, BIANCO)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-15, -8, 5), (-8, -11, 5), (8, -10, 5), (15, -7, 5), (0, -14, 5)], "ferro", b=4, t=1)
            for i in range(16):
                x, y = -20 + (i * 17) % 41, -6 + (i * 11) % 19
                s.l(x + 1.4, y - 4, x, y, 1, c(MARE, 9), s=0)
        with ic.cosa(0, 15, rot=-7) as s:
            arca(s)
            for x, y, k in ((-14, -13, "rosso"), (-5.4, -11.4, "verde"), (3.4, -11.4, "arancio"), (12.4, -13, "turchese"), (-4.4, -23, "giallo"), (4.6, -23, "viola")):
                musetto(s, x, y, k)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.piena([(-26, 15), (-18, 10), (-11, 15), (-3, 11), (4, 16), (12, 12), (19, 16), (26, 12), (26, 28), (-26, 28)], "acqua", b=2.4, t=-0.4)
            s.curva([(-22, 11), (-18, 10), (-14, 12)], 1.4, BIANCO, s=0), s.curva([(-6, 12), (-3, 11), (0, 13)], 1.4, BIANCO, s=0), s.curva([(9, 13), (12, 12), (16, 14)], 1.4, BIANCO, s=0)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            for i, k in enumerate((ROSSO, c(TERRA, 11), AMBRA, VERDE_VIVO, TURCHESE, c(CIELO, 4))):
                s.a(0, 5, 19 - i * 1.5, 180, 360, 1.6, k, s=0)
        with ic.cosa(dentro=ic.dentro) as s:
            s.p([(-24, 24), (-17, 17), (-12, 12), (-7, 10), (7, 10), (12, 12), (17, 17), (24, 24)], "viola", b=3)
            s.p([(-13, 13), (-7, 10), (7, 10), (13, 13), (9, 15), (6, 18), (1, 15), (-3, 19), (-6, 15), (-10, 17)], "bianco", b=2, s=0)
        with ic.cosa(0, 13, 0.84, rot=5) as s:
            arca(s)
            for x, y, k in ((-14, -13, "rosso"), (-4.8, -11.4, "verde"), (4.4, -11.4, "giallo"), (13.6, -13, "turchese")):
                musetto(s, x, y, k)
        with ic.cosa(-12, -5, ombra=False) as s:       # la colomba, col rametto
            s.p([(-5, 0), (0, -1), (3, -2), (5, -1), (3, 1), (-1, 2)], "bianco", b=1), s.p([(-1, -1), (-4, -6), (1, -4), (2, -1)], "bianco", b=1, t=0.6), s.l(5, 0, 7, 2, 1, VERDE_VIVO)


def scarpone(s, mat="cuoio", ramponi=False):
    """Lo scarpone di profilo, la punta a destra: il collo alto, i ganci d'ottone, i lacci rossi, la suola a carro armato in y = 0."""
    s.piena([(-9, -22), (0, -22.4), (1, -15), (4, -11.6), (11, -9.6), (14, -6), (14, -3), (-10, -3), (-10.4, -8), (-8.4, -14)], mat, b=4, t=0.4)
    s.r(-10.4, -24, 12, 4, "carta", b=1.6, rad=1.4), s.via([(-9, -8), (-4, -6), (2, -5)], 1, MAT[mat][1], s=0), s.piena([(8, -9.6), (12, -8.4), (14, -5), (13.6, -3), (8, -3.4)], mat, b=2.4, t=1.2)
    for i in range(4):
        x, y = 0.6 + (i > 1) * (i - 1) * 2, -18.6 + i * 3
        s.l(x - 4, y + 0.6, x + 0.6, y - 0.6, 1.4, "rosso", b=0.6, s=0, t=1), s.d(x - 4.6, y, MAT["ottone"][5], 1, 1)
    s.r(-11, -3.4, 26, 3.4, "gomma", b=1, t=1.6)
    for i in range(6):
        s.r(-10.6 + i * 4.4, -0.6, 2.8, 2, "gomma", b=0.6, t=1, s=0)
    if ramponi:
        s.r(-11, -1.4, 26, 1.6, "argento", b=0.8)
        for i in range(6):
            s.p([(-10.6 + i * 4.6, 0), (-7.4 + i * 4.6, 0), (-9 + i * 4.6, 4)], "argento", b=0.8)
        s.p([(14, -2), (18.6, 0), (14, 1)], "argento", b=0.8), s.r(-3, -7, 2, 6, "granata", b=0.6)


def passo_scarponi(ic, g):
    """Lo scarpone: sul pedale, coi ramponi, con corda e piccozza, e appeso al soffitto del settimo grado."""
    scena(ic, g, ("sera", "alba", "tramonto", "notte")[g], y=6, vicine=g in (1, 2))
    if g == 0:
        with ic.cosa(dentro=ic.dentro) as s:  # la pedaliera
            s.p([(-24, 18), (24, 14), (24, 24), (-24, 24)], "nero", b=2, t=1)
        with ic.cosa(6, 14, rot=-24) as s:
            s.r(-10, -1, 21, 4.6, "argento", b=1.4, rad=1)
            for i in range(5):
                s.r(-8 + i * 4, 0, 1.6, 2.6, "gomma", b=0)
            s.l(0, 3, 3, 10, 2.6, "acciaio")
        with ic.cosa(0, 11, rot=-24) as s:
            scarpone(s)
    elif g == 1:
        with ic.cosa(dentro=ic.dentro) as s:
            s.piena([(-26, 17), (-12, 14.6), (2, 16), (14, 14), (26, 16), (26, 28), (-26, 28)], "bianco", b=3)
        with ic.cosa(-2, 12) as s:
            scarpone(s, "cuoio", True)
        for x, y in ((14, 11), (17, 8), (-15, 11), (18, 13)):
            ic.pixel(x, y, BIANCO), ic.pixel(x + 1, y, BIANCO)
    elif g == 2:
        with ic.cosa(1, 1, rot=38) as s:      # la piccozza, dietro
            s.r(-1.2, -14, 2.6, 34, "legno", b=1, t=1), s.piena([(-12, -11), (-6, -15), (0, -16), (7, -15), (9, -13), (0, -12.6), (-6, -12)], "argento", b=1.4)
            s.p([(-1, 20), (1.4, 20), (0.2, 24)], "argento", b=0.8)
        with ic.cosa(-1, 13, 0.92) as s:
            scarpone(s, "mogano", True)
        with ic.cosa(12, 11) as s:            # la corda arrotolata e il moschettone
            for q in (8, 6, 4):
                s.e(0, 0, q, q * 0.92, "giallo", b=1.2, t=0.6), s.togli(s.M_e(0, 0, q - 7.6 + 5, (q - 7.6 + 5) * 0.92)) if q == 4 else None
            for i in range(10):
                s.d(*giro(0, 0, 6.8, i * 36), c(LUCI, 3))
            s.r(-1.4, -9, 3, 5, "rosso", b=1)
        with ic.cosa(-14, 1) as s:
            s.a(0, 0, 4, 0, 360, 1.8, "argento", t=0.6), s.r(2.6, -2.4, 2, 5, "rosso", b=0.8)
    else:
        ic.alone(-6, 0, 12, 2)
        with ic.cosa(dentro=ic.dentro) as s:  # la parete, che strapiomba
            s.p([(3, -24), (4, -13), (8, -9), (7, -3), (12, 2), (10, 8), (15, 12), (13, 24), (24, 24), (24, -24)], "viola", b=3, t=0.6)
            for q in ([(12, -16), (11, -9), (15, -3)], [(17, 2), (15, 7), (19, 13)], [(19, -10), (18, -4)]):
                s.via(q, 1, MAT["viola"][0], s=0)
        with ic.cosa(ombra=False) as s:       # il chiodo, il moschettone, la corda
            s.curva([(5, -9), (-4, -4), (-13, -7), (-17, 0), (-15, 8)], 1.8, "giallo", t=0.4)
        with ic.cosa(6, -10) as s:
            s.a(-1, 2, 2.6, 0, 360, 1.4, "argento"), s.r(-1, -1.4, 6, 1.8, "argento", b=0.8)
        with ic.cosa(-4, 12, 0.94, rot=-26) as s:
            scarpone(s, "granata", True)
        with ic.cosa(16.4, 13) as s:
            stella_alpina(s, 0, 0, 5.4)
        with ic.cosa(-9, 18) as s:
            s.r(-7.4, -3.4, 15, 7.4, "ottone", b=1.2, rad=1, t=0.6), s.t(0.5, 0.5, "VII", NERO)


def passo_voli(ic, g):
    """Il guardrail sfondato: il muso che si affaccia, l'auto a mezz'aria con vista sulla valle, il deltaplano, e il rottame a valle con la cassetta della posta."""
    scena(ic, g, ("tramonto", "sera", "tramonto", "alba")[g], y=8, vicine=False)
    if g < 3:                                 # le luci della città in fondo
        x, y = np.floor(XX).astype(int), np.floor(YY - 24).astype(int)
        ic.px[ic.dentro & (y > 10) & ((x * 7 + y * 11) % 17 == 0)], ic.px[ic.dentro & (y > 13) & ((x * 5 + y * 13) % 29 == 0)] = AMBRA, CREMA
    if g == 0:
        with ic.cosa(dentro=ic.dentro) as s:
            s.p([(-24, 5), (-5, 5), (-2, 9), (-6, 13), (-3, 18), (-7, 24), (-24, 24)], "viola", b=3, t=0.6), s.r(-24, 4, 20, 2.4, c(ASFALTO, 6), s=0)
        with ic.cosa(-14, 3) as s:            # il moncone di guardrail
            s.r(-1.4, -4, 3, 6, "legno", b=1), s.curva([(-12, -4), (-2, -4), (4, -5), (7, -9)], 3, "argento", t=0.6), s.curva([(-12, -1.4), (-2, -1.4), (5, -2), (9, -5)], 2.6, "argento", t=-0.6)
        with ic.cosa(2, 5, 0.86, rot=22) as s:
            valiant(s, "rosso")
        for x, y in ((3, 12), (7, 16), (1, 16), (13, 14)):
            with ic.cosa(x, y) as s:
                s.e(0, 0, 1.4, 1.2, "grigio", b=1)
    elif g == 1:
        with ic.cosa(dentro=ic.dentro) as s:  # la terrazza del belvedere
            s.p([(11, 5), (24, 4), (24, 24), (17, 24), (15, 16), (12, 12)], "viola", b=2.4, t=0.6), s.r(11, 4, 13, 2, "grigio", b=1)
        with ic.cosa(-5, 11, 0.8, rot=-14) as s:
            valiant(s, "turchese", 1)
        with ic.cosa(ombra=False) as s:       # le ruote girano a vuoto
            for x, y, u, v in ((-18, 15, -20, 17), (-15, 18, -17, 20), (-11, 18, -11, 21), (3, 14, 1, 17), (7, 13, 8, 16)):
                s.l(x, y, u, v, 1.2, AVORIO)
        with ic.cosa(16, -2) as s:            # il cannocchiale a moneta, puntato sullo spettacolo
            s.r(-1, 0, 2.4, 7, "argento", b=1), s.r(-3, 5.4, 6.4, 1.6, "argento", b=0.6), s.l(4, -6, -5, -2.4, 5, "ferro", b=2, t=2), s.e(-5.6, -2, 2.6, mat="vetro", b=1, t=2)
            s.d(-7, -3, BIANCO), s.d(0, 0.6, AMBRA, 2, 1)
    elif g == 2:
        with ic.cosa(0, -3, rot=-10) as s:    # l'ala a strisce
            q = [(-19, 5), (0, -9), (19, 5), (12, 3), (6, 5.4), (0, 3), (-6, 5.4), (-12, 3)]
            s.p(q, "giallo", b=2)
            m = s.M_p(q)
            s.metti(m & (np.abs(s.U) > 6) & (np.abs(s.U) < 12), "rosso", 2, s=0), s.metti(m & (np.abs(s.U) > 17), "rosso", 2, s=0), s.l(0, -9, 0, 3, 1, MAT["ottone"][1], s=0)
            for v in (-1, 1):
                s.l(v * 0.6, 3, v * 8, 12, 1, "argento")
        with ic.cosa(1, 17, 0.74, rot=-10) as s:
            valiant(s, "turchese")
        with ic.cosa(ombra=False) as s:
            for x, y, w in ((-20, -4, 5), (-17, 10, 4), (15, 13, 5)):
                s.r(x, y, w, 1, AVORIO)
    else:
        with ic.cosa(dentro=ic.dentro) as s:  # la scarpata e il prato
            s.p([(-24, -6), (-17, -3), (-13, 4), (-9, 7), (-7, 14), (-24, 16)], "viola", b=3), s.r(-24, 12, 48, 12, "verde", b=2), s.r(-24, 12, 48, 1, MAT["verde"][5], s=0)
        with ic.cosa(1, 17, 0.9, rot=7) as s: # il rottame: porta aperta, tetto schiacciato, fiori nel vano motore
            s.p([(-12, -9), (-8, -13), (3, -12.4), (9, -9)], "mogano", b=2, t=1), s.p([(-9.4, -9.4), (-7, -11.8), (-1, -11.4), (-1, -9.4)], NERO, s=0)
            s.p([(0.6, -11.4), (3, -11), (6.4, -9.4), (0.6, -9.4)], NERO, s=0)
            s.p([(-19, -8.4), (-17, -10), (9, -9.6), (18, -7.6), (19.4, -5), (18, -2), (-18, -2), (-20, -5)], "turchese", b=2.6, t=-0.6)
            for x, y, u, v in ((-15, -7, 4, 3), (3, -8, 5, 3), (10, -5, 4, 2), (-6, -5, 4, 2)):
                s.r(x, y, u, v, "mogano", b=1, s=0, t=0.6)
            ruota(s, -11, -2, 3.8, "ferro"), s.e(12, -2, 3, mat=NERO, s=0), s.e(18, -6, 1.6, mat=NERO)
            for x, k in ((9, "rosso"), (12, "giallo"), (15, "rosa")):
                s.l(x, -9, x, -12, 1, VERDE_VIVO), s.e(x, -13, 1.6, mat=k, b=1)
        with ic.cosa(-15, 11) as s:           # la cassetta della posta
            s.r(-0.8, -2, 1.8, 11, "legno", b=0.8), s.r(-5, -8, 10.4, 6.6, "argento", b=2, rad=2), s.r(4, -11, 1.4, 5, "rosso", b=0.6), s.r(2, -11, 3, 2.4, "rosso", b=0.6)
            s.r(-4, -5, 3, 1, NERO, s=0)
        fumi(ic, [(3, 4), (5, 0), (2, -4), (5, -8)])


def passo_imperial(ic):
    """L'Imperial di fronte che scende la gradinata, con il pianoforte a coda legato sul tetto: il coperchio alzato, la corda, una nota che scappa."""
    panorama(ic, "tramonto", y=6, vicine=False)
    with ic.cosa(dentro=ic.dentro) as s:      # la gradinata
        for i, y in enumerate((8, 11, 14.6, 19)):
            w = 13 + i * 4
            s.r(-w, y, w * 2, 6, "nuvola", b=0, t=-1.4 + i * 0.3, s=0), s.r(-w, y, w * 2, 1, BIANCO, s=0)
    with ic.cosa(0, 17) as s:                 # le pinne, i fari staccati, il muso largo
        for v in (-1, 1):
            s.p([(v * 8, -10), (v * 14.6, -15), (v * 13, -7)], "granata", b=1.4, t=1)
        muso(s, 0, 0, "rosso", 1.06)
    with ic.cosa(0, -4) as s:                 # il pianoforte, la tastiera verso chi guarda: il coperchio alzato, le corde, i tasti, le gambe
        s.p([(-9, -5), (-8, -15), (4, -17), (11, -13), (10, -5)], "mogano", b=1.8, t=1.6), s.p([(-10, -4), (-8, -8), (8, -8), (10, -4)], "ottone", b=0.8, s=0)
        for i in range(6):
            s.l(-7 + i * 3, -4, -5.4 + i * 2.4, -8, 1, MAT["ottone"][1], s=0)
        for x in (-9, 8):
            s.p([(x - 0.6, 2), (x + 2, 2), (x + 1.4, 6), (x, 6)], "mogano", b=0.8, t=1)
        s.r(-12, -4.4, 24, 7.4, "mogano", b=1.4, rad=1, t=0.8), s.r(-10, -2, 20, 4, BIANCO, s=1)
        for i in range(7):
            s.r(-8.6 + i * 2.6 + (i > 2) * 0.6, -2, 1.2, 2, NERO, s=0)
    with ic.cosa(ombra=False) as s:
        s.via([(-11, -7), (-11, -1), (-8, 3)], 1, AMBRA, s=0), s.via([(11, -7), (11, -1), (8, 3)], 1, AMBRA, s=0)       # la corda da bucato
        s.e(-15, -11, 1.8, 1.5, CREMA), s.r(-14, -17, 1, 6, CREMA, s=0), s.r(-14, -17, 3, 2, CREMA, s=0)


def passo_tudor(ic):
    """La Tudor del '32 in villeggiatura: il cappello con la piuma sul tetto, la sciarpa, la neve."""
    panorama(ic, "sera", y=3)
    with ic.cosa(dentro=ic.dentro) as s:
        abete(s, 13, 13, 17, True)
        s.piena([(-26, 13), (-12, 11), (2, 13), (14, 11), (26, 13), (26, 28), (-26, 28)], "bianco", b=3)
    with ic.cosa(0, 17, 0.98) as s:
        ford32(s, "giallo")
        # la sciarpa attorno al muso
        s.piena([(3, -13.6), (9, -13), (15, -13), (17, -10), (13, -9.4), (8, -10), (3, -10.4)], "rosso", b=1.6, t=0.4), s.p([(4, -11), (7, -10.6), (5, -3), (2, -3.6)], "rosso", b=1.4, t=0.6)
        for i in range(3):
            s.r(2.6 + i * 1.6, -4, 1, 2, "rosso", b=0, s=0), s.l(5 + i * 4, -13, 5 + i * 4, -10.4, 1, BIANCO, s=0)
    with ic.cosa(-6, -3, rot=-8) as s:        # il cappello tirolese
        s.e(0, 1, 10, 2.4, "bosco", b=1.4, t=0.8), s.piena([(-6.4, 0.6), (-5.6, -6), (-2, -9), (1, -7), (4, -8), (6, -4), (6.4, 0.6)], "bosco", b=3, t=1.2)
        s.r(-6.4, -2, 12.8, 2.2, "granata", b=1, t=1), s.p([(4, -1), (6, -9), (10, -15), (10, -8), (6, -1)], "bianco", b=1.4), s.l(5, -1, 9.4, -13, 1, MAT["rosso"][3], s=0)
    for x, y in ((-12, -10), (7, -13), (5, -5), (17, 3), (-17, 1), (15, -8)):
        ic.pixel(x, y, BIANCO)


def passo_vega(ic):
    """La stella alpina sulla roccia, con gli occhiali scuri di Vega."""
    panorama(ic, "notte", y=9, vicine=False)
    ic.alone(0, -2, 17, 2)
    with ic.cosa(dentro=ic.dentro) as s:
        s.p([(-24, 20), (-13, 14), (-6, 16), (0, 13), (7, 15), (14, 13), (24, 19), (24, 24), (-24, 24)], "viola", b=3, t=0.4)
        s.piena([(-3, 18), (-9, 14), (-16, 15), (-10, 19)], "verde", b=1.4), s.piena([(3, 18), (9, 14), (16, 14), (10, 19)], "verde", b=1.4), s.r(-1, 8, 2.4, 11, "verde", b=1)
    with ic.cosa(0, -2) as s:
        for n, q, w, a0, t in ((8, 15, 6, 22, -0.4), (8, 10.6, 5, 0, 1)):      # due giri di petali di feltro, a punta
            for i in range(n):
                a = a0 + i * 360 / n
                s.piena([giro(0, 0, 3, a - 40), giro(*giro(0, 0, q * 0.62, a), w / 2, a - 90), giro(0, 0, q, a), giro(*giro(0, 0, q * 0.62, a), w / 2, a + 90),
                         giro(0, 0, 3, a + 40)], "bianco", b=2, t=t)
        s.e(0, 0, 6.6, mat="giallo", b=3), s.a(0, 1.4, 3.4, 20, 110, 1, MAT["ottone"][0], s=0)
        for v in (-1, 1):
            s.piena([(v * 0.6, -3.4), (v * 8.4, -3.8), (v * 8, 0), (v * 5, 2), (v * 1.4, 0.4)], NERO), s.l(v * 4.4 - 1.6, 0, v * 4.4 + 0.8, -2.4, 1, c(VETRO, 11), s=0)
        s.r(-2, -3.4, 4, 1, NERO, s=0)
    luccica(ic, 14, -13, 2), luccica(ic, -14, -12, 1)


def passo_clyde(ic):
    """La Corvette del '56 di Clyde sotto il cartello della curva, sul ciglio della valle."""
    panorama(ic, "tramonto", y=6)
    with ic.cosa(dentro=ic.dentro, ombra=False) as s:             # il ciglio, l'asfalto, la riga
        s.piena([(-26, 12), (-6, 12), (10, 10), (26, 4), (26, 28), (-26, 28)], c(ASFALTO, 6)), s.curva([(-26, 13.4), (-6, 13.4), (10, 11.4), (26, 5.4)], 1.4, BIANCO, s=0)
        s.curva([(-26, 20), (0, 19.6), (14, 17), (26, 12)], 1, AMBRA, s=0)
        for x, y in ((12, 9), (17, 7)):
            s.r(x, y - 5, 2, 6, "bianco", b=0.6), s.r(x, y - 5, 2, 2, "rosso", b=0.6, s=0)
    with ic.cosa(-6, -5) as s:                # il cartello
        s.r(-1.2, 9, 2.4, 11, "legno", b=1), s.p([(0, -14), (13.6, 0), (0, 13.6), (-13.6, 0)], "nero", b=1), s.p([(0, -12.4), (12.2, 0), (0, 12.2), (-12.2, 0)], "giallo", b=1.6)
        s.mappa(-5, -6, "......#..../......##.../.########../##########./##########./###...###../##....##.../##....#..../##........./##........./##.........", {"#": NERO})
        s.d(-0.5, -11, NERO), s.d(-0.5, 10, NERO)
    with ic.cosa(3, 20, 0.86, rot=-6) as s:
        vette56(s, "argento", "rosso")
    fumi_tondi(ic, [(-17, 20, 2.4), (-14, 22, 2)])


def passo_lepre(ic):
    """La lepre col pettorale numero uno, addormentata contro la pietra miliare."""
    panorama(ic, "notte", y=5)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(-9, -9, 4.6, mat=CREMA, s=0), s.e(-7, -10.4, 4, mat=c(VETRO, 2), s=0)
    with ic.cosa(dentro=ic.dentro) as s:
        s.piena([(-26, 15), (-10, 13), (6, 14), (26, 12), (26, 28), (-26, 28)], "bosco", b=2)
    with ic.cosa(10, 14) as s:                # la pietra
        s.r(-6, -20, 13, 21, "nuvola", b=2, rad=5, t=0.4), s.r(-3.4, -15.4, 8, 1, c(NEUTRO, 5), s=0), s.t(1.4, -8, "1", NERO, 2), s.piena([(-6, 1), (-3, -2), (0, 1)], "verde", b=1)
    with ic.cosa(-3, 13) as s:
        s.e(-14, -2, 2.6, mat="bianco", b=2), s.piena([(-14, 2), (-14, -5), (-8, -9), (-1, -9), (4, -5), (4, 2)], "cuoio", b=5, t=0.8), s.e(-9, -1, 4.6, 4, "cuoio", b=3, t=1)
        s.r(-14, 1, 9, 2.6, "cuoio", b=1.4, rad=1.2, t=1.4), s.r(-3, 0.6, 9, 2.6, "cuoio", b=1.4, rad=1.2, t=1.4)
        s.p([(-5.6, -8), (0.4, -8), (1.6, -1), (-5, -1)], "bianco", b=1, t=0.6), s.t(-1.4, -4.4, "1", ROSSO)
        for x, y, u, v in ((1, -15, -8, -18), (2.6, -16, -4, -21)):           # le orecchie, molli all'indietro
            s.l(x, y, u, v, 3.4, "cuoio", b=1.6, t=0.8), s.l(x - 1, y - 0.4, u + 1, v + 0.2, 1, MAT["rosata"][3], s=0)
        s.e(4, -11.6, 4.8, 4.4, "cuoio", b=3.4, t=1.2), s.e(7.4, -9.8, 2.4, 2, "carta", b=1.4), s.d(8.6, -11.4, NERO, 2, 1), s.curva([(3, -12.4), (4.4, -11.4), (6, -12.4)], 1, NERO, s=0)
    with ic.cosa(ombra=False) as s:
        s.t(6, -13, "Z", ACQUA), s.t(11, -17, "Z", ACQUA)


def stambecco(s, mat="cuoio"):
    """La testa di uno stambecco di profilo, il muso a sinistra: le corna ad arco con gli anelli."""
    s.piena([(18, 14), (15, 2), (9, -4), (4, -6), (0, -2), (-6, 4), (-7, 8), (-3, 10), (2, 8), (5, 9), (6, 16)], mat, b=4, t=0.4)
    s.piena([(-6, 4), (-7, 8), (-3, 10), (0, 7), (-2, 3)], "sabbia", b=2), s.d(-6, 5, NERO, 1, 2), s.l(-4, 8, 0, 7, 1, MAT[mat][0], s=0), s.piena([(-2, 9.4), (0, 15), (2, 9)], mat, b=1, t=-0.6)
    s.d(2, -1, BIANCO, 2, 2), s.d(2, -1, NERO, 1, 2), s.l(0.6, -3, 4.6, -2, 1, MAT[mat][0], s=0), s.piena([(9, -4), (15, -4), (14, -0.6), (10, -1)], mat, b=1.4, t=1)
    for x, t in ((3, -0.4), (0, 0.8)):
        p = morbida([(5 + x, -5), (3 + x, -12), (6 + x, -18), (12 + x, -18), (15 + x, -13)])
        for i, (a, b) in enumerate(zip(p, p[1:])):
            s.via([a, b], 4.2 - 2.4 * i / len(p), "osso", b=1.4, s=0, t=t if i % 4 else -2)


def passo_cornata(ic):
    """Due stambecchi testa a testa."""
    panorama(ic, "alba", y=6)
    with ic.cosa(6.4, 4, 0.94) as s:
        stambecco(s, "cuoio")
    with ic.cosa(-6.4, 4, 0.94, flip=True) as s:
        stambecco(s, "grigio")
    with ic.cosa(0, 1, ombra=False) as s:
        s.p(stellato(0, 0, 8, 3.2, 8), c(LUCI, 3)), s.p(stellato(0, 0, 5.4, 2.4, 8), AMBRA, s=0), s.p(stellato(0, 0, 2.6, 1.4, 4), BIANCO, s=0)


def passo_uova(ic):
    """Il cartone da dodici, aperto: nemmeno una crepa, e un'auto sul coperchio."""
    with ic.cosa(0, -9) as s:                 # il coperchio
        s.p([(-14, -7), (14, -7), (17, 6), (-17, 6)], "salvia", b=2, t=-0.4), s.p([(-11, -4.6), (11, -4.6), (13, 4), (-13, 4)], "giallo", b=1)
        s.p([(-10, 4), (-4, -2), (-1, 1), (4, -4), (11, 4)], "viola", b=1, s=0, t=0.6), s.p([(4, -4), (6, -1.6), (3.4, -1), (1.6, -1.4)], BIANCO, s=0)
    with ic.cosa(0, 7) as s:
        s.p([(-18, -9), (18, -9), (20, 9), (16, 13), (-16, 13), (-20, 9)], "salvia", b=2, t=0.2)
        for j in range(3):
            for i in range(4):
                k = 0.9 + j * 0.07
                x, y = (i - 1.5) * 9 * k, -6.4 + j * 6
                s.e(x, y + 2.4, 4.4 * k, 2.6, MAT["salvia"][0], s=0)
                s.piena([(x, y - 4.4), (x + 2.8 * k, y - 1.4), (x + 3.2 * k, y + 1.4), (x, y + 3.4), (x - 3.2 * k, y + 1.4),
                         (x - 2.8 * k, y - 1.4)], ("carta", "bianco", "rosata")[(i * 2 + j) % 3], b=3.4, t=0.8)
                s.d(x - 1.4, y - 2, BIANCO, 1, 2)
    with ic.cosa(13, -11) as s:               # il timbro
        s.e(0, 0, 5, mat="rosso", b=1.4), s.via([(-2, 0), (-0.4, 2), (2.6, -2)], 1.4, BIANCO, s=0)
    luccica(ic, -12, 0, 1)


def passo_fuoricampo(ic):
    """La mazza da baseball e il barile che parte verso la valle, con la sua scia."""
    panorama(ic, "sera", y=9)
    with ic.cosa(ombra=False) as s:           # la scia, a sbuffi sempre più piccoli
        s.nuvola([(-1, -2, 2.6), (2.4, -4.4, 2.8)], "nuvola", b=2)
        for x, y, u, v in ((-2, -12, 2, -13), (-6, -8, -1, -9.4), (13, 2, 11, 5), (17, 0, 16.4, 4)):
            s.l(x, y, u, v, 1.2, AVORIO)
    with ic.cosa(9.6, -9.4, rot=-34) as s:
        barile(s, 0, 0, 11, 15)
    with ic.cosa(-8, 9, rot=-46) as s:        # la mazza
        s.piena([(-15, -1.2), (-6, -1.6), (2, -3.4), (10, -3.8), (13, -1.6), (13, 1.6), (10, 3.8), (2, 3.4), (-6, 1.6), (-15, 1.2)], "legno", b=3, t=1.8)
        s.e(-15.6, 0, 1.8, 2.6, "legno", b=1, t=1), s.r(-14, -1.6, 7, 3.4, "nero", b=1, t=1.6), s.l(1, -1.4, 9, -1.8, 1, CREMA, s=0)
    with ic.cosa(ombra=False) as s:
        s.p(stellato(-2, 1.6, 6, 2.6, 7), c(LUCI, 3)), s.p(stellato(-2, 1.6, 4, 1.8, 7), AMBRA, s=0), s.p(stellato(-2, 1.6, 2, 1, 7), BIANCO, s=0)
    with ic.cosa(10, 14) as s:                # il segnapunti
        s.r(-8, -4.4, 16.4, 9.4, "bosco", b=1.2, t=0.4), s.t(0.6, 0.6, "30M", BIANCO)


def passo_vite(ic):
    """Una vite mai toccata, sotto la campana di vetro."""
    ic.alone(0, 0, 14, 2)
    with ic.cosa(0, 14) as s:                 # il piedistallo con il velluto
        s.r(-15, 0, 30, 5, "mogano", b=1.6, rad=1, t=1), s.r(-12.4, -3, 24.8, 3.4, "mogano", b=1.2, t=1.6)
        s.piena([(-9, -2.4), (-6, -5), (0, -5.6), (6, -5), (9, -2.4)], "rosso", b=2, t=0.4), s.r(-5, 1, 10, 3, "ottone", b=0.8)
    with ic.cosa(0, -2) as s:                 # la vite: testa a taglio, gambo, filetto
        s.p([(-2.6, -3), (2.6, -3), (2.6, 8), (0, 12), (-2.6, 8)], "argento", b=1.6)
        for i in range(5):
            s.l(-3.6, -0.6 + i * 2.2, 3.6, -2 + i * 2.2, 1.4, "argento", b=0.8, t=1)
        s.piena([(-7, -4), (-5, -8.4), (0, -9.6), (5, -8.4), (7, -4), (0, -2.6)], "argento", b=3, t=0.6), s.r(-1, -10, 2.2, 4.4, NERO, s=0)
    with ic.cosa(0, 0, ombra=False) as s:     # la campana
        for q, k in ((MAT["vetro"][5], 1.4),):
            s.via([(-12, 11), (-12, -4), *[giro(0, -4, 12, a) for a in range(190, 351, 16)], (12, -4), (12, 11)], k, q)
        s.e(0, -17.6, 2.2, mat="vetro", b=1.6, t=2), s.via([(-9, 4), (-9, -4), giro(0, -4, 9, 215)], 1.4, BIANCO), s.r(-13, 10.4, 26, 1.6, "ottone", b=0.8)
    luccica(ic, 6, -9, 2)


def passo_compasso(ic):
    """Il compasso traccia il tornante sul foglio azzurro del geometra."""
    with ic.cosa(0, 3, rot=-4) as s:
        s.r(-18, -13, 36, 29, "blu", b=1.2, t=0.4)
        q = s.M_r(-17, -12, 34, 27)
        s.metti(q & ((np.floor(s.U + 40).astype(int) % 6 == 0) | (np.floor(s.V + 40).astype(int) % 6 == 0)), c(MARE, 7), s=0)
        for r_ in (6, 11):                    # il tornante, in bianco
            s.via([(-17, 2 - r_ + 1), (-1, 2 - r_ + 1)], 1.2, BIANCO, s=0), s.a(-1, 3, r_, 270, 90, 1.2, BIANCO, s=0), s.via([(-17, 2 + r_ + 1), (-1, 2 + r_ + 1)], 1.2, BIANCO, s=0)
        for i in range(4):
            s.via([(-16 + i * 4, -5.5), (-14 + i * 4, -5.5)], 1, AMBRA, s=0), s.via([(-16 + i * 4, 11.5), (-14 + i * 4, 11.5)], 1, AMBRA, s=0)
        s.t(-10, 3.4, "R12", BIANCO)
    with ic.cosa(3, -6) as s:                 # la cerniera, le due gambe: la punta al centro, la matita sull'arco
        s.p([(-1.6, -8), (1.4, -8), (-3, 11), (-4.4, 14), (-4.8, 10)], "argento", b=1.2, t=0.6), s.p([(-1, -8), (2, -8), (7.4, 6), (5, 7)], "argento", b=1.2)
        s.p([(4.6, 6), (8, 4.6), (10, 11), (8.6, 14), (6.8, 12)], "giallo", b=1.2), s.d(8, 13, NERO, 1, 2)
        s.a(0, -1, 5, 40, 150, 1.4, "ottone"), s.e(0.4, -9, 3.6, mat="ottone", b=2), s.r(-0.6, -15, 2.4, 4.4, "ottone", b=1), s.d(0, -9.4, NERO)


def passo_marmotta(ic):
    """La marmotta che sbuca dalla neve con la sveglia in mano, un mese prima."""
    panorama(ic, "alba", y=5)
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.e(11, -7, 5.4, mat=c(PAGLIA, 13), s=0)
    with ic.cosa(-3, 8) as s:
        s.piena([(-9, 10), (-9, -2), (-6, -8), (6, -8), (9, -2), (9, 10)], "cuoio", b=5, t=0.4), s.piena([(-5, 10), (-5, 0), (0, -4), (5, 0), (5, 10)], "sabbia", b=3, s=0, t=-0.4)
        for v in (-1, 1):
            s.e(v * 6.4, -17, 2.2, mat="cuoio", b=1.4, t=-0.4)
        s.piena([(-8.4, -10), (-6, -17), (0, -19), (6, -17), (8.4, -10), (5, -5), (-5, -5)], "cuoio", b=5, t=0.8), s.e(0, -8.6, 4.6, 3.4, "sabbia", b=2), s.e(0, -11, 1.8, 1.2, NERO, s=0)
        s.r(-1.4, -7, 3, 3, BIANCO, s=1), s.d(0, -7, MAT["nuvola"][1], 1, 3)
        for v in (-1, 1):
            s.d(v * 4.4 - 1, -13.4, BIANCO, 2, 2), s.d(v * 4.4 - (0 if v > 0 else 1), -13.4, NERO, 1, 2)
        s.l(-8, -1, -11, 3, 3.4, "cuoio", b=1.6)
    with ic.cosa(10, 5) as s:                 # la sveglia
        for v in (-1, 1):
            s.e(v * 4, -6.4, 2.8, 2.2, "rosso", b=1.4), s.l(v * 3.4, 5, v * 5.4, 7.6, 1.6, "argento")
        s.r(-0.6, -9, 1.6, 3, "argento", b=0.6), s.e(0, 0, 7, mat="rosso", b=1.6), s.e(0, 0, 5.2, mat="carta", b=1, t=1), s.l(0, 0, 0, -3.6, 1, NERO, s=0), s.l(0, 0, 2.6, 1, 1, NERO, s=0)
        s.d(-0.5, -4.6, ROSSO), s.d(-0.5, 4, ROSSO)
    with ic.cosa(3.4, 6, rot=14) as s:
        s.r(-4, -1.6, 6, 3.6, "cuoio", b=1.6, rad=1.4, t=1)
    with ic.cosa(dentro=ic.dentro) as s:      # l'orlo della buca
        s.piena([(-26, 16), (-14, 12.6), (-9, 15), (-2, 16.6), (6, 15), (13, 12.6), (26, 15), (26, 28), (-26, 28)], "bianco", b=3, t=0.4)
    with ic.cosa(-14, 13) as s:               # un croco, già fuori anche lui
        s.l(0, 0, 0, -5, 1, VERDE_VIVO), s.piena([(-2.6, -9), (-1, -7.6), (0, -10), (1, -7.6), (2.6, -9), (1.6, -4), (-1.6, -4)], "viola", b=1, t=2)
    with ic.cosa(ombra=False) as s:
        for x, y, u, v in ((3, -3, 1.4, -5), (17, -3, 18.6, -5)):
            s.l(x, y, u, v, 1.2, AMBRA)


def passo_ala(ic):
    """La Daytona vista da sopra che ci prova come Icaro: due ali di piume, il muso verso la valle, le piume che restano indietro."""
    panorama(ic, "sera", y=8, stelle=False)
    x, y = np.floor(XX - 24).astype(int), np.floor(YY - 24).astype(int)
    ic.px[ic.dentro & (y > 9) & ((x * 7 + y * 11) % 17 == 0)] = AMBRA       # le luci in fondo
    with ic.cosa(0, 1, rot=14) as s:
        for v in (-1, 1):                     # le piume, dalla punta verso l'attacco
            for i in range(8):
                q = 1 - i / 8
                s.l(v * (4 + 15 * q), 3 - 8 * q ** 1.6, v * (5 + 17 * q), -7 - 9 * q, 3.2, "bianco", b=1.4, t=0.4 if i % 2 else -0.8)
            s.curva([(v * 3, 5), (v * 10, 3), (v * 16, -2), (v * 20, -7)], 3.4, "bianco", b=1.6, t=1)
    with ic.cosa(1, 3, 1.1, rot=194) as s:
        s.p([(-3.4, -9), (0, -14.6), (3.4, -9)], "rosso", b=1.6), dall_alto(s, "rosso"), s.t(0.5, 2, "1", BIANCO)
        s.r(-6.6, 8, 13.2, 2.8, "rosso", b=1, t=1.4), s.d(-6, 8, BIANCO, 1, 2), s.d(5, 8, BIANCO, 1, 2)
    with ic.cosa(ombra=False) as s:
        for x, y, a in ((-7, -18, 50), (12, -16, -20), (2, -16, 20)):
            u, v = giro(x, y, 4, a)
            s.l(x, y, u, v, 2, "bianco", b=0.8), s.d(u, v, MAT["nuvola"][2])


DISEGNI = tuple(n for n in dict(globals()) if n.startswith("passo_"))
