"""Verifica degli strati, dei comandi e delle prove libere."""

import sys

sys.argv.append("--foto")
import pacific as p
from modelli import models, offer_models
from riviera import tail
from copy import deepcopy
from pathlib import Path
import pygame as pg


def frame():
    p.draw()
    assert p.s.get_bitsize() == 8 and len(p.s.get_palette()) == 256
    assert p.s.get_clip() == p.s.get_rect()
    return pg.image.tobytes(p.s, "P")


def samples():
    assert len(models) == 60
    assert len(set(m for d in range(1, 47) for m in offer_models(71, d))) == 58
    p.event(pg.K_l)
    state = deepcopy(p.g)
    seen = set()
    for i in range(len(models)):
        p.select(i)
        seen.add(frame())
        for key in ("h", "v", "p", "r", "f", "b"):
            p.event(ord(key))
        for j in range(80):
            p.step(1 / 120, 0, 0)
        frame()
        for key in ("h", "v", "p", "r", "f", "b"):
            p.event(ord(key))
        for j in range(80):
            p.step(1 / 120, 0, 0)
        p.event(pg.K_RETURN)
        assert p.practice
        frame()
        assert p.race.me.v["model"] == i
        tail(p.race.me, 1, True)
        p.race.me.v["wear"] = 99
        p.event(pg.K_ESCAPE)
        assert p.mode == "gallery" and p.g == state
    assert len(seen) == 60
    p.select(29)
    p.event(pg.K_e)
    before = frame()
    p.event(pg.K_SPACE)
    before = frame()
    for _ in range(30):
        p.step(1 / 120, 0, 0)
    assert frame() == before
    p.event(pg.K_RIGHT)
    assert frame() != before
    p.event(pg.K_TAB)
    p.event(pg.K_x)
    for _ in range(100):
        p.step(1 / 120, 0, 0)
    frame()
    assert p.bench_state["exploded"] == 1
    print("OK 60 profili, tre viste, prove isolate, pausa e avanzamento")


if __name__ == "__main__":
    samples()
