"""Dimostrazione automatica della nuova gara, senza accesso al salvataggio."""

import subprocess, sys, tempfile, wave, os
from pathlib import Path

os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.argv.append("--foto")
import pacific as p
from audio import Engine

root = Path(__file__).resolve().parent
sound = Engine()
plan = {
    35: "1",
    70: "DOWN",
    85: "RIGHT",
    128: "RETURN",
    135: "ESCAPE",
    146: "2",
    165: "o",
    203: "RETURN",
    220: "ESCAPE",
    235: "3",
    250: "LEFT",
    295: "RETURN",
}
with tempfile.TemporaryDirectory(dir=root) as d:
    silent = d + "/raw.mp4"
    audio = d + "/sound.wav"
    cmd = [
        "ffmpeg",
        "-loglevel",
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
        "-",
        "-vf",
        "scale=1440:810:flags=neighbor",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        silent,
    ]
    with (
        wave.open(audio, "wb") as wav,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe,
    ):
        wav.setparams((2, 2, 44100, 0, "NONE", ""))
        frames = 0
        for f in range(3300):
            if f in plan:
                p.event(getattr(p.pg, "K_" + plan[f]))
            for _ in range(4):
                p.t += 1 / 120
                driving = p.mode == "race" and p.race.time >= 0
                brake = driving and p.race.me.speed > 36
                p.step(1 / 120, driving, brake)
            p.draw()
            if f in (60, 175, 267, 722):
                p.pg.image.save(
                    p.s,
                    str(
                        root
                        / {
                            60: "ponte.png",
                            175: "trattativa.png",
                            267: "partenza.png",
                            722: "passo.png",
                        }[f]
                    ),
                )
            pipe.stdin.write(p.pg.image.tobytes(p.s, "RGB"))
            sound.scene(p.race if driving else None, p.g["car"])
            wav.writeframes(
                sound.samples(
                    p.race.me.rpm if driving else 0,
                    driving and not brake,
                    p.race.me.speed if driving else 0,
                    1470,
                )
            )
            if p.mode == "result":
                frames += 1
                if frames == 65:
                    break
    assert pipe.returncode == 0 and frames
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            silent,
            "-i",
            audio,
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(root.parent / "Octane-Passo.mp4"),
        ],
        check=True,
    )
