"""Verifiche di officina, recupero, contratti, salvataggi e rotazione."""

import sys

sys.argv.append("--foto")
import pacific as p
from copy import deepcopy
from motore import fresh, day, keys, migrate, salvage, torque_at, Race, task
from modelli import offer_models
from verifica_modelli import frame
from pygame import K_ESCAPE, K_RETURN

for seed in range(50):
    offers = [offer_models(seed, d) for d in range(1, 151)]
    assert all(len(set(o)) == 3 for o in offers)
    assert len(set(sum(offers, [])[:58])) == 58
    assert offers[0][0] >= 48
for i in range(6):
    g = fresh(i)
    g["car"].update(box=2)
    r = Race(g, 0)
    r.me.done, r.ai.done = 14, 15
    cash = g["cash"]
    r.finish(g)
    assert r.bonus == 100 and g["cash"] == cash + r.reward + 100
    g = fresh(i)
    r = Race(g, 0)
    r.finish(g)
    assert not r.bonus
for k in keys[10:]:
    del p.g["car"][k]
migrate(p.g)
p.event(ord("n"))
before = deepcopy(p.g)
for i in range(60):
    p.select(i)
    original = deepcopy(p.demo_car)
    for k in (1, 2, 3, 0):
        p.event(ord("t"))
        frame()
        assert p.demo_car["preset"] == k
        if k == 2:
            p.event(K_RETURN)
            assert p.race.me.v["cam"] == 2
            frame()
            p.event(K_ESCAPE)
    assert all(p.demo_car[n] == value for n, value in original.items())
assert before == p.g
p.event(K_ESCAPE)
p.event(ord("k"))
i, j, price = salvage(p.g)
cash = p.g["cash"]
p.event(ord("u"))
frame()
assert p.g["cash"] == cash - price and [i, j] in p.g["stock"] and not salvage(p.g)
p.event(K_RETURN)
frame()
assert p.g["car"][keys[i]] == j and p.g["cash"] == cash - price
v = fresh(71)["car"]
tuned = dict(v, cam=2)
assert torque_at(v, 2000) > torque_at(tuned, 2000) and torque_at(v, 5400) < torque_at(
    tuned, 5400
)
print("OK 240 assetti, 7500 terne, 6 bonus, recupero, migrazione, curva")
