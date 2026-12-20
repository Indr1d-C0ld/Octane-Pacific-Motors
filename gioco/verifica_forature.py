"""Verifica delle singole ruote, degli urti e della gestione in magazzino."""

from verifica_gomme import press, p, pg, frame, deepcopy, store, tyre, comandi, json
import cerchi


def test():
    g = p.g
    v = g["car"]
    cash = g["cash"]
    assert tyre.individual(dict(wear=31, bias=-15)) == (16, 16, 46, 46)
    for i in range(4):
        w = deepcopy(v)
        tyre.damage(w, i, 18, True)
        a = p.Run(w)
        a.speed = 25
        for _ in range(240):
            a.tick(1 / 120, 0.25, 0, True)
        assert a.bars[i] < 1.6 and (a.pull > 0) == bool(i % 2)
        assert sum(x < 1.6 for x in a.bars) == 1
        assert tyre.individual(w)[i] > 18
        tyre.rotate(w)
        assert tyre.losses(w)[i ^ 2] and not tyre.losses(w)[i]
    a = p.Run(v)
    a.speed = 48
    p.usura.impact(a, "barrel", -1)
    assert tyre.losses(v)[0] and not any(tyre.losses(v)[1:])
    before = deepcopy(g)
    press("w q")
    assert comandi.shortcuts(p)["X"][0] == "TAB"
    frame()
    press("RETURN ESCAPE ESCAPE ESCAPE")
    assert g == before
    used = tyre.individual(v)
    press("w q RETURN y")
    assert (
        g["cash"] == cash - 9 and not any(tyre.losses(v)) and tyre.individual(v) == used
    )
    press("TAB RETURN y ESCAPE ESCAPE")
    assert not v["wear"] and g["cash"] == cash - 9 - 17
    tyre.damage(v, 3, 33, True)
    baseline = deepcopy(v)
    p.fit(v.copy(), 2, 1)
    assert baseline == v
    assert p.mount(g, 2, 1) and not any(tyre.losses(v))
    g["garage"] = [[p.fresh(51)["car"], []]]
    spare = g["garage"][0][0]
    spare["rubber"] = 2
    store.trade(g, store.inventory(g).index((2, 0)), 0, "t")
    p.swap(g, 0)
    assert p.mount(g, 2, 0)
    assert tyre.losses(spare) == tyre.losses(baseline)
    assert tyre.individual(spare) == (0, 0, 0, 33)
    restored = json.loads(json.dumps(g))
    p.migrate(restored)
    assert tyre.losses(restored["car"]) == tyre.losses(spare)
    p.repair(spare, 2)
    assert not any(tyre.losses(spare))
    before = deepcopy(g)
    press("l w q DOWN RIGHT f")
    assert tyre.losses(p.demo_car)[3]
    assert comandi.shortcuts(p)["Y"][0] == "f"
    frame()
    press("ESCAPE RIGHT RETURN y")
    assert not any(tyre.losses(p.demo_car))
    press("LEFT RETURN y")
    assert tyre.losses(p.demo_car)[3]
    press("ESCAPE ESCAPE")
    assert before == g
    frames = set()
    for rim in range(3, 9):
        for i in range(4):
            surf = cerchi.sprite(rim, i, 80, 80)
            assert surf.get_bitsize() == 8 and surf.get_colorkey()
            frames.add(pg.image.tobytes(surf, "P"))
    print("Fotogrammi distinti", len(frames))
    assert len(frames) == 24
    print("OK 4 posizioni, trasferimento, prova in collezione e riparazione mirata")


if __name__ == "__main__":
    test()
