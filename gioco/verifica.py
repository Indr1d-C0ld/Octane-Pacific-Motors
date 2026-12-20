from motore import *
import tempfile
import motore
from statistics import mean


def run(g, hill=0, safe=False, early=False):
    r = Race(g, hill)
    for i in range(7600):
        a = r.me
        braking = hill and safe and 382 < a.x < 500 and a.speed > 30
        r.tick(1 / 120, early or r.time >= 0, braking, True)
        if a.done and r.ai.done:
            break
    assert r.me.done and r.ai.done
    return r


if __name__ == "__main__":
    for i in range(1000):
        g = fresh(i)
        name, ai, cars, w, e = day(g)
        assert len(cars) == 3 and min(price(g, v) for v in cars) <= g["cash"]
        assert day(g) == day(json.loads(json.dumps(g)))
        expected = 112 if e == "SALDI" else 150
        assert mount(g, 0, 2) and mount(g, 0, 0)
        assert len(g["stock"]) == 1 and g["cash"] == 950 - expected
    with tempfile.TemporaryDirectory() as d:
        motore.savefile = Path(d) / "save.json"
        save(g)
        assert json.loads(motore.savefile.read_text()) == g
    for i in range(3):
        g = fresh(71)
        g["car"]["axle"] = i
        print(ratios[i], round(run(g).me.done, 3))
    assert run(fresh(71), 1).crash
    assert not run(fresh(71), 1, True).crash
    assert run(fresh(71), early=True).me.done > run(fresh(71)).me.done + 0.9
    for h in [0, 1]:
        races = [run(fresh(i), h, True) for i in range(100)]
        print(
            races[0].length,
            mean(r.me.done for r in races),
            sum(r.me.done < r.ai.done for r in races),
        )
        assert all(not r.crash for r in races)
    print("OK")
    g = fresh(71)
    g["car"].update(intake=2, torque=391, mass=1355, rubber=2, axle=2)
    for h in [0, 0, 1, 1, 1]:
        g["car"].update(rubber=1 if day(g)[3] == "PIOGGIA" else 2, damage=0, wear=0)
        r = run(g, h, True)
        print(r.name, r.finish(g))
    assert g["titles"] == 1 and g["medals"] == [0, 0]
