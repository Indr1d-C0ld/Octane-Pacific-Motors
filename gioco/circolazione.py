"""Attori lungo i trasferimenti. Coordinate in metri lungo la strada."""

from random import Random
from math import sin
from copy import deepcopy
from arte import R, T, C, L
import club, dinamica, prospettiva, usura, pilota
from modelli import configure


def fine(speed):
    return 0 if speed <= 120 else 20 if speed <= 135 else 50 if speed <= 155 else 75


class Traffic:
    def __init__(self, g, q):
        from motore import Run, vehicle

        rng = Random(q.seed * 37 + q.origin)
        self.stop = round(q.length * 0.46)
        self.radar = round(q.length * 0.8) + rng.randrange(-32, 33)
        self.measured = None
        self.ticket = self.paid = 0
        self.notice = 0
        self.bought = 0
        self.enabled = g.get("traffic", True)
        self.cars = []
        self.rival = None
        if not self.enabled:
            return

        def add(v, z, speed, role):
            a = Run(v, q.wet)
            a.x = z
            a.speed = speed
            a.cruise = speed
            a.gear = 1 if speed else 0
            a.braking = False
            a.role = role
            a.touched = False
            a.side = 5.97 if role == "police" else -2.85
            self.cars.append(a)

        for j in range(3 + q.kind):
            v = configure(
                vehicle(rng, rng.randrange(3)),
                rng.choice((0, 2, 7, 10, 14, 19, 23, 26, 34, 41, 46, 53)),
            )
            add(v, 86 + j * 228 + rng.randrange(40), rng.uniform(14, 19), "civil")
        police = configure(vehicle(rng, 1), 10)
        police.update(color=4, livery=1, damage=0, wear=0)
        add(police, self.radar, 0, "police")
        if q.contact:
            i, _, mark = q.contact
            add(deepcopy(club.vehicle_for(g, i)), mark + 38, 21, "rival")
            self.rival = self.cars[-1]
            self.rival.trigger = mark
            self.rival.driver = pilota.Driver(club.stats(i))
            self.rival.cruise = 20 + self.rival.driver.corner * 0.6

    def available(self, q):
        return abs(q.me.x - self.stop) <= 60 and q.me.speed * 3.6 <= 35 and not q.result

    def tick(self, q, old, dt):
        if not self.enabled:
            return
        a = q.me
        if old < self.radar <= a.x and self.measured is None:
            self.measured = round(a.speed * 3.6)
            self.ticket = fine(self.measured)
            self.notice = q.time + 3.2
        for b in self.cars:
            if b.role == "police":
                continue
            if b is self.rival and a.x < b.trigger:
                continue
            before = b.x - old
            # La vettura del Club usa lo stesso gruppo motopropulsore della gara.
            ahead = min(
                (
                    c.x
                    for c in self.cars
                    if c.role != "police"
                    and c.x > b.x
                    and (c is not self.rival or a.x >= c.trigger)
                ),
                default=q.length + 500,
            )
            target = min(b.cruise, max(0, (ahead - b.x - 6) / 1.2))
            b.braking = b.speed > target + 1
            if b is self.rival:
                b.driver.target_speed = target
                b.tick(dt, b.driver.gas(b, dt), b.braking, True, q.kind == 1)
            else:
                b.speed += max(-5 * dt, min(2 * dt, target - b.speed))
                b.x += dt * b.speed
            b.side = -2.95 + 0.24 * sin(0.025 * b.x)
            # Superamento o tamponamento nella corsia di sorpasso.
            if b.touched or a.cool > 0 or abs(a.side - b.side) > 1.77:
                continue
            gap = b.x - a.x
            if not (abs(gap) < 4.4 and abs(gap) < abs(before)):
                continue
            delta = a.speed - b.speed
            mass, other = dinamica.mass(a.v), dinamica.mass(b.v)
            impulse = 1.15 * delta / (1 / mass + 1 / other)
            a.speed = max(0, a.speed - impulse / mass)
            b.speed = max(0, b.speed + impulse / other)
            side = 1 if b.side > a.side else -1
            a.vy -= side * min(3, abs(delta) * 0.15)
            loss = max(1, min(36, round(delta**2 * other / (mass + other) * 0.075)))
            end = "nose" if gap >= 0 else "tail"
            usura.add(a.v, end, loss)
            a.v[end + "_side"] = side
            usura.add(a.v, "alignment", loss // 3)
            usura.add(a.v, "damage", loss // 4)
            a.v["side_hit"] = side
            a.cool = 1
            a.last_hit = "barrel"
            q.hits += 1
            b.touched = True

    def settle(self, g):
        if not self.ticket or self.paid:
            return False
        self.paid = min(g["cash"], self.ticket)
        g["cash"] -= self.paid
        g["tickets"] = [
            [g["day"], self.measured, self.paid],
            *g.get("tickets", [])[:15],
        ]
        self.ticket = 0
        return True

    def objects(self, q):
        yield self.stop, 6.3, "pit"
        for j, a in enumerate(self.cars):
            if a is self.rival and q.me.x < a.trigger:
                continue
            if q.me.x - 1 <= a.x < min(q.length, q.me.x + 168):
                yield a.x, a.side, "car" + str(j)

    def paint(self, q, kind, x, y, sc, t):
        if kind == "pit":
            if sc < 1.6:
                return
            w = max(6, int(sc * 2.9))
            h = int(sc * 3.8)
            R(x - 2, y - h, 4, h, 8)
            R(x - w // 2, y - h, w, w, 1)
            R(x - w // 2 + 1, y - h + 1, w - 2, w - 2, 50)
            if w >= 10:
                T("P", x, y - h + w // 2 - 4, 11, 1, True)
            return
        a = self.cars[int(kind[3:])]
        w = max(5, round(sc * 2.55))
        if not -w < x < 480 + w:
            return
        prospettiva.draw(a, t, a.role == "police" or a.braking, q, q.me, x, y, w)
        if a.role == "police":
            for j in (-1, 1):
                c = 39 if j < 0 else 55
                yy = y - round(0.58 * w)
                xx = x + j * round(0.14 * w)
                C(xx, yy, max(1, w // 14), c)
                if int(t * 6) % 2 == (j > 0):
                    C(xx, yy, max(1, w // 25), 11)
                    L(xx - w // 7, yy, xx + w // 7, yy, c)
                    R(xx - w // 10, y, w // 5, 2, c)
        if a.role == "rival" and w > 16:
            T(
                club.drivers[q.contact[0]]["name"],
                x,
                y - int(w * 0.72) - 10,
                73,
                1,
                True,
            )

    def hud(self, q):
        x = q.me.x
        delta = self.stop - x
        if -60 <= delta <= 210:
            msg = (
                "P / PAD X   SOSTA"
                if self.available(q)
                else "AREA SERVIZIO %d M   MAX 35 KM/H" % max(0, int(delta))
            )
        elif self.enabled and 0 < self.radar - x < 210:
            msg = "PATTUGLIA  %d M   LIMITE 120 KM/H" % int(self.radar - x)
        elif q.time < self.notice:
            msg = "RADAR %d KM/H   -$%d" % (self.measured, self.paid)
        else:
            return
        R(107, 73, 266, 13, 1)
        T(msg, 240, 75, 73, 1, True)
