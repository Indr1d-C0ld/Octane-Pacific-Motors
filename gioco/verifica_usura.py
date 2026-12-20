"""Verifica degli effetti in gara, della conservazione dei pezzi e delle anteprime."""

import sys, json

sys.argv.append("--foto")
import pacific as p
from motore import (
    Run,
    Race,
    fresh,
    fit,
    bill,
    consumables,
    keys,
    mount,
    migrate,
    repair,
    day,
    usura,
)
from copy import deepcopy
from verifica_modelli import frame
from modelli import configure


def brake_test(used, lining=0):
    a = Run(dict(fresh(1)["car"], pads=used, lining=lining))
    a.speed = 57
    a.gear = 3
    minimum = 1
    for _ in range(2400):
        a.tick(1 / 120, False, True)
        minimum = min(minimum, a.fade)
        if not a.speed:
            break
    assert a.speed == 0 and a.v["pads"] > used
    return a.x, minimum


def bench():
    x, fade = brake_test(0)
    y, _ = brake_test(72)
    z, cold = brake_test(0, 2)
    assert x < y and fade < cold and z < x
    print("57 m/s, spazi di frenata simulati", round(x, 1), round(y, 1), round(z, 1))
    base = fresh(16)["car"]
    for kind in ("wall", "barrel", "bump"):
        v = Run(base.copy())
        v.speed = 42
        usura.impact(v, kind, -1, 8)
        assert v.v["shock"] and v.v["alignment"]
        if kind == "barrel":
            assert v.v["nose"] and v.v["leak"]
        if kind == "wall":
            assert v.v["left"] and not v.v["right"] and not v.v["leak"]
        if kind == "bump":
            assert not v.v["left"] and not v.v["nose"]
        repair(v.v, 0)
        assert usura.charge(v.v, 0) == 0
    runs = [Run(dict(base, leak=n)) for n in (0, 90)]
    for a in runs:
        for i in range(2400):
            a.tick(1 / 120, 1, 0, True)
    good, bad = runs
    assert (
        good.x > bad.x and good.v["damage"] < bad.v["damage"] and good.heat < bad.heat
    )
    print("20 s, metri con radiatore integro o danneggiato", int(good.x), int(bad.x))
    for k in (0, 1, 2):
        a = Run(dict(base, disc=k))
        a.shift(1)
        if k:
            assert a.lock < prev
        prev = a.lock
    g = fresh(1)
    Race(g, 0).finish(g)
    assert bill(g, 6, 0) == 0


def stock():
    for i, k in consumables.items():
        g = fresh(4)
        g["car"][k] = 43.5
        assert mount(g, i, 1) and g["car"][k] == 0
        g["car"][k] = 16.4
        g = migrate(json.loads(json.dumps(g)))
        assert mount(g, i, 0) and g["car"][k] == 43.5
        assert mount(g, i, 1) and g["car"][k] == 16.4


def visual():
    p.event(ord("2"))
    p.event(ord("d"))
    old = deepcopy(p.g)
    for i in range(len(p.options[6])):
        frame()
        p.event(p.pg.K_RETURN)
        p.event(p.pg.K_DOWN)
    assert p.g == old
    p.event(p.pg.K_ESCAPE)
    p.event(p.pg.K_ESCAPE)
    p.event(ord("k"))
    for i in range(18):
        for j in range(len(p.options[p.part])):
            p.event(p.pg.K_RIGHT)
            frame()
        p.event(p.pg.K_DOWN)
    assert p.g == old
    p.event(p.pg.K_ESCAPE)
    for n in range(60):
        v = configure(p.g["car"], n)
        v.update(nose=95, leak=70, left=54, right=38, side_hit=1, scoop=2)
        frame()
        p.event(ord("d"))
        frame()
        p.event(p.pg.K_ESCAPE)
    p.event(ord("d"))
    quote = bill(p.g, 6, 0)
    p.g["cash"] = quote - 1
    p.event(p.pg.K_RETURN)
    assert bill(p.g, 6, 0) == quote
    p.g["cash"] = quote
    p.event(p.pg.K_RETURN)
    assert not bill(p.g, 6, 0) and not p.g["cash"]
    print("OK diagnosi, preventivi, ricambi e 60 profili incidentati")


if __name__ == "__main__":
    bench()
    stock()
    visual()
