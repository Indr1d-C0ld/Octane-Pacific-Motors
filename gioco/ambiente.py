"""Risposta della scocca, rumori meccanici e riflessioni stereo a 44,1 kHz."""

from math import cos, pi
import numpy as np
from acustica import sat, RATE, signature


def faults(a, who, targets, level, pan, pitch):
    v = a.v
    moving = sat(a.speed / 13)
    stroke = sat(max(abs(x) for x in a.susp.vel) / 110 + a.susp.stop / 8)

    def add(name, speed, volume, side=0):
        if volume > 0 and level:
            targets[who, name] = (speed * pitch, volume * level, pan if who else side)

    brake = getattr(a, "braking", 0)
    add(
        "brake",
        0.82 + moving * 0.32,
        sat((v["pads"] - 32) / 52)
        * moving
        * brake
        * (0.35 + 0.32 * sat(a.rotor / 260)),
    )
    add(
        "creak",
        0.78 + 0.44 * stroke,
        sat((v["shock"] - 22) / 60) * stroke * 0.72,
        a.turn * 0.28,
    )
    add(
        "steam",
        0.93 + 0.18 * sat(a.heat / 90),
        sat(v["leak"] / 60) * sat((a.heat - 24) / 54) * 0.59,
    )
    left, right = v["left"], v["right"]
    damage = max(left, right, v["nose"], v["tail"])
    side = (right - left) / max(1, damage)
    add(
        "rattle",
        0.74 + 0.28 * moving,
        sat((damage - 12) / 65) * (0.14 * moving + 0.51 * stroke),
        side * 0.72,
    )
    slip = sat((v["clutch"] - 25) / 60)
    if a.lock or (a.gear == 0 and a.speed < 14):
        add(
            "scrape",
            0.64 + sat(a.rpm / 6300) * 0.35,
            slip * (0.32 if a.lock else 0.18 * getattr(a, "throttle", 0)),
        )
    add(
        "skid",
        0.77 + 0.22 * moving,
        moving * sat((v["alignment"] - 30) / 60) * (0.07 + 0.31 * abs(a.turn)),
        v.get("drift", 0) * 0.54,
    )


def space(actor):
    if actor is None:
        return 0.0, 0.0
    a = actor.me
    if hasattr(actor, "kind"):
        if actor.kind == 0:
            return 0.045, (-0.53 if actor.origin else 0.53)
        if actor.kind == 2:
            n = round(a.x / 12)
            arch = 0.5 + 0.5 * cos(2 * pi * a.x / 12)
            if n % 5 == 1:
                arch = 0
            return 0.46 + 0.48 * arch, a.side / 7
        return 0.25 + min(0.42, abs(actor.bend(a.x)) * 35), a.side / 9
    if getattr(actor, "route", None):
        return 0.32 + min(0.4, abs(actor.route.bend(a.x)) * 35), a.side / 8
    return (0.23 if getattr(actor, "hill", False) else 0.11), a.side / 12


class Field:
    # Risposta finita con primi ritorni e coda diffusa, in millisecondi.
    taps = (
        (23, 29, 0.28),
        (41, 37, 0.21),
        (62, 71, 0.16),
        (84, 91, 0.115),
        (117, 108, 0.081),
        (155, 142, 0.059),
        (186, 198, 0.038),
        (244, 221, 0.025),
        (298, 313, 0.014),
    )

    def __init__(self):
        self.tail = np.zeros((round(0.32 * RATE), 2), np.float32)
        self.memory = np.zeros((50, 2), np.float32)
        self.inside = self.left = self.right = 0.0

    def process(self, x, u, inside, actor, car):
        depth, bias = space(actor)
        l, r = depth * (1 - bias), depth * (1 + bias)
        n = len(x)
        if depth or self.left or self.right:
            # La parete più vicina restituisce più energia sul suo lato.
            stream = np.concatenate((self.tail, x))
            self.tail[:] = stream[-len(self.tail) :]
            echo = np.zeros_like(x)
            origin = len(self.tail)
            for i, (ms1, ms2, gain) in enumerate(self.taps):
                a = origin - round(ms1 * 0.001 * RATE)
                b = origin - round(ms2 * 0.001 * RATE)
                echo[:, 0] += gain * stream[a : a + n, i % 2]
                echo[:, 1] += gain * stream[b : b + n, 1 - i % 2]
            x[:, 0] += echo[:, 0] * (self.left + (l - self.left) * u)
            x[:, 1] += echo[:, 1] * (self.right + (r - self.right) * u)
            if not depth:
                self.tail.fill(0)
        self.left, self.right = l, r
        # Filtro FIR con memoria tra blocchi. Il secondo ramo simula le basse della scocca.
        _, wheelbase, volume = signature(car.get("model"))
        buf = np.concatenate((self.memory, x))
        self.memory[:] = buf[-50:]
        if inside or self.inside:
            sums = np.cumsum(buf, axis=0, dtype=np.float64)

            def low(length):
                return (sums[-n:] - sums[-n - length : -length]) / length

            cabin = (
                0.17 * x
                + 0.69 * low(round(10 * volume))
                + 0.31 * low(round(39 * wheelbase))
            )
            cabin = 0.84 * cabin + 0.16 * cabin[:, ::-1]
            amount = self.inside + (float(inside) - self.inside) * u
            x += (cabin - x) * amount[:, None]
        self.inside = float(inside)
        return x


class Check:
    """Banco dinamico su copia. Stessa sequenza di comandi per ogni vettura."""

    def __init__(self, v):
        from motore import Run
        from copy import deepcopy

        self.me = Run(deepcopy(v))
        self.me.v.update(fuel=10, octane=0)
        self.me.susp.seed = None
        self.me.heat = 49
        self.me.throttle = self.me.braking = 0
        self.time = 0
        self.label = "MINIMO A CALDO"

    def step(self, dt):
        t = self.time
        self.label = (
            "MINIMO A CALDO"
            if t < 1
            else "ACCELERAZIONE"
            if t < 5
            else "SCONNESSO"
            if t < 6.5
            else "FRENATA"
        )
        self.me.susp.seed = 71 if 5 <= t < 6.5 else None
        self.me.tick(
            dt,
            0.83 if 1 <= t < 5 else 0.22 if 5 <= t < 6.5 else 0,
            0.79 if t >= 6.5 else 0,
            True,
        )
        self.time += dt
        return self.time >= 9
