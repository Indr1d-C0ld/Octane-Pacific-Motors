"""Due assi equivalenti. Quote e corsa in mm, tempi in secondi."""

import dinamica
from math import sin, pi, ceil

limits = [(0, 45, 5), (16, 54, 2), (16, 54, 2), (10, 40, 2), (10, 40, 2), (0, 100, 5)]
profiles = [
    ("TURISMO", [5, 26, 22, 20, 18, 30]),
    ("SCATTO", [15, 22, 38, 14, 30, 20]),
    ("VALICO", [30, 42, 38, 32, 28, 80]),
    ("SCONNESSO", [0, 24, 20, 26, 22, 15]),
]


def stock(v):
    c = [22, 16, 32][v["damping"]]
    return [30 * v["low"], 30, 26, c, c, 40]


def spec(v):
    return v.get("suspension") or stock(v)


def used(v, rng):
    if rng.randrange(4) == 0:
        v["suspension"] = list(rng.choice(profiles)[1])
        i = rng.randrange(1, 5)
        v["suspension"][i] += rng.choice((-2, 2))


def refit(v, i, j):
    if i in (3, 14) and v.get("suspension"):
        setup = list(spec(v))
        if i == 3:
            setup[:3] = [30 * j, 30, 26]
        else:
            setup[3:5] = [[22, 16, 32][j]] * 2
        v["suspension"] = setup


def bump(x):
    return 68 * sin(pi * x / 3.6) ** 2 if 0 < x < 3.6 else 0.0


class Chassis:
    def __init__(self, v):
        self.drop, f, r, df, dr, self.bar = spec(v)
        self.k = (f, r)
        self.c = (df * 100, dr * 100)
        m = dinamica.mass(v)
        self.mass = (m * 0.265, m * 0.235)
        self.roll_scale = 1400 / m
        self.z = [0.0, 0.0]
        self.vel = [0.0, 0.0]
        self.road = [0.0, 0.0]
        self.stroke = [0.0, 0.0]
        self.roll = self.rate = self.stop = 0.0
        self.contact = 1.0
        self.seed = None
        self.hill = False

    def surface(self, x):
        if self.seed is None:
            return 0.0
        phase = self.seed % 97
        waves = (
            4 * sin(x * 0.32 + phase)
            + 2 * sin(x * 1.25)
            + 3 * sin(x * 0.73 + phase * 0.6)
        )
        return min(1, max(0, x / 15)) * waves + (bump(x - 498.2) if self.hill else 0)

    def advance(self, v, dt, x, accel, turn):
        self.step(dt, (self.surface(x), self.surface(x - 2.7)), accel, turn, v["shock"])

    def step(self, dt, road, accel, turn, wear):
        if dt <= 0:
            return
        n = ceil(dt * 120)
        h = dt / n
        worst = self.stop = 0.0
        for i in (0, 1):
            u = (road[i] - self.road[i]) / dt
            m = self.mass[i]
            c = self.c[i] * (1 - 0.007 * wear)
            for _ in range(n):
                self.road[i] += u * h
                stroke = self.stroke[i] = self.road[i] - self.z[i]
                stop = max(0, stroke + self.drop - 82)
                force = self.k[i] * stroke + c * (u - self.vel[i]) * 0.001 + stop * 135
                self.vel[i] += h * (force * 1000 / m + (350 if not i else -350) * accel)
                self.z[i] += h * self.vel[i]
                self.stop = max(self.stop, stop)
                worst = max(worst, abs(force) / (m * 9.81))
        for _ in range(n):
            self.rate += h * (
                turn * 380
                - (sum(self.k) + self.bar) * self.roll * self.roll_scale
                - self.rate
                * sum(self.c)
                * 0.0025
                * (1 - 0.007 * wear)
                * self.roll_scale
            )
            self.roll += h * self.rate
        self.contact = max(0.76, 1 - 0.13 * max(0, worst - 0.25) - 0.004 * self.stop)

    def corner(self, wet):
        return self.contact * (
            1
            + self.drop / 600
            + (self.bar - 40) * (0.0005 if not wet else -0.0006)
            - max(0, abs(self.roll) - 4) * 0.009
        )

    def severity(self):
        return (
            0.72
            + self.drop * 0.007
            + sum(self.k) * 0.002
            + sum(self.c) * 0.000038
            + self.stop * 0.012
        )
