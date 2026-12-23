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


def tinte(esa, posizioni=None):
    """Una rampa dai colori scritti in esadecimale, equidistanti o alle posizioni date."""
    c = [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) for x in esa.split()]
    q = posizioni or np.linspace(0, 15, len(c))
    return rampa(*[(k, *v) for k, v in zip(q, c)])


# Colori dell'interfaccia, gli stessi di gioco/ (grafica/palette.hpp, namespace tinta). L'indice 0 negli sprite è il trasparente
SISTEMA = np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in
                    "000000 fffaf0 fff4de ffc465 8998b4 56577a 090c19 f34435 ff8c69 ffde85 83f3db 0b364d 5eddd3 156a91 111329 471127".split()], np.uint8)


def luci(rosso0, rosso1, rosso2):
    """0-5 rossi dei fanali, 6-9 ambra, 10-15 bianchi caldi dei fari."""
    def fra(a, b, n):
        return rgb(np.stack([np.interp(np.arange(n), [0, n - 1], oklab([a, b])[:, i]) for i in range(3)], 1))
    return np.concatenate([fra(rosso0, rosso1, 4), fra(rosso1, rosso2, 3)[1:], fra((176, 84, 48), (255, 200, 80), 4), fra((197, 140, 101), (255, 252, 226), 6)])


def tramonto():
    """Il tramonto di Pacific Motors: cielo viola e corallo, ombre blu notte, luci crema. Le tinte vengono da gioco/arte.py."""
    return [
        SISTEMA,
        tinte("090c19 111329 191c34 242544 303354 414368 56577a 707997 a9bbce"),                                  # asfalto
        tinte("080816 201b32 35304a 56577a 8998b4 c5c8d8 fff4de ffffff"),                                         # neutro
        tinte("1a0e20 35162a 602339 8e3639 b05430 d67229 ed9129 ffbd76 ffe0a8"),                                  # terra
        tinte("35162a 602339 974231 c46a34 ed9129 ffc850 ffea92 fffad9"),                                         # paglia
        tinte("070f1c 0a2430 10403f 1d6250 3f8a5e 86b066 d8cf78 fff1a8"),                                         # verde
        tinte("060a16 091a2c 0c2f42 124a58 1f6a70 479490 8cc4a8 e0e8c0"),                                         # cipresso
        tinte("101b2c 15273e 203654 2b4763 39607a 4f7890 6493a1 82b6bb a3ccd0 ddfbe5 fffad9"),                    # mare
        tinte("2d2454 392c64 463371 674084 934c89 b45886 d96280 f47376 ff8c69 ffa761 ffc465 ffde85 fff1a8"),       # cielo
        tinte("2d2454 463371 78467f 934c89 b45886 d96280 f47376 ff9a72 ffc78a ffe9b8"),                            # nuvole
        tinte("090c19 191c34 303354 4b5072 707997 a9bbce d9ecf5 fff4de ffffff"),                                   # cromo
        tinte("060814 0e1226 191f3a 28345a 355370 4f6885 7089a4 a4bccf e8f7ff"),                                   # vetro
        tinte("1c0a20 471127 751731 9b1b32 dc3035 f34435 ff603d ff8751 ffb374 ffe2a8 fff8e4"),                     # vernice A (il gioco le riscrive)
        tinte("0a1024 092339 105172 1185a5 2fbfc7 5eddd3 acffdd f4fff0"),                                          # vernice B
        tinte("080816 151520 201b32 303354 56577a 8998b4 d9ecf5 ffffff"),                                          # vernice C
        luci((58, 6, 22), (206, 24, 34), (255, 128, 92)),
    ]


def vernice(colore):
    """La rampa di una vernice lucida: la stessa di Palette::vernicia (grafica/src/palette.cpp)."""
    base, prugna, crema, brace, buio, grigio = oklab([colore, (30, 12, 36), (255, 246, 226), (255, 160, 90), (12, 12, 24), (168, 178, 204)])
    viva = min(1.0, float(np.hypot(base[1], base[2])) / 0.07)
    prugna, brace = buio + (prugna - buio) * viva, grigio + (brace - grigio) * viva
    l = min(max(base[0] * 1.10, 0.27), 0.90)
    pieno = np.array([l, base[1] * 1.16, base[2] * 1.16])
    ombra = np.array([l * 0.60, pieno[1] * 0.80, pieno[2] * 0.80]) * 0.72 + prugna * 0.28
    chiaro = np.array([l + 0.36 * (0.97 - l), pieno[1] * 0.90, pieno[2] * 0.90]) * 0.76 + brace * 0.24
    lab = np.stack([prugna, ombra, pieno, chiaro, chiaro * 0.38 + crema * 0.62, crema])
    return rgb(np.stack([np.interp(np.arange(16), [0, 2, 6, 11, 13, 15], lab[:, i]) for i in range(3)], 1))


SCENE = {"tramonto": tramonto}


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
