"""Calendario delle officine dei Club. Nessun aggiornamento dal rendering."""

from copy import deepcopy
from random import Random
import club, parco, passaporto, recupero, usura

# Nome, profilo sospensioni, modifiche dai listini dell'officina.
styles = (
    ("DRAG", 1, ((0, 2), (2, 2), (11, 2), (15, 2))),
    ("TORNANTI", 2, ((8, 1), (16, 2), (0, 1), (9, 1))),
    ("GRAN TURISMO", 0, ((10, 1), (9, 1), (11, 1), (8, 1))),
    ("STRADA", 3, ((2, 1), (8, 1), (15, 1), (10, 2))),
)


def style(g, i):
    a, b, c = club.stats(i)
    return (i + g["seed"] + a * 3 + b * 5 + c) % len(styles)


def funds(g, i):
    return (
        g.get("teams", {}).get(str(i), {}).get("cash", 1850 + 50 * sum(club.stats(i)))
    )


def team(g, i):
    return g.setdefault("teams", {}).setdefault(
        str(i), dict(cash=funds(g, i), queue=[], log=[])
    )


def log(g, i, v, text):
    entry = team(g, i)
    row = [g["day"], i, v["serial"], v["model"], text]
    entry["log"] = [row, *entry["log"][:11]]
    g["bulletin"] = [row, *g.get("bulletin", [])[:79]]


def award(g, lot, index):
    i = lot["leader"]
    if i is None or i < 0 or lot.get("assigned"):
        return
    t = team(g, i)
    v = deepcopy(lot["car"])
    v["passport"] = dict(acquired=True, paid=lot["price"], initial=usura.charge(v, 0))
    passaporto.transfer(g, v, "ASTA " + club.code(i))
    parco.acquire(v, g, "ASTA " + recupero.locations[index])
    t["cash"] -= lot["price"]
    t["queue"].append(v)
    lot["assigned"] = True
    log(g, i, v, "ASTA " + recupero.locations[index] + "  $%d" % lot["price"])


def close_lots(g):
    state = recupero.current(g)
    lots = state["lots"]
    # Rispetta gli esiti conclusi anche importando una giornata della versione precedente.
    for index, lot in enumerate(lots):
        if lot["closed"]:
            award(g, lot, index)
    pending = [j for j, l in enumerate(lots) if not l["closed"] and l["round"]]
    if not pending and all(not l["closed"] for l in lots):
        pending = [(g["seed"] + g["day"]) % 3]
    if pending:
        g["yard"] = state
    for j in pending:
        recupero.bid(g, j, 0)


def release(g, i):
    """Riprende il telaio originale dopo una vendita o un libretto perso."""
    t = g.get("teams", {}).get(str(i), {})
    if "reserve" not in t:
        return False
    g["rivals"][club.code(i)] = t.pop("reserve")
    t.pop("until", None)
    return True


def record_race(g, race, win):
    i = race.driver
    if i is None:
        return
    t = team(g, i)
    v = g["rivals"][race.name]
    import legami

    legami.record(g, race, win)
    prize = 60 if win else 170
    t["cash"] += prize
    t["last"] = g["day"]
    if win and not g["club"][str(i)].get("custody") and race.stake != "AUTO":
        t["adapt"] = v["serial"]
    if not g["club"][str(i)].get("custody"):
        parco.log(
            v,
            g,
            ("DRAG", "COLLINA", "PASSO")[race.course],
            min(race.ai.x, race.length),
            race.ai.done,
            "PERSA" if win else "VINTA" if race.ai.done else "RITIRO",
        )
    log(
        g,
        i,
        v,
        "DUELLO "
        + ("PERSO" if win else "VINTO" if race.ai.done else "RITIRO")
        + "  +$%d" % prize,
    )


def build(g, i, t, v):
    if v["missing"]:
        n = v["missing"][0]
        # Due forniture usate e il nuovo. Le scorte del giocatore restano separate.
        options = recupero.quotes(dict(g, donors=[], yard={}), v, n)
        rng = Random(v["serial"] * 11 + n + i)
        item = (
            options[-1]
            if t["cash"] > 1200 and rng.random() < 0.54
            else options[0 if t["cash"] > 500 else 1]
        )
        cost = item["price"]
        if t["cash"] < cost:
            return
        usura.fix(v, recupero.parts[n][0])
        v[recupero.field(n)] = item["wear"]
        v["missing"].pop(0)
        event = (
            recupero.name(n)
            + " "
            + ("NUOVO" if not item["wear"] else "USATO %d%%" % item["wear"])
            + " $%d" % cost
        )
    elif not v.get("prepared"):
        # Gli specialisti conservano i ricambi ancora in buono stato se hanno pochi fondi.
        overhaul = usura.charge(v, 0) + 550 <= t["cash"]
        jobs = [
            n
            for n, (_, k, _, _) in enumerate(usura.groups, 1)
            if overhaul or n in (3, 4, 9, 10) or usura.condition(v, k) >= 35
        ]
        cost = sum(usura.charge(v, j) for j in jobs)
        if t["cash"] < cost:
            return
        for j in jobs:
            usura.fix(v, j)
        v["prepared"] = True
        if not usura.charge(v, 0):
            v["passport"]["restored"] = g["day"]
        event = ("RESTAURO" if overhaul else "REVISIONE") + "  $%d" % cost
    else:
        from motore import bill, fit
        import sospensioni

        profile, setup, plan = styles[style(g, i)]
        # Usa i prezzi del giorno e gli stessi montaggi del giocatore.
        work = deepcopy(v)
        cost = 0
        for n, j in plan:
            cost += bill(dict(g, car=work, stock=[]), n, j)
            fit(work, n, j)
        if t["cash"] < cost:
            return
        v.update(work)
        v.update(
            suspension=list(sospensioni.profiles[setup][1]),
            adjustable=True,
            livery=1 + i % 2,
            rim=(i + 3) % 9,
            fuel=12.0,
        )
        v.pop("prepared")
        del v["missing"]
        event = "ASSETTO " + profile + "  $%d" % cost
    t["cash"] -= cost
    doc = v["passport"]
    doc["spent"] = doc.get("spent", 0) + cost
    passaporto.transfer(g, v, event)
    log(g, i, v, event)


def update(g, i, t):
    t["cash"] += min(85, max(0, 6500 - t["cash"]))
    queue = t["queue"]
    name = club.code(i)
    if queue and "missing" in queue[0]:
        build(g, i, t, queue[0])
    # Non toccare le auto in custodia né sostituire quella appena affrontata.
    if (
        g.get("club", {}).get(str(i), {}).get("custody")
        or t.get("last") == g["day"] - 1
    ):
        return
    if "adapt" in t:
        from motore import fit, bill, keys, parts, options

        v = g["rivals"][name]
        if t.pop("adapt") == v["serial"]:
            for n, j in styles[style(g, i)][2]:
                if v[keys[n]] == j:
                    continue
                cost = bill(dict(g, car=v, stock=[]), n, j)
                if cost <= t["cash"]:
                    fit(v, n, j)
                    t["cash"] -= cost
                    event = parts[n] + " " + options[n][j] + " $%d" % cost
                    log(g, i, v, event)
                    passaporto.transfer(g, v, event)
                    doc = v["passport"]
                    doc["spent"] = doc.get("spent", 0) + cost
                break
    if "reserve" in t:
        v = g["rivals"][name]
        if g["day"] >= t["until"]:
            from motore import value

            quote = max(100, value(v) + 65)
            g.setdefault("club_sales", []).insert(
                0, dict(driver=i, car=v, price=quote, end=g["day"] + 5)
            )
            release(g, i)
            log(g, i, v, "IN VENDITA  $%d" % quote)
            return
        cost = usura.charge(v, 0)
        if cost >= 85 and cost <= t["cash"]:
            usura.fix(v, 0)
            passaporto.service(g, v, 0, cost)
            t["cash"] -= cost
            log(g, i, v, "MANUTENZIONE  $%d" % cost)
    elif queue and "missing" not in queue[0]:
        v = queue.pop(0)
        t["reserve"] = club.vehicle_for(g, i)
        t["until"] = g["day"] + 5
        g["rivals"][name] = v
        log(g, i, v, "DEBUTTO IN PISTA")


def advance(g):
    close_lots(g)
    g["day"] += 1
    for listing in list(g.get("club_sales", [])):
        if listing["end"] <= g["day"]:
            i = listing["driver"]
            team(g, i)["cash"] += listing["price"] * 3 // 4
            log(g, i, listing["car"], "CEDUTA FUORI CLUB")
            g["club_sales"].remove(listing)
    for key, t in list(g.get("teams", {}).items()):
        update(g, int(key), t)


def purchase(g, listing, reduction=0):
    sales = g.get("club_sales", [])
    if listing not in sales or listing["end"] <= g["day"]:
        return False, "ANNUNCIO SCADUTO"
    if parco.full(g):
        return False, "RIMESSA PIENA"
    import legami

    if not 0 <= reduction <= legami.discount(g, listing["driver"]):
        return False, "OFFERTA RIFIUTATA"
    price = listing["price"] * (100 - reduction) // 100
    if price > g["cash"]:
        return False, "CREDITO INSUFFICIENTE"
    i = listing["driver"]
    v = listing["car"]
    g["cash"] -= price
    team(g, i)["cash"] += price
    sales.remove(listing)
    v["passport"]["paid"] = price
    passaporto.transfer(g, v, "DA " + club.code(i) + " $%d" % price)
    parco.acquire(v, g, "CLUB " + club.code(i))
    g["garage"].append([v, []])
    log(g, i, v, "ACQUISTATA DA TE")
    return True, "IN RIMESSA   #%05d" % v["serial"]
