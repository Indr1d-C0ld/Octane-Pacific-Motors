from copy import deepcopy
import parco, passaporto
import dinamica, pilota
import viaggio, posta, cerchi
import random, math, club, contatto
from preparazione import kit, torque_at, peak
from modelli import mid, offer_models, configure
from passo import Passo
from pathlib import Path
import json

savefile = Path(__file__).with_name("stagione.json")

paints = ["CILIEGIA", "LAGUNA", "MIELE", "ORCHIDEA", "ARGENTO"]
ratios = [2.78, 3.73, 4.11]
parts = ["PONTE", "ASPIRAZIONE", "GOMME", "ASSETTO", "CERCHI", "VERNICE", "RIPARA"]
options = [
    ["2.78", "3.73", "4.11"],
    ["SERIE", "DOPPIO", "VOLUMETRICO"],
    ["STRADA", "PIOGGIA", "SLICK"],
    ["NORMALE", "RIBASSATO"],
    ["5 RAZZE", "6 RAZZE", "7 RAZZE", *cerchi.names],
    paints,
    ["COMPLETA", "MOTORE", "GOMME", "GEOMETRIA", "LAMIERA"],
]
keys = ["axle", "intake", "rubber", "low", "rim", "color", "damage"]
cost = [80, 240, 110, 60, 55, 35, 0]


parts += ["CAMBIO", "FRENI", "RADIATORE"]
options += [
    ["4 MARCE", "5 RAVVICINATE", "3 LUNGHE", "AUTO 3", "4 CORSA", "4 UNIVERSALE"],
    ["TAMBURI", "DISCHI"],
    ["SERIE", "ALLUMINIO"],
]
keys += ["box", "brakes", "cooling"]
cost += [265, 145, 120]
parts += ["SCARICO", "CAMME", "LIVREA"]
options += [
    ["SERIE", "DOPPIO", "LATERALE"],
    ["SERIE", "STRADA", "CORSA"],
    ["PULITA", "FASCE", "NUMERO"],
]
keys += ["pipes", "cam", "livery"]
cost += [95, 130, 35]
import rapporti, sospensioni
from rapporti import gears

import usura, pneumatici

repair = usura.fix
options[6] = ["COMPLETA"] + [row[0] for row in usura.groups]
parts += ["PRESSIONE", "SMORZAMENTO", "FRIZIONE", "MESCOLE", "COFANO"]
options += [
    ["2.1 BAR", "1.7 BAR", "2.5 BAR"],
    ["MEDIO", "MORBIDO", "RIGIDO"],
    ["SERIE", "RINFORZATA", "BIDISCO"],
    ["SERIE", "SPORT", "CORSA"],
    ["SERIE", "PRESA ARIA", "CROMATO"],
]
keys += ["pressure", "damping", "disc", "lining", "scoop"]
cost += [0, 0, 145, 87, 75]


def vehicle(r, i):
    return usura.init(
        dict(
            body=i,
            fuel=10.0,
            octane=0.0,
            pressure=0,
            damping=0,
            disc=0,
            lining=0,
            scoop=0,
            pipes=0,
            cam=0,
            livery=0,
            box=0,
            brakes=0,
            cooling=0,
            alignment=0,
            color=r.randrange(5),
            axle=r.randrange(3),
            intake=0,
            rubber=0,
            low=0,
            rim=r.randrange(3),
            damage=r.randrange(24),
            torque=[315, 344, 373][i] + r.randrange(-18, 19),
            mass=[1280, 1460, 1390][i] + r.randrange(-40, 41),
            wear=r.randrange(36),
            serial=r.randrange(10000, 99999),
        )
    )


def fresh(seed):
    v = vehicle(random.Random(seed), 0)
    v.update(model=29, color=0, damage=0, axle=0, rim=0, wear=0)
    v["received"] = [1, "INIZIALE"]
    return dict(
        seed=seed,
        garage=[],
        assist=True,
        day=1,
        cash=950,
        car=v,
        wins=0,
        medals=[0, 0],
        titles=0,
        record={},
        history=[],
        rivals={},
        sold=[],
        stock=[],
    )


def save(g):
    import traguardi

    traguardi.check(g)
    tmp = savefile.with_suffix(".tmp")
    tmp.write_text(json.dumps(g, indent=2))
    tmp.replace(savefile)


def migrate(g):
    g.setdefault("garage", [])
    g.setdefault("assist", True)
    g.setdefault("titles", 0)
    for v in [g["car"], *g["rivals"].values(), *(a[0] for a in g["garage"])]:
        for k in keys[7:]:
            v.setdefault(k, 0)
        v.setdefault("alignment", 0)
        v.setdefault("model", mid(v))
        viaggio.init(v)
        usura.init(v)
    return g


def swap(g, i):
    group = g["garage"]
    group[i], (g["car"], g["stock"]) = [g["car"], g["stock"]], group[i]


def purchase(g, v, trade=True):
    amount = price(g, v) + (0 if trade else value(g["car"]))
    if g["cash"] < amount or (not trade and parco.full(g)):
        return False
    if trade:
        passaporto.transfer(g, g["car"], "CEDUTA IN PERMUTA")
        g["sold"].append(g["car"])
    else:
        g["garage"].append([g["car"], g["stock"]])
    passaporto.transfer(g, v, "PERMUTA" if trade else "ACQUISTO")
    v["passport"]["paid"] = amount
    parco.acquire(v, g, "PERMUTA" if trade else "USATO")
    g.update(car=v, stock=[], cash=g["cash"] - amount)
    import scuderie

    scuderie.advance(g)
    return True


def day(g):
    r = random.Random(g["seed"] + g["day"] * 101)
    rivals = ["LUNA", "REX", "MILO", "DORA", "AXEL", "NINA"]
    name = r.choice(rivals)
    body = r.randrange(3)
    if name not in g["rivals"]:
        v = vehicle(random.Random(g["seed"] + rivals.index(name) * 43), body)
        configure(v, [7, 17, 37, 35, 46, 5][rivals.index(name)])
        v.update(intake=v["serial"] % 2, pipes=v["serial"] % 3)
        pilota.prepare(v)
        g["rivals"][name] = v
    v = g["rivals"][name]
    if g["day"] % 4 == 0:
        n = (g["seed"] + g["day"] // 4) % 12
        name = [
            "JO",
            "AL",
            "KIM",
            "ROY",
            "JUDY",
            "BILL",
            "SAL",
            "ACE",
            "DUKE",
            "NEL",
            "LEM",
            "EVAN",
        ][n]
        if name not in g["rivals"]:
            custom = configure(
                vehicle(random.Random(g["seed"] + 815 + n), n % 3), 48 + n
            )
            custom.update(livery=2, cam=n % 2, pipes=1 + n % 2)
            pilota.prepare(custom)
            g["rivals"][name] = custom
        v = g["rivals"][name]
    if min(g.setdefault("medals", [0, 0])) >= 2:
        name = "VEGA"
        if name not in g["rivals"]:
            v = vehicle(random.Random(719), 2)
            v.update(
                model=47,
                color=3,
                torque=369,
                mass=1370,
                axle=1,
                damage=0,
                wear=0,
                intake=2,
            )
            pilota.prepare(v, True)
            g["rivals"][name] = v
        v = g["rivals"][name]
    cars = [vehicle(r, i) for i in range(3)]
    for car, model in zip(cars, offer_models(g["seed"], g["day"])):
        configure(car, model)
        import scocca

        scocca.custom(car)
        build = random.Random(car["serial"] + model * 101)
        if build.random() < 0.38:
            car.update(
                pipes=build.randint(1, 2),
                cam=build.randint(0, 2),
                livery=build.randint(0, 2),
            )
        car.update(
            clutch=build.randrange(46),
            pads=build.randrange(51),
            shock=build.randrange(27),
        )
        if build.random() < 0.30:
            car.update(
                nose=build.randrange(10, 55),
                leak=build.randrange(7, 38),
                side_hit=build.choice([-1, 1]),
            )
            usura.init(car)
        pneumatici.used(car, build)
        rapporti.used(car, build)
        sospensioni.used(car, build)
        passaporto.advertise(g, car)
    return (
        name,
        v,
        cars,
        r.choice(["SERENO", "PIOGGIA", "BREZZA", "SERENO"]),
        r.choice(["FIERA", "RADUNO", "SALDI", "SFIDA"]),
    )


def value(v):
    return int(
        1250
        + passaporto.premium(v)
        - sum(usura.charge(v, j) for j in range(3, len(usura.groups) + 1)) // 2
        + 40 * v.get("pipes", 0)
        + 55 * v.get("cam", 0)
        + v["torque"] * 2
        - v["damage"] * 9
        - v["wear"] * 5
        - pneumatici.fee(v)
        + v["intake"] * 140
    )


def bid(g, v, discount):
    # Una sola controfferta per annuncio. Il venditore conserva la decisione.
    daykey = str(g["day"])
    if g.get("offers", {}).get("day") != daykey:
        g["offers"] = {"day": daykey}
    key = str(v["serial"])
    limit = (
        25 * (1 + v["serial"] % 4)
        + 25 * (v["damage"] >= 12)
        + 25 * (day(g)[4] == "RADUNO")
        + 25 * bool(v.get("passport", {}).get("finding"))
    )
    return g["offers"].setdefault(key, discount if discount <= limit else 0)


def offer(g, v):
    book = g.get("offers", {})
    return book.get(str(v["serial"])) if book.get("day") == str(g["day"]) else None


def price(g, v):
    return (
        value(v)
        + 125
        - (offer(g, v) or 0)
        - value(g["car"])
        - (100 if day(g)[4] == "FIERA" else 0)
    )


def bill(g, i, j):
    v = g["car"]
    if i == 6:
        return usura.charge(v, j)
    if j == v[keys[i]] or [i, j] in g["stock"]:
        return 0
    if i in (0, 7):
        return int(
            rapporti.price(v, i, j)
            * (0.75 if day(dict(g, rivals={}))[4] == "SALDI" else 1)
        )
    mult = kit(v)[1] if i in (10, 11, 15, 16, 17) else 1
    return int(
        mult
        * (pneumatici.prices[j] if i == 2 else cost[i])
        * (j if i in (1, 10, 11, 12, 15, 16, 17) else 1)
        * (0.75 if day(dict(g, rivals={}))[4] == "SALDI" else 1)
    )


def salvage(g):
    v = g["car"]
    if g.get("reclaimed") == g["day"]:
        return
    rng = random.Random(g["seed"] * 991 + g["day"] * 101 + v["serial"])
    candidates = [(i, j) for i in (10, 11, 15, 16, 17) for j in (1, 2) if bill(g, i, j)]
    if not candidates:
        return
    i, j = rng.choice(candidates)
    return i, j, bill(g, i, j) * rng.randint(47, 73) // 100


def reclaim(g):
    deal = salvage(g)
    if not deal:
        return "NESSUN RICAMBIO"
    i, j, p = deal
    if g["cash"] < p:
        return "CREDITO INSUFFICIENTE"
    g["cash"] -= p
    g["stock"].append([i, j])
    g["reclaimed"] = g["day"]
    return "AGGIUNTO ALLE SCORTE"


consumables = {2: "wear", 9: "leak", 15: "clutch", 16: "pads"}


def fit(v, i, j):
    if i == 12:
        v.pop("edition", None)
    sospensioni.refit(v, i, j)
    if i == 1 and v.get("unit"):
        return
    if i == 13:
        v.pop("front_bar", None)
        v.pop("rear_bar", None)
    old = v[keys[i]]
    if old == j:
        return
    if i == 2:
        pneumatici.change_set(v, old, j)
    if i in consumables:
        field = consumables[i]
        # Copia locale anche durante l'anteprima, per non modificare le scorte salvate.
        states = dict(v.get("spares", {}))
        states[f"{i}/{old}"] = v[field]
        v[field] = states.pop(f"{i}/{j}", 0)
        v["spares"] = states
    v[keys[i]] = j


def mount(g, i, j):
    if i == 1 and g["car"].get("unit"):
        return False
    v = g["car"]
    p = bill(g, i, j)
    if g["cash"] < p:
        return False
    g["cash"] -= p
    if i == 6:
        repair(v, j)
        passaporto.service(g, v, j, p)
    else:
        if i == 12:
            v.pop("edition", None)
        if i != 13 and v[keys[i]] == j:
            sospensioni.refit(v, i, j)
            return True
        if i not in (5, 13, 14):
            if [i, j] in g["stock"]:
                g["stock"].remove([i, j])
            g["stock"].append([i, v[keys[i]]])
        fit(v, i, j)
    return True


class Run:
    def __init__(self, v, wet=False):
        self.v = v
        self.susp = sospensioni.Chassis(v)
        self.wet = wet
        self.gear = 0
        self.gears, self.shift_rpm = rapporti.setup(v)
        self.x = self.speed = self.lock = self.spin = self.heat = 0.0
        self.rpm = 950
        self.done = None
        self.yaw = self.steer_angle = 0.0
        self.side = self.vy = self.cool = self.turn = 0.0
        self.lateral_reserve = 1.0
        self.slip_angle = 0
        self.tf = self.tr = self.ambient = 16 if wet else 24
        pneumatici.grip(self)
        self.rotor = self.maxheat = 0.0
        self.fade = 1.0
        self.last_hit = ""

    def shift(self, sign):
        if self.lock <= 0 and 0 <= self.gear + sign < len(self.gears):
            self.gear += sign
            v = self.v
            usura.add(
                v,
                "clutch",
                (0.16 + 0.48 * (self.rpm > 5800)) * [1, 0.76, 0.55][v["disc"]],
            )
            self.lock = (
                [0.18, 0.12, 0.23, 0.29, 0.095, 0.2][v["box"]]
                * (1 + v["clutch"] * 0.009)
                * [1, 0.88, 0.74][v["disc"]]
            )

    def tick(self, dt, gas, brake, auto=False, hill=False):
        v = self.v
        if v["fuel"] <= 0:
            gas = 0
        self.throttle, self.braking = gas, brake
        converter = v["box"] == 3
        ratio = ratios[v["axle"]] * self.gears[self.gear]
        rpm = self.speed * ratio * 30 / (math.pi * 0.32)
        self.rpm = max(950 + gas * (1550 if converter else 1250), rpm)
        viaggio.burn(v, dt, gas, self.rpm, self.speed)
        if auto and rpm > self.shift_rpm:
            self.shift(1)
        elif auto and rpm < 2600 and self.gear:
            # Una scalata non deve imporre subito la cambiata opposta.
            projected = rpm * self.gears[self.gear - 1] / self.gears[self.gear]
            if projected < self.shift_rpm - 200:
                self.shift(-1)
        self.lock = max(0, self.lock - dt)
        self.heat = max(
            0,
            self.heat
            + dt
            * (
                (rpm > 5600) * 8
                + gas
                * (
                    v.get("unit", {}).get("heat", v["intake"] * 1.3)
                    + v.get("cam", 0) * 0.63
                )
                * (1 - 0.32 * v["octane"])
                + gas * v["leak"] * 0.055
                - v["scoop"] * 0.25
                - 1.6
                - v.get("cooling", 0) * 1.15
            ),
        )
        torque = torque_at(v, self.rpm)
        force = (
            gas * torque * ratio * 0.89 / 0.32 if not self.lock and rpm < 6350 else 0
        )
        pneumatici.grip(self)
        if converter:
            force *= 0.91 + 0.49 * max(0, 1 - self.speed / 16)
        force *= 1 - max(0, v["clutch"] - 25) * 0.005
        force *= max(0.65, 1 - max(0, self.heat - 30) * 0.004)
        m = dinamica.mass(v)
        limit = dinamica.traction(self)
        self.spin = max(0, force - limit) / m
        self.slip_angle = (self.slip_angle + dt * min(48, self.spin * 6)) % math.tau
        usura.cycle(self, dt, gas, brake, rpm)
        slope = 0.085 * math.sin(self.x / 57) if hill else 0
        resist = (
            self.rolling
            + dinamica.drag(v, self.susp.drop) * self.speed**2
            + 1.8 * v["alignment"]
            + m * 9.81 * slope
        )
        # Ellisse di aderenza, con ripartizione tra gli assi.
        decel = brake * dinamica.brakes(self)
        drive = min(force, limit) / dinamica.inertia(v)
        longitudinal = (drive - decel) / max(1, 9.81 * self.grip)
        self.lateral_reserve = math.sqrt(max(0.18, 1 - longitudinal**2))
        before = self.speed
        self.speed = max(
            0,
            self.speed + dt * (drive - resist / dinamica.inertia(v) - decel),
        )
        self.x += dt * self.speed
        if dt:
            self.susp.advance(v, dt, self.x, (self.speed - before) / dt, self.turn)


tasks = [
    "FINISCI SENZA URTI O FALSA PARTENZA",
    "VINCI CON GOMME STRADALI",
    "FINISCI CON CAMBIO MANUALE",
    "VINCI SENZA COMPRESSORE",
    "FINISCI SENZA SURRISCALDARE",
    "VINCI CON TRE MARCE",
]


def task(g, hill):
    return (g["seed"] + g["day"] + hill * 2) % len(tasks)


class Race:
    def __init__(self, g, hill, driver=None, stake=0):
        self.stake = stake
        self.summary = None
        if stake and (
            driver is None
            or stake not in posta.options(driver)
            or posta.refusal(g, driver, hill, stake)
        ):
            raise ValueError("Posta non disponibile")
        name, v, _, weather, event = day(g)
        self.driver = driver
        self.course = hill
        if driver is not None:
            if club.locked(g, driver):
                raise ValueError("Finale bloccata")
            name = club.code(driver)
            v = g["rivals"].setdefault(name, club.vehicle_for(g, driver))
        self.name = name
        self.task = task(g, hill)
        self.manual = True
        self.bonus = 0
        self.wet = weather == "PIOGGIA"
        self.route = Passo(g["seed"] + g["day"] * 137) if hill == 2 else None
        self.assist = g.get("assist", True)
        self.hill = hill == 1
        self.me = Run(g["car"], self.wet)
        self.ai = Run(deepcopy(v), self.wet)
        for a in (self.me, self.ai):
            a.susp.hill = self.hill
            if hill:
                a.susp.seed = self.route.code if self.route else g["seed"] + g["day"]
        self.me.side = 1.85
        self.flash = self.contacts = 0
        self.contact_side = 1
        self.envelope = tuple(
            (a + b) / 2 for a, b in zip(contatto.size(v), contatto.size(g["car"]))
        )
        self.pilot = pilota.Driver(pilota.skills(driver, name))
        self.look = self.pilot.look
        self.limit = self.pilot.limit
        self.ai_braking = False
        self.ai.side = -1.85
        self.length = [402, 805, Passo.length][hill]
        self.timeout = 90 if self.route else 60
        self.time = -3.0
        self.crash = False
        self.false_start = False
        self.braking = False
        self.delay = self.pilot.delay
        self.ai.v["fuel"] = max(2, v["fuel"])
        self.reward = (
            1200 if name == "VEGA" else 320 + hill * 130 + (event == "SFIDA") * 120
        )

        if driver is not None:
            self.reward = club.reward(g, driver, hill)

    def tick(self, dt, gas, brake, auto, steer=0):
        self.time += dt
        self.braking = brake
        if self.time < 0:
            if gas and self.time > -2.5:
                self.false_start = True
            return
        if self.me.done is None:
            self.manual &= not auto
            self.used_assist = getattr(self, "used_assist", False) or self.assist
        evade, yielding = (
            contatto.avoid(self.ai, self.me, self.look) if self.route else (0, False)
        )
        for a in [self.me, self.ai]:
            if a.done is not None:
                continue
            old = a.x
            if a == self.ai:
                if self.time < self.delay:
                    continue
                slow = self.pilot.slow(a, self.route, self.hill, yielding)
                self.ai_braking = slow
                a.tick(
                    dt,
                    self.pilot.gas(a, dt) if not slow else 0,
                    slow,
                    True,
                    self.hill,
                )
            else:
                if self.false_start and self.time < 1:
                    continue
                a.tick(dt, 0 if brake else gas, brake, auto, self.hill)
            if self.route:
                self.route.line(
                    a,
                    dt,
                    old,
                    steer if a == self.me else evade,
                    self.assist,
                    a == self.ai,
                )
                if self.me.cool > 0:
                    self.crash = True
            if self.hill and old < 500 <= a.x and a.speed > 33.34:
                if a == self.me:
                    self.crash = True
                usura.impact(a, "bump")
                a.speed *= max(0.28, 1 - 0.54 * a.susp.severity())
        if self.route:
            contatto.resolve(self, dt)
        for a in (self.me, self.ai):
            if a.done is None and a.x >= self.length:
                a.done = self.time

    def finish(self, g):
        if self.summary is not None:
            return self.summary
        a = self.me
        b = self.ai
        v = a.v
        win = a.done is not None and (b.done is None or a.done < b.done)
        for key in usura.fields:
            v[key] = round(v[key], 3)

        rival = g["rivals"][self.name]
        for key in (
            "drift",
            "bias",
            "cross",
            "deficit",
            "fuel",
            "tail_side",
            "nose_side",
        ):
            if key in b.v:
                rival[key] = deepcopy(b.v[key])
        for key in usura.fields:
            rival[key] = round(b.v[key], 3)
        prize = self.reward if win else (65 if a.done else 0)
        if (
            a.done
            and [
                not self.crash and not self.false_start,
                win and v["rubber"] == 0,
                self.manual,
                win and v["intake"] < 2,
                a.maxheat < 4,
                win and v["box"] == 2,
            ][self.task]
        ):
            self.bonus = 100
            prize += self.bonus
        g["cash"] += prize
        g["wins"] += int(win)
        if self.driver is not None:
            club.record(g, self.driver, win, self.course, a.done)
        elif win:
            if self.name == "VEGA":
                g["titles"] = g.get("titles", 0) + 1
                g["medals"] = [0, 0]
            else:
                g["medals"][int(self.hill or self.route is not None)] += 1
        k = str(self.length)
        if a.done:
            g["record"][k] = min(a.done, g["record"].get(k, 999))
        g["history"].append([g["day"], self.name, win, a.done, v["serial"]])
        parco.log(
            v,
            g,
            ("DRAG", "COLLINA", "PASSO")[self.course],
            min(a.x, self.length),
            a.done,
            "VINTA" if win else "PERSA" if a.done else "RITIRO",
        )
        self.won = win
        import traguardi

        traguardi.race(g, self, win)
        import scuderie

        scuderie.record_race(g, self, win)
        posta.settle(g, self, win)
        traguardi.check(g)
        scuderie.advance(g)
        self.summary = (
            (
                "CAMPIONE"
                if win and (self.name == "VEGA" or self.driver in (21, 43))
                else "VITTORIA"
                if win
                else "SCONFITTA"
            )
            + f"  +${prize}    "
            + (f"{a.done:.2f} S" if a.done else "RITIRO")
        )
        return self.summary
