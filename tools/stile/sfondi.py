"""Che cosa c'è dietro a ogni pilota nel ritratto: sette angoli di Pacific al tramonto o di sera, più scuri e più calmi del viso."""
from math import cos, pi, sin

import numpy as np

from paesaggio import ASFALTO, CIELO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, SISTEMA, TERRA, c, lettere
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
MATERIE = dict(aria=ARIA, sera=SERA, buio=BUIO, muro=MURO, acqua=ACQUA, ambra=AMBRA, rosa=ROSA, turchese=VERDEMARE, fuoco=FUOCO, acciaio=ACCIAIO)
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


def sfondo(nome):
    q = Tela(W, H, MATERIE)
    globals()[nome](q)
    q.tocca(-1.0 * campana(np.hypot((q.x - 84) / 40, (q.y - 96) / 48)))          # dietro alla testa un po' più buio: il viso stacca
    return q.pixel(TRAMA)
