"""Confronto acustico ripetibile, senza usare il salvataggio della stagione."""

import sys, os, subprocess, tempfile
from copy import deepcopy
from pathlib import Path
import numpy as np

os.environ.update(SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy")
sys.argv.append("--foto")
import pacific as p
from audio import Engine, ROOT
from acustica import profile, pull, Voice
from magazzino import initial, quote, install
from motore import fresh, configure, migrate
import comandi


def setup(i):
    g = fresh(71)
    migrate(g)
    configure(g["car"], i)
    return g


def test():
    e = Engine(False)
    voices = set()
    signatures = set()
    count = 0
    for model in range(60):
        car = setup(model)["car"]
        e.scene(None, car)
        assert e.samples(950, 0, 0, 512).std() > 90
    for model in [37, 29, 46, 50]:
        g = setup(model)
        b = initial(g)
        for block in range(3):
            for m in range(9):
                for c in range(4):
                    b.update(e=block, m=m, c=c)
                    crate, _, err = quote(g, b)
                    if err:
                        continue
                    v = dict(g["car"])
                    install(v, crate)
                    f, idx, feed, carb = profile(v)
                    assert (idx, feed, carb) == (block, m, c)
                    count += 1
                    voices.add((f, idx))
                    e.scene(None, v)
                    e.loops.clear()
                    e.shots.clear()
                    e.voices[0] = Voice()
                    data = e.samples(3800, 1, 0, 4096)
                    signatures.add(data.tobytes())
                    assert ((0, "blower") in e.loops) == (m == 8)
                    assert e.voices[0].pulses == (3 if not block else 4)
    assert len(voices) == 12 and count == 110
    assert len(signatures) == count, len(signatures)
    p.g = setup(46)
    before = deepcopy(p.g)
    p.mode = "home"
    p.event(p.pg.K_b)
    assert {"a", "s"} <= {r[0] for r in comandi.menu(p)}
    assert comandi.shortcuts(p)["RB"][0] == "a"
    p.shelf.update(e=2, m=8, c=3)
    p.event(p.pg.K_a)
    assert p.shelf["listen"]["unit"]["m"] == 8
    p.event(p.pg.K_SPACE)
    p.step(0.2, 0, 0)
    assert not p.shelf["elapsed"]
    p.event(p.pg.K_s)
    p.draw()
    assert p.shelf["listen"]["torque"] == p.g["car"]["torque"]
    for _ in range(850):
        p.step(1 / 120, 0, 0)
    assert "listen" not in p.shelf
    p.shelf.update(e=0, m=8)
    p.event(p.pg.K_a)
    assert "listen" not in p.shelf and p.shelf["message"]
    assert before == p.g
    v = dict(p.g["car"], cam=2)
    e.scene(None, v)
    e.shots.clear()
    e.samples(5300, 1, 0, 1470)
    for _ in range(4):
        e.samples(5000, 0, 0, 1470)
    assert [s[0] for s in e.shots] == ["lift", "pop"]
    print(
        "OK 60 auto, 12 profili, 110 configurazioni, confronto senza acquisto, rilascio"
    )


def demo():
    e = Engine(False)
    with tempfile.TemporaryDirectory() as tmp:
        pcm = Path(tmp) / "motori.pcm"
        raw = Path(tmp) / "motori.rgb"
        with pcm.open("wb") as audio, raw.open("wb") as video:
            for model, block, m, c in [
                (50, 0, 0, 0),
                (29, 1, 1, 1),
                (46, 2, 3, 2),
                (37, 2, 8, 3),
            ]:
                p.g = setup(model)
                p.g["car"].update(cam=2 if m == 8 else 0, pipes=2 if m == 8 else 0)
                p.mode = "home"
                p.event(p.pg.K_b)
                p.shelf.update(e=block, m=m, c=c)
                p.event(p.pg.K_a)
                v = p.shelf["listen"]
                e.scene(None, v)
                e.ignite(v)
                for frame in range(210):
                    p.draw()
                    video.write(p.pg.image.tobytes(p.s, "RGB"))
                    audio.write(e.samples(*pull(frame / 30), 0, 1470))
                    for _ in range(4):
                        p.step(1 / 120, 0, 0)
                for _ in range(9):
                    video.write(p.pg.image.tobytes(p.s, "RGB"))
                    audio.write(e.samples(0, 0, 0, 1470))
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "480x270",
                "-r",
                "30",
                "-i",
                str(raw),
                "-f",
                "s16le",
                "-ar",
                "44100",
                "-ac",
                "2",
                "-i",
                str(pcm),
                "-vf",
                "scale=1440:810:flags=neighbor",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "16",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-movflags",
                "+faststart",
                str(ROOT.parent / "Octane-Voci.mp4"),
            ],
            check=True,
        )


if __name__ == "__main__":
    test()
    if "--demo" in sys.argv:
        demo()
