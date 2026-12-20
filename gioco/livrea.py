"""Strati di carrozzeria indicizzati. Coordinate sorgente DOS e aspect correction."""

import pygame as pg
import sospensioni, cerchi, pneumatici
import leggende
import arte, dettagli, scocca
from arte import R, L, E, C, P, T, pal
from modelli import models, mid
from math import sin, cos, pi, asin
from functools import lru_cache


def canvas(w, h):
    a = pg.Surface((w, h), depth=8)
    a.set_palette(pal)
    a.fill(255)
    a.set_colorkey(255)
    return a


@lru_cache(120)
def layers(i, colour, bits=0, paint=0, darts=0):
    m = models[i]
    w, h = m["w"], m["h"]
    if i >= 48:
        from speciali import layer

        surface, glass, top, seam = layer(i, colour, canvas, bits)
        scocca.finish(surface, 32 + 16 * colour, seam, paint, darts, m["wheels"])
        return surface, glass, top, seam
    pix = scocca.patch(i, m["pixels"], w, bits)
    b = 32 + 16 * colour
    surface = canvas(w, h)
    glass = canvas(w, h)
    top = [next((y for y in range(h) if pix[y * w + x]), h) for x in range(w)]
    windows = []
    for y in range(h):
        line = pix[y * w : (y + 1) * w]
        for x, c in enumerate(line):
            if not c:
                if (
                    y < h * 0.45
                    and w * 0.13 < x < w * 0.77
                    and top[x] < y
                    and any(pix[(y + 1) * w + x :: w])
                    and any(line[:x])
                    and any(line[x + 1 :])
                ):
                    surface.set_at((x, y), 1)
                    windows.append((x, y))
                    glass.set_at(
                        (x, y),
                        [99, 99, 100, 100, 61, 61, 62, 102][min(7, max(0, 8 - y // 3))]
                        if (x + y) % 33 not in (0, 1, 4)
                        else 103,
                    )
                continue
            k = y * 100 // h
            tone = 5 if k < 46 else 4 if k < 55 else 5 if k < 65 else 3 if k < 72 else 2
            if (x + 2 * y) % 89 < 14 and k < 65:
                tone += 1
            if (x + y) % 2 and k in (45, 54, 64, 71):
                tone -= 1
            col = [
                255,
                0,
                5,
                7,
                9,
                11,
                b + tone,
                b + 7,
                34,
                36,
                38,
                70,
                71,
                72,
                26,
                11,
            ][c]
            if c in (6, 7):
                if top[x] == y:
                    col = b + 10
                elif y == top[x] + 1:
                    col = b + 8
                elif c == 7:
                    col = b + (8 if k < 50 else 6)
                if i in (25, 47):
                    col = 2 + (c == 7) * 3
            if c == 2 and k < 38:
                col = 6
            if c in (4, 5) and y % 3 == 0:
                col = 8
            if paint and i in (7, 8) and k < 25 and c in (4, 5):
                col = b + (7 if c == 4 else 9)
            surface.set_at((x, y), col)
    # Il finestrino scorre dietro il pannello porta.
    seam = max([j for x, j in windows if 0.4 * w < x < 0.6 * w] or [h // 3])
    scocca.finish(
        surface, 0 if i in (25, 47) else b, seam, paint, darts, m["wheels"], i
    )
    return surface, glass, top, seam


@lru_cache(96)
def enamel(i, colour, bits, paint, darts, edition):
    surface = layers(i, colour, bits, paint, darts)[0].copy()
    leggende.decorate(surface, edition, colour, *models[i]["wheels"], i in (25, 47))
    return surface


def car(
    v,
    x,
    y,
    t,
    dist=0,
    speed=0,
    hood=0,
    zoom=None,
    window=0,
    lights=True,
    spin=None,
    brake=False,
    door=0,
    slip=0,
    susp=None,
    panel_only=False,
    mirror_number=False,
    parked=False,
):
    i = mid(v)
    m = models[i]
    b = 32 + 16 * v["color"]
    w, h = m["w"], m["h"]
    rear, front = m["wheels"]
    skin, glass, top, seam = layers(
        i, v["color"], scocca.mask(v), v.get("roofpaint", 0), v.get("darts", 0)
    )
    scale = zoom if zoom else (1.09 if arte.s.get_width() < 400 else 1.21)
    sy = scale * 1.2
    x = int(x + 143 - w * scale / 2)
    y = int(y)
    radius = round(15.7 * scale)
    z = (
        y
        - radius
        - round((h - 14) * sy)
        + round(sospensioni.spec(v)[0] / 15)
        - (round(sum(susp.z) / 30) if susp else 0)
    )
    X = lambda u: x + round(u * scale)
    Y = lambda j: z + round(j * sy)
    if not panel_only:
        E(x - 4, y - 8, w * scale + 8, 12, 1)
        E(x + 13, y - 6, w * scale - 26, 9, 0)
    ground = y
    for axle in () if panel_only else (rear, front):
        y = ground - (round(susp.road[int(axle == rear)] / 15) if susp else 0)
        u = X(axle)
        C(u, y - radius, radius + 2, 0)
        if 1 in v.get("missing", ()):
            for r, col in ((10, 1), (8, 6), (6, 3), (3, 9)):
                C(u, y - radius, r, col)
            for dx in (-4, 4):
                R(u + dx, y - radius, 2, 2, 10)
            P(37, (u - 9, y), (u, y - radius + 3), (u + 9, y))
            R(u - 10, y - 2, 20, 3, 34)
            continue
        angle = dist / 0.32 if spin is None else spin
        if axle == rear:
            angle += slip
        if v["rim"] >= 3:
            cerchi.draw(u, y - radius, radius * 2, radius * 2, v["rim"], angle)
        else:
            arte.wheel(u, y - radius, radius, angle, v["rim"])
        dettagli.wheels(v, i, u, y - radius, radius, angle, axle == rear)
        if (i < 25 or i == 48) and v["rim"] == 0:
            pg.draw.circle(arte.s, 9, (u, y - radius), radius - 4, max(1, radius // 9))
            C(u, y - radius, radius // 2, 6)
            C(u, y - radius - 1, radius // 2 - 2, 9)
            L(u - 5, y - radius - 4, u + 4, y - radius - 4, 12)
            C(u, y - radius, 3, b + 2)
        if (
            max(pneumatici.losses(v)[2:4] if axle == rear else pneumatici.losses(v)[:2])
            > 0.8
        ):
            E(u - radius * 0.85, y - 6, radius * 1.7, 7, 0)
            L(u - radius * 0.64, y - 3, u + radius * 0.64, y - 3, 4)
        if v["rim"] >= 3:
            continue
        for k in range(5):
            a = angle + k * 2 * pi / 5
            R(u + 4 * cos(a), y - radius + 4 * sin(a), 1, 1, 11)
    y = ground
    if susp:
        dest = arte.s
        arte.s = canvas(*dest.get_size())
    edition = leggende.finish(v)
    layer = (
        enamel(
            i,
            v["color"],
            scocca.mask(v),
            v.get("roofpaint", 0),
            v.get("darts", 0),
            edition,
        )
        if edition
        else skin
    ).copy()
    if window < 1:
        layer.blit(glass, (0, 0), (0, 0, w, int((seam + 1) * (1 - window))))
    if v.get("tail"):
        length = min(rear - 20, 31)
        if length > 4:
            shift = min(length // 2, 1 + int(v["tail"] * 0.15))
            zone = layer.subsurface((0, h - 31, length, 27)).copy()
            layer.fill(255, (0, h - 31, length, 27))
            layer.blit(pg.transform.scale(zone, (length - shift, 27)), (shift, h - 31))
    depth = dettagli.crush(layer, v, front)
    target = (round(w * scale), round(h * sy))
    arte.s.blit(pg.transform.scale(layer, target), (x, z))
    panel = m.get("door") or {
        29: (96, 151, 21),
        32: (91, 157, 20),
        5: (76, 149, 22),
        36: (76, 149, 22),
        7: (82, 132, 23),
        10: (88, 130, 26),
    }.get(i, (max(rear + 22, int(0.38 * w)), min(front - 20, int(0.64 * w)), seam + 1))
    if v.get("livery") and not edition:
        u = X(rear + 21)
        end = X(front - 21)
        height = Y(h - 20)
        R(u, height, end - u, 3, 11)
        R(u, height + 4, end - u, 1, 9)
        if v["livery"] == 2:
            a, d, q = panel
            cx = X((a + d) // 2)
            cy = Y((q + h - 13) / 2)
            C(cx, cy, 11, 0)
            C(cx, cy, 10, 11)
            T(str(v["serial"])[-2:], cx, cy - 5, 1, 1, True)
            if mirror_number:
                badge = arte.s.subsurface((cx - 9, cy - 7, 18, 14))
                badge.blit(pg.transform.flip(badge, True, False), (0, 0))
    if v.get("pipes") == 2:
        u = X(rear + 19)
        length = X(front - 22) - u
        for n, c in enumerate((1, 7, 11, 9, 6, 2)):
            R(u, Y(h - 13) + n, length, 1, c)
        for d in (6, length - 9):
            R(u + d, Y(h - 13), 3, 6, 5)
        E(u - 2, Y(h - 13), 5, 6, 0)
    # Caratteri specifici di allestimento
    if i in (32, 47):
        for u in range(rear + 16, front - 15):
            if skin.get_at_mapped((u, h - 19)) in range(b, b + 12):
                R(X(u), Y(h - 19), 2, 2, 70)
                R(X(u), Y(h - 21), 2, 1, 27)
    if i == 29:
        for j in range(5):
            L(
                X(79 + j * 3),
                Y(9 + 2 * v.get("chop", 0) - j * 0.42),
                X(76 + j * 3),
                Y(15 + 2 * v.get("chop", 0) - j * 0.42),
                1,
            )
        for j in range(3):
            L(X(84 + j * 3), Y(31), X(85 + j * 3), Y(36), 9)
    # Gruppi ottici e luce riflessa sul paraurti
    last = max(n for n, vv in enumerate(top) if vv < h) - depth
    first = min(n for n, vv in enumerate(top) if vv < h)
    a = first + 6 + (min(9, int(v["tail"] * 0.15)) if v.get("tail") else 0)
    f = last - 8
    back = (
        Y(36) if i == 48 else Y(37) if i == 49 else Y(29) if i == 51 else Y(top[a]) + 5
    )
    if i >= 52:
        back = Y([23, 26, 24, 29, 26, 26, 24, 26][i - 52])
    head = Y(top[f]) + 6
    if v.get("nose", 0) > 33:
        lights = 0
    if v.get("scoop", 0) and hood < 0.1:
        dettagli.scoop(v, X(front - 12), Y(top[front - 12]), t)
    R(X(a) - 4, back, 5, 5, 34)
    R(X(a) - 4, back + 1, 4, 2, 40 if brake else 37)
    if brake:
        R(X(a) - 5, back + 1, 5, 2, 27)
    if spin is not None and not brake and spin > 0:
        u = X(front)
        pg.draw.arc(
            arte.s, 8, (u - radius, y - 2 * radius, radius * 2, radius * 2), 0.6, 2.4
        )
    if i == 49:
        u = X(262)
        q = Y(26)
        R(u - 3, q - 10, 7, 21, 0)
        for n in [-1, 1]:
            C(u, q + n * 5, 3, 27 if lights > 0.5 else 7)
            for k in range(round(10 * (1 - lights))):
                R(u - 3, q + n * (10 - k), 7, 1, 7 if k % 2 else 4)
    elif lights:
        if i in (5, 25, 36, 38, 51):
            if i == 51:
                f = 258
                head = Y(34)
            # Rotazione della calotta dei gruppi ottici a scomparsa.
            height = round(lights * 7)
            head -= 6 + height
            P(
                b + 7,
                (X(f) - 8, head + height),
                (X(f) + 3, head),
                (X(f) + 4, head + height),
            )
            L(X(f) - 8, head + height, X(f) + 3, head, b + 10)
            R(X(f) + 1, head, 4, height, 1)
        if lights > 0.76:
            R(X(f), head, 6, 3, 26)
            R(X(f) + 1, head, 4, 2, 12)
            if speed == 0 and sin(t * 2) > 0.93:
                L(X(f) - 4, head + 1, X(f) + 10, head + 1, 12)
                L(X(f) + 3, head - 3, X(f) + 3, head + 5, 12)
    dettagli.scars(v, X, Y, h, panel, b, front, last, t)
    if door > 0.001:
        a0, a1, lip = panel
        x0 = X(a0)
        x1 = X(a1)
        y0 = Y(min(lip, int(h * 0.43)))
        y1 = Y(h - 12)
        width = x1 - x0
        # Lo sportello ruota attorno al montante anteriore. Le strisce sono
        # proiettate per profondità e coprono progressivamente il vano.
        sheet = arte.s.subsurface((x0, y0, width, y1 - y0)).copy()
        R(x0, y0, width, y1 - y0, 0)
        R(x0 + 3, y0 + 2, width - 5, y1 - y0 - 6, 2)
        R(x0 + 5, y0 + 4, width - 10, 4, 4)
        P(
            1,
            (x0 + 7, y0 + 1),
            (x0 + 17, y0 + 1),
            (x0 + 26, y1 - 12),
            (x0 + 46, y1 - 10),
            (x0 + 45, y1 - 5),
            (x0 + 14, y1 - 5),
        )
        L(x0 + 9, y0 + 1, x0 + 16, y1 - 9, 7)
        L(x0 + 16, y1 - 9, x0 + 40, y1 - 9, 6)
        for j in range(4):
            L(x0 + 13 + j * 2, y0 + 5, x0 + 18 + j * 2, y1 - 14, 4)
        L(x1 - 2, y0 + 16, x1 - 15, y0 + 9, 6)
        L(x1 - 20, y0 + 17, x1 - 10, y0 + 2, 9)
        L(x0, y1, x1, y1, 9)
        ang = door * 1.18
        for dx in range(width):
            dep = dx * sin(ang) / 390
            u = x1 - int(dx * cos(ang) * (1 + dep)) - 1
            q = int(dep * 40)
            sl = sheet.subsurface((width - dx - 1, 0, 1, y1 - y0))
            arte.s.blit(pg.transform.scale(sl, (2, y1 - y0 + q)), (u, y0 + q))
        R(u - 3, y0 + q, 4, y1 - y0 + q, b + 1)
        R(u - 2, y0 + q, 1, y1 - y0 + q, b + 9)
        R(u - 2, y0 + q + 11, 3, 4, 39)
        L(u, y0 + q, x1, y0, 10)
    if hood > 0.001:
        left = front - 37
        right = min(front + 20, last - 6)
        floor = Y(top[front])
        pivot = X(left)
        end = X(right)
        if i in (3, 4, 5, 25, 36, 38):
            pivot, end = end, pivot
        angle = hood * min(1.02, asin(min(1, max(0, (floor - 62) / abs(end - pivot)))))
        tip = pivot + int((end - pivot) * cos(angle))
        up = floor - int(abs(end - pivot) * sin(angle))
        r = min(pivot, end) + 8
        # I collettori emergono gradualmente con il coperchio.
        saved = arte.s.get_clip()
        arte.s.set_clip(
            saved.clip(
                pg.Rect(min(pivot, end), up, abs(end - pivot) + 8, floor - up + 6)
            )
        )
        R(r, floor - 4, abs(end - pivot) - 15, 7, 0)
        if 0 in v.get("missing", ()):
            R(r, floor - 6, abs(end - pivot) - 15, 10, 0)
            for dx in (1, 7, 18, 22):
                L(r + dx, floor - 7, r + dx + 4, floor, 5)
                R(r + dx + 3, floor, 3, 2, 37)
        else:
            L(r, floor, r + 26, floor - 13, 35)
            for n in range(3 if v.get("unit", {}).get("e") == 0 else 4):
                q = r + 5 + n * 8
                off = int(sin(t * 17 + n * pi) * 1.3)
                R(q, floor - 8 + off, 7, 9, 6)
                R(q, floor - 8 + off, 7, 2, 10)
                L(q, floor - 5, q + 4, floor, 36)
            R(r + 4, floor - 11, 33, 4, 1)
            R(r + 5, floor - 11, 31, 1, 11)
            if v["intake"] == 2:
                R(r + 12, floor - 16, 16, 6, 7)
                R(r + 12, floor - 16, 15, 2, 11)
            q = max(pivot, end) - 13
            for a in range(2):
                L(q - 19, floor - 7 + a * 6, q, floor - 10 + a * 10, 1)
            R(q - 8, floor - 8, 5, 9, 5)
            R(q - 7, floor - 8, 2, 7, 9)
            C(q, floor - 5, 6, 0)
            C(q, floor - 5, 4, 6)
            for n in range(4):
                a = t * 24 + n * 2 * pi / 4
                L(q, floor - 5, q + 4 * cos(a), floor - 5 + 4 * sin(a), 11)
        arte.s.set_clip(saved)
        L(
            pivot + (end - pivot) * 0.25,
            floor,
            (tip + pivot) * 0.5,
            (up + floor) * 0.5,
            8,
        )
        P(b + 3, (pivot, floor), (tip, up), (tip + 3, up + 3), (pivot + 3, floor + 3))
        L(pivot, floor, tip, up, b + 10)
    if panel_only:
        return
    for n in range(0 if parked else 6):
        j = (t * 1.85 + n / 6) % 1
        if speed < 4:
            E(x + 6 - j * 27, y - 12 - j * 7, 2 + j * 8, 1 + j * 4, 5 if j < 0.6 else 4)
        if v["damage"] > 15:
            C(
                X(front + 8) - j * 15,
                Y(top[front]) - j * 24,
                2 + j * 4,
                6 if n % 2 else 5,
            )

    if susp:
        angle = (susp.z[0] - susp.z[1]) * 57.296 / (15 * (X(front) - X(rear)))
        sprung = pg.transform.rotate(arte.s, angle)
        arte.s = dest
        dest.blit(sprung, sprung.get_rect(center=dest.get_rect().center))
