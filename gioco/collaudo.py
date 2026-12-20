from motore import *
import tempfile, motore
from statistics import median


def test_garage():
    g = fresh(71)
    g["cash"] = 20000
    old = g["car"]
    for k in ("garage", "assist"):
        g.pop(k)
    for k in ("brakes", "cooling", "box", "alignment"):
        old.pop(k)
    migrate(g)
    assert mount(g, 7, 1)
    assert mount(g, 7, 1) and len(g["stock"]) == 1
    for i in range(3):
        v = day(g)[2][i]
        before = price(g, v)
        assert bid(g, v, 25) == 25 and bid(g, v, 150) == 25
        assert price(g, v) == before - 25
        assert purchase(g, v, False)
    assert not purchase(g, day(g)[2][0], False)
    swap(g, 0)
    assert old is g["car"] and g["stock"] == [[7, 0]]
    old.update(wear=21, alignment=9, damage=12, side_hit=1)
    for i, k in enumerate(["damage", "wear", "alignment", "side_hit"], 1):
        before = dict(old)
        assert mount(g, 6, i) and old[k] == 0
        assert old == {**before, k: 0}
    assert bill(g, 6, 0) == 0
    with tempfile.TemporaryDirectory() as d:
        path = motore.savefile
        try:
            motore.savefile = Path(d) / "state.json"
            save(g)
            assert migrate(json.loads(motore.savefile.read_text())) == g
        finally:
            motore.savefile = path


def test_passo():
    runs = []
    hits = 0
    wins = 0
    for i in range(36):
        g = fresh(i)
        g["car"].update(box=i % 3, brakes=i % 2)
        r = Race(g, 2)
        assert r.route.hazards == Race(g, 2).route.hazards
        for n in range(10800):
            r.tick(1 / 120, r.time >= 0, r.me.speed > (30 if r.wet else 35), True)
            if r.me.done and r.ai.done:
                break
        assert r.me.done and r.ai.done, (i, r.me.x, r.ai.x)
        runs.append(r.me.done)
        hits += int(r.crash)
        wins += int(r.me.done < r.ai.done)
        r.finish(g)
        assert g["medals"] == [0, int(r.me.done < r.ai.done)]
    print(
        "Passo",
        len(runs),
        "mediana",
        round(median(runs), 2),
        "urti",
        hits,
        "vittorie",
        wins,
    )
    r = Race(fresh(71), 2)
    r.assist = False
    for _ in range(1500):
        r.tick(1 / 120, r.time >= 0, False, True, 1)
    assert r.crash and r.me.v["alignment"] > 0


if __name__ == "__main__":
    test_garage()
    test_passo()
