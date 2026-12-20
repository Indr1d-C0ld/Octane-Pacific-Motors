"""Verifica di griglia, sblocco, carriere, urti laterali e tamponamenti."""

import sys, json

sys.argv.append("--foto")
import pacific as p
from motore import Race, fresh, migrate, bill, mount
import club, contatto
from verifica_modelli import frame
from math import isclose


def season():
    g = fresh(71)
    p.configure(g["car"], 51)
    assert len({club.code(i) for i in range(44)}) == 44
    for series in (0, 1):
        king = 21 + series * 22
        assert club.locked(g, king)
        for k in (0, 0, 1, 2, 21):
            if k != 21:
                assert club.locked(g, king)
            else:
                assert not club.locked(g, king)
            n = k + 22 * series
            g["car"].update(
                intake=2,
                cam=2,
                pipes=2,
                axle=0,
                box=4,
                disc=2,
                low=1,
                rubber=1,
                damage=0,
                wear=0,
                cooling=1,
            )
            r = Race(g, 0, n)
            if not r.wet:
                r.me.v["rubber"] = 2
            for _ in range(7200):
                r.tick(1 / 120, r.time >= 0, False, True)
                if r.me.done and r.ai.done:
                    break

            assert r.me.done and r.ai.done and r.me.done < r.ai.done
            r.finish(g)
            assert club.vehicle_for(g, n)["serial"] == r.ai.v["serial"]
            g = migrate(json.loads(json.dumps(g)))
        assert club.progress(g, king) == 3 and g["club"][str(king)]["wins"] == 1
    assert g["medals"] == [0, 0]
    print("OK due corone, 10 gare, persistenza e qualificazione")


def impact():
    for side in (-1, 1):
        g = fresh(32)
        r = Race(g, 2, 6)
        a, b = r.me, r.ai
        a.side = 0
        b.side = side * (r.envelope[1] - 0.02)
        a.vy = side * 5
        b.vy = 0
        a.x = b.x = 42
        contatto.resolve(r, 1 / 120)
        assert r.contacts == 1 and a.v["side_hit"] == side and b.v["side_hit"] == -side
        assert a.v["alignment"] and b.v["alignment"]
        for _ in range(120):
            contatto.resolve(r, 1 / 120)
        assert r.contacts == 1
        r.finish(g)
        assert g["rivals"][r.name]["alignment"] == b.v["alignment"]
    g = fresh(4)
    r = Race(g, 2)
    a, b = r.me, r.ai
    b.side = a.side
    a.x = 100
    b.x = 100 + r.envelope[0] - 0.01
    a.speed = 36
    b.speed = 19
    momentum = lambda: a.speed * a.v["mass"] + b.speed * b.v["mass"]
    before = momentum()
    contatto.resolve(r, 1 / 120)
    assert isclose(before, momentum()) and a.speed < b.speed
    assert a.v["nose"] and b.v["tail"] and not b.v["nose"]
    for i in (0, 1):
        r = Race(fresh(1), i)
        r.time = 1
        r.ai.side = r.me.side
        r.ai.x = 3
        r.me.speed = 25
        r.tick(1 / 120, True, False, True)
        assert r.contacts == 0
    g = fresh(6)
    g["car"]["tail"] = 35
    assert bill(g, 6, 10) == 70 and mount(g, 6, 10) and g["car"]["tail"] == 0
    r = Race(fresh(3), 2)
    r.time = 1
    r.assist = False
    for _ in range(60):
        r.tick(1 / 120, False, False, True, 1)
    assert r.me.side == 1.85
    print("OK urti su entrambi i lati, quantità di moto, riparazione e piste separate")


def portraits():
    from volti import head, face
    from copy import deepcopy

    pg = p.pg
    p.event(pg.K_r)
    frame()
    snapshot = deepcopy(p.g)
    p.event(pg.K_c)
    frame()
    p.event(pg.K_RIGHT)
    frame()
    p.event(pg.K_ESCAPE)
    assert p.driver == 0 and p.mode == "club"
    p.event(pg.K_c)
    p.event(pg.K_LEFT)
    p.event(pg.K_RETURN)
    frame()
    assert p.driver == 22 and p.mode == "club"
    p.event(pg.K_TAB)
    assert p.driver == 0
    p.event(pg.K_v)
    seen = set()
    for i in range(44):
        p.driver = i
        assert p.mode == "rival"
        frame()
        a = face(i, 1 - i * 0.79)
        assert a.get_bitsize() == 8 and a.get_size() == (
            118 if i % 22 == 21 else 80,
            60,
        )
        seen.add(pg.image.tobytes(a, "P"))
        assert pg.image.tobytes(head(i, 0, 1, -2), "P") != pg.image.tobytes(
            head(i, 0, 1, 2), "P"
        )
        p.event(pg.K_TAB)
        frame()
        p.event(pg.K_TAB)
        assert p.driver == i
    assert len(seen) == 44 and p.g == snapshot
    p.event(pg.K_v)
    p.event(pg.K_ESCAPE)
    p.driver = 0
    print("OK 44 volti, reazioni, mappa, cambio sede e stato condiviso")


def ui():
    p.event(ord("r"))
    assert p.mode == "club"
    for i in range(44):
        p.driver = i
        frame()
        p.event(p.pg.K_SPACE)
        frame()
        p.event(p.pg.K_SPACE)
        if i % 22 == 21:
            p.event(p.pg.K_RETURN)
            assert p.mode == "club"
    p.driver = 0
    p.event(ord("s"))
    p.event(p.pg.K_RETURN)
    for j in range(590):
        p.step(1 / 120, p.race.time >= 0, 0, -1)
    frame()
    assert p.race.contacts
    p.event(p.pg.K_ESCAPE)
    p.event(ord("r"))
    assert p.mode == "home" and p.g["club"]["0"]["runs"] == 1
    for key, expected in [(p.pg.K_3, "home"), (ord("r"), "club")]:
        p.event(key)
        if expected == "club":
            p.driver = 0
            p.club_route = 0
        p.event(p.pg.K_RETURN)
        assert p.mode == "race"
        for j in range(5000):
            p.step(1 / 120, p.race.time >= 0, False)
            if p.mode == "result":
                break
        assert p.mode == "result"
        frame()
        p.event(p.pg.K_RETURN)
        assert p.mode == expected
        frame()
    print("OK 44 schede, accesso alle finali, contatto e ritiro")


if __name__ == "__main__":
    season()
    impact()
    portraits()
    ui()
