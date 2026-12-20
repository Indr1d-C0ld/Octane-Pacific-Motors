"""Simula l'intero raduno e le combinazioni del tabellone senza salvare su disco."""

import json, sys
from copy import deepcopy

sys.argv.append("--foto")
import pacific as p
import notte as nt
import volti
from verifica_modelli import frame


def key(k):
    p.event(getattr(p.pg, "K_" + k))
    frame()


def animation():
    # I ritratti vengono riutilizzati dopo copie con trasparenza e ritaglio.
    for i in range(44):
        frames = set()
        for k in range(153):
            f = volti.face(i, k / 30)
            assert f.get_bitsize() == 8 and f.get_colorkey() is not None
            p.s.set_clip((4, 112, 48, 51))
            p.s.blit(f, (28 - f.get_width() // 2, 108))
            p.s.set_clip(None)
            frames.add(p.pg.image.tobytes(f, "P"))
        assert len(frames) >= 2
    print("OK 44 ritratti animati, 6732 fotogrammi con ritaglio")


def night():
    p.g = p.fresh(71)
    key("h")
    for f in range(95):
        p.t = (f + 1) / 30
        frame()
    before = deepcopy(p.g)
    key("ESCAPE")
    assert p.mode == "home" and all(
        p.g[k] == v for k, v in before.items() if k != "rivals"
    )
    key("h")
    key("RETURN")
    assert p.g["cash"] == 920
    assert not nt.setup(p.g)
    saved = deepcopy(p.g)
    assert len(set(saved["night"]["drivers"])) == 10
    key("TAB")
    key("TAB")
    for stage in range(5):
        p.g = p.migrate(json.loads(json.dumps(p.g)))
        n = p.g["night"]
        assert n["stage"] == stage
        if stage == 1:
            for i in range(3):
                key("RIGHT")
        key("RETURN")
        r = p.race
        assert abs(r.delay + r.limit / 100 - r.theirs - r.other / 100) < 1e-8
        key("ESCAPE")
        p.step(1 / 120, True, False)
        assert r.time == -3
        key("ESCAPE")
        for step in range(6000):
            p.step(1 / 120, r.time >= r.delay, False)
            if step % 133 == 0:
                frame()
            if p.mode != "race":
                break
        assert p.mode == "night" and n["log"][-1]["won"]
        frame()
        key("TAB")
        key("ESCAPE")
    assert n["place"] == 1 and p.g["cash"] == 1070 and p.g["day"] == 2
    assert p.g["car"]["fuel"] < 10 and len(n["log"]) == 5
    after = deepcopy(p.g)
    nt.close(p.g)
    r.finish(p.g)
    assert p.g == after
    key("RETURN")
    assert "night" not in p.g
    print("OK qualifica, quattro turni, partenze sfalsate, salvataggi, primo premio")
    return saved


def cases(saved):
    for series, place in [
        ([False], 0),
        ([True, False], 0),
        ([True, True, False, True], 3),
        ([True, True, False, False], 4),
        ([True, True, True, False], 2),
        ([True] * 4, 1),
    ]:
        g = deepcopy(saved)
        n = g["night"]
        n["stage"] = 1
        for won in series:
            nt.advance(n, won)
        assert len(set(n["podium"])) == 4
        nt.close(g)
        assert n["place"] == place and g["cash"] == 920 + ([0, 150, 100, 50, 0][place])
    g = p.fresh(1)
    g["cash"] = 29
    assert not nt.setup(g)
    assert nt.better(0, 1) and not nt.better(-1, 15) and nt.better(-1, -2)
    p.g = deepcopy(saved)
    p.mode = "night"
    key("RETURN")
    for i in range(500):
        p.step(1 / 120, True, False)
    assert p.mode == "night" and p.g["night"]["out"] == "FALSA PARTENZA"
    assert p.g["cash"] == 920
    p.g = deepcopy(saved)
    key("p")
    key("ESCAPE")
    key("RETURN")
    key("ESCAPE")
    key("r")
    assert p.g["night"]["out"] == "RITIRO" and p.g["day"] == 2
    key("ESCAPE")
    print("OK sei esiti, doppio sforamento, falsa partenza, ritiro e fondi")


if __name__ == "__main__":
    animation()
    cases(night())
