"""Profili del parco di gioco. Le versioni di serie sono interpretazioni sonore."""

from modelli import family, models
from functools import lru_cache
import math
import numpy as np

RATE = 44100


def sat(x):
    return min(1.0, max(0.0, x))


# Minimo, colore dello scarico, risonanza relativa, presenza dei bilancieri.
BANKS = {
    1: ("idle", "headers", 1.00, 0.84),
    2: ("ford", "exhaust", 1.06, 1.08),
    4: ("windsor", "charger", 0.94, 0.97),
    8: ("headers", "idle", 1.11, 1.17),
}
SIX = {0, 1, 2, 16, 20, 22, 23, 27}
BIG = {25, 32, 39, 41, 42, 45, 46, 47, 49, 51, 52, 53, 54, 55, 56, 59}


# Accordatura artistica dello scarico per modello, nello stesso ordine del catalogo.
# La voce montata resta determinante per il numero di scoppi e il regime.
PIPES = (
    0.91,
    1.10,
    0.96,
    1.13,
    1.05,
    1.18,
    0.92,
    1.22,
    1.06,
    0.94,
    1.15,
    0.88,
    1.04,
    0.97,
    0.86,
    0.93,
    0.95,
    0.89,
    0.97,
    1.01,
    0.84,
    1.08,
    1.03,
    1.10,
    1.02,
    1.24,
    0.98,
    1.14,
    0.90,
    1.09,
    0.99,
    1.07,
    1.19,
    0.85,
    1.01,
    0.92,
    1.16,
    1.12,
    1.21,
    0.96,
    1.08,
    0.94,
    0.89,
    0.93,
    1.02,
    0.82,
    1.04,
    1.22,
    1.01,
    0.87,
    1.17,
    1.12,
    1.15,
    0.95,
    1.05,
    0.99,
    0.94,
    1.16,
    1.10,
    0.91,
)


@lru_cache(maxsize=60)
def signature(i):
    if i is None:
        return 1.0, 1.0, 1.0
    m = models[i]
    length = m["w"]
    front, rear = m["wheels"]
    # Rapporti stilizzati in pixel, non misure in metri.
    return PIPES[i], (rear - front) / 150, (m["h"] / 60) * (length / 250)


def profile(v):
    model = v.get("model")
    f = family(v) if model is not None else 1
    u = v.get("unit") or {}
    block = u.get("e", 0 if model in SIX else 2 if model in BIG else 1)
    manifold = u.get("m", (0, 1, 8)[v.get("intake", 0)])
    return f, block, manifold, u.get("c", int(manifold != 0))


def starter(v):
    f, b, _, _ = profile(v)
    return "starter6" if b == 0 else "starter8" if f == 4 or b == 2 else "starter"


def pull(seconds):
    """Stesso ciclo per entrambi i lati del confronto sul banco."""
    t = seconds
    if t < 1.6:
        return 950, 0
    if t < 4.8:
        x = (t - 1.6) / 3.2
        return 950 + 4950 * x, min(1, 0.34 + x * 1.6)
    return 950 + 4950 * math.exp(-(t - 4.8) * 1.48), 0


class Voice:
    def __init__(self):
        self.phase = self.rev = self.level = self.gas = self.cool = 0.0
        self.pan = 0
        self.pulses = 4
        self.start = 0

    def render(self, mixer, targets, out, u, who, v, rev, gas, level, pan, pitch, run):

        n = len(u)
        if not rev or v.get("fuel", 1) <= 0:
            self.gas = 0
            self.start = 0
            if not self.level:
                return
            rev = self.rev
            level = 0
        f, b, m, c = profile(v)
        idle, colour, ratio, tick = BANKS[f]
        exhaust, base, body = signature(v.get("model"))
        ratio *= exhaust**0.55
        tick *= base
        pipes = v.get("pipes", 0)
        cam = v.get("cam", 0)
        wear = sat(
            (v.get("damage", 0) + (max(0, run.heat - 42) * 0.45 if run else 0) - 18)
            / 72
        )
        if self.start:
            level *= sat(1 - self.start / 0.54)
            self.start = max(0, self.start - n / RATE)
        # Il rilascio del pedale è distinto dal taglio di coppia durante l'innesto.
        self.cool = max(0, self.cool - n / RATE)
        if self.gas > 0.52 and gas < 0.14 and rev > 2900 and not self.cool and level:
            mixer.hit("lift", (0.22 + 0.12 * pipes + 0.12 * (m == 8)) * level, pan)
            if rev > 4200 and (cam == 2 or pipes == 2 or wear > 0.5):
                mixer.hit("pop", level * (0.42 + 0.32 * wear), pan)
            self.cool = 0.72
        self.gas = gas
        load = sat(gas) * (0.18 if run and run.lock else 1)
        level *= (0.55 + 0.45 * load + 0.054 * pipes) * (
            0.89 + 0.18 * sat(v.get("torque", 340) / 550)
        )
        low = sat((1930 - rev) / 890)
        high = sat((rev - 2670 - cam * 135) / 1490)
        mid = (1 - low) * (1 - high)
        speed = sat((rev - 850) / 5000)

        def loop(name, mix, base, spread=0):
            if mix * level:
                targets[who, name] = (
                    min(1.86, max(0.54, rev / base)) * pitch,
                    mix * level,
                    pan + spread,
                )

        if b == 0:
            loop("idle6", low, 905)
            loop("six", mid * 0.7, 2110)
            loop("prv", high + 0.42 * mid, 3920)
        else:
            loop(idle, low * (0.96 if b == 1 else 0.8), 945 / ratio)
            loop("pull", mid * (1 if b == 1 else 0.75), 2140 / ratio)
            loop("big", high + (0.35 * mid if b == 2 else 0), 4020 / ratio)
        loop(
            colour, (0.15 + 0.09 * b + 0.06 * cam + 0.095 * pipes) * body, 2600 / ratio
        )
        if colour != "exhaust":
            loop(
                "exhaust",
                (0.13 + 0.09 * pipes + 0.08 * b) * (1 - 0.45 * speed),
                2250,
                -0.12 if not who else 0,
            )
        if pipes == 2 and idle != "headers" and colour != "headers":
            loop("headers", 0.22 + 0.24 * load, 2700, 0.24 if not who else 0)
        feed = (0.20, 0.29, 0.36, 0.41, 0.45, 0.51, 0.56, 0.34, 0.44)[m]
        loop(
            "intake",
            (0.045 + load * (feed + 0.042 * c)) * (0.48 + 0.65 * speed),
            2830,
            0.10 if not who else 0,
        )
        loop("valves", tick * (0.09 + 0.047 * cam + 0.24 * wear), 2470)
        loop("worn", wear * 0.78, 2900)
        if m == 8:
            loop("blower", (0.12 + 0.46 * load) * (0.25 + 0.75 * speed), 3970)
        # Integrale dei giri per campione. Quattro tempi, tre o quattro scoppi/giro.
        hz = rev * pitch
        prev = self.rev or hz
        phase = self.phase + np.cumsum(prev + (hz - prev) * u) * (
            math.tau / (60 * RATE)
        )
        self.phase = phase[-1] % (math.tau * 2)
        self.rev = hz
        self.pulses = 3 if b == 0 else 4
        cycle = phase * self.pulses
        tone = (0.042 + 0.012 * b) * np.sin(cycle) + 0.023 * np.sin(phase * 2)
        tone += 0.028 * np.sin(cycle * 2) * exhaust / base
        tone *= 1 + (0.05 + 0.09 * cam + 0.2 * wear) * np.sin(phase * 0.5)
        if m == 8:
            tone += 0.032 * (0.32 + 0.68 * load) * np.sin(phase * 13)
        tone *= self.level + (level - self.level) * u
        stereo = self.pan + (pan - self.pan) * u
        out[:, 0] += tone * (1 - stereo * 0.53)
        out[:, 1] += tone * (1 + stereo * 0.53)
        self.pan, self.level = pan, level
