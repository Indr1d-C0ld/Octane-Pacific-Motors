"""Cronometraggio A/B con vetture isolate e comandi di gara."""

from copy import deepcopy
import pygame as pg
import dinamica, pilota, club, sospensioni, rapporti
from motore import Run, day, ratios, torque_at, options, fit, repair
from arte import R, T, L, s
from modelli import short, models, mid
from livrea import car

modes = (
    "home",
    "club",
    "start",
    "parts",
    "market",
    "gallery",
    "body",
    "ratios",
    "setup",
    "tyres",
    "shelf",
    "boxes",
)
dt = 1 / 120


def start(p):
    g = deepcopy(p.g)
    name, rival, cars, weather, _ = day(g)
    a = g["car"]
    origin = p.mode
    skills = None
    label = "ANTEPRIMA"
    if origin in ("home", "start", "club"):
        if origin == "club":
            name = club.code(p.driver)
            rival = club.vehicle_for(g, p.driver)
        label = name
        skills = pilota.skills(p.driver if origin == "club" else None, name)
        b = rival
    elif origin == "boxes":
        ref = p.collection["pin"]
        if ref is None:
            ref = -1 if p.choice != -1 else 0
        if ref == p.choice or not g["garage"]:
            p.rimessa.note(p.collection, p.t, "SCEGLI UNA SECONDA AUTO PER F3")
            return
        a = p.parco.entry(g, ref)[0]
        b = p.parco.entry(g, p.choice)[0]
        label = "BOX #%05d" % b["serial"]
    elif origin == "shelf":
        w = p.magazzino
        state = p.shelf
        if state["confirm"]:
            return
        a = deepcopy(a)
        b = g["car"]
        if state["tab"]:
            msg = w.trade(g, state["index"], state["target"], "mount")
            if msg != "MONTAGGIO COMPLETATO":
                state["message"] = msg
                return
        else:
            crate, _, err = w.quote(g, state)
            if err:
                state["message"] = err
                return
            w.install(b, crate)
        label = "BANCO"
    elif origin == "market":
        b = cars[p.choice]
        label = "USATO"
    elif origin == "gallery":
        b = p.demo_car
        label = "COLLEZIONE"
    elif origin == "parts":
        b = deepcopy(a)
        if p.part == 6:
            repair(b, p.choice)
        else:
            fit(b, p.part, p.choice)
        label = p.parts[p.part]
    else:
        state = {
            "body": "booth_state",
            "ratios": "transmission",
            "tyres": "tyre_state",
            "setup": "ride",
        }
        bench = getattr(p, state[origin])
        if bench["confirm"] or bench.get("detail"):
            return
        if bench["origin"] == "gallery":
            a = p.demo_car
        if origin == "body":
            b = bench["trial"]
        elif origin == "setup":
            b = dict(a, suspension=list(bench["values"]))
        elif origin == "ratios":
            b = p.trasmissione.trial(a, bench)
        else:
            b = p.gommista.trial(a, bench)
        weather = "PIOGGIA" if bench.get("wet", weather == "PIOGGIA") else "SERENO"
    return dict(
        origin=origin,
        cars=deepcopy([a, b]),
        wet=weather == "PIOGGIA",
        label=label,
        skills=skills,
        driver=False,
        cache={},
        elapsed=0,
    )


def measure(v, wet, ratings=None):
    # Stesso rifornimento, gomme fredde. Tre prove indipendenti.
    def fresh():
        return Run(dict(deepcopy(v), fuel=10.0), wet)

    a = fresh()
    pilot = pilota.Driver(ratings) if ratings else None
    delay = round(pilot.delay / dt) if pilot else 0
    hundred = elapsed = None
    samples = []
    for j in range(4200):
        if j >= delay:
            a.tick(dt, pilot.gas(a, dt) if pilot else 1, False, True)
        if j % 12 == 0:
            samples.append(a.speed * 3.6)
        if hundred is None and a.speed * 3.6 >= 100:
            hundred = (j + 1) * dt
        if a.x >= 402:
            elapsed = (j + 1) * dt
            break
    brake = fresh()
    brake.speed = 100 / 3.6
    for _ in range(2400):
        brake.tick(dt, 0, 1, True)
        if not brake.speed:
            break
    curve = fresh()
    curve.speed = 80 / 3.6
    curve.susp.seed = 71
    available = 0
    for j in range(240):
        curve.susp.advance(curve.v, dt, (j + 1) * curve.speed * dt, 0, 0.7)
        if j >= 120:
            available += dinamica.lateral(curve) / 120
    return (
        hundred,
        elapsed,
        brake.x if not brake.speed else None,
        available,
        a.maxheat,
    ), samples


def event(b, k):
    if k in (pg.K_ESCAPE, pg.K_F3, pg.K_RETURN):
        return True
    if k == pg.K_f:
        b["wet"] = not b["wet"]
    if k == pg.K_x and b["skills"]:
        b["driver"] = not b["driver"]
    b["elapsed"] = 0


def show(b, t):
    s.fill(1)
    R(0, 0, 480, 17, 17)
    T("PACIFIC  /  CONFRONTO", 8, 4, 26)
    T("PIOGGIA" if b["wet"] else "ASCIUTTO", 177, 4, 55)
    T("B CON PILOTA" if b["driver"] else "STESSI COMANDI", 355, 4, 11)
    tests = []
    for i, v in enumerate(b["cars"]):
        x = 6 + 237 * i
        color = (55, 25)[i]
        key = (i, b["wet"], bool(i and b["driver"]))
        if key not in b["cache"]:
            b["cache"][key] = measure(v, b["wet"], b["skills"] if key[2] else None)
        result, samples = b["cache"][key]
        tests.append(result)
        R(x, 20, 231, 96, 2)
        T(
            (
                "AB"[i] + "  /  #" + str(v["serial"])
                if b["origin"] == "boxes"
                else "A  /  ATTUALE"
                if not i
                else "B  /  " + b["label"][:12]
            ),
            x + 5,
            23,
            color,
        )
        T(short(v), x + 225 - 6 * len(short(v)), 23, 11)
        s.set_clip((x, 33, 231, 48))
        for q in range(10):
            L(x + q * 24, 42, x + q * 24 - 12, 78, 3)
        R(x, 76, 231, 4, 4)
        car(v, x - 28, 77, t, t * 4, 4, zoom=min(0.68, 34 / models[mid(v)]["h"]))
        s.set_clip(None)
        T(
            "%d NM   %d KG   %s   %.2f"
            % (
                torque_at(v),
                dinamica.mass(dict(v, fuel=10)),
                options[2][v["rubber"]],
                ratios[v["axle"]],
            ),
            x + 5,
            83,
            10,
        )
        setup = sospensioni.spec(v)
        T(
            "MOLLE %d/%d   AMM %d/%d   -%d MM"
            % (setup[1], setup[2], setup[3], setup[4], setup[0]),
            x + 5,
            99,
            color,
        )
    for n, (label, fmt) in enumerate(
        zip(
            ("0-100 S", "402 M S", "100-0 M", "TENUTA G", "CALORE"),
            ("%.3f", "%.3f", "%.2f", "%.3f", "%.2f"),
        )
    ):
        y = 138 + 16 * n
        R(6, y, 235, 15, 2 if n % 2 == 0 else 3)
        a, c = [test[n] for test in tests]
        T(label, 12, y + 2, 10)
        for value, x, color in ((a, 85, 55), (c, 140, 25)):
            T(fmt % value if value is not None else "--", x, y + 2, color)
        if None not in (a, c):
            delta = c - a
            T(
                ("%+" + fmt[1:]) % delta,
                191,
                y + 2,
                8 if abs(delta) < 0.0005 else 55 if (delta > 0) == (n == 3) else 39,
            )
    T("PROVA       A        B       B - A", 11, 123, 9)
    R(248, 121, 225, 96, 0)
    T("VELOCITA KM/H    /    402 M", 255, 125, 9)
    sets = [b["cache"][i, b["wet"], bool(i and b["driver"])][1] for i in range(2)]
    length = max(map(len, sets))
    vmax = max(100, max(map(max, sets)))
    for x in range(254, 470, 21):
        L(x, 141, x, 210, 3)
    for y in range(141, 211, 17):
        L(254, y, 468, y, 3)
    for i, series in enumerate(sets):
        x, y = 254, 209
        for j, speed in enumerate(series):
            u, h = 254 + 214 * j / length, 209 - 67 * speed / vmax
            L(x, y, u, h, (55, 25)[i])
            x, y = u, h
    cursor = 254 + 214 * ((b["elapsed"] * 0.25) % 1)
    L(cursor, 141, cursor, 209, 10)
    tick = int((cursor - 254) * length / 214)
    for i, series in enumerate(sets):
        if tick < len(series):
            R(cursor - 1, 208 - 67 * series[tick] / vmax, 3, 3, (55, 25)[i])
    detail = "10 L PER AUTO    /    GOMME FREDDE    /    CAMBIO AUTO"
    if b["driver"]:
        detail = (
            "B    REAZIONE %.3f S     CURVA %d     TECNICA %d    /    PILOTA SUI 402 M"
            % (pilota.Driver(b["skills"]).delay, *b["skills"][1:])
        )
    T(detail, 240, 229, 11, center=True)
    R(0, 248, 480, 22, 17)
    T(
        "F METEO    " + ("X PILOTA B    " if b["skills"] else "") + "ESC INDIETRO",
        240,
        254,
        26,
        center=True,
    )
