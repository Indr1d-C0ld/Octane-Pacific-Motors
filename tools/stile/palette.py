#!/usr/bin/env python3
"""Tavolozze di OCTANE: 16 rampe da 16 toni, dal buio al riflesso. Scrive data/palette/<nome>.pal (768 byte RGB).

Ogni rampa è data da pochi colori chiave (posizione, rosso, verde, blu) e interpolata in OKLab, così i passi sembrano uguali
all'occhio. Le tre rampe VERNICE sono un modello: il gioco le riscrive con i colori delle auto in scena (grafica/palette.cpp).

  python3 tools/stile/palette.py            scrive le tavolozze
  python3 tools/stile/palette.py --tavola   scrive anche le anteprime PNG accanto
"""
import sys
from pathlib import Path

import numpy as np

USCITA = Path(__file__).resolve().parents[2] / "data" / "palette"
NOMI = "SISTEMA ASFALTO NEUTRO TERRA PAGLIA VERDE CIPRESSO MARE CIELO NUVOLE CROMO VETRO VERNICE_A VERNICE_B VERNICE_C LUCI".split()

M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])


def oklab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return np.cbrt(c @ M1.T) @ M2.T


def rgb(lab):
    c = (np.asarray(lab) @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T
    c = np.clip(c, 0, 1)
    c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
    return np.clip(np.round(c * 255), 0, 255).astype(np.uint8)


def rampa(*chiavi):
    x = np.array([k[0] for k in chiavi], float)
    lab = oklab([k[1:] for k in chiavi])
    t = np.arange(16)
    return rgb(np.stack([np.interp(t, x, lab[:, i]) for i in range(3)], axis=1))


SISTEMA = np.array([(0, 0, 0), (255, 255, 255), (232, 228, 214), (196, 184, 152), (170, 170, 170), (85, 85, 85), (18, 18, 26), (214, 16, 16),
                    (255, 128, 32), (255, 255, 85), (85, 255, 85), (0, 120, 40), (85, 255, 255), (52, 64, 214), (0, 0, 104), (140, 0, 44)], np.uint8)
# 0-5 rossi dei fanali, 6-9 ambra, 10-15 bianchi caldi dei fari
LUCI = np.concatenate([
    rgb(np.stack([np.interp(np.arange(6), [0, 3, 5], oklab([(64, 0, 0), (200, 0, 8), (255, 96, 72)])[:, i]) for i in range(3)], 1)),
    rgb(np.stack([np.interp(np.arange(4), [0, 3], oklab([(170, 85, 0), (255, 214, 64)])[:, i]) for i in range(3)], 1)),
    rgb(np.stack([np.interp(np.arange(6), [0, 5], oklab([(160, 152, 120), (255, 255, 236)])[:, i]) for i in range(3)], 1))])


def giorno():
    """Il giorno di Street Rod: ogni rampa passa per i colori EGA degli originali (170,85,0 / 85,85,255 / 0,170,0 ...) e parte dal nero dell'inchiostro."""
    return [
        SISTEMA,
        rampa((0, 8, 8, 12), (4, 52, 52, 58), (8, 88, 88, 92), (12, 142, 142, 144), (15, 206, 206, 200)),
        rampa((0, 0, 0, 0), (5, 85, 85, 85), (10, 170, 170, 170), (15, 255, 255, 254)),
        rampa((0, 22, 8, 2), (4, 98, 44, 2), (8, 170, 85, 6), (12, 222, 142, 60), (15, 255, 210, 140)),
        rampa((0, 40, 26, 2), (4, 124, 84, 4), (8, 204, 152, 22), (12, 248, 214, 70), (15, 255, 252, 160)),
        rampa((0, 0, 20, 6), (4, 0, 84, 12), (8, 0, 146, 14), (11, 46, 196, 44), (13, 88, 246, 84), (15, 196, 255, 150)),
        rampa((0, 0, 12, 10), (5, 0, 54, 34), (10, 4, 104, 56), (13, 40, 150, 80), (15, 110, 196, 104)),
        rampa((0, 0, 0, 40), (4, 0, 14, 112), (8, 0, 44, 172), (11, 22, 112, 214), (13, 85, 214, 248), (15, 252, 255, 255)),
        rampa((0, 24, 40, 168), (4, 52, 72, 224), (8, 85, 118, 255), (12, 128, 196, 255), (15, 204, 242, 255)),
        rampa((0, 58, 62, 134), (5, 112, 124, 188), (9, 168, 184, 226), (12, 222, 230, 246), (15, 255, 255, 253)),
        rampa((0, 0, 0, 2), (4, 58, 60, 68), (7, 112, 114, 122), (10, 170, 172, 180), (13, 224, 228, 232), (15, 255, 255, 252)),
        rampa((0, 2, 2, 6), (5, 26, 28, 44), (10, 72, 82, 112), (13, 142, 160, 186), (15, 226, 240, 252)),
        rampa((0, 20, 0, 4), (4, 100, 0, 10), (8, 184, 12, 22), (12, 246, 100, 84), (15, 255, 224, 210)),
        rampa((0, 24, 8, 0), (4, 120, 44, 4), (8, 214, 92, 16), (12, 250, 158, 80), (15, 255, 232, 200)),
        rampa((0, 4, 4, 8), (4, 28, 28, 34), (8, 52, 52, 62), (12, 122, 124, 136), (15, 236, 238, 244)),
        LUCI,
    ]


SCENE = {"giorno": giorno}


def main():
    USCITA.mkdir(parents=True, exist_ok=True)
    for nome, f in SCENE.items():
        p = np.concatenate(f())
        assert p.shape == (256, 3)
        (USCITA / f"{nome}.pal").write_bytes(p.tobytes())
        if "--tavola" in sys.argv:
            from PIL import Image
            Image.fromarray(p.reshape(16, 16, 3)).resize((640, 640), 0).save(USCITA / f"{nome}.png")
        print(nome, "colori diversi:", len(np.unique(p, axis=0)))


if __name__ == "__main__":
    main()
