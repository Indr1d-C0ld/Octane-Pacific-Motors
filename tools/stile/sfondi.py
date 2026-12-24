"""Che cosa c'è dietro a ogni pilota nel ritratto: tredici angoli di Pacific al tramonto o di sera, più scuri e più calmi del viso."""
from math import cos, pi, sin

import numpy as np

from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, SISTEMA, TERRA, c, lettere
from pennello import K, Tela, campana, sfuma

W, H = 168, 166


def r(*q):
    return [c(*v) for v in q]


ARIA = r((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (CIELO, 4), (CIELO, 5), (CIELO, 6), (CIELO, 7), (CIELO, 8), (CIELO, 9), (CIELO, 10), (CIELO, 11), (CIELO, 12), (CIELO, 13))
SERA = r((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 5), (ASFALTO, 7), (ASFALTO, 9), (ASFALTO, 11), (ASFALTO, 12))
BUIO = r((SISTEMA, 6), (ASFALTO, 1), (CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (CIELO, 4))
MURO = r((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 8), (PAGLIA, 9), (PAGLIA, 11))
ACQUA = r((MARE, 0), (MARE, 2), (MARE, 4), (MARE, 6), (MARE, 8), (CIELO, 8), (CIELO, 11), (CIELO, 13), (PAGLIA, 14))
AMBRA = r((TERRA, 3), (PAGLIA, 5), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 14))
ROSA = r((CIELO, 2), (CIELO, 5), (CIELO, 7), (CIELO, 8), (NUVOLE, 12), (NUVOLE, 15))
VERDEMARE = r((MARE, 1), (MARE, 4), (SISTEMA, 12), (SISTEMA, 10), (MARE, 13), (MARE, 15))
FUOCO = r((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5))
ACCIAIO = r((CROMO, 1), (CROMO, 3), (CROMO, 5), (CROMO, 7), (CROMO, 9), (CROMO, 11), (CROMO, 13))
LAVAGNA = r((SISTEMA, 6), (CIPRESSO, 0), (CIPRESSO, 1), (CIPRESSO, 2), (CIPRESSO, 3), (CIPRESSO, 5), (NEUTRO, 9), (NEUTRO, 12))
MATERIE = dict(lavagna=LAVAGNA, aria=ARIA, sera=SERA, buio=BUIO, muro=MURO, acqua=ACQUA, ambra=AMBRA, rosa=ROSA, turchese=VERDEMARE, fuoco=FUOCO, acciaio=ACCIAIO)
TRAMA = {"": 0.3, "aria": 0.95, "acqua": 0.6, "muro": 0.7, "sera": 0.8, "buio": 0.5}


def rett(q, x0, y0, x1, y1):
    return (q.x > x0) & (q.x < x1) & (q.y > y0) & (q.y < y1)


def neon(q, m, mat, tono, alone, quanto=2.0, dove=("aria", "sera", "muro", "buio")):
    """Un tubo acceso e il suo alone sul muro."""
    q.tocca(quanto * np.minimum(1, sfuma(m, alone) * alone * 0.8), dove)
    q.posa(m, mat, tono)


def scritta(q, testo, x, y, doppio=0, dritta=True):
    m = np.zeros(q.m.shape, bool)
    for i, k in enumerate(testo if not dritta else [testo]):
        a = lettere(k, doppio)
        h, w = a.shape
        x0, y0 = int(round(x - w / 2)) * K, int(round(y + (0 if dritta else i * (h + 3)))) * K
        b = np.repeat(np.repeat(a, K, 0), K, 1)[: max(0, H * K - y0), : max(0, W * K - x0)]
        m[y0 : y0 + b.shape[0], x0 : x0 + b.shape[1]] |= b
    return m


def milo(q):          # il drive-in dove lavora
    q.posa(np.ones_like(q.m, bool), "aria", 2.2 + 6.0 * (q.y / H) ** 1.3 - 0.8 * np.clip((60 - q.x) / 60, 0, 1))
    q.posa(q.forma((0, 104), (22, 104), (22, 96), (40, 96), (40, 108), (128, 108), (128, 100), (150, 100), (150, 106), (168, 106), (168, 170), (0, 170), dritta=True), "buio", 1.0)
    q.posa(q.forma((0, 60), (54, 74), (54, 80), (0, 68), dritta=True), "fuoco", 1.6), q.posa(q.forma((0, 57), (54, 71), (54, 74), (0, 60), dritta=True), "ambra", 3.0)          # la pensilina
    for i in range(7):
        q.posa(q.tondo(4 + i * 8, 71.5 + i * 1.95, 1.8), "ambra", 5.0)
        q.tocca(1.6 * campana(np.hypot(q.x - 4 - i * 8, q.y - 72 - i * 1.95) / 4), ("aria", "buio"))
    q.posa(rett(q, 21, 76, 24, 166), "acciaio", 1.6), q.posa(rett(q, 23, 76, 24, 166), "acciaio", 4.0)
    q.posa(rett(q, 137, 20, 161, 92), "buio", 1.2), q.posa(rett(q, 147, 92, 151, 166), "buio", 0.6)          # l'insegna
    bordo = rett(q, 138.5, 21.5, 159.5, 90.5) & ~rett(q, 140, 23, 158, 89)
    neon(q, bordo, "rosa", 3.4, 4, 2.2), neon(q, scritta(q, "EAT", 149, 27, 1, False), "turchese", 3.6, 2.5, 1.6)
    neon(q, q.forma((143, 78), (149, 86), (155, 78), (149, 81), dritta=True), "ambra", 4.4, 3)


def dora(q):          # la parete degli attrezzi
    q.posa(np.ones_like(q.m, bool), "muro", 2.2 + 3.6 * campana(np.hypot((q.x - 142) / 60, (q.y - 10) / 80)) - 0.006 * q.y)
    for y in range(6, 118, 8):
        for x in range(4, 168, 8):
            q.posa(q.tondo(x, y, 0.75), "muro", 0.6)
    def chiave(x, y, l, m="acciaio", b=2.4):
        q.ombra_di(rett(q, x - 1.6, y, x + 1.6, y + l), -1.5, 2, 0.8, 1.6, "muro")
        q.posa(rett(q, x - 1.5, y + 3, x + 1.5, y + l - 2), m, b), q.posa(rett(q, x + 0.3, y + 3, x + 1.5, y + l - 2), m, b + 2.2)
        for yy, rr in ((y + 2, 4.2), (y + l, 3.6)):
            q.posa(q.tondo(x, yy, rr) & ~q.tondo(x, yy - 1.4 * (1 if yy < y + 5 else -1), rr * 0.45), m, b + 0.35 * (q.x - x))
    for i, l in enumerate((40, 34, 29, 24)):
        chiave(8 + i * 10, 22 + i * 2, l)
    chiave(158, 26, 46), chiave(146, 30, 34)
    q.ombra_di(rett(q, 0, 100, 168, 105), 0, 4, 1.5, 2.0, "muro"), q.posa(rett(q, 0, 99, 168, 104), "muro", 3.4), q.posa(rett(q, 0, 99, 168, 100), "muro", 6.6)          # la mensola con i barattoli
    for x, w, h, m, t in ((3, 13, 18, "fuoco", 1.8), (18, 11, 14, "turchese", 1.2), (142, 12, 20, "ambra", 1.6), (156, 11, 15, "fuoco", 1.4)):
        q.posa(rett(q, x, 99 - h, x + w, 99), m, t + 1.7 * np.clip((q.x - x) / w, 0, 1)), q.posa(rett(q, x, 99 - h, x + w, 100.5 - h), "acciaio", 4.4), q.posa(rett(q, x, 99 - h * 0.62, x + w, 99 - h * 0.34), "ambra", 3.8 if m != "ambra" else 0.6)


def luna(q):          # la Litoranea all'ora sua
    q.posa(np.ones_like(q.m, bool), "aria", 1.6 + 9.6 * np.clip(q.y / 96, 0, 1) ** 1.5)
    s = q.tondo(142, 72, 25)
    q.tocca(1.8 * campana(np.hypot(q.x - 142, q.y - 72) / 38), "aria"), q.posa(s & (q.y < 96), "ambra", 5.2 - 0.03 * (q.y - 48))
    for i, y in enumerate((70, 76.5, 83, 89.5)):          # il sole tagliato a strisce
        q.posa(s & (np.abs(q.y - y) < 0.55 + i * 0.36), "aria", 9.2)
    for x0, x1, y, t in ((0, 40, 34, 5.4), (8, 54, 37, 4.8), (0, 30, 58, 7.0), (112, 168, 30, 4.6), (124, 168, 33, 5.2), (0, 46, 78, 8.0)):
        q.posa(q.tondo((x0 + x1) / 2, y, (x1 - x0) / 2, 1.5), "aria", t)
    q.posa(q.y > 96, "acqua", 3.4 - 0.02 * (q.y - 96))
    rg = np.random.default_rng(2)
    for i in range(110):
        y = 97 + 68 * rg.random() ** 1.5
        x = 142 + rg.normal(0, 7 + (y - 96) * 0.24)
        l = 2 + (y - 96) * 0.10
        q.posa(rett(q, x - l, int(y), x + l, int(y) + 1), "acqua", rg.uniform(5.0, 8.2))
    for i in range(60):
        y, x = 98 + 66 * rg.random(), rg.uniform(0, 168)
        q.posa(rett(q, x, int(y), x + rg.uniform(3, 9), int(y) + 1), "acqua", rg.uniform(1.2, 4.6))
    q.posa(q.forma((0, 88), (14, 84), (30, 90), (44, 96.5), (0, 96.5), dritta=True), "buio", 3.4)


def axel(q):          # la base in mezzo al deserto: serbatoio, manica a vento, hangar
    q.posa(np.ones_like(q.m, bool), "aria", 1.0 + 8.0 * (q.y / 130) ** 1.5)
    q.posa(q.forma((0, 112), (30, 106), (60, 110), (110, 108), (168, 114), (168, 170), (0, 170)), "muro", 1.4 + 0.02 * (q.x - 40))
    cis = q.forma((130, 40), (133, 32), (146, 27), (159, 32), (162, 40), (162, 62), (157, 69), (135, 69), (130, 62), dritta=True)
    for x0, x1 in ((133, 128), (141, 139), (151, 153), (159, 164)):
        q.tratto([(x0, 66), (x1, 116)], 1.6, "buio", 1.2)
    q.tratto([(130, 90), (163, 80)], 0.9, "buio", 1.2), q.tratto([(131, 80), (162, 92)], 0.9, "buio", 1.2)
    q.posa(cis, "acciaio", 1.0 + 3.6 * np.clip((q.x - 132) / 30, 0, 1) ** 1.6)
    for x in (138, 146, 154):
        q.posa(cis & (np.abs(q.x - x) < 0.5), "acciaio", 0.8)
    scacchi = cis & (q.y > 47) & (q.y < 57)
    q.posa(scacchi, "fuoco", 2.6), q.posa(scacchi & (((q.x // 5).astype(int) + (q.y // 5).astype(int)) % 2 == 0), "acciaio", 5.4)
    q.tratto([(22, 40), (22, 116)], 1.8, "buio", 1.2)          # la manica a vento
    for i in range(5):
        a, b = 22 + i * 5.4, 22 + (i + 1) * 5.4
        q.posa(q.forma((a, 41 + i * 0.9), (b, 42 + i), (b, 49 + i * 0.4), (a, 51 + i * 0.1), dritta=True), "fuoco" if i % 2 == 0 else "acciaio", 3.8 if i % 2 == 0 else 5.4)
    q.posa(q.forma((0, 116), (0, 96), (10, 90), (26, 90), (38, 97), (40, 116), dritta=True), "buio", 1.6), q.posa(rett(q, 7, 101, 30, 116), "ambra", 2.4)


def nina(q):          # il muro del bar, con le coppe e i tempi
    q.posa(np.ones_like(q.m, bool), "muro", 1.6 + 2.6 * campana(np.hypot((q.x - 20) / 44, (q.y - 18) / 52)) + 2.6 * campana(np.hypot((q.x - 148) / 44, (q.y - 18) / 52)))
    for x in range(-2, 168, 14):
        q.tocca(-0.9, "muro", np.abs(q.x - x) < 0.6)
    def coppa(x, y, s):
        q.tocca(-1.6 * sfuma(q.tondo(x - 2, y - 12 * s, 9 * s, 13 * s), 2), "muro")
        for l in (-1, 1):
            q.posa(q.tondo(x + l * 7 * s, y - 20 * s, 4 * s, 4.6 * s) & ~q.tondo(x + l * 7 * s, y - 20 * s, 2.5 * s, 3.1 * s), "ambra", 2.4 + l)
        k = q.forma((x - 7.5 * s, y - 27 * s), (x + 7.5 * s, y - 27 * s), (x + 6.6 * s, y - 17 * s), (x + 1.8 * s, y - 11 * s), (x + 1.4 * s, y - 6 * s), (x - 1.4 * s, y - 6 * s), (x - 1.8 * s, y - 11 * s), (x - 6.6 * s, y - 17 * s), dritta=True)
        q.posa(k, "ambra", 1.6 + 2.6 * np.clip((q.x - x + 7 * s) / (14 * s), 0, 1) + 1.6 * campana((q.x - x - 3 * s) / (1.4 * s)))
        q.posa(rett(q, x - 5.5 * s, y - 6.5 * s, x + 5.5 * s, y), "buio", 1.0), q.posa(rett(q, x - 3 * s, y - 4.4 * s, x + 3 * s, y - 2 * s), "ambra", 4)
    for y in (58, 112):
        q.ombra_di(rett(q, 0, y, 168, y + 4), 0, 4, 1.4, 1.8, "muro"), q.posa(rett(q, 0, y, 168, y + 4), "muro", 2.4), q.posa(rett(q, 0, y, 168, y + 1), "muro", 6.6)
    coppa(16, 58, 1.35), coppa(150, 58, 1.35), coppa(13, 112, 1.0), coppa(156, 112, 1.0), coppa(34, 58, 0.8), coppa(131, 58, 0.8)


def rex(q):          # la tavola calda, di notte
    q.posa(np.ones_like(q.m, bool), "sera", 1.2 + 2.2 * (q.y / H))
    for i, (y, m, t) in enumerate(((22, "rosa", 3.4), (28, "turchese", 3.0), (34, "rosa", 2.8))):
        neon(q, rett(q, 0, y, 168, y + 1.9), m, t, 5, 1.6)
    for x in range(0, 168, 12):                             # le piastrelle a scacchi del bancone
        for j in range(3):
            q.posa(rett(q, x + (j % 2) * 6, 134 + j * 8, x + (j % 2) * 6 + 6, 142 + j * 8), "sera", 5.4)
    for rr, m, t in ((27, "fuoco", 2.6), (22, "ambra", 4.0), (17, "turchese", 3.2)):          # il juke-box
        a = q.tondo(146, 92, rr) | rett(q, 146 - rr, 92, 146 + rr, 150)
        q.posa(a, "buio", 0.6) if rr == 27 else None
        neon(q, a & ~(q.tondo(146, 92, rr - 2.4) | rett(q, 146 - rr + 2.4, 92, 146 + rr - 2.4, 150)), m, t, 4, 1.2)
    for i in range(5):
        q.posa(rett(q, 135, 92 + i * 8, 157, 97 + i * 8), "ambra", 1.8 + 0.4 * (i % 2))
    neon(q, scritta(q, "OPEN", 23, 52, 0), "fuoco", 4.2, 3, 2.4), neon(q, (rett(q, 6, 47, 40, 64) & ~rett(q, 7.4, 48.4, 38.6, 62.6)), "turchese", 2.6, 3, 1.6)


def vega(q):          # i tetti della città, la luna rossa e un'ala d'insegna
    q.posa(np.ones_like(q.m, bool), "aria", 0.4 + 5.2 * (q.y / 130) ** 1.4)
    q.tocca(2.6 * campana(np.hypot(q.x - 140, q.y - 44) / 24), "aria"), q.posa(q.tondo(140, 44, 19), "rosa", 3.6 + 0.04 * (q.x - 140))
    q.posa(q.tondo(134, 40, 4) | q.tondo(146, 50, 5.4) | q.tondo(145, 35, 2.6), "rosa", 2.8)
    rg = np.random.default_rng(14)
    for fila, (y0, tono) in enumerate(((78, 3.0), (98, 1.2))):
        x = -4
        while x < 168:
            w, h = rg.integers(11, 21), y0 + rg.integers(-16, 14)
            q.posa(rett(q, x, h, x + w, 170), "buio", tono + 0.5 * (q.x > x + w - 2))
            for yy in range(int(h) + 5, 166, 7):
                for xx in range(int(x) + 3, int(x + w) - 2, 5):
                    if rg.random() < 0.34:
                        q.posa(rett(q, xx, yy, xx + 2, yy + 3), "ambra" if rg.random() < 0.75 else "turchese", rg.uniform(2.0, 4.4))
            x += w + (0 if fila else rg.integers(0, 3))


def palma(q, x, y, h, l, seme, tono=0.8):
    """Una palma alta e magra contro il cielo: il tronco che pende e le foglie a pettine."""
    rg = np.random.default_rng(seme)
    piega = rg.uniform(-9, 9)
    q.tratto([(x + piega, y + h), (x + piega * 0.35, y + h * 0.5), (x, y)], 2.6, "buio", tono)
    for i in range(11):
        a = -pi * 0.98 + i * pi * 0.196 + rg.normal(0, 0.08)
        k = l * rg.uniform(0.8, 1.1)
        pt = [(x, y), (x + k * 0.55 * cos(a), y + k * 0.5 * sin(a) - 1), (x + k * cos(a), y + k * 0.62 * sin(a) + k * 0.42)]
        q.tratto(pt, 2.0, "buio", tono, sfila=(0, 0.6))
        for t in np.linspace(0.25, 0.98, 9):
            u = (1 - t) ** 2 * np.array(pt[0]) + 2 * t * (1 - t) * np.array(pt[1]) + t * t * np.array(pt[2])
            q.tratto([tuple(u), (u[0] + 1.2 * cos(a), u[1] + l * 0.26 * (1.15 - t))], 0.9, "buio", tono, sfila=(0, 0.5))


def mike(q):          # il viale delle palme che scende alla spiaggia, con la tavola appoggiata al muretto
    q.posa(np.ones_like(q.m, bool), "aria", 3.0 + 8.8 * np.clip(q.y / 128, 0, 1) ** 1.3)
    for x0, x1, y, t in ((96, 168, 26, 5.4), (118, 168, 30, 6.4), (0, 46, 56, 7.6), (10, 60, 60, 8.4), (112, 168, 74, 10.0)):
        q.posa(q.tondo((x0 + x1) / 2, y, (x1 - x0) / 2, 1.6), "aria", t)
    q.posa(rett(q, 0, 124, 168, 170), "acqua", 3.0 + 0.012 * q.x)
    rg = np.random.default_rng(8)
    for _ in range(70):
        y, x = 125 + 16 * rg.random(), rg.uniform(0, 168)
        q.posa(rett(q, x, int(y), x + rg.uniform(3, 10), int(y) + 1), "acqua", rg.uniform(4.4, 7.6))
    q.posa(rett(q, 0, 141, 168, 170), "muro", 2.0), q.posa(rett(q, 0, 141, 168, 142.6), "muro", 5.4)
    palma(q, 148, 34, 112, 25, 3), palma(q, 122, 62, 84, 15, 6, 1.6), palma(q, 158, 76, 70, 12, 9, 2.0)
    t = q.forma((22, 8), (29, 22), (33, 58), (33, 104), (28, 142), (16, 142), (11, 104), (11, 58), (15, 22))          # la tavola
    q.ombra_di(t, -2, 3, 1.6, 1.6, "aria"), q.posa(t, "ambra", 3.0 + 0.10 * (q.x - 14)), q.posa(t & (np.abs(q.x - 22) < 0.8), "muro", 2.4)
    for a, b in ((14.4, 17), (27, 29.6)):
        q.posa(t & (q.x > a) & (q.x < b), "fuoco", 2.4 + 0.10 * (q.x - 14))
    q.posa(t & (q.x > 31), "ambra", 5.4)


def butch(q):          # la stazione di servizio, di notte: le pompe con i globi accesi
    q.posa(np.ones_like(q.m, bool), "aria", 0.2 + 3.0 * (q.y / H) ** 1.2)
    rg = np.random.default_rng(5)
    for _ in range(26):
        q.posa(q.tondo(rg.uniform(0, 168), rg.uniform(30, 70), 0.55), "ambra", rg.uniform(2.0, 4.6))
    q.posa(q.forma((0, 14), (168, 4), (168, 20), (0, 27), dritta=True), "sera", 3.4), q.posa(q.forma((0, 27), (168, 20), (168, 23), (0, 30), dritta=True), "ambra", 4.4)          # la pensilina, con il neon sotto
    q.tocca(2.4 * campana((q.y - 28 - (168 - q.x) * 0.03) / 13) * (q.y > 24), "aria")
    neon(q, q.forma((0, 17), (168, 7.6), (168, 9.4), (0, 18.8), dritta=True), "fuoco", 3.6, 3, 1.4)
    q.posa(rett(q, 0, 148, 168, 170), "sera", 2.0)
    for x in (18, 151):
        q.tocca(2.6 * campana(np.hypot(q.x - x, q.y - 62) / 17), ("aria", "sera"))
        q.posa(q.forma((x - 12, 78), (x + 12, 78), (x + 13, 150), (x - 13, 150), dritta=True), "fuoco", 1.2 + 0.10 * (q.x - x + 12)), q.posa(rett(q, x + 9, 79, x + 11.4, 150), "fuoco", 4.0)
        q.posa(q.forma((x - 12, 78), (x - 8, 73), (x + 8, 73), (x + 12, 78), dritta=True), "acciaio", 3.0 + 0.16 * (q.x - x))
        q.posa(q.tondo(x, 62, 10.6, 11), "ambra", 5.2), q.posa(q.tondo(x, 62, 8.8, 9.2), "ambra", 6.0), q.posa(q.tondo(x, 62, 10.6, 11) & ~q.tondo(x, 62, 9.4, 9.8), "fuoco", 3.0)
        q.posa(scritta(q, "GAS", x + 0.5, 58, 0), "fuoco", 1.8)
        q.posa(rett(q, x - 8.4, 84, x + 8.4, 101), "ambra", 5.0), q.posa(rett(q, x - 8.4, 84, x + 8.4, 85.4), "buio", 1.4)
        for j in range(3):
            q.posa(rett(q, x - 6.4, 88 + j * 4.2, x + 6.4 - 2 * j, 89.8 + j * 4.2), "buio", 0.8)
        q.posa(rett(q, x - 6, 108, x + 6, 124), "ambra", 1.6), q.tratto([(x + 11, 104), (x + 17, 118), (x + 13, 140), (x + 5, 132)], 2.0, "buio", 0.4)


def biff(q):          # il drive-in visto dalla porta: lo schermo, il fascio del proiettore, i tetti delle auto
    q.posa(np.ones_like(q.m, bool), "aria", 0.4 + 4.6 * (q.y / 130) ** 1.4)
    rg = np.random.default_rng(11)
    for _ in range(34):
        q.posa(q.tondo(rg.uniform(0, 168), rg.uniform(0, 60), 0.5), "ambra", rg.uniform(1.6, 4.4))
    q.tocca(1.5 * sfuma(q.forma((168, 150), (168, 128), (98, 36), (6, 36), (6, 84), dritta=True), 3), "aria")
    q.posa(rett(q, 1, 30, 73, 92), "buio", 1.0)          # lo schermo
    sch = rett(q, 4, 33, 70, 89)
    q.posa(sch, "acciaio", 5.4 - 0.02 * (q.y - 33)), q.tocca(1.0 * campana(np.hypot((q.x - 34) / 26, (q.y - 58) / 20)), "acciaio")
    q.posa(sch & q.forma((0, 84), (18, 70), (30, 78), (44, 62), (60, 74), (74, 66), (74, 92), (0, 92), dritta=True), "acciaio", 2.0), q.posa(sch & q.tondo(52, 48, 6.4), "acciaio", 6.6)
    q.posa(sch & q.forma((14, 84), (16, 77), (24, 76), (28, 71), (38, 71), (43, 76.4), (52, 78), (53, 84), dritta=True), "buio", 0.8)          # nel film, naturalmente, c'è un'auto
    for x in (22, 48):
        q.posa(sch & q.tondo(x, 84, 3.6), "buio", 0.2)
    for x in (12, 60):
        q.posa(rett(q, x, 92, x + 3, 130), "buio", 0.8)
    q.posa(q.y > 126, "buio", 1.0)
    for x, l, t in ((8, 40, 2.0), (112, 44, 2.4), (146, 40, 1.6), (62, 40, 1.6)):          # i tetti
        q.posa(q.forma((x - l / 2, 134), (x - l * 0.28, 123), (x + l * 0.22, 122.4), (x + l / 2, 134), dritta=True), "sera", t + 0.4), q.tratto([(x - l * 0.28, 123), (x, 121.8), (x + l * 0.22, 122.4)], 1.0, "aria", 7.6)
        q.posa(q.forma((x - l * 0.7, 134), (x + l * 0.7, 133), (x + l * 0.8, 150), (x - l * 0.8, 150)), "sera", t - 0.4), q.posa(rett(q, x + l * 0.4, 138, x + l * 0.52, 140.4), "fuoco", 4.0)
    neon(q, q.forma((126, 24), (150, 24), (150, 20), (164, 30), (150, 40), (150, 36), (126, 36), dritta=True) & ~q.forma((128, 26), (152, 26), (152, 24), (160.6, 30), (152, 36), (152, 34), (128, 34), dritta=True), "ambra", 4.2, 3, 1.8)
    neon(q, scritta(q, "CINE", 141, 27, 0), "fuoco", 4.2, 2.4, 1.6)


def frank(q):          # il capannone di montaggio: centine, lampade a campana, il muso di un quadrimotore in lavorazione
    q.posa(np.ones_like(q.m, bool), "sera", 1.4 + 1.6 * (q.y / H))
    for x in range(-20, 190, 34):
        q.tratto([(x, 0), (x + 17, 18)], 1.4, "sera", 4.0), q.tratto([(x + 17, 18), (x + 34, 0)], 1.4, "sera", 4.0)
    q.posa(rett(q, 0, 17, 168, 20), "sera", 4.6), q.posa(rett(q, 0, 17, 168, 18), "sera", 6.0)
    for x in (30, 140):
        q.posa(rett(q, x - 0.6, 20, x + 0.6, 30), "sera", 5.0)
        q.tocca(3.2 * sfuma(q.forma((x - 7, 36), (x + 7, 36), (x + 30, 120), (x - 30, 120), dritta=True), 4) * np.clip(1.2 - (q.y - 36) / 90, 0, 1), "sera")
        q.posa(q.forma((x - 2, 29), (x + 2, 29), (x + 8, 37), (x - 8, 37), dritta=True), "turchese", 1.4), q.posa(q.tondo(x, 37.4, 6.6, 1.7), "ambra", 5.4)
    muso = q.forma((168, 52), (146, 53), (126, 60), (113, 72), (108, 86), (112, 99), (126, 108), (148, 112), (170, 112), (170, 80))          # il muso di destra
    z = np.clip((q.y - 52) / 60, 0, 1)
    q.posa(muso, "acciaio", 5.6 - 5.4 * z ** 1.2 + 1.4 * campana((z - 0.26) / 0.07))
    for x in (124, 138, 152, 165):
        q.tocca(-1.4, "acciaio", muso & (np.abs(q.x - x - 4 * campana((q.y - 82) / 26)) < 0.5))
    q.posa(q.forma((128, 66), (143, 60), (160, 60), (160, 69), (144, 70), (131, 74), dritta=True), "buio", 1.6), q.posa(q.forma((131, 67), (142, 62.4), (142, 68.6), (133, 71.6), dritta=True), "aria", 7.0), q.posa(q.forma((144, 62), (150, 61.6), (150, 68), (144, 68.4), dritta=True), "aria", 8.4), q.posa(rett(q, 152, 61.6, 159, 68), "aria", 6.6)
    q.posa(rett(q, 108, 122, 168, 125), "ambra", 2.0), q.posa(rett(q, 108, 122, 168, 123), "ambra", 4.4)          # il ponteggio
    for x in (112, 136, 160):
        q.posa(rett(q, x, 112, x + 2, 166), "ambra", 1.6)
    q.posa(rett(q, 3, 74, 48, 122), "buio", 1.2)          # la bacheca dei turni
    q.posa(rett(q, 5, 76, 46, 120), "muro", 3.0)
    for i, (x, y, w, h, m, t) in enumerate(((8, 80, 14, 18, "ambra", 5.0), (26, 79, 16, 11, "acciaio", 5.6), (25, 94, 17, 22, "acciaio", 5.2), (9, 102, 12, 14, "rosa", 4.4))):
        q.posa(rett(q, x, y, x + w, y + h), m, t), q.posa(q.tondo(x + w / 2, y + 1, 1.0), "fuoco", 3.4)
        for j in range(3, h - 1, 3):
            q.posa(rett(q, x + 2, y + j, x + w - 2 - (j * 3 + i) % 5, y + j + 1), "buio", 2.4)


def andy(q):          # la lavagna: il quarto di miglio, scritto da chi lo studia prima di correrlo
    q.posa(np.ones_like(q.m, bool), "muro", 3.4), q.posa(rett(q, 0, 0, 168, 128), "lavagna", 2.4 + 0.9 * campana(np.hypot((q.x - 130) / 60, (q.y - 30) / 40)))
    rg = np.random.default_rng(21)
    for _ in range(10):          # gli aloni del cancellino
        x, y = rg.uniform(0, 168), rg.uniform(6, 112)
        q.tocca(0.9 * campana(np.hypot((q.x - x) / rg.uniform(14, 28), (q.y - y - 0.2 * (q.x - x)) / rg.uniform(3, 6))), "lavagna")
    for t, x, y in (("F  MA", 23, 12), ("402 M", 145, 12), ("389 CI", 144, 27)):
        q.posa(scritta(q, t, x, y, 0), "lavagna", 7.0)
    for y in (15, 18):          # l'uguale: nel carattere del gioco non c'è
        q.posa(rett(q, 16, y, 21, y + 1), "lavagna", 7.0)
    q.tratto([(8, 100), (8, 34)], 1.0, "lavagna", 6.6), q.tratto([(8, 100), (48, 100)], 1.0, "lavagna", 6.6)          # la curva di coppia
    q.tratto([(9, 78), (18, 52), (28, 43), (38, 49), (46, 68)], 1.2, "ambra", 4.2), q.tratto([(9, 97), (20, 84), (32, 68), (42, 58), (48, 60)], 1.2, "rosa", 4.0)
    for x0, y0, rr, n in ((138, 66, 17, 14), (156, 92, 11, 9)):          # due ingranaggi in presa
        a = np.arctan2(q.y - y0, q.x - x0)
        d = np.hypot(q.x - x0, q.y - y0)
        b = rr - 1.6 + 1.7 * np.sign(np.sin(a * n))
        q.posa(np.abs(d - b) < 0.62, "lavagna", 6.8), q.posa(np.abs(d - rr * 0.34) < 0.55, "lavagna", 6.4), q.posa(d < 0.9, "lavagna", 7.0)
    q.posa(scritta(q, "3 55", 146, 109, 0), "ambra", 4.4), q.posa(rett(q, 142, 115, 143, 118), "ambra", 4.4)
    q.posa(rett(q, 0, 126, 168, 132), "muro", 5.0), q.posa(rett(q, 0, 126, 168, 127.2), "muro", 7.4), q.ombra_di(rett(q, 0, 126, 168, 132), 0, 4, 1.4, 1.8, "muro")
    for x, m, t in ((20, "lavagna", 7.0), (32, "ambra", 4.6), (148, "lavagna", 7.0)):
        q.posa(rett(q, x, 124, x + 7, 126), m, t)


def william(q):          # una delle quarantadue: gli oblò accesi e l'insegna al neon
    q.posa(np.ones_like(q.m, bool), "sera", 2.6 + 1.4 * campana((q.x - 128) / 60))
    q.posa(rett(q, 0, 0, 168, 40), "buio", 1.4)
    neon(q, rett(q, 0, 41, 168, 42.8), "rosa", 3.2, 4, 2.0)
    neon(q, scritta(q, "WASH", 25, 9, 1), "turchese", 3.8, 3, 2.0), neon(q, scritta(q, "24 H", 146, 14, 0), "rosa", 4.0, 2.4, 1.6), neon(q, rett(q, 128, 8, 164, 27) & ~rett(q, 129.6, 9.6, 162.4, 25.4), "rosa", 3.0, 3, 1.2)
    for riga in range(3):
        for i, x in enumerate((17, 46, 122, 151)):
            y = 64 + riga * 36
            q.posa(rett(q, x - 14, y - 17, x + 14, y + 18), "acciaio", 2.4 + 0.07 * (q.x - x + 14) - 0.02 * (q.y - y)), q.posa(rett(q, x - 14, y - 17, x + 14, y - 16), "acciaio", 5.2), q.posa(rett(q, x + 13, y - 17, x + 14, y + 18), "buio", 1.0), q.posa(rett(q, x - 14, y + 17, x + 14, y + 18), "buio", 0.8)
            q.posa(rett(q, x - 11, y - 14, x + 2, y - 11.4), "buio", 1.0), q.posa(q.tondo(x + 8, y - 12.6, 1.5), "fuoco" if (i + riga) % 3 else "turchese", 4.2)
            q.posa(q.tondo(x, y + 3, 11), "acciaio", 5.2 + 0.08 * (q.x - x)), q.posa(q.tondo(x, y + 3, 9), "buio", 0.6)
            acceso = (i * 2 + riga) % 3 != 1
            if acceso:
                q.posa(q.tondo(x, y + 3, 8.2), "acqua", 2.4 + 0.10 * (q.y - y)), q.posa(q.tondo(x, y + 3, 8.2) & (np.abs(np.sin(np.arctan2(q.y - y - 3, q.x - x) * 1.5 + np.hypot(q.x - x, q.y - y - 3) * 0.5 + riga)) < 0.34), "rosa" if i % 2 else "ambra", 3.6)
            q.posa(q.tondo(x + 3.6, y - 0.6, 2.2, 1.2, -0.6), "acciaio", 6.4)
    q.tocca(-0.9, "acciaio"), q.tocca(1.4 * campana((q.y - 46) / 9), ("acciaio", "sera"))


def sfondo(nome):
    q = Tela(W, H, MATERIE)
    globals()[nome](q)
    q.tocca(-1.0 * campana(np.hypot((q.x - 84) / 40, (q.y - 96) / 48)))          # dietro alla testa un po' più buio: il viso stacca
    return q.pixel(TRAMA)
