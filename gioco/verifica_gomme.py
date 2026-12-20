"""Verifica banco, confronto sul bagnato, usura dei treni e rientro nel garage."""

from verifica_modelli import frame, p, pg, deepcopy
import pneumatici as tyre, magazzino as store, gommista as shop, comandi, json


def press(seq):
    for k in seq.split():
        p.event(getattr(pg, "K_" + k))


def test():
    g = p.g
    v = g["car"]
    before = deepcopy(g)
    press("w")
    assert p.mode == "tyres" and comandi.shortcuts(p)["X"][0] == "TAB"
    images = set()
    for _ in range(3):
        images.add(frame())
        press("RIGHT")
    assert len(images) == 3
    press("RIGHT DOWN LEFT DOWN LEFT DOWN RIGHT RETURN")
    assert comandi.shortcuts(p)["Y"][0] == "y"
    press("ESCAPE ESCAPE")
    assert g == before
    cash = g["cash"]
    g["cash"] = 0
    press("w RIGHT RETURN y")
    assert v == before["car"] and not p.tyre_state["confirm"]
    g["cash"] = cash
    price = p.bill(g, 2, 1)
    press("DOWN LEFT DOWN LEFT LEFT RETURN y ESCAPE")
    assert g["cash"] == cash - price and tyre.pressures(v) == (20, 19)
    assert v["rubber"] == 1 and [2, 0] in g["stock"]
    assert p.mount(g, 13, 0) and tyre.pressures(v) == (21, 21)
    v.update(wear=31, bias=-15)
    press("w UP RIGHT RETURN y ESCAPE")
    assert tyre.wear(v) == (46, 16) and g["cash"] == cash - price - 12
    assert p.mount(g, 2, 0)
    spare = p.fresh(192)["car"]
    g["garage"] = [[spare, []]]
    item = store.inventory(g).index((2, 1))
    store.trade(g, item, 0, "t")
    p.swap(g, 0)
    assert p.mount(g, 2, 1)
    assert tyre.wear(spare) == (46, 16)
    state = json.loads(json.dumps(g))
    p.migrate(state)
    assert tyre.wear(state["car"]) == (46, 16)
    assert p.mount(g, 6, 2) and tyre.wear(spare) == (0, 0)
    snap = deepcopy(g)
    press("l w RIGHT DOWN LEFT RETURN y ESCAPE")
    assert p.mode == "gallery" and g == snap
    press("ESCAPE")
    for wet in (False, True):
        times = [
            shop.simulate(dict(spare, rubber=i, torque=395, intake=2), wet)[:2]
            for i in range(3)
        ]
        best = 1 if wet else 2
        for n in (0, 1):
            assert times[best][n] < times[0][n]
        print(
            "Bagnato" if wet else "Asciutto",
            [(round(t, 2), round(d, 2)) for t, d in times],
        )
    run = p.Run(dict(spare, torque=500, intake=2))
    for _ in range(360):
        run.tick(1 / 120, 1, 0, True)
    f, r = tyre.wear(run.v)
    assert r > f and run.tr > run.tf and run.pr > run.pf and run.slip_angle
    run = p.Run(dict(spare))
    run.speed = 32
    for _ in range(120):
        run.tick(1 / 120, 0, 1, True)
    f, r = tyre.wear(run.v)
    assert f > r and run.tf > run.tr
    print("OK gomme, pressioni, inversione, trasferimento, prova isolata, temperature")


if __name__ == "__main__":
    test()
