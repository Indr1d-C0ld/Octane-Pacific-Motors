"""Rapporti di serie, treni di ingranaggi e taratura del cambio automatico."""

from pathlib import Path
import json
from modelli import mid

data = json.loads(Path(__file__).with_name("rapporti.dat").read_text())
historic = tuple(x / data["div"][-1] for x in data["div"])
gears = [
    (2.85, 1.90, 1.36, 1),
    (3.14, 2.24, 1.68, 1.27, 1),
    (2.54, 1.57, 1),
    (2.46, 1.46, 1),
    (2.56, 1.91, 1.48, 1.14),
    (3.10, 1.98, 1.32, 1),
]


def price(v, i, j):
    from magazzino import family
    from preparazione import kit

    if i == 0:
        return data["prices"][f"sr2/7/{j}/7"]
    if j == 5:
        return data["prices"]["sr1/1/2/7"]
    if j == 1:
        return int(265 * 1.18 * kit(v)[1])
    game = "sr1" if mid(v) < 26 else "sr2"
    mask = family(v)
    variant = (2, None, 1, 0, 3)[j]
    return data["prices"][f"{game}/1/{variant}/{1 if mask == 8 else mask}"]


def standard(v):
    return (4850 if v["box"] == 3 else 5350) + v.get("cam", 0) * 235


def setup(v):
    box = v["box"]
    row = v.get("gear_sets", {}).get(str(box))
    if row:
        return tuple(row[0]), row[1] or standard(v)
    return gears[box], standard(v)


def install(v, train, rpm):
    sets = dict(v.get("gear_sets", {}))
    k = str(v["box"])
    if tuple(train) == gears[v["box"]] and not rpm:
        sets.pop(k, None)
    else:
        sets[k] = [list(train), rpm]
    v["gear_sets"] = sets


def transfer(v, j, dest=None):
    spec = v.get("gear_sets", {}).pop(str(j), None)
    if dest is not None and spec:
        dest.setdefault("gear_sets", {})[str(j)] = spec


def pair(ratio):
    pinion = round(80 / (1 + ratio))
    return pinion, 80 - pinion


def adjust(train, n, d):
    # Stesso modulo e interasse per tutte le coppie personalizzate.
    values = [(80 - i) / i for i in range(47, 15, -1)]
    if d < 0:
        values.reverse()
    for x in values:
        if d * (x - train[n]) <= 0.0001:
            continue
        if n and train[n - 1] < 1.08 * x:
            continue
        if n + 1 < len(train) and x < 1.08 * train[n + 1]:
            continue
        train[n] = x
        return True
    return False


def used(v, rng):
    if rng.random() >= 0.24:
        return
    train = list(gears[v["box"]])
    for _ in range(rng.randint(1, 4)):
        adjust(train, rng.randrange(len(train)), rng.choice((-1, 1)))
    install(v, train, rng.randrange(45, 60) * 100)
