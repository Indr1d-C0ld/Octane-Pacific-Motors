"""Verifica listini, montaggi e ciclo di vita delle scorte."""

from copy import deepcopy
import sys, json

sys.argv.append("--foto")
import pacific as p
import magazzino as w
from verifica_modelli import frame
from motore import fresh, configure, migrate, mount, swap, Run
from preparazione import torque_at


def combinations():
    count = {}
    for i in range(60):
        g = fresh(71)
        v = configure(g["car"], i)
        f = w.family(v)
        b = w.initial(g)
        original = deepcopy(v)
        n = 0
        for e in range(3):
            for m in range(9):
                for c in range(4):
                    b.update(e=e, m=m, c=c)
                    crate, total, err = w.quote(g, b)
                    if err:
                        continue
                    assert total > 0 and crate
                    n += 1
                    if f not in count:
                        sample = deepcopy(v)
                        w.install(sample, crate)
                        assert torque_at(sample, 4000) > 0
                        p.banco.show(g, b)
                        for fn in (p.sezione.show, p.sezione.external):
                            fn(sample, p.bench_state)
        count[f] = n
        assert original == v
    assert count == {1: 28, 2: 26, 4: 28, 8: 28}, count
    print("OK 60 profili, configurazioni per famiglia", count)


def road(v):
    a = Run(deepcopy(v))
    for k in range(5000):
        a.tick(1 / 120, 1, False, True)
        if a.x >= 402:
            return round((k + 1) / 120, 3), round(10 - a.v["fuel"], 4)
    raise AssertionError("Traguardo non raggiunto")


def life():
    g = fresh(71)
    g["cash"] = 7000
    source = g["car"]
    before = deepcopy(source)
    spare = configure(fresh(1)["car"], 52)
    spare2 = configure(fresh(2)["car"], 54)
    g["garage"] = [[spare, []], [spare2, []]]
    b = w.initial(g)
    b.update(e=2, m=2)
    copy = deepcopy(g)
    assert w.quote(g, b)[2] and w.buy(g, b) and g == copy
    b.update(e=2, m=3, c=2, source=1)
    w.buy(g, b)
    assert source["damage"] > 0
    assert not mount(g, 1, 2)
    same = deepcopy(g)
    b["source"] = 1
    assert w.quote(g, b)[2] and g == same
    b.update(source=2, m=7, c=3)
    w.buy(g, b)
    assert source["damage"] == same["car"]["damage"] and len(source["crates"]) == 1
    b.update(m=3, c=2)
    w.buy(g, b)
    w.trade(g, 0, 0, "mount")
    assert all(source[k] == v for k, v in before.items()) and not source.get("unit")
    copy = deepcopy(g)
    assert "INCOMPATIBILE" in w.trade(g, 0, 1, "t") and g == copy
    w.trade(g, 0, 0, "r")
    w.trade(g, 0, 0, "t")
    assert not source["crates"] and spare["crates"][0]["damage"] == 0
    g = migrate(json.loads(json.dumps(g)))
    swap(g, 0)
    v = g["car"]
    mass = v["mass"]
    w.trade(g, 0, 0, "mount")
    assert v["mass"] == mass + 83 and v["unit"]["e"] == 2
    assert "VINCOLATO" in w.trade(g, 0, 0, "v")
    assert "VINCOLATO" in w.trade(g, 0, 0, "t")
    w.trade(g, 0, 0, "mount")
    assert v["mass"] == mass
    cash = g["cash"]
    amount = w.prices(g, (18, 0))[0]
    w.trade(g, 0, 0, "v")
    assert g["cash"] == cash + amount and not w.inventory(g)
    w.trade(g, 0, 0, "v")
    assert g["cash"] == cash + amount
    v["wear"] = 37
    mount(g, 2, 2)
    assert v["wear"] == 0
    g["garage"][0][0]["rubber"] = 1
    w.trade(g, 0, 0, "t")
    swap(g, 0)
    w.trade(g, 0, 0, "mount")
    assert g["car"]["wear"] == 37 and g["car"]["rubber"] == 0
    print("OK acquisto, lotto, usura, masse, blocchi, trasferimenti e vendita")


def runs():
    g = fresh(71)
    results = [road(g["car"])]
    for e, m, c in [(0, 2, 0), (1, 1, 1), (2, 3, 2)]:
        g = fresh(71)
        b = w.initial(g)
        b.update(e=e, m=m, c=c)
        w.buy(g, b)
        results.append(road(g["car"]))
    print("402 m / litri, serie, V6, 302 e 429", results)
    assert results[1][0] > results[2][0] > results[3][0]
    assert results[1][1] < results[3][1]


def ui():
    def press(k):
        p.event(getattr(p.pg, "K_" + k))
        frame()

    p.g = fresh(71)
    frame()
    old = deepcopy(p.g)
    for k in ["b", "RIGHT", "DOWN", "RIGHT", "RIGHT", "RETURN", "ESCAPE", "ESCAPE"]:
        press(k)
    assert p.mode == "home" and p.g == old
    for k in ["b", "RETURN", "y", "TAB", "RETURN", "v", "ESCAPE", "ESCAPE"]:
        press(k)
    assert p.mode == "home" and len(w.inventory(p.g)) == 1
    p.g["stock"] = [
        [i, j]
        for i, key in enumerate(p.keys)
        if i not in (5, 6, 13, 14)
        for j in range(len(p.options[i]))
        if j != p.g["car"][key]
    ]
    press("b")
    press("TAB")
    for item in w.inventory(p.g):
        press("DOWN")
    press("ESCAPE")
    print("OK anteprime indicizzate, annullamento e scorte")


if __name__ == "__main__":
    combinations()
    life()
    runs()
    ui()
