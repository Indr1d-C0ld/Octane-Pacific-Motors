# Colonne da sette pixel, dall'alto verso il basso.
import pygame as pg
from functools import lru_cache

abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$%<>#/.-+!?"
data = """7e0909097e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e41415132 7f0808087f 417f41 204040403f 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e 7f09090906 3e4151215e 7f09192946 2649494932 01017f0101 3f4040403f 1f2040201f 7f2018207f 6314081463 0304780403 6151494543
3e4549513e 42417f4040 6251494946 2241494936 1814127f10 2745454539 3e49494932 0101710d03 3649494936 264949493e
244a7f4a12 2313086462 08142241 41221408 147f147f14 40201008040201 6060 08080808 08083e0808 5f 0201510906"""
chars = dict(zip(abc, map(bytes.fromhex, data.split())))


@lru_cache(1024)
def label(t, big, lean):
    w = sum(len(chars.get(k, bytes(3))) + 1 for k in t)
    a = pg.Surface((w + 3, 7), depth=8)
    a.set_colorkey(0)
    x = 0
    for k in t:
        for col in chars.get(k, bytes(3)):
            for j in range(7):
                if col >> j & 1:
                    a.set_at((x + ((7 - j) // 3 if lean else 0), j), 1)
            x += 1
        x += 1
    if big:
        a = pg.transform.scale2x(a)
    return a
