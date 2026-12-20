"""Banco didattico a quattro tempi. Angolo in giri di albero motore."""

from arte import R, L, E, C, P, T, pg, s
from math import sin, cos, pi, sqrt
from modelli import full


def rod(x, y, u, v, r):
    pg.draw.line(s, 0, (x, y), (u, v), r + 3)
    pg.draw.line(s, 6, (x, y), (u, v), r)
    L(x - 1, y, u - 1, v, 10)
    L(x + 1, y, u + 1, v, 4)


def pulley(x, y, r, angle, teeth=0):
    for radius, c in [(r + 2, 0), (r, 7), (r - 1, 4), (r - 3, 1)]:
        C(x, y, radius, c)
    for n in range(teeth):
        a = angle + n * 2 * pi / teeth
        L(
            x + (r - 1) * cos(a),
            y + (r - 1) * sin(a),
            x + (r + 1) * cos(a),
            y + (r + 1) * sin(a),
            9,
        )
    for n in range(5):
        a = angle + n * 2 * pi / 5
        L(x, y, x + (r - 3) * cos(a), y + (r - 3) * sin(a), 8)
    C(x, y, 5, 7)
    C(x, y, 3, 1)
    R(x - 2, y - 2, 3, 2, 11)


def chamber(x, j, turn, focus, cam):
    theta = turn * 2 * pi
    phase = int(turn * 2) % 4
    frac = turn * 2 % 1
    # Biella da 45 pixel, raggio di manovella 19.
    pin = x + 19 * sin(theta)
    py = 181 - 19 * cos(theta)
    piston = py - sqrt(45**2 - (pin - x) ** 2)
    top = int(piston) - 9
    for side in (-1, 1):
        u = x + side * 25
        R(u - 3, 94, 7, 74, 5)
        R(u - 2, 94, 3, 73, 7)
        R(u - 2, 95, 1, 71, 10)
        for k in range(8):
            R(u - 4, 98 + 8 * k, 9, 3, 3)
    R(x - 21, 96, 43, 72, 0)
    color = [50, 52, 68, 124][phase]
    R(x - 20, 97, 41, top - 97, color)
    for m in range(13):
        px = x - 18 + (13 * m) % 37
        py2 = 98 + int(((m * 0.39 + frac * (1 if phase < 3 else -1)) % 1) * (top - 99))
        R(px, py2, 2, 1, [54, 55, 26, 8][phase])
    # Valve stems, spring coils and rocker tips
    for side in (-1, 1):
        u = x + 12 * side
        # Centro della fase e distanza periodica in giri di albero.
        center = 0.25 if side == -1 else 1.75
        distance = abs((turn - center + 1) % 2 - 1)
        duration = 0.50 + 0.07 * cam
        lift = (
            round((7 + cam) * cos(pi * distance / duration) ** 2)
            if 2 * distance < duration
            else 0
        )
        R(u - 7, 71, 15, 23, 2)
        R(u - 1, 66 + lift, 3, 33, 8)
        R(u - 1, 66 + lift, 1, 32, 12)
        for n in range(6):
            yy = 72 + lift + n * (19 - lift) / 6
            L(u - 5, yy + 1, u + 5, yy - 1, 4)
            L(u - 5, yy, u + 5, yy - 2, 10)
        R(u - 6, 70 + lift, 13, 2, 9)
        rod(u + side * 12, 68, u, 68 + lift, 3)
        C(u + side * 12, 68, 3, 2)
        R(u - 7, 97 + lift, 15, 3, 7)
        R(u - 6, 96 + lift, 13, 1, 11)
        if lift > 2:
            for n in range(3):
                yy = 95 + ((n * 4 + int(frac * 25) * -side) % 11)
                R(u + side * 9, yy, 2, 2, 56 if side < 0 else 40)
    R(x - 3, 84, 7, 12, 4)
    R(x - 1, 82, 3, 16, 10)
    for off in range(3):
        R(x - 3, 84 + 3 * off, 7, 1, 9)
    if phase == 2 and frac < 0.55:
        C(x, 100, min(10, int(frac * 38) + 2), 26)
        L(x - 5, 102, x + 5, 102, 12)
        L(x, 97, x, 106, 12)
    C(x, 181, 20, 2)
    for a in range(0, 360, 45):
        q = theta + a * pi / 180
        C(x + 15 * cos(q), 181 + 15 * sin(q), 2, 5)
    C(x, 181, 9, 7)
    C(x, 181, 6, 3)
    rod(x, 181, pin, py, 9)
    rod(pin, py, x, piston, 6)
    C(pin, py, 7, 5)
    C(pin, py, 4, 10)
    C(pin, py, 2, 1)
    R(x - 20, top, 41, 20, 6)
    R(x - 19, top, 39, 2, 11)
    for k in [3, 6, 8]:
        R(x - 20, top + k, 41, 1, 2)
    R(x - 17, top + 9, 4, 11, 8)
    R(x + 13, top + 9, 5, 11, 4)
    C(x, piston + 4, 5, 3)
    C(x, piston + 4, 3, 8)
    T(str(j + 1), x, 49, 26 if focus else 8, 1, True)
    R(x - 28, 208, 57, 13, 3 if not focus else 5)
    T(
        ["ASPIRA", "COMPRIME", "ESPANDE", "SCARICA"][phase],
        x,
        210,
        [56, 11, 26, 40][phase],
        1,
        True,
    )


def show(v, state):
    tick = state["turn"]
    R(0, 0, 480, 270, 0)
    for x in range(0, 480, 12):
        R(x, 26, 1, 202, 1)
    for y in range(26, 230, 12):
        R(0, y, 480, 1, 1)
    T("OFFICINA   /   CICLO A QUATTRO TEMPI", 12, 8, 55)
    T(full(v), 466 - len(full(v)) * 6, 8, 11)
    R(10, 23, 460, 1, 5)
    T("SEZIONE SCHEMATICA   /   720 GRADI", 20, 31, 9)
    T("CAMME  " + ["SERIE", "STRADA", "CORSA"][v.get("cam", 0)], 332, 31, 25)
    R(10, 61, 299, 143, 3)
    R(11, 63, 297, 138, 1)
    for j in range(15):
        R(11 + j * 20, 60, 8, 2, 7)
    six = v.get("unit", {}).get("e") == 0
    for j in range(3 if six else 4):
        chamber(
            (86 if six else 50) + 72 * j,
            j,
            (tick + ([0, 4 / 3, 2 / 3] if six else [0, 1.5, 0.5, 1])[j]) % 2,
            j == 0,
            v.get("cam", 0),
        )
    R(318, 45, 150, 178, 2)
    R(320, 47, 146, 174, 1)
    T("DISTRIBUZIONE  2 / 1", 336, 54, 55)
    a = tick * 2 * pi
    for side in (-1, 1):
        x1 = 393 + side * 27
        x2 = 393 + side * 14
        rod(x1, 100, x2, 174, 3)
        for n in range(16):
            p = (n / 16 + side * a * 14 / 75) % 1
            R(x1 + (x2 - x1) * p - 1, 100 + p * 74, 3, 2, 8)
    pulley(393, 100, 27, a / 2, 36)
    pulley(393, 174, 14, a, 18)
    C(393 + 20 * sin(a / 2), 100 - 20 * cos(a / 2), 2, 25)
    C(393 + 9 * sin(a), 174 - 9 * cos(a), 2, 25)
    T("CAMME", 426, 95, 9)
    T("ALBERO", 414, 171, 9)
    T("%03d GRADI" % int(tick * 360 % 720), 393, 203, 26, 1, True)
    R(0, 230, 480, 1, 5)
    T("PAUSA" if state["stop"] else "MOTO RALLENTATO", 14, 238, 25)
    T("%d GIRI/MIN VISUALIZZATI" % state["rpm"], 198, 238, 9)
    T(
        "TAB  GRUPPO    SU/GIU  REGIME   SPAZIO  PAUSA   DESTRA  +5 GRADI   ESC  ESCI",
        240,
        256,
        11,
        1,
        True,
    )


from pathlib import Path
import zlib, json
from functools import lru_cache
from livrea import canvas

pieces = json.loads(
    zlib.decompress(Path(__file__).with_name("organi.dat").read_bytes())
)


@lru_cache(40)
def part(n):
    w, h, hexdata = pieces[str(n)]
    p = canvas(w, h)
    for k, index in enumerate(bytes.fromhex(hexdata)):
        x = k % w
        y = k // w
        if not index:
            continue
        color = {1: 0, 2: 4, 4: 7, 5: 9}[index]
        if n == 62 and x > 34 and 17 < y < 88:
            color = {1: 32, 2: 34, 4: 36, 5: 39}[index]
            if 30 < y < 62 and x > 47:
                color = {1: 1, 2: 5, 4: 7, 5: 9}[index]
        if (x + y) % 11 == 0 and index > 1:
            color += 1
        p.set_at((x, y), color)
    return pg.transform.scale(p, (round(w * 1.35), round(h * 1.35)))


def external(v, state):
    angle = state["turn"] * 2 * pi
    opening = state["exploded"]
    R(0, 0, 480, 270, 0)
    for y in range(24, 231):
        R(0, y, 480, 1, 192 + min(15, int((y - 24) / 14)))
    for i in range(0, 480, 16):
        R(i, 25, 1, 206, 2)
    for j in range(28, 230, 16):
        R(0, j, 480, 1, 2)
    T("BANCO   /   GRUPPO MOTOPROPULSORE", 12, 8, 55)
    T(full(v), 467 - len(full(v)) * 6, 8, 11)
    E(50, 204, 380, 23, 1)
    x = 85 - int(43 * opening)
    y = 75 + int(sin(angle * 2))
    gear = [77, 80, 78, 78, 77, 79][v["box"]]
    gx = x + 159 + int(88 * opening)
    for u in [x + 103, x + 158, gx + 54]:
        R(u, 167, 5, 49, 6)
        R(u + 1, 167, 1, 48, 9)
        R(u - 8, 214, 21, 3, 7)
    if opening:
        for i in range(x + 174, gx + 24, 6):
            R(i, 172, 3, 1, 55)
        L(x + 111, 78, x + 111, 110, 55)
    s.blit(part(gear), (gx, 100))
    s.blit(part(62), (x, y))
    # Coperchio, condotti, pompa e alimentazione.
    lift = int(17 * opening)
    intake = v["intake"]
    s.blit(part([64, 65, 208][intake]), (x + 31, y - (38 if intake == 2 else 4) - lift))
    unit = v.get("unit", {})
    six = unit.get("e") == 0
    if unit.get("m") == 7:
        for i in range(6 if six else 8):
            R(x + 53 + i * 12, y - 19 - lift, 6, 19, 37)
            R(x + 54 + i * 12, y - 17 - lift, 2, 14, 10)
        R(x + 50, y - 21 - lift, 97, 5, 8)
    elif intake != 2:
        count = (1, 1, 3, 2, 1, 1, 2)[unit["m"]] if unit else 1 + intake
        for i in range(count):
            u = x + 76 + i * 36 - 18 * (count - 1)
            h = y - 27 - lift
            s.blit(pg.transform.scale(part(70), (32, 34)), (u, h))
            E(u - 3, h, 37, 8, 1)
            E(u - 3, h - 2, 37, 8, 9)
            E(u + 3, h, 25, 4, 5)
            R(u + 12, h - 2, 6, 2, 12)
    for i in range(3 if six else 4):
        u = x + 61 + i * 26
        L(u, y + 44, u - 4, y + 29, 0)
        L(u + 1, y + 44, u - 3, y + 29, 37)
        R(u - 1, y + 43, 5, 3, 10)
    axles = [
        (x + 12, y + 98, 14),
        (x + 45, y + 102, 15),
        (x + 11, y + 20, 10),
        (x + 26, y + 32, 9),
    ]
    for j, k in [(0, 1), (1, 3), (3, 2), (2, 0)]:
        u, q, r = axles[j]
        w, h, rr = axles[k]
        length = ((h - q) ** 2 + (w - u) ** 2) ** 0.5
        nx = (h - q) / length
        ny = -(w - u) / length
        u += nx * r
        q += ny * r
        w += nx * rr
        h += ny * rr
        rod(u, q, w, h, 3)
        for i in range(12):
            m = (i / 12 + state["turn"] * 2 * pi * 14 / length) % 1
            R(u + (w - u) * m, q + (h - q) * m, 2, 2, 1)
    for u, q, r in axles:
        pulley(u, q, r, angle * 14 / r)
    # Ventola sul mozzo della pompa.
    u = x + 12
    q = y + 98
    for j in range(5):
        a = angle + j * pi * 0.4
        P(
            7,
            (u, q),
            (u + 25 * cos(a), q + 25 * sin(a)),
            (u + 22 * cos(a + 0.34), q + 22 * sin(a + 0.34)),
        )
        L(u, q, u + 24 * cos(a), q + 24 * sin(a), 10)
    C(u, q, 5, 1)
    C(u, q, 3, 10)
    from magazzino import manifolds, unitname

    T(
        unitname(v) + "   " + manifolds[unit["m"]]
        if unit
        else ["SERIE", "DOPPIO", "VOLUMETRICO"][intake],
        13,
        32,
        55,
    )
    T(
        ["4 MARCE", "5 MARCE", "3 MARCE", "AUTO 3", "4 CORSA", "4 UNIV."][v["box"]],
        378,
        32,
        55,
    )
    T(
        ("SCHEMA V6    /    " if six else "SCHEMA V8    /    ")
        + ("FERMO" if state["stop"] else "MOTO RALLENTATO"),
        12,
        237,
        25,
    )
    T(
        "TAB  CILINDRI   X  ESPLOSO   SPAZIO  PAUSA   SU/GIU  REGIME   ESC  ESCI",
        240,
        255,
        11,
        1,
        True,
    )
