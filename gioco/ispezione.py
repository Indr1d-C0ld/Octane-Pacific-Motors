"""Pedana per osservare la stessa proiezione usata nella guida."""

from copy import deepcopy
from math import sin, cos, pi, radians, asin
import pygame as pg
from arte import R, L, E, C, T, s
import prospettiva, club, pneumatici, usura
from modelli import short
from motore import Run, day
from riviera import tail

modes = ("home", "gallery", "club", "start", "market", "boxes")


def start(p):
    origin = p.mode
    if origin == "gallery":
        v = p.demo_car
    elif origin == "club":
        v = club.vehicle_for(p.g, p.driver)
    elif origin == "boxes":
        v = p.parco.entry(p.g, p.choice)[0]
    elif origin in ("start", "market"):
        _, other, cars, *_ = day(deepcopy(p.g))
        v = other if origin == "start" else cars[p.choice]
    else:
        v = p.g["car"]
    return dict(
        original=deepcopy(v),
        damaged=False,
        origin=origin,
        car=Run(deepcopy(v)),
        auto=True,
        phase=0,
        angle=0,
        clock=0,
        brake=False,
        rolling=True,
    )


def event(b, k, d, dy):
    if k in (pg.K_ESCAPE, pg.K_F4):
        return True
    if d or dy:
        b["auto"] = False
        b["angle"] = max(-32, min(32, b["angle"] + d * 0.25 + dy * 4))
    if k == pg.K_TAB:
        b.update(auto=False, angle=0)
    if k in (pg.K_RETURN, pg.K_SPACE):
        if not b["auto"]:
            b["phase"] = asin(b["angle"] / 32)
        b["auto"] = not b["auto"]
    if k == pg.K_b:
        b["brake"] = not b["brake"]
    if k == pg.K_d:
        b["damaged"] = not b["damaged"]
        a = b["car"]
        a.v = deepcopy(b["original"])
        if b["damaged"]:
            a.speed = 42
            usura.impact(a, "wall", 1, 9)
            usura.impact(a, "wall", 1, 8)
            usura.add(a.v, "tail", 58)
            a.v["tail_side"] = 1
            pneumatici.damage(a.v, 3, 35, True)
            a.speed = 0
    if k == pg.K_r:
        b["rolling"] = not b["rolling"]


def step(b, dt):
    if b["auto"]:
        b["phase"] += dt * 0.98
        b["angle"] = round(128 * sin(b["phase"])) / 4
    a = b["car"]
    if b["rolling"]:
        b["clock"] += dt
        a.x += dt * 3.2
    a.steer_angle = radians(b["angle"] * 0.35)
    a.susp.roll = b["angle"] * 0.0625


def show(b):
    a = b["car"]
    v = a.v
    s.fill(1)
    R(0, 0, 480, 21, 17)
    T("PACIFIC  /  VISTA IN CORSA", 10, 6, 26)
    T(short(v), 240, 6, 11, center=True)
    T("#%05d" % v["serial"], 424, 6, 55)
    for j in range(10):
        R(0, 24 + j * 12, 480, 12, 16 + j // 3)
        R(0, 24 + j * 12, 480, 1, 2)
    for j in range(7):
        x = j * 76 + 11
        R(x, 24, 4, 120, 3)
        R(x + 1, 24, 1, 120, 6)
    for x in (19, 380):
        R(x, 32, 81, 6, 52)
        R(x + 2, 33, 77, 2, 57)
    for y in range(144, 194):
        R(0, y, 480, 1, 3 + (y - 144) // 19)
    E(11, 134, 458, 60, 0)
    E(12, 132, 456, 58, 8)
    E(13, 131, 454, 57, 1)
    E(18, 133, 444, 52, 3)
    for n in range(60):
        q = 2 * pi * n / 60 + radians(b["angle"])
        R(239 + 218 * cos(q), 158 + 25 * sin(q), 4, 2, 55 if n % 5 == 0 else 6)
    im = tail(a, b["clock"], b["brake"], radians(b["angle"]))
    prospettiva.place(im, 240, 172, 240)
    if b["damaged"]:
        T("SIMULAZIONE URTO", 240, 26, 40, center=True)
    R(0, 195, 480, 1, 7)
    T(("AUTO" if b["auto"] else "FERMA") + "   %+.2f GR" % b["angle"], 9, 201, 55)
    T(
        "STOP" if b["brake"] else "POSIZIONE",
        471 - (28 if b["brake"] else 57),
        201,
        40 if b["brake"] else 9,
    )
    for n in range(-32, 33, 2):
        R(240 + n * 3, 203, 1, 6 if not n % 8 else 3, 7)
    R(239 + b["angle"] * 3, 200, 3, 11, 26)
    T(
        "DANNI   SX %d%%   CODA %d%%   DX %d%%" % (v["left"], v["tail"], v["right"]),
        10,
        218,
        10,
    )
    T("RUOTE   " + ("IN MOTO" if b["rolling"] else "FERME"), 365, 218, 25)
    T("FRECCE 0.25 / 4 GR    INVIO OSCILLA    TAB CENTRA", 240, 236, 55, center=True)
    T("B STOP    R RUOTE    D SIMULA URTO    ESC INDIETRO", 240, 252, 11, center=True)
