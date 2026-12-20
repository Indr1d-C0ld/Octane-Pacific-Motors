"""Verifica della perizia e della continuità del passaporto dopo un cambio di proprietario."""

from verifica_modelli import p, frame, deepcopy, pg
from verifica_posta import season
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import motore, passaporto as docs, usura, comandi, posta, json, club


def key(*args):
    for name in args:
        p.event(comandi.key(name))
        frame()


def stop(v):
    a = motore.Run(deepcopy(v))
    a.speed = 57
    a.gear = 3
    for _ in range(2400):
        a.tick(1 / 120, False, True)
        if not a.speed:
            return a.x
    raise AssertionError("Mancato arresto")


def test():
    ranks = set()
    defects = set()
    for seed in range(120):
        g = motore.fresh(seed)
        cars = motore.day(g)[2]
        assert min(motore.price(g, v) for v in cars) <= g["cash"]
        for i, v in enumerate(cars):
            ranks.add(docs.past(v)[1])
            defects.add((docs.issue(v) or (0,))[0])
            original = deepcopy(v)
            old = motore.price(g, v)
            docs.inspect(g, v)
            assert v == motore.day(g)[2][i] and motore.price(g, v) <= old
            docs.inspect(g, original)
            assert original == v and g["cash"] == 950 - 20 * (i + 1)
    assert ranks == set(range(4)) and defects == {0, 1, 3, 5, 6, 7, 8}
    g = p.g = motore.fresh(71)
    p.mode = "home"
    key("2")
    saved = deepcopy(g)
    key("F9", "DOWN", "RETURN", "ESCAPE", "F9")
    assert saved == g and p.choice == 1
    v = motore.day(g)[2][1]
    before = stop(v)
    blind = deepcopy(g)
    assert motore.purchase(blind, deepcopy(v))
    key("F9", "RETURN")
    assert "Y" in comandi.shortcuts(p)
    key("y")
    assert g["cash"] == 930 and p.folder.v["pads"] == 47
    p.g = g = motore.migrate(json.loads(motore.savefile.read_text()))
    key("ESCAPE", "F9", "RETURN", "ESCAPE", "RETURN")
    v = g["car"]
    assert v["pads"] == blind["car"]["pads"] and blind["cash"] + 1 == g["cash"]
    after = stop(v)
    assert after > before
    print(
        "Camaro frenata simulata da 57 m/s con usura dichiarata e reale",
        round(before, 2),
        round(after, 2),
    )
    key("d", "RETURN", "ESCAPE")
    assert v["passport"]["restored"] == 2 and usura.charge(v, 0) == 0
    assert stop(v) < before
    assert v["passport"]["spent"] == 319 and v["service"][0][2] == 319
    restored = deepcopy(g)
    key("F9", "TAB", "TAB", "x", "TAB", "x", "ESCAPE")
    assert restored == g
    g = motore.fresh(71)
    g["cash"] = 19
    car = motore.day(g)[2][0]
    docs.inspect(g, car)
    assert g["cash"] == 19 and not docs.certificate(car).get("checked")
    g["day"] += 1
    g["cash"] = 600
    docs.inspect(g, car)
    assert g["cash"] == 600
    g = season()
    i = next(i for i in range(21) if not posta.refusal(g, i, 0, "AUTO"))
    serial = g["car"]["serial"]
    motore.Race(g, 0, i, "AUTO").finish(g)
    r = motore.Race(g, 0, i, "AUTO")
    r.me.done = 13
    r.finish(g)
    v = g["garage"][-1][0]
    assert v["serial"] == serial and len(docs.certificate(v)["trail"]) == 2
    assert len(docs.certificate(g["transfers"][0][-1])["trail"]) == 1
    posta.sell(g, len(g["garage"]) - 1)
    assert len(docs.certificate(g["sold"][-1])["trail"]) == 3
    print("360 annunci, perizia, ripristino, archivio, libretto, rivincita, vendita OK")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as d,
        patch.object(motore, "savefile", Path(d) / "test.json"),
    ):
        p.preview = False
        test()
