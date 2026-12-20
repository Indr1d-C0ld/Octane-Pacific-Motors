"""Contratti di equivalenza tra anteprima, griglia e corsa."""

from verifica_modelli import p, frame, deepcopy, pg
import confronto, club, dinamica, pilota, pneumatici, comandi, notte, json


def controls():
    for key in ["", "r", "1", "2", "3", "l", "c", "i", "w", "o", "b"]:
        p.mode = "home"
        if key:
            p.event(getattr(pg, "K_" + key))
        mode = p.mode
        assert mode in confronto.modes
        old = deepcopy(p.g)
        assert ("F3", "CONFRONTO") in comandi.menu(p)
        p.event(pg.K_F3)
        assert p.mode == "compare", mode
        first = frame()
        p.event(pg.K_f)
        assert first != frame()
        if p.comparison["skills"]:
            p.event(pg.K_x)
            assert p.comparison["driver"]
            frame()
        p.event(pg.K_ESCAPE)
        assert p.mode == mode and old == p.g
    print("OK 11 accessi F3, confronto, pad e anteprime isolate")


def rivals():
    g = p.fresh(71)
    for i in range(44):
        if club.locked(g, i):
            for j in range(i - 21, i - 18):
                club.record(g, j, True, 0, 14)
        car = club.vehicle_for(g, i)
        r = p.Race(g, 0, i)
        assert r.ai.v == car
        assert r.ai.v is not g["rivals"][r.name]
        assert r.ai.gears == p.rapporti.setup(car)[0]
    v = deepcopy(g["car"])
    v.update(
        wear=73,
        damage=56,
        rubber=2,
        intake=2,
        shock=58,
        deficit=[0, 0, 0.7, 0],
        cross=[1, 2],
        bias=3,
    )
    g["rivals"][club.code(0)] = v
    while p.day(g)[3] != "PIOGGIA":
        g["day"] += 1
    r = p.Race(g, 2, 0)
    assert r.ai.v == v
    for _ in range(600):
        r.tick(1 / 120, r.time >= 0, False, True)
    assert r.ai.v["fuel"] < v["fuel"] and r.ai.v["wear"] > v["wear"]
    r.finish(g)
    reloaded = p.migrate(json.loads(json.dumps(g)))
    other = p.Race(reloaded, 0, 0).ai.v
    for k in ("bias", "cross", "deficit", "fuel", "rubber", "intake"):
        assert other[k] == r.ai.v[k]
    g = p.fresh(92)
    for d in range(1, 40):
        g["day"] = d
        name, v, *_ = p.day(g)
        assert p.Race(g, 0).ai.v == v
    g["medals"] = [2, 2]
    p.day(g)[1]["damage"] = 56
    assert p.Race(g, 0).ai.v["damage"] == 56
    print("OK 44 rivali, griglia di giornata, pioggia, foratura, usura e Vega")


def physics():
    v = p.fresh(71)["car"]

    def measures(**kw):
        return confronto.measure(dict(v, **kw), False)[0]

    base = measures()
    assert measures(color=3, livery=2, darts=3, roofpaint=2) == base
    assert measures(damage=50)[1] > base[1] > measures(intake=2)[1]
    assert measures(pads=75)[2] > base[2] > measures(brakes=1)[2]
    assert measures(alignment=50)[3] < base[3]
    assert measures(rim=7)[1] < measures(rim=3)[1]
    assert measures(tail=55)[1] > base[1]
    assert measures(clutch=72)[1] > base[1]
    assert measures(intake=2, cam=2, cooling=1)[4] < measures(intake=2, cam=2)[4]
    custom = [20, 32, 28, 30, 26, 60]
    assert measures(damping=0, suspension=custom) == measures(
        damping=2, suspension=custom
    )
    assert (
        confronto.measure(v, False, (10, 10, 10))[0][1]
        < confronto.measure(v, False, (1, 1, 1))[0][1]
    )
    print(
        "OK motore, danni, cerchi, freni, smorzamento, raffreddamento, guida e finiture"
    )


if __name__ == "__main__":
    controls()
    rivals()
    physics()
