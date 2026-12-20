"""Rendering del valico a scanline e sprite posteriori originali."""

from arte import R, P, C, L, T, E, s, pg, pal, cos, sin
import leggende
import arte, dettagli, contatto, prospettiva
from modelli import mid
from preparazione import torque_at

rear = pg.Surface((120, 60), depth=8)
rear.set_palette(pal)
rear.set_colorkey(255)


body = pg.Surface((120, 60), depth=8)
body.set_palette(pal)
body.set_colorkey(255)


def tail(a, t, braking, yaw=None):
    v = a.v
    b = [32, 48, 64, 80, 96][v["color"]]
    ident = mid(v)
    vintage = ident in (0, 1, 2, 7, 10, 11, 16, 18, 19, 20, 26)
    corvette = ident in (3, 4, 5, 25, 36, 38)
    dest = arte.s
    rear.fill(255)
    arte.s = rear
    try:
        if yaw is None:
            E(2, 50, 116, 9, 1)
        for x in [14, 90]:
            R(x, 32, 16, 24, 0)
            R(x + 2, 49, 12, 6, 2)
            for i in range(3):
                R(x + 3 + i * 4, 50, 2, 5, 0)
            if v["rubber"] != 2:
                for j in range(2):
                    y = 49 + (int(a.x * 13 + a.slip_angle * 4) + j * 3) % 6
                    for k in range(3):
                        L(x + 2 + k * 4, y, x + 4 + k * 4, y + int(v["rubber"] == 1), 4)
        for idx, loss in enumerate(v.get("deficit", ())[2:]):
            if loss > 0.65:
                x = (14, 90)[idx]
                depth = min(6, round(loss * 3))
                R(x, 56 - depth, 16, depth, 255)
                E(x - 4, 51 - depth, 24, 7, 0)
                R(x - 2, 53 - depth, 20, 1, 5)
        body.fill(255)
        arte.s = body
        h = (
            1
            if vintage
            else 9
            if corvette
            else 5
            if ident in (29, 32, 47, 37, 46)
            else 3
        )
        if ident >= 48:
            h = [1, 4, 7, 5, 6, 3, 5, 3, 1, 6, 5, 4][ident - 48]
        u = 0
        P(
            0,
            (6, 28),
            (20, 21),
            (29 + u, h + 3),
            (36 + u, h),
            (84 + u, h),
            (91 + u, h + 3),
            (100, 21),
            (114, 28),
            (111, 48),
            (9, 48),
        )
        P(
            b + 5,
            (12, 25),
            (22, 21),
            (31 + u, h + 3),
            (39 + u, h + 1),
            (81 + u, h + 1),
            (89 + u, h + 3),
            (98, 21),
            (108, 25),
        )
        L(35 + u, h + 2, 85 + u, h + 2, b + 10)
        P(9, (24, 23), (34 + u, h + 4), (86 + u, h + 4), (96, 23))
        P(1, (26, 22), (35 + u, h + 5), (85 + u, h + 5), (94, 22))
        P(99, (31, 20), (37 + u, h + 6), (83 + u, h + 6), (89, 20))
        P(61, (36 + u, h + 6), (82 + u, h + 6), (85 + u, h + 9), (34 + u, h + 9))
        for x in [45, 74]:
            C(x + u, 19, 5, 1)
            R(x - 6 + u, 20, 13, 3, 1)
        for x in [44, 48, 64, 79]:
            L(x + u, h + 6, x - 6, 19, 102)
        for x in [7, 101]:
            R(x, 19, 12, 5, 1)
            R(x + 1, 19, 10, 2, 10)
        P(b + 4, (7, 28), (19, 23), (101, 23), (113, 28), (111, 43), (9, 43))
        R(16, 24, 87, 1, b + 9)
        R(10, 27, 100, 2, b + 7)
        R(7, 29, 106, 2, b + 10)
        R(9, 31, 102, 11, b + 1)
        R(11, 32, 98, 8, 0)
        for y in range(33, 40, 2):
            R(14, y, 92, 1, 3)
        for x in [13, 81]:
            if vintage:
                C(x + 12, 36, 5, 9)
                C(x + 12, 36, 4, 35)
                C(x + 12, 35, 3, 27 if braking else 39)
            elif ident == 29:
                for i in range(3):
                    R(x + i * 9, 33, 8, 6, 34 if not braking else 38)
                    R(x + i * 9, 34, 8, 2, 39 if not braking else 27)
            elif corvette or ident in (21, 35, 17, 28):
                for i in range(2):
                    C(x + 6 + 13 * i, 36, 5, 7)
                    C(x + 6 + 13 * i, 36, 4, 36)
                    C(x + 6 + 13 * i, 36, 2, 26 if braking else 39)
            else:
                R(x, 33, 26, 6, 36)
                R(x, 34, 26, 2, 27 if braking else 40)
        R(6, 42, 108, 5, 6)
        R(6, 42, 108, 2, 10)
        R(8, 45, 103, 1, 8)
        R(30, 47, 60, 4, b + 2)
        if ident >= 48:
            from speciali import back

            back(ident, b, braking, u)
        edition = leggende.finish(v)
        if edition:
            for x in (49, 62):
                R(x, 24, 9, 6, edition.ink)
                R(x + 2, 24, 2, 6, edition.trim)
                R(x, 29, 9, 1, 1)
        elif v.get("livery"):
            for x in (51, 62):
                R(x, 24, 7, 6, 11)
                R(x + 7, 24, 1, 6, 2)
                R(x, 27, 7, 1, 9)
        plate = v.get("plate") or str(v["serial"])[-4:]
        w = max(13, len(plate) * 3 + 2)
        R(58 - w, 37, 2 * w + 4, 13, 0)
        R(60 - w, 38, 2 * w, 11, edition.trim if edition else 26)
        T(plate, 61, 39, 1, 1, True)
        if ident in (5, 25, 36):
            P(b + 6, (58 + u, h + 1), (62 + u, h + 1), (64, 25), (56, 25))
            L(60 + u, h + 2, 60, 29, b + 10)
            R(46, 27, 29, 2, 1)
            R(58, 26, 4, 4, 9)
        if ident == 29:
            C(60, 34, 4, 10)
            C(60, 34, 3, 4)
            for x in range(40, 81, 5):
                R(x, 26, 2, 1, 11)
        if ident == 46:
            R(12, 33, 96, 6, 36)
            R(14, 34, 92, 2, 27 if braking else 39)
        if ident in (32, 47):
            R(20, 21, 6, 7, 0)
            R(94, 21, 6, 7, 0)
            R(8, 18, 104, 4, 0)
            R(9, 18, 102, 1, b + 9)
            R(39, 30, 42, 7, 1)
            for x in range(43, 79, 6):
                R(x, 32, 3, 2, 10)
        for x in (
            [32, 78] if v.get("pipes") == 1 else [] if v.get("pipes") == 2 else [32]
        ):
            E(x, 47, 10, 6, 9)
            E(x + 1, 48, 8, 5, 0)
            if a.lock and a.speed > 10:
                E(x + 2, 50, 6, 7, 39)
                E(x + 3, 50, 4, 4, 26)
        for side, key in ((-1, "left"), (1, "right")):
            loss = v.get(key, 0)
            if loss:
                x = 9 if side < 0 else 109
                for i in range(2 + int(loss / 10)):
                    L(
                        x,
                        30 + i,
                        x - side * (2 + (i * 7) % max(3, int(loss / 5))),
                        32 + i,
                        5 + i % 4,
                    )
        if vintage:
            # Parafanghi bombati e lunotto stretto
            for x in [9, 87]:
                E(x, 24, 24, 22, b + 4)
                E(x + 3, 25, 16, 7, b + 7)
                C(x + 12, 36, 5, 10)
                C(x + 12, 36, 4, 36)
                C(x + 12, 35, 2, 26 if braking else 39)
            R(26, 3, 68, 20, b + 4)
            R(35, 6, 50, 13, 9)
            R(36, 7, 48, 11, 1)
            R(38, 8, 44, 6, 100)
            R(29, 3, 62, 1, b + 9)
        if ident == 17:
            for x in (11, 81):
                for i in range(3):
                    C(x + 5 + i * 10, 36, 5, 9)
                    C(x + 5 + i * 10, 36, 4, 36)
                    C(x + 5 + i * 10, 36, 2, 27 if braking else 40)
        if (
            ident < 48
            and not vintage
            and not corvette
            and ident not in (17, 21, 28, 29, 32, 35, 46, 47)
        ):
            prospettiva.lenses(ident, b, braking)
        if v.get("bare_rear"):
            for x in (6, 75):
                R(x, 42, 39, 5, b + 2)
                R(x, 42, 39, 1, b + 6)
                R(x, 46, 39, 1, 0)
                for j in (9, 29):
                    R(x + j - 2, 43, 5, 4, 1)
                    R(x + j, 43, 2, 2, 8)
        if v.get("chop") or v.get("roofpaint"):
            from scocca import lower, finish

            if v.get("chop"):
                lower(body, 0, 120, 15)
            finish(body, b, 20, v.get("roofpaint", 0))
        side = v.get("tail_side", 1 if v["serial"] % 2 else -1)
        if v.get("tail", 0) > 30 and side:
            light = 60 + side * 35
            for j in range(1 + int(v["tail"] / 14)):
                L(light + j * 2 - 7, 33, light + j * 2 - 5, 38, 1)
                R(light + j * 2 - 6, 35, 2, 1, 7)
        if v.get("tail"):
            dent = min(10, 2 + int(v["tail"] * 0.18))
            for j in range(9):
                x = 38 + side * 29 + j * 5
                offset = int(dent * abs(sin(j * 0.7)))
                R(x, 43 - offset, 5, 5 + offset, 3)
                L(x, 43 - offset, x + 4, 44 - offset, 10)
                L(x, 46 - offset, x + 4, 47 - offset, 7)
            for j in range(6):
                u = 50 + side * 35 + j * 3
                L(u, 34, u + 4, 40 + j % 3, 1)
    finally:
        arte.s = dest
    if yaw is not None:
        return prospettiva.render(a, t, braking, yaw, rear, body)
    sprung = pg.transform.rotate(body, max(-6, min(6, a.susp.roll)))
    offset = round((a.susp.drop - a.susp.z[1]) / 15)
    rear.blit(sprung, sprung.get_rect(center=(60, 30 + offset)))
    return rear


def view(race, sky, t):
    a, b = race.me, race.ai
    course = race.route
    horizon = 83
    s.blit(sky, (0, -38))
    slope = course.heading(a.x)
    base = course.road(a.x)
    cam = a.side * 0.64

    def project(x, offset=0):
        d = x - a.x
        scale = 350 / max(1, 9 + d)
        return (
            int(240 + scale * (course.road(x) - base - d * slope + offset - cam)),
            int(horizon + scale * 2.52),
            scale,
        )

    for i in range(0, 480, 2):
        j = i + int(83 * slope)
        y = int(75 + 6 * sin(j / 25) + 2 * sin(j / 3) + 3 * sin(j / 7))
        R(i, y, 2, 85 - y, 31)
    for y in range(horizon + 1, 196):
        z = 882 / (y - horizon) - 9 + a.x
        x, _, sc = project(z)
        half = int(5.2 * sc)
        stripe = int(z / 4) % 2
        R(
            0,
            y,
            480,
            1,
            (126 if stripe else 125) if y < 140 else (31 if stripe else 124),
        )
        R(
            x - half,
            y,
            2 * half,
            1,
            (4 if stripe else 3) if not race.wet else 99 + stripe,
        )
        for side in (-1, 1):
            u = x + side * half
            for n in range(3):
                grain = (int(z * 2) * 37 + n * 29) % 109
                R(
                    u + side * sc * (0.35 + grain / 16),
                    y,
                    max(1, sc * 0.23),
                    1,
                    127 if n else 30,
                )
            if race.wet and (y + int(a.x * 4)) % 6 < 2:
                R(x + side * sc * (1 + sin(y * 45)), y, max(1, sc * 0.7), 1, 101)
            R(u - sc * 0.22, y, max(1, sc * 0.44), 1, 11 if stripe else 37)
            R(x + side * 4.68 * sc, y, max(1, sc * 0.09), 1, 10)
            R(x + side * 3.0 * sc, y, max(1, sc * 0.45), 1, 3 if stripe else 2)
            if int(z / 5) % 2:
                R(x + side * 0.11 * sc, y, max(1, sc * 0.08), 1, 26)
        if 1348 < z < 1350:
            for i in range(-10, 10):
                R(x + i * sc * 0.5, y, sc * 0.5 + 1, 1, [0, 11][(i + int(z * 2)) % 2])
    # Sullo sfondo bastano pochi segmenti per pixel di profondità.
    rail = []
    for d in (*range(130, 58, -6), *range(58, 22, -3), *range(22, -1, -1)):
        z = a.x + d
        sc = 350 / (9 + d)
        x = 240 + sc * (course.road(z) - base - d * slope - cam)
        rail.append((x, int(horizon + sc * 2.52), sc))
    for side in (-1, 1):
        for (x0, v, k), (x1, w, l) in zip(rail, rail[1:]):
            u = int(x0 + side * 5.56 * k)
            q = int(x1 + side * 5.56 * l)
            P(
                6,
                (u, v - 0.85 * k),
                (u, v - 0.51 * k),
                (q, w - 0.51 * l),
                (q, w - 0.85 * l),
            )
            for h, color in [(0.85, 10), (0.63, 4), (0.5, 1)]:
                L(u, v - h * k, q, w - h * l, color)
    objects = []
    for i in range(int(a.x / 7), int(a.x / 7) + 26):
        for side in [-1, 1]:
            objects.append(
                (i * 7, side * 5.7, "pine" if (i + side) % 4 == 0 else "post")
            )
    objects.extend((z, o, "barrel") for z, o in course.hazards)
    if b.x >= a.x:
        objects.append((b.x, b.side, "rival"))
    for z, o, kind in sorted(objects, reverse=True):
        if z < a.x - 1:
            continue
        x, y, scale = project(z, o)
        if x < -120 or x > 600:
            continue
        if kind == "rival":
            w = max(
                4,
                int(
                    scale
                    * (2.02 if z - a.x > 5 else 2.02 + 0.15 * (5 - max(0, z - a.x)))
                ),
            )
            prospettiva.draw(b, t, race.ai_braking, course, a, x, y, w)
        elif kind == "pine":
            R(x - scale * 0.12, y - scale * 4, max(1, scale * 0.24), scale * 4, 1)
            for j in range(3):
                h = y - (2 + j * 1.35) * scale
                w = scale * (1.55 - j * 0.25)
                P(1, (x - w, h), (x, h - 3 * scale), (x + w, h))
                P(49, (x - w, h), (x, h - 3 * scale), (x - w * 0.25, h - 0.65 * scale))
                L(x - w, h, x, h - 3 * scale, 51)
        elif kind == "barrel":
            R(x - 0.45 * scale, y - scale * 1.2, scale * 0.9, scale * 1.2, 36)
            for j in [0.35, 0.8]:
                R(
                    x - 0.45 * scale,
                    y - scale * j,
                    scale * 0.9,
                    max(1, 0.17 * scale),
                    27,
                )
            E(x - 0.45 * scale, y - 1.3 * scale, 0.9 * scale, 0.24 * scale, 40)
        else:
            R(x, y - scale, max(1, scale * 0.18), scale, 9)
            R(x, y - scale, max(1, scale * 0.18), max(1, 0.35 * scale), 38)
    x, y, _ = project(a.x, a.side)
    x = prospettiva.draw(a, t, race.braking, course, a, x, y)
    gap = a.x - b.x
    if 0 < gap < 5 and not b.done:
        # L'auto che si sfila alle spalle attraversa il bordo inferiore.
        sx, sy, sc = project(b.x, b.side)
        w = int(sc * 2.77)
        prospettiva.draw(b, t, race.ai_braking, course, a, sx, sy, w)
    dettagli.trailing(a, x, y, t)
    if a.cool > 0.85:
        for i in range(20):
            j = (i + int(70 * t)) % 24
            u = x + a.v["side_hit"] * (46 + j * 2)
            L(u, y - j, u + 4, y - j + 4, 25 if i % 2 else 40)
    R(10, 30, 113, 26, 1)
    T("PASSO  %03d" % course.code, 16, 33, 26)
    T("ASSISTITO" if race.assist else "STERZO LIBERO", 16, 44, 55)
    mirror(a, b, t, course)
    T("DISTACCO  %+d M" % (a.x - b.x), 349, 71, 11)
    contatto.effects(race, x, y, t)
    if a.cool > 0.8 and not race.flash:
        T("URTO", 240, 64, 40, 1.5, True)


def mirror(a, b, t, course):
    # Specchio convesso con vista posteriore del secondo concorrente
    R(333, 28, 139, 40, 0)
    R(335, 30, 135, 36, 6)
    s.set_clip((337, 32, 131, 32))
    R(337, 32, 131, 32, 22)
    C(362, 39, 7, 26)
    for x in range(337, 468):
        y = 41 + int(3 * sin(x * 0.13) + 2 * sin(x * 0.4))
        R(x, y, 1, 65 - y, 30)
    for i in range(21):
        c = 402 + int(course.bend(a.x - 30) * (20 - i) ** 2 * 6)
        w = i * 3 + 4
        R(c - w, 44 + i, w * 2, 1, 3)
        R(c - w, 44 + i, 2, 1, 10)
        R(c + w, 44 + i, 2, 1, 10)
        if int(a.x / 4 + 20 / (1 + i)) % 2:
            R(c, 44 + i, 1, 1, 26)
    if a.x - b.x > 3:
        u = 402 + int((a.side - b.side) * 4)
        w = round(26 / (1 + (a.x - b.x) * 0.04))
        y = 45 + w // 2
        prospettiva.mirror(b, u, y, w)
    s.set_clip(None)


def dyno(v, part, t):
    # Curve di potenza e velocità limite teoriche per rapporto
    from motore import ratios, rapporti
    import math

    R(12, 35, 150, 76, 0)
    R(13, 36, 148, 74, 3)
    R(15, 38, 144, 70, 1)
    for n in range(7):
        R(21 + n * 22, 55, 1, 46, 3)
    for n in range(5):
        R(21, 56 + n * 11, 133, 1, 3)
    if part in (0, 7):
        T("KM/H A 6300 GIRI", 21, 42, 55)
        speeds = [
            round(6300 * 2 * math.pi * 0.32 * 0.06 / (ratios[v["axle"]] * ratio))
            for ratio in rapporti.setup(v)[0]
        ]
        for i, k in enumerate(speeds):
            y = 55 + i * 10
            R(31, y, min(95, k * 0.33), 7, 51)
            R(31, y, min(95, k * 0.33), 2, 55)
            T(i + 1, 20, y - 1, 10)
            T(k, 130, y - 1, 25)
    else:
        mx = torque_at(v)
        T("BANCO   /   %d NM" % mx, 21, 42, 55)
        last = 0
        for n in range(133):
            y = 101 - 41 * torque_at(v, 950 + n * 40) / 550
            if n:
                L(n + 20, last, n + 21, y, 55)
            if n == int(t * 40) % 133:
                R(n + 21, y, 1, 101 - y, 25)
            last = y
