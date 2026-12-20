"""Trasferimenti facoltativi fra i due drive-in della stessa stagione."""

import parco
import math, random
from passo import Passo

towns = ("SUNSET", "STARLITE")
names = ("LITORANEA", "PASSO ALTO", "ACQUEDOTTO")
lengths = (1200, 1550, 1800)
capacity = 16


def init(v):
    v.setdefault("fuel", 10.0)
    v.setdefault("octane", 0.0)


def burn(v, dt, gas, rpm, speed):
    # Litri al secondo nel modello di gioco. Rilascio in marcia e minimo distinti.
    rate = (0.00045 if speed < 5 else 0.00015) + gas * (
        0.004 + min(1, rpm / 6350) * 0.013
    ) * (
        1
        + v.get("unit", {}).get("gain", v["intake"] * 0.17) * (0.22 / 0.17)
        + v["cam"] * 0.08
    ) * v["torque"] / 340
    v["fuel"] = max(0.0, v["fuel"] - rate * dt)


def quote(g, grade, amount):
    v = g["car"]
    price = 2 + (g["day"] * 11 + g["seed"]) % 3 + grade * 2
    litres = min(capacity - v["fuel"], [2, 5, capacity][amount])
    return litres, math.ceil(price * litres), price


def refill(g, grade, amount):
    v = g["car"]
    litres, price, _ = quote(g, grade, amount)
    if not litres:
        return "SERBATOIO PIENO"
    if price > g["cash"]:
        return "CREDITO INSUFFICIENTE"
    v["octane"] = (v["octane"] * v["fuel"] + litres * grade) / (v["fuel"] + litres)
    v["fuel"] += litres
    g["cash"] -= price
    return "+%.2f L   /   $%d" % (litres, price)


def offer(g, kind):
    r = random.Random(g["seed"] * 311 + g["day"] * 19 + kind)
    limit = (r.randrange(45, 55), r.randrange(6, 11), r.randrange(8, 12) * 10)[kind]
    fee = (85, 130, 165)[kind] + 5 * r.randrange(6)
    if g.get("runs_coast", {}).get(str(kind)) == g["day"]:
        fee = 0
    return limit, fee


def mission(kind, limit):
    return (
        "ARRIVA IN %d S",
        "URTI ZERO   /   USURA GOMME MAX %d%%",
        "DUE VARCHI   /   MAX %d KM/H",
    )[kind] % limit


class Trip(Passo):
    def __init__(self, g, origin, kind, wet):
        from motore import Run

        import raduno

        self.contact = raduno.encounter(g, 1 - origin, kind)
        self.origin = origin
        self.target = 1 - origin
        self.kind = kind
        self.length = lengths[kind]
        self.limit, self.fee = offer(g, kind)
        self.initial = g["car"]["fuel"]
        self.tyres = g["car"]["wear"]
        self.me = Run(g["car"], wet)
        from circolazione import Traffic

        self.me.side = 1.85
        self.wet = wet
        self.assist = g["assist"]
        self.time = self.hits = 0
        self.braking = False
        self.gates = (600, 1200) if kind == 2 else ()
        self.readings = []
        self.result = None
        self.earned = 0
        self.seed = g["seed"] * 911 + g["day"] * 7 + kind
        self.me.susp.seed = self.seed
        self.traffic = Traffic(g, self)
        rng = random.Random(self.seed)
        self.waves = [
            (rng.uniform(0.83, 1.12) * a, b, rng.uniform(0, math.tau))
            for a, b in (((18, 84), (4, 43)), ((19, 63), (4, 31)), ((11, 97), (3, 39)))[
                kind
            ]
        ]
        self.hazards = []
        for n in range((2, 4, 5)[kind]):
            x = 215 + n * (self.length - 355) // (1, 3, 4)[kind] + rng.randint(-42, 42)
            self.hazards.append((x, rng.choice([-2.4, 0, 2.4])))
        if origin:
            self.hazards = [(self.length - z, -u) for z, u in reversed(self.hazards)]

    def world(self, x):
        return self.length - x if self.origin else x

    def road(self, x):
        return (-1 if self.origin else 1) * super().road(self.world(x))

    def heading(self, x):
        return super().heading(self.world(x))

    def bend(self, x):
        return (-1 if self.origin else 1) * super().bend(self.world(x))

    def tick(self, dt, gas, brake, auto, steer):
        if self.result:
            return
        a = self.me
        if not self.time and not gas:
            return
        self.used_assist = getattr(self, "used_assist", False) or self.assist
        self.time += dt
        old = a.x
        self.braking = brake
        a.tick(dt, 0 if brake else gas, brake, auto, self.kind == 1)
        cool = a.cool
        self.line(a, dt, old, steer, self.assist, False)
        if a.cool > cool:
            self.hits += 1
        self.traffic.tick(self, old, dt)
        for gate in self.gates:
            if old < gate <= a.x:
                self.readings.append(int(a.speed * 3.6))
        if a.x >= self.length:
            self.result = "ARRIVO"
        elif not a.v["fuel"] and a.speed < 0.5:
            self.result = "RISERVA ESAURITA"

    def qualifies(self):
        return (
            self.time <= self.limit,
            self.hits == 0 and self.me.v["wear"] - self.tyres <= self.limit,
            all(speed <= self.limit for speed in self.readings),
        )[self.kind]

    def settle(self, g):
        if getattr(self, "posted", False) or not self.result:
            return
        self.posted = True
        self.traffic.settle(g)
        parco.log(
            self.me.v,
            g,
            names[self.kind],
            min(self.me.x, self.length),
            self.time,
            "ARRIVO" if self.result == "ARRIVO" else "RITIRO",
        )
        if self.result != "ARRIVO":
            return
        import raduno

        raduno.arrive(g, self)
        g["venue"] = self.target
        book = g.setdefault("runs_coast", {})
        key = str(self.kind)
        if self.qualifies() and book.get(key) != g["day"]:
            book[key] = g["day"]
            self.earned = self.fee
            g["cash"] += self.earned
        records = g.setdefault("coast_best", {})
        records[key] = min(records.get(key, 999999), round(self.time, 3))
        import traguardi

        traguardi.trip(g, self)
        traguardi.check(g)
