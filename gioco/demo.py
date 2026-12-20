import sys, subprocess

sys.argv.append("--foto")
import pacific as p
from pygame import image
from pathlib import Path

out = Path(__file__).parent.parent / "Octane.mp4"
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
    "-movflags",
    "+faststart",
    str(out),
]
plan = {
    45: "1",
    61: "DOWN",
    78: "RIGHT",
    105: "RETURN",
    130: "ESCAPE",
    150: "2",
    175: "RIGHT",
    206: "RIGHT",
    237: "ESCAPE",
    244: "3",
    282: "RETURN",
}
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
    for f in range(940):
        if f in plan:
            p.event(getattr(p.pg, "K_" + plan[f]))
        for _ in range(4):
            p.t += 1 / 120
            p.step(1 / 120, p.race is not None and p.race.time >= 0, False)
        p.draw()
        pipe.stdin.write(image.tobytes(p.s, "RGB"))
assert p.mode == "result" and pipe.returncode == 0
