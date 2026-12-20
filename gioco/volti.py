"""Ritratti Club. Griglia del busto 80 × 60, animazione per piani indicizzati."""

from functools import lru_cache
import pygame as pg
import arte
from arte import R, P, L, E, C, pal

# Taglio, tinta, incarnato, mascella, sopracciglio, sorriso, giacca, particolari.
# Gli ultimi due busti sono le compagne nei due ritratti doppi.
cards = [
    ("pompa", 0, 1, 1, 2, 1, 48, "fumo"),
    ("onda", 1, 0, 2, 1, 2, 64, "occhiali"),
    ("ciuffo", 4, 0, -1, 2, -1, 96, "alta"),
    ("raso", 0, 1, 2, 3, -1, 32, "riga"),
    ("corto", 0, 3, 2, 2, 0, 32, "fumo"),
    ("texas", 1, 1, 1, 1, 0, 48, "baffi"),
    ("ricci", 0, 0, -1, 0, 2, 48, "sciarpa"),
    ("pompa", 1, 1, 0, 2, 0, 64, "sole"),
    ("onda", 0, 0, 1, 0, 2, 80, "alta"),
    ("ciuffo", 1, 1, 0, 2, 0, 48, "riga"),
    ("corto", 0, 1, 2, 1, 2, 96, "quadri"),
    ("ciuffo", 0, 0, -1, 2, -1, 96, "sole"),
    ("ricci", 2, 1, 1, 0, 2, 80, "lentiggini"),
    ("militare", 0, 2, 2, 3, -1, 32, "cicatrice"),
    ("pompa", 0, 1, 1, 1, 0, 48, "baffi"),
    ("raso", 1, 1, 0, 2, 1, 48, "riga"),
    ("ricci", 0, 3, 1, 1, 2, 96, "quadri"),
    ("casco", 1, 0, -2, 1, 1, 32, "donna"),
    ("cresta", 0, 1, -1, 3, -1, 96, "alta"),
    ("berretto", 1, 0, 0, 1, 2, 96, "quadri"),
    ("onda", 0, 1, 2, 2, 1, 32, "fumo"),
    ("pompa", 0, 1, 1, 2, 1, 96, "re fumo"),
    ("onda", 0, 1, 1, 1, 0, 96, "barba"),
    ("ricci", 0, 3, -1, 1, 2, 32, "alta"),
    ("ciuffo", 0, 1, 0, 2, 0, 96, "lentiggini"),
    ("casco", 0, 0, -1, 1, 2, 96, "donna"),
    ("ricci", 0, 2, 1, 2, 1, 64, "quadri"),
    ("pompa", 0, 1, 2, 2, -1, 32, "riga"),
    ("lungo", 0, 0, -2, 1, 1, 80, "donna fascia"),
    ("militare", 0, 2, 1, 1, -1, 96, "barba"),
    ("ciuffo", 0, 0, -1, 1, 1, 96, "occhiali"),
    ("raso", 0, 1, 2, 0, 2, 64, "baffi"),
    ("corto", 1, 2, 1, 3, 0, 32, "fumo"),
    ("onda", 0, 1, 0, 2, -1, 96, "alta"),
    ("pompa", 0, 0, 0, 1, 2, 96, "occhiali"),
    ("militare", 0, 2, -1, 2, -1, 32, "riga"),
    ("corto", 0, 1, 2, 2, -1, 96, "sole"),
    ("pompa", 0, 3, 2, 2, 1, 48, "baffi"),
    ("raso", 0, 1, 2, 1, 1, 32, "baffi"),
    ("raccolto", 1, 0, -2, 1, 0, 80, "donna"),
    ("lungo", 0, 1, -2, 2, 1, 32, "donna"),
    ("casco", 3, 0, -1, 2, 1, 48, "donna"),
    ("berretto", 2, 0, 0, 0, 2, 96, "lentiggini"),
    ("pompa", 0, 2, 1, 3, 0, 32, "re"),
    ("lungo", 1, 1, -1, 1, 2, 80, "donna fascia"),
    ("lungo", 3, 0, -2, 1, 1, 48, "donna"),
]
skin = [
    (64, 126, 21, 23, 41, 73, 11),
    (64, 44, 126, 22, 23, 42, 73),
    (32, 64, 65, 66, 126, 23, 41),
    (15, 32, 64, 65, 66, 126, 23),
]
hair = [
    (15, 1, 3, 5, 8),
    (15, 64, 65, 66, 68),
    (32, 65, 67, 69, 71),
    (65, 67, 70, 72, 74),
    (2, 5, 8, 10, 12),
]


def path(c, *points):
    pg.draw.lines(arte.s, c, False, points)


def jacket(base, trim, jaw, shade):
    o, a, b, c, d, e, f = shade
    P(0, (0, 60), (5, 54), (24, 46), (28, 43), (48, 42), (54, 47), (72, 54), (79, 60))
    P(base + 2, (2, 59), (8, 54), (27, 46), (47, 45), (69, 54), (76, 59))
    for sign, x in [(1, 8), (-1, 68)]:
        P(
            base + 5,
            (x - 4 * sign, 59),
            (x, 55),
            (x + 14 * sign, 49),
            (x + 9 * sign, 56),
        )
        L(x, 55, x + 14 * sign, 49, base + 8)
        L(x + 6 * sign, 57, x + 14 * sign, 54, base + 6)
        if "quadri" in trim:
            for n in range(3):
                R(x + sign * (n * 6), 55 - n * 2, 2, 7 + n * 2, 9)
            R(min(x, x + 15 * sign), 56, 16, 2, 10)
        if "riga" in trim or "re" in trim:
            for n in (0, 3):
                L(x + sign * (3 + n), 59, x + sign * (10 + n), 52, 11 if not n else 38)
    P(a, (28, 33), (47, 37), (49, 49), (42, 59), (27, 49))
    P(c, (28, 37), (34, 42), (47, 48), (42, 56), (28, 47))
    P(d, (29, 42), (35, 46), (39, 53), (30, 48))
    P(1, (24, 45), (40, 56), (51, 45), (55, 50), (48, 59), (33, 59))
    path(10, (26, 46), (41, 57), (51, 46))
    for x, s in [(26, -1), (50, 1)]:
        P(
            base + 4,
            (x, 42),
            (x + 10 * s, 50),
            (x + 5 * s, 52),
            (x + 10 * s, 58),
            (x + 4 * s, 59),
            (x - s * 9, 59),
        )
        path(base + 9, (x, 43), (x + s * 8, 50), (x + s * 3, 52), (x + s * 8, 58))
        L(x, 45, x - 8 * s, 59, base + 1)
        C(x + 2 * s, 50, 2, 1)
        R(x + 2 * s - 1, 49, 2, 1, 10)
    if "sciarpa" in trim:
        P(36, (25, 45), (40, 54), (55, 46), (50, 58), (28, 57))
        L(30, 50, 46, 57, 39)
        R(36, 55, 7, 5, 37)


def coiffure(style, h, trim):
    o, a, b, c, d = h
    # Ciocche a gradini e riflessi del neon.
    if style == "militare":
        P(
            o,
            (20, 24),
            (21, 13),
            (26, 8),
            (46, 7),
            (54, 13),
            (55, 22),
            (49, 14),
            (33, 14),
            (26, 23),
        )
        for x in range(23, 51, 2):
            L(x, 12, x + 1, 9 + x % 3, b)
    elif style == "onda":
        P(
            o,
            (21, 23),
            (15, 21),
            (18, 15),
            (14, 10),
            (24, 9),
            (31, 3),
            (44, 4),
            (53, 8),
            (57, 13),
            (54, 17),
            (46, 13),
            (36, 13),
            (28, 21),
            (26, 26),
        )
        for n in range(4):
            path(
                c if n == 1 else b,
                (18 + n, 13 + n),
                (25 + n, 12 + n),
                (34 + n, 6 + n),
                (46 + n, 7 + n),
                (52 + n, 11 + n),
            )
        path(c, (17, 19), (23, 17), (28, 16))
        R(36, 6, 6, 1, d)
    elif style == "corto":
        P(
            o,
            (20, 24),
            (16, 17),
            (21, 15),
            (19, 12),
            (30, 6),
            (44, 8),
            (53, 11),
            (54, 18),
            (45, 14),
            (33, 16),
            (28, 22),
            (25, 26),
        )
        for n in range(3):
            path(
                c if n == 0 else b, (21, 14 + n * 2), (31, 8 + n * 2), (46, 10 + n * 2)
            )
        L(23, 18, 26, 24, b)
    elif style == "raso":
        P(
            o,
            (20, 24),
            (19, 12),
            (23, 7),
            (48, 6),
            (55, 11),
            (55, 20),
            (50, 14),
            (30, 15),
            (26, 26),
        )
        for x in range(22, 52, 2):
            L(x, 11, x + 1, 7 + x % 3, c if x % 6 == 0 else b)
        L(23, 7, 48, 6, c)
    elif style == "ricci":
        for n, (x, y) in enumerate(
            [
                (22, 19),
                (21, 14),
                (24, 10),
                (28, 7),
                (33, 7),
                (38, 6),
                (43, 7),
                (48, 9),
                (52, 12),
                (54, 16),
            ]
        ):
            C(x, y, 6, o)
            C(x - 1, y - 1, 4, a)
            L(x - 3, y - 3, x, y - 4, c)
            R(x - 2, y - 2, 2, 1, b)
            if n % 2:
                R(x + 1, y + 1, 3, 1, b)
    elif style == "cresta":
        P(
            o,
            (21, 23),
            (17, 11),
            (24, 14),
            (22, 5),
            (30, 10),
            (33, 1),
            (39, 7),
            (47, 1),
            (46, 7),
            (58, 5),
            (51, 15),
            (34, 14),
            (26, 22),
        )
        for x in range(26, 49, 6):
            L(x, 12, x + 4, 6, c)
    elif style in ("lungo", "casco", "raccolto"):
        P(
            o,
            (19, 28),
            (16, 16),
            (22, 7),
            (35, 2),
            (47, 4),
            (56, 12),
            (57, 26),
            (51, 19),
            (46, 11),
            (39, 15),
            (29, 18),
            (22, 28),
        )
        for n in range(4):
            path(
                c if n == 1 else b,
                (19 + n, 20 + n),
                (23 + n, 11 + n),
                (35 + n, 5 + n),
                (45 + n, 6 + n),
            )
        path(c, (48, 8), (54, 14), (55, 19))
        if style == "casco":
            P(a, (17, 19), (26, 19), (24, 34), (28, 42), (14, 39), (16, 32))
            L(19, 22, 19, 34, c)
            L(21, 26, 22, 35, b)
        if "fascia" in trim:
            path(37, (18, 23), (21, 12), (30, 6), (42, 4), (52, 9))
            path(40, (18, 21), (20, 12), (30, 5), (42, 3), (52, 8))
    else:
        high = 0 if style in ("pompa", "ciuffo") else 4
        P(
            o,
            (20, 26),
            (17, 18),
            (18, 11 + high),
            (25, 6 + high),
            (33, 5 + high),
            (40, 1 + high),
            (52, 2 + high),
            (58, 8 + high),
            (55, 14 + high),
            (48, 15),
            (42, 13),
            (32, 16),
            (26, 23),
            (25, 30),
        )
        P(
            a,
            (20, 18),
            (21, 11 + high),
            (30, 7 + high),
            (39, 6 + high),
            (46, 3 + high),
            (53, 5 + high),
            (56, 10 + high),
            (49, 12),
            (38, 10),
            (29, 14),
        )
        for n in range(3):
            path(
                b if n != 1 else c,
                (22, 16 + n * 2),
                (29, 10 + high + n * 2),
                (38, 8 + high + n),
                (47, 4 + high + n * 2),
                (52, 5 + high + n * 2),
            )
        L(36, 7 + high, 44, 4 + high, c)
        L(47, 4 + high, 50, 4 + high, d)
        if style == "ciuffo":
            P(o, (32, 11), (47, 10), (43, 18), (36, 21), (39, 15))
            L(41, 15, 37, 19, c)
        if style == "onda":
            path(b, (49, 13), (54, 16), (54, 22))
    if style == "pompa":
        for n in range(3):
            path(c if n == 1 else b, (26, 15 + n), (31, 13 + n), (39, 10 + n))
    if style == "texas":
        P(
            0,
            (5, 14),
            (15, 15),
            (24, 4),
            (32, 1),
            (39, 4),
            (49, 2),
            (57, 13),
            (72, 10),
            (67, 18),
            (47, 22),
            (26, 21),
            (11, 18),
        )
        P(
            10,
            (7, 15),
            (18, 15),
            (25, 5),
            (32, 2),
            (39, 6),
            (48, 3),
            (56, 14),
            (70, 12),
            (63, 17),
            (39, 20),
            (18, 18),
        )
        P(7, (18, 15), (28, 8), (31, 12), (54, 11), (56, 16))
        R(21, 13, 35, 3, 65)
        L(15, 16, 61, 15, 12)
        L(28, 5, 32, 4, 12)
    if style == "berretto":
        P(
            1,
            (17, 21),
            (17, 14),
            (22, 6),
            (34, 2),
            (46, 3),
            (54, 10),
            (57, 15),
            (69, 18),
            (65, 21),
            (48, 18),
            (28, 19),
        )
        cap = 48 if "quadri" in trim else 32
        P(cap + 5, (18, 18), (19, 12), (25, 6), (37, 3), (48, 6), (54, 14), (36, 14))
        path(cap + 8, (20, 13), (26, 6), (36, 4), (30, 10), (29, 16))
        L(41, 15, 63, 18, cap + 7)
        R(39, 7, 6, 6, 11)
        R(41, 8, 2, 4, cap + 4)
    L(20, 18, 21, 22, 53)


def draw(i, blink, look, mood):
    style, tone, complexion, jaw, brow, smile, base, trim = cards[i]
    woman = "donna" in trim
    shades = skin[complexion]
    o, a, b, c, d, e, f = shades
    h = hair[tone]
    if woman:
        E(14, 4, 45, 43, h[0])
        if style == "raccolto":
            C(26, 12, 11, h[0])
            L(19, 7, 25, 4, h[2])
        if style == "lungo":
            for x in (13, 17, 51, 55):
                P(
                    h[1],
                    (x, 23),
                    (x + 6, 21),
                    (x + 7, 37),
                    (x + 12, 44),
                    (x - 3, 50),
                    (x, 41),
                )
                path(h[2], (x + 2, 25), (x + 3, 36), (x, 45))
    jacket(base, trim, jaw, shades)
    w = jaw
    chin = 45 + (i % 4) - int(woman)
    left = 23 - w
    right = 54 + w
    if i in (0, 10, 26, 30, 35, 42):
        chin -= 2
    if i in (2, 5, 11, 15, 28, 40):
        chin += 2
    P(
        o,
        (left, 27),
        (24, 13),
        (36, 7),
        (48, 9),
        (right, 17),
        (right, 32),
        (51 + w, 40),
        (46 + w, chin),
        (38 - w, chin),
        (left + 1, 36),
    )
    P(
        b,
        (left + 1, 26),
        (26, 13),
        (43, 9),
        (right - 1, 18),
        (right - 1, 32),
        (50 + w, 40),
        (46 + w, chin - 1),
        (38 - w, chin - 1),
        (left + 2, 35),
    )
    P(
        c,
        (27, 21),
        (30, 14),
        (48, 11),
        (right - 1, 18),
        (right - 1, 31),
        (49 + w, 39),
        (46, chin - 3),
        (38, chin - 3),
        (30, 35),
    )
    P(
        d,
        (31, 20),
        (35, 15),
        (49, 13),
        (right - 2, 20),
        (right - 2, 29),
        (47, 34),
        (46, 40),
        (37, 39),
        (31, 31),
    )
    P(e, (36, 17), (46, 15), (51, 18), (49, 20), (41, 19))
    L(29, 31, 37, 29, e)
    L(32, 32, 37, 31, e)
    L(49, 30, right - 2, 29, e)
    path(e, (39, chin - 4), (42, chin - 3), (46, chin - 4))
    # Orecchio, nuca e bordo in controluce
    E(left - 4, 24, 8, 11, o)
    E(left - 3, 25, 7, 8, c)
    path(a, (left - 2, 28), (left, 27), (left + 2, 29), (left, 30), (left + 1, 32))
    L(left - 3, 26, left - 2, 31, e)
    if woman:
        C(left, 34, 2, 70)
        R(left - 1, 33, 1, 2, 11)
    if style not in ("lungo", "casco", "raccolto"):
        P(h[0], (20, 21), (29, 17), (27, 29), (24, 27), (23, 23))
        L(24, 18, 24, 24, h[2])
    coiffure(style, h, trim)
    # Ombra delle arcate e sclera asimmetrica in vista tre quarti
    y = 24 + (i % 3)
    if i in (2, 5, 11, 14, 22, 29, 31, 35, 38):
        path(b, (34, 18), (39, 17), (45, 18))
        R(33, 19, 6, 1, c)
        L(30, 29, 34, 30, b)
        L(47, 30, 51, 29, b)
        L(37, 34, 34, 38, b)
    if i in (6, 7, 9, 13, 16, 19, 25, 32, 36, 38):
        R(left, 33, 2, 3, 70)
        R(left, 33, 1, 1, 11)
    if i in (31, 38):
        R(26, 24, 2, 8, h[1])
        R(28, 27, 1, 4, h[2])
    if i in (11, 35):
        L(27, 30, 31, 34, c)
        L(28, 30, 32, 34, e)
    for side in (-1, 1):
        cx = 34 if side < 0 else 48
        width = 4 if side < 0 else 3
        tilt = max(-1, min(3, brow - mood))
        P(
            c,
            (cx - width - 1, y),
            (cx - 1, y - 4),
            (cx + width, y - 2),
            (cx + width, y + 2),
            (cx - 2, y + 3),
        )
        edge = cx + side * (width + 1)
        inner = cx - side * width
        L(inner, y - 3, edge - side, y - 3 - tilt, h[0])
        L(edge - side, y - 3 - tilt, edge + side, y - 2 - tilt, h[0])
        if not woman:
            L(inner, y - 4, edge - side, y - 4 - tilt, h[1])
        if blink == 2:
            L(cx - width, y, cx + width, y, o)
            L(cx - 2, y + 1, cx + 2, y + 1, c)
        else:
            top = y - 1 + blink
            P(
                10,
                (cx - width, y),
                (cx - 2, top),
                (cx + 2, top),
                (cx + width, y),
                (cx + 2, y + 1),
                (cx - 2, y + 1),
            )
            ix = cx + look
            R(ix - 1, top, 3, 3 - blink, 0)
            R(ix, y + 1, 1, 1, 53 if i % 3 == 0 else 66)
            if not blink:
                R(ix - 1, y - 1, 1, 1, 12)
            path(
                0,
                (cx - width, y),
                (cx - 2, top - 1),
                (cx + 2, top - 1),
                (cx + width, y),
            )
            if woman:
                L(edge + side, top - 1, cx + 2 * side, top, 0)
            L(cx - 2, y + 2, cx + 2, y + 2, b if not woman else c)
        if "sole" in trim or "occhiali" in trim:
            lens = "sole" in trim
            if lens:
                P(
                    1,
                    (cx - 6, y - 2),
                    (cx + 5, y - 2),
                    (cx + 4, y + 3),
                    (cx, y + 4),
                    (cx - 5, y + 3),
                )
            path(
                0,
                (cx - 6, y - 2),
                (cx + 5, y - 2),
                (cx + 4, y + 3),
                (cx + 2, y + 4),
                (cx - 3, y + 4),
                (cx - 5, y + 3),
                (cx - 6, y - 2),
            )
            L(cx - 4, y - 2, cx + 4, y - 2, 8)
            L(cx - 4, y + 2, cx - 1, y - 1, 55 if lens else 12)
            if lens:
                L(cx - 1, y + 2, cx + 2, y - 1, 6)
            L(25, y - 1, 28, y, 1)
            L(39, y - 1, 42, y - 1, 0)
    # Naso, guance e bocca
    nose = 31 + int(not woman) + int(i % 4 == 0)
    P(c, (41, 24), (42, nose - 2), (39, nose), (42, nose + 1), (46, nose))
    L(43, 26, 45, nose - 1, e)
    L(43, nose - 1, 45, nose - 1, f)
    R(39, nose, 2, 1, a)
    R(43, nose + 1, 3, 1, b)
    R(46, nose, 1, 1, a)
    if "lentiggini" in trim:
        for xx, yy in ((32, 30), (34, 31), (36, 30), (49, 31), (51, 30), (37, 32)):
            R(xx, yy, 1, 1, b)
    if "cicatrice" in trim:
        L(30, 18, 32, 23, b)
        L(33, 28, 34, 32, b)
    if "barba" in trim or "re" in trim:
        P(
            h[0],
            (24, 28),
            (30, 34),
            (35, 40),
            (39, 41),
            (46, 42),
            (52, 36),
            (49, 44),
            (45, chin + 1),
            (36, chin),
            (28, 40),
        )
        for x in range(34, 48, 3):
            L(x, 43, x + 1, 45, h[2])
    if "baffi" in trim or "barba" in trim:
        P(h[0], (33, 39), (36, 35), (42, 34), (48, 35), (51, 38), (43, 36), (37, 37))
        L(36, 36, 39, 35, h[2])
    smile = max(-1, min(3, smile + mood))
    mouth = 37 + int(i % 5 == 1)
    if woman:
        P(
            36,
            (35, mouth - smile),
            (40, mouth - 2),
            (42, mouth - 1),
            (44, mouth - 2),
            (48, mouth - smile),
            (44, mouth + 2),
            (39, mouth + 2),
        )
    if smile >= 2:
        P(
            a,
            (35, mouth - smile),
            (41, mouth - 1),
            (49, mouth - smile),
            (46, mouth + 2),
            (40, mouth + 2),
        )
        L(37, mouth - 1, 47, mouth - 1, 11)
        L(40, mouth, 45, mouth, 10)
    path(
        o,
        (35, mouth - smile),
        (39, mouth - 1 if smile >= 2 else mouth),
        (45, mouth - 1 if smile >= 2 else mouth),
        (49, mouth - smile),
    )
    L(40, mouth + 2, 45, mouth + 2, 40 if woman else c)
    L(40, mouth + 1, 43, mouth + 1, 41 if woman else e)
    if "fumo" in trim:
        L(47, mouth, 58, mouth + 2, 1)
        L(47, mouth - 1, 57, mouth + 1, 10)
        R(57, mouth + 1, 2, 2, 39)
    if i % 6 == 0 and not woman:
        for j in range(9):
            R(32 + j, 39 + j // 2 + j % 2, 1, 1, b)


@lru_cache(384)
def head(i, blink=0, look=1, mood=0):
    surface = pg.Surface((80, 60), depth=8)
    surface.set_palette(pal)
    surface.fill(255)
    surface.set_colorkey(255)
    old = arte.s
    try:
        arte.s = surface
        draw(i, blink, look, mood)
    finally:
        arte.s = old
    if i in (1, 5, 8, 11, 13, 17, 20, 23, 26, 28, 30, 34, 37, 39, 41, 43):
        return pg.transform.flip(surface, True, False)
    return surface


def expression(i, t, mood):
    phase = (t + i * 0.79) % (2.93 + (i % 5) * 0.37)
    blink = 2 if 0.045 < phase < 0.12 else 1 if phase < 0.16 else 0
    look = 0 if (t + i * 0.41) % 4.8 < 1.6 else 1
    return head(i, blink, look, mood)


def face(i, t=1, mood=0):
    # flip senza assi duplica gli indici senza Surface.copy dopo i blit con colorkey.
    def animated(j):
        a = expression(j, t, mood)
        if "fumo" in cards[j][-1]:
            a = pg.transform.flip(a, False, False)
            for n in range(13):
                f = (t * 0.61 + n / 13) % 1
                x = int(58 + 5 * f + 3 * arte.sin(f * 7 + t * 1.9))
                if j == 20:
                    x = 79 - x
                y = int(37 - 24 * f)
                pg.draw.line(
                    a, 7 if f < 0.35 else 5 if f < 0.7 else 4, (x, y), (x + 1, y - 1)
                )
        if "sole" in cards[j][-1] or "occhiali" in cards[j][-1]:
            phase = (t + j * 0.2) % 4
            if phase < 0.52:
                a = pg.transform.flip(a, False, False)
                x = int(phase * 16 - 4)
                for eye in (34, 48):
                    u = eye + x
                    if j in (1, 11, 30, 34):
                        u = 79 - u
                    y = 24 + j % 3
                    pg.draw.line(a, 11, (u, y + 1), (u + 2, y - 1))
        return a

    if i not in (21, 43):
        return animated(i)
    pair = pg.Surface((118, 60), depth=8)
    pair.set_palette(pal)
    pair.set_colorkey(255)
    pair.fill(255)
    pair.blit(expression(44 + int(i == 43), t, mood), (-7, 1))
    pair.blit(animated(i), (43, 0))
    return pair
