"""Verifica banco, conferma, usura e risposta delle 60 auto."""

from verifica_modelli import p, frame, pg, deepcopy
from verifica_rapporti import press
from sospensioni import stock, spec, limits, Chassis
import assetto, comandi, json


def test():
    g = p.g
    v = g["car"]
    before = deepcopy(g)
    press("o x")
    assert comandi.shortcuts(p)["LB"][0] == "f"
    a = frame()
    p.ride["elapsed"] = 0.65
    assert a != frame()
    press("RETURN")
    assert comandi.shortcuts(p)["Y"][0] == "y"
    press("ESCAPE ESCAPE")
    assert g == before
    g["cash"] = 94
    press("o x RETURN y")
    assert g["cash"] == 94 and v == before["car"]
    g["cash"] = 95
    v["shock"] = 40
    press("RETURN y x RETURN y ESCAPE")
    assert g["cash"] == 0 and v["shock"] == 40
    assert spec(json.loads(json.dumps(v))) == [15, 22, 38, 14, 30, 20]
    assert p.mount(g, 3, v["low"]) and spec(v)[:3] == stock(v)[:3]
    assert p.mount(g, 14, v["damping"]) and spec(v)[3:5] == stock(v)[3:5]
    press("l")
    before = deepcopy(g)
    for i in range(60):
        p.select(i)
        for k in (0, 1):
            car = dict(
                p.demo_car, suspension=[limit[k] for limit in limits], shock=k * 100
            )
            for track in range(3):
                frames, peak, stop, roll = assetto.run(car, track, 180)
                assert all(abs(z) < 180 for f in frames for z in f[1])
                assert 0 <= roll < 18
                assert abs(stop - max(0, max(peak) + spec(car)[0] - 82)) < 1e-8
                if track == 0:
                    assert frames[73][0][0] > 0 and frames[73][0][1] == 0
                    assert (stop > 0) == bool(k)
    press("o x x x RETURN y ESCAPE")
    assert g == before and spec(p.demo_car)[5] == 80
    low = Chassis(dict(v, suspension=[0, 30, 26, 22, 22, 0]))
    high = Chassis(dict(v, suspension=[0, 30, 26, 22, 22, 100]))
    for chassis in (low, high):
        for j in range(120):
            chassis.step(1 / 120, [0, 0], -8, 1, 0)
        assert chassis.z[0] < 0 < chassis.z[1]
    assert low.roll > high.roll
    print("OK assetto, 360 prove, conferme, pad e collezione")


if __name__ == "__main__":
    test()
