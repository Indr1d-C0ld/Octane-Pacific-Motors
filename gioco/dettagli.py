"""Effetti a palette indicizzata, disegnati sulla copia dello sprite."""

import pygame as pg
from arte import R, L, E, C, P, T, sin, cos
import arte, pneumatici


def crush(layer, v, front):
    # Accorcia le sezioni della lamiera oltre il passaruota, con pieghe sul cofano.
    w, h = layer.get_size()
    severity = v.get("nose", 0) / 95
    if severity <= 0:
        return 0
    start = min(w - 10, front + 20)
    depth = round(severity * (w - start) * 0.47)
    original = layer.subsurface((start, 0, w - start, h)).copy()
    layer.fill(255, (start, 0, w - start, h))
    for k in range(w - start - depth):
        fraction = k / (w - start - depth)
        u = int(fraction * (w - start))
        d = round(severity * (fraction * 6 - 4 * sin(fraction * 9)))
        layer.blit(original, (start + k, d), (u, 0, 1, h))
    return depth


def scars(v, X, Y, h, panel, b, front, last, t):
    a, d, lip = panel
    for side, key in enumerate(("left", "right")):
        amount = v.get(key, 0)
        if not amount:
            continue
        x = X(a + (d - a) * (0.25 + 0.49 * side))
        y = Y((lip + h - 14) / 2)
        r = 5 + int(amount * 0.19)
        E(x - r, y - r // 3, 2 * r, r, b + 2)
        P(
            b + 1,
            (x - r, y),
            (x + r // 2, y - r // 2),
            (x + r, y + 1),
            (x - 2, y + r // 2),
        )
        L(x - r, y + 2, x + 2, y + r // 2, b + 7)
        for n in range(3 + int(amount / 6)):
            u = x + (n * 13 + v["serial"]) % (2 * r) - r
            z = y + n * 7 % (r + 2) - r // 2
            L(u, z, u + 3 + n % 8, z - 2, 5 if n % 2 else 9)
            R(u + 1, z + 1, 2, 1, 1)
    if v.get("nose", 0):
        x = X(last - 7)
        y = Y(h - 25)
        for n in range(2 + int(v["nose"] // 9)):
            u = x - 3 * n % 14
            L(u, y + 4, u - 3, y - 7 + n % 4, 2)
            L(u + 1, y + 4, u - 2, y - 6 + n % 4, 8)
    if v.get("leak", 0) > 5:
        x = X(last - 14)
        y = Y(h - 13)
        for j in range(3):
            f = (t * 1.7 + j * 0.33) % 1
            R(x - j * 2, y + f * f * 19, 2, 3, 55)
        E(x - 12, y + 17, 21, 3, 51)
        R(x - 5, y + 17, 9, 1, 55)
        for n in range(3 + int(v["leak"] / 7)):
            f = (t * 0.74 + n * 0.29) % 1
            E(
                x - 24 * f + sin(7 * f + n) * 5,
                y - 25 - f * 37,
                2 + 8 * f,
                3 + 6 * f,
                9 if f < 0.38 else 7 if f < 0.7 else 5,
            )


def scoop(v, x, y, t):
    chrome = v["scoop"] == 2
    y += int(sin(t * 22) * 0.9 + 0.3)
    P(1, (x - 24, y + 1), (x - 11, y - 8), (x + 15, y - 8), (x + 16, y + 1))
    for i, c in enumerate([10, 8, 7, 5, 4, 6, 9] if chrome else [6, 4, 3, 2, 1, 1, 3]):
        R(x - 11 - i, y - 7 + i, 25 + i, 1, c)
    R(x + 3, y - 6, 11, 5, 0)
    R(x + 4, y - 5, 9, 1, 6)
    if chrome:
        R(x - 8 + int(5 * sin(t * 3)), y - 6, 3, 4, 11)


def trailing(a, x, y, t):
    if a.rotor > 145:
        for u in (x - 42, x + 42):
            R(u - 3, y - 11, 6, 6, 36)
            R(u - 2, y - 9, 4, 3, 39 if a.rotor < 240 else 25)
    for n in range(12):
        f = (n / 12 + t * 1.4) % 1
        if a.wet and a.speed > 7:
            u = x + (-1 if n % 2 else 1) * (41 + 21 * f)
            L(u, y - 7 + 10 * f, u + 2, y - 5 + 12 * f, 8 if n % 3 else 10)
        if a.spin > 0.35 or a.fade < 0.88:
            C(
                x + (-1 if n % 2 else 1) * (38 + 23 * f),
                y - 6 - 13 * f,
                2 + f * 6,
                7 if f < 0.45 else 5,
            )
        if a.v.get("leak", 0) > 10 or a.heat > 30:
            C(
                x + 38 + 9 * sin(7 * f) + 8 * f,
                y - 38 - 38 * f,
                2 + f * 5,
                9 if f < 0.3 else 7 if f < 0.6 else 5,
            )


def strip(meters, t, seed):
    # Piani di parallasse. Tralicci e insegne si alternano in base al tratto.
    for i in range(3):
        n = int(meters * 3.1 / 255) + i
        x = int(n * 255 - meters * 3.1)
        kind = (n * 7 + seed) % 4
        if kind == 0:
            R(x, 74, 114, 37, 2)
            R(x + 3, 78, 108, 27, 4)
            for u in range(x + 6, x + 108, 15):
                R(u, 82, 12, 17, 1)
                R(u + 1, 83, 10, 7, 19)
                L(u + 1, 90, u + 8, 83, 21)
            for y, c in enumerate((1, 38, 26, 38, 1)):
                R(x - 4, 73 + y, 122, 1, c)
            R(x + 16, 56, 80, 17, 1)
            R(x + 18, 57, 76, 1, 55)
            T("STAR DINER", x + 56, 60, 55 if int(t * 6) % 19 else 52, 1, True)
            for u in range(10):
                R(x + 20 + u * 8, 70, 3, 1, 25 if (int(t * 6) + u) % 3 else 5)
        elif kind == 1:
            for d in (0, 45):
                L(x + d, 109, x + 18 + d, 59, 2)
                L(x + 35 + d, 109, x + 18 + d, 59, 2)
                for j in range(5):
                    w = 3 + j * 3
                    y = 65 + 8 * j
                    L(x + 18 + d - w, y, x + 18 + d + w, y + 8, 3)
                    L(x + 18 + d + w, y, x + 18 + d - w, y + 8, 3)
                for j in range(3):
                    R(x + d + 3 - j * 3, 63 + j * 7, 30 + j * 6, 2, 1)
                for j in range(46):
                    R(x + 18 + j, 63 + 4 * sin(3.14 * j / 45), 1, 1, 3)
        elif kind == 2:
            for d in (0, 65):
                R(x + d, 67, 3, 43, 2)
            R(x - 7, 54, 83, 32, 1)
            R(x - 5, 56, 79, 28, 51)
            R(x - 4, 57, 77, 26, 2)
            T("PACIFIC", x + 34, 59, 25, 1.5, True)
            T("MOTOR OIL", x + 34, 74, 10, 1, True)
        else:
            for d in (0, 35, 70, 105):
                R(x + d, 76, 2, 34, 2)
                for j in range(18):
                    R(
                        x + d + j,
                        76 + sin(5 * t + j * 0.3) * 2,
                        1,
                        11 - j // 2,
                        11 if (j // 4 + d) % 2 else 36,
                    )


def wheels(v, i, x, y, r, a, rear=False):
    # Anelli torniti, coppette, fori di alleggerimento e segni sulla spalla.
    if i >= 52 and not v["rim"]:
        k = i - 52
        color = [6, 8, 7, 5, 8, 7, 5, 9][k]
        pg.draw.circle(arte.s, 10, (x, y), r - 5, 1)
        if k in (1, 3, 5, 7):
            C(x, y, r - 7, color)
            C(x, y, r - 9, 4)
            for n in range(10):
                u = a + n * 0.62832
                C(x + (r - 9) * cos(u), y + (r - 9) * sin(u), max(1, r // 10), 1)
            C(x, y, max(4, r // 3), 9)
            C(x, y - 1, max(2, r // 4), 6)
            L(x - 3, y - 3, x + 3, y - 3, 11)
        else:
            for n in range(5):
                u = a + n * 1.25664
                L(
                    x + 4 * cos(u),
                    y + 4 * sin(u),
                    x + (r - 8) * cos(u),
                    y + (r - 8) * sin(u),
                    color,
                )
            C(x, y, 5, 9)
        C(x, y, 3, [36, 7, 37, 2, 1, 6, 36, 1][k])
    if v["rubber"] == 2:
        for i in range(2):
            for j in range(5):
                u = a + i * 3.14159 + j * 0.13
                R(x + (r - 2) * cos(u), y + (r - 2) * sin(u), 2, 2, 10)
    used = pneumatici.wear(v)[int(rear)]
    if v["rubber"] == 1:
        for j in range(14):
            u = a + j * 6.28318 / 14
            L(
                x + (r - 1) * cos(u),
                y + (r - 1) * sin(u),
                x + (r - 3) * cos(u + 0.07),
                y + (r - 3) * sin(u + 0.07),
                5,
            )
    if used >= 40:
        for n in range(int(used / 6)):
            u = a + n * 2.39
            L(
                x + (r - 1) * cos(u),
                y + (r - 1) * sin(u),
                x + (r - 4) * cos(u + 0.07),
                y + (r - 4) * sin(u + 0.07),
                5,
            )
