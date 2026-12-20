"""Banco cambio e differenziale. Una prova lanciata usa un esemplare separato."""

import math
import pygame as pg
import rapporti as rp
from arte import R, T, L, C, P, E, s
from modelli import short
from motore import Run, ratios, options, bill, mount
from banco import gear, bolt


def start(v, origin, wet):
    b = dict(
        origin=origin,
        row=0,
        wet=wet,
        axle=v["axle"],
        elapsed=0,
        cache={},
        msg="",
        confirm=False,
    )
    select(v, b, v["box"])
    return b


def select(v, b, box):
    spec = v.get("gear_sets", {}).get(str(box))
    b.update(
        box=box,
        train=list(spec[0] if spec else rp.gears[box]),
        rpm=spec[1] if spec else 0,
    )


def trial(v, b):
    w = dict(v, box=b["box"], axle=b["axle"])
    rp.install(w, b["train"], b["rpm"])
    return w


def quote(g, v, b):
    if b["origin"] == "gallery":
        return (0, 0, 0)
    old = rp.setup(dict(v, box=b["box"]))[0]
    cost = sum(
        18
        for a, c, base in zip(old, b["train"], rp.gears[b["box"]])
        if a != c and c != base
    )
    return bill(g, 7, b["box"]), bill(g, 0, b["axle"]), cost


def event(g, v, b, k, d, dy, ok):
    b["msg"] = ""
    if b["confirm"]:
        if k == pg.K_ESCAPE:
            b["confirm"] = False
        if k != pg.K_y:
            return
        b["confirm"] = False
        costs = quote(g, v, b)
        if sum(costs) > g["cash"]:
            b["msg"] = "FONDI INSUFFICIENTI"
            return
        if b["origin"] != "gallery":
            mount(g, 7, b["box"])
            mount(g, 0, b["axle"])
            g["cash"] -= costs[2]
        v.update(trial(v, b))
        b.update(start(v, b["origin"], b["wet"]))
        b["msg"] = "CAMBIO PRONTO"
        return "save"
    if k == pg.K_ESCAPE:
        return "exit"
    row = b["row"] = (b["row"] + dy) % (3 + len(b["train"]))
    if d or k in (pg.K_TAB, pg.K_x, pg.K_f, pg.K_r):
        b["elapsed"] = 0
    if k == pg.K_TAB:
        b.update(train=list(rp.gears[b["box"]]), rpm=0)
    if k == pg.K_x:
        if len(b["train"]) == 4:
            b.update(train=list(rp.historic), rpm=4500)
            b["msg"] = "PROFILO DOS"
        else:
            b["msg"] = "DOS RICHIEDE 4 MARCE"
    if k == pg.K_f:
        b["wet"] = not b["wet"]
    if d:
        if row == 0:
            select(v, b, (b["box"] + d) % len(rp.gears))
        elif row == 1:
            b["axle"] = (b["axle"] + d) % 3
        elif row == 2:
            rpm = b["rpm"] or rp.standard(dict(v, box=b["box"]))
            b["rpm"] = min(6200, max(3800, round(rpm / 50) * 50 + 100 * d))
        elif not rp.adjust(b["train"], row - 3, d):
            b["msg"] = "LIMITE RAPPORTO"
    if ok:
        w = trial(v, b)
        if sum(quote(g, v, b)) > g["cash"]:
            b["msg"] = "FONDI INSUFFICIENTI"
        elif (
            w["box"] == v["box"]
            and w["axle"] == v["axle"]
            and w["gear_sets"] == v.get("gear_sets", {})
        ):
            b["msg"] = "GIA IN USO"
        else:
            b["confirm"] = True


def speed(ratio, axle, rpm):
    return rpm * math.tau * 0.32 * 0.06 / (ratio * ratios[axle])


def run(v, wet):
    a = Run(dict(v, fuel=10), wet)
    samples = []
    for i in range(120 * 45):
        a.tick(1 / 120, 1, 0, True)
        if i % 4 == 0:
            samples.append((a.gear, a.rpm, a.speed, a.x, a.lock))
        if a.x >= 402:
            return ((i + 1) / 120, a.speed * 3.6, 10 - a.v["fuel"]), samples
    return (None, None, None), samples


def test(b, v):
    key = (v["box"], v["axle"], rp.setup(v), b["wet"])
    if key not in b["cache"]:
        if len(b["cache"]) >= 16:
            b["cache"].clear()
        b["cache"][key] = run(v, b["wet"])
    return b["cache"][key]


def gears(x, y, ratio, t, phase, engaged, number):
    # Vista in sezione. Due primitivi tangenti e rotazioni in opposizione di fase.
    n, m = rp.pair(ratio)
    R(5, 25, 224, 119, 1)
    for i in range(10):
        R(10 + i * 22, 28, 2, 112, 3)
        R(12 + i * 22, 28, 1, 112, 5)
    for pad, c in ((0, 6), (2, 9), (3, 4), (7, 2), (9, 0)):
        P(
            c,
            (12 + pad, 48 + pad),
            (34 + pad, 29 + pad),
            (140, 29 + pad),
            (155, 42 + pad),
            (201 - pad, 42 + pad),
            (221 - pad, 62 + pad),
            (221 - pad, 112 - pad),
            (206 - pad, 130 - pad),
            (154, 130 - pad),
            (140, 141 - pad),
            (33 + pad, 141 - pad),
            (12 + pad, 122 - pad),
        )
    for j in range(6):
        R(25, 112 + j * 3, 181, 2, 64 + j % 3)
        for q in range(5):
            R(26 + (q * 41 + int(70 * t) + j * 13) % 157, 112 + j * 3, 5, 1, 68)
    for u, h in ((30, 47), (30, 124), (145, 56), (144, 118), (204, 63), (204, 111)):
        bolt(u, h)
    r = round(m * 0.87)
    a = phase * m / n
    gear(x, y, r, math.pi / m - a * n / m, m)
    gear(x + 70, y, 70 - r, math.pi + a, n)
    for u, rad, q in ((x, r, math.pi / m - a * n / m), (x + 70, 70 - r, math.pi + a)):
        for size, c in (
            (rad * 0.53, 4),
            (rad * 0.49, 7),
            (rad * 0.44, 3),
            (rad * 0.33, 8),
            (rad * 0.26, 1),
        ):
            C(u, y, max(2, int(size)), c)
        for j in range(6):
            z = q + j * math.pi / 3
            C(
                u + rad * 0.64 * math.cos(z),
                y + rad * 0.64 * math.sin(z),
                max(1, int(rad * 0.095)),
                1,
            )
        bolt(u, y)
        L(u, y, u + rad * 0.34 * math.cos(q), y + rad * 0.34 * math.sin(q), 25)
    R(159, 29, 69, 13, 1)
    R(157, 129, 71, 13, 1)
    C(164, 135, 3, 55 if engaged else 39)
    T("M%d  " % number + ("PRESA" if engaged else "LIBERA"), 171, 130, 10)
    T(
        "%d / %d" % (m, n) if abs(ratio - m / n) < 1e-6 else "%.3f" % ratio,
        194,
        31,
        25,
        1,
        True,
    )


def graph(v, train, rpm, highlight, current):
    R(233, 25, 241, 119, 1)
    top = max(120, math.ceil(speed(train[-1], v["axle"], 6350) / 50) * 50)

    def X(kmh):
        return 261 + kmh * 204 / top

    def Y(revs):
        return 125 - revs / 80

    T("GIRI", 240, 28, 9)
    T("KM/H", 436, 28, 9)
    for n in range(1, 7):
        y = Y(n * 1000)
        L(259, y, 466, y, 3)
        if n % 2 == 0:
            T(str(n) + "K", 239, y - 5, 8)
    for kmh in range(0, top + 1, 50):
        x = X(kmh)
        L(x, 44, x, 125, 3)
        T(kmh, x, 129, 8, 1, True)
    R(260, 44, 206, 3, 35)
    L(260, Y(rpm), 466, Y(rpm), 69)
    for i, r in enumerate(train):
        begin = 0 if i == 0 else speed(train[i - 1], v["axle"], rpm)
        end = speed(r, v["axle"], rpm if i < len(train) - 1 else 6350)
        bottom = 0 if i == 0 else rpm * r / train[i - 1]
        L(
            X(begin),
            Y(bottom),
            X(end),
            Y(6350 if i == len(train) - 1 else rpm),
            25 if i == highlight else 55,
        )
        if i:
            L(X(begin), Y(bottom), X(begin), Y(rpm), 6)
    k, rev, ms, dist, lock = current
    C(X(ms * 3.6), Y(min(rev, 6400)), 3, 40 if lock else 12)
    T("%d   %04d RPM   %03d KM/H" % (k + 1, rev, ms * 3.6), 353, 28, 11, 1, True)


def show(g, v, b, t):
    w = trial(v, b)
    train, rpm = rp.setup(w)
    old = test(b, v)[0]
    stats, frames = test(b, w)
    frame = int(b["elapsed"] * 30) % (len(frames) + 45)
    sample = frames[min(frame, len(frames) - 1)]
    b["sound"] = (sample[1], int(not sample[4] and frame < len(frames)), sample[2])
    selected = b["row"] - 3 if b["row"] >= 3 else sample[0]
    R(0, 0, 480, 270, 0)
    T("RAPPORTI", 8, 1, 55, 2, False, True)
    T(short(w), 122, 6, 11)
    T("PIOGGIA" if b["wet"] else "ASCIUTTO", 319, 6, 25)
    T("PROVA" if b["origin"] == "gallery" else "$%d" % g["cash"], 408, 6, 55)
    # L'albero di uscita segue la distanza percorsa, in scala temporale 1:120.
    phase = sample[3] * ratios[w["axle"]] / (0.32 * 120)
    gears(
        85,
        85,
        train[selected],
        t,
        phase,
        selected == sample[0] and not sample[4],
        selected + 1,
    )
    graph(w, train, rpm, selected, sample)
    rows = [
        ("CAMBIO", options[7][b["box"]]),
        ("PONTE", "%.2f" % ratios[b["axle"]]),
        ("CAMBIA A", "%d RPM" % rpm),
    ]
    for j, r in enumerate(train):
        rows.append(
            (
                "MARCIA %d" % (j + 1),
                "%.3f   %3d KM/H" % (r, round(speed(r, b["axle"], rpm))),
            )
        )
    for j, (label, value) in enumerate(rows):
        y = 147 + j * 13
        sel = b["row"] == j
        R(5, y, 224, 12, 25 if sel else 1)
        T(label, 12, y + 1, 0 if sel else 9)
        T(value, 102, y + 1, 0 if sel else 11)
    R(233, 147, 241, 103, 2)
    T("402 M   AUTO    PRIMA     DOPO", 241, 150, 55)
    for j, (name, fmt) in enumerate(
        zip(("TEMPO  S", "USCITA KM/H", "BENZINA L"), ("%.3f", "%.1f", "%.3f"))
    ):
        T(name, 241, 164 + j * 12, 9)
        for i, col in enumerate((old, stats)):
            T(
                fmt % col[j] if col[j] is not None else "N.D.",
                338 + 61 * i,
                164 + j * 12,
                11 if not i else 25,
            )
    R(240, 202, 225, 2, 5)
    costs = quote(g, v, b)
    T("CAMBIO $%d  PONTE $%d  MARCE $%d" % costs, 240, 207, 9)
    T(
        b["msg"]
        or ("PROVA GRATIS" if b["origin"] == "gallery" else "TOTALE $%d" % sum(costs)),
        241,
        223,
        55,
        1 if b["msg"] else 2,
    )
    T(
        "Y CONFERMA   ESC ANNULLA"
        if b["confirm"]
        else "FRECCE REGOLA  X DOS  TAB SERIE  F METEO  R PROVA  INVIO MONTA  ESC ESCI",
        240,
        255,
        11,
        1,
        True,
    )
