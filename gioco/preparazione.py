"""Kit aftermarket di fantasia, calibrati per il gioco."""

from modelli import mid, factory
from math import sin, cos
from arte import R, T, C, E, L


# Sigla a catalogo, fattore prezzo, incremento scarico, spostamento picco camme
def kit(v):
    model = mid(v)
    if model >= 52:
        from muscle import kits

        return kits[model - 52]
    if model >= 48:
        return [
            ("BAY 57", 0.93, 0.042, 410),
            ("RIV 65", 1.14, 0.051, 350),
            ("AMX 69", 1.06, 0.046, 500),
            ("DAY 69", 1.21, 0.055, 460),
        ][model - 48]
    mask = factory[model][0]
    if mask == 2:
        return "F WEST", 0.96, 0.044, 430
    if mask == 4:
        return "C WEST", 1.07, 0.049, 420
    return "G WEST", 1, 0.045, 400


def peak(v):
    return 3700 + v.get("unit", {}).get("shift", 0) + kit(v)[3] * v.get("cam", 0)


def torque_at(v, rpm=None):
    cam = v.get("cam", 0)
    curve = (
        1 if rpm is None else max(0.35, 1 - ((rpm - peak(v)) / (4600 - 180 * cam)) ** 2)
    )
    return (
        v["torque"]
        * curve
        * (1 + v.get("unit", {}).get("gain", v["intake"] * 0.17))
        * (1 - v["damage"] * 0.004)
        * (1 + kit(v)[2] * v.get("pipes", 0) + 0.056 * cam)
    )


def preset(v):
    if "base" not in v:
        v["base"] = v.copy()
    k = (v.get("preset", 0) + 1) % 4
    paint = v["color"]
    for key in (
        "suspension",
        "gear_sets",
        "front_bar",
        "rear_bar",
        "bias",
        "tyre_bias",
        "tyre_state",
        "deficit",
        "cross",
    ):
        v.pop(key, None)
    v.update(v["base"])
    v.update(preset=k, color=paint)
    if k:
        v.pop("suspension", None)
        v.pop("front_bar", None)
        v.pop("rear_bar", None)
        v.update(
            pressure=[0, 1, 0][k - 1],
            damping=[0, 2, 1][k - 1],
            disc=[1, 2, 1][k - 1],
            lining=[1, 2, 1][k - 1],
            scoop=[1, 2, 0][k - 1],
        )
        v.update(
            zip(
                (
                    "pipes",
                    "cam",
                    "livery",
                    "box",
                    "intake",
                    "rim",
                    "low",
                    "axle",
                    "rubber",
                    "brakes",
                    "cooling",
                ),
                [
                    (1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0),
                    (2, 2, 2, 1, 2, 2, 1, 2, 2, 1, 1),
                    (1, 0, 2, 1, 1, 0, 0, 1, 1, 1, 1),
                ][k - 1],
            )
        )


def card(v, part, j, t):
    R(12, 33, 124, 69, 0)
    R(13, 34, 122, 67, 2)
    for x in range(17, 135, 6):
        for y in range(51, 88, 6):
            R(x, y, 1, 1, 5)
    R(13, 34, 122, 13, 3)
    T(
        kit(v)[0]
        + "  /  "
        + ["EX", "CA", "GT", "PS", "AM", "FR", "PD", "HO"][part - 10]
        + str(j),
        19,
        36,
        55,
    )
    if part == 13:
        C(74, 67, 20, 7)
        C(74, 67, 18, 1)
        for n in range(13):
            a = 2.5 + 0.36 * n
            L(
                74 + 13 * cos(a),
                67 + 13 * sin(a),
                74 + 16 * cos(a),
                67 + 16 * sin(a),
                10 if n < 10 else 40,
            )
        a = [4.65, 3.8, 5.55][j] + sin(t * 12) * 0.04
        L(74, 67, 74 + 14 * cos(a), 67 + 14 * sin(a), 39)
        C(74, 67, 3, 25)
        label = ["2.1 BAR", "1.7 BAR", "2.5 BAR"][j]
    elif part == 14:
        for x in (51, 94):
            top = 53 + int(sin(t * 4) * [4, 6, 2][j])
            R(x - 2, top, 5, 30, 7)
            R(x - 1, top, 2, 30, 11)
            R(x - 6, 68, 13, 16, 36)
            R(x - 4, 68, 3, 15, 39)
            for n in range(6):
                h = top + (77 - top) * n / 6
                L(x - 10, h, x + 10, h + 2, 9)
                L(x - 10, h + 1, x + 10, h + 3, 5)
            R(x - 11, top - 2, 22, 3, 7)
        label = "AMMORTIZZATORI"
    elif part in (15, 16):
        for x in [55, 91] if part == 15 and j == 2 else [74]:
            for radius, c in [(19, 4), (18, 9), (16, 6), (12, 4), (8, 7), (5, 1)]:
                C(x, 67, radius, c)
            for n in range(12):
                a = t * 3 + n * 0.5236
                C(x + 14 * cos(a), 67 + 14 * sin(a), 2, 2)
                L(
                    x + 6 * cos(a),
                    67 + 6 * sin(a),
                    x + 10 * cos(a),
                    67 + 10 * sin(a),
                    11,
                )
            if part == 16:
                R(x + 8, 56, 13, 22, [6, 37, 69][j])
                R(x + 10, 58, 8, 2, 11)
                R(x + 10, 64, 8, 6, 1)
        label = "GRUPPO FRIZIONE" if part == 15 else "PASTIGLIE"
    elif part == 17:
        R(27, 72, 93, 7, 32 + v["color"] * 16 + 6)
        if j:
            for n in range(16):
                R(
                    30 + 2 * n,
                    72 - n,
                    51,
                    1,
                    [1, 5, 9, 10][min(3, n // 4)] if j == 2 else 4,
                )
            R(72, 59, 38, 12, 1)
            R(74, 60, 34, 2, 10)
            for n in range(4):
                R(75, 63 + n * 2, 30, 1, 6)
            for n in range(4):
                R(113 + int((t * 28 + 6 * n) % 17), 61 + n * 3, 4, 1, 55)
        label = "COFANO"
    elif part == 10:
        R(23, 51, 75, 6, 6)
        R(23, 51, 75, 1, 10)
        for n in range(4):
            x = 29 + n * 20
            y = 78 - n * (3 + j)
            C(x - 4, 53, 2, 2)
            for d, c in enumerate((3, 6, 8, 11, 7, 5)):
                L(x + d, 54, x + d, y - 5, c)
                L(x + d, y - 5, x + 5 + d, y, c)
                L(x + 5 + d, y, 108, y, c)
            R(x + 2, 55 + int((t * 18 + n * 4) % (y - 59)), 2, 3, 26)
        for n in range(1 + int(j == 1)):
            y = 68 + 9 * n
            R(105, y - 3, 16, 9, 6)
            R(105, y - 2, 16, 2, 10)
            E(116, y - 3, 8, 9, 9)
            E(117, y - 2, 6, 7, 0)
        label = ["GHISA", "DOPPIO", "LATERALE"][j]
    elif part == 11:
        R(19, 63, 105, 9, 6)
        R(19, 65, 105, 2, 10)
        for n in range(8):
            x = 29 + 12 * n
            a = t * 4 + n * 2.35
            y = 67 + (5 + j * 2) * sin(a)
            E(x - 4, min(y, 67) - 6, 9, 13 + abs(y - 67), 5)
            E(x - 3, y - 5, 6, 11, 8)
            R(x - 2, y - 3, 4, 2, 11)
            R(x - 4, 65, 8, 2, 9)
        for x in (20, 68, 120):
            R(x, 60, 5, 15, 7)
            R(x, 62, 5, 4, 11)
            R(x, 70, 5, 3, 5)
        label = "%d NM / %d" % (torque_at(v), peak(v))
    else:
        R(24, 56, 100, 24, 32 + v["color"] * 16 + 5)
        R(24, 56, 100, 2, 32 + v["color"] * 16 + 9)
        if j:
            R(24, 68, 100, 5, 11)
            R(24, 75, 100, 1, 10)
        if j == 2:
            C(74, 68, 14, 1)
            C(74, 68, 13, 11)
            T(str(v["serial"])[-2:], 74, 60, 1, 2, True)
        label = "TELAIO " + str(v["serial"])
    T(label, 74, 89, 25, 1, True)
