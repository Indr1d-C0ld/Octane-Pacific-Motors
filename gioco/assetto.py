"""Banco dinamico a due assi. La prova non avanza la stagione."""

import pygame as pg, dinamica
from math import sin, pi
from arte import R, T, C, L, P, E, wheel, s
from modelli import short
from sospensioni import limits, profiles, spec, stock, bump, Chassis

names = (
    "RIBASSO",
    "MOLLA ANT",
    "MOLLA POST",
    "AMMORT ANT",
    "AMMORT POST",
    "BARRA",
    "VELOCITA",
)
units = ("MM", "N/MM", "N/MM", "KNS/M", "KNS/M", "%", "KM/H")
tracks = ("DOSSO", "PAVE", "CURVA E FRENO")


def start(v, origin, wet):
    return dict(
        origin=origin,
        row=0,
        elapsed=0,
        confirm=False,
        values=list(spec(v)),
        speed=100,
        index=-1,
        track=0,
        msg="",
        cache={},
    )


def price(v, b):
    if (
        b["origin"] == "gallery"
        or v.get("adjustable")
        or b["values"] in (spec(v), stock(v))
    ):
        return 0
    return 95


def event(g, v, b, k, d, dy, ok):
    b["msg"] = ""
    if b["confirm"]:
        if k == pg.K_ESCAPE:
            b["confirm"] = False
        if k == pg.K_y:
            cost = price(v, b)
            b["confirm"] = False
            if g["cash"] < cost:
                b["msg"] = "FONDI INSUFFICIENTI"
                return
            if cost:
                g["cash"] -= cost
                v["adjustable"] = True
            v["suspension"] = list(b["values"])
            b["msg"] = "ASSETTO MONTATO"
            return "save"
        return
    if k == pg.K_ESCAPE:
        return "exit"
    if ok:
        b["confirm"] = True
        return
    i = b["row"] = (b["row"] + dy) % 7
    if d or k in (pg.K_x, pg.K_f, pg.K_r, pg.K_TAB):
        b["elapsed"] = 0
    if k == pg.K_f:
        b["track"] = (b["track"] + 1) % 3
    if k == pg.K_TAB:
        b["values"] = stock(v)
    if k == pg.K_x:
        b["index"] = (b["index"] + 1) % len(profiles)
        b["values"] = list(profiles[b["index"]][1])
    if d:
        lo, hi, step = (limits + [(30, 180, 10)])[i]
        if i == 6:
            b["speed"] = max(lo, min(hi, b["speed"] + d * step))
        else:
            b["values"][i] = max(lo, min(hi, b["values"][i] + d * step))


def run(v, track, speed):
    chassis = Chassis(v)
    frames = []
    peak = [0, 0]
    stop = roll = 0
    for j in range(360):
        t = j / 120
        x = (t - 0.6) * speed / 3.6
        turn = accel = 0
        if track == 0:
            road = [bump(x), bump(x - 2.7)]
        elif track == 1:
            road = [
                12 * sin(d * 1.6) + 7 * sin(d * 3.1) if 0 < d < 25 else 0
                for d in (x, x - 2.7)
            ]
        else:
            road = [0, 0]
            turn = (
                min(1, (speed / 100) ** 2) * sin(pi * (t - 0.35) / 2)
                if 0.35 < t < 2.35
                else 0
            )
            accel = -9 if 0.85 < t < 1.6 else 0
        chassis.step(1 / 120, road, accel, turn, v["shock"])
        stroke = chassis.stroke.copy()
        for i in (0, 1):
            peak[i] = max(peak[i], stroke[i])
        stop = max(stop, chassis.stop)
        roll = max(roll, abs(chassis.roll))
        frames.append((road, list(chassis.z), stroke, chassis.roll, chassis.stop))
    return frames, peak, stop, roll


def pin(x, y):
    C(x, y, 4, 0)
    C(x, y, 3, 7)
    C(x, y - 1, 2, 11)
    C(x, y, 1, 3)


def rig(x, i, frame, drop, t, v, speed):
    road, z, stroke, roll, stop = frame
    y = 92 - round(road[i] * 0.32)
    top = max(38, min(62, 47 + round((drop - z[i]) * 0.25)))
    tone = 52 if not i else 69
    # Ponte idraulico e piattaforma mobile
    for q in range(x - 48, x + 55, 8):
        L(q, 33, q, 124, 3)
    for q in range(36, 126, 8):
        L(x - 48, q, x + 54, q, 3)
    for dx in (-43, -20):
        R(x + dx, y + 24, 8, 35, 0)
        R(x + dx + 2, y + 24, 4, 35, 7)
        R(x + dx + 3, y + 24, 1, 35, 11)
    R(x - 54, y + 23, 61, 7, 0)
    R(x - 53, y + 24, 59, 1, 10)
    for q in range(9):
        L(x - 52 + q * 6, y + 28, x - 49 + q * 6, y + 25, 71)
    wheel(x - 24, y, 24, t * speed * 0.05, v["rim"] % 3)
    # Longherone e bracci articolati
    R(x - 22, top - 5, 76, 8, 0)
    R(x - 21, top - 4, 74, 5, 5)
    R(x - 21, top - 4, 74, 1, 9)
    for q in range(-16, 52, 10):
        C(x + q, top - 1, 2, 2)
    for offset in (0, 42):
        R(x + 43, top + offset, 8, 12, 4)
        R(x + 44, top + offset, 2, 12, 7)
    for a, h in ((y - 12, top + 9), (y + 11, top + 53)):
        for dy, c in enumerate((0, 9, 6, 5, 3, 0)):
            L(x - 8, a + dy, x + 47, h + dy, c)
        pin(x - 8, a + 2)
        pin(x + 47, h + 2)
    u = x + 18
    end = (y + top + 64) // 2
    R(u - 3, top, 7, end - top, 1)
    R(u - 2, top, 4, end - top, 8)
    R(u - 1, top, 1, end - top, 12)
    for q, c in enumerate((0, 3, 5, 7, 9, 6, 5, 4, 3, 2, 0)):
        R(u - 5 + q, end - 15, 1, 16, c)
    R(u - 6, top + 5, 13, 5, 36 if stroke[i] + drop > 82 else 67)
    R(u - 5, top + 6, 10, 1, 72)
    for j in range(7):
        a = top + 11 + (end - top - 16) * j / 7
        b = top + 11 + (end - top - 16) * (j + 1) / 7
        L(u - 9, a, u + 9, a - 2, tone - 3)
        L(u - 9, a + 1, u + 9, b, 0)
        L(u - 9, a, u + 9, b - 1, tone)
        L(u - 6, a, u + 3, (a + b) / 2, tone + 3)
    for h in (top, end):
        R(u - 10, h - 2, 21, 4, 3)
        L(u - 10, h - 2, u + 10, h - 2, 10)
        pin(u, h)
    R(x - 55, 124, 113, 6, 4)
    R(x - 55, 124, 113, 1, 8)
    T(
        ("ANT  " if not i else "POST  ") + "%+d MM" % round(stroke[i]),
        x,
        22,
        tone + 3,
        center=True,
    )


def show(g, v, b, t):
    s.fill(1)
    values = b["values"]
    key = (tuple(values), b["track"], b["speed"])
    if key not in b["cache"]:
        b["cache"] = {key: run(dict(v, suspension=values), *key[1:])}
    frames, peak, stop, roll = b["cache"][key]
    j = int(b["elapsed"] * 120) % 360
    R(0, 0, 480, 17, 17)
    T("PACIFIC  /  ASSETTO", 8, 4, 26)
    T(short(v), 158, 4, 11)
    T("%d KG   USURA %d%%" % (dinamica.mass(v), v["shock"]), 345, 4, 55)
    for i in (0, 1):
        rig(63 + 120 * i, i, frames[j], values[0], t, v, b["speed"])
    R(247, 21, 225, 109, 0)
    T(tracks[b["track"]] + "   /   CORSA MM", 254, 25, 11)
    T("%3d KM/H" % b["speed"], 412, 25, 25)
    for x in range(254, 470, 18):
        L(x, 39, x, 109, 3)
    for y in range(41, 111, 12):
        L(254, y, 469, y, 4 if y == 77 else 3)
    for i, c in enumerate((55, 71)):
        y = 77
        for n, f in enumerate(frames):
            h = max(39, min(109, round(77 - f[2][i] * 0.5)))
            L(254 + (n - 1) * 0.6, y, 254 + n * 0.6, h, c)
            y = h
    L(254 + j * 0.6, 39, 254 + j * 0.6, 109, 11)
    T("PICCO  %d / %d" % tuple(map(round, peak)), 254, 115, 10)
    T(
        "FINE CORSA +%.1f" % stop if stop else "ROLLIO %.1f GR" % roll,
        366,
        115,
        39 if stop else 55,
    )
    for i, (name, val, unit) in enumerate(zip(names, values + [b["speed"]], units)):
        y = 137 + 13 * i
        active = b["row"] == i
        R(8, y, 229, 12, 50 if active else 2)
        T(name, 13, y + 1, 11 if active else 9)
        lo, hi, _ = (limits + [(30, 180, 10)])[i]
        R(94, y + 5, 51, 3, 0)
        R(94, y + 5, 1 + 50 * (val - lo) / (hi - lo), 3, 26 if active else 54)
        T(
            ("%.1f" % (val / 10) if i in (3, 4) else str(val)) + " " + unit,
            157,
            y + 1,
            26 if active else 11,
        )
    R(247, 137, 225, 90, 2)
    profile = next(
        (name for name, setup in profiles if values == setup),
        "SERIE" if values == stock(v) else "PERSONALE",
    )
    T("X PROFILO   /   " + profile, 255, 142, 26)
    T(
        (
            "PIU BASSA, MENO CORSA",
            "RIGIDEZZA IN FRENATA",
            "RIGIDEZZA IN ACCELERAZIONE",
            "FRENA IL RIMBALZO ANTERIORE",
            "FRENA IL RIMBALZO POSTERIORE",
            "RIDUCE IL ROLLIO IN CURVA",
            "VELOCITA DEL BANCO",
        )[b["row"]],
        255,
        159,
        11,
    )
    T("CORSA UTILE   %d MM" % (82 - values[0]), 255, 176, 55)
    T("KIT REGOLABILE   $%d" % price(v, b), 255, 192, 9)
    T(
        b["msg"]
        or ("PROVA LIBERA" if b["origin"] == "gallery" else "CASSA   $%d" % g["cash"]),
        255,
        209,
        25,
    )
    T("F FONDO    R RIPETI    TAB SERIE    FRECCE REGOLA", 10, 234, 9)
    R(0, 249, 480, 21, 17)
    T(
        "Y CONFERMA   /   ESC ANNULLA"
        if b["confirm"]
        else "INVIO MONTA   /   ESC INDIETRO",
        240,
        254,
        26,
        center=True,
    )
