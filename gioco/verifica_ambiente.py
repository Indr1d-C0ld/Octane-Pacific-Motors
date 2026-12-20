"""Verifica di isolamento delle prove, risposta stereo e danni."""

from copy import deepcopy
import os, sys, subprocess
import numpy as np

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
sys.argv.append("--foto")
import pacific as p
from acustica import signature
from ambiente import Check, Field, space, faults
from audio import Engine, ROOT
from viaggio import Trip
import comandi, usura


def tests():
    p.g = p.fresh(71)
    p.migrate(p.g)
    v = p.g["car"]
    e = Engine(False)
    samples = set()
    assert len(set(map(signature, range(60)))) == 60
    for i in range(60):
        car = dict(v, model=i)
        e.scene(None, car)
        e.ignite(car)
        e.shots.clear()
        e.voices[0].start = 0
        e.loops.clear()
        samples.add(e.samples(3110, 0.8, 0, 2048).tobytes())
    assert len(samples) == 60
    for mode in ("home", "market", "club_car"):
        p.mode = mode
        p.choice = 0
        if mode != "club_car":
            p.event(p.pg.K_d)
        before = deepcopy(p.g)
        assert {"a", "F6"} <= {r[0] for r in comandi.menu(p)}
        p.event(p.pg.K_a)
        assert p.soundcheck
        for i in range(1082):
            p.step(1 / 120, 0, 0)
            if i % 80 == 0:
                p.draw()
        assert p.g == before and not p.soundcheck, (
            mode,
            p.soundcheck,
            [k for k in p.g if before.get(k) != p.g[k]],
        )
    trip = Trip(p.g, 0, 2, False)
    trip.me.x = 12
    lamp = space(trip)[0]
    trip.me.x = 24
    assert space(trip)[0] > lamp
    x = np.zeros((16000, 2), np.float32)
    x[0] = 1
    u = np.arange(1, len(x) + 1) / len(x)
    y = Field().process(x.copy(), u, False, trip, v)
    assert np.count_nonzero(y[500:]) == 18
    coast = Trip(deepcopy(p.g), 0, 0, False)
    assert (
        np.linalg.norm(Field().process(x.copy(), u, False, coast, v)[1:])
        < np.linalg.norm(y[1:]) * 0.2
    )
    field = Field()
    high = np.ones_like(x)
    high[::2] *= -1
    assert field.process(high, u, True, None, v)[-100:].std() < 0.3
    a = Check(v).me
    a.speed = 16
    a.braking = 0.8
    a.susp.vel[0] = 100
    a.throttle = 1
    a.lock = 0.1
    for j, key, name in [
        (6, "pads", "brake"),
        (7, "leak", "steam"),
        (8, "shock", "creak"),
        (4, "left", "rattle"),
        (5, "clutch", "scrape"),
        (3, "alignment", "skid"),
    ]:
        a.v[key] = 75
        targets = {}
        faults(a, 0, targets, 1, 0, 1)
        assert targets[0, name][1] > 0
        usura.fix(a.v, j)
        targets = {}
        faults(a, 0, targets, 1, 0, 1)
        assert (0, name) not in targets
    print("OK 60 segnali, 3 diagnosi isolate, abitacolo, archi, 6 guasti e riparazioni")


def demo():
    raw = []
    for inside in (False, True):
        for kind in (0, 2):
            g = p.fresh(71)
            p.migrate(g)
            r = Trip(g, 0, kind, False)
            e = Engine(False)
            e.inside = inside
            for i in range(120):
                a = r.me
                a.x = 210 + i * 23 / 30
                a.speed = 23
                e.scene(r)
                if i in (38, 81):
                    e.hit("shift", 1.3)
                raw.append(e.samples(3200, 0.55, 23, 1470))
            e.scene(None)
            for _ in range(6):
                raw.append(e.samples(0, 0, 0, 1470))
    for worn in (False, True):
        v = p.fresh(71)["car"]
        if worn:
            v.update(leak=67, shock=79, pads=86, left=68, clutch=65)
        r = Check(v)
        e = Engine(False)
        for i in range(270):
            for _ in range(4):
                r.step(1 / 120)
            e.scene(r)
            a = r.me
            raw.append(e.samples(a.rpm, a.throttle, a.speed, 1470))
        e.scene(None)
        for _ in range(6):
            raw.append(e.samples(0, 0, 0, 1470))
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "s16le",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-i",
            "-",
            "-b:a",
            "256k",
            str(ROOT.parent / "Octane-Abitacolo.mp3"),
        ],
        input=np.concatenate(raw).tobytes(),
        check=True,
    )


if __name__ == "__main__":
    tests()
    if "--demo" in sys.argv:
        demo()
