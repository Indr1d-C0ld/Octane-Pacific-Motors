"""Grudge Night. Un giro di riferimento e quattro turni con partenze sfalsate."""

import parco
import random, pilota
from copy import deepcopy
from motore import Run, day
import club

rounds = ("QUALIFICA", "PRELIMINARE", "QUARTI", "SEMIFINALE", "FINALE")
prizes = (150, 100, 50, 0)
fee = 30
dt = 1 / 120


def roster(g):
    rng = random.Random(137 * g["seed"] + 991 * g["day"])
    return rng.sample([n for n in range(44) if n % 22 != 21], 9)


def label(n, j):
    return club.drivers[n["drivers"][j]]["name"] if j else "TU"


def adjust(n, move):
    if n.get("closed") or not n["stage"]:
        return
    ref = n["log"][0]["et"]
    n["times"][0] = max(ref - 55, min(ref + 35, n["times"][0] + 5 * move))


def seconds(cs):
    return "%.2f" % (cs / 100) if cs is not None else "--.--"


def reference(v, wet, driver=None, commit=False):
    pilot = pilota.Driver(club.stats(driver)) if driver is not None else None
    a = Run(v if commit else deepcopy(v), wet)
    for k in range(1, 4201):
        a.tick(dt, pilot.gas(a, dt) if pilot else True, False, True)
        if a.x >= 402:
            return round(k * 100 / 120)
    return 3500


def setup(g):
    if g.get("night") or g["cash"] < fee or g["car"]["fuel"] < 1:
        return False
    wet = day(g)[3] == "PIOGGIA"
    drivers = [-1] + roster(g)
    cars = [None]
    times = [0]
    for i in drivers[1:]:
        v = deepcopy(club.vehicle_for(g, i))
        v["fuel"] = max(2, v["fuel"])
        cars.append(v)
        times.append(reference(v, wet, i))
    g["night"] = dict(
        stage=0,
        drivers=drivers,
        cars=cars,
        times=times,
        wet=wet,
        seed=g["seed"] * 173 + g["day"] * 101,
        grid=list(range(10)),
        log=[],
        podium=[],
        reward=0,
    )
    g["cash"] -= fee
    return True


def variation(n, j):
    skill = club.stats(n["drivers"][j])[0]
    r = random.Random(n["seed"] + n["stage"] * 197 + j * 73)
    return r.randrange(8, max(17, 58 - skill * 3))


def dial(n, j):
    if j == 0:
        return n["times"][0]
    skill = club.stats(n["drivers"][j])[0]
    return n["times"][j] + random.Random(n["seed"] + j * 37).randrange(0, 10 + skill)


def pairs(n):
    field = n["grid"]
    if n["stage"] == 1:
        field = field[:4]
    return list(zip(field[::2], field[1::2]))


def opponent(n):
    if n["stage"] == 0 or n["podium"]:
        return 0
    return next(b if a == 0 else a for a, b in pairs(n) if 0 in (a, b))


def title(n):
    if n["stage"] == 4 and 0 in n["grid"][2:]:
        return "FINALE 3 POSTO"
    return rounds[n["stage"]]


def score(n, j):
    # Anche gli avversari fuori campo percorrono 402 metri con i pezzi montati.
    key = f"{n['stage']}/{j}"
    results = n.setdefault("runs", {})
    if key not in results:
        car = n["cars"][j]
        car["fuel"] = max(2, car["fuel"])
        results[key] = reference(car, n["wet"], n["drivers"][j], True) + variation(n, j)
    return results[key] - dial(n, j)


def better(a, b):
    # Il tempo valido più vicino al limite vince. A parità prevale la prima corsia.
    return a >= 0 and (b < 0 or a <= b) or a < 0 and b < 0 and a >= b


def advance(n, won):
    stage = n["stage"]
    winners = []
    losers = []
    for a, b in pairs(n):
        first = (
            (won if a == 0 else not won)
            if 0 in (a, b)
            else better(score(n, a), score(n, b))
        )
        winners.append(a if first else b)
        losers.append(b if first else a)
    if stage == 1:
        n["grid"] = [winners[0], 4, winners[1], 5, 6, 7, 8, 9]
    elif stage == 2:
        n["grid"] = winners
    elif stage == 3:
        n["grid"] = winners + losers
    else:
        n["podium"] = [winners[0], losers[0], winners[1], losers[1]]
        return
    n["stage"] += 1
    if 0 not in n["grid"]:
        advance(n, False)


def close(g, reason=None):
    n = g["night"]
    if n.get("closed"):
        return
    if reason:
        n["out"] = reason
        if not n["stage"]:
            n["stage"] = 1
        while not n["podium"]:
            advance(n, False)
    place = n["podium"].index(0) + 1 if 0 in n["podium"] and not reason else 0
    n.update(place=place, reward=prizes[place - 1] if place else 0, closed=True)
    for i, v in zip(n["drivers"][1:], n["cars"][1:]):
        name = club.code(i)
        current = g["rivals"].get(name, v)
        if current["serial"] == v["serial"]:
            g["rivals"][name] = deepcopy(v)
    g["cash"] += n["reward"]
    g.setdefault("night_history", []).append(
        [g["day"], g["car"]["serial"], place, n["reward"], n["log"]]
    )
    import traguardi

    traguardi.check(g)
    import scuderie

    scuderie.advance(g)


class Heat:
    route = hill = stake = flash = contacts = ai_braking = False
    driver = None
    length = 402
    timeout = 42

    def __init__(self, g):
        n = g["night"]
        self.stage = n["stage"]
        self.j = j = opponent(n)
        self.wet = n["wet"]
        self.name = label(n, j) if j else "SOLO"
        self.me = Run(g["car"], self.wet)
        if j:
            n["cars"][j]["fuel"] = max(2, n["cars"][j]["fuel"])
        self.ai = Run(n["cars"][j] if j else dict(g["car"]), self.wet)
        self.limit = dial(n, 0)
        self.other = dial(n, j)
        self.delay = max(0, self.other - self.limit) / 100
        self.theirs = max(0, self.limit - self.other) / 100
        self.pilot = pilota.Driver(club.stats(n["drivers"][j])) if j else None
        self.reaction = variation(n, j) / 100 if j else 0
        self.false_start = self.braking = False
        self.ticks = -360
        self.time = -3
        self.finished = False
        if not j:
            self.ai.done = 0

    def tick(self, dt, gas, brake, auto, steer=0):
        self.ticks += 1
        self.time = self.ticks / 120
        self.braking = brake
        if gas and self.time < self.delay:
            self.false_start = True
        for a, start in [(self.me, self.delay), (self.ai, self.theirs)]:
            if a.done is not None or self.time < start:
                continue
            if a == self.ai:
                if self.time < start + self.reaction:
                    continue
                a.tick(dt, self.pilot.gas(a, dt), False, True)
            else:
                a.tick(dt, 0 if brake else gas, brake, auto)
            if a.x >= 402:
                a.done = self.time - start

    def finish(self, g, retired=False):
        if self.finished:
            return
        self.finished = True
        n = g["night"]
        et = round(100 * self.me.done) if self.me.done is not None else None
        rival = (
            round(100 * self.ai.done) if self.j and self.ai.done is not None else None
        )
        gap = et - self.limit if et is not None else None
        other = rival - self.other if rival is not None else None
        reason = (
            "RITIRO"
            if retired
            else "FALSA PARTENZA"
            if self.false_start
            else "TEMPO SCADUTO"
            if et is None
            else ""
        )
        if self.stage == 0 and not reason and et > 3000:
            reason = "QUALIFICA OLTRE 30 S"
        if reason:
            won = False
        elif not self.stage:
            n["times"][0] = max(1, et - 15)
            won = True
            reason = "TEMPO REGISTRATO"
        else:
            won = other is None or better(gap, other)
            if gap < 0 and other is None:
                won = False
            reason = (
                "DOPPIO SFORAMENTO"
                if gap < 0 and other is not None and other < 0
                else "SOTTO IL LIMITE"
                if gap < 0
                else "RIVALE SOTTO LIMITE"
                if other is not None and other < 0
                else "RIVALE RITIRATO"
                if other is None
                else "TRAGUARDO"
            )
        parco.log(
            self.me.v,
            g,
            "GRUDGE",
            min(self.me.x, self.length),
            self.me.done,
            "RITIRO"
            if retired
            else "KO"
            if not won
            else "QUALIFICA"
            if not self.stage
            else "VINTA",
        )
        n["log"].append(
            dict(
                round=title(n),
                driver=self.j,
                et=et,
                opponent=rival,
                limit=self.limit,
                other=self.other,
                won=won,
                reason=reason,
            )
        )
        if retired or (not self.stage and not won):
            close(g, reason)
            return
        if not self.stage:
            n["stage"] = 1
        else:
            advance(n, won)
            if n["podium"]:
                close(g)
