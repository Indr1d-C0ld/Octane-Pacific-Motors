"""Urti in coordinate longitudinali e trasversali del Passo, a 120 Hz."""

from modelli import models, mid
from usura import add
import pneumatici


def size(v):
    w = models[mid(v)]["w"]
    return max(3.9, min(5.5, w * 0.019)), max(1.68, min(2, 1.8 + (w - 240) * 0.003))


def avoid(a, b, look):
    gap = b.x - a.x
    if b.done or gap < -5 or gap > look:
        return 0, False
    dx = b.side - a.side
    closing = max(0, a.speed - b.speed)
    # Devia verso la corsia libera e non tenta un sorpasso sul margine.
    if abs(dx) > 2.35:
        return 0, False
    side = 1 if b.side < 0 else -1
    if abs(dx) > 1.35:
        side = -1 if dx > 0 else 1
    if abs(a.side + 1.4 * side) > 4.4:
        side = -side
    return side * min(1, (look - gap) / 8), 0 < gap < 6 + closing * 0.58 and abs(
        dx
    ) < 1.9


def resolve(race, dt):
    a, b = race.me, race.ai
    race.flash = max(0, race.flash - dt)
    if a.done or b.done:
        return
    dx = b.x - a.x
    dy = b.side - a.side
    length, width = race.envelope
    px = length - abs(dx)
    py = width - abs(dy)
    if px <= 0 or py <= 0:
        return
    longitudinal = px < py
    axis, velocity = ("x", "speed") if longitudinal else ("side", "vy")
    sign = 1 if (dx if longitudinal else dy) >= 0 else -1
    closing = (getattr(a, velocity) - getattr(b, velocity)) * sign
    ma, mb = a.v["mass"], b.v["mass"]
    # Correzione di penetrazione inversamente proporzionale alla massa.
    overlap = min(px, py) + 0.001
    for car, weight, normal in [(a, mb, -sign), (b, ma, sign)]:
        setattr(car, axis, getattr(car, axis) + normal * overlap * weight / (ma + mb))
    if closing <= 0:
        return
    impulse = 1.16 * closing / (1 / ma + 1 / mb)
    for car, normal in [(a, -sign), (b, sign)]:
        value = getattr(car, velocity) + normal * impulse / car.v["mass"]
        setattr(car, velocity, max(0, value) if longitudinal else value)
    if closing < 0.45 or race.flash > 0:
        return
    race.crash = True
    race.flash = 0.48
    race.contacts += 1
    race.contact_side = 1 if dy >= 0 else -1
    for car, direction in ((a, sign), (b, -sign)):
        v = car.v
        dv = impulse / v["mass"]
        severity = min(48, max(1, round(1.25 * dv + 0.29 * dv * dv)))
        if longitudinal:
            if v.get("bare_front" if direction > 0 else "bare_rear"):
                severity = round(severity * 1.4)
            lateral = dy if car is a else -dy
            end = "nose" if direction > 0 else "tail"
            if severity >= v[end] or end + "_side" not in v:
                v[end + "_side"] = 1 if lateral > 0.15 else -1 if lateral < -0.15 else 0
            if direction > 0:
                add(v, "nose", severity)
                add(v, "leak", severity // 2)
                add(v, "damage", severity // 4)
            else:
                add(v, "tail", severity)
                add(v, "shock", severity // 3)
        else:
            v["side_hit"] = v["drift"] = direction
            add(v, "right" if direction > 0 else "left", severity * 2)
            add(v, "alignment", severity)
            wheel = int(direction > 0) + (
                2 if (car is a and dx < 0) or (car is b and dx >= 0) else 0
            )
            pneumatici.damage(v, wheel, severity * 1.2, severity >= 15)
        car.last_hit = "rival"


def effects(race, x, y, t):
    from arte import R, T, C, L
    from math import sin

    a, b = race.me, race.ai
    if race.flash > 0:
        u = (0.48 - race.flash) / 0.48
        cx = x + race.contact_side * 49
        for n in range(24):
            k = (n * 31 % 19) + 6
            px = cx + race.contact_side * u * k * 2
            py = y - 17 + u * (52 * u - 3 * k)
            L(px, py, px + race.contact_side * (1 + 4 * u), py + 2, 25 if n % 3 else 40)
        T("CONTATTO", 240, 63, 40, 1.5, True)
    if abs(b.x - a.x) > 20 or a.done or b.done:
        return
    # Vista dall'alto con posizioni nel riferimento della carreggiata.
    R(10, 62, 54, 93, 0)
    R(12, 64, 50, 89, 2)
    for k in range(11):
        R(37, 65 + 8 * k, 1, 4, 6)
    for q, col in [(a, 55), (b, 39 if race.flash else 25)]:
        u = 37 + int(q.side * 4.1)
        v = 108 - int(1.85 * (q.x - a.x))
        R(u - 4, v - 5, 9, 11, 0)
        R(u - 3, v - 4, 7, 9, col)
        R(u - 2, v - 2, 5, 2, 1)
        R(u - 2, v + 2, 5, 1, 3)
    if abs(b.x - a.x) < race.envelope[0]:
        R(60 if b.side > a.side else 11, 97, 3, 22, 25 if sin(t * 23) > 0 else 39)
