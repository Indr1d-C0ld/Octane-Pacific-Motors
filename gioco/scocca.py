"""Varianti di lamiera, finiture e preventivo reversibile."""

import json, random, zlib
from pathlib import Path
from modelli import mid

mounts, panels, costs = json.loads(
    zlib.decompress(Path(__file__).with_name("pannelli.dat").read_bytes())
)
keys = ("chop", "bare_front", "bare_rear", "roofpaint", "darts")
prices = (costs[:2], costs[2:], costs[2:], (35, 20), (25, 10))
labels = ("TETTO", "PARAURTI ANT.", "PARAURTI POST.", "PADIGLIONE", "FIANCATE")
choices = (
    ("SERIE", "RIBASSATO"),
    ("CROMATO", "RIMOSSO"),
    ("CROMATO", "RIMOSSO"),
    ("IN TINTA", "AVORIO", "VINILE", "BRONZO"),
    ("LISCE", "ORO", "GHIACCIO", "RAME"),
)


def allowed(i, k):
    if k == 4:
        return True
    if i >= 48:
        return (i, k) != (51, 1)  # muso carenato
    return bool(mounts[i][0 if k == 3 else k])


def mask(v):
    return sum(v.get(key, 0) << j for j, key in enumerate(keys[:3]))


def drag(v):
    return -0.018 * v.get("chop", 0) + 0.006 * v.get("bare_front", 0)


def change(v, k, n):
    if not allowed(mid(v), k):
        return
    key = keys[k]
    if k < 3:
        v["mass"] -= (7, 12, 14)[k] * (n - v.get(key, 0))
    v[key] = n


def custom(v):
    rng = random.Random(v["serial"] * 91 + mid(v))
    for k, chance in enumerate((0.13, 0.09, 0.08, 0.28, 0.19)):
        if rng.random() < chance:
            change(v, k, rng.randrange(1, len(choices[k])))


def quote(v, trial):
    return [
        prices[k][int(not trial.get(key))] if trial.get(key, 0) != v.get(key, 0) else 0
        for k, key in enumerate(keys)
    ]


def patch(i, pix, w, bits):
    if not bits:
        return pix
    buf = bytearray(pix)
    for k, item in enumerate(mounts[i]):
        if not item or not bits & (1 << k):
            continue
        name, x, y = item
        pw, ph, data = panels[name]
        data = bytes.fromhex(data)
        width = min(pw, w - x)
        for j in range(ph):
            start = (y + j) * w + x
            buf[start : start + width] = data[j * pw : j * pw + width]
    return buf


def lower(surf, start, end, cut):
    for x in range(start, end):
        for y in range(cut, -1, -1):
            surf.set_at((x, y), surf.get_at_mapped((x, y - 4)) if y >= 4 else 255)


def finish(surf, b, seam, paint, darts=0, axles=None, model=None):
    w, h = surf.get_size()
    if paint:
        ramp = (
            (3, 6, 8, 9, 10, 11, 12),
            (0, 1, 1, 2, 3, 4, 6),
            (65, 66, 67, 68, 70, 72, 74),
        )[paint - 1]
        for x in range(w // 7, 4 * w // 5 if axles else w - w // 7):
            for y in range(min(seam, h)):
                tone = surf.get_at_mapped((x, y)) - b
                if 1 <= tone <= 11 and (axles or b != 96 or tone not in (3, 6)):
                    n = (tone + 1) // 2
                    if paint == 2 and (x + 3 * y) % 5 == 0:
                        n = max(1, n - 1)
                    surf.set_at((x, y), ramp[n])
    if darts:
        left, right = axles
        gold, light = ((70, 27), (54, 58), (38, 41))[darts - 1]
        for x in range(left + 19, right):
            u = (x - left - 19) / (right - left - 19)
            for j in (0, 1):
                q = u - j * 0.28
                if q < 0:
                    continue
                center = seam + (19 if model == 15 else 8) + 7 * j - round(q * 3)
                thick = int(4 * q)
                for dy in range(-thick - 1, thick + 2):
                    y = center + dy
                    if 0 <= y < h and (
                        2 <= surf.get_at_mapped((x, y)) - b <= 10
                        if b
                        else surf.get_at_mapped((x, y)) in (2, 5)
                    ):
                        surf.set_at(
                            (x, y),
                            1 if abs(dy) > thick else light if dy == -thick else gold,
                        )
