"""Verifica della bacheca senza accedere alla stagione del giocatore."""

from verifica_modelli import p, frame, deepcopy, pg
from tempfile import TemporaryDirectory
from pathlib import Path
import json, motore, traguardi, distintivi, bacheca, comandi, viaggio
from unittest.mock import patch


def key(*names):
    for name in names:
        p.event(comandi.key(name))
        frame()


def test():
    g = p.g = motore.fresh(71)
    original = deepcopy(g)
    goals = traguardi.catalog(g)
    assert (
        len(goals)
        == len({a.key for a in goals})
        == len({a.title for a in goals})
        == 132
    )
    assert not traguardi.check(g) and g == original
    assert (
        len({pg.image.tobytes(distintivi.badge(i), "P") for i in range(-1, 132)}) == 133
    )
    assert any(k == "F7" for k, name in comandi.menu(p))
    key("F7")
    assert p.mode == "awards"
    assert {k: v[0] for k, v in comandi.shortcuts(p).items()} == dict(
        A="RETURN", B="ESCAPE", X="f", Y="h", LB="PAGEUP", RB="PAGEDOWN"
    )
    with patch.object(bacheca, "badge", wraps=distintivi.badge) as spy:
        for _ in range(11):
            key("h", "TAB")
        assert all(call.args == (-1,) for call in spy.call_args_list)
    key("f", "f", "f", "f", "ESCAPE")
    assert g == original
    key("g", "F7", "ESCAPE")
    assert p.mode == "boxes"
    key("ESCAPE")
    q = bacheca.Notices(g)
    r = motore.Race(g, 2)
    r.me.done = 31
    r.ai.done = 31.09
    r.wet = True
    r.assist = False
    r.used_assist = True
    r.finish(g)
    saved = deepcopy(g)
    r.finish(g)
    assert saved == g and not traguardi.check(g)
    assert {"win", "close", "rain", "passo"} <= g["awards"].keys() and "storm" not in g[
        "awards"
    ]
    q.tick(g, 4, False)
    assert q.age == 0 and len(q.queue) == len(g["awards"])
    q.tick(g, 3.3, True)
    assert len(q.queue) == len(g["awards"]) - 1
    key("F7", "f", "RETURN", "ESCAPE")
    assert bacheca.counts(g)[1] == len(q.queue)
    previous = deepcopy(g)
    previous.pop("awards")
    previous.pop("feats")
    assert (
        "win" in traguardi.check(previous, True)
        and previous["awards"]["win"]["day"] is None
    )
    assert "rain" not in previous["awards"]
    with (
        TemporaryDirectory() as d,
        patch.object(motore, "savefile", Path(d) / "season.json"),
    ):
        motore.save(g)
        restored = json.loads(motore.savefile.read_text())
        assert restored["awards"] == g["awards"] and not traguardi.check(restored)
    g = motore.fresh(1)
    for origin in [0, 1]:
        trip = viaggio.Trip(g, origin, 1, True)
        trip.result = "ARRIVO"
        trip.assist = False
        trip.time = 65
        trip.settle(g)
        trip.settle(g)
    assert (
        g["feats"]["trips"] == 2
        and {"return", "alpine", "deluge"} <= g["awards"].keys()
    )
    g["car"].update(roofpaint=2, darts=1)
    assert "black" in traguardi.check(g)
    g["car"]["roofpaint"] = 0
    assert not traguardi.check(g) and "black" in g["awards"]
    p.g["awards"] = {a.key: dict(day=10, read=False) for a in goals}
    key("F7")
    for i in range(132):
        assert p.album.pos == i
        key("RIGHT")
    key("f")
    for i in range(132):
        key("RETURN")
    assert not p.album.ids and bacheca.counts(p.g) == (132, 0)
    print(
        "132 traguardi / icone, segreti, notifiche, archivio, comandi e persistenza OK"
    )


if __name__ == "__main__":
    test()
