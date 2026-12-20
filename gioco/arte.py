import pygame as pg, random, math
from math import sin, cos, pi

pg.font.init()
W, H = 480, 270
s = pg.Surface((W, H), depth=8)
ramps = [
    "090c19 111329 191c34 242544 303354 414368 56577a 707997 8998b4 a9bbce d0dfdf fff4de ffffff 151520 201b32 080816",
    "2d2454 463371 674084 934c89 b45886 d96280 f47376 ff8c69 ffa761 ffc465 ffde85 fff1a8 fff8cb 7f467b 563962 39284a",
    "270f23 471127 751731 9b1b32 bc2432 dc3035 f34435 ff603d ff8751 ffa26b ffd184 fff4cb 862a43 aa3443 dc4949 ff8070",
    "092339 0b364d 105172 156a91 1185a5 12a0b7 2fbfc7 5eddd3 83f3db acffdd dcfff0 ffffff 345578 447399 509cbe 86d3dd",
    "35162a 602339 8e3639 b05430 d67229 ed9129 f5ac34 ffc850 ffdf74 ffea92 fff7b5 fffad9 974231 b95639 e78b47 ffbd76",
    "201631 392048 562659 78316b a63a81 c84a95 e166b3 fb86c5 ffa6d4 ffc6e3 ffe4f2 ffffff 5a3968 765289 9965a4 bd80b5",
    "152039 1e2c47 2a3e59 355370 4f6885 7089a4 93a9bf afc6d9 c5ddeb d9ecf5 e8f7ff ffffff 354568 4b5982 6c78a9 91a3cd",
    "101b2c 15273e 203654 2b4763 39607a 4f7890 6493a1 82b6bb a3ccd0 bbe3de ddfbe5 fffad9 302338 452e49 603854 854662",
]
pal = [pg.Color("#" + x) for line in ramps for x in line.split()]
for a, b in [(17, 21), (21, 24), (24, 26), (30, 3), (4, 1), (3, 6), (1, 3), (18, 20)]:
    for i in range(16):
        pal.append(pal[a].lerp(pal[b], i / 16))
s.set_palette(pal)


def R(x, y, w, h, c):
    pg.draw.rect(s, c, (int(x), int(y), int(w), int(h)))


def L(x, y, u, v, c):
    pg.draw.line(s, c, (int(x), int(y)), (int(u), int(v)))


def C(x, y, r, c):
    pg.draw.circle(s, c, (int(x), int(y)), int(r))


def P(c, *pts):
    pg.draw.polygon(s, c, pts)


def E(x, y, w, h, c):
    pg.draw.ellipse(s, c, (int(x), int(y), int(w), int(h)))


from lettere import label


def T(t, x, y, c=11, z=1, center=False, lean=False):
    big = z >= 1.45
    a = label(str(t), big, lean)
    a.set_palette_at(1, pal[c])
    s.blit(a, (int(x - a.get_width() / 2 if center else x), int(y + 1)))


def palm(x, y, h):
    for d in range(h):
        k = x + int(5 * sin(d / h * 2))
        R(k, y - d, 1 + h // 25, 1, 1 if d % 5 else 3)
    x += 5
    y -= h
    for a in range(11):
        ang = a * 0.57
        for i in range(1, 21):
            u = x + cos(ang) * h * i / 54
            v = y + sin(ang) * h * i / 95 + i * i * h / 2000
            L(u, v, u + cos(ang) * 2, v + 1 + int(4 * sin(i * 0.15)) + (i % 2), 1)


def coast():
    rng = random.Random(545)
    for y in range(122):
        R(0, y, 480, 1, 128 + min(47, int(y * 0.45)))
    C(360, 88, 34, 27)
    C(360, 88, 31, 28)
    for y in range(78, 116, 6):
        R(323, y, 74, 1 + (y - 78) // 15, 23 + (y - 78) // 14)
    for i in range(52):
        x = rng.randrange(480)
        y = rng.randrange(24, 92)
        R(x, y, rng.randrange(6, 63), 1, 19 if y < 55 else 22)
        R(x + 6, y - 2, rng.randrange(4, 26), 2, 18 if y < 55 else 21)
    for i in range(2):
        for x in range(480):
            y = round(
                96
                + i * 11
                + 8 * sin(x / 38)
                + 6 * sin(x / 19 + i)
                + 2 * sin(x / 4)
                + rng.random() * 2
            )
            R(x, y, 1, 124 - y, [29, 30][i])
    for x in range(0, 480, 7):
        h = rng.randint(3, 14) + (rng.randrange(22) if 205 < x < 295 else 0)
        R(x, 121 - h, 6, h, 31)
        if h > 20:
            R(x + 2, 112 - h, 1, 10, 31)
        for y in range(123 - h, 120, 4):
            if rng.random() < 0.6:
                R(x + 2, y, 2, 1, 23)
    for y in range(121, 142):
        R(0, y, 480, 1, 18 if y % 3 else 19)
        for _ in range(18):
            R(
                rng.randrange(480),
                y,
                rng.randrange(1, 17),
                1,
                rng.choice([17, 20, 21, 30]),
            )
        R(rng.randrange(328, 365), y, rng.randrange(6, 44), 1, rng.choice([23, 25, 26]))
    for i in range(3):
        palm(417 + i * 32, 144, [82, 56, 95][i])
    for x in range(0, 480, 29):
        R(x, 132, 3, 14, 2)
    R(0, 132, 480, 2, 2)
    R(0, 131, 480, 1, 21)


def garage():
    coast()
    rng = random.Random(28)
    R(0, 144, 480, 55, 3)
    for y in range(144, 199):
        R(0, y, 480, 1, 192 + min(15, (y - 144) // 3))
    for i in range(1100):
        x = rng.randrange(480)
        y = rng.randrange(145, 198)
        R(x, y, rng.randrange(1, 11), 1, rng.choice([3, 4, 5, 125, 124, 2]))
    for x in range(-400, 960, 110):
        L(239 + (x - 239) * 0.35, 145, x, 198, 2)
    for y in [156, 177, 194]:
        R(0, y, 480, 1, 2)
    for x in [37, 126, 356]:
        for i in range(60):
            y = rng.randrange(146, 198)
            R(
                x + rng.randrange(-23, 23),
                y,
                rng.randrange(2, 18),
                1,
                rng.choice([126, 127, 29, 20, 30]),
            )
    # Parete in mattoni e porta a rullo
    R(0, 23, 171, 122, 1)
    for y in range(31, 143, 6):
        for x in range(-8 + (y // 6 % 2) * 8, 170, 16):
            R(x, y, 15, 5, rng.choice([3, 124, 4, 125]))
    R(12, 66, 142, 80, 0)
    R(16, 69, 134, 75, 2)
    for y in range(69, 113, 4):
        R(17, y, 132, 3, 4)
        R(17, y, 132, 1, 5)
    R(17, 114, 132, 2, 7)
    for x in [4, 156, 165]:
        R(x, 51, 4, 94, 1)
        R(x, 51, 1, 94, 6)
    R(169, 33, 3, 111, 22)
    R(172, 33, 1, 110, 26)
    R(0, 26, 181, 9, 0)
    R(0, 28, 181, 2, 38)
    R(0, 32, 181, 1, 21)
    R(4, 41, 160, 20, 0)
    for y in [43, 58]:
        R(6, y, 156, 1, 54)
    T("PACIFIC", 23, 46, 56, 1.1, False, True)
    T("MOTORS", 99, 46, 24, 1.15, False, True)
    for x in [22, 121]:
        R(x, 64, 28, 2, 27)
        R(x - 2, 66, 32, 1, 22)
    R(21, 116, 44, 29, 0)
    R(22, 117, 42, 27, 34)
    for y in range(119, 143, 5):
        R(23, y, 40, 4, 36)
        R(27, y, 31, 1, 8)
    R(21, 115, 44, 2, 10)
    for x in [24, 31, 36, 49, 55]:
        R(x, 105 + x % 5, 4, 10 - x % 5, 1)
        R(x, 109, 4, 3, 70)
    for y in [142, 135, 128, 121]:
        E(68, y - 4, 30, 9, 0)
        R(69, y - 2, 28, 3, 2)
        R(73, y - 3, 19, 1, 6)
    for x in [182, 202]:
        R(x, 91, 3, 55, 1)
        R(x + 2, 91, 1, 55, 126)
    R(176, 78, 35, 22, 1)
    R(177, 79, 33, 20, 7)
    R(178, 80, 31, 18, 34)
    T("GAS", 193, 84, 11, 1, True)
    palm(227, 145, 85)
    for x in [388, 467]:
        R(x, 75, 3, 70, 2)
        R(x - 4, 78, 12, 2, 2)
    for k in range(2):
        for i in range(79):
            R(389 + i, 78 + k * 4 + int(7 * sin(pi * i / 79)), 1, 1, 2)
    return s.copy()


def wheel(x, y, r, a, style):
    for size, col in [
        (r, 0),
        (r - 2, 2),
        (r - 3, 1),
        (r - 5, 8),
        (r - 6, 5),
        (r - 7, 0),
    ]:
        C(x, y, size, col)
    for i in range(12):
        t = a + i * pi / 6
        L(
            x + (r - 4) * cos(t),
            y + (r - 4) * sin(t),
            x + (r - 3) * cos(t),
            y + (r - 3) * sin(t),
            4,
        )
    for i in range(5 + style):
        t = a + i * 2 * pi / (5 + style)
        u = x + (r - 7) * cos(t)
        v = y + (r - 7) * sin(t)
        P(7, (x - 3 * sin(t), y + 3 * cos(t)), (u, v), (x + 3 * sin(t), y - 3 * cos(t)))
        L(x, y, u, v, 10 if v < y else 6)
    C(x, y, 4, 5)
    C(x, y, 3, 10)
    C(x, y, 2, 3)
    R(x - 1, y - 2, 2, 1, 12)
