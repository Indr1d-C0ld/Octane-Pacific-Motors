"""Contratti dei due Club, riscossione unica, passaggi e rivincite."""

import sys, json
from copy import deepcopy

sys.argv.append("--foto")
import pacific as p
from verifica_modelli import frame
import posta, club


def season(n=2):
    g = p.fresh(71)
    cars = p.day(g)[2]
    g["garage"] = [[deepcopy(v), [[1, k]]] for k, v in enumerate(cars[:n])]
    g["stock"] = [[0, 1], [4, 2]]
    return g


def test_money():
    for series in (0, 22):
        for stake in posta.options(series)[:-1]:
            for win in (True, False):
                g = season()
                i = next(
                    i
                    for i in range(series, series + 21)
                    if not posta.refusal(g, i, 0, stake)
                )
                r = p.Race(g, 0, i, stake)
                r.me.done = 12 if win else None
                r.ai.done = 14
                before = g["cash"]
                r.finish(g)
                assert (
                    g["cash"]
                    == before + (r.reward + stake if win else -stake) + r.bonus
                )
                after = deepcopy(g)
                r.finish(g)
                assert g == after
    g = season()
    g["cash"] = 9
    assert posta.refusal(g, 0, 0, 10)
    assert posta.refusal(g, 21, 0, 0)
    assert posta.refusal(season(0), 0, 0, "AUTO")
    assert posta.refusal(season(3), 0, 0, "AUTO")
    print("OK 20 esiti in denaro, fondi, capienza e finale")


def test_titles():
    g = season()
    i = next(i for i in range(21) if not posta.refusal(g, i, 0, "AUTO"))
    name = club.code(i)
    cars = [g["car"]["serial"], *[v["serial"] for v, stock in g["garage"]]]
    opponent = club.vehicle_for(g, i)["serial"]
    stock = deepcopy(g["stock"])
    for serial in cars[:2]:
        race = p.Race(g, 0, i, "AUTO")
        race.finish(g)
        g = p.migrate(json.loads(json.dumps(g)))
        assert club.vehicle_for(g, i)["serial"] == serial
    assert g["car"]["serial"] == cars[2]
    assert posta.refusal(g, i, 0, "AUTO")
    g["garage"].append([deepcopy(p.day(g)[2][2]), []])
    for serial in reversed(cars[:2]):
        race = p.Race(g, 0, i, "AUTO")
        race.me.done = 13
        race.ai.v.update(nose=37, fuel=4.5)
        race.finish(g)
        g = p.migrate(json.loads(json.dumps(g)))
        v, parts = g["garage"][-1]
        assert v["serial"] == serial and v["nose"] == 37 and v["fuel"] == 4.5
    assert parts == stock and club.vehicle_for(g, i)["serial"] == opponent
    assert len(g["transfers"]) == 4
    print("OK due cessioni e due rivincite dopo ricarica JSON")


def key(name):
    p.event(getattr(p.pg, "K_" + name))
    frame()


def test_ui():
    p.g = season(1)
    p.g["car"].update(intake=2, cam=2, axle=2, pipes=2, box=4)
    for k in ["r", "TAB"] + ["RIGHT"] * 6 + ["DOWN", "b", "LEFT", "LEFT", "RETURN"]:
        key(k)
    assert p.signing
    key("ESCAPE")
    assert not p.signing
    key("RETURN")
    key("y")
    assert p.mode == "race"
    for _ in range(6000):
        p.step(1 / 120, p.race.time >= 0, False)
        if p.mode == "result":
            break
    assert p.mode == "result" and p.race.won
    frame()
    assert p.g["garage"][-1][0]["serial"] == p.race.ai.v["serial"]
    assert club.vehicle_for(p.g, 28)["serial"] != p.race.ai.v["serial"]
    assert posta.refusal(p.g, 28, 0, "AUTO")
    for k in ["ESCAPE", "g", "v", "ESCAPE", "v"]:
        key(k)
    cash = p.g["cash"]
    key("y")
    assert p.g["cash"] > cash and len(p.g["garage"]) == 1
    print("OK firma, vittoria in pista, consegna, annullamento e vendita")
    p.g = season()
    p.driver = 1
    p.club_route = 2
    for k in ["r", "b", "LEFT", "LEFT", "RETURN", "y", "ESCAPE", "r"]:
        key(k)
    assert p.mode == "result" and not p.race.won and len(p.g["garage"]) == 1
    for k in ["RETURN", "TAB", "t"]:
        key(k)
    assert p.mode == "registry"
    key("RETURN")
    assert p.driver == 1 and p.mode == "club"
    print("OK ritiro con perdita del libretto e registro")


if __name__ == "__main__":
    test_money()
    test_titles()
    test_ui()
