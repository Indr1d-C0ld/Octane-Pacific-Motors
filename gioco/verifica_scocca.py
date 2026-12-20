"""Verifica di montaggi, preventivo, urti, salvataggio e prova libera."""

from verifica_modelli import p, frame, pg, deepcopy, tail
import scocca as b, livrea, json


def press(seq):
    for k in seq.split():
        p.event(getattr(pg, "K_" + k))


def profile(v):
    layers = livrea.layers(
        p.mid(v), v["color"], b.mask(v), v.get("roofpaint", 0), v.get("darts", 0)
    )
    return b"".join(pg.image.tobytes(s, "P") for s in layers[:2])


def test():
    assert len(b.panels) == 128
    baseline = deepcopy(p.g)
    v = p.g["car"]
    cash = p.g["cash"]
    mass = v["mass"]
    press("c RIGHT DOWN RIGHT DOWN RIGHT DOWN RIGHT DOWN RIGHT")
    a = frame()
    press("TAB")
    assert a != frame()
    press("TAB RETURN ESCAPE ESCAPE")
    assert p.g == baseline
    p.g["cash"] = 1
    press("c RIGHT RETURN y")
    assert not v.get("chop") and p.g["cash"] == 1
    p.g["cash"] = cash
    press("DOWN RIGHT DOWN RIGHT RETURN y")
    assert v["mass"] == mass - 33 and p.g["cash"] == cash - 100
    assert b.drag(v) < 0
    restored = json.loads(json.dumps(p.g))
    p.migrate(restored)
    assert (
        profile(restored["car"]) == profile(v) and restored["car"]["mass"] == mass - 33
    )
    damage = []
    for bare in (0, 1):
        a = p.Run(dict(v, bare_front=bare))
        a.speed = 32
        p.usura.impact(a, "barrel")
        damage.append(a.v["nose"])
    assert damage[1] > damage[0]
    from types import SimpleNamespace
    import contatto

    def collision(bare, side):
        a, b = [p.Run(dict(v, bare_front=bare, bare_rear=bare)) for _ in range(2)]
        a.side = 0
        b.side = 1.7 if side else 0
        b.x = 0 if side else 4.2
        a.speed = a.vy = 9
        b.vy = 0
        race = SimpleNamespace(me=a, ai=b, flash=0, contacts=0, envelope=(4.5, 1.8))
        contatto.resolve(race, 1 / 120)
        assert race.contacts == 1
        return a.v["nose"], b.v["tail"], a.v["right"]

    front, rear, _ = collision(0, False)
    x, y, _ = collision(1, False)
    assert x > front > 0 and y > rear > 0
    assert collision(1, True) == collision(0, True)
    p.step(0.5, False, False)
    frame()
    press("RIGHT UP RIGHT UP RIGHT RETURN y ESCAPE l")
    assert v["mass"] == mass and p.g["cash"] == cash - 200
    state = deepcopy(p.g)
    count = 0
    for i in range(60):
        p.select(i)
        car = p.demo_car
        base = profile(car)
        for k in range(5):
            w = car.copy()
            b.change(w, k, 1)
            assert (profile(w) != base) == b.allowed(i, k), (i, k)
            if k < 3:
                count += int(b.allowed(i, k))
            b.change(w, k, 0)
            assert w["mass"] == car["mass"] and profile(w) == base
        press("z RIGHT DOWN RIGHT DOWN RIGHT DOWN RIGHT DOWN RIGHT RETURN y")
        frame()
        press("ESCAPE")
        assert p.mode == "gallery" and profile(car) != base
        frame()
        assert p.g == state
    print(count, "montaggi, 60 prove, danno anteriore", damage)


if __name__ == "__main__":
    test()
