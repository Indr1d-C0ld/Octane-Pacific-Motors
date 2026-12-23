#!/usr/bin/env python3
"""I ritratti dei piloti: busti di 168 × 164 pixel, girati di poco verso il sole che tramonta a destra.

  python3 tools/stile/ritratti.py                     rifà data/sprite/piloti.png e .fgl
  python3 tools/stile/ritratti.py --prova file.png    una tavola ingrandita, per guardare la mano

Ogni pilota ha cinque disegni: serio, ride, storto (quando perde), chiude gli occhi, parla. Le facce sono inventate. Si dipinge per campiture, dal fondo
verso chi guarda: capelli dietro, collo, giacca, viso, occhi, bocca, capelli davanti, accessori.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw

from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, SISTEMA, TERRA, USCITA, VERDE, c

W, H = 168, 164
CHIARA = [c(NUVOLE, 5), c(NUVOLE, 8), c(NUVOLE, 11), c(NUVOLE, 13), c(NUVOLE, 15)]      # dal fondo dell'ombra al colpo di luce
DORATA = [c(NUVOLE, 4), c(CIELO, 8), c(CIELO, 10), c(CIELO, 12), c(CIELO, 14)]
SCURA = [c(TERRA, 1), c(TERRA, 3), c(TERRA, 5), c(LUCI, 6), c(LUCI, 8)]
NERI = [c(SISTEMA, 6), c(ASFALTO, 1), c(ASFALTO, 4), c(ASFALTO, 8), c(CROMO, 10)]
BRUNI = [c(TERRA, 0), c(TERRA, 1), c(TERRA, 3), c(TERRA, 6), c(PAGLIA, 9)]
ROSSI = [c(TERRA, 1), c(TERRA, 3), c(TERRA, 6), c(TERRA, 9), c(PAGLIA, 12)]
BIONDI = [c(TERRA, 3), c(PAGLIA, 5), c(PAGLIA, 9), c(PAGLIA, 11), c(PAGLIA, 14)]
GRIGI = [c(ASFALTO, 2), c(ASFALTO, 6), c(ASFALTO, 10), c(NEUTRO, 10), c(NEUTRO, 14)]


def morbida(punti, chiusa=True, passi=8):
    """Una curva che passa per tutti i punti (Catmull-Rom)."""
    p = [np.array(q, float) for q in punti]
    n = len(p)
    u = []
    for i in range(n if chiusa else n - 1):
        a, b, d, e = (p[(i + k) % n] if chiusa else p[max(0, min(n - 1, i + k))] for k in (-1, 0, 1, 2))
        for j in range(passi):
            t = j / passi
            u.append(tuple(0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3)))
    return u if chiusa else u + [tuple(p[-1])]


class Busto:
    def __init__(self):
        self.im = Image.new("L", (W, H), 0)
        self.d = ImageDraw.Draw(self.im)

    def tinta(self, col, *punti):
        self.d.polygon(morbida(punti), fill=col)

    def spigoli(self, col, *punti):
        self.d.polygon(punti, fill=col)

    def tratto(self, col, *punti, s=1):
        self.d.line(morbida(punti, False), fill=col, width=s)

    def tondo(self, col, x, y, rx, ry=None):
        ry = ry or rx
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)

    def solo_su(self, dipingi, ammessi):
        """Dipinge, ma solo dove sotto c'è già una di quelle tinte: così un'ombra non esce dal viso."""
        prima = np.array(self.im)
        dipingi()
        dopo = np.array(self.im)
        dopo[~np.isin(prima, ammessi)] = prima[~np.isin(prima, ammessi)]
        self.im = Image.fromarray(dopo)
        self.d = ImageDraw.Draw(self.im)

    def trama(self, col, dove, *punti):
        """Una scacchiera sul confine fra due campiture."""
        m = Image.new("1", (W, H), 0)
        ImageDraw.Draw(m).polygon(morbida(punti), fill=1)
        a, m = np.array(self.im), np.array(m)
        yy, xx = np.mgrid[0:H, 0:W]
        a[m & ((xx + yy) % 2 == 0) & np.isin(a, dove)] = col
        self.im = Image.fromarray(a)
        self.d = ImageDraw.Draw(self.im)

    def contorno(self, col):
        a = np.array(self.im)
        s = np.pad(a > 0, 1)
        s[-1, :] = True
        dentro = s[:-2, 1:-1] & s[2:, 1:-1] & s[1:-1, :-2] & s[1:-1, 2:]
        a[(a > 0) & ~dentro] = col
        self.im = Image.fromarray(a)
        self.d = ImageDraw.Draw(self.im)


def ciocche(b, capelli, linee):
    """Ciocche: tratti chiari e scuri accostati, tutti nel verso del pettine."""
    for i, l in enumerate(linee):
        b.tratto(capelli[(3, 0, 2, 4, 0)[i % 5]], *l, s=2 if i % 5 in (0, 2) else 1)


def giacca(b, toni, camicia, tipo):
    o, a, m, l, h = toni
    b.tinta(o, (-6, 170), (2, 150), (26, 138), (56, 128), (84, 136), (112, 127), (142, 137), (164, 150), (176, 170))
    b.tinta(m, (-2, 172), (6, 152), (28, 141), (56, 131), (84, 140), (112, 130), (140, 140), (160, 152), (170, 172))
    b.tinta(a, (-2, 172), (6, 152), (28, 141), (40, 138), (34, 152), (30, 172))                       # la spalla sinistra è in ombra
    b.tinta(l, (118, 134), (140, 141), (158, 152), (164, 168), (152, 160), (134, 147))
    b.tratto(h, (120, 133), (141, 141), (159, 152), (165, 162), s=1)
    # apertura e camicia
    b.spigoli(camicia[0], (62, 128), (106, 126), (92, 170), (80, 170))
    b.spigoli(camicia[1], (84, 142), (104, 128), (93, 170), (85, 170))
    if tipo == "pelle":
        for s, x in ((-1, 62), (1, 108)):
            b.spigoli(o, (x, 122), (x + s * 26, 142), (x + s * 13, 146), (x + s * 20, 158), (x - s * 14, 172), (x - s * 24, 172))
            b.spigoli(m if s > 0 else a, (x + s * 1, 126), (x + s * 22, 142), (x + s * 9, 145), (x + s * 16, 157), (x - s * 13, 170), (x - s * 20, 170))
            b.tratto(h if s > 0 else l, (x + s * 2, 126), (x + s * 13, 135), (x + s * 22, 142), s=1), b.tratto(l, (x + s * 9, 146), (x + s * 16, 157), s=1)
            b.tondo(o, x + s * 15, 141, 2), b.tondo(c(CROMO, 13), x + s * 15 - 0.5, 140.5, 1)
        b.tratto(c(CROMO, 12), (128, 172), (124, 160), (128, 150), s=1), b.tratto(o, (130, 172), (126, 160), (130, 150), s=1)
    elif tipo == "jeans":
        for s, x in ((-1, 62), (1, 108)):
            b.spigoli(o, (x, 122), (x + s * 22, 138), (x + s * 14, 152), (x - s * 10, 146))
            b.spigoli(l if s > 0 else m, (x + s * 1, 126), (x + s * 19, 139), (x + s * 13, 149), (x - s * 7, 144))
            b.tratto(c(PAGLIA, 10), (x + s * 2, 129), (x + s * 16, 140), (x + s * 11, 147), s=1)
            b.spigoli(a, (x + s * 18, 156), (x + s * 40, 154), (x + s * 40, 170), (x + s * 18, 170)), b.tratto(c(PAGLIA, 10), (x + s * 18, 157), (x + s * 40, 155), s=1)
            b.tondo(c(PAGLIA, 12), x + s * 29, 161, 1.5)
    else:       # giubbotto da corsa, con le righe
        for s, x in ((-1, 62), (1, 108)):
            b.spigoli(o, (x, 121), (x + s * 14, 131), (x + s * 4, 146), (x - s * 16, 162), (x - s * 14, 148))
            b.spigoli(l if s > 0 else a, (x + s * 1, 125), (x + s * 11, 132), (x + s * 3, 143), (x - s * 12, 156), (x - s * 11, 147))
        b.spigoli(c(NEUTRO, 13), (124, 134), (131, 137), (126, 172), (118, 172)), b.spigoli(c(NEUTRO, 13), (134, 138), (137, 139.5), (133, 172), (129, 172))
        b.spigoli(c(NEUTRO, 9), (44, 134), (37, 137), (40, 172), (48, 172)), b.spigoli(c(NEUTRO, 9), (34, 138), (31, 139.5), (33, 172), (37, 172))


def occhio(b, x, y, largo, iride, pelle, umore, donna, vicino):
    """x al centro. `vicino`: l'occhio dalla parte di chi guarda, un poco più largo."""
    o = c(ASFALTO, 0)
    if umore == "chiusi":
        b.tratto(o, (x - largo, y + 1), (x, y + 4), (x + largo, y + 1), s=2)
        if donna:
            b.tratto(o, (x - largo, y + 1), (x - largo - 3, y + 3), s=1)
        return
    alto = 4.6 if umore != "storto" else 3.6
    b.tinta(pelle[1], (x - largo - 2, y + 1), (x, y - alto - 3), (x + largo + 2, y), (x, y + alto + 3))
    b.tinta(c(NEUTRO, 14), (x - largo, y + 1), (x - 2, y - alto), (x + largo - 2, y - alto + 1.5), (x + largo, y + 1), (x + 1, y + alto - 0.5))
    b.tinta(c(NEUTRO, 10), (x - largo, y + 1), (x - largo + 3, y - 2), (x - largo + 5, y + 3))
    b.tondo(o, x + 1.5, y, 3.9), b.tondo(c(*iride), x + 1.5, y + 0.4, 2.7), b.tondo(o, x + 1.5, y, 1.3)
    b.d.point([(x + 3, y - 2), (x + 4, y - 2), (x + 3, y - 1)], fill=c(SISTEMA, 1))
    # la palpebra di sopra è una linea piena, quella di sotto un'ombra
    b.tratto(o, (x - largo - 1, y + 1), (x - 3, y - alto - 0.5), (x + largo - 3, y - alto + 0.5), (x + largo + 1, y + 1), s=3 if donna else 2)
    b.tratto(pelle[1], (x - largo + 1, y + 3), (x + 1, y + alto + 1), (x + largo - 1, y + 2), s=1)
    if donna:
        s = -1 if vicino else 1
        b.tratto(o, (x + s * largo, y + 1), (x + s * (largo + 4), y - 2), s=2)


def bocca(b, pelle, umore, labbra, x=89, y=111):
    o = pelle[0]
    if umore == "ride":
        b.tinta(c(LUCI, 0), (x - 13, y - 3), (x, y - 1), (x + 12, y - 4), (x + 8, y + 5), (x, y + 8), (x - 8, y + 5))
        b.spigoli(c(NEUTRO, 14), (x - 11, y - 2), (x, y), (x + 10, y - 3), (x + 8, y + 2), (x, y + 3), (x - 8, y + 2))
        b.tratto(c(NEUTRO, 10), (x - 9, y + 2), (x, y + 4), (x + 8, y + 2), s=1)
        b.tratto(labbra or o, (x - 14, y - 4), (x - 4, y - 2), (x, y - 1), (x + 4, y - 2), (x + 13, y - 5), s=2)
        b.tratto(labbra or pelle[1], (x - 9, y + 6), (x, y + 9), (x + 8, y + 5), s=2)
        b.tratto(pelle[1], (x - 17, y - 9), (x - 17, y - 3), (x - 14, y + 2), s=1), b.tratto(pelle[1], (x + 15, y - 9), (x + 16, y - 4), (x + 13, y), s=1)
    elif umore == "storto":
        b.tratto(o, (x - 10, y + 3), (x - 3, y), (x + 5, y), (x + 11, y + 3), s=2)
        b.tratto(labbra or pelle[1], (x - 5, y + 5), (x + 1, y + 4), (x + 6, y + 5), s=2), b.tratto(pelle[3], (x - 3, y + 8), (x + 5, y + 8), s=1)
    elif umore == "parla":
        b.tinta(c(LUCI, 0), (x - 8, y), (x, y - 3), (x + 8, y - 1), (x + 5, y + 6), (x - 4, y + 6))
        b.spigoli(c(NEUTRO, 14), (x - 6, y - 1), (x + 6, y - 2), (x + 5, y + 1), (x - 5, y + 1))
        b.tratto(labbra or o, (x - 9, y), (x, y - 4), (x + 9, y - 1), s=2), b.tratto(labbra or pelle[1], (x - 5, y + 7), (x + 5, y + 6), s=2)
    else:
        b.tratto(o, (x - 11, y), (x - 2, y + 1), (x + 4, y), (x + 11, y - 2), s=2)
        b.tratto(labbra or pelle[1], (x - 6, y - 2), (x, y - 2), (x + 6, y - 3), s=1 if not labbra else 2), b.tratto(labbra or pelle[1], (x - 6, y + 4), (x + 1, y + 5), (x + 7, y + 3), s=2)
        b.tratto(pelle[3], (x - 3, y + 8), (x + 5, y + 7), s=1)


def viso(b, p, umore):
    pelle, m = p["pelle"], p.get("mascella", 0)          # -1 affilata, 1 quadrata
    donna = p.get("donna", False)
    o, bu, me, lu, su = pelle
    # collo, con l'ombra della mandibola
    k = 0 if donna or m < 0 else 1 + m
    b.tinta(o, (62 - k, 104), (106 + k, 102), (108 + k, 134), (86, 150), (58 - k, 134)), b.tinta(me, (65 - k, 106), (103 + k, 104), (105 + k, 132), (86, 146), (61 - k, 132))
    b.tinta(bu, (62 - k, 104), (104 + k, 104), (103 + k, 118), (92, 128), (78, 130), (60 - k, 126)), b.tinta(lu, (98 + k, 122), (103 + k, 118), (104 + k, 131), (94, 140))
    # l'orecchio di qua
    b.tinta(o, (54, 74), (46, 72), (43, 82), (47, 95), (54, 96)), b.tinta(me, (54, 76), (48, 74), (45, 82), (49, 93), (54, 94)), b.tratto(bu, (51, 78), (48, 82), (51, 88), s=2)
    # il viso
    def contorno(q):
        return ((56 - q, 60), (53 - q, 82), (55 - q - m, 98), (63 - 3 * m - q, 113 + m), (77 - 3 * m, 125 + q), (95 + 2 * m, 125 + q), (108 + 2 * m + q, 112 + m), (115 + q, 95), (117 + q, 78), (114 + q, 58), (98, 42), (70, 42))
    b.tinta(o, *contorno(1)), b.tinta(me, *contorno(-0.5))
    tutte = (bu, me, lu, su)
    def ombre():
        b.tinta(bu, (50, 50), (62, 48), (60, 74), (63, 92), (72, 108), (86, 119), (100, 120), (92, 132), (62, 126), (48, 100))
        b.tinta(bu, (62, 72), (70, 67), (84, 69), (86, 76), (76, 74), (66, 78))                                    # l'incavo degli occhi
        b.tinta(bu, (92, 72), (100, 67), (111, 69), (110, 74), (100, 73))
    b.solo_su(ombre, tutte)
    b.trama(bu, (me,), (56, 48), (70, 46), (66, 74), (70, 92), (80, 108), (94, 118), (80, 122), (58, 96))
    def luci():
        b.tinta(lu, (84, 48), (100, 47), (111, 58), (111, 66), (98, 64), (86, 66))                                   # fronte
        b.tinta(lu, (98, 90), (106, 86), (114, 84), (112, 97), (104, 102), (98, 98))                                 # zigomo
        b.tinta(lu, (84, 118), (90, 116), (98, 118), (94, 123), (86, 123))                                           # mento
        b.tinta(su, (100, 50), (110, 58), (111, 64), (104, 61)), b.tinta(su, (106, 89), (113, 86), (111, 95), (106, 96))
        b.tinta(lu, (68, 92), (76, 90), (80, 95), (73, 99))
    b.solo_su(luci, tutte)
    if p.get("lentiggini"):
        for x, y in ((66, 94), (70, 97), (73, 93), (77, 98), (100, 95), (104, 99), (107, 94), (103, 91), (96, 98), (110, 98), (69, 101)):
            b.d.point((x, y), fill=bu)
    # naso: il dorso in luce, l'ombra di qua, la narice
    b.tinta(bu, (86, 72), (90, 74), (89, 92), (86, 101), (79, 101), (82, 94), (86, 84)), b.tinta(lu, (91, 72), (94, 73), (97, 92), (98, 99), (91, 100), (90, 88))
    b.tratto(su, (93, 76), (95, 92), (95, 96), s=2), b.tratto(o, (80, 101), (85, 103), (91, 102), (98, 101), s=2 if not donna else 1)
    b.d.point([(84, 101), (85, 101), (94, 101), (95, 101)], fill=c(ASFALTO, 0))
    b.tratto(bu, (88, 104), (88, 107), s=1)
    # barba di un giorno, barba vera, baffi: sotto la bocca
    cap = p["capelli"]
    if p.get("ispida"):
        b.trama(bu, (me, lu), (56, 96), (66, 104), (76, 104), (90, 105), (104, 104), (114, 94), (110, 113), (96, 126), (76, 126), (62, 114))
    if p.get("barba"):
        b.tinta(cap[1], (54, 88), (60, 100), (70, 104), (88, 103), (106, 103), (116, 88), (116, 104), (108, 120), (96, 131), (76, 131), (62, 120))
        b.tinta(cap[2], (92, 104), (108, 103), (115, 92), (114, 104), (106, 119), (95, 128), (90, 122)), b.tinta(me, (76, 107), (89, 105), (102, 106), (100, 116), (89, 119), (78, 116))
        for i in range(9):
            b.tratto(cap[(0, 3)[i % 2]], (64 + i * 5.5, 118 - abs(i - 4)), (66 + i * 5, 127 - abs(i - 4) * 1.4), s=1)
    # sopracciglia
    giu = 3 if umore == "storto" else -2 if umore == "ride" else 0
    s = 2 if donna else 4
    b.tratto(cap[1] if cap is not GRIGI else cap[1], (62, 70 + giu * 0.2), (71, 65.5), (83, 69 + giu), s=s), b.tratto(cap[1], (93, 69 + giu), (102, 65), (112, 68 + giu * 0.2), s=s)
    occhio(b, 74, 79, 8.5, p["iride"], pelle, umore, donna, True), occhio(b, 102, 78, 7.2, p["iride"], pelle, umore, donna, False)
    if p.get("ombretto"):
        b.solo_su(lambda: (b.tratto(c(*p["ombretto"]), (66, 75), (74, 71), (82, 75), s=2), b.tratto(c(*p["ombretto"]), (95, 74), (102, 70), (109, 74), s=2)), tutte)
    bocca(b, pelle, umore, p.get("labbra") and c(*p["labbra"]))
    if p.get("baffi"):
        b.tinta(cap[1], (72, 110), (78, 104), (88, 103), (99, 103), (106, 108), (98, 108), (88, 107), (80, 109)), b.tratto(cap[3], (90, 104), (98, 104), (103, 107), s=1), b.tratto(cap[2], (76, 107), (82, 105), s=1)


# ------------------------------------------------------------------------------------------------------------------------- i sette

def milo(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        return
    b.tinta(cap[1], (50, 84), (47, 66), (52, 52), (66, 50), (62, 62), (58, 74), (56, 88)), ciocche(b, cap, [((52, 80), (51, 68), (56, 56)), ((55, 82), (55, 70), (60, 58))])
    b.tinta(cap[2], (62, 54), (78, 50), (100, 50), (116, 56), (112, 62), (104, 58), (98, 65), (90, 58), (82, 67), (76, 59), (67, 68))
    ciocche(b, cap, [((70, 54), (68, 62)), ((78, 54), (74, 60)), ((88, 54), (84, 63)), ((97, 54), (99, 62)), ((106, 55), (110, 60))])
    # il berretto con la visiera alzata
    R = [c(LUCI, 0), c(LUCI, 1), c(LUCI, 3), c(LUCI, 4), c(LUCI, 5)]
    b.tinta(R[0], (44, 60), (45, 38), (58, 20), (82, 12), (106, 18), (120, 36), (121, 56), (100, 50), (70, 50)), b.tinta(R[2], (47, 57), (48, 39), (60, 23), (82, 15), (104, 21), (117, 37), (118, 53), (100, 47), (70, 47))
    b.tinta(R[1], (47, 57), (48, 39), (60, 23), (70, 19), (62, 34), (60, 49)), b.tinta(R[3], (96, 20), (108, 26), (116, 39), (117, 50), (108, 47), (106, 32))
    b.tratto(R[0], (83, 14), (80, 30), (80, 47), s=1), b.tratto(R[0], (100, 19), (106, 32), (107, 48), s=1), b.tondo(R[4], 83, 14, 2)
    b.tinta(c(NEUTRO, 13), (78, 26), (92, 24), (104, 30), (103, 43), (82, 43)), b.tinta(c(NEUTRO, 9), (78, 26), (82, 26), (86, 43), (81, 43))
    b.d.text((84, 29), "8", fill=c(LUCI, 2)), b.d.text((90, 29), "9", fill=c(LUCI, 2))
    b.tinta(R[0], (56, 53), (84, 44), (120, 48), (133, 57), (122, 60), (100, 53), (72, 55)), b.tinta(R[3], (60, 52), (86, 46), (118, 50), (129, 56), (120, 57), (100, 51), (74, 53))
    b.tratto(R[4], (90, 47), (116, 50), (128, 56), s=1)


def dora(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        for x, y, r in ((44, 66, 14), (39, 84, 14), (42, 102, 13), (50, 116, 11), (122, 64, 13), (128, 82, 13), (125, 100, 12), (118, 113, 9)):
            b.tondo(cap[0], x, y, r)
        for i, (x, y, r) in enumerate(((44, 66, 12), (39, 84, 12), (42, 102, 11), (50, 116, 9), (122, 64, 11), (128, 82, 11), (125, 100, 10), (118, 113, 7))):
            b.tondo(cap[1 if i < 4 else 2], x, y, r)
            b.tratto(cap[3], (x - r * 0.6, y - r * 0.2), (x, y - r * 0.7), (x + r * 0.6, y - r * 0.2), s=2), b.tratto(cap[2 if i < 4 else 4], (x - r * 0.4, y + r * 0.4), (x + r * 0.1, y), (x + r * 0.6, y + r * 0.3), s=1)
        return
    for i, (x, y, r) in enumerate(((54, 52, 10), (64, 48, 9), (76, 50, 9), (89, 48, 9), (102, 50, 9), (113, 55, 9))):
        b.tondo(cap[0], x, y, r), b.tondo(cap[1 if i < 2 else 2], x, y, r - 1.5), b.tratto(cap[3], (x - 5, y), (x, y - 5), (x + 5, y - 1), s=2), b.tratto(cap[4 if i > 2 else 3], (x - 2, y + 3), (x + 2, y), (x + 5, y + 3), s=1)
    # il foulard a pois annodato in cima
    F = [c(LUCI, 0), c(LUCI, 2), c(LUCI, 3), c(LUCI, 4), c(LUCI, 5)]
    b.tinta(F[0], (43, 50), (50, 30), (68, 18), (90, 15), (110, 22), (124, 40), (126, 52), (108, 44), (84, 40), (60, 44)), b.tinta(F[2], (46, 47), (52, 32), (69, 21), (90, 18), (108, 24), (121, 41), (122, 48), (107, 41), (84, 37), (60, 41))
    b.tinta(F[1], (46, 47), (52, 32), (66, 22), (62, 34), (60, 41)), b.tinta(F[3], (104, 24), (118, 38), (121, 46), (110, 41))
    for x, y in ((56, 38), (64, 29), (72, 35), (78, 24), (87, 31), (95, 22), (100, 33), (108, 28), (113, 38)):
        b.tondo(c(NEUTRO, 14), x, y, 1.6)
    b.tinta(F[0], (82, 20), (64, 4), (58, 14), (74, 22)), b.tinta(F[2], (80, 19), (65, 7), (62, 13), (74, 20)), b.tinta(F[0], (88, 20), (108, 3), (113, 13), (96, 22)), b.tinta(F[3], (90, 19), (107, 6), (110, 12), (96, 20)), b.tondo(F[0], 85, 19, 5), b.tondo(F[3], 85.5, 18.5, 3.2)


def luna(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        b.tinta(cap[0], (46, 40), (34, 80), (30, 120), (26, 150), (60, 146), (66, 110), (108, 110), (116, 146), (146, 148), (138, 112), (132, 74), (122, 40), (84, 24))
        b.tinta(cap[1], (48, 42), (37, 80), (33, 120), (30, 147), (58, 143), (62, 110), (58, 70)), b.tinta(cap[2], (120, 42), (129, 76), (135, 112), (142, 145), (118, 143), (112, 110), (114, 70))
        ciocche(b, cap, [((44, 60), (38, 96), (35, 142)), ((49, 64), (44, 100), (42, 143)), ((52, 80), (50, 110), (49, 142)), ((56, 90), (55, 115), (54, 141)), ((121, 58), (128, 96), (134, 143)), ((119, 70), (123, 104), (127, 143)), ((116, 90), (118, 116), (121, 142)), ((125, 62), (133, 100), (139, 143))])
        return
    b.tinta(cap[0], (44, 88), (43, 58), (54, 32), (84, 20), (110, 28), (124, 52), (124, 84), (117, 66), (104, 46), (88, 42), (72, 50), (60, 64), (54, 86))
    b.tinta(cap[2], (46, 84), (46, 58), (57, 34), (84, 23), (108, 31), (121, 53), (121, 74), (115, 60), (103, 43), (87, 39), (70, 47), (58, 62), (52, 84)), b.tinta(cap[1], (46, 84), (46, 58), (56, 36), (66, 34), (58, 52), (54, 70), (51, 84))
    ciocche(b, cap, [((50, 78), (53, 56), (68, 38), (86, 32)), ((55, 70), (62, 52), (78, 40)), ((88, 28), (104, 36), (115, 52)), ((90, 35), (106, 44), (118, 64)), ((60, 38), (74, 29), (90, 26))])
    # la fascia turchese e gli occhiali rialzati
    b.tratto(c(MARE, 2), (46, 60), (56, 42), (84, 31), (108, 39), (121, 57), s=7), b.tratto(c(SISTEMA, 12), (46, 59), (56, 42), (84, 31), (108, 39), (121, 56), s=5), b.tratto(c(SISTEMA, 10), (86, 30), (108, 37), (120, 53), s=1)


def axel(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        return
    b.tinta(cap[1], (51, 84), (48, 62), (52, 48), (62, 46), (58, 62), (57, 82))
    b.spigoli(cap[0], (47, 60), (48, 34), (54, 24), (108, 20), (120, 30), (121, 60), (114, 60), (111, 46), (64, 48), (58, 62)), b.spigoli(cap[2], (50, 58), (51, 36), (56, 27), (107, 23), (117, 32), (118, 55), (113, 48), (108, 43), (64, 45), (57, 58))
    b.spigoli(cap[1], (50, 58), (51, 36), (56, 27), (64, 27), (62, 44), (57, 58)), b.spigoli(cap[3], (92, 25), (107, 23), (117, 32), (118, 50), (110, 40), (96, 34))
    for i in range(16):
        x = 54 + i * 4
        b.tratto(cap[(3, 1, 4, 2)[i % 4]], (x, 40), (x + 1, 28 - i * 0.2), s=1), b.tratto(cap[1], (x + 2, 44), (x + 2, 38), s=1)
    if umore in ("serio", "chiusi"):
        b.tratto(c(PAGLIA, 13), (99, 109), (117, 104), s=2), b.tratto(c(TERRA, 5), (99, 110), (108, 108), s=1)      # lo stecchino


def nina(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        b.tinta(cap[0], (44, 40), (36, 78), (34, 112), (58, 118), (64, 90), (108, 90), (112, 116), (136, 110), (133, 74), (122, 38), (84, 18))
        b.tinta(cap[1], (47, 42), (39, 78), (38, 109), (56, 114), (60, 80)), b.tinta(cap[1], (120, 42), (130, 76), (132, 107), (114, 112), (112, 80))
        ciocche(b, cap, [((45, 60), (42, 84), (42, 108)), ((50, 64), (47, 88), (48, 111)), ((123, 58), (127, 84), (127, 107)), ((119, 64), (121, 90), (120, 110))])
        return
    b.tinta(cap[0], (45, 92), (43, 56), (54, 28), (84, 16), (112, 24), (125, 52), (125, 88), (118, 66), (115, 60), (100, 61), (80, 63), (60, 64), (56, 92))
    b.tinta(cap[1], (48, 88), (46, 56), (56, 31), (84, 19), (110, 27), (122, 53), (122, 78), (116, 57), (100, 58), (80, 60), (58, 61), (53, 88))
    ciocche(b, cap, [((62, 58), (64, 40), (80, 26)), ((70, 58), (73, 42), (86, 28)), ((79, 58), (82, 42), (91, 28)), ((90, 57), (92, 42), (97, 30)), ((100, 56), (103, 42), (104, 32)), ((110, 55), (113, 44), (111, 34))])
    b.tratto(cap[4], (84, 24), (100, 26), (110, 33), s=2), b.tratto(cap[3], (56, 46), (66, 32), (78, 26), s=2)
    for x, y in ((49, 101), (120, 98)):                    # i cerchi alle orecchie
        b.d.ellipse([x - 5, y - 2, x + 5, y + 10], outline=c(PAGLIA, 12), width=2)


def rex(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        return
    b.tinta(cap[1], (50, 74), (47, 62), (54, 48), (64, 50), (60, 66), (60, 96), (54, 100)), b.tinta(cap[1], (113, 58), (120, 60), (119, 84), (114, 92))          # le basette
    b.tinta(cap[0], (45, 66), (42, 40), (52, 22), (72, 14), (98, 6), (122, 12), (132, 30), (124, 44), (117, 52), (110, 46), (92, 44), (74, 50), (62, 60), (56, 72))
    b.tinta(cap[1], (48, 62), (45, 41), (54, 25), (73, 17), (98, 9), (120, 14), (129, 30), (120, 41), (108, 42), (90, 41), (72, 47), (60, 57), (54, 66)), b.tinta(cap[2], (72, 30), (90, 17), (110, 14), (124, 22), (124, 33), (106, 28), (88, 32))
    ciocche(b, cap, [((52, 52), (60, 36), (80, 26), (104, 18)), ((56, 56), (66, 42), (86, 34), (112, 28)), ((62, 52), (74, 42), (94, 38), (118, 36)), ((90, 14), (108, 11), (120, 17)), ((50, 44), (56, 32), (70, 22))])
    b.tratto(cap[4], (96, 17), (110, 16), (121, 23), s=2), b.tratto(cap[4], (72, 24), (84, 19), s=1)
    if umore in ("serio", "chiusi"):
        b.spigoli(c(NEUTRO, 14), (100, 108), (119, 112), (119, 115), (100, 111)), b.spigoli(c(LUCI, 5), (119, 112), (122, 112), (122, 115), (119, 115))
        b.tratto(c(NUVOLE, 5), (123, 110), (128, 100), (124, 90), (131, 78), (128, 68), s=1), b.tratto(c(NUVOLE, 5), (126, 106), (132, 96), (129, 86), s=1)


def vega(b, p, umore, davanti):
    cap = p["capelli"]
    if not davanti:
        b.tinta(cap[0], (46, 50), (40, 84), (42, 116), (60, 120), (62, 80)), b.tinta(cap[1], (48, 52), (43, 84), (45, 112), (57, 115), (59, 80)), ciocche(b, cap, [((48, 66), (46, 90), (48, 112)), ((53, 70), (51, 92), (53, 113))])
        return
    b.tinta(cap[0], (47, 82), (43, 52), (52, 28), (76, 17), (102, 18), (118, 32), (122, 58), (118, 70), (113, 54), (102, 42), (82, 40), (66, 48), (58, 62), (55, 82))
    b.tinta(cap[1], (50, 78), (46, 52), (55, 31), (77, 20), (101, 21), (115, 34), (119, 56), (112, 46), (102, 39), (82, 37), (64, 45), (55, 60), (52, 78)), b.tinta(cap[2], (84, 22), (101, 22), (114, 35), (117, 48), (104, 37), (88, 34))
    ciocche(b, cap, [((52, 66), (56, 44), (72, 30), (94, 25)), ((56, 58), (64, 40), (82, 31), (104, 32)), ((80, 24), (100, 25), (113, 38)), ((52, 50), (60, 34), (76, 25)), ((86, 36), (102, 37), (113, 48))])
    b.tinta(c(NEUTRO, 13), (57, 62), (62, 44), (74, 32), (80, 32), (69, 46), (61, 64)), b.tratto(c(NEUTRO, 15), (60, 58), (66, 45), (76, 34), s=1)          # la ciocca bianca
    # gli occhiali da aviatore: quando perde li abbassa
    if umore != "storto":
        for x0, x1 in ((62, 87), (93, 114)):
            b.tinta(c(PAGLIA, 11), (x0, 72), (x1, 71), (x1 - 1, 84), (x1 - 7, 91), (x0 + 6, 91), (x0, 82)), b.tinta(c(ASFALTO, 1), (x0 + 2, 74), (x1 - 2, 73), (x1 - 3, 83), (x1 - 8, 89), (x0 + 7, 89), (x0 + 2, 81))
            b.tinta(c(CIELO, 4), (x0 + 3, 82), (x1 - 4, 81), (x1 - 9, 88), (x0 + 8, 88)), b.tratto(c(CIELO, 9), (x0 + 5, 84), (x1 - 6, 83), s=1), b.tratto(c(PAGLIA, 13), (x1 - 9, 76), (x1 - 13, 82), s=2)
        b.tratto(c(PAGLIA, 13), (86, 74), (90, 72), (94, 74), s=2), b.tratto(c(PAGLIA, 9), (62, 74), (52, 76), s=2)


SETTE = {
    "milo": dict(disegna=milo, pelle=CHIARA, capelli=ROSSI, iride=(VERDE, 9), mascella=-1, lentiggini=True, giacca=([c(MARE, 1), c(MARE, 3), c(MARE, 5), c(MARE, 7), c(MARE, 10)], (c(NEUTRO, 10), c(NEUTRO, 14)), "jeans")),
    "dora": dict(disegna=dora, donna=True, pelle=DORATA, capelli=BRUNI, iride=(TERRA, 6), labbra=(LUCI, 3), giacca=([c(CIPRESSO, 1), c(CIPRESSO, 3), c(CIPRESSO, 5), c(CIPRESSO, 7), c(CIPRESSO, 10)], (c(PAGLIA, 9), c(PAGLIA, 12)), "jeans")),
    "luna": dict(disegna=luna, donna=True, pelle=CHIARA, capelli=BIONDI, iride=(MARE, 8), labbra=(CIELO, 8), ombretto=(MARE, 8), mascella=-1, giacca=([c(CIELO, 0), c(CIELO, 2), c(CIELO, 4), c(CIELO, 6), c(CIELO, 9)], (c(ASFALTO, 1), c(ASFALTO, 3)), "pelle")),
    "axel": dict(disegna=axel, pelle=CHIARA, capelli=BIONDI, iride=(MARE, 9), mascella=2, ispida=True, giacca=([c(MARE, 0), c(MARE, 2), c(MARE, 4), c(MARE, 6), c(MARE, 9)], (c(NEUTRO, 11), c(NEUTRO, 14)), "corsa")),
    "nina": dict(disegna=nina, donna=True, pelle=SCURA, capelli=NERI, iride=(PAGLIA, 8), labbra=(LUCI, 2), ombretto=(PAGLIA, 10), giacca=([c(TERRA, 2), c(PAGLIA, 6), c(PAGLIA, 9), c(PAGLIA, 11), c(PAGLIA, 14)], (c(ASFALTO, 1), c(ASFALTO, 3)), "corsa")),
    "rex": dict(disegna=rex, pelle=DORATA, capelli=NERI, iride=(TERRA, 5), mascella=2, ispida=True, baffi=True, giacca=([c(SISTEMA, 6), c(ASFALTO, 1), c(ASFALTO, 3), c(ASFALTO, 6), c(CROMO, 11)], (c(NEUTRO, 10), c(NEUTRO, 14)), "pelle")),
    "vega": dict(disegna=vega, pelle=DORATA, capelli=NERI, iride=(CROMO, 9), mascella=1, barba=True, giacca=([c(LUCI, 0), c(LUCI, 1), c(LUCI, 2), c(LUCI, 3), c(LUCI, 5)], (c(ASFALTO, 1), c(ASFALTO, 3)), "pelle")),
}
UMORI = ("serio", "ride", "storto", "chiusi", "parla")


def ritratto(nome, umore):
    p, b = SETTE[nome], Busto()
    p["disegna"](b, p, umore, False)
    giacca_dopo = p["giacca"]
    viso(b, p, umore)
    collo = np.array(b.im)                                   # la giacca copre il collo ma non il mento
    b2 = Busto()
    giacca(b2, *giacca_dopo)
    g = np.array(b2.im)
    yy, xx = np.mgrid[0:H, 0:W]
    scollo = (yy < 150) & (np.abs(xx - 85) < (150 - yy) * 0.62 + 2)
    mento = yy < 127
    sopra = (g > 0) & ~(scollo & (collo > 0) & (mento | (yy < 142)))
    b.im = Image.fromarray(np.where(sopra, g, collo).astype(np.uint8))
    b.d = ImageDraw.Draw(b.im)
    p["disegna"](b, p, umore, True)
    b.contorno(c(ASFALTO, 0))
    return np.array(b.im)


def main():
    from fogli import impagina, salva
    elenco = [(n, u) for n in SETTE for u in UMORI]
    foglio, posti = impagina([ritratto(*q) for q in elenco])
    salva(foglio, PAL, USCITA / "piloti.png")
    righe = ["# nome misura  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    righe += [f"{n}_{u} 1 {x} {y} {W} {H} {W // 2} {H}" for (n, u), (x, y) in zip(elenco, posti)]
    (USCITA / "piloti.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(SETTE)} piloti, {len(elenco)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        t = np.full((H * 2, W * 4), c(CIELO, 5), np.uint8)
        umore = sys.argv[3] if len(sys.argv) > 3 else "serio"
        for i, n in enumerate(SETTE):
            a, z = ritratto(n, umore), t[i // 4 * H : i // 4 * H + H, i % 4 * W : i % 4 * W + W]
            z[a > 0] = a[a > 0]
        a, z = ritratto("vega", "storto"), t[H:, 3 * W :]
        z[a > 0] = a[a > 0]
        Image.fromarray(PAL[t]).resize((W * 12, H * 6), 0).save(sys.argv[2])
    else:
        main()
