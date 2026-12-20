"""Evoluzione giornaliera, aste, pista, custodia, mercato e UI in una stagione isolata."""

from verifica_modelli import p, frame, deepcopy, pg
import json, motore, club, comandi, scuderie as teams, recupero, posta, parco
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def key(*args):
    for arg in args:
        p.event(comandi.key(arg))
        frame()


def play():
    g = p.g = motore.fresh(71)
    g["cash"] = 5000
    before = deepcopy(g)
    key("F1", "f", "TAB", "TAB", "TAB", "ESCAPE")
    assert g == before
    key("F10", "p", "y", "F1")
    assert p.desk.i == 8 and p.desk.slot == 1
    v = p.desk.cars(g)[1][1]
    assert v["serial"] == 89002 and v["missing"] == [1, 4]
    key("x", "ESCAPE", "ESCAPE")
    assert g["watch"] == [8] and g["cash"] == 5000
    g = p.g = motore.migrate(json.loads(motore.savefile.read_text()))
    old = club.vehicle_for(g, 8)["serial"]
    for i in range(4):
        key("4", "RETURN")
    assert g["day"] == 5
    v = club.vehicle_for(g, 8)
    assert (
        v["serial"] == 89002 and "missing" not in v and v["passport"]["restored"] == 4
    )
    assert v["brakes"] == 1 and v["lining"] == 2
    saved = deepcopy(g)
    key("F1", "DOWN", "UP", "TAB", "f", "RETURN", "RETURN")
    assert p.mode == "club" and p.driver == 8 and g == saved
    key("RETURN")
    assert (
        p.race.ai.v["serial"] == 89002 and p.race.ai.v["suspension"] == v["suspension"]
    )
    p.race.me.done = 15
    p.race.ai.done = 14
    p.race.ai.x = 402
    p.race.ai.v["pads"] = 10
    p.race.finish(g)
    p.mode = "home"
    assert v["roadbook"]["events"] == 1
    for i in range(4):
        key("4", "RETURN")
    assert club.vehicle_for(g, 8)["serial"] == old
    listing = next(x for x in g["club_sales"] if x["driver"] == 8)
    assert listing["car"]["serial"] == 89002
    poor = deepcopy(g)
    poor["cash"] = 0
    assert not teams.purchase(poor, poor["club_sales"][0])[0]
    full = deepcopy(g)
    full["garage"] = [[deepcopy(g["car"]), []] for _ in range(3)]
    assert not teams.purchase(full, full["club_sales"][0])[0]
    exp = deepcopy(g)
    for _ in range(5):
        teams.advance(exp)
    assert not any(a["car"]["serial"] == 89002 for a in exp["club_sales"])
    before = deepcopy(g)
    key("F1", "f", "TAB", "TAB", "RETURN", "ESCAPE")
    assert g == before
    key("RETURN", "y", "ESCAPE")
    assert g["garage"][-1][0] is v and v["pads"] == 10
    assert g["cash"] == before["cash"] - listing["price"]
    assert not teams.purchase(g, listing)[0]
    assert motore.migrate(json.loads(motore.savefile.read_text()))["garage"][-1][0] == v
    print("Ernie, GTO #89002, gara, scadenza, pagamento e continuita del telaio OK")


def custody():
    g = motore.fresh(71)
    g["garage"] = [[deepcopy(motore.day(g)[2][1]), []]]
    recupero.bid(g, 0, 0)
    orig = club.vehicle_for(g, 8)["serial"]
    for _ in range(4):
        teams.advance(g)
    assert club.vehicle_for(g, 8)["serial"] == 89002

    # Regolamento indipendente dalla trattativa economica.
    def settle(win):
        r = motore.Race(g, 0, 8)
        r.stake = "AUTO"
        r.me.done = 13 if win else None
        r.finish(g)

    active = g["car"]["serial"]
    settle(False)
    for _ in range(7):
        teams.advance(g)
    assert club.vehicle_for(g, 8)["serial"] == active
    assert not any(a["car"]["serial"] == 89002 for a in g.get("club_sales", []))
    settle(True)
    assert (
        club.vehicle_for(g, 8)["serial"] == 89002
        and g["garage"][-1][0]["serial"] == active
    )
    settle(True)
    assert (
        club.vehicle_for(g, 8)["serial"] == orig
        and g["garage"][-1][0]["serial"] == 89002
    )
    print("Custodia, rivincita, nessuna duplicazione del libretto OK")


def season():
    g = motore.fresh(71)
    for n in range(240):
        if n % 4 == 0:
            for i in range(3):
                recupero.bid(g, i, 0)
        teams.advance(g)
        assert all(t["cash"] >= 0 for t in g["teams"].values())
        assert all("missing" not in v for v in g["rivals"].values())
        if n % 50 == 0:
            g = motore.migrate(json.loads(json.dumps(g)))
    assert len(g["teams"]) == 44 and len(g["bulletin"]) == 80
    print("240 giornate, 44 scuderie, bilanci e salvataggi OK")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as d,
        patch.object(motore, "savefile", Path(d) / "save.json"),
    ):
        p.preview = False
        play()
        custody()
        season()
