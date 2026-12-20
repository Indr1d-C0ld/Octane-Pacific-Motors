"""Banco a rulli. La prova impiega la stessa integrazione delle gare."""

from math import sin, cos, pi, asin, sqrt
import pygame as pg
import gomma_singola, cerchi
from arte import R, E, L, T, P, C
import pneumatici as tyre
from motore import Run, fit, mount, bill, options
from modelli import short


def start(v, origin, wet):
    f, r = tyre.pressures(v)
    return dict(
        origin=origin,
        row=0,
        rubber=v["rubber"],
        front=f,
        rear=r,
        wet=wet,
        swap=False,
        confirm=False,
        msg="",
        elapsed=0,
        results={},
    )


def trial(v, b):
    w = v.copy()
    fit(w, 2, b["rubber"])
    w.update(front_bar=b["front"], rear_bar=b["rear"])
    if b["swap"]:
        tyre.rotate(w)
    return w


def quote(g, b):
    return 0 if b["origin"] == "gallery" else bill(g, 2, b["rubber"]) + 12 * b["swap"]


def event(g, v, b, k, d, dy, ok):
    if b.get("detail"):
        return gomma_singola.event(g, v, b, k, d, dy, ok)
    if k == pg.K_q and not b["confirm"]:
        gomma_singola.enter(b, v)
        return
    b["msg"] = ""
    if b["confirm"]:
        if k == pg.K_ESCAPE:
            b["confirm"] = False
        if k != pg.K_y:
            return
        b["confirm"] = False
        w = trial(v, b)
        if b["origin"] != "gallery":
            if g["cash"] < quote(g, b) or not mount(g, 2, b["rubber"]):
                b["msg"] = "CREDITO INSUFFICIENTE"
                return
            g["cash"] -= 12 * b["swap"]
        for field in ("cross", "deficit"):
            v.pop(field, None)
        v.update(w)
        b.update(start(v, b["origin"], b["wet"]))
        b["msg"] = "REGOLAZIONI APPLICATE"
        return "save"
    if k == pg.K_ESCAPE:
        return "exit"
    if k == pg.K_TAB:
        b["elapsed"] = 0
    row = b["row"] = (b["row"] + dy) % 5
    if d:
        b["elapsed"] = 0
        if row == 0:
            b.update(rubber=(b["rubber"] + d) % 3, swap=False)
        elif row in (1, 2):
            key = ("front", "rear")[row - 1]
            b[key] = min(27, max(15, b[key] + d))
        elif row == 3:
            b["wet"] = not b["wet"]
        elif row == 4:
            check = trial(v, b)
            if (
                abs(check.get("bias", 0)) < 0.01
                and not any(tyre.losses(check))
                and not any(check.get("cross", ()))
            ):
                b["msg"] = "USURA UNIFORME"
            else:
                b["swap"] = not b["swap"]
    if ok:
        if quote(g, b) > g["cash"]:
            b["msg"] = "CREDITO INSUFFICIENTE"
        elif (
            not b["swap"]
            and v["rubber"] == b["rubber"]
            and tyre.pressures(v) == (b["front"], b["rear"])
        ):
            b["msg"] = "GIA IN USO"
        else:
            b["confirm"] = True


def simulate(v, wet):
    w = dict(v, fuel=10)
    a = Run(w, wet)
    samples = []
    for i in range(3600):
        braking = a.speed >= 100 / 3.6
        if braking:
            start = a.x
            break
        if i % 4 == 0:
            samples.append(
                (a.x, a.speed, a.tf, a.tr, a.pf, a.pr, a.slip_angle, a.rpm, False)
            )
        a.tick(1 / 120, 1, 0, True)
    else:
        return None, None, samples
    for j in range(2400):
        if j % 4 == 0:
            samples.append(
                (a.x, a.speed, a.tf, a.tr, a.pf, a.pr, a.slip_angle, a.rpm, True)
            )
        if a.speed <= 0:
            break
        a.tick(1 / 120, 0, 1, True)
    samples.append((a.x, 0, a.tf, a.tr, a.pf, a.pr, a.slip_angle, a.rpm, True))
    return i / 120, a.x - start if a.speed == 0 else None, samples


def result(b, v):
    key = (
        v["rubber"],
        tyre.pressures(v),
        tyre.individual(v),
        tuple(tyre.losses(v)),
        b["wet"],
    )
    cache = b["results"]
    if key not in cache:
        if len(cache) > 12:
            cache.clear()
        cache[key] = simulate(v, b["wet"])
    return cache[key]


def drum(x, y, a):
    for j in range(16):
        c = (3, 5, 7, 9, 10, 9, 7, 6, 5, 4, 3, 2, 1, 2, 3, 4)[j]
        R(x, y + j, 97, 1, c)
    for j in range(18):
        dx = (j * 6 + int(5 * sin(a))) % 95
        L(x + dx, y + 2, x + dx + 2, y + 12, 5)
    E(x + 89, y, 15, 16, 1)
    E(x + 90, y + 1, 13, 13, 7)
    C(x + 96, y + 7, 4, 2)
    L(x + 96, y + 7, x + 96 + 3 * sin(a), y + 7 + 3 * cos(a), 10)


def rubber(x, y, a, used, kind, rim, brake, bar):
    # Proiezione cilindrica del battistrada e cerchio in prospettiva.
    radius = 47
    width = (34, 37, 44)[kind]
    E(x - 29, y - 47, 58, 94, 0)
    flat = round(4 + max(0, 2.1 - bar) * 7)
    for j in range(-47, 48 - flat):
        z = sqrt(max(0, 1 - (j / radius) ** 2))
        u = x - round(29 * z)
        phase = int(47 * (asin(j / 47) - a))
        light = 2 + int(3 * max(0, 1 - abs(j + 25) / 25))
        R(u, y + j, width + 1, 1, light)
        for h in range(width):
            p = (phase + h // 5) % 10
            if kind == 1:
                groove = (phase + abs(h - width // 2) // 2) % 11
                cut = h in (9, 10, 25, 26) or groove < 3
                edge = groove == 3
            elif kind == 0:
                cut = h % 9 < 2 or (p < 2 and h % 9 < 7)
                edge = h % 9 == 2 or p == 2
            else:
                cut = False
                edge = h in (4, width - 6)
            shade = light + (1 if edge else 0)
            if cut:
                shade = max(0, light - 4 + int(used / 30))
            if (h * 31 + phase * 7) % 89 < used * 0.11:
                shade = max(0, shade - 2)
            if j < -38:
                shade += 1
            if h == 1 or h == width - 2:
                shade += 1
            if shade != light:
                R(u + h, y + j, 1, 1, shade)
    x += width
    for rx, ry, c in (
        (30, 47, 0),
        (29, 46, 5),
        (28, 45, 2),
        (26, 43, 1),
        (24, 38, 3),
        (23, 37, 0),
        (21, 34, 10),
        (20, 32, 5),
        (19, 30, 1),
        (16, 26, 4),
    ):
        E(x - rx, y - ry, rx * 2, ry * 2, c)
    for i in range(44):
        u = a + i * 2 * pi / 44
        L(
            x + 25 * cos(u),
            y + 40 * sin(u),
            x + 27 * cos(u),
            y + 42 * sin(u),
            10 if i % 22 < 6 else 3,
        )
    for j in range(int(used / 5)):
        u = a + j * 2.39
        L(
            x + 25 * cos(u),
            y + 38 * sin(u),
            x + 28 * cos(u + 0.06),
            y + 44 * sin(u + 0.06),
            0,
        )
    for i in range(15):
        u = i * 2 * pi / 15 + a
        R(x + 14 * cos(u), y + 23 * sin(u), 2, 2, 0)
    R(x + 9, y - 9, 8, 18, 37 if brake else 34)
    L(x + 10, y - 8, x + 10, y + 6, 40)
    for i in range(5 + rim):
        u = a + i * 2 * pi / (5 + rim)
        for j, c in ((3, 2), (2, 8), (1, 10)):
            P(
                c,
                (x + j, y + 1),
                (x + 18 * cos(u - 0.16) + j, y + 28 * sin(u - 0.16)),
                (x + 18 * cos(u + 0.16) + j, y + 28 * sin(u + 0.16)),
            )
    for rx, ry, c in [(8, 12, 1), (7, 11, 9), (6, 9, 5), (4, 6, 11)]:
        E(x - rx, y - ry, 2 * rx, 2 * ry, c)
    for i in range(5):
        u = a + i * 2 * pi / 5
        R(x + 5 * cos(u), y + 8 * sin(u), 2, 2, 1)
    if rim >= 3:
        cerchi.draw(x, y, 49, 78, rim, a)
    R(x - width - 11, y + 47 - flat, width + 22, flat, 0)


def show(g, v, b, t):
    if b.get("detail"):
        return gomma_singola.show(g, v, b, t)
    w = trial(v, b)
    original = result(b, v)
    changed = result(b, w)
    samples = changed[2]
    frame = int(b["elapsed"] * 30) % (len(samples) + 55)
    dist, speed, tf, tr, pf, pr, slip, rpm, brake = samples[
        min(frame, len(samples) - 1)
    ]
    b["sound"] = (rpm, not brake, speed)
    R(0, 0, 480, 270, 0)
    T("PIT STOP", 7, 1, 25, 2, False, True)
    T(short(v), 136, 6, 11)
    T("PROVA" if b["origin"] == "gallery" else "$%d" % g["cash"], 408, 6, 55)
    for x in range(0, 300, 10):
        R(x, 24, 9, 126, 2)
        R(x + 1, 24, 1, 126, 3)
    for y, c in ((44, 53), (48, 55), (52, 50), (56, 1)):
        R(0, y, 300, 4, c)
    for j, (temp, bar, used) in enumerate(zip((tf, tr), (pf, pr), tyre.wear(w))):
        x = 72 + 149 * j
        E(x - 63, 134, 126, 18, 0)
        drum(x - 52, 132, -dist / 0.095)
        rubber(
            x - 18, 86, dist / 0.32 + j * slip, used, w["rubber"], w["rim"], brake, bar
        )
        R(x - 62, 24, 126, 13, 1)
        T(
            ("ANTERIORE" if not j else "POSTERIORE") + "  %d%%" % (100 - used),
            x,
            26,
            11,
            1,
            True,
        )
        T("%.2f BAR   %d C" % (bar, temp), x, 151, 40 if temp > 85 else 55, 1, True)
    R(300, 24, 180, 141, 1)
    T("PROVA SUI RULLI", 390, 30, 9, 1, True)
    T("%03d KM/H" % round(speed * 3.6), 390, 47, 25 if brake else 55, 2, True)
    T(
        "STOP" if brake and not speed else "FRENATA" if brake else "ACCELERAZIONE",
        390,
        68,
        11,
        1,
        True,
    )
    R(306, 84, 168, 1, 5)
    T("TEST      PRIMA   DOPO", 311, 91, 9)
    for j, title in enumerate(("0-100 S", "100-0 M")):
        T(title, 311, 109 + 18 * j, 11)
        for i, row in enumerate((original, changed)):
            T(
                "%5.2f" % row[j] if row[j] is not None else "  N.D.",
                369 + 51 * i,
                109 + 18 * j,
                55 if i else 9,
            )
    T("TAB  RIPETI PROVA", 390, 147, 25, 1, True)
    for n, (name, value) in enumerate(
        zip(
            ("PNEUMATICI", "ANT. FREDDO", "POST. FREDDO", "FONDO TEST", "INVERTI ASSI"),
            (
                options[2][b["rubber"]],
                "%.1f BAR" % (b["front"] / 10),
                "%.1f BAR" % (b["rear"] / 10),
                "BAGNATO" if b["wet"] else "ASCIUTTO",
                "SI" if b["swap"] else "NO",
            ),
        )
    ):
        y = 168 + n * 16
        selected = n == b["row"]
        R(6, y, 234, 15, 25 if selected else 2)
        T(name, 12, y + 2, 1 if selected else 10)
        T(value, 146, y + 2, 0 if selected else 55)
    R(246, 168, 228, 79, 2)
    T(
        "Q  FORATURA  /  "
        + " ".join(tyre.corners[i] for i, x in enumerate(tyre.losses(w)) if x)
        if any(tyre.losses(w))
        else "Q  DETTAGLIO QUATTRO RUOTE",
        255,
        174,
        40 if any(tyre.losses(w)) else 11,
    )
    for j, u in enumerate(tyre.wear(w)):
        T(("ANT", "POST")[j], 255, 190 + j * 13, 8)
        R(291, 193 + j * 13, 166, 5, 1)
        R(291, 193 + j * 13, 166 * (1 - u * 0.01), 5, 55 if u < 55 else 40)
    T(
        b["msg"]
        or (
            "PROVA GRATUITA"
            if b["origin"] == "gallery"
            else "TOTALE   $%d" % quote(g, b)
        ),
        255,
        222,
        25,
        1 if b["msg"] else 2,
    )
    T(
        "Y CONFERMA   ESC ANNULLA"
        if b["confirm"]
        else "SU GIU VOCE   < > REGOLA   Q RUOTE   INVIO APPLICA   ESC INDIETRO",
        240,
        254,
        11,
        1,
        True,
    )
