"""Esercita aste, demolizioni e rimontaggio senza leggere salvataggi del giocatore."""

from verifica_modelli import p, frame, deepcopy, pg
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import motore, recupero as yard, comandi, json, parco, usura


def key(*args):
    for arg in args:
        p.event(comandi.key(arg))
        frame()


def buy(g, i):
    for _ in range(18):
        assert yard.bid(g, i, 25)[0]
        if g["yard"]["lots"][i]["closed"]:
            return
    raise AssertionError("Asta interminabile")


def run():
    g = p.g = motore.fresh(71)
    orig = deepcopy(g)
    key("F10", "RIGHT", "RIGHT", "RETURN", "ESCAPE", "i", "ESCAPE", "TAB", "ESCAPE")
    assert g == orig and p.mode == "home"
    key("F10", "RETURN")
    assert "Y" in comandi.shortcuts(p)
    key("y", "ESCAPE")
    assert g["cash"] == 950 and g["yard"]["lots"][0]["price"] == 275
    g = p.g = motore.migrate(json.loads(motore.savefile.read_text()))
    key("F10")
    for i in range(6):
        key("RETURN", "y")
    assert g["cash"] == 400 and len(g["projects"]) == 1
    v = g["projects"][0]
    assert v["missing"] == [1, 4] and not yard.deliver(g, 0)[0]
    key("TAB", "RETURN", "y")
    assert v["wear"] == 16 and v["missing"] == [4]
    key("DOWN", "DOWN", "DOWN", "f", "RETURN", "y")
    assert v["leak"] == 57 and not v["missing"] and g["cash"] == 306
    key("c", "ESCAPE")
    assert not g["garage"]
    key("c", "y", "ESCAPE", "g", "RETURN")
    assert g["car"] is v and v["passport"]["spent"] == 94 and "missing" not in v
    assert g["garage"][0][0] == orig["car"] and len(v["passport"]["trail"]) == 4
    key("F9", "TAB", "TAB", "ESCAPE")
    r = motore.Race(g, 0)
    assert r.me.v is v and r.me.v["wear"] == 16
    print("GTO recuperata, spesa $644, passaporto, selezione e accesso alla gara OK")
    g = p.g = motore.fresh(71)
    g["cash"] = 7000
    buy(g, 0)
    buy(g, 1)
    before = deepcopy(g)
    assert not yard.bid(g, 2, 25)[0] and g == before
    key("F10", "TAB", "r", "ESCAPE")
    assert g == before
    key("r", "y", "i")
    assert len(g["donors"]) == 4 and len(g["projects"]) == 1
    assert all(part["spec"][0] not in (1, 4) for part in g["donors"])
    # Le due donatrici del seme 71 sono GM. La seconda non ha la frizione.
    key("DOWN", "RETURN", "y")
    assert len(g["donors"]) == 3 and 2 not in g["projects"][0]["missing"]
    assert g["cash"] == before["cash"]
    key("ESCAPE")
    g = motore.migrate(json.loads(motore.savefile.read_text()))
    assert len(g["donors"]) == 3
    assert yard.bid(g, 2, 0)[0] and not yard.bid(g, 2, 25)[0]
    g["day"] += 1
    assert not yard.current(g)["used"] and len(g["projects"]) == 1
    v = g["projects"][0]
    for n in list(v["missing"]):
        assert yard.install(g, 0, n, yard.quotes(g, v, n)[-1])[0]
    g["garage"] = [[deepcopy(g["car"]), []] for _ in range(3)]
    assert parco.full(g) and not yard.deliver(g, 0)[0] and v in g["projects"]
    g["garage"].pop()
    assert yard.deliver(g, 0)[0] and not g["projects"]
    g["car"]["pads"] = 84
    q = yard.quotes(g, g["car"], 3)[0]
    assert yard.install(g, -1, 3, q)[0] and g["car"]["pads"] == q["wear"]
    assert not yard.install(g, -1, 3, q)[0]
    g["cash"] = 0
    before = deepcopy(g)
    assert not yard.bid(g, 0, 50)[0] and g == before
    print("Due ponti, rottamazione, riuso, consumo singolo, scadenze e fondi OK")


def sweep():
    ids = set()
    for seed in range(150):
        g = motore.fresh(seed)
        state = yard.generate(g)
        assert state == yard.generate(g)
        for lot in state["lots"]:
            v = lot["car"]
            ids.add(v["model"])
            assert len(set(b["id"] for b in lot["bidders"])) == 3
            assert usura.charge(v, 0) > 0 and len(v["missing"]) >= 2
    assert len(ids) == 58
    print("450 lotti ripetibili, 58 modelli, due esclusive Club preservate")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as d,
        patch.object(motore, "savefile", Path(d) / "save.json"),
    ):
        p.preview = False
        run()
        sweep()
