"""Lotti, offerte persistenti e ricambi del demolitore. I progetti non sono auto guidabili."""

from random import Random
from copy import deepcopy
from modelli import family, mid, configure
import club, parco, passaporto, usura

# Gruppo diagnostico, costo di un gruppo completo nuovo, variante compatibile.
parts = (
    (1, 395, None),
    (2, 115, "rubber"),
    (5, 165, "disc"),
    (6, 125, "lining"),
    (7, 135, "cooling"),
    (8, 175, None),
)
locations = ("FIENILE", "DEPOSITO", "AUTODEMOLIZIONE")
brands = {1: "GM", 2: "FORD", 4: "CHRYSLER", 8: "AMC"}


def field(n):
    return usura.groups[parts[n][0] - 1][1]


def name(n):
    return usura.groups[parts[n][0] - 1][0]


def generate(g):
    from motore import vehicle

    rng = Random(g["seed"] * 104729 + g["day"] * 547 + 17)
    pool = [*range(25), *range(26, 47), *range(48, 60)]
    models = rng.sample(pool, 3)
    lots = []
    used = {
        g["car"]["serial"],
        *(v["serial"] for v, _ in g["garage"]),
        *(v["serial"] for v in g.get("projects", [])),
    }
    for team in g.get("teams", {}).values():
        used.update(a["serial"] for a in team["queue"])
        if "reserve" in team:
            used.add(team["reserve"]["serial"])
    used.update(a["car"]["serial"] for a in g.get("club_sales", []))
    used.update(a["serial"] for a in g["rivals"].values())
    occupied = set()
    for k, model in enumerate(models):
        v = configure(vehicle(rng, rng.randrange(3)), model)
        while v["serial"] in used:
            v["serial"] = rng.randrange(10000, 99999)
        used.add(v["serial"])
        v.update(
            fuel=3.0,
            nose=rng.randrange(8, 48),
            tail=rng.randrange(24),
            rim=rng.randrange(3),
            livery=rng.randrange(3),
        )
        v["left"] = rng.randrange(9, 39)
        v["side_hit"] = -1
        missing = sorted(rng.sample(range(6), 2 + k))
        v["missing"] = missing
        for n in range(6):
            v[field(n)] = 90 if n in missing else rng.randrange(5, 50)
        rank = passaporto.past(v)[1]
        base = 125 + 25 * (2 - k) + rank * 50 + rng.randrange(5) * 25
        bidders = []
        for i in rng.sample(range(44), 3):
            import scuderie

            # Ogni pilota può impegnarsi in una sola asta al giorno.
            for offset in range(44):
                candidate = (i + offset) % 44
                if (
                    candidate not in occupied
                    and scuderie.funds(g, candidate) >= base
                    and len(g.get("teams", {}).get(str(candidate), {}).get("queue", []))
                    < 2
                ):
                    i = candidate
                    break
            occupied.add(i)
            rival = club.vehicle_for(g, i)
            affinity = family(rival) == family(v)
            cap = base + 25 * (
                rng.randrange(-2, 8) + int(affinity) * 3 + int(i % 22 == 21) * 2 + rank
            )
            bidders.append(
                dict(id=i, cap=min(cap, scuderie.funds(g, i)), match=affinity)
            )
        lots.append(
            dict(
                car=v,
                base=base,
                price=base - 25,
                leader=None,
                bidders=bidders,
                round=0,
                closed=False,
            )
        )
    return dict(day=g["day"], lots=lots, used=[])


def current(g):
    state = g.get("yard", {})
    return state if state.get("day") == g["day"] else generate(g)


def bid(g, index, raise_by):
    """Un rilancio è vincolante solo fino alla risposta immediata dei rivali."""
    state = current(g)
    lot = state["lots"][index]
    if lot["closed"]:
        return False, "ASTA CHIUSA"
    if raise_by not in (0, 25, 50, 100, 200):
        return False, "RILANCIO NON VALIDO"
    price = lot["price"] + raise_by
    if raise_by and len(g.get("projects", [])) >= 2:
        return False, "LIBERA UN PONTE"
    if raise_by and price > g["cash"]:
        return False, "CREDITO INSUFFICIENTE"
    g["yard"] = state
    lot["round"] += 1
    bidders = sorted(lot["bidders"], key=lambda x: x["cap"], reverse=True)
    if not raise_by:
        lot["closed"] = True
        if bidders[0]["cap"] >= lot["base"]:
            lot["leader"] = bidders[0]["id"]
            lot["price"] = max(
                lot["price"],
                lot["base"],
                min(bidders[0]["cap"], bidders[1]["cap"] + 25),
            )
            import scuderie

            scuderie.award(g, lot, index)
            return True, "AGGIUDICATA A " + club.drivers[lot["leader"]]["name"]
        lot["leader"] = None
        return True, "LOTTO INVENDUTO"
    # Se il prezzo aumenta chi ha lasciato non può tornare in gara.
    eligible = [b for b in lot["bidders"] if b["cap"] >= price + 25]
    if eligible:
        rival = eligible[(lot["round"] - 1) % len(eligible)]
        lot.update(leader=rival["id"], price=price + 25)
        return True, "RILANCIA " + club.drivers[rival["id"]]["name"] + "   $%d" % (
            price + 25
        )
    lot.update(leader=-1, price=price, closed=True)
    v = deepcopy(lot["car"])
    v["passport"] = dict(acquired=True, paid=price, initial=usura.charge(v, 0))
    passaporto.transfer(g, v, "ASTA " + locations[index])
    parco.acquire(v, g, "ASTA")
    g.setdefault("projects", []).append(v)
    g["cash"] -= price
    return True, "TUA PER $%d   /   TAB CANTIERE" % price


def spec(v, n):
    key = parts[n][2]
    return [n, family(v) if n in (0, 2, 4, 5) else 0, v[key] if key else 0]


def recoverable(v):
    return [
        dict(spec=spec(v, n), wear=v[field(n)], serial=v["serial"])
        for n in range(6)
        if n not in v["missing"] and v[field(n)] < 65
    ]


def dismantle(g, index):
    projects = g.get("projects", [])
    if not 0 <= index < len(projects):
        return False, "PROGETTO ASSENTE"
    v = projects.pop(index)
    items = recoverable(v)
    g.setdefault("donors", []).extend(items)
    g.setdefault("scrapped", []).append([g["day"], v["serial"], mid(v), len(items)])
    return True, "%d RICAMBI RECUPERATI" % len(items)


def deliver(g, index):
    projects = g.get("projects", [])
    if not 0 <= index < len(projects):
        return False, "PROGETTO ASSENTE"
    v = projects[index]
    if v["missing"]:
        return False, "MANCANO ANCORA DEI GRUPPI"
    if parco.full(g):
        return False, "RIMESSA PIENA   /   G POI U"
    projects.pop(index)
    del v["missing"]
    passaporto.transfer(g, v, "COLLAUDO E CONSEGNA")
    g["garage"].append([v, []])
    return True, "AUTO IN RIMESSA   /   G"


def quotes(g, v, n):
    kind = spec(v, n)
    base = parts[n][1]
    rng = Random(
        g["seed"] * 2311 + g["day"] * 12371 + n * 907 + kind[1] * 101 + kind[2] * 11
    )
    rows = []
    used = g.get("yard", {})
    for i in range(2):
        stamp = kind + [i]
        wear = rng.randrange(7, 31) if i == 0 else rng.randrange(32, 62)
        donor = rng.randrange(10000, 99999)
        if used.get("day") == g["day"] and stamp in used["used"]:
            continue
        rows.append(
            dict(
                label="USATO",
                wear=wear,
                price=max(5, base * (76 - wear) // 100),
                serial=donor,
                stamp=stamp,
            )
        )
    for j, item in enumerate(g.get("donors", [])):
        if item["spec"] == kind:
            rows.append(
                dict(
                    label="SCORTA",
                    wear=item["wear"],
                    price=0,
                    serial=item["serial"],
                    donor=j,
                )
            )
    rows.append(dict(label="NUOVO", wear=0, price=base, serial=0))
    return rows


def install(g, index, n, row):
    projects = g.get("projects", [])
    if not -1 <= index < len(projects):
        return False, "PROGETTO ASSENTE"
    v = g["car"] if index == -1 else projects[index]
    if row not in quotes(g, v, n):
        return False, "RICAMBIO NON DISPONIBILE"
    if n == 0 and v.get("unit"):
        return False, "MOTORE SPECIALE   /   USA BANCO B"
    if n not in v.get("missing", []) and row["wear"] >= v[field(n)]:
        return False, "NESSUN MIGLIORAMENTO"
    if g["cash"] < row["price"]:
        return False, "CREDITO INSUFFICIENTE"
    if "stamp" in row:
        state = current(g)
        state["used"].append(row["stamp"])
        g["yard"] = state
    if "donor" in row:
        g["donors"].pop(row["donor"])
    g["cash"] -= row["price"]
    if n in v.get("missing", []):
        v["missing"].remove(n)
    usura.fix(v, parts[n][0])
    v[field(n)] = row["wear"]
    doc = v.setdefault("passport", {})
    if "spent" not in doc:
        doc["spent"] = sum(a[2] for a in v.get("service", []))
    doc["spent"] += row["price"]
    src = " #" + str(row["serial"]) if row["serial"] else " NUOVO"
    passaporto.transfer(g, v, name(n) + src + " $%d" % row["price"])
    if (
        doc.get("initial", 0) >= 250
        and not doc.get("restored")
        and not usura.charge(v, 0)
    ):
        doc["restored"] = g["day"]
    return True, name(n) + " MONTATO   /   USURA %d%%" % row["wear"]
