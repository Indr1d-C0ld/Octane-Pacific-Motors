#!/usr/bin/env python3
"""Le icone degli obiettivi della Collina: dodici serie da quattro gradi e sedici imprese; gli attrezzi sono quelli di traguardi.py.

La cornice è quella della montagna, ma in cima al posto della neve cola il petrolio. Dentro c'è l'ora blu: la fascia arancio all'orizzonte, le torri in controluce, le luci della città.
Le imprese tengono il sole di tutte le altre. Il modulo si carica da traguardi.py: da solo non scrive niente.
"""
import math

import numpy as np

from traguardi import (ACQUA, AMBRA, ASFALTO, AVORIO, BIANCO, CIELO, CORALLO, CREMA, CROMO, LUCI, MARE, MAT, METALLO, N, NERO, NEUTRO, PAGLIA, ROSSO, TERRA, VERDE, VERDE_VIVO,
                       VETRO, XX, YY, c, daytona, di, ford32, freccia, giro, imperial, luccica, morbida, r, ruota, scacchi, stellato)
from traguardi_montagna import FORMA as CORNICI, ombra_cornice
from traguardi_ondata2 import scia, vette56
from traguardi_ondata4 import scritta
from traguardi_usato import muso

FORMA, SMALTO, FONDO, PROPRI, NOTTI = {}, {}, {}, {}, {}

# due materie di questo posto: l'erba secca che si spegne nel viola, e il greggio, nero con un riflesso freddo
MAT.setdefault("secca", r((CIELO, 0), (CIELO, 1), (TERRA, 3), (TERRA, 5), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 11)))
MAT.setdefault("greggio", r((ASFALTO, 0), (ASFALTO, 1), (ASFALTO, 2), (VETRO, 3), (VETRO, 4), (MARE, 7), (MARE, 12)))

# ---------------------------------------------------------------------------------------------------- il posto

ORE = {     # dall'orizzonte in su: fino a quanti pixel arriva ogni fascia, e il suo colore; poi la terra e il suo filo
    "tramonto": ((1, 3, 6, 9, 13, 18, 99), di(CIELO, 12, 10, 8, 6, 4, 2, 1)), "blu": ((0, 2, 4, 7, 11, 16, 99), r((CIELO, 10), (CIELO, 8), (CIELO, 5), (CIELO, 3), (CIELO, 1), (CIELO, 0), (VETRO, 3))),
    "notte": ((0, 1, 3, 6, 10, 15, 99), r((CIELO, 7), (CIELO, 4), (CIELO, 2), (CIELO, 0), (VETRO, 3), (VETRO, 2), (VETRO, 1))),
}


def ora_blu(ic, ora="blu", y=6, citta=True, torri=((-15, 7), (14, 9)), stelle=True):
    """Il cielo a fasce sempre più strette verso l'orizzonte, le torri lontane in controluce e sotto la città accesa."""
    d, x, v = ic.dentro, np.floor(XX - 24).astype(int), np.floor(YY - 24).astype(int)
    fin, toni = ORE[ora]
    su = y - 1 - v
    px = np.full((N, N), toni[-1], np.uint8)
    for q, col in list(zip(fin, toni))[::-1]:
        px[su <= q] = col
    if stelle:
        px[(((x * 31 + v * 57) % 83 == 0) | ((x * 13 + v * 29) % 101 == 0)) & (su > 13)] = c(NEUTRO, 13)
    buio = c(VETRO, 1)
    px[v >= y] = buio
    px[(v == y - 1) & ((x + 40) % 13 < 8)] = buio
    for X, h in torri:
        for i in range(h):
            q = max(0, round((i + 1) * 2.6 / h))
            px[(v == y - 1 - h + i) & ((x == X - q) | (x == X + q) | ((i % 3 == 2) & (np.abs(x - X) <= q)))] = buio
    if citta:
        for j, (giu, passo) in enumerate(((1, 3), (3, 4), (5, 5), (8, 6), (11, 7), (14, 8))):
            riga = (v == y + giu) & ((x + 60 + j * 2) % passo == 0) & ((x * 7 + j * 5) % 5 != 0)
            px[riga] = np.array([AMBRA, CREMA, c(PAGLIA, 9), CORALLO, AMBRA, ACQUA], np.uint8)[(x + 60 + j) // passo % 6][riga]
    ic.px[d] = px[d]
    ombra_cornice(ic)


def petrolio(ic, g):
    """Il greggio che cola dalla cima della cornice: lo stesso rilievo del metallo, in nero, con le gocce."""
    A = CORNICI["montagna"] & ~ic.dentro
    x, y = np.floor(XX - 24).astype(int), np.floor(YY - 24)
    orlo = np.array([0, 1, 5, 5, 1, 0, 2, 2, 0, 3, 3])[x % 11]
    q = A & (y < np.where(x > 9, -11, -13) + orlo)
    M, B = MAT[METALLO[g]], MAT["greggio"]
    for i in range(7):
        ic.px[q & (ic.px == M[i])] = B[min(6, i + (i > 3))]
    ic.px[q & ~np.isin(ic.px, B)] = B[2]


def scena(ic, g, ora=None, **k):
    petrolio(ic, g)
    ora_blu(ic, ora or ("tramonto", "blu", "tramonto", "notte")[g], **k)


def colle(ic, punti, mat="secca", t=0.0, ciuffi=((-12, 16), (-3, 18), (9, 17))):
    """Un pendio d'erba secca, con l'orlo acceso dall'ultima luce."""
    with ic.cosa(dentro=ic.dentro) as s:
        s.p(list(punti) + [(26, 28), (-26, 28)], mat, b=4, t=t), s.via(punti, 1, MAT[mat][5], s=0)
        for x, y in ciuffi:
            s.d(x, y, MAT[mat][1], 1, 2), s.d(x + 2, y, MAT[mat][5], 1, 2), s.d(x + 1, y + 1, MAT[mat][1], 2, 1)


COLMO = [(-26, 17), (-17, 13), (-8, 10.6), (0, 10), (8, 10.6), (17, 13), (26, 17)]


# ---------------------------------------------------------------------------------------------------- le cose che tornano in più disegni

def torre(s, x, y, h, w=15, cima=4, mat="legno", campi=4, t=1.0, spesso=1.6):
    """La torre del pozzo: quattro gambe che si stringono, le traverse, le croci, il castelletto in cima. Il piede in y."""
    L = lambda k: (w + (cima - w) * k) / 2
    ys = [1 - (1 - i / campi) ** 1.25 for i in range(campi + 1)]
    for a, b in zip(ys, ys[1:]):
        s.l(x - L(a), y - a * h, x + L(b), y - b * h, 1, MAT[mat][1], s=0), s.l(x + L(a), y - a * h, x - L(b), y - b * h, 1, MAT[mat][2], s=0)
    for k in ys[1:-1]:
        s.l(x - L(k), y - k * h, x + L(k), y - k * h, 1, MAT[mat][5], s=0)
    s.l(x - L(0), y, x - L(1), y - h, spesso, mat, b=1, t=t, s=0), s.l(x + L(0), y, x + L(1), y - h, spesso, mat, b=1, t=t - 1.4, s=0)
    s.r(x - cima / 2 - 1.6, y - h - 1.4, cima + 3.2, 2, mat, b=1, t=t + 0.6), s.r(x - 1.4, y - h - 3.4, 2.8, 2.2, mat, b=1, t=t)


def pompa(s, x, y, k=1.0, mat="rosso", gradi=-14):
    """La pompa a bilanciere, la testa di cavallo a sinistra. Il piede in y; larga 28, alta 19."""
    P = lambda u, v: (x + u * k, y + v * k)
    a = math.radians(gradi)
    B = lambda u, v: P(u * math.cos(a) - v * math.sin(a), -14 + u * math.sin(a) + v * math.cos(a))
    s.l(*P(-13, 0), *P(14, 0), 2 * k, "acciaio", b=1)
    s.l(*P(-3.6, 0), *P(0, -14), 1.7 * k, mat, b=1), s.l(*P(3.6, 0), *P(0, -14), 1.7 * k, mat, b=1, t=-1), s.l(*P(-2, -6), *P(2, -6), 1, mat, s=0)
    s.l(*B(11, 0), *P(9, -4), 1.2 * k, "acciaio", b=1), s.e(*P(9.4, -3.6), 3.8 * k, mat=mat, b=2, t=-0.6), s.d(*P(8.8, -4.2), AMBRA)
    s.l(*B(-11, 0), *B(12, 0), 2.6 * k, mat, b=1.2, t=0.6)
    s.p([B(-10, -3), B(-13.4, -3), B(-15.2, 0), B(-14.6, 4), B(-12, 5), B(-10, 2)], mat, b=1.6, t=0.8)
    X, Y = B(-14.6, 3)
    s.l(X, Y, X, y, 1, "argento", s=0)
    s.e(*P(0, -14), 1.7 * k, mat="ottone", b=1)


def volante(s, mat="giallo", giu=2.4, k=1.0):
    """L'auto in volo: la scocca se ne va su, le ruote restano appese alle molle. Lunga 38, la pancia in y = 0."""
    for x in (-11, 11.6):
        s.l(x - 1, -3, x - 1, giu, 1, "argento", s=0), s.l(x + 1, -3, x + 1, giu, 1, "ferro", s=0)
    for x in (-11, 11.6):
        ruota(s, x, giu, 4.2, fascia=True)
    s.p([(-14, -7.6), (-8, -15), (2.6, -15), (9.4, -7.6)], "bianco", b=2, t=1)
    s.p([(-10.4, -8.4), (-6.6, -13), (-3, -13), (-3, -8.4)], "vetro", b=1, t=0.6), s.p([(-1.4, -13), (1.8, -13), (6.2, -8.4), (-1.4, -8.4)], "vetro", b=1, t=1.4)
    m = s.M_p(morbida([(-19.4, -6.4), (-17, -9), (-9, -9), (0, -8.2), (10, -9), (17.4, -8), (19.6, -5.4), (18.6, -0.8), (10, 0.2), (-10, 0.2), (-18.6, -0.6)], True))
    for x in (-11, 11.6):
        m &= ~s.M_e(x, 0.8, 4.6, 4)
    s.metti(m, mat, 3, t=0.2), s.via([(-18, -4.6), (-4, -5.4), (18, -4)], 1, MAT["bianco"][6], s=0)
    s.e(18, -5.6, 1.6, mat="carta"), s.r(-19.8, -6, 1.6, 2.6, "rosso", b=1)


def gente(s, x, y, giacca, cap, k=1.0, su=False, elmetto=False):
    """Uno della compagnia, i piedi in y: alto dieci."""
    s.r(x - 2 * k, y - 3 * k, 1.7 * k, 3 * k, "jeans", b=0.8), s.r(x + 0.4 * k, y - 3 * k, 1.7 * k, 3 * k, "jeans", b=0.8)
    if su:
        s.l(x - 2 * k, y - 5.6 * k, x - 4 * k, y - 9.4 * k, 1.2 * k, giacca, b=0.6), s.l(x + 2 * k, y - 5.6 * k, x + 4 * k, y - 9.4 * k, 1.2 * k, giacca, b=0.6)
    s.r(x - 2.6 * k, y - 6.4 * k, 5.2 * k, 4 * k, giacca, b=1.4, t=0.4), s.e(x, y - 8 * k, 2 * k, 2.1 * k, "pelle", b=1.6, t=0.4)
    s.metti(s.M_e(x, y - 8.4 * k, 2.3 * k, 2.3 * k) & (s.V < y - 8.4 * k), "giallo" if elmetto else cap, 1)
    if elmetto:
        s.r(x - 3 * k, y - 8.8 * k, 6 * k, 1, "giallo", b=0, s=0)


COLORI = (("rosso", "nero"), ("turchese", "legno"), ("giallo", "mogano"), ("bianco", "nero"), ("viola", "giallo"), ("verde", "rame"), ("blu", "nuvola"), ("arancio", "nero"), ("rosa", "legno"))


def tappeto(ic, y=13):
    """L'asfalto visto di fronte, sotto i soggetti."""
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, y, 48, 24, c(ASFALTO, 4), s=0), s.r(-24, y, 48, 1, c(ASFALTO, 9), s=0)


# ==================================================================================================== LE SERIE

def collina_cima(ic, g):
    """La torre di legno: la prima coccarda, il pozzo che zampilla, il barile col cilindro e il monocolo, il trono."""
    scena(ic, g, y=11, torri=((-16, 6), (16, 7)))
    colle(ic, COLMO)
    if g == 0:
        with ic.cosa(-2, 12) as s:
            torre(s, 0, 0, 27, 17, 4)
        with ic.cosa(10, 6) as s:
            s.p([(-4, 3), (-0.4, 3), (-2, 13), (-4, 10.6), (-6.4, 12)], "rosso", b=1.4, t=-0.4), s.p([(4, 3), (0.4, 3), (2, 13), (4, 10.6), (6.4, 12)], "rosso", b=1.4, t=-1)
            s.p(stellato(0, 0, 8, 6.4, 12), "rosso", b=1.6), s.e(0, 0, 4.8, mat="carta", b=1), s.t(0.5, 0.4, "1", NERO)
    elif g == 1:
        with ic.cosa(ombra=False) as s:       # lo zampillo che si apre a ombrello
            s.l(0, -12, 0, -4, 3, "greggio", b=1.4, t=1)
            for v in (-1, 1):
                s.curva([(0, -13), (v * 4, -17), (v * 9, -14), (v * 12, -7)], 2.6, "greggio", b=1.2, t=1), s.curva([(0, -13), (v * 3, -14), (v * 6, -10), (v * 7, -5)], 1.8, "greggio", b=1, t=0.6)
                s.e(v * 13, -2, 1.4, 1.8, "greggio", t=1), s.e(v * 8.4, 0, 1.2, 1.6, "greggio", t=1)
        with ic.cosa(0, 12) as s:
            torre(s, 0, 0, 22, 17, 5)
        with ic.cosa(0, 14, dentro=ic.dentro) as s:
            for x in (-17, -9, 9, 17):
                s.r(x - 1, -5, 2, 9, "bianco", b=0.8)
            s.r(-20, -3.4, 40, 1.6, "bianco", b=0.8), s.r(-20, 0.4, 40, 1.6, "bianco", b=0.8)
        with ic.cosa(0, 13) as s:
            s.r(-8, -4.4, 16, 9, "legno", b=1.2, t=1.4), s.t(0, 0, "MIO", NERO)
    elif g == 2:
        with ic.cosa(12, 12) as s:
            torre(s, 0, 0, 22, 12, 3)
        with ic.cosa(-3, 6) as s:             # il barone
            s.r(-9.4, -10, 19, 22, "petrolio", b=6, rad=2, t=0.6), s.r(-10, -10.6, 20, 2, "petrolio", b=1, t=1.6), s.r(-10, 10.4, 20, 2, "petrolio", b=1, t=0.6), s.r(-9.4, 4.4, 19, 1.2, "petrolio", b=1, t=1.4)
            s.e(0, -11.6, 11.4, 2.4, "nero", b=1.4, t=1.4), s.p([(-7, -12), (-7.6, -22), (7.6, -22), (7, -12)], "nero", b=3, t=1.6), s.r(-7, -14.6, 14, 2.4, "rosso", b=1)
            s.e(-4, -4, 1.8, 2, BIANCO), s.d(-4, -4.4, NERO, 2, 2)
            s.a(4, -4, 3.4, 0, 360, 1.4, "oro"), s.e(4, -4, 2.4, mat=c(VETRO, 13), s=0), s.d(4, -4.4, NERO, 2, 2), s.curva([(7.4, -3), (9, 2), (7.6, 7)], 1, "oro", s=0)
            for v in (-1, 1):
                s.piena([(0, 0.4), (v * 4, -0.4), (v * 8, 2.4), (v * 9.6, -0.6), (v * 8.6, 4), (v * 4, 4.2), (0, 2.8)], "nuvola", b=1.4, t=1)
        with ic.cosa(12, 16) as s:
            for i in range(3):
                s.e(0, -i * 2, 4.6, 1.8, "oro", b=1.2)
    else:
        ic.alone(0, -4, 16, 2)
        with ic.cosa(0, 13) as s:
            torre(s, 0, 0, 29, 20, 5, "platino", t=0, spesso=2)
        with ic.cosa(0, 7) as s:              # il trono, sotto la torre
            s.piena([(-7, 4), (-7, -7), (-4, -11), (0, -12.4), (4, -11), (7, -7), (7, 4)], "oro", b=2), s.piena([(-5, 3), (-5, -6), (0, -10), (5, -6), (5, 3)], "rosso", b=3)
            for x, y in ((-2.4, -5), (1.6, -5), (-0.4, -1.6)):
                s.d(x, y, AMBRA)
            s.r(-9, 2, 18, 4.4, "rosso", b=2, t=0.6), s.r(-10, 6, 20, 2.4, "oro", b=1)
            for v in (-1, 1):
                s.r(v * 9.4 - 1.6, -3, 3.2, 12, "oro", b=1.4), s.e(v * 9.4, -3.6, 2.4, mat="oro", b=1.6)
        for x, y in ((-6, -7), (6, -7), (0, -16)):
            ic.pixel(x, y, CREMA)
        luccica(ic, 13, -5, 1), luccica(ic, -13, -4, 2)


def collina_volo(ic, g):
    """La stessa auto gialla: stacca le ruote, sulla carta d'imbarco, sopra le nuvole con l'altimetro, davanti alla torre di controllo."""
    scena(ic, g, ("tramonto", "blu", "blu", "notte")[g], y=(12, 7, 40, 8)[g], citta=g in (1, 3), torri=() if g in (2, 3) else ((-15, 7), (15, 9)))
    if g == 0:
        with ic.cosa(dentro=ic.dentro) as s:
            p = [(-26, 17), (-14, 14), (-6, 11.4), (0, 10.6), (6, 11.6), (14, 15), (26, 21)]
            s.p(p + [(26, 28), (-26, 28)], c(ASFALTO, 4)), s.via(p, 1, c(ASFALTO, 10), s=0), s.via([(-26, 22), (-14, 19), (0, 15.6), (8, 17), (26, 26)], 1, AMBRA, s=0), s.via([(-9, 13), (0, 12), (9, 14)], 2, c(ASFALTO, 1), s=0)
        with ic.cosa(ombra=False) as s:
            s.nuvola([(-17, 11, 2.4), (-14, 9.6, 2), (-19, 9, 1.8)], "sabbia", b=2)
        with ic.cosa(1, 2, 1.0, rot=-9) as s:
            volante(s)
    elif g == 1:
        with ic.cosa(0, 2) as s:              # la carta d'imbarco: dritta, che si legga
            m = s.M_r(-20, -12, 40, 25, 1.4)
            for v in (-12, 13):
                m &= ~s.M_e(5.5, v, 2.2)
            s.metti(m, "carta", 1.2, t=0.4), s.metti(m & (s.V < -4), "blu", 1, s=0, t=0.8), s.t(-9, -8.5, "VOLO", BIANCO), s.d(13, -9, BIANCO, 3, 3), s.d(12, -8, BIANCO, 5, 1)
            for i in range(4):
                s.d(5, -3 + i * 4, MAT["carta"][1], 1, 2)
            s.t(12.6, 1, "18", c(LUCI, 2), 2), s.t(13, 9.4, "M", c(LUCI, 2))
            for i, w in enumerate((1, 2, 1, 1, 2, 1, 2, 1)):
                s.r(-17 + i * 2.7, 8.4, w, 3, NERO, s=0)
        with ic.cosa(-7.4, 6.4, 0.55, rot=-6) as s:
            volante(s, "rosso", 1.4)
    elif g == 2:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(-9, -7, 4.4, mat=CREMA, s=0), s.e(-7.2, -8.2, 3.8, mat=c(CIELO, 1), s=0)
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:
            s.nuvola([(-18, 13, 5), (-10, 11, 4.4), (-2, 13, 5), (8, 11.6, 4.6), (17, 13, 5)], "rosata", b=5, t=-0.6), s.nuvola([(-20, 20, 6), (-9, 18, 5), (2, 20, 6), (14, 19, 6), (22, 20, 6)], "rosata", b=5, t=0.6)
        with ic.cosa(-1, 3.4, 0.98, rot=-3) as s:
            volante(s)
        with ic.cosa(12, 14) as s:
            s.e(0, 0, 8, mat="argento", b=1.6), s.e(0, 0, 6.2, mat=NERO, s=0)
            for a in range(0, 360, 45):
                u, v = giro(0, 0, 5, a)
                s.d(u - 0.5, v - 0.5, AVORIO)
            s.l(0, 0, 3, -3, 1, AMBRA, s=0), s.l(0, 0, -1, -4.4, 1, BIANCO, s=0), s.d(-0.5, -0.5, ROSSO)
    else:
        colle(ic, [(-26, 21), (-8, 18), (4, 14), (13, 12.6), (26, 14)], ciuffi=((-4, 19), (17, 17)))
        with ic.cosa(11, 14) as s:
            torre(s, 0, 0, 17, 13, 7, "legno", 3)
        with ic.cosa(11, -6) as s:            # la cabina coi vetri accesi
            s.r(-7.6, 2.4, 15.2, 2.6, "platino", b=1), s.p([(-6.4, 2.4), (-8, -4), (8, -4), (6.4, 2.4)], "giallo", b=1, t=1)
            for x in (-4, 0, 4):
                s.l(x * 0.92, 2.4, x * 1.1, -4, 1, NERO, s=0)
            s.p([(-9, -4), (-6, -7), (6, -7), (9, -4)], "platino", b=1.4), s.r(-0.6, -11, 1.4, 4, "argento", b=0.6), s.d(-1, -12, ROSSO, 2, 2), s.r(1, -2.4, 3, 4, NERO, s=0)
        with ic.cosa(1.4, -9) as s:           # la luce verde: autorizzati
            s.e(0, 0, 2.6, mat="verde", b=1.4, t=1.4), s.d(-1, -1, BIANCO)
        with ic.cosa(-8, 7, 0.74, rot=-14) as s:
            volante(s)
        scia(ic, ((-19, 13, 5), (-17, 16, 7)), c(NEUTRO, 11))


def flyer(s, pilota=True):
    """L'aeroplano dei Wright di fronte: due ali di tela, i montanti, le due eliche, il pilota sdraiato. Largo 40."""
    for y in (-6, 4):
        s.p([(-20, y), (-10, y - 1), (10, y - 1), (20, y), (20, y + 1.6), (10, y + 1), (-10, y + 1), (-20, y + 1.6)], "sabbia", b=1, t=1.4)
    for x in (-18, -12, -6, 6, 12, 18):
        s.l(x, -5, x, 4, 1, "legno", s=0, t=1)
    for a, b in ((-18, -12), (12, 18)):
        s.l(a, -4.6, b, 3.6, 1, MAT["nuvola"][2], s=0), s.l(b, -4.6, a, 3.6, 1, MAT["nuvola"][2], s=0)
    for v in (-1, 1):
        s.l(v * 9 - 1.6, -6, v * 9 + 1.6, 4, 1.8, "legno", b=1, t=1.6), s.d(v * 9 - 0.5, -1.4, NERO)
        s.l(v * 3.4, 5, v * 4.6, 9, 1, "legno", t=1)
    s.l(-6, 9, 6, 9, 1.2, "legno", t=1)
    if pilota:
        s.r(-5, 2.4, 10, 3, "blu", b=1.2, t=1), s.e(0, -0.4, 3.4, 3.6, "pelle", b=2.4, t=1), s.metti(s.M_e(0, -1, 3.8, 3.6) & (s.V < -1.6), "nero", 1.4, t=1.8)
        s.d(-2, -1, NERO, 1, 1), s.d(1, -1, NERO, 1, 1), s.r(-1.6, 1, 3.4, 1, MAT["mogano"][2], s=0)


def collina_miglia(ic, g):
    """L'aeroplano dei Wright: il primo volo dalla rotaia, il quarto con le tacche, le sue ali sull'auto, e poi il giro del mondo fra due orologi."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=(8, 11, 11, 40)[g], citta=g == 2, torri=() if g != 2 else ((-15, 7), (15, 9)))
    if g == 0:
        with ic.cosa(dentro=ic.dentro) as s:
            s.piena([(-28, 12), (-12, 8), (0, 9.4), (12, 7.6), (28, 11), (28, 30), (-28, 30)], "sabbia", b=3, t=-0.6)
            for x, y in ((-15, 13), (12, 12), (-9, 18), (14, 18)):
                s.r(x - 2, y, 5, 1, MAT["sabbia"][1], s=0)
            s.p([(-1.4, 9), (1.4, 9), (4, 24), (-4, 24)], "legno", b=1)
        with ic.cosa(0, -2, rot=-4) as s:
            flyer(s)
    elif g == 1:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.r(-24, 11, 48, 20, c(MARE, 4), s=0)
            for x, y in ((-16, 13), (-4, 15), (8, 13), (-12, 18), (4, 18)):
                s.r(x, y, 6, 1, c(MARE, 9), s=0)
        with ic.cosa(0, -5, rot=8) as s:
            flyer(s)
        with ic.cosa(1, 14) as s:             # quattro tacche sulla tavola
            s.r(-10, -4.6, 20, 9.4, "legno", b=1.4, t=1.4)
            for i in range(4):
                s.r(-6.6 + i * 4, -2.6, 1.6, 5.6, BIANCO if i < 3 else ROSSO, s=0)
    elif g == 2:
        with ic.cosa(0, -3) as s:
            flyer(s, False)
        with ic.cosa(0, 7) as s:
            muso(s, 0, 0, "giallo", 0.86)
        with ic.cosa(0, 15.4) as s:
            s.r(-11, -4, 22, 8.4, "bosco", b=1, t=0.8), s.t(0.4, 0.2, "1 KM", BIANCO)
    else:
        with ic.cosa(0, 9) as s:              # il mondo
            s.e(0, 0, 11, mat="acqua", b=8, t=0.4)
            for q in ([(-9, -4), (-6, -9), (-1, -10), (-2, -6), (-5, -4), (-4, -1), (-8, 1)], [(3, -9), (8, -7), (10, -1), (7, 1), (4, -2)], [(-4, 1), (0, 0), (2, 4), (-1, 10), (-3, 6)], [(6, 4), (9, 4), (6, 8)]):
                s.metti(s.M_p(morbida(q, True)) & s.M_e(0, 0, 10.6), "verde", 2, s=0, t=0.6)
        for x, h, m, mat in ((-14.6, 60, 270, "carta"), (14.6, 180, 270, "notte")):
            with ic.cosa(x, 14) as s:
                s.e(0, 0, 6.6, mat="platino", b=1.4), s.e(0, 0, 5, mat=mat, b=1, t=0.6 if mat == "carta" else -1)
                q = NERO if mat == "carta" else AVORIO
                s.l(0, 0, *giro(0, 0, 2.6, h), 1, q, s=0), s.l(0, 0, *giro(0, 0, 4, m), 1, q, s=0), s.d(-0.5, -0.5, ROSSO)
        with ic.cosa(0, -8, 0.92, rot=-4) as s:
            flyer(s)


def piuma(s, k=1.0, mat="bianco"):
    """Una piuma: il calamo a sinistra, la punta a destra, le barbe spezzate in due punti. Lunga 32, distesa sull'asse x."""
    s.piena([(-9 * k, 2 * k), (-8 * k, -3 * k), (0, -6.4 * k), (9 * k, -6 * k), (16 * k, -2 * k), (10 * k, 3 * k), (1 * k, 5.4 * k), (-6 * k, 4.4 * k)], mat, b=2.4, t=0.9)
    if k > 0.8:
        for x, v in ((-1, -1), (7, -1), (2, 1)):
            s.togli(s.M_p([(x * k, v * 7.4 * k), ((x + 3.4) * k, v * 7.4 * k), ((x - 0.6) * k, v * 2 * k)]))
        for x in (-6, -3, 3, 6, 10):
            s.l(x * k, -0.6, (x + 2.6) * k, -4 * k, 1, MAT[mat][2], s=0), s.l(x * k, 0.6, (x + 2.6) * k, 3.4 * k, 1, MAT[mat][1], s=0)
    s.curva([(-16 * k, 2.4 * k), (-8 * k, 0.8 * k), (2 * k, -0.6 * k), (12 * k, -1.6 * k)], 1, MAT["sabbia"][1], s=0)


def collina_piume(ic, g):
    """Si posa la piuma; poi il gatto dal davanzale, l'uovo nel portauovo, l'auto sul cuscino con l'applauso. La piuma resta."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=9)
    if g == 0:
        tappeto(ic, 14)
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(-1, 17, 13, 1.6, c(ASFALTO, 1), s=0)
            for x, y, u, v in ((-17, -3, -12, -1), (13, -9, 17, -6), (-15, 1, -11, 3)):
                s.l(x, y, u, v, 1, AVORIO, s=0)
        with ic.cosa(1, 4, rot=-30) as s:
            piuma(s, 1.16)
    elif g == 1:
        with ic.cosa(-11, -4) as s:           # la finestra accesa e il davanzale coi gerani
            s.r(-7, -9, 14, 14, "bianco", b=1.2), s.r(-5.4, -7.4, 11, 12, AMBRA, s=0), s.r(-0.5, -7.4, 1, 12, BIANCO, s=0), s.r(-5.4, -2.4, 11, 1, BIANCO, s=0), s.r(-9, 4.6, 18, 2.6, "bianco", b=1)
        tappeto(ic, 15)
        with ic.cosa(5, 3, rot=18) as s:      # il gatto, a zampe avanti
            s.curva([(-9, -1), (-14, -4), (-14, -10), (-10, -12)], 2.6, "arancio", t=0.4)
            for x, u in ((-7, -9), (-4.4, -4), (5, 5), (7.6, 9)):
                s.l(x, 2, u, 8.4, 2.8, "arancio", b=1.4), s.d(u - 1, 7.6, BIANCO, 2, 2)
            s.piena([(-10, 2), (-9, -3), (-3, -4), (5, -4.6), (9, -2), (8, 3), (0, 3.4), (-7, 4)], "arancio", b=4)
            for x in (-6, -2.4, 1.2):
                s.l(x, -3.4, x + 0.6, -0.4, 1, MAT["arancio"][1], s=0)
            s.p([(5.4, -8), (6, -13), (9, -10)], "arancio", b=1), s.p([(11, -10), (14, -12.6), (14.4, -7)], "arancio", b=1), s.e(10, -5.6, 5, 4.6, "arancio", b=3.4, t=0.4), s.e(11.6, -3.6, 2.4, 1.6, "bianco", b=1, s=0)
            s.d(8, -7, VERDE_VIVO, 2, 2), s.d(12, -6.6, VERDE_VIVO, 2, 2), s.d(9, -7, NERO, 1, 2), s.d(12, -6.6, NERO, 1, 2), s.d(11.4, -4.6, "rosata")
        with ic.cosa(-11, 13, rot=-14) as s:
            piuma(s, 0.5)
    elif g == 2:
        with ic.cosa(0, 14) as s:             # il portauovo a righe
            s.r(-7.4, 2, 15, 3, "turchese", b=1.2, rad=1), s.p([(-2, -3), (2, -3), (3.4, 2.4), (-3.4, 2.4)], "turchese", b=1.4)
        with ic.cosa(0, -1) as s:
            s.piena([(0, -15), (5.4, -10), (8.4, -2), (7.6, 5), (0, 9), (-7.6, 5), (-8.4, -2), (-5.4, -10)], "osso", b=7, t=0.4), s.e(-3, -6, 1.6, 2.6, BIANCO, s=0)
        with ic.cosa(0, 5) as s:
            m = s.M_e(0, 0, 11, 8.6) & (s.V > -1)
            s.metti(m, "turchese", 4), s.metti(m & (np.floor((s.U + 60) / 3).astype(int) % 2 == 0), "bianco", 4, s=0), s.r(-11.4, -2, 23, 2.4, "oro", b=1)
        with ic.cosa(13, 12, rot=-58) as s:
            piuma(s, 0.62)
        luccica(ic, 12, -7, 2)
    else:
        with ic.cosa(0, 5) as s:              # il cuscino con le nappe
            s.piena([(-15, -4), (0, -5), (15, -4), (16.4, 0), (15, 4), (0, 6), (-15, 4), (-16.4, 0)], "rosso", b=4, t=0.4)
        with ic.cosa(0, 3) as s:
            muso(s, 0, 0, "giallo", 0.9)
        for v in (-1, 1):                     # le mani guantate che applaudono
            with ic.cosa(v * 9, 14, rot=v * -24) as s:
                s.r(-4, 4, 8, 7, "nero", b=1.4, t=1.6), s.r(-4.4, 3.6, 8.8, 2, "oro", b=1), mano(s, 0, 0, 0.82, "bianco", v)
        with ic.cosa(ombra=False) as s:
            for x, y, u, w in ((0, 9, 0, 5), (-3, 10, -5, 7), (3, 10, 5, 7)):
                s.l(x, y, u, w, 1.2, CREMA)
        with ic.cosa(12, -11, rot=-34) as s:
            piuma(s, 0.5)
        luccica(ic, -12, -9, 1)


def radici(s, x, y, verso=1):
    for q, w in (([(0, 0), (1, 4), (-1, 8), (1, 12)], 2.2), ([(0.6, 3), (5, 5), (6, 9)], 1.6), ([(0, 6), (-4, 8), (-5, 11.4)], 1.4), ([(5, 5), (9, 6)], 1)):
        s.curva([(x + u * verso, y + v) for u, v in q], w, "legno", b=1, t=1.6, s=0)


def collina_a_terra(ic, g):
    """L'auto turchese che non si stacca: al posto delle ruote i piedi nudi, le radici, il francobollo, la gomma da masticare."""
    scena(ic, g, ("tramonto", "blu", "blu", "notte")[g], y=9)
    if g == 0:
        tappeto(ic, 14)
        with ic.cosa(0, 6, 1.12) as s:
            muso(s, 0, 0, "turchese")
        for v in (-1, 1):
            with ic.cosa(v * 9, 13, flip=v < 0) as s:
                s.r(-3, -6, 5.4, 7, "pelle", b=2), s.piena([(-3.6, -2), (2, -2), (6, 1), (7.4, 4), (4, 5.4), (-3.6, 5)], "pelle", b=2.6, t=0.4)
                for i in range(4):
                    s.e(0.4 + i * 2, 4.6 - (i == 3) * 0.6, 1.2 + (i == 3) * 0.5, mat="pelle", b=1, t=1)
    elif g == 1:
        with ic.cosa(dentro=ic.dentro) as s:  # il terreno in sezione
            s.r(-24, 3, 48, 24, "mogano", b=0, t=-1), s.r(-24, 3, 48, 2, "bosco", b=1, t=1)
            for x, y in ((-17, 9), (17, 8), (0, 8), (-2, 17), (14, 17), (-15, 18)):
                s.r(x, y, 3, 1.6, "mogano", b=1, t=1, s=0)
        with ic.cosa(dentro=ic.dentro) as s:
            radici(s, -9, 3, -1), radici(s, 9, 3, 1), radici(s, -5, 4, 1), radici(s, 4.4, 4, -1)
        with ic.cosa(0, 4, 1.06) as s:
            muso(s, 0, 0, "turchese")
        with ic.cosa(0, -14) as s:            # sul tetto è già spuntato un germoglio
            s.l(0, 2, 0, -3, 1, "verde", t=1)
            for v in (-1, 1):
                s.piena([(0, -3), (v * 2, -6), (v * 6, -6.4), (v * 4, -3)], "verde", b=1.4, t=1.4)
    elif g == 2:
        with ic.cosa(0, 2) as s:              # il francobollo, dentellato
            m = s.M_r(-19, -14, 38, 29)
            for i in range(-19, 20, 4):
                m &= ~(s.M_e(i, -14, 1.2) | s.M_e(i, 15, 1.2))
            for i in range(-12, 15, 4):
                m &= ~(s.M_e(-19, i, 1.2) | s.M_e(19, i, 1.2))
            s.metti(m, c(NEUTRO, 14), s=0)
            for y, h, q in ((-11, 6, c(CIELO, 6)), (-5, 4, c(CIELO, 8)), (-1, 3, c(CIELO, 10)), (2, 6, c(VERDE, 6)), (8, 4, c(ASFALTO, 4))):
                s.r(-16, y, 32, h, q, s=0)
            s.r(-16, 8, 32, 1, c(ASFALTO, 9), s=0), s.t(12, -7, "30", BIANCO)
        with ic.cosa(-1, 12.6) as s:
            muso(s, 0, 0, "turchese", 0.9)
        with ic.cosa(ombra=False, filo=False) as s:       # l'annullo
            s.a(-12, -8, 6.6, 0, 360, 1, NERO, s=0), s.a(-12, -8, 4, 0, 360, 1, NERO, s=0), s.r(-14, -8.4, 4, 1, NERO, s=0)
    else:
        tappeto(ic, 14)
        with ic.cosa(dentro=ic.dentro) as s:  # la gomma da masticare che non molla: si assottiglia a metà e resta attaccata
            s.piena([(-22, 16), (-12, 13.4), (0, 15), (12, 13.4), (22, 16), (14, 20), (0, 18.6), (-14, 20)], "rosata", b=2.4)
            for x, w in ((-10, 1), (-4, 0.5), (1.4, 0.4), (5, 0.5), (10.6, 1)):
                s.p([(x - 3 * w - 0.6, 0), (x + 3 * w + 0.6, 0), (x + 0.9 * w, 5), (x + 0.8 * w, 9), (x + 3.4 * w + 0.6, 16), (x - 3.4 * w - 0.6, 16), (x - 0.8 * w, 9), (x - 0.9 * w, 5)], "rosata", b=1.4, t=0.6, s=0)
        with ic.cosa(0, 2, 1.1, rot=-7) as s:
            muso(s, 0, 0, "turchese")


def tabellone(s, x, y, cifre, col=AMBRA, w=30, h=15, gambe=9):
    """Il tabellone del dosso: assi scure, tre caselle, una cifra di lampadine per casella. Il centro in x, y."""
    for v in (-1, 1):
        s.r(x + v * (w / 2 - 5) - 1.2, y + h / 2 - 1, 2.4, gambe, "legno", b=1, t=0.6)
    s.r(x - w / 2, y - h / 2, w, h, "legno", b=1.4, t=1.4)
    for i, q in enumerate(cifre):
        X = x + (i - 1) * 9
        s.r(X - 4, y - h / 2 + 1.6, 8, h - 3.2, c(ASFALTO, 1), s=0)
        if q != " ":
            s.t(X, y, q, col, 2)


def collina_dosso(ic, g):
    """Il tabellone del dosso: dietro il cartello della gobba, con la mano sul cuore di chi giura, con le cifre che non ci stanno, e infine a pezzi."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=10)
    colle(ic, [(-26, 20), (-14, 17), (-5, 13), (3, 13), (12, 17), (26, 20)], ciuffi=((-15, 19), (14, 19)))
    if g == 0:
        with ic.cosa(3, -5) as s:
            tabellone(s, 0, 0, "110", gambe=17)
        with ic.cosa(-9, 9) as s:             # il rombo con la gobba
            s.r(-1, 6, 2, 8, "legno", b=1), s.p([(0, -9.4), (9.4, 0), (0, 9.4), (-9.4, 0)], "nero", b=1), s.p([(0, -8), (8, 0), (0, 8), (-8, 0)], "giallo", b=1.4)
            s.piena([(-5, 2.6), (-2.4, 1), (0, -2.6), (2.4, 1), (5, 2.6)], NERO), s.r(-5, 2, 10, 1.4, NERO, s=0)
    elif g == 1:
        with ic.cosa(0, -4) as s:
            tabellone(s, 0, 0, "130", gambe=20, w=32), s.r(-12, -11.4, 24, 4, "legno", b=1, t=0.8)
            for i in range(6):
                s.d(-10 + i * 4, -10, CREMA if i % 2 else AMBRA)
        with ic.cosa(13, 12, 0.94) as s:       # giuro: la mano alzata, e l'altra sul libro
            for i in range(4):
                s.l(-3 + i * 2.1, -2, -3.4 + i * 2.3, -8 + abs(i - 1.4) * 0.9, 2, "pelle", b=1)
            s.r(-4, -3, 8.4, 7, "pelle", b=2.4, rad=2), s.l(-3, 1, -6.4, -2.4, 2.2, "pelle", b=1), s.r(-3.8, 3.6, 8, 3, "bianco", b=1), s.r(-4.4, 6, 9.2, 8, "blu", b=1.6)
        with ic.cosa(-8, 15, rot=-5) as s:
            s.r(-7.4, -2, 15, 6.4, "granata", b=1.2), s.r(-6, 2, 14, 2, "carta", b=0, s=0), s.r(-7.4, -3.6, 15, 3, "granata", b=1, t=1), s.d(-1, -3, AMBRA, 3, 1)
            for i in range(4):
                s.l(-3 + i * 2.2, -6, -2.6 + i * 2.2, -3.4, 2, "pelle", b=1)
            s.r(-4, -9, 8.6, 4, "pelle", b=1.6, rad=1.4)
    elif g == 2:
        for i, q in enumerate("150"):         # tre caselle, tre tabelle: non ci stanno in una sola
            with ic.cosa((i - 1) * 13.4, (2, -3, 2)[i], rot=(-5, 0, 5)[i]) as s:
                s.r(-1.2, 9, 2.4, 9, "legno", b=1), s.r(-7, -10.4, 14, 21, "legno", b=1.4, t=1.4), s.r(-5.4, -8.8, 10.8, 17.8, c(ASFALTO, 1), s=0), s.t(0.4, 0.2, q, AMBRA, 3)
        for x, y in ((-18, -12), (18, -12), (0, 13)):
            luccica(ic, x, y, 1, CREMA)
    else:
        with ic.cosa(-1, -1, rot=9) as s:     # storto, sfondato, la seconda cifra appesa
            tabellone(s, 0, 0, "1 0", CORALLO, gambe=15, w=32)
            s.p([(-4, -8), (-1.4, -3), (1, -6), (3, 0), (4, 8), (1, 5), (-2, 8), (-3.6, 2)], c(VETRO, 3), s=0)
        with ic.cosa(1, 12, rot=24) as s:
            s.r(-5, -7, 10, 14, "legno", b=1.2, t=1), s.r(-3.8, -5.8, 7.6, 11.6, c(ASFALTO, 1), s=0), s.t(0, 0, "7", AMBRA, 2)
        with ic.cosa(ombra=False) as s:       # il filo, le scintille, le molle
            s.curva([(0, -6), (4, -2), (1, 2), (3, 6)], 1, "rosso")
            for x, y, q in ((14, -11, 6), (-13, 9, 5)):
                s.p(stellato(x, y, q, q * 0.36, 5), AMBRA, s=0), s.p(stellato(x, y, q * 0.5, 1, 4), BIANCO, s=0)
            for x, y in ((-6, -14), (6, -15), (17, 0), (-18, 3), (12, 10)):
                s.d(x, y, CREMA, 2, 1)


def mezzo(s, faccia=True):
    """La tavola del mezzo miglio: un «1/2» grande. Larga 24, alta 20, il centro nell'origine."""
    s.r(-12, -10, 24, 20, "bianco", b=1.6, rad=3, t=1.8), s.metti(s.M_r(-10.6, -8.6, 21.2, 17.2, 2) & ~s.M_r(-9.6, -7.6, 19.2, 15.2, 1.4), c(LUCI, 3), s=0)
    s.t(-5.4, -2, "1", NERO, 2), s.t(5.4, 2.4, "2", NERO, 2), s.l(-2.6, 6, 3, -6, 1.4, c(LUCI, 3), s=0)


def scarpa(s, x, y, rot=0, ali=False):
    a = math.radians(rot)
    P = lambda *q: [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in q]
    if ali:
        s.p(P((-2, -2), (-8, -6), (-7, -3), (-9, -2), (-6, 0), (-2, 1)), "oro", b=1, t=0.6)
    s.p(P((-2.4, -3), (1, -3), (3, -1), (6, 0), (6.4, 2), (-2.6, 2)), "rosso", b=1.6), s.l(*P((-2.4, 2.2))[0], *P((6.2, 2.2))[0], 1, BIANCO, s=0)


def collina_miglio(ic, g):
    """La tavola del mezzo miglio che si mette a correre: ferma sul palo, di corsa, di volata con le ali ai piedi, sul filo di lana."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=10)
    tappeto(ic, 15)
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.p([(-3, 10), (3, 10), (15, 24), (-15, 24)], c(ASFALTO, 4), s=0), s.r(-0.5, 11, 1, 2, AMBRA, s=0), s.r(-1, 15, 2, 4, AMBRA, s=0)
        colle(ic, [(-26, 11), (-14, 12), (-7, 19), (-9, 28)], ciuffi=())
        with ic.cosa(0, -3) as s:
            s.r(-1.6, 9, 3.4, 12, "legno", b=1.2, t=1), mezzo(s)
    elif g == 1:
        with ic.cosa(1, 0, rot=6) as s:
            s.via([(-4, 8), (-6, 13), (-12, 12)], 2.4, "pelle"), s.via([(4, 8), (9, 11), (8, 16)], 2.4, "pelle"), scarpa(s, -14, 11, 70), scarpa(s, 9, 16, -8)
            s.via([(-11, 2), (-16, 4), (-15, -1)], 2.2, "pelle"), mezzo(s), s.via([(11, 0), (16, 3), (19, -2)], 2.2, "pelle"), s.e(19, -3, 1.8, mat="pelle"), s.e(-15, -2, 1.8, mat="pelle")
        scia(ic, ((-20, -4, 4), (-20, 5, 3), (-19, 9, 3)), AVORIO)
    elif g == 2:
        with ic.cosa(2, -2, rot=20) as s:
            s.via([(-5, 8), (-10, 11), (-16, 8)], 2.4, "pelle"), s.via([(4, 8), (11, 9), (15, 13)], 2.4, "pelle"), scarpa(s, -17, 7, 84, True), scarpa(s, 16, 13, -34, True)
            s.via([(-11, 0), (-16, -2), (-18, 3)], 2.2, "pelle"), mezzo(s), s.via([(11, -2), (15, 1), (19, -4)], 2.2, "pelle")
        scia(ic, ((-19, -5, 8), (-20, 0, 6), (-17, 14, 9), (-10, 18, 12), (-14, -10, 6)), BIANCO)
        for x, y in ((-10, -14), (-14, -11)):
            ic.pixel(x, y, ACQUA), ic.pixel(x, y + 1, ACQUA)
    else:
        with ic.cosa(dentro=ic.dentro) as s:  # i pali del traguardo e lo striscione a scacchi
            s.r(-19, -8, 2.4, 25, "argento", b=1), s.r(17, -8, 2.4, 25, "argento", b=1), scacchi(s, -17, -7, 34, 6, 3)
        with ic.cosa(0, 2) as s:
            s.via([(-4, 8), (-5, 14)], 2.4, "pelle"), s.via([(4, 8), (9, 9), (8, 13)], 2.4, "pelle"), scarpa(s, -4, 15), scarpa(s, 9, 13, 20)
            for v in (-1, 1):
                s.via([(v * 10, -6), (v * 15, -10), (v * 14, -17)], 2.4, "pelle"), s.e(v * 14, -18, 2.2, mat="pelle")
            mezzo(s)
        with ic.cosa(0, 7) as s:              # il filo di lana, che si strappa
            s.curva([(-18, 0), (-10, 1.4), (0, 3), (10, 1.4), (18, 0)], 2.4, "rosso")
        for x, y, q in ((-9, -13, "rosso"), (8, -15, "giallo"), (-3, -11, "turchese"), (4, -11, "rosa"), (-17, -12, "giallo")):
            ic.pixel(x, y, MAT[q][4]), ic.pixel(x + 1, y, MAT[q][4])
        luccica(ic, 0, -14, 1)


def casco(s, x=0, y=0, k=1.0, mat="giallo", stella=False):
    """Il casco a tesa larga dei pozzi: la cupola con le tre nervature e la tesa tutto intorno. La tesa in y."""
    s.piena([(x - 9.4 * k, y), (x - 9 * k, y - 6 * k), (x - 5 * k, y - 11 * k), (x, y - 12.4 * k), (x + 5 * k, y - 11 * k), (x + 9 * k, y - 6 * k), (x + 9.4 * k, y)], mat, b=6 * k)
    s.curva([(x, y - 12 * k), (x, y - 3 * k)], 2 * k, mat, t=1.4), s.curva([(x - 5 * k, y - 10 * k), (x - 6 * k, y - 3 * k)], 1, MAT[mat][5], s=0), s.curva([(x + 5 * k, y - 10 * k), (x + 6 * k, y - 3 * k)], 1, MAT[mat][1], s=0)
    s.e(x, y, 14 * k, 2.8 * k, mat, b=1.8, t=0.6)
    if stella:
        s.p(stellato(x, y - 5 * k, 4 * k, 1.8 * k), "rosso", b=1)


def lanterna(s, x, y, k=1.0, luce=True, vetro="giallo"):
    """La lanterna da ferroviere: il manico, il cappello, il vetro nella gabbia. Alta 21, il fondo in y."""
    P = lambda u, v: (x + u * k, y + v * k)
    s.a(x, y - 14 * k, 5.4 * k, 180, 360, 1, "acciaio"), s.r(x - 5 * k, y - 3 * k, 10 * k, 3.4 * k, "rosso", b=1.2)
    s.r(x - 4 * k, y - 11 * k, 8 * k, 8 * k, vetro, b=3, rad=1.6, t=1 if luce else -1)
    if luce:
        s.e(x, y - 6.6 * k, 1.8 * k, 2.6 * k, BIANCO, s=0)
    for u in (-4, 4):
        s.l(*P(u, -11), *P(u, -3), 1, "acciaio", s=0)
    s.l(*P(-4.6, -7), *P(4.6, -7), 1, "acciaio", s=0)
    s.p([P(-4.8, -11), P(-2.6, -14.4), P(2.6, -14.4), P(4.8, -11)], "rosso", b=1.4), s.r(x - 1.6 * k, y - 16 * k, 3.2 * k, 2 * k, "acciaio", b=1)


def collina_caposquadra(ic, g):
    """Il casco giallo: in testa al capo con la lanterna, appeso a fine turno, pieno di banconote, e in testa a chi guida."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=10)
    if g == 0:
        ic.alone(14, 8, 11, 2)
        with ic.cosa(-3, 3) as s:             # il capo: baffi a manubrio, mascella quadrata, salopette
            s.piena([(-15, 18), (-13, 12), (-6, 9), (6, 9), (13, 12), (15, 18)], "rosso", b=3), s.r(-8, 11, 3, 9, "jeans", b=1, t=1), s.r(5, 11, 3, 9, "jeans", b=1, t=1)
            s.r(-7.4, -6, 15, 16, "pelle2", b=4, rad=4, t=0.6), s.r(-8.6, -2, 2, 4, "pelle2", b=1), s.r(6.6, -2, 2, 4, "pelle2", b=1)
            s.d(-5, -1.4, NERO, 2, 2), s.d(3, -1.4, NERO, 2, 2), s.r(-5.6, -3.4, 4, 1.2, MAT["mogano"][1], s=0), s.r(2, -3.4, 4, 1.2, MAT["mogano"][1], s=0), s.e(0, 1.4, 1.6, 2, "pelle2", b=1.4, t=1.4)
            s.piena([(0, 3), (4, 3.4), (8, 6.4), (4, 6.4), (0, 5.4), (-4, 6.4), (-8, 6.4), (-4, 3.4)], "mogano", b=1.4, t=0.6)
            casco(s, 0, -5, 0.94)
        with ic.cosa(13, 17) as s:
            lanterna(s, 0, 0, 0.92)
    elif g == 1:
        with ic.cosa(0, 3, dentro=ic.dentro) as s:        # la parete di assi della baracca
            for i in range(9):
                s.r(-24, -20 + i * 5, 48, 5, "mogano", b=1, t=-0.6)
        with ic.cosa(-10, -3) as s:           # l'orologio: le sei
            s.e(0, 0, 8.6, mat="argento", b=1.6), s.e(0, 0, 6.8, mat="carta", b=1, t=1), s.r(-0.5, -5, 1, 5, NERO, s=0), s.r(-1, 0, 2, 4, NERO, s=0), s.d(-0.5, -0.5, ROSSO)
        with ic.cosa(-10, 13, rot=-5) as s:   # il cartellino timbrato
            s.r(-5, -7, 10, 14, "carta", b=1, t=0.4), s.r(-5, -7, 10, 3, "blu", b=0.6, s=0)
            for i in range(4):
                s.r(-3.4, -2.4 + i * 2.2, 3, 1, c(ASFALTO, 7), s=0), s.r(0.8, -2.4 + i * 2.2, 3, 1, ROSSO if i == 3 else c(ASFALTO, 7), s=0)
        with ic.cosa(8, 0) as s:              # il piolo, e il casco appeso
            s.r(-6, -5.6, 14, 3.4, "legno", b=1, t=1.4), s.r(0, -5, 2.4, 5, "ottone", b=1)
        with ic.cosa(8, 12, rot=14) as s:
            casco(s, 0, 0, 0.94)
    elif g == 2:
        tappeto(ic, 15)
        with ic.cosa(0, 4) as s:              # il casco rovesciato: prima il buco, poi le banconote, poi il davanti
            s.e(0, 0, 17, 4.4, "giallo", b=1.8, t=1), s.e(0, 0, 10.6, 2.8, MAT["cuoio"][0], s=0)
        for x, y, a in ((-8, -5, -30), (8, -5, 28), (-3, -8, -10), (3.4, -7, 12)):
            with ic.cosa(x, y, rot=a) as s:
                s.r(-4.6, -8, 9.4, 17, "verde", b=1.2, t=0.8), s.r(-3, -6.4, 6.2, 13, MAT["verde"][1], s=0), s.e(0.2, -1, 2.4, mat=MAT["verde"][6], s=0), s.d(-0.5, -2, MAT["verde"][1], 1, 3)
        with ic.cosa(0, 4) as s:
            m = s.M_p(morbida([(-10.6, 1.6), (-9.6, 8), (-5, 12), (0, 13.4), (5, 12), (9.6, 8), (10.6, 1.6), (0, 3.6)], True))
            s.metti(m, "giallo", 6), s.curva([(0, 4), (0, 12.4)], 2, "giallo", t=1.4), s.curva([(-5, 4), (-4, 10.4)], 1, MAT["giallo"][5], s=0), s.curva([(5, 4), (4, 10.4)], 1, MAT["giallo"][1], s=0)
            s.metti((s.M_e(0, 0, 17, 4.4) & ~s.M_e(0, -0.8, 11, 3.2)) & (s.V > 0.4), "giallo", 1.6, t=1)
        with ic.cosa(15, 17) as s:
            s.e(0, 0, 4, 1.8, "argento", b=1.2), s.e(0, -2, 4, 1.8, "argento", b=1.2)
    else:
        ic.alone(0, -4, 17, 2)
        with ic.cosa(0, 5) as s:              # chi guida: occhialoni, sciarpa, sorriso
            s.piena([(-16, 17), (-13, 11), (-5, 8), (5, 8), (13, 11), (16, 17)], "nero", b=3, t=1.8), s.r(-7, -8, 14, 17, "pelle", b=4, rad=5, t=0.4)
            s.piena([(-7, 8), (0, 10), (7, 8), (8, 12), (0, 14), (-8, 12)], "rosso", b=2), s.p([(4, 11), (9, 12), (11, 19), (5, 18)], "rosso", b=1.6)
            s.r(-8.6, -5, 17.2, 2.4, "nero", b=1, t=1.4)
            for v in (-1, 1):
                s.e(v * 4, -3.6, 4, 3.4, "platino", b=1.2), s.e(v * 4, -3.6, 2.8, 2.2, c(VETRO, 6), s=0), s.d(v * 4 - 2, -5, BIANCO, 2, 1)
            s.d(-0.5, 0.6, MAT["pelle"][1], 2, 1), s.piena([(-4, 3), (0, 4), (4, 3), (2.4, 6), (-2.4, 6)], BIANCO)
        with ic.cosa(0, -4, rot=-5) as s:
            casco(s, 0, 0, 1.06, stella=True)
        luccica(ic, 12, -10, 2), luccica(ic, -13, -7, 1)


def mano(s, x, y, k=1.0, mat="pelle", verso=1):
    """Una mano aperta, il palmo in vista, le dita in alto; il pollice dalla parte di `verso`."""
    for i, h in enumerate((8.4, 10, 9.4, 7.4)):
        s.l(x + verso * (3 - i * 2.3) * k, y - 2 * k, x + verso * (3.8 - i * 2.7) * k, y - (2 + h) * k, 2.3 * k, mat, b=1.2, t=0.4)
    s.l(x + verso * 3 * k, y + 2 * k, x + verso * 7.6 * k, y - 3 * k, 2.6 * k, mat, b=1.2, t=0.4), s.r(x - 5 * k, y - 4 * k, 10 * k, 10 * k, mat, b=3, rad=3 * k)
    s.curva([(x - 3 * k, y), (x, y - 1.4 * k), (x + 3.4 * k, y - 1 * k)], 1, MAT[mat][1], s=0)


def camicia(s, cravatta=False):
    """La camicia bianca, le maniche giù. Larga 28, il collo in y = -11."""
    for v in (-1, 1):
        s.p([(v * 6, -9), (v * 11, -6), (v * 14, 5), (v * 10, 6.6), (v * 7, -1)], "bianco", b=2, t=0.8 if v > 0 else 1.6), s.r(v * 12 - 2.4, 4.4, 4.8, 2.4, "bianco", b=1, t=1.4)
    s.p([(-8, -9), (-3, -11), (3, -11), (8, -9), (8.4, 12), (-8.4, 12)], "bianco", b=3, t=1.5), s.l(0, -8, 0, 12, 1, MAT["bianco"][1], s=0)
    for y in (-3, 1, 5, 9):
        s.d(1, y, MAT["nuvola"][1])
    s.r(3, -4, 4, 4.6, "bianco", b=1, t=1)
    if cravatta:
        s.p([(-1.4, -9), (1.4, -9), (2.6, 4), (0, 7), (-2.6, 4)], "rosso", b=1.2), s.r(-1.6, -10, 3.2, 2.6, "rosso", b=1)
    s.p([(-4.4, -12), (0, -9), (-3, -5.6), (-6, -9.4)], "bianco", b=1, t=2.4), s.p([(4.4, -12), (0, -9), (3, -5.6), (6, -9.4)], "bianco", b=1, t=1.8)


def gocce(s, posti, mat="greggio"):
    for x, y, q in posti:
        s.piena([(x, y - q * 1.8), (x + q, y), (x + q * 0.7, y + q), (x, y + q * 1.3), (x - q * 0.7, y + q), (x - q, y)], mat, b=q, t=0.8)


def collina_pulite(ic, g):
    """Fra il greggio, senza una macchia: le mani col sapone, la camicia stesa, la camicia sotto il getto, lo smoking."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=(11, 11, 17, 11)[g], torri=((-15, 7), (15, 9)) if g < 2 else ())
    if g == 0:
        with ic.cosa(-9, 6, rot=-10) as s:
            s.r(-4.6, 5, 9.2, 10, "blu", b=2), s.r(-5.4, 5, 10.8, 3, "bianco", b=1), mano(s, 0, 0, 1.06, "pelle", 1)
        with ic.cosa(9, 6, rot=10) as s:
            s.r(-4.6, 5, 9.2, 10, "blu", b=2), s.r(-5.4, 5, 10.8, 3, "bianco", b=1), mano(s, 0, 0, 1.06, "pelle", -1)
        with ic.cosa(0, 16) as s:
            s.r(-6.4, -3, 13, 6, "rosata", b=2, rad=2), s.r(-3.4, -1, 7, 1, MAT["rosata"][1], s=0)
        with ic.cosa(ombra=False) as s:
            for x, y, q in ((0, -10, 3), (-3, -15, 1.8), (4, -14, 1.6), (0, 5, 2.4), (-16, 14, 2.4), (16, 13, 2)):
                s.e(x, y, q, mat="acqua", b=q, t=1.4), s.d(x - 1, y - 1, BIANCO)
    elif g == 1:
        with ic.cosa(ombra=False) as s:       # il filo da bucato
            s.curva([(-19, -8), (0, -6), (19, -8)], 1, AVORIO)
        with ic.cosa(0, 4, rot=-3) as s:
            camicia(s)
        for v in (-1, 1):
            with ic.cosa(v * 7, -6) as s:
                s.r(-1.2, -3, 2.4, 6, "legno", b=1, t=2)
        luccica(ic, 13, -4, 2), luccica(ic, -13, 14, 1)
    elif g == 2:
        with ic.cosa(ombra=False, dentro=ic.dentro) as s:         # il getto che si apre e ricade tutto intorno
            for v in (-1, 1):
                s.curva([(0, -20), (v * 6, -17), (v * 13, -8), (v * 17, 4), (v * 18, 16)], 3.6, "greggio", b=1.8, t=1), s.curva([(0, -20), (v * 8, -11), (v * 13, 0), (v * 14.4, 9)], 1.4, "greggio", b=1, t=1.4)
            s.piena([(-22, 24), (-19, 16), (-10, 18.4), (0, 17), (10, 18.4), (19, 16), (22, 24)], "greggio", b=2, t=0.8)
        with ic.cosa(ombra=False) as s:
            gocce(s, ((-12, -10, 1.6), (12, -9, 1.6), (-8, -14, 1.2), (8, -14, 1.2)))
        with ic.cosa(0, 4, 0.92) as s:
            camicia(s, True)
        luccica(ic, -5, 1, 1)
    else:
        with ic.cosa(-13, 14) as s:
            torre(s, 0, 0, 19, 11, 3)
        with ic.cosa(13, 14) as s:
            torre(s, 0, 0, 23, 11, 3)
        ic.alone(0, 2, 17, 2)
        with ic.cosa(0, 8) as s:              # lo smoking
            for v in (-1, 1):
                s.p([(v * 7, -8), (v * 12, -6), (v * 15, 1), (v * 16, 13), (v * 10.4, 13), (v * 9, 0)], "nero", b=2.6, t=2 if v < 0 else 1.4)
            s.p([(-11, -6), (-4, -9), (4, -9), (11, -6), (10, 2), (9, 13), (-9, 13), (-10, 2)], "nero", b=3, t=1.8), s.p([(-4, -9), (4, -9), (4.6, -2), (0, 10), (-4.6, -2)], "bianco", b=2, t=1.8, s=0)
            for y in (-1, 2, 5):
                s.d(-0.5, y, NERO)
            for v in (-1, 1):
                s.p([(v * 3.6, -10), (v * 7.6, -7), (v * 6.6, -3), (v * 8.6, -1.4), (v * 0.6, 11), (v * 4.4, -2)], "grigio", b=1.2, t=-0.8)
            s.d(-1.5, 11, AMBRA, 1, 1), s.p([(-8.6, 2), (-5.4, 1), (-5.4, 4), (-8.6, 4)], BIANCO, s=0)
            s.e(8, 0.6, 1.8, mat="rosso", b=1.4), s.r(-3, -13, 6, 4, "bianco", b=1.4, t=1)
            for v in (-1, 1):
                s.p([(0, -8.4), (v * 6, -11.6), (v * 6, -5)], "rosso", b=1.4, t=0.4)
            s.r(-1.4, -9.8, 2.8, 3, "rosso", b=1, t=1.4)
        luccica(ic, -10, -6, 1)


def falo(s, x, y, k=1.0):
    """Il fuoco nel fusto: la bocca in y."""
    s.piena([(x - 5 * k, y), (x - 6 * k, y - 5 * k), (x - 3.4 * k, y - 4 * k), (x - 2 * k, y - 12 * k), (x + 1 * k, y - 7 * k), (x + 3 * k, y - 10 * k), (x + 5.6 * k, y - 4 * k), (x + 5 * k, y)], c(LUCI, 3))
    s.piena([(x - 3.6 * k, y), (x - 4 * k, y - 3 * k), (x - 1.4 * k, y - 8 * k), (x + 0.6 * k, y - 5 * k), (x + 2.6 * k, y - 6.4 * k), (x + 3.8 * k, y)], AMBRA, s=0), s.piena([(x - 1.8 * k, y), (x - 0.6 * k, y - 4 * k), (x + 1.8 * k, y)], CREMA, s=0)
    s.r(x - 5 * k, y - 0.6, 10 * k, 11 * k, "rame", b=3, t=-0.6), s.r(x - 5.6 * k, y - 1, 11.2 * k, 1.8, "rame", b=1, t=0.6), s.r(x - 5 * k, y + 5 * k, 10 * k, 1, MAT["rame"][5], s=0)
    for u, v in ((-2.4, 2), (1.4, 3), (-0.4, 7)):
        s.d(x + u * k, y + v * k, AMBRA, 1, 2)


def collina_compagnia(ic, g):
    """Il falò nel fusto: in tre, in otto, il turno al completo con gli elmetti, e poi giù tutti insieme verso la città."""
    scena(ic, g, ("tramonto", "blu", "notte", "notte")[g], y=(11, 11, 5, 10)[g], torri=((-16, 8), (16, 9)) if g < 2 else ())
    if g < 2:
        colle(ic, COLMO, t=-0.6)
        ic.alone(0, 6, 16 + g, 2)
    if g == 0:
        with ic.cosa(0, 6) as s:
            falo(s, 0, 0, 1.0)
        for (x, y), (a, b) in zip(((-13, 17), (13, 17)), COLORI):
            with ic.cosa(x, y) as s:
                gente(s, 0, 0, a, b, 1.7), s.l(3 if x < 0 else -3, -8, 7 if x < 0 else -7, -8, 1.8, "pelle", b=0.8)
        with ic.cosa(0, 21) as s:
            gente(s, 0, 0, "giallo", "mogano", 1.5)
    elif g == 1:
        posti = ((-15.4, 12), (-9, 9.6), (9, 9.6), (15.4, 12), (-14, 20), (-5, 21), (5, 21), (14, 20))
        for i in (0, 1, 2, 3):
            with ic.cosa(*posti[i]) as s:
                gente(s, 0, 0, *COLORI[i], 1.2)
        with ic.cosa(0, 5) as s:
            falo(s, 0, 0, 0.92)
        for i in (4, 5, 6, 7):
            with ic.cosa(*posti[i]) as s:
                gente(s, 0, 0, *COLORI[i], 1.24)
    elif g == 2:
        with ic.cosa(0, 4) as s:
            torre(s, 0, 0, 20, 13, 3)
        with ic.cosa(dentro=ic.dentro) as s:
            s.p([(-26, 6), (26, 6), (26, 28), (-26, 28)], "secca", b=0, t=-1.4)
        n = 0
        for y, xs in ((7, (-12.5, -7.5, -2.5, 2.5, 7.5, 12.5)), (14, (-15, -9, -3, 3, 9, 15)), (21, (-15, -9, -3, 3, 9, 15))):
            for x in xs:
                with ic.cosa(x, y, ombra=False) as s:
                    gente(s, 0, 0, COLORI[(n * 5) % 9][0], "nero", 1.06, elmetto=True)
                n += 1
        for x, y in ((-12, -1), (12, -1), (0, -19)):
            luccica(ic, x, y, 1, CREMA)
    else:
        colle(ic, [(-26, -6), (-16, -4), (-7, 1), (3, 8), (12, 13.4), (26, 18)], t=0.2, ciuffi=((-17, 19), (-2, 20)))
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:          # il sentiero di sotto
            s.via([(-24, 5), (-13, 8), (-3, 14), (8, 20)], 2, MAT["secca"][4], s=0)
        with ic.cosa(-15, -9, 0.7) as s:
            falo(s, 0, 0)
        n = 0
        for x, y in ((-7.4, 0.6), (-1.6, 4.4), (4, 8), (9.6, 11.4), (15.4, 14), (-17, 7), (-11.4, 8.6), (-6, 12), (-0.4, 15.4), (5.4, 18.6), (11, 20.6)):
            with ic.cosa(x, y) as s:
                gente(s, 0, 0, *COLORI[(n * 4) % 9], 0.98, su=n % 2 == 0)
            n += 1


def musetto(s, x, y, mat):
    """Un'auto di fronte in dieci pixel per otto, disegnata a mano; x è il centro, y il piede."""
    M = MAT[mat]
    s.mappa(x - 5, y - 8, "..tttttt../.tvvwvvt./.tvvvvvt./bbbbbbbbbb/bLbggggbLb/cccccccccc/dkkddddkkd", {"t": M[5], "v": c(VETRO, 5), "w": c(VETRO, 11), "b": M[4], "L": CREMA, "g": NERO, "c": c(CROMO, 11), "d": M[1], "k": c(ASFALTO, 2)})


def collina_modelli(ic, g):
    """Le auto in cima: due a guardare la città, sei cofani alzati, la concessionaria di vetro, la rimessa intera a piramide."""
    scena(ic, g, ("tramonto", "blu", "tramonto", "notte")[g], y=(4, 6, 9, 9)[g], torri=((-16, 6), (16, 8)) if g != 2 else ())
    if g == 0:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
            s.e(1, -10, 4, mat=CREMA, s=0), s.e(3, -11.4, 3.6, mat=c(CIELO, 3), s=0)
        colle(ic, [(-26, 13), (-10, 12), (10, 12), (26, 13)], ciuffi=((0, 17), (-18, 18), (17, 18)))
        for x, m in ((-9.4, "rosso"), (9.4, "turchese")):
            with ic.cosa(x, 14) as s:         # di spalle
                s.r(-7.4, -2, 3.6, 4.4, "gomma", b=1), s.r(3.8, -2, 3.6, 4.4, "gomma", b=1), s.p([(-5.4, -7), (-3.8, -12), (3.8, -12), (5.4, -7)], m, b=1.6), s.p([(-4, -7), (-2.8, -10.8), (2.8, -10.8), (4, -7)], "vetro", b=1)
                s.e(-1.6, -8, 1.2, 1.6, NERO, s=0), s.e(1.6, -8, 1.2, 1.6, NERO, s=0)
                s.r(-8, -7.4, 16, 6.4, m, b=2.4, rad=2), s.r(-7.4, -5.6, 3.4, 2, ROSSO), s.r(4, -5.6, 3.4, 2, ROSSO), s.r(-8.4, -1.6, 16.8, 2, "argento", b=1), s.r(-2, -4.4, 4, 2, "giallo", b=0, t=1)
    elif g == 1:
        tappeto(ic, 6)
        for i, m in enumerate(("rosso", "giallo", "turchese", "verde", "arancio", "viola")):
            M = MAT[m]
            with ic.cosa((i % 3 - 1) * 13, 5 + i // 3 * 15) as s:
                s.mappa(-6, -13, ".hhhhhhhhhh./hiiiiiiiiiih/hinnnnnnnnih/hiiiiiiiiiih/.s........s./.saRRaaRRas./bbbbbbbbbbbb/bLLbggggbLLb/bLLbggggbLLb/bbbbbbbbbbbb/cccccccccccc/.kk......kk.",
                        {"h": M[5], "i": M[3], "n": M[1], "s": c(CROMO, 10), "a": c(CROMO, 7), "R": ROSSO, "b": M[4], "L": CREMA, "g": NERO, "c": c(CROMO, 11), "k": c(ASFALTO, 1)})
    elif g == 2:
        colle(ic, [(-26, 14), (-10, 12.6), (10, 12.6), (26, 14)], ciuffi=((-17, 18), (15, 18)))
        with ic.cosa(0, 13) as s:             # il padiglione: tetto a sbalzo, vetrate, tre auto sotto le luci
            s.r(-18, -13, 36, 14, "giallo", b=0, t=1.4)
            for i, m in enumerate(("rosso", "arancio", "turchese")):
                musetto(s, (i - 1) * 11.4, 1, m)
            for x in (-18, -6, 5, 17):
                s.r(x - 0.4, -13, 1.4, 14, "argento", b=0.6)
            s.p([(-21, -13), (-17, -18), (21, -16), (21, -13)], "bianco", b=1.4), s.r(-21, -14, 42, 1.4, "rosso", b=0.8), s.r(-19, 1, 38, 2.4, "grigio", b=1)
        with ic.cosa(0, -9) as s:
            s.r(-9.6, -5, 19.4, 8.4, "rosso", b=1.2), scritta(s, 0, -0.6, "AUTO", AVORIO)
        with ic.cosa(ombra=False) as s:
            s.via([(-18, 18), (18, 18)], 1, AVORIO)
            for i in range(9):
                s.p([(-18 + i * 4, 18), (-15 + i * 4, 18), (-16.5 + i * 4, 21)], ("rosso", "giallo", "turchese")[i % 3], b=0, s=0)
    else:
        colle(ic, [(-26, 19), (-15, 17), (0, 16), (15, 17), (26, 19)], ciuffi=())
        n = 0
        for j, (y, k) in enumerate(((-2, 2), (6, 3), (14, 4), (22, 3))):
            for i in range(k):
                with ic.cosa((i - (k - 1) / 2) * 11, y) as s:
                    musetto(s, 0, 0, ("rosso", "giallo", "turchese", "arancio", "blu", "verde", "rosa", "bianco", "viola", "granata", "salvia", "oro", "platino")[n])
                n += 1
        with ic.cosa(0, -10) as s:            # il tetto della rimessa, rimasto in cima
            s.p([(-12, 1), (0, -8), (12, 1), (10, 2.6), (0, -5), (-10, 2.6)], "rosso", b=1.4), s.p([(-8, 1.6), (0, -4.6), (8, 1.6)], "bianco", b=1.2), s.e(0, -1, 1.4, mat=AMBRA)
        luccica(ic, 13, -8, 1), luccica(ic, -13, -6, 2)


def testone(s, x, y, k=1.0):
    """La testa dell'acrobata: il casco da corsa bianco con la striscia rossa."""
    s.e(x, y, 3 * k, mat="pelle", b=2), s.metti(s.M_e(x, y - 0.4 * k, 3.5 * k) & (s.V < y + 0.4 * k), "bianco", 2.4), s.r(x - 0.6, y - 3.8 * k, 1.4, 3.6 * k, ROSSO, s=0)


def collina_esperto(ic, g):
    """Il circo sulla Collina: il filo fra due torri senza rete, il trapezio, il doppio salto, e il rullo di tamburi."""
    scena(ic, g, ("tramonto", "blu", "notte", "notte")[g], y=11, torri=())
    if g == 0:
        for x in (-17, 17):
            with ic.cosa(x, 20, dentro=ic.dentro) as s:
                torre(s, 0, 0, 15, 8, 3)
        with ic.cosa(ombra=False) as s:
            s.via([(-19, 3), (0, 6), (19, 3)], 1, BIANCO)
        with ic.cosa(0, 6, 1.1) as s:         # in equilibrio, con l'asta
            s.l(-1.6, -1, -0.6, -7, 2.2, "bianco", b=1, t=1), s.l(2.4, -1, 1, -7, 2.2, "bianco", b=1, t=1), s.r(-2.6, -13, 5.4, 7, "rosso", b=1.8), s.d(-1, -10, AMBRA, 3, 1), testone(s, 0.2, -16.6, 1.1)
            s.l(-15, -7.4, 15, -11.6, 1.6, "giallo", t=0.6), s.l(-2.4, -12, -5.4, -9, 2, "pelle", b=0.8), s.l(2.8, -12, 5.6, -10.4, 2, "pelle", b=0.8)
    elif g == 1:
        with ic.cosa(ombra=False) as s:
            s.l(-5, -20, -8, -5, 1, AVORIO), s.l(5, -20, 8, -5, 1, AVORIO)
        with ic.cosa(0, -4) as s:             # a testa in giù, le ginocchia sulla sbarra
            s.l(-10, 0, 10, 0, 2, "ottone")
            for v in (-1, 1):
                s.via([(v * 2, 6), (v * 4, -2), (v * 4.4, 4)], 2.4, "bianco", b=1), s.l(v * 2.4, 12, v * 8, 18, 2.2, "pelle", b=1), s.e(v * 8.4, 18.6, 1.6, mat="pelle")
            s.r(-3.4, 5, 7, 9, "rosso", b=2), s.r(-3.4, 8.4, 7, 1, AMBRA, s=0)
            s.e(0, 17, 3.4, mat="pelle", b=2), s.metti(s.M_e(0, 17.4, 3.9) & (s.V > 16.4), "bianco", 2.4), s.r(-0.6, 17, 1.4, 4, ROSSO, s=0)
        scia(ic, ((-17, 3, 4), (-18, 7, 5), (13, 3, 4), (13, 7, 5)), c(NEUTRO, 11))
    elif g == 2:
        with ic.cosa(ombra=False) as s:       # due giri
            freccia(s, [giro(0, 2, 16, a) for a in range(150, 420, 30)], 2, "giallo", 4.4), freccia(s, [giro(0, 2, 12, a) for a in range(-30, 230, 30)], 2, "turchese", 4)
        with ic.cosa(0, 3, 1.3, rot=-30) as s:  # raccolto a palla
            s.piena([(-6, 1), (-4, -5), (2, -6), (5, -2), (3, 3), (-2, 5)], "rosso", b=3), s.via([(-3, 4), (4, 4.6), (1, -1)], 3, "bianco", b=1.4), s.via([(0, -3), (5, 1), (3, 4)], 2, "pelle", b=1), testone(s, 3, -6, 1.1)
        luccica(ic, 13, -9, 2), luccica(ic, -14, -8, 1)
    else:
        with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:         # i riflettori
            s.p([(-24, -12), (-24, -16), (6, 0), (-6, 4)], c(VETRO, 5), s=0), s.p([(24, -12), (24, -16), (-6, 0), (6, 4)], c(VETRO, 5), s=0)
        with ic.cosa(0, 10) as s:             # il tamburo
            s.r(-13, -5, 26, 13, "rosso", b=6, rad=1), s.e(0, 8, 13, 3.4, "rosso", b=2)
            for i in range(-2, 3):
                s.via([(i * 5 - 2.6, -3), (i * 5, 8), (i * 5 + 2.6, -3)], 1, AVORIO, s=0)
            s.curva([(-13, 7), (0, 10.4), (13, 7)], 2.4, "platino"), s.e(0, -5, 14, 4, "platino", b=1.4), s.e(0, -5.4, 12, 2.8, "carta", b=2, t=1)
        for v in (-1, 1):
            with ic.cosa(v * 9, 0, rot=v * 38) as s:
                s.l(0, 4, 0, -10, 2, "legno", t=2), s.e(0, 5, 2, 2.4, "legno", b=1.6, t=2)
        with ic.cosa(0, 4) as s:              # e lui sopra, braccia aperte
            s.l(-1.6, 0, -1, -6, 2.2, "bianco", b=1), s.l(1.8, 0, 1, -6, 2.2, "bianco", b=1), s.r(-2.6, -12, 5.4, 7, "rosso", b=1.8), s.d(-1, -9, AMBRA, 3, 1)
            for v in (-1, 1):
                s.l(v * 2.4, -11, v * 7, -15, 2, "pelle", b=0.9)
            testone(s, 0, -15)
        for x, y in ((-13, -3), (13, -3), (-16, 4), (16, 4)):
            ic.pixel(x, y, CREMA), ic.pixel(x, y + 1, CREMA)


# ==================================================================================================== LE IMPRESE

def semaforo(s, x, y, k=1.0):
    """Tre lampade in una scatola gialla: accesa c'è solo la verde. Il centro in x, y; alto 24."""
    s.r(x - 5 * k, y - 12 * k, 10 * k, 24 * k, "giallo", b=1.6, rad=1.6 * k, t=-0.4), s.r(x - 3.8 * k, y - 10.8 * k, 7.6 * k, 21.6 * k, c(ASFALTO, 1), s=0)
    for i, m in enumerate(("granata", "cuoio", "verde")):
        Y = y + (i - 1) * 7 * k
        if i == 2:
            s.e(x, Y, 3.2 * k, mat=c(VERDE, 9), s=0), s.e(x, Y, 2.2 * k, mat=c(VERDE, 11), s=0), s.d(x - 1, Y - 1, BIANCO)
        else:
            s.e(x, Y, 2.8 * k, mat=MAT[m][1], s=0)


def collina_vega(ic):
    """Il viale della città di notte, tutti i semafori sul verde, e la stella di Vega appesa in cielo."""
    ora_blu(ic, "notte", y=4, citta=False, torri=())
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        for i, (x, h) in enumerate(((-20, 13), (-15, 9), (-10, 12), (-6, 7), (3, 6), (7, 10), (12, 8), (16, 14))):      # i palazzi
            s.r(x, 5 - h, 5, h, c(VETRO, 1), s=0)
            for j in range(h // 2 - 1):
                for u in (1, 3):
                    if (i * 3 + j * 5 + u) % 4:
                        s.d(x + u, 7 - h + j * 2, AMBRA if (i + j) % 3 else CREMA)
        s.p([(-2, 4), (2, 4), (22, 24), (-22, 24)], c(ASFALTO, 4), s=0)
        for y, h in ((6, 1), (9, 2), (13, 3), (18, 4)):
            s.r(-0.5, y, 1 + (y > 12), h, AMBRA, s=0)
        for y in (7, 11, 16):                 # il verde che si specchia sull'asfalto
            s.r(-y * 0.8 - 1, y, 3, 1, c(VERDE, 7), s=0), s.r(y * 0.6 - 1, y, 3, 1, c(VERDE, 7), s=0)
    for x, y, k in ((15, 5, 0.46), (6, 6, 0.7), (-9, 3, 1.16)):
        ic.alone(x, y + 7 * k, 10 * k, 1)
        with ic.cosa(x, y) as s:
            s.r(-0.8, 12 * k, 1.8, 24, "acciaio", b=0.8) if k < 1 else s.r(-1.2, 12 * k, 2.6, 24, "acciaio", b=1), semaforo(s, 0, 0, k)
    with ic.cosa(8, -11) as s:                # lei, con gli occhiali
        s.p(stellato(0, 0, 11, 5), "oro", b=2.4), s.r(-4.4, -2.4, 9, 1.2, NERO, s=0), s.r(-4, -2, 3.4, 3, NERO, s=0), s.r(0.8, -2, 3.4, 3, NERO, s=0), s.d(-3, -2, c(VETRO, 12)), s.d(2, -2, c(VETRO, 12))
        s.d(-1, 3, NERO, 3, 1)


def collina_nina(ic):
    """La chitarra di Bakersfield, le note nell'aria, e la pompa accanto a cui Nina è cresciuta."""
    ora_blu(ic, "tramonto", y=9, citta=False, torri=((14, 9),))
    with ic.cosa(dentro=ic.dentro) as s:
        s.piena([(-26, 12), (-8, 10), (10, 11), (26, 9), (26, 28), (-26, 28)], "secca", b=2)
    with ic.cosa(-9, 10, 0.86) as s:
        pompa(s, 0, 0, 1.0, "rosso")
    with ic.cosa(6, 6, 1.0, rot=30) as s:          # una tavola di frassino, due magneti, il manico d'acero
        s.r(-1.6, -21, 3.4, 22, "sabbia", b=1, t=0.6), s.p([(-2, -21), (-2.6, -27), (1, -28), (2.6, -25), (2, -21)], "sabbia", b=1.2, t=1)
        for i in range(5):
            s.r(-1.6, -18 + i * 3.4, 3.4, 1, MAT["cuoio"][1], s=0)
        s.piena([(-3, -3), (-7.4, -5), (-9, 0), (-6.6, 4), (-9.4, 10), (-5, 15), (5, 15), (9.4, 10), (6.6, 4), (8, 0), (5.4, -1), (3, 1)], "giallo", b=3)
        s.piena([(-3, -2), (-6, -2), (-5.6, 3), (-4, 6), (2, 6), (5, 3), (2, 1)], "nero", b=1, t=1), s.r(-1.6, -4, 3.4, 5, "sabbia", b=1, s=0, t=0.6)
        s.r(-2.4, 2, 5, 1.6, "argento", b=0.8), s.r(-3.4, 8, 7, 4, "argento", b=1), s.d(5, 9, "argento", 2, 2)
        s.l(-0.5, -20, -0.5, 9, 1, c(NEUTRO, 13), s=0)
    with ic.cosa(ombra=False) as s:
        for x, y in ((-10, -8), (-1, -11)):
            s.e(x, y, 2, 1.6, "bianco", b=1, t=2), s.l(x + 1.6, y, x + 1.6, y - 6, 1, BIANCO), s.l(x + 1.6, y - 6, x + 4.4, y - 4.4, 1.6, BIANCO)


def collina_clyde(ic):
    """L'uomo di pista con le due bacchette accese: via libera."""
    ora_blu(ic, "blu", y=3, citta=False, torri=())
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.p([(-7, 3), (7, 3), (26, 24), (-26, 24)], c(ASFALTO, 4), s=0)
        for y, h, w in ((4, 2, 1), (8, 3, 2), (14, 5, 3)):
            s.r(-w / 2, y, w, h, BIANCO, s=0)
        for i, y in enumerate((4, 7, 11, 16)):
            for v in (-1, 1):
                s.d(v * (8 + (y - 3) * 0.92) - 0.5, y, ACQUA if i % 2 else AMBRA, 1 + (y > 8), 1 + (y > 8))
    with ic.cosa(0, 4) as s:
        for v in (-1, 1):
            s.r(v * 3 - 2, 6, 4.2, 10, "jeans", b=1.6), s.r(v * 3.4 - 2.4, 14.6, 5, 2.6, "nero", b=1, t=1)
            s.via([(v * 5.4, -4), (v * 10, -3), (v * 12, -9)], 3.4, "arancio"), s.e(v * 12, -10, 2, mat="pelle")
        s.r(-6.4, -6, 13, 13.4, "arancio", b=2.4, rad=2), s.r(-6.4, 1, 13, 2, CREMA, s=0)
        for v in (-1, 1):
            s.r(v * 3.6 - 1, -6, 2, 13, CREMA, s=0)
        s.e(0, -10.4, 4.4, 4.8, "pelle", b=3), s.metti(s.M_e(0, -11, 5, 5) & (s.V < -11.6), "blu", 2, t=0.6), s.r(-5, -12.4, 10, 1.4, "blu", b=1, t=1.4)
        for v in (-1, 1):
            s.r(v * 5 - 1.6, -12, 3.2, 4.6, "rosso", b=1)
        s.d(-2, -10, NERO), s.d(1, -10, NERO), s.r(-1.6, -7.6, 3.4, 1, MAT["pelle"][0], s=0)
    for v in (-1, 1):
        ic.alone(v * 14, -13, 7, 2)
        with ic.cosa(v * 12, -7, rot=v * 16) as s:
            s.r(-1.6, -2, 3.2, 4, "nero", b=1, t=1), s.r(-1.8, -13, 3.6, 11, "rosso", b=1.6, rad=1.6, t=1.4), s.r(-0.5, -12, 1, 9, CREMA, s=0)


def collina_imperial(ic):
    """La portaerei con la rampa a prua, e l'Imperial che decolla."""
    ora_blu(ic, "tramonto", y=8, citta=False, torri=())
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 8, 48, 24, c(MARE, 4), s=0)
        for x, y in ((-18, 10), (12, 10), (2, 20), (-14, 20), (15, 17)):
            s.r(x, y, 6, 1, c(MARE, 9), s=0)
    with ic.cosa(-3, 9, dentro=ic.dentro) as s:
        s.r(-13, -13, 9, 10, "grigio", b=1.4), s.r(-14.4, -16, 12, 4, "grigio", b=1.2, t=0.8), s.r(-13, -15, 9, 1.4, AMBRA, s=0), s.r(-9.4, -24, 1.4, 8, "acciaio", b=0.8), s.r(-12, -21, 7, 1, "acciaio", b=0.6)      # l'isola
        s.r(-12, -9, 1, 2, AMBRA, s=0), s.r(-8, -9, 1, 2, AMBRA, s=0), s.t(-8, -5.4, "61", BIANCO)
        s.p([(-24, -3), (6, -3), (15, -5), (22, -9), (17, 3), (13, 8), (-24, 8)], "grigio", b=2.4, t=-0.8), s.via([(-24, -2.6), (6, -2.6), (15, -4.6), (21, -8)], 1.6, "nero", b=0.8, t=1.6)
        for x in (-19, -14, -9, -4, 1, 6):
            s.r(x, 1, 2, 1, NERO, s=0)
        s.r(-24, 5.4, 38, 2.4, "granata", b=0, s=0)
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.piena([(6, 18), (12, 14), (18, 16), (24, 19), (14, 20)], "bianco", b=1.4, t=1)
    with ic.cosa(7, -5, 0.74, rot=-17) as s:
        imperial(s, "rosso")
    scia(ic, ((-18, -1, 5), (-15, 2, 6)), AVORIO)


def collina_tudor(ic):
    """La nonna: cuffia di cuoio, occhialoni, sciarpa al vento, e la Tudor del '32 che salta."""
    ora_blu(ic, "tramonto", y=12, torri=())
    with ic.cosa(-3, 2) as s:
        s.piena([(6, 11), (13, 8), (19, 10), (22, 6), (22, 12), (16, 15), (8, 16)], "rosso", b=2)                       # la sciarpa
        s.piena([(-13, 20), (-10, 13), (0, 11), (10, 13), (13, 20)], "viola", b=3, t=1.4)
        s.e(0, 0, 10, 11, "rosata", b=6), s.nuvola([(-9.4, 5, 3), (9.4, 5, 3), (-10, 1, 2.4), (10, 1, 2.4)], "nuvola", b=2.4, t=1)
        s.metti((s.M_e(0, -1.6, 11.4, 12) & (s.V < -4)) | s.M_r(-11.4, -5, 3.6, 9, 1) | s.M_r(7.8, -5, 3.6, 9, 1), "cuoio", 4), s.l(0, -13, 0, -5, 1, MAT["cuoio"][0], s=0)
        s.r(-11.4, -4.6, 22.8, 2.4, "nero", b=1, t=1)
        for v in (-1, 1):                     # gli occhialoni
            s.e(v * 4.8, -2.6, 5, 4.6, "ottone", b=1.4, t=0.6), s.e(v * 4.8, -2.6, 3.6, 3.2, "acqua", b=2, t=1.6), s.d(v * 4.8 - 1, -2.4, NERO, 2, 2), s.d(v * 4.8 - 2.6, -4.6, BIANCO, 2, 1)
        s.e(0, 2.6, 1.8, 1.6, "rosata", b=1.4, t=0.6), s.curva([(-4.4, 5.4), (0, 7.6), (4.4, 5.4)], 1.4, c(LUCI, 2), s=0), s.d(-6.4, 4.4, CORALLO, 2, 1), s.d(5, 4.4, CORALLO, 2, 1)
        s.piena([(-9, 11), (0, 13), (9, 11), (9, 14), (0, 16.4), (-9, 14)], "rosso", b=2, t=0.4)
    with ic.cosa(11, 19, 0.62, rot=-14) as s:
        ford32(s, "turchese")


def collina_filo(ic):
    """Il rombo giallo col dosso: l'auto ci passa sopra a 112, e le ruote restano giù."""
    with ic.cosa(0, -2) as s:
        s.r(-1.4, 16, 2.8, 9, "legno", b=1), s.p([(0, -21.6), (21.6, 0), (0, 21.6), (-21.6, 0)], c(ASFALTO, 1)), s.p([(0, -20), (20, 0), (0, 20), (-20, 0)], "giallo", b=2, s=0)
        s.metti(s.M_p([(0, -18), (18, 0), (0, 18), (-18, 0)]) & ~s.M_p([(0, -16.6), (16.6, 0), (0, 16.6), (-16.6, 0)]), NERO, s=0)
        s.p([(-14, 4), (-9, 3), (-4, 0.6), (0, -0.4), (4, 0.6), (9, 3), (14, 4), (11.4, 6), (-11.4, 6)], NERO, s=0)
    with ic.cosa(0, -4, 0.66) as s:
        volante(s, "rosso", 0.6)
    with ic.cosa(0, 12) as s:
        s.r(-10, -5, 20, 10, "bianco", b=1.2, rad=1, t=1.8), s.t(0.4, -0.4, "112", NERO), s.r(-6, 3, 12, 1, c(LUCI, 3), s=0)


def collina_secondo(ic):
    """Il fiato di nove decimi: la faccia che soffia, e l'auto dentro lo sbuffo."""
    ora_blu(ic, "blu", y=14, torri=())
    with ic.cosa(-10, 3) as s:
        s.r(-7, 8, 9, 14, "pelle", b=2, t=-0.6), s.p([(-14, 24), (-10, 14), (4, 14), (8, 24)], "rosso", b=2.4)
        s.piena([(-11, 0), (-9, -9), (-1, -12), (6, -8), (7.4, -3), (9.4, 0), (7.4, 1.6), (10, 4), (7, 6), (7, 9), (1, 11.4), (-6, 9)], "pelle", b=5, t=0.4)
        s.piena([(-12, 2), (-12.6, -6), (-8, -12), (1, -13.4), (6.4, -9.6), (0, -9), (-4, -5), (-7, -1), (-8, 4)], "mogano", b=3, t=0.8)
        s.e(2.6, 4.4, 4.4, 4, "rosata", b=3, t=0.4), s.curva([(2, -2.6), (4, -1.6), (6, -2.8)], 1, NERO, s=0), s.l(1.6, -6, 5.6, -5.6, 1.2, "mogano", s=0), s.e(9.4, 4, 1.6, 1.4, "rosso", b=1), s.e(-4.4, 1.4, 1.8, 2.4, "pelle", b=1.2)
    with ic.cosa(ombra=False) as s:
        s.p([(2, 6.4), (10, 2), (10, 10)], "bianco", b=1.4, t=1), s.nuvola([(9, 5, 4), (14, -1, 5.4), (19, 4, 4.6), (14, 9, 5), (19, -3, 3.4)], "bianco", b=4, t=1)
    with ic.cosa(14.4, 7.6) as s:
        musetto(s, 0, 0, "rosso")
    with ic.cosa(8, -13) as s:
        s.r(-10.4, -6.4, 21, 13, c(VETRO, 1), rad=1), s.t(-6, 0, "0", AMBRA, 2), s.d(-1, 3, AMBRA, 2, 2), s.t(6, 0, "9", AMBRA, 2)


def collina_fotofinish(ic):
    """Il rubinetto lascia cadere una goccia sul traguardo: un decimo."""
    ora_blu(ic, "tramonto", y=13, citta=False, torri=(), stelle=False)
    with ic.cosa(0, 0, dentro=ic.a) as s:
        scacchi(s, -20, 13, 40, 8, 4)
    with ic.cosa(-3, -12) as s:
        s.r(-17, -3.4, 18, 6, "ottone", b=2.4), s.piena([(-1, -3.6), (5, -3), (7, 1), (7, 5), (1, 5), (0, 2.6)], "ottone", b=2.4), s.r(0, 4, 8, 2, "ottone", b=1, t=0.8)
        s.r(-6, -8, 2.4, 5, "ottone", b=1), s.r(-11, -9.6, 12.4, 2.6, "rosso", b=1.2, rad=1)
    with ic.cosa(1, 6) as s:
        s.piena([(0, -13), (4, -7), (9.6, -1), (11, 5), (7, 11.4), (0, 13), (-7, 11.4), (-11, 5), (-9.6, -1), (-4, -7)], "greggio", b=8, t=0.2)
        s.curva([(-3, -7), (-7.6, -2), (-9, 3)], 1.4, c(MARE, 13), s=0), s.t(-5, 4, "0", AMBRA, 2), s.d(-1, 7, AMBRA, 2, 2), s.t(5, 4, "1", AMBRA, 2)


def collina_rimonta(ic):
    """Il pinguino, ultimo della fila, col razzo sulla schiena: i gabbiani restano dietro."""
    ora_blu(ic, "tramonto", y=14, citta=False, torri=(), stelle=False)
    for x, y, k in ((-15, 1, 1), (-13, 12, 0.9)):
        with ic.cosa(x, y, k) as s:
            s.via([(-6, -3), (-3, -4), (0, 0), (3, -4), (6, -3)], 2, "bianco", t=1.4), s.e(0, 0.6, 1.8, 1.6, "bianco", b=1.4, t=2), s.d(0, 0, AMBRA, 1, 1)
    with ic.cosa(5, 0, 1.0, rot=14) as s:
        for v in (-1, 1):                     # due razzi, le fiamme sotto
            x = v * 9.4
            s.piena([(x - 2.6, 8), (x - 3, 13), (x, 20), (x + 3, 13), (x + 2.6, 8)], c(LUCI, 3)), s.piena([(x - 1.4, 8), (x - 1.6, 12), (x, 16), (x + 1.6, 12), (x + 1.4, 8)], AMBRA, s=0)
            s.r(x - 2.6, -5, 5.2, 13, "rosso", b=2.2, t=0.4), s.p([(x - 2.6, -5), (x, -10), (x + 2.6, -5)], "bianco", b=1.2, t=1), s.r(x - 2.6, 5, 5.2, 1.6, "bianco", b=1, s=0, t=1)
        for v in (-1, 1):
            s.e(v * 3.4, 12.6, 3.4, 1.8, "arancio", b=1.2, t=0.6)
        s.piena([(-7, 11), (-8.4, 2), (-6.6, -6), (-7, -13), (0, -18), (7, -13), (6.6, -6), (8.4, 2), (7, 11), (0, 13)], "nero", b=4, t=1.4), s.piena([(-4.6, 10), (-5.6, 2), (-3, -4), (0, -5), (3, -4), (5.6, 2), (4.6, 10), (0, 12)], "bianco", b=3, t=1.6)
        s.r(-6.4, -12, 12.8, 1.4, "cuoio", b=0, s=0)
        for v in (-1, 1):
            s.e(v * 3.4, -12, 3.4, mat="ottone", b=1.2, t=0.6), s.e(v * 3.4, -12, 2.2, mat=ACQUA, s=0), s.d(v * 3.4 - 0.5, -12, NERO, 1, 2)
        s.p([(-3, -8.6), (3, -8.6), (0, -4)], "arancio", b=1, t=0.8)


def collina_vite(ic):
    """La fabbrica: capannone a denti di sega, due ciminiere, il nastro, e l'auto che esce così com'è."""
    with ic.cosa(ombra=False) as s:
        s.nuvola([(-11, -17, 2.4), (-7, -19, 3), (-2, -20, 2.4)], "nuvola", b=2.4), s.nuvola([(-3, -14, 1.8), (1, -16, 2.4), (6, -17, 2)], "nuvola", b=2.4)
    with ic.cosa(-3, 6, dentro=ic.dentro | (YY < 14)) as s:
        for x, h in ((-11, 21), (-4, 18)):
            s.r(x, -h, 4, 12, "rame", b=1.2), s.r(x - 0.6, -h - 0.6, 5.2, 2, "bianco", b=1)
        s.p([(-17, -9), (-9, -14), (-9, -9), (-1, -14), (-1, -9), (7, -14), (7, -9), (15, -14), (15, 10), (-17, 10)], "rame", b=1.6, t=0.4)
        for x in (-15, -7, 1, 9):
            s.p([(x, -9.4), (x + 5, -12.4), (x + 5, -9.4)], AMBRA)
        for y in (-5, -1):
            s.r(-17, y, 32, 1, MAT["rame"][1], s=0)
        s.r(-17, -3, 21, 13, "nero", b=1), s.r(-17, -5, 22, 2.4, "acciaio", b=1)
    with ic.cosa(0, 14) as s:                 # il nastro coi rulli
        s.r(-20, 0, 40, 5, "acciaio", b=1.4)
        for x in range(-17, 19, 5):
            s.e(x, 2.6, 1.6, mat="argento", b=1)
    with ic.cosa(3, 14, 0.94) as s:
        vette56(s, "turchese", "bianco")
    with ic.cosa(13, -5, rot=10) as s:        # il collaudo
        s.e(0, 0, 6, mat="verde", b=2, t=0.4), s.via([(-3, 0), (-0.8, 2.6), (3.4, -2.6)], 1.8, BIANCO, s=0)


def collina_finestrino(ic):
    """L'oblò, la tendina a metà, l'ala con la sua luce, e sotto la collina coi pozzi."""
    ora_blu(ic, "tramonto", y=6, torri=((-4, 6), (5, 7)))
    with ic.cosa(ombra=False, dentro=ic.dentro) as s:
        s.nuvola([(-7, 1, 2.6), (-3, 2, 2)], "rosata", b=2.4), s.p([(12, 10), (12, 5), (-2, 11), (-3, 13)], "argento", b=1.2), s.d(-3, 11, ROSSO, 2, 2)
    with ic.cosa(ombra=False) as s:           # la parete, col buco
        buco = s.M_r(-10, -15, 20, 29, 8)
        tutto = s.M_e(0, 0, 19.4)
        s.metti(tutto & ~s.M_r(-13, -18, 26, 35, 10), "salvia", 3, t=0.2), s.metti(tutto & s.M_r(-13, -18, 26, 35, 10) & ~buco, "bianco", 1.4, t=1.4)
        tenda = buco & (s.V < -6)
        s.metti(tenda, "sabbia", 1, t=0.6)
        for y in (-13, -10.6):
            s.metti(tenda & (np.floor(s.V) == math.floor(y)), MAT["sabbia"][2], s=0)
        s.r(-3, -7.4, 6, 2, "argento", b=1)
    with ic.cosa(-13, 12) as s:               # il poggiatesta, col suo centrino, e la cintura
        s.r(-7, -4, 13, 16, "rosso", b=3, rad=3), s.p([(-5, -4), (4, -4), (4, 2), (-5, 2)], "bianco", b=1, t=1.4)
    with ic.cosa(13, 14) as s:
        s.r(-6, -2.4, 12, 6, "carta", b=1, t=0.4), s.t(0.6, 0.6, "1A", c(LUCI, 2))


def collina_dozzina(ic):
    """Dodici barili accatastati, visti dal fondo, uno più pulito dell'altro; dietro, il sole di un giorno solo."""
    with ic.cosa(0, -5, ombra=False) as s:
        for i in range(9):
            s.l(*giro(0, 0, 11, 180 + i * 22.5), *giro(0, 0, 15, 180 + i * 22.5), 2, "giallo")
        s.e(0, 0, 9, mat="giallo", b=6, t=0.6)
    M = ("turchese", "blu", "rosso", "blu", "turchese", "blu", "turchese", "blu", "turchese", "giallo", "turchese", "blu")
    n = 0
    for y, k in ((15, 5), (7.4, 4), (-0.2, 3)):
        for i in range(k):
            with ic.cosa((i - (k - 1) / 2) * 8.8, y) as s:
                s.e(0, 0, 4.2, mat=M[n], b=1.4, t=0.8), s.e(0, 0, 2.8, mat=MAT[M[n]][2], s=0), s.d(0, 0.6, "argento", 2, 1), s.d(-2, -1.4, MAT[M[n]][6], 1, 1)
            n += 1
    luccica(ic, 13, -5, 2), luccica(ic, -13, -2, 1)


def collina_lanterna(ic):
    """La lanterna è spenta: quelle che si accendono sono lucciole."""
    ora_blu(ic, "tramonto", y=13, citta=False, torri=((-13, 8),))
    colle(ic, [(-26, 17), (-10, 15), (10, 15), (26, 17)], ciuffi=((-12, 16), (12, 16)))
    with ic.cosa(0, 17) as s:
        lanterna(s, 0, 0, 1.6, luce=False, vetro="notte")
        s.l(-4, -14, -1, -9, 1, c(MARE, 10), s=0), s.l(-2, -15, 0, -12, 1, c(MARE, 10), s=0)
    for x, y, a in ((-13, -4, 20), (13, -7, -30), (14, 8, 24)):
        ic.alone(x, y + 1, 7, 2)
        with ic.cosa(x, y, 1.2, rot=a) as s:
            for v in (-1, 1):
                s.e(v * 2.6, -2.4, 2, 1.3, "nuvola", b=1, t=2)
            s.r(-1.2, -3.4, 2.4, 3.4, "nero", b=0.6, t=1.4), s.e(0, 1.6, 2.2, 2.6, c(VERDE, 13)), s.d(-1, 0.6, BIANCO, 2, 2)
    for x, y in ((-9, -9), (-15, 3), (8, -13), (17, 1), (-14, 11), (9, 0)):
        ic.pixel(x, y, c(VERDE, 13)), ic.pixel(x + 1, y, c(VERDE, 10)), ic.pixel(x, y + 1, c(VERDE, 10))


def collina_scorciatoia(ic):
    """Giù dal ciglio a piombo: il cartello lo diceva, che il porto era di là."""
    ora_blu(ic, "blu", y=6, torri=())
    with ic.cosa(ombra=False, filo=False, dentro=ic.dentro) as s:
        s.r(-24, 9, 48, 20, c(MARE, 4), s=0)
        for x, y, q in ((14, 11, AMBRA), (6, 13, CREMA), (15, 15, AMBRA), (9, 18, CORALLO)):
            s.r(x, y, 4, 1, q, s=0)
    with ic.cosa(2, 17, 0.9) as s:            # la nave in porto
        s.p([(-9, 0), (10, 0), (8, 6), (-7, 6)], "rosso", b=1.6), s.r(-9, -0.6, 19, 1.4, "bianco", b=0.6, t=1), s.r(-6, -5, 8, 5, "bianco", b=1, t=1), s.r(3, -7, 3.4, 7, "nero", b=1, t=1), s.r(3, -6, 3.4, 1.4, ROSSO, s=0)
        for x in (-5, -2, 1):
            s.d(x, -3, NERO)
    with ic.cosa(dentro=ic.dentro) as s:      # il ciglio
        s.p([(-26, -1), (-10, -1), (-8, 3), (-12, 8), (-9, 13), (-12, 18), (-10, 26), (-26, 26)], "cuoio", b=2.4, t=-0.6), s.p([(-26, -2), (-9, -2), (-9, 0.4), (-26, 0.4)], c(ASFALTO, 7), s=0)
        for x, y in ((-17, 6), (-14, 13), (-18, 12)):
            s.l(x, y, x + 3, y + 2, 1, MAT["cuoio"][1], s=0)
    with ic.cosa(-9, -13) as s:
        s.r(-4, 2, 2, 10, "legno", b=1), s.p([(-10, -4.4), (9, -4.4), (13, 0), (9, 4.4), (-10, 4.4)], "bosco", b=1.2, t=0.8), s.t(0, 0.2, "PORTO", BIANCO)
    with ic.cosa(ombra=False) as s:
        for x, y, u, v in ((8, -15, 6, -18), (13, -13, 12, -17), (17, -9, 17, -13)):
            s.l(x, y, u, v, 1.2, AVORIO)
    with ic.cosa(7, 1, 0.66, rot=56) as s:
        volante(s, "giallo")


def collina_ammortizzatori(ic):
    """Il manifesto inchiodato: cercasi, con il ritratto."""
    with ic.cosa(0, 0) as s:
        s.p([(-17, -19), (17, -19), (17, 11), (11, 18), (-17, 18)], "carta", b=1.6, t=0.4), s.p([(17, 11), (11, 18), (11, 11)], "carta", b=1, t=-1.6)
        s.r(-13, -5, 23, 21, "sabbia", b=1, t=-0.6), scritta(s, 0, -10.5, "CERCASI", c(LUCI, 2)), s.r(-14, -7, 28, 1, c(LUCI, 2), s=0)
    with ic.cosa(-1.6, 5.6, 0.86, rot=38) as s:            # lo stelo, la molla, i due occhielli
        s.r(-1.4, -9, 3, 9, "argento", b=1), s.r(-2.6, 1, 5.4, 8, "blu", b=1.6, t=1)
        for i in range(4):
            s.l(-5, -4.6 + i * 3.4, 5, -6.8 + i * 3.4, 2, "rosso", b=0.9, t=0.8)
        s.r(-5.4, -9.4, 10.8, 2, "acciaio", b=1, t=1), s.r(-5, 7.4, 10, 2, "acciaio", b=1, t=1)
        for y in (-12, 12):
            s.e(0, y, 2.8, mat="argento", b=1.4), s.d(-0.5, y - 0.5, NERO)
    for x in (-14.5, 14.5):
        with ic.cosa(x, -16) as s:
            s.e(0, 0, 1.7, mat="argento", b=1.2)


def collina_ala(ic):
    """La Daytona che se ne va in su, e il foglio di montaggio che era meglio leggere per il verso giusto."""
    ora_blu(ic, "tramonto", y=14, torri=((-15, 6),))
    with ic.cosa(ombra=False) as s:           # la spinta, dalla parte sbagliata
        for x, y in ((-14, 17), (-5, 20)):
            s.p([(x - 1.4, y), (x - 1.4, y - 5), (x - 4, y - 5), (x, y - 10), (x + 4, y - 5), (x + 1.4, y - 5), (x + 1.4, y)], "verde", b=1, t=1.4)
    with ic.cosa(3, 3, 0.86, rot=-20) as s:
        daytona(s, "rosso")
        s.togli((s.V < -11) & (s.U < -13)), s.p([(-20, -10), (-20, -19), (-17.6, -19), (-15.4, -10)], "bianco", b=1.4, t=1)
        s.p([(-25, -24), (-23, -20.6), (-14, -20.6), (-11, -25), (-13, -17.6), (-24, -17.6)], "bianco", b=1.4, t=2)          # le alette in su
    with ic.cosa(11, 12, rot=6) as s:         # il foglio: l'ala, la freccia, «SU» a testa in giù
        s.r(-8, -8, 16, 17, "carta", b=1, t=0.4), s.r(-5.4, 3, 11, 2, "nero", b=0.6, t=1), s.l(-4, 3, -4, -1, 1, NERO, s=0), s.l(4, 3, 4, -1, 1, NERO, s=0)
        s.p([(-0.8, -1), (0.8, -1), (0.8, 0), (2.6, 0), (0, 2.6), (-2.6, 0), (-0.8, 0)], ROSSO, s=0)
    with ic.cosa(11, 7, ombra=False, filo=False) as s:
        s.mappa(-3, -2, "###.##./#.#...#/#.#..#./#.#.#../#.#..##", {"#": c(LUCI, 2)})

DISEGNI = tuple(n for n in dict(globals()) if n.startswith("collina_"))
