import dinamica

"""Tracciato continuo. Coordinate in metri, velocità in m/s."""

from math import sin, cos, pi, atan2, exp
import random, usura


class Passo:
    length = 1350

    def __init__(self, seed):
        rng = random.Random(seed)
        self.code = seed % 1000
        self.waves = [
            (rng.uniform(13, 22), rng.uniform(56, 76), rng.uniform(0, 6)),
            (rng.uniform(3, 6), rng.uniform(27, 39), rng.uniform(0, 6)),
        ]
        count = rng.randint(3, 6)
        self.hazards = [
            (
                rng.randint(170, 230) + i * (1040 // (count - 1)),
                rng.choice([-2.4, 0, 2.4]),
            )
            for i in range(count)
        ]

    def road(self, x):
        return sum(a * sin(x / b + p) for a, b, p in self.waves)

    def heading(self, x):
        return sum(a / b * cos(x / b + p) for a, b, p in self.waves)

    def bend(self, x):
        return -sum(a / (b * b) * sin(x / b + p) for a, b, p in self.waves)

    def line(self, a, dt, old, steer, assist, ai):
        v = a.v
        grip = dinamica.lateral(a) * a.lateral_reserve
        demand = self.bend(a.x) * a.speed**2
        if ai or assist:
            target = -1.85 if ai else 1.85
            for x, y in self.hazards:
                if -7 < x - a.x < 65 and abs(y - target) < 1.6:
                    target = -target
            accel = demand + (target - a.side) * 4 - a.vy * 3 + steer * 6
        else:
            accel = steer * 12 - a.vy * 1.85
        accel += v.get("drift", 0) * v["alignment"] * 0.026
        accel += a.pull
        usura.pneumatici.cornering(a, dt, demand)
        maximum = 9.81 * grip
        a.vy += (max(-maximum, min(maximum, accel)) - demand) * dt
        a.vy = max(-a.speed * 0.33, min(a.speed * 0.33, a.vy))
        a.side += a.vy * dt
        a.turn = max(-maximum, min(maximum, accel)) / 12
        # Orientamento rispetto alla tangente stradale. Il ritardo è in secondi,
        # indipendente dal numero di fotogrammi mostrati.
        steering = max(-1, min(1, accel / 11))
        a.steer_angle += (steering * 0.38 - a.steer_angle) * (1 - exp(-dt * 13))
        target_yaw = atan2(a.vy, max(4, a.speed)) + 0.29 * a.turn * min(1, a.speed / 12)
        a.yaw += (max(-0.56, min(0.56, target_yaw)) - a.yaw) * (1 - exp(-dt * 9))
        if abs(a.side) > 4.15:
            a.speed *= 1 - 0.56 * dt
        impact = abs(a.side) > 5.15
        lateral = a.vy
        kind = "wall"
        side = 1 if a.side > 0 else -1
        if impact:
            a.side = 4.8 if a.side > 0 else -4.8
            a.vy *= -0.35
        for x, y in self.hazards:
            if old < x <= a.x and abs(a.side - y) < 1.22:
                impact = True
                kind = "barrel"
                side = 1 if y >= a.side else -1
        if impact and a.cool <= 0 and a.speed > 3:
            usura.impact(a, kind, side, lateral)
            a.speed *= 0.65
        a.cool = max(0, a.cool - dt)
