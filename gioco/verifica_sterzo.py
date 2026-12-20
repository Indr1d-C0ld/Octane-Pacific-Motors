"""Verifica proiezione, stato per lato e assenza di modifiche alla carriera."""

from verifica_modelli import p, frame, deepcopy, pg
from math import radians
import comandi, arte, prospettiva, riviera, viaggio


def image(a, angle, brake=False):
    im = riviera.tail(a, 0.46, brake, radians(angle))
    assert arte.s is p.s and im.get_bitsize() == 8
    return pg.image.tobytes(im, "P")


def checks():
    for sign in (-1, 1):
        g = p.fresh(71)
        r = p.Race(g, 2)
        r.me.side = sign * 0.5
        r.ai.side = 0
        r.ai.x = r.envelope[0] - 0.05
        r.me.speed = 33
        p.contatto.resolve(r, 1 / 120)
        assert r.me.v["nose_side"] == -sign and r.ai.v["tail_side"] == sign
        r.finish(g)
        rival = g["rivals"][r.name]
        assert rival["tail_side"] == sign
        p.repair(rival, 10)
        assert "tail_side" not in rival
    for key in ("", "l", "r", "2", "3"):
        p.mode = "home"
        if key:
            p.event(getattr(pg, "K_" + key))
        old = deepcopy(p.g)
        origin = p.mode
        assert ("F4", "VISTA IN CORSA") in comandi.menu(p)
        p.event(pg.K_F4)
        assert comandi.shortcuts(p)["RB"][0] == "d"
        p.event(pg.K_TAB)
        straight = frame()
        p.event(pg.K_DOWN)
        assert p.stand["angle"] == 4 and frame() != straight
        p.event(pg.K_LEFT)
        assert p.stand["angle"] == 3.75
        p.event(pg.K_RETURN)
        p.step(1, 0, 0)
        p.event(pg.K_r)
        p.event(pg.K_RETURN)
        good = frame()
        p.event(pg.K_d)
        assert frame() != good
        p.event(pg.K_d)
        assert frame() == good
        p.event(pg.K_ESCAPE)
        assert p.g == old and p.mode == origin
    p.select(29)
    a = p.Run(p.demo_car)
    v = a.v
    pristine = deepcopy(v)
    for i in (-30, 0, 30):
        assert image(a, i) != image(a, i, True)
    for key, value in (
        ("livery", 2),
        ("color", 3),
        ("rim", 5),
        ("tail", 75),
        ("roofpaint", 2),
        ("bare_rear", 1),
        ("pipes", 1),
        ("right", 65),
        ("darts", 2),
        ("chop", 1),
        ("nose", 62),
        ("deficit", [0, 0, 0, 1.2]),
    ):
        changed = p.Run(dict(v, **{key: value}))
        assert image(a, 31) != image(changed, 31), key
    wheel = p.Run(dict(v, deficit=[0, 1, 0, 0]))
    assert image(a, -30) == image(wheel, -30) and image(a, 30) != image(wheel, 30)
    assert v == pristine
    a.speed = 24
    for _ in range(60):
        p.Passo(71).line(a, 1 / 120, a.x, 1, False, False)
    assert a.yaw > 0 and a.steer_angle > 0
    for origin in range(2):
        for kind in range(3):
            trip = viaggio.Trip(deepcopy(p.g), origin, kind, False)
            trip.me.speed = 25
            trip.tick(1 / 120, True, False, True, 0.8)
            p.trip = trip
            p.mode = "trip"
            frame()
    for i in range(60):
        p.select(i)
        a = p.Run(dict(p.demo_car, livery=2, roofpaint=i % 4, rim=i % 9))
        before = deepcopy(a.v)
        poses = set()
        for yaw in (-32, -18, -6, 0, 6, 18, 32):
            a.susp.roll = yaw / 8
            poses.add(image(a, yaw))
        assert len(poses) == 7 and before == a.v
    print("OK 60 scocche, 420 pose, 6 trasferimenti, usura per lato, F4 e gamepad")


if __name__ == "__main__":
    checks()
