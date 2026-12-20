"""Esercita il percorso reale da tastiera, dalla prima auto a 60 posti."""

from verifica_modelli import p, frame, deepcopy, pg
import comandi, parco, rimessa, usura, json, random
from motore import fresh, configure, migrate, purchase, day, Race, vehicle
from viaggio import Trip


def key(*names):
    for name in names:
        p.event(comandi.key(name))
        frame()


def fleet(size):
    g = fresh(71)
    g["cash"] = 7000
    g["bays"] = max(4, 4 * ((size + 3) // 4))
    rng = random.Random(921)
    ids = [46, 37, 52, 48, 50, 53, 32, 55, 49, 22, 4]
    ids += [i for i in range(60) if i not in ids + [29]]
    for n, i in enumerate(ids[: size - 1]):
        v = configure(vehicle(rng, n % 3), i)
        v.update(
            color=[3, 1, 2, 4, 0][n % 5],
            damage=0,
            wear=n % 36,
            favorite=n % 5 == 1,
            received=[n + 1, "USATO"],
        )
        if n == 0:
            v.update(cam=2, pipes=2, side_hit=1, right=37, pads=43)
        g["garage"].append([v, [[0, 1], [10, 1], [2, 2]]])
    g["day"] = size + 1
    return migrate(g)


def run():
    p.mode = "home"
    p.g = fresh(71)
    before = deepcopy(p.g)
    key("g", "v")
    assert p.mode == "boxes" and p.choice == -1
    key(
        "F3", "F4", "ESCAPE", "e", "ESCAPE", "d", "a", "ESCAPE", "t", "ESCAPE", "ESCAPE"
    )
    assert before == p.g and p.mode == "home"
    p.g = fleet(4)
    before = deepcopy(p.g)
    key("g", "u", "ESCAPE", "v", "ESCAPE", "t")
    assert p.race.me.v["serial"] == p.g["garage"][0][0]["serial"]
    for _ in range(540):
        p.step(1 / 120, p.race.time >= 0, 0)
    key("ESCAPE", "b", "RIGHT", "F3")
    assert [v["serial"] for v in p.comparison["cars"]] == [
        pair[0]["serial"] for pair in p.g["garage"][:2]
    ]
    key("ESCAPE", "LEFT", "d", "RETURN")
    assert p.mode == "service" and "Y" in comandi.shortcuts(p)
    key("ESCAPE")
    assert p.g == before
    cost = usura.charge(p.g["garage"][0][0], 0)
    key("RETURN", "y", "ESCAPE")
    assert p.g["cash"] == before["cash"] - cost and p.g["car"] == before["car"]
    assert usura.charge(p.g["garage"][0][0], 0) == 0
    key("x", "o", "g", "RETURN", "RETURN")
    assert (
        p.mode == "home"
        and p.g["car"]["favorite"]
        and p.g["stock"] == before["garage"][0][1]
    )
    assert p.g["car"]["service"][0][2] == cost
    assert parco.full(p.g)
    cash = p.g["cash"]
    key("g", "u", "y")
    assert p.g["cash"] == cash - 100 and parco.capacity(p.g) == 8
    assert purchase(p.g, day(p.g)[2][0], False)
    assert p.g["car"]["received"][1] == "USATO"
    g = fleet(60)
    p.g = g
    p.mode = "home"
    assert not purchase(g, day(g)[2][0], False)
    key("g")
    before = deepcopy(g)
    found = set()
    for _ in range(60):
        found.add(p.choice)
        for tab in range(7):
            p.collection.update(tab=tab)
            frame()
        key("RIGHT")
    assert len(found) == 60 and before == g
    key("g")
    for _ in range(5):
        key("TAB", "o")
    assert g == before
    g = fleet(1)
    g["cash"] = 0
    assert parco.expand(g) == "CREDITO INSUFFICIENTE" and parco.capacity(g) == 4
    r = Race(g, 0)
    r.me.done, r.ai.done, r.me.x = 12.4, 15, 402
    r.finish(g)
    r.finish(g)
    trip = Trip(g, 0, 0, False)
    trip.result = "ARRIVO"
    trip.me.x = trip.length
    trip.time = 44
    trip.settle(g)
    trip.settle(g)
    book = g["car"]["roadbook"]
    assert book["events"] == 2 and book["metres"] == 1602
    assert migrate(json.loads(json.dumps(g))) == g
    print(
        "OK rimessa 60 vetture, 420 schede, conferme, scorte, diario, confronto e prova isolata"
    )


if __name__ == "__main__":
    run()
