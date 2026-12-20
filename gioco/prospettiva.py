"""Viste posteriori a tre quarti. Coordinate longitudinali in frazioni di scocca."""

from math import cos, sin, atan, radians, degrees
import pygame as pg
import leggende
import arte, cerchi, dettagli, pneumatici
from arte import R, E, L, P, C
from livrea import car, canvas
from modelli import models, mid

CX, GROUND = 128, 70
MAX = 32


def view_angle(a, road, eye):
    # La tangente differisce per le due auto quando il rivale precede in curva.
    gap = a.x - eye.x
    dx = road.road(a.x) - road.road(eye.x) - gap * road.heading(eye.x)
    offset = dx + a.side - 0.64 * eye.side
    parallax = atan(offset / max(6, 9 + gap))
    relative = atan(road.heading(a.x)) - atan(road.heading(eye.x))
    return a.yaw + relative - parallax


def paint(a, t, brake, sign):
    v = dict(a.v)
    v["left" if sign > 0 else "right"] = 0
    m = models[mid(v)]
    w, h = m["w"], m["h"]
    source = canvas(320, 110)
    saved = arte.s
    arte.s = source
    try:
        car(
            v,
            17,
            100,
            t,
            a.x,
            a.speed,
            zoom=1,
            brake=brake,
            panel_only=True,
            mirror_number=sign < 0,
        )
    finally:
        arte.s = saved
    return source.subsurface(
        (
            int(160 - w / 2),
            100 - 16 - round((h - 14) * 1.2),
            w,
            16 + round((h - 14) * 1.2),
        )
    )


def wheel(a, back, sign, angle, x, ground):
    v = a.v
    n = (2 if back else 0) + int(sign > 0)
    loss = pneumatici.losses(v)[n]
    height = (24 if back else 21) - min(6, int(loss * 3))
    width = max(2, round(height * abs(sin(angle + (0 if back else a.steer_angle)))))
    x = round(x)
    y = round(ground) - height
    phase = a.x / 0.32 + (a.slip_angle if back else 0)
    E(x - width // 2 - 6, y, width + 12, height, 0)
    panel = arte.s
    disc = canvas(34, 34)
    arte.s = disc
    try:
        if v["rim"] >= 3:
            cerchi.draw(17, 17, 32, 32, v["rim"], phase)
        else:
            arte.wheel(17, 17, 16, phase, v["rim"])
        dettagli.wheels(v, mid(v), 17, 17, 16, phase, back)
    finally:
        arte.s = panel
    face = pg.transform.scale(disc, (width, height))
    if sign < 0:
        face = pg.transform.flip(face, True, False)
    panel.blit(face, (x - width // 2, y))
    if loss > 0.65:
        E(x - width // 2 - 4, y + height - 3, width + 8, 4, 0)
        L(x - width // 2, y + height - 3, x + width // 2, y + height - 3, 5)


def render(a, t, brake, yaw, axle, body):
    out = canvas(256, 82)
    saved = arte.s
    arte.s = out
    try:
        compose(a, t, brake, yaw, axle, body, out)
    finally:
        arte.s = saved
    return out


def compose(a, t, brake, yaw, axle, body, out):
    step = max(-MAX, min(MAX, round(degrees(yaw) * 4) / 4))
    angle = radians(step)
    sign = 1 if step >= 0 else -1
    v = a.v
    m = models[mid(v)]
    b = 32 + v["color"] * 16
    length = m["w"] * 0.78
    width = round(120 * cos(angle))
    run = round(length * sin(angle))
    center = CX - round(run * 0.36)
    roll = sin(radians(max(-6, min(6, a.susp.roll))))
    ground = GROUND

    def point(cross, f, height=0, sprung=True):
        scale = 1 - 0.17 * f
        x = center + round(run * f + cross * cos(angle) * scale)
        y = ground - 19 * f * cos(angle) + cross * sin(angle) * 0.14 - height * scale
        if sprung:
            y += (
                a.susp.drop - (a.susp.z[1] * (1 - f) + a.susp.z[0] * f)
            ) / 15 - cross * roll * scale
        return x, round(y)

    def quad(vertices, col):
        P(col, *[point(*v) for v in vertices])

    quad([(-49, 0, 0), (49, 0, 0), (49, 1, 0), (-49, 1, 0)], 1)
    E(center - width // 2 + 2, ground - 6, width - 4, 9, 1)
    # Piano del baule e bordo del padiglione, dietro le superfici disegnate.
    quad([(-51, 0, 26), (51, 0, 26), (49, 0.55, 29), (-49, 0.55, 29)], b + 5)
    roof_color = (b + 6, 10, 2, 70)[v.get("roofpaint", 0)]
    cap = body.get_bounding_rect().top
    roof = 56 - cap
    # Il tetto si restringe verso la mezzeria sopra la cintura dei vetri.
    quad(
        [(-41, 0.17, 28), (41, 0.17, 28), (26, 0.40, roof - 2), (-26, 0.40, roof - 2)],
        b + 3,
    )
    if abs(step) > 3:
        quad(
            [
                (sign * 23, 0.34, roof - 2),
                (sign * 27, 0.52, roof - 3),
                (sign * 42, 0.67, 30),
                (sign * 42, 0.22, 29),
            ],
            b + 4,
        )
        quad(
            [
                (-26, 0.36, roof - 1),
                (26, 0.36, roof - 1),
                (24, 0.54, roof - 3),
                (-24, 0.54, roof - 3),
            ],
            roof_color,
        )
    # Le impronte posteriori seguono il centro dell'asse anche quando
    # la coda sporge. Il fianco vicino copre il proprio battistrada.
    rear_f = m["wheels"][0] / m["w"]
    for side in (-1, 1):
        tx, ty = point(side * 38, rear_f, 0, False)
        ty = ground + round(
            side * 38 * sin(angle) * 0.14 - rear_f * abs(sin(angle)) * 18
        )
        out.blit(axle, (tx - 13, ty - 56), (9 if side < 0 else 85, 0, 26, 60))
    if step:
        start = point(sign * 49, 0)[0]
        end = point(sign * 52, 1)[0]
        span = (end - start) * sign
        if span > 0:
            panel = paint(a, t, brake, sign)
            # Sottoporta, ombra passaruota e due cerchi indipendenti.
            quad(
                [
                    (sign * 44, 0.04, 9),
                    (sign * 46, 0.95, 9),
                    (sign * 46, 0.95, 25),
                    (sign * 44, 0.04, 25),
                ],
                b + 2,
            )
            for i, ax in enumerate(m["wheels"]):
                f = ax / m["w"]
                x, y = point(sign * 50, f, 0, False)
                wheel(a, i == 0, sign, angle, x, y - a.susp.road[i] / 15)
            height = roof - 1
            scaled = None
            last_h = 0
            # Proiezione sulla fiancata e rientro dei vetri verso il tetto.
            flank = canvas(span, height + 36)
            for k in range(span):
                f = k / span
                y = point(sign * 51, f, 0)[1] - ground - round(a.susp.drop / 15)
                h = round(height * (1 - 0.18 * f))
                if h != last_h:
                    scaled = pg.transform.scale(panel, (span, h))
                    last_h = h
                flank.blit(scaled, (k, 22 + y + height - h), (k, 0, 1, h))
            if sign < 0:
                flank = pg.transform.flip(flank, True, False)
            for row in range(height + 36):
                rise = height + 22 - row
                inset = max(0, min(1, (rise - 34) / (height - 31)))
                u = start - sign * round(inset * 19 * cos(angle))
                out.blit(
                    flank,
                    (u - (span - 1 if sign < 0 else 0), ground - 22 - height + row),
                    (0, row, span, 1),
                )
    # Le fasce con uguale scostamento vengono copiate con un solo blit.
    tilt = sin(angle) * 0.14
    offset = (a.susp.drop - a.susp.z[1]) / 15
    plane = pg.transform.scale(body, (width, 60))
    shear(out, plane, center, ground - 56, 23, 37, offset, (tilt - roll) * 120 / width)
    # La base del lunotto segue il baule. Il bordo superiore arretra
    # verso il centro della vettura in funzione dell'angolo di vista.
    cabin = canvas(256, 24)
    for row in range(23):
        f = 0.07 + (23 - row) * 0.013
        cabin.blit(plane, (CX + round(run * f) - width // 2, row), (0, row, width, 1))
    shear(out, cabin, center, ground - 56, 0, 23, offset, (tilt - roll) * 120 / width)


def shear(out, source, cx, y, top, height, offset, slope):
    w = source.get_width()
    left = cx - w // 2
    first = 0
    shift = round(offset - w // 2 * slope)
    for i in range(1, w + 1):
        next_y = round(offset + (i - w // 2) * slope)
        if next_y != shift or i == w:
            out.blit(
                source, (left + first, y + top + shift), (first, top, i - first, height)
            )
            first = i
            shift = next_y


def draw(a, t, brake, road, eye, x, y, w=120):
    from riviera import tail

    angle = view_angle(a, road, eye)
    image = tail(a, t, brake, angle)
    place(image, x, y, w)
    return x - round(
        0.36
        * models[mid(a.v)]["w"]
        * 0.78
        * sin(max(-0.56, min(0.56, angle)))
        * w
        / 120
    )


def place(image, x, y, w=120):
    ratio = w / 120
    if w != 120:
        image = pg.transform.scale(
            image, (max(1, round(256 * ratio)), max(1, round(82 * ratio)))
        )
    arte.s.blit(image, (round(x - CX * ratio), round(y - (GROUND + 3) * ratio)))


def lenses(model, b, brake):
    # Gruppi ottici e cornici in scala VGA, per famiglia di carrozzeria.
    count, width, height, gap, vertical = {
        6: (1, 9, 13, 0, 1),
        8: (2, 10, 6, 3, 0),
        9: (1, 20, 5, 0, 0),
        12: (1, 10, 10, 0, 1),
        13: (1, 12, 10, 0, 1),
        14: (2, 8, 7, 2, 1),
        15: (1, 12, 9, 0, 1),
        22: (2, 10, 5, 2, 0),
        23: (1, 17, 7, 0, 0),
        24: (1, 8, 12, 0, 1),
        27: (1, 12, 10, 0, 1),
        30: (2, 9, 9, 2, 1),
        31: (2, 13, 5, 1, 0),
        33: (3, 8, 6, 1, 0),
        34: (6, 4, 8, 1, 0),
        37: (2, 12, 6, 2, 0),
        39: (2, 12, 7, 2, 0),
        40: (4, 6, 5, 2, 0),
        41: (3, 9, 5, 1, 0),
        42: (2, 11, 7, 2, 0),
        43: (1, 8, 12, 0, 1),
        44: (2, 10, 5, 4, 0),
        45: (1, 9, 12, 0, 1),
    }.get(model, (1, 22, 6, 0, 0))
    for sign in (-1, 1):
        R(11 if sign < 0 else 79, 32, 30, 8, b + 2 if vertical else 1)
        for k in range(count):
            x = 12 + k * (width + gap)
            if sign > 0:
                x = 120 - x - width
            y = 36 - height // 2
            if vertical and width >= 9:
                C(x + width // 2, 36, width // 2 + 1, 9)
                C(x + width // 2, 36, width // 2, 34)
                C(x + width // 2, 35, width // 2 - 1, 27 if brake else 39)
                C(x + width // 2, 36, 2, 10)
            else:
                R(x - 1, y - 1, width + 2, height + 2, 8)
                R(x, y, width, height, 37 if brake else 34)
                R(x + 1, y + 1, width - 2, max(1, height // 2 - 1), 27 if brake else 39)
                if width >= 9:
                    R(x + width // 2, y, 1, height, 3)


def mirror(a, x, y, w):
    # Nello specchio la sinistra e la destra sono invertite.
    v = a.v
    b = 32 + 16 * v["color"]
    i = mid(v)
    roof = round(w * (0.48 if i in (3, 4, 5, 25, 36, 38) else 0.62)) - 2 * v.get(
        "chop", 0
    )
    offset = round(w * sin(a.yaw) * 0.55)
    col = (b + 5, 10, 2, 70)[v.get("roofpaint", 0)]
    P(
        col,
        (x - w * 0.8, y),
        (x - w * 0.54 + offset, y - roof),
        (x + w * 0.54 + offset, y - roof),
        (x + w * 0.8, y),
    )
    P(
        1,
        (x - w * 0.7, y),
        (x - w * 0.49 + offset, y - roof + 1),
        (x + w * 0.49 + offset, y - roof + 1),
        (x + w * 0.7, y),
    )
    R(x - w, y - w * 0.28, 2 * w, max(2, w * 0.48), 0)
    R(x - w, y - w * 0.3, w * 2, max(1, w * 0.15), b + 7)
    edition = leggende.finish(v)
    if edition or v.get("livery"):
        for dx in (-0.22, 0.11):
            R(
                x + dx * w,
                y - w * 0.3,
                max(1, w * 0.11),
                max(1, w * 0.15),
                edition.ink if edition else 11,
            )
    if v["scoop"]:
        R(
            x - w * 0.25,
            y - w * 0.4,
            w * 0.5,
            max(1, w * 0.12),
            10 if v["scoop"] == 2 else 4,
        )
    for side in (-1, 1):
        if v["nose"] > 33 and side == -v.get("nose_side", 1):
            continue
        for frac in (
            (0.8, 0.55) if i in (17, 32, 34, 41, 42, 46, 47, 52, 54, 55) else (0.7,)
        ):
            C(x + side * w * frac, y, max(1, w * 0.1), 27)
            R(x + side * w * frac - 1, y - 1, 2, 2, 12)
    if not v.get("bare_front"):
        R(x - w, y + w * 0.13, 2 * w, 1, 9 if v["nose"] < 20 else 5)
