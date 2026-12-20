"""Proprietà e percorrenze. I dati seguono la singola vettura, scorte incluse."""

MAX = 60


def capacity(g):
    return min(MAX, max(4, g.get("bays", 4), 1 + len(g["garage"])))


def full(g):
    return 1 + len(g["garage"]) >= capacity(g)


def price(g):
    return 100 + 25 * (capacity(g) // 4 - 1)


def expand(g):
    cost = price(g)
    if capacity(g) >= MAX:
        return "CAPIENZA MASSIMA"
    if cost > g["cash"]:
        return "CREDITO INSUFFICIENTE"
    g["cash"] -= cost
    g["bays"] = min(MAX, capacity(g) + 4)
    return "RIMESSA AMPLIATA   /   %d POSTI" % g["bays"]


def entry(g, index):
    return (g["car"], g["stock"]) if index == -1 else g["garage"][index]


def acquire(v, g, source):
    v["received"] = [g["day"], source]


def log(v, g, kind, metres, seconds, outcome):
    book = v.setdefault("roadbook", dict(metres=0, events=0, rows=[], best={}))
    book["metres"] += round(metres)
    book["events"] += 1
    book["rows"].insert(
        0, [g["day"], kind, outcome, round(seconds, 2) if seconds else None]
    )
    del book["rows"][24:]
    if seconds and outcome in ("VINTA", "PERSA", "ARRIVO", "QUALIFICA"):
        book["best"][kind] = round(min(seconds, book["best"].get(kind, seconds)), 3)
