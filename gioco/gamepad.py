"""Lettura SDL, taratura per GUID e navigazione senza tastiera."""

from pathlib import Path
import json
import pygame as pg

try:
    from pygame._sdl2 import controller as ctl
except ImportError:
    ctl = None
import comandi
from arte import R, T, C, P, L, E

directions = ("UP", "DOWN", "LEFT", "RIGHT")
names = (
    "A",
    "B",
    "X",
    "Y",
    "LB",
    "RB",
    "BACK",
    "START",
    *directions,
    "SX",
    "SY",
    "LT",
    "RT",
)
prompts = (
    *names[:8],
    "CROCE SU",
    "CROCE GIU",
    "CROCE SINISTRA",
    "CROCE DESTRA",
    "LEVA A DESTRA",
    "LEVA IN BASSO",
    "GRILLETTO LT",
    "GRILLETTO RT",
)
standard = (0, 1, 2, 3, 9, 10, 4, 6, 11, 12, 13, 14)
default = {"dead": 16, "pedal": 6, "curve": 135, "rumble": 60, "enabled": 1}


def shape(value, dead, curve=100):
    x = max(0, min(1, (abs(value) * 100 - dead) / (100 - dead)))
    return (-1 if value < 0 else 1) * x ** (curve / 100)


def raw(j):
    state = {f"b{i}": j.get_button(i) for i in range(j.get_numbuttons())}
    for i in range(j.get_numaxes()):
        state[f"a{i}"] = j.get_axis(i)
    for i in range(j.get_numhats()):
        x, y = j.get_hat(i)
        state[f"h{i}x"] = x
        state[f"h{i}y"] = y
    return state


def mapped(state, bindings):
    data = {}
    for name, (code, base, sign) in bindings.items():
        value = (state.get(code, base) - base) * sign / (1 - sign * base)
        data[name] = max(-1 if name in ("SX", "SY") else 0, min(1, value))
    return data


class Pad:
    def __init__(self, path=None):
        self.path = path or Path(__file__).with_name("controller.json")
        self.profiles = {}
        try:
            records = json.loads(self.path.read_text())
            if isinstance(records, dict):
                self.profiles = records
        except (ValueError, OSError):
            pass
        self.j = self.c = None
        self.cfg = default.copy()
        self.page = ""
        self.previous = set()
        self.data = {}
        self.repeat = 0
        self.active = False
        self.ready = False
        self.row = 0
        self.notice = ""
        self.timer = 0
        self.disconnect = False
        self.focus = True
        self.unsupported = False
        try:
            pg.joystick.init()
        except pg.error:
            self.tell("SDL PAD NON DISPONIBILE")
            return
        if ctl:
            try:
                ctl.init()
            except pg.error:
                pass
        self.scan()

    def tell(self, msg):
        self.notice = msg
        self.timer = 2

    def scan(self, offset=0):
        if not pg.joystick.get_init():
            return
        n = pg.joystick.get_count()
        if self.j and not offset:
            return
        if not n:
            return
        index = 0
        if self.j:
            for i in range(n):
                if pg.joystick.Joystick(i).get_instance_id() == self.ident:
                    index = (i + offset) % n
        elif ctl and ctl.get_init():
            index = next((i for i in range(n) if ctl.is_controller(i)), 0)
        try:
            j = pg.joystick.Joystick(index)
            self.c = (
                ctl.Controller(index)
                if ctl and ctl.get_init() and ctl.is_controller(index)
                else None
            )
            self.unsupported = False
            self.j = j
            self.ident = j.get_instance_id()
            self.guid = j.get_guid()
            self.name = j.get_name().upper()[:37]
            self.cfg = default.copy()
            saved = self.profiles.get(self.guid, {})
            if isinstance(saved, dict):
                for key, lo, hi in self.settings():
                    x = saved.get(key)
                    if isinstance(x, int) and lo <= x <= hi:
                        self.cfg[key] = x
                if isinstance(saved.get("map"), dict):
                    try:
                        bindings = saved["map"]
                        if set(bindings) == set(names) and all(
                            isinstance(a, str)
                            and abs(b) <= 1
                            and c in (-1, 1)
                            and b * c < 1
                            for a, b, c in bindings.values()
                        ):
                            self.cfg["map"] = bindings
                    except (ValueError, TypeError):
                        pass
            self.ready = False
            self.previous = set()
            self.active = bool(self.cfg["enabled"])
            self.tell(
                "PAD  " + self.name
                if self.c or "map" in self.cfg
                else "JOYSTICK  /  F2 PER RIMAPPARE"
            )
        except pg.error:
            self.j = self.c = None

    def settings(self):
        return [
            ("enabled", 0, 1),
            ("dead", 0, 45),
            ("pedal", 0, 35),
            ("curve", 70, 220),
            ("rumble", 0, 100),
        ]

    def save(self):
        if not self.j:
            return
        self.profiles[self.guid] = self.cfg
        try:
            temp = self.path.with_suffix(".tmp")
            temp.write_text(json.dumps(self.profiles))
            temp.replace(self.path)
        except OSError:
            self.tell("PROFILO SOLO IN MEMORIA")

    def unplug(self):
        self.j = self.c = None
        self.disconnect = True
        self.previous = set()
        self.active = self.ready = False
        self.data = {}
        self.page = ""
        self.tell("PAD SCOLLEGATO    TASTIERA ATTIVA")

    def device(self, e):
        if e.type == pg.JOYDEVICEREMOVED and self.j and e.instance_id == self.ident:
            self.unplug()
            self.scan()
        elif e.type == pg.JOYDEVICEADDED:
            self.scan()
        elif e.type == pg.WINDOWFOCUSLOST:
            self.focus = False
            self.ready = False
        elif e.type == pg.WINDOWFOCUSGAINED:
            self.focus = True

    def read(self):
        if "map" in self.cfg:
            return mapped(raw(self.j), self.cfg["map"])
        if self.c:
            d = {key: self.c.get_button(i) for key, i in zip(names, standard)}
            for k, i in zip(names[-4:], (0, 1, 4, 5)):
                d[k] = self.c.get_axis(i) / 32767
            return d
        # Joystick generico. Nessun asse non identificato deve far partire la vettura.
        r = raw(self.j)
        d = {key: r.get(f"b{i}", 0) for i, key in enumerate(names[:8])}
        d.update(
            SX=r.get("a0", 0), SY=r.get("a1", 0), LT=r.get("b8", 0), RT=r.get("b9", 0)
        )
        for key, code, sign in zip(directions, ("y", "y", "x", "x"), (1, -1, -1, 1)):
            d[key] = r.get("h0" + code, 0) * sign
        return d

    def buzz(self, strength=0.5):
        if self.unsupported and strength == 1:
            return
        if not self.j or not self.cfg["rumble"] or not self.cfg["enabled"]:
            return
        power = strength * self.cfg["rumble"] / 100
        try:
            if not (self.c or self.j).rumble(power, power * 0.65, 150):
                self.unsupported = True
                self.tell("VIBRAZIONE NON DISPONIBILE")
        except (AttributeError, pg.error):
            pass

    def learn(self):
        self.page = "learn"
        self.cancel_time = 0
        self.bindings = {}
        self.base = None
        self.release = True
        self.still = 0

    def capture(self, dt):
        state = raw(self.j)
        if sum(v for k, v in state.items() if k.startswith("b")) >= 2:
            self.cancel_time += dt
            if self.cancel_time >= 1:
                self.open("settings")
                self.ready = False
            return
        self.cancel_time = 0
        if self.base is None:
            if any(v for k, v in state.items() if not k.startswith("a")):
                return
            self.still += dt
            if self.still > 0.35:
                self.base = state
            return
        delta = {k: x - self.base[k] for k, x in state.items()}
        code = max(delta, key=lambda k: abs(delta[k]), default=None)
        if not code:
            return
        if self.release:
            self.still = self.still + dt if abs(delta[code]) < 0.24 else 0
            if self.still > 0.18:
                self.release = False
            return
        if abs(delta[code]) < 0.65:
            return
        name = names[len(self.bindings)]
        sign = 1 if delta[code] > 0 else -1
        binding = [code, self.base[code], sign]
        if binding in self.bindings.values() or (
            name in ("SX", "SY") and not code.startswith("a")
        ):
            return
        self.bindings[name] = binding
        self.release = True
        self.still = 0
        if len(self.bindings) == len(names):
            self.cfg["map"] = self.bindings
            self.save()
            self.open("settings")
            self.ready = False
            self.tell("MAPPATURA SALVATA")

    def open(self, page):
        if self.page and not page:
            self.ready = False
        self.page = page
        self.row = 0
        self.repeat = 0

    def drive(self):
        if (
            not (self.ready and self.focus and self.j and self.cfg["enabled"])
            or self.page
        ):
            return 0, 0, 0
        x = self.data
        turn = shape(x["SX"], self.cfg["dead"], self.cfg["curve"])
        gas = shape(x.get("RT", 0), self.cfg["pedal"])
        brake = shape(x.get("LT", 0), self.cfg["pedal"])
        return (
            max(gas, int("A" in self.previous)),
            max(brake, int("B" in self.previous)),
            int("RIGHT" in self.previous) - int("LEFT" in self.previous) or turn,
        )

    def poll(self, p, dt):
        self.timer = max(0, self.timer - dt)
        if not self.focus or not self.j or (not self.cfg["enabled"] and not self.page):
            return
        try:
            if self.page == "learn":
                self.capture(dt)
                return
            self.data = d = self.read()
        except pg.error:
            self.unplug()
            return
        held = {k for k in names[:12] if d[k] > 0.5}
        driving = p.mode == "race" or (p.mode == "trip" and not p.trip.result)
        if not driving or self.page or p.paused:
            for k, val in zip(directions, (-d["SY"], d["SY"], -d["SX"], d["SX"])):
                if val > (0.4 if k in self.previous else 0.63):
                    held.add(k)
        if driving and (
            abs(d["SX"]) > 0.3 or d.get("RT", 0) > 0.12 or d.get("LT", 0) > 0.12
        ):
            self.active = True
        if not self.ready:
            self.previous = set()
            self.ready = not held and all(
                d.get(key, 0) <= self.cfg["pedal"] / 100 for key in ("LT", "RT")
            )
            return
        pressed = held - self.previous
        self.previous = held
        self.repeat -= dt
        if pressed:
            self.repeat = 0.37
        elif self.repeat <= 0 and (self.page or not driving):
            pressed = held.intersection(directions)
            self.repeat = 0.115
        for button in ("BACK", "START", "B", "A", "X", "Y", "LB", "RB", *directions):
            if button in pressed:
                self.active = True
                return self.button(p, button)

    def button(self, p, k):
        if self.page:
            if k in ("B", "BACK", "START"):
                self.open("")
                return
            if self.page == "quit":
                if k == "Y":
                    return "QUIT"
                return
            if self.page == "settings":
                self.configure(k)
                return
            rows = comandi.menu(p)
            self.row = (
                self.row + {"UP": -1, "DOWN": 1, "LEFT": -5, "RIGHT": 5}.get(k, 0)
            ) % len(rows)
            if k == "A":
                cmd = rows[self.row][0]
                self.open(
                    "quit" if cmd == "QUIT" else "settings" if cmd == "F2" else ""
                )
                if not self.page:
                    return cmd
            return
        if k == "BACK":
            self.open("menu")
        elif k in directions:
            return k
        elif k == "START" and p.mode not in ("race", "trip"):
            self.open("settings")
        elif k == "START" and p.paused:
            return "ESCAPE"
        else:
            return comandi.shortcuts(p).get(k, (None,))[0]

    def configure(self, k):
        self.row = (self.row + (k == "DOWN") - (k == "UP")) % 8
        delta = (k == "RIGHT") - (k == "LEFT")
        if self.row == 0 and delta:
            self.scan(delta)
        if not self.j:
            return
        if 1 <= self.row <= 5:
            key, lo, hi = self.settings()[self.row - 1]
            if delta or (k == "A" and key == "enabled"):
                self.cfg[key] = (
                    1 - self.cfg[key]
                    if key == "enabled"
                    else min(
                        hi, max(lo, self.cfg[key] + delta * (5 if self.row >= 4 else 1))
                    )
                )
                self.save()
            if key == "rumble" and (delta or k == "A"):
                self.buzz(1)
        if self.row == 6 and k == "A":
            self.learn()
        if self.row == 7 and k == "Y":
            self.cfg = default.copy()
            self.save()
            self.ready = False

    def keyboard(self, p, key):
        if self.page == "learn":
            if key == pg.K_ESCAPE:
                self.open("settings")
                self.ready = False
            return
        if key == pg.K_F2:
            self.open("" if self.page == "settings" else "settings")
            return
        if self.page:
            k = {
                pg.K_ESCAPE: "B",
                pg.K_RETURN: "A",
                pg.K_y: "Y",
                **{comandi.key(d): d for d in directions},
            }.get(key)
            if k:
                return self.button(p, k)
            return
        self.active = False
        return key

    def overlay(self, p):
        if self.page == "menu":
            rows = comandi.menu(p)
            R(105, 10, 270, 249, 0)
            R(107, 12, 266, 245, 3)
            R(107, 12, 266, 31, 50)
            T("COMANDI", 118, 18, 56, 2, False, True)
            T("%02d / %02d" % (self.row + 1, len(rows)), 303, 24, 11)
            start = max(0, min(self.row - 4, len(rows) - 10))
            for n, (cmd, name) in enumerate(rows[start : start + 10]):
                y = 46 + n * 18
                selected = n + start == self.row
                R(111, y, 258, 17, 25 if selected else 1)
                T(name, 121, y + 4, 0 if selected else 11)
                T(
                    {"RETURN": "INVIO", "ESCAPE": "ESC", "SPACE": "SPAZIO"}.get(
                        cmd, cmd.upper()
                    ),
                    318,
                    y + 4,
                    1 if selected else 55,
                )
            T("A SCEGLI    B CHIUDI    < > PAGINA", 240, 236, 11, 1, True)
        elif self.page == "quit":
            R(55, 106, 370, 59, 1)
            T("USCIRE DA OCTANE?", 240, 114, 25, 2, True)
            T("Y ESCI       B ANNULLA", 240, 144, 11, 1, True)
        elif self.page:
            settings_view(self)
        elif self.active and self.cfg["enabled"]:
            drive = p.mode == "race" or (p.mode == "trip" and not p.trip.result)
            if not drive or p.paused:
                hints = ["%s %s" % (k, v[1]) for k, v in comandi.shortcuts(p).items()]
                while len("  ".join(hints)) > 57:
                    hints.pop()
                R(0, 254, 480, 16, 0)
                T("  ".join(hints), 6, 257, 55)
                T("BACK AZIONI", 403, 257, 25)
            elif drive:
                R(0, 252, 480, 18, 0)
                actor = p.race if p.mode == "race" else p.trip
                info = (
                    " Y AIUTO " + ("SI" if actor.assist else "NO")
                    if p.mode == "trip" or actor.route
                    else ""
                )
                T(
                    "RT GAS  LT FRENO  LB RB MARCE  X "
                    + (
                        "SOSTA "
                        if p.mode == "trip" and actor.traffic.available(actor)
                        else "CAMBIO "
                    )
                    + info
                    + ("  START ESCI" if p.practice else "  START PAUSA"),
                    240,
                    257,
                    55,
                    1,
                    True,
                )
        if (
            self.j
            and self.cfg["enabled"]
            and not self.ready
            and not self.page
            and self.focus
        ):
            R(105, 0, 270, 15, 0)
            T("RILASCIA I COMANDI DEL PAD", 240, 2, 25, 1, True)
        elif self.timer > 0 and self.page != "learn":
            R(91, 0, 298, 15, 0)
            T(self.notice, 240, 2, 26, 1, True)


def pad_art(p):
    def lit(k):
        return k in p.previous

    for x, k in [(264, "LB"), (400, "RB")]:
        R(x, 68, 51, 14, 9 if lit(k) else 5)
        R(x + 3, 66, 45, 2, 10)
        T(k, x + 25, 68, 1 if lit(k) else 11, 1, True)
    for shade, dy in [(0, 6), (5, 1), (3, 3), (2, 5)]:
        P(
            shade,
            (264, 77 + dy),
            (450, 77 + dy),
            (471, 171 + dy),
            (463, 183 + dy),
            (436, 187 + dy),
            (399, 153 + dy),
            (315, 153 + dy),
            (279, 187 + dy),
            (253, 183 + dy),
            (245, 171 + dy),
        )
        for x in (296, 420):
            C(x, 106 + dy, 39, shade)
    for x, y, sx, sy in [
        (293, 106, p.data.get("SX", 0), p.data.get("SY", 0)),
        (387, 145, 0, 0),
    ]:
        for r, c in [(21, 5), (20, 0), (17, 1)]:
            C(x, y, r, c)
        x += round(7 * sx)
        y += round(7 * sy)
        for r, c in [(13, 0), (12, 7), (11, 4), (8, 3)]:
            C(x, y, r, c)
        L(x - 4, y - 10, x + 4, y - 10, 10)
    for x, y, k, c in [
        (427, 127, "A", 54),
        (446, 108, "B", 38),
        (408, 108, "X", 116),
        (427, 89, "Y", 25),
    ]:
        C(x, y + 1, 11, 0)
        C(x, y, 9, 12 if lit(k) else c)
        T(k, x, y - 5, 0, 1, True)
    C(331, 146, 21, 0)
    R(314, 141, 34, 11, 6)
    R(326, 129, 11, 34, 6)
    for k, (dx, dy) in zip(directions, ((0, -1), (0, 1), (-1, 0), (1, 0))):
        R(328 + 11 * dx, 143 + 11 * dy, 6, 6, 12 if lit(k) else 2)
    for x, k in [(324, "BACK"), (377, "START")]:
        E(x, 101, 17, 9, 25 if lit(k) else 7)
    C(358, 98, 15, 0)
    C(358, 98, 13, 53 if p.j else 5)
    T("O", 358, 90, 11, 2, True, True)
    T("BACK    START", 359, 115, 9, 1, True)
    for x, k, c in [(247, "LT", 39), (364, "RT", 55)]:
        value = shape(p.data.get(k, 0), p.cfg["pedal"])
        T("%s  %3d%%" % (k, round(value * 100)), x, 201, 11)
        R(x, 215, 100, 6, 3)
        R(x, 215, round(100 * value), 6, c)
        for j in range(10):
            R(x + j * 10, 215, 1, 6, 1)


def settings_view(p):
    R(0, 0, 480, 270, 0)
    for y in range(32, 233, 4):
        R(0, y, 480, 2, 1)
    T("CONTROLLER", 10, 6, 55, 2, False, True)
    T("OCTANE   /   GARAGE", 462 - 112, 11, 25)
    R(0, 29, 480, 2, 52)
    T(p.name if p.j else "NESSUN PAD  /  COLLEGA UN CONTROLLER", 11, 37, 11)
    T(
        "PERSONALE"
        if "map" in p.cfg
        else "SDL GAMEPAD"
        if p.c
        else "JOYSTICK"
        if p.j
        else "TASTIERA",
        353,
        37,
        26,
    )
    pad_art(p)
    if p.page == "learn":
        T("TARATURA  %02d / 16" % (len(p.bindings) + 1), 14, 76, 25)
        T(
            "RILASCIA I COMANDI" if p.release else prompts[len(p.bindings)],
            14,
            103,
            55,
            2,
        )
        T("PREMI A FONDO E RILASCIA", 14, 151, 9)
        T("ESC O DUE TASTI PER 1 S", 14, 181, 9)
        T("PER ANNULLARE", 14, 195, 9)
    else:
        vals = [
            "<  %d PAD  >" % (pg.joystick.get_count() if pg.joystick.get_init() else 0),
            "SI" if p.cfg["enabled"] else "NO",
            *[str(p.cfg[k]) + "%" for k in ("dead", "pedal", "curve", "rumble")],
            "A",
            "Y",
        ]
        for n, label in enumerate(
            (
                "DISPOSITIVO",
                "ATTIVO",
                "ZONA MORTA",
                "SOGLIA PEDALI",
                "CURVA STERZO",
                "VIBRAZIONE",
                "RIMAPPA",
                "RIPRISTINA",
            )
        ):
            y = 58 + 21 * n
            R(8, y, 223, 20, 25 if p.row == n else 2)
            T(label, 15, y + 5, 0 if p.row == n else 11)
            T(vals[n], 151, y + 5, 0 if p.row == n else 55)
    T(
        "RT GAS   LT FRENO   LB RB MARCE   X CAMBIO   Y AIUTO   START PAUSA",
        240,
        235,
        9,
        1,
        True,
    )
    T(
        "SU GIU VOCE    < > REGOLA    A INVIO    B ESC    BACK AZIONI",
        240,
        253,
        55,
        1,
        True,
    )
