#!/usr/bin/env python3
"""Fondali e tessiture del Passo: il cielo con i monti, la valle che si vede affacciandosi, il suolo dei pendii e il parapetto di pietra.

  python3 tools/stile/passo_sfondo.py                                  rifà data/sprite/passo_{cielo,valle,sottobosco,ghiaione,parapetto}.png
  python3 tools/stile/passo_sfondo.py --prova file.png [gradi] [riga]  una veduta di 960 × 400: gradi dal sole verso destra, riga dell'orizzonte
  python3 tools/stile/passo_sfondo.py --giro cartella [riga]           dodici vedute, una ogni 30 gradi
  python3 tools/stile/passo_sfondo.py --tessiture file.png             le tessiture ripetute 3 × 3 e il parapetto a tutte le misure

Cielo e valle sono un quadro solo, tagliato all'orizzonte: così si continuano per forza. Verso il sole la valle aperta e la città, alle spalle la montagna e la luna.
Le misure in larghezza sono in gradi dal sole, quelle in altezza in righe sopra (+) o sotto (-) l'orizzonte.
"""
import sys
from math import pi, sin

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.spatial import cKDTree

from paesaggio import ALTO, ASFALTO, CIELO, CIPRESSO, CROMO, LARGO, LUCI, NEUTRO, NUVOLE, PAGLIA, PAL, SOLE, TERRA, USCITA, VERDE, VETRO, aria, c, gradini

GIU = 220                                # le righe sotto l'orizzonte
TUTTO = ALTO + GIU
GRADO = LARGO / 360                      # pixel per grado
COL = np.arange(LARGO)
G = (COL - SOLE) / GRADO                 # quanti gradi dal sole, colonna per colonna
YY, XX = np.mgrid[0:TUTTO, 0:LARGO]
SCACCO = (XX + YY) % 2 == 0


# ------------------------------------------------------------------------------------------------------------------------- gli attrezzi, tutti chiusi ad anello

def morbido(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def lontano(da, a):
    """0 verso il sole, 1 alle spalle: il passaggio sta fra `da` e `a` gradi."""
    return morbido((np.abs(G) - da) / (a - da))


def valore(x, y, px, py, seme, giro=LARGO):
    """Rumore liscio nel punto (x, y), con passo px e py: in larghezza si richiude."""
    n = max(2, round(giro / px))
    g = np.random.default_rng(seme).random((257, n))
    if x is XX and y is YY:                                   # tutto il quadro: basta una riga e una colonna
        i, j = (COL * n / giro).astype(int), np.arange(TUTTO) / py + 40
        fu, j, fv = morbido(COL * n / giro - i), j.astype(int), morbido(j - j.astype(int))[:, None]
        riga = g[:, i % n] * (1 - fu) + g[:, (i + 1) % n] * fu
        return riga[j % 257] * (1 - fv) + riga[(j + 1) % 257] * fv
    u, v = np.asarray(x) * n / giro, np.asarray(y) / py + 40
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = morbido(u - i), morbido(v - j)
    i0, i1, j0, j1 = i % n, (i + 1) % n, j % 257, (j + 1) % 257
    return (g[j0, i0] * (1 - fu) + g[j0, i1] * fu) * (1 - fv) + (g[j1, i0] * (1 - fu) + g[j1, i1] * fu) * fv


def filo(punti, aguzzo, seme, passo=150):
    """Il profilo di una cresta da pochi punti (gradi, righe sull'orizzonte), con le asperità; aguzzo: quante righe. Restituisce la riga del quadro."""
    g, h = zip(*sorted(punti))
    base = np.interp(G, g, h, period=360)
    for i, k in enumerate((1.0, 0.5, 0.25, 0.12)):
        n = valore(COL, 0, passo / 2.3 ** i, 1, seme + i)
        base = base + aguzzo * k * ((1 - np.abs(2 * n - 1)) - 0.5)
    return ALTO - base


def costoni(f, scala, seme, y1=TUTTO):
    """La luce sui costoni che scendono dal filo f: positiva dove guardano il sole, negativa dove sono in ombra. Si calcola solo fra il filo e la riga y1."""
    y0 = max(0, int(f.min()) - 2)
    xx, yy = XX[y0:y1], YY[y0:y1]
    d = yy - f[None, :]
    piega = (valore(xx, d, scala * 2.2, scala * 1.6, seme) - 0.5) * scala * 1.5
    def forma(x):
        a = valore(x + piega, d, scala * 1.6, scala * 3.4, seme + 1)
        b = valore(x + piega * 1.4, d, scala * 0.62, scala * 1.5, seme + 2)
        return (1 - np.abs(2 * a - 1)) * scala * 1.6 + (1 - np.abs(2 * b - 1)) * scala * 0.45
    k = max(1, scala / 14)
    pend = (forma(xx + k) - forma(xx - k)) / (2 * k)
    # da che parte arriva la luce: da sinistra a destra del sole, da destra a sinistra.
    # Alle spalle è di fronte, ma un poco di traverso si tiene sempre: senza, il rilievo sparisce
    lato = -np.sin(np.radians(G))
    lato = np.where(np.abs(G) < 90, lato, np.maximum(np.abs(lato), 0.55) * np.where((G < 0) & (G > -172), 1, -1))
    fuori = np.zeros((TUTTO, LARGO))
    fuori[y0:y1] = -pend * lato[None, :] / 1.1
    return fuori


def scaglie(f, largo, alto, seme, y1):
    """La roccia a piani: dice a ogni punto qual è il centro della sua scaglia, dove poi si legge la luce, e segna le fessure. Le scaglie pendono come il versante."""
    r = np.random.default_rng(seme)
    y0 = max(0, int(f.min()) - 2)
    lisce = np.convolve(np.concatenate([f[-40:], f, f[:40]]), np.ones(81) / 81, "valid")
    pende = np.clip((np.roll(lisce, -8) - np.roll(lisce, 8)) / 16 * 1.6, -0.9, 0.9)       # verso dove scende il versante
    n = int(LARGO * (y1 - y0) / (largo * alto) * 1.15)
    sx, sy = r.integers(0, LARGO, n), r.integers(y0, y1, n)
    def spazio(x, y):
        d = y - f[x % LARGO]
        return np.stack([((x - pende[x % LARGO] * d * 0.75) / largo).ravel(), (d / alto).ravel()], 1)
    albero = cKDTree(spazio(np.concatenate([sx - LARGO, sx, sx + LARGO]), np.tile(sy, 3)))
    serve = (YY >= f[None, :] - 2) & (YY >= y0) & (YY < y1)   # il cielo sopra il filo non si cerca: metà del tempo
    dd, chi = albero.query(spazio(XX[serve], YY[serve]), k=2)
    centri, orlo = np.zeros((TUTTO, LARGO), int), np.zeros((TUTTO, LARGO), bool)
    centri[serve] = np.tile(sy * LARGO + sx, 3)[chi[:, 0]]
    orlo[serve] = (dd[:, 1] - dd[:, 0]) * largo < 0.9
    return centri, orlo


def a_piani(campo, f, scala, seme, y1, caso=0.8):
    """Un campo di luce letto a scaglie, grandi e dentro le grandi altre piccole: ogni piano ha un tono solo. Restituisce il campo e le fessure fra un piano chiaro e uno scuro."""
    g, orlo = scaglie(f, scala * 0.75, scala * 1.7, seme, y1)
    q, _ = scaglie(f, scala * 0.30, scala * 0.62, seme + 1, y1)
    c1 = np.random.default_rng(seme + 2).random(TUTTO * LARGO)
    z = campo.ravel()
    v = 0.62 * z[g] + 0.38 * z[q] + caso * (0.6 * (c1[g] - 0.5) + 0.55 * (c1[q] - 0.5))
    sotto = z[g] + caso * 0.6 * (c1[g] - 0.5)
    return v, orlo & (np.roll(sotto, 1, 1) - np.roll(sotto, -1, 1) > 0.9)


def netta(z):
    """Toglie i punti soli: chi non ha un vicino uguale prende il colore di chi gli sta accanto."""
    su, giu, sx, dx = np.roll(z, 1, 0), np.roll(z, -1, 0), np.roll(z, 1, 1), np.roll(z, -1, 1)
    solo = (z != su) & (z != giu) & (z != sx) & (z != dx)
    return np.where(solo & (sx == dx), sx, np.where(solo & (su == giu), su, np.where(solo, sx, z)))


def tinte(elenco, t):
    """Dai gradini ai colori: elenco di (rampa, tono), t è l'indice con la scacchiera sul confine."""
    tav = np.array([c(*q) for q in elenco], np.uint8)
    return tav[np.clip(gradini(np.clip(t, 0, 15), 1, 0.10), 0, len(tav) - 1)]


def monte(a, f, elenco, scala, seme, base=1.0, forza=2.6, dove=None):
    """Una catena: campiture a scaglie, in luce verso il sole e in ombra dall'altra parte, sempre più quiete verso il piede. elenco va dal tono più scuro al più chiaro."""
    y1 = ALTO + 12
    d = YY - f[None, :]
    campo = base + forza * np.clip(costoni(f, scala, seme, y1), -0.45, 0.7) * np.clip(1.2 - d / (scala * 4.5), 0.15, 1)
    t, _ = a_piani(campo, f, scala, seme + 3, y1, 0.5)
    tav = np.array([c(*q) for q in elenco], np.uint8)
    z = netta(tav[np.clip(np.round(t), 0, len(tav) - 1).astype(int)])
    m = (d >= 0) & (YY < y1)
    if dove is not None:
        m &= dove[None, :]
    a[m] = z[m]


def sfrangia(v, soglia, margine=0.04, lungo=9):
    """Una striscia piena con la scacchiera solo alle punte, mai da sola."""
    pieno = v > soglia
    return pieno | ((v > soglia - margine) & SCACCO & maximum_filter1d(pieno, 2 * lungo + 1, axis=1, mode="wrap"))


def foschia(a, dove, mezza, soglia, toni, seme, lunga=230, spessa=4.5, forza=None):
    """Strisce piatte di foschia attorno alla riga `dove` (una per colonna): bordo a scacchiera, cuore più chiaro."""
    q = 1 - np.abs((YY - dove[None, :]) / mezza) ** 2
    v = valore(XX, YY, lunga, spessa, seme) * 0.72 + valore(XX, YY, lunga / 3.7, spessa * 0.8, seme + 1) * 0.28
    v = v * np.clip(q, 0, 1) ** 0.5
    if forza is not None:
        v = v * forza[None, :]
    a[sfrangia(v, soglia)] = c(*toni[0])
    if len(toni) > 1:
        a[sfrangia(v, soglia + 0.13)] = c(*toni[1])


def ristagno(a, f, livello, spessa, toni, seme, lunga=260):
    """La foschia ferma in fondo a una valle, davanti al versante f: piana in cima a una quota sola, a strisce rade in alto e piene in basso."""
    v = valore(XX, YY, lunga, 3.6, seme) * 0.7 + valore(XX, YY, lunga / 3.3, 2.7, seme + 1) * 0.3
    q = (YY - (ALTO - livello)[None, :]) / spessa + (v - 0.5) * 1.9
    m = YY >= f[None, :] + 2
    for i, t in enumerate(toni):
        a[m & sfrangia(q, 0.12 + 0.42 * i, 0.09)] = c(*t)


def abete(h, seme):
    """Un abete alto h righe: 0 niente, 1 ombra, 2 mezzo, 3 luce. La luce sta a destra, i palchi scendono a gradini."""
    r = np.random.default_rng(seme)
    mezza = max(1.0, h * (0.20 + 0.09 * r.random()))
    w = int(mezza) * 2 + 3
    a, x0 = np.zeros((h, w), np.uint8), w // 2
    palchi = max(2, round(h / 5.4))
    for i in range(h):
        q = (i + 0.6) / h
        k = q * palchi
        l = mezza * (int(k) + 0.30 + 0.85 * (k % 1)) / palchi
        l0, l1 = l + 0.5 * r.random(), l + 0.5 * r.random()
        for x in range(w):
            u = x - x0
            if -l0 <= u <= l1:
                a[i, x] = 1 if u < -0.10 * l - 0.3 * (k % 1) * l * (h > 11) or (k % 1 < 0.2 and u < 0.2 * l and h > 11) else 3 if u > 0.30 * l and k % 1 > 0.40 else 2
    a[0, :], a[0, x0] = 0, 2
    return a


def bosco(a, f, fondo, alto, serie, seme, fitto=1.0, luce=None, dove=None, orlo=None, piede=None, folto=None):
    """Un versante coperto di abeti dal filo f in giù fino alla riga `fondo`. serie: tinte (ombra, mezzo, luce) dalla più scura alla più chiara;
    luce sceglie la tinta; piede: (campo, serie della valle, serie di mezzo), la prima dove il campo è sopra zero, l'altra lì attorno; orlo: il colore del controluce."""
    r = np.random.default_rng(seme)
    m = (YY >= f[None, :] + alto * 0.35) & (YY <= fondo)
    if dove is not None:
        m &= dove[None, :]
    if folto is not None:
        m &= folto > 0.95
    a[m] = c(*serie[0][0])
    M = 48
    b = np.concatenate([a[:, -M:], a, a[:, :M]], 1)
    stampi = [[abete(max(3, round(alto * k)), 100 + 7 * i + j) for j in range(5)] for i, k in enumerate((0.7, 0.85, 1.0, 1.15, 1.35))]
    alberi = []
    passo_y = max(1.6, alto * 0.42)
    ymin = f.min()
    righe = int((fondo + alto - ymin) / passo_y) + 1
    for j in range(righe):
        n = int(LARGO / (alto * 0.40) * fitto)
        xs = ((np.arange(n) + r.random(n) * 0.9 + 0.5 * (j % 2)) * LARGO / n).astype(int) % LARGO
        ys = f[xs] + (j + 0.7 * r.random(n)) * passo_y
        ok = ys < fondo + alto
        if dove is not None:
            ok &= dove[xs]
        if folto is not None:                                 # quanto è fitto, punto per punto
            ok &= r.random(n) < folto[np.clip(ys, 0, TUTTO - 1).astype(int), xs]
        s, v = r.random(n), r.integers(0, 5, n)
        alberi += [(ys[i], xs[i], s[i], v[i], j == 0) for i in np.nonzero(ok)[0]]
    alberi.sort(key=lambda q: q[0])
    chiaro = luce if luce is not None else np.zeros((TUTTO, LARGO))
    for y, x, s, v, primo in alberi:
        q = stampi[min(4, int(s * 5))][v]
        h, w = q.shape
        y1 = int(y) + round(alto * 0.45)
        y0 = y1 - h
        if y0 < 0 or y0 >= TUTTO:
            continue
        i = chiaro[min(TUTTO - 1, max(0, int(y))), x] + (s * 7 % 1 - 0.5) * 0.9
        ser = serie
        if piede is not None:
            q_ = piede[0][min(TUTTO - 1, max(0, int(y))), x] - 0.12 * ((s * 13) % 1 - 0.5)
            ser = piede[1] if q_ > 0 else piede[2] if len(piede) > 2 and q_ > -0.38 else serie
        o, me, lu = ser[max(0, min(len(ser) - 1, round(i)))]
        X = x + M - w // 2
        z = b[y0 : min(TUTTO, y1), X : X + w]
        q = q[: z.shape[0]]
        z[q == 1], z[q == 2], z[q == 3] = c(*o), c(*me), c(*lu)
        if orlo is not None and primo and abs(G[x]) < orlo[1] and h > 4:       # controluce: il fianco verso il sole si accende
            verso = -1 if G[x] > 0 else 1
            for i in range(1, h - 1, 1):
                if i < z.shape[0] and i < h * 0.75:
                    n = np.nonzero(q[i])[0]
                    if len(n):
                        z[i, n[-1] if verso > 0 else n[0]] = c(*orlo[0])
    a[:] = b[:, M:-M]


def segna(a, x, y, col, w=1, h=1):
    y, x = int(round(y)), int(round(x))
    if 0 <= y < TUTTO:
        a[y : y + h, np.arange(x, x + w) % LARGO] = col


def tratto(a, x0, y0, x1, y1, col, s=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    for i in range(n + 1):
        segna(a, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, col, s)


def gx(gradi):
    return SOLE + gradi * GRADO


# ------------------------------------------------------------------------------------------------------------------------- il cielo

SERA = np.array([c(VETRO, 2), c(VETRO, 3), c(VETRO, 4), c(VETRO, 5)] + [c(CIELO, i) for i in range(16)], np.uint8)       # sotto il primo viola del tramonto ci sono i blu


def volta():
    """Il cielo della Litoranea, che alle spalle del sole è già notte: stesse nuvole, altre bande, più stelle."""
    a, _ = aria()
    f = lontano(48, 128)
    q = ((np.arange(ALTO) + 0.5) / ALTO)[:, None]
    vicino = 0.6 + 13.6 * q ** 1.25 - 2.8 * np.clip(np.abs(G) / 180 * 1.5 - 0.15, 0, 1)[None, :] * q
    notte = -3.4 + 7.6 * q ** 1.7
    t = np.clip(vicino * (1 - f) + notte * f, -4, 14) + 4
    b = np.floor(t)
    r, yy, xx = t - b, YY[:ALTO], XX[:ALTO]
    t = b + np.where(r > 0.86, (xx + yy) % 2 == 0, np.where(r > 0.72, xx % 4 == (yy % 2) * 2, 0))
    z = SERA[np.clip(t, 0, 19).astype(int)]
    rampa, tono = a // 16, a % 16
    nuv = rampa == NUVOLE
    fianchi = np.roll(nuv, 1, 1) | np.roll(nuv, -1, 1)
    scende = np.floor(4.2 * f[None, :] + valore(0, np.arange(ALTO), 1, 1, 9)[:, None] * 1.4 - 0.2).astype(int)
    a = np.where((rampa == CIELO) & (f[None, :] > 0), z, np.where(nuv & fianchi, NUVOLE * 16 + np.maximum(tono.astype(int) - scende, 1), a)).astype(np.uint8)
    s = np.random.default_rng(5)
    for _ in range(620):                                     # stelle in più dalla parte della notte, fino a sopra le creste
        x, y = int(s.integers(LARGO)), int(235 * s.random() ** 1.25)
        if f[x] > 0.35 + 0.5 * s.random() and rampa[y, x] == CIELO:
            a[y, x] = c(CROMO, 8 + 5 * s.random())
            if s.random() < 0.08:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= y + dy < ALTO:
                        a[y + dy, (x + dx) % LARGO] = c(VETRO, 8)
                a[y, x] = c(CROMO, 14)
    return a


def luna(a, X, Y, R):
    """Come quella della pista, con i mari e i crateri: sorge dalla sella fra due monti."""
    d2 = (XX - X) ** 2 + (YY - Y) ** 2
    a[(d2 < (R + 6) ** 2) & SCACCO] = c(NUVOLE, 5),
    a[d2 < R * R] = c(NUVOLE, 14)
    a[(d2 < R * R) & ((XX - X + 9) ** 2 + (YY - Y - 7) ** 2 > (R - 2) ** 2)] = c(NUVOLE, 12)
    onda = (valore(XX, YY, 9, 9, 71) - 0.5) * 0.75
    mari = ((-17, -15, 12, 0.95), (-4, -23, 8, 1.3), (10, -17, 8, 1.05), (19, -3, 7, 0.95), (-13, 1, 8, 1.1), (14, 8, 9, 1.4), (-26, 12, 6, 1.0), (-3, 20, 8, 1.7))
    m = np.zeros(a.shape, bool)
    for dx, dy, q, s in mari:                                 # i mari si toccano, come quelli veri
        m |= ((XX - X - dx) ** 2 + ((YY - Y - dy) * s) ** 2) / (q * q) < 1 + onda * 1.6
    m &= d2 < (R - 2) ** 2
    a[m] = c(NUVOLE, 12),
    dentro = m & np.roll(m, 3, 1) & np.roll(m, 3, 0) & np.roll(m, -2, 1) & np.roll(m, -2, 0)
    a[dentro & ((onda < -0.02) | (SCACCO & (onda < 0.05)))] = c(NUVOLE, 11)
    for dx, dy, q in ((-34, -4, 3), (26, -20, 3), (3, 34, 4), (-20, 29, 3), (30, 14, 4), (0, -5, 3)):         # i crateri: ombra dentro a sinistra, orlo in luce a destra
        k = (XX - X - dx) ** 2 + ((YY - Y - dy) * 1.2) ** 2
        a[(k < (q + 1) ** 2) & (XX - X - dx + YY - Y - dy > 1)] = c(NUVOLE, 15)
        a[(k < q * q) & (XX - X - dx + YY - Y - dy < 1)] = c(NUVOLE, 12)
    for i, (dx, lun) in enumerate(((-66, 74), (-30, 92), (4, 58))):                                          # strisce di nuvola davanti
        segna(a, X + dx, Y + 11 + i * 9, c(NUVOLE, 5), lun, 1), segna(a, X + dx + 14, Y + 12 + i * 9, c(NUVOLE, 4), lun, 1)


# ------------------------------------------------------------------------------------------------------------------------- la città e la piana

FUOCO, OCCHIO = LARGO / (2 * pi), 620.0  # pixel per radiante e quanti metri sopra la piana


def spezzata(punti, n=60):
    """Una curva morbida per i punti dati, come elenco di (x, y)."""
    p = np.array(punti, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    fuori = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        a, b, cc, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        fuori.append(0.5 * (2 * b + (cc - a) * t + (2 * a - 5 * b + 4 * cc - d) * t * t + (3 * b - a - 3 * cc + d) * t ** 3))
    return np.vstack(fuori)


PIANA = np.array([c(CIELO, 1), c(CIELO, 2), c(CIELO, 3), c(CIELO, 4), c(NUVOLE, 5), c(NUVOLE, 6), c(NUVOLE, 7), c(NUVOLE, 8), c(CIELO, 8), c(CIELO, 9), c(CIELO, 10), c(CIELO, 11)], np.uint8)


def piana(a):
    """Campi, strade e lampioni sotto la foschia della sera, dall'orizzonte alle prime colline."""
    k = np.maximum(YY - ALTO, 0) + 0.5
    m = (YY >= ALTO) & (np.abs(G)[None, :] < 112)
    lato = np.abs(G)[None, :]
    t = 8.6 * np.exp(-k / 62) + 0.6 - 3.2 * morbido(lato / 75) * np.exp(-k / 120)
    # i campi: quadrati di un miglio, divisi a strisce, visti di sbieco
    d = FUOCO * OCCHIO / k
    az = np.radians(G)[None, :]
    X, Y = d * np.sin(az), d * np.cos(az)
    u, v = X * 0.94 + Y * 0.34 + 740, -X * 0.34 + Y * 0.94 + 300
    caso = np.random.default_rng(8).random((512, 512))
    def campi(lato_m):
        i, j = np.floor(u / lato_m).astype(int), np.floor(v / lato_m).astype(int)
        taglio = caso[i % 512, j % 512]
        i2 = np.where(taglio < 0.35, np.floor(u / lato_m * 3), np.where(taglio < 0.6, np.floor(u / lato_m * 2), i)).astype(int)
        j2 = np.where((taglio > 0.3) & (taglio < 0.8), np.floor(v / lato_m * 2), j).astype(int)
        return caso[(i2 * 7 + 13) % 512, (j2 * 5 + 101) % 512]
    s = np.where(k > 36, campi(1600), np.where(k > 18, campi(4800), valore(XX, YY, 130, 1.6, 31)))
    var = np.where(s < 0.16, -1.5, np.where(s < 0.40, -0.7, np.where(s < 0.72, 0, np.where(s < 0.9, 0.8, 1.5))))
    z = PIANA[np.clip(gradini(np.clip(t + var, 0, 15), 1, 0.06), 0, 11)]
    oro = (s > 0.90) & (k > 24)                              # stoppie che prendono l'ultima luce
    z = np.where(oro, np.where(k > 60, c(PAGLIA, 4), c(PAGLIA, 6)), z)
    frutteto = (s < 0.09) & (k > 30)
    fila = (XX + YY // 3 * 3) % 6                             # filari: ogni albero due righe, scuro, con la cima accesa
    z = np.where(frutteto, np.where((YY % 3 == 2) | (fila > 3), c(CIELO, 2), np.where((YY % 3 == 0) & (fila > 0) & (fila < 3), c(CIELO, 4), c(CIELO, 0))), z)
    a[m] = z[m]
    return d, u, v


def lago(a):
    """Il lago sotto il sole, con la scia, e il fiume che ne esce e viene avanti."""
    r = np.random.default_rng(40)
    cx, cy = SOLE + 40, ALTO + 32
    X, Y = XX - cx, YY - cy
    su = 11 * (0.55 + 0.75 * valore(COL, 0, 70, 1, 41) + 0.25 * (valore(COL, 0, 17, 1, 43) - 0.5))
    giu = 15 * (0.45 + 0.80 * valore(COL, 0, 85, 1, 42) + 0.30 * (valore(COL, 0, 21, 1, 44) - 0.5))
    k = np.sqrt(np.clip(1 - (np.abs(COL - cx) / np.where(COL < cx, 225, 285)) ** 2.4, 0, 1))
    acqua = (Y > -(su * k)[None, :]) & (Y < (giu * k)[None, :]) & (k > 0.15)[None, :]
    acqua &= ~((X > 128) & (np.abs(Y + 1 - 0.012 * (X - 128)) < (0.6 + 0.022 * (X - 128)) * (0.6 + 0.8 * valore(COL, 0, 19, 1, 45)[None, :])))      # la lingua di terra a destra
    lontana = np.abs(XX - SOLE) + 90 * (valore(XX, YY, 60, 1.5, 46) - 0.5)
    a[acqua] = (CIELO * 16 + np.where(lontana < 95, 12, np.where(lontana < 190, 11, np.where(lontana < 260, 10, 9))))[acqua]
    riflesso = acqua & (Y < (3.2 * valore(COL, 0, 34, 1, 47) + 1.5 - su * k)[None, :])
    a[riflesso] = c(CIELO, 7)                                 # le catene riflesse sotto la riva lontana
    a[~acqua & np.roll(acqua, -1, 0)] = c(CIELO, 3)
    a[~acqua & np.roll(acqua, 1, 0)] = c(CIELO, 2)
    for x, y, w in ((-122, -1, 26), (-96, 2, 12), (212, -2, 18)):                              # isolotti con gli alberi, e il loro riflesso
        for i in range(w):
            h = int((2 + 5 * valore(i + x + 400, 0, 5, 1, 48)) * (1 - (2 * i / w - 1) ** 2) ** 0.5) + 1
            segna(a, cx + x + i, cy + y - h, c(CIELO, 1), 1, h), segna(a, cx + x + i, cy + y, c(CIELO, 5), 1, max(1, h // 2))
    # il fiume
    p = spezzata([(SOLE - 150, ALTO + 40), (SOLE - 210, ALTO + 48), (SOLE - 120, ALTO + 55), (SOLE - 30, ALTO + 61), (SOLE - 110, ALTO + 70),
                  (SOLE - 260, ALTO + 79), (SOLE - 200, ALTO + 92), (SOLE - 60, ALTO + 104), (SOLE - 90, ALTO + 124)], 120)
    for x, y in p:
        k = (y - ALTO) / 40
        w = int(2 + 5 * k * k)
        segna(a, x - w / 2 - 1, y - 0.6 * k, c(CIELO, 2), w + 2, max(1, round(1.5 * k)))
    for x, y in p:
        k = (y - ALTO) / 40
        w = int(2 + 5 * k * k)
        segna(a, x - w / 2, y - 0.6 * k + (0 if k < 1.4 else 1), c(CIELO, 11 if abs(x - SOLE) < 150 else 9), w, max(1, round(1.2 * k) - (0 if k < 1.4 else 1)))
    # la scia del sole: trattini, larghi in basso
    for y in range(cy - 13, cy + 15):
        w = 40 + (y - cy + 13) * 1.6
        for _ in range(5):
            l = int(r.integers(8, 34))
            x = int(SOLE + (r.random() - 0.5) * (w * 2 - l) - l / 2)
            xs = np.arange(x, x + l) % LARGO
            ok = acqua[y, xs]
            a[y, xs[ok]] = c(PAGLIA, 15 if abs(x + l / 2 - SOLE) < w * 0.5 else 13)
    return acqua


def torre(a, x, y, w, h, tono, luci, r, sole):
    """Un palazzo: campitura, spigolo in luce verso il sole, finestre a gruppi."""
    xs = np.arange(int(x), int(x) + w) % LARGO
    y, y0 = int(y), int(y) - h
    a[y0:y, xs] = c(CIELO, tono)
    if w > 8:
        a[y0:y, xs[: w // 3] if sole > 0 else xs[-(w // 3) :]] = c(CIELO, max(0, tono - 1))
    a[y0:y, xs[-1:] if sole > 0 else xs[:1]] = c(NUVOLE, 6 if tono < 4 else 7)
    a[y0, xs[w // 3 :] if sole > 0 else xs[: w - w // 3]] = c(NUVOLE, 6 if tono < 4 else 7)
    for yv in range(y0 + 3, y - 2, 3):
        acceso = r.random() < 0.7
        for xv in range(2, w - 2, 3):
            if acceso and r.random() < luci:
                segna(a, x + xv, yv, c(LUCI, 9 if r.random() < 0.7 else 14), 2, 1)


def grattacielo(a, x, y, h, foggia, tono, r, sole):
    """I palazzi che si riconoscono: 0 municipio a gradoni con la cuspide, 1 torre tonda a dischi, 2 guglia, 3 lastra con l'antenna, 4 gemelle."""
    if foggia == 0:
        for w, k in ((25, 0.42), (17, 0.66), (11, 0.86)):
            torre(a, x - w // 2, y, w, int(h * k), tono, 0.4, r, sole)
        for i in range(int(h * 0.14) + 1):
            l = max(0, 4 - i * 5 // max(1, int(h * 0.14)))
            segna(a, x - l, y - int(h * 0.86) - i, c(CIELO, tono + (i % 3 == 0)), 2 * l + 1)
        segna(a, x, y - h - 6, c(CIELO, tono), 1, 7)
    elif foggia == 1:
        for i in range(h):
            segna(a, x - 8, y - i, c(CIELO, tono + 1 if i % 4 == 3 else tono), 17), segna(a, x + (5 if sole > 0 else -8), y - i, c(NUVOLE, 6 if i % 4 == 3 else 4), 4)
            if i % 4 == 1:
                for j in range(-6, 5, 3):
                    if r.random() < 0.5:
                        segna(a, x + j, y - i, c(LUCI, 9), 2)
        segna(a, x - 6, y - h - 1, c(NUVOLE, 6), 13), segna(a, x, y - h - 13, c(CIELO, tono), 1, 13)
        segna(a, x - 1, y - h - 14, c(LUCI, 3), 2, 2)
    elif foggia == 2:
        torre(a, x - 7, y, 14, int(h * 0.72), tono, 0.45, r, sole), torre(a, x - 5, y - int(h * 0.72) + 1, 10, int(h * 0.12), tono, 0.5, r, sole)
        for i in range(int(h * 0.30)):
            l = round(3 * (1 - i / (h * 0.30)))
            segna(a, x - l, y - int(h * 0.84) - i, c(CIELO, tono), 2 * l + 1), segna(a, x + l * sole, y - int(h * 0.84) - i, c(NUVOLE, 6))
    elif foggia == 3:
        torre(a, x - 10, y, 20, h, tono, 0.55, r, sole), segna(a, x - 6, y - h - 3, c(CIELO, tono), 9, 3)
        for i in range(18):
            segna(a, x + 5, y - h - i, c(CIELO, tono) if i // 4 % 2 else c(LUCI, 2), 1)
        segna(a, x + 4, y - h - 20, c(LUCI, 4), 2, 2)
    else:
        for d, k in ((-9, 1.0), (3, 0.90)):
            torre(a, x + d, y, 10, int(h * k), tono, 0.5, r, sole)
        segna(a, x - 5, y - h - 8, c(CIELO, tono), 1, 8), segna(a, x - 6, y - h - 9, c(LUCI, 3), 2, 2)


def citta(a, centro, largo, alta, seme, note):
    """La città in fondo: tre file di palazzi che ai lati si abbassano fino alle case, e davanti quelli che si riconoscono. note: (dove, da -1 a 1; altezza; foggia)."""
    r = np.random.default_rng(seme)
    X, sole = gx(centro), 1 if centro < 0 else -1
    for fila, (piede, tono, luci, k) in enumerate(((7, 5, 0.20, 1.0), (12, 4, 0.32, 0.85), (18, 3, 0.40, 0.55))):
        x = X - largo * (0.95 + 0.14 * fila)
        while x < X + largo * (0.95 + 0.14 * fila):
            q = np.exp(-(((x - X) / (largo * 0.36)) ** 2)) + 0.38 * np.exp(-(((x - X - largo * 0.60) / (largo * 0.13)) ** 2)) + 0.25 * np.exp(-(((x - X + largo * 0.66) / (largo * 0.10)) ** 2))
            w = int(r.integers(5, 9) + 8 * min(1, q) * r.random())
            h = int(alta * k * q * (0.40 + 0.60 * r.random())) + int(r.integers(2, 6)) + fila
            if h > 7 or r.random() < 0.8:
                torre(a, x, ALTO + piede, w, h, tono, luci, r, sole)
            if h > alta * 0.45 and r.random() < 0.4:          # serbatoi, casotti e antenne sui tetti
                segna(a, x + w // 3, ALTO + piede - h - 3, c(CIELO, tono), 3, 3)
                if r.random() < 0.5:
                    segna(a, x + w - 3, ALTO + piede - h - 9, c(CIELO, tono), 1, 9)
            x += w + (int(r.integers(1, 6)) if r.random() < 0.35 + 0.4 * (q < 0.2) else 0)
    for d, h, foggia in note:
        grattacielo(a, int(X + d * largo), ALTO + 15, int(h), foggia, 2, r, sole)


def luci_citta(a, centro, largo, seme, da=11, a_=62, quante=1.0):
    """Viali in fuga e isolati: punti a gruppi, fitti sotto i grattacieli e radi verso i campi."""
    r = np.random.default_rng(seme)
    X0 = gx(centro)
    ca, sa = np.cos(0.35), np.sin(0.35)
    cz = FUOCO * OCCHIO / 26
    Cx, Cy = cz * np.sin(np.radians(centro)), cz * np.cos(np.radians(centro))
    # gli isolati: tetti scuri e bassi, a file
    for k in range(da + 4, a_ - 6, 3):
        q = (k - da) / (a_ - da)
        n = int(largo * (1.5 - 1.0 * q) / 7)
        for x in np.linspace(X0 - largo * (1.5 - q), X0 + largo * (1.5 - q), n):
            if r.random() < 0.85 - 0.6 * q:
                w, h = int(r.integers(4, 9) * (0.8 + q)), int(1 + 3 * q * r.random() + r.random() * 2)
                xx = x + r.random() * 5
                segna(a, xx, ALTO + k - h, c(CIELO, 2 if r.random() < 0.6 else 1), w, h + 1)
                segna(a, xx, ALTO + k - h, c(CIELO, 4), w, 1)
    for verso in (0, 1):
        for i in range(-26, 27):
            viale = i * 700.0
            grande = i % 4 == 0
            passo = 110 if grande else 190
            for j in np.arange(-14000, 14000, passo):
                u, v = (viale, j) if verso else (j, viale)
                gx_, gy = Cx + u * ca - v * sa, Cy + u * sa + v * ca
                D = np.hypot(gx_, gy)
                k = FUOCO * OCCHIO / D
                if gy < 1000 or not da < k < a_:
                    continue
                x = SOLE + FUOCO * np.arctan2(gx_, gy)
                q = np.exp(-(((x - X0) / (largo * 1.15)) ** 2)) * np.exp(-max(0, k - 24) / 24)
                if r.random() < quante * (0.85 if grande else 0.42) * q * min(1, (k / 26) ** 1.2):
                    segna(a, x, ALTO + k, c(LUCI, (9 if r.random() < 0.72 else 14) if grande else (8 if r.random() < 0.6 else 9)), 2 if k > 24 or r.random() < 0.5 else 1)


def lampioni(a, punti, passo, colori, seme, doppio=False):
    """Una fila di luci lungo una strada, più fitte da lontano; doppio: anche i fari bianchi e le code rosse di chi viaggia."""
    r = np.random.default_rng(seme)
    p = spezzata(punti, 200)
    if doppio:
        for x, y in p:
            k = (y - ALTO) / 40
            segna(a, x - 1, y, c(CIELO, 1), max(3, int(3 * k)), max(1, round(1.4 * k)))
    lungo = 0.0
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        k = max(0.25, (y1 - ALTO) / 40)
        lungo += np.hypot(x1 - x0, (y1 - y0) * 2.5) / (passo * k ** 0.8)
        if lungo >= 1:
            lungo -= 1
            if r.random() < 0.88:
                segna(a, x1, y1 - round(1.5 * k), colori[int(r.integers(len(colori)))], 2 if k > 0.8 else 1 + int(r.random() < 0.5), 1 if k < 1.7 else 2)
            if doppio and r.random() < 0.8:
                segna(a, x1 + 3 * k * r.random(), y1 + round(0.8 * k), c(LUCI, 3 if r.random() < 0.55 else 15), 2)


# ------------------------------------------------------------------------------------------------------------------------- quello che si scopre guardando

def traliccio(a, x, y, h, col, luce):
    """Un pilone dell'alta tensione con tre mensole. Restituisce dove si attaccano i fili."""
    b = h * 0.13
    for i in range(int(h) + 1):
        q = i / h
        l = b * (1 - q) ** 1.3 + 0.6
        segna(a, x - l, y - i, col), segna(a, x + l, y - i, luce if q > 0.25 else col)
    n = 6
    for i in range(n):                                        # le croci
        q0, q1 = i / n * 0.8, (i + 1) / n * 0.8
        l0, l1 = b * (1 - q0) ** 1.3, b * (1 - q1) ** 1.3
        tratto(a, x - l0, y - q0 * h, x + l1, y - q1 * h, col), tratto(a, x + l0, y - q0 * h, x - l1, y - q1 * h, col)
    capi = []
    for q, l in ((0.68, 0.20), (0.80, 0.26), (0.92, 0.17)):
        tratto(a, x - l * h, y - q * h, x + l * h, y - q * h, col), tratto(a, x - l * h, y - q * h + 1, x, y - (q + 0.05) * h, col), tratto(a, x + l * h, y - q * h + 1, x, y - (q + 0.05) * h, col)
        for s in (-1, 1):
            segna(a, x + s * l * h, y - q * h + 1, col, 1, 2), capi.append((x + s * l * h, y - q * h + 2))
    return capi


def linea_elettrica(a, posti, f, col, luce):
    prima = None
    for g, h in posti:
        x = gx(g)
        y = f[int(x) % LARGO] + 4
        capi = traliccio(a, x, y, h, col, luce)
        if prima:
            for (x0, y0), (x1, y1) in list(zip(prima, capi))[::1]:
                n = int(abs(x1 - x0))
                for i in range(n):
                    q = i / n
                    segna(a, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q + 4 * 0.055 * n * q * (1 - q), col)
        prima = capi


def antenna(a, x, y, h):
    """Il ripetitore: un palo a traliccio con le fasce, i tiranti e la lucina rossa."""
    for i in range(h):
        segna(a, x, y - i, c(ASFALTO, 2 if i // 7 % 2 else 5), 2)
    for s in (-1, 1):
        tratto(a, x, y - h * 0.62, x + s * h * 0.30, y, c(ASFALTO, 5))
    segna(a, x - 2, y - h * 0.80, c(NEUTRO, 7), 2, 3), segna(a, x + 2, y - h * 0.70, c(NEUTRO, 8), 2, 3)
    segna(a, x - 1, y - h - 2, c(LUCI, 2), 4, 3), segna(a, x, y - h - 2, c(LUCI, 4), 2, 3), segna(a, x, y - h - 1, c(LUCI, 5), 2, 1)
    segna(a, x, y - h * 0.5, c(LUCI, 3), 2, 2)


def cespo(h, seme):
    """Una quercia vista in controluce: tonda e scura, con il filo di luce in cima. 1 ombra, 2 mezzo, 3 luce."""
    r = np.random.default_rng(seme)
    w = int(h * (1.2 + 0.5 * r.random())) + 2
    a = np.zeros((h, w), np.uint8)
    for i in range(3):
        cx, cy, rx, ry = w * (0.3 + 0.2 * i) + r.random() - 0.5, h * (0.48 + 0.10 * r.random()), w * 0.30, h * (0.42 + 0.08 * r.random())
        yy, xx = np.mgrid[0:h, 0:w] + 0.5
        k = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        a[k < 1] = 1
        a[(k < 1) & (yy < cy - 0.1 * h)] = 2
    su = (a > 0) & (np.roll(a, 1, 0) == 0)
    su[0] = a[0] > 0
    a[su] = 3
    a[-1] = 0
    a[-1, w // 2 : w // 2 + max(1, h // 7)] = 1
    return a


def prato(a, f, fondo, serie, orlo, seme, dove, scala=80):
    """Le colline d'erba secca in controluce: gobbe larghe a campiture, il filo acceso in cima, i sentieri delle mucche, e le querce a gruppi con l'ombra che viene avanti."""
    r = np.random.default_rng(seme)
    d = YY - f[None, :]
    l = costoni(f, scala, seme + 1, fondo + 1)
    z = tinte(serie, 1.5 + 1.5 * np.clip(l, -0.9, 0.9) - 0.010 * d + 0.5 * (valore(XX, YY, 60, 5, seme + 2) - 0.5))
    m = (d >= 0) & (YY <= fondo) & dove[None, :]
    a[m] = z[m]
    acceso = valore(COL, 0, 26, 1, seme + 4) + 0.35 * (np.roll(f, -4) - np.roll(f, 4)) * np.sign(-G) * -0.12
    a[m & (d < 1.0)] = c(*orlo[1]),
    a[m & (d < 1.0) & (acceso > 0.42)[None, :]] = c(*orlo[0])
    a[m & (d >= 1.0) & (d < 2.0) & (l > -0.2)] = c(*orlo[1])
    for _ in range(1500):                                     # ciuffi d'erba e sentieri: trattini che seguono il pendio
        x, y0 = int(r.integers(LARGO)), 3 + 95 * r.random() ** 1.3
        lun, su = int(r.integers(4, 15)), r.random() < 0.5
        if not dove[x]:
            continue
        for i in range(lun):
            y, X = int(f[(x + i) % LARGO] + y0), (x + i) % LARGO
            if y < fondo:
                q = [c(*t) for t in serie]
                if a[y, X] in q:
                    a[y, X] = q[int(np.clip(q.index(a[y, X]) + (1 if su else -1), 0, len(q) - 1))]
    gruppi = valore(XX, d, 75, 26, seme + 3)
    piante = []
    for _ in range(5200):
        x, y0 = int(r.integers(LARGO)), 2 + 110 * r.random()
        y = f[x] + y0
        if dove[x] and y < fondo:
            g = gruppi[int(y), x]
            if g > 0.60 or r.random() < 0.035:
                piante.append((y, x, 4 + 0.05 * y0 + 3.0 * r.random(), int(r.integers(8))))
    for y, x, h, v in sorted(piante):
        q = cespo(max(4, int(h)), 300 + v)
        verso = 1 if G[x] > 0 else -1
        for i in range(int(h * 0.7)):                         # l'ombra, lunga, verso chi guarda e lontano dal sole
            segna(a, x - q.shape[1] // 2 + 1 + verso * i * min(2.0, abs(G[x]) / 14), y + i // 2, c(*serie[0]), max(2, q.shape[1] - 2 - i // 2))
        for j, i in zip(*np.nonzero(q)):
            segna(a, x + i - q.shape[1] // 2, y - q.shape[0] + j + 1, c(*((CIELO, 0), (CIELO, 1), orlo[1])[q[j, i] - 1]))


def cascina(a, x, y):
    """Una casa di campagna con il granaio, la pompa a vento e due finestre accese."""
    segna(a, x, y - 8, c(CIELO, 1), 11, 9), segna(a, x, y - 8, c(CIELO, 0), 4, 9)              # il granaio
    for i in range(5):
        segna(a, x + 1 + 0.9 * i, y - 9 - i, c(CIELO, 2), int(9 - 1.8 * i))
    segna(a, x + 2, y - 13, c(NUVOLE, 8), 7, 1), segna(a, x + 5, y - 4, c(CIELO, 0), 4, 5)
    segna(a, x + 15, y - 5, c(CIELO, 1), 13, 6)                                                 # la casa
    for i in range(3):
        segna(a, x + 14 + i, y - 6 - i, c(CIELO, 2), 15 - 2 * i)
    segna(a, x + 16, y - 9, c(NUVOLE, 8), 11, 1)
    segna(a, x + 17, y - 3, c(LUCI, 9), 2, 2), segna(a, x + 23, y - 3, c(LUCI, 14), 3, 2)
    for i in range(17):                                                                         # la pompa a vento
        l = 2.6 * (1 - i / 17)
        segna(a, x + 35 - l, y - i, c(CIELO, 0)), segna(a, x + 35 + l, y - i, c(CIELO, 0))
    for an in range(8):
        tratto(a, x + 35, y - 18, x + 35 + 3.4 * np.cos(an * pi / 4), y - 18 + 3.4 * np.sin(an * pi / 4), c(CIELO, 0 if an % 2 else 2))
    segna(a, x + 37, y - 18, c(CIELO, 1), 4, 2)


BACIO = ("......33333...55555......",         # i due sullo schermo: lui a sinistra con la brillantina, lei a destra bionda
         ".....3333333.5557755.....",
         ".....333777775577755.....",
         ".....337747777747755.....",
         "......37777777777755.....",
         ".......7777677777555.....",
         ".......777777777.555.....",
         "....333377.....77555.....",
         "..33333333....6666655....",
         ".3333333333..666666666...",
         ".33333333333666666666666.")


def cinema(a, x, y):
    """Il drive-in nella piana: lo schermo acceso con un bacio in bianco e nero, e le file di auto davanti."""
    segna(a, x - 13, y - 15, c(CIELO, 0), 27, 14)
    for i in (-10, 9):
        segna(a, x + i, y - 2, c(CIELO, 0), 2, 4)
    segna(a, x - 12, y - 14, c(CROMO, 11), 25, 11), segna(a, x - 12, y - 14, c(CROMO, 9), 25, 2), segna(a, x - 12, y - 5, c(CROMO, 9), 25, 2)
    for j, riga in enumerate(BACIO):
        for i, q in enumerate(riga):
            if q != ".":
                segna(a, x - 12 + i, y - 14 + j, c(CROMO, int(q)))
    segna(a, x - 16, y + 2, c(NUVOLE, 5), 33, 1)
    for j in range(4):
        for i in range(-4 - j, 5 + j):
            X, Y = x + i * (6 + 0.5 * j), y + 5 + 4 * j + (abs(i) + 1) // 4
            if (i * 7 + j * 5) % 6:
                segna(a, X, Y, c(CIELO, 0), 4, 2), segna(a, X + 1, Y - 1, c(NUVOLE, 7), 2, 1)
                if (i * 3 + j) % 5 == 0:
                    segna(a, X, Y + 1, c(LUCI, 3), 1, 1), segna(a, X + 3, Y + 1, c(LUCI, 3), 1, 1)


def osservatorio(a, x, y):
    """Due cupole bianche sul crinale, una con la fessura aperta."""
    for X, R, h in ((x, 9, 6), (x + 23, 5, 5)):
        segna(a, X - R, y - h, c(NEUTRO, 7), 2 * R + 1, h + 5), segna(a, X + R // 3, y - h, c(NEUTRO, 10), R - R // 3 + 1, h + 5), segna(a, X - R - 1, y - h, c(NUVOLE, 11), 2 * R + 3, 1)
        for j in range(R + 1):
            l = int((R * R - j * j) ** 0.5)
            segna(a, X - l, y - h - 1 - j, c(NEUTRO, 8), 2 * l + 1), segna(a, X + l // 4, y - h - 1 - j, c(NEUTRO, 11), l - l // 4 + 1)
            segna(a, X + l - max(0, l // 4), y - h - 1 - j, c(NUVOLE, 13), l // 4 + 1)
    for j in range(8):
        segna(a, x - 2, y - 8 - j, c(ASFALTO, 1), 3)
    segna(a, x + 9, y - 2, c(NEUTRO, 6), 12, 6), segna(a, x + 12, y, c(LUCI, 9), 2, 2), segna(a, x + 16, y, c(LUCI, 9), 2, 2), segna(a, x - 6, y - 2, c(LUCI, 9), 2, 2)
    r = np.random.default_rng(6)
    for i in range(46):                                       # gli abeti del crinale gli passano davanti, a due file
        q, X, Y = abete(int(r.integers(6, 11)), i), x - 15 + 50 * (i % 23 + r.random()) / 23, y + 8 + 5 * (i // 23) + int(r.integers(0, 4))
        for j, k in zip(*np.nonzero(q)):
            segna(a, X + k - q.shape[1] // 2, Y - q.shape[0] + j, c(CIPRESSO, (3, 4, 5)[q[j, k] - 1] + (i % 5 == 0)))


def tornanti(a, punti, serie, seme):
    """La strada che risale il versante di fronte: un taglio chiaro con sotto la scarpata in ombra, a tratti nascosto dagli alberi, e qualcuno che sale con i fari accesi."""
    r = np.random.default_rng(seme)
    p = spezzata([(gx(g), ALTO - q) for g, q in punti], 90)
    chiuso = [r.random() < 0.18 for _ in range(len(p) // 13 + 1)]
    for i, (x, y) in enumerate(p):
        if not chiuso[i // 13]:
            for j, t in enumerate(serie):
                segna(a, x, y + j, c(*t), 2)
    for q in (0.27, 0.62):
        (x, y), x1 = p[int(len(p) * q)], p[int(len(p) * q) + 4][0]
        v = 1 if x1 > x else -1
        segna(a, x - 2, y - 2, c(ASFALTO, 0), 5, 2), segna(a, x + (3 if v > 0 else -4), y - 2, c(LUCI, 15), 2, 2)
        segna(a, x + (5 if v > 0 else -8), y - 1, c(LUCI, 9), 4, 1), segna(a, x - 2 * v, y - 2, c(LUCI, 3), 1, 1)


def vedetta(a, x, y):
    """La torretta della guardia forestale: una stanza di vetri su quattro pali, con la lampada accesa."""
    for i in range(20):
        l = 6 - i * 0.12
        segna(a, x - l, y - i, c(CIELO, 0)), segna(a, x + l, y - i, c(CIELO, 0))
    for y0, y1 in ((0, 9), (9, 18)):
        tratto(a, x - 6, y - y0, x + 5, y - y1, c(CIELO, 0)), tratto(a, x + 6, y - y0, x - 5, y - y1, c(CIELO, 0))
    segna(a, x - 8, y - 21, c(CIELO, 0), 17, 2), segna(a, x - 6, y - 27, c(CIELO, 0), 13, 6)
    for i in (-5, -1, 3):
        segna(a, x + i, y - 26, c(LUCI, 9), 3, 3)
    segna(a, x, y - 26, c(LUCI, 14), 2, 2)
    for i in range(4):
        segna(a, x - 8 + 2 * i, y - 28 - i, c(CIELO, 1), 17 - 4 * i)
    segna(a, x - 1, y - 32, c(NUVOLE, 8), 6, 1), segna(a, x + 5, y - 30, c(NUVOLE, 8), 3, 1), segna(a, x - 4, y - 41, c(CIELO, 0), 1, 11)


def capanna(a, x, y):
    """Una baita con la finestra accesa e un filo di fumo."""
    for i in range(6):
        segna(a, x - 2 - i, y - 11 + i, c(TERRA, 3), 14 + 2 * i, 1)
    segna(a, x - 2, y - 12, c(NUVOLE, 6), 14, 1)
    segna(a, x - 5, y - 5, c(TERRA, 1), 20, 6), segna(a, x + 8, y - 5, c(TERRA, 2), 7, 6)
    segna(a, x - 2, y - 4, c(LUCI, 9), 4, 3), segna(a, x + 5, y - 4, c(LUCI, 9), 3, 3), segna(a, x - 2, y - 4, c(LUCI, 14), 2, 1), segna(a, x + 11, y - 4, c(LUCI, 8), 2, 3)
    segna(a, x + 8, y - 16, c(TERRA, 2), 3, 6)
    for i in range(26):
        segna(a, x + 9 + 3.2 * sin(i / 4.5) + i * 0.35, y - 17 - i, c(ASFALTO, 9 if i < 14 else 8), 2 if i < 18 else 1)


# ------------------------------------------------------------------------------------------------------------------------- il quadro intero

# I profili, a mano: (gradi dal sole, righe sopra l'orizzonte). Tre catene lontane, la montagna di roccia, le due rupi, cinque versanti di bosco dal più lontano al più vicino
PROFILI = {
    "lontana": [(-110, 40), (-80, 62), (-62, 44), (-46, 52), (-34, 30), (-20, 22), (-9, 13), (0, 9), (8, 15), (19, 34), (27, 58), (33, 45), (47, 40), (60, 66), (75, 50),
        (110, 40), (180, 0)],
    "seconda": [(-110, 60), (-88, 52), (-72, 60), (-56, 36), (-42, 34), (-28, 12), (-14, 7), (-5, 3), (4, 3), (13, 13), (24, 22), (38, 40), (50, 26), (66, 44), (84, 66),
        (110, 50), (180, 0)],
    "terza": [(-110, 40), (-92, 70), (-76, 40), (-60, 26), (-44, 14), (-30, 2), (-12, -6), (0, -9), (16, 0), (30, 8), (42, 14), (56, 30), (72, 34), (90, 74), (110, 40),
        (180, 0)],
    "roccia": [(-180, 92), (-170, 118), (-158, 150), (-148, 112), (-136, 128), (-124, 164), (-114, 120), (-104, 104), (-94, 78), (-82, 34), (-70, -20), (0, -200),
        (70, -20), (80, 30), (92, 88), (101, 128), (109, 104), (120, 136), (130, 158), (141, 122), (152, 104), (160, 74), (170, 66), (176, 84)],
    "primo": [(-180, 62), (-168, 92), (-156, 56), (-146, 30), (-134, 66), (-122, 98), (-110, 60), (-98, 26), (-88, 52), (-80, 36), (-74, 8), (-66, 14), (-58, -12),
        (-52, -10), (-45, -44), (-38, -66), (-28, -84), (-14, -84), (0, -94), (12, -86), (26, -56), (36, -40), (47, -14), (53, -20), (60, 6), (66, 10), (74, 36),
        (82, 50), (92, 76), (104, 98), (116, 58), (127, 22), (138, 60), (150, 90), (160, 48), (167, 30), (174, 44)],
    "rupi": [(-180, -300), (-75, -300), (-73, -30), (-71, 6), (-69.6, 34), (-67.5, 42), (-65.6, 26), (-63.5, 14), (-61, -28), (-59, -300), (57, -300), (59, -14),
        (61.5, 22), (63.5, 32), (65, 50), (66.6, 44), (68.5, 12), (71, -26), (73, -300), (180, -300)],
    "secondo": [(-180, -6), (-170, -42), (-160, -18), (-150, 24), (-140, 46), (-130, 8), (-120, -40), (-110, -8), (-100, 30), (-88, 4), (-79, -44), (-71, -56),
        (-62, -28), (-54, -40), (-44, -96), (-30, -124), (-10, -122), (6, -128), (22, -122), (36, -98), (46, -70), (55, -34), (63, -38), (70, -66), (80, -14), (90, 12),
        (100, -30), (112, -46), (122, 0), (133, 38), (144, 6), (154, -44), (164, -20), (173, 14)],
    "terzo": [(-180, -40), (-172, -66), (-158, -108), (-146, -70), (-134, -38), (-122, -76), (-112, -110), (-100, -72), (-88, -40), (-76, -86), (-64, -112), (-54, -98),
        (-40, -140), (-20, -152), (0, -156), (16, -146), (34, -132), (50, -98), (62, -112), (70, -104), (80, -66), (92, -42), (104, -80), (116, -108), (128, -70),
        (140, -38), (152, -78), (164, -106), (172, -64)],
    "quarto": [(-180, -118), (-165, -140), (-150, -112), (-134, -96), (-120, -128), (-104, -146), (-88, -112), (-50, -160), (0, -178), (50, -158), (76, -124), (92, -106),
        (106, -138), (122, -146), (138, -104), (154, -128), (168, -146)],
    "quinto": [(-180, -178), (-140, -170), (-100, -186), (-50, -190), (0, -196), (60, -186), (110, -178), (145, -168)],
}
VIOLA = [((CIELO, 1), (CIELO, 1), (CIELO, 2)), ((CIELO, 1), (CIELO, 2), (CIELO, 3)), ((CIELO, 2), (CIELO, 3), (CIELO, 4))]      # il bosco dalla parte del sole


def quadro():
    a = np.zeros((TUTTO, LARGO), np.uint8)
    a[:ALTO] = volta()
    a[ALTO:] = c(CIELO, 3)
    lg = np.abs(G)
    luna(a, gx(166), ALTO - 104, 46)

    # --- le catene lontane, dalla più chiara alla più scura
    vicine = lg < 112
    f1 = filo(PROFILI["lontana"], 13, 200, 120)
    monte(a, f1, [(CIELO, 8), (CIELO, 9), (CIELO, 10), (CIELO, 11)], 13, 210, 1.0, 2.0, vicine)
    f2 = filo(PROFILI["seconda"], 14, 220, 100)
    monte(a, f2, [(NUVOLE, 6), (NUVOLE, 7), (NUVOLE, 8), (CIELO, 9)], 14, 230, 1.0, 2.0, vicine)
    f3 = filo(PROFILI["terza"], 14, 240, 90)
    monte(a, f3, [(CIELO, 4), (CIELO, 5), (NUVOLE, 6), (NUVOLE, 8)], 15, 250, 1.0, 1.8, vicine)

    # --- la montagna alle spalle: roccia che prende l'ultima luce
    roc = filo(PROFILI["roccia"], 22, 300, 80)
    luce = costoni(roc, 34, 310, ALTO)
    d, quota = YY - roc[None, :], ALTO - YY
    sera = 96 + 30 * (valore(COL, 0, 260, 1, 320) - 0.5) + 14 * (valore(COL, 0, 60, 1, 321) - 0.5)             # sotto questa quota il sole non arriva più
    campo = 1.2 + 1.9 * np.clip(luce, -0.6, 0.7) + np.where((quota > sera[None, :] + 14 * (0.3 - luce)) & (luce > -0.32), 3.2 + 3.0 * np.clip(luce, -0.3, 0.8) + 0.010 * np.clip(quota - 90, 0, 80), 0)
    t, crepe = a_piani(campo, roc, 26, 312, ALTO, 1.0)
    tav = np.array([c(*q) for q in ((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (CIELO, 4), (NUVOLE, 6), (NUVOLE, 8), (NUVOLE, 9), (NUVOLE, 11), (NUVOLE, 12))], np.uint8)
    z = np.where(crepe, c(CIELO, 0), netta(tav[np.clip(np.round(t), 0, 9).astype(int)]))
    m = (d >= 0) & (lg > 66)[None, :] & (YY < ALTO)
    a[m] = z[m]
    r = np.random.default_rng(91)
    for _ in range(58):                                       # abeti sulla sella, neri davanti alla luna
        x = gx(166.5 + 8.5 * (r.random() + r.random() - 1))
        q = abete(int(7 + 20 * r.random() ** 2.2), int(r.integers(1000)))
        y = roc[int(x) % LARGO] + 3
        for j, i in zip(*np.nonzero(q)):
            segna(a, x + i - q.shape[1] // 2, y - q.shape[0] + j + 1, c(CIELO, 0) if q[j, i] < 3 else c(CIELO, 1))
    antenna(a, gx(-157.5), int(roc[int(gx(-157.5)) % LARGO]) + 2, 30)

    # --- la piana, il lago e la città
    piana(a)
    piedi = ALTO - 1.0 + 3 * (valore(COL, 0, 210, 1, 262) - 0.5)                      # i piedi delle catene si perdono nella foschia, a cavallo dell'orizzonte
    foschia(a, piedi, 10, 0.37, [(NUVOLE, 8), (CIELO, 9)], 260, 300, 3.0, 1 - 0.35 * lontano(40, 85))
    lago(a)
    luci_citta(a, -23, 150, 60)
    luci_citta(a, 23, 60, 61, 14, 40, 0.8)
    citta(a, -23, 205, 58, 63, ((-0.30, 62, 4), (-0.13, 80, 2), (0.02, 66, 0), (0.17, 74, 3), (0.33, 44, 1), (0.60, 40, 3), (-0.66, 32, 0)))
    citta(a, 24, 62, 12, 64, ((-0.1, 26, 0), (0.25, 20, 3)))
    lampioni(a, [(gx(-17), ALTO + 30), (gx(-9), ALTO + 47), (gx(6), ALTO + 56), (gx(20), ALTO + 62), (gx(33), ALTO + 74), (gx(38), ALTO + 92)], 9, [c(LUCI, 9), c(LUCI, 9), c(LUCI, 14)], 70, True)
    cinema(a, SOLE + 172, ALTO + 70)
    cascina(a, SOLE - 40, ALTO + 74)

    # --- i boschi, un versante davanti all'altro, e la foschia che ristagna fra l'uno e l'altro. Dal viola al verde si passa per il blu
    passa = (1.85 * (1 - lontano(50, 100)) - 0.45)[None, :]
    def strato(punti, aguzzo, seme, alto, serie_monte, serie_valle, scala, fondo, orlo=None, forza=1.7, folto=None, mezzo=()):
        f = filo(punti, aguzzo, seme, 130)
        l = 1 + forza * costoni(f, scala, seme + 5, fondo + 1)
        verso = passa - valore(XX, YY, 95, 34, seme + 7)
        bosco(a, f, fondo, alto, serie_monte, seme + 9, 1.0, l, None, orlo, (verso, serie_valle, *mezzo), folto)
        return f, l

    def terna(rampa, *toni):                                  # versanti in ombra quasi piatti, in luce con ogni albero staccato
        return [((rampa, t), (rampa, t + (i > 0)), (rampa, t + 1 + (i > 1))) for i, t in enumerate(toni)]

    f = filo(PROFILI["primo"], 14, 400, 130)
    prato(a, f, 480, [(CIELO, 2), (CIELO, 3), (CIELO, 4), (NUVOLE, 5)], [(CIELO, 9), (NUVOLE, 7)], 405, lg < 74)
    folto = np.clip(lontano(38, 68)[None, :] * 2.2 + 1.4 * (valore(XX, YY, 80, 30, 407) - 0.75), 0, 1)
    b1, l1 = strato(PROFILI["primo"], 14, 400, 7, terna(CIPRESSO, 3, 4, 5), VIOLA, 46, 480, ((NUVOLE, 7), 62), folto=folto, mezzo=(terna(VETRO, 4, 5, 5),))
    cascina(a, gx(31), int(b1[int(gx(31)) % LARGO]) + 25)
    osservatorio(a, gx(150), int(b1[int(gx(150)) % LARGO]) - 5)
    tornanti(a, [(-133, 6), (-119, 22), (-117.5, 30), (-128, 40), (-128.5, 47), (-119, 57), (-118, 64), (-124, 72)], [(NUVOLE, 4), (NUVOLE, 2), (CIELO, 0)], 77)
    rupe = filo(PROFILI["rupi"], 9, 450, 40)
    su = (rupe < b1 + 8) & (lg > 55) & (lg < 78)
    f = np.where(su, rupe, TUTTO + 50)
    pende = -np.gradient(np.convolve(np.pad(rupe, 6, mode="wrap"), np.ones(13) / 13, "valid")) * np.sign(G)
    campo = 1.6 + 3.0 * np.clip(pende[None, :], -0.6, 0.9) + 2.2 * costoni(np.minimum(f, ALTO + 40), 16, 451, ALTO + 70)
    t, crepe = a_piani(campo, np.minimum(f, ALTO + 40), 15, 452, ALTO + 70, 1.3)
    tav = np.array([c(*q) for q in ((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (NUVOLE, 5), (NUVOLE, 7), (NUVOLE, 9), (CIELO, 10))], np.uint8)
    z = np.where(crepe, c(CIELO, 0), netta(tav[np.clip(np.round(t), 0, 7).astype(int)]))
    m = (YY >= f[None, :]) & (YY < ALTO + 70)
    a[m] = z[m]
    vedetta(a, gx(-67.6), int(rupe[int(gx(-67.6))]) + 1)
    piedi = np.where(su, np.minimum(rupe + 36, b1 + 12) + 12 * (valore(COL, 0, 30, 1, 455) - 0.5), TUTTO + 60)          # il bosco risale ai piedi delle rupi
    bosco(a, piedi, ALTO + 90, 8, terna(CIPRESSO, 3, 4, 5), 456, 1.0, l1, su, None, (passa - valore(XX, YY, 95, 34, 407), VIOLA, terna(VETRO, 4, 5, 5)))
    linea_elettrica(a, [(76, 24), (84.5, 30), (93.5, 35), (104, 38), (115.5, 41), (128, 44)], b1, c(CIELO, 0), c(NUVOLE, 5))
    ristagno(a, b1, -2 - 400 * (1 - lontano(84, 90)), 40, [(ASFALTO, 9), (ASFALTO, 10), (NEUTRO, 6)], 500)
    b2, _ = strato(PROFILI["secondo"], 14, 420, 11, terna(CIPRESSO, 2, 3, 4),
                   [((CIELO, 0), (CIELO, 0), (CIELO, 1)), ((CIPRESSO, 3), (CIELO, 0), (CIELO, 1)), ((CIELO, 0), (CIELO, 1), (CIELO, 2))], 60, 500, ((NUVOLE, 5), 52), mezzo=(terna(VETRO, 3, 4, 4),))
    capanna(a, gx(-147), int(b2[int(gx(-147)) % LARGO]) + 34)
    ristagno(a, b2, -66 - 400 * (1 - lontano(82, 89)), 40, [(ASFALTO, 7), (ASFALTO, 8), (ASFALTO, 9)], 510, 300)
    ristagno(a, b2, -132 - 400 * lontano(48, 54), 34, [(CIELO, 1), (CIELO, 2), (CIELO, 3)], 511, 280)
    b3, _ = strato(PROFILI["terzo"], 14, 440, 17, terna(CIPRESSO, 1, 2, 3), terna(CIPRESSO, 1, 2, 2), 70, 512, ((CIELO, 3), 34))
    ristagno(a, b3, -128 - 34 * (1 - lontano(50, 90)), 36, [(ASFALTO, 5), (ASFALTO, 6), (ASFALTO, 7)], 520, 340)
    strato(PROFILI["quarto"], 14, 460, 25, terna(CIPRESSO, 0, 1, 1), terna(CIPRESSO, 0, 1, 1), 80, 519)
    strato(PROFILI["quinto"], 18, 480, 34, terna(ASFALTO, 0, 0), terna(ASFALTO, 0, 0), 80, 519)
    a[-1] = c(ASFALTO, 0)                                     # il motore ripete l'ultima riga: deve essere di un colore solo
    a[-3:-1] = np.where(SCACCO[-3:-1], c(ASFALTO, 0), a[-3:-1])
    return a


# ------------------------------------------------------------------------------------------------------------------------- le tessiture

def macchie(w, h, px, py, seme):
    """Rumore liscio che si richiude in larghezza e in altezza."""
    nx, ny = max(1, round(w / px)), max(1, round(h / py))
    g = np.random.default_rng(seme).random((ny, nx))
    x, y = np.arange(w) * nx / w, np.arange(h) * ny / h
    i, j = x.astype(int), y.astype(int)
    fx, fy = morbido(x - i), morbido(y - j)[:, None]
    i1, j1 = (i + 1) % nx, (j + 1) % ny
    return (g[j][:, i] * (1 - fx) + g[j][:, i1] * fx) * (1 - fy) + (g[j1][:, i] * (1 - fx) + g[j1][:, i1] * fx) * fy


def punto(a, x, y, col):
    a[int(y) % a.shape[0], int(x) % a.shape[1]] = col


def pietra(a, x, y, rx, ry, toni, seme):
    """Un sasso visto dall'alto: ombra sotto a sinistra, corpo, faccia in luce in alto a destra."""
    r = np.random.default_rng(seme)
    g = r.random(8) * 0.35 + 0.82
    for j in range(-int(ry) - 2, int(ry) + 3):
        for i in range(-int(rx) - 2, int(rx) + 3):
            an = (np.arctan2(j, i) / (2 * pi) * 8) % 8
            k = g[int(an)] * (1 - an % 1) + g[(int(an) + 1) % 8] * (an % 1)
            q = (i / rx) ** 2 + (j / ry) ** 2
            if q < k * k:
                l = i / rx * 0.6 - j / ry
                punto(a, x + i, y + j, toni[3] if l > 0.62 else toni[2] if l > -0.15 else toni[1])
            elif ((i + 1) / rx) ** 2 + ((j - 1) / ry) ** 2 < k * k * 1.05:
                punto(a, x + i, y + j, toni[0])


def sottobosco():
    n = 128
    r = np.random.default_rng(21)
    t = macchie(n, n, 18, 13, 1) * 0.5 + macchie(n, n, 9, 7, 2) * 0.5
    a = np.where(t < 0.40, c(TERRA, 1), np.where(t < 0.62, c(TERRA, 2), c(TERRA, 3))).astype(np.uint8)
    for _ in range(520):                                      # aghi di pino: trattini a mazzetti, in tutte le direzioni ma più spesso distesi
        x, y, l, an = r.random() * n, r.random() * n, r.integers(3, 8), (r.random() - 0.5) * 2.2
        q = t[int(y), int(x)]
        col = c(CIPRESSO, 1 + 3 * r.random()) if r.random() < 0.55 else c(TERRA, 1 + 3.4 * r.random() * (0.6 + q))
        for i in range(l):
            punto(a, x + i * np.cos(an), y + i * np.sin(an) * 0.7, col)
    for i in range(5):
        pietra(a, r.random() * n, r.random() * n, 3 + 2 * r.random(), 2 + 1.2 * r.random(), [c(ASFALTO, 0), c(TERRA, 2), c(NEUTRO, 5), c(NEUTRO, 6)], 50 + i)
    for i in range(10):                                       # ciuffi secchi, sparsi in modo uguale
        x, y = (i % 5 + 0.2 + 0.6 * r.random() + 0.5 * (i // 5)) * n / 5, (i // 5 + 0.1 + 0.8 * r.random()) * n / 2
        for k in range(7):
            an, l = -pi / 2 + (k - 3) * 0.32, r.integers(3, 7)
            for j in range(l):
                punto(a, x + (k - 3) * 0.5 + j * np.cos(an), y + j * np.sin(an), c(PAGLIA, 2 + (k > 2) + (j > l // 2) + (k > 4)))
    return a


def ghiaione():
    n = 128
    r = np.random.default_rng(34)
    t = macchie(n, n, 25, 16, 3) * 0.6 + macchie(n, n, 9, 7, 4) * 0.4
    a = np.where(t < 0.42, c(TERRA, 1), np.where(t < 0.62, c(TERRA, 2), c(TERRA, 3))).astype(np.uint8)
    serie = [[c(*q) for q in t] for t in (((TERRA, 0), (NEUTRO, 3), (NEUTRO, 5), (NEUTRO, 6)), ((TERRA, 0), (CIELO, 0), (NUVOLE, 1), (NUVOLE, 2)),
                                          ((TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 5)), ((TERRA, 0), (NEUTRO, 2), (NEUTRO, 4), (NEUTRO, 5)))]
    sassi = [(r.random() * n, r.random() * n, 1.6 + 4.2 * r.random() ** 2.4, i) for i in range(380)]
    for x, y, q, i in sorted(sassi, key=lambda z: z[2]):
        pietra(a, x, y, q * 1.25, q * 0.85, serie[int(r.choice(4, p=(0.34, 0.12, 0.30, 0.24)))], 900 + i)
    return a


MODULO = 16                              # il muretto si compone su una griglia di 16 caselle al metro: 128 × 12, così i conci cadono a pixel interi a ogni misura
MISURE_MURO = (128, 64, 32, 16)          # pixel per metro, una sotto l'altra nel foglio


def conci():
    """Dove sta ogni pietra, in caselle: (x, y, larga, alta, genere). Genere 0 corpo del muro, 1 lastrone, 2 merlo (uno ogni due metri)."""
    r = np.random.default_rng(19)
    W, elenco = 128, []
    merli = [(11 + 32 * i + int(r.integers(-1, 2)), 9 + int(r.integers(0, 2))) for i in range(4)]
    elenco += [(x, 0, w, 4, 2) for x, w in merli]
    for (x, w), (x1, _) in zip(merli, merli[1:] + [(merli[0][0] + W, 0)]):          # i lastroni riempiono fra un merlo e l'altro
        da, spazio = x + w, x1 - x - w
        tagli = [0, 7 + int(r.integers(0, 3)), 14 + int(r.integers(0, 3)), spazio]
        elenco += [((da + p) % W, 2, q - p, 2, 1) for p, q in zip(tagli, tagli[1:])]
    pieno = np.zeros((8, W), bool)
    for y in range(8):
        for x in range(W):
            if pieno[y, x]:
                continue
            libero = 1
            while libero < 12 and not pieno[y, (x + libero) % W]:
                libero += 1
            w = min(libero, int(r.integers(4, 9)))
            w = libero if libero - w < 3 and libero <= 9 else w
            h = min(8 - y, int(r.choice((2, 3, 3, 4))))
            h = 8 - y if 8 - y - h < 2 else h
            pieno[y : y + h, (x + np.arange(w)) % W] = True
            elenco.append((x, y + 4, w, h, 0))
    return elenco


def muro(m):
    """La piastra di 8 m × 0,75 m a m pixel per metro: gli stessi conci a ogni misura, con i particolari che a quella misura si vedono."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    k, W, H = m // MODULO, 8 * m, m * 3 // 4
    r = np.random.default_rng(5)
    a = np.zeros((H, W), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    a[4 * k - (k > 1) :] = c(ASFALTO, 0)                      # il buio fra le pietre
    grana = macchie(W, H, 0.10 * m, 0.06 * m, 61) if m > 20 else None
    fine = macchie(W, H, 0.035 * m, 0.022 * m, 62) if m > 40 else None
    piega = (macchie(W, H, 0.22 * m, 0.13 * m, 63) - 0.5) * 0.045 * m
    corpo = ((NEUTRO, 5), (NEUTRO, 6), (ASFALTO, 9), (ASFALTO, 10), (NEUTRO, 6), (CROMO, 4), (NEUTRO, 4), (CROMO, 5), (ASFALTO, 8), (NEUTRO, 5))
    for x, y, w, h, genere in conci():
        ra, t = corpo[int(r.integers(len(corpo)))] if genere == 0 else (NEUTRO, 7) if r.random() < 0.6 else (ASFALTO, 12)
        lichene, storto = r.random(), (r.random(4) - 0.5) * 0.030 * m
        x0, y0, w0, h0 = x * k, y * k, w * k, h * k
        M = 2 * k + 2
        xs, ys = (np.arange(x0 - M, x0 + w0 + M)) % W, np.arange(max(0, y0 - M), min(H, y0 + h0 + M))
        X, Y = np.arange(-M, w0 + M)[None, :] + 0.5, ys[:, None] - y0 + 0.5
        if m < 20:                                            # da lontano: una campitura, il filo in luce sopra, l'ombra a sinistra
            z = np.full((h0, w0), c(ra, t))
            z[0], z[:, 0] = c(ra, t + 2), c(ra, t - 2)
            z[-1, :] = np.where(np.arange(w0) > 0, c(ra, t - 1), c(ASFALTO, 1)) if genere == 0 else z[-1, :]
            if genere:
                z[0] = c(NUVOLE, 13)
            a[y0 : y0 + h0, np.arange(x0, x0 + w0) % W] = z
            continue
        if m > 40:                                            # i lati non sono dritti
            on = piega[np.ix_(ys, xs)]
            X, Y = X + on, Y + on * 0.6 * (genere == 0)
        q = np.clip(X / w0, 0, 1), np.clip(Y / h0, 0, 1)
        stretto = 0.4 if m < 40 else 0.011 * m
        g = genere == 0
        dentro = (X > stretto + storto[0] * q[1] * g) & (X < w0 - stretto + storto[1] * q[1] * g) & (Y > stretto * 0.6 + storto[2] * q[0] * g) & (Y < h0 - stretto + storto[3] * q[0] * g)
        if m > 40:
            dentro = gaussian_filter(dentro.astype(float), 0.016 * m) > (0.50 if g else 0.42)
        dist = distance_transform_edt(np.pad(dentro, 1))[1:-1, 1:-1]
        gy, gx_ = np.gradient(gaussian_filter(np.minimum(dist, 0.05 * m), max(0.5, 0.008 * m)))
        n = np.hypot(gx_, gy) + 1e-6
        verso = (-gx_ * 0.55 + gy * 0.83) / n                 # quanto quel fianco guarda in alto a destra
        smusso = dist < max(1.1, 0.022 * m)
        T = np.full(dentro.shape, float(t))
        gr = grana[np.ix_(ys, xs)]
        T += np.where(gr > 0.66, 1, np.where(gr < 0.30, -1, 0)) * (1 if m > 40 else 0.5 * (gr > 0.8))
        T += np.where(q[1] > 0.72, -1, 0) * g
        if fine is not None:                                  # i cristalli del granito: macchioline chiare e scure
            fi = fine[np.ix_(ys, xs)]
            T += np.where(fi > 0.80, 1, np.where(fi < 0.17, -1, 0))
        T = np.where(smusso, t + np.where(verso > 0.45, 3, np.where(verso > -0.15, 0, -2)), T)
        z = ra * 16 + np.clip(T, 1, 14).astype(int)
        if genere:                                            # la faccia di sopra dei lastroni prende il sole basso
            filo_ = dist < max(1.1, 0.030 * m)
            z = np.where(filo_ & (verso > 0.55), c(NUVOLE, 13), z)
            z = np.where((dist < max(0, 0.055 * m)) & ~filo_ & (verso > 0.70) & (m > 40), c(NUVOLE, 7), z)
        elif m > 40:                                          # sulle altre pietre solo una scheggia di luce sullo spigolo in alto a destra
            z = np.where((dist < 0.014 * m) & (verso > 0.80) & (q[0] > 0.45), c(NUVOLE, 9), z)
        if lichene < 0.15 and m > 40:                         # licheni
            lx, ly, lr = w0 * (0.25 + 0.5 * lichene * 4), h0 * 0.42, 0.060 * m
            macchia = ((X - lx) / 1.5) ** 2 + (Y - ly) ** 2 < (lr * (0.5 + gr)) ** 2
            z = np.where(macchia & ~smusso & (gr > 0.46), c(VERDE, 4), z)
            z = np.where(macchia & ~smusso & (gr > 0.46) & (fine[np.ix_(ys, xs)] > 0.60), c(VERDE, 6), z)
        if 0.15 < lichene < 0.32 and m > 40 and w > 4:        # una crepa
            cx = w0 * (0.35 + lichene) + np.round((Y - h0 / 2) * 0.35 + piega[np.ix_(ys, xs)] * 1.5)
            z = np.where((np.abs(X - cx) < 0.007 * m) & (q[1] < 0.75), c(ra, max(1, t - 4)), z)
        zona = a[np.ix_(ys, xs)]
        a[np.ix_(ys, xs)] = np.where(dentro, z, zona)
    # sotto i lastroni l'ombra, ai piedi il buio e l'erba
    ombra = (yy >= 4 * k) & (yy < 4 * k + max(1, 0.028 * m))
    a[ombra] = np.where(a[ombra] % 16 > 2, a[ombra] - 2, a[ombra])
    piede = yy >= H - max(1, 0.05 * m)
    a[piede] = np.where(a[piede] % 16 > 3, a[piede] - 2, a[piede])
    for i in range(58):                                       # ciuffi: gli stessi posti a ogni misura
        x, quanti, secco = r.random() * 8, int(r.integers(4, 9)), r.random() < 0.30
        for j in range(quanti):
            lun, an, base = 0.05 + 0.10 * r.random(), (r.random() - 0.5) * 1.3, x + (j - quanti / 2) * 0.018
            col = c(PAGLIA, 2 + 4 * r.random()) if secco else c(CIPRESSO, 3 + 4 * r.random())
            passi = max(1, int(lun * m))
            for s in range(passi):
                p = s / passi
                X, Y = (base + an * lun * p * p) * m, H - 1 - s
                spesso = max(1, round(0.014 * m * (1 - p)))
                a[int(Y), np.arange(int(X), int(X) + spesso) % W] = col
    vuoto = np.ones((H, W), bool)                             # sopra il muro, fuori dai merli, è vuoto
    for x, y, w, h, genere in conci():
        vuoto[y * k :, np.arange(x * k, (x + w) * k) % W] = False
    a[vuoto] = 0
    return a


def parapetto():
    """Il foglio: la stessa piastra a 128, 64, 32 e 16 pixel per metro, una sotto l'altra, allineate a sinistra."""
    fogli = [muro(m) for m in MISURE_MURO]
    a = np.zeros((sum(f.shape[0] for f in fogli), fogli[0].shape[1]), np.uint8)
    y = 0
    for f in fogli:
        a[y : y + f.shape[0], : f.shape[1]] = f
        y += f.shape[0]
    return a


# ------------------------------------------------------------------------------------------------------------------------- uscita e prove

FILE = ("passo_cielo", "passo_valle", "passo_sottobosco", "passo_ghiaione", "passo_parapetto")


def main():
    from fogli import salva
    q = quadro()
    for n, a in zip(FILE, (q[:ALTO], q[ALTO:], sottobosco(), ghiaione(), parapetto())):
        salva(a, PAL, USCITA / f"{n}.png")
        print(f"{n}.png {a.shape[1]} × {a.shape[0]}")


def leggi(nome):
    from PIL import Image
    return np.array(Image.open(USCITA / f"{nome}.png"))


def veduta(gradi, riga=150, w=960, h=400, focale=800):
    """Cielo e valle montati come fa stendi_fondale: l'ultima riga del cielo sta sopra l'orizzonte, la prima della valle sotto."""
    su, giu = leggi("passo_cielo"), leggi("passo_valle")
    xs = (LARGO // 2 + round(np.radians(gradi) * focale) + np.arange(w) - w // 2) % LARGO
    return np.stack([su[max(0, ALTO - (riga - y))][xs] if y < riga else giu[min(GIU - 1, y - riga)][xs] for y in range(h)])


def prova(uscita, gradi=0, riga=150):
    from PIL import Image
    Image.fromarray(PAL[veduta(float(gradi), int(riga))]).save(uscita)


def giro(cartella, riga=150):
    for g in range(-180, 180, 30):
        prova(f"{cartella}/veduta_{g:+04d}.png", g, riga)


def tessiture(uscita, zoom=2):
    """Il sottobosco e il ghiaione ripetuti 3 × 3 e, sotto, il parapetto alle sue quattro misure."""
    from PIL import Image
    zoom = int(zoom)
    t = np.full((384, 778), c(CIPRESSO, 3), np.uint8)
    t[:, :384], t[:, 394:] = (np.tile(leggi(n), (3, 3)) for n in FILE[2:4])
    muro_, righe, y = leggi(FILE[4]), [], 0
    for m in MISURE_MURO:
        h = m * 3 // 4
        z = np.tile(muro_[y : y + h, : 8 * m], (1, 2 + 128 // m))[:, : 778 * zoom]
        z = np.pad(z, ((10, 0), (0, 778 * zoom - z.shape[1])))
        righe.append(np.where(z == 0, c(CIPRESSO, 3), z))
        y += h
    Image.fromarray(PAL[np.vstack([t.repeat(zoom, 0).repeat(zoom, 1)] + righe)]).save(uscita)


if __name__ == "__main__":
    voci = {"--prova": prova, "--giro": giro, "--tessiture": tessiture}
    if sys.argv[1:2] and sys.argv[1] in voci:
        voci[sys.argv[1]](*sys.argv[2:])
    else:
        main()
