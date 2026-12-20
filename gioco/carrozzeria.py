"""Cabina verniciatura. L'anteprima resta separata dall'auto fino alla conferma."""

import pygame as pg
from math import sin, cos
import arte, scocca as body
from arte import R, L, T, E, C
from modelli import mid, short, models
from livrea import car
from riviera import tail
from motore import Run


def start(v, origin):
    return dict(
        origin=origin, trial=v.copy(), row=0, compare=False, confirm=False, msg=""
    )


def event(g, v, state, key, d, dy, ok):
    b = state
    trial = b["trial"]
    total = sum(body.quote(v, trial))
    demo = b["origin"] == "gallery"
    if b["confirm"]:
        if key == pg.K_ESCAPE:
            b["confirm"] = False
        elif key == pg.K_y:
            b["confirm"] = False
            if not demo:
                if total > g["cash"]:
                    return
                g["cash"] -= total
            b["work"] = [k for k, c in enumerate(body.quote(v, trial)) if c]
            b["age"] = 0
            v.update(trial)
            b["msg"] = "PROVA PRONTA" if demo else "LAVORO ESEGUITO"
            return "save"
        return
    b["work"] = []
    b["msg"] = ""
    if key == pg.K_ESCAPE:
        return "exit"
    if key == pg.K_TAB:
        b["compare"] = not b["compare"]
        return
    b["compare"] = False
    k = b["row"] = (b["row"] + dy) % 5
    if d:
        body.change(trial, k, (trial.get(body.keys[k], 0) + d) % len(body.choices[k]))
    if ok and total:
        if demo or total <= g["cash"]:
            b["confirm"] = True
        else:
            b["msg"] = "FONDI INSUFFICIENTI"


def booth(t):
    R(0, 0, 480, 270, 0)
    for x in range(0, 344, 43):
        R(x, 24, 42, 99, 3)
        R(x + 1, 24, 1, 99, 5)
        for y in range(26, 121, 22):
            R(x + 3, y, 2, 1, 7)
            R(x + 37, y, 2, 1, 1)
    for y, c in [(88, 16), (91, 19), (96, 22), (99, 25), (102, 1)]:
        R(0, y, 344, 4, c)
    for x in (11, 111, 211):
        R(x, 24, 92, 9, 1)
        R(x + 2, 25, 88, 5, 50)
        R(x + 5, 26, 82, 3, 56)
        R(x + 6, 27, 80, 1, 12)
        for j in range(10):
            L(x + 6 + j * 8, 31, x - 12 + j * 8, 58, 4)
    for x in (5, 321):
        R(x, 20, 16, 112, 1)
        R(x + 2, 20, 10, 112, 5)
        R(x + 4, 20, 3, 112, 7)
        for j in range(4):
            R(x + 6, 54 + j * 12, 6, 6, 2)
    for x in (27, 285):
        R(x, 54, 30, 19, 1)
        for j in range(5):
            R(x + 2, 56 + j * 3, 26, 1, 6)
        R(x, 100, 30, 28, 34)
        for j in range(4):
            R(x, 101 + j * 6, 30, 2, 37)
            R(x + 5, 101 + j * 6, 20, 1, 9)
    R(0, 125, 344, 25, 2)
    for x in range(-60, 400, 40):
        L(x, 125, x + (x - 170) // 4, 150, 5)
    R(6, 140, 332, 10, 1)
    R(6, 140, 332, 2, 8)
    for x in range(8, 332, 12):
        for j in range(5):
            R(x + j, 148 - j, 6, 1, 70)
    for j in range(9):
        R(351 + 13 * j, 139, 8, 2, 56 if (int(t * 6) + j) % 9 == 0 else 4)


def tools(v, b, zoom):
    # Le scintille seguono il bordo della lamiera. La nebbia avanza sulla vernice.
    work = b.get("work", [])
    age = b.get("age", 0)
    if not work or age >= 1.30:
        return
    q = age * len(work) / 1.30
    k = work[int(q)]
    u = q % 1
    m = models[mid(v)]
    w = m["w"] * zoom
    roof = 139 - 16 * zoom - (m["h"] - 14) * 1.2 * zoom + v.get("chop", 0) * 4 * zoom
    if k in (0, 3):
        x, y = 172 + w * (u * 0.23 - 0.18), roof + 5
    elif k == 4:
        x, y = 172 + w * (u * 0.45 - 0.23), 109
    else:
        x, y = 172 + (0.46 if k == 1 else -0.46) * w, 115 - 6 * u
    if k < 3:
        for j in range(19):
            a = j * 2.39
            f = (age * 6 + j * 0.61) % 1
            r = f * (10 + j % 7 * 3)
            X = x + cos(a) * r
            Y = y + sin(a) * r + 14 * f * f
            L(
                X,
                Y,
                X + 2 * cos(a),
                Y + 2 * sin(a) + f,
                27 if f < 0.3 else 25 if f < 0.72 else 38,
            )
        C(x, y, 3, 56)
        L(x - 6, y, x + 6, y, 12)
        L(x, y - 5, x, y + 5, 12)
    else:
        for j in range(110):
            f = (age * 4 + j * 0.61) % 1
            R(x + 12 - 22 * f, y + sin(j * 3.7) * 11 * f, 1, 1, 9 if j % 3 else 12)


def show(g, v, b, t):
    trial = b["trial"]
    view = v if b["compare"] else trial
    demo = b["origin"] == "gallery"
    booth(t)
    T("KUSTOM", 8, 0, 25, 2, False, True)
    T(short(view), 108, 5, 11)
    T("PROVA LIBERA" if demo else "CASSA  $%d" % g["cash"], 355, 5, 55)
    R(0, 20, 480, 2, 19)
    zoom = min(1.33, 329 / models[mid(view)]["w"])
    car(view, 29, 139, t, zoom=zoom)
    tools(view, b, zoom)
    R(345, 24, 135, 110, 2)
    T("PRIMA" if b["compare"] else "ANTEPRIMA", 412, 29, 25, 1, True)
    arte.s.blit(tail(Run(view), t, int(t * 1.3) % 3 == 1), (352, 47))
    T(
        "STOP" if int(t * 1.3) % 3 == 1 else "POSTERIORE",
        412,
        115,
        40 if int(t * 1.3) % 3 == 1 else 8,
        1,
        True,
    )
    fees = body.quote(v, trial)
    total = sum(fees)
    for k, label in enumerate(body.labels):
        y = 155 + 17 * k
        active = b["row"] == k
        valid = body.allowed(mid(v), k)
        R(6, y, 245, 16, 53 if active and valid else 4 if active else 2)
        T(label, 12, y + 2, 0 if active and valid else 9)
        T(
            body.choices[k][view.get(body.keys[k], 0)] if valid else "N.D.",
            112,
            y + 2,
            0 if active and valid else 11 if valid else 6,
        )
        if fees[k]:
            T("$%d" % fees[k], 211, y + 2, 0 if active else 25)
    R(256, 155, 219, 84, 1)
    T("MASSA   %d KG   %+d KG" % (view["mass"], view["mass"] - v["mass"]), 264, 159, 11)
    T(
        "ARIA A 100 KM/H   %+d N"
        % round((body.drag(view) - body.drag(v)) * (100 / 3.6) ** 2),
        264,
        175,
        55,
    )
    T(
        "URTI +40%   "
        + ("ANT " if view.get("bare_front") else "")
        + ("POST" if view.get("bare_rear") else "")
        if body.mask(view) & 6
        else "PROTEZIONE DI SERIE",
        264,
        191,
        40 if body.mask(view) & 6 else 9,
    )
    T(
        b["msg"] or ("GRATIS" if demo else "TOTALE $%d" % total),
        264,
        210,
        25,
        1 if b["msg"] else 2,
    )
    T(
        (
            "Y CONFERMA       ESC RIVEDI"
            if b["confirm"]
            else "SU GIU VOCE   < > CAMBIA   TAB CONFRONTA   INVIO APPLICA   ESC ESCI"
        ),
        240,
        250,
        11,
        1,
        True,
    )
