"""Mappa del Club. Il passaggio di sede non consuma il turno."""

from arte import R, T, C, E, L, P, s, pg, sin, cos
from functools import lru_cache

route = [
    (91, 117),
    (125, 137),
    (165, 137),
    (187, 115),
    (215, 115),
    (242, 142),
    (294, 142),
    (321, 115),
    (321, 86),
    (342, 65),
    (385, 65),
]


@lru_cache(1)
def background():
    s.fill(0)
    for n in range(169):
        R(0, 28 + n, 480, 1, 112 + min(5, n // 33))
    coast = [
        (0, 68),
        (65, 83),
        (106, 146),
        (152, 170),
        (200, 151),
        (238, 175),
        (286, 172),
        (354, 146),
        (392, 156),
        (440, 119),
        (479, 119),
    ]
    for dy, col in ((9, 118), (6, 55), (4, 26), (0, 3)):
        P(col, (0, 27), (479, 27), *[(x, y + dy) for x, y in coast[::-1]])
    for n in range(9):
        x = 128 + n * 22
        y = 56 + 18 * sin(n * 1.52)
        P(1, (x - 24, y + 31), (x, y), (x + 18, y + 31))
        P(5, (x - 21, y + 28), (x, y), (x - 3, y + 17))
        P(10, (x - 6, y + 8), (x, y), (x + 6, y + 11), (x, y + 7), (x - 4, y + 11))
    for j in range(37):
        x = (j * 31) % 210 + 240
        y = 51 + (j * 13) % 58
        R(x, y, 5, 8, 4)
        R(x, y, 5, 2, 6)
    for width, col in ((9, 1), (5, 9), (3, 4)):
        pg.draw.lines(s, col, False, route, width)
    for n in range(len(route) - 1):
        (u, v), (x, y) = route[n : n + 2]
        for j in range(0, 9, 2):
            R(u + (x - u) * j / 9, v + (y - v) * j / 9, 2, 1, 25)
    for x, y in [(15, 38), (398, 84), (350, 105), (57, 37)]:
        for j in range(5):
            for k in range(3):
                u = x + 6 * j
                v = y + 7 * k
                R(u, v, 4, 5, 4 + (j + k) % 2)
                R(u, v, 3, 1, 7)
                if (k + j) % 3 == 0:
                    R(u, v + 3, 1, 1, 25)
    for x in range(15, 472, 45):
        if 110 < x < 370:
            continue
        L(x, 123 if x < 100 else 156, x + 3, 123 if x < 100 else 156, 118)
    # Faro sul promontorio
    P(1, (365, 154), (369, 125), (376, 125), (380, 154))
    for j in range(5):
        R(369 - j // 2, 129 + j * 5, 7 + 2 * (j // 2), 5, 10 if j % 2 == 0 else 37)
    R(367, 123, 11, 7, 0)
    R(369, 124, 7, 4, 25)
    P(36, (365, 123), (372, 117), (379, 123))
    T("PACIFICO", 62, 163, 10, 1, True)
    T("PASSO", 214, 82, 9, 1, True)
    for x, y in [(68, 78), (385, 113), (425, 82)]:
        R(x, y, 2, 14, 1)
        for j in range(5):
            L(x, y, x - 9 + j * 5, y - 6 + abs(j - 2) * 4, 0)
    return s.copy()


def show(g, driver, t):
    from club import progress

    current = driver // 22
    s.blit(background(), (0, 0))
    T("OCTANE  /  MAPPA DELLA COSTA", 12, 8, 55)
    T("GIORNO %02d    $%05d" % (g["day"], g["cash"]), 328, 8, 25)
    for i in range(16):
        x = (i * 127 + int(t * 6)) % 480
        y = 177 + i % 4 * 5
        if x < 122 or x > 306:
            R(x, y, 9, 1, 119)
    for j in range(len(route) - 1):
        (u, v), (x, y) = route[j : j + 2]
        f = (t * 0.41 + j * 0.23) % 1
        R(u + (x - u) * f, v + (y - v) * f, 2, 2, 11)
    if sin(t * 3) > 0.62:
        L(364, 126, 380, 126, 26)
        R(371, 124, 3, 4, 12)
    for j in range(2):
        x = 15 + (t * (4 + j) + j * 36) % 98
        y = 140 + j * 36 + int(sin(t * 3 + j))
        L(x - 10, y + 2, x + 7, y + 2, 119)
        R(x, y, 15, 2, 1)
        L(x + 7, y, x + 7, y - 14, 0)
        P(10, (x + 6, y - 12), (x + 6, y - 2), (x, y - 2))
        P(25, (x + 8, y - 10), (x + 13, y - 2), (x + 8, y - 2))
    for j, (x, y) in enumerate([route[0], route[-1]]):
        C(x, y, 10 + 2 * sin(4 * t), 51 if j == current else 3)
        C(x, y, 8, 0)
        C(x, y, 5, 55 if j == current else 25)
        C(x, y, 2, 11)
        u = 44 if not j else 343
        v = 87 if not j else 33
        R(u, v, 95, 18, 0)
        T(["SUNSET", "STARLITE"][j], u + 47, v + 4, 55 if j == current else 25, 1, True)
        x = 8 + j * 236
        R(x, 200, 228, 41, 4 if current == j else 2)
        R(x, 200, 228, 2, 55 if j == current else 6)
        T(["SUNSET DRIVE IN", "STARLITE DRIVE IN"][j], x + 10, 207, 11)
        T("BATTUTI %02d/21" % progress(g, j * 22), x + 10, 224, 9)
        status = (
            "CORONA"
            if g.get("club", {}).get(str(j * 22 + 21), {}).get("wins")
            else "FINALE"
            if progress(g, j * 22) >= 3
            else "SERIE %d" % (j + 1)
        )
        T(status, x + 159, 224, 25)
    T(
        "< > SEDE    INVIO RAPIDO    G GUIDA TRA I CLUB    P POMPA    ESC ESCI",
        240,
        254,
        11,
        1,
        True,
    )
