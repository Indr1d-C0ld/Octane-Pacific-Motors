"""Diagnosi del treno montato, con anteprima della sospensione sul ponte."""

from math import sin, cos, pi
import pygame as pg
import pneumatici as tyre
from arte import R, L, E, C, P, T

labels = ("ANTERIORE SX", "ANTERIORE DX", "POSTERIORE SX", "POSTERIORE DX")


def enter(b, v):
    b.update(
        detail=True,
        corner=max(range(4), key=lambda j: (tyre.losses(v)[j], tyre.individual(v)[j])),
        new=False,
        msg="",
        work=0,
    )
    b.pop("sound", None)


def event(g, v, b, k, d, dy, ok):
    i = b["corner"]
    demo = b["origin"] == "gallery"
    price = tyre.repair_cost(v, i, b["new"])
    if b["confirm"]:
        if k == pg.K_ESCAPE:
            b["confirm"] = False
        if k != pg.K_y:
            return
        b["confirm"] = False
        if not price or (not demo and price > g["cash"]):
            return
        if not demo:
            g["cash"] -= price
        tyre.service(v, i, b["new"])
        b.update(
            work=1.4,
            msg="SOSTITUITA" if b["new"] else "PERDITA CHIUSA",
            elapsed=0,
            results={},
            swap=False,
        )
        return "save"
    b["msg"] = ""
    if k in (pg.K_ESCAPE, pg.K_q):
        b.update(detail=False, elapsed=0)
        return
    if d or dy:
        b.update(corner=i ^ (1 if d else 2), work=0, new=False)
    if k in (pg.K_TAB, pg.K_SPACE):
        b["new"] = not b["new"]
    if k == pg.K_f and demo:
        tyre.damage(v, i, 8, True)
        v["deficit"][i] = max(1.15, v["deficit"][i])
        b.update(results={}, work=0, msg="FORATURA DI PROVA")
    if ok:
        if not price:
            b["msg"] = "SOSTITUIRE" if tyre.individual(v)[i] >= 85 else "GOMMA INTEGRA"
        elif not demo and price > g["cash"]:
            b["msg"] = "FONDI INSUFFICIENTI"
        else:
            b["confirm"] = True


def chassis(x, y, selected, used, loss, t):
    # Telaio a longheroni, albero di trasmissione, differenziale, testate e scarichi.
    for side in (-1, 1):
        for j, c in enumerate((0, 5, 8, 6, 3, 2, 0)):
            u = x + side * (21 + j)
            L(u, y + 4, u - side * 4, y + 43, c)
            L(u - side * 4, y + 43, u - side * 4, y + 92, c)
            L(u - side * 4, y + 92, u, y + 138, c)
        for h in (24, 112):
            R(x + side * 35 - 9, y + h - 5, 18, 10, 3)
            R(x + side * 35 - 9, y + h - 4, 18, 2, 9)
            for k in range(6):
                L(
                    x + side * 28 - 3,
                    y + h - 8 + 3 * k,
                    x + side * 28 + 3,
                    y + h - 7 + 3 * k,
                    70,
                )
        for j, c in enumerate((3, 8, 10, 5)):
            u = x + side * (10 + j)
            L(u, y + 44, u, y + 99, c)
            L(u, y + 99, u + side * 8, y + 119, c)
            L(u + side * 8, y + 119, u + side * 8, y + 140, c)
        R(x + side * 12 - 4, y + 69, 9, 21, 5)
        R(x + side * 12 - 2, y + 70, 3, 19, 9)
    for h in (22, 111):
        for j, c in enumerate((1, 5, 9, 7, 5, 3, 1)):
            R(x - 39, y + h + j, 78, 1, c)
    for j, c in enumerate((3, 8, 10, 6, 3)):
        R(x + j - 2, y + 39, 1, 73, c)
    for r, c in ((12, 0), (11, 6), (10, 3), (7, 5), (5, 2)):
        C(x, y + 114, r, c)
    for j in range(8):
        u = j * pi / 4
        R(x + 8 * cos(u), y + 113 + 8 * sin(u), 2, 2, 9)
    R(x - 14, y + 11, 29, 33, 34)
    for s in (-1, 1):
        for i in range(4):
            R(x + s * 9 - 5, y + 13 + 7 * i, 11, 6, 36)
            R(x + s * 9 - 4, y + 13 + 7 * i, 9, 2, 40)
    C(x, y + 25, 10, 0)
    C(x, y + 25, 9, 9)
    C(x, y + 25, 7, 5)
    C(x, y + 25, 3, 10)
    R(x - 17, y + 2, 35, 6, 6)
    for u in range(-16, 17, 3):
        R(x + u, y + 3, 2, 4, 1)
    for i in range(4):
        u = x + (49 if i % 2 else -49)
        h = y + (25 if i < 2 else 114)
        color = 39 if loss[i] else 25 if used[i] > 55 else 55
        if i == selected:
            R(u - 14, h - 25, 29, 51, 25)
        R(u - 12, h - 23, 25, 47, 0)
        for j in range(-9, 10):
            R(u + j, h - 21, 1, 43, 3 if j % 5 else 1)
        for j in range(-19, 22, 6):
            L(u - 9, h + j, u, h + j - 2, 1)
            L(u, h + j - 2, u + 9, h + j, 1)
        R(u - 10, h + 17, 21, 3, 1)
        R(u - 10, h + 17, 21 * (1 - used[i] / 100), 3, color)
        T(tyre.corners[i], u, h - 6, color, 1, True)


def show(g, v, b, t):
    from gommista import rubber

    i = b["corner"]
    used = tyre.individual(v)
    loss = tyre.losses(v)
    bars = tyre.cold(v)
    demo = b["origin"] == "gallery"
    price = tyre.repair_cost(v, i, b["new"])
    R(0, 0, 480, 270, 0)
    T("PIT STOP", 7, 1, 25, 2, False, True)
    T("TRENO MONTATO   /   " + labels[i], 139, 7, 11)
    T("PROVA" if demo else "$%d" % g["cash"], 404, 7, 55)
    for y in range(25, 182, 8):
        R(5, y, 468, 1, 2)
    for x in range(5, 474, 8):
        R(x, 25, 1, 157, 2)
    chassis(85, 33, i, used, loss, t)
    R(161, 26, 2, 155, 4)
    for j in range(4):
        y = 29 + j * 38
        active = i == j
        c = 40 if loss[j] else 25 if active else 55
        R(168, y, 155, 35, 3 if active else 1)
        R(168, y, 3, 35, c)
        T(labels[j], 177, y + 3, 11)
        T("FORO" if loss[j] else "OK", 285, y + 3, c)
        T("%.2f BAR    %d%%" % (bars[j], 100 - used[j]), 177, y + 16, c)
        R(177, y + 29, 136, 2, 5)
        R(177, y + 29, 136 * (1 - used[j] / 100), 2, c)
    u = 397
    E(u - 58, 143, 122, 15, 0)
    rise = sin(pi * b["work"] / 1.4)
    rubber(
        u - 19,
        99 - int(14 * rise),
        b["work"] * 8,
        used[i],
        v["rubber"],
        v["rim"],
        False,
        bars[i],
    )
    if loss[i]:
        for n in range(13):
            q = (n / 13 + t * 2) % 1
            L(
                u - 37 - 23 * q,
                94 - 13 * q + n % 5,
                u - 40 - 23 * q,
                94 - 13 * q + n % 5,
                7 if n % 2 else 10,
            )
        C(u - 35, 94, 4, 0)
        C(u - 35, 94, 2, 39)
        L(u - 35, 94, u - 51, 72, 25)
        T("PERDITA", u - 58, 59, 25)
    R(u - 47, 148, 94, 3, 6)
    for j in range(2):
        L(u - 39, 166 - 13 * rise + j, u + 39, 151 + j, 36 + j)
        L(u + 39, 166 - 13 * rise + j, u - 39, 151 + j, 36 + j)
    R(u - 46, 168 - 13 * rise, 92, 4, 38)
    R(6, 187, 468, 55, 2)
    for j, label in enumerate(("RIPARA FORO", "GOMMA NUOVA")):
        R(11, 192 + j * 23, 174, 21, 25 if j == b["new"] else 1)
        cost = tyre.repair_cost(v, i, j)
        T(label, 17, 197 + j * 23, 0 if j == b["new"] else 10)
        T(
            ("TEST" if demo else "$%d" % cost) if cost else "--",
            142,
            197 + j * 23,
            0 if j == b["new"] else 9,
        )
    T(
        b["msg"] or ("BATTISTRADA ESAURITO" if used[i] >= 85 else "PRESSIONE A FREDDO"),
        200,
        195,
        55,
    )
    T(
        "RIPRISTINA IL BATTISTRADA" if b["new"] else "CONSERVA L USURA ATTUALE",
        200,
        217,
        9,
    )
    T(
        "Y CONFERMA   ESC ANNULLA"
        if b["confirm"]
        else "FRECCE RUOTA   TAB LAVORO   INVIO ESEGUI   ESC BANCO"
        + ("   F FORATURA" if demo else ""),
        240,
        253,
        11,
        1,
        True,
    )
