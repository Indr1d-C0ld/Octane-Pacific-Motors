"""Smalti e cromature a 36 pixel nella tavolozza di gioco."""

from functools import lru_cache
import pygame as pg
from arte import pal
from leggende import editions
from lettere import label

inks = (70, 38, 86, 54, 118, 84, 69, 37, 52, 22, 70)
# Composizioni e sigle smaltate. Una riga per tavola.
designs = [
    "flag/GO cup/1 star/3 bolt/VS key/3X flag/10 dial/ALL bolt/402 bill/3K star/VIP crown/K crown/III",
    "light/402 peak/805 road/1350 rain/WET stick/H wheel/STD stick/3 bill/+ car/V8 wheel/FREE dial/.10 bolt/WET",
    "sun/CA car/VI flag/III road/VS crown/SUN sun/22 moon/CA star/VI stick/III peak/VS crown/LIT moon/22",
    "coin/10 bill/25 coin/50 bill/100 coin/150 rain/$ peak/$ road/$ bill/500 paper/PINK key/X3 rain/PINK",
    "sun/101 mail/SEA peak/HI mail/MT bridge/H2O mail/H2O star/OK rain/ON peak/PRO road/2X car/10 rain/FEE",
    "moon/ET flag/ET dial/.05 dial/.00 snow/ET light/VS car/2X star/IV cup/II crown/PM moon/X cup/PM",
    "car/DUO home/+ star/FAV key/NEW bill/X3 box/5 home/USA flag/1+2 dial/10K home/12 car/X8 cup/60",
    "motor/V6 motor/SB motor/BB motor/3X2 motor/2X4 motor/GT motor/RAM motor/DUO motor/EFI motor/PSI box/V8 motor/ALL",
    "gear/411 wheel/PRO wheel/GT rain/PSI stick/A stick/5 stick/GT snow/AL spring/LOW gear/RPM spring/SET gear/PRO",
    "car/GT car/01 car/CHOP car/HOT car/ICE car/AU car/CU car/CR car/FIRE wheel/7 rainbow/VGA wheel/MIX",
]


@lru_cache(None)
def badge(i):
    a = pg.Surface((36, 36), depth=8)
    a.set_palette(pal)
    a.fill(255)
    a.set_colorkey(255)

    def r(x, y, w, h, c):
        pg.draw.rect(a, c, (x, y, w, h))

    def l(x, y, u, v, c, w=1):
        pg.draw.line(a, c, (x, y), (u, v), w)

    def c(x, y, r, b):
        pg.draw.circle(a, b, (x, y), r)

    def p(b, *points):
        pg.draw.polygon(a, b, points)

    def text(word, y, b):
        t = label(word, False, False)
        t.set_palette_at(1, pal[b])
        a.blit(t, ((40 - t.get_width()) // 2, y))

    if i < 0:
        for radius, b in [(8, 6), (6, 2)]:
            c(18, 15, radius, b)
        r(8, 15, 20, 15, 1)
        r(9, 15, 18, 13, 5)
        r(10, 16, 16, 11, 3)
        r(11, 16, 14, 1, 7)
        c(18, 21, 3, 1)
        r(17, 21, 2, 5, 1)
        return a
    group, j = divmod(i, 12)
    if group == 10:
        item, tag = editions[j].emblem.split("/")
        ink = editions[j].ink
    else:
        item, tag = designs[group].split()[j].split("/")
        ink = inks[group]
    for d, b in enumerate(
        (0, 74 if group == 10 else 103, 68 if group == 10 else 99, ink + 2, ink - 4)
    ):
        p(
            b,
            (7 + d, d),
            (28 - d, d),
            (34 - d, 6 + d),
            (34 - d, 24 - d),
            (26 - d, 31 - d),
            (18, 35 - d),
            (9 + d, 31 - d),
            (1 + d, 24 - d),
            (1 + d, 6 + d),
        )
    for y in range(5, 24):
        r(6, y, 24, 1, ink - 4 if y < 11 else ink - 3 if y < 16 else ink - 2)
        l(6, y, 8, y - 2, ink - 1)
    l(8, 1, 24, 1, 12)
    l(2, 7, 2, 19, 10)
    for x in (4, 31):
        c(x, 11, 2, 0)
        r(x - 1, 10, 2, 2, 10)
        for y in (17, 20, 23):
            r(x - 1, y, 3, 1, ink + 2)
    if item == "flag":
        l(10, 6, 10, 23, 11, 2)
        for u in range(5):
            for v in range(4):
                r(12 + u * 3, 6 + v * 3 + (u in (2, 3)), 3, 3, 11 if (u + v) % 2 else 1)
    elif item in ("cup", "crown"):
        if item == "cup":
            for x in (11, 25):
                c(x, 11, 5, 72)
                c(x, 11, 3, ink - 4)
            r(16, 14, 4, 7, 70)
            r(11, 20, 14, 3, 71)
            p(69, (11, 6), (25, 6), (23, 15), (18, 19), (13, 15))
            r(14, 7, 3, 8, 73)
            r(11, 6, 14, 2, 75)
        else:
            p(69, (7, 9), (14, 14), (18, 6), (22, 14), (28, 9), (25, 21), (11, 21))
            for x, y in [(8, 9), (18, 7), (27, 9)]:
                c(x, y, 2, 74)
            r(11, 18, 14, 2, 74)
            c(18, 15, 2, 37)
            r(17, 14, 1, 1, 12)
    elif item in ("star", "bolt"):
        if item == "star":
            pts = [
                (18, 4),
                (21, 11),
                (29, 11),
                (23, 16),
                (25, 23),
                (18, 19),
                (11, 23),
                (13, 16),
                (7, 11),
                (15, 11),
            ]
        else:
            pts = [(19, 5), (11, 15), (17, 15), (13, 24), (26, 11), (20, 11), (24, 5)]
        p(67, *[(x, y + 1) for x, y in pts])
        p(72, *pts)
        p(11, pts[0], pts[1], (18, 15))
    elif item in ("key", "stick"):
        l(12, 21, 22, 10, 0, 5)
        l(12, 21, 22, 10, 102, 3)
        l(11, 20, 21, 9, 12)
        if item == "key":
            l(13, 20, 16, 23, 11, 2)
            l(16, 17, 19, 20, 11, 2)
            c(22, 10, 6, 70)
            c(22, 10, 3, 1)
        else:
            r(8, 20, 13, 3, 2)
            r(10, 18, 9, 2, 5)
            c(22, 10, 6, 34)
            c(21, 9, 5, 38)
        r(19, 6, 3, 2, 12)
    elif item in ("wheel", "dial", "coin", "gear"):
        if item == "gear":
            for u, v in [(11, 0), (0, 10), (8, 7), (8, -7)]:
                l(18 - u, 14 - v, 18 + u, 14 + v, 102, 4)
        for rad, b in [
            (10, 1),
            (9, 70 if item == "coin" else 104),
            (8, 67 if item == "coin" else 99),
            (7, 72 if item == "coin" else 2),
        ]:
            c(18, 14, rad, b)
        if item == "coin":
            text("$", 10, 65)
        elif item == "dial":
            for x, y in [(12, 15), (13, 11), (18, 8), (23, 11), (24, 15)]:
                r(x, y, 1, 2, 11)
            l(18, 15, 23, 9, 38, 2)
            c(18, 15, 2, 11)
        else:
            for x, y in [(0, -7), (7, -2), (-7, -2), (4, 6), (-4, 6)]:
                l(18, 14, 18 + x, 14 + y, 103, 2)
            c(18, 14, 3, 6)
            c(18, 14, 2, 11)
    elif item in ("mail", "bill", "paper", "box"):
        b = 54 if item == "bill" else 70 if item == "box" else 104
        r(7, 8, 22, 14, 1)
        r(7, 7, 22, 13, b)
        r(8, 8, 20, 11, b - 3)
        r(9, 9, 18, 9, b)
        if item == "bill":
            c(18, 14, 6, 50)
            text("$", 10, 57)
        if item in ("mail", "box"):
            for x in (8, 27):
                l(x, 8, 18, 15 if item == "mail" else 18, b - 4, 2)
            r(16, 13, 4, 3, 37)
        if item == "paper":
            for y in (10, 13, 16):
                r(10, y, 9, 1, 99)
            c(23, 16, 4, 37)
            r(22, 14, 2, 2, 11)
    elif item in ("rain", "snow", "rainbow"):
        if item == "rainbow":
            for j, b in enumerate([37, 69, 73, 55, 51, 86, 2]):
                c(18, 17, 11 - j, b)
            r(6, 17, 24, 6, 2)
        else:
            for x in (10, 16, 22):
                l(x + 3, 15, x, 21, 55, 2)
        for x, y, z in [(12, 13, 4), (18, 10, 6), (24, 13, 4)]:
            c(x, y, z, 105)
            c(x, y + 2, z - 1, 102)
        if item == "snow":
            for x in (11, 18, 25):
                l(x, 17, x, 21, 12)
                l(x - 2, 19, x + 2, 19, 12)
    elif item == "light":
        r(12, 4, 12, 20, 1)
        for y, b in [(7, 37), (13, 70), (19, 54)]:
            c(18, y, 3, b)
            r(17, y - 2, 2, 1, 12)
    elif item in ("sun", "moon", "peak", "road", "bridge"):
        c(19, 12, 8, 71 if item != "moon" else 11)
        if item == "moon":
            c(23, 10, 7, ink - 4)
        if item == "sun":
            for y in (13, 16, 19):
                r(8, y, 20, 1, ink - 4)
        if item == "peak":
            p(99, (6, 20), (15, 6), (19, 12), (23, 8), (30, 20))
            p(11, (11, 12), (15, 6), (18, 11), (15, 10))
        r(6, 19, 24, 4, 51)
        r(13, 20, 11, 1, 72)
        if item == "road":
            p(1, (6, 23), (17, 11), (19, 11), (29, 23))
            l(18, 14, 18, 21, 12)
        if item == "bridge":
            r(6, 13, 24, 6, 100)
            r(6, 12, 24, 2, 104)
            for x in (10, 18, 26):
                c(x, 19, 3, 51)
    elif item == "home":
        p(37, (6, 12), (18, 4), (30, 12))
        r(8, 12, 20, 11, 10)
        for y in (13, 16, 19, 22):
            r(10, y, 16, 2, 99)
    elif item == "motor":
        if j == 9:
            r(10, 6, 16, 6, 100)
            for x in range(11, 26, 3):
                r(x, 7, 1, 4, 11)
            c(20, 8, 4, 2)
            c(20, 8, 2, 70)
        if j == 8:
            for x in (11, 16, 21, 26):
                l(x, 6, 18, 14, 54, 2)
            r(9, 5, 19, 2, 11)
        for u in range((1, 2, 2, 3, 2, 3, 1, 2, 0, 0, 0, 3)[j]):
            x = 18 + 7 * u - 7 * ([0, 1, 1, 2, 1, 2, 0, 1, 0, 0, 0, 2][j]) // 2
            r(x - 2, 6, 4, 7, 102)
            r(x - 3, 6, 6, 2, 11)
            if j in (2, 4, 6):
                r(x - 4, 5, 8, 5, 69)
                r(x - 4, 5, 8, 1, 12)
            if j in (5, 7):
                l(x, 10, x + 3, 5, 54, 3)
        p(1, (6, 11), (29, 11), (24, 22), (11, 22))
        r(11, 12, 14, 7, 99)
        r(12, 12, 12, 2, 11)
        for x in [9, 26]:
            l(x, 10, 18, 21, 102, 4)
            l(x, 10, 18, 21, 11)
        c(18, 18, 5, 2)
        c(18, 18, 3, 101)
        c(18, 18, 1, 12)
    elif item == "spring":
        r(15, 4, 6, 19, 1)
        r(17, 4, 2, 19, 11)
        for y in range(6, 23, 4):
            l(11, y + 1, 24, y - 1, 69, 3)
            l(11, y, 24, y - 2, 74)
    elif item == "car":
        paint = (38, 54, 71, 85, 39, 69, 68, 103, 37, 55, 70, 37)[j]
        p(105, (7, 15), (12, 8), (22, 8), (28, 15))
        p(49, (10, 14), (13, 9), (21, 9), (25, 14))
        l(13, 13, 17, 9, 54)
        r(7, 15, 22, 6, paint)
        r(7, 15, 22, 1, 11)
        if group == 9:
            if j == 0:
                r(16, 15, 4, 6, 11)
            if j == 1:
                c(18, 13, 4, 11)
                r(18, 11, 1, 5, 1)
            if j == 2:
                r(10, 7, 15, 4, ink - 4)
                r(11, 11, 13, 1, 11)
            if j == 3:
                for x in (8, 26):
                    l(x, 14, x - 2, 7, 102, 2)
            if j in (4, 5, 6):
                r(11, 8, 13, 2, (11, 0, 69)[j - 4])
                r(7, 15, 22, 1, (11, 72, 68)[j - 4])
            if j in (7, 8):
                r(14, 12, 8, 4, 104)
                r(15, 13, 6, 2, 1)
            if j == 8:
                for x in (7, 26):
                    l(x, 22, x + 2, 15, 39, 2)

        r(12, 17, 12, 3, 0)
        r(13, 18, 10, 1, 7)
        for x in (8, 25):
            c(x, 18, 2, 74)
            r(x - 1, 21, 4, 3, 0)
    else:
        raise ValueError(item)
    p(1, (1, 22), (34, 22), (30, 31), (6, 31))
    l(4, 23, 31, 23, ink + 1)
    l(8, 32, 27, 32, ink)
    text(tag, 24, 11)
    return a
