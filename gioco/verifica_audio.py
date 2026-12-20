"""Verifica offline e demo realizzata dal mixer del gioco."""

import os, sys, subprocess

os.environ.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")
import numpy as np
from audio import Engine, ROOT, RATE, TRACKS, pg, music_file
from motore import fresh, migrate, Race, usura

g = fresh(71)
migrate(g)
r = Race(g, 0)
a = r.me
e = Engine()
assert pg.mixer.get_init() == (RATE, -16, 2)
assert len(e.bank) == 33
for track in TRACKS[2:]:
    assert pg.mixer.Sound(str(music_file(track))).get_length() > 7
    mid = ROOT / "suoni/mt32" / (track + ".mid")
    if mid.exists():
        assert mid.read_bytes().startswith(b"MThd")
e.music("home", False)
assert e.track == ("MSRBEG" if "MSRBEG" in TRACKS else "SOLO EFFETTI")
e.music("race", False)
assert e.track == "SOLO EFFETTI"
for name in TRACKS[1:]:
    assert e.cycle() == name
    e.music("race", False)
    assert e.track == name
e.muted = True
e.music("race", False)
assert not pg.mixer.music.get_busy()
e.muted = False
e.music("race", False)
assert bool(pg.mixer.music.get_busy()) == (len(TRACKS) > 2)
e.scene(r)
e.play(920, 0, 0)
assert e.channel.get_busy()
pg.mixer.quit()


def sample():
    s = Engine(False)
    s.scene(r)
    return s.samples(2350, 0.8, 31, 4096)


a.wet = False
dry = sample()
assert np.abs(dry[:, 0] - dry[:, 1]).mean() > 30
a.wet = True
assert not np.array_equal(dry, sample())
a.wet = False
a.v["damage"] = 85
assert not np.array_equal(dry, sample())
a.v["damage"] = 0
e = Engine(False)
e.scene(r)
a.shift(1)
e.scene(r)
e.scene(r)
assert len(e.shots) == 1
usura.impact(a, "wall")
e.scene(r)
e.scene(r)
assert len(e.shots) == 3
print(f"OK stereo, 33 effetti, {len(TRACKS)-2} brani locali, meteo, danni, rivale e cambiata")
if "--demo" in sys.argv:
    g = fresh(71)
    migrate(g)
    r = Race(g, 0)
    a = r.me
    a.v["box"] = 0
    e = Engine(False)
    buf = []
    for f in range(30 * 26):
        t = f / 30
        if t < 3:
            e.scene(None, a.v)
            rpm = 925 + 2100 * max(0, 1 - abs(t - 2) * 2)
            gas = int(rpm > 950)
            speed = 0
        elif t < 23:
            if f == 90:
                r.time = 0
            if f == 510:
                a.wet = True
            if f == 590:
                usura.impact(a, "wall", 1, 5)
            if f == 625:
                usura.impact(a, "barrel", -1)
            for _ in range(4):
                if t < 16:
                    r.tick(1 / 120, 1, 0, True)
                else:
                    a.tick(1 / 120, 0, t >= 18, True)
            if t >= 16:
                r.ai.x += r.ai.speed / 30
            e.scene(r)
            rpm, gas, speed = a.rpm, a.throttle, a.speed
        else:
            e.scene(None)
            rpm = gas = speed = 0
            if f == 722:
                e.hit("tools")
        buf.append(e.samples(rpm, gas, speed, 1470))
    data = np.concatenate(buf)
    print("RMS", data.astype(float).std(), "picco", np.max(abs(data)))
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
            str(ROOT.parent / "Octane-Effetti.mp3"),
        ],
        input=data.tobytes(),
        check=True,
    )
