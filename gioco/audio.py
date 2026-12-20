"""Motore a campioni. Stesso mix stereo per la partita e le catture a 30 fps."""

from pathlib import Path
import math
import acustica, ambiente
import numpy as np
import pygame as pg

from acustica import sat, RATE

ROOT = Path(__file__).parent


def music_file(name):
    path = ROOT / "suoni" / (name + ".ogg")
    alt = path.parent / "mt32" / path.name
    return alt if alt.is_file() else path


TRACKS = ("AUTO", "SOLO EFFETTI") + tuple(
    name
    for name in ("MSRBEG", "MSR2", "MSR21", "MSR24", "MSR20")
    if music_file(name).is_file()
)


class Engine:
    def __init__(self, live=True):
        with np.load(ROOT / "effetti.dat", allow_pickle=False) as data:
            self.bank = {k: data[k].astype(np.float32) / 32768 for k in data}
        self.muted = False
        self.inside = False
        self.actor = None
        self.field = ambiente.Field()
        self.choice = 0
        self.track = None
        self.intro = True
        self.suspended = False
        self.channel = None
        self.voices = [acustica.Voice(), acustica.Voice()]
        self.loops = {}
        self.wheel_phase = 0.0
        self.shots = []
        self.last = {}
        self.me = self.ai = None
        self.car = {}
        if live:
            try:
                pg.mixer.init(RATE, -16, 2, 512, allowedchanges=0)
                self.channel = pg.mixer.Channel(0)
            except pg.error:
                pass

    def cycle(self):
        self.choice = (self.choice + 1) % len(TRACKS)
        self.intro = False
        return TRACKS[self.choice]

    def music(self, mode, paused, won=False):
        if self.channel is None:
            return
        m = pg.mixer.music
        driving = mode in ("race", "trip", "ratios", "tyres", "audition")
        if self.muted or paused:
            if not self.suspended:
                m.pause()
                self.channel.stop()
                self.suspended = True
            return
        if self.suspended:
            m.unpause()
            self.suspended = False
        if mode != "home" or (self.track and not m.get_busy()):
            self.intro = False
        song = TRACKS[self.choice]
        if song == "AUTO":
            if driving:
                song = "SOLO EFFETTI"
            elif self.intro:
                song = "MSRBEG"
            elif mode in ("club", "club_car", "rival", "night", "registry", "contract"):
                song = "MSR24"
            elif mode in ("market", "sale", "bid", "boxes"):
                song = "MSR21"
            elif mode == "result" and won:
                song = "MSR20"
            else:
                song = "MSR2"
        if song not in TRACKS:
            song = "SOLO EFFETTI"
        if song != self.track:
            m.stop()
            self.track = song
            if song != "SOLO EFFETTI":
                try:
                    m.load(str(music_file(song)))
                except (pg.error, FileNotFoundError):
                    return
                m.play(0 if self.intro else -1, fade_ms=140)
        m.set_volume(0.32 if driving else 0.64)

    def hit(self, name, gain=1.0, pan=0.0):
        if not self.muted:
            self.shots.append((name, gain, pan, 0))

    def scene(self, actor, car=None):
        self.actor = actor
        self.me = actor.me if actor else None
        self.car = self.me.v if self.me else car or {}
        self.ai = getattr(actor, "ai", None) if getattr(actor, "j", True) else None
        current = {}
        for a in (self.me, self.ai):
            if a is None:
                continue
            pan, gain = (0, 1) if a is self.me else self.position()[:2]
            current[a] = (a.gear, a.cool)
            gear, cool = self.last.get(a, current[a])
            if gear != a.gear:
                self.hit("auto" if a.v["box"] == 3 else "shift", gain * 0.85, pan)
            if a.cool > cool and a.last_hit:
                side = a.v.get("drift", 0) * 0.55 if a is self.me else pan
                if a.last_hit == "bump":
                    self.hit("bump", gain * 0.75, side)
                elif a.last_hit == "wall":
                    self.hit("scrape", gain, side)
                    self.hit("bump", gain, side)
                elif a is self.me or a.last_hit != "rival":
                    self.hit("impact", gain * 1.35, side)
        self.last = current

    def ignite(self, v):
        self.shots.clear()
        self.voices[0] = acustica.Voice()
        if not self.muted and v.get("fuel", 1) > 0:
            name = acustica.starter(v)
            self.hit(name, 1.02)
            self.voices[0].start = len(self.bank[name]) / RATE - 0.12

    def position(self):
        dx = self.ai.x - self.me.x
        dy = self.ai.side - self.me.side
        d = math.sqrt(4 + dx * dx + dy * dy)
        radial = (self.ai.speed - self.me.speed) * dx / d
        return dy / d, 0.84 / (1 + d * 0.14), 343 / (343 + radial)

    def play(self, rpm, gas, rolling):
        ch = self.channel
        if ch is None or self.muted or self.suspended:
            if ch:
                ch.stop()
            self.shots.clear()
            return
        if ch.get_queue() is None:
            ch.queue(pg.mixer.Sound(buffer=self.samples(rpm, gas, rolling, 1536)))

    def samples(self, rpm, gas, rolling, n):
        out = np.zeros((n, 2), dtype=np.float32)
        targets = {}

        u = np.arange(1, n + 1) / n
        self.voices[0].render(
            self, targets, out, u, 0, self.car, rpm, gas, 1, 0, 1, self.me
        )
        a = self.ai
        if a:
            pan, gain, pitch = self.position()
            self.voices[1].render(
                self,
                targets,
                out,
                u,
                1,
                a.v,
                a.rpm,
                getattr(a, "throttle", 0),
                gain,
                pan,
                pitch,
                a,
            )
        else:
            self.voices[1].render(self, targets, out, u, 1, {}, 0, 0, 0, 0, 1, None)
        if self.me:
            ambiente.faults(self.me, 0, targets, 1, 0, 1)
        if a:
            ambiente.faults(a, 1, targets, gain, pan, pitch)
        if rolling:
            wet = self.me and self.me.wet
            targets[0, "rain" if wet else "road"] = (
                0.68 + rolling * 0.012,
                sat(rolling / 38)
                * ((0.52 if wet else 0.32) + 0.001 * self.car.get("wear", 0)),
                0,
            )
        if self.me:
            a = self.me
            deficit = a.v.get("deficit", (0, 0, 0, 0))
            loss = max(deficit)
            if loss and rolling:
                # Colpo di carcassa una volta per giro, sul lato della ruota peggiore.
                side = 0.67 if deficit.index(loss) % 2 else -0.67
                targets[0, "bump"] = (
                    0.8 + rolling * 0.01,
                    sat(loss / 2) * sat(rolling / 8),
                    side,
                )
            slide = max(
                a.spin * 0.28,
                (abs(a.vy) - 1.4) * 0.26,
                (getattr(a, "braking", 0) - 0.7) * 2 * sat(rolling / 9),
            )
            if slide > 0:
                targets[0, "skid"] = (
                    0.88 + rolling * 0.005,
                    sat(slide) * 0.68,
                    a.turn * 0.15,
                )
        for key in sorted(targets.keys() | self.loops.keys()):
            data = self.bank[key[1]]
            ratio, gain, pan = targets.get(key, (1, 0, 0))
            pos, old, left, right = self.loops.get(
                key, (len(data) * key[0] * 0.37, ratio, 0, 0)
            )
            at = pos + np.cumsum(old + (ratio - old) * u)
            i = at.astype(np.int64)
            frac = at - i
            x = data[i % len(data)] * (1 - frac) + data[(i + 1) % len(data)] * frac
            if key[1] == "bump":
                phase = self.wheel_phase + u * n * rolling / (RATE * math.tau * 0.32)
                self.wheel_phase = phase[-1] % 1
                x *= 0.12 + 0.84 * (0.5 + 0.5 * np.cos(math.tau * phase)) ** 6
            l = gain * math.sqrt(sat(1 - pan))
            r = gain * math.sqrt(sat(1 + pan))
            out[:, 0] += x * (left + u * (l - left))
            out[:, 1] += x * (right + u * (r - right))
            if gain:
                self.loops[key] = (at[-1] % len(data), ratio, l, r)
            else:
                del self.loops[key]
        active = []
        for name, gain, pan, pos in self.shots:
            data = self.bank[name]
            x = data[pos : pos + n] * gain
            out[: len(x), 0] += x * math.sqrt(sat(1 - pan))
            out[: len(x), 1] += x * math.sqrt(sat(1 + pan))
            if pos + n < len(data):
                active.append((name, gain, pan, pos + n))
        self.shots = active
        self.field.process(out, u, self.inside, self.actor, self.car)
        return (np.tanh(out * 1.35) * 27000).astype("<i2")
