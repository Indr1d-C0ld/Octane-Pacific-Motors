"""Scelte di guida. Il pilota agisce solo sui comandi e sui tempi di reazione."""

import random
from math import sqrt
import dinamica, sospensioni, rapporti


def skills(driver, name):
    if driver is not None:
        import club

        return club.stats(driver)
    if name == "VEGA":
        return (8, 9, 9)
    rng = random.Random(name)
    return tuple(rng.randint(2, 8) for _ in range(3))


def prepare(v, elite=False):
    # Solo alla generazione. Nessuna riscrittura della meccanica in griglia.
    rng = random.Random(v["serial"] * 313 + v["model"])
    profile = rng.randrange(4)
    tuning = list(sospensioni.profiles[profile][1])
    tuning[1] += rng.choice((-2, 0, 2))
    tuning[2] += rng.choice((-2, 0, 2))
    v.update(
        suspension=tuning,
        adjustable=True,
        rim=rng.randrange(9),
        front_bar=rng.randint(19, 23),
        rear_bar=rng.randint(17, 22),
        rubber=2 if elite else rng.choice((0, 0, 1, 2) if profile != 1 else (0, 2, 2)),
        cooling=int(elite or rng.random() < 0.45),
        lining=rng.randrange(3),
        pads=rng.randrange(8 if elite else 26),
        shock=rng.randrange(6 if elite else 21),
        clutch=rng.randrange(9 if elite else 23),
    )
    if rng.random() < 0.6:
        train = list(rapporti.gears[v["box"]])
        train[0] = round(train[0] * rng.choice((0.94, 1.04)), 2)
        rapporti.install(v, train, rapporti.standard(v) + rng.choice((-150, 100, 200)))


class Driver:
    def __init__(self, ratings):
        self.launch, self.corner, self.control = ratings
        self.delay = 0.62 - 0.047 * self.launch
        self.look = 10 + self.corner * 1.1
        self.limit = 32 + 1.6 * self.corner
        self.throttle = 1.0
        self.target_speed = None

    def gas(self, a, dt):
        # Un pilota esperto modula il gas se le posteriori pattinano.
        target = 1 - (10 - self.control) * 0.009
        if a.speed < 18:
            target -= max(0, 1 - a.speed / 18) * 0.012 * (10 - self.launch)
        if a.spin > 0.35:
            target *= (
                1 - min(0.40, a.spin / (a.spin + 5.4 * a.rear)) * 0.085 * self.control
            )
        self.throttle += (target - self.throttle) * min(1, dt * (5 + self.control))
        if self.target_speed is not None:
            # Alleggerimento progressivo prima di ricorrere al freno.
            return min(
                self.throttle, max(0, 0.06 + 0.32 * (self.target_speed - a.speed))
            )
        return self.throttle

    def slow(self, a, route, hill, yielding):
        if yielding:
            return True
        reserve = 0.85 + 0.012 * self.control
        decel = max(1.5, dinamica.brakes(a) * reserve)
        if hill:
            target = 26 + self.corner * 0.55
            distance = max(0, (a.speed**2 - target**2) / (2 * decel))
            return (
                0 < 500 - a.x < distance + 10 + a.speed * (0.6 - 0.04 * self.corner)
                and a.speed > target
            )
        if not route:
            return False
        grip = max(0.15, dinamica.lateral(a))
        # In rettilineo il fondo influenza soprattutto la distanza di arresto.
        target = self.limit * min(1.05, 0.60 + 0.40 * sqrt(grip))
        lateral = 9.81 * grip * (0.63 + 0.028 * self.corner)
        for ahead in (0, 15, 32, 55, 80):
            bend = abs(route.bend(a.x + ahead))
            if bend:
                target = min(
                    target,
                    sqrt(lateral / bend + 2 * decel * max(0, ahead - self.look * 0.52)),
                )
        self.target_speed = target
        return a.speed > target + 0.25
