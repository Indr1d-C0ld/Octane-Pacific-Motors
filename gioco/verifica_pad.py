"""Simula due periferiche nel sottosistema SDL del processo di prova."""

import ctypes as ct, os, tempfile, sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = os.environ["SDL_AUDIODRIVER"] = "dummy"
from verifica_modelli import pg, p, frame, deepcopy
import gamepad, comandi

pg.display.init()
pg.display.set_mode((480, 270))
sdl = ct.CDLL(pg.base.__file__)
sdl.SDL_JoystickOpen.restype = ct.c_void_p


def pump(dt=0.016):
    for e in pg.event.get():
        pad.device(e)
    return pad.poll(p, dt)


def attach(kind):
    global stick, idx
    idx = sdl.SDL_JoystickAttachVirtual(kind, 6, 15, 1)
    assert idx >= 0
    stick = ct.c_void_p(sdl.SDL_JoystickOpen(idx))
    pump()
    if pad.ident != pg.joystick.Joystick(idx).get_instance_id():
        pad.scan(idx)
        pump()
    assert pad.j and pad.ready


def axis(i, x):
    assert sdl.SDL_JoystickSetVirtualAxis(stick, i, x) == 0


def btn(i, x):
    assert sdl.SDL_JoystickSetVirtualButton(stick, i, x) == 0


def hat(x):
    assert sdl.SDL_JoystickSetVirtualHat(stick, 0, x) == 0


def press(name):
    i = gamepad.standard[gamepad.names.index(name)]
    btn(i, 1)
    cmd = pump()
    if cmd:
        p.event(comandi.key(cmd))
    frame()
    pad.overlay(p)
    btn(i, 0)
    pump()


def photo(name):
    frame()
    pad.timer = 0
    pad.overlay(p)
    if "--foto-pad" in sys.argv:
        pg.image.save(p.s, str(Path(__file__).with_name(name + ".png")))


def detach():
    sdl.SDL_JoystickClose(stick)
    assert sdl.SDL_JoystickDetachVirtual(idx) == 0
    pump()
    assert pad.disconnect and pad.drive() == (0, 0, 0)
    pad.disconnect = False


def analog():
    for kind in range(3):
        speeds = []
        for gas in (0.25, 0.5, 1.0):
            g = deepcopy(p.g)
            if kind == 0:
                r = p.Race(g, 0)
            elif kind == 1:
                r = p.viaggio.Trip(g, 0, 0, False)
            else:
                assert p.notte.setup(g)
                r = p.notte.Heat(g)
                r.ticks = 120 + round(r.delay * 120)
            r.time = 1
            for _ in range(90):
                r.tick(1 / 120, gas, 0, True, 0)
            speeds.append(round(r.me.speed, 4))
        print(kind, speeds)
        assert speeds[2] > speeds[1] > speeds[0]


with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "test.json"
    pad = gamepad.Pad(path)
    attach(1)
    assert pad.c
    press("START")
    assert pad.page == "settings"
    press("DOWN")
    press("DOWN")
    press("RIGHT")
    assert pad.cfg["dead"] == 17
    axis(0, -19500)
    axis(5, 17000)
    axis(4, -15600)
    btn(10, 1)
    pump()
    photo("controller")
    btn(10, 0)
    axis(0, 0)
    axis(4, -32768)
    axis(5, -32768)
    pump()
    press("B")
    press("BACK")
    photo("azioni")
    assert pad.page == "menu"
    press("DOWN")
    press("A")
    assert p.mode == "club"
    press("B")
    press("Y")
    assert p.mode == "body"
    press("RIGHT")
    press("A")
    assert p.booth_state["confirm"]
    press("B")
    press("B")
    assert p.mode == "home"
    for k in ("RIGHT", "RIGHT", "A", "A"):
        press(k)
    assert p.mode == "race"
    axis(0, 3000)
    axis(5, 0)
    pump()
    gas, brake, steer = pad.drive()
    assert 0.46 < gas < 0.48 and not brake and not steer
    axis(0, -32768)
    axis(5, 32767)
    axis(4, 32767)
    pump()
    assert pad.drive() == (1, 1, -1)
    axis(0, 0)
    axis(5, -32768)
    axis(4, -32768)
    pump()
    if p.auto:
        press("X")
    press("RB")
    assert p.race.me.gear == 1
    press("START")
    assert p.paused
    press("START")
    assert not p.paused
    detach()
    attach(1)
    assert pad.cfg["dead"] == 17
    detach()
    p.mode = "home"
    attach(0)
    assert not pad.c
    pad.learn()
    pump(0.4)
    pump(0.3)
    for i in range(16):
        if i < 8:
            btn(i, 1)
        elif i < 12:
            hat([1, 4, 8, 2][i - 8])
        else:
            axis(i - 12, 32767)
        pump()
        if i < 8:
            btn(i, 0)
        elif i < 12:
            hat(0)
        else:
            axis(i - 12, 0)
        pump(0.25)
    assert pad.page == "settings" and len(pad.cfg["map"]) == 16
    pad.open("")
    pump()
    axis(3, 16384)
    pump()
    assert 0.46 < pad.drive()[0] < 0.48
    detach()
    analog()
    print("OK SDL GameController, joystick generico, 16 ingressi, profili, menu, guida")

# Il ciclo interattivo deve bloccare la gara se il ricevitore sparisce.
p.mode = "home"
p.idx = 2
p.paused = False
attach(1)
events = pg.event.get
counter = 0


def feed():
    global counter
    counter += 1
    if counter in (3, 6):
        btn(0, 1)
    if counter in (4, 8):
        btn(0, 0)
    if counter == 10:
        assert p.mode == "race" and not p.paused
        sdl.SDL_JoystickClose(stick)
        assert sdl.SDL_JoystickDetachVirtual(idx) == 0
    if counter == 12:
        assert p.paused
        pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
    if counter == 14:
        pg.event.post(pg.event.Event(pg.QUIT))
    return events()


pg.event.get = feed
try:
    p.play()
finally:
    pg.event.get = events
assert p.mode == "race" and not p.paused
print("OK disconnessione in gara e ripresa da tastiera")
