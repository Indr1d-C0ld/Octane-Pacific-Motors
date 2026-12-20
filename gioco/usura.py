"""Usura del sistema auto, in punti percentuali. Le temperature sono transitorie."""

from math import ceil
import pneumatici, dinamica
from arte import R, T, C, E, L, s, sin, cos
from modelli import short

groups = [
    ("MOTORE", "damage", 5, "COPPIA RIDOTTA / EVITA IL FUORIGIRI"),
    ("GOMME", "wear", 2, "MENO TENUTA / LIMITA LO SLITTAMENTO"),
    ("GEOMETRIA", "alignment", 4, "DERIVA IN CURVA / EVITA LE BARRIERE"),
    ("LAMIERA", "side_hit", 1, "RIPRISTINA ENTRAMBE LE FIANCATE"),
    ("FRIZIONE", "clutch", 3, "INNESTI LENTI / PERDITA DI TRAZIONE"),
    ("FRENI", "pads", 2, "SPAZI DI ARRESTO MAGGIORI"),
    ("RADIATORE", "leak", 4, "PERDE LIQUIDO / TEMPERATURA IN AUMENTO"),
    ("SOSPENSIONI", "shock", 3, "RIMBALZO / MENO TENUTA IN CURVA"),
    ("MUSO", "nose", 2, "RESISTENZA ALL ARIA / FARI DANNEGGIATI"),
    ("CODA", "tail", 2, "PARAURTI PIEGATO / MAGGIORE RESISTENZA"),
]
fields = ["left", "right"] + [k for _, k, _, _ in groups]


def init(v):
    for k in fields:
        v.setdefault(k, 0)
    if v["side_hit"] and not (v["left"] or v["right"]):
        v["left" if v["side_hit"] < 0 else "right"] = 15
    return v


def condition(v, key):
    if key == "side_hit":
        return max(v.get("left", 0), v.get("right", 0), int(bool(v.get("side_hit"))))
    return v.get(key, 0)


def charge(v, j):
    if not j:
        return sum(charge(v, i + 1) for i in range(len(groups)))
    _, key, rate, _ = groups[j - 1]
    if key == "side_hit":
        return max(45 if v.get(key) else 0, v.get("left", 0) + v.get("right", 0))
    return ceil(rate * condition(v, key)) + (pneumatici.fee(v) if key == "wear" else 0)


def fix(v, j):
    for i, (_, k, _, _) in enumerate(groups, 1):
        if j == 0 or i == j:
            v[k] = 0
            if k == "wear":
                v.pop("cross", None)
                v.pop("deficit", None)
            if k == "wear" and "bias" in v:
                v["bias"] = 0
            if k == "alignment" and "drift" in v:
                v["drift"] = 0
            if k in ("nose", "tail"):
                v.pop(k + "_side", None)
            if k == "side_hit":
                v.update(left=0, right=0)


def add(v, k, n):
    v[k] = min(90 if k == "damage" else 95, v.get(k, 0) + n)


def impact(a, kind, side=1, lateral=0):
    v = a.v
    energy = (dinamica.mass(v) / 1500) * (a.speed / 32) ** 2
    if kind == "wall":
        energy *= 0.30 + min(1.1, abs(lateral) / 9)
    loss = max(3, min(42, round(16 * energy)))
    if kind == "bump":
        loss = max(6, round(loss * a.susp.severity()))
        add(v, "shock", loss)
        add(v, "alignment", loss // 3)
        add(v, "damage", loss // 3)
    else:
        v["side_hit"] = side
        add(v, "left" if side < 0 else "right", loss if kind == "wall" else loss // 3)
        add(v, "alignment", max(1, loss // 2))
        add(v, "shock", loss // 3)
        wheel = int(side > 0) + (2 if kind == "wall" and lateral * side < 0 else 0)
        pneumatici.damage(
            v,
            wheel,
            loss * 0.48,
            loss >= 26 or (loss >= 14 and pneumatici.individual(v)[wheel] >= 58),
        )
        if kind == "barrel":
            if v.get("bare_front"):
                loss = round(loss * 1.4)
            if loss >= v["nose"] or "nose_side" not in v:
                v["nose_side"] = side
            add(v, "nose", loss)
            add(v, "leak", max(1, loss * 2 // 3))
            add(v, "damage", loss // 3)
        else:
            add(v, "damage", loss // 5)
    v["drift"] = side
    a.last_hit = kind
    a.cool = 1.3


def cycle(a, dt, gas, brake, rpm):
    v = a.v
    # Calore in funzione del lavoro dei freni. Il raffreddamento continua a gas chiuso.
    power = brake * a.speed * (dinamica.mass(v) / 1500) * (1 + v["brakes"] * 0.16)
    a.rotor = max(
        0,
        a.rotor
        + dt
        * (
            power * [1.65, 1.24, 0.94][v["lining"]]
            - a.rotor
            * (0.09 + 0.002 * a.speed * dinamica.rims[v["rim"]][1] + 0.05 * v["brakes"])
        ),
    )
    a.fade = max(0.45, 1 - max(0, a.rotor - 155) * 0.0026)
    add(
        v,
        "pads",
        power * dt * 0.009 * (1 + a.rotor / 370) * [1, 0.79, 1.13][v["lining"]],
    )
    if a.heat > 19 or rpm > 6350:
        add(
            v,
            "damage",
            dt * (max(0, a.heat - 19) * 0.035 + max(0, rpm - 6350) * 0.0015),
        )
    pneumatici.cycle(a, dt, power)
    add(
        v,
        "clutch",
        dt * gas * (a.spin * 0.09 + 0.06 * (a.speed < 6)) * [1, 0.74, 0.58][v["disc"]],
    )
    a.maxheat = max(a.maxheat, a.heat)


def report(v, j, t, cash, readonly=False, club=False):
    from livrea import car

    s.fill(0)
    R(0, 0, 480, 23, 2)
    T("DIAGNOSI  /  " + short(v), 11, 7, 55)
    T("RIVALE" if club else "ANNUNCIO" if readonly else "$ %05d" % cash, 392, 7, 25)
    for i, (name, key, _, _) in enumerate(groups, 1):
        y = 33 + (i - 1) * 17
        n = ceil(condition(v, key))
        col = 39 if n >= 50 else 25 if n >= 20 else 55
        R(9, y - 2, 199, 17, 4 if i == j else 1)
        T(name, 14, y + 2, 11)
        R(88, y + 4, 54, 5, 3)
        R(88, y + 4, 54 * n / 100, 5, col)
        T("%d%%" % n, 146, y + 2, col)
        T("$%d" % charge(v, i), 174, y + 2, 9)
    R(9, 204, 199, 17, 4 if not j else 1)
    T("REVISIONE COMPLETA", 14, 208, 11)
    T("$%d" % charge(v, 0), 172, 208, 25)
    for x in range(217, 474, 10):
        R(x, 30, 1, 145, 1)
    for y in range(30, 175, 10):
        R(217, y, 254, 1, 1)
    T("USURA   /   TELAIO %d" % v["serial"], 346, 38, 9, 1, True)
    car(v, 202, 128, t, zoom=0.84)
    marker = [
        None,
        (407, 94),
        (283, 119),
        (405, 118),
        (335, 100),
        (369, 108),
        (402, 114),
        (435, 101),
        (290, 103),
        (444, 104),
        (247, 104),
    ][j]
    if marker:
        x, y = marker
        C(x, y, 5 + sin(5 * t), 1)
        C(x, y, 3, 25)
        L(x, y + 5, x, 145, 25)
        L(x, 145, 345, 145, 25)
    T("FIANCO SX  %d%%    DX  %d%%" % (v["left"], v["right"]), 345, 156, 11, 1, True)
    R(217, 177, 254, 44, 2)
    T(groups[j - 1][0] if j else "TUTTI I SISTEMI", 345, 184, 55, 1, True)
    if j == 2 and any(pneumatici.losses(v)):
        T(
            "FORATURA   "
            + " ".join(
                pneumatici.corners[i] for i, x in enumerate(pneumatici.losses(v)) if x
            ),
            345,
            201,
            40,
            1,
            True,
        )
    else:
        T(
            groups[j - 1][3] if j else "INCLUDE LAMIERA E GEOMETRIA",
            345,
            201,
            11,
            1,
            True,
        )
    T("A PROVA SONORA   /   0% = INTEGRO", 240, 232, 9, 1, True)
    T(
        "SU / GIU   DETTAGLIO     ESC   ANNUNCI"
        if readonly
        else "SU / GIU   INTERVENTO     INVIO   RIPARA     ESC   GARAGE",
        240,
        255,
        11,
        1,
        True,
    )
