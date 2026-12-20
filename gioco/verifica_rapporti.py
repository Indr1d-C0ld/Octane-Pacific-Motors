"""Verifica rapporti, scenari di acquisto e persistenza delle tarature."""

from verifica_modelli import frame, p, pg, deepcopy
import trasmissione as bench, rapporti as rp, comandi, magazzino as store, json


def press(keys):
    for k in keys.split():
        p.event(getattr(pg, "K_" + k))


def test():
    g = p.g
    v = g["car"]
    before = deepcopy(g)
    press("i x DOWN RIGHT")
    frame()
    assert comandi.shortcuts(p)["Y"][0] == "TAB"
    assert bench.quote(g, v, p.transmission) == (0, 60, 54)
    press("RETURN")
    assert comandi.shortcuts(p)["Y"][0] == "y"
    press("ESCAPE ESCAPE")
    assert g == before
    g["cash"] = 113
    press("i x DOWN RIGHT RETURN y")
    assert g["cash"] == 113 and v == before["car"] and not p.transmission["confirm"]
    g["cash"] = 950
    press("RETURN y ESCAPE")
    assert g["cash"] == 836 and v["axle"] == 1 and rp.setup(v) == (rp.historic, 4500)
    assert p.Run(v).gears == rp.historic
    press("i TAB RETURN y ESCAPE")
    assert rp.setup(v) == (rp.gears[0], 5350) and g["cash"] == 836
    press("i LEFT DOWN DOWN RIGHT DOWN RIGHT RETURN y ESCAPE")
    spec = rp.setup(v)
    assert v["box"] == 5 and spec[1] == 5450
    assert p.mount(g, 7, 0)
    other = p.configure(p.fresh(17)["car"], 0)
    assert store.family(other) != store.family(v)
    g["garage"] = [[other, []]]
    store.trade(g, store.inventory(g).index((7, 5)), 0, "t")
    assert "5" not in v["gear_sets"]
    p.swap(g, 0)
    assert p.mount(g, 7, 5)
    restored = json.loads(json.dumps(g))
    p.migrate(restored)
    assert rp.setup(restored["car"]) == spec
    snap = deepcopy(g)
    press("l i x RETURN y ESCAPE RETURN")
    assert p.practice and p.race.me.gears == rp.historic
    press("ESCAPE ESCAPE")
    assert g == snap
    for model in range(60):
        p.select(model)
        v = p.demo_car
        for j, train in enumerate(rp.gears):
            assert rp.price(v, 7, j) > 0
            w = dict(v, box=j)
            a = p.Run(w)
            for n in range(len(train)):
                a.lock = 0
                a.shift(1)
                a.tick(1 / 120, 0.5, 0)
                for d in (-1, 1):
                    values = list(train)
                    for _ in range(35):
                        rp.adjust(values, n, d)
                    assert all(t >= 1.08 * u for t, u in zip(values, values[1:]))
    for box in range(6):
        w = dict(p.fresh(71)["car"], box=box)
        stats, trace = bench.run(w, False)
        assert stats[0] and stats[1] > 0 and stats[2] > 0
        assert all(y[0] >= x[0] for x, y in zip(trace, trace[1:]))
        p.demo_car = w
        p.mode = "gallery"
        press("i")
        assert frame()
        press("ESCAPE e")
        frame()
        press("ESCAPE")
    print(
        "OK 360 montaggi, limiti dei rapporti, preventivi, trasferimento universale, prova libera"
    )


if __name__ == "__main__":
    test()
