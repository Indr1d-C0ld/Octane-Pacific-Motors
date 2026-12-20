"""Simula la guida senza modificare il salvataggio del giocatore."""

import sys
from copy import deepcopy

sys.argv.append("--foto")
import pacific as p
import viaggio as v


def key(k):
    p.event(getattr(p.pg, "K_" + k))
    p.draw()
    assert p.s.get_bitsize() == 8 and len(p.s.get_palette()) == 256


g = deepcopy(p.g)
car = g["car"]
del car["fuel"], car["octane"]
p.migrate(g)
assert car["fuel"] == 10 and car["octane"] == 0
before = g["cash"]
v.refill(g, 1, 1)
assert car["octane"] == 1 / 3 and car["fuel"] == 15 and g["cash"] < before
v.refill(g, 0, 2)
assert car["fuel"] == 16 and car["octane"] == 5 / 16
before = deepcopy(g)
v.refill(g, 1, 2)
assert g == before
car["fuel"] = 9
g["cash"] = 0
before = deepcopy(g)
v.refill(g, 1, 1)
assert g == before
for i in range(6):
    g = deepcopy(p.g)
    q = v.Trip(g, i % 2, i // 2, bool(i % 2))
    other = v.Trip(deepcopy(g), q.target, q.kind, q.wet)
    assert abs(q.road(100) + other.road(q.length - 100)) < 1e-8
    assert [(q.length - x, -y) for x, y in reversed(q.hazards)] == other.hazards
    a = q.me
    q.tick(1 / 120, False, False, True, 0)
    assert a.v["fuel"] == q.initial
    for n in range(20000):
        target = q.limit / 3.6 - 1 if any(0 < z - a.x < 145 for z in q.gates) else 32
        q.tick(1 / 120, a.speed < target, a.speed > target + 0.5, True, 0)
        if q.result:
            break
    assert q.result == "ARRIVO" and 0 < a.v["fuel"] < q.initial
    if q.kind == 2:
        assert len(q.readings) == 2 and q.qualifies()
        q.readings[0] = q.limit + 1
        assert not q.qualifies()
        q.readings[0] = q.limit
    cash = g["cash"]
    q.settle(g)
    q.settle(g)
    assert g["venue"] == q.target and g["cash"] == cash + (
        q.fee if q.qualifies() else 0
    )
    if q.qualifies():
        assert v.offer(g, q.kind)[1] == 0
        g["day"] += 1
        assert v.offer(g, q.kind)[1] > 0
    print(v.names[q.kind], q.origin, round(q.time, 2), q.hits, q.readings, q.earned)

p.draw()
before = deepcopy(p.g)
for k in ["r", "c", "RIGHT", "RETURN", "c", "g", "RETURN"]:
    key(k)
assert p.driver == 22 and p.mode == "trip" and p.g == before
for _ in range(120):
    p.step(1 / 120, True, False)
key("ESCAPE")
after = deepcopy(p.g)
p.step(1 / 120, True, False)
key("r")
assert p.mode == "itinerary" and p.g == after and p.g["car"]["fuel"] < 10
p.g["car"]["fuel"] = 0
key("SPACE")
assert p.mode == "pump"
key("RETURN")
key("ESCAPE")
key("RETURN")
p.g["car"]["fuel"] = 1e-8
p.step(1 / 120, True, False)
assert p.trip.result == "RISERVA ESAURITA" and p.driver == 22
print("OK costa, bonus, ritiro, serbatoio")
