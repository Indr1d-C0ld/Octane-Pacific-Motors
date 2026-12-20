"""Sprite articolati a 8 bit. Coordinate locali, pianta dei piedi a y=84."""

from functools import lru_cache
from math import sin, cos, tau
import pygame as pg
import arte, volti
from arte import R, E, L, P, C

cuts = ("COLLEGE", "PELLE", "CAMICIA", "TUTA")


def look(who, cut, color):
    if who >= 0:
        hair, dye, tone, jaw, _, _, base, tag = volti.cards[who]
        return hair, dye, tone, jaw, base, tag, 2 if "quadri" in tag else who % 4
    if who == -1:
        return ("ciuffo", "pompa", "onda", "berretto")[cut], 1, 1, 1, color - 5, "", cut
    return "berretto", (-who) % 4, (-who) % 3, 1, color - 5, "box", 3


def head(x, y, look, blink, mouth):
    hair, dye, tone, jaw, _, tag, _ = look
    o, a, b, c, d, e, f = volti.skin[tone]
    h, k, m, n, l = volti.hair[dye]
    # Profilo a tre quarti, zigomo, orecchio, tempia e mandibola.
    w = 5 + int(jaw > 0)
    P(
        0,
        (x - 7, y + 3),
        (x + 3, y),
        (x + 7, y + 4),
        (x + 7, y + 10),
        (x + w, y + 15),
        (x - 1, y + 16),
        (x - 7, y + 11),
    )
    P(
        b,
        (x - 6, y + 5),
        (x + 4, y + 2),
        (x + 6, y + 5),
        (x + w - 1, y + 14),
        (x, y + 15),
        (x - 5, y + 11),
    )
    P(
        d,
        (x, y + 4),
        (x + 5, y + 4),
        (x + 6, y + 9),
        (x + w - 1, y + 13),
        (x + 1, y + 13),
        (x - 2, y + 9),
    )
    R(x - 6, y + 8, 3, 4, c)
    R(x - 6, y + 8, 2, 1, e)
    R(x - 4, y + 6, 3, 4, a)
    R(x, y + 5, 5, 1, e)
    for u in (-1, 4):
        R(x + u, y + 7, 3, 1, k)
        if not blink:
            R(x + u, y + 8, 2, 1, 11)
            R(x + u + 1, y + 8, 1, 2, 0)
    R(x + 3, y + 8, 1, 3, e)
    R(x + 3, y + 11, 2, 1, b)
    R(x + 1, y + 12, 4, 1, 0 if mouth else 64)
    R(x + 2, y + 13, 3, 1, 11 if mouth else e)
    if tone >= 2:
        L(x - 2, y + 5, x + 4, y + 4, e)
        R(x + 1, y + 10, 2, 1, e)
    if "barba" in tag:
        L(x - 3, y + 10, x + 1, y + 15, k)
        R(x, y + 14, 5, 2, k)
    if "baffi" in tag:
        R(x, y + 11, 6, 2, k)
    if "occhiali" in tag or "sole" in tag:
        R(x - 5, y + 7, 12, 1, 0)
        for u in (-2, 4):
            R(x + u, y + 7, 4, 3, 0)
            R(x + u + 1, y + 8, 2, 1, 6 if "sole" in tag else 10)
    if "cicatrice" in tag:
        L(x - 2, y + 9, x, y + 11, 126)
    if "donna" in tag:
        R(x + 1, y + 12, 4, 1, 38)
        R(x - 5, y + 11, 2, 2, 73)
    if hair in ("lungo", "casco", "raccolto"):
        E(x - 10, y, 17, 11, h)
        E(x - 9, y + 3, 6, 15, k)
        L(x - 8, y + 5, x - 8, y + 14, n)
        if hair == "lungo":
            P(m, (x - 9, y + 7), (x - 13, y + 23), (x - 5, y + 18), (x - 4, y + 10))
        if hair == "raccolto":
            C(x - 9, y + 3, 5, k)
            C(x - 10, y + 2, 2, m)
    E(x - 7, y - 1, 14, 7, h)
    R(x - 7, y + 3, 4, 6, k)
    R(x - 5, y + 4, 2, 4, m)
    if hair == "texas":
        R(x - 7, y - 4, 14, 8, 66)
        R(x - 6, y - 3, 12, 5, 71)
        R(x - 12, y + 3, 25, 2, 67)
        R(x - 11, y + 3, 23, 1, 73)
    elif hair == "berretto":
        E(x - 8, y - 3, 16, 8, 36)
        R(x - 6, y, 11, 3, 38)
        R(x + 1, y + 3, 10, 2, 33)
        R(x + 2, y, 2, 2, 11)
    elif hair in ("militare", "raso"):
        E(x - 6, y, 12, 4, m)
        R(x - 4, y, 8, 1, n)
    elif hair == "ricci":
        for u, v in ((-6, 5), (-6, 2), (-3, 0), (1, 0), (5, 1), (6, 3), (-1, 3)):
            C(x + u, y + v, 3, k)
            R(x + u - 1, y + v - 2, 2, 1, n)
    else:
        high = {"pompa": 4, "ciuffo": 3, "cresta": 5, "onda": 2}.get(hair, 1)
        P(
            k,
            (x - 7, y + 5),
            (x - 5, y),
            (x + 5, y - high),
            (x + 8, y + 2),
            (x + 5, y + 5),
            (x, y + 4),
            (x - 3, y + 7),
        )
        for j in range(3):
            L(x - 5 + j * 3, y + 3, x + j * 3, y - high + 2, m)
        L(x - 3, y + 1, x + 4, y - high + 1, n)
        R(x + 3, y - high + 1, 2, 1, l)
    if "fascia" in tag:
        R(x - 8, y + 4, 15, 2, 38)


def limb(p, q, r, base):
    # Contorno e due piani di luce lungo il segmento.
    for width, c, offset in (
        (2 * r + 1, 0, 0),
        (2 * r - 1, base, 0),
        (2 * r - 3, base + 2, 0),
        (1, base + 4, -r + 1),
    ):
        start = (p[0] + offset, p[1])
        end = (q[0] + offset, q[1])
        pg.draw.line(arte.s, c, start, end, width)
        if width > 1:
            for a in (start, end):
                C(*a, width // 2, c)


def body(who, cut, color, frame, gesture, blink, talking):
    data = look(who, cut, color)
    hair, dye, tone, jaw, b, tag, cut = data
    _, a, _, skin, light, hi, _ = volti.skin[tone]
    walk = gesture == "walk"
    angle = tau * frame / 16
    swing = sin(angle) if walk else 0
    lift = round(2 * abs(swing)) if walk else int(frame in range(4, 11))
    x = 32 + round(swing)
    y = 46 - lift
    denim = 112 if cut != 3 else b
    slim = "donna" in tag
    # Appoggio alternato. Il tallone si solleva nel ritorno, le ginocchia flettono.
    for sign in (-1, 1):
        up = max(0, sign * cos(angle)) if walk else 0
        dx = round((11 * swing if walk else 5 + who % 3) * sign)
        foot = x + dx
        z = 80 - round(7 * up)
        knee = (
            x + round(dx * 0.55 + up * 6 + sign * (who % 2)),
            y + 16 - round(4 * up),
        )
        hip = (x + sign * 4, y)
        base = denim + (1 if sign < 0 else 2)
        limb(hip, knee, 4, base)
        limb(knee, (foot, z - 3), 3, base)
        L(knee[0] - 2, knee[1] - 1, knee[0] + 2, knee[1] + 1, base + 1)
        L(knee[0] - 1, knee[1] + 4, knee[0] + 1, knee[1] + 2, base + 4)
        L(hip[0] - 1, y + 4, knee[0] - 1, knee[1] - 3, base + 3)
        L(knee[0] + 1, knee[1] + 6, foot + 1, z - 6, base - 1)
        if cut == 3:
            R(knee[0] - 2, knee[1] - 9, 5, 6, base + 1)
            R(knee[0] - 2, knee[1] - 9, 5, 1, base + 4)
        R(foot - 3, z - 5, 7, 3, base + 4)
        R(foot - 3, z - 4, 6, 1, base + 2)
        out = 1 if walk else sign
        u = foot - (3 if out > 0 else 7)
        R(u, z, 11, 4, 0)
        R(foot - 3, z - 2, 7, 4, 1)
        R(u + 1, z + 2, 9, 1, 10 if cut in (0, 2) else 6)
        R(foot + out, z - 1, 3, 1, 9)
        R(u + 1, z + 1, 9, 1, base + 3 if cut == 0 else 4)
        L(foot - 1, z - 2, foot + out * 3, z + 1, 10)
    R(x - 8, y - 3, 17, 9, denim + 2)
    R(x - 6, y, 12, 2, 1)
    R(x + 1, y, 3, 2, 73)
    for sign in (-1, 1):
        L(x + sign * 7, y + 2, x + sign * 3, y + 5, denim + 5)
        R(x + sign * 5, y, 1, 3, denim + 4)
    R(x + 1, y + 2, 1, 4, denim + 1)
    shoulder = 8 if slim else 10 + int(jaw > 0)
    top = y - 21
    R(x - 4, top - 5, 9, 9, a)
    R(x - 1, top - 5, 5, 8, skin)
    jacket = 1 if cut == 1 else b + 2
    P(
        0,
        (x - shoulder - 1, top + 2),
        (x - 4, top - 2),
        (x + 5, top - 2),
        (x + shoulder + 1, top + 2),
        (x + 9, y + 1),
        (x - 9, y + 1),
    )
    P(
        jacket,
        (x - shoulder, top + 3),
        (x - 4, top),
        (x + 5, top),
        (x + shoulder, top + 3),
        (x + 8, y - 1),
        (x - 8, y - 1),
    )
    for sign in (-1, 1):
        P(
            jacket + 2,
            (x + sign * 3, top + 3),
            (x + sign * 9, top + 4),
            (x + sign * 6, y - 6),
            (x + sign * 8, y - 2),
            (x + sign * 3, y - 2),
        )
        L(x + sign * 8, top + 2, x + sign * 5, top, jacket + 5)
        L(x + sign * 8, y - 8, x + sign * 5, y - 5, jacket)
    if cut == 1:
        L(x + 6, top + 6, x + 2, y - 4, 9)
        L(x + 7, top + 7, x + 3, y - 4, 0)
        R(x + 5, top + 10, 2, 2, 11)
    if cut == 2:
        for i in range(-6, 9, 5):
            R(x + i, top + 3, 1, 19, b + 6)
        for i in range(5, 22, 4):
            R(x - 8, top + i, 17, 1, b + 3)
    P(10, (x - 4, top), (x + 5, top), (x + 2, top + 10))
    for sign in (-1, 1):
        P(
            b + 6 if cut != 1 else 6,
            (x + sign * 4, top - 2),
            (x + sign * 7, top + 3),
            (x + sign * 4, top + 7),
            (x + 1, top + 9),
        )
    R(x + 1, top + 9, 1, 13, 9)
    for j in range(10, 22, 4):
        R(x + 1, top + j, 1, 1, 11)
    R(x - 8, y - 3, 17, 2, jacket)
    R(x - 8, y - 2, 17, 1, b + 6)
    R(x - 6, top + 7, 5, 4, 1)
    R(x - 5, top + 7, 4, 3, 73 if "re" in tag else 10)
    R(x - 4, top + 8, 2, 1, 36)
    if cut == 3:
        R(x + 5, top + 7, 3, 5, 1)
        R(x + 6, top + 6, 1, 4, 38)
    if "sciarpa" in tag:
        R(x - 5, top, 10, 4, 38)
        R(x - 4, top + 3, 3, 9, 37)
    for sign in (-1, 1):
        sh = (x + sign * shoulder, top + 4)
        elbow = (x + sign * (12 if not walk else 6) - round(swing * 7 * sign), top + 15)
        hand = (x + sign * 11, y + 3)
        if walk:
            hand = (
                x + sign * 4 - round(swing * 14 * sign) + 4,
                y + 1 - round(abs(swing) * 4),
            )
        elif gesture == "fold":
            elbow = (x + sign * 11, y - 6)
            hand = (x - sign * 5, y - 11 + sign * 2)
        elif gesture == "tools" and sign == 1:
            hand = (x + 7, y - 7 + round(2 * sin(angle)))
            L(hand[0], hand[1], x + 13, hand[1] - 11, 10)
            C(x + 13, hand[1] - 11, 3, 8)
            C(x + 14, hand[1] - 12, 2, 1)
        elif sign > 0 and gesture in ("wave", "talk"):
            elbow = (x + 16, top + 12)
            hand = (
                x + 20 + round(4 * sin(angle)),
                top + (-1 if gesture == "wave" else 7) + round(3 * cos(angle)),
            )
        elif sign < 0 or gesture == "pocket":
            hand = (x + sign * 7, y - 1)
        sleeve = 5 if cut == 0 else jacket
        limb(sh, elbow, 4, sleeve)
        limb(elbow, hand, 3, sleeve)
        if cut in (0, 3):
            R(sh[0] - 3, sh[1] + 4, 7, 2, b + 6)
        C(*hand, 3, a)
        R(hand[0] - 2, hand[1] - 2, 4, 4, skin)
        R(hand[0] - 1, hand[1] - 2, 3, 1, hi)
        if gesture == "wave" and sign > 0:
            for j in (-2, 0, 2):
                R(hand[0] + j, hand[1] - 5, 1, 4, light)
    head(x, top - 17, data, blink, talking)


@lru_cache(1400)
def sprite(who, cut, color, frame, gesture, blink, direction, height):
    dest = arte.s
    img = pg.Surface((64, 88), depth=8)
    img.set_palette(arte.pal)
    img.fill(255)
    try:
        arte.s = img
        body(
            who, cut, color, frame, gesture, blink, gesture == "talk" and frame % 4 < 2
        )
    finally:
        arte.s = dest
    img.set_colorkey(255)
    if direction < 0:
        img = pg.transform.flip(img, True, False)
    if height != 88:
        img = pg.transform.scale(img, (round(64 * height / 88), height))
    return img


def draw(x, y, t, who, d=1, height=76, phase=None, gesture="idle", cut=0, color=37):
    if x < -80 or x > 560:
        return
    if phase is not None:
        gesture = "walk"
    frame = int((phase / tau if phase is not None else t * 0.56 + who * 0.13) * 16) % 16
    if gesture == "idle":
        gesture = ("pocket", "fold", "idle")[who % 3]
    img = sprite(
        who, cut, color, frame, gesture, (t + who * 0.713) % 3.8 < 0.12, d, height
    )
    E(x - height * 0.22, y - 3, height * 0.44, 5, 1)
    arte.s.blit(img, (round(x - img.get_width() / 2), round(y - 84 * height / 88)))
