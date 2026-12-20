"""Sequenze delle ruote in Lib2. La superficie di destinazione usa la palette di OCTANE."""

from pathlib import Path
import json, zlib
from functools import lru_cache
import pygame as pg
import arte

sets = json.loads(zlib.decompress(Path(__file__).with_name("cerchi.dat").read_bytes()))
names = [
    f"SR{n // 3 + 1}  LIB2 {frames[0][0] - 1000:03}" for n, frames in enumerate(sets)
]


@lru_cache(192)
def sprite(style, index, w, h):
    _, width, height, stride, data = sets[style - 3][index]
    im = pg.image.frombytes(bytes.fromhex(data), (stride, height), "P")
    im.set_palette(arte.pal)
    im.set_colorkey(255)
    return pg.transform.scale(im.subsurface((0, 0, width, height)), (w, h))


def draw(x, y, w, h, style, angle):
    frame = int(angle * 4.45) % 4
    arte.s.blit(sprite(style, frame, w, h), (int(x - w / 2), int(y - h / 2)))
