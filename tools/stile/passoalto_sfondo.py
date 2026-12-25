#!/usr/bin/env python3
"""Fondali e tessiture del Passo Alto: la notte di luna sopra le nuvole, le cime con la neve, il suolo gelato.

  python3 tools/stile/passoalto_sfondo.py                          rifà data/sprite/passoalto_{cielo,valle,suolo,neve}.png
  python3 tools/stile/passoalto_sfondo.py --prova file.png [gradi] una veduta di 960 × 400: gradi dalla luna verso destra
  python3 tools/stile/passoalto_sfondo.py --giro file.png          tutto il giro in due strisce, a metà misura

Gli attrezzi sono quelli del Passo (passo_sfondo.py): stesso anello di 5.120 colonne, stesso taglio all'orizzonte. La luna sta dove di là tramonta il sole. Verso la luna
il mare di nuvole, con le luci della città che bucano la coltre; alle spalle la cresta di granito innevata.
"""
import sys

import numpy as np

import passo_sfondo as S
from paesaggio import ALTO, ASFALTO, CIELO, CIPRESSO, CROMO, LARGO, LUCI, MARE, NEUTRO, NUVOLE, PAL, USCITA, VETRO, c
from passo_sfondo import COL, G, SCACCO, TUTTO, XX, YY, a_piani, costoni, filo, gx, lontano, netta, ristagno, segna, valore

BUIO = [(VETRO, 0), (VETRO, 1), (VETRO, 2), (VETRO, 3), (ASFALTO, 4), (VETRO, 5), (VETRO, 6), (MARE, 3), (VETRO, 7), (MARE, 4), (VETRO, 8)]
LUNA_G, LUNA_Y, LUNA_R = 9.0, ALTO - 196, 30           # gradi dal mezzo, riga, raggio


def tav(elenco):
    return np.array([c(*q) for q in elenco], np.uint8)


def bande(t, elenco):
    """Un campo continuo letto a gradini, con due righe di scacchiera sul confine."""
    b = np.floor(t)
    r = t - b
    t = b + np.where(r > 0.86, SCACCO[: t.shape[0]], np.where(r > 0.72, XX[: t.shape[0]] % 4 == (YY[: t.shape[0]] % 2) * 2, 0))
    return tav(elenco)[np.clip(t, 0, len(elenco) - 1).astype(int)]


def volta():
    q = (YY[:ALTO] + 0.5) / ALTO
    X, Y = gx(LUNA_G), LUNA_Y
    d = np.hypot(XX[:ALTO] - X, (YY[:ALTO] - Y) * 1.15)
    alone = 3.6 * np.exp(-d / 105) + 1.2 * np.exp(-d / 420)
    a = bande(0.2 + 5.2 * q ** 1.7 + alone, BUIO)
    # la Via Lattea: una fascia di traverso, dalla parte opposta alla luna
    mezzo = 150 - 105 * np.sin((G + 100) * np.pi / 180 * 1.6)
    via = np.exp(-((YY[:ALTO] - mezzo[None, :]) / 34) ** 2) * lontano(42, 80)[None, :]
    nubi = valore(XX, YY, 60, 22, 31)[:ALTO] * 0.6 + valore(XX, YY, 19, 8, 32)[:ALTO] * 0.4
    v = via * (0.35 + nubi) - 0.55 * via * (valore(XX, YY, 90, 13, 33)[:ALTO] > 0.66)
    for soglia, tinta in ((0.46, (VETRO, 3)), (0.66, (ASFALTO, 4)), (0.86, (VETRO, 5))):
        a[S.sfrangia(np.pad(v, ((0, TUTTO - ALTO), (0, 0))), soglia, 0.08, 3)[:ALTO]] = c(*tinta)
    r = np.random.default_rng(1966)
    for _ in range(5200):                                     # le stelle: più fitte nella Via Lattea, meno vicino alla luna
        x, y, s = int(r.integers(LARGO)), int(ALTO * r.random() ** 1.15), r.random()
        if y >= ALTO - 4 or s > 0.20 + 0.75 * via[y, x] or np.hypot(x - X, y - Y) < 110 * (0.5 + r.random()):
            continue
        a[y, x] = c(CROMO, 6 + 6 * r.random() ** 1.6)
    for _ in range(95):                                       # e quelle grosse, con le punte; qualcuna è calda
        x, y = int(r.integers(LARGO)), int(8 + (ALTO - 70) * r.random())
        if np.hypot(x - X, y - Y) < 90:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a[y + dy, (x + dx) % LARGO] = c(VETRO, 8)
        a[y, x] = c(LUCI, 13) if r.random() < 0.2 else c(CROMO, 14)
    return a


def velo(a, y0, y1, soglia, toni, seme, lunga=520, spessa=8):
    """Nuvole sottili in quota: il cuore scuro, l'orlo di sopra d'argento."""
    q = np.clip(1 - np.abs((YY - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2, 0, 1) ** 0.5
    v = (valore(XX, YY, lunga, spessa, seme) * 0.66 + valore(XX, YY, lunga / 4.3, spessa * 0.6, seme + 1) * 0.34) * q
    m = S.sfrangia(v, soglia)
    orlo = m & ~np.roll(m, 1, 0)
    chiaro = np.exp(-((G - LUNA_G) / 46) ** 2)[None, :] + 0.25
    a[m] = c(*toni[0])
    a[m & (v > soglia + 0.10)] = c(*toni[1])
    a[orlo & (valore(XX, YY, 40, 1, seme + 2) < 0.35 + chiaro)] = c(*toni[2])


def luna(a):
    """La luna del Passo, un poco più piccola e fredda: le tinte calde passano al bianco."""
    k = np.zeros_like(a)
    S.luna(k, gx(LUNA_G), LUNA_Y, LUNA_R + 16)
    y0, y1 = LUNA_Y - 50, LUNA_Y + 50
    x0, x1 = int(gx(LUNA_G)) - 50, int(gx(LUNA_G)) + 50
    q = k[y0:y1, x0:x1]
    freddo = np.zeros(256, np.uint8)
    for da, a_ in ((11, (CROMO, 10)), (12, (CROMO, 12)), (14, (NEUTRO, 14)), (15, (NEUTRO, 15))):
        freddo[c(NUVOLE, da)] = c(*a_)
    z = freddo[q]
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dentro = (xx - gx(LUNA_G)) ** 2 + (yy - LUNA_Y) ** 2 < (LUNA_R + 15.5) ** 2
    z = np.where(dentro & (z == 0), c(CROMO, 12), z)
    a[y0:y1, x0:x1] = np.where(dentro, z, a[y0:y1, x0:x1])


NEVE = [(VETRO, 2), (VETRO, 3), (ASFALTO, 5), (VETRO, 5), (MARE, 4), (VETRO, 8), (MARE, 7), (CROMO, 9), (CROMO, 11), (CROMO, 13)]
CRESTE = {
    "alta": [(-180, 96), (-168, 128), (-157, 170), (-146, 126), (-135, 150), (-122, 186), (-111, 138), (-100, 150), (-88, 96), (-76, 60), (-64, 18), (-52, -40), (0, -260), (52, -40),
             (64, 26), (74, 52), (86, 112), (96, 96), (105, 158), (116, 128), (128, 176), (140, 136), (150, 150), (162, 104), (172, 118)],
    "mezza": [(-180, 40), (-166, 64), (-152, 44), (-138, 84), (-124, 60), (-110, 88), (-96, 40), (-82, 52), (-70, 8), (-60, -40), (0, -260), (56, -40), (68, 4), (80, 50), (94, 34), (108, 78), (122, 52),
              (136, 86), (150, 58), (166, 72)],
}


def granito(a, punti, seme, scala, neve, dove, fondo, base=1.0):
    """Roccia e neve: la neve sta sui piani dolci e verso le cime, le pareti restano nude. In luce dal lato della luna."""
    f = filo(punti, 26, seme, 85)
    luce = costoni(f, scala, seme + 9, fondo)
    d = YY - f[None, :]
    macchia = valore(XX, YY, 60, 26, seme + 3) - 0.5
    bianca = np.clip(neve + 0.35 - d / 62 + 1.6 * macchia + 0.7 * luce, 0, 1)          # in cima resta, più giù solo nei canaloni
    campo = base + 1.5 * np.clip(luce, -0.7, 0.9) + bianca * (3.4 + 3.4 * np.clip(luce, -0.45, 0.75))
    t, crepe = a_piani(campo, f, scala * 0.8, seme + 12, fondo, 0.9)
    z = np.where(crepe, c(VETRO, 1), netta(tav(NEVE)[np.clip(np.round(t), 0, 9).astype(int)]))
    m = (d >= 0) & dove[None, :] & (YY < fondo)
    a[m] = z[m]
    return f


def mare_di_nuvole(a):
    """La coltre sotto il passo: banchi in fuga, il dorso d'argento verso la luna e i solchi blu. Più lontano è, più è fitta e sottile."""
    y = np.clip(YY - ALTO + 5, 0.5, None)
    profondo = 900.0 / y                                      # la distanza, in unità qualunque
    u = XX * 1.0
    z = np.zeros(a.shape)
    for i, (px, forza) in enumerate(((340, 1.0), (150, 0.55), (62, 0.28))):
        z += forza * valore(u, np.log(profondo) * 34, px, 3.2 / (1 + i), 700 + i)
    z /= 1.83
    pende = z - np.roll(z, -3, 0)                             # il dorso guarda in su: la riga sotto è più bassa
    riflesso = 1.7 * np.exp(-((G - LUNA_G) / 24) ** 2) + 0.7 * np.exp(-((G - LUNA_G) / 70) ** 2)
    t = 2.4 + 7.0 * (z - 0.46) + 26 * np.clip(pende, -0.08, 0.10) + riflesso[None, :] - 1.7 * np.clip((YY - ALTO) / 170, 0, 1)
    tinte = [(VETRO, 2), (VETRO, 3), (ASFALTO, 5), (VETRO, 5), (VETRO, 6), (MARE, 5), (VETRO, 8), (CROMO, 8), (CROMO, 9), (CROMO, 10), (CROMO, 12)]
    m = YY >= ALTO - 5 + 2.5 * valore(COL, 0, 120, 1, 730)[None, :]
    a[m] = bande(t, tinte)[m]
    return t


def citta_sotto(a):
    """Lo squarcio nella coltre: la piana buia e la città accesa, con l'alone che tinge gli orli delle nuvole."""
    k = np.zeros_like(a)
    k[:] = c(VETRO, 1)
    S.luci_citta(k, -23, 175, 60, 10, 70, 1.25)
    S.luci_citta(k, 30, 80, 61, 12, 44, 1.0)
    for centro, largo, y, alto in ((-23, 235, 33, 25), (30, 105, 24, 14)):
        bordo = (valore(XX, YY, 110, 7, 745) - 0.5) * 1.5 + (valore(XX, YY, 34, 4, 746) - 0.5) * 0.5
        q = ((XX - gx(centro)) / largo) ** 2 + ((YY - ALTO - y) / alto) ** 2 + bordo
        a[(q < 1.34) & SCACCO] = c(NUVOLE, 3)
        a[(q < 1.18)] = c(NUVOLE, 4)
        a[(q < 1.07) & (YY > ALTO + y)] = c(NUVOLE, 6)
        a[q < 1] = k[q < 1]
        lingue = S.sfrangia(valore(XX, YY, 170, 3.4, 747) - 0.30 * np.clip(1 - q, 0, 1), 0.60, 0.05, 6) & (q < 1.02)      # veli che passano davanti
        a[lingue] = c(NUVOLE, 4)
        a[lingue & ~np.roll(lingue, 1, 0)] = c(NUVOLE, 5)


def isole(a):
    """Le cime basse che spuntano dalle nuvole: stessa roccia e stessa neve, in piccolo."""
    for i, (g0, largo, alto, y) in enumerate(((-52, 170, 46, 26), (-39, 90, 20, 12), (17, 120, 26, 10), (47, 190, 50, 28), (1.5, 60, 12, 5), (-8, 80, 15, 7))):
        x = (COL - gx(g0) + LARGO / 2) % LARGO - LARGO / 2
        r = 0.55 + 0.45 * (1 - np.abs(2 * valore(COL, 0, 46, 1, 800 + i) - 1)) + 0.16 * (valore(COL, 0, 13, 1, 820 + i) - 0.5)
        h = alto * np.clip(1 - np.abs(x / largo) ** 1.2, 0, 1) * r
        f = np.where(np.abs(x) < largo, ALTO + y - h, TUTTO + 50.0)
        luce = costoni(np.minimum(f, ALTO + y), 13, 830 + i, ALTO + y + 1)
        d = YY - f[None, :]
        t, _ = a_piani(1.0 + 1.6 * np.clip(luce, -0.6, 0.9) + np.clip(1.5 - d / (0.42 * alto) + luce, 0, 1) * (3.2 + 2.2 * np.clip(luce, -0.4, 0.8)), np.minimum(f, ALTO + y), 9, 840 + i, ALTO + y + 1, 0.8)
        m = (d >= 0) & (YY <= ALTO + y) & (h > 1)[None, :]
        a[m] = netta(tav(NEVE)[np.clip(np.round(t), 0, 9).astype(int)])[m]
        q = np.random.default_rng(850 + i)
        for b in range(4):                                    # la nuvola ne lambisce i piedi, a lingue
            w = int(largo * (1.10 - 0.12 * b))
            segna(a, gx(g0) - w + q.integers(-30, 30), ALTO + y - 3 + 2 * b, c(*((VETRO, 7), (VETRO, 6), (CROMO, 8), (VETRO, 5))[b]), 2 * w, 2)


def terna(rampa, *toni):
    return [((rampa, t), (rampa, t + (i > 0)), (rampa, t + 1 + (i > 1))) for i, t in enumerate(toni)]


def quadro():
    a = np.zeros((TUTTO, LARGO), np.uint8)
    a[:ALTO] = volta()
    a[ALTO:] = c(VETRO, 2)
    luna(a)
    velo(a, 24, 120, 0.56, ((VETRO, 4), (VETRO, 5), (CROMO, 9)), 40)
    velo(a, 150, 262, 0.55, ((VETRO, 5), (VETRO, 6), (CROMO, 10)), 50, 620, 6)
    lg = np.abs(G)
    f = filo([(q, 0.55 * h) for q, h in S.PROFILI["lontana"]], 12, 200, 120)      # la catena oltre la valle
    S.monte(a, f, [(VETRO, 4), (VETRO, 5), (VETRO, 6), (MARE, 5), (CROMO, 8)], 13, 210, 1.1, 2.6, lg < 112)
    granito(a, CRESTE["alta"], 310, 34, 1.0, lg > 50, ALTO + 40)
    mare_di_nuvole(a), citta_sotto(a), isole(a)
    f2 = granito(a, CRESTE["mezza"], 350, 24, 0.55, lg > 56, TUTTO, 0.7)
    ristagno(a, f2, 18 - 400 * (1 - lontano(66, 74)), 40, [(VETRO, 4), (VETRO, 5), (VETRO, 6)], 500)
    # i boschi: neri, con la luna sulle punte
    def strato(chi, aguzzo, seme, alto, serie, fondo, giu=0):
        f = filo([(q, h - giu) for q, h in S.PROFILI[chi]], aguzzo, seme, 130)
        l = 1 + 1.6 * costoni(f, 60, seme + 5, fondo + 1)
        S.bosco(a, f, fondo, alto, serie, seme + 9, 1.0, l, None, ((MARE, 6), 60))
        return f
    b = strato("secondo", 14, 420, 11, [((VETRO, 1), (CIPRESSO, 2), (CIPRESSO, 3)), ((VETRO, 1), (CIPRESSO, 3), (CIPRESSO, 5)), ((CIPRESSO, 2), (CIPRESSO, 4), (MARE, 5))], 505, 26)
    ristagno(a, b, -86 - 400 * (1 - lontano(60, 70)), 38, [(VETRO, 3), (VETRO, 4), (VETRO, 5)], 510, 300)
    b = strato("terzo", 14, 440, 17, terna(CIPRESSO, 0, 1, 2), 514, 22)
    ristagno(a, b, np.full(LARGO, -150), 34, [(VETRO, 2), (VETRO, 3)], 520, 340)
    strato("quinto", 18, 480, 34, terna(ASFALTO, 0, 0), 519)
    a[-1] = c(ASFALTO, 0)
    a[-3:-1] = np.where(SCACCO[-3:-1], c(ASFALTO, 0), a[-3:-1])
    return a


# ------------------------------------------------------------------------------------------------------------------------- il suolo: 128 × 128, che si richiude

def suolo():
    """Terra gelata d'alta quota: ghiaia grigia, cuscinetti d'erba secca, schegge di granito. I toni sono da giorno: a fare notte pensa il gioco."""
    n = 128
    r = np.random.default_rng(77)
    t = S.macchie(n, n, 21, 15, 71) * 0.55 + S.macchie(n, n, 8, 6, 72) * 0.45
    a = np.where(t < 0.36, c(ASFALTO, 5), np.where(t < 0.52, c(ASFALTO, 7), np.where(t < 0.66, c(NEUTRO, 5), c(ASFALTO, 9)))).astype(np.uint8)
    serie = [[c(*q) for q in t] for t in (((ASFALTO, 3), (NEUTRO, 5), (NEUTRO, 7), (NEUTRO, 9)), ((ASFALTO, 3), (ASFALTO, 8), (ASFALTO, 11), (ASFALTO, 13)), ((ASFALTO, 3), (NEUTRO, 4), (NEUTRO, 6), (NEUTRO, 8)))]
    for i in range(150):
        q = 1.3 + 3.6 * r.random() ** 2.6
        S.pietra(a, r.random() * n, r.random() * n, q * 1.3, q * 0.85, serie[int(r.integers(3))], 300 + i)
    for i in range(26):                                       # l'erba, a cuscinetti
        x, y = r.random() * n, r.random() * n
        for _ in range(14):
            q, an = 5 * r.random() ** 0.6, r.random() * 6.28
            S.punto(a, x + q * np.cos(an), y + 0.6 * q * np.sin(an), c(CIPRESSO, 5 + 3 * r.random()))
    return a


def neve():
    """La neve vecchia: crosta ondulata dal vento, qualche sasso che affiora, il luccichio."""
    n = 128
    r = np.random.default_rng(78)
    t = S.macchie(n, n, 32, 10, 81) * 0.6 + S.macchie(n, n, 13, 5, 82) * 0.4
    onda = np.roll(t, 2, 0) - np.roll(t, -2, 0)
    a = np.where(onda < -0.05, c(CROMO, 10), np.where(onda < 0.03, c(CROMO, 11), np.where(onda < 0.10, c(CROMO, 12), c(NEUTRO, 13)))).astype(np.uint8)
    for i in range(9):
        q = 1.4 + 2.4 * r.random()
        S.pietra(a, r.random() * n, r.random() * n, q * 1.3, q * 0.8, [c(CROMO, 8), c(NEUTRO, 5), c(NEUTRO, 7), c(NEUTRO, 9)], 400 + i)
    for _ in range(70):
        S.punto(a, r.random() * n, r.random() * n, c(NEUTRO, 15))
    return a


def main():
    from fogli import salva
    q = quadro()
    for n, a in (("cielo", q[:ALTO]), ("valle", q[ALTO:]), ("suolo", suolo()), ("neve", neve())):
        salva(a, PAL, USCITA / f"passoalto_{n}.png")
        print(f"passoalto_{n}.png {a.shape[1]} × {a.shape[0]}")


def leggi(nome):
    from PIL import Image
    return np.array(Image.open(USCITA / f"passoalto_{nome}.png"))


def prova(uscita, gradi=0, riga=150, w=960, h=400):
    from PIL import Image
    tutto = np.vstack([leggi("cielo"), leggi("valle")])
    xs = (LARGO // 2 + round(np.radians(float(gradi)) * 800) + np.arange(w) - w // 2) % LARGO
    Image.fromarray(PAL[tutto[ALTO - int(riga) : ALTO - int(riga) + h][:, xs]]).save(uscita)


def giro(uscita):
    from PIL import Image
    t = np.vstack([leggi("cielo"), leggi("valle")])
    im = Image.fromarray(PAL[np.vstack([t[:, : LARGO // 2], t[:, LARGO // 2 :]])])
    im.resize((im.width // 2, im.height // 2), Image.BOX).save(uscita)


if __name__ == "__main__":
    voci = {"--prova": prova, "--giro": giro}
    if sys.argv[1:2] and sys.argv[1] in voci:
        voci[sys.argv[1]](*sys.argv[2:])
    else:
        main()
